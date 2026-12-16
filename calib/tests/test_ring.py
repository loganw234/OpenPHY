"""Tests of calib/ring.py: the taps, the inputs, measures and corner each deck sets, the reduction (and that ring.py's
source holds none of five strings of the measurement), the refusals of the netlist reader, reduce() and body_for(),
what `predict` takes and what it refuses, the kept record's own figures, and kept(). Pure Python (the published
netlist and calib/ring_sim.json are read; nothing is simulated).

Where an expected value is typed, a comment names the writer whose commit typed it (PX: round 1, commit bac8302;
PX2: round 2; PX3: round 3) and what it was worked from. Each refusal of `predict` that is a check of a tap is tried
at every one of the 14 taps, and each looks for the file predict must not write. A test that waits for a refusal
takes the refusal (RingFault, exit 2 through main()) only with the words of the check it is aimed at (but
test_refused_no_record, which takes RingFault alone, and calls cmd_predict, not main()), and lets
every other exception through as an error of the test, so that a crash of the code is never counted as the test's
own failure; the two exceptions named, test_refused_not_json's ValueError and
test_refused_missing_field_each_tap's KeyError, are the cases those tests hold."""
import contextlib
import copy
import io
import json
import math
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
        # typed by PX (round 1) from ring_osc.v: TAP00..TAP13 = 2,2,2,2,4,4,4,4,8,8,8,16,32,64 after the head;
        # vgaringosc.v: tap = clksel - 2
        self.assertEqual(ring.taps(), [(3, 2), (5, 3), (7, 4), (9, 5), (13, 6), (17, 7), (21, 8), (25, 9), (33, 10),
                                       (41, 11), (49, 12), (65, 13), (97, 14), (161, 15)])


class Levels(unittest.TestCase):
    def levels(self, tap):
        return BODIES[tap]["counts"]["levels"]

    def test_inputs_reached(self):
        # typed by PX (round 1) from body_for()'s inputs: the pins the cone reaches, as `ring.py reduce` printed them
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
        # typed by PX (round 1) from body_for(): ena high at 3.3 V; rst_n a pulse from 0 to 3.3 V at RISE_AT_S
        # (0.1 ns), 50 ps edges
        for tap in BODIES:
            lv = self.levels(tap)
            self.assertEqual(lv["ena"], "DC 3.3")
            self.assertEqual(lv["rst_n"], "PULSE(0 3.3 1e-10 50p 50p 1 2)")

    def test_measure_and_corner(self):
        # typed by PX (round 1) from body_for() and the module docstring: half of 3.3 V is 1.65 V, rises 2, 3 and 4
        body = BODIES[3]["body"]
        for line in (".meas tran t2 when v(ringhead)=1.65 rise=2", ".meas tran t3 when v(ringhead)=1.65 rise=3",
                     ".meas tran t4 when v(ringhead)=1.65 rise=4", "Vpx_vdd vpwr 0 DC 3.3", ".option autostop"):
            self.assertIn(line, body.split("\n"))
        self.assertEqual(ring.CORNER, {"process_section": "typical", "supply_v": 3.3, "temperature_c": 25.0})
        self.assertEqual(ring.KIT, "gf180mcuD")


class Reduction(unittest.TestCase):
    def test_counts(self):
        # typed by PX (round 1) as found by `calib/ring.py reduce` on the published netlist (sha256 375a0075...); a change in the reduction
        # moves them
        c = BODIES[3]["counts"]
        self.assertEqual((c["transistors_in_cone"], c["loads"], c["r_cards"], c["c_cards"], c["c_cards_other_node_outside"]),
                         (878, 36, 270, 3759, 1428))
        for tap in BODIES:
            self.assertEqual({k: v for k, v in BODIES[tap]["counts"].items() if k != "levels"},
                             {k: v for k, v in c.items() if k != "levels"})

    def test_netlist_hash(self):
        # typed by PX (round 1) as `calib/ring.py reduce` printed it on its first line
        self.assertEqual(SHA, "375a0075825b4bc3af53bae0c090d2af17eb632adb1fcb61fe938eab8e47a909")

    def test_card_counts(self):
        # typed by PX2 (round 2): the published netlist's cards by kind, continuation lines joined: 8025 X, 30159 R, 48866 C. Counted by the
        # verifier WPX by first character over the file (its run H) and the same in calib/gate/authority.json's text
        # ("8025 transistors, 48866 C, 30159 R", not read here); `calib/ring.py reduce` prints them
        net = ring.read_netlist()
        self.assertEqual((len(net[2]), len(net[3]), len(net[4])), (8025, 30159, 48866))

    def test_reduce_command(self):
        # `calib/ring.py reduce`: its first line gives the counts above (worked by PX3 from cmd_reduce()'s format),
        # then one line for each of the 14 taps, of which the tap is read here (the clksel on the line is not)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            ring.cmd_reduce()
        lines = out.getvalue().split("\n")
        self.assertIn("8025 X cards (transistors), 30159 R cards, 48866 C cards (continuation lines joined)", lines[0])
        self.assertIn("sha256 375a0075825b4bc3af53bae0c090d2af17eb632adb1fcb61fe938eab8e47a909", lines[0])
        taps = [l.split()[1] for l in lines[1:] if l.startswith("tap ")]
        self.assertEqual(taps, [str(t) for t, _ in ring.taps()])

    def test_loads_tied_to_supply(self):
        # PX (round 1): each load's drain, source and body on one supply, vpwr or 0 (body_for())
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
        # the five strings typed by PX (round 1), this comment by PX2 (round 2): five strings of the measurement's
        # table and fit: holds that these do not stand in ring.py's source, not that no figure of the measurement
        # does (0.24 or a figure written another way passes it)
        src = io.open(os.path.join(CALIB, "ring.py"), encoding="utf-8").read()
        for word in ("sweep_div8", "measurements", "f_ring_Hz", "0.240", "4.19"):
            self.assertNotIn(word, src)


class ReaderRefusals(unittest.TestCase):
    """The refusals of read_netlist(), reduce() and body_for(), each on a small input made here (PX3, for the
    verifier WPX2's finding 20; each input and the words of its refusal worked from the code's own lines)."""

    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="pxtest-ringread-")
        self.saved = ring.NETLIST

    def tearDown(self):
        ring.NETLIST = self.saved
        shutil.rmtree(self.d)

    def read(self, text):
        path = os.path.join(self.d, "n.spice")          # absolute: os.path.join(ROOT, path) gives it back
        with io.open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        ring.NETLIST = path
        return ring.read_netlist()

    def test_netlist_refused_each(self):
        cases = [  # (the netlist, the words of its refusal)
            ("C1 a b 1f\n", "the netlist is not one .subckt"),
            (".subckt t a\nX1 a b c d nfet_03v3 w=1\n.ends\n", "an instance of nfet_03v3, not a transistor"),
            (".subckt t a\nL1 a b 1n\n.ends\n", "a card this file does not read: L1 a b 1n"),
            (".subckt t a\nR1 a b\n.ends\n", "a card this file does not read: R1 a b"),
        ]
        for text, words in cases:
            with self.assertRaises(ring.RingFault, msg=text) as cm:
                self.read(text)
            self.assertIn(words, str(cm.exception), text)

    def test_reduce_refused_each(self):
        head = ring.HEAD_OUT
        nfet = lambda name, d, g, s, b: (name, d, g, s, b, "nfet_06v0", "")
        cases = [  # (ports, transistors, R cards, the words of the refusal)
            (["VGND"], [], [], "the netlist has no port VPWR"),
            (["VPWR", "VGND"], [], [("R1", "VPWR", "VGND", "1")], "VPWR and VGND are one net through R cards"),
            (["VPWR", "VGND"], [nfet("X1", "VPWR.x", "g", "VGND", "VGND")], [], "nodes named as a supply's but not joined to it: VPWR.x"),
            (["VPWR", "VGND"], [], [], "is not driven"),
            (["VPWR", "VGND"], [nfet("X1", head, "in", "VGND", "VGND"), nfet("X2", "o2", head, "VGND", "nb")], [],
             "the load X2 has its body on no supply"),
        ]
        for ports, tx, rs, words in cases:
            with self.assertRaises(ring.RingFault, msg=words) as cm:
                ring.reduce(("sha", ports, tx, rs, []))
            self.assertIn(words, str(cm.exception), words)

    def test_body_refuses_an_input_with_no_level(self):
        red = {"nets": ring.Nets(), "supply": {}, "cone": set(), "inputs": ["uo_out[0]"], "cone_tx": [], "loads": []}
        with self.assertRaises(ring.RingFault) as cm:
            ring.body_for(("sha", [], [], [], []), red, 3, 2)
        self.assertIn("the cone reaches the input uo_out[0], for which this file sets no level", str(cm.exception))


TAPS = [str(t) for t, _ in ring.taps()]


class Predict(unittest.TestCase):
    """predict on the kept record and on records changed one thing at a time. Each test but the first takes the
    bodies built once at the module's import (ring.bodies() is set to give them back, so as not to read the netlist
    again at each call); test_kept_record_gives_the_14_taps builds them again as predict does. The words each
    refusal is taken with (refused()'s third argument) were typed by PX3 (round 3) from ring.py's own messages."""

    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="pxtest-ring-")
        self.saved = ring.RECORD
        self.saved_settled = ring.SETTLED
        self.real_bodies = ring.bodies
        ring.bodies = lambda: (SHA, BODIES)
        with io.open(ring.RECORD, encoding="utf-8") as f:
            self.rec = json.load(f)

    def tearDown(self):
        ring.RECORD = self.saved
        ring.SETTLED = self.saved_settled
        ring.bodies = self.real_bodies
        shutil.rmtree(self.d)

    def write_record(self, rec):
        ring.RECORD = os.path.join(self.d, "rec.json")
        with io.open(ring.RECORD, "w", encoding="utf-8") as f:
            json.dump(rec, f)

    def predict_with(self, rec):
        self.write_record(rec)
        out = os.path.join(self.d, "p.json")
        if os.path.exists(out):
            os.remove(out)
        ring.cmd_predict(out)
        with io.open(out, encoding="utf-8") as f:
            return json.load(f)

    def refused(self, rec, what, words):
        """predict on rec, through main(): exit 2 with the words of the check aimed at, and no file written. Any
        exception out of main() is not caught here: it is an error of the test, not its failure."""
        self.write_record(rec)
        out = os.path.join(self.d, "p.json")
        if os.path.exists(out):
            os.remove(out)
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            got = ring.main(["predict", out])
        self.assertEqual(got, 2, what)
        self.assertIn(words, err.getvalue(), what)
        self.assertFalse(os.path.exists(out), "%s: predict wrote %s" % (what, out))

    def changed(self, tap, **kw):
        rec = copy.deepcopy(self.rec)
        rec["taps"][tap].update(kw)
        return rec

    def x_of(self, r):
        """|period / the one before - 1| as check_record() works it."""
        return abs(r["period_s"] / r["period_before_s"] - 1)

    def test_kept_record_gives_the_14_taps(self):
        # PX (round 1): the 14 taps, each period inside the gate's 0 to 1 us and the kept record's own; the line
        # that takes the real bodies PX2 (round 2)
        ring.bodies = self.real_bodies
        got = self.predict_with(self.rec)
        self.assertEqual(sorted(got), ["periods_s"])
        self.assertEqual(sorted(got["periods_s"], key=int), [str(t) for t, _ in ring.taps()])
        for k, v in got["periods_s"].items():
            self.assertTrue(0 < v < 1e-6, k)
            self.assertEqual(v, self.rec["taps"][k]["period_s"])

    def test_refused_other_netlist(self):
        # PX (round 1): a sha256 of 64 zeros
        rec = copy.deepcopy(self.rec)
        rec["netlist_sha256"] = "0" * 64
        self.refused(rec, "netlist", "the kept simulations are of another netlist")

    def test_refused_other_kit_and_corner(self):
        # typed by PX2 (round 2): another kit of the family, then each of the corner's three fields moved alone
        for key, value, words in (("kit", "gf180mcuC", "the kept simulations are of the kit 'gf180mcuC'"),
                                  ("corner", {"process_section": "ff", "supply_v": 3.3, "temperature_c": 25.0}, "of the corner"),
                                  ("corner", {"process_section": "typical", "supply_v": 3.0, "temperature_c": 25.0}, "of the corner"),
                                  ("corner", {"process_section": "typical", "supply_v": 3.3, "temperature_c": 27.0}, "of the corner")):
            rec = copy.deepcopy(self.rec)
            rec[key] = value
            self.refused(rec, "%s %r" % (key, value), words)

    def test_refused_other_deck_each_tap(self):
        # a body sha256 of 64 zeros: PX (round 1) at taps 3 and 161, PX2 (round 2) at each tap
        for tap in TAPS:
            self.refused(self.changed(tap, body_sha256="0" * 64), "body at tap " + tap,
                         "tap %s: the kept simulation ran another deck" % tap)

    def test_refused_other_clksel_each_tap(self):
        # PX2 (round 2): the kept clksel plus 1 at each tap
        for tap in TAPS:
            self.refused(self.changed(tap, clksel=self.rec["taps"][tap]["clksel"] + 1), "clksel at tap " + tap,
                         "tap %s: the kept simulation names clksel" % tap)

    def test_refused_other_simulator_each_tap(self):
        # PX2 (round 2): another simulator named, at each tap
        for tap in TAPS:
            self.refused(self.changed(tap, simulator="Xyce 7.8"), "simulator at tap " + tap,
                         "tap %s: the kept simulation names the simulator" % tap)

    def test_simulator_text_holding_ngspice_taken(self):
        # the check is that the text holds 'ngspice-' (ring.py, check_record): a text that names another simulator
        # and holds it is taken, at every tap (PX3, for the verifier WPX2's T6 row T56; calib/README.md says so)
        for tap in TAPS:
            got = self.predict_with(self.changed(tap, simulator="Xyce 7.8, not ngspice-47"))
            self.assertEqual(got["periods_s"][tap], self.rec["taps"][tap]["period_s"], tap)

    def test_refused_missing_tap_each(self):
        # a tap taken out of the record: PX (round 1) at taps 3, 41 and 161, PX2 (round 2) at each tap
        for tap in TAPS:
            rec = copy.deepcopy(self.rec)
            del rec["taps"][tap]
            self.refused(rec, "tap %s absent" % tap, "tap %s was not simulated" % tap)

    def test_refused_missing_field_each_tap(self):
        # a tap's record without t2_s: the KeyError of check_record() is mapped to RingFault (cmd_predict), exit 2
        # (PX3, for the verifier WPX2's finding 20). A KeyError out of main() is this test's failure, as the case
        # it holds; any other exception an error
        for tap in TAPS:
            rec = copy.deepcopy(self.rec)
            del rec["taps"][tap]["t2_s"]
            try:
                self.refused(rec, "t2_s absent at tap " + tap, "the kept record is not as simulate writes it (KeyError")
            except KeyError as exc:
                self.fail("tap %s: predict ended in KeyError, not a refusal: %s" % (tap, exc))

    def test_refused_not_json(self):
        # a record that is not JSON, two cases: cut short, and a byte that is not UTF-8; each exit 2 with the
        # words, no file (PX3, for the verifier WPX2's findings 17 and 19: round 2's predict ended in a ValueError,
        # exit 1; that exception alone is turned into this test's failure, as the case it holds)
        for data, what in ((b'{"netlist_sha256": ', "cut short"), (b'{"kit": "\xff"}', "not UTF-8")):
            ring.RECORD = os.path.join(self.d, "rec.json")
            with open(ring.RECORD, "wb") as f:
                f.write(data)
            out = os.path.join(self.d, "p.json")
            err = io.StringIO()
            try:
                with contextlib.redirect_stderr(err):
                    got = ring.main(["predict", out])
            except ValueError as exc:
                self.fail("%s: predict ended in %s, not a refusal: %s" % (what, type(exc).__name__, exc))
            self.assertEqual(got, 2, what)
            self.assertIn("is not JSON", err.getvalue(), what)
            self.assertFalse(os.path.exists(out), what)

    def test_made_and_deck_not_judged(self):
        # `made` and `deck_kept_in` are printed, not judged: any text is taken; without `made` the record is refused
        # as not as simulate writes it (PX3, for the verifier WPX2's finding 19)
        rec = copy.deepcopy(self.rec)
        rec["made"] = "x"
        for tap in TAPS:
            rec["taps"][tap]["deck_kept_in"] = "x"
        self.assertEqual(sorted(self.predict_with(rec)["periods_s"], key=int), TAPS)
        del rec["made"]
        self.refused(rec, "no made", "the kept record is not as simulate writes it (KeyError")

    def test_taps_beyond_the_14_not_read(self):
        # a record with a fifteenth tap, 999, a copy of tap 3's: predict writes the 14 only (PX3, finding 19)
        rec = copy.deepcopy(self.rec)
        rec["taps"]["999"] = copy.deepcopy(rec["taps"]["3"])
        self.assertEqual(sorted(self.predict_with(rec)["periods_s"], key=int), TAPS)

    def test_refused_period_not_t4_less_t3_each_tap(self):
        # PX2 (round 2): each period, then each one before, times 1 + 1e-6, at each tap
        for tap in TAPS:
            r = self.rec["taps"][tap]
            words = "tap %s: the kept periods are not t4 - t3 and t3 - t2" % tap
            self.refused(self.changed(tap, period_s=r["period_s"] * (1 + 1e-6)), "period at tap " + tap, words)
            self.refused(self.changed(tap, period_before_s=r["period_before_s"] * (1 + 1e-6)), "period before at tap " + tap, words)

    def test_refused_crossings_out_of_order_each_tap(self):
        # PX2 (round 2): two records at each tap, as the comments below say (PX3, round 3: the words of the check
        # looked for, and the second comment's 'refused by the order ...')
        for tap in TAPS:
            r = self.rec["taps"][tap]
            words = "tap %s: the kept crossings are not 0 < t2 < t3 < t4" % tap
            # the three crossings moved down so that t2 is 0.1 ns before 0, the periods kept as t4 - t3 and t3 - t2
            # of the moved crossings (still settled): refused by 0 < t2 alone
            s = r["t2_s"] + 1e-10
            t2, t3, t4 = r["t2_s"] - s, r["t3_s"] - s, r["t4_s"] - s
            self.refused(self.changed(tap, t2_s=t2, t3_s=t3, t4_s=t4, period_s=t4 - t3, period_before_s=t3 - t2),
                         "t2 below 0 at tap " + tap, words)
            # t3 and t4 swapped, the periods kept as t4 - t3 and t3 - t2 of those crossings: refused by the order
            # before the settling check, which would refuse it too (the period is below zero)
            t2, t3, t4 = r["t2_s"], r["t4_s"], r["t3_s"]
            self.refused(self.changed(tap, t2_s=t2, t3_s=t3, t4_s=t4, period_s=t4 - t3, period_before_s=t3 - t2),
                         "t3 after t4 at tap " + tap, words)

    def test_refused_crossings_reversed_each_tap(self):
        # all three crossings reversed (t2 > t3 > t4 > 0: the kept t4, t3, t2), the periods as written from them
        # (both below zero, their ratio settled, checked here first): refused by the order t2 < t3 < t4 alone, as
        # no other check refuses it (PX3, for the verifier WPX2's finding 2)
        for tap in TAPS:
            r = self.rec["taps"][tap]
            t2, t3, t4 = r["t4_s"], r["t3_s"], r["t2_s"]
            rec = self.changed(tap, t2_s=t2, t3_s=t3, t4_s=t4, period_s=t4 - t3, period_before_s=t3 - t2)
            self.assertLess(self.x_of(rec["taps"][tap]), ring.SETTLED, tap)
            self.assertTrue(0 < t4 < t3 < t2, tap)
            self.refused(rec, "reversed at tap " + tap, "tap %s: the kept crossings are not 0 < t2 < t3 < t4" % tap)

    def test_crossing_at_zero_each_tap(self):
        # the bound of 0 < t2: the crossings moved down by the kept t2, so t2 is 0.0 exactly, refused; the same
        # with t2 the least float above 0 (5e-324), taken; the periods as written from the moved crossings (PX3)
        for tap in TAPS:
            r = self.rec["taps"][tap]
            t3, t4 = r["t3_s"] - r["t2_s"], r["t4_s"] - r["t2_s"]
            rec = self.changed(tap, t2_s=0.0, t3_s=t3, t4_s=t4, period_s=t4 - t3, period_before_s=t3 - 0.0)
            self.assertLess(self.x_of(rec["taps"][tap]), ring.SETTLED, tap)
            self.refused(rec, "t2 = 0 at tap " + tap, "tap %s: the kept crossings are not 0 < t2 < t3 < t4" % tap)
            least = math.nextafter(0.0, 1.0)
            rec = self.changed(tap, t2_s=least, t3_s=t3, t4_s=t4, period_s=t4 - t3, period_before_s=t3 - least)
            self.assertEqual(self.predict_with(rec)["periods_s"][tap], t4 - t3, tap)

    def test_settled_bound_each_side(self):
        # the bound is ring.SETTLED, 0.001: a record whose period and the one before differ by 0.0009 (either way) is
        # taken, by 0.0011 (either way) refused; t2 set so that the record stays t4 - t3 and t3 - t2 (worked here,
        # by PX2)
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
                    self.refused(rec, "settled %g at tap %s" % (x, tap), "tap %s: the period and the one before differ by" % tap)

    def nearest(self, tap, sign):
        """The two records nearest SETTLED, one each side, that moving t2 alone one float at a time from the kept
        record reaches (t3 and t4, and so the period, as kept; the one before t3 - t2 as written): for sign +1 the
        period above the one before (period / the one before = 1 + x), for -1 below (1 - x). Returns
        ((x, record) just above SETTLED, (x, record) just below). x = |q - 1| is worked exactly from q, the quotient
        as a float, and lies on a grid of 2^-52 (q above 1) or 2^-53 (q below 1); SETTLED as a float, 0.001, is on
        neither (its significand, 4611686018427388 x 2^-62, has 2^2 as its only power of 2), so no record has
        x == SETTLED and `<` cannot be told from `<=` there: the comparison is held by
        test_settled_comparison_at_a_bound_met."""
        r = self.rec["taps"][tap]
        p, t3 = r["period_s"], r["t3_s"]
        start = t3 - p / (1 + sign * ring.SETTLED)
        seen = []
        for direction in (1.0, -1.0):
            t2 = start
            for _ in range(400):
                q = p / (t3 - t2)                    # check_record's quotient, the one before written as t3 - t2
                if (q > 1) == (sign > 0):
                    seen.append((abs(q - 1), t2))
                t2 = math.nextafter(t2, direction * math.inf)
        self.assertNotIn(ring.SETTLED, [x for x, _ in seen], tap)
        xa, ta = min(v for v in seen if v[0] > ring.SETTLED)
        xb, tb = max(v for v in seen if v[0] < ring.SETTLED)
        above, below = (self.changed(tap, t2_s=t, period_before_s=t3 - t) for t in (ta, tb))
        self.assertEqual((self.x_of(above["taps"][tap]), self.x_of(below["taps"][tap])), (xa, xb), tap)
        return (xa, above), (xb, below)

    def test_settled_nearest_each_side_each_tap(self):
        # at each tap and on each side of 1, the record just above SETTLED is refused and the one just below taken;
        # each lies within 1e-14 of 0.001 (PX3, for the verifier WPX2's finding 3; nearest() says why 0.001 itself
        # cannot be met)
        for tap in TAPS:
            for sign in (1, -1):
                (xa, above), (xb, below) = self.nearest(tap, sign)
                self.assertLess(xa - 0.001, 1e-14, (tap, sign, xa))
                self.assertLess(0.001 - xb, 1e-14, (tap, sign, xb))
                self.refused(above, "x %r at tap %s" % (xa, tap), "tap %s: the period and the one before differ by" % tap)
                self.assertEqual(self.predict_with(below)["periods_s"][tap], self.rec["taps"][tap]["period_s"], (tap, sign, xb))

    def test_settled_comparison_at_a_bound_met(self):
        # the comparison itself, `<`, at a bound a record does meet: SETTLED set, in this test only, to the x of the
        # record just above 0.001 (nearest()); that record, now at the bound, is refused, and the one just below
        # taken, at each tap (PX3, for the verifier WPX2's finding 3: its break B3, `<=` for `<`)
        for tap in TAPS:
            (xa, above), (xb, below) = self.nearest(tap, 1)
            ring.SETTLED = xa
            try:
                self.assertEqual(self.x_of(above["taps"][tap]), ring.SETTLED, tap)
                self.refused(above, "x at the bound %r at tap %s" % (xa, tap), "tap %s: the period and the one before differ by" % tap)
                self.assertEqual(self.predict_with(below)["periods_s"][tap], self.rec["taps"][tap]["period_s"], tap)
            finally:
                ring.SETTLED = self.saved_settled

    def test_refused_no_record(self):
        # PX (round 1): no record at all
        ring.RECORD = os.path.join(self.d, "absent.json")
        with self.assertRaises(ring.RingFault):
            ring.cmd_predict(os.path.join(self.d, "p.json"))
        self.assertFalse(os.path.exists(os.path.join(self.d, "p.json")))

    def test_settled(self):
        # PX (round 1): the period given and the one before it, each tap: the ring had settled when the period was taken
        for k, r in self.rec["taps"].items():
            self.assertLess(abs(r["period_s"] / r["period_before_s"] - 1), 0.001, k)
            self.assertAlmostEqual(r["period_s"], r["t4_s"] - r["t3_s"], delta=1e-15)

    def test_t4_inside_the_transient(self):
        # PX2 (round 2): each tap's deck holds one `.tran` line, whose stop time is <6 x (0.4 x tap + 10)>n (ring.py,
        # body_for; its step, 10p, is not looked at); its kept t4 lies inside that
        for tap in TAPS:
            tran = [l.split() for l in BODIES[int(tap)]["body"].split("\n") if l.startswith(".tran ")]
            self.assertEqual(len(tran), 1, tap)
            self.assertEqual(tran[0][2], "%gn" % (6 * (0.4 * int(tap) + 10)), tap)
            self.assertLess(self.rec["taps"][tap]["t4_s"], float(tran[0][2][:-1]) * 1e-9, tap)

    def test_kept_takes_t4_less_t3(self):
        # typed by PX (round 1): crossings at 1, 3 and 6 ns give a period of 3 ns and the one before 2 ns (kept()'s
        # docstring); tap 3's clksel is 2; the deck's directory relative to the tree; the wall time to one place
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
