"""Tests of calib/compare.py's own arithmetic and its reading of SG13G2's ITF (the reading its references rest on)."""
import os
import shutil
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
CALIB = os.path.dirname(HERE)
sys.path.insert(0, CALIB)
import compare  # noqa: E402

IN_IMAGE = bool(os.environ.get("PDK_ROOT")) and shutil.which("magic") is not None


class Resistance(unittest.TestCase):
    def test_networks(self):
        cases = [([("a", "b", 5.0)], 5.0),
                 ([("a", "m", 2.0), ("m", "b", 3.0)], 5.0),
                 ([("a", "b", 4.0), ("b", "a", 4.0)], 2.0),
                 ([("a", "m", 1.0), ("m", "b", 1.0), ("a", "b", 2.0)], 1.0),
                 # a balanced bridge: a-c 1, a-d 1, c-b 1, d-b 1, c-d 7: 1 ohm, the bridge carrying nothing
                 ([("a", "c", 1.0), ("a", "d", 1.0), ("c", "b", 1.0), ("d", "b", 1.0), ("c", "d", 7.0)], 1.0)]
        for res, want in cases:
            self.assertAlmostEqual(compare.effective_r(res, "a", "b"), want, places=9, msg=repr(res))

    def test_not_joined(self):
        self.assertIsNone(compare.effective_r([("a", "m", 1.0)], "a", "b"))
        self.assertIsNone(compare.effective_r([], "a", "b"))
        self.assertIsNone(compare.effective_r([("x", "b", 1.0)], "a", "b"))


class Values(unittest.TestCase):
    def test_values(self):
        cases = [("1f", 1e-15), ("0.17704p", 0.17704e-12), ("68.613", 68.613), ("2meg", 2e6), ("3MEG", 3e6), ("1e-15", 1e-15),
                 ("4.5n", 4.5e-9), ("7u", 7e-6), ("2m", 2e-3), ("1k", 1e3), ("1a", 1e-18), ("1g", 1e9), ("1t", 1e12)]
        for tok, want in cases:
            self.assertAlmostEqual(compare.value(tok) / want, 1.0, places=12, msg=tok)
        for tok in ("1fF", "x", "", "1q"):
            with self.assertRaises(compare.CompareFault, msg=tok):
                compare.value(tok)


@unittest.skipUnless(IN_IMAGE, "needs the tool image")
class Stack(unittest.TestCase):
    def test_sg13g2_reading(self):
        interfaces, cond, ground_er, _ = compare.itf_stack("ihp-sg13g2")
        # sg13g2_typ.itf from its foot: fox 0.4 (er 3.95), nitride 0.05 (6.5), dummyOx 0.59 (4.1), ox1 0.96, ox2 1.03,
        # ox3 1.03; each metal at the foot of the dielectric just above it in the file
        for name, (y0, y1, er) in (("Metal1", (1.04, 1.46, 4.1)), ("Metal2", (2.00, 2.49, 4.1)), ("Metal3", (3.03, 3.52, 4.1))):
            self.assertAlmostEqual(cond[name][0], y0, places=9, msg=name)
            self.assertAlmostEqual(cond[name][1], y1, places=9, msg=name)
            self.assertEqual(cond[name][2], er, name)
        self.assertEqual(ground_er, 3.95)
        self.assertEqual([(round(i["y"], 6), i["below"], i["above"]) for i in interfaces][:2], [(0.4, 3.95, 6.5), (0.45, 6.5, 4.1)])
        self.assertAlmostEqual(cond["Metal2"][0] - cond["Metal1"][1], 0.54, places=9)


if __name__ == "__main__":
    unittest.main()
