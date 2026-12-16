"""Runs parcel X's tests (calib/tests/test_*.py) and prints, at the end, one line of counts.

    python -I env/run -- python3 -I -B calib/tests/run.py [--json OUT]

With --json it also writes what the break harness (calib/tests/breaks.py) reads:

    {"tests": n, "ran": [every test id run], "passed": [ids], "failures": [{"id": id, "frame": file}],
     "errors": [ids], "skipped": [ids], "load_errors": [{"file": name, "error": text}]}

A failure is unittest's: an AssertionError raised in the test or in anything it called. "frame" is the file of the
last frame of its traceback outside unittest's own code: the test file when the test's own assertion failed, another
file when the AssertionError was raised in the code under test. An error is any other exception; no test of this
parcel catches every exception, so a crash of the code under test is an error, but for an AssertionError it raises
(a failure whose frame is not a test file) and the six exceptions that a test turns into its own failure, each the
case that test holds (breaks.py's docstring names them). A test file that
cannot be loaded is a load error (its tests are then not run, and not counted). The exit status is 0 only if every
test file loaded and no test failed or erred.
"""
import importlib.util
import io
import json
import os
import sys
import traceback
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))


def suite(load_errors):
    s = unittest.TestSuite()
    for name in sorted(os.listdir(HERE)):
        if name.startswith("test_") and name.endswith(".py"):
            try:
                spec = importlib.util.spec_from_file_location("px_" + name[:-3], os.path.join(HERE, name))
                m = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(m)
                s.addTests(unittest.defaultTestLoader.loadTestsFromModule(m))
            except Exception:
                load_errors.append({"file": name, "error": traceback.format_exc(limit=3)[-2000:]})
    return s


class Result(unittest.TextTestResult):
    """unittest's result, keeping every test run, every test passed and, for each failure, the file of its last
    frame."""

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.ran, self.frames, self.passed = [], {}, []

    def startTest(self, test):
        self.ran.append(test.id())
        super().startTest(test)

    def addSuccess(self, test):
        self.passed.append(test.id())
        super().addSuccess(test)

    def addFailure(self, test, err):
        tb, last = err[2], None
        while tb is not None:
            if "__unittest" not in tb.tb_frame.f_globals:
                last = os.path.abspath(tb.tb_frame.f_code.co_filename)
            tb = tb.tb_next
        self.frames[test.id()] = last
        super().addFailure(test, err)


def main(argv):
    out = argv[argv.index("--json") + 1] if "--json" in argv else None
    load_errors = []
    s = suite(load_errors)
    res = unittest.TextTestRunner(verbosity=2, stream=sys.stdout, resultclass=Result).run(s)
    for e in load_errors:
        print("LOAD ERROR %s\n%s" % (e["file"], e["error"]))
    summary = {"tests": res.testsRun, "ran": res.ran, "passed": res.passed,
               "failures": [{"id": t.id(), "frame": res.frames.get(t.id())} for t, _ in res.failures],
               "errors": [t.id() for t, _ in res.errors], "skipped": [t.id() for t, _ in res.skipped],
               "load_errors": load_errors}
    print("PX tests: %d run, %d failed, %d errors, %d skipped, %d files not loaded"
          % (res.testsRun, len(res.failures), len(res.errors), len(res.skipped), len(load_errors)))
    if out:
        with io.open(out, "w", encoding="utf-8", newline="\n") as f:
            json.dump(summary, f, indent=1)
    return 0 if res.wasSuccessful() and not load_errors else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
