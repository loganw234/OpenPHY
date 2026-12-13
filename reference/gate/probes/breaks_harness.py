#!/usr/bin/env python3
"""The second round's breaks of check.py (tests/test_gate.py BREAKS2: C1 to C4, the verifier WGR's eleven, run1's fault,
the equal minimum and maximum), each run against the gate's whole test suite in a copy of the tree, as the common
brief's addition of 2026-12-10 asks:

1. the unbroken copy first: every test must pass on it, or the run stops with a named failure;
2. the whole tree is copied (but build/, .git and __pycache__), so no test fails for want of a file;
3. a break counts as caught only when a test that passed on the unbroken copy fails on the broken one, named;
4. a break whose anchor is not found once is not caught, and the run ends in failure;
5. each break's own scenario is also run in this process on the broken text, and the cases it misjudged are printed.

    python -I env/run -- python3 -I -B reference/gate/probes/breaks_harness.py
"""
import importlib.util
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
CHECK = "reference/gate/check.py"


def suite(tree):
    p = subprocess.run([sys.executable, "-I", "-B", "-m", "unittest", "discover", "-s", "reference/gate/tests", "-t", ".", "-v"],
                       cwd=tree, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=1800)
    text = p.stdout.decode("utf-8", "replace")
    results = {}
    for m in re.finditer(r"^(test_\w+) \([\w.]+\)(?:\n[^\n]*?)? \.\.\. (ok|FAIL|ERROR)$", text, re.M):
        results[m.group(1)] = m.group(2)
    ran = re.search(r"^Ran (\d+) tests", text, re.M)
    return p.returncode, results, int(ran.group(1)) if ran else None, text


def main():
    top = tempfile.mkdtemp(prefix="gateR-breaks-")
    base = os.path.join(top, "base")
    shutil.copytree(ROOT, base, symlinks=True, ignore=shutil.ignore_patterns("build", "__pycache__", ".git"))
    failed_run = False
    try:
        rc, base_res, ran, text = suite(base)
        bad = sorted(k for k, v in base_res.items() if v != "ok")
        print("baseline (the unbroken copy): exit %s, %s tests ran, %d parsed, %d not ok%s" % (
            rc, ran, len(base_res), len(bad), (": " + ", ".join(bad)) if bad else ""))
        if rc != 0 or bad or ran != len(base_res):
            print("STOP: the unbroken copy does not pass every test (or the output was not parsed whole); no break is counted")
            print(text[-3000:])
            return 1
        spec = importlib.util.spec_from_file_location("tg", os.path.join(base, "reference", "gate", "tests", "test_gate.py"))
        tg = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(tg)
        src = io.open(os.path.join(base, CHECK), encoding="utf-8").read()
        caught_n = 0
        for bid, scen, old, new in tg.BREAKS2:
            n = src.count(old)
            if n != 1:
                print("BREAK %s: its anchor is found %d times: NOT CAUGHT (not applied)" % (bid, n))
                failed_run = True
                continue
            c = os.path.join(top, bid)
            shutil.copytree(base, c, symlinks=True)
            with io.open(os.path.join(c, CHECK), "w", encoding="utf-8", newline="\n") as f:
                f.write(src.replace(old, new))
            rc, res, ran, text = suite(c)
            caught = sorted(k for k, v in res.items() if v != "ok" and base_res.get(k) == "ok")
            try:
                misjudged = getattr(tg, scen)(tg.load_check((old, new)))
            except Exception as exc:      # noqa: BLE001 - said by name
                misjudged = ["raised %s: %s" % (type(exc).__name__, exc)]
            if caught:
                caught_n += 1
            else:
                failed_run = True
            print("BREAK %s (%r -> %r): %s; %s tests ran, exit %s" % (bid, old.strip()[:70], new.strip()[:70],
                  "CAUGHT by " + ", ".join(caught) if caught else "NOT CAUGHT", ran, rc))
            for x in misjudged[:6]:
                print("    %s misjudged: %s" % (scen, x[:300]))
            if len(misjudged) > 6:
                print("    ... and %d more cases" % (len(misjudged) - 6))
            shutil.rmtree(c, ignore_errors=True)
        print("%d of %d breaks caught, against a baseline of %d tests all ok" % (caught_n, len(tg.BREAKS2), len(base_res)))
    finally:
        shutil.rmtree(top, ignore_errors=True)
    return 1 if failed_run else 0


if __name__ == "__main__":
    sys.exit(main())
