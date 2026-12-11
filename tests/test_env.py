"""The lead's tests of env/run: what is copied to another machine, what comes back, and the one-call protocol.

The protocol is tested against a stand-in for ssh that runs the "remote" command on this machine in an empty
directory, and, for the tests of what happens when a caller goes away, against a stand-in for Docker put into the
copy of env/run under test. One test needs Docker with the pinned image and is skipped without it; one needs
/bin/bash on Linux (the image has it) and is skipped elsewhere.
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
import threading
import time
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


FAKE_SSH = '''import os, subprocess, sys, threading
# stands for ssh: the last two arguments are the host and the command; the "other machine" is this directory
host, command = sys.argv[-2], sys.argv[-1]
if host == "unreachable":
    sys.stderr.write("ssh: could not reach it\\n")
    sys.exit(255)
# What comes in is handed on as it comes, and the command's input ends when this one's does, as with ssh. (Read
# here and written on: a file given as input does not survive the shell on Windows.)
p = subprocess.Popen(command.replace("python -I", '"%s" -I' % sys.executable, 1), shell=True, stdin=subprocess.PIPE)
def hand_on():
    try:
        while True:
            got = os.read(0, 65536)
            if not got:
                break
            p.stdin.write(got)
            p.stdin.flush()
    except OSError:
        pass
    try:
        p.stdin.close()
    except OSError:
        pass
threading.Thread(target=hand_on, daemon=True).start()
code = p.wait()
sys.exit(1 if code else 0)          # a remote shell that flattens the exit code, as PowerShell does
'''

FAKE_DOCKER = '''import json, os, subprocess, sys, threading
# stands for docker. "image inspect": the image is there. "run": the command after "env-run" is run on this
# machine in the mounted directory, with the variables given by -e, and is stopped when this process's own input
# ends, which is what the watcher in the container does. What it was asked and what it saw go into notes.
notes = %r
def note(name, text=""):
    with open(os.path.join(notes, name), "a") as f:
        f.write(text)
args = sys.argv[1:]
if args[:2] == ["image", "inspect"]:
    sys.exit(0)
if args[:1] != ["run"]:
    sys.exit(64)
note("argv.json", json.dumps(args))
mount = args[args.index("-v") + 1]
env = dict(os.environ)
for i, a in enumerate(args):
    if a == "-e":
        k, v = args[i + 1].split("=", 1)
        env[k] = v
child = subprocess.Popen(args[args.index("env-run") + 1:], cwd=mount[:mount.rindex(":")], env=env, stdin=subprocess.DEVNULL)
def watch():
    try:
        while os.read(0, 65536):
            pass
    except OSError:
        pass
    if child.poll() is None:
        note("input-ended-while-the-command-ran")
        child.kill()
threading.Thread(target=watch, daemon=True).start()
sys.exit(child.wait())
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
        self.notes = os.path.join(self.base, "notes")
        os.makedirs(self.home)
        os.makedirs(self.notes)
        for rel in ("env/run", "env/kits.json", "env/inside.py"):
            write(os.path.join(self.tree, *rel.split("/")), slurp(os.path.join(ROOT, *rel.split("/"))))
        self.fake = os.path.join(self.base, "fake_ssh.py")
        write(self.fake, FAKE_SSH.encode("utf-8"))

    def stand_in_for_docker(self):
        """Put a stand-in for Docker into the copy of env/run under test (the line that names Docker, found once)."""
        fake = os.path.join(self.base, "fake_docker.py")
        write(fake, (FAKE_DOCKER % self.notes).encode("utf-8"))
        path = os.path.join(self.tree, "env", "run")
        text = slurp(path).decode("utf-8")
        line = 'DOCKER = ["docker"]'
        self.assertEqual(text.count(line), 1)
        write(path, text.replace(line, "DOCKER = %r" % [sys.executable, "-I", fake]).encode("utf-8"))
        self.docker_is_a_stand_in = True

    def environment(self, host):
        """The environment for a call of the copy of env/run. Where Docker is a stand-in the switch that forbids
        containers on this machine is taken out, since nothing real can start; where it is the real one, the
        switch is left as whoever runs the tests set it."""
        env = dict(os.environ, OPENPHY_ENV_HOST=host, OPENPHY_ENV_SSH=json.dumps([sys.executable, "-I", self.fake]))
        if getattr(self, "docker_is_a_stand_in", False):
            env.pop("OPENPHY_NO_DOCKER", None)
        return env

    def noted(self, name):
        return os.path.exists(os.path.join(self.notes, name))

    def wait_until(self, what, seconds=30):
        end = time.time() + seconds
        while time.time() < end:
            if what():
                return True
            time.sleep(0.1)
        return what()

    def tearDown(self):
        shutil.rmtree(self.base, ignore_errors=True)

    def call(self, host, *args):
        env = self.environment(host)
        p = subprocess.run([sys.executable, "-I", "-B", os.path.join(self.tree, "env", "run")] + list(args),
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
        if os.environ.get("OPENPHY_TEST_DOCKER") != "1":
            self.skipTest("starts a real container on this machine: set OPENPHY_TEST_DOCKER=1 to run it")
        if not self.have_image():
            self.skipTest("Docker with the pinned image is not on this machine")
        write(os.path.join(self.tree, "in.txt"), b"carried over\n")
        code, out = self.call("other", "--", "sh", "-c", 'cat in.txt; test -e .env-run-argv.json && echo "the command can see the file that carried it"; mkdir -p build; echo "made there" > build/made.txt; echo "threads $OMP_THREAD_LIMIT"; printf "no newline at the end"; exit 7')
        self.assertEqual(code, 7, out)                    # though the stand-in shell said 1
        self.assertEqual(out, "carried over\nthreads 1\nno newline at the end", out)      # one OpenMP thread a program, set by env/run
        self.assertEqual(slurp(os.path.join(self.tree, "build", "made.txt")), b"made there\n")
        self.assertEqual(os.listdir(os.path.join(self.home, "openphy-remote")), [])
        self.assertFalse(os.path.exists(os.path.join(self.tree, ".env-run-argv.json")))


    # ---- a container does not outlive its caller

    def test_through_the_stand_ins_a_run_comes_back_whole_and_its_input_stays_open_until_it_ends(self):
        self.stand_in_for_docker()
        write(os.path.join(self.tree, "in.txt"), b"carried over\n")
        prog = ("import os, sys, time; sys.stdout.write(open('in.txt').read()); time.sleep(1.5); os.makedirs('build'); "
                "open('build/made.txt', 'w').write('made there'); sys.stdout.write('threads ' + os.environ['OMP_THREAD_LIMIT']); "
                "sys.stdout.flush(); sys.exit(7)")
        code, out = self.call("other", "--", sys.executable, "-I", "-B", "-c", prog)
        self.assertEqual(code, 7, out)
        self.assertEqual(out, "carried over\nthreads 1", out)
        self.assertEqual(slurp(os.path.join(self.tree, "build", "made.txt")), b"made there")
        self.assertEqual(os.listdir(os.path.join(self.home, "openphy-remote")), [])
        self.assertFalse(self.noted("input-ended-while-the-command-ran"))       # the command was not cut short
        args = json.loads(slurp(os.path.join(self.notes, "argv.json")).decode("utf-8"))
        run = load_run()
        self.assertIn("-i", args)                                               # the container has an input to watch
        self.assertEqual(args[args.index("--label") + 1], run.LABEL)
        self.assertEqual(args[args.index("--network") + 1], "none")
        self.assertEqual(args[args.index("-lc") + 1], run.TIED)                 # and is started with the watcher

    def test_when_the_caller_is_killed_the_other_side_stops_the_command_and_leaves_nothing(self):
        self.stand_in_for_docker()
        started = os.path.join(self.notes, "started")
        prog = "import time; open(%r, 'w').write('x'); time.sleep(60)" % started
        env = self.environment("other")
        caller = subprocess.Popen([sys.executable, "-I", "-B", os.path.join(self.tree, "env", "run"), "--", sys.executable, "-I", "-B", "-c", prog],
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, cwd=self.home, env=env)
        try:
            self.assertTrue(self.wait_until(lambda: os.path.exists(started)), "the command never started")
            self.assertFalse(self.noted("input-ended-while-the-command-ran"))
        finally:
            caller.kill()                           # the process this test started, by its own handle
            caller.wait()
            caller.stdout.close()
        self.assertTrue(self.wait_until(lambda: self.noted("input-ended-while-the-command-ran")),
                        "30 s after its caller was killed the command was still running")
        self.assertTrue(self.wait_until(lambda: os.listdir(os.path.join(self.home, "openphy-remote")) == []),
                        "the copy of the tree was left on the other machine")


class NotHere(unittest.TestCase):
    """OPENPHY_NO_DOCKER=1: no container on this machine, whatever is asked."""

    def setUp(self):
        self.run = load_run()
        self.dir = tempfile.mkdtemp(prefix="openphy-nodocker-")
        self.mark = os.path.join(self.dir, "docker-was-called")
        # a stand-in for the Docker command that leaves a mark if it is ever started
        self.run.DOCKER = [sys.executable, "-I", "-B", "-c", "import sys; open(sys.argv[1], 'w').close()", self.mark]
        self.before = dict((k, os.environ.get(k)) for k in ("OPENPHY_NO_DOCKER", "OPENPHY_ENV_HOST"))
        os.environ.pop("OPENPHY_ENV_HOST", None)        # these tests are of this machine: no other is called

    def tearDown(self):
        for k, v in self.before.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        shutil.rmtree(self.dir, ignore_errors=True)

    def said(self, call):
        out, keep = io.StringIO(), sys.stdout
        sys.stdout = out
        try:
            code = call()
        finally:
            sys.stdout = keep
        return code, out.getvalue()

    def test_with_the_switch_set_nothing_is_started_and_the_exit_code_says_so(self):
        os.environ["OPENPHY_NO_DOCKER"] = "1"
        for argv in (["--check"], ["--", "true"], ["--write-manifests"]):
            code, out = self.said(lambda: self.run.main(list(argv)))
            self.assertEqual(code, 5, out)
            self.assertIn("OPENPHY_NO_DOCKER is set, so no container is started on this machine", out)
        self.assertFalse(os.path.exists(self.mark))

    def test_without_the_switch_the_docker_command_is_started(self):
        os.environ.pop("OPENPHY_NO_DOCKER", None)
        self.said(lambda: self.run.docker(["true"]))
        self.assertTrue(os.path.exists(self.mark))      # the stand-in was asked whether it has the image

    def test_any_other_value_of_the_switch_is_not_the_switch(self):
        os.environ["OPENPHY_NO_DOCKER"] = "0"
        self.said(lambda: self.run.docker(["true"]))
        self.assertTrue(os.path.exists(self.mark))


class Tied(unittest.TestCase):
    """The two ends of the tie, each by itself: run_tied on this machine, and the watcher the container runs."""

    def setUp(self):
        self.run = load_run()

    def test_run_tied_gives_the_exit_code_of_a_command_that_ends_by_itself(self):
        self.assertEqual(self.run.run_tied([sys.executable, "-I", "-B", "-c", "import sys; sys.exit(5)"]), 5)

    def test_run_tied_ends_the_commands_input_when_what_it_watches_ends(self):
        r, w = os.pipe()
        threading.Timer(0.5, os.close, [w]).start()
        t0 = time.time()
        code = self.run.run_tied([sys.executable, "-I", "-B", "-c", "import os, sys, threading; threading.Timer(15, os._exit, [3]).start(); "
                                  "sys.stdin.buffer.read(); os._exit(9)"], watch=r)     # 3: its input never ended
        os.close(r)
        self.assertEqual(code, 9)                   # the command saw its input end, which it took as its cue
        self.assertGreater(time.time() - t0, 0.4)   # and not before what was watched had ended

    def to_the_end(self, stream, seconds):
        """What can be read from stream until it ends, or None if it has not ended after that many seconds."""
        import select
        got, end = b"", time.time() + seconds
        while time.time() < end:
            if select.select([stream], [], [], 0.2)[0]:
                piece = os.read(stream.fileno(), 65536)
                if not piece:
                    return got
                got += piece
        return None

    def started_with(self, word):
        """The numbers of the processes whose command line holds word (read from /proc)."""
        found = []
        for name in os.listdir("/proc"):
            if name.isdigit() and int(name) != os.getpid():
                try:
                    with open("/proc/%s/cmdline" % name, "rb") as f:
                        if word.encode() in f.read():
                            found.append(int(name))
                except OSError:
                    pass
        return found

    @unittest.skipUnless(sys.platform.startswith("linux") and os.path.exists("/bin/bash"), "needs /bin/bash on Linux (the image has it)")
    def test_the_watcher_gives_the_command_an_empty_input_and_its_own_exit_code(self):
        word = "mark-%d-%d" % (os.getpid(), int(time.time() * 1000))     # in the command line of the shell and of its watcher
        p = subprocess.Popen(["/bin/bash", "-c", self.run.TIED, "env-run", "sh", "-c", "cat; echo out; exit 5", word],
                             stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        try:
            p.stdin.write(b"not for the command\n")
            p.stdin.flush()
            self.assertEqual(p.wait(20), 5)         # it ended though the input given to the watcher is still open
            # and its output ends too: nothing that outlives the command holds any of it
            self.assertEqual(self.to_the_end(p.stdout, 10), b"out\n")
            # and no watcher is left to send a signal, when its input ends later, to a number that is no longer the command's
            end = time.time() + 5
            while self.started_with(word) and time.time() < end:
                time.sleep(0.1)
            self.assertEqual(self.started_with(word), [])
        finally:
            p.stdin.close()
            p.stdout.close()

    @unittest.skipUnless(sys.platform.startswith("linux") and os.path.exists("/bin/bash"), "needs /bin/bash on Linux (the image has it)")
    def test_the_watcher_stops_the_command_when_its_input_ends(self):
        p = subprocess.Popen(["/bin/bash", "-c", self.run.TIED, "env-run", "sleep", "60"],
                             stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        try:
            time.sleep(0.5)
            self.assertIsNone(p.poll())             # running while its input is open
            p.stdin.close()
            self.assertEqual(p.wait(20), 143)       # stopped by the watcher: 128 + the signal it sends
            self.assertEqual(self.to_the_end(p.stdout, 10), b"")
        finally:
            p.stdout.close()


if __name__ == "__main__":
    unittest.main()
