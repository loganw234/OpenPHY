"""SP1c run B: the entry as the merged env/run gives it to docker, under strace, started with the environment PATH
the image gives (SP1's probe: /headless/.local/bin first, then the pinned 11), once as the container starts it
(/headless/.local/bin absent) and once with it made and holding a bash-looked-for program, for the table of programs
found by name before the command runs. Every execve line is printed raw (failed ones too).

    python3 -I -B sp1probe/sp1c_trace.py OUT
"""
import importlib.machinery
import importlib.util
import json
import os
import shutil
import subprocess
import sys

OUT = sys.argv[1]
out = open(OUT, "w")
ROOT = os.getcwd()
pinned = json.load(open(os.path.join(ROOT, "env", "kits.json"), encoding="utf-8"))["image"]["path"]
loader = importlib.machinery.SourceFileLoader("envrun", os.path.join(ROOT, "env", "run"))
spec = importlib.util.spec_from_loader("envrun", loader)
run = importlib.util.module_from_spec(spec)
loader.exec_module(run)
script = run.in_image_script(pinned)
strace = shutil.which("strace")
image_path = "/headless/.local/bin:" + ":".join(pinned)
env = dict(os.environ, PATH=image_path)
d = "/headless/.local/bin"
for case in ("absent", "made"):
    made = []
    if case == "made":
        os.makedirs(d, exist_ok=True)
        for name in ("locale-check", "id", "python3", "groups", "cat", "dircolors", "lesspipe"):
            with open(os.path.join(d, name), "w") as f:
                f.write("#!/bin/sh\necho SP1C-PLANTED-%s >> /tmp/sp1c-planted-ran\nexit 0\n" % name)
            os.chmod(os.path.join(d, name), 0o755)
            made.append(name)
    tr = "/tmp/sp1c-trace-%s.txt" % case
    argv = [strace, "-f", "-qq", "-s", "120", "-o", tr, "-e", "trace=execve", "/bin/bash", "-lc", script, "env-run", run.TIED,
            "python3", "-I", "-c", "import os, shutil; print('CMDPATH ' + os.environ['PATH']); print('which ' + str(shutil.which('python3')))"]
    p = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env)
    text = p.stdout.read().decode(errors="replace")
    p.stdin.close()
    p.wait()
    out.write("== %s: environment PATH %s; exit %d; output %r\n" % (case, image_path, p.returncode, text[-500:]))
    for line in open(tr, errors="replace"):
        out.write("   " + line.rstrip()[:300] + "\n")
    q = subprocess.run(["/bin/bash", "-lc", "echo LOGINPATH $PATH"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env, stdin=subprocess.DEVNULL)
    out.write("   the login shell's own PATH before the pin: %r\n" % q.stdout.decode().strip().splitlines()[-1:])
    out.write("   planted ran: %r\n" % (open("/tmp/sp1c-planted-ran").read() if os.path.exists("/tmp/sp1c-planted-ran") else "none"))
    if case == "made":
        shutil.rmtree(d)
out.close()
