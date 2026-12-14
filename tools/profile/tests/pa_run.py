"""Runs some of parcel A's tests and writes what became of each, for the breaks (breaks.py).

    python3 -I -B tools/profile/tests/pa_run.py PATTERN NAME OUT.json

PATTERN is a test file of this directory (test_forms.py, ...); NAME, if not empty, keeps only the tests whose full name
holds it (as unittest's -k does). OUT.json gets, for each test that ran, its outcome:
- "ok": it passed;
- "fail": an assertion of the test failed (unittest's failure: an AssertionError, which `self.fail` raises too);
- "error": the test raised anything else (unittest's error), or a class's or module's set-up did (a name such as
  "setUpClass (test_profile.ProfileFigures)"), or the file could not be loaded;
- "skip": skipped (no test of parcel A skips; a skip is counted as a test gone).
A test with a subtest that failed is "fail"; one with a subtest that raised, and none that failed, is "error"; when a
test has outcomes of several kinds the strongest is kept (fail, then error, then skip, then ok). The file is written
last, with "complete": true; a run that ends before that leaves no whole record. The exit code is 0 whenever the
record is written, whatever the tests gave.
"""
import json
import os
import sys
import traceback
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
RANK = {"ok": 0, "skip": 1, "error": 2, "fail": 3}


class Recorder(unittest.TestResult):
    def __init__(self):
        unittest.TestResult.__init__(self)
        self.outcomes = {}

    def note(self, test, outcome, err=None):
        tid = test.id()
        old = self.outcomes.get(tid)
        detail = ""
        if err is not None:
            detail = "".join(traceback.format_exception(*err))[-3000:]
        if old is None or RANK[outcome] > RANK[old["outcome"]]:
            self.outcomes[tid] = {"outcome": outcome, "detail": detail}

    def addSuccess(self, test):
        unittest.TestResult.addSuccess(self, test)
        self.note(test, "ok")

    def addFailure(self, test, err):
        unittest.TestResult.addFailure(self, test, err)
        self.note(test, "fail", err)

    def addError(self, test, err):
        unittest.TestResult.addError(self, test, err)
        self.note(test, "error", err)

    def addSkip(self, test, reason):
        unittest.TestResult.addSkip(self, test, reason)
        self.note(test, "skip")

    # no test of parcel A is marked expectedFailure; were one, its failure is what it expects, and its pass is not
    def addExpectedFailure(self, test, err):
        unittest.TestResult.addExpectedFailure(self, test, err)
        self.note(test, "ok")

    def addUnexpectedSuccess(self, test):
        unittest.TestResult.addUnexpectedSuccess(self, test)
        self.note(test, "fail")

    def addSubTest(self, test, subtest, err):
        unittest.TestResult.addSubTest(self, test, subtest, err)
        if err is not None:
            # the subtest's outcome is its parent's: a failure if an assertion failed, else an error
            kind = "fail" if issubclass(err[0], test.failureException) else "error"
            self.note(test, kind, err)


def main(argv):
    if len(argv) != 4:
        sys.stderr.write("usage: pa_run.py PATTERN NAME OUT.json\n")
        return 2
    pattern, name, out = argv[1], argv[2], argv[3]
    loader = unittest.TestLoader()
    if name:
        loader.testNamePatterns = ["*%s*" % name]
    suite = loader.discover(HERE, pattern=pattern, top_level_dir=HERE)
    result = Recorder()
    suite.run(result)
    # a test that ran and recorded nothing (it cannot be: every test ends in one of the calls above) would be absent
    record = {"pattern": pattern, "name": name, "outcomes": result.outcomes, "ran": result.testsRun, "complete": True}
    tmp = out + ".part"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(record, f, indent=1, sort_keys=True)
    os.replace(tmp, out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
