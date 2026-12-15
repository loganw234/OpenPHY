"""Runs parcel X's tests (calib/tests/test_*.py) and prints, at the end, one line of counts.

    python -I env/run -- python3 -I -B calib/tests/run.py [--json OUT]

With --json it also writes {"tests": n, "failures": [ids], "errors": [ids], "skipped": [ids]}: a failure is a test's
own assertion, an error anything else (the break harness, calib/tests/breaks.py, counts only failures as catches).
"""
import importlib.util
import io
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))


def suite():
    s = unittest.TestSuite()
    for name in sorted(os.listdir(HERE)):
        if name.startswith("test_") and name.endswith(".py"):
            spec = importlib.util.spec_from_file_location("px_" + name[:-3], os.path.join(HERE, name))
            m = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(m)
            s.addTests(unittest.defaultTestLoader.loadTestsFromModule(m))
    return s


def main(argv):
    out = argv[argv.index("--json") + 1] if "--json" in argv else None
    res = unittest.TextTestRunner(verbosity=2, stream=sys.stdout).run(suite())
    summary = {"tests": res.testsRun, "failures": [t.id() for t, _ in res.failures], "errors": [t.id() for t, _ in res.errors],
               "skipped": [t.id() for t, _ in res.skipped]}
    print("PX tests: %d run, %d failed, %d errors, %d skipped" % (res.testsRun, len(res.failures), len(res.errors), len(res.skipped)))
    if out:
        with io.open(out, "w", encoding="utf-8", newline="\n") as f:
            json.dump(summary, f, indent=1)
    return 0 if res.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
