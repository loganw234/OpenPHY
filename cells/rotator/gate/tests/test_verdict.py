"""The verdict run's judgement, end to end, on waveforms written down (tests/fakesim.py) instead of simulated.

Each defect must fail the check named for it, by that check's own line; the clean waveforms must pass every check.
The lines read whole, the choices, finiteness, the children's flags and the unexpected error are held here too.
"""
import copy
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
GATE = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(GATE)))
sys.path.insert(0, ROOT)
sys.path.insert(0, GATE)
sys.path.insert(0, HERE)

import numpy as np   # noqa: E402
import check         # noqa: E402
import deck          # noqa: E402
import wave          # noqa: E402
import fakesim       # noqa: E402
from test_rule import MARK, two_blocks   # noqa: E402

with io.open(os.path.join(ROOT, "spec", "targets.json"), encoding="utf-8") as _f:
    TARGETS = json.load(_f)
with io.open(os.path.join(GATE, "authority.json"), encoding="utf-8") as _f:
    A = json.load(_f)
DECL = {"update_every_periods": 1, "largest_step_codes": 2, "settle_periods": 1.5, "load_ff": 20.0, "kit": "ihp-sg13g2"}
SEED = 7
CHECKS = ("1a", "1b", "1c", "2a", "2b", "3a", "3b", "4a", "4b")


def verdict(defects=(), only=None, jobs=1, decl=DECL, lower=None, long=False):
    """Run check.verdict_run (long: check.long_run) on fakesim's waveforms. Returns {check id: [kinds of its lines]} and
    the text. lower: as --lower (the caller puts check.LOWER and check.LOOSER back)."""
    sim = fakesim.FakeSim(defects)
    buf = io.StringIO()
    saved = (check.run_plan, check._STDOUT, dict(check.COUNTS))
    check.run_plan, check._STDOUT = sim, buf
    for k in check.COUNTS:
        check.COUNTS[k] = 0
    try:
        ch = check.read_choices(A)
        deck.configure(ch)
        lines = check.read_lines(TARGETS)
        if lower:
            check.lower(lines, lower)
        want = (lambda c: True) if only is None else (lambda c: c in only or c[0] in only)

        class Args(object):
            pass
        ctx = dict(a=Args(), A=A, ch=ch, lines=lines, decl=decl, cards=[], targets=TARGETS, kit="ihp-sg13g2",
                   corner={}, corner_mm={}, mm_section="ss_mismatch", vdd=1.0, jobs=jobs, want=want, only=only)
        if long:
            check.long_run(ctx)
        else:
            check.verdict_run(ctx, SEED)
    finally:
        check.run_plan, check._STDOUT = saved[0], saved[1]
        check.COUNTS.clear()
        check.COUNTS.update(saved[2])
    text = buf.getvalue()
    got = {}
    for line in text.splitlines():
        m = re.match(r"^(?:LOWER )?(PASS|FAIL|report)\s+(\w+)\s", line)
        if m:
            got.setdefault(m.group(2), []).append(m.group(1))
    return got, text


CLEAN = verdict()


class Clean(unittest.TestCase):
    def test_every_check_passes_on_clean_waveforms(self):
        got, text = CLEAN
        for c in CHECKS:
            with self.subTest(check=c):
                self.assertIn(c, got, text)
                self.assertIn("PASS", got[c], text)
                self.assertEqual(set(got[c]) - {"PASS", "report"}, set(), text)
        self.assertNotIn("FAIL", text)


def failed(defect, check_id):
    got, text = verdict([defect])
    return "FAIL" in got.get(check_id, []), text


class Defects(unittest.TestCase):
    """Each defect fails its own check. (Each method holds one check, so one cannot hide another.)"""

    def test_a_bow_fails_1c(self):
        ok, text = failed("bow", "1c")
        self.assertTrue(ok, text)

    def test_a_step_back_fails_1a(self):
        ok, text = failed("backstep", "1a")
        self.assertTrue(ok, text)

    def test_a_step_back_late_in_the_walk_fails_1a(self):
        ok, text = failed("backstep_late", "1a")
        self.assertTrue(ok, text)

    def test_edges_that_wander_fail_1b(self):
        ok, text = failed("unsettled", "1b")
        self.assertTrue(ok, text)

    def test_a_runt_in_the_walk_fails_2a(self):
        ok, text = failed("runt_walk", "2a")
        self.assertTrue(ok, text)

    def test_a_runt_in_the_steps_fails_2b(self):
        ok, text = failed("runt_steps", "2b")
        self.assertTrue(ok, text)

    def test_one_output_off_its_place_fails_3a(self):
        ok, text = failed("spacing", "3a")
        self.assertTrue(ok, text)

    def test_a_lane_clock_off_its_place_fails_3a_at_d2_and_d4(self):
        got, text = verdict(["spacing_q"])
        lines = [l for l in text.splitlines() if l.startswith("FAIL   3a") and ("D=2" in l or "D=4" in l)]
        self.assertEqual(len(lines), 2, text)

    def test_large_mismatch_fails_3b(self):
        ok, text = failed("mismatch_large", "3b")
        self.assertTrue(ok, text)

    def test_every_instance_reaches_3b_at_the_verdicts_own_call(self):
        # GF4R3, WF4b's J2: what verdict_run hands judge_spread, call by call: all six instances of a divider for q,
        # all eighteen for o at D=1
        seen = []
        saved = check.judge_spread

        def spy(vals, line, k):
            seen.append(len(vals))
            return saved(vals, line, k)
        check.judge_spread = spy
        try:
            verdict(only={"3b"})
        finally:
            check.judge_spread = saved
        n = A["gate_choices"]["mismatch_instances_per_divider"]
        self.assertEqual(sorted(seen), sorted([n, n, n, 3 * n]), seen)

    def test_a_part_run_judges_3b_only_when_asked(self):
        # GF4R5: --only 4b runs the lanes, and does not end NOT PASSED for a 3b nobody asked for
        got, text = verdict(["mismatch_large"], only={"4b"})
        self.assertNotIn("3b", got, text)
        self.assertEqual(got.get("4b"), ["PASS"], text)
        got, text = verdict(["mismatch_large"], only={"3b"})
        self.assertIn("FAIL", got.get("3b", []), text)
        self.assertNotIn("4b", got, text)

    def test_lanes_runs_that_gave_nothing_fail_by_name_and_the_rest_is_judged(self):
        # GF4R5: the lanes are three runs; the two divided ones give nothing here
        try:
            got, text = verdict(["lost_divided_lanes"], only={"3b", "4a", "4b"})
        except Exception as exc:
            self.fail("the verdict run stopped on %r" % exc)
        lost = [l for l in text.splitlines() if l.startswith("FAIL   the run lanes_1.25_mm_D")]
        self.assertEqual(len(lost), 2, text)
        self.assertEqual(len([l for l in text.splitlines() if l.startswith("PASS   3b")]), 2, text)       # q and o at D=1
        self.assertTrue(any(l.startswith("FAIL   4a") and "no lane clock at D=2 or 4 was run" in l
                            for l in text.splitlines()), text)

    def test_a_turn_or_a_steps_run_that_gave_nothing_fails_by_name_and_the_rest_is_judged(self):
        for lost, name, gone, kept in (("lost_turn", "turn_1.25", ("1a", "1b", "1c", "2a"), ("2b", "3a", "3b", "4a", "4b")),
                                       ("lost_steps", "steps_1.25", ("2b",), ("1a", "1b", "1c", "2a", "3a", "3b", "4a", "4b"))):
            with self.subTest(lost=lost):
                got, text = verdict([lost])
                fails = [l for l in text.splitlines() if l.startswith("FAIL")]
                self.assertEqual(len(fails), 1, text)
                self.assertTrue(fails[0].startswith("FAIL   the run %s gave nothing the gate can judge" % name), text)
                self.assertEqual([c for c in gone if c in got], [], text)
                self.assertEqual([c for c in kept if "PASS" not in got.get(c, [])], [], text)

    def test_a_fault_in_any_one_of_the_lanes_runs_fails_4a(self):
        # GF4R5: both lanes of a divider lose an edge (4b sees none missing), at one D alone
        for D in (1, 2, 4):
            with self.subTest(D=D):
                got, text = verdict(["lane_a_missing_D%d" % D, "lane_b_missing_D%d" % D], only={"4b", "4a"})
                fails = [l for l in text.splitlines() if l.startswith("FAIL   4a") and "under mismatch" in l]
                self.assertEqual(len(fails), 1, text)
                self.assertIn("(m%da, D=%d): q3: rising edges %.1f ps apart" % (D, D, 2 * D * 800.0), fails[0])
                self.assertEqual(got["4a"], ["PASS", "FAIL"], text)            # the steps' line, then the lanes'

    def test_an_edge_missing_or_extra_in_every_instance_fails_4a(self):
        # GF4R5: 4b, which compares two lanes, sees nothing of it
        for kind in ("o", "q"):
            for what in ("missing", "extra"):
                with self.subTest(kind=kind, what=what):
                    got, text = verdict(["every_%s_%s" % (kind, what)], only={"4a", "4b"})
                    self.assertEqual(got["4a"], ["FAIL", "FAIL"], text)
                    self.assertEqual(got["4b"], ["PASS"], text)

    def test_a_lane_clock_with_no_edge_in_its_window_fails_3a_in_words(self):
        got, text = verdict(["dead_lane_clock"], only={"3a"})
        self.assertIn("FAIL   3a  1.25 GHz, D=4: a lane clock had no edge in the lane period looked at", text.splitlines())
        self.assertEqual(got["3a"].count("FAIL"), 1, text)

    def test_a_divider_a_period_late_fails_4a(self):
        ok, text = failed("late_divider", "4a")
        self.assertTrue(ok, text)

    def test_a_lane_a_period_late_fails_4b(self):
        ok, text = failed("lane_late", "4b")
        self.assertTrue(ok, text)


class SettledIsShownByTwoEdges(unittest.TestCase):
    """GF4R5: 1b compares an output's last two edges between the settle time and the next strobe; where one edge alone
    falls there nothing is compared, and the line says at how many pairs of an output and a code two were."""

    def test_the_passing_line_counts_the_pairs_compared(self):
        line = [l for l in CLEAN[1].splitlines() if l.startswith("PASS   1b")][0]
        n, of = (int(x) for x in re.search(r": at (\d+) of (\d+) pairs of an output and a code", line).groups())
        T = 800.0
        p = check.turn_plan(1.25, A, DECL, check.draw(SEED, check.read_choices(A)))
        self.assertEqual(of, 16 * len(p.ups))
        # worked out apart from the gate: one edge a period, at the place fakesim gives it, in a window of 1.5 periods
        want = sum(2 for tn, c in p.ups for k in range(8)
                   if (0.25 * T + k * T / 8 + fakesim.DELAY + c * T / 256 - tn - 1.5 * T) % T < 0.5 * T)
        self.assertEqual(n, want, line)
        self.assertTrue(0 < n < of, line)

    def test_an_output_compared_at_no_code_fails_1b_by_name(self):
        got, text = verdict(["one_edge_a_code"], only={"1b"})
        self.assertEqual(got.get("1b"), ["FAIL"], text)
        self.assertIn("1b  1.25 GHz: nothing shows that these settled: o4, q4 had one edge alone", text)


class LongReset(unittest.TestCase):
    """GF4R5: --long's reset run (check 4), which had never been judged to its end: six releases at each end of the band."""

    def lines(self, defects):
        try:
            return verdict(defects, only={"4"}, long=True)
        except Exception as exc:
            self.fail("the long run stopped on %r" % exc)

    def test_it_is_judged_to_its_end(self):
        got, text = self.lines([])
        self.assertEqual(got.get("4"), ["PASS", "PASS"], text)
        for f in ("1.25", "1.62"):
            self.assertIn("PASS   4   %s GHz: reset released at 6 places across a period, D=2 and D=4, two lanes at codes 0 and 2: "
                          % f, text)

    def test_an_edge_missing_after_a_release_fails_it(self):
        for kind in ("o", "q"):
            with self.subTest(kind=kind):
                got, text = self.lines(["every_%s_missing" % kind])
                self.assertEqual(got.get("4"), ["FAIL", "FAIL"], text)


class ReleaseAfterTheDeclaredSettle(unittest.TestCase):
    """GF4R5's second round of mends: the steps and lanes runs released the reset at 3 periods and a drawn place, and
    --long's reset run first at 3 and a place, whatever settle the cell declares; a cell that declares up to 4 periods
    could still be settling at its first code then, and 4a judged its edges. The first release now comes after the
    declared settle (check.settled_by)."""

    S4 = dict(DECL, settle_periods=4)

    def at(self, u, defects, decl, only=frozenset(["4a", "4b"])):
        """The verdict run on fakesim's waveforms, with the steps and lanes runs released u of a period on (4b too, or
        the lanes runs are not made)."""
        real = check.draw

        def drawn(seed, ch):
            d = real(seed, ch)
            d["steps_release"] = d["lanes_release"] = u
            return d
        check.draw = drawn
        try:
            return verdict(defects, only=set(only), decl=decl)
        finally:
            check.draw = real

    def test_the_first_release_comes_after_the_declared_settle_and_the_stand_ins_where_it_was(self):
        ch = check.read_choices(A)
        first = ch["first_update_periods"]
        for settle in (0, 0.5, 1.5, 1.6, 2.5, 3.2, 3.99, 4):
            decl = dict(DECL, settle_periods=settle)
            for u in (0.0, 0.3, 0.999):
                d = dict(check.draw(SEED, ch), steps_release=u, lanes_release=u)
                for f in (1.25, 1.62):
                    T = 1000.0 / f
                    rels = [check.steps_plan(f, A, decl, d).releases[0], check.lanes_plan(f, A, decl, d, 4).releases[0],
                            check.reset_plan(f, A, decl, "x").releases[0]]
                    with self.subTest(settle=settle, u=u, f=f):
                        self.assertTrue(all(r >= (first + settle) * T for r in rels), rels)
                        if settle <= 1.5:              # the stand-in's 1.5: released where it was
                            self.assertEqual(rels[:2], [(3 + u) * T] * 2)
                            self.assertAlmostEqual(rels[2], (3.25 + 0.5 / ch["reset_positions"]) * T)

    def test_a_cell_that_meets_its_declared_settle_passes_4a_wherever_the_release_falls(self):
        for defect in ("settle_from_zero", "settle_from_update"):
            for u in (0.0, 0.2, 0.4, 0.6, 0.8, 0.99):
                with self.subTest(cell=defect, u=u):
                    got, text = self.at(u, [defect], self.S4)
                    self.assertEqual(got.get("4a"), ["PASS", "PASS"], text)

    def test_a_cell_later_than_it_declares_fails_4a(self):
        # the same cell 3 periods later than its declaration: its edges after the release are still moving
        for u in (0.0, 0.5, 0.99):
            with self.subTest(u=u):
                got, text = self.at(u, ["settle_late"], self.S4)
                self.assertEqual(got.get("4a"), ["FAIL", "FAIL"], text)
                self.assertIn("ps apart at", text)

    def test_long_s_reset_run_takes_it_too(self):
        got, text = verdict(["settle_from_update"], only={"4"}, long=True, decl=self.S4)
        self.assertEqual(got.get("4"), ["PASS", "PASS"], text)


class JudgedAfterTheJump(unittest.TestCase):
    """GF4R5's third round of mends: 2b's windows in the steps run and in --long's runt runs opened runt_pause_periods
    (2) after each positioning update, whatever settle the cell declares, so a cell that met a declared settle above 2
    could be failed for a jump it was still making. Each window now opens after the declared settle of the jump before
    it (check.after_jump); at a settle of 2 or less where it was."""

    SETTLES = (0, 0.5, 1, 1.5, 2, 2.01, 2.5, 3, 3.5, 3.99, 4)

    @staticmethod
    def jumps(plan):
        """Each window's start, and the positioning update before it (the last update before the window)."""
        times = [tn for tn, _ in plan.ups]
        return [(ta, max(x for x in times if x < ta - 1e-6)) for _, ta, _ in plan.segs]

    def test_every_window_opens_after_the_declared_settle_of_its_jump(self):
        ch = check.read_choices(A)
        pause, M = ch["runt_pause_periods"], ch["runt_offsets"]
        for S in self.SETTLES:
            decl = dict(DECL, settle_periods=S)
            for f in (1.25, 1.62):
                T = 1000.0 / f
                plans = [(check.runt_plan(f, A, decl, [1, 5], [1, 2], "x", M=m), 0.0) for m in (3, 17)]
                for u in (0.0, 0.5, 0.999):
                    d = dict(check.draw(SEED, ch), steps_strobe=u)
                    plans.append((check.steps_plan(f, A, decl, d), u * T / M))
                for p, place in plans:
                    for ta, tp in self.jumps(p):
                        with self.subTest(settle=S, f=f, plan=p.name, place=place):
                            self.assertGreaterEqual(ta - tp, S * T - 1e-6)
                            if S <= pause:                  # the stand-in's 1.5 among them: where it was
                                self.assertAlmostEqual(ta - tp, pause * T + place, places=6)

    def at(self, u, defects, decl):
        """The verdict run's 2b on fakesim's waveforms, with the strobe's first place u of a step on."""
        real = check.draw

        def drawn(seed, ch):
            d = real(seed, ch)
            d["steps_strobe"] = u
            return d
        check.draw = drawn
        try:
            return verdict(defects, only={"2b"}, decl=decl)
        finally:
            check.draw = real

    def test_a_cell_at_its_settle_passes_2b_and_one_later_fails_it(self):
        # code_at_settle: each code at its edges by the declared settle after its strobe; code_late: in effect only 3
        # periods after it (fakesim.FakeSim.code_after)
        for S in (0, 1, 1.5, 2, 2.5, 3, 3.5, 4):
            decl = dict(DECL, settle_periods=S)
            for u in (0.0, 0.5, 0.99):
                with self.subTest(settle=S, u=u):
                    got, text = self.at(u, ["code_at_settle"], decl)
                    self.assertEqual(got.get("2b"), ["PASS"], text)
                    got, text = self.at(u, ["code_late"], decl)
                    self.assertEqual(got.get("2b"), ["FAIL"], text)

    def test_long_s_runt_runs_take_it_too(self):
        inst = [("d2", 2, "a"), ("d4", 4, "a")]
        for S in (0, 1.5, 2, 2.5, 3.5, 4):
            decl = dict(DECL, settle_periods=S)
            for defect, clean in (("code_at_settle", True), ("code_late", False)):
                p = check.runt_plan(1.25, A, decl, [1, 5], [1, 2], "x", M=3, instances=inst)
                fakesim.FakeSim([defect])(p, [], decl, A, None, None, None)
                faults = check.analyse_runt(p, 1.0, A, decl)
                with self.subTest(settle=S, cell=defect):
                    self.assertEqual(faults == [], clean, faults[:3])


class SpacingWindowWhole(unittest.TestCase):
    """GF4R5's third round of mends: --long's check 3 held each code spacing_hold_periods (9) whatever settle the cell
    declares, and its window opens ceil(settle) + 1 periods after the update (D more for a lane clock): at D=4 it held
    4 - ceil(settle) periods, less than q's period at any settle above 0, and every cell that declared one failed 3a
    and 3b at D=4. Each code is now held spacing_hold_periods after its settle (check.spacing_plan)."""

    def test_each_window_holds_a_whole_lane_period_at_every_settle(self):
        ch = check.read_choices(A)
        for S in (0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5, 3.99, 4):
            decl = dict(DECL, settle_periods=S)
            for f in (1.25, 1.62):
                p = check.spacing_plan(f, A, decl, "x")
                fakesim.FakeSim(["code_at_settle"])(p, [], decl, A, None, None, None)
                sp = check.analyse_spacing(p, 1.0, A, decl)
                with self.subTest(settle=S, f=f):
                    self.assertEqual(len(sp), 4 * len(p.codes))     # q at D = 1, 2, 4 and o at D=1, at each code
                    self.assertEqual([k for k, v in sp.items() if v is None], [])
                    self.assertLess(max(v[0] for v in sp.values()), 1.0)
                    if S == 0:
                        self.assertEqual(p.hold, ch["spacing_hold_periods"])


class KitFiles(unittest.TestCase):
    """0d: a kit file changed, or gone, between the hash taken before the generator and the last line."""

    def setUp(self):
        self.saved = (dict(check.KIT_BEFORE), dict(check.COUNTS), check._STDOUT)
        self.tmp = tempfile.mkdtemp()
        self.path = os.path.join(self.tmp, "cornerX.lib")
        with open(self.path, "w") as f:
            f.write("* a kit file\n")
        check.KIT_BEFORE.clear()
        check.KIT_BEFORE[self.path] = check.sha(self.path)
        for k in check.COUNTS:
            check.COUNTS[k] = 0
        check.COUNTS["PASS"] = 1
        self.buf = check._STDOUT = io.StringIO()

    def tearDown(self):
        for d, was in zip((check.KIT_BEFORE, check.COUNTS), self.saved):
            d.clear()
            d.update(was)
        check._STDOUT = self.saved[2]
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_unchanged_it_passes(self):
        self.assertEqual(check.finish(True, 0.0), 0)
        self.assertEqual(self.buf.getvalue().splitlines()[-1], "GATE F4: PASSED")

    def test_changed_or_gone_it_fails_by_name(self):
        for what in ("changed", "gone"):
            with self.subTest(what=what):
                self.buf.seek(0)
                self.buf.truncate()
                check.COUNTS["FAIL"] = 0
                if what == "changed":
                    with open(self.path, "a") as f:
                        f.write("* a line more\n")
                else:
                    os.remove(self.path)
                self.assertEqual(check.finish(True, 0.0), 1)
                lines = self.buf.getvalue().splitlines()
                self.assertTrue(lines[0].startswith("FAIL   0d  kit files changed while the gate ran"), lines)
                self.assertTrue(lines[0].endswith(self.path), lines)
                self.assertEqual(lines[-1], "GATE F4: NOT PASSED")


class HeldLowInReset(unittest.TestCase):
    """GF4R5: the interface says that in reset every q is low. A cell that holds q low at D=1 too, and starts it within
    the periods the interface allows, passes every check. (Settle times below 1 are not tried here: fakesim's code takes
    effect half a period after its strobe. test_gate.py holds the turn's lead-in for every settle time.)"""

    def test_it_passes_every_check(self):
        for settle in (1.0, 1.5, 4.0):
            with self.subTest(settle=settle):
                got, text = verdict(["held_low_d1"], decl=dict(DECL, settle_periods=settle))
                for c in CHECKS:
                    self.assertEqual(set(got.get(c, [])) - set(["report"]), set(["PASS"]), text)


class SeveralAtOnce(unittest.TestCase):
    """GF4R5: --jobs changes how many simulator runs go at once, and nothing that is printed."""

    def test_the_text_at_four_jobs_is_the_text_at_one(self):
        self.assertEqual(verdict(jobs=4)[1], CLEAN[1])

    def test_the_runs_are_printed_in_the_order_planned(self):
        names = [l.split()[1] for l in CLEAN[1].splitlines() if l.startswith("       run ")]
        self.assertEqual(names, ["turn_1.25", "steps_1.25", "lanes_1.25_mm_D1", "lanes_1.25_mm_D2", "lanes_1.25_mm_D4"])


class Stops(unittest.TestCase):
    """WF4's F1: an output that stops, or loses a pulse, fails the check of the window it stops in."""

    def test_every_divided_output_stopping_at_the_largest_step_fails_2b(self):
        ok, text = failed("stuck_steps_all", "2b")
        self.assertTrue(ok, text)
        self.assertIn("it stopped", text)

    def test_every_divided_output_stopping_at_the_first_segment_fails_2b(self):
        ok, text = failed("stuck_steps_first_seg", "2b")
        self.assertTrue(ok, text)
        self.assertIn("it stopped", text)

    def test_one_lane_clock_stopping_in_the_last_segment_fails_2b_naming_it(self):
        ok, text = failed("stuck_steps_one", "2b")
        self.assertTrue(ok, text)
        self.assertIn("d2_q5: it stopped", text)

    def test_o3_stopping_at_the_turns_end_fails_2a_naming_it(self):
        ok, text = failed("stuck_turn_end_o3", "2a")
        self.assertTrue(ok, text)
        self.assertIn("o3: it stopped", text)

    def test_a_pulse_taken_out_in_the_steps_fails_2b(self):
        ok, text = failed("pulse_removed_steps", "2b")
        self.assertTrue(ok, text)
        self.assertIn("d4_q2", text)


class TwoLanes(unittest.TestCase):
    """WF4's F2: the two lanes are compared both ways, and their counts of edges held equal, at every D."""

    def check(self, kind, Ds):
        for lane in ("a", "b"):
            for D in Ds:
                with self.subTest(lane=lane, D=D):
                    got, text = verdict(["lane_%s_%s_D%d" % (lane, kind, D)])
                    lines = [l for l in text.splitlines() if l.startswith("FAIL   4b")]
                    self.assertTrue(lines, text)
                    self.assertIn("m%d" % D, lines[0])

    def test_each_lane_a_lane_period_late_fails_4b(self):
        self.check("late", (2, 4))

    def test_an_extra_edge_on_each_lane_fails_4b(self):
        self.check("extra", (1, 2, 4))

    def test_a_missing_edge_on_each_lane_fails_4b(self):
        self.check("missing", (1, 2, 4))


class Finite(unittest.TestCase):
    def test_a_nan_in_a_vector_fails_the_run_by_name(self):
        t = np.arange(5.0)
        w = {"v(a_o0)": np.array([0.0, 1.0, float("nan"), 1.0, 0.0])}
        with self.assertRaises(wave.WaveError) as cm:
            check.finite_vectors(["v(a_o0)"], t, w, "here")
        self.assertIn("v(a_o0)", str(cm.exception))

    def test_a_judged_figure_that_is_nan_fails_by_name(self):
        buf = io.StringIO()
        saved = check._STDOUT
        check._STDOUT = buf
        try:
            self.assertFalse(check.finite("1c  the figure", float("nan")))
            self.assertFalse(check.finite("3b  the figure", float("inf")))
            self.assertTrue(check.finite("3a  the figure", 1.0))
        finally:
            check._STDOUT = saved
        lines = buf.getvalue().splitlines()
        self.assertEqual(len(lines), 2)
        self.assertTrue(lines[0].startswith("FAIL") and "1c  the figure" in lines[0])
        self.assertTrue(lines[1].startswith("FAIL") and "3b  the figure" in lines[1])
        check.COUNTS["FAIL"] -= 2

    def test_within_is_false_for_nan(self):
        self.assertFalse(check.within(float("nan"), 4.0))


class LinesReadWhole(unittest.TestCase):
    def stop(self, lines):
        t = copy.deepcopy(TARGETS)
        t["pass_lines"]["F4"] = lines
        with self.assertRaises(check.Stop) as cm:
            check.read_lines(t)
        return str(cm.exception)

    def test_each_key_absent_is_named(self):
        for k in sorted(check.LINE_KEYS):
            with self.subTest(key=k):
                lines = dict(TARGETS["pass_lines"]["F4"])
                del lines[k]
                self.assertIn("F4.%s is absent" % k, self.stop(lines))

    def test_an_unknown_key_is_named(self):
        lines = dict(TARGETS["pass_lines"]["F4"], spacing_extra=1.0)
        self.assertIn("F4.spacing_extra is a key the gate does not know", self.stop(lines))

    # Each key's rule (check.read_lines), beside the cases below (GF4R2, WF4's F7, F8 and second table):
    #   band_ghz        two finite numbers, not bools, each above zero, low below high
    #   dividers        a non-empty list of whole numbers above zero, not bools; and exactly {1, 2, 4}
    #   nonlinearity_turn_pp, phase_spacing_ui_pp_at_each_divider   a finite number, not a bool, above zero
    #   phase_spacing_ps_pp_at_fastest_rate   objects with finite numbers line_rate_gbps and ps; one per divider; a
    #                   rate 4 f / D with f in the band; ps the spacing line at that rate to 0.01 ps (budget.py)
    #   rests_on        an object
    #   rotator_bits    a whole number, not a bool; and 8
    #   runt_pulses     a whole number, not a bool, zero or more
    #   steps           the word monotonic
    BAD = {
        "band_ghz": [[1.62, 1.25], [1.25, 1.25], [0, 1.62], [-1.25, 1.62], [1.25, float("inf")], [float("nan"), 1.62],
                     [True, 1.62], [1.25], [1.25, 1.5, 1.62], "1.25", None],
        "dividers": [[1, 2.0, 4], [1, 2, True], [], [0, 1, 2, 4], [-1, 2, 4], [1, 2], [1, 2, 8], [1, 2, 4, 8], [2, 4], "124"],
        "nonlinearity_turn_pp": [True, False, 0, 0.0, -0.0075, float("inf"), float("nan"), "0.0075", None, [0.0075]],
        "phase_spacing_ps_pp_at_fastest_rate": "built in test_fastest_rate_figures",
        "phase_spacing_ui_pp_at_each_divider": [True, False, 0, -0.02, float("inf"), float("nan"), "0.02", None],
        "rests_on": [[], "plan", None, 1],
        "rotator_bits": [8.0, True, 7, 9, 0, -8, "8", None],
        "runt_pulses": [-1, True, False, 1.0, "0", None, float("inf")],
        "steps": ["rising", "Monotonic", True, None, 1],
    }
    GOOD = {
        "band_ghz": [[1.25, 1.62], [1e-6, 1.62], [1.5, 1.62]],
        "dividers": [[1, 2, 4], [4, 2, 1]],
        "nonlinearity_turn_pp": [0.0075, 1e-12, 1, 3.0],
        "rests_on": [{}, {"x": 1}],
        "rotator_bits": [8],
        "runt_pulses": [0, 1, 3],
        "steps": ["monotonic"],
    }

    def test_each_key_of_the_wrong_shape_is_named(self):
        for k in sorted(check.LINE_KEYS):
            if k == "phase_spacing_ps_pp_at_fastest_rate":
                continue
            for v in self.BAD[k]:
                with self.subTest(key=k, value=repr(v)):
                    lines = copy.deepcopy(TARGETS["pass_lines"]["F4"])
                    lines[k] = v
                    self.assertIn("F4.%s is" % k, self.stop(lines))

    def test_each_key_at_good_values_on_the_near_side_of_its_bounds_is_read(self):
        for k, vals in sorted(self.GOOD.items()):
            for v in vals:
                with self.subTest(key=k, value=repr(v)):
                    t = copy.deepcopy(TARGETS)
                    t["pass_lines"]["F4"][k] = v
                    self.assertEqual(check.read_lines(t)[k], v)

    def test_the_spacing_line_at_good_values_is_read_and_held_to_the_figures(self):
        for ui in (0.02, 0.04, 1e-9):
            with self.subTest(ui=ui):
                t = copy.deepcopy(TARGETS)
                F = t["pass_lines"]["F4"]
                F["phase_spacing_ui_pp_at_each_divider"] = ui
                for x in F["phase_spacing_ps_pp_at_fastest_rate"].values():
                    x["ps"] = round(ui * 1000.0 / x["line_rate_gbps"], 2)
                self.assertEqual(check.read_lines(t)["phase_spacing_ui_pp_at_each_divider"], ui)
        F = copy.deepcopy(TARGETS["pass_lines"]["F4"])
        F["phase_spacing_ui_pp_at_each_divider"] = 0.04            # the figures in ps no longer agree with it
        self.assertIn("phase_spacing_ps_pp_at_fastest_rate at D=1", self.stop(F))

    def test_fastest_rate_figures(self):
        base = TARGETS["pass_lines"]["F4"]["phase_spacing_ps_pp_at_fastest_rate"]
        cases = []
        for D in ("1", "2", "4"):
            ps, rate = base[D]["ps"], base[D]["line_rate_gbps"]
            cases += [(D, "ps", ps + 0.01, "the two differ"), (D, "ps", ps - 0.01, "the two differ"),
                      (D, "ps", True, "is {"), (D, "ps", float("nan"), "is {"), (D, "ps", "3.33", "is {"),
                      (D, "line_rate_gbps", 0.0, "no frequency of the band"), (D, "line_rate_gbps", -rate, "no frequency"),
                      (D, "line_rate_gbps", 4 * 1.62 / int(D) * 1.01, "no frequency of the band"),
                      (D, "line_rate_gbps", 4 * 1.25 / int(D) * 0.99, "no frequency of the band"),
                      (D, "line_rate_gbps", True, "is {"), (D, "line_rate_gbps", float("inf"), "is {")]
        for D, field, v, words in cases:
            with self.subTest(D=D, field=field, value=repr(v)):
                lines = copy.deepcopy(TARGETS["pass_lines"]["F4"])
                lines["phase_spacing_ps_pp_at_fastest_rate"][D][field] = v
                msg = self.stop(lines)
                self.assertIn("F4.phase_spacing_ps_pp_at_fastest_rate", msg)
                self.assertIn(words, msg)
        for D in ("1", "2", "4"):                  # ps on the near side of 0.005 from the line is read
            for d in (0.004, -0.004):
                with self.subTest(D=D, off=d):
                    t = copy.deepcopy(TARGETS)
                    t["pass_lines"]["F4"]["phase_spacing_ps_pp_at_fastest_rate"][D]["ps"] += d
                    check.read_lines(t)
        for change in ("drop", "extra"):
            with self.subTest(change=change):
                lines = copy.deepcopy(TARGETS["pass_lines"]["F4"])
                fr = lines["phase_spacing_ps_pp_at_fastest_rate"]
                if change == "drop":
                    del fr["4"]
                else:
                    fr["8"] = {"line_rate_gbps": 0.75, "ps": 26.67}
                self.assertIn("names dividers", self.stop(lines))

    def test_the_file_as_it_is_is_read(self):
        self.assertEqual(sorted(check.read_lines(TARGETS)), sorted(check.LINE_KEYS))

    def test_each_choice_absent_is_named(self):
        for k in check.CHOICES:
            with self.subTest(choice=k):
                a = copy.deepcopy(A)
                del a["gate_choices"][k]
                try:
                    check.read_choices(a)
                    msg = "nothing: the choices were read"
                except Exception as exc:      # a KeyError is a failure of this test, not an error
                    msg = "%s: %s" % (type(exc).__name__, exc)
                self.assertTrue(msg.startswith("Stop: "), msg)
                self.assertIn("gate_choices.%s is absent" % k, msg)


class ChoicesReadWhole(unittest.TestCase):
    """Each choice held to its kind and its range (check.CHOICE_RULES), both sides of each end, before anything runs
    (GF4R2, WF4's F6). The cases come from the rules themselves, so a rule's end and its cases cannot drift apart."""

    def fault(self, k, v):
        return check.choice_fault(k, v)

    def test_each_choice_of_the_wrong_kind_is_named(self):
        for k, (kind, lo, hi, why) in sorted(check.CHOICE_RULES.items()):
            if kind in ("num", "int"):
                bad = [True, False, "1", None, float("nan"), float("inf"), float("-inf"), [1]]
                if kind == "int":
                    bad += [1.5, 2.0]
            elif kind in ("nums", "ints"):
                bad = [[], [True], ["1"], [float("nan")], [float("inf")], 1, None]
            else:
                bad = [None, 1, True, "x"]
            for v in bad:
                with self.subTest(choice=k, value=repr(v)):
                    self.assertTrue(self.fault(k, v))
                    a = copy.deepcopy(A)
                    a["gate_choices"][k] = v
                    with self.assertRaises(check.Stop) as cm:
                        check.read_choices(a)
                    self.assertIn("gate_choices.%s:" % k, str(cm.exception))

    def test_each_end_of_each_range_on_both_sides(self):
        for k, (kind, lo, hi, why) in sorted(check.CHOICE_RULES.items()):
            if not lo:
                continue
            step = 1 if kind in ("int", "ints") else None
            a, b = float(lo[1:]), float(hi[:-1])
            for end, x, closed, words in ((a, a, lo[0] == "[", why[0]), (b, b, hi[-1] == "]", why[1])):
                eps = step or max(abs(x) * 1e-6, 1e-9)
                inside = x + eps if end == a else x - eps
                outside = x - eps if end == a else x + eps
                cases = [(inside, True), (outside, False), (x, closed)]
                for v, ok in cases:
                    v = int(v) if step else float(v)
                    if kind == "load":
                        val = {"value": v}
                    elif kind in ("nums", "ints"):
                        val = [v]
                    elif kind == "levels":
                        val = None
                    else:
                        val = v
                    if val is None:
                        continue
                    with self.subTest(choice=k, value=repr(val), accepted=ok):
                        got = self.fault(k, val)
                        if ok:
                            self.assertIsNone(got)
                        else:
                            self.assertTrue(got)
                            self.assertIn(words, got)

    def test_levels_shapes(self):
        for v, ok in (([0.3, 0.5, 0.7], True), ([0.0001, 0.5, 0.9999], True), ([0.0, 0.5, 0.7], False), ([0.3, 0.5, 1.0], False),
                      ([0.5, 0.3, 0.7], False), ([0.3, 0.5], False), ([0.3, True, 0.7], False), ([0.3, float("nan"), 0.7], False)):
            with self.subTest(value=v):
                self.assertEqual(self.fault("levels_of_supply", v) is None, ok)

    def test_equal_levels_are_refused(self):
        # GF4R3, WF4b's R2: the rule is v0 < v1 < v2 strictly, inside (0, 1)
        for v, ok in (([0.3, 0.3, 0.7], False), ([0.3, 0.7, 0.7], False), ([0.5, 0.5, 0.5], False),
                      ([0.3, 0.30001, 0.7], True), ([0.3, 0.69999, 0.7], True)):
            with self.subTest(value=v):
                self.assertEqual(self.fault("levels_of_supply", v) is None, ok)

    # GF4R3, WF4b's R4 and R5: each range's ends typed here as numbers, not built from CHOICE_RULES, so that a range
    # widened or narrowed in the table fails here. "[" and "]" take the end, "(" and ")" do not.
    ENDS = {
        "code_hold_share": "(0, 1)", "code_setup_share": "[0, 1)", "first_update_periods": "[1, 200]",
        "generator_timeout_s": "[1, 3600]", "interval_tolerance_share": "(0, 0.125)", "ladder_boundaries": "[0, 7]",
        "ladder_steps": "[1, 255]", "lanes_offset_codes": "[1, 255]", "lanes_tolerance_share_of_spacing": "(0, 0.5]",
        "lead_in_periods": "[1, 200]", "least_load_ff": "(0, 1000]", "levels_of_supply": "(0, 1)",
        "linearity_parts": "[1, 256]", "linearity_window_periods": "(0, 200]", "long_frequencies_ghz": "(0, 10]",
        "max_step_ps": "(0, 10]", "mismatch_instances_per_divider": "[2, 16]", "mismatch_seeds_long": "[2, 1000]",
        "mismatch_sigmas": "[3, 6]", "parallel_runs": "[1, 16]", "release_offset_periods": "[0, 200]",
        "report_frequencies_ghz": "(0, 10]", "reset_all_up_by_lane_periods": "(0, 8]", "reset_code": "[0, 255]",
        "reset_hold_periods": "[1, 200]", "reset_lane_offset_codes": "[1, 255]", "reset_latency_periods_max": "(0, 64]",
        "reset_level_look_before_release_periods": "(0, 1]", "reset_order_tolerance_share_of_spacing": "(0, 0.5]",
        "reset_positions": "[1, 64]", "reset_quiet_after_assert_periods": "[0, 200]", "reset_run_periods": "[1, 200]",
        "run_timeout_s": "[60, 172800]", "runt_lead_in_periods": "[1, 200]", "runt_offsets": "[1, 256]",
        "runt_offsets_long": "[1, 256]", "runt_pause_periods": "[0, 200]", "runt_share_of_period": "(0, 0.5)",
        "runt_tail_periods": "[1, 200]", "settled_share_of_step": "(0, 1]", "size_grid_pm": "(0, 1000]",
        "slower_profile_factor": "(1, 3]", "spacing_codes": "[0, 255]",
        "spacing_hold_periods": "[1, 200]", "spacing_lead_in_periods": "[1, 200]", "steps_reset_hold_periods": "[1, 200]",
        "stimulus_edge_ps": "(0, 50]", "strobe_high_share": "(0, 1)", "threads_per_run": "[1, 64]",
        "turn_bins": "[1, 256]", "turn_lead_in_periods": "[1, 200]", "turn_release_periods": "(0, 200]",
        "verdict_frequency_ghz": "(0, 10]", "walk_half_codes": "[1, 16]",
    }

    def test_the_table_has_the_ranges_typed_here(self):
        got = dict((k, "%s, %s" % (lo, hi)) for k, (kind, lo, hi, why) in check.CHOICE_RULES.items() if lo)
        self.assertEqual(got, self.ENDS)

    def test_each_typed_end_on_both_sides(self):
        for k, rng in sorted(self.ENDS.items()):
            kind = check.CHOICE_RULES[k][0]
            if kind == "levels":
                continue                    # test_levels_shapes and test_equal_levels_are_refused hold it
            lo, hi = rng.split(", ")
            a, b = float(lo[1:]), float(hi[:-1])
            whole = kind in ("int", "ints")
            for x, closed, inward in ((a, lo[0] == "[", 1), (b, hi[-1] == "]", -1)):
                eps = 1 if whole else max(abs(x) * 1e-6, 1e-9)
                for v, ok in ((x + inward * eps, True), (x - inward * eps, False), (x, closed)):
                    v = int(round(v)) if whole else float(v)
                    val = {"value": v} if kind == "load" else ([v] if kind in ("nums", "ints") else v)
                    with self.subTest(choice=k, value=repr(val), accepted=ok):
                        self.assertEqual(self.fault(k, val) is None, ok)

    def test_each_rule_between_two_choices_on_both_sides(self):
        # GF4R3, WF4b's W6: each pair refused at reading by a line naming both keys, never on the unexpected-error line
        # GF4R3, WF4b's W6; GF4R4, WF4c's F6: every rule at its edge, and a hair past it moving each key in turn.
        # Each case: the change, whether it is taken, and the keys the refusal must name.
        S, H, E = "code_setup_share", "code_hold_share", "stimulus_edge_ps"
        cases = [({"strobe_high_share": 0.5, "code_hold_share": 0.5}, True, ()),
                 ({"strobe_high_share": 0.51, "code_hold_share": 0.5}, False, ("strobe_high_share", "code_hold_share")),
                 ({"strobe_high_share": 0.5, "code_hold_share": 0.49}, False, ("strobe_high_share", "code_hold_share")),
                 ({"strobe_high_share": 0.75, "code_hold_share": 0.5}, False, ("strobe_high_share", "code_hold_share")),
                 ({"first_update_periods": 4, "turn_lead_in_periods": 4}, True, ()),
                 ({"first_update_periods": 4.01, "turn_lead_in_periods": 4}, False, ("first_update_periods", "turn_lead_in_periods")),
                 ({"first_update_periods": 4, "turn_lead_in_periods": 3.99, "turn_release_periods": 1}, False,
                  ("first_update_periods", "turn_lead_in_periods")),
                 ({"first_update_periods": 1.5, "turn_lead_in_periods": 1}, False, ("first_update_periods", "turn_lead_in_periods")),
                 ({"first_update_periods": 5, "turn_lead_in_periods": 4}, False, ("first_update_periods", "turn_lead_in_periods")),
                 ({"reset_quiet_after_assert_periods": 2, "steps_reset_hold_periods": 3}, True, ()),
                 ({"reset_quiet_after_assert_periods": 2.01, "steps_reset_hold_periods": 3}, False,
                  ("reset_quiet_after_assert_periods", "steps_reset_hold_periods")),
                 ({"reset_quiet_after_assert_periods": 2, "steps_reset_hold_periods": 2.99}, False,
                  ("reset_quiet_after_assert_periods", "steps_reset_hold_periods")),
                 ({"reset_quiet_after_assert_periods": 5, "steps_reset_hold_periods": 3}, False,
                  ("reset_quiet_after_assert_periods", "steps_reset_hold_periods")),
                 ({"turn_release_periods": 3, "turn_lead_in_periods": 4}, True, ()),
                 ({"turn_release_periods": 3.01, "turn_lead_in_periods": 4}, False, ("turn_release_periods", "turn_lead_in_periods")),
                 ({"turn_release_periods": 3, "turn_lead_in_periods": 3.99}, False, ("turn_release_periods", "turn_lead_in_periods")),
                 ({"turn_release_periods": 30, "turn_lead_in_periods": 4}, False, ("turn_release_periods", "turn_lead_in_periods")),
                 # code_setup_share + code_hold_share < 1, with the edge small enough for the rule of three below
                 ({S: 0.25, H: 0.7499, E: 0.001}, True, ()),
                 ({S: 0.25, H: 0.75, E: 0.001}, False, (S, H)),
                 ({S: 0.2502, H: 0.7499, E: 0.001}, False, (S, H)),
                 ({S: 0.9, H: 0.9}, False, (S, H)),
                 # the rule of three: (1 - s - h) x 617.28 >= 8 e, and (0.75 - s) x 617.28 >= 8 e
                 ({S: 0.25, H: 0.5, E: 19.29}, True, ()),
                 ({S: 0.25, H: 0.5, E: 19.30}, False, (S, H, E)),
                 ({S: 0.25, H: 0.5005, E: 19.29}, False, (S, H, E)),
                 ({S: 0.7, H: 0.01, "strobe_high_share": 0.01, E: 3.85}, True, ()),
                 ({S: 0.7, H: 0.01, "strobe_high_share": 0.01, E: 3.86}, False, (S, H, E)),
                 ({S: 0.7002, H: 0.01, "strobe_high_share": 0.01, E: 3.85}, False, (S, H, E)),
                 # --long's reset run
                 ({"reset_quiet_after_assert_periods": 2, "reset_hold_periods": 3, "steps_reset_hold_periods": 10}, True, ()),
                 ({"reset_quiet_after_assert_periods": 2.01, "reset_hold_periods": 3, "steps_reset_hold_periods": 10}, False,
                  ("reset_quiet_after_assert_periods", "reset_hold_periods")),
                 ({"reset_quiet_after_assert_periods": 2, "reset_hold_periods": 2.99, "steps_reset_hold_periods": 10}, False,
                  ("reset_quiet_after_assert_periods", "reset_hold_periods")),
                 ({"reset_quiet_after_assert_periods": 150, "reset_hold_periods": 1, "steps_reset_hold_periods": 200}, False,
                  ("reset_quiet_after_assert_periods", "reset_hold_periods")),
                 # --long's runt and spacing runs
                 ({"release_offset_periods": 7, "runt_lead_in_periods": 8, "spacing_lead_in_periods": 8}, True, ()),
                 ({"release_offset_periods": 7.01, "runt_lead_in_periods": 8, "spacing_lead_in_periods": 9}, False,
                  ("release_offset_periods", "runt_lead_in_periods")),
                 ({"release_offset_periods": 7, "runt_lead_in_periods": 7.99, "spacing_lead_in_periods": 9}, False,
                  ("release_offset_periods", "runt_lead_in_periods")),
                 ({"release_offset_periods": 7.01, "runt_lead_in_periods": 9, "spacing_lead_in_periods": 8}, False,
                  ("release_offset_periods", "spacing_lead_in_periods")),
                 ({"release_offset_periods": 7, "runt_lead_in_periods": 9, "spacing_lead_in_periods": 7.99}, False,
                  ("release_offset_periods", "spacing_lead_in_periods")),
                 ({"release_offset_periods": 200, "runt_lead_in_periods": 1}, False, ("release_offset_periods", "runt_lead_in_periods")),
                 # --long's reset run after each release
                 ({"reset_latency_periods_max": 4, "reset_run_periods": 5}, True, ()),
                 ({"reset_latency_periods_max": 4.01, "reset_run_periods": 5}, False, ("reset_latency_periods_max", "reset_run_periods")),
                 ({"reset_latency_periods_max": 4, "reset_run_periods": 4}, False, ("reset_latency_periods_max", "reset_run_periods")),
                 ({"reset_latency_periods_max": 8, "reset_run_periods": 1}, False, ("reset_latency_periods_max", "reset_run_periods")),
                 # --long's first updates (the turn's lead-in set long, so the turn's own rule is not the one)
                 ({"first_update_periods": 6, "lead_in_periods": 6, "turn_lead_in_periods": 10}, True, ()),
                 ({"first_update_periods": 6.01, "lead_in_periods": 6, "turn_lead_in_periods": 10}, False,
                  ("first_update_periods", "lead_in_periods")),
                 ({"first_update_periods": 6, "lead_in_periods": 5.99, "turn_lead_in_periods": 10}, False,
                  ("first_update_periods", "lead_in_periods")),
                 ({"first_update_periods": 8, "lead_in_periods": 9, "runt_lead_in_periods": 8,
                   "spacing_lead_in_periods": 8, "turn_lead_in_periods": 10}, True, ()),
                 ({"first_update_periods": 8, "lead_in_periods": 9, "runt_lead_in_periods": 7.99,
                   "spacing_lead_in_periods": 9, "turn_lead_in_periods": 10}, False, ("first_update_periods", "runt_lead_in_periods")),
                 ({"first_update_periods": 8.01, "lead_in_periods": 9, "runt_lead_in_periods": 8,
                   "spacing_lead_in_periods": 9, "turn_lead_in_periods": 10}, False, ("first_update_periods", "runt_lead_in_periods")),
                 ({"first_update_periods": 8, "lead_in_periods": 9, "runt_lead_in_periods": 9,
                   "spacing_lead_in_periods": 7.99, "turn_lead_in_periods": 10}, False, ("first_update_periods", "spacing_lead_in_periods")),
                 ({"first_update_periods": 8.01, "lead_in_periods": 9, "runt_lead_in_periods": 9,
                   "spacing_lead_in_periods": 8, "turn_lead_in_periods": 10}, False, ("first_update_periods", "spacing_lead_in_periods"))]
        for change, ok, keys in cases:
            with self.subTest(change=change):
                a = copy.deepcopy(A)
                a["gate_choices"].update(change)
                try:
                    check.read_choices(a)
                    msg = None
                except Exception as exc:
                    msg = "%s: %s" % (type(exc).__name__, exc)
                if ok:
                    self.assertIsNone(msg)
                else:
                    self.assertTrue(msg and msg.startswith("Stop: "), msg)
                    for key in keys:
                        self.assertIn(key, msg)

    def test_shapes_of_order_groups_and_files(self):
        cases = [("bit_change_order", [3, 7, 0, 5, 1, 6, 2, 4], True), ("bit_change_order", list(range(7)), False),
                 ("bit_change_order", [0, 0, 1, 2, 3, 4, 5, 6], False), ("bit_change_order", [0, 1, 2, 3, 4, 5, 6, True], False),
                 ("runt_boundary_groups", [[0, 1], [7]], True), ("runt_boundary_groups", [[0, 8]], False),
                 ("runt_boundary_groups", [[]], False), ("runt_boundary_groups", [], False), ("runt_boundary_groups", [[-1]], False),
                 ("profile_default", "profiles/ihp-sg13g2.json", True), ("profile_default", "profiles/absent.json", False),
                 ("profile_default", "ihp-sg13g2.json", False), ("profile_default", "../profiles/ihp-sg13g2.json", False),
                 ("profile_default", "profiles/../gates/parcels.json", False), ("profile_default", "authority.json", False)]
        for k, v, ok in cases:
            with self.subTest(choice=k, value=v):
                self.assertEqual(self.fault(k, v) is None, ok)

    def test_turn_bins_must_divide_256_and_instances_be_even(self):
        for k, v, words in (("turn_bins", 3, "divide the 256 codes"), ("turn_bins", 255, "divide the 256 codes"),
                            ("mismatch_instances_per_divider", 3, "must be even")):
            with self.subTest(choice=k, value=v):
                a = copy.deepcopy(A)
                a["gate_choices"][k] = v
                with self.assertRaises(check.Stop) as cm:
                    check.read_choices(a)
                self.assertIn(words, str(cm.exception))
        for k, v in (("turn_bins", 1), ("turn_bins", 256), ("turn_bins", 32), ("mismatch_instances_per_divider", 6)):
            with self.subTest(choice=k, value=v):
                a = copy.deepcopy(A)
                a["gate_choices"][k] = v
                check.read_choices(a)

    def test_the_file_as_it_is_is_read(self):
        self.assertIs(check.read_choices(A), A["gate_choices"])

    def test_every_choice_is_read_by_the_code(self):
        with io.open(os.path.join(GATE, "check.py"), encoding="utf-8") as f:
            text = f.read()
        with io.open(os.path.join(GATE, "deck.py"), encoding="utf-8") as f:
            text_deck = f.read()
        body = text[:text.index("CHOICE_RULES = {")] + text[text.index("CHOICES = tuple("):]
        for k in check.CHOICES:
            with self.subTest(choice=k):
                self.assertTrue(re.search(r"\[\"%s\"\]|\"%s\"\)|\(\"%s\"," % (k, k, k), body + text_deck) or
                                re.search(r"\"%s\"" % k, text_deck), k)

    def test_a_value_of_1e9_for_the_reset_latency_is_refused_before_anything_runs(self):
        a = copy.deepcopy(A)
        a["gate_choices"]["reset_latency_periods_max"] = 1e9
        with self.assertRaises(check.Stop) as cm:
            check.read_choices(a)
        self.assertIn("reset_latency_periods_max", str(cm.exception))


class Children(unittest.TestCase):
    def test_the_generator_is_started_with_I_and_B(self):
        seen = []

        # pid 0 would make the gate's os.killpg(0, ...) end the test's own process group (it did, in the image, on
        # 2026-12-10: the whole run of the tests and env/run with it); the group kill is stubbed and its target checked
        class P(object):
            returncode, pid = 1, 4194301

            def __init__(self, cmd, **kw):
                seen.append(cmd)

            def communicate(self, timeout=None):
                return b"", b""

            def wait(self, timeout=None):
                return self.returncode

            def poll(self):
                return 0

        killed = []
        saved = check.subprocess.Popen, getattr(check.os, "killpg", None)
        check.subprocess.Popen = P
        check.os.killpg = lambda pid, sig: killed.append(pid)
        try:
            with self.assertRaises(deck.Refused):
                check.generate("gen.py", b"{}", "t", 5)
        finally:
            check.subprocess.Popen = saved[0]
            if saved[1] is None:
                del check.os.killpg
            else:
                check.os.killpg = saved[1]
        self.assertEqual(seen[0][1:3], ["-I", "-B"])
        self.assertTrue(all(x == P.pid for x in killed), killed)

    def test_every_python_child_in_the_tests_and_harness_carries_I_and_B(self):
        for name in ("test_rule.py", "breaks.py", "test_gate.py"):
            with io.open(os.path.join(HERE, name), encoding="utf-8") as f:
                text = f.read()
            for m in re.finditer(r"\[sys\.executable([^\]]*)", text):
                with self.subTest(file=name, at=m.start()):
                    self.assertTrue(m.group(1).startswith(', "-I", "-B"'), m.group(0))


class Unexpected(unittest.TestCase):
    def test_an_error_the_gate_does_not_expect_ends_on_its_fail_line(self):
        buf = io.StringIO()
        saved = (check.main, check._STDOUT, dict(check.COUNTS), sys.stderr)

        def boom(argv):
            raise ZeroDivisionError("a\nPASS   1c  forged\x1b[0m" + "x" * 5000)
        check.main, check._STDOUT = boom, buf
        try:
            rc = check.entry([])
        finally:
            check.main, check._STDOUT, sys.stderr = saved[0], saved[1], saved[3]
            check.COUNTS.clear()
            check.COUNTS.update(saved[2])
        lines = buf.getvalue().splitlines()
        self.assertEqual(lines[-1], "GATE F4: NOT PASSED")
        self.assertTrue(lines[-2].startswith("FAIL   the gate stopped on an error it does not expect: ZeroDivisionError"))
        self.assertNotIn("Traceback", buf.getvalue())
        self.assertFalse(any(l.startswith("PASS") for l in lines))
        self.assertLess(len(lines[-2]), check.ERROR_SHOWN + 200)
        self.assertEqual(rc, 1)


class Lower(unittest.TestCase):
    """--lower: a looser line shows the pass branch; every line says LOWER and no line is a verdict."""

    def setUp(self):
        self.saved = (check._STDOUT, list(check.LOWER), dict(check.COUNTS), dict(check.LOOSER))
        self.buf = io.StringIO()
        check._STDOUT = self.buf
        del check.LOWER[:]
        check.LOOSER.clear()

    def tearDown(self):
        check._STDOUT = self.saved[0]
        check.LOWER[:] = self.saved[1]
        check.LOOSER.clear()
        check.LOOSER.update(self.saved[3])
        check.COUNTS.clear()
        check.COUNTS.update(self.saved[2])

    def test_only_a_looser_value_of_a_lowerable_line_is_taken(self):
        for spec in ("phase_spacing_ui_pp_at_each_divider=0.02", "phase_spacing_ui_pp_at_each_divider=0.01",
                     "nonlinearity_turn_pp=nan", "runt_pulses=3", "steps=1", "nonlinearity_turn_pp=x",
                     "nonlinearity_turn_pp=inf", "phase_spacing_ui_pp_at_each_divider=inf", "nonlinearity_turn_pp=-inf",
                     "nonlinearity_turn_pp=0.0075", "nonlinearity_turn_pp=0.0074", "phase_spacing_ui_pp_at_each_divider=-0.02",
                     "phase_spacing_ui_pp_at_each_divider=0.05x", "rotator_bits=9"):
            with self.subTest(spec=spec):
                lines = check.read_lines(TARGETS)
                with self.assertRaises(check.Stop):
                    check.lower(lines, spec)
                del check.LOWER[:]

    def test_lower_never_changes_the_targets_read(self):
        # its own copy of the targets, read from the file, so that no other test's state can make it err
        with io.open(os.path.join(ROOT, "spec", "targets.json"), encoding="utf-8") as f:
            t = json.load(f)
        before = copy.deepcopy(t["pass_lines"]["F4"])
        try:
            lines = check.read_lines(t)
            check.lower(lines, "phase_spacing_ui_pp_at_each_divider=0.05")
        except Exception as exc:
            self.fail("read_lines or lower stopped: %r" % exc)
        finally:
            del check.LOWER[:]
        self.assertEqual(t["pass_lines"]["F4"], before)

    def test_a_looser_finite_value_is_taken(self):
        for spec in ("nonlinearity_turn_pp=0.0076", "phase_spacing_ui_pp_at_each_divider=0.0201",
                     "phase_spacing_ui_pp_at_each_divider=1e6"):
            with self.subTest(spec=spec):
                lines = check.read_lines(TARGETS)
                check.lower(lines, spec)
                k, v = spec.split("=")
                self.assertEqual(lines[k], float(v))
                del check.LOWER[:]

    PASS_COMMAND = ["--work", "cells/rotator/gate/stubs/ideal_standin.py", "--ideal-standin", "--seed", "1", "--jobs", "4",
                    "--lower", "phase_spacing_ui_pp_at_each_divider=0.1"]

    def pass_control(self, argv):
        """check.is_pass_control on a command line, read as main reads it."""
        import argparse
        ap = argparse.ArgumentParser()
        ap.add_argument("--work", default="cells/rotator/generate.py")
        for k in ("--profile", "--only", "--lower", "--seed", "--jobs"):
            ap.add_argument(k)
        for k in ("--long", "--ideal-standin"):
            ap.add_argument(k, action="store_true")
        return check.is_pass_control(ap.parse_args(argv))

    def test_the_control_that_must_pass_is_one_command_and_no_other(self):
        # GF4R5: each member of the rule alone, on the command gates/run is given
        C = self.PASS_COMMAND
        self.assertTrue(self.pass_control(C))
        without = lambda k, n: C[:C.index(k)] + C[C.index(k) + n:]
        for what, argv in (("no --lower", without("--lower", 2)), ("no --ideal-standin", without("--ideal-standin", 1)),
                           ("a part run", C + ["--only", "0"]), ("--long", C + ["--long"]),
                           ("another profile", C + ["--profile", "profiles/ihp-sg13g2.json"]),
                           ("another stub", C + ["--work", "cells/rotator/gate/stubs/fail_edge_jumps.py"]),
                           ("the parcel's work", C + ["--work", "cells/rotator/generate.py"]),
                           ("a work of the stand-in's name elsewhere", C + ["--work", "cells/rotator/ideal_standin.py"]),
                           ("the same, beside the gate", C + ["--work", "cells/rotator/gate/ideal_standin.py"]),
                           ("no --work", without("--work", 2))):
            with self.subTest(what=what):
                self.assertFalse(self.pass_control(argv))
        self.assertTrue(self.pass_control(C + ["--seed", "2"]))

    def finished(self, kinds):
        for k in check.COUNTS:
            check.COUNTS[k] = 0
        check.lower(check.read_lines(TARGETS), "phase_spacing_ui_pp_at_each_divider=0.05")
        for k in kinds:
            check.say(k, "3a  something")
        rc = check.finish(False, 0.0)
        return rc, self.buf.getvalue().splitlines()

    def test_the_control_that_must_pass_ends_on_the_passing_line_alone(self):
        saved = list(check.PASS_CONTROL)
        try:
            for kinds, last, code in ((["PASS"], "GATE F4: PASSED", 0), (["PASS", "FAIL"], "GATE F4: NOT PASSED", 1),
                                      ([], "GATE F4: NOT PASSED", 1)):
                with self.subTest(kinds=kinds):
                    self.buf.seek(0)
                    self.buf.truncate()
                    del check.LOWER[:]
                    check.PASS_CONTROL[:] = [True]
                    rc, text = self.finished(kinds)
                    self.assertEqual((rc, text[-1]), (code, last), text)
                    self.assertTrue(all(l.startswith("LOWER ") for l in text[:-1]), text)      # no block: see StandinBlock
        finally:
            check.PASS_CONTROL[:] = saved

    def test_every_line_says_lower_and_none_is_a_verdict(self):
        lines = check.read_lines(TARGETS)
        check.lower(lines, "phase_spacing_ui_pp_at_each_divider=0.05")
        self.assertEqual(lines["phase_spacing_ui_pp_at_each_divider"], 0.05)
        for k in check.COUNTS:
            check.COUNTS[k] = 0
        check.say("PASS", "3a  something")
        rc = check.finish(True, 0.0)
        text = self.buf.getvalue().splitlines()
        self.assertTrue(text and all(l.startswith("LOWER ") for l in text), text)
        self.assertFalse(any(l.startswith("GATE F4") for l in text), text)
        self.assertEqual(rc, 2)


class StandinBlock(unittest.TestCase):
    """GF4R5, 2026-12-21: the stand-in's warning at each ending of the gate, and what the block above the last line of
    the control that must pass says of the pass lines, from the run's own figures (test_rule.py TheStandinsWarning
    runs the gate whole)."""

    LISTS = (check.LOWER, check.PASS_CONTROL, check.STANDIN, check.WARNED, check.JUDGED)

    def setUp(self):
        self.saved = ([list(x) for x in self.LISTS], dict(check.LOOSER), dict(check.COUNTS), check._STDOUT, check.main, sys.stderr)
        self.fresh()

    def fresh(self):
        for x in self.LISTS:
            del x[:]
        check.LOOSER.clear()
        for k in check.COUNTS:
            check.COUNTS[k] = 0
        self.buf = check._STDOUT = io.StringIO()

    def tearDown(self):
        for x, was in zip(self.LISTS, self.saved[0]):
            x[:] = was
        check.LOOSER.clear()
        check.LOOSER.update(self.saved[1])
        check.COUNTS.clear()
        check.COUNTS.update(self.saved[2])
        check._STDOUT, check.main, sys.stderr = self.saved[3:]

    LOW = "phase_spacing_ui_pp_at_each_divider=0.15"
    # what it is, --lower, the control that must pass, what is said, finish()'s give_verdict and long_run, the code, the last line
    ENDINGS = (("the control that must pass", LOW, True, ("PASS",), (False, False), 0, "GATE F4: PASSED"),
               ("the control that must pass, failed", LOW, True, ("PASS", "FAIL"), (False, False), 1, "GATE F4: NOT PASSED"),
               ("a looser line", LOW, False, ("PASS",), (False, False), 2, None),
               ("a looser line, failed", LOW, False, ("FAIL",), (False, False), 1, None),
               ("a part run", None, False, ("PASS",), (False, False), 2, "(a part run: no verdict)"),
               ("a part run that fails", None, False, ("PASS", "FAIL"), (False, False), 1, "GATE F4: NOT PASSED"),
               ("the long run", None, False, ("PASS",), (False, True), 2, "(the long run: no verdict of its own)"),
               ("the long run, failed", None, False, ("FAIL",), (False, True), 1, "GATE F4: NOT PASSED"),
               ("a whole run", None, False, ("PASS",), (True, False), 0, "GATE F4: PASSED"),
               ("a whole run that fails", None, False, ("PASS", "FAIL"), (True, False), 1, "GATE F4: NOT PASSED"))

    def ending(self, standin, low, control, kinds, how):
        self.fresh()
        check.STANDIN[:] = [True] if standin else []
        check.PASS_CONTROL[:] = [True] if control else []
        if low:
            check.lower(check.read_lines(TARGETS), low)
        for k in kinds:
            check.say(k, "3a  something")
        rc = check.finish(how[0], 0.0, long_run=how[1])
        return rc, self.buf.getvalue()

    def test_every_ending_has_the_block_first_and_above_its_last_line(self):
        for what, low, control, kinds, how, code, last in self.ENDINGS:
            with self.subTest(ending=what):
                rc, text = self.ending(True, low, control, kinds, how)
                first, between, second, end = two_blocks(self, text)
                self.assertEqual(rc, code, text)
                self.assertTrue(end == last if last else end.startswith("LOWER (at LOWER lines, not the pass lines: "), text)
                told = [l for l in first if "0.15" in l and "0.02" in l]
                self.assertEqual(len(told), 1 if low else 0, text)
                self.assertEqual([l for l in second if "0.15" in l and "0.02" in l], told, text)
                # what is said of the last line and of the pass lines: in the control that must pass, above its last line
                own = [l for l in second if "no verdict on any circuit" in l or "at the pass lines" in l]
                self.assertEqual(len(own), 2 if control else 0, text)
                self.assertFalse([l for l in first if "no verdict on any circuit" in l or "at the pass lines" in l], text)

    def test_no_ending_has_it_without_the_option(self):
        for what, low, control, kinds, how, code, last in self.ENDINGS:
            with self.subTest(ending=what):
                rc, text = self.ending(False, low, control, kinds, how)
                self.assertEqual(rc, code)
                self.assertNotIn(MARK, text)
                self.assertNotIn("***", text)

    def left(self, exc, argv):
        self.fresh()

        def main(argv):
            raise exc
        check.main = main
        rc = check.entry(argv)
        return rc, self.buf.getvalue()

    def test_an_exit_with_a_text_or_an_error_has_it_even_as_the_first_thing_printed(self):
        for exc, code, last in ((SystemExit("a text"), 3, "the gate stopped: a text"), (SystemExit(2), 2, None),
                                (ZeroDivisionError("x"), 1, "GATE F4: NOT PASSED")):
            with self.subTest(exc=repr(exc)):
                rc, text = self.left(exc, ["--ideal-standin"])
                self.assertEqual(two_blocks(self, text)[3], last or "(the command line was refused: nothing was run)", text)
                self.assertEqual(rc, code)
                rc, text = self.left(exc, [])
                self.assertNotIn(MARK, text)
                self.assertEqual(rc, code)
        rc, text = self.left(SystemExit(0), ["--ideal-standin", "--help"])
        self.assertEqual((rc, text), (0, ""))                      # --help runs nothing and says nothing of the gate's

    def test_the_option_is_known_by_its_word_and_by_what_argparse_takes_for_it(self):
        for argv, given in ((["--ideal-standin"], True), (["--only", "0", "--ideal"], True), (["--i"], True),
                            (["--ideal-standin=1"], True), ([], False), (["--only", "0"], False), (["--"], False),
                            (["-i"], False), (["--ideal-standins"], False), (["", "-", "ideal-standin"], False),
                            # GF4R5: words that begin "=", or are two dashes and one, are none of argparse's options
                            (["--work", "=abc"], False), (["="], False), (["=--ideal-standin"], False), (["--=abc"], False),
                            (["-=abc"], False)):
            with self.subTest(argv=argv):
                self.assertEqual(check.standin_given(argv), given)

    NUMBER = r"(\d+\.\d+)"

    def printed(self, text, kind):
        """{name: (figure, line)} of the 1c, 3a and 3b lines of a kind, read from the lines the gate printed."""
        got = {}
        for l in text.splitlines():
            l = l[len("LOWER "):] if l.startswith("LOWER ") else l
            if not l.startswith(kind) or l[7:9] not in ("1c", "3a", "3b"):
                continue
            line = float(re.search(r"\(line [^()]* = " + self.NUMBER + r" ps\)", l).group(1))
            if l[7:9] == "1c":
                got["1c nonlinearity"] = (float(re.search(self.NUMBER + " ps pp at o", l).group(1)), line)
                continue
            D, what = re.search(r"D=(\d), (\w0\.\.\w7)", l).groups()
            name = "%s spacing at D=%s, %s%s" % (l[7:9], D, what, ", no mismatch" if l[7:9] == "3a" else " under mismatch")
            fig = "= " + self.NUMBER + " ps = " if l[7:9] == "3b" else "(?:worst|reset:) " + self.NUMBER + " ps pp"
            got[name] = (float(re.search(fig, l).group(1)), line)
        return got

    def told(self, defects, low):
        """(the text of a control that must pass on fakesim's waveforms at looser lines, the rows of its last block that
        name a result that would FAIL: {name: (figure, looser line, pass line)}, how many are said to have passed)"""
        self.fresh()
        _, text = verdict(defects, lower=low)
        check.STANDIN[:], check.PASS_CONTROL[:] = [True], [True]
        check.finish(False, 0.0)
        second = two_blocks(self, self.buf.getvalue())[2]
        rows = {}
        for l in second:
            m = re.match(MARK + r": would FAIL at the pass line: (.+?): (?:mean \+ 3 sd )?" + self.NUMBER + r" ps.*; the looser "
                         r"line is " + self.NUMBER + r" ps, the pass line " + self.NUMBER + r" ps\.$", l)
            if m:
                rows[m.group(1)] = tuple(float(x) for x in m.groups()[1:])
        said = [l for l in second if "at the pass lines" in l]
        self.assertEqual(len(said), 1, second)
        n, over = re.search(r"replace, (\d+) passed in this run; at the pass lines (.*)$", said[0]).groups()
        self.assertEqual(over, "%d of them would FAIL:" % len(rows) if rows else "none of them would fail.")
        return text, rows, int(n)

    def test_what_would_fail_at_the_pass_line_is_what_fails_there(self):
        # each defect puts one figure or more past its pass line; the rows of the block must be the FAIL lines of the
        # same waveforms judged at the pass lines, with the same figures, and both lines as each run printed them
        low = "nonlinearity_turn_pp=0.5,phase_spacing_ui_pp_at_each_divider=0.5"
        for defects, some in (((), ()), (("bow",), ("1c nonlinearity",)),
                              (("spacing",), ("3a spacing at D=1, o0..o7, no mismatch", "3a spacing at D=1, q0..q7, no mismatch")),
                              (("spacing_q",), ("3a spacing at D=2, q0..q7, no mismatch", "3a spacing at D=4, q0..q7, no mismatch")),
                              (("mismatch_large",), ("3b spacing at D=1, o0..o7 under mismatch",
                                                     "3b spacing at D=1, q0..q7 under mismatch"))):
            with self.subTest(defects=defects):
                self.fresh()
                fails = self.printed(verdict(defects)[1], "FAIL")
                text, rows, n = self.told(defects, low)
                passed = self.printed(text, "PASS")
                self.assertEqual(len(passed), 9, text)              # at 0.5 of a turn and 0.5 UI all nine pass
                self.assertEqual(n, 9)
                self.assertEqual(rows, {k: (v[0], passed[k][1], v[1]) for k, v in fails.items()}, text)
                self.assertTrue(set(some) <= set(rows), rows)
                self.assertEqual(bool(rows), bool(defects))

    def test_a_result_that_fails_at_the_looser_line_is_not_told_as_one_that_passed(self):
        # o3 is 5 ps off its place: over the line of 4 ps, over a looser one of 4.4 ps, under one of 6 ps
        name = "3a spacing at D=1, o0..o7, no mismatch"
        _, rows, n = self.told(("spacing",), "phase_spacing_ui_pp_at_each_divider=0.022")
        self.assertNotIn(name, rows)
        self.assertLess(n, 9)
        _, rows, _ = self.told(("spacing",), "phase_spacing_ui_pp_at_each_divider=0.03")
        self.assertEqual(rows.get(name, (0, 0, 0))[1:], (6.0, 4.0), rows)

    def test_a_line_replaced_twice_is_told_against_the_pass_line(self):
        rc, text = self.ending(True, "phase_spacing_ui_pp_at_each_divider=0.1,phase_spacing_ui_pp_at_each_divider=0.15", True,
                               ("PASS",), (False, False))
        for block in (two_blocks(self, text)[0], two_blocks(self, text)[2]):
            told = [l for l in block if "LOOSER LINE" in l]
            self.assertEqual(told, [MARK + ": judged at a LOOSER LINE: phase_spacing_ui_pp_at_each_divider is 0.15 in this "
                                    "run; the pass line is 0.02."])


if __name__ == "__main__":
    unittest.main()
