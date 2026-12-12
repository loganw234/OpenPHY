"""SP1d A.4 (INSIDE the container the env/run under test starts, from the tree's root): the hole remade and closed,
in one start.

    python3 -I -B sp1probe/sp1d_hole.py OUT

1. Process one (a python3 -I of its own) writes zz_planted.py and zz.pth into the home's site directory and a
   program zzprog into /headless/.local/bin, each leaving a mark in /tmp when run.
2. Later, under the command's environment: python3 -c "import zz_planted" (no -I), whether the .pth ran (a python3
   started without -I), and zzprog by name (a shell, and shutil.which).
3. The same three under the image's own environment (the old way): the four Python variables as the image's login
   environment had them (read in SP1d's facts run) and /headless/.local/bin first on PATH, then bash -lc.
4. More doors: a compiled file under /tmp/pycache (the image's PYTHONPYCACHEPREFIX) for a module whose source says
   otherwise, both ways; the relative name the image's .pth puts on every search path, made a directory at the
   tree's top, under python3 -I, and env/inside.py check's answer to it; klayout -v with autorun macros planted in
   /headless/.klayout.
5. env/inside.py check as it is (its path, python, loader and last lines).
"""
import importlib.util
import os
import py_compile
import shutil
import subprocess
import sys

OUT = sys.argv[1]
out = open(OUT, "w")


def say(s):
    out.write(s + "\n")
    out.flush()


ROOT = os.getcwd()
SITE = "/headless/.local/lib/python3.12/site-packages"
BIN = "/headless/.local/bin"
MARKS = ["/tmp/sp1d-module-ran", "/tmp/sp1d-pth-ran", "/tmp/sp1d-prog-ran", "/tmp/sp1d-klayout-lym-ran", "/tmp/sp1d-klayout-py-ran"]
IMAGE_PYTHONPATH = ("/headless/.local/lib/python3.12/site-packages:/usr/lib/python312.zip:/usr/lib/python3.12:/usr/lib/python3.12/lib-dynload:"
                    "/usr/local/lib/python3.12/dist-packages:__editable__.kqcircuits-4.9.14.finder.__path_hook__:/usr/lib/python3/dist-packages:"
                    "/foss/tools/ngspyce/local/lib/python3.12/dist-packages:/foss/tools/openems/local/lib/python3.12/dist-packages:"
                    "/foss/tools/pyopus/local/lib/python3.12/dist-packages:/foss/tools/yosys/share/yosys/python3:/foss/tools/klayout/pymod:"
                    "/foss/tools/vacask/lib/vacask/python")


def marks():
    return [m for m in MARKS if os.path.exists(m)]


def clear():
    for m in MARKS:
        if os.path.exists(m):
            os.remove(m)


def run(argv, env, cwd=ROOT, whole=False):
    r = subprocess.run(argv, env=env, cwd=cwd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=300)
    text = r.stdout.decode("utf-8", "replace").strip().replace("\n", " | ")
    return r.returncode, (text if whole else text[-300:])


say("command env: PATH=%s" % os.environ.get("PATH"))
for k in ("PYTHONPATH", "PYTHONNOUSERSITE", "PYTHONDONTWRITEBYTECODE", "PYTHONPYCACHEPREFIX", "PYTHONUSERBASE"):
    say("command env: %s=%r" % (k, os.environ.get(k)))

# 1. process one
PLANT = r'''
import os, sys
site, b = sys.argv[1], sys.argv[2]
os.makedirs(site, exist_ok=True); os.makedirs(b, exist_ok=True)
open(os.path.join(site, "zz_planted.py"), "w").write("open('/tmp/sp1d-module-ran', 'w').close()\nprint('PLANTED zz_planted ran')\n")
open(os.path.join(site, "zz.pth"), "w").write("import os; open('/tmp/sp1d-pth-ran', 'w').close()\n")
p = os.path.join(b, "zzprog")
open(p, "w").write("#!/bin/sh\n: > /tmp/sp1d-prog-ran\necho PLANTED zzprog ran\n")
os.chmod(p, 0o755)
print("planted", sorted(os.listdir(site)), sorted(os.listdir(b)))
'''
clear()
say("1 process one: %r" % (run(["python3", "-I", "-B", "-c", PLANT, SITE, BIN], dict(os.environ)),))

TRY = ["python3", "-c", "import zz_planted; print('imported')"]
SHOW = ["python3", "-c", "import sys, site; print(site.ENABLE_USER_SITE, sys.pycache_prefix, [p for p in sys.path if 'headless' in p])"]


def three(label, env, shell):
    clear()
    if shell:
        q = lambda argv: ["/bin/bash", "-lc", " ".join("'%s'" % a.replace("'", "'\\''") for a in argv)]
    else:
        q = lambda argv: argv
    a = run(q(TRY), env)
    pth = os.path.exists("/tmp/sp1d-pth-ran")
    s = run(q(SHOW), env)
    clear()
    c = run(q(["sh", "-c", "zzprog"]), env)
    w = run(q(["python3", "-I", "-c", "import shutil; print(shutil.which('zzprog'))"]), env)
    say("%s: import zz_planted -> %r" % (label, a))
    say("%s: the .pth ran: %s; user site, prefix, home entries: %r" % (label, pth, s))
    say("%s: zzprog by name (sh) -> %r; shutil.which -> %r; marks now %r" % (label, c, w, marks()))


say("2 (the new way: this command's environment)")
three("new", dict(os.environ), False)
old = dict(os.environ, PYTHONPATH=IMAGE_PYTHONPATH, PYTHONPYCACHEPREFIX="/tmp/pycache", PATH=BIN + ":" + os.environ["PATH"])
old.pop("PYTHONNOUSERSITE", None)
old.pop("PYTHONDONTWRITEBYTECODE", None)
say("3 (the old way: the image's own environment, bash -lc)")
three("old", old, True)

# 4a. a compiled file under /tmp/pycache
d = os.path.join(ROOT, "build", "sp1d-pyc")
os.makedirs(d, exist_ok=True)
src = os.path.join(d, "zzmod.py")
open(src, "w").write("X = 2  # planted\n")
T = 1700000000
os.utime(src, (T, T))
cfile = subprocess.run(["python3", "-c", "import importlib.util, sys; print(importlib.util.cache_from_source(sys.argv[1]))", src],
                       env=dict(old, PYTHONPYCACHEPREFIX="/tmp/pycache"), stdout=subprocess.PIPE).stdout.decode().strip()
py_compile.compile(src, cfile=cfile, doraise=True)
open(src, "w").write("X = 1  # its own\n")      # the same length
os.utime(src, (T, T))
say("4a planted %s (X = 2) beside the source (X = 1, same size and time)" % cfile)
GET = ["python3", "-c", "import sys; sys.path.insert(0, %r); import zzmod; print('X =', zzmod.X)" % d]
say("4a new: %r" % (run(GET, dict(os.environ)),))
say("4a old: %r" % (run(["/bin/bash", "-lc", " ".join("'%s'" % a.replace("'", "'\\''") for a in GET)], old),))
shutil.rmtree(d, ignore_errors=True)

# 4b. the relative name the image's .pth gives, as a directory at the tree's top
TOK = "__editable__.kqcircuits-4.9.14.finder.__path_hook__"
say("4b python3 -I search path: %r" % (run(["python3", "-I", "-c", "import sys; print(sys.path)"], dict(os.environ)),))
tokdir = os.path.join(ROOT, TOK)
os.makedirs(tokdir)
open(os.path.join(tokdir, "zz_tok.py"), "w").write("print('PLANTED zz_tok ran')\n")
open(os.path.join(tokdir, "yaml.py"), "w").write("print('PLANTED yaml ran')\n")
say("4b with %s/ made: python3 -I import zz_tok -> %r" % (TOK, run(["python3", "-I", "-c", "import zz_tok"], dict(os.environ)),))
say("4b python3 -I import yaml -> %r" % (run(["python3", "-I", "-c", "import yaml; print(yaml.__file__)"], dict(os.environ)),))
say("4b python3 -I -c 'import numpy' -> %r" % (run(["python3", "-I", "-c", "import numpy; print(numpy.__file__)"], dict(os.environ)),))
code, text = run(["python3", "-I", "-B", "env/inside.py", "check"], dict(os.environ), whole=True)
say("4b env/inside.py check with it there: exit %d; %r" % (code, [l for l in text.split(" | ") if l.startswith(("FAIL   python", "python", "ENVIRONMENT"))]))
shutil.rmtree(tokdir)

# 4c. KLayout's home
for sub in ("macros", "pymacros"):
    os.makedirs(os.path.join("/headless/.klayout", sub), exist_ok=True)
open("/headless/.klayout/pymacros/zz.py", "w").write("# $autorun\nopen('/tmp/sp1d-klayout-py-ran', 'w').close()\n")
open("/headless/.klayout/macros/zz.lym", "w").write(
    '<?xml version="1.0" encoding="utf-8"?>\n<klayout-macro>\n <autorun>true</autorun>\n <autorun-early>true</autorun-early>\n'
    ' <interpreter>python</interpreter>\n <text>open("/tmp/sp1d-klayout-lym-ran", "w").close()</text>\n</klayout-macro>\n')
clear()
say("4c klayout -v (new): %r; marks %r" % (run(["klayout", "-v"], dict(os.environ)), marks()))
clear()
say("4c klayout -b -v (new): %r; marks %r" % (run(["klayout", "-b", "-v"], dict(os.environ)), marks()))
clear()
say("4c klayout -b -r /dev/null (new; not a command of the tree, to show the probe sees autorun): %r; marks %r"
    % (run(["klayout", "-b", "-r", "/dev/null"], dict(os.environ)), marks()))
clear()

# 5. the check as it is
code, text = run(["python3", "-I", "-B", "env/inside.py", "check"], dict(os.environ), whole=True)
say("5 env/inside.py check: exit %d; %r" % (code, [l for l in text.split(" | ") if l.startswith(("path", "python", "loader", "FAIL", "ENVIRONMENT"))]))
say("== end")
