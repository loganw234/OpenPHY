"""The lead's tests of env/run: what is copied to another machine, what comes back, and the one-call protocol.

The protocol is tested against a stand-in for ssh that runs the "remote" command on this machine in an empty
directory. One test needs Docker with the pinned image and is skipped without it.
"""
import importlib.machinery
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_run(path=None):
    path = path or os.path.join(ROOT, "env", "run")
    loader = importlib.machinery.SourceFileLoader("env_run_under_test", path)
    spec = importlib.util.spec_from_loader("env_run_under_test", loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


def slurp(path):
    with open(path, "rb") as f:
        return f.read()


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)


FAKE_SSH = '''import subprocess, sys
# stands for ssh: the last two arguments are the host and the command; the "other machine" is this directory
host, command = sys.argv[-2], sys.argv[-1]
if host == "unreachable":
    sys.stderr.write("ssh: could not reach it\\n")
    sys.exit(255)
sent = sys.stdin.buffer.read()      # read here and handed on: a file given as input does not survive the shell on Windows
code = subprocess.run(command.replace("python -I", '"%s" -I' % sys.executable, 1), shell=True, input=sent).returncode
sys.exit(1 if code else 0)          # a remote shell that flattens the exit code, as PowerShell does
'''


class Copying(unittest.TestCase):
    def setUp(self):
        self.run = load_run()
        self.base = tempfile.mkdtemp(prefix="openphy-env-")
        self.tree = os.path.join(self.base, "tree")
        write(os.path.join(self.tree, "a.txt"), b"a\n")
        write(os.path.join(self.tree, "sub", "b.bin"), b"\x00\x01\r\n")
        write(os.path.join(self.tree, ".git", "config"), b"secret\n")
        write(os.path.join(self.tree, ".ledger", "lead.md"), b"ledger\n")
        write(os.path.join(self.tree, "sub", "__pycache__", "x.pyc"), b"pyc")
        write(os.path.join(self.tree, "sub", "y.pyc"), b"pyc")

    def tearDown(self):
        shutil.rmtree(self.base, ignore_errors=True)

    def names(self):
        return [n for _, n in self.run.tree_members(self.tree)]

    def test_what_is_copied_and_what_never_is(self):
        self.assertEqual(self.names(), ["a.txt", "sub/b.bin"])

    def test_build_at_the_root_is_not_sent_but_what_is_written_there_comes_back(self):
        write(os.path.join(self.tree, "build", "old.txt"), b"from an earlier run" + bytes([10]))
        write(os.path.join(self.tree, "sub", "build", "kept.txt"), b"a folder that only shares the name" + bytes([10]))
        buf = io.BytesIO()
        self.run.pack_tree(self.tree, ["--check"], buf)
        buf.seek(0)
        with tarfile.open(fileobj=buf) as tar:
            self.assertEqual(sorted(tar.getnames()), [self.run.ARGV_FILE, "a.txt", "sub/b.bin", "sub/build/kept.txt"])
        before = self.run.snapshot(self.tree)
        write(os.path.join(self.tree, "build", "new.txt"), b"written by the command" + bytes([10]))
        back = io.BytesIO()
        self.run.pack_changes(self.tree, before, back)
        back.seek(0)
        with tarfile.open(fileobj=back) as tar:
            self.assertEqual(tar.getnames(), ["build/new.txt"])

    def test_a_worktrees_git_file_is_left_out_too(self):
        shutil.rmtree(os.path.join(self.tree, ".git"))
        write(os.path.join(self.tree, ".git"), b"gitdir: elsewhere\n")
        self.assertEqual(self.names(), ["a.txt", "sub/b.bin"])

    def test_the_copy_is_the_tree_byte_for_byte_and_carries_the_command(self):
        buf = io.BytesIO()
        self.run.pack_tree(self.tree, ["--", "echo", "a b", 'q"uote'], buf)
        buf.seek(0)
        there = os.path.join(self.base, "there")
        self.run.unpack(buf, there)
        self.assertEqual(slurp(os.path.join(there, "sub", "b.bin")), b"\x00\x01\r\n")
        self.assertEqual(json.loads(slurp(os.path.join(there, self.run.ARGV_FILE)).decode("utf-8")), ["--", "echo", "a b", 'q"uote'])
        self.assertFalse(os.path.exists(os.path.join(there, ".git")))
        self.assertFalse(os.path.exists(os.path.join(there, ".ledger")))

    def test_only_what_a_command_wrote_or_changed_comes_back(self):
        before = self.run.snapshot(self.tree)
        write(os.path.join(self.tree, "build", "new.txt"), b"new\n")
        write(os.path.join(self.tree, "a.txt"), b"changed, and longer\n")
        buf = io.BytesIO()
        self.run.pack_changes(self.tree, before, buf)
        buf.seek(0)
        with tarfile.open(fileobj=buf) as tar:
            self.assertEqual(sorted(tar.getnames()), ["a.txt", "build/new.txt"])

    def test_a_file_from_the_other_machine_that_would_land_outside_the_tree_is_refused(self):
        for name in ("../outside.txt", "sub/../../outside.txt"):
            buf = io.BytesIO()
            with tarfile.open(fileobj=buf, mode="w") as tar:
                info = tarfile.TarInfo(name)
                info.size = 1
                tar.addfile(info, io.BytesIO(b"x"))
            buf.seek(0)
            with self.assertRaises(SystemExit) as cm:
                self.run.unpack(buf, os.path.join(self.base, "into"))
            self.assertIn("not a plain file inside the tree", str(cm.exception))
            self.assertFalse(os.path.exists(os.path.join(self.base, "outside.txt")))

    def test_a_link_from_the_other_machine_is_refused(self):
        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode="w") as tar:
            info = tarfile.TarInfo("link")
            info.type = tarfile.SYMTYPE
            info.linkname = "a.txt"
            tar.addfile(info)
        buf.seek(0)
        with self.assertRaises(SystemExit):
            self.run.unpack(buf, os.path.join(self.base, "into"))


class OneCall(unittest.TestCase):
    """env/run with a host, against the stand-in for ssh. The tree used is a small one with the real env/run in it."""

    def setUp(self):
        self.base = tempfile.mkdtemp(prefix="openphy-env-")
        self.tree = os.path.join(self.base, "tree")
        self.home = os.path.join(self.base, "other-machine")
        os.makedirs(self.home)
        for rel in ("env/run", "env/kits.json", "env/inside.py"):
            write(os.path.join(self.tree, *rel.split("/")), slurp(os.path.join(ROOT, *rel.split("/"))))
        self.fake = os.path.join(self.base, "fake_ssh.py")
        write(self.fake, FAKE_SSH.encode("utf-8"))

    def tearDown(self):
        shutil.rmtree(self.base, ignore_errors=True)

    def call(self, host, *args):
        env = dict(os.environ, OPENPHY_ENV_HOST=host, OPENPHY_ENV_SSH=json.dumps([sys.executable, "-I", self.fake]))
        p = subprocess.run([sys.executable, "-I", os.path.join(self.tree, "env", "run")] + list(args),
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, cwd=self.home, env=env)
        return p.returncode, p.stdout.decode("utf-8", "replace").replace("\r\n", "\n")

    def test_a_machine_that_cannot_be_reached_is_no_result(self):
        code, out = self.call("unreachable", "--check")
        self.assertEqual(code, 4, out)
        self.assertIn("'unreachable' could not be used", out)
        self.assertIn("there is no result", out)

    def test_a_call_that_is_no_command_is_refused_here(self):
        code, out = self.call("other", "--nonsense")
        self.assertEqual(code, 2, out)
        self.assertEqual(os.listdir(self.home), [])

    def have_image(self):
        with open(os.path.join(ROOT, "env", "kits.json"), encoding="utf-8") as f:
            image = json.load(f)["image"]
        try:
            return subprocess.run(["docker", "image", "inspect", "%s@%s" % (image["name"], image["digest"])],
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0
        except OSError:
            return False

    def test_output_exit_code_and_written_files_come_back_and_nothing_is_left_there(self):
        if not self.have_image():
            self.skipTest("Docker with the pinned image is not on this machine")
        write(os.path.join(self.tree, "in.txt"), b"carried over\n")
        code, out = self.call("other", "--", "sh", "-c", 'cat in.txt; test -e .env-run-argv.json && echo "the command can see the file that carried it"; mkdir -p build; echo "made there" > build/made.txt; echo "threads $OMP_THREAD_LIMIT"; printf "no newline at the end"; exit 7')
        self.assertEqual(code, 7, out)                    # though the stand-in shell said 1
        self.assertEqual(out, "carried over\nthreads 1\nno newline at the end", out)      # one OpenMP thread a program, set by env/run
        self.assertEqual(slurp(os.path.join(self.tree, "build", "made.txt")), b"made there\n")
        self.assertEqual(os.listdir(os.path.join(self.home, "openphy-remote")), [])
        self.assertFalse(os.path.exists(os.path.join(self.tree, ".env-run-argv.json")))


if __name__ == "__main__":
    unittest.main()
