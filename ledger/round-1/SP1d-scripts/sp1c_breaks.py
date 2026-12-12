"""SP1c's breaks (INSIDE the container only, from the root of a clean extract of the commit): P1-P5 on the merged
env/run, SP1's E1-E8 (env/run) again, and SP1b's K1-K24 (sim/spice.py) again. Each break changes the copy, runs the
tests that hold it, and records how each ended (ok, FAIL = its own assertion, ERROR = an error).

    python3 -I -B sp1probe/sp1c_breaks.py OUT PROBEDIR
"""
import os
import re
import shutil
import subprocess
import sys
import time

OUT = sys.argv[1]
PROBE = sys.argv[2]                 # where sp1b_breaks.py and SP1's breaks.py are
SRC = os.getcwd()
COPY = "/tmp/sp1c-breaks/tree"
R = "env/run"
ENV_T = ["tests.test_env.PinnedPath", "tests.test_env.Tied",
         "tests.test_env.OneCall.test_through_the_stand_ins_a_run_comes_back_whole_and_its_input_stays_open_until_it_ends"]
SIM_T = ["tests.test_sim.Apart", "tests.test_sim.ApartInTheImage", "tests.test_sim.Simulator"]

OLD_TIED = ('exec 3<&0 0</dev/null; "$@" 3<&- & c=$!; '
            '(cat <&3; kill "$c"; sleep 5; kill -9 "$c") >/dev/null 2>&1 & w=$!; '
            'wait "$c"; r=$?; kill "$w" 2>/dev/null; exit "$r"')
PIN = '    return "PATH=%s; export PATH; %s" % (":".join(path), ENTRY)'
ARGS = '"-lc", script, "env-run", TIED] + inner'
P = [
    ("P1 the PATH pin taken out of the script", R, [(PIN, '    return ENTRY')]),
    ("P2 the pin put after the exec", R, [(PIN, '    return "%s; PATH=%s; export PATH" % (ENTRY, ":".join(path))')]),
    ("P3 ENTRY without the pin in the docker arguments", R, [(ARGS, '"-lc", ENTRY, "env-run", TIED] + inner')]),
    ("P4 the shell TIED put back", R, [(PIN, '    return "PATH=%%s; export PATH; %%s" %% (":".join(path), %r)' % OLD_TIED),
                                       (ARGS, '"-lc", script, "env-run"] + inner')]),
    ("P5 the refusal of a bad list taken out", R,
     [('    if not isinstance(path, list) or not path:\n        return None', '    if not isinstance(path, list) or not path:\n        path = []'),
      ('                or ".." in d.split("/")):\n            return None', '                or ".." in d.split("/")):\n            pass')]),
]


def load(name):
    src = open(os.path.join(PROBE, name), encoding="utf-8").read().replace("\nmain()\n", "\n")
    g = {"__name__": "breaks_list", "__file__": os.path.join(PROBE, name)}
    argv = sys.argv
    sys.argv = ["x", "/dev/null"]
    try:
        exec(compile(src, name, "exec"), g)
    finally:
        sys.argv = argv
    return g["BREAKS"]


E = [(b[0], b[1], [(b[2], b[3])]) for b in load("breaks.py") if b[0][0] == "E"]
K = [(b[0], b[1], [(b[2], b[3])]) for b in load("sp1b_breaks.py")]
ALL = [(n, f, r, ENV_T) for n, f, r in P + E] + [(n, f, r, SIM_T) for n, f, r in K]


def run_tests(ids):
    runner = "import sys, unittest; sys.path.insert(0, '.'); unittest.main(module=None, argv=['breaks', '-v'] + sys.argv[1:])"
    p = subprocess.run([sys.executable, "-I", "-B", "-c", runner] + ids, cwd=COPY, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, timeout=900)
    text = p.stdout.decode("utf-8", "replace")
    got = {}
    for line in text.splitlines():
        m = re.match(r"^(test_\w+) \(([\w.]+)\).*\.\.\. (ok|FAIL|ERROR|skipped.*)$", line)
        if m:
            got[m.group(2) + "." + m.group(1)] = m.group(3).split()[0]
    for m in re.finditer(r"^(FAIL|ERROR): (test_\w+) \(([\w.]+)\)", text, re.M):
        got[m.group(3) + "." + m.group(2)] = m.group(1)
    return p.returncode, got, text


def main():
    shutil.rmtree("/tmp/sp1c-breaks", ignore_errors=True)
    shutil.copytree(SRC, COPY, ignore=shutil.ignore_patterns("build", ".git", "__pycache__", "sp1probe"))
    out = open(OUT, "w")

    def say(s):
        out.write(s + "\n")
        out.flush()
    t0 = time.time()
    code, got, text = run_tests(ENV_T + SIM_T)
    say("UNBROKEN exit %d: %s" % (code, " ".join("%s=%d" % (k, list(got.values()).count(k)) for k in ("ok", "FAIL", "ERROR", "skipped"))))
    if code != 0:
        say(text)
        say("the unbroken copy does not pass: no break is run")
        out.close()
        return
    by_assert = by_error = missed = 0
    for name, rel, reps, ids in ALL:
        path = os.path.join(COPY, rel)
        orig = open(os.path.join(SRC, rel), encoding="utf-8").read()
        new = orig
        bad = [old for old, _ in reps if orig.count(old) != 1]
        if bad:
            say("BREAK %s: the text to change is found %s times; not run" % (name, [orig.count(o) for o in bad]))
            continue
        for old, rep in reps:
            new = new.replace(old, rep)
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(new)
        try:
            code, got, text = run_tests(ids)
        finally:
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(orig)
        fails = sorted(k for k, v in got.items() if v == "FAIL")
        errors = sorted(k for k, v in got.items() if v == "ERROR")
        kind = "ASSERTION" if fails else ("ERROR ONLY" if errors else "MISSED")
        by_assert += kind == "ASSERTION"
        by_error += kind == "ERROR ONLY"
        missed += kind == "MISSED"
        say("BREAK %s | %s | exit %d | FAIL %d: %s | ERROR %d: %s" % (name, kind, code, len(fails), ", ".join(f.split(".")[-1] for f in fails),
                                                                       len(errors), ", ".join(e.split(".")[-1] for e in errors)))
    say("BREAKS %d: caught by a test's own assertion %d, by an error only %d, missed %d; %.0f s"
        % (len(ALL), by_assert, by_error, missed, time.time() - t0))
    out.close()


main()
