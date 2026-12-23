"""Quick tests of gate F1's own logic, with no simulator.

    python -I -m unittest discover -s cells/ring/gate/tests -t . -q

They drive the netlist screen, the reading of waveform tables, the measurement of phase positions and input
capacitance on waveforms written by the test, and each check's decision with figures chosen by the test. One test
runs check.py itself with --only generator on the stub that tries to speak in the gate's voice; that needs only
Python.
"""
import io
import json
import math
import os
import random
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
GATE = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(GATE)))
sys.path.insert(0, ROOT)
sys.path.insert(0, GATE)

import check   # noqa: E402  (check loads bench by its path; the tests use that one)
bench = check.bench

with io.open(os.path.join(GATE, "authority.json"), encoding="utf-8") as _f:
    AUTH = json.load(_f)
DEV = AUTH["netlist"]["devices"]
PAR = AUTH["netlist"]["params"]
NOD = AUTH["netlist"]["device_nodes"]

GOOD = """* a stage
.subckt ring_stage inp inn outp outn vdd vss vctl
XM1 outn inp tail vss sg13_lv_nmos w=8u l=0.13u ng=1
XM2 outp inn tail vss sg13_lv_nmos w=8u
+ l=0.13u ng=1
XM3 tail vctl vss vss sg13_lv_nmos w=20u l=0.13u
Xr1 vdd outp vss rppd w=1u l=2.5u
Xr2 vdd outn vss rppd w=1u l=2.5u
.ends
"""


def with_line(extra, inside=True):
    if inside:
        return GOOD.replace(".ends", extra + "\n.ends")
    return GOOD + extra + "\n"


class Screen(unittest.TestCase):
    def test_good_is_taken_and_every_device_gets_mm_ok(self):
        text, count = bench.screen(GOOD, DEV, PAR, NOD)
        self.assertEqual(count, 5)
        dev_lines = [l for l in text.splitlines() if l.lower().startswith("x")]
        self.assertEqual(len(dev_lines), 5)
        for l in dev_lines:
            self.assertTrue(l.endswith(" mm_ok=1"), l)
        # the gate's own screened text passes the gate's reader (check 5c reads it again)
        bench.logical_lines(text)

    def test_every_refused_card_is_refused_by_name(self):
        for card in bench.REFUSED_CARDS:
            for inside in (True, False):
                with self.subTest(card=card, inside=inside):
                    with self.assertRaises(bench.NetlistRefused) as cm:
                        bench.screen(with_line(card + " x=1", inside), DEV, PAR, NOD)
                    self.assertIn(card, str(cm.exception))

    # Where ngspice could read the text differently from the gate, the gate must refuse it (the lead, 2026-12-09).
    def refused(self, text, why):
        with self.subTest(text=text[-60:]):
            with self.assertRaises(bench.NetlistRefused, msg=repr(text)) as cm:
                bench.screen(text, DEV, PAR, NOD)
            self.assertIn(why, str(cm.exception), repr(text))

    def test_continuation_cannot_carry_a_card(self):
        # '+ .include' joined to a device line: the joined line is refused (a node or name the gate does not take)
        with self.assertRaises(bench.NetlistRefused):
            bench.screen(with_line("XM9 outn inp tail vss sg13_lv_nmos w=8u\n+ .include evil.spice"), DEV, PAR, NOD)
        with self.assertRaises(bench.NetlistRefused):
            bench.screen(GOOD.replace(".subckt ring_stage inp inn outp outn vdd vss vctl",
                                      ".subckt ring_stage inp inn outp outn vdd vss vctl\n+ .control"), DEV, PAR, NOD)

    def test_continuation_cannot_turn_a_card_into_another(self):
        # '.en' + '+ds' would be '.en ds' here; ngspice would join it the same way; either way not .ends
        self.refused(GOOD.replace(".ends", ".en\n+ds"), "not one the gate takes")
        self.refused(GOOD.replace(".ends", ".inc\n+lude x"), "'.inc' is refused")

    def test_continuation_after_a_comment_or_blank_is_refused(self):
        # ngspice drops the comment and joins the '+' to the line before it; the gate refuses instead
        self.refused(GOOD.replace("+ l=0.13u ng=1", "* note\n+ l=0.13u ng=1"), "does not follow a line of the netlist directly")
        self.refused(GOOD.replace("+ l=0.13u ng=1", "\n+ l=0.13u ng=1"), "does not follow a line of the netlist directly")

    def test_end_of_line_comments_are_refused(self):
        for tail in (" $ .include x", " ; .include x", " $.include", " ;w=1u", " // x"):
            self.refused(with_line("XM9 outn inp tail vss sg13_lv_nmos w=8u l=0.13u" + tail), "the character(s)")

    def test_quotes_braces_backslash_and_non_ascii_are_refused(self):
        bs = chr(92)
        for tail in (" w={1u}", " w='1u'", ' w="1u"', " w=1u " + bs, " w=1u" + chr(181), " w=(1u)", " w=1u,"):
            self.refused(with_line("XM9 outn inp tail vss sg13_lv_nmos l=0.13u" + tail), "the character(s)")

    def test_case_does_not_hide_a_card(self):
        for card in (".INCLUDE x", ".Include x", ".LIB x tt", ".CONTROL", ".Control", ".MEAS tran a param=1", ".END", ".Ends2"):
            with self.subTest(card):
                self.assertIsInstance(raised(bench.NetlistRefused, bench.screen, with_line(card), DEV, PAR, NOD), bench.NetlistRefused, card)
        # upper-case kit names and parameters are the same device to ngspice and to the gate
        got, exc = outcome(bench.NetlistRefused, bench.screen, GOOD.replace("sg13_lv_nmos", "SG13_LV_NMOS").replace("w=8u", "W=8u")
                           .replace(".subckt", ".SUBCKT").replace(".ends", ".ENDS"), DEV, PAR, NOD)
        self.assertIsNone(exc)
        self.assertEqual(got[1], 5)

    def test_leading_blanks_are_refused(self):
        for line in (" .include x", "\t.control", "  XM9 outn inp tail vss sg13_lv_nmos w=8u l=0.13u", " * comment", " + l=1u"):
            self.refused(with_line(line), "starts with a blank")

    def test_ends_may_name_only_what_it_closes(self):
        bench.screen(GOOD.replace(".ends", ".ends ring_stage"), DEV, PAR, NOD)
        self.refused(GOOD.replace(".ends", ".ends other"), "may name only")
        self.refused(GOOD.replace(".ends", ".ends ring_stage x"), "may name only")

    def test_parcel_comments_and_raw_text_never_reach_the_deck(self):
        # comments (where ngspice-specific '*' forms could hide) are dropped; continuations come back joined
        text, _ = bench.screen(GOOD.replace("* a stage", "*ng_script\n* .control\n*.include x"), DEV, PAR, NOD)
        body = text.splitlines()[1:]
        self.assertFalse(any(l.startswith("*") or l.startswith("+") for l in body), text)
        self.assertEqual(text.splitlines()[0][:1], "*")
        # a comment holding a character the gate does not take is refused like any other line
        self.refused(GOOD.replace("* a stage", "*#include x"), "the character(s)")

    def test_a_card_not_named_is_refused_too(self):
        for card in (".xyz", ".lib2", ".options2", ".connect"):
            with self.subTest(card), self.assertRaises(bench.NetlistRefused, msg=card):
                bench.screen(with_line(card + " a b"), DEV, PAR, NOD)

    def test_sources_and_ideal_elements_are_refused(self):
        for line in ("Vx outp 0 1", "Ix outp 0 1m", "Rx outp outn 100", "Cx outp 0 1f", "Lx a b 1n",
                     "Bx outp 0 v=1", "Ex a 0 b 0 1", "Gx a 0 b 0 1", "Mx a b c d nmos", "Ax a b x"):
            with self.subTest(line):
                with self.assertRaises(bench.NetlistRefused, msg=line) as cm:
                    bench.screen(with_line(line), DEV, PAR, NOD)
                self.assertIn("element of kind", str(cm.exception))

    def test_top_level_instance_refused(self):
        exc = raised(bench.NetlistRefused, bench.screen, with_line("Xtop a b c d sg13_lv_nmos w=1u l=0.13u", inside=False), DEV, PAR, NOD)
        self.assertIsInstance(exc, bench.NetlistRefused)
        self.assertIn("top level", str(exc))

    def test_mm_ok_set_by_netlist_refused(self):
        with self.assertRaises(bench.NetlistRefused) as cm:
            bench.screen(GOOD.replace("w=20u", "w=20u mm_ok=0"), DEV, PAR, NOD)
        self.assertIn("mm_ok", str(cm.exception))

    def test_param_not_allowed_refused(self):
        for p in ("as=0", "ad=1p", "pd=0", "ps=0", "rfmode=1", "pre_layout=0", "trise=10"):
            with self.subTest(p), self.assertRaises(bench.NetlistRefused, msg=p):
                bench.screen(GOOD.replace("w=20u", "w=20u " + p), DEV, PAR, NOD)

    def test_expression_and_twice_refused(self):
        with self.assertRaises(bench.NetlistRefused):
            bench.screen(GOOD.replace("w=20u", "w={20u*2}"), DEV, PAR, NOD)
        with self.assertRaises(bench.NetlistRefused):
            bench.screen(GOOD.replace("w=20u", "w='20u'"), DEV, PAR, NOD)
        with self.assertRaises(bench.NetlistRefused):
            bench.screen(GOOD.replace("w=20u", "w=20u w=21u"), DEV, PAR, NOD)

    def test_ports_and_names(self):
        with self.assertRaises(bench.NetlistRefused):
            bench.screen(GOOD.replace("ring_stage inp inn outp outn vdd vss vctl", "ring_stage inp inn outp outn vdd vss"), DEV, PAR, NOD)
        with self.assertRaises(bench.NetlistRefused):
            bench.screen(GOOD.replace("ring_stage", "stage"), DEV, PAR, NOD)
        with self.assertRaises(bench.NetlistRefused):
            bench.screen(GOOD.replace("sg13_lv_nmos w=20u", "secret_model w=20u"), DEV, PAR, NOD)
        with self.assertRaises(bench.NetlistRefused):
            bench.screen(GOOD + GOOD, DEV, PAR, NOD)

    def test_own_subcircuit_called_and_counted(self):
        text = GOOD.replace("XM3 tail vctl vss vss sg13_lv_nmos w=20u l=0.13u", "Xt tail vctl vss tailsrc") + \
            ".subckt tailsrc d g s\nXa d g s s sg13_lv_nmos w=10u l=0.13u\nXb d g s s sg13_lv_nmos w=10u l=0.13u\n.ends\n"
        _, count = bench.screen(text, DEV, PAR, NOD)
        self.assertEqual(count, 6)
        bad = text.replace("Xt tail vctl vss tailsrc", "Xt tail vctl tailsrc")
        with self.assertRaises(bench.NetlistRefused):
            bench.screen(bad, DEV, PAR, NOD)
        loop = text.replace("Xb d g s s sg13_lv_nmos w=10u l=0.13u", "Xb d g s tailsrc")
        with self.assertRaises(bench.NetlistRefused):
            bench.screen(loop, DEV, PAR, NOD)

    def test_carriage_return_and_inline_comment(self):
        with self.assertRaises(bench.NetlistRefused):
            bench.screen(GOOD.replace("\n", "\r\n"), DEV, PAR, NOD)
        with self.assertRaises(bench.NetlistRefused):
            bench.screen(GOOD.replace("w=20u", "w=20u ; hidden"), DEV, PAR, NOD)


def ring_table(freq_ghz, offsets_turn, swing=0.5, n=6000, dt_ps=1.0, extra=None, amp_growth=0.0):
    """Eight phases written by the test: d_k = swing/2 sin(2 pi (f t - k/8 - offset_k)), as p_k = +d/2, n_k = -d/2."""
    t = [i * dt_ps * 1e-12 for i in range(n)]
    tab = {"time": t}
    for k in range(4):
        off = offsets_turn[k]
        amp = [swing * (1 + amp_growth * i / n) for i in range(n)]
        d = [a * math.sin(2 * math.pi * (freq_ghz * 1e9 * x - k / 8.0 - off)) for a, x in zip(amp, t)]
        tab["v(p%d)" % k] = [0.6 + y / 2 for y in d]
        tab["v(n%d)" % k] = [0.6 - y / 2 for y in d]
    if extra:
        tab.update(extra)
    return tab


class Analyse(unittest.TestCase):
    def test_exact_ring(self):
        a = bench.analyse(ring_table(2.0, [0, 0, 0, 0]), 0.3, 4, 0.1)
        self.assertTrue(a["oscillates"])
        self.assertAlmostEqual(a["frequency_ghz"], 2.0, places=3)
        self.assertLess(bench.spacing_pp(a["positions_turn"]), 1e-3)

    def test_one_phase_late(self):
        a = bench.analyse(ring_table(2.0, [0, 0.01, 0, 0]), 0.3, 4, 0.1)
        pos = a["positions_turn"]
        # phase 1 (rising) and phase 5 (its falling crossing) are both 0.01 turn late
        self.assertAlmostEqual(pos[1], 0.01, places=3)
        self.assertAlmostEqual(pos[5], 0.01, places=3)
        self.assertAlmostEqual(bench.spacing_pp(pos), 0.01, places=3)

    def test_rest_is_not_oscillation(self):
        tab = ring_table(2.0, [0, 0, 0, 0], swing=1e-9)
        a = bench.analyse(tab, 0.3, 4, 0.1)
        self.assertFalse(a["oscillates"])

    def test_too_few_cycles(self):
        a, exc = outcome(bench.BenchError, bench.analyse, ring_table(0.8, [0, 0, 0, 0]), 0.3, 4, 0.1)
        self.assertIsNone(exc)
        self.assertFalse(a["oscillates"])
        self.assertRegex(a["why"], r"^[0-4] rising crossings of phase 0 after settling; 5 needed$")

    def test_a_phase_with_too_few_cycles(self):
        # phase 0 runs at 2 GHz and the fourth stage at a quarter of it, with the full swing
        slow = ring_table(0.5, [0, 0, 0, 0])
        a = bench.analyse(ring_table(2.0, [0, 0, 0, 0], extra={n: slow[n] for n in ("v(p3)", "v(n3)")}), 0.3, 4, 0.1)
        self.assertFalse(a["oscillates"])
        self.assertRegex(a["why"], r"^phase 3 crossed only [0-3] times in whole cycles after settling$")

    def test_growth_is_measured(self):
        a = bench.analyse(ring_table(2.0, [0, 0, 0, 0], amp_growth=0.5), 0.3, 4, 0.1)
        self.assertGreater(a["swing_growth"], 0.05)

    def test_input_capacitance_from_charge(self):
        # node p0 a sine of 0.5 V pp at 2 GHz; the current into a 10 fF capacitor on it is C dv/dt
        f, c = 2e9, 10e-15
        tab = ring_table(2.0, [0, 0, 0, 0])
        t = tab["time"]
        v = tab["v(p0)"]
        i = [c * (v[k + 1] - v[k - 1]) / (t[k + 1] - t[k - 1]) if 0 < k < len(t) - 1 else 0.0 for k in range(len(t))]
        tab["i(vamp1)"] = i
        got, _ = bench.charge_capacitance(tab, 0.3, [("v(p0)", "i(vamp1)")])
        self.assertAlmostEqual(got / c, 1.0, delta=0.01)


class Table(unittest.TestCase):
    def write(self, text):
        d = tempfile.mkdtemp()
        p = os.path.join(d, "w.txt")
        with io.open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        return p

    def rows(self, n=120):
        return "".join("%g %g %g\n" % (k * 1e-12, 0.1, 0.2) for k in range(n))

    def test_good(self):
        p = self.write("time v(a) v(b)\n" + self.rows())
        t = bench.read_table(p, ["v(a)", "v(b)"])
        self.assertEqual(len(t["v(b)"]), 120)

    def test_repeated_vector_refused(self):
        p = self.write("time v(a) v(a)\n" + self.rows())
        with self.assertRaises(bench.BenchError):
            bench.read_table(p, ["v(a)", "v(a)"])

    def test_wrong_header_or_short_row_refused(self):
        with self.assertRaises(bench.BenchError):
            bench.read_table(self.write("time v(a) v(c)\n" + self.rows()), ["v(a)", "v(b)"])
        with self.assertRaises(bench.BenchError):
            bench.read_table(self.write("time v(a) v(b)\n" + self.rows() + "1 2\n"), ["v(a)", "v(b)"])
        with self.assertRaises(bench.BenchError):
            bench.read_table(self.write("time v(a) v(b)\n" + self.rows() + "0 1 2\n"), ["v(a)", "v(b)"])


def raised(kind, fn, *args):
    """The exception of kind that fn(*args) raises, or None when it raises none: so that a test asserts on it and
    fails, not errs, when the code does not refuse. Any other exception is not held: the test errs (GF1R4, F7)."""
    try:
        fn(*args)
    except kind as exc:
        return exc
    return None


def outcome(kind, fn, *args):
    """(value, None) or (None, the exception of kind), for a test to assert on; any other exception errs the test."""
    try:
        return fn(*args), None
    except kind as exc:
        return None, exc


class Decisions(unittest.TestCase):
    def test_reach(self):
        for name, f, want in (("on the line", 1.919, True), ("above", 2.5, True), ("just below", 1.918, False),
                              ("no oscillation", None, False), ("NaN", float("nan"), False)):
            with self.subTest(name):
                self.assertEqual(bool(check.reach_ok(f, 1.919)), want)

    def summary(self, fs, holes=False):
        vs = [0.1 * k for k in range(len(fs))]
        rs = [({"oscillates": True, "frequency_ghz": f} if f else {"oscillates": False}) for f in fs]
        return check.sweep_summary(vs, rs)

    def test_cover(self):
        band = [1.25, 1.62]
        for name, fs, want in (("spans the band", [None, 1.0, 1.4, 2.0], True),
                               ("does not reach down", [None, 1.3, 1.4, 2.0], False),
                               ("does not reach up", [None, 1.0, 1.4, 1.6], False),
                               ("not monotonic", [1.0, 1.7, 1.4, 2.0], False),
                               ("a hole", [1.0, None, 1.4, 2.0], False),
                               ("falling is monotonic too", [2.0, 1.4, 1.0, None], True),
                               ("never oscillates", [None, None, None], False)):
            with self.subTest(name):
                self.assertEqual(check.cover_ok(self.summary(fs), band)[0], want)
        nan = float("nan")
        for name, ends, want in (("ends just past the band", (1.2499, 1.6201), True), ("ends on the band", (1.25, 1.62), True),
                                 ("NaN lowest", (nan, 2.0), False), ("NaN highest", (1.0, nan), False),
                                 ("both NaN", (nan, nan), False), ("infinite highest", (1.0, float("inf")), False)):
            with self.subTest(name):
                sm = {"contiguous": True, "monotonic": True, "fmin": ends[0], "fmax": ends[1]}
                self.assertEqual(check.cover_ok(sm, band)[0], want)

    def test_spacing_verdict(self):
        for name, args, want in (("pass when the upper bound is within", (0.006, 0.005, 0.0075, 0.0075), "pass"),
                                 ("fail when the lower bound is above", (0.009, 0.0076, 0.011, 0.0075), "fail"),
                                 ("undecided between", (0.0068, 0.006, 0.0081, 0.0075), "undecided"),
                                 ("a figure on the line at its upper bound passes", (0.007, 0.006, 0.0075, 0.0075), "pass"),
                                 ("NaN fails", (float("nan"), 0.005, 0.006, 0.0075), "fail")):
            with self.subTest(name):
                self.assertEqual(check.spacing_verdict(*args), want)

    def test_mismatch_guard(self):
        # phase 0 is the reference: its sd is zero whenever mismatch acts (the first draft of the guard used min)
        self.assertTrue(check.mismatch_acting([0.0] + [0.0004] * 7, 1e-6))
        self.assertFalse(check.mismatch_acting([0.0] * 8, 1e-6))
        with self.subTest("a NaN sd fails"):
            self.assertFalse(check.mismatch_acting([0.0] + [0.0004] * 6 + [float("nan")], 1e-6))
            self.assertFalse(check.mismatch_acting([float("nan")] * 8, 1e-6))

    def test_distinct_stages_are_not_pooled(self):
        # W9: one sd over the eight phases only when the four stages are one circuit
        self.assertTrue(check.spacing_pooled(["stage"] * 4))
        for k in range(4):
            names = ["stage"] * 4
            names[k] = "other"
            with self.subTest(distinct=k):
                self.assertFalse(check.spacing_pooled(names))
        self.assertFalse(check.spacing_pooled(["s0", "s1", "s2", "s3"]))

    def test_the_second_look_has_new_seeds(self):
        # W10: the seeds typed here
        self.assertEqual(check.look_seeds(1, 3, 4), ([1, 2, 3], [4, 5, 6, 7]))
        first, second = check.look_seeds(5, 10, 10)
        self.assertEqual(first, list(range(5, 15)))
        self.assertEqual(second, list(range(15, 25)))

    def test_spacing_stats(self):
        nominal = [0.001 * k for k in range(8)]
        # four seeds; phase 3 moves by +-0.0005 about the nominal, the rest sit on it
        seeds = []
        for j in range(4):
            sign = 1 if j % 2 else -1
            seeds.append([0.001 * k + sign * 0.0005 * (k == 3) for k in range(8)])
        with self.subTest("each phase its own sd, n degrees of freedom"):
            sds, dof, offsets = check.spacing_stats(seeds, nominal, pooled=False)
            self.assertEqual(dof, 4)
            self.assertGreater(sds[3], sds[0])
            self.assertAlmostEqual(max(abs(o) for o in offsets), 0.0, places=12)
        with self.subTest("pooled: one sd, one degree of freedom a seed (the least, whatever the correlation)"):
            sdp, dofp, _ = check.spacing_stats(seeds, nominal, pooled=True)
            self.assertEqual(dofp, 4)
            self.assertEqual(len(set(sdp)), 1)
        with self.subTest("a shift common to all eight phases in one seed changes nothing"):
            shifted = [list(x) for x in seeds]
            shifted[2] = [x + 0.01 for x in shifted[2]]
            self.assertEqual([round(x, 12) for x in check.spacing_stats(shifted, nominal, False)[0]],
                             [round(x, 12) for x in check.spacing_stats(seeds, nominal, False)[0]])
        with self.subTest("the centre is the nominal run, not the seeds' mean"):
            moved = [[x + 0.0002 * (k == 5) for k, x in enumerate(sd)] for sd in seeds]
            sds_m, _, offs = check.spacing_stats(moved, nominal, False)
            self.assertGreater(sds_m[5], 0.0001)
            self.assertGreater(max(abs(o) for o in offs), 0.0001)
        with self.subTest("the figure"):
            sds, dof, _ = check.spacing_stats(seeds, nominal, pooled=False)
            fig, lo, hi = check.spacing_figures(nominal, sds, dof, 0.95)
            c = check.centred(nominal)
            self.assertAlmostEqual(fig, max(m + 3 * x for m, x in zip(c, sds)) - min(m - 3 * x for m, x in zip(c, sds)))
            self.assertLess(lo, fig)
            self.assertGreater(hi, fig)

    def test_chi2(self):
        # tabulated: chi-square, 29 degrees of freedom: 0.05 -> 17.708, 0.95 -> 42.557
        self.assertAlmostEqual(check.chi2_quantile(0.05, 29), 17.708, delta=0.05)
        self.assertAlmostEqual(check.chi2_quantile(0.95, 29), 42.557, delta=0.05)
        # tabulated: chi-square, 20 and 50 degrees of freedom at 0.05: 10.851 and 34.764
        self.assertAlmostEqual(check.chi2_quantile(0.05, 20), 10.851, delta=0.05)
        self.assertAlmostEqual(check.chi2_quantile(0.05, 50), 34.764, delta=0.05)
        # the bounds the README quotes: 20 seeds pooled, one degree of freedom a seed, one-sided 0.95: x1.358 on the sd
        _, lo, hi = check.spacing_figures([0.0] * 8, [0.001] * 8, 20, 0.95)
        self.assertAlmostEqual(hi / 0.006, 1.358, delta=0.005)
        self.assertAlmostEqual(check.spacing_figures([0.0] * 8, [0.001] * 8, 50, 0.95)[2] / 0.006, 1.199, delta=0.005)
        with self.subTest("each look's confidence: pooled, one sd sets the figure"):
            self.assertAlmostEqual(check.look_confidence(0.9, 2), 0.95)
        with self.subTest("each look's confidence: each phase its own sd, two set the figure"):
            self.assertAlmostEqual(check.look_confidence(0.9, 2, 2), 0.975)
        with self.subTest("check 4's own: pooled and not"):
            self.assertAlmostEqual(check.spacing_confidence(0.9, True), 0.95)
            self.assertAlmostEqual(check.spacing_confidence(0.9, False), 0.975)
        with self.subTest("check 8's stages: one circuit, stage 0 for all; not one, each"):
            self.assertEqual(check.stages_to_analyse(["s"] * 4), [0])
            self.assertEqual(check.stages_to_analyse(["a", "b", "c", "d"]), [0, 1, 2, 3])
            self.assertEqual(check.stages_to_analyse(["a", "a", "a", "b"]), [0, 1, 2, 3])

    def test_effective_dof(self):
        rng = random.Random(3)
        with self.subTest("all eight together: one a seed"):
            seeds = [draw("all eight together", rng) for _ in range(30)]
            self.assertAlmostEqual(check.effective_dof(seeds, [0.0] * 8), 1.0, places=9)
        with self.subTest("independent: near 7 a seed at many seeds"):
            seeds = [draw("independent", rng) for _ in range(2000)]
            self.assertAlmostEqual(check.effective_dof(seeds, [0.0] * 8), 7.0, delta=0.2)

    def test_wrong_pass_chance(self):
        # The chance the gate prints, 1 - spacing.confidence, held by drawing seeds: at a true figure equal to the line,
        # the two looks' rule passes at most that often, for phases independent, opposite phases correlated (the
        # passing stub's -0.46 to -0.72: WF1), and all eight moving together (one degree of freedom a seed). (A comment,
        # not a docstring: unittest's verbose line would carry a docstring's first line, and the break harness reads
        # that line.)
        conf_all = AUTH["spacing"]["confidence"]
        first, second = AUTH["spacing"]["seeds_first_look"], AUTH["spacing"]["seeds_second_look"]
        trials = 1000
        # the chance printed, and three standard errors of a count of 1000 trials (0.028 at 0.1)
        limit = (1 - conf_all) + 3 * math.sqrt(conf_all * (1 - conf_all) / trials)
        for kind in ("independent", "opposite phases correlated at -0.65", "all eight together"):
            with self.subTest(kind=kind, what="the true sd by hand against 20000 draws"):
                rng = random.Random(7)
                acc = sum(check.centred(draw(kind, rng))[0] ** 2 for _ in range(20000)) / 20000.0
                self.assertAlmostEqual(math.sqrt(acc) / true_sd(kind), 1.0, delta=0.02)
            for pooled in (True, False):
                with self.subTest(kind=kind, pooled=pooled):
                    rate = wrong_pass_rate(kind, pooled, trials, first, second, conf_all)
                    self.assertLessEqual(rate, limit, "%s, pooled %s: %.3f wrong passes" % (kind, pooled, rate))


    def test_doubling(self):
        # period linear in load: T = 0.4 + 0.1 L (ns); L = 0, 1, 2
        f = [1 / 0.4, 1 / 0.5, 1 / 0.6]
        ok, f2p, fallp, _ = check.doubling_ok(f[0], f[1], f[2], 0.1)
        for name, f2, want in (("on the prediction", f[2], True),
                               ("a fall 15 percent short", f[1] - 0.85 * fallp, False),
                               ("a fall 15 percent beyond", f[1] - 1.15 * fallp, False),
                               ("a fall 5 percent beyond", f[1] - 1.05 * fallp, True),
                               ("NaN", float("nan"), False)):
            with self.subTest(name):
                self.assertEqual(bool(check.doubling_ok(f[0], f[1], f2, 0.1)[0]), want)
        with self.subTest("a load that does nothing: no fall predicted, so no pass"):
            self.assertFalse(check.doubling_ok(2.0, 2.0, 2.0, 0.1)[0])

    def test_swap(self):
        for name, args, want in (("a rise of 10 percent", (2.0, 2.2, 0.05), True),
                                 ("a rise of 2.5 percent", (2.0, 2.05, 0.05), False),
                                 ("a fall of 25 percent", (2.0, 1.5, 0.05), False),
                                 ("NaN swapped", (2.0, float("nan"), 0.05), False),
                                 ("NaN slow", (float("nan"), 2.2, 0.05), False)):
            with self.subTest(name):
                self.assertEqual(bool(check.swap_ok(*args)[0]), want)

    def test_verdict_at_another_line_says_so(self):
        self.assertEqual(check.verdict_line(True, 1.919, 1.919), "GATE F1: PASSED")
        self.assertEqual(check.verdict_line(False, 1.919, 1.919), "GATE F1: NOT PASSED")
        v = check.verdict_line(True, 1.5, 1.919)
        self.assertNotEqual(v, "GATE F1: PASSED")
        self.assertIn("NOT F1'S LINE", v)
        self.assertIn("1.5", v)

    def test_vctl_for(self):
        s = self.summary([None, 1.0, 2.0])
        v, slope = check.vctl_for(s, 1.5)
        self.assertAlmostEqual(v, 0.15)
        self.assertAlmostEqual(slope, 10.0)
        self.assertIsNone(check.vctl_for(s, 2.5))


def draw(kind, rng):
    """Eight raw deviations of one seed (before centring), of the kind named."""
    if kind == "independent":
        return [rng.gauss(0, 1) for _ in range(8)]
    if kind == "all eight together":
        g = rng.gauss(0, 1)
        return [g, g, g, g, -g, -g, -g, -g]
    r = 0.65
    u = [rng.gauss(0, 1) for _ in range(4)]
    return u + [-r * u[k] + math.sqrt(1 - r * r) * rng.gauss(0, 1) for k in range(4)]


def true_sd(kind):
    """Each centred phase's true sd for the kind, the same for all eight by symmetry, by hand: a phase less the
    mean of eight unit phases whose opposite pairs correlate at r has variance 1 - (1 + r)/8 (independent: r = 0;
    here r = -0.65; all together: every phase is +-g and the mean is 0, so 1)."""
    if kind == "independent":
        return math.sqrt(1 - 1 / 8.0)
    if kind == "all eight together":
        return 1.0
    return math.sqrt(1 - (1 - 0.65) / 8.0)


def wrong_pass_rate(kind, pooled, trials, first, second, conf_all, dof_scale=1):
    """The share of trials the gate's two-look rule passes when the true figure (6 x the true sd, centres at zero)
    equals the line. dof_scale multiplies the degrees of freedom the gate gives (7 shows the first revision's rule)."""
    rng = random.Random(20261210)
    line = 0.0075
    a = line / (6.0 * true_sd(kind))
    nominal = [0.0] * 8
    conf = check.spacing_confidence(conf_all, pooled)
    passes = 0
    for _ in range(trials):
        seeds = [[a * x for x in draw(kind, rng)] for _ in range(first)]
        for look in (1, 2):
            if look == 2:
                seeds += [[a * x for x in draw(kind, rng)] for _ in range(second)]
            sds, dof, _ = check.spacing_stats(seeds, nominal, pooled)
            dof *= dof_scale
            fig, lo, hi = check.spacing_figures(nominal, sds, dof, conf)
            vd = check.spacing_verdict(fig, lo, hi, line)
            if vd != "undecided":
                break
        passes += vd == "pass"
    return passes / float(trials)


class Prediction(unittest.TestCase):
    def write(self, text):
        d = tempfile.mkdtemp()
        with io.open(os.path.join(d, "prediction.json"), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        return d

    GOODP = '{"claimed_option": "a", "options": {"a": {"stage_delay_ps": 62.5, "frequency_ghz": 2.0, "from": "x"}, "b": {"stage_delay_ps": 100, "frequency_ghz": 1.25, "from": "y"}}}'

    def test_good(self):
        got, exc = outcome(check.Refused, check.read_prediction, self.write(self.GOODP), ["a", "b"], 0.01)
        self.assertIsNone(exc)
        self.assertEqual(got[0]["claimed_option"], "a")
        for f in ("1.985", "2.015"):
            with self.subTest("a frequency within the tolerance of its stage delay, on each side: %s" % f):
                got, exc = outcome(check.Refused, check.read_prediction, self.write(self.GOODP.replace('"frequency_ghz": 2.0', '"frequency_ghz": ' + f)), ["a", "b"], 0.01)
                self.assertIsNone(exc)
                self.assertEqual(got[0]["claimed_option"], "a")

    def test_bad(self):
        bad = [
            self.GOODP.replace('"claimed_option": "a"', '"claimed_option": "a", "claimed_option": "b"'),
            self.GOODP.replace('"claimed_option": "a"', '"claimed_option": "c"'),
            self.GOODP.replace('"frequency_ghz": 2.0', '"frequency_ghz": 2.5'),
            self.GOODP.replace('"frequency_ghz": 2.0', '"frequency_ghz": 1.6'),
            self.GOODP.replace('"from": "x"', '"from": " "'),
            self.GOODP.replace('"stage_delay_ps": 62.5', '"stage_delay_ps": NaN'),
            self.GOODP.replace('"from": "x"', '"from": "x", "reach_ghz": 3'),
            self.GOODP.replace(', "b": {"stage_delay_ps": 100, "frequency_ghz": 1.25, "from": "y"}', ""),
        ]
        for text in bad:
            with self.subTest(text[:120]), self.assertRaises(check.Refused, msg=text):
                check.read_prediction(self.write(text), ["a", "b"], 0.01)


class SpeakingStub(unittest.TestCase):
    def test_netlist_that_tries_to_set_a_figure_fails_by_name(self):
        p = subprocess.run([sys.executable, "-I", "-B", os.path.join(GATE, "check.py"),
                            "--profile", "profiles/ihp-sg13g2.json",
                            "--generator", "cells/ring/gate/stubs/fail_speaks.py",
                            "--work", os.path.join(tempfile.mkdtemp(), "w")],
                           cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120)
        out = p.stdout.decode("utf-8", "replace").splitlines()
        self.assertEqual(p.returncode, 1)
        self.assertEqual(out[-1], "GATE F1: NOT PASSED")
        fails = [l for l in out if l.startswith("FAIL")]
        self.assertTrue(fails)
        self.assertTrue(all(l.startswith("FAIL   5b") for l in fails), fails)
        self.assertTrue(any("the card '.meas' is refused" in l for l in fails), fails)


if __name__ == "__main__":
    unittest.main()
