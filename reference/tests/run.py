"""Runs the generator's tests, in the tool image:

    python3 -I -B reference/tests/run.py [--no-simulator] [--json <file>]

--no-simulator leaves out test_simulator.py. --json writes what ran, what failed, the file in which each failure was
raised, what ended in another exception and what was skipped (breaks.py reads it). The exit code is 0 only if every
test passed and none was skipped.
"""
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))


class Result(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super(Result, self).__init__(*args, **kwargs)
        self.ran, self.frames = [], {}

    def startTest(self, test):
        super(Result, self).startTest(test)
        self.ran.append(test.id())

    def addFailure(self, test, err):
        super(Result, self).addFailure(test, err)
        tb, last = err[2], None
        while tb is not None:                    # the last frame outside unittest: who raised the AssertionError
            name = tb.tb_frame.f_code.co_filename
            if os.path.dirname(unittest.__file__) != os.path.dirname(name):
                last = name
            tb = tb.tb_next
        self.frames[test.id()] = last


def main(argv):
    sys.path.insert(0, HERE)
    names = sorted(f[:-3] for f in os.listdir(HERE) if f.startswith("test_") and f.endswith(".py"))
    if "--no-simulator" in argv:
        names.remove("test_simulator")
    suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(n) for n in names)
    r = unittest.TextTestRunner(stream=sys.stdout, verbosity=2, resultclass=Result).run(suite)
    if "--json" in argv:
        with open(argv[argv.index("--json") + 1], "w", encoding="utf-8", newline="\n") as f:
            json.dump({"ran": r.ran, "failed": r.frames, "errors": [t.id() for t, _ in r.errors], "skipped": [t.id() for t, _ in r.skipped]}, f)
    return 0 if r.wasSuccessful() and not r.skipped and r.ran else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
