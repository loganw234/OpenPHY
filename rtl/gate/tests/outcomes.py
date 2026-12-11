#!/usr/bin/env python3
"""Runs the tests of the gate in the tree this file is in and prints the outcome of every test and every subTest.

    python -I -B rtl/gate/tests/outcomes.py

The last line of the output is `OUTCOMES <json>`: {test id: "pass" | "fail" | "error" | "skip"}. A subTest has its own
id (the test's id and its parameters); "fail" is a failed assertion, "error" any other exception. A test with a subTest
that failed by an assertion is "fail" itself; one whose subTests only errored is "error". mutate.py reads this line.
"""
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))


class Record(unittest.TestResult):
    def __init__(self):
        super().__init__()
        self.out = {}

    def addSuccess(self, test):
        super().addSuccess(test)
        self.out.setdefault(test.id(), "pass")

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self.out[test.id()] = "fail"

    def addError(self, test, err):
        super().addError(test, err)
        self.out[test.id()] = "error"

    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        self.out[test.id()] = "skip"

    def addSubTest(self, test, subtest, err):
        super().addSubTest(test, subtest, err)
        if err is None:
            self.out.setdefault(subtest.id(), "pass")
        else:
            kind = "fail" if issubclass(err[0], test.failureException) else "error"
            self.out[subtest.id()] = kind
            # brief-GD10 E.2: the test is "fail" when a subTest failed by an assertion, "error" when they only errored
            if self.out.get(test.id()) != "fail":
                self.out[test.id()] = kind


def main():
    sys.path.insert(0, ROOT)
    suite = unittest.defaultTestLoader.discover(HERE, top_level_dir=ROOT)
    rec = Record()
    suite.run(rec)
    for test, tb in (rec.failures + rec.errors)[:40]:
        sys.stdout.write("NOT PASSED %s\n  %s\n" % (test.id(), tb.strip().splitlines()[-1][:300]))
    sys.stdout.write("OUTCOMES " + json.dumps(rec.out, sort_keys=True) + "\n")
    return 0 if not (rec.failures or rec.errors) else 1


if __name__ == "__main__":
    sys.exit(main())
