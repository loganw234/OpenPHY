"""Tests of calib/ring.py: the taps, the inputs each deck sets, the reduction, and what `predict` refuses. Pure
Python (the published netlist and calib/ring_sim.json are read; nothing is simulated).

Who worked each expected value is said where it is typed. Each refusal of `predict` is tried at every one of the 14
taps where it is a check of a tap, and each looks for the file predict must not write."""
import copy
import io
import json
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
CALIB = os.path.dirname(HERE)
sys.path.insert(0, CALIB)
import ring  # noqa: E402

SHA, BODIES = ring.bodies()


class Taps(unittest.TestCase):
    def test_taps_and_clksel(self):
        # ring_osc.v: TAP00..TAP13 = 2,2,2,2,4,4,4,4,8,8,8,16,32,64 after the head; vgaringosc.v: tap = clksel - 2
        self.assertEqual(ring.taps(), [(3, 2), (5, 3), (7, 4), (9, 5), (13, 6), (17, 7), (21, 8), (25, 9), (33, 10),
                                       (41, 11), (49, 12), (65, 13), (97, 14), (161, 15)])


class Levels(unittest.TestCase):
    def levels(self, tap):
        return BODIES[tap]["counts"]["levels"]

    def test_inputs_reached(self):
        for tap in BODIES:
            self.assertEqual(BODIES[tap]["counts"]["inputs"], ["ena", "rst_n", "ui_in[0]", "ui_in[1]", "ui_in[2]", "ui_in[3]"])

    def test_clksel_bits_each_tap(self):
        # typed by PX (round 1) from clksel = tap index + 2 (the design's source, as calib/README.md says), clksel
        # on ui_in[3:0], bit 0 first, a 1 as 3.3 V; the verifier WPX redid all 14 rows (its T6 row 38)
        hi, lo = "DC 3.3", "DC 0"
        want = {3: (lo, hi, lo, lo), 5: (hi, hi, lo, lo), 7: (lo, lo, hi, lo), 9: (hi, lo, hi, lo), 13: (lo, hi, hi, lo),
                17: (hi, hi, hi, lo), 21: (lo, lo, lo, hi), 25: (hi, lo, lo, hi), 33: (lo, hi, lo, hi), 41: (hi, hi, lo, hi),
                49: (lo, lo, hi, hi), 65: (hi, lo, hi, hi), 97: (lo, hi, hi, hi), 161: (hi, hi, hi, hi)}
        for tap, bits in sorted(want.items()):
            lv = self.levels(tap)
            self.assertEqual(tuple(lv["ui_in[%d]" % b] for b in range(4)), bits, tap)

    def test_enable_and_reset(self):
        for tap in BODIES:
            lv = self.levels(tap)
            self.assertEqual(lv["ena"], "DC 3.3")
            self.assertEqual(lv["rst_n"], "PULSE(0 3.3 1e-10 50p 50p 1 2)")

    def test_measure_and_corner(self):
        body = BODIES[3]["body"]
        for line in (".meas tran t2 when v(ringhead)=1.65 rise=2", ".meas tran t3 when v(ringhead)=1.65 rise=3",
                     ".meas tran t4 when v(ringhead)=1.65 rise=4", "Vpx_vdd vpwr 0 DC 3.3", ".option autostop"):
            self.assertIn(line, body.split("\n"))
        self.assertEqual(ring.CORNER, {"process_section": "typical", "supply_v": 3.3, "temperature_c": 25.0})
        self.assertEqual(ring.KIT, "gf180mcuD")


class Reduction(unittest.TestCase):
    def test_counts(self):
        # as found by `calib/ring.py reduce` on the published netlist (sha256 375a0075...); a change in the reduction
        # moves them
        c = BODIES[3]["counts"]
        self.assertEqual((c["transistors_in_cone"], c["loads"], c["r_cards"], c["c_cards"], c["c_cards_other_node_outside"]),
                         (878, 36, 270, 3759, 1428))
        for tap in BODIES:
            self.assertEqual({k: v for k, v in BODIES[tap]["counts"].items() if k != "levels"},
                             {k: v for k, v in c.items() if k != "levels"})

    def test_netlist_hash(self):
        self.assertEqual(SHA, "375a0075825b4bc3af53bae0c090d2af17eb632adb1fcb61fe938eab8e47a909")

    def test_card_counts(self):
        # the published netlist's cards by kind, continuation lines joined: 8025 X, 30159 R, 48866 C. Counted by the
        # verifier WPX by first character over the file (its run H) and the same in calib/gate/authority.json's text
        # ("8025 transistors, 48866 C, 30159 R", not read here); `calib/ring.py reduce` prints them
        net = ring.read_netlist()
        self.assertEqual((len(net[2]), len(net[3]), len(net[4])), (8025, 30159, 48866))

    def test_loads_tied_to_supply(self):
        net = ring.read_netlist()
        red = ring.reduce(net)
        body = BODIES[3]["body"].split("\n")
        names = {l.split()[0]: l.split() for l in body if l.startswith("X")}
        for i in red["loads"]:
            t = names[net[2][i][0]]
            self.assertIn(t[1], ("vpwr", "0"))
            self.assertEqual(t[1], t[3])
            self.assertEqual(t[1], t[4])
        for i in red["cone_tx"]:
            self.assertIn(net[2][i][0], names)

    def test_no_measured_table_read(self):
        # five strings of the measurement's table and fit: holds that these do not stand in ring.py's source, not
        # that no figure of the measurement does (0.24 or a figure written another way passes it)
        src = io.open(os.path.join(CALIB, "ring.py"), encoding="utf-8").read()
        for word in ("sweep_div8", "measurements", "f_ring_Hz", "0.240", "4.19"):
            self.assertNotIn(word, src)


TAPS = [str(t) for t, _ in ring.taps()]


class Predict(unittest.TestCase):
    """predict on the kept record and on records changed one thing at a time. Each test but the first takes the
    bodies built once at the module's import (ring.bodies() is set to give them back, so as not to read the netlist
    again at each of some two hundred calls); test_kept_record_gives_the_14_taps builds them again as predict does."""

    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="pxtest-ring-")
        self.saved = ring.RECORD
        self.real_bodies = ring.bodies
        ring.bodies = lambda: (SHA, BODIES)
        with io.open(ring.RECORD, encoding="utf-8") as f:
            self.rec = json.load(f)

    def tearDown(self):
        ring.RECORD = self.saved
        ring.bodies = self.real_bodies
        shutil.rmtree(self.d)

    def predict_with(self, rec):
        ring.RECORD = os.path.join(self.d, "rec.json")
        with io.open(ring.RECORD, "w", encoding="utf-8") as f:
            json.dump(rec, f)
        out = os.path.join(self.d, "p.json")
        ring.cmd_predict(out)
        with io.open(out, encoding="utf-8") as f:
            return json.load(f)

    def refused(self, rec, what):
        """predict on rec: refused (RingFault, by exit 2 through main) and no file written."""
        ring.RECORD = os.path.join(self.d, "rec.json")
        with io.open(ring.RECORD, "w", encoding="utf-8") as f:
            json.dump(rec, f)
        out = os.path.join(self.d, "p.json")
        if os.path.exists(out):
            os.remove(out)
        try:
            got = ring.main(["predict", out])
        except Exception as exc:          # anything but exit 2 is a failure of this test, not an error
            got = exc
        self.assertEqual(got, 2, what)
        self.assertFalse(os.path.exists(out), "%s: predict wrote %s" % (what, out))

    def changed(self, tap, **kw):
        rec = copy.deepcopy(self.rec)
        rec["taps"][tap].update(kw)
        return rec

    def test_kept_record_gives_the_14_taps(self):
        ring.bodies = self.real_bodies
        got = self.predict_with(self.rec)
        self.assertEqual(sorted(got), ["periods_s"])
        self.assertEqual(sorted(got["periods_s"], key=int), [str(t) for t, _ in ring.taps()])
        for k, v in got["periods_s"].items():
            self.assertTrue(0 < v < 1e-6, k)
            self.assertEqual(v, self.rec["taps"][k]["period_s"])

    def test_refused_other_netlist(self):
        rec = copy.deepcopy(self.rec)
        rec["netlist_sha256"] = "0" * 64
        self.refused(rec, "netlist")

    def test_refused_other_kit_and_corner(self):
        for key, value in (("kit", "gf180mcuC"), ("corner", {"process_section": "ff", "supply_v": 3.3, "temperature_c": 25.0}),
                           ("corner", {"process_section": "typical", "supply_v": 3.0, "temperature_c": 25.0}),
                           ("corner", {"process_section": "typical", "supply_v": 3.3, "temperature_c": 27.0})):
            rec = copy.deepcopy(self.rec)
            rec[key] = value
            self.refused(rec, "%s %r" % (key, value))

    def test_refused_other_deck_each_tap(self):
        for tap in TAPS:
            self.refused(self.changed(tap, body_sha256="0" * 64), "body at tap " + tap)

    def test_refused_other_clksel_each_tap(self):
        for tap in TAPS:
            self.refused(self.changed(tap, clksel=self.rec["taps"][tap]["clksel"] + 1), "clksel at tap " + tap)

    def test_refused_other_simulator_each_tap(self):
        for tap in TAPS:
            self.refused(self.changed(tap, simulator="Xyce 7.8"), "simulator at tap " + tap)

    def test_refused_missing_tap_each(self):
        for tap in TAPS:
            rec = copy.deepcopy(self.rec)
            del rec["taps"][tap]
            self.refused(rec, "tap %s absent" % tap)

    def test_refused_period_not_t4_less_t3_each_tap(self):
        for tap in TAPS:
            r = self.rec["taps"][tap]
            self.refused(self.changed(tap, period_s=r["period_s"] * (1 + 1e-6)), "period at tap " + tap)
            self.refused(self.changed(tap, period_before_s=r["period_before_s"] * (1 + 1e-6)), "period before at tap " + tap)

    def test_refused_crossings_out_of_order_each_tap(self):
        for tap in TAPS:
            r = self.rec["taps"][tap]
            # the three crossings moved down so that t2 is 0.1 ns before 0, the periods kept as t4 - t3 and t3 - t2
            # of the moved crossings (still settled): refused by 0 < t2 alone
            s = r["t2_s"] + 1e-10
            t2, t3, t4 = r["t2_s"] - s, r["t3_s"] - s, r["t4_s"] - s
            self.refused(self.changed(tap, t2_s=t2, t3_s=t3, t4_s=t4, period_s=t4 - t3, period_before_s=t3 - t2),
                         "t2 below 0 at tap " + tap)
            # t3 and t4 swapped, the periods kept as t4 - t3 and t3 - t2 of those crossings
            t2, t3, t4 = r["t2_s"], r["t4_s"], r["t3_s"]
            self.refused(self.changed(tap, t2_s=t2, t3_s=t3, t4_s=t4, period_s=t4 - t3, period_before_s=t3 - t2),
                         "t3 after t4 at tap " + tap)

    def test_settled_bound_each_side(self):
        # the bound is ring.SETTLED, 0.001: a record whose period and the one before differ by 0.0009 is taken, by
        # 0.0011 (either way) refused; t2 set so that the record stays t4 - t3 and t3 - t2 (worked here, by PX2)
        self.assertEqual(ring.SETTLED, 0.001)
        for tap in TAPS:
            r = self.rec["taps"][tap]
            for x, ok in ((0.0009, True), (-0.0009, True), (0.0011, False), (-0.0011, False)):
                pb = r["period_s"] / (1 + x)
                rec = self.changed(tap, t2_s=r["t3_s"] - pb)
                rec["taps"][tap]["period_before_s"] = r["t3_s"] - rec["taps"][tap]["t2_s"]
                if ok:
                    self.assertEqual(self.predict_with(rec)["periods_s"][tap], r["period_s"], (tap, x))
                else:
                    self.refused(rec, "settled %g at tap %s" % (x, tap))

    def test_refused_no_record(self):
        ring.RECORD = os.path.join(self.d, "absent.json")
        with self.assertRaises(ring.RingFault):
            ring.cmd_predict(os.path.join(self.d, "p.json"))
        self.assertFalse(os.path.exists(os.path.join(self.d, "p.json")))

    def test_settled(self):
        # the period given and the one before it, each tap: the ring had settled when the period was taken
        for k, r in self.rec["taps"].items():
            self.assertLess(abs(r["period_s"] / r["period_before_s"] - 1), 0.001, k)
            self.assertAlmostEqual(r["period_s"], r["t4_s"] - r["t3_s"], delta=1e-15)

    def test_t4_inside_the_transient(self):
        # each tap's deck runs `.tran 10p <6 x (0.4 x tap + 10)>n` (ring.py, body_for); its kept t4 lies inside that
        for tap in TAPS:
            tran = [l.split() for l in BODIES[int(tap)]["body"].split("\n") if l.startswith(".tran ")]
            self.assertEqual(len(tran), 1, tap)
            self.assertEqual(tran[0][2], "%gn" % (6 * (0.4 * int(tap) + 10)), tap)
            self.assertLess(self.rec["taps"][tap]["t4_s"], float(tran[0][2][:-1]) * 1e-9, tap)

    def test_kept_takes_t4_less_t3(self):
        b = BODIES[3]
        k = ring.kept(b, {"t2": 1e-9, "t3": 3e-9, "t4": 6e-9}, 12.34, os.path.join(ring.ROOT, "build", "sim", "x"), "ngspice-47")
        self.assertEqual(k["period_s"], 6e-9 - 3e-9)
        self.assertEqual(k["period_before_s"], 3e-9 - 1e-9)
        self.assertEqual((k["t2_s"], k["t3_s"], k["t4_s"]), (1e-9, 3e-9, 6e-9))
        self.assertEqual(k["body_sha256"], b["body_sha256"])
        self.assertEqual(k["clksel"], 2)
        self.assertEqual(k["deck_kept_in"], "build/sim/x")
        self.assertEqual(k["wall_s"], 12.3)

    def test_not_a_straight_line(self):
        # a stated fit is a straight line in N; the simulated periods are not (the multiplexer's paths differ by tap).
        # The bound, 0.3 ns off the least-squares line at some tap, is this parcel's own (PX, round 1), from no
        # source; no case at the bound
        xs = [int(k) for k in self.rec["taps"]]
        ys = [self.rec["taps"][str(x)]["period_s"] * 1e9 for x in xs]
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        s = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
        self.assertGreater(max(abs(y - (my + s * (x - mx))) for x, y in zip(xs, ys)), 0.3)


if __name__ == "__main__":
    unittest.main()
