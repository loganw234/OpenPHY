#!/usr/bin/env python3
"""Parcel F2's tests (CS1). From the tree's root:

    python3 -I -B cells/sampler/tests/run.py unit             the generator and its method; no simulator
    python3 -I -B cells/sampler/tests/run.py image [NAME ...]  the simulations and the kit figures, in the image
    python3 -I -B cells/sampler/tests/run.py all              both
    python3 -I -B cells/sampler/tests/run.py names NAME ...   the tests named (module, module.Class or module.Class.test)

NAME picks test classes of test_in_image.py by name (Corners, Supply, ...). Prints unittest's line for every test,
each image test's rows, and a last line `CS1 tests: N run, F failed, E errors, S skipped; in T s` (exit 0 only when
every test ran and passed, and none was skipped). At most three simulators at once (CS1_JOBS, default 3).
"""
import os
import sys
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def suite(kind, names):
    loader = unittest.TestLoader()
    s = unittest.TestSuite()
    if kind == "names":
        s.addTests(loader.loadTestsFromNames(names))
        return s
    if kind in ("unit", "all"):
        import test_generator
        s.addTests(loader.loadTestsFromModule(test_generator))
    if kind in ("image", "all"):
        import test_in_image
        if names:
            for n in names:
                s.addTests(loader.loadTestsFromTestCase(getattr(test_in_image, n)))
        else:
            s.addTests(loader.loadTestsFromModule(test_in_image))
    return s


def main(argv):
    if not argv or argv[0] not in ("unit", "image", "all", "names") or (argv[0] == "names" and len(argv) < 2):
        print(__doc__)
        return 2
    t0 = time.monotonic()
    s = suite(argv[0], argv[1:])
    r = unittest.TextTestRunner(stream=sys.stdout, verbosity=2).run(s)
    print("CS1 tests: %d run, %d failed, %d errors, %d skipped; in %.0f s"
          % (r.testsRun, len(r.failures), len(r.errors), len(r.skipped), time.monotonic() - t0))
    return 0 if r.wasSuccessful() and r.testsRun > 0 and not r.skipped else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
