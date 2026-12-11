#!/usr/bin/env python3
"""Tests of the break harness itself (mutate.py), on small trees made here, not on the gate.

    python -I -B rtl/gate/tests/harness_tests.py         (in the tool image: python -I env/run -- python3 -I -B ...)

The file is not named test_*.py, so the gate's tests (outcomes.py) do not run it inside every break. Each test makes a tree
with the files mutate.py copies, in which tests/outcomes.py is a stand-in that reads rtl/gate/mode.txt: "pass" prints an
OUTCOMES line in which its one test passes, "fail" one in which it fails, "error" one in which it errors, "vanish" one
in which its test is gone (another passes in its place), "hang" sleeps without end, "die" kills its own process before
printing. A break is a JSON list given with --breaks. Each test states the last line and the exit code.
"""
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
MUTATE = os.path.join(HERE, "mutate.py")
LAST = "%d of 1 breaks caught by an assertion; %d only by an error, a timeout, a crash or a vanished id; %d missed"

STAND_IN = '''import json, os, signal, sys, time
here = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(here, "..", "mode.txt")) as f:
    mode = f.read().strip()
if mode == "hang":
    while True:
        time.sleep(1)
if mode == "die":
    sys.stdout.write("started\\n")
    sys.stdout.flush()
    os.kill(os.getpid(), signal.SIGKILL) if hasattr(signal, "SIGKILL") else os._exit(9)
out = {"pass": {"t.one": "pass"}, "fail": {"t.one": "fail"}, "error": {"t.one": "error"}, "vanish": {"t.two": "pass"}}[mode]
sys.stdout.write("OUTCOMES " + json.dumps(out) + "\\n")
'''


def make_tree(mode):
    root = tempfile.mkdtemp(prefix="gateD_harness_")
    for d in ("rtl/gate/tests", "spec", "third_party/8b10b"):
        os.makedirs(os.path.join(root, d))
    files = {"rtl/gate/tests/outcomes.py": STAND_IN, "rtl/gate/mode.txt": mode + "\n", "spec/x.json": "{}\n",
             "third_party/MANIFEST.json": "{}\n", "third_party/8b10b/x.mem": "\n"}
    for rel, text in files.items():
        with io.open(os.path.join(root, rel), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    return root


class Harness(unittest.TestCase):
    def run_harness(self, base_mode, breaks, floor=3.0):
        root = make_tree(base_mode)
        self.addCleanup(shutil.rmtree, root, True)
        bfile = os.path.join(root, "breaks.json")
        with io.open(bfile, "w", encoding="utf-8") as f:
            json.dump(breaks, f)
        keep = os.path.join(root, "kept.txt")
        t0 = time.monotonic()
        r = subprocess.run([sys.executable, "-I", "-B", MUTATE, "--root", root, "--breaks", bfile, "--floor", str(floor),
                            "--keep", keep], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120)
        took = time.monotonic() - t0
        out = r.stdout.decode("utf-8", "replace")
        lines = [l for l in out.splitlines() if l.strip()]
        with io.open(keep, encoding="utf-8") as f:
            kept = f.read()
        return r.returncode, lines, out, kept, took

    def test_a_break_that_is_caught(self):
        # last line "1 of 1 breaks caught by an assertion; 0 only by ...; 0 missed", exit 0
        rc, lines, out, kept, _ = self.run_harness("pass", [["to fail", "mode.txt", "pass", "fail"]])
        self.assertEqual(lines[-1], LAST % (1, 0, 0), out)
        self.assertEqual(rc, 0)
        self.assertTrue(any(l.startswith("CAUGHT        to fail") for l in lines), out)
        self.assertEqual(kept, out)

    def test_a_break_that_hangs(self):
        # last line "0 of 1 breaks caught", exit 1; the break's line is TIMEOUT, and the hung run is ended at the limit
        rc, lines, out, kept, took = self.run_harness("pass", [["to hang", "mode.txt", "pass", "hang"]], floor=3.0)
        self.assertEqual(lines[-1], LAST % (0, 1, 0), out)
        self.assertEqual(rc, 1)
        self.assertTrue(any(l.startswith("TIMEOUT       to hang") and l.endswith("not caught by an assertion") for l in lines), out)
        self.assertLess(took, 60)
        self.assertEqual(kept, out)

    def test_a_break_that_kills_the_run(self):
        # last line "0 of 1 breaks caught", exit 1; the break's line is CRASHED
        rc, lines, out, kept, _ = self.run_harness("pass", [["to die", "mode.txt", "pass", "die"]])
        self.assertEqual(lines[-1], LAST % (0, 1, 0), out)
        self.assertEqual(rc, 1)
        self.assertTrue(any(l.startswith("CRASHED       to die") and l.endswith("not caught by an assertion") for l in lines), out)

    def test_text_not_found(self):
        # last line "0 of 1 breaks caught", exit 1; the break's line is NOT APPLIED
        rc, lines, out, kept, _ = self.run_harness("pass", [["absent", "mode.txt", "no such text", "fail"]])
        self.assertEqual(lines[-1], LAST % (0, 0, 1), out)
        self.assertEqual(rc, 1)
        self.assertTrue(any(l.startswith("NOT APPLIED   absent (the text to change occurs 0 times") for l in lines), out)

    def test_a_break_that_only_errors(self):
        # brief-GD10 E.2: a test that errors is not a catch: ERROR ONLY, counted apart, exit 1
        rc, lines, out, kept, _ = self.run_harness("pass", [["to error", "mode.txt", "pass", "error"]])
        self.assertEqual(lines[-1], LAST % (0, 1, 0), out)
        self.assertEqual(rc, 1)
        self.assertTrue(any(l.startswith("ERROR ONLY    to error   (no test fails by an assertion; errored or skipped 1: t.one)") for l in lines), out)

    def test_a_break_whose_test_vanishes(self):
        # brief-GD10 E.2: an id that vanished (or was renamed) is not a catch
        rc, lines, out, kept, _ = self.run_harness("pass", [["to vanish", "mode.txt", "pass", "vanish"]])
        self.assertEqual(lines[-1], LAST % (0, 1, 0), out)
        self.assertEqual(rc, 1)
        self.assertTrue(any(l.startswith("ERROR ONLY    to vanish   (no test fails by an assertion; vanished 1: t.one)") for l in lines), out)

    def test_a_break_that_changes_nothing(self):
        rc, lines, out, kept, _ = self.run_harness("pass", [["no change", "mode.txt", "pass", "pass"]])
        self.assertEqual(lines[-1], LAST % (0, 0, 1), out)
        self.assertEqual(rc, 1)
        self.assertTrue(any(l.startswith("NOT CAUGHT    no change") for l in lines), out)

    def test_outcomes_marks_a_test_by_its_subtests(self):
        # brief-GD10 E.2: outcomes.py marks a test "fail" only when a subTest failed by an assertion; one whose subTests
        # only errored is "error"
        spec = importlib.util.spec_from_file_location("gate_outcomes", os.path.join(HERE, "outcomes.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)

        class Sample(unittest.TestCase):
            def test_errors(self):
                with self.subTest(n=1):
                    {}[6]

            def test_fails(self):
                with self.subTest(n=1):
                    {}[6]
                with self.subTest(n=2):
                    self.assertEqual(1, 2)

            def test_passes(self):
                with self.subTest(n=1):
                    pass
        rec = mod.Record()
        unittest.defaultTestLoader.loadTestsFromTestCase(Sample).run(rec)
        got = {k.split(".")[-1].split(" ")[0] + (" " + k.split(" ", 1)[1] if " " in k else ""): v for k, v in rec.out.items()}
        self.assertEqual(got, {"test_errors": "error", "test_errors (n=1)": "error", "test_fails": "fail",
                               "test_fails (n=1)": "error", "test_fails (n=2)": "fail", "test_passes": "pass",
                               "test_passes (n=1)": "pass"})

    def test_baseline_not_clean(self):
        # a failing test on the unchanged copy: last line "BASELINE NOT CLEAN: 1 tests do not pass ...: t.one", exit 2
        rc, lines, out, kept, _ = self.run_harness("fail", [["to pass", "mode.txt", "fail", "pass"]])
        self.assertEqual(lines[-1], "BASELINE NOT CLEAN: 1 tests do not pass on the unchanged copy: t.one", out)
        self.assertEqual(rc, 2)
        self.assertEqual(kept, out)

    def test_baseline_that_does_not_run_to_the_end(self):
        # last line "BASELINE NOT CLEAN: the tests did not run to the end on the unchanged copy", exit 2
        rc, lines, out, kept, _ = self.run_harness("die", [["to pass", "mode.txt", "die", "pass"]])
        self.assertEqual(lines[-1], "BASELINE NOT CLEAN: the tests did not run to the end on the unchanged copy", out)
        self.assertEqual(rc, 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
