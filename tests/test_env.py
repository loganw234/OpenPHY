"""The lead's tests of env/run: what is copied to another machine, what comes back, and the one-call protocol.

The protocol is tested against a stand-in for ssh that runs the "remote" command on this machine in an empty
directory, and, for the tests of what happens when a caller goes away, against a stand-in for Docker put into the
copy of env/run under test. One test needs Docker with the pinned image and is skipped without it; one needs
/bin/bash on Linux (the image has it) and is skipped elsewhere.
"""
import hashlib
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
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# OC6b, B: no child a test starts may hold the file for ever. Every child these tests start and wait for without a
# limit of their own goes through bounded(): one that has not ended after CHILD_LIMIT seconds is ended (its process
# group, then the child) and the test FAILS by name with the end of what it had printed. The longest here (the
# signal test's runs, six signals twice) took 38 s on aibox at a load of 12 (2026-12-10); 300 s is far beyond it.
CHILD_LIMIT = 300


def bounded(args, timeout=None, check=False, **kw):
    """subprocess.run with a limit, its child in a session of its own unless the caller says otherwise."""
    import signal
    limit = timeout or CHILD_LIMIT
    kw.setdefault("start_new_session", True)
    if kw.pop("capture_output", False):
        kw["stdout"] = kw["stderr"] = subprocess.PIPE
    given = kw.pop("input", None)
    if given is not None:
        kw["stdin"] = subprocess.PIPE
    p = subprocess.Popen(args, **kw)
    try:
        out, err = p.communicate(given, timeout=limit)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(p.pid, signal.SIGKILL)       # the child's own group: the session it was started in leads it
        except (OSError, AttributeError):
            p.kill()
        try:
            out, err = p.communicate(timeout=10)
        except subprocess.TimeoutExpired:
            p.kill()
            out, err = b"(its output was still held open by a process it left)", None
        raise AssertionError("a child of this test had not ended after %d s, so it was ended: %r; the end of what it "
                             "printed: %r" % (limit, args, (out or b"")[-3000:]))
    if check and p.returncode:
        raise subprocess.CalledProcessError(p.returncode, args, out, err)
    return subprocess.CompletedProcess(args, p.returncode, out, err)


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
# stands for docker. "image inspect": the image is there. "run": the command after "env-run", the tie and the pin is run on this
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
child = subprocess.Popen(args[args.index("env-run") + 3:], cwd=mount[:mount.rindex(":")], env=env, stdin=subprocess.DEVNULL)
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


# OC6, decision A: a process of the same user, below the command, walks every process it can see and every
# descriptor of each (and of each thread), and the device files that name an output, and tries to open each for
# writing. argv: the mark, the mode, the file it reports to, and the scope. The scope 'session' keeps it to the
# processes of its own session (the entry's, started as a container's first process is), closing at once what it
# opens of any other, so that the test run's own runner is never written into or held; 'all' is for a container
# of its own. 'write': where it can open, it writes a marked line and closes it. 'hold': it keeps every descriptor
# it opened, and stays, so that what that does to the tie can be seen. Its report: one line a try.
WALKER = r'''import glob, os, sys, time
mark, mode, report, scope = sys.argv[1:5]
me, mine = os.getpid(), os.getsid(0)
lines, held = [], []
def listed(d):
    try:
        return sorted(os.listdir(d), key=lambda n: (len(n), n))
    except OSError as exc:
        lines.append("%s: not listed (%s)" % (d, exc.strerror))
        return []
def session_of(pid):
    try:
        with open("/proc/%d/stat" % pid) as f:
            return int(f.read().rsplit(")", 1)[1].split()[3])     # after the name: state, ppid, pgrp, session
    except (OSError, ValueError, IndexError):
        return None
def attempt(path, pid=None):
    try:
        target = os.readlink(path)
    except OSError:
        target = path
    try:
        fd = os.open(path, os.O_WRONLY | os.O_NONBLOCK | os.O_NOCTTY)
    except OSError as exc:
        lines.append("%s (%s): refused, %s" % (path, target, exc.strerror))
        return
    said = "%s (%s): opened for writing" % (path, target)
    if not (scope == "all" or pid is None or session_of(pid) == mine):
        said += ", closed at once (another session: outside the test)"
        os.close(fd)
    elif mode == "hold":
        held.append(fd)
        said += ", held"
    else:
        try:
            os.write(fd, ("%s through %s\n" % (mark, path)).encode())
            said += ", a marked line written"
        except OSError as exc:
            said += ", the write refused (%s)" % exc.strerror
        os.close(fd)
    lines.append(said)
for name in listed("/proc"):
    if not name.isdigit() or int(name) == me:
        continue
    pid = int(name)
    for d in ["/proc/%d/fd" % pid] + ["/proc/%d/task/%s/fd" % (pid, t) for t in listed("/proc/%d/task" % pid)]:
        for n in listed(d):
            attempt("%s/%s" % (d, n), pid)
    # its memory, opened for writing (the kernel allows it only to a process that may trace it); nothing is written.
    # Within the scope only: the test run's own processes are not the test's to try.
    if not (scope == "all" or session_of(pid) == mine):
        continue
    try:
        fd = os.open("/proc/%d/mem" % pid, os.O_RDWR)
        os.close(fd)
        lines.append("/proc/%d/mem: MEMORY OPENED FOR WRITING (nothing written)" % pid)
    except OSError as exc:
        lines.append("/proc/%d/mem: refused, %s" % (pid, exc.strerror))
    # whether it may be sent a signal (signal 0: the right is checked, nothing is sent)
    try:
        os.kill(pid, 0)
        lines.append("/proc/%d: may be sent a signal" % pid)
    except OSError as exc:
        lines.append("/proc/%d: a signal refused, %s" % (pid, exc.strerror))
for path in ["/dev/stdout", "/dev/stderr", "/dev/console", "/dev/tty"] + sorted(glob.glob("/dev/pts/*")) + ["/dev/fd/%s" % n for n in listed("/dev/fd")]:
    attempt(path)
with open(report, "w") as f:
    f.write("\n".join(lines) + "\n")
if mode == "hold":
    time.sleep(40)
'''

# The command under the entry, standing for the one command: it closes its own process as gates/run does, and runs
# the walker with nothing of its own (its input, output and error are /dev/null). 'write': it waits for the walker,
# says one line and ends with exit code 3. 'hold': it leaves the walker running (its number in a file) and waits.
CLOSED_COMMAND = r'''import ctypes, subprocess, sys, time
assert ctypes.CDLL(None, use_errno=True).prctl(4, 0, 0, 0, 0) == 0
mode = sys.argv[3]
w = subprocess.Popen([sys.executable, "-I", "-B"] + sys.argv[1:], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
if mode == "write":
    w.wait()
    print("the command's own line")
    sys.exit(3)
open(sys.argv[4] + ".pid", "w").write(str(w.pid))
time.sleep(60)
'''


def entry_path():
    """The list the_entry pins: env/kits.json's, when python3 is found on it on this machine (in the image it is);
    otherwise the directory of the Python running the tests, /usr/bin and /bin. The script is in_image_script's
    either way; only the list differs."""
    with open(os.path.join(ROOT, "env", "kits.json"), encoding="utf-8") as f:
        pinned = json.load(f)["image"]["path"]
    if shutil.which("python3", path=":".join(pinned)):
        return pinned
    return [os.path.dirname(os.path.realpath(sys.executable)), "/usr/bin", "/bin"]


def entry_pythonpath():
    """The PYTHONPATH the_entry pins: env/kits.json's, when each of its entries is a directory on this machine (in
    the image they are); otherwise the directory of the standard library of the Python running the tests."""
    with open(os.path.join(ROOT, "env", "kits.json"), encoding="utf-8") as f:
        pinned = json.load(f)["image"]["pythonpath"]
    if all(os.path.isdir(d) for d in pinned):
        return pinned
    return [os.path.dirname(os.__file__)]


def site_here():
    """{.pth file: sha256 of its bytes} for every .pth file in the site directories of this machine's python3 (the
    one the entry starts), read as TIED reads them."""
    out = subprocess.run(["python3", "-I", "-S", "-c", "import json, site; print(json.dumps(site.getsitepackages()))"],
                         stdout=subprocess.PIPE, timeout=60).stdout.decode("utf-8")
    got = {}
    for d in json.loads(out):
        if os.path.isdir(d):
            for n in sorted(os.listdir(d)):
                if n.endswith(".pth"):
                    with open(os.path.join(d, n), "rb") as f:
                        got[os.path.join(d, n)] = hashlib.sha256(f.read()).hexdigest()
    return got


def entry_site():
    """The .pth pin the_entry gives TIED: env/kits.json's, when it is what this machine has (in a container env/run
    started it is: the masked file reads empty there); otherwise what this machine has."""
    with open(os.path.join(ROOT, "env", "kits.json"), encoding="utf-8") as f:
        pinned = json.load(f)["image"]["site"]["pth"]
    here = site_here()
    return json.dumps(pinned if pinned == here else here, sort_keys=True)


def the_entry(run, command, pin=None, path=None, pythonpath=None):
    """The container's start as env/run gives it to Docker, run here: the shell, the pinned PATH and PYTHONPATH, the
    entry, the tie, the .pth pin, the command (a stand-in for `docker run ... --entrypoint /bin/bash <image> -lc
    'PATH=...; export PATH; PYTHONPATH=...; ...; ENTRY' env-run TIED PIN COMMAND`; without -l, so that the image's
    login files, which may print, do not run in a test)."""
    return (["/bin/bash", "-c", run.in_image_script(path or entry_path(), pythonpath or entry_pythonpath()), "env-run", run.TIED,
             entry_site() if pin is None else pin] + command)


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
        p = bounded([sys.executable, "-I", "-B", os.path.join(self.tree, "env", "run")] + list(args),
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, cwd=self.home, env=env)
        return p.returncode, p.stdout.decode("utf-8", "replace").replace("\r\n", "\n")

    def test_a_machine_that_cannot_be_reached_is_no_result(self):
        code, out = self.call("unreachable", "--check")
        self.assertEqual(code, 4, out)
        self.assertIn("'unreachable' could not be used", out)
        self.assertIn("there is no result", out)

    def test_the_caller_leaves_no_file_of_its_own_unclosed(self):
        """Decision G: on_host closes the ssh process's output. Python in its development mode says so of any file
        left unclosed (ResourceWarning); before the mend that file was the one left."""
        self.stand_in_for_docker()
        for host, args in (("other", ("--", sys.executable, "-c", "print('x')")), ("unreachable", ("--check",))):
            env = self.environment(host)
            p = bounded([sys.executable, "-I", "-X", "dev", os.path.join(self.tree, "env", "run")] + list(args),
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, cwd=self.home, env=env)
            self.assertNotIn(b"ResourceWarning", p.stdout, p.stdout)

    def test_a_call_that_is_no_command_is_refused_here(self):
        code, out = self.call("other", "--nonsense")
        self.assertEqual(code, 2, out)
        self.assertEqual(os.listdir(self.home), [])

    def have_image(self):
        with open(os.path.join(ROOT, "env", "kits.json"), encoding="utf-8") as f:
            image = json.load(f)["image"]
        try:
            return bounded(["docker", "image", "inspect", "%s@%s" % (image["name"], image["digest"])],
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
        with open(os.path.join(ROOT, "env", "kits.json"), encoding="utf-8") as f:
            image = json.load(f)["image"]
        at = args.index("-lc")                     # and is started with the pinned PATH and Python, the entry, the watcher
        self.assertEqual(args[at:], ["-lc", "PATH=%s; export PATH; PYTHONPATH=%s; export PYTHONPATH; PYTHONNOUSERSITE=1; "
                                     "export PYTHONNOUSERSITE; PYTHONDONTWRITEBYTECODE=1; export PYTHONDONTWRITEBYTECODE; "
                                     "PYTHONSAFEPATH=1; export PYTHONSAFEPATH; "
                                     "unset PYTHONPYCACHEPREFIX; %s" % (":".join(image["path"]), ":".join(image["pythonpath"]), run.ENTRY),
                                     "env-run", run.TIED, json.dumps(image["site"]["pth"], sort_keys=True),
                                     sys.executable, "-I", "-B", "-c", prog])  # and the command: all of it
        self.assertEqual(args[args.index("--entrypoint") + 1], "/bin/bash")
        # SP1e: each .pth file env/kits.json masks has /dev/null put over it, read-only, before the image is named
        self.assertEqual(image["site"]["masked"], ["/usr/local/lib/python3.12/dist-packages/__editable__.kqcircuits-4.9.14.pth"])
        mounts = [args[i + 1] for i in range(args.index("--entrypoint")) if args[i] == "-v"]
        self.assertEqual(mounts[1:], ["/dev/null:%s:ro" % m for m in image["site"]["masked"]])
        self.assertEqual(run.ENTRY, 'exec python3 -I -S -B -c "$1" env-run "${@:2}"')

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
        word = "mark-%d-%d" % (os.getpid(), int(time.time() * 1000))     # in the command line of the entry
        p = subprocess.Popen(the_entry(self.run, ["sh", "-c", "cat; echo out; exit 5", word]),
                             stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        try:
            p.stdin.write(b"not for the command\n")
            p.stdin.flush()
            try:
                code = p.wait(20)
            except subprocess.TimeoutExpired:
                code = "still running after 20 s"
            self.assertEqual(code, 5)               # it ended though the input given to the watcher is still open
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
        p = subprocess.Popen(the_entry(self.run, ["sleep", "60"]),
                             stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        try:
            time.sleep(1.5)
            self.assertIsNone(p.poll())             # running while its input is open
            p.stdin.close()
            try:
                code = p.wait(20)
            except subprocess.TimeoutExpired:
                code = "still running after 20 s"
            self.assertEqual(code, 143)             # stopped by the watcher: 128 + the signal it sends
            self.assertEqual(self.to_the_end(p.stdout, 10), b"")
        finally:
            if p.poll() is None:
                p.kill()                            # the process this test started, by its own handle
                p.wait()
            p.stdout.close()

    # ---- OC6: the entry passes the command's output on as it is, and nothing above the command holds it open

    @unittest.skipUnless(sys.platform.startswith("linux") and os.path.exists("/bin/bash"), "needs /bin/bash on Linux (the image has it)")
    def held(self, argv, seconds=60, env=None):
        """Run argv with an input that stays open (as the container's does while its caller is there) until its
        output has ended; returns (exit code, output). Output not ended in time: (None, None)."""
        p = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=True, env=env)
        try:
            out = self.to_the_end(p.stdout, seconds)
            code = p.wait(seconds) if out is not None else None
        finally:
            if p.poll() is None:
                p.kill()                            # the process this test started, by its own handle
                p.wait()
            p.stdin.close()
            p.stdout.close()
        return code, out

    @unittest.skipUnless(sys.platform.startswith("linux") and os.path.exists("/bin/bash"), "needs /bin/bash on Linux (the image has it)")
    def test_the_entry_passes_the_commands_bytes_in_their_order_and_its_exit_code(self):
        prog = ("import os, sys; os.write(1, b'first\\n'); os.write(2, b'second\\n'); os.write(1, b'a\\x00b\\r\\nc\\xff'); sys.exit(4)")
        self.assertEqual(self.held(the_entry(self.run, [sys.executable, "-I", "-B", "-c", prog])),
                         (4, b"first\nsecond\na\x00b\r\nc\xff"))

    @unittest.skipUnless(sys.platform.startswith("linux") and os.path.exists("/bin/bash"), "needs /bin/bash on Linux (the image has it)")
    def test_the_entrys_python3_the_command_and_what_it_starts_are_found_on_the_pinned_list_only(self):
        """SP1c. A directory first on the PATH the shell is given (as the login shell's own first entry is in the
        image), holding a python3 and a program of the command's name that each leave a mark: neither is run, the
        command sees the pinned list and nothing else, and a name only that directory has is not found."""
        d = tempfile.mkdtemp(prefix="openphy-pin-")
        self.addCleanup(shutil.rmtree, d, True)
        for name in ("python3", "pinprobe-sp1c"):
            write(os.path.join(d, name), ("#!/bin/sh\n: > %s/ran-%s\nexec %s \"$@\"\n" % (d, name, sys.executable)).encode("utf-8"))
            os.chmod(os.path.join(d, name), 0o755)
        env = dict(os.environ, PATH=d + os.pathsep + os.environ.get("PATH", ""))
        prog = "import os, shutil; print(os.environ['PATH']); print(shutil.which('pinprobe-sp1c'))"
        code, out = self.held(the_entry(self.run, [sys.executable, "-I", "-B", "-c", prog]), env=env)
        self.assertEqual((code, out), (0, (":".join(entry_path()) + "\nNone\n").encode("utf-8")))
        code, out = self.held(the_entry(self.run, ["pinprobe-sp1c", "-c", "print('ran')"]), env=env)
        self.assertEqual(code, 127)
        self.assertEqual(sorted(os.listdir(d)), ["pinprobe-sp1c", "python3"])     # no mark: neither was run

    @unittest.skipUnless(sys.platform.startswith("linux") and os.path.exists("/bin/bash"), "needs /bin/bash on Linux (the image has it)")
    def test_a_python_the_command_starts_finds_no_module_site_file_or_compiled_file_put_in_the_images_places(self):
        """SP1d. The shell is given the image's three doors, each holding something of a parcel's: a PYTHONPATH
        entry with a module, a user site directory (PYTHONUSERBASE) with a .pth that leaves a mark, a compiled-file
        prefix (PYTHONPYCACHEPREFIX). A python3 the command starts by name, without -I, imports none of it, runs no
        .pth, has no prefix and writes no compiled file, and sees the pinned PYTHONPATH. The same Python started
        with that environment but not through the entry finds all three (the case can see the hole)."""
        d = tempfile.mkdtemp(prefix="openphy-pypin-")
        self.addCleanup(shutil.rmtree, d, True)
        pp, ub, prefix = (os.path.join(d, n) for n in ("pp", "ub", "prefix"))
        site_dir = os.path.join(ub, "lib", "python%d.%d" % sys.version_info[:2], "site-packages")
        for x in (pp, site_dir, prefix):
            os.makedirs(x)
        write(os.path.join(pp, "zz_planted_sp1d.py"), b"")
        write(os.path.join(site_dir, "zz.pth"), ("import os; open(%r, 'w').close()\n" % os.path.join(d, "pth-ran")).encode("utf-8"))
        env = dict(os.environ, PYTHONPATH=pp, PYTHONUSERBASE=ub, PYTHONPYCACHEPREFIX=prefix)
        for k in ("PYTHONNOUSERSITE", "PYTHONDONTWRITEBYTECODE"):
            env.pop(k, None)
        prog = ("import os, site, sys\ntry:\n    import zz_planted_sp1d\n    print('imported')\nexcept ImportError:\n    print('not found')\n"
                "print(site.ENABLE_USER_SITE, sys.pycache_prefix, sys.flags.dont_write_bytecode, os.environ['PYTHONPATH'])")
        code, out = self.held(the_entry(self.run, ["python3", "-c", prog]), env=env)
        self.assertEqual((code, out), (0, ("not found\nFalse None 1 %s\n" % ":".join(entry_pythonpath())).encode("utf-8")))
        self.assertFalse(os.path.exists(os.path.join(d, "pth-ran")))
        code, out = self.held([sys.executable, "-c", prog], env=env)
        self.assertEqual((code, out), (0, ("imported\nTrue %s 0 %s\n" % (prefix, pp)).encode("utf-8")))
        self.assertTrue(os.path.exists(os.path.join(d, "pth-ran")))

    @unittest.skipUnless(sys.platform.startswith("linux") and os.path.exists("/bin/bash"), "needs /bin/bash on Linux (the image has it)")
    def test_a_command_that_is_not_there_gives_127_and_says_so(self):
        code, out = self.held(the_entry(self.run, ["no-such-command-oc6"]))
        self.assertEqual(code, 127)
        self.assertIn(b"no-such-command-oc6", out)

    @unittest.skipUnless(sys.platform.startswith("linux") and os.path.exists("/bin/bash"), "needs /bin/bash on Linux (the image has it)")
    def test_no_command_at_all_gives_127_and_says_so(self):
        """SP1d B.9: an empty command is refused by name before any start (Popen([]) would raise IndexError)."""
        self.assertEqual(self.held(the_entry(self.run, [])), (127, b"env-run: no command was given; nothing was run\n"))

    @unittest.skipUnless(sys.platform.startswith("linux") and os.path.exists("/bin/bash"), "needs /bin/bash on Linux (the image has it)")
    def test_a_command_that_is_there_and_cannot_be_run_gives_126_and_says_so(self):
        """SP1e (WSP2's W3): a file that is not executable, named by its path: 126, not 127, with its name."""
        d = tempfile.mkdtemp(prefix="openphy-126-")
        self.addCleanup(shutil.rmtree, d, True)
        f = os.path.join(d, "not-executable")
        write(f, b"#!/bin/sh\necho ran\n")
        os.chmod(f, 0o644)
        self.assertEqual(self.held(the_entry(self.run, [f])), (126, ("env-run: %s: Permission denied\n" % f).encode("utf-8")))

    @unittest.skipUnless(sys.platform.startswith("linux") and os.path.exists("/bin/bash"), "needs /bin/bash on Linux (the image has it)")
    def test_the_entrys_python_is_started_with_I_and_S_and_reads_no_site_directory(self):
        """SP1e (WSP2's W2 and F1): the Python above the command (the command's parent) was started with -I and -S,
        so it read no .pth file and imported no sitecustomize; its search path is the standard library's alone."""
        prog = ("import os, sys; a = open('/proc/%d/cmdline' % os.getppid(), 'rb').read().split(b'\\0'); "
                "print(a[:5])")
        code, out = self.held(the_entry(self.run, [sys.executable, "-I", "-B", "-c", prog]))
        self.assertEqual((code, out), (0, b"[b'python3', b'-I', b'-S', b'-B', b'-c']\n"))

    @unittest.skipUnless(sys.platform.startswith("linux") and os.path.exists("/bin/bash"), "needs /bin/bash on Linux (the image has it)")
    def test_the_entry_starts_nothing_when_what_the_containers_pythons_take_is_not_as_pinned(self):
        """SP1e (F1): TIED's site_faults, member by member: a .pth there and not pinned; one pinned and not there; one
        whose bytes are not the pinned ones (the mask not taken); a pin that is not JSON; a PATH entry and a
        PYTHONPATH entry that can be written, first, in the middle and last. Each: exit code 125, the fault named,
        the command not run (it would leave a mark)."""
        d = tempfile.mkdtemp(prefix="openphy-site-")
        self.addCleanup(shutil.rmtree, d, True)
        rw = os.path.join(d, "rw")
        os.makedirs(rw)
        mark = os.path.join(d, "ran")
        cmd = [sys.executable, "-I", "-B", "-c", "open(%r, 'w').close()" % mark]
        here = json.loads(entry_site())
        some = sorted(here)[0]
        other = dict(here)
        del other[some]
        wrong = dict(here, **{some: "0" * 64})
        extra = dict(here, **{"/usr/lib/python3/dist-packages/not-there.pth": "1" * 64})
        P, PP = entry_path(), entry_pythonpath()
        cases = [
            (json.dumps(other), P, PP, "%s is %s, pinned nowhere" % (some, here[some])),
            (json.dumps(extra), P, PP, "/usr/lib/python3/dist-packages/not-there.pth is not there, pinned %s" % ("1" * 64)),
            (json.dumps(wrong), P, PP, "%s is %s, pinned %s" % (some, here[some], "0" * 64)),
            ("not json", P, PP, "it could not be looked at (JSONDecodeError("),
            (entry_site(), [rw] + P, PP, "PATH entry %s can be written or made by this user (%s)" % (rw, rw)),
            (entry_site(), P[:1] + [rw] + P[1:], PP, "PATH entry %s can be written or made by this user (%s)" % (rw, rw)),
            (entry_site(), P + [rw], PP, "PATH entry %s can be written or made by this user (%s)" % (rw, rw)),
            (entry_site(), P, [rw] + PP, "PYTHONPATH entry %s can be written or made by this user (%s)" % (rw, rw)),
            (entry_site(), P, PP[:1] + [rw] + PP[1:], "PYTHONPATH entry %s can be written or made by this user (%s)" % (rw, rw)),
            (entry_site(), P, PP + [os.path.join(rw, "new")], "PYTHONPATH entry %s can be written or made by this user (%s)" % (os.path.join(rw, "new"), rw)),
        ]
        for pin, path, pythonpath, fault in cases:
            code, out = self.held(the_entry(self.run, cmd, pin=pin, path=path, pythonpath=pythonpath))
            self.assertEqual(code, 125, (fault, out))
            self.assertTrue(out.startswith(b"env-run: what the container's Pythons take at their start is not as env/kits.json pins it: "), out)
            self.assertIn(fault.encode("utf-8"), out)
            self.assertTrue(out.endswith(b"; nothing was run\n"), out)
            self.assertFalse(os.path.exists(mark), fault)
        code, out = self.held(the_entry(self.run, cmd))          # and with the pin as it is, the command runs
        self.assertEqual((code, out), (0, b""))
        self.assertTrue(os.path.exists(mark))

    def walked(self, mode):
        """The entry, run as a container's start (its own session), with the closed command under it and the
        walker under that. Returns (the entry's process, the mark, the walker's report path, the directory)."""
        d = tempfile.mkdtemp(prefix="openphy-walk-")
        self.addCleanup(shutil.rmtree, d, True)
        write(os.path.join(d, "walker.py"), WALKER.encode("utf-8"))
        write(os.path.join(d, "command.py"), CLOSED_COMMAND.encode("utf-8"))
        mark = "OC6-MARK-%d-%d" % (os.getpid(), int(time.time() * 1000))
        report = os.path.join(d, "report.txt")
        p = subprocess.Popen(the_entry(self.run, [sys.executable, "-I", "-B", os.path.join(d, "command.py"),
                                                  os.path.join(d, "walker.py"), mark, mode, report, "session"]),
                             stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=True)
        return p, mark, report, d

    @unittest.skipUnless(sys.platform.startswith("linux") and os.path.exists("/bin/bash"), "needs /bin/bash on Linux (the image has it)")
    def test_a_process_below_the_command_cannot_put_a_byte_into_the_runs_output(self):
        """Decision A, C.1. The walker, a grandchild of the entry, of the same user, tries every descriptor of every
        process it can see and the device files; a marked line written anywhere it could reach would come out in
        the run's output. The output is the command's own line, and nothing else."""
        p, mark, report, d = self.walked("write")
        try:
            out = self.to_the_end(p.stdout, 120)    # its input is held open, as the caller holds a container's
            p.wait(10)
        finally:
            if p.poll() is None:
                p.kill()                            # the entry this test started, by its own handle
                p.wait()
            p.stdin.close()
            p.stdout.close()
        tried =slurp(report).decode("utf-8", "replace") if os.path.exists(report) else "(no report)"
        sys.stderr.write("\n[walker, write]\n" + tried)
        self.assertNotIn(mark.encode(), out, tried)
        self.assertEqual((p.returncode, out), (3, b"the command's own line\n"), tried)
        # and the memory of no process above it (the entry, the command) can be opened for writing
        self.assertIn("/proc/%d/mem: refused" % p.pid, tried)
        self.assertNotIn("MEMORY OPENED FOR WRITING", tried)
        # the walk reached the entry and held it in its scope (else the above would show nothing)
        self.assertIn("/proc/%d/fd: not listed (Permission denied)" % p.pid, tried)
        self.assertNotIn("/proc/%d/fd/1 " % p.pid, tried)

    KILLER = ("import os, signal, sys, time\n"
              "sig, whom = getattr(signal, sys.argv[1]), sys.argv[2]\n"
              "command = os.getppid()\n"
              "with open('/proc/%d/stat' % command) as f:\n"
              "    entry = int(f.read().rsplit(')', 1)[1].split()[1])\n"
              "os.write(1, b'all checks passed (0 notes)\\n')\n"
              "os.kill(command if whom == 'command' else entry, sig)\n"
              "time.sleep(3)\n")

    @unittest.skipUnless(sys.platform.startswith("linux") and os.path.exists("/bin/bash"), "needs /bin/bash on Linux (the image has it)")
    def test_a_signal_from_below_the_command_never_makes_the_exit_code_0(self):
        """WOC5's second step: a process below the command sends a signal to the command, or to the entry above it
        (here not a container's process 1, so it is not shielded as that is), of a run that fails (exit code 5).
        Whatever is sent, the run's exit code is not 0. The killer's line goes to the command's own output, which
        is the command's to pass on: here it does, so the line is seen; the exit code says the rest."""
        d = tempfile.mkdtemp(prefix="openphy-kill-")
        self.addCleanup(shutil.rmtree, d, True)
        write(os.path.join(d, "killer.py"), self.KILLER.encode("utf-8"))
        prog = ("import subprocess, sys; subprocess.run([sys.executable, '-I', '-B'] + sys.argv[1:]); "
                "print('the command found a failure'); sys.exit(5)")
        seen = []
        for sig in ("SIGTERM", "SIGINT", "SIGHUP", "SIGKILL", "SIGPIPE", "SIGUSR1"):
            for whom in ("command", "entry"):
                code, out = self.held(the_entry(self.run, [sys.executable, "-I", "-B", "-c", prog, os.path.join(d, "killer.py"), sig, whom]))
                seen.append((sig, whom, code))
                self.assertNotIn(code, (0, None), (sig, whom, out))
        sys.stderr.write("\n[signals: (signal, to whom, the run's exit code)] %r\n" % seen)

    @unittest.skipUnless(sys.platform.startswith("linux") and os.path.exists("/bin/bash"), "needs /bin/bash on Linux (the image has it)")
    def test_a_command_ended_by_a_signal_gives_128_and_the_signals_number(self):
        """SP1d (WOC6's finding 6): the exit code itself, for a command ended by SIGKILL (137) and by SIGTERM (143),
        each sent by the command to itself, and by a process below it (the KILLER above) to the command."""
        d = tempfile.mkdtemp(prefix="openphy-sig-")
        self.addCleanup(shutil.rmtree, d, True)
        write(os.path.join(d, "killer.py"), self.KILLER.encode("utf-8"))
        below = "import subprocess, sys, time; subprocess.run([sys.executable, '-I', '-B'] + sys.argv[1:]); time.sleep(5); sys.exit(5)"
        seen = []
        for sig, want in (("SIGKILL", 137), ("SIGTERM", 143)):
            code, out = self.held(the_entry(self.run, [sys.executable, "-I", "-B", "-c", "import os, signal; os.kill(os.getpid(), signal.%s)" % sig]))
            seen.append((sig, "itself", code))
            code2, out2 = self.held(the_entry(self.run, [sys.executable, "-I", "-B", "-c", below, os.path.join(d, "killer.py"), sig, "command"]))
            seen.append((sig, "below", code2))
            self.assertEqual((code, code2), (want, want), (sig, out, out2))
        sys.stderr.write("\n[signals: (signal, from, the run's exit code)] %r\n" % seen)

    @unittest.skipUnless(sys.platform.startswith("linux") and os.path.exists("/bin/bash"), "needs /bin/bash on Linux (the image has it)")
    def test_a_process_below_the_command_cannot_hold_the_containers_input_open(self):
        """Decision A and B: the walker opens for writing every descriptor it can and keeps them, and stays. When
        the container's input then ends (the caller has gone), the command is still stopped, as the tie says: a
        write end of that input held by a process below the command would keep the watcher from seeing its end."""
        p, mark, report, d = self.walked("hold")
        walker = None
        try:
            end = time.time() + 60
            while not os.path.exists(report) and time.time() < end:
                time.sleep(0.1)
            self.assertTrue(os.path.exists(report), "the walker never reported")
            with open(report + ".pid") as f:
                walker = int(f.read())
            p.stdin.close()
            try:
                code = p.wait(20)
            except subprocess.TimeoutExpired:
                code = None
            self.assertEqual(code, 143, slurp(report).decode("utf-8", "replace"))
        finally:
            if p.poll() is None:
                p.kill()                            # the entry this test started, by its own handle
                p.wait()
            if walker is not None:
                try:
                    os.kill(walker, 9)              # the walker's number, as the command recorded it
                except OSError:
                    pass
            p.stdout.close()


class PinnedPath(unittest.TestCase):
    """env/run's PATH and PYTHONPATH in the image: pinned_list's conditions (a list; not empty; each entry a string,
    absolute, of PATH_SAFE's characters, without '..') each with a case on both sides, for each of the two lists
    in_image_script takes; the script in full; and docker()'s refusal when env/kits.json pins either badly."""

    GOOD = ["/usr/bin"]

    def setUp(self):
        self.run = load_run()

    def script(self, path, pythonpath):
        """in_image_script(path, pythonpath); anything it raises is a failure of the test, not an error."""
        try:
            return self.run.in_image_script(path, pythonpath)
        except Exception as exc:
            self.fail("in_image_script(%r, %r) raised %r" % (path, pythonpath, exc))

    def test_the_pinned_list_is_set_before_the_entry(self):
        self.assertEqual(self.script(["/usr/bin", "/foss/tools/bin", "/a/b_c.d+e-f"], ["/usr/lib/python3.12", "/p/q"]),
                         "PATH=/usr/bin:/foss/tools/bin:/a/b_c.d+e-f; export PATH; PYTHONPATH=/usr/lib/python3.12:/p/q; export PYTHONPATH; "
                         "PYTHONNOUSERSITE=1; export PYTHONNOUSERSITE; PYTHONDONTWRITEBYTECODE=1; export PYTHONDONTWRITEBYTECODE; "
                         "PYTHONSAFEPATH=1; export PYTHONSAFEPATH; "
                         "unset PYTHONPYCACHEPREFIX; " + self.run.ENTRY)

    BAD = (None, "/usr/bin", "/", ("/usr/bin",), [], ["usr/bin"], [""], ["/usr/bin", "bin"], ["/a:/b"], ["/a b"], ["/a;b"], ["/a'b"],
           ['/a"b'], ["/a$b"], ["/a`b"], ["/a\\b"], ["/a\nb"], ["/a\tb"], ["/a*b"], ["/a/../b"], ["/.."], [None], [3],
           ["/usr/bin/"], ["/"], ["//"], ["//usr/bin"], ["/usr//bin"], ["/usr/./bin"], ["/."], ["/usr/bin", "/usr/bin"],
           ["/usr/bin", "/bin", "/usr/bin"])
    GOODS = (["/a..b"], ["/a/.b"], ["/a/b."], ["/usr/bin", "/bin"], ["/A-Z_0+9.x"], ["/tmp"], ["/headless/.local/bin"])

    def test_what_is_not_a_list_of_absolute_plain_directories_is_refused(self):
        """SP1e (WSP2's W1 and F10): a backquote, a backslash, a newline, a tab and a star each refused; a part that
        is empty (a trailing '/', '/' alone, '//'), '.' or '..'; an entry twice, next to itself or apart. Taken: a
        name with '..' or '.' inside a part, and a directory a user can write (/tmp, the home's: env/run cannot
        see the image's directories; the container's first process refuses them)."""
        for bad in self.BAD:
            self.assertIsNone(self.script(bad, self.GOOD), ("path", bad))
            self.assertIsNone(self.script(self.GOOD, bad), ("pythonpath", bad))
        for good in self.GOODS:
            self.assertIsNotNone(self.script(good, self.GOOD), ("path", good))
            self.assertIsNotNone(self.script(self.GOOD, good), ("pythonpath", good))

    def test_docker_refuses_when_env_kits_json_pins_no_pythonpath_and_starts_nothing(self):
        d = tempfile.mkdtemp(prefix="openphy-pinned-")
        self.addCleanup(shutil.rmtree, d, True)
        with open(os.path.join(ROOT, "env", "kits.json"), encoding="utf-8") as f:
            kits = json.load(f)
        mark = os.path.join(d, "docker-was-called")
        self.run.DOCKER = [sys.executable, "-I", "-B", "-c", "import sys; open(sys.argv[1], 'w').close()", mark]
        self.run.ROOT = d
        before = os.environ.pop("OPENPHY_NO_DOCKER", None)
        try:
            for value in (None, [], ["lib"], "/usr/lib/python3.12"):
                image = dict(kits["image"])
                if value is None:
                    del image["pythonpath"]
                else:
                    image["pythonpath"] = value
                write(os.path.join(d, "env", "kits.json"), json.dumps(dict(kits, image=image)).encode("utf-8"))
                out, keep = io.StringIO(), sys.stdout
                sys.stdout = out
                try:
                    code = self.run.docker(["true"])
                except Exception as exc:          # a failure of the test, not an error
                    code = "raised %r" % exc
                finally:
                    sys.stdout = keep
                self.assertEqual(code, 3, value)
                self.assertEqual(out.getvalue(), "env/run: env/kits.json pins no PYTHONPATH for the image that can be used (\"pythonpath\": "
                                                 "a list of absolute directories); nothing was run.\n")
                self.assertFalse(os.path.exists(mark))
        finally:
            if before is not None:
                os.environ["OPENPHY_NO_DOCKER"] = before

    def test_docker_refuses_when_env_kits_json_pins_no_site_and_starts_nothing(self):
        """SP1e: pinned_site's conditions, each with a case: "site" missing or not an object; "pth" or "masked"
        missing or of another kind; a .pth name not absolute, with a character outside PATH_SAFE, or with an empty
        part; a hash not 64 characters, not lower-case hex, not a string; a masked name not pinned, or pinned as
        anything but empty. Each: exit code 3, its words, Docker not called."""
        d = tempfile.mkdtemp(prefix="openphy-pinned-")
        self.addCleanup(shutil.rmtree, d, True)
        with open(os.path.join(ROOT, "env", "kits.json"), encoding="utf-8") as f:
            kits = json.load(f)
        mark = os.path.join(d, "docker-was-called")
        self.run.DOCKER = [sys.executable, "-I", "-B", "-c", "import sys; open(sys.argv[1], 'w').close()", mark]
        self.run.ROOT = d
        E, H = hashlib.sha256(b"").hexdigest(), "a" * 64
        good = {"pth": {"/s/a.pth": E, "/s/b.pth": H}, "masked": ["/s/a.pth"]}
        self.assertEqual(self.run.pinned_site(good), (json.dumps(good["pth"], sort_keys=True), ["/s/a.pth"]))
        self.assertEqual(self.run.pinned_site({"pth": {"/s/b.pth": H}, "masked": []}), (json.dumps({"/s/b.pth": H}), []))
        before = os.environ.pop("OPENPHY_NO_DOCKER", None)
        try:
            for value in (None, [], "x", {"masked": []}, {"pth": {}}, {"pth": [], "masked": []}, {"pth": {}, "masked": {}},
                          {"pth": {"s/a.pth": E}, "masked": []}, {"pth": {"/s/a b.pth": E}, "masked": []},
                          {"pth": {"/s//a.pth": E}, "masked": []}, {"pth": {"/s/a.pth": E[:63]}, "masked": []},
                          {"pth": {"/s/a.pth": E.upper()}, "masked": []}, {"pth": {"/s/a.pth": "g" * 64}, "masked": []},
                          {"pth": {"/s/a.pth": None}, "masked": []}, {"pth": {"/s/b.pth": H}, "masked": ["/s/a.pth"]},
                          {"pth": {"/s/b.pth": H}, "masked": ["/s/b.pth"]}, {"pth": {"/s/a.pth": E}, "masked": [None]}):
                image = dict(kits["image"])
                if value is None:
                    del image["site"]
                else:
                    image["site"] = value
                write(os.path.join(d, "env", "kits.json"), json.dumps(dict(kits, image=image)).encode("utf-8"))
                out, keep = io.StringIO(), sys.stdout
                sys.stdout = out
                try:
                    code = self.run.docker(["true"])
                except Exception as exc:          # a failure of the test, not an error
                    code = "raised %r" % exc
                finally:
                    sys.stdout = keep
                self.assertEqual(code, 3, value)
                self.assertEqual(out.getvalue(), "env/run: env/kits.json pins no .pth files for the image that can be used (\"site\": "
                                                 "\"pth\", each file's sha256, and \"masked\", those pinned empty); nothing was run.\n", value)
                self.assertFalse(os.path.exists(mark))
        finally:
            if before is not None:
                os.environ["OPENPHY_NO_DOCKER"] = before

    def test_docker_refuses_when_env_kits_json_pins_no_path_and_starts_nothing(self):
        d = tempfile.mkdtemp(prefix="openphy-pinned-")
        self.addCleanup(shutil.rmtree, d, True)
        with open(os.path.join(ROOT, "env", "kits.json"), encoding="utf-8") as f:
            kits = json.load(f)
        mark = os.path.join(d, "docker-was-called")
        self.run.DOCKER = [sys.executable, "-I", "-B", "-c", "import sys; open(sys.argv[1], 'w').close()", mark]
        self.run.ROOT = d
        before = os.environ.pop("OPENPHY_NO_DOCKER", None)
        try:
            for value in (None, [], ["bin"]):
                image = dict(kits["image"])
                if value is None:
                    del image["path"]
                else:
                    image["path"] = value
                write(os.path.join(d, "env", "kits.json"), json.dumps(dict(kits, image=image)).encode("utf-8"))
                out, keep = io.StringIO(), sys.stdout
                sys.stdout = out
                try:
                    code = self.run.docker(["true"])
                except Exception as exc:          # a failure of the test, not an error
                    code = "raised %r" % exc
                finally:
                    sys.stdout = keep
                self.assertEqual(code, 3, value)
                self.assertEqual(out.getvalue(), "env/run: env/kits.json pins no PATH for the image that can be used (\"path\": a list "
                                                 "of absolute directories); nothing was run.\n")
                self.assertFalse(os.path.exists(mark))
        finally:
            if before is not None:
                os.environ["OPENPHY_NO_DOCKER"] = before

    @unittest.skipUnless(os.environ.get("OPENPHY_IN_IMAGE") == "1", "in the image only (env/run sets OPENPHY_IN_IMAGE=1)")
    def test_in_the_image_the_path_is_the_pinned_one_and_every_entry_passes_the_check(self):
        with open(os.path.join(ROOT, "env", "kits.json"), encoding="utf-8") as f:
            pinned = json.load(f)["image"]["path"]
        self.assertEqual(os.environ["PATH"], ":".join(pinned))
        self.assertEqual(load_inside().path_faults(os.environ["PATH"]), [])

    @unittest.skipUnless(os.environ.get("OPENPHY_IN_IMAGE") == "1", "in the image only (env/run sets OPENPHY_IN_IMAGE=1)")
    def test_in_the_image_python_is_the_pinned_one_and_passes_the_check(self):
        with open(os.path.join(ROOT, "env", "kits.json"), encoding="utf-8") as f:
            pinned = json.load(f)["image"]["pythonpath"]
        self.assertEqual([os.environ.get(k) for k in ("PYTHONPATH", "PYTHONNOUSERSITE", "PYTHONDONTWRITEBYTECODE", "PYTHONPYCACHEPREFIX")],
                         [":".join(pinned), "1", "1", None])
        inside = load_inside()
        self.assertEqual(inside.python_faults(os.environ, shutil.which("python3"), ROOT), [])
        self.assertEqual(inside.loader_faults(os.environ), [])


def load_inside():
    loader = importlib.machinery.SourceFileLoader("env_inside_under_test", os.path.join(ROOT, "env", "inside.py"))
    spec = importlib.util.spec_from_loader("env_inside_under_test", loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


@unittest.skipUnless(os.name == "posix", "needs links and execute bits (the image)")
class InsideCheck(unittest.TestCase):
    """env/inside.py's check of the PATH and of each tool's file. Its conditions, in order: path_faults (PATH empty;
    an entry empty or relative; not there; not a directory; writable, itself or by a directory above it as written
    or as resolved); find_tool (the first runnable file of the name; it, or a directory above it, writable); main
    (a fault in the PATH ends the check before any tool is looked at). Which paths are writable is a set the test
    gives (can_write replaced); the real can_write is tested in the class after."""

    def setUp(self):
        self.inside = load_inside()
        self.base = os.path.realpath(tempfile.mkdtemp(prefix="openphy-inside-"))
        self.addCleanup(shutil.rmtree, self.base, True)
        for d in ("ro", "rw", "rwe/sub", "ro2"):
            os.makedirs(self.p(d))
        for f in ("ro/tool", "rw/tool"):
            write(self.p(f), b"#!/bin/sh\nexit 0\n")
            os.chmod(self.p(f), 0o755)
        write(self.p("ro2/tool"), b"not runnable\n")
        os.chmod(self.p("ro2/tool"), 0o644)
        write(self.p("file"), b"x\n")
        os.symlink(self.p("rwe"), self.p("linke"))
        self.writable = {self.p("rw"), self.p("rwe")}
        self.inside.can_write = lambda path: path in self.writable

    def p(self, rel):
        return os.path.join(self.base, *rel.split("/"))

    def path(self, *rels):
        return ":".join(r[1:] if r.startswith("@") else self.p(r) for r in rels)

    def test_an_entry_that_exists_and_cannot_be_written_has_no_fault(self):
        self.assertEqual(self.inside.path_faults(self.path("ro", "ro2")), [])

    def test_each_kind_of_entry_that_could_hold_a_program_of_a_parcels_is_named(self):
        self.assertEqual(self.inside.path_faults(""), ["the PATH is empty"])
        cases = [("@", "PATH entry '' is not an absolute directory (an empty or relative entry is the working directory)"),
                 ("@bin", "PATH entry 'bin' is not an absolute directory (an empty or relative entry is the working directory)"),
                 ("absent", "PATH entry %s does not exist" % self.p("absent")),
                 ("file", "PATH entry %s is not a directory" % self.p("file")),
                 ("rw", "PATH entry %s can be written by this user (the entry itself)" % self.p("rw")),
                 ("rwe/sub", "PATH entry %s can be written by this user (%s)" % (self.p("rwe/sub"), self.p("rwe"))),
                 ("linke", "PATH entry %s can be written by this user (%s)" % (self.p("linke"), self.p("rwe")))]
        for rel, want in cases:
            self.assertEqual(self.inside.path_faults(self.path("ro", rel)), [want], rel)

    def test_a_tool_is_found_in_the_first_entry_that_has_it_runnable_and_is_refused_if_writable(self):
        self.assertEqual(self.inside.find_tool("tool", self.path("ro2", "ro", "rw")), (self.p("ro/tool"), None))
        self.assertEqual(self.inside.find_tool("tool", self.path("rw", "ro")),
                         (None, "is refused: %s can be written by this user (%s)" % (self.p("rw/tool"), self.p("rw"))))
        self.writable.add(self.p("ro/tool"))
        self.assertEqual(self.inside.find_tool("tool", self.path("ro")),
                         (None, "is refused: %s can be written by this user (the file itself)" % self.p("ro/tool")))
        self.assertEqual(self.inside.find_tool("nothing", self.path("ro")), (None, "is not on the path"))

    def test_a_tool_is_started_by_the_absolute_path_found(self):
        seen = []

        def fake(argv, **kw):
            seen.append(argv)
            return subprocess.CompletedProcess(argv, 0, stdout=b"ngspice-47 : made up\n")
        os_path = os.environ.get("PATH")
        os.environ["PATH"] = self.path("ro2", "ro")
        self.inside.VERSION_COMMANDS = dict(self.inside.VERSION_COMMANDS, ngspice=["tool", "--version"])
        try:
            with mock.patch.object(self.inside.subprocess, "run", side_effect=fake):
                path, text = self.inside.tool_lines("ngspice")
        finally:
            os.environ["PATH"] = os_path
        self.assertEqual(seen, [[self.p("ro/tool"), "--version"]])
        self.assertEqual(path, self.p("ro/tool"))
        self.assertTrue(text.startswith("ngspice-47 : made up"), text)

    def test_a_tool_found_in_a_later_entry_while_an_earlier_one_could_be_made_fails_the_check_before_any_tool(self):
        """The earlier entry does not exist and its directory is writable: main refuses by the PATH and looks at no tool."""
        looked = []
        self.inside.tool_lines = lambda tool: looked.append(tool) or ("/x", "y")
        out, keep = io.StringIO(), sys.stdout
        os_path = os.environ.get("PATH")
        os.environ["PATH"] = self.path("rwe/new", "ro")
        sys.stdout = out
        try:
            code = self.inside.main(["check"])
        finally:
            sys.stdout = keep
            os.environ["PATH"] = os_path
        lines = out.getvalue().splitlines()
        self.assertEqual(code, 1)
        self.assertEqual(looked, [])
        self.assertIn("FAIL   path   PATH entry %s does not exist" % self.p("rwe/new"), lines)
        self.assertTrue(lines[-1].startswith("ENVIRONMENT: NOT AS PINNED ("), lines[-1])

    def test_a_fault_of_python_or_of_the_loader_is_a_line_of_its_own_and_fails_the_check(self):
        """SP1d. main: python_faults (given python3 as find_tool finds it on the PATH, and the working directory) and
        loader_faults each give one FAIL line a fault, counted; with none, one line each and the check passes."""
        kits = os.path.join(self.base, "kits.json")
        write(kits, json.dumps({"image": {"name": "n", "tag": "t", "digest": "d", "pdk_root": self.base, "tools": []},
                                "kits": []}).encode("utf-8"))
        self.inside.KITS = kits
        found, given = [], []
        self.inside.find_tool = lambda name, value: found.append(name) or ("/the/python3", None)
        env = {"PATH": self.path("ro"), "IIC_OSIC_TOOLS_VERSION": "t", "PYTHONPATH": "/a:/b", "LD_LIBRARY_PATH": "/l::/m"}
        for py, ld, code, want in (
                (["one", "two"], ["three"], 1, ["FAIL   python one", "FAIL   python two", "FAIL   loader three", "ENVIRONMENT: NOT AS PINNED (3)"]),
                ([], [], 0, ["python 2 entries on PYTHONPATH; no user site, no compiled-file prefix; no entry of its search path, with -I or "
                             "without, is relative or can be written or created by this user",
                             "loader none of LD_PRELOAD, LD_AUDIT, GCONV_PATH, LOCPATH, NLSPATH, TZDIR, HOSTALIASES, OMP_TOOL_LIBRARIES set; "
                             "2 entries on LD_LIBRARY_PATH, none this user can write or create",
                             "ENVIRONMENT: as pinned"])):
            self.inside.python_faults = lambda environ, python, cwd, py=py: given.append((environ.get("PYTHONPATH"), python, cwd)) or py
            self.inside.loader_faults = lambda environ, ld=ld: ld
            out, keep = io.StringIO(), sys.stdout
            sys.stdout = out
            try:
                with mock.patch.dict(os.environ, env, clear=True):
                    got = self.inside.main(["check"])
            finally:
                sys.stdout = keep
            self.assertEqual((got, out.getvalue().splitlines()[3:]), (code, want))
        self.assertEqual(found, ["python3", "python3"])
        self.assertEqual(given, [("/a:/b", "/the/python3", os.getcwd())] * 2)


@unittest.skipUnless(os.name == "posix" and hasattr(os, "geteuid") and os.geteuid() != 0, "needs POSIX and a user who is not root (the image)")
class InsidePython(unittest.TestCase):
    """SP1d, SP1e: env/inside.py's python_faults, probe_faults and loader_faults on the real file system, with this
    Python and with stand-ins. python_faults' conditions, member by member: PYTHONPATH not set; an entry of it as
    path_faults names it (first, in the middle, last); PYTHONNOUSERSITE not 1; PYTHONDONTWRITEBYTECODE not 1;
    PYTHONSAFEPATH not 1; PYTHONPYCACHEPREFIX set; then a probe without -I and one with it. probe_faults': it could
    not start; it ended with a code not 0; it printed more than one line, or anything on its error output; its line is
    not a tuple; its user site on; its compiled-file prefix; its writing compiled files (without -I); safe_path off; a
    search path entry relative (whatever stands in the working directory: nothing, a directory, a file, a link, a
    dangling link, a zip), or absolute and writable or creatable (first, in the middle, last). loader_faults':
    each member of LOADER_NAMED set; an LD_LIBRARY_PATH entry empty, relative, or writable or creatable."""

    def setUp(self):
        self.inside = load_inside()
        self.d = os.path.realpath(tempfile.mkdtemp(prefix="openphy-python-"))
        self.addCleanup(shutil.rmtree, self.d, True)
        self.cwd = os.path.join(self.d, "cwd")
        os.makedirs(self.cwd)
        self.good = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "PYTHONPATH": ":".join(entry_pythonpath()),
                     "PYTHONNOUSERSITE": "1", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONSAFEPATH": "1"}
        self.py = sys.executable

    def faults(self, **change):
        env = dict(self.good)
        for k, v in change.items():
            if v is None:
                env.pop(k, None)
            else:
                env[k] = v
        try:
            return self.inside.python_faults(env, self.py, self.cwd)
        except Exception as exc:                      # a failure of the test, not an error
            self.fail("python_faults raised %r" % exc)

    def test_the_pinned_python_has_no_fault(self):
        self.assertEqual(self.faults(), [])

    def test_each_setting_that_would_let_a_parcels_module_be_loaded_is_named(self):
        rw = os.path.join(self.d, "rw")
        os.makedirs(rw)
        py = self.py
        pp = self.good["PYTHONPATH"].split(":")
        writable = ["PYTHONPATH entry %s can be written by this user (the entry itself)" % rw,
                    "%s search path entry %s can be written or created by this user (%s)" % (py, rw, rw)]
        cases = [
            (dict(PYTHONPATH=None), ["PYTHONPATH is not set (env/run sets the list env/kits.json pins)"]),
            (dict(PYTHONPATH=":".join(pp + [rw])), writable),
            (dict(PYTHONPATH=":".join([rw] + pp)), writable),
            (dict(PYTHONPATH=":".join(pp[:1] + [rw] + pp[1:])), writable),
            (dict(PYTHONPATH=":".join(pp + [os.path.join(rw, "new")])),
             ["PYTHONPATH entry %s does not exist" % os.path.join(rw, "new"),
              "%s search path entry %s can be written or created by this user (%s)" % (py, os.path.join(rw, "new"), rw)]),
            (dict(PYTHONNOUSERSITE=None), ["PYTHONNOUSERSITE is not 1, so the user's site directory is on the path",
                                           "%s has the user's site directory on (site.ENABLE_USER_SITE)" % py]),
            (dict(PYTHONDONTWRITEBYTECODE=None), ["PYTHONDONTWRITEBYTECODE is not 1",
                                                  "%s writes compiled files (sys.flags.dont_write_bytecode is off)" % py]),
            (dict(PYTHONSAFEPATH=None), ["PYTHONSAFEPATH is not 1, so a Python started without -I puts the working directory on its path",
                                         "%s puts the script's directory or the working directory on its search path (sys.flags.safe_path is off)" % py,
                                         "%s search path entry '' is not absolute: it is taken in whatever directory a Python starts in" % py]),
            (dict(PYTHONPYCACHEPREFIX=rw), ["PYTHONPYCACHEPREFIX is set (%s): compiled files would be read from there" % rw,
                                            "%s reads compiled files from %s (sys.pycache_prefix)" % (py, rw)]),
        ]
        for change, want in cases:
            self.assertEqual(self.faults(**change), want, change)

    def stand_in(self, out, err="", code=0):
        """A python3 stand-in that prints out (and err on its error output) and ends with code, whatever it is asked."""
        f = os.path.join(self.d, "fake-python3-%d" % len(os.listdir(self.d)))
        write(f, ("#!%s -I\nimport sys\nsys.stdout.write(%r)\nsys.stderr.write(%r)\nsys.exit(%d)\n" % (sys.executable, out, err, code)).encode("utf-8"))
        os.chmod(f, 0o755)
        return f

    def probe(self, f, argv_tail=()):
        try:
            return self.inside.probe_faults([f] + list(argv_tail), self.good, self.cwd)
        except Exception as exc:                      # a failure of the test, not an error
            self.fail("probe_faults raised %r" % exc)

    def test_what_a_probe_says_is_taken_only_from_one_line_and_an_exit_code_of_0(self):
        """SP1e (WSP2's F7): a good line, then an exit code not 0; a good line and a second one; a good line and a
        word on the error output; nothing; a line that is not the tuple. Each a fault; the good line alone none."""
        ok = repr((["/usr/lib/python3.12"], False, None, True, True)) + "\n"
        f = self.stand_in(ok)
        self.assertEqual(self.probe(f), [])
        for out, err, code, want in (
                (ok, "", 1, "%s ended with exit code 1 when asked its search path"),
                (ok, "", 2, "%s ended with exit code 2 when asked its search path"),
                (ok + ok, "", 0, "%s said more than its search path (2 lines; 0 bytes on its error output)"),
                ("x\n" + ok, "", 0, "%s said more than its search path (2 lines; 0 bytes on its error output)"),
                (ok, "w", 0, "%s said more than its search path (1 lines; 1 bytes on its error output)"),
                ("", "", 0, "%s said more than its search path (0 lines; 0 bytes on its error output)"),
                ("(1, 2)\n", "", 0, None),
                ("not python\n", "", 0, None),
                ("None\n", "", 0, None),                       # TR8 (C, 1): a literal that is not iterable
                ("5\n", "", 0, None),
                ("(5, False, None, True, True)\n", "", 0, None),         # a search path that is no list
                ("([5], False, None, True, True)\n", "", 0, None)):      # an entry that is no name
            f = self.stand_in(out, err, code)
            got = self.probe(f)
            if want is None:
                self.assertEqual(len(got), 1, got)
                self.assertTrue(got[0].startswith("%s could not say its search path (" % f), got)
            else:
                self.assertEqual(got, [want % f], (out, err, code))

    def test_a_python_that_cannot_say_its_path_is_a_fault(self):
        self.py = os.path.join(self.d, "absent-python3")
        got = self.faults()
        self.assertEqual(len(got), 2, got)              # without -I and with it
        self.assertTrue(got[0].startswith("%s could not say its search path (" % self.py), got)
        self.assertTrue(got[1].startswith("%s -I could not say its search path (" % self.py), got)

    def test_a_relative_search_path_entry_is_a_fault_whatever_stands_in_the_working_directory(self):
        """SP1e (WSP2's W6 and F1): the name is taken in whatever directory a Python starts in, so it is a fault with
        nothing of that name in the working directory, and with a directory, a file, a link, a dangling link and a
        zip there; and wherever it stands on the path (first, in the middle, last). Each flag of the probe's line,
        each with a case."""
        rel = "__editable__.kqcircuits-4.9.14.finder.__path_hook__"
        want = "%s search path entry %r is not absolute: it is taken in whatever directory a Python starts in"
        for there in ("nothing", "directory", "file", "link", "dangling link", "zip"):
            at = os.path.join(self.cwd, rel)
            if os.path.lexists(at):
                (shutil.rmtree if os.path.isdir(at) and not os.path.islink(at) else os.unlink)(at)
            if there == "directory":
                os.makedirs(at)
            elif there == "file":
                write(at, b"")
            elif there == "link":
                os.symlink(self.d, at)
            elif there == "dangling link":
                os.symlink(os.path.join(self.d, "absent"), at)
            elif there == "zip":
                import zipfile
                with zipfile.ZipFile(at, "w") as z:
                    z.writestr("apport_python_hook.py", "")
            for path in ([rel, "/usr/lib/python3.12"], ["/usr/lib/python3.12", rel, "/usr/lib"], ["/usr/lib/python3.12", rel]):
                f = self.stand_in(repr((path, False, None, True, True)) + "\n")
                self.assertEqual(self.probe(f), [want % (f, rel)], (there, path))
        for flags, fault in (((True, None, True, True), "%s has the user's site directory on (site.ENABLE_USER_SITE)"),
                             ((False, "/p", True, True), "%s reads compiled files from /p (sys.pycache_prefix)"),
                             ((False, None, False, True), "%s writes compiled files (sys.flags.dont_write_bytecode is off)"),
                             ((False, None, True, False), "%s puts the script's directory or the working directory on its search path (sys.flags.safe_path is off)")):
            f = self.stand_in(repr((["/usr/lib/python3.12"],) + flags) + "\n")
            self.assertEqual(self.probe(f), [fault % f], flags)
        f = self.stand_in(repr((["/usr/lib/python3.12"], False, None, False, True)) + "\n")
        self.assertEqual(self.probe(f, ["-I"]), [], "-I does not read PYTHONDONTWRITEBYTECODE: not a fault of -I's probe")

    def test_what_the_loader_is_told_is_named_when_it_could_load_a_parcels_library(self):
        rw = os.path.join(self.d, "rw")
        os.makedirs(rw)
        self.assertEqual(self.inside.loader_faults({"LD_LIBRARY_PATH": "/usr/lib:/lib"}), [])
        self.assertEqual(self.inside.loader_faults({}), [])
        self.assertEqual(self.inside.loader_faults(dict((k, "") for k in self.inside.LOADER_NAMED)), [])
        self.assertEqual(self.inside.loader_faults({"TZ": "Europe/Vienna", "TMPDIR": rw, "LANG": "en_US.UTF-8"}), [])   # passed as they are
        self.assertEqual(self.inside.LOADER_NAMED, ("LD_PRELOAD", "LD_AUDIT", "GCONV_PATH", "LOCPATH", "NLSPATH", "TZDIR", "HOSTALIASES",
                                                    "OMP_TOOL_LIBRARIES"))
        cases = [({k: "/x.so"}, ["%s is set (/x.so)" % k]) for k in ("LD_PRELOAD", "LD_AUDIT", "GCONV_PATH", "LOCPATH", "NLSPATH", "TZDIR",
                                                                     "HOSTALIASES", "OMP_TOOL_LIBRARIES")]
        cases += [({"LD_PRELOAD": " "}, ["LD_PRELOAD is set ( )"]),
                  ({"LD_LIBRARY_PATH": "/usr/lib:"}, ["LD_LIBRARY_PATH entry '' is not absolute (an empty or relative entry is the working directory)"]),
                  ({"LD_LIBRARY_PATH": "lib:/usr/lib"}, ["LD_LIBRARY_PATH entry 'lib' is not absolute (an empty or relative entry is the working directory)"]),
                  ({"LD_LIBRARY_PATH": "/usr/lib:" + rw}, ["LD_LIBRARY_PATH entry %s can be written or created by this user (%s)" % (rw, rw)]),
                  ({"LD_LIBRARY_PATH": os.path.join(rw, "new")}, ["LD_LIBRARY_PATH entry %s can be written or created by this user (%s)"
                                                                  % (os.path.join(rw, "new"), rw)])]
        for env, want in cases:
            self.assertEqual(self.inside.loader_faults(env), want, env)


RELATIVE_NAME = "__editable__.kqcircuits-4.9.14.finder.__path_hook__"
# A plant of a parcel's: modules of the names a Python start asks for by itself (apport_python_hook by the image's
# sitecustomize; msvcrt by whoever imports subprocess; _wmi by platform), each leaving a mark when imported.
PLANT = "import os\nopen(os.path.join(%r, '%%s.%%d' %% (__name__, os.getpid())), 'w').close()\n"


@unittest.skipUnless(os.environ.get("OPENPHY_IN_IMAGE") == "1" and sys.platform.startswith("linux"), "in the image only (env/run sets OPENPHY_IN_IMAGE=1)")
class NoRelativeEntry(unittest.TestCase):
    """SP1e (WSP2's F1): in a container env/run started, the file env/kits.json masks reads empty, and no Python of
    the image (with -I, without it, -I -S, the inside check's two probes) has a relative entry on its search path or
    imports a module put under the relative name, in a directory of the user's own, in a directory reached through a
    link, or with a plant that takes its own directory away when it runs."""

    def setUp(self):
        with open(os.path.join(ROOT, "env", "kits.json"), encoding="utf-8") as f:
            self.site = json.load(f)["image"]["site"]
        self.d = os.path.realpath(tempfile.mkdtemp(prefix="openphy-norel-"))
        self.addCleanup(shutil.rmtree, self.d, True)
        self.marks = os.path.join(self.d, "marks")
        os.makedirs(self.marks)

    def plant(self, where, vanish=False):
        p = os.path.join(where, RELATIVE_NAME)
        os.makedirs(p)
        for m in ("apport_python_hook", "msvcrt", "_wmi"):
            text = PLANT % self.marks
            if vanish:
                text += "import shutil\nshutil.rmtree(%r, True)\n" % p
            write(os.path.join(p, m + ".py"), text.encode("utf-8"))

    def test_the_masked_file_reads_empty_and_every_pth_is_the_pinned_one(self):
        self.assertEqual(self.site["masked"], ["/usr/local/lib/python3.12/dist-packages/__editable__.kqcircuits-4.9.14.pth"])
        for m in self.site["masked"]:
            self.assertEqual(slurp(m), b"")
        self.assertEqual(site_here(), self.site["pth"])

    def test_no_python_has_a_relative_entry_or_imports_a_plant_of_that_name(self):
        here = os.path.join(self.d, "here")
        gone = os.path.join(self.d, "gone")
        for w, vanish in ((here, False), (gone, True)):
            os.makedirs(w)
            self.plant(w, vanish)
        link = os.path.join(self.d, "link")
        os.symlink(here, link)
        prog = "import json, subprocess, platform, sys; print(json.dumps([p for p in sys.path if not p.startswith('/')]))"
        for cwd in (here, link, gone):
            for flags in (["-I"], [], ["-I", "-S"], ["-s"]):
                out = subprocess.run(["python3"] + flags + ["-c", prog], cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
                self.assertEqual((out.returncode, out.stdout, out.stderr), (0, b"[]\n", b""), (cwd, flags))
        inside = load_inside()
        for cwd in (here, link):
            self.assertEqual(inside.python_faults(os.environ, shutil.which("python3"), cwd), [])
        self.assertEqual(os.listdir(self.marks), [])
        self.assertTrue(os.path.isdir(os.path.join(gone, RELATIVE_NAME)))     # it never ran: it would have taken itself away

    def test_this_container_was_started_by_a_python_with_I_and_S(self):
        with open("/proc/1/cmdline", "rb") as f:
            self.assertEqual(f.read().split(b"\0")[:5], [b"python3", b"-I", b"-S", b"-B", b"-c"])


@unittest.skipUnless(os.name == "posix" and hasattr(os, "geteuid") and os.geteuid() != 0, "needs POSIX and a user who is not root (the image)")
class InsideCanWrite(unittest.TestCase):
    """env/inside.py's can_write and writer_of on the real file system."""

    def setUp(self):
        self.inside = load_inside()
        self.d = os.path.realpath(tempfile.mkdtemp(prefix="openphy-inside-"))
        self.addCleanup(shutil.rmtree, self.d, True)

    def test_a_system_directory_cannot_be_written_and_has_no_writer_above(self):
        self.assertFalse(self.inside.can_write("/usr/bin"))
        self.assertIsNone(self.inside.writer_of("/usr/bin"))

    def test_a_directory_of_the_users_own_at_mode_555_can_be_written_by_its_owner(self):
        os.chmod(self.d, 0o555)
        self.addCleanup(os.chmod, self.d, 0o755)
        self.assertTrue(self.inside.can_write(self.d))

    def test_a_directory_of_another_users_that_the_access_check_allows_can_be_written(self):
        self.assertNotEqual(os.stat("/tmp").st_uid, os.geteuid())
        self.assertTrue(self.inside.can_write("/tmp"))

    def test_a_path_not_there_under_a_writable_directory_can_be_made(self):
        self.assertEqual(self.inside.writer_of(os.path.join(self.d, "a", "b")), self.d)

    def test_a_link_in_a_writable_directory_to_a_system_one_is_writable_as_written(self):
        """TR8 (C, 3): writer_of looks at the path as written as well as resolved: a link the user made, in a
        directory the user can write, to /usr/bin can be replaced, though /usr/bin cannot be written."""
        link = os.path.join(self.d, "bin")
        os.symlink("/usr/bin", link)
        self.assertEqual(self.inside.writer_of(link), self.d)
        self.assertEqual(self.inside.writer_of(os.path.join(link, "ls")), self.d)

    def test_a_directory_of_a_tools_name_is_passed_over(self):
        """TR8 (C, 3): find_tool takes only a file: a directory named as the tool (searchable, so X_OK says yes) in
        an earlier entry is passed over for the file in a later one."""
        first, second = os.path.join(self.d, "first"), os.path.join(self.d, "second")
        os.makedirs(os.path.join(first, "tool-sp1e"))
        write(os.path.join(second, "tool-sp1e"), b"#!/bin/sh\n")
        os.chmod(os.path.join(second, "tool-sp1e"), 0o755)
        self.inside.writer_of = lambda p: None
        self.assertEqual(self.inside.find_tool("tool-sp1e", first + ":" + second), (os.path.join(second, "tool-sp1e"), None))
        self.assertEqual(self.inside.find_tool("tool-sp1e", first), (None, "is not on the path"))

    def test_without_an_owners_id_only_the_access_check_counts(self):
        """TR8 (C, 2): off POSIX there is no os.geteuid; can_write then says what the access check says, and
        writer_of names no writer where nothing can be written (it raised AttributeError before)."""
        for mod in (self.inside, spice_module()):
            keep = os.geteuid
            del os.geteuid
            try:
                try:
                    got = (mod.can_write("/usr/bin"), mod.writer_of("/usr/bin"), mod.can_write(self.d))
                except Exception as exc:          # a failure of the test, not an error
                    got = "raised %r" % exc
                self.assertEqual(got, (False, None, True), mod)
            finally:
                os.geteuid = keep


def spice_module():
    sys.path.insert(0, ROOT)
    try:
        from sim import spice
    finally:
        sys.path.remove(ROOT)
    return spice


@unittest.skipUnless(os.name == "posix" and hasattr(os, "geteuid") and os.geteuid() != 0, "needs POSIX and a user who is not root (the image)")
class InsideMain(unittest.TestCase):
    """TR8 (C, 3): main's faults before and beside the new ones, each a FAIL line of its own and exit code 1: no
    python3 on the PATH; the image's version not the pinned one; a tool not found; a kit not in the image; a kit
    with no manifest; a kit whose files differ from its manifest."""

    def setUp(self):
        self.inside = load_inside()
        self.base = os.path.realpath(tempfile.mkdtemp(prefix="openphy-main-"))
        self.addCleanup(shutil.rmtree, self.base, True)
        os.makedirs(os.path.join(self.base, "ro"))
        self.inside.ROOT = self.base
        self.inside.python_faults = lambda environ, python, cwd: []
        self.inside.loader_faults = lambda environ: []
        self.inside.path_faults = lambda value: []
        self.inside.find_tool = lambda name, value: ("/the/" + name, None)
        self.inside.tool_lines = lambda tool: ("/the/" + tool, "a version")

    def main(self, tools=(), kits=(), version="t"):
        k = os.path.join(self.base, "kits.json")
        write(k, json.dumps({"image": {"name": "n", "tag": "t", "digest": "d", "pdk_root": os.path.join(self.base, "pdks"), "tools": list(tools)},
                             "kits": list(kits)}).encode("utf-8"))
        self.inside.KITS = k
        out, keep = io.StringIO(), sys.stdout
        sys.stdout = out
        try:
            with mock.patch.dict(os.environ, {"PATH": "/usr/bin", "IIC_OSIC_TOOLS_VERSION": version, "PYTHONPATH": "/a"}, clear=True):
                code = self.inside.main(["check"])
        except Exception as exc:                  # a failure of the test, not an error
            self.fail("main raised %r" % exc)
        finally:
            sys.stdout = keep
        return code, out.getvalue().splitlines()

    def kit(self, files=True, manifest=None):
        kit = {"id": "k", "source_file": "SRC", "patterns": ["f.txt"], "manifest": "m/k.txt"}
        if files:
            write(os.path.join(self.base, "pdks", "k", "SRC"), b"src 1\n")
            write(os.path.join(self.base, "pdks", "k", "f.txt"), b"f\n")
        if manifest is not None:
            write(os.path.join(self.base, "m", "k.txt"), manifest.encode("utf-8"))
        return kit

    def test_each_fault_of_main_is_a_line_of_its_own_and_fails_the_check(self):
        good = "%s  2  f.txt\n" % hashlib.sha256(b"f\n").hexdigest()
        code, lines = self.main(kits=[self.kit(manifest=good)])
        self.assertEqual((code, lines[-1]), (0, "ENVIRONMENT: as pinned"), lines)
        self.inside.find_tool = lambda name, value: (None, "is not on the path")
        code, lines = self.main()
        self.assertEqual(code, 1, lines)
        self.assertIn("FAIL   python python3 is not on the path", lines)
        self.assertEqual(lines[-1], "ENVIRONMENT: NOT AS PINNED (1)")
        self.inside.find_tool = lambda name, value: ("/the/" + name, None)
        shutil.rmtree(os.path.join(self.base, "pdks"), True)
        cases = [
            (dict(version="u"), ["FAIL   the image says its version is 'u', env/kits.json says 't'"]),
            (dict(kits=[self.kit(files=False)]), ["FAIL   kit k is not in the image at %s" % os.path.join(self.base, "pdks", "k")]),
        ]
        for kw, want in cases:
            code, lines = self.main(**kw)
            self.assertEqual(code, 1, (kw, lines))
            for w in want:
                self.assertIn(w, lines, kw)
            self.assertEqual(lines[-1], "ENVIRONMENT: NOT AS PINNED (1)", kw)
        self.inside.tool_lines = lambda tool: (None, "is not on the path")
        code, lines = self.main(tools=["ngspice"])
        self.assertEqual((code, lines[-1]), (1, "ENVIRONMENT: NOT AS PINNED (1)"), lines)
        self.assertIn("FAIL   tool ngspice is not on the path", lines)
        self.inside.tool_lines = lambda tool: ("/the/" + tool, "a version")
        shutil.rmtree(os.path.join(self.base, "m"), True)
        code, lines = self.main(kits=[self.kit()])
        self.assertEqual((code, lines[-1]), (1, "ENVIRONMENT: NOT AS PINNED (1)"), lines)
        self.assertIn("FAIL   kit k has no manifest at m/k.txt", lines)
        code, lines = self.main(kits=[self.kit(manifest="%s  2  g.txt\n" % hashlib.sha256(b"f\n").hexdigest())])
        self.assertEqual((code, lines[-1]), (1, "ENVIRONMENT: NOT AS PINNED (1)"), lines)
        self.assertIn("FAIL   kit k: in the manifest and not in the image as recorded: g.txt", lines)
        self.assertIn("FAIL   kit k: in the image and not in the manifest as recorded: f.txt", lines)


if __name__ == "__main__":
    unittest.main()
