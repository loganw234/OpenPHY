"""SP1 section F (run INSIDE the container only, from the tree's root): on a copy of the tree without sp1probe/ and
build/ (the commit's files), run tests/test_env.py and tests/test_sim.py twice, every other file under tests/ that
reaches env/run, env/inside.py or sim.spice once (found by the search below), `gates/run --no-tests`, and gate A's
control fail_clamp by its registry command, compared with its kept run under gates/run's steady().

    python3 -I -B sp1probe/f_check.py OUT
"""
import importlib.machinery
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import time

OUT = sys.argv[1]
SRC = os.getcwd()
COPY = "/tmp/sp1f/tree"
out = open(OUT, "w")


def say(s):
    out.write(s + "\n")
    out.flush()
    print(s)
    sys.stdout.flush()


def tail(text, n):
    return "\n".join("    " + l for l in text.rstrip("\n").splitlines()[-n:])


def py(args, timeout=3600):
    t0 = time.time()
    p = subprocess.run([sys.executable, "-I", "-B", "-X", "pycache_prefix=/tmp/sp1f/pc-%d" % int(t0 * 1000)] + args, cwd=COPY,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, timeout=timeout)
    return p.returncode, p.stdout.decode("utf-8", "replace"), time.time() - t0


shutil.rmtree("/tmp/sp1f", ignore_errors=True)
shutil.copytree(SRC, COPY, ignore=shutil.ignore_patterns("build", "sp1probe", ".git", "__pycache__"))
say("copy at %s; PATH %s" % (COPY, os.environ.get("PATH")))

# which files under tests/ reach env/run, env/inside.py or sim.spice
REACH = re.compile(r"env/run|env\", \"run|\"env\", \"inside\.py|env/inside|inside\.py|from sim import[^\n]*\bspice\b|sim\.spice|from sim import chain|sim/spice")
found = []
for name in sorted(os.listdir(os.path.join(COPY, "tests"))):
    if name.startswith("test_") and name.endswith(".py"):
        text = open(os.path.join(COPY, "tests", name), encoding="utf-8").read()
        hits = sorted(set(m.group(0) for m in REACH.finditer(text)))
        say("search: tests/%s %s" % (name, ("reaches: " + "; ".join(hits)) if hits else "does not reach them"))
        if hits:
            found.append(name)
if "test_refusals_harness.py" not in found:       # it reads mutate.py's list of the refusals in sim/spice.py and env/run
    found.append("test_refusals_harness.py")
    say("search: tests/test_refusals_harness.py added by hand (the removal harness lists the refusals of sim/spice.py and env/run)")

for rnd in (1, 2):
    for name in ("test_env.py", "test_sim.py"):
        code, text, dt = py(["-m", "unittest", "discover", "-s", "tests", "-t", ".", "-p", name])
        say("TEST round %d tests/%s: exit %d in %.1f s\n%s" % (rnd, name, code, dt, tail(text, 4)))
for name in found:
    if name in ("test_env.py", "test_sim.py"):
        continue
    code, text, dt = py(["-m", "unittest", "discover", "-s", "tests", "-t", ".", "-p", name])
    say("TEST once tests/%s: exit %d in %.1f s\n%s" % (name, code, dt, tail(text, 6 if code == 0 else 40)))

code, text, dt = py(["gates/run", "--no-tests"])
say("GATES/RUN --no-tests: exit %d in %.1f s\n%s" % (code, dt, tail(text, 400)))

reg = json.load(open(os.path.join(COPY, "gates", "parcels.json"), encoding="utf-8"))
gate_a = [p for p in reg["registered"] if p["id"] == "A"][0]
control = [c for c in gate_a["controls"] if c["kept"].endswith("fail_clamp.txt")][0]
code, text, dt = py(control["command"])
loader = importlib.machinery.SourceFileLoader("gates_run_steady", os.path.join(COPY, "gates", "run"))
spec = importlib.util.spec_from_loader("gates_run_steady", loader)
mod = importlib.util.module_from_spec(spec)
loader.exec_module(mod)
kept = open(os.path.join(COPY, control["kept"]), encoding="utf-8", newline="").read()
a, b = mod.steady(text), mod.steady(kept)
diff = [(i + 1, x, y) for i, (x, y) in enumerate(zip(a, b)) if x != y]
say("CONTROL fail_clamp %s: exit %d in %.1f s; %d lines now, %d kept; lines that differ under steady(): %d%s"
    % (" ".join(control["command"]), code, dt, len(a), len(b), len(diff) + abs(len(a) - len(b)),
       "".join("\n    line %d now:  %s\n    line %d kept: %s" % (i, x, i, y) for i, x, y in diff[:20])))
say("last lines now:\n" + tail(text, 3))
out.close()
