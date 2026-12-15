"""Tests of some of calib/compare.py: effective_r, value, r_reference, scale_line, summary, the refusal of a used
work directory, and (in the image) its reading of SG13G2's ITF, the stack and the resistances its references rest
on. No test runs compare.py's structures, its field solve, scaled_copy over a kit's file, or main() past the
refusal. Who worked each expected value is said where it is typed."""
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
CALIB = os.path.dirname(HERE)
sys.path.insert(0, CALIB)
import compare  # noqa: E402

IN_IMAGE = bool(os.environ.get("PDK_ROOT")) and shutil.which("magic") is not None


class Resistance(unittest.TestCase):
    def test_networks(self):
        # worked by hand (PX, round 1; the verifier WPX redid each, its T6 row 1): one 5 ohm; 2 + 3 in series; 4 and
        # 4 in parallel, 2; (1 + 1) in parallel with 2, 1; the bridge as said below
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


class Resistances(unittest.TestCase):
    def test_r_reference(self):
        # worked by PX2: 2 x 0.110 + 3 x 0.088 + 1 x 9 = 9.484; 2 x 0.135 + 3 x 0.103 + 1 x 20 = 20.579
        info = {"squares_m1": 2.0, "squares_m2": 3.0, "vias": 1}
        self.assertAlmostEqual(compare.r_reference(info, {"Metal1": 0.110, "Metal2": 0.088, "Via1": 9.0}), 9.484, places=12)
        self.assertAlmostEqual(compare.r_reference(info, {"Metal1": 0.135, "Metal2": 0.103, "Via1": 20.0}), 20.579, places=12)
        # r_straight's 200 squares of Metal1 alone: 200 x 0.110 = 22.0
        self.assertAlmostEqual(compare.r_reference({"squares_m1": 200.0}, {"Metal1": 0.110, "Metal2": 0.088, "Via1": 9.0}), 22.0, places=12)


class ScaleLine(unittest.TestCase):
    def test_cases(self):
        # each line and what scale_line must make of it, worked by PX2 from scale_line's docstring
        cases = [("defaultsidewall m2 2", {"defaultsidewall": 2.0}, "defaultsidewall m2 4.0", 1),
                 ("defaultareacap m1 0.5", {"defaultareacap": 3.0}, "defaultareacap m1 1.5", 1),
                 ("defaultoverlap allm2 metal2 allm1 metal1 12", {"defaultoverlap": 3.0},
                  "defaultoverlap allm2 metal2 allm1 metal1 36.0", 1),
                 ("  defaultperimeter m1 1.5  ", {"defaultperimeter": 2.0}, "  defaultperimeter m1 3.0  ", 1),
                 ("defaultperimeter m1 1.5", {"defaultareacap": 2.0}, "defaultperimeter m1 1.5", 0),
                 ("defaultsidewall m1", {"defaultsidewall": 2.0}, "defaultsidewall m1", 0),
                 ("", {"defaultsidewall": 2.0}, "", 0)]
        for line, factors, want, n in cases:
            self.assertEqual(compare.scale_line(line, factors), (want, n), line)


class Summary(unittest.TestCase):
    def test_cases(self):
        # the records and the lines summary() must print, worked by PX2 from summary()'s docstring: five figures
        # both give (0/0 and a None are not), three apart (1.1001, 2942/1.9 and 5/0); 1.0999 is not apart
        rec = lambda m, k, f="C a-b aF", **kw: dict({"kit": "k", "structure": "s", "figure": f, "magic": m, "kpex": k}, **kw)
        results = [rec(1.0, 1.0, mesh_apart_pct=0.5), rec(1.1001, 1.0, mesh_apart_pct=-1.06), rec(1.0999, 1.0, mesh_apart_pct=0.2),
                   rec(0.0, 0.0), rec(2942.0, 1.9), rec(None, 1.0), rec(5.0, 0.0), {"kit": "k", "structure": "s", "copy": "x", "ratio": 2.0}]
        self.assertEqual(compare.summary(results), [
            "APART k          s            C a-b aF       magic       1.10 kpex       1.00 magic/kpex 1.100",
            "APART k          s            C a-b aF       magic    2942.00 kpex       1.90 magic/kpex 1548.421",
            "APART k          s            C a-b aF       magic       5.00 kpex       0.00 magic/kpex -",
            "SUMMARY extractors: 5 ROW figures given by both Magic and KLayout-PEX, 3 of them more than 10 % apart",
            "SUMMARY mesh: the finer and the coarser mesh at most 1.06 % apart over 3 ROW figures (k s C a-b aF)"])


class UsedDirectory(unittest.TestCase):
    def test_refused(self):
        d = tempfile.mkdtemp(prefix="pxtest-cmp-")
        saved = os.environ.get("PDK_ROOT")
        try:
            # PDK_ROOT is cleared so that, were the refusal gone, main() would stop at once (FlowFault), not run
            os.environ["PDK_ROOT"] = ""
            with open(os.path.join(d, "old.ext"), "w") as f:
                f.write("x\n")
            for path in (d, os.path.join(d, "old.ext")):
                try:
                    compare.main([path])
                    got = None
                except Exception as exc:
                    got = exc
                self.assertIsInstance(got, compare.CompareFault, path)
            self.assertEqual(os.listdir(d), ["old.ext"])
        finally:
            if saved is None:
                os.environ.pop("PDK_ROOT", None)
            else:
                os.environ["PDK_ROOT"] = saved
            shutil.rmtree(d)


@unittest.skipUnless(IN_IMAGE, "needs the tool image")
class ItfResistance(unittest.TestCase):
    def test_sg13g2(self):
        # sg13g2_typ.itf: 'CONDUCTOR Metal1 { ... RPSQ=0.110 }', 'CONDUCTOR Metal2 { ... RPSQ=0.088 }',
        # 'VIA Via1 { FROM=Metal1 TO=Metal2 AREA=0.0361 RPV=9 }' (quoted by the verifier WPX's run H from the file)
        got = compare.itf_resistance("ihp-sg13g2")
        self.assertEqual((got["Metal1"], got["Metal2"], got["Via1"]), (0.110, 0.088, 9.0))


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
