"""SB's tests of spec/pad.py and of the transmit and sampler parts of spec/budget.py (2026-12-10; the transmit
part rewritten for the lead's second-round decisions, brief-SB2.md).

The earlier models' figures are kept here as numbers, with whose they are:
  VBQ   the verifier of the study (scratchpad/verify/VBQ/work/w2_eye.py): exact state space, order 7
  BQ    the study (scratchpad/BQ/bq_eye.py), its table A.2; it and gate F3's draft (an Euler integrator) read
        0.9730 / 0.9554 where VBQ reads 0.9729 / 0.9553
"""
import cmath
import contextlib
import copy
import hashlib
import io
import json
import math
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from spec import budget, pad   # noqa: E402

VBQ_5G_TOP = {3.5: 0.9729, 6.0: 0.9553}
BQ_AND_GF3_5G_TOP = {3.5: 0.9730, 6.0: 0.9554}
BQ_TABLE_A2_LOSS = {           # (rate, dB, capacitance a side in pF): the ideal source's loss to the pad alone
    (5.0, 3.5, 1.016): 0.0271, (5.0, 6.0, 1.016): 0.0447, (5.0, 3.5, 0.484): 0.0174, (5.0, 6.0, 0.484): 0.0288,
    (2.5, 3.5, 1.016): 0.0136, (2.5, 6.0, 1.016): 0.0224, (2.5, 3.5, 0.484): 0.0087, (2.5, 6.0, 0.484): 0.0144,
}
VBQ_SHIFTED_5G_6DB_TOP = {0.05: 0.9053, 0.07: 0.8853}    # one boundary moved late by this many UI


def targets():
    with io.open(os.path.join(ROOT, "spec", "targets.json"), encoding="utf-8") as f:
        return json.load(f)


def network():
    pm = targets()["pad_model"]
    return pm["total_capacitance_pf"], pm["bond_inductance_nh"]["value"], pm["termination_ohm"]["value"]


@contextlib.contextmanager
def patched(owner, key, value):
    """Set owner[key] (a dict) or owner.key (a module) for the length of a block."""
    is_dict = isinstance(owner, dict)
    had = (key in owner) if is_dict else hasattr(owner, key)
    old = (owner.get(key) if is_dict else getattr(owner, key, None))
    if is_dict:
        owner[key] = value
    else:
        setattr(owner, key, value)
    pad._width.cache_clear()
    try:
        yield
    finally:
        if is_dict:
            if had:
                owner[key] = old
            else:
                del owner[key]
        else:
            setattr(owner, key, old)
        pad._width.cache_clear()


class Pad(unittest.TestCase):
    def width(self, rate, db, c, order=7, shifts=(0.0, 0.0, 0.0, 0.0)):
        _, l_nh, r_ohm = network()
        return pad.eye_width_ui(rate, db, c, l_nh, r_ohm, order, shifts)

    def test_the_network_is_the_targets_files(self):
        caps, l_nh, r_ohm = network()
        self.assertEqual(caps, [0.484, 1.016])
        self.assertEqual((l_nh, r_ohm), (1.0, 50.0))

    def test_5g_top_capacitance_is_the_verifiers_figure_to_four_decimals(self):
        for db, want in VBQ_5G_TOP.items():
            with self.subTest(db=db):
                w = self.width(5.0, db, 1.016)
                self.assertEqual(round(w, 4), want, w)
                self.assertLessEqual(abs(w - BQ_AND_GF3_5G_TOP[db]), 1.5e-4, w)

    def test_the_eight_losses_of_the_studys_table_a2(self):
        for (rate, db, c), want in BQ_TABLE_A2_LOSS.items():
            with self.subTest(rate=rate, db=db, c=c):
                _, l_nh, r_ohm = network()
                self.assertLessEqual(abs(pad.pad_loss_ui(rate, db, c, l_nh, r_ohm) - want), 2e-4)

    def test_orders_6_and_7_agree_to_four_decimals(self):
        for (rate, db, c) in BQ_TABLE_A2_LOSS:
            with self.subTest(rate=rate, db=db, c=c):
                self.assertLess(abs(self.width(rate, db, c, 6) - self.width(rate, db, c, 7)), 0.5e-4)

    def test_a_boundary_shift_adds_to_the_loss_exactly(self):
        for rate in (5.0, 2.5):
            base = self.width(rate, 6.0, 1.016)
            for j in range(4):
                for s in (0.05, 0.07, -0.05, -0.07):
                    with self.subTest(rate=rate, boundary=j, shift=s):
                        sh = [0.0] * 4
                        sh[j] = s
                        self.assertLess(abs(base - self.width(rate, 6.0, 1.016, 7, sh) - abs(s)), 1e-4)
        for s, want in VBQ_SHIFTED_5G_6DB_TOP.items():
            with self.subTest(vbq_shift=s):
                self.assertEqual(round(self.width(5.0, 6.0, 1.016, 7, (0.0, s, 0.0, 0.0)), 4), want)

    def test_two_boundaries_moved_cost_their_spread(self):
        base = self.width(5.0, 6.0, 1.016)
        self.assertLess(abs(base - self.width(5.0, 6.0, 1.016, 7, (0.0, 0.05, 0.0, -0.02)) - 0.07), 1e-4)

    def test_every_transition_crosses_once(self):
        caps, l_nh, r_ohm = network()
        for order in (6, 7):
            bits = pad.pattern(order)
            transitions = sum(1 for i in range(len(bits)) if bits[i] != bits[i - 1])
            self.assertEqual(pad.crossing_count(5.0, 6.0, caps[1], l_nh, r_ohm, order), transitions)

    def test_the_de_bruijn_sequence_holds_every_window_once(self):
        for order in range(1, 9):
            with self.subTest(order=order):
                seq = pad.debruijn(order)
                windows = [tuple(seq[i:i + order]) for i in range(len(seq) - order + 1)]
                self.assertEqual(len(windows), 2 ** order)
                self.assertEqual(len(set(windows)), 2 ** order)

    def test_the_pattern_puts_every_window_on_every_boundary(self):
        for order in (3, 4, 5, 6, 7):
            with self.subTest(order=order):
                bits = pad.pattern(order)
                n = len(bits)
                self.assertEqual(n % 4, 0)
                seen = set()
                for i in range(n):
                    seen.add((tuple(bits[(i + k) % n] for k in range(order)), i % 4))
                self.assertEqual(len(seen), 4 * 2 ** order)

    def test_with_no_de_emphasis_the_pad_takes_nothing_and_the_loss_grows_with_it(self):
        # the lead's measurement behind the second round's decision 1 (2026-12-10)
        _, l_nh, r_ohm = network()
        for rate in (5.0, 2.5):
            for c in (0.364, 0.484, 1.016):
                with self.subTest(rate=rate, c=c):
                    losses = [pad.pad_loss_ui(rate, db, c, l_nh, r_ohm) for db in (0.0, 1.0, 3.5, 6.0)]
                    self.assertLess(losses[0], 2e-4)
                    self.assertGreaterEqual(losses[0], 0.0)
                    for a, b in zip(losses[:-1], losses[1:]):
                        self.assertLess(a, b)

    def test_de_emphasis_levels(self):
        # with no de-emphasis the pad's loss is the wire's and capacitance's alone, and smaller than at 3.5 dB
        _, l_nh, r_ohm = network()
        self.assertLess(pad.pad_loss_ui(5.0, 0.0, 1.016, l_nh, r_ohm), pad.pad_loss_ui(5.0, 3.5, 1.016, l_nh, r_ohm))

    def test_a_piece_with_two_crossings_and_ends_of_one_sign(self):
        for name, lv, s1, s2, p1, p2, span in (
                ("real poles", -0.5, 3.0 + 0j, -3.0 + 0j, -0.01 + 0j, -0.05 + 0j, 400.0),
                ("ringing", 0.2, 0.5 * cmath.exp(0.3j), 0.5 * cmath.exp(-0.3j), -0.002 + 0.2j, -0.002 - 0.2j, 100.0)):
            with self.subTest(name):
                f = lambda u: lv + (s1 * cmath.exp(p1 * u) + s2 * cmath.exp(p2 * u)).real   # noqa: E731
                step = 0.001
                brute, prev = [], f(0.0)
                for k in range(1, int(span / step) + 1):
                    now = f(k * step)
                    if (now < 0) != (prev < 0):
                        brute.append((k - 0.5) * step)
                    prev = now
                self.assertGreaterEqual(len(brute), 2)
                got = pad.piece_crossings(lv, s1, s2, p1, p2, span)
                self.assertEqual(len(got), len(brute), (got, brute))
                for a, b in zip(got, brute):
                    self.assertLess(abs(a - b), step)
        self.assertEqual((pad.piece_crossings(-0.5, 3.0 + 0j, -3.0 + 0j, -0.01 + 0j, -0.05 + 0j, 400.0)[0] > 0), True)

    def test_the_slope_zeros_are_where_the_slope_changes_sign(self):
        s1, p1 = 0.7 * cmath.exp(1.1j), -0.003 + 0.15j
        got = pad._slope_zeros(s1, s1.conjugate(), p1, p1.conjugate(), 120.0, True)
        d = lambda u: (s1 * p1 * cmath.exp(p1 * u)).real   # noqa: E731
        brute = [k * 0.001 for k in range(1, 120000) if (d(k * 0.001) < 0) != (d((k - 1) * 0.001) < 0)]
        self.assertEqual(len(got), len(brute))
        for a, b in zip(got, brute):
            self.assertLess(abs(a - b), 0.002)

    def test_a_slow_network_on_a_short_pattern_closes_its_period(self):
        # the transient lasts several periods here, so the closed-form sum over earlier repeats matters
        # (a slow pole of 113 ps against a period of 1200 ps: e^(-10.6) is far above the check's 1e-9)
        p1, p2 = pad.poles(5.0, 1.0, 50.0)
        self.assertGreater(abs(cmath.exp(p1 * 1200.0)), 1e-6)
        w = pad.eye_width_ui(10.0, 0.0, 5.0, 1.0, 50.0, order=1)
        self.assertTrue(0.0 < w < 1.0, w)
        self.assertEqual(pad.crossing_count(10.0, 0.0, 5.0, 1.0, 50.0, order=1), 8)

    def test_each_crossing_is_a_zero_of_the_output_started_from_rest(self):
        # a second formula: the network started from rest, every step's response added for many periods (in seconds)
        for rate, db, c, order, periods in ((5.0, 6.0, 1.016, 7, 3), (10.0, 0.0, 5.0, 1, 40), (2.5, 3.5, 0.484, 6, 3)):
            with self.subTest(rate=rate, db=db, c=c):
                C, L, R = c * 1e-12, 1e-9, 50.0
                a1, a2 = (L + R * R * C) / (2 * R), L * R * C / (2 * R)
                q1 = (-a1 + cmath.sqrt(a1 * a1 - 4 * a2)) / (2 * a2)
                q2 = (-a1 - cmath.sqrt(a1 * a1 - 4 * a2)) / (2 * a2)
                bits = [2 * b - 1 for b in pad.pattern(order)]
                n, ui = len(bits), 1e-9 / rate
                rr = 10 ** (-db / 20.0)
                lvl = [(1 + rr) / 2 * bits[i] - (1 - rr) / 2 * bits[i - 1] for i in range(n)]
                steps = [(j * n * ui + i * ui, lvl[i] - (lvl[i - 1] if (i or j) else 0.0)) for j in range(periods) for i in range(n)]
                times = pad.crossing_times_ps(rate, db, c, 1.0, 50.0, order)
                for tc in times[:: max(1, len(times) // 12)]:
                    t = (periods - 1) * n * ui + tc * 1e-12
                    y = sum(dv * (1 + (q2 * cmath.exp(q1 * (t - tk)) - q1 * cmath.exp(q2 * (t - tk))) / (q1 - q2)).real
                            for tk, dv in steps if tk <= t)
                    self.assertLess(abs(y), 1e-6, (tc, y))

    def test_a_recursion_that_does_not_close_is_refused(self):
        good = pad.jumps
        with patched(pad, "jumps", lambda p1, p2: tuple(1.01 * x for x in good(p1, p2))):
            with self.assertRaisesRegex(pad.PadError, "does not return to the closed form"):
                pad.eye_width_ui(5.0, 6.0, 1.016, 1.0, 50.0)

    def test_a_pattern_with_no_crossing_is_refused(self):
        with patched(pad, "pattern", lambda order: [0] * 8):
            with self.assertRaisesRegex(pad.PadError, "crossed the threshold 0 times"):
                pad.eye_width_ui(5.0, 6.0, 1.016, 1.0, 50.0)

    def test_refusals(self):
        for name, call, words in (
                ("order 0", lambda: pad.debruijn(0), "order must be a whole number"),
                ("order 13", lambda: pad.debruijn(13), "order must be a whole number"),
                ("order as a float", lambda: pad.debruijn(7.0), "order must be a whole number"),
                ("no capacitance", lambda: pad.eye_width_ui(5.0, 6.0, 0.0, 1.0, 50.0), "capacitance_pf must be a positive"),
                ("no wire", lambda: pad.eye_width_ui(5.0, 6.0, 1.0, 0.0, 50.0), "inductance_nh must be a positive"),
                ("no resistance", lambda: pad.eye_width_ui(5.0, 6.0, 1.0, 1.0, -50.0), "resistance_ohm must be a positive"),
                ("a NaN capacitance", lambda: pad.eye_width_ui(5.0, 6.0, float("nan"), 1.0, 50.0), "capacitance_pf must be a positive"),
                ("critically damped", lambda: pad.eye_width_ui(5.0, 6.0, 1.0, 2.5 * (3 - 2 * math.sqrt(2)), 50.0), "critically damped"),
                ("rate 0", lambda: pad.eye_width_ui(0.0, 6.0, 1.0, 1.0, 50.0), "rate must be a positive"),
                ("rate as text", lambda: pad.eye_width_ui("5", 6.0, 1.0, 1.0, 50.0), "rate must be a positive"),
                ("negative de-emphasis", lambda: pad.eye_width_ui(5.0, -1.0, 1.0, 1.0, 50.0), "de-emphasis must be"),
                ("a shift of half a UI", lambda: pad.eye_width_ui(5.0, 6.0, 1.0, 1.0, 50.0, 7, (0.5, 0, 0, 0)), "shifts_ui must be four"),
                ("three shifts", lambda: pad.eye_width_ui(5.0, 6.0, 1.0, 1.0, 50.0, 7, (0, 0, 0)), "shifts_ui must be four")):
            with self.subTest(name):
                with self.assertRaisesRegex(pad.PadError, words):
                    call()


class TransmitBudget(unittest.TestCase):
    """The lead's decisions of 2026-12-10, third round (brief-SB3.md): the transmit side on the specifications' terms."""

    @classmethod
    def setUpClass(cls):
        cls.t = budget.build()
        cls.f3 = cls.t["pass_lines"]["F3"]
        cls.q = budget.q_of(budget.BER)
        cls.pt = cls.t["protocol_tx_limits"]
        cls.checks = cls.pt["checks"]

    def case(self, t, rate, db, c):
        return t["pass_lines"]["F3"]["pad_loss_and_band_by_case"]["%g" % rate]["%.1f dB" % db]["%.3f pF" % c]

    def table(self, change):
        t = copy.deepcopy(budget.PROTOCOL_TX_LIMITS)
        change(t)
        return t

    def set_limit(self, rate, kind, value):
        return patched(budget.__dict__, "PROTOCOL_TX_LIMITS",
                       self.table(lambda t: t["PCI Express"][rate]["limits"].__setitem__(kind, value)))

    def assumed(self, key, value):
        changed = copy.deepcopy(budget.ASSUMED[key])
        changed["value"] = value
        return patched(budget.ASSUMED, key, changed)

    # ---- the planted findings of VSB, absent from this tree (brief-SB3.md)

    def test_vsbs_planted_errors_are_absent(self):
        with io.open(os.path.join(ROOT, "spec", "budget.py"), encoding="utf-8") as f:
            src = f.read()
        with io.open(os.path.join(ROOT, "spec", "pad.py"), encoding="utf-8") as f:
            pad_src = f.read()
        self.assertNotIn("PULSE_TOLERANCE_UI - rnd", src)
        self.assertNotIn("PLX and IDT", src)
        self.assertIn("abs(s1 - want[0]) > 1e-9 * (1.0 + abs(want[0])) or abs(s2 - want[1])", pad_src)

    # ---- the limits, from the specification

    def test_pcie_limits_are_the_specifications(self):
        p = budget.PROTOCOL_TX_LIMITS["PCI Express"]
        self.assertEqual(p["5"]["limits"], {"uncorrelated_total_max_ps": 50.0, "uncorrelated_deterministic_max_ps": 30.0,
                                            "pulse_width_total_max_ps": 40.0, "pulse_width_deterministic_max_ps": 40.0})
        self.assertEqual(p["5"]["random_informative_ps_rms"], [1.4, 3.6])
        self.assertEqual(p["2.5"]["limits"], {"uncorrelated_total_max_ps": 100.0, "uncorrelated_deterministic_max_ps": 100.0})
        for g in ("5", "2.5"):
            with self.subTest(rate=g):
                self.assertIn("Revision 6.0, Table 8-6", p[g]["where"])
                self.assertEqual(p[g]["standing"], "confirmed")
                self.assertIn("RP and its verifier VRP", p[g]["standing_note"])
                self.assertIn("not chosen between", p[g]["measured_at"])
                self.assertIn("history", p[g])
        self.assertNotIn("PROTOCOL_TX_NOT_BINDING", budget.__dict__)
        inf = self.pt["data_dependent_inference"]
        self.assertEqual(inf["standing"], "assumed")
        self.assertIn("RP, VRP and the lead each infer", inf["words"])
        for kind, c in self.checks["PCI Express"]["5"].items():
            if not c.get("report"):
                with self.subTest(kind=kind):
                    self.assertIn("each infer", c["rests_on_inference"])

    def test_each_check_and_its_room(self):
        c5, c25 = self.checks["PCI Express"]["5"], self.checks["PCI Express"]["2.5"]
        want = {("5", "uncorrelated_total_max_ps"): (0.2207, 0.25, 0.0293),
                ("5", "uncorrelated_deterministic_max_ps"): (0.08, 0.15, 0.07),
                ("5", "pulse_width_total_max_ps"): (0.9024, 0.9, 0.0024),
                ("5", "pulse_width_deterministic_max_ps"): (0.16, 0.2, 0.04),
                ("2.5", "uncorrelated_total_max_ps"): (0.2057, 0.25, 0.0443),
                ("2.5", "uncorrelated_deterministic_max_ps"): (0.065, 0.25, 0.185)}
        for (g, kind), (ours, line, room) in want.items():
            with self.subTest(rate=g, kind=kind):
                c = (c5 if g == "5" else c25)[kind]
                self.assertEqual((c["ours_ui"], c["line_ui"], c["room_ui"]), (ours, line, room))
                self.assertTrue(c["met"])
        self.assertEqual(c5["pulse_width_total_max_ps"]["room_ps"], 0.48)
        rj = c5["random_informative_ps_rms"]
        self.assertTrue(rj["report"] and rj["inside"])
        self.assertEqual(rj["ours_ps_rms"], 2.0)
        self.assertIn("history and is not checked", rj["note"])

    def held(self, rate, kind, bad, good, words):
        with self.set_limit(rate, kind, bad):
            with self.assertRaisesRegex(SystemExit, words):
                budget.build()
        with self.set_limit(rate, kind, good):
            budget.build()

    def test_the_uncorrelated_total_is_held_on_both_sides(self):
        self.held("5", "uncorrelated_total_max_ps", 44.0, 44.2,
                  r"PCI Express at 5 Gb/s: uncorrelated_total_max_ps: u \+ 2 Q r = 0.220690 UI is over the limit's 0.220000")
        edge = (0.065 + 2 * self.q * 0.010) * 400.0
        self.held("2.5", "uncorrelated_total_max_ps", edge - 0.001, edge + 0.001, r"PCI Express at 2.5 Gb/s: uncorrelated_total_max_ps")

    def test_the_uncorrelated_deterministic_is_held_on_both_sides(self):
        self.held("5", "uncorrelated_deterministic_max_ps", 15.9, 16.0,
                  r"uncorrelated_deterministic_max_ps: u = 0.080000 UI is over the limit's 0.079500")
        self.held("2.5", "uncorrelated_deterministic_max_ps", 25.9, 26.0, r"PCI Express at 2.5 Gb/s: uncorrelated_deterministic")

    def test_the_pulse_width_total_is_held_on_both_sides(self):
        self.held("5", "pulse_width_total_max_ps", 39.0, 39.1,
                  r"pulse_width_total_max_ps: the shortest pulse 1 - u - Q a = 0.902414 UI is under the limit's 0.902500")

    def test_the_pulse_width_deterministic_is_held_on_both_sides(self):
        self.held("5", "pulse_width_deterministic_max_ps", 31.9, 32.0,
                  r"pulse_width_deterministic_max_ps: 2 u = 0.160000 UI is over the limit's 0.159500")
        with self.set_limit("5", "pulse_width_deterministic_max_ps", 32.0):
            t = budget.build()
        self.assertTrue(t["protocol_tx_limits"]["checks"]["PCI Express"]["5"]["pulse_width_deterministic_max_ps"]["nothing_to_spare"])

    def test_q_of_1e12_replaces_the_five_sigma(self):
        self.assertNotIn("pulse_capture_sigmas", budget.ASSUMED)
        self.assertNotIn("pulse_capture_sigmas", self.f3)
        a = budget.adjacent_ui(5.0)
        self.assertAlmostEqual(a, 0.0025, places=12)
        self.assertAlmostEqual(self.f3["tx_stage_uncorrelated_leaves_ui"]["5"]["PCI Express's pulse-width total"],
                               round(0.1 - self.q * a, 4), places=9)

    # ---- the stage's two lines and the ring's

    def test_the_stage_gets_two_lines(self):
        self.assertEqual(self.f3["tx_bounded_ui_pp"], 0.100)
        self.assertEqual(self.f3["tx_stage_data_dependent_ui_pp"], {"5": 0.03, "2.5": 0.045})
        self.assertEqual(self.f3["tx_stage_uncorrelated_ui_pp_line"], {"5": 0.0124, "2.5": 0.0543})
        self.assertEqual(self.f3["tx_stage_uncorrelated_binds"], {"5": "PCI Express's pulse-width total",
                                                                  "2.5": "PCI Express's uncorrelated total"})
        self.assertAlmostEqual(self.f3["tx_stage_uncorrelated_ui_pp_line"]["5"], 0.100 - 7.034 * 0.5 / 200 - 0.070, places=3)
        self.assertEqual(self.f3["tx_stage_uncorrelated_ui_pp_allotted"], 0.010)
        self.assertEqual(budget.ALLOT["tx_stage_uncorrelated_ui_pp"], 0.010)
        self.assertNotIn("tx_stage_ui_pp", self.f3)
        self.assertIn("0.110 UI", self.f3["tx_bounded_note"])
        self.assertIn("smallest eye width at the zero crossing", self.f3["tx_stage_data_dependent_note"])

    def test_each_limit_can_be_the_one_that_binds(self):
        for rate, kind, value, binds, line in (
                ("5", "uncorrelated_total_max_ps", 44.5, "PCI Express's uncorrelated total", 44.5 / 200 - 2 * self.q * 0.01 - 0.07),
                ("5", "uncorrelated_deterministic_max_ps", 16.0, "PCI Express's uncorrelated deterministic", 0.01),
                ("5", "pulse_width_deterministic_max_ps", 32.9, "PCI Express's pulse-width deterministic", 32.9 / 400 - 0.07),
                ("2.5", "uncorrelated_deterministic_max_ps", 40.0, "PCI Express's uncorrelated deterministic", 0.1 - 0.055)):
            with self.subTest(kind=kind, rate=rate):
                with self.set_limit(rate, kind, value):
                    t = budget.build()
                f3 = t["pass_lines"]["F3"]
                self.assertEqual(f3["tx_stage_uncorrelated_binds"][rate], binds)
                self.assertAlmostEqual(f3["tx_stage_uncorrelated_ui_pp_line"][rate], line, places=4)

    def test_a_band_that_takes_the_plans_whole_0_100_is_refused(self):
        with patched(budget.ALLOT, "tx_bounded_ui_pp", 0.07):
            with self.assertRaisesRegex(SystemExit, r"clock edge band at 5 Gb/s \(0.0700 UI\) takes the whole of the plan's"):
                budget.build()
        with patched(budget.ALLOT, "tx_bounded_ui_pp", 0.0701):
            budget.build()

    def test_a_band_that_takes_what_the_limits_leave_is_refused(self):
        edge = 0.03 / self.q * 200.0       # ps at which the pulse-width total leaves exactly the band
        with patched(budget.ALLOT, "tx_stage_uncorrelated_ui_pp", 1e-6):
            with self.assumed("tx_adjacent_edge_random_ps_rms", edge + 1e-4):
                with self.assertRaisesRegex(SystemExit, r"at 5 Gb/s PCI Express's pulse-width total leaves 0.0700 UI .* takes it all"):
                    budget.build()
            with self.assumed("tx_adjacent_edge_random_ps_rms", edge - 1e-4):
                with patched(budget.__dict__, "PULSE_TOLERANCE_UI", 1e-5):
                    t = budget.build()
        self.assertGreaterEqual(t["pass_lines"]["F3"]["tx_stage_uncorrelated_ui_pp_line"]["5"], 0)

    def test_the_rings_line(self):
        f1 = self.t["pass_lines"]["F1"]
        ring = f1["ring_adjacent_edge_report"]["5"]
        self.assertEqual(f1["ring_adjacent_edge_random_ps_rms_line"], {"5": ring["line_ps_rms"]})
        self.assertNotIn("ring_adjacent_edge_random_ps_rms_line", self.f3)
        self.assertNotIn("ring_adjacent_edge_report", self.f3)
        self.assertAlmostEqual(ring["line_ps_rms"], (0.1 - 0.07 - 0.01) / self.q * 200, places=3)
        self.assertEqual((ring["line_ps_rms"], ring["nothing_left_for_the_stage_ps_rms"]), (0.569, 0.853))
        self.assertEqual(ring["assumed_ps_rms"], 0.5)
        for words in ("RMS of the difference between neighbouring edges' displacements", "10 kHz to 2.5 GHz", "1e5 cycles"):
            self.assertIn(words, f1["ring_adjacent_edge_note"])
        self.assertEqual(budget.ASSUMED["tx_adjacent_edge_random_ps_rms"]["standing"], "assumed")

    def test_a_ring_line_of_nothing_is_refused(self):
        with self.assumed("tx_adjacent_edge_random_ps_rms", 0.0):
            with patched(budget.ALLOT, "tx_stage_uncorrelated_ui_pp", 0.1 - 0.05 - 0.02):
                with self.assertRaisesRegex(SystemExit, "no random jitter between neighbouring edges is allowed"):
                    budget.build()
            with patched(budget.ALLOT, "tx_stage_uncorrelated_ui_pp", 0.0299):
                t = budget.build()
        self.assertAlmostEqual(t["pass_lines"]["F1"]["ring_adjacent_edge_random_ps_rms_line"]["5"], 0.0001 / self.q * 200, places=3)

    def test_the_sensitivity_report(self):
        self.assertEqual(self.f3["tx_stage_uncorrelated_sensitivity_ui_pp"], {"5": {"0.3 ps": 0.0194, "1 ps": -0.0052}})
        self.assertIn("nobody has measured", self.f3["tx_stage_uncorrelated_sensitivity_note"])

    # ---- the pad's cases and the eye with the shift counted

    def test_each_simulated_line_is_1_less_the_pad_loss_less_0_100(self):
        caps, l_nh, r_ohm = network()
        for (rate, db, c), study in BQ_TABLE_A2_LOSS.items():
            with self.subTest(rate=rate, db=db, c=c):
                e = self.case(self.t, rate, db, c)
                loss = pad.pad_loss_ui(rate, db, c, l_nh, r_ohm)
                self.assertEqual(e["pad_loss_ui"], round(loss, 4))
                self.assertLessEqual(abs(e["pad_loss_ui"] - study), 2e-4)
                self.assertAlmostEqual(e["eye_width_min_ui_simulated"], 1 - loss - 0.100, places=4)
        self.assertEqual(self.case(self.t, 5.0, 6.0, 1.016)["eye_width_min_ui_simulated"], 0.8553)

    def test_the_eye_with_the_shift_is_reported_for_pcie_levels_only(self):
        w = self.f3["eye_with_shift_counted_report"]
        self.assertEqual(sorted(w["2.5"]["cases"]), ["3.5 dB, 0.484 pF", "3.5 dB, 1.016 pF", "4.5 dB, 0.484 pF", "4.5 dB, 1.016 pF"])
        self.assertEqual(len(w["5"]["cases"]), 8)
        self.assertEqual(w["5"]["fails_in_cases"], {"pulse_width_deterministic_max_ps": 7, "pulse_width_total_max_ps": 8,
                                                    "uncorrelated_deterministic_max_ps": 0, "uncorrelated_total_max_ps": 4})
        self.assertEqual(w["2.5"]["fails_in_cases"], {"uncorrelated_deterministic_max_ps": 0, "uncorrelated_total_max_ps": 0})
        c = w["5"]["cases"]["7.5 dB, 1.016 pF"]
        self.assertEqual((c["uncorrelated_total_max_ps"]["ours_ui"], c["pulse_width_total_max_ps"]["ours_ui"]), (0.2752, 0.8479))
        self.assertTrue(w["5"]["cases"]["3.5 dB, 0.484 pF"]["pulse_width_deterministic_max_ps"]["met"])
        self.assertEqual(w["5"]["cases"]["6.0 dB, 1.016 pF"]["eye_at_ber_with_shift_ui"], 0.7346)
        head = self.f3["eye_with_shift_counted_head"]
        self.assertTrue(head.startswith("IF THE INFERENCE IS WRONG"))
        for words in ("pulse_width_total_max_ps at 5 Gb/s in 8 of 8", "pulse_width_deterministic_max_ps at 5 Gb/s in 7 of 8",
                      "uncorrelated_total_max_ps at 5 Gb/s in 4 of 8"):
            self.assertIn(words, head)

    def test_the_band_static_part_and_the_2g5_pulse_width_reading(self):
        b = self.f3["band_static_part_report"]
        self.assertEqual(b["5"]["pulse_width_total_max_ps"], {"ours_ui": 0.9724, "line_ui": 0.9})
        self.assertEqual(b["5"]["uncorrelated_deterministic_max_ps"]["ours_ui"], 0.01)
        self.assertIn("conservative", b["note"])
        self.assertIn("40 is a multiple of the four phases", b["note"])
        pw = self.f3["pulse_width_reading_2g5_report"]
        self.assertEqual((pw["ours_shortest_pulse_ui"], pw["line_ui"], pw["met"]), (0.9262, 0.875, True))

    def test_the_deemphasis_windows(self):
        self.assertEqual(self.f3["deemphasis_window_db"], {"5": {"3.5": [2.5, 4.5], "6.0": [4.5, 7.5]}, "2.5": {"3.5": [2.5, 4.5]}})
        self.assertNotIn("deemphasis_tolerance_db", self.f3)
        self.assertIn("History", budget.READ["pcie_5g_deemphasis_tolerance_db"]["note"])
        self.assertIn("Table 8-6", self.f3["rests_on"]["deemphasis_window_db"])

    def test_a_missing_level_or_a_window_that_misses_its_level_is_refused(self):
        w = copy.deepcopy(budget.PCIE_DEEMPHASIS_WINDOW_DB)
        del w["5"]["6.0"]
        with patched(budget.__dict__, "PCIE_DEEMPHASIS_WINDOW_DB", w):
            with self.assertRaisesRegex(SystemExit, r"de-emphasis at 5 Gb/s: the windows are given for the levels \['3.5'\]"):
                budget.build()
        for lo_hi, bad in (([3.5, 4.5], True), ([2.5, 3.5], True), ([3.49, 4.5], False), ([2.5, 3.51], False)):
            w = copy.deepcopy(budget.PCIE_DEEMPHASIS_WINDOW_DB)
            w["2.5"]["3.5"] = lo_hi
            with self.subTest(window=lo_hi):
                with patched(budget.__dict__, "PCIE_DEEMPHASIS_WINDOW_DB", w):
                    if bad:
                        with self.assertRaisesRegex(SystemExit, "the 3.5 dB level is not inside its window"):
                            budget.build()
                    else:
                        budget.build()

    # ---- swing and the other figures

    def test_the_swing_is_the_specifications(self):
        self.assertEqual((self.f3["swing_full_mv_pp"], self.f3["swing_low_mv_pp"]), ([800.0, 1000.0], [400.0, 1000.0]))
        self.assertEqual(budget.READ["transmit_swing_v"]["range"], [0.8, 1.0])
        for words in ("1300 mVpp", "Figure 8-13", "Table 8-14", "USB's own swing"):
            self.assertIn(words, self.f3["swing_note"])
        self.assertEqual(self.f3["eye_height_min_mv"], {"3.5 dB": 481.2, "6.0 dB": 360.9})

    def test_a_swing_that_does_not_rise_or_does_not_match_is_refused(self):
        with patched(budget.PCIE_SWING_MV_PP, "low", [400.0, 400.0]):
            with self.assertRaisesRegex(SystemExit, "the low swing's limits must rise"):
                budget.build()
        with patched(budget.PCIE_SWING_MV_PP, "low", [400.0, 400.1]):
            budget.build()
        for rng, bad in (([0.8, 1.2], True), ([0.81, 1.0], True), ([0.8 + 1e-6, 1.0], True), ([0.8, 1.0 - 1e-6], True),
                         ([0.8 + 1e-13, 1.0 - 1e-13], False)):
            with self.subTest(rng=rng):
                with patched(budget.READ, "transmit_swing_v", dict(budget.READ["transmit_swing_v"], range=rng)):
                    if bad:
                        with self.assertRaisesRegex(SystemExit, r"read.transmit_swing_v .* is not PCI Express's full swing"):
                            budget.build()
                    else:
                        budget.build()

    def test_the_other_pcie_figures(self):
        o = self.pt["pcie_other_figures"]
        self.assertEqual(o["ac_common_mode_max_mv_pp"]["value"], {"2.5": 150.0, "5": 100.0})
        self.assertEqual(self.f3["ac_common_mode_max_mv_pp"], {"2.5": 150.0, "5": 100.0})
        self.assertEqual(o["ac_common_mode_max_mv_pp"]["held"], "line")
        for key in ("ui_tolerance_ppm", "pll_bandwidth_mhz_and_peaking_db", "reference_clock_common_clock", "ac_coupling_nf",
                    "lane_to_lane_skew_max_ns"):
            with self.subTest(key):
                self.assertEqual(o[key]["held"], "reported, no line yet")
                self.assertTrue(o[key]["why"].strip())
        self.assertEqual(o["ac_coupling_nf"]["value"], [176.0, 265.0])
        self.assertEqual(o["reference_clock_common_clock"]["value"], {"2.5": "86 ps pp", "5": "3.1 ps RMS"})

    # ---- USB

    def test_usbs_entry_binds_nothing_and_reports_ours(self):
        usb = self.pt["reported"]["USB"]["5"]
        self.assertEqual(usb["normative"]["at_connector"]["swing_v_pp"], [0.8, 1.2])
        self.assertEqual(usb["normative"]["at_far_end"]["total_jitter_max_ui"], 0.66)
        self.assertIn("cannot check these alone", usb["normative"]["why_not_checked"])
        self.assertEqual(usb["informative_at_pad"]["min_pulse_deterministic_ui"], 0.96)
        self.assertEqual(usb["informative_at_pad"]["standing"], "confirmed")
        self.assertEqual(usb["informative_at_pad"]["budget_tx_row"], {"random_ps_rms": 2.42, "deterministic_ps": 41.0, "total_ps": 75.0})
        ours = self.pt["usb_against_ours"]
        self.assertEqual(sorted(k for k in ours if k.startswith("shift")), ["shift_counted", "shift_counted_at_4_0_db", "shift_left_out"])
        self.assertFalse(ours["shift_left_out"]["min_pulse_deterministic_ui"]["meets"])
        self.assertEqual(ours["shift_left_out"]["eye_min_ui"]["ours"], 0.7493)
        self.assertTrue(ours["shift_left_out"]["eye_min_ui"]["meets"])
        self.assertEqual(ours["shift_counted"]["eye_min_ui"]["ours"], 0.7222)
        self.assertEqual(ours["shift_counted_at_4_0_db"]["min_pulse_total_ui"]["ours"], 0.8417)
        m = ours["missed_on_the_allotments_worst_case"]
        self.assertEqual((m["ours_band_alone_ui"], m["short_by_ui"]), (0.93, 0.03))
        self.assertIn("short by 0.030 UI", m["note"])

    def test_the_figures_vsb3s_breaks_changed(self):
        o = self.pt["pcie_other_figures"]
        self.assertEqual(o["lane_to_lane_skew_max_ns"]["value"], {"2.5": 2.5, "5": 2.0})
        p = budget.PROTOCOL_TX_LIMITS["PCI Express"]
        self.assertIn("5.0 MHz", p["5"]["measured_at"])
        self.assertNotIn("1.5 MHz", p["5"]["measured_at"])
        self.assertIn("1.5 MHz", p["2.5"]["measured_at"])
        t = self.table(lambda t: t["PCI Express"]["5"].__setitem__("random_informative_ps_rms", [1.4, 1.4]))
        with patched(budget.__dict__, "PROTOCOL_TX_LIMITS", t):
            with self.assertRaisesRegex(SystemExit, "random_informative_ps_rms must rise"):
                budget.build()
        t = self.table(lambda t: t["PCI Express"]["5"].__setitem__("random_informative_ps_rms", [1.4, 1.4000001]))
        with patched(budget.__dict__, "PROTOCOL_TX_LIMITS", t):
            budget.build()

    def test_the_loop_question_bounds_a_tone_by_the_deterministic_limit(self):
        lq = self.t["loop_bandwidth_question"]
        self.assertEqual(lq["by_rate"]["5"]["tone_at_2_mhz_reaches_us_ui"], 0.2856)
        self.assertEqual(lq["by_rate"]["5"]["tone_bound_as_f_falls_ui"], 0.375)
        self.assertIn("need not probe 2 to 5 MHz", lq["about"])
        self.assertNotIn("0.48", lq["about"])

    # The texts pinned whole (the lead's decision A of the sixth round). Each entry is a path in spec/targets.json and the
    # SHA-256 of the text there (UTF-8). A phrase test holds only a phrase; this table holds the whole of each stated
    # limit, each inference record and each method note, so any change to one of these texts is made in two places on
    # purpose (the text in spec/budget.py and its hash here), and a verifier compares this table with the text.
    PINNED_TEXTS = {
        ('limits_of_this_budget', 'adjacent_edge_unmeasured'): 'e4b48d0ac2c646916ca4e84e9ed70ab4887eeb66091327e60a71e82cf1003a96',
        ('limits_of_this_budget', 'allotments_unmeasured'): '260dd58890eb4ac877a378342b2990d9c518b0f8e67fc39a72b820c120b3d2b6',
        ('limits_of_this_budget', 'behavioural_clock_and_package'): '9a9f2be92d34f5ee6c5589e405dec9fc5ab83ecc44852c964479cc5ce4e36cd7',
        ('limits_of_this_budget', 'bounded_added_linearly'): '93254c55ee564924c6b52ae79d3db86cb88e254bfaef17e587e11113b6353d3b',
        ('limits_of_this_budget', 'channel_isi'): 'cbdd899bfb412a3d59072550a176897ccba8476ec999b0a826887050f586ffaa',
        ('limits_of_this_budget', 'channel_minimum'): '35ada0744b81d75a7f8b70f1d2ff53f9af80b6a75d272f704726ddf747a1e67c',
        ('limits_of_this_budget', 'channel_with_temperature'): '558643feb4766c1f12cb522a958392ace0bb34915fe91be9017abe19349252b2',
        ('limits_of_this_budget', 'clock_path_supply'): 'dc152e4696d4118586de1e6beaeafad307932e845c600f5336ef40224e08beca',
        ('limits_of_this_budget', 'combinations_physical'): 'ea11e765cc2185b83013f29180a268a9aaeb95711d530da71779b14bc6c2e1ca',
        ('limits_of_this_budget', 'common_mode_at_pins'): '23ce32cc0d7a21a66ff3ac036e84f15434654f5d0d68b78b26bb04e3b94b2d02',
        ('limits_of_this_budget', 'common_mode_in_sums'): '4f25e91ecffb202f3fb2f31a8fcdf0660a862377b6eb300eb339378718ea5212',
        ('limits_of_this_budget', 'crosstalk_not_held'): 'abc95313fe65abfb500ea798d2e3c899314e0b5f3371ba49f5d0ef3ddae5dcdf',
        ('limits_of_this_budget', 'de_emphasis_shift'): 'b9eabf89c2e18825183a0cbe246eeaada5269e63bb09ac48a5330caefa9d33ab',
        ('limits_of_this_budget', 'edge_band_conservative'): '4a8efc5e470030ca8cfa7868bb2fec9383cad7b9ff02738f83d5ce0319befef9',
        ('limits_of_this_budget', 'gaussian_tails'): '18f4737386f71390beec1f142249ba38fa64ec5c954d42e57b6b524e205c8524',
        ('limits_of_this_budget', 'generator_de_emphasis'): 'affef566ab24bbcb1cdfa4cbe422da6df1e63b0b3240af0dd76e5f8d6afa7060',
        ('limits_of_this_budget', 'incoming_meaning'): 'b4cb473d717763441b34adbff33b3eea58c157eb92f116a357a9dd4b4c075779',
        ('limits_of_this_budget', 'loop_unknown'): '59ee166ae7654bd8f727cb4170287ce5140b9717734670cd250aa9f1dc82704e',
        ('limits_of_this_budget', 'pad_model'): 'f8e40bd6c517735f2d19572e1f13047084d1fb160cb0be062c1bef6bca934bf8',
        ('limits_of_this_budget', 'pins_or_pad'): '7cf51eaa9410d67fa89e85e02f5474e67e6392232e8cc545bb5c27e35d11ba99',
        ('limits_of_this_budget', 'random_independent'): '54344273bf1e74c681925d3df23b1d336a5b8e482f15c8dd1e61fa01c054b564',
        ('limits_of_this_budget', 'return_loss'): 'a678989fbd0fb4818bebdb5965cc09410bbe7777f3cb261a20bf0ae4166a659f',
        ('limits_of_this_budget', 'ring_measurement'): '62774ee72dc11aca46a3175fc52b2ae5ac81ef61c7de569cfc6e961f452a44c5',
        ('limits_of_this_budget', 'separate_clock'): 'd0c344bd187acadb161050f038112ec7635e33d985095a709e68cfd761709759',
        ('limits_of_this_budget', 'ssc_residual'): '153fb5787add74e39bc7e39c736481bedd204e8548dada4222bcd11b9c965d7c',
        ('limits_of_this_budget', 'stressed_eye_2g5'): 'f2a55aabfacff2b8b8b74a67823b093deab60a729915462224887a6b3957bfd6',
        ('limits_of_this_budget', 'stressed_eye_5g'): '13283bcdd78f6c046a5e4fda66adba8f4ed12c354ec05f2166c756efbce21534',
        ('limits_of_this_budget', 'subset_showing'): '881341502d91056446e538e1fe5034ffb9ba839c5d757deb7d853a8011bafc27',
        ('limits_of_this_budget', 'supply_tone_stimulus'): 'c506d40fe509e4e1af7d48a29026f06f09b627777d6331f67bdb476a92abf30c',
        ('limits_of_this_budget', 'test_duration'): 'f6d6fdf000606f401c70f24d66b4b66ab42f12fe117cf15fb5b4a46b71d7449e',
        ('limits_of_this_budget', 'unread_protocols'): '7bd4bb3be884b71c55e9e48ddc9bb5e4eae73700246c99f2d2e7cc461d5af01d',
        ('limits_of_this_budget', 'usb_far_end'): '295002eac408167dc9a974d5d88f15155099668b9c0c7609eab6ef5b17d51437',
        ('limits_of_this_budget', 'width_at_1e12'): '7e1c71a77164978d5897a6a22fc238754494d5e9744e9419ca67e18125625d35',
        ('receive_side_report', 'inference_records', '2.5'): '9be377c89fe2e35afc5f877973ccf3d310970560a374cf70b14f3268278a166e',
        ('receive_side_report', 'inference_records', '5'): 'd91556a568e4770349846371422d1c1f317e376fd86926e9c7ee861564239016',
        ('protocol_tx_limits', 'data_dependent_inference', 'words'): '5399f5b40be67c95f21b4e13977ac39ad8860cde1b4162dde5f9fbe42ef920ad',
        ('pass_lines', 'F3', 'tx_stage_data_dependent_note'): 'ce58e3ecdfdb13534b1a6f9b1b4c78d5b7e9dc7279d515a33c29c75b37f198a7',
        ('pass_lines', 'F3', 'tx_stage_uncorrelated_note'): '058c882e7060a7c870b599b6250f6da5a62c3f7111c03cccd6f90cec83b26d4c',
        ('pass_lines', 'F3', 'rests_on', 'tx_stage_data_dependent_ui_pp'): 'b3b9f377300e05f0dcc811674886188ac38513fe16ffbf1322dd65fd902ad09b',
        ('pass_lines', 'F3', 'rests_on', 'tx_stage_uncorrelated_ui_pp_line'): '248f8bbccb31b9fd7b8d72e8b20f4b504cdc0994cbeff898060c1c37f820e308',
        ('pass_lines', 'F3', 'rests_on', 'tx_stage_uncorrelated_ui_pp_allotted'): '9f52addce96df2111761e4f4a2ef5ed272dfea4552409425e231a512c1b80fa0',
        ('pass_lines', 'F3', 'eye_width_note'): '29f4481f5da27fcbc1b1f56df06f8eaa0f332bab1b700b67ded486e65ec2115c',
        ('pass_lines', 'F3', 'rests_on', 'eye_width_min_ui_simulated'): 'cd17214ff60c11994054d3cc1947576aa7b460b0a9dcfee306fcaecd077d0d5b',
        ('pass_lines', 'F1', 'ring_adjacent_edge_note'): 'b53de86a7deb77dfe9c71ff253778a08168428ce79a833712284a3c93aa9a385',
        ('pass_lines', 'F2', 'rests_on', 'common_mode_tone_line'): '20e03e5b6a6272625f4e642b8f5909e135feb73dcb32af1a5c95954e4cd798c2',
    }

    def test_the_pinned_texts_are_whole(self):
        t = targets()
        for path, want in self.PINNED_TEXTS.items():
            with self.subTest(path=path):
                v = t
                for k in path:
                    v = v[k]
                self.assertEqual(hashlib.sha256(v.encode("utf-8")).hexdigest(), want)
        limits = {k for k in t["limits_of_this_budget"] if k not in ("about", "standing")}
        self.assertEqual({p[1] for p in self.PINNED_TEXTS if p[0] == "limits_of_this_budget"}, limits)

    LIMIT_PHRASES = {
        "allotments_unmeasured": "nothing behind any of them is measured",
        "de_emphasis_shift": "three of the four limits at 5 Gb/s",
        "stressed_eye_5g": "rests on an inference",
        "ssc_residual": "75 ps residual at 33 kHz",
        "behavioural_clock_and_package": "behavioural package",
        "gaussian_tails": "taken as Gaussian",
        "edge_band_conservative": "conservative",
        "adjacent_edge_unmeasured": "nobody has measured it",
        "crosstalk_not_held": "no line holds crosstalk",
        "pins_or_pad": "pins or the die pad",
        "pad_model": "assumed bond and termination",
        "channel_isi": "must fit in left_ui",
        "loop_unknown": "tracking is one allotment",
        "usb_far_end": "cannot be checked by this budget alone",
        "separate_clock": "Common clock only",
        "unread_protocols": "SATA's 0.52 stands in",
        "test_duration": "No duration",
        "return_loss": "Return loss has no figure",
        "generator_de_emphasis": "generator's de-emphasis",
        "channel_minimum": "'<' as a minimum is an inference",
        "stressed_eye_2g5": "rests on an inference too",
        "supply_tone_stimulus": "1 - cos(pi/8), 7.6 percent",
        "common_mode_at_pins": "held by no line",
        "common_mode_in_sums": "only through the sampler's own lines",
        "width_at_1e12": "not the width's definition",
        "random_independent": "assumes they are independent",
        "channel_with_temperature": "temperature and humidity",
        "ring_measurement": "argues against both and proposes another",
        "subset_showing": "no line of the budget judges that showing",
        "incoming_meaning": "the stimulus of the protocol that sets the rate's",
        "clock_path_supply": "through the clock path that feeds it",
        "bounded_added_linearly": "added linearly",
        "combinations_physical": "upper bound on what a gate",
    }

    def test_the_limits_of_this_budget_are_stated(self):
        """Every limit of LIMITS (but 'about' and 'standing') is held by a phrase of its sentence in targets.json, and
        the test fails when LIMITS gains a key it has no phrase for or loses one it has."""
        t = targets()
        held = t["limits_of_this_budget"]
        self.assertEqual(set(held) - {"about", "standing"}, set(self.LIMIT_PHRASES))
        for key, phrase in self.LIMIT_PHRASES.items():
            with self.subTest(limit=key):
                self.assertIn(phrase, held[key])
        want = {
            ("protocol_tx_limits", "data_dependent_inference"): "infer that it is",
            ("pass_lines", "F3", "eye_with_shift_counted_head"): "IF THE INFERENCE IS WRONG",
            ("pass_lines", "F3", "tx_stage_uncorrelated_note"): "holds nothing about crosstalk",
            ("pass_lines", "F3", "eye_width_note"): "A simulation shows only the bounded part",
            ("receive_side_report", "pcie_5g_readings", "i_the_line", "rests_on"): "An inference",
            ("loop_bandwidth_question", "about"): "Not known",
            ("assumed", "incoming_where_unread_ui", "why"): "No receiver jitter figure was read for DisplayPort",
        }
        for path, phrase in want.items():
            with self.subTest(path=path):
                v = t
                for k in path:
                    v = v[k]
                self.assertIn(phrase, json.dumps(v))

    def test_a_rate_spelt_otherwise_is_refused_by_name_in_both_tables(self):
        t = self.table(lambda t: t["PCI Express"].__setitem__("5.0", t["PCI Express"].pop("5")))
        with patched(budget.__dict__, "PROTOCOL_TX_LIMITS", t):
            with self.assertRaisesRegex(SystemExit, r"PCI Express at 5.0 Gb/s: the rate is spelt '5.0'; the tables key a rate as '5'"):
                budget.build()
        rep = copy.deepcopy(budget.PROTOCOL_TX_REPORTED)
        rep["USB"]["5.0"] = rep["USB"].pop("5")
        with patched(budget.__dict__, "PROTOCOL_TX_REPORTED", rep):
            with self.assertRaisesRegex(SystemExit, r"reported, nothing bound\): USB at 5.0 Gb/s: the rate is spelt '5.0'"):
                budget.build()

    def test_a_protocol_table_that_is_not_well_formed_is_refused(self):
        def entry(rate="5", **change):
            def f(t):
                for k, v in change.items():
                    if v is None:
                        del t["PCI Express"][rate][k]
                    else:
                        t["PCI Express"][rate][k] = v
            return f
        for name, change, words in (
                ("not keyed by rate", lambda t: t.__setitem__("PCI Express", ["x"]), "must be a table keyed by rate"),
                ("a rate that is not a number", lambda t: t["PCI Express"].__setitem__("five", t["PCI Express"]["5"]), "the rate is not a number"),
                ("a rate the stage is not held at", lambda t: t.__setitem__("SATA", {"6": t["PCI Express"]["5"]}), "not a rate the output stage is held at"),
                ("a protocol the rate does not serve", lambda t: t.__setitem__("SATA", {"5": t["PCI Express"]["5"]}), "does not serve SATA"),
                ("an extra key", entry(note="x"), "nothing else"),
                ("no leaves_out", entry(leaves_out=None), "nothing else"),
                ("a blank measured_at", entry(measured_at=" "), "'measured_at' must be given in words"),
                ("a blank history", entry(history=""), "'history' must be given in words"),
                ("no limits", entry(limits={}), "holds at least one limit"),
                ("an unknown kind", entry(limits={"eye_width_min_ui": 0.75}), "not a kind of limit the script knows"),
                ("a limit of 0", entry(limits={"uncorrelated_total_max_ps": 0.0}), "must be a positive number"),
                ("a limit as a bool", entry(limits={"uncorrelated_total_max_ps": True}), "must be a positive number"),
                ("a limit of one UI", entry(limits={"uncorrelated_total_max_ps": 200.0}), "of 200 ps is not under one UI"),
                ("a random range of one figure", entry(random_informative_ps_rms=[1.4]), r"is a range \[low, high\]"),
                ("a random range that falls", entry(random_informative_ps_rms=[3.6, 1.4]), "must rise"),
                ("a standing outside the list", entry(standing="fairly sure"), "not a word of spec/standings.json")):
            with self.subTest(name):
                with patched(budget.__dict__, "PROTOCOL_TX_LIMITS", self.table(change)):
                    with self.assertRaisesRegex(SystemExit, words):
                        budget.build()
        with patched(budget.__dict__, "PROTOCOL_TX_LIMITS",
                     self.table(entry(limits={"uncorrelated_total_max_ps": 199.9, "uncorrelated_deterministic_max_ps": 16.0}))):
            budget.build()

    def test_the_reported_record_is_refused_when_it_is_not_well_formed(self):
        for name, table, words in (
                ("also binding", {"PCI Express": {"5": {}}}, "it is also entered as binding"),
                ("a protocol the rate does not serve", {"SATA": {"5": {}}}, "does not serve SATA"),
                ("not keyed by rate", {"USB": "x"}, "the rate is not a number")):
            with self.subTest(name):
                with patched(budget.__dict__, "PROTOCOL_TX_REPORTED", table):
                    with self.assertRaisesRegex(SystemExit, words):
                        budget.build()

    # ---- the receive side, the loop question, and the rest

    def test_the_receive_side_per_protocol(self):
        rs = self.t["receive_side_report"]
        r5, r25 = self.t["rates"]["5g0"], self.t["rates"]["2g5"]
        self.assertEqual((r5["left_set_by"], r5["left_ui"], r5["used_ui"]), ("PCI Express", 0.0461, 0.9539))
        self.assertEqual((r25["left_set_by"], r25["left_ui"]), ("PCI Express", 0.0615))
        self.assertEqual(r5["by_protocol"]["USB"]["left_ui"], 0.3435)
        self.assertEqual(r5["by_protocol"]["PCI Express"]["incoming"]["standing"], "assumed")
        self.assertIn("An inference", r5["by_protocol"]["PCI Express"]["incoming"]["source"])
        self.assertEqual(r25["by_protocol"]["PCI Express"]["incoming"]["standing"], "assumed")
        self.assertIn(budget.RX_ST_INFERENCE_2G5, r25["incoming"]["source"])
        for words in ("a total at 1e-12", "same behavioural clock recovery", "no further tone", "33 kHz tone"):
            self.assertIn(words, budget.RX_ST_INFERENCE_2G5)
        for rid in ("2g5", "5g0"):
            self.assertEqual(self.t["rates"][rid]["left_note"], budget.RX_MARK)
            self.assertEqual(rs["per_rate_and_protocol"]["%g" % self.t["rates"][rid]["line_rate_gbps"]]["left_note"], budget.RX_MARK)
        self.assertEqual(self.t["rates"]["5g0"]["incoming"]["standing"], "assumed")
        self.assertAlmostEqual(self.t["rates"]["5g0"]["incoming"]["bounded_ui"] + self.t["rates"]["5g0"]["receiver"]["bounded_total_ui"]
                               + self.t["rates"]["5g0"]["random_total_ui_at_ber"], self.t["rates"]["5g0"]["used_ui"], places=3)
        self.assertIn("RP2 finds no amplitude for it in the text", rs["ssc_residual_5g"]["note"])
        self.assertIn("VRP infers the 75 ps residual is that tone's amplitude", rs["ssc_residual_5g"]["note"])
        self.assertIn("RX_ST_INFERENCE_2G5", rs["about"])
        self.assertIn("taken whole as bounded. At 2.5 GT/s", r25["incoming"]["source"])
        self.assertIn("first order, %.1f MHz" % budget.CDR_CORNER_MHZ["2.5"], budget.RX_ST_INFERENCE_2G5)
        self.assertEqual(r25["by_protocol"]["PCI Express"]["incoming"]["bounded_ui"], 0.6)
        self.assertAlmostEqual(r5["by_protocol"]["PCI Express"]["incoming"]["bounded_ui"], 0.68 - 2 * self.q * 0.017, places=4)
        rd = rs["pcie_5g_readings"]
        self.assertEqual((rd["ii_whole_closure_bounded"]["left_ui"], rd["iii_random_beside_the_eye"]["left_ui"]), (-0.0563, -0.1931))
        self.assertEqual(rd["iii_random_beside_the_eye"]["ideal_receiver_eye_ui"], 0.0808)
        self.assertEqual(rd["i_the_line"]["standing"], "assumed")
        ssc = rs["ssc_residual_5g"]
        self.assertEqual((ssc["first_order_loop_at_2_mhz_leaves_ui_pp"], ssc["tracking_for_reading_ii_to_close_ui_pp"]), (0.00619, 0.0237))
        for rid, e in self.t["rates"].items():
            self.assertNotIn("stands for both", json.dumps(e))
            self.assertEqual(e["left_ui"], min(v["left_ui"] for v in e["by_protocol"].values()), rid)
        self.assertIn("66.51 ps", rs["pcie"]["separate_clock"])
        self.assertEqual(rs["pcie"]["channel_minimum_reading"]["standing"], "assumed")
        self.assertEqual(budget.ALLOT["tracking_ui_peak"], 0.040)

    def test_a_receive_side_that_does_not_close_names_the_protocol(self):
        se = copy.deepcopy(budget.PCIE_RX)
        se["stressed_eye"]["5"]["width_ui"] = 0.32 - 0.0462
        with patched(budget.__dict__, "PCIE_RX", se):
            with self.assertRaisesRegex(SystemExit, r"budget does not close at 5.0 Gb/s: 1.000 UI used \(PCI Express's stimulus\)"):
                budget.build()
        se["stressed_eye"]["5"]["width_ui"] = 0.32 - 0.0460
        with patched(budget.__dict__, "PCIE_RX", se):
            self.assertEqual(budget.build()["rates"]["5g0"]["left_set_by"], "PCI Express")

    def test_the_common_mode_tone_is_a_line_for_the_sampler(self):
        f2 = self.t["pass_lines"]["F2"]
        self.assertEqual(f2["common_mode_tone_line"], {"tone_mv_pp": 150.0, "tone_mhz": 120.0,
                                                       "differential_eye_mv_pp": {"2.5": 175.0, "5": 100.0}})
        self.assertIn("150 mVpp sinusoid at 120 MHz", f2["rests_on"]["common_mode_tone_line"])

    def test_the_loop_question(self):
        lq = self.t["loop_bandwidth_question"]["by_rate"]
        self.assertEqual((lq["5"]["spec_corner_mhz"], lq["2.5"]["spec_corner_mhz"]), (5.0, 1.5))
        self.assertEqual((lq["5"]["largest_ratio"], lq["2.5"]["largest_ratio"]), (2.5, 1.0))
        self.assertAlmostEqual(lq["5"]["tones"]["2 MHz"]["ratio"], (2 / math.hypot(2, 2)) / (2 / math.hypot(2, 5)), places=3)
        self.assertEqual(self.t["loop_bandwidth_question"]["standing"], "computed")

    def test_one_figure_one_standing(self):
        lf = budget.READ["pcie_5g_low_frequency_jitter_ps_rms"]
        self.assertEqual(lf["standing"], "confirmed")
        self.assertIn("History", lf["note"])
        self.assertNotIn("read once", self.f3["transmit_clock_note"])
        d = budget.READ["deemphasis_db"]
        self.assertEqual((d["pcie"]["5"], d["pcie"]["2.5"]), ([3.5, 6.0], [3.5]))
        self.assertNotIn("standing_note", d)

    def test_the_own_link_report_sums_unrounded_figures(self):
        rx_random = math.hypot(0.008, 0.006)
        caps, l_nh, r_ohm = network()
        for g, rid in (("5", "5g0"), ("2.5", "2g5")):
            with self.subTest(rate=g):
                e = self.t["own_link_report"][g]
                loss = pad.pad_loss_ui(float(g), 6.0, caps[-1], l_nh, r_ohm)
                used = loss + 0.110 + budget.RX_BOUNDED_UNROUNDED[rid] + 2 * self.q * math.hypot(rx_random, 0.010)
                self.assertEqual(e["used_ui"], round(used, 4))
                self.assertNotIn("with_stage_uncorrelated", e)
        self.assertEqual(self.t["own_link_report"]["5"]["used_ui"], 0.5893)
        self.assertEqual(budget.RX_BOUNDED_UNROUNDED["5g0"], 0.235625)

    def test_the_registered_gates_pass_lines_are_the_ones_they_were_registered_with(self):
        with io.open(os.path.join(ROOT, "gates", "parcels.json"), encoding="utf-8") as f:
            reg = json.load(f)["registered"]
        self.assertEqual(sorted(p["id"] for p in reg), ["A", "D", "F1", "F2", "F3", "F4", "M", "R", "X"])
        # Gate R has no pass lines in spec/targets.json: the lines it judges by are in spec/reference.json, of which
        # the registry holds no hash. The registry holds for it the hash of no lines, as gates/run takes it.
        self.assertNotIn("R", self.t["pass_lines"])
        for p in reg:
            with self.subTest(parcel=p["id"]):
                lines = None if p["id"] == "R" else self.t["pass_lines"][p["id"]]
                got = hashlib.sha256(json.dumps(lines, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()
                self.assertEqual(got, p["pass_lines_sha256"])

    def test_pass_lines_and_what_they_rest_on_must_match(self):
        real = budget.transmit

        def extra(*a):
            out = list(real(*a))
            out[0]["an_unexplained_line"] = 1.0
            return tuple(out)
        with patched(budget.__dict__, "transmit", extra):
            with self.assertRaisesRegex(SystemExit, "pass lines of F3 and what they rest on do not match"):
                budget.build()

    def test_a_simulated_line_at_or_under_0_is_refused(self):
        with patched(pad, "pad_loss_ui", lambda *a, **k: 0.9):
            with self.assertRaisesRegex(SystemExit, r"simulated transmit line at 2.5 Gb/s, 3.5 dB, 0.484 pF is not above 0"):
                budget.build()
        with patched(pad, "pad_loss_ui", lambda *a, **k: 0.8999):
            t = budget.build()
        self.assertAlmostEqual(t["pass_lines"]["F3"]["eye_width_min_ui_simulated"]["5"]["6.0 dB"]["1.016 pF"], 0.0001, places=6)

    def test_the_rests_on_words_of_the_third_round(self):
        rests = self.f3["rests_on"]
        for key in ("tx_stage_data_dependent_ui_pp", "tx_stage_uncorrelated_ui_pp_line", "eye_width_min_ui_simulated",
                    "swing_full_mv_pp", "deemphasis_window_db"):
            with self.subTest(key):
                self.assertIn("third round (brief-SB3.md; the owner's to overrule)", rests[key])
        self.assertIn("the lead's, by the lead's decision B7", rests["tx_stage_uncorrelated_ui_pp_allotted"])
        self.assertNotIn("placeholder", json.dumps(self.t))
        self.assertIn("Q(1e-12)", rests["tx_stage_uncorrelated_ui_pp_line"])
        self.assertTrue(rests["tx_adjacent_edge_random_ps_rms"].startswith("assumed: "))
        self.assertIn("all 256 combinations", self.f3["tx_stage_data_dependent_note"])
        self.assertIn("each of the four clocks' duty", self.f3["tx_stage_data_dependent_note"])
        self.assertEqual(self.f3["clock_error_combinations"], {"all": 256, "with_one_phase_as_reference": 128})
        self.assertIn("does not pass", self.f3["tx_stage_data_dependent_note"])
        note = self.f3["tx_stage_uncorrelated_note"]
        for words in ("2 Q times", "assumed.tx_stage_supply_tone", "holds nothing about crosstalk", "pass wrongly",
                      "at least 8 phases", "No mean is taken out", "no blind spot", "10 kHz to 20 GHz", "1e4 crossings",
                      "conservative against the specification's method", "fewer than 8 phases"):
            self.assertIn(words, note)
        self.assertEqual(budget.ASSUMED["tx_stage_supply_tone"]["standing"], "assumed")
        self.assertEqual(budget.ASSUMED["tx_stage_supply_tone"]["value"]["supply_share_pp"], 0.02)

    def test_every_key_that_leans_on_the_inference_carries_its_mark(self):
        """Holds the mechanism, not hand-written words: build() appends INFERENCE_MARK to every key on INFERENCE_KEYS,
        and this test holds that the keys carrying the mark in F1 and F3 are exactly that list (a key on the list
        without the mark fails, and so does a key with the mark that is not on the list)."""
        carrying = {(pa, k) for pa in ("F1", "F3") for k, v in self.t["pass_lines"][pa]["rests_on"].items()
                    if budget.INFERENCE_MARK in v}
        self.assertEqual(carrying, {(pa, k) for pa, keys in budget.INFERENCE_KEYS.items() for k in keys})
        for parcel, keys in budget.INFERENCE_KEYS.items():
            for key in keys:
                with self.subTest(parcel=parcel, key=key):
                    self.assertIn(budget.INFERENCE_MARK, self.t["pass_lines"][parcel]["rests_on"][key])
        for kind, c in self.checks["PCI Express"]["5"].items():
            if not c.get("report"):
                self.assertIn("each infer", c["rests_on_inference"])

    def test_a_key_that_reads_the_not_data_dependent_sum_is_on_the_list(self):
        """How it knows: a key reads the not-data-dependent sum (or what the limits leave for it) when its value moves
        as the stage's allotment or a PCI Express limit moves while the plan's 0.100 and the pad do not."""
        def values(t):
            return {(pa, k): json.dumps(v, sort_keys=True) for pa in ("F1", "F3") for k, v in t["pass_lines"][pa].items()
                    if k != "rests_on" and not k.endswith("_note") and k != "about"}
        base = values(self.t)
        moved = set()
        with patched(budget.ALLOT, "tx_stage_uncorrelated_ui_pp", 0.011):
            moved |= {k for k, v in values(budget.build()).items() if base.get(k) != v}
        with self.set_limit("5", "pulse_width_total_max_ps", 39.5):
            moved |= {k for k, v in values(budget.build()).items() if base.get(k) != v}
        with self.set_limit("2.5", "uncorrelated_total_max_ps", 99.0):
            moved |= {k for k, v in values(budget.build()).items() if base.get(k) != v}
        moved -= {("F3", "tx_stage_uncorrelated_ui_pp_allotted")}       # the allotment itself
        listed = {(pa, k) for pa, keys in budget.INFERENCE_KEYS.items() for k in keys}
        self.assertTrue(moved)
        self.assertEqual(moved - listed, set())

class SamplerBudget(unittest.TestCase):
    def setUp(self):
        self.t = budget.build()
        self.f2 = self.t["pass_lines"]["F2"]

    def test_the_metastability_line(self):
        q12, q13 = budget.q_of(1e-12), budget.q_of(1e-13)
        self.assertAlmostEqual(q13 - q12, 0.3143, places=4)
        self.assertEqual(self.f2["metastability_error_ratio"], 1e-13)
        self.assertEqual(self.t["allotments"]["sampler_input_noise_mv_rms_max"], 20.0)
        self.assertEqual(self.f2["metastability_final_input_max_mv"], 18.71)
        self.assertAlmostEqual(self.f2["metastability_final_input_max_mv"], 25.0 - 0.3143 * 20.0, places=2)

    def test_the_line_follows_the_noise_scale(self):
        with patched(budget.ALLOT, "sampler_input_noise_mv_rms_max", 10.0):
            t = budget.build()
        self.assertEqual(t["pass_lines"]["F2"]["metastability_final_input_max_mv"], round(25.0 - 3.143, 2))

    def test_a_noise_scale_that_leaves_no_input_is_refused(self):
        with patched(budget.ALLOT, "sampler_input_noise_mv_rms_max", 100.0):
            with self.assertRaisesRegex(SystemExit, "leaves the sampler no input to resolve"):
                budget.build()

    def test_the_contract_and_the_edge_sampler_are_written(self):
        self.assertEqual(self.f2["smallest_input_mv_pp"], 50.0)
        self.assertIn("at the sampling instant", self.f2["smallest_input_note"])
        self.assertIn("1e-12", self.f2["smallest_input_note"])
        self.assertIn("stale vote", self.f2["edge_sampler_note"])
        self.assertNotIn("edge_metastability", json.dumps(self.f2))


class CheckCommand(unittest.TestCase):
    def run_check(self, content):
        d = tempfile.mkdtemp(prefix="sb-check-")
        path = os.path.join(d, "targets.json")
        if content is not None:
            with io.open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(content)
        out = io.StringIO()
        with patched(budget.__dict__, "TARGETS", path), contextlib.redirect_stdout(out):
            code = budget.main(["--check"])
        return code, out.getvalue()

    def test_check_passes_on_what_it_writes_and_fails_otherwise(self):
        text = budget.text()
        self.assertEqual(self.run_check(text), (0, "spec/targets.json matches spec/budget.py\n"))
        code, said = self.run_check(text.replace('"bit_error_ratio": 1e-12', '"bit_error_ratio": 1e-11'))
        self.assertEqual(code, 1)
        self.assertIn("is not what spec/budget.py writes", said)
        code, said = self.run_check(None)
        self.assertEqual(code, 1)
        self.assertIn("is missing", said)


if __name__ == "__main__":
    unittest.main()
