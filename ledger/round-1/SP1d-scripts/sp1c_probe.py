"""SP1c run A (INSIDE the container started by the merged env/run, from the tree's root).

    python3 -I -B sp1probe/sp1c_probe.py OUT

1. process 1: its command line, and whether this process (same user) can read its environ, fd 0 and fd 1;
2. the PATH this command sees, beside the pinned list, entry by entry;
3. a directory made at /headless/.local/bin with an ngspice that leaves a mark: is it found by sim/spice.py (a fresh
   Python loading it), or by `ngspice` started by name (a shell and Python's subprocess)?
4. the entry as docker gives it, rerun under strace (execve and openat), with the same arguments the merged env/run
   builds: every program started, every file the login shell opened, and the PATH of the login shell itself.
"""
import importlib.machinery
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys

OUT = sys.argv[1]
out = open(OUT, "w")


def say(s):
    out.write(s + "\n")
    out.flush()


ROOT = os.getcwd()
pinned = json.load(open(os.path.join(ROOT, "env", "kits.json"), encoding="utf-8"))["image"]["path"]

# 1
say("1 uid %d; /proc/1/cmdline: %r" % (os.getuid(), open("/proc/1/cmdline", "rb").read().split(b"\0")[:6]))
say("1 /proc/1/status: %s" % [l.strip() for l in open("/proc/1/status") if l.startswith(("Name", "Uid"))])
for what in ("environ", "fd/0", "fd/1", "mem"):
    p = "/proc/1/" + what
    try:
        if what.startswith("fd/"):
            r = os.readlink(p)
        else:
            with open(p, "rb") as f:
                r = "read %d bytes" % len(f.read(64))
        say("1 %s: OPEN to this process: %s" % (p, r))
    except OSError as exc:
        say("1 %s: refused: %s" % (p, exc.strerror))

# 2
here = os.environ.get("PATH", "").split(":")
say("2 PATH seen by the command: %d entries; pinned %d; equal entry by entry: %s" % (len(here), len(pinned), here == pinned))
for i, (a, b) in enumerate(zip(here + [""] * 20, pinned + [""] * 20)):
    if a or b:
        say("2   %2d %-32s %-32s %s" % (i, a, b, "same" if a == b else "DIFFERENT"))

# 3
d = "/headless/.local/bin"
mark = "/tmp/sp1c-ngspice-mark"
existed = os.path.exists(d)
os.makedirs(d, exist_ok=True)
with open(os.path.join(d, "ngspice"), "w") as f:
    f.write("#!/bin/sh\necho planted > %s\nexit 0\n" % mark)
os.chmod(os.path.join(d, "ngspice"), 0o755)
say("3 made %s (it existed before: %s) with an ngspice that writes %s" % (d, existed, mark))
p = subprocess.run([sys.executable, "-I", "-B", "-c", "import sys; sys.path.insert(0, '.'); from sim import spice; print(spice.SIMULATOR[0] if spice.SIMULATOR else None)"],
                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
say("3 sim/spice.py loaded now finds: %s" % p.stdout.decode().strip())
p = subprocess.run(["sh", "-c", "command -v ngspice; ngspice -v | head -2"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
say("3 a shell started by name finds: %r" % p.stdout.decode().strip().splitlines()[:3])
p = subprocess.run(["ngspice", "-v"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
say("3 subprocess ['ngspice', '-v'] by name: exit %d, first line %r; shutil.which: %s" % (p.returncode, p.stdout.decode().strip().splitlines()[:2], shutil.which("ngspice")))
say("3 the mark exists: %s" % os.path.exists(mark))
shutil.rmtree("/headless/.local/bin") if not existed else os.unlink(os.path.join(d, "ngspice"))

# 4
loader = importlib.machinery.SourceFileLoader("envrun", os.path.join(ROOT, "env", "run"))
spec = importlib.util.spec_from_loader("envrun", loader)
run = importlib.util.module_from_spec(spec)
loader.exec_module(run)
script = run.in_image_script(pinned)
strace = shutil.which("strace")
tr = "/tmp/sp1c-entry-trace.txt"
argv = [strace, "-f", "-qq", "-s", "300", "-o", tr, "-e", "trace=execve,openat", "/bin/bash", "-lc", script, "env-run", run.TIED,
        "python3", "-I", "-c", "import os; print('CMDPATH ' + os.environ['PATH'])"]
env = {k: v for k, v in os.environ.items()}
env["PATH"] = "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"   # what docker's own default gives the entry
pr = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env)
text = pr.stdout.read().decode(errors="replace")
pr.stdin.close()
pr.wait()
say("4 entry under strace: exit %d; output: %r" % (pr.returncode, text[-400:]))
p = subprocess.run(["/bin/bash", "-lc", "echo LOGINPATH $PATH"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env, stdin=subprocess.DEVNULL)
say("4 the login shell's own PATH: %r" % p.stdout.decode().strip().splitlines()[-1:])
execs, opens = [], []
for line in open(tr, errors="replace"):
    m = re.match(r'^(\d+)\s+execve\("([^"]*)", \[(.*?)\]', line)
    if m:
        execs.append((m.group(1), m.group(2), m.group(3)[:160], "= 0" in line.rsplit(")", 1)[-1] or line.rstrip().endswith("= 0")))
    m = re.match(r'^(\d+)\s+openat\(AT_FDCWD, "([^"]*)", ([^)]*)\) = (-?\d+)', line)
    if m and not m.group(2).startswith(("/proc", "/sys", "/dev", "/lib", "/usr/lib", "/etc/ld.so")) and ".so" not in m.group(2):
        opens.append((m.group(1), m.group(2), m.group(4)))
for pid, f, a, ok in execs:
    say("4 execve pid %s %s %s args %s" % (pid, f, "OK" if ok else "not there", a))
seen = set()
for pid, f, r in opens:
    if (f, r) in seen:
        continue
    seen.add((f, r))
    if f.endswith(".py") or f.endswith(".pyc") or "/python3" in f:
        continue
    st = ""
    if os.path.exists(f):
        s = os.stat(f)
        st = " owner %d mode %o" % (s.st_uid, s.st_mode & 0o7777)
    say("4 opened pid %s %s -> %s%s" % (pid, f, "fd" if int(r) >= 0 else "not there", st))
for f in ("/etc/profile", "/etc/bash.bashrc", "/headless/.bash_profile", "/headless/.bash_login", "/headless/.profile", "/headless/.bashrc"):
    if os.path.exists(f):
        txt = open(f, errors="replace").read()
        say("4 login file %s: owner %d mode %o; mentions /foss/designs: %s; lines that run a program: %s"
            % (f, os.stat(f).st_uid, os.stat(f).st_mode & 0o7777, "/foss/designs" in txt,
               [l.strip()[:100] for l in txt.splitlines() if re.search(r"\$\(|`|\bsource\b|^\s*\. |\beval\b", l)][:12]))
say("done")
out.close()
