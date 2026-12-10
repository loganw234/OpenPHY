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
    """The lead's decisions of 2026-12-10, second round (brief-SB2.md and its correction the same morning)."""

    def setUp(self):
        self.t = budget.build()
        self.f3 = self.t["pass_lines"]["F3"]
        self.q = budget.q_of(budget.BER)
        self.checks = self.t["protocol_tx_limits"]["checks"]

    def case(self, t, rate, db, c):
        return t["pass_lines"]["F3"]["pad_loss_and_band_by_case"]["%g" % rate]["%.1f dB" % db]["%.3f pF" % c]

    def table(self, change):
        """A copy of the protocol table with a change made to it, for patched()."""
        t = copy.deepcopy(budget.PROTOCOL_TX_LIMITS)
        change(t)
        return t

    def set_limit(self, rate, kind, value):
        return self.table(lambda t: t["PCI Express"][rate]["limits"].__setitem__(kind, value))

    def assumed(self, key, value):
        changed = copy.deepcopy(budget.ASSUMED[key])
        changed["value"] = value
        return patched(budget.ASSUMED, key, changed)

    # ---- the new figures

    def test_the_two_assumed_figures(self):
        a, s = budget.ASSUMED["tx_adjacent_edge_random_ps_rms"], budget.ASSUMED["pulse_capture_sigmas"]
        self.assertEqual((a["value"], a["standing"]), (0.5, "assumed"))
        self.assertIn("Parcel F1 is to measure it", a["why"])
        self.assertIn("-95 dBc/Hz at 1 MHz", a["why"])
        self.assertEqual((s["value"], s["standing"]), (5.0, "assumed"))
        self.assertIn("near 4.6 sigma; 5 is used (the lead's choice)", s["why"])
        self.assertEqual((self.f3["tx_adjacent_edge_random_ps_rms"], self.f3["pulse_capture_sigmas"]), (0.5, 5.0))
        self.assertAlmostEqual(budget.pulse_random_ui(5.0) / 5.0, 0.0025, places=12)
        self.assertAlmostEqual(budget.pulse_random_ui(2.5) / 5.0, 0.00125, places=12)
        for key in ("tx_adjacent_edge_random_ps_rms", "pulse_capture_sigmas"):
            with self.subTest(key):
                self.assertTrue(self.f3["rests_on"][key].startswith("assumed: "))

    def test_tx_bounded_is_worked_out_per_rate_and_the_binding_limit_is_named(self):
        self.assertEqual(budget.ALLOT["tx_bounded_ui_pp"], 0.100)
        self.assertNotIn("tx_stage_ui_pp", budget.ALLOT)
        self.assertEqual(self.f3["tx_bounded_ui_pp"], {"5": 0.0875, "2.5": 0.1})
        self.assertEqual(self.f3["tx_bounded_binds"], {"5": "PCI Express's smallest pulse", "2.5": "the plan's 0.100"})
        self.assertEqual(self.f3["tx_bounded_leaves_ui"]["5"], {
            "the plan's 0.100": 0.1, "PCI Express's eye width": 0.1093, "PCI Express's deterministic jitter": 0.15,
            "PCI Express's smallest pulse": 0.0875})
        self.assertEqual(self.f3["tx_bounded_leaves_ui"]["2.5"], {"the plan's 0.100": 0.1, "PCI Express's eye width": 0.1093})
        self.assertIn("Worked out, not typed", self.f3["tx_bounded_note"])

    def test_each_of_the_three_limits_can_be_the_binding_one(self):
        for name, table, binds, value in (
                ("the eye", self.set_limit("5", "eye_width_min_ui", 0.78), "PCI Express's eye width", 1 - 0.78 - 2 * self.q * 0.01),
                ("the deterministic jitter", self.set_limit("5", "deterministic_jitter_max_ui", 0.08),
                 "PCI Express's deterministic jitter", 0.08),
                ("the smallest pulse", budget.PROTOCOL_TX_LIMITS, "PCI Express's smallest pulse", 0.0875),
                ("the plan", self.set_limit("5", "smallest_pulse_min_ui", 0.85), "the plan's 0.100", 0.1)):
            with self.subTest(name):
                with patched(budget.__dict__, "PROTOCOL_TX_LIMITS", table):
                    t = budget.build()
                f3 = t["pass_lines"]["F3"]
                self.assertEqual(f3["tx_bounded_binds"]["5"], binds)
                self.assertAlmostEqual(f3["tx_bounded_ui_pp"]["5"], value, places=4)
                self.assertAlmostEqual(f3["tx_stage_ui_pp"]["5"], value - 0.07, places=4)
                self.assertAlmostEqual(self.case(t, 5.0, 6.0, 1.016)["eye_width_min_ui_simulated"], 1 - 0.0447 - value, places=3)

    def test_the_stage_is_what_tx_bounded_leaves_after_the_band(self):
        self.assertEqual(self.f3["tx_stage_ui_pp"], {"5": 0.0175, "2.5": 0.045})
        for g, ps in (("5", 3.5), ("2.5", 18.0)):
            with self.subTest(rate=g):
                self.assertAlmostEqual(self.f3["tx_stage_ui_pp"][g] + self.f3["edge_band_ui_pp"][g],
                                       self.f3["tx_bounded_ui_pp"][g], places=9)
                self.assertAlmostEqual(self.f3["tx_stage_ui_pp"][g] * 1000.0 / float(g), ps, places=6)
        self.assertIn("Not an allotment of its own", self.f3["tx_stage_note"])
        for gone in ("absent_lines", "withdrawn", "protocol_tx_eye_min_ui"):
            with self.subTest(gone=gone):
                self.assertNotIn(gone, self.f3)
                self.assertNotIn(gone, self.t)

    def test_a_stage_at_or_under_0_is_refused_by_name(self):
        with self.assumed("tx_adjacent_edge_random_ps_rms", 2.0):
            with self.assertRaisesRegex(SystemExit, r"clock edge band at 5 Gb/s \(0.0700 UI\) takes the whole of tx_bounded_ui_pp "
                                                    r"\(0.0500 UI, set by PCI Express's smallest pulse\)"):
                budget.build()
        with patched(budget.ALLOT, "tx_bounded_ui_pp", 0.07):
            with self.assertRaisesRegex(SystemExit, r"clock edge band at 5 Gb/s \(0.0700 UI\) takes the whole .*set by the plan's 0.070"):
                budget.build()
        with patched(budget.ALLOT, "tx_bounded_ui_pp", 0.0701):
            budget.build()

    def test_the_sensitivity_report(self):
        self.assertEqual(self.f3["tx_stage_sensitivity_ui_pp"], {"5": {"0.3 ps": 0.0225, "1 ps": 0.005}})
        self.assertIn("hangs on a figure nobody has measured", self.f3["tx_stage_sensitivity_note"])
        self.assertEqual(budget.SENSITIVITY_ADJACENT_PS, (0.3, 1.0))

    def test_the_edge_band_is_the_rates_spacing_and_the_duty_range(self):
        self.assertEqual(self.f3["edge_band_ui_pp"], {"5": 0.07, "2.5": 0.055})
        self.assertEqual(self.f3["applied_phase_spacing_ui_pp"], {"5": 0.05, "2.5": 0.035})
        self.assertEqual(self.f3["applied_duty_cycle_ui_pp"], 0.02)
        for rid, g in (("5g0", "5"), ("2g5", "2.5")):
            with self.subTest(rate=g):
                spacing = self.t["rates"][rid]["receiver"]["phase_spacing_ui_pp"]
                self.assertAlmostEqual(self.f3["edge_band_ui_pp"][g], spacing + 0.020, places=6)
        self.assertIn("twice", self.f3["edge_band_note"])
        self.assertIn("No gate yet holds the duty range", self.f3["edge_band_note"])

    def test_each_case_line_is_1_less_the_pad_loss_less_the_rates_tx_bounded(self):
        caps, l_nh, r_ohm = network()
        band = {5.0: 0.07, 2.5: 0.055}
        bounded = {5.0: 0.0875, 2.5: 0.100}
        ber_part = 2 * self.q * 0.010
        for (rate, db, c), study in BQ_TABLE_A2_LOSS.items():
            with self.subTest(rate=rate, db=db, c=c):
                e = self.case(self.t, rate, db, c)
                loss = pad.pad_loss_ui(rate, db, c, l_nh, r_ohm)
                self.assertEqual(e["pad_loss_ui"], round(loss, 4))
                self.assertLessEqual(abs(e["pad_loss_ui"] - study), 2e-4)
                self.assertEqual(e["edge_band_ui"], band[rate])
                self.assertAlmostEqual(e["stage_ui"], bounded[rate] - band[rate], places=6)
                self.assertAlmostEqual(e["eye_width_min_ui_simulated"], 1 - loss - bounded[rate], places=4)
                line = self.f3["eye_width_min_ui_simulated"]["%g" % rate]["%.1f dB" % db]["%.3f pF" % c]
                self.assertEqual(line, e["eye_width_min_ui_simulated"])
                self.assertAlmostEqual(e["eye_width_at_ber_ui_without_pad_loss"], 1 - bounded[rate] - ber_part, places=4)
                self.assertAlmostEqual(e["eye_width_at_ber_ui_with_pad_loss"], 1 - loss - bounded[rate] - ber_part, places=4)
        # the lead's expected figures of the correction
        sims = {(g, db, c): self.case(self.t, g, db, c)["eye_width_min_ui_simulated"]
                for g in (5.0, 2.5) for db in (3.5, 6.0) for c in (0.484, 1.016)}
        self.assertEqual([sims[(5.0, db, c)] for db in (3.5, 6.0) for c in (0.484, 1.016)], [0.8951, 0.8854, 0.8837, 0.8678])
        self.assertEqual([sims[(2.5, db, c)] for db in (3.5, 6.0) for c in (0.484, 1.016)], [0.8913, 0.8864, 0.8856, 0.8776])
        self.assertEqual(self.f3["eye_width_at_ber_ui"], {"5": 0.7718, "2.5": 0.7593})

    def test_a_simulated_line_at_or_under_0_is_refused(self):
        with patched(pad, "pad_loss_ui", lambda *a, **k: 0.95):
            with self.assertRaisesRegex(SystemExit, r"simulated transmit line at 2.5 Gb/s, 3.5 dB, 0.484 pF is not above 0"):
                budget.build()

    def test_an_eye_closed_at_the_error_ratio_is_refused(self):
        with patched(budget.__dict__, "PROTOCOL_TX_LIMITS", {}):
            with patched(budget.ALLOT, "tx_bounded_ui_pp", 0.9):
                with self.assertRaisesRegex(SystemExit, r"the transmit eye closes at the error ratio at 2.5 Gb/s"):
                    budget.build()

    # ---- the protocol table

    def test_the_protocol_table_holds_the_figures_read(self):
        pcie = budget.PROTOCOL_TX_LIMITS["PCI Express"]
        self.assertEqual(pcie["5"]["limits"], {"eye_width_min_ui": 0.75, "deterministic_jitter_max_ui": 0.15,
                                               "smallest_pulse_min_ui": 0.9, "low_frequency_jitter_max_ps_rms": 3.0})
        self.assertEqual(pcie["2.5"]["limits"], {"eye_width_min_ui": 0.75, "median_to_max_jitter_max_ui": 0.125})
        self.assertEqual(sorted(budget.PROTOCOL_TX_LIMITS), ["PCI Express"])
        self.assertIn("smallest lone pulse seen in a capture of 1e6 UI", pcie["5"]["measured_at"])
        self.assertIn("the lead's reading of 'the smallest pulse seen in a capture of 1e6 UI', not a document's statement",
                      pcie["5"]["includes"])
        self.assertIn("says nothing about random jitter either way", pcie["5"]["includes"])
        self.assertIn("random part of a lone pulse's width", pcie["5"]["includes"])
        self.assertEqual((pcie["5"]["deemphasis_shift_left_out"], pcie["2.5"]["deemphasis_shift_left_out"]), ("read", "not read"))
        self.assertEqual(pcie["5"]["deemphasis_shift_standing"], budget.SHIFT_STANDING_5G)
        for words in ("for the eye width and for the smallest pulse, two publishers",
                      "note 10 on its copy of the Base 2.1 table (seen in the saved page by two verifiers)",
                      "Revision A, February 2008, which cites Base 2.0", "the page image was not seen",
                      "for the deterministic jitter above 1.5 MHz, those two and a Tektronix methods document",
                      "Nothing read contradicts it; nothing read says it for 2.5 GT/s; the specification itself was not read"):
            self.assertIn(words, budget.SHIFT_STANDING_5G)
        self.assertIn("five publishers: PLX, IDT, Agilent, Tektronix, LeCroy", pcie["5"]["level_note"])
        self.assertIn("-6 dB is selected when that bit is 0 (one publisher, a PLX erratum)", pcie["5"]["level_note"])
        self.assertIn("a transmitter cannot offer one level only, and both stay held", pcie["5"]["level_note"])
        self.assertNotIn("plain link", pcie["5"]["level_note"])
        self.assertNotIn("pending", budget.SHIFT_STANDING_5G)
        self.assertNotIn("deemphasis_shift_standing", pcie["2.5"])
        for g in ("5", "2.5"):
            with self.subTest(rate=g):
                self.assertIn("Table 19", pcie[g]["source"])
                self.assertIn("Table 2", pcie[g]["source"])
                self.assertIn("not read", pcie[g]["source"])
                self.assertEqual(pcie[g]["standing"], "confirmed")
        usb = self.t["protocol_tx_limits"]["not_binding"]["USB"]["5"]
        self.assertIn("No entry that binds", usb)
        self.assertIn("confidential", usb)
        self.assertEqual(self.t["protocol_tx_limits"]["limits"], json.loads(json.dumps(budget.PROTOCOL_TX_LIMITS)))

    def test_each_check_and_its_room(self):
        c5, c25 = self.checks["PCI Express"]["5"], self.checks["PCI Express"]["2.5"]
        self.assertEqual((c5["eye_width_min_ui"]["ours"], c5["eye_width_min_ui"]["room"]), (0.7718, 0.0218))
        self.assertEqual((c25["eye_width_min_ui"]["ours"], c25["eye_width_min_ui"]["room"]), (0.7593, 0.0093))
        self.assertEqual((c5["deterministic_jitter_max_ui"]["ours"], c5["deterministic_jitter_max_ui"]["room"]), (0.0875, 0.0625))
        p = c5["smallest_pulse_min_ui"]
        self.assertEqual((p["ours"], p["room"], p["random_part_ui"]), (0.9, 0.0, 0.0125))
        self.assertIn("nothing to spare", p["note"])
        self.assertIn("this limit sets tx_bounded_ui_pp at this rate", p["note"])
        self.assertIn("5 x 0.5 ps RMS, is 0.01250 UI", p["note"])
        self.assertTrue(c5["low_frequency_jitter_max_ps_rms"]["report"])
        self.assertEqual(c5["low_frequency_jitter_max_ps_rms"]["ours_full_band"], 2.0)
        self.assertIn("not known", c5["low_frequency_jitter_max_ps_rms"]["note"])
        self.assertTrue(c25["median_to_max_jitter_max_ui"]["report"])
        self.assertNotIn("smallest_pulse_min_ui", c25)

    def test_the_eye_with_the_pads_loss_is_reported_beside(self):
        e5 = self.checks["PCI Express"]["5"]["eye_width_min_ui"]
        self.assertEqual(e5["with_pad_loss_report"], [0.7271, 0.7544])
        self.assertIn("not every case at 5 Gb/s would meet 0.75", e5["with_pad_loss_note"])
        self.assertIn("rests on these readings: for the eye width and for the smallest pulse", e5["with_pad_loss_note"])
        e25 = self.checks["PCI Express"]["2.5"]["eye_width_min_ui"]
        self.assertEqual(e25["with_pad_loss_report"], [0.7369, 0.7506])
        self.assertIn("not every case at 2.5 Gb/s", e25["with_pad_loss_note"])
        self.assertIn("has not been read", e25["with_pad_loss_note"])

    def run_checks(self, g, bounded=None, eye=None):
        """protocol_checks on the built figures, with rate g's tx_bounded or eye changed."""
        band = {5.0: 0.07, 2.5: 0.055}
        tb = {5.0: 0.0875, 2.5: 0.1}
        ber_part = 2 * self.q * 0.01
        if bounded is not None:
            tb[g] = bounded
        at_ber = {k: 1 - v - ber_part for k, v in tb.items()}
        if eye is not None:
            at_ber[g] = eye
        stage = {k: tb[k] - band[k] for k in tb}
        with_pad = {5.0: [0.75], 2.5: [0.75]}
        protos_at = {5.0: ["PCI Express", "USB"], 2.5: ["PCI Express"]}
        return budget.protocol_checks(tb, band, stage, at_ber, with_pad, {5.0: 200.0, 2.5: 400.0}, protos_at)

    def test_the_eye_check_stops_the_script_by_name(self):
        with self.assertRaisesRegex(SystemExit, r"PCI Express at 5 Gb/s: the eye width at the error ratio.* = 0.7499 UI, is under the limit of 0.7500"):
            self.run_checks(5.0, eye=0.7499)
        with self.assertRaisesRegex(SystemExit, r"PCI Express at 2.5 Gb/s: the eye width"):
            self.run_checks(2.5, eye=0.7499)
        self.assertEqual(self.run_checks(2.5, eye=0.75)["PCI Express"]["2.5"]["eye_width_min_ui"]["room"], 0.0)

    def test_the_deterministic_jitter_check_stops_the_script_by_name(self):
        with patched(budget.__dict__, "PROTOCOL_TX_LIMITS", self.set_limit("5", "smallest_pulse_min_ui", 0.5)):
            with self.assertRaisesRegex(SystemExit, r"tx_bounded_ui_pp \(0.1501 UI\) is over the deterministic-jitter limit of 0.1500"):
                self.run_checks(5.0, bounded=0.1501, eye=0.8)
            self.run_checks(5.0, bounded=0.15, eye=0.8)

    def test_the_smallest_pulse_check_counts_the_pulses_random_part_on_both_sides(self):
        self.assertEqual(budget.PULSE_TOLERANCE_UI, 1e-9)
        with self.assertRaisesRegex(SystemExit, r"the smallest pulse, 1 - tx_bounded_ui_pp - pulse_capture_sigmas x "
                                                r"tx_adjacent_edge_random = 0.899998 UI, is under the limit"):
            self.run_checks(5.0, bounded=0.0875 + 2e-6)
        with self.assertRaisesRegex(SystemExit, "the smallest pulse"):
            self.run_checks(5.0, bounded=0.0875 + 2e-9)
        note = self.run_checks(5.0, bounded=0.0875 + 0.5e-9)["PCI Express"]["5"]["smallest_pulse_min_ui"]["note"]
        self.assertIn("nothing to spare", note)
        note = self.run_checks(5.0, bounded=0.0775)["PCI Express"]["5"]["smallest_pulse_min_ui"]["note"]
        self.assertIn("Met with 0.0100 UI to spare", note)
        # the old check, 1 - tx_bounded against 0.9, would pass 0.100; the corrected one refuses it
        with self.assertRaisesRegex(SystemExit, r"= 0.887500 UI, is under the limit of 0.9000"):
            self.run_checks(5.0, bounded=0.100)
        with self.assumed("tx_adjacent_edge_random_ps_rms", 1.0):
            with self.assertRaisesRegex(SystemExit, "the smallest pulse"):
                self.run_checks(5.0)

    def test_the_low_frequency_limit_is_a_report_only(self):
        with patched(budget.__dict__, "PROTOCOL_TX_LIMITS", self.set_limit("5", "low_frequency_jitter_max_ps_rms", 1.0)):
            t = budget.build()
        self.assertTrue(t["protocol_tx_limits"]["checks"]["PCI Express"]["5"]["low_frequency_jitter_max_ps_rms"]["report"])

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
                ("a blank level_note", entry(level_note=" "), "'level_note' must be given in words"),
                ("a shift field not known", entry(deemphasis_shift_left_out="yes"), "deemphasis_shift_left_out must be one of"),
                ("read with no standing", entry(deemphasis_shift_standing=None), "given exactly when the shift is read"),
                ("not read with a standing", entry(rate="2.5", deemphasis_shift_standing="x"), "given exactly when the shift is read"),
                ("no limits", entry(limits={}), "holds at least one limit"),
                ("an unknown kind", entry(limits={"eye_height_min_mv": 100.0}), "not a kind of limit the script knows"),
                ("an eye over 1 UI", entry(limits={"eye_width_min_ui": 1.5}), "eye_width_min_ui must be a positive number of UI, at most 1"),
                ("a negative low-frequency limit", entry(limits={"low_frequency_jitter_max_ps_rms": -1.0}), "must be a positive number, not"),
                ("a limit as a bool", entry(limits={"eye_width_min_ui": True}), "must be a positive number"),
                ("a standing outside the list", entry(standing="fairly sure"), "not a word of spec/standings.json")):
            with self.subTest(name):
                with patched(budget.__dict__, "PROTOCOL_TX_LIMITS", self.table(change)):
                    with self.assertRaisesRegex(SystemExit, words):
                        budget.build()

    def test_the_not_binding_record_is_refused_when_it_is_not_well_formed(self):
        for name, table, words in (
                ("blank words", {"USB": {"5": "  "}}, "why it does not bind must be given in words"),
                ("also binding", {"PCI Express": {"5": "x"}}, "it is also entered as binding"),
                ("a protocol the rate does not serve", {"SATA": {"5": "x"}}, "does not serve SATA"),
                ("not keyed by rate", {"USB": "x"}, "the rate is not a number")):
            with self.subTest(name):
                with patched(budget.__dict__, "PROTOCOL_TX_NOT_BINDING", table):
                    with self.assertRaisesRegex(SystemExit, words):
                        budget.build()

    # ---- the de-emphasis tolerance

    def test_the_deemphasis_tolerance_is_a_line_read_from_two_publishers(self):
        self.assertEqual(self.f3["deemphasis_tolerance_db"], 0.5)
        read = self.t["read"]["pcie_5g_deemphasis_tolerance_db"]
        self.assertEqual(read["levels_db"], {"3.5": [3.0, 4.0], "6.0": [5.5, 6.5]})
        self.assertEqual(read["standing"], "confirmed")
        self.assertIn("One reading; not used", read["not_used"])
        why = self.f3["rests_on"]["deemphasis_tolerance_db"]
        self.assertIn("two publishers", why)
        self.assertIn("at 6 dB as the lead's choice", why)
        self.assertIn("gate reads it from here", self.f3["deemphasis_tolerance_note"])

    def test_a_tolerance_that_is_not_the_range_read_is_refused(self):
        changed = copy.deepcopy(budget.READ["pcie_5g_deemphasis_tolerance_db"])
        changed["value"] = 0.4
        with patched(budget.READ, "pcie_5g_deemphasis_tolerance_db", changed):
            with self.assertRaisesRegex(SystemExit, r"de-emphasis tolerance of 0.4 dB is not the range read at the 3.5 dB level"):
                budget.build()
        changed = copy.deepcopy(budget.READ["pcie_5g_deemphasis_tolerance_db"])
        changed["levels_db"]["6.0"] = [5.0, 6.0]
        with patched(budget.READ, "pcie_5g_deemphasis_tolerance_db", changed):
            with self.assertRaisesRegex(SystemExit, r"not the range read at the 6.0 dB level"):
                budget.build()

    # ---- the rest

    def test_the_receive_closure_is_unchanged_and_says_why(self):
        self.assertEqual((self.t["rates"]["5g0"]["used_ui"], self.t["rates"]["5g0"]["left_ui"]), (0.6565, 0.3435))
        self.assertIn("test stimulus", self.t["receive_closure_note"])

    def test_the_own_link_report(self):
        rx_random = math.hypot(0.008, 0.006)
        for g, rid, loss, bounded in (("5", "5g0", 0.0447, 0.0875), ("2.5", "2g5", 0.0224, 0.1)):
            with self.subTest(rate=g):
                e = self.t["own_link_report"][g]
                self.assertEqual(e["case"], "6.0 dB, 1.016 pF")
                self.assertAlmostEqual(e["transmit_bounded_ui"], loss + bounded, places=3)
                self.assertAlmostEqual(e["random_total_ui_at_ber"], 2 * self.q * math.hypot(rx_random, 0.010), places=4)
                self.assertAlmostEqual(e["used_ui"], e["transmit_bounded_ui"] + self.t["rates"][rid]["receiver"]["bounded_total_ui"]
                                       + e["random_total_ui_at_ber"], places=3)
                self.assertAlmostEqual(e["left_ui"] + e["used_ui"], 1.0, places=4)
        self.assertEqual(self.t["own_link_report"]["standing"], "computed")

    def test_the_registered_gates_pass_lines_are_the_ones_they_were_registered_with(self):
        with io.open(os.path.join(ROOT, "gates", "parcels.json"), encoding="utf-8") as f:
            reg = json.load(f)["registered"]
        self.assertEqual(sorted(p["id"] for p in reg), ["A", "D", "M", "X"])
        for p in reg:
            with self.subTest(parcel=p["id"]):
                lines = self.t["pass_lines"][p["id"]]
                got = hashlib.sha256(json.dumps(lines, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()
                self.assertEqual(got, p["pass_lines_sha256"])

    def test_pass_lines_and_what_they_rest_on_must_match(self):
        real = budget.transmit

        def extra(*a):
            block, rests, checks, own = real(*a)
            block["an_unexplained_line"] = 1.0
            return block, rests, checks, own
        with patched(budget.__dict__, "transmit", extra):
            with self.assertRaisesRegex(SystemExit, "pass lines of F3 and what they rest on do not match"):
                budget.build()

    def test_the_rests_on_words_keep_the_order_of_events(self):
        rests = self.f3["rests_on"]
        for key in ("tx_bounded_ui_pp", "tx_bounded_binds", "tx_bounded_leaves_ui", "tx_stage_ui_pp",
                    "tx_stage_sensitivity_ui_pp", "eye_width_min_ui_simulated", "eye_width_at_ber_ui"):
            with self.subTest(key):
                why = rests[key]
                self.assertIn("the lead's decisions of 2026-12-10 (the owner's to overrule)", why)
                self.assertIn("it loses 0.0447 UI to the pad at 6 dB and 1.016 pF", why)
                self.assertIn("at most 0.0001 UI in all six cases", why)
                self.assertIn("(0.0285 to 0.0352 UI)", why)
                self.assertIn("at 5 Gb/s PCI Express's smallest pulse, 0.0875 UI; at 2.5 Gb/s the plan's 0.100, 0.1000 UI", why)
                self.assertIn("(0.0175 UI at 5 Gb/s, 0.0450 at 2.5)", why)
                self.assertIn("at 05:04 the lead set the stage's share at 5 Gb/s to 0.030 UI", why)
                self.assertIn("before the researcher's answer on how the smallest pulse is measured", why)
                self.assertIn("corrected between 05:08 and 05:11 the same morning, after it, to 0.0175", why)
                self.assertNotIn("05:17", why)
                self.assertIn(budget.SHIFT_STANDING_5G, why)
        self.assertIn("not an allotment of its own", rests["tx_stage_ui_pp"])
        self.assertIn("at 0.3 and 1 ps", rests["tx_stage_sensitivity_ui_pp"])
        for key in ("pad_loss_and_band_by_case", "capacitance_pf", "edge_band_ui_pp", "applied_phase_spacing_ui_pp",
                    "applied_duty_cycle_ui_pp"):
            with self.subTest(key):
                self.assertIn("after the study's (BQ) figures", rests[key])
        for key in ("smallest_input_mv_pp", "metastability_final_input_max_mv"):
            with self.subTest(key):
                self.assertIn("after the study's (BQ) figures", self.t["pass_lines"]["F2"]["rests_on"][key])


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
