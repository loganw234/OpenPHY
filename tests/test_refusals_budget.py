"""Tests that hold the by-hand removals of spec/budget.py that tests/test_budget.py does not hold (TR4, TR5).

A removal run on seam-5 (TR4, aibox) left four by-hand removals SURVIVED: the pulse-width total's floor without the
float's tolerance, the same floor with ten times it, 'nothing to spare' always true, and the own-link report's
transmit figure without the pad's loss. The verifier WTR4 then found the floor's allowance widened twofold and a
ceiling's tenfold surviving too, and the conditions within _positive's raise unlisted (TR5). Each test here is named
for what such a removal takes away.

A limit is held by calling protocol_checks with a table of one limit, set so that what is checked stands a known
number of tolerances (TOL, the float's tolerance) from its line; every such test sits between the line and the line
a removal widens it to (each test's docstring says between which two). The report is read from a build.
"""
import contextlib
import copy
import math
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from spec import budget   # noqa: E402

TOL = budget.PULSE_TOLERANCE_UI
G = 5.0
UI = 1000.0 / G
U = 0.08                                   # the bounded jitter that is not data-dependent, as the check takes it
REFUSED = "refused"


@contextlib.contextmanager
def one_limit(kind, limit_ps):
    """PROTOCOL_TX_LIMITS holding only PCI Express at 5 Gb/s with only this one limit."""
    old = budget.PROTOCOL_TX_LIMITS
    budget.PROTOCOL_TX_LIMITS = {"PCI Express": {"5": {"limits": {kind: limit_ps}}}}
    try:
        yield
    finally:
        budget.PROTOCOL_TX_LIMITS = old


def check(kind, ours, line_of_limit, limit_of_line, offset_ui):
    """The check of one limit with its line set offset_ui from what is checked (above it for a floor, below it for
    a ceiling: offset_ui > 0 is the wrong side). Returns the check's entry, or REFUSED and the words when the
    budget refuses it."""
    q = budget.q_of(budget.BER)
    with one_limit(kind, limit_of_line(ours + offset_ui if kind.startswith("pulse") else ours - offset_ui)):
        try:
            out = budget.protocol_checks(q, {G: U}, {G: 0.0}, {G: UI})
        except SystemExit as exc:
            return REFUSED, str(exc)
    return out["PCI Express"]["5"][kind], ""


def floor_at(offset_ui):
    """The pulse-width total (a floor): the shortest pulse 1 - u - Q a, offset_ui under its line."""
    q = budget.q_of(budget.BER)
    ours = 1.0 - U - q * budget.adjacent_ui(G)
    return check("pulse_width_total_max_ps", ours, None, lambda line: (1.0 - line) * 2.0 * UI, offset_ui)


def ceiling_at(offset_ui):
    """The uncorrelated total (a ceiling): u + 2 Q r, offset_ui over its line."""
    q = budget.q_of(budget.BER)
    ours = U + 2.0 * q * budget.ALLOT["tx_random_ui_rms"]
    return check("uncorrelated_total_max_ps", ours, None, lambda line: line * UI, offset_ui)


class PulseWidthFloor(unittest.TestCase):
    def test_the_shortest_pulse_under_its_line_by_less_than_the_tolerance_is_met(self):
        """0.5 TOL under the line: between the line (no tolerance, the removal) and the line less TOL."""
        e, words = floor_at(0.5 * TOL)
        self.assertNotEqual(e, REFUSED, words)
        self.assertTrue(e["met"])

    def test_the_shortest_pulse_under_its_line_by_more_than_the_tolerance_is_refused(self):
        """5 TOL under the line: between the line less TOL and the line less 10 TOL (the removal)."""
        e, words = floor_at(5.0 * TOL)
        self.assertEqual(e, REFUSED)
        self.assertRegex(words, r"pulse_width_total_max_ps: the shortest pulse 1 - u - Q a = .* UI is under the limit's")

    def test_the_shortest_pulse_under_its_line_by_one_and_a_half_tolerances_is_refused(self):
        """1.5 TOL under the line: between the line less TOL and the line less 2 TOL (the removal)."""
        e, words = floor_at(1.5 * TOL)
        self.assertEqual(e, REFUSED)
        self.assertRegex(words, r"pulse_width_total_max_ps: .* is under the limit's")

    def test_nothing_to_spare_only_when_the_room_is_within_the_tolerance(self):
        e, words = floor_at(0.5 * TOL)
        self.assertNotEqual(e, REFUSED, words)
        self.assertTrue(e["nothing_to_spare"])
        e, words = floor_at(-0.01)
        self.assertNotEqual(e, REFUSED, words)
        self.assertFalse(e["nothing_to_spare"])
        self.assertTrue(e["met"])


class Ceiling(unittest.TestCase):
    def test_a_total_over_its_line_by_less_than_the_tolerance_is_met(self):
        """0.5 TOL over the line: between the line (no tolerance, the removal) and the line plus TOL."""
        e, words = ceiling_at(0.5 * TOL)
        self.assertNotEqual(e, REFUSED, words)
        self.assertTrue(e["met"])
        self.assertTrue(e["nothing_to_spare"])

    def test_a_total_over_its_line_by_one_and_a_half_tolerances_is_refused(self):
        """1.5 TOL over the line: between the line plus TOL and the line plus 10 TOL (the removal)."""
        e, words = ceiling_at(1.5 * TOL)
        self.assertEqual(e, REFUSED)
        self.assertRegex(words, r"uncorrelated_total_max_ps: u \+ 2 Q r = .* UI is over the limit's")


class Positive(unittest.TestCase):
    """_positive, inside check_protocol_table: what a limit or a random range may be."""

    def refused_by_build(self, change):
        table = copy.deepcopy(budget.PROTOCOL_TX_LIMITS)
        change(table["PCI Express"]["5"])
        old = budget.PROTOCOL_TX_LIMITS
        budget.PROTOCOL_TX_LIMITS = table
        try:
            budget.build()
        except SystemExit as exc:
            return str(exc)
        except Exception as exc:             # a removal lets the value through to arithmetic that cannot take it
            return "%s: %s" % (type(exc).__name__, exc)
        finally:
            budget.PROTOCOL_TX_LIMITS = old
        return None

    def test_a_limit_that_is_not_a_number_is_refused_by_name(self):
        words = self.refused_by_build(lambda e: e["limits"].__setitem__("uncorrelated_total_max_ps", "50"))
        self.assertRegex(words or "", r"uncorrelated_total_max_ps must be a positive number, not '50'")

    def test_an_infinite_end_of_the_random_range_is_refused_by_name(self):
        words = self.refused_by_build(lambda e: e.__setitem__("random_informative_ps_rms", [1.4, float("inf")]))
        self.assertRegex(words or "", r"random_informative_ps_rms must be a positive number, not inf")

    def test_an_infinite_limit_is_refused_as_not_a_positive_number(self):
        words = self.refused_by_build(lambda e: e["limits"].__setitem__("uncorrelated_total_max_ps", float("inf")))
        self.assertRegex(words or "", r"uncorrelated_total_max_ps must be a positive number, not inf")


class OwnLinkReport(unittest.TestCase):
    def test_the_transmit_figure_counts_the_pad_s_loss(self):
        """transmit, receiver and random add up to what is used (each rounded to 4 places), and the transmit figure
        is the transmitter's own 0.110 UI and the pad's loss at the report's own case."""
        t = budget.build()
        for g in ("5", "2.5"):
            with self.subTest(rate=g):
                e = t["own_link_report"][g]
                parts = e["transmit_bounded_ui"] + e["receiver_bounded_ui"] + e["random_total_ui_at_ber"]
                self.assertLessEqual(abs(parts - e["used_ui"]), 2e-4, e)
                db, c = e["case"].split(", ")
                loss = t["pass_lines"]["F3"]["pad_loss_and_band_by_case"][g][db][c]["pad_loss_ui"]
                self.assertGreater(loss, 0.001)
                self.assertLessEqual(abs(e["transmit_bounded_ui"] - (0.110 + loss)), 1.5e-4, (e, loss))


if __name__ == "__main__":
    unittest.main()
