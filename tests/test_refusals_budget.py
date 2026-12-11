"""Tests that hold the by-hand removals of spec/budget.py that tests/test_budget.py does not hold (TR4, TR5).

A removal run on seam-5 (TR4, aibox) left four by-hand removals SURVIVED: the pulse-width total's floor without the
float's tolerance, the same floor with ten times it, 'nothing to spare' always true, and the own-link report's
transmit figure without the pad's loss. The verifier WTR4 then found the floor's allowance widened twofold and a
ceiling's tenfold surviving too, and the conditions within _positive's raise unlisted (TR5). Each test here is named
for what such a removal takes away.

A limit is held by calling protocol_checks with a table of one limit, set so that what is checked stands a known
number of tolerances (TOL, the float's tolerance) from its line; every such test sits between the line and the line
a removal widens it to (each test's docstring says between which two).

The tests in AtTheTolerance set the limit at the line of what is checked and then the bounded jitter u, one float
at a time, so that what is checked is exactly the bound held() compares it with, the line less TOL (the floor) or
the line plus TOL (the ceiling) computed in held()'s order (met), or one float past it on the wrong side
(refused). A tolerance widened or narrowed by more than one float's step there (each docstring gives the step), or
a comparison made to take in or leave out its end, moves one of the two across; 1.4 times TOL moves the bound by
0.4e-9 UI, millions of steps. Each docstring says between which two the case sits.

The tests of _positive each name the value and the condition of _positive that refuses it. The report is read from
a build. The tests in CheckCommand hold main's --check where spec/targets.json is missing and where it differs: the
return of exactly 1 and the printed line, with TARGETS pointed into a temporary directory (tests/test_budget.py's
CheckCommand holds the same two paths with assertIn and the code); each docstring says which path.
"""
import contextlib
import copy
import io
import math
import os
import shutil
import sys
import tempfile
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


def checked_with(kind, limit_ps, u):
    """The check of one limit set to limit_ps, with the bounded jitter u. Returns the check's entry, or REFUSED and
    the words when the budget refuses it."""
    q = budget.q_of(budget.BER)
    with one_limit(kind, limit_ps):
        try:
            out = budget.protocol_checks(q, {G: u}, {G: 0.0}, {G: UI})
        except SystemExit as exc:
            return REFUSED, str(exc)
    return out["PCI Express"]["5"][kind], ""


def floor_ours(u):
    """The shortest pulse as protocol_checks computes it: 1.0 - u - q * adjacent_ui(g)."""
    return 1.0 - u - budget.q_of(budget.BER) * budget.adjacent_ui(G)


def ceiling_ours(u):
    """The uncorrelated total as protocol_checks computes it: u + 2.0 * q * rr."""
    return u + 2.0 * budget.q_of(budget.BER) * budget.ALLOT["tx_random_ui_rms"]


def floor_bound(limit_ps):
    """held()'s floor bound for this limit, in held()'s order: line = 1.0 - limit / (2.0 * ui), then line - TOL."""
    line = 1.0 - limit_ps / (2.0 * UI)
    return line - budget.PULSE_TOLERANCE_UI


def ceiling_bound(limit_ps):
    """held()'s ceiling bound for this limit, in held()'s order: line = limit / ui, then line + TOL."""
    line = limit_ps / UI
    return line + budget.PULSE_TOLERANCE_UI


def u_for(ours_of_u, target, start, falling):
    """The bounded jitter u at which ours_of_u(u) is exactly target, found by stepping u one float at a time from
    start (falling: ours falls as u rises). u near 0.08 steps by 2**-56 (about 1.4e-17), finer than ours' step at
    either check (2**-53 near 0.90, 2**-55 near 0.22), so every float of ours is reached; a search that ends
    without it fails the test."""
    u = start
    for _ in range(10000):
        got = ours_of_u(u)
        if got == target:
            return u
        up = (got < target) != falling
        u = math.nextafter(u, math.inf if up else -math.inf)
    raise AssertionError("no u puts ours at %r (last %r at u = %r)" % (target, got, u))


def floor_at_bound(past):
    """The floor's check with the limit whose line is the shortest pulse at u = U, and u set so the shortest pulse
    is exactly held()'s bound (past False) or the next float under it (past True). Returns the entry or REFUSED
    and the words, the shortest pulse, and the bound."""
    q, a = budget.q_of(budget.BER), budget.adjacent_ui(G)
    limit = (1.0 - floor_ours(U)) * 2.0 * UI
    bound = floor_bound(limit)
    target = math.nextafter(bound, -math.inf) if past else bound
    u = u_for(floor_ours, target, 1.0 - q * a - target, True)
    e, words = checked_with("pulse_width_total_max_ps", limit, u)
    return e, words, floor_ours(u), bound


def ceiling_at_bound(past):
    """The ceiling's check with the limit whose line is the uncorrelated total at u = U, and u set so the total is
    exactly held()'s bound (past False) or the next float over it (past True). Returns the entry or REFUSED and
    the words, the total, and the bound."""
    q, rr = budget.q_of(budget.BER), budget.ALLOT["tx_random_ui_rms"]
    limit = ceiling_ours(U) * UI
    bound = ceiling_bound(limit)
    target = math.nextafter(bound, math.inf) if past else bound
    u = u_for(ceiling_ours, target, target - 2.0 * q * rr, False)
    e, words = checked_with("uncorrelated_total_max_ps", limit, u)
    return e, words, ceiling_ours(u), bound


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
        """nothing_to_spare is abs(room) <= TOL. 0.5 TOL under the line (room -0.5 TOL): between the line and the
        line less TOL, so nothing to spare. 0.01 UI clear of the line (room 0.01 UI, 1e7 TOL): beyond the line plus
        TOL, where only the removal ('nothing to spare' always true) says nothing to spare; met, with room."""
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


class AtTheTolerance(unittest.TestCase):
    """held(): a floor is refused when ours < line - TOL, a ceiling when ours > line + TOL. Each case puts ours
    exactly at that bound or one float past it, so a tolerance changed by more than a float's step, or the end
    taken in or left out, fails one case of the pair."""

    def test_the_shortest_pulse_exactly_at_the_line_less_the_tolerance_is_met(self):
        """ours == line - TOL, the bound itself: between one float under it (refused; the step is 2**-53, about
        1.1e-16 UI, near the shortest pulse's 0.90 UI) and one float over it, where a tolerance narrowed by more than
        that step puts the bound; met, as ours < bound is false (made ours <= bound, it would be refused)."""
        e, words, ours, bound = floor_at_bound(False)
        self.assertEqual(ours, bound)
        self.assertNotEqual(e, REFUSED, words)
        self.assertTrue(e["met"])

    def test_the_shortest_pulse_one_float_under_the_line_less_the_tolerance_is_refused(self):
        """ours == nextafter(line - TOL, -inf): between the line less TOL and the line less 1.4 TOL (the removal
        that widens it); the step is one float, 2**-53, about 1.1e-16 UI, near the shortest pulse's 0.90 UI."""
        e, words, ours, bound = floor_at_bound(True)
        self.assertLess(ours, bound)
        self.assertEqual(math.nextafter(ours, math.inf), bound)
        self.assertEqual(bound - ours, math.ulp(ours))
        self.assertEqual(e, REFUSED)
        self.assertRegex(words,
                         r"pulse_width_total_max_ps: the shortest pulse 1 - u - Q a = .* UI is under the limit's")

    def test_a_total_exactly_at_the_line_plus_the_tolerance_is_met(self):
        """ours == line + TOL, the bound itself: between one float over it (refused; the step is 2**-55, about
        2.8e-17 UI, near the total's 0.22 UI) and one float under it, where a tolerance narrowed by more than that
        step puts the bound; met, as ours > bound is false (made ours >= bound, it would be refused)."""
        e, words, ours, bound = ceiling_at_bound(False)
        self.assertEqual(ours, bound)
        self.assertNotEqual(e, REFUSED, words)
        self.assertTrue(e["met"])

    def test_a_total_one_float_over_the_line_plus_the_tolerance_is_refused(self):
        """ours == nextafter(line + TOL, inf): between the line plus TOL and the line plus 1.4 TOL (the removal that
        widens it); the step is one float, 2**-55, about 2.8e-17 UI, near the total's 0.22 UI."""
        e, words, ours, bound = ceiling_at_bound(True)
        self.assertGreater(ours, bound)
        self.assertEqual(math.nextafter(ours, -math.inf), bound)
        self.assertEqual(ours - bound, math.ulp(bound))
        self.assertEqual(e, REFUSED)
        self.assertRegex(words, r"uncorrelated_total_max_ps: u \+ 2 Q r = .* UI is over the limit's")


class CheckCommand(unittest.TestCase):
    """main(["--check"]) with TARGETS pointed at a file in a temporary directory."""

    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="trb-check-")
        self.addCleanup(shutil.rmtree, self.dir, True)
        self.path = os.path.join(self.dir, "targets.json")
        self.real = budget.TARGETS
        self.addCleanup(setattr, budget, "TARGETS", self.real)
        self.real_before = self.state(self.real)
        budget.TARGETS = self.path

    @staticmethod
    def state(path):
        if not os.path.exists(path):
            return None
        with open(path, "rb") as f:
            return os.stat(path).st_mtime_ns, f.read()

    def run_check(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = budget.main(["--check"])
        self.assertEqual(self.state(self.real), self.real_before, "main wrote into the tree's spec/targets.json")
        return code, out.getvalue()

    def test_a_missing_targets_file_returns_1_and_says_so(self):
        """The missing path: no file at TARGETS returns exactly 1 (an int, not True) and prints only "is missing";
        nothing is written, neither there nor at the tree's spec/targets.json."""
        code, said = self.run_check()
        self.assertEqual((type(code), code), (int, 1))
        self.assertEqual(said, "spec/targets.json is missing; run spec/budget.py\n")
        self.assertFalse(os.path.exists(self.path))
        self.assertEqual(os.listdir(self.dir), [])

    def test_a_differing_targets_file_returns_1_and_says_so(self):
        """The differing path: a file at TARGETS that is not what text() gives returns exactly 1 (an int, not True)
        and prints only "is not what spec/budget.py writes"; the file is left as it was."""
        with io.open(self.path, "w", encoding="utf-8", newline="\n") as f:
            f.write("{}\n")
        code, said = self.run_check()
        self.assertEqual((type(code), code), (int, 1))
        self.assertEqual(said, "spec/targets.json is not what spec/budget.py writes; run the script and commit both\n")
        with io.open(self.path, encoding="utf-8", newline="") as f:
            self.assertEqual(f.read(), "{}\n")
        self.assertEqual(os.listdir(self.dir), ["targets.json"])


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
        """The string '50' as a limit: refused by _positive's 'not isinstance(v, (int, float))', by name."""
        words = self.refused_by_build(lambda e: e["limits"].__setitem__("uncorrelated_total_max_ps", "50"))
        self.assertRegex(words or "", r"uncorrelated_total_max_ps must be a positive number, not '50'")

    def test_an_infinite_end_of_the_random_range_is_refused_by_name(self):
        """inf as the random range's upper end: refused by _positive's 'v == float("inf")', by name."""
        words = self.refused_by_build(lambda e: e.__setitem__("random_informative_ps_rms", [1.4, float("inf")]))
        self.assertRegex(words or "", r"random_informative_ps_rms must be a positive number, not inf")

    def test_an_infinite_limit_is_refused_as_not_a_positive_number(self):
        """inf as a limit: refused by _positive's 'v == float("inf")', by name."""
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
