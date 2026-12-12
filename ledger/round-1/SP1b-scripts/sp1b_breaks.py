"""SP1b's breaks (INSIDE the container only, from the tree's root of a copy): first the new tests against 01aca42's
sim/spice.py (each must end FAIL, by its own assertion); then each break changes one condition of sim/spice.py's new
code in a copy of the tree under /tmp, runs the tests that hold it, and records how each ended.

    python3 -I -B sp1probe/sp1b_breaks.py OUT
"""
import os
import re
import shutil
import subprocess
import sys
import time

OUT = sys.argv[1]
SRC = os.getcwd()
COPY = "/tmp/sp1b-breaks/tree"
NEW_T = ["tests.test_sim.Apart", "tests.test_sim.ApartInTheImage"]
SIM_T = NEW_T + ["tests.test_sim.Simulator"]
S = "sim/spice.py"

BREAKS = [
    ("K1 the new directory may be inside the tree", S,
     '        if os.path.realpath(top) == real_root or os.path.realpath(top).startswith(real_root.rstrip(os.sep) + os.sep):\n            raise',
     '        if False:\n            raise'),
    ("K2 the run's directory only 3 levels down", S, "DEPTH = 8 ", "DEPTH = 3 "),
    ("K3 the working directory is the new directory's top, not the run's", S, 'cwd=work, env=env', 'cwd=top, env=env'),
    ("K4 SPICE_USERINIT_DIR not set to the run's directory", S, '        env["SPICE_USERINIT_DIR"] = work\n', ''),
    ("K5 the made directories mode 755", S, 'os.mkdir(os.path.join(top, dirs[-1]), 0o700)', 'os.mkdir(os.path.join(top, dirs[-1]), 0o755)'),
    ("K6 a directory's mode not looked at", S, '            elif stat.S_IMODE(mode) != 0o700:', '            elif False:'),
    ("K7 a directory's owner not looked at", S, '            elif me is not None and st.st_uid != me:\n                found.append((rel or ".", "a directory owned',
     '            elif False:\n                found.append((rel or ".", "a directory owned'),
    ("K8 a file this call did not write passes", S, '            if rel not in files:\n                found.append((rel, "a file this call',
     '            if False:\n                found.append((rel, "a file this call'),
    ("K9 a directory this call did not make passes", S, '            if rel not in dirs:\n                found.append((rel, "a directory this call did not make"))',
     '            if False:\n                found.append((rel, "a directory this call did not make"))'),
    ("K10 a file with more than one link passes", S, '            elif st.st_nlink != 1:', '            elif False:'),
    ("K11 a file's owner not looked at", S, '            elif me is not None and st.st_uid != me:\n                found.append((rel, "a file owned',
     '            elif False:\n                found.append((rel, "a file owned'),
    ("K12 a link, FIFO, socket or device passes", S, '            found.append((rel, kind))', '            pass'),
    ("K13 no listing before the start", S, '        bad = strays(top, dirs, ours, ours)\n', '        bad = []\n'),
    ("K14 no listing after the end", S, '        bad = strays(top, dirs, set(ours) | deck_writes, ours)\n', '        bad = []\n'),
    ("K15 a changed deck or start-up file passes", S, '                        bad.append((rel, "changed since this call wrote it"))', '                        pass'),
    ("K16 the files the deck names are not allowed", S, '            names.add(f)', '            pass'),
    ("K17 any line naming wrdata counts, a comment too", S, r'WRITES = re.compile(r"^\s*(wrdata|write|wrs2p)', r'WRITES = re.compile(r"(wrdata|write|wrs2p)'),
    ("K18 the files the deck wrote are not copied back", S, '        for rel in sorted(set(ours) | deck_writes):', '        for rel in sorted(ours):'),
    ("K19 a link at the kept directory is not removed first", S, '    if os.path.islink(keep) or (os.path.lexists(keep) and not os.path.isdir(keep)):',
     '    if os.path.lexists(keep) and not os.path.isdir(keep):'),
    ("K20 the kept directory is not emptied", S, '    elif os.path.lexists(keep):\n        shutil.rmtree(keep)\n    os.mkdir(keep)',
     '    os.makedirs(keep, exist_ok=True)'),
    ("K21 a link at build/ or build/sim/ is followed", S, '        if os.path.islink(d) or (os.path.lexists(d) and not os.path.isdir(d)):\n            os.unlink(d)',
     '        if os.path.lexists(d) and not os.path.isdir(d):\n            os.unlink(d)'),
    ("K22 the new directory is not removed", S, '        shutil.rmtree(top, ignore_errors=True)\n    work = keep', '        pass\n    work = keep'),
    ("K23 the same directory for the same deck", S, '    top = tempfile.mkdtemp(prefix="openphy-sim-")',
     '    top = os.path.join(tempfile.gettempdir(), "openphy-sim-" + tag)\n    os.makedirs(top, 0o700, exist_ok=True)'),
    ("K24 the run in the tree's build/sim/ as before", S, '    top = tempfile.mkdtemp(prefix="openphy-sim-")\n    try:\n        real_root = os.path.realpath(ROOT)',
     '    top = keep + ".run"\n    os.makedirs(top, 0o700, exist_ok=True)\n    try:\n        real_root = os.path.realpath(top) + "/x"'),
]


def run_tests(ids):
    runner = "import sys, unittest; sys.path.insert(0, '.'); unittest.main(module=None, argv=['breaks', '-v'] + sys.argv[1:])"
    p = subprocess.run([sys.executable, "-I", "-B", "-c", runner] + ids,
                       cwd=COPY, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=600)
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
    shutil.rmtree("/tmp/sp1b-breaks", ignore_errors=True)
    shutil.copytree(SRC, COPY, ignore=shutil.ignore_patterns("build", ".git", "__pycache__"))
    out = open(OUT, "w")

    def say(s):
        out.write(s + "\n")
        out.flush()
    t0 = time.time()
    # the new tests without the mend: 01aca42's sim/spice.py
    orig = open(os.path.join(SRC, S), encoding="utf-8").read()
    with open(os.path.join(COPY, S), "w", encoding="utf-8", newline="") as f:
        f.write(open(os.path.join(SRC, "sp1probe", "spice_01aca42.py"), encoding="utf-8").read())
    code, got, text = run_tests(NEW_T)
    for k in sorted(got):
        say("WITHOUT THE MEND %s: %s" % (k.split(".", 2)[-1], got[k]))
    say("WITHOUT THE MEND: %s" % " ".join("%s=%d" % (k, list(got.values()).count(k)) for k in ("ok", "FAIL", "ERROR", "skipped")))
    with open(os.path.join(COPY, "build-without-mend.txt"), "w") as f:
        f.write(text)
    say("\n".join("    " + l for l in text.splitlines() if l.startswith(("AssertionError", "FAIL:", "ERROR:", "    raise", "spice.SpiceError")))[:6000])
    with open(os.path.join(COPY, S), "w", encoding="utf-8", newline="") as f:
        f.write(orig)
    code, got, text = run_tests(SIM_T)
    say("UNBROKEN exit %d: %s" % (code, " ".join("%s=%d" % (k, list(got.values()).count(k)) for k in ("ok", "FAIL", "ERROR", "skipped"))))
    if code != 0:
        say(text)
        say("the unbroken copy does not pass: no break is run")
        out.close()
        return
    by_assert = by_error = missed = 0
    for name, rel, old, new in BREAKS:
        path = os.path.join(COPY, rel)
        n = orig.count(old)
        if n != 1:
            say("BREAK %s: the text to change is found %d times; not run" % (name, n))
            continue
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(orig.replace(old, new))
        try:
            code, got, text = run_tests(SIM_T)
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
        % (len(BREAKS), by_assert, by_error, missed, time.time() - t0))
    out.close()


main()
