"""Run the gate's tests and record each test's result by name in a file (GF4R3, WF4b's W4).

    python3 -I -B cells/rotator/gate/tests/run_named.py RESULTS TESTS_DIR TOP_DIR

breaks.py reads RESULTS, not the tests' printed output: the fake generator of test_rule.py writes into the pipes and
the standard output of the process that runs the tests (its gate's parent), which broke up the "... ok" lines the
harness once read. RESULTS is opened, written and closed again for each result, so this process never holds it open:
a process of the tests cannot reach it through /proc/<this process>/fd, and nothing a test prints is read from it.
Its first line is "count N" (the tests found); then one line per result: "ok", "FAIL", "ERROR" or "skip", a tab, the
test's id ('module.Class.test'), and for a subTest a tab and its parameters.
"""
import sys
import unittest


def put(path, *fields):
    with open(path, "a", encoding="utf-8", newline="\n") as f:
        f.write("\t".join(str(x).replace("\t", " ").replace("\n", " ") for x in fields) + "\n")


def main(argv):
    path, start, top = argv
    suite = unittest.TestLoader().discover(start, top_level_dir=top)
    put(path, "count", suite.countTestCases())

    class Named(unittest.TextTestResult):
        def addSuccess(self, test):
            super().addSuccess(test)
            put(path, "ok", test.id())

        def addFailure(self, test, err):
            super().addFailure(test, err)
            put(path, "FAIL", test.id())

        def addError(self, test, err):
            super().addError(test, err)
            put(path, "ERROR", getattr(test, "id", lambda: str(test))())

        def addSkip(self, test, reason):
            super().addSkip(test, reason)
            put(path, "skip", test.id())

        def addSubTest(self, test, subtest, err):
            super().addSubTest(test, subtest, err)
            if err is not None:
                kind = "FAIL" if issubclass(err[0], test.failureException) else "ERROR"
                put(path, kind, test.id(), subtest._subDescription().strip("()"))

    r = unittest.TextTestRunner(stream=sys.stderr, verbosity=0, resultclass=Named).run(suite)
    return 0 if r.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
