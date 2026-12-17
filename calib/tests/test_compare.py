"""Tests of some of calib/compare.py: effective_r (with its pivot floor), value, read_net's absent pair,
r_reference, scale_line, summary, main()'s refusal of a used work directory, and (in the image) check_layers() on
both kits and its reading of SG13G2's ITF, the stack and the resistances its references rest on. No test runs
compare.py's structures, its field solve, FasterCap, scaled_copy over a kit's file, or main() past check_layers()
(a used directory is refused; an empty one is taken, and main() then stops at the kit's files, PDK_ROOT cleared).

Where an expected value is typed, a comment names the writer whose commit typed it (PX: round 1, commit bac8302;
PX2: round 2; PX3: round 3) and what it was worked from. A test that waits for a refusal takes it only as the
exception it names (CompareFault, or flow's FlowFault where main() reaches the flow) with its words (but
Values.test_values's four tokens refused, which take CompareFault alone); any other exception is an error of the
test. Values.test_two_points_end_in_value_error waits for value()'s ValueError, which is no refusal. The two
exceptions a test names and turns into its own failure are Summary.test_cases's TypeError, the case that test holds
(summary() must never divide a figure that is None), and UsedDirectory.test_refused's FlowFault, which main() raises
past a used work directory (PDK_ROOT cleared)."""
import io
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
        # typed by PX (round 1): a node not reaching b, no resistor, a resistor not touching a: each None
        self.assertIsNone(compare.effective_r([("a", "m", 1.0)], "a", "b"))
        self.assertIsNone(compare.effective_r([], "a", "b"))
        self.assertIsNone(compare.effective_r([("x", "b", 1.0)], "a", "b"))

    def test_pivot_floor(self):
        # the floor `abs(pivot) < 1e-30` (effective_r): one resistor a-b, its conductance the one pivot. At
        # R = 9.999999999999999e29, 1 / R is 1e-30 as a float: at the floor, solved (R back, to 12 places); at
        # R = 1e30, 1 / R is the float just below 1e-30: None; at R = 1e31, None (PX3, for the verifier WPX2's
        # finding 11 (a); each 1 / R worked in Python's floats by PX3)
        at = 9.999999999999999e29
        self.assertEqual(1.0 / at, 1e-30)
        self.assertLess(1.0 / 1e30, 1e-30)
        r = compare.effective_r([("a", "b", at)], "a", "b")
        self.assertIsNotNone(r, "a conductance of 1e-30, at the floor, not solved")
        self.assertAlmostEqual(r / at, 1.0, places=12)
        self.assertIsNone(compare.effective_r([("a", "b", 1e30)], "a", "b"))
        self.assertIsNone(compare.effective_r([("a", "b", 1e31)], "a", "b"))


class Values(unittest.TestCase):
    def test_values(self):
        # typed by PX (round 1) from SUFFIX and value()'s pattern: 13 read, each with its scale (68.613 and 1e-15
        # with none); 4 refused
        cases = [("1f", 1e-15), ("0.17704p", 0.17704e-12), ("68.613", 68.613), ("2meg", 2e6), ("3MEG", 3e6), ("1e-15", 1e-15),
                 ("4.5n", 4.5e-9), ("7u", 7e-6), ("2m", 2e-3), ("1k", 1e3), ("1a", 1e-18), ("1g", 1e9), ("1t", 1e12)]
        for tok, want in cases:
            self.assertAlmostEqual(compare.value(tok) / want, 1.0, places=12, msg=tok)
        for tok in ("1fF", "x", "", "1q"):
            with self.assertRaises(compare.CompareFault, msg=tok):
                compare.value(tok)

    def test_two_points_end_in_value_error(self):
        # `1.2.3` matches value()'s pattern ([0-9.]+) and float() refuses it: a ValueError, not CompareFault
        # (calib/README.md states it; PX3, for the verifier WPX2's finding 17)
        with self.assertRaises(ValueError):
            compare.value("1.2.3")


class Reader(unittest.TestCase):
    def test_absent_pair_reads_zero(self):
        # compare.py's own reader is not the gate's: a pair with no card reads 0.0, not a refusal (calib/README.md
        # states it; PX3, for the verifier WPX2's finding 17)
        d = tempfile.mkdtemp(prefix="pxtest-net-")
        try:
            path = os.path.join(d, "n.spice")
            with io.open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(".subckt c a b\nC0 a b 1f\nC1 a 0 2f\n.ends\n")
            caps, res = compare.read_net(path)
            self.assertEqual((compare.cap(caps, "a", "b"), compare.cap(caps, "b", "0"), res), (1e-15, 0.0, []))
        finally:
            shutil.rmtree(d)


class Resistances(unittest.TestCase):
    def test_r_reference(self):
        # worked by PX2: 2 x 0.110 + 3 x 0.088 + 1 x 9 = 9.484; 2 x 0.135 + 3 x 0.103 + 1 x 20 = 20.579
        info = {"squares_m1": 2.0, "squares_m2": 3.0, "vias": 1}
        self.assertAlmostEqual(compare.r_reference(info, {"Metal1": 0.110, "Metal2": 0.088, "Via1": 9.0}), 9.484, places=12)
        self.assertAlmostEqual(compare.r_reference(info, {"Metal1": 0.135, "Metal2": 0.103, "Via1": 20.0}), 20.579, places=12)
        # r_straight's 200 squares of Metal1 alone: 200 x 0.110 = 22.0 (PX2)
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
        # The records and the lines summary() must print, worked from summary()'s docstring and its guard (the
        # first eight by PX2, the other seven by PX3). The fifteen records, by (Magic, KLayout-PEX), in order:
        #   1 (1.0, 1.0), mesh 0.5: given by both, not apart;
        #   2 (1.1001, 1.0), mesh -1.06: apart;
        #   3 (1.0999, 1.0), mesh 0.2: not apart;
        #   4 (0.0, 0.0): both 0, not counted (the guard's `m == 0 and k == 0`);
        #   5 (2942.0, 1.9): apart;
        #   6 (None, 1.0): Magic gives none, not counted (`not isinstance(m, float)`);
        #   7 (5.0, 0.0): counted (only one is 0: the guard's `and`), apart, KLayout-PEX giving 0;
        #   8 a record with no "figure", no Magic and no KLayout-PEX (a copy's ratio): not counted;
        #   9 a record with no "figure", (2.0, 2.0): not counted (`"figure" not in r`, alone);
        #  10 (1.0, None): KLayout-PEX gives none, not counted (`not isinstance(k, float)`, alone);
        #  11 (0.0, 1.0): counted (only one is 0), apart;
        #  12 (1.1, 1.0): apart, |1.1 / 1.0 - 1| being 0.10000000000000009 as a float;
        #  13 (1.0999999999999999, 1.0), the float below 1.1: not apart (0.09999999999999987);
        #  14 (0.9, 1.0): not apart, |0.9 - 1| being 0.09999999999999998;
        #  15 (0.8999999999999999, 1.0), the float below 0.9: apart (0.10000000000000009).
        # Given by both: 1, 2, 3, 5, 7, 11, 12, 13, 14, 15 (10); apart: 2, 5, 7, 11, 12, 15 (6). 0.10 as a float is
        # 3602879701896397 x 2^-55, an odd multiple, and no |m / k - 1| can equal it (for m / k in [0.5, 2) it lies
        # on a grid of 2^-53 or 2^-52; elsewhere it is above 0.5), so `>` cannot be told from `>=` by any record:
        # 12-15 are the cases nearest the bound with k = 1.0, on each side, above 1 and below. The mesh: 1.06 % over
        # 3 (records 1-3). Records 6 and 10 hold that a None is never divided: summary() ending in a TypeError is
        # this test's failure.
        rec = lambda m, k, f="C a-b aF", **kw: dict({"kit": "k", "structure": "s", "figure": f, "magic": m, "kpex": k}, **kw)
        results = [rec(1.0, 1.0, mesh_apart_pct=0.5), rec(1.1001, 1.0, mesh_apart_pct=-1.06), rec(1.0999, 1.0, mesh_apart_pct=0.2),
                   rec(0.0, 0.0), rec(2942.0, 1.9), rec(None, 1.0), rec(5.0, 0.0), {"kit": "k", "structure": "s", "copy": "x", "ratio": 2.0},
                   {"kit": "k", "structure": "s", "magic": 2.0, "kpex": 2.0}, rec(1.0, None), rec(0.0, 1.0), rec(1.1, 1.0),
                   rec(1.0999999999999999, 1.0), rec(0.9, 1.0), rec(0.8999999999999999, 1.0)]
        self.assertEqual(len(results), 15)
        try:
            got = compare.summary(results)
        except TypeError as exc:
            self.fail("summary() ended in TypeError: %s" % exc)
        self.assertEqual(got, [
            "APART k          s            C a-b aF       magic       1.10 kpex       1.00 magic/kpex 1.100",
            "APART k          s            C a-b aF       magic    2942.00 kpex       1.90 magic/kpex 1548.421",
            "APART k          s            C a-b aF       magic       5.00 kpex       0.00 magic/kpex -",
            "APART k          s            C a-b aF       magic       0.00 kpex       1.00 magic/kpex 0.000",
            "APART k          s            C a-b aF       magic       1.10 kpex       1.00 magic/kpex 1.100",
            "APART k          s            C a-b aF       magic       0.90 kpex       1.00 magic/kpex 0.900",
            "SUMMARY extractors: 10 ROW figures given by both Magic and KLayout-PEX, 6 of them more than 10 % apart",
            "SUMMARY mesh: the finer and the coarser mesh at most 1.06 % apart over 3 ROW figures (k s C a-b aF)"])


class UsedDirectory(unittest.TestCase):
    def test_refused(self):
        # typed by PX2 (round 2): a directory holding a file, and a file, each refused with nothing written; PX3: an
        # empty directory taken (main() goes on to the kit's files and stops there, PDK_ROOT cleared, the directory
        # still empty)
        d = tempfile.mkdtemp(prefix="pxtest-cmp-")
        saved = os.environ.get("PDK_ROOT")
        try:
            # PDK_ROOT is cleared so that, were the refusal gone, main() would stop at once (the flow's FlowFault
            # 'PDK_ROOT is not set'), not run: that FlowFault is the case this test holds, and is turned into its
            # failure; any other exception is an error of the test
            os.environ["PDK_ROOT"] = ""
            with open(os.path.join(d, "old.ext"), "w") as f:
                f.write("x\n")
            for path in (d, os.path.join(d, "old.ext")):
                try:
                    with self.assertRaises(compare.CompareFault, msg=path) as cm:
                        compare.main([path])
                except compare.flow.FlowFault as exc:
                    self.fail("%s: a used work directory was taken, main() going on to the kit's files: %s" % (path, exc))
                self.assertIn("is not a new or empty directory", str(cm.exception), path)
            self.assertEqual(os.listdir(d), ["old.ext"])
            empty = os.path.join(d, "empty")
            os.mkdir(empty)
            with self.assertRaises(compare.flow.FlowFault) as cm:
                compare.main([empty])
            self.assertIn("PDK_ROOT is not set to a directory", str(cm.exception))
            self.assertEqual(os.listdir(empty), [])
        finally:
            if saved is None:
                os.environ.pop("PDK_ROOT", None)
            else:
                os.environ["PDK_ROOT"] = saved
            shutil.rmtree(d)


@unittest.skipUnless(IN_IMAGE, "needs the tool image")
class KitLayers(unittest.TestCase):
    def test_lines_stand_in_the_kits_files(self):
        # check_layers() on both kits: every 'calma <layer> <n> <m>' line of KITS stands in the kit's Magic files
        # (CompareFault otherwise); test_flow.py's InImage draws on those layers (PX3, for the verifier WPX2's
        # finding 11 (c): the lines its comment quotes are now looked for in the kit's files at each test run)
        for kit in ("ihp-sg13g2", "sky130A"):
            compare.check_layers(kit)


@unittest.skipUnless(IN_IMAGE, "needs the tool image")
class ItfResistance(unittest.TestCase):
    def test_sg13g2(self):
        # sg13g2_typ.itf: 'CONDUCTOR Metal1 { ... RPSQ=0.110 }', 'CONDUCTOR Metal2 { ... RPSQ=0.088 }',
        # 'VIA Via1 { FROM=Metal1 TO=Metal2 AREA=0.0361 RPV=9 }' (quoted by the verifier WPX's run H from the file;
        # typed here by PX2, round 2); of these, the two RPSQ and the RPV are held here, AREA is not read
        got = compare.itf_resistance("ihp-sg13g2")
        self.assertEqual((got["Metal1"], got["Metal2"], got["Via1"]), (0.110, 0.088, 9.0))


@unittest.skipUnless(IN_IMAGE, "needs the tool image")
class Stack(unittest.TestCase):
    def test_sg13g2_reading(self):
        interfaces, cond, ground_er, _ = compare.itf_stack("ihp-sg13g2")
        # typed by PX (round 1) from sg13g2_typ.itf, from its foot: fox 0.4 (er 3.95), nitride 0.05 (6.5), dummyOx
        # 0.59 (4.1), ox1 0.96, ox2 1.03, ox3 1.03; each metal at the foot of the dielectric just above it in the file
        # (so ox3's own thickness stands in no figure below: only its foot, 3.03, Metal3's)
        for name, (y0, y1, er) in (("Metal1", (1.04, 1.46, 4.1)), ("Metal2", (2.00, 2.49, 4.1)), ("Metal3", (3.03, 3.52, 4.1))):
            self.assertAlmostEqual(cond[name][0], y0, places=9, msg=name)
            self.assertAlmostEqual(cond[name][1], y1, places=9, msg=name)
            self.assertEqual(cond[name][2], er, name)
        self.assertEqual(ground_er, 3.95)
        self.assertEqual([(round(i["y"], 6), i["below"], i["above"]) for i in interfaces][:2], [(0.4, 3.95, 6.5), (0.45, 6.5, 4.1)])
        self.assertAlmostEqual(cond["Metal2"][0] - cond["Metal1"][1], 0.54, places=9)


if __name__ == "__main__":
    unittest.main()
