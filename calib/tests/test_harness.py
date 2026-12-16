"""Tests of the break harness, calib/tests/breaks.py: classify() on a made run of each kind it names, own_frame() on
one frame it takes and five it does not, the refusal of an --only that chooses nothing, the breaks an --only, the
default and --probes choose, and every id once. Pure Python (no copy is made, no test run). What these do not hold:
make_copy(), try_break(), run_tests() and main()'s counting past the choice, which only the harness's own runs show
(calib/README.md says so). Every case was worked by PX3 (round 3) from classify()'s, own_frame()'s and choose()'s
own lines, for the verifier WPX2's finding 15."""
import contextlib
import io
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
CALIB = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import breaks  # noqa: E402

OWN = os.path.join(CALIB, "tests", "test_x.py")          # a frame in a test file of the copy
CODE = os.path.join(CALIB, "flow.py")                      # a frame in the code under test
AIM = "px_test_x.T.test_a"


def run(failures=(), errors=(), ran=("px_test_x.T.test_a", "px_test_x.T.test_b"), load_errors=()):
    return {"failures": [{"id": t, "frame": f} for t, f in failures], "errors": list(errors), "ran": list(ran),
            "load_errors": [{"file": n, "error": "x"} for n in load_errors]}


BASE = run()


class Classify(unittest.TestCase):
    def test_each_kind(self):
        cases = [  # (what the made run holds, the kind classify() must give)
            (run(failures=[(AIM, OWN)]), "assertion"),
            (run(failures=[(AIM, OWN)], errors=[AIM]), "assertion"),
            (run(errors=[AIM]), "error"),
            (run(failures=[(AIM, CODE)]), "failure in code under test"),
            (run(failures=[(AIM, None)]), "failure in code under test"),
            (run(ran=["px_test_x.T.test_a"]), "tests gone"),
            (run(load_errors=["test_y.py"]), "tests gone"),
            (run(failures=[("px_test_x.T.test_b", OWN)]), "failure not aimed"),
            (run(errors=["px_test_x.T.test_b"]), "error not aimed"),
            (run(), "nothing"),
        ]
        for res, want in cases:
            kind, _ = breaks.classify(CALIB, BASE, res, [AIM])
            self.assertEqual(kind, want, res)

    def test_own_frame(self):
        # a test file of the copy's calib/tests/ only: not the code under test, not another file there (run.py), not
        # a test file outside calib/tests/, not none, not an empty name
        self.assertTrue(breaks.own_frame(CALIB, OWN))
        for frame in (CODE, os.path.join(CALIB, "tests", "run.py"), os.path.join(CALIB, "test_x.py"), None, ""):
            self.assertFalse(breaks.own_frame(CALIB, frame), frame)


class Choice(unittest.TestCase):
    def test_refused(self):
        # an --only of an id no break has, of none, of a probe's id without --probes, and of a break's id with it:
        # main() exits 2 before any copy is made
        for argv in (["--only", "NOSUCH"], ["--only", ""], ["--only"], ["--only", "F1,NOSUCH"], ["--only", "W1"],
                     ["--probes", "--only", "F1"]):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                got = breaks.main(argv)
            self.assertEqual(got, 2, argv)
            self.assertIn("no break is tried", out.getvalue(), argv)

    def test_chosen(self):
        self.assertEqual([b[0] for b in breaks.choose(["--only", "F1,R1"])[0]], ["F1", "R1"])
        self.assertEqual([b[0] for b in breaks.choose([])[0]], [b[0] for b in breaks.BREAKS])
        self.assertEqual([b[0] for b in breaks.choose(["--probes"])[0]], ["W1", "W6", "W7"])
        self.assertEqual(len({b[0] for b in breaks.BREAKS + breaks.PROBES}), len(breaks.BREAKS) + len(breaks.PROBES))


if __name__ == "__main__":
    unittest.main()
