"""SB's tests of spec/pad.py and of the transmit and sampler parts of spec/budget.py (2026-12-10).

The earlier models' figures are kept here as numbers, with whose they are:
  VBQ   the verifier of the study (scratchpad/verify/VBQ/work/w2_eye.py): exact state space, order 7
  BQ    the study (scratchpad/BQ/bq_eye.py), its table A.2; it and gate F3's draft (an Euler integrator) read
        0.9730 / 0.9554 where VBQ reads 0.9729 / 0.9553
"""
import cmath
import contextlib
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
    def setUp(self):
        self.t = budget.build()
        self.f3 = self.t["pass_lines"]["F3"]
        self.q = budget.q_of(budget.BER)

    def case(self, t, rate, db, c):
        return t["pass_lines"]["F3"]["pad_loss_and_band_by_case"]["%g" % rate]["%.1f dB" % db]["%.3f pF" % c]

    def test_no_value_is_set_for_the_stage_and_no_protocol_limit_is_entered(self):
        self.assertIsNone(budget.ALLOT["tx_stage_ui_pp"])
        self.assertIsNone(self.t["allotments"]["tx_stage_ui_pp"])
        self.assertEqual(budget.PROTOCOL_TX_EYE_MIN_UI, {})
        self.assertEqual(self.t["protocol_tx_eye_min_ui"]["limits"], {})

    def test_the_transmit_lines_are_absent_with_their_reason(self):
        for key in ("eye_width_min_ui_simulated", "eye_width_at_ber_ui", "tx_stage_ui_pp"):
            with self.subTest(key):
                self.assertNotIn(key, self.f3)
        for key in ("eye_width_min_ui_simulated", "eye_width_at_ber_ui"):
            with self.subTest(absent=key):
                self.assertIn("tx_stage_ui_pp", self.f3["absent_lines"][key])
                self.assertIn("decision 3", self.f3["absent_lines"][key])

    def test_the_withdrawn_allotment_is_no_input(self):
        self.assertNotIn("tx_bounded_ui_pp", budget.ALLOT)
        self.assertEqual(self.t["withdrawn"]["tx_bounded_ui_pp"]["value"], 0.100)
        self.assertNotIn("0.9", json.dumps(self.f3.get("absent_lines")))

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

    def test_each_case_is_the_pad_model_the_band_and_what_0_100_left(self):
        caps, l_nh, r_ohm = network()
        band = {5.0: 0.07, 2.5: 0.055}
        for (rate, db, c), study in BQ_TABLE_A2_LOSS.items():
            with self.subTest(rate=rate, db=db, c=c):
                e = self.case(self.t, rate, db, c)
                loss = pad.pad_loss_ui(rate, db, c, l_nh, r_ohm)
                self.assertEqual(e["pad_loss_ui"], round(loss, 4))
                self.assertLessEqual(abs(e["pad_loss_ui"] - study), 2e-4)
                self.assertEqual(e["edge_band_ui"], band[rate])
                self.assertAlmostEqual(e["left_for_stage_under_withdrawn_allotment_ui"], 0.100 - loss - band[rate], places=4)
                self.assertAlmostEqual(e["eye_width_at_ber_ui_with_an_ideal_stage"],
                                       1 - loss - band[rate] - 2 * self.q * 0.010, places=4)
        self.assertEqual(self.case(self.t, 5.0, 6.0, 1.016)["left_for_stage_under_withdrawn_allotment_ui"], -0.0147)

    def test_with_a_stage_the_lines_are_worked_out_per_case(self):
        caps, l_nh, r_ohm = network()
        with patched(budget.ALLOT, "tx_stage_ui_pp", 0.01):
            t = budget.build()
        f3 = t["pass_lines"]["F3"]
        self.assertNotIn("absent_lines", f3)
        self.assertEqual(f3["tx_stage_ui_pp"], 0.01)
        n = 0
        for (rate, db, c) in BQ_TABLE_A2_LOSS:
            with self.subTest(rate=rate, db=db, c=c):
                loss = pad.pad_loss_ui(rate, db, c, l_nh, r_ohm)
                band = {5.0: 0.07, 2.5: 0.055}[rate]
                key = ("%g" % rate, "%.1f dB" % db, "%.3f pF" % c)
                sim = f3["eye_width_min_ui_simulated"][key[0]][key[1]][key[2]]
                ber = f3["eye_width_at_ber_ui"][key[0]][key[1]][key[2]]
                self.assertAlmostEqual(sim, 1 - loss - band - 0.01, places=4)
                self.assertAlmostEqual(ber, 1 - loss - band - 0.01 - 2 * self.q * 0.010, places=4)
                n += 1
        self.assertEqual(n, 8)
        self.assertTrue(t["own_link_report"]["5"]["stage_counted"])

    def test_a_stage_outside_0_to_1_is_refused(self):
        for bad in (-0.01, 1.0, 1.5, True, "0.01"):
            with self.subTest(bad=bad):
                with patched(budget.ALLOT, "tx_stage_ui_pp", bad):
                    with self.assertRaisesRegex(SystemExit, "tx_stage_ui_pp must be null or a number"):
                        budget.build()

    def test_a_stage_that_closes_the_eye_at_the_error_ratio_is_refused(self):
        with patched(budget.ALLOT, "tx_stage_ui_pp", 0.8):
            with self.assertRaisesRegex(SystemExit, "closes at the error ratio"):
                budget.build()

    def limit(self, value, proto="USB", rate="5", standing="assumed", source="a test's figure"):
        return {proto: {rate: {"value": value, "source": source, "standing": standing}}}

    def test_a_protocol_limit_above_an_ideal_stages_width_stops_the_script_by_name(self):
        # 5 Gb/s, 6 dB, top: 1 - 0.0447 - 0.07 - 0.1407 = 0.7446 with an ideal stage
        with patched(budget.__dict__, "PROTOCOL_TX_EYE_MIN_UI", self.limit(0.75)):
            with self.assertRaisesRegex(SystemExit, r"at 5 Gb/s, 6.0 dB, 1.016 pF .* 0.7446 UI even with an ideal stage, under USB's"):
                budget.build()
        with patched(budget.__dict__, "PROTOCOL_TX_EYE_MIN_UI", self.limit(0.74)):
            t = budget.build()
        self.assertEqual(t["protocol_tx_eye_min_ui"]["limits"]["USB"]["5"]["value"], 0.74)

    def test_a_protocol_limit_is_held_against_the_line_once_the_stage_is_set(self):
        with patched(budget.ALLOT, "tx_stage_ui_pp", 0.01):
            with patched(budget.__dict__, "PROTOCOL_TX_EYE_MIN_UI", self.limit(0.74, proto="PCI Express")):
                with self.assertRaisesRegex(SystemExit, r"0.7346 UI, under PCI Express's transmit limit"):
                    budget.build()
            with patched(budget.__dict__, "PROTOCOL_TX_EYE_MIN_UI", self.limit(0.73, proto="PCI Express")):
                budget.build()
            with patched(budget.__dict__, "PROTOCOL_TX_EYE_MIN_UI", self.limit(0.775, proto="PCI Express", rate="2.5")):
                with self.assertRaisesRegex(SystemExit, r"at 2.5 Gb/s, 6.0 dB, 1.016 pF"):
                    budget.build()

    def test_a_protocol_table_that_is_not_well_formed_is_refused(self):
        good = self.limit(0.5)["USB"]["5"]
        for name, table, words in (
                ("not keyed by rate", {"USB": [good]}, "must be a table keyed by rate"),
                ("a rate that is not a number", {"USB": {"five": good}}, "the rate is not a number"),
                ("a rate the stage is not held at", {"SATA": {"6": good}}, "not a rate the output stage is held at"),
                ("a protocol the rate does not serve", {"SATA": {"5": good}}, "does not serve SATA"),
                ("an extra key", {"USB": {"5": dict(good, note="x")}}, "value, source and standing, nothing else"),
                ("no source", {"USB": {"5": {"value": 0.5, "standing": "assumed"}}}, "value, source and standing, nothing else"),
                ("a value of 1", {"USB": {"5": dict(good, value=1.0)}}, "between 0 and 1"),
                ("a value as text", {"USB": {"5": dict(good, value="0.5")}}, "between 0 and 1"),
                ("a blank source", {"USB": {"5": dict(good, source="  ")}}, "where the limit was read must be given"),
                ("a standing outside the list", {"USB": {"5": dict(good, standing="fairly sure")}}, "not a word of spec/standings.json")):
            with self.subTest(name):
                with patched(budget.__dict__, "PROTOCOL_TX_EYE_MIN_UI", table):
                    with self.assertRaisesRegex(SystemExit, words):
                        budget.build()

    def test_the_receive_closure_is_unchanged_and_says_why(self):
        self.assertEqual((self.t["rates"]["5g0"]["used_ui"], self.t["rates"]["5g0"]["left_ui"]), (0.6565, 0.3435))
        self.assertIn("test stimulus", self.t["receive_closure_note"])

    def test_the_own_link_report(self):
        rx_random = math.hypot(0.008, 0.006)
        for g, rid, loss, band in (("5", "5g0", 0.0447, 0.07), ("2.5", "2g5", 0.0224, 0.055)):
            with self.subTest(rate=g):
                e = self.t["own_link_report"][g]
                self.assertEqual(e["case"], "6.0 dB, 1.016 pF")
                self.assertAlmostEqual(e["transmit_bounded_ui"], loss + band, places=3)
                self.assertAlmostEqual(e["random_total_ui_at_ber"], 2 * self.q * math.hypot(rx_random, 0.010), places=4)
                self.assertAlmostEqual(e["used_ui"], e["transmit_bounded_ui"] + self.t["rates"][rid]["receiver"]["bounded_total_ui"]
                                       + e["random_total_ui_at_ber"], places=3)
                self.assertAlmostEqual(e["left_ui"] + e["used_ui"], 1.0, places=4)
                self.assertFalse(e["stage_counted"])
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
            block, rests, cases, own = real(*a)
            block["an_unexplained_line"] = 1.0
            return block, rests, cases, own
        with patched(budget.__dict__, "transmit", extra):
            with self.assertRaisesRegex(SystemExit, "pass lines of F3 and what they rest on do not match"):
                budget.build()

    def test_every_new_figure_says_whose_decision_it_is(self):
        rests = self.f3["rests_on"]
        for key in ("pad_loss_and_band_by_case", "capacitance_pf", "edge_band_ui_pp", "applied_phase_spacing_ui_pp",
                    "applied_duty_cycle_ui_pp", "absent_lines"):
            with self.subTest(key):
                self.assertIn("the lead's decision", rests[key])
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
