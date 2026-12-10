"""Tests that hold the by-hand removals of spec/budget.py that tests/test_budget.py does not hold (TR4).

A removal run on seam-5 (TR4, aibox) left four by-hand removals SURVIVED: the pulse-width total's floor without the
float's tolerance, the same floor with ten times it, 'nothing to spare' always true, and the own-link report's
transmit figure without the pad's loss. Each test here is named for what such a removal takes away. The floor is
held by calling protocol_checks with a table of one limit, set so that the shortest pulse stands a known fraction
of the tolerance from the line; the report is read from a build.
"""
import contextlib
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


@contextlib.contextmanager
def one_limit(limit_ps):
    """PROTOCOL_TX_LIMITS holding only PCI Express at 5 Gb/s with only a pulse-width total limit."""
    old = budget.PROTOCOL_TX_LIMITS
    budget.PROTOCOL_TX_LIMITS = {"PCI Express": {"5": {"limits": {"pulse_width_total_max_ps": limit_ps}}}}
    try:
        yield
    finally:
        budget.PROTOCOL_TX_LIMITS = old


def check_at(offset_ui):
    """The pulse-width total check with its line set offset_ui above the shortest pulse (1 - u - Q a); returns
    the check's entry, or raises SystemExit as the budget refuses."""
    q = budget.q_of(budget.BER)
    ours = 1.0 - U - q * budget.adjacent_ui(G)
    line = ours + offset_ui
    with one_limit((1.0 - line) * 2.0 * UI):
        out = budget.protocol_checks(q, {G: U}, {G: 0.0}, {G: UI})
    return out["PCI Express"]["5"]["pulse_width_total_max_ps"]


class PulseWidthFloor(unittest.TestCase):
    def test_the_shortest_pulse_under_its_line_by_less_than_the_tolerance_is_met(self):
        e = check_at(0.5 * TOL)
        self.assertTrue(e["met"])

    def test_the_shortest_pulse_under_its_line_by_more_than_the_tolerance_is_refused(self):
        with self.assertRaisesRegex(SystemExit, r"pulse_width_total_max_ps: the shortest pulse 1 - u - Q a = .* UI is under the limit's"):
            check_at(5.0 * TOL)

    def test_nothing_to_spare_only_when_the_room_is_within_the_tolerance(self):
        self.assertTrue(check_at(0.5 * TOL)["nothing_to_spare"])
        self.assertFalse(check_at(-0.01)["nothing_to_spare"])
        self.assertTrue(check_at(-0.01)["met"])


class OwnLinkReport(unittest.TestCase):
    def test_the_transmit_figure_counts_the_pad_s_loss(self):
        """transmit, receiver and random add up to what is used (each rounded to 4 places), and the transmit figure
        is more than the transmitter's own 0.110 UI by the pad's loss."""
        t = budget.build()
        for g in ("5", "2.5"):
            with self.subTest(rate=g):
                e = t["own_link_report"][g]
                parts = e["transmit_bounded_ui"] + e["receiver_bounded_ui"] + e["random_total_ui_at_ber"]
                self.assertLessEqual(abs(parts - e["used_ui"]), 2e-4, e)
                self.assertGreater(e["transmit_bounded_ui"], 0.110 + 0.001, e)


if __name__ == "__main__":
    unittest.main()
