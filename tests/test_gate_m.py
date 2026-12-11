"""The lead's quick tests of parcel M's gate: check 2 driven with made-up traces, and the README held to the authority.

The stubs in model/gate/stubs/ show the gate on whole models and take minutes. These take a second: each hands
check 2 a recovered phase and a frequency trace written down directly, so the check's own logic is what is tested.
"""
import copy
import importlib.util
import io
import json
import math
import os
import re
import sys
import unittest

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GATE = os.path.join(ROOT, "model", "gate")


def load_check():
    spec = importlib.util.spec_from_file_location("gate_m_check", os.path.join(GATE, "check.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(path):
    with io.open(path, encoding="utf-8") as f:
        return json.load(f)


# The mark of a failure that a test made of an error (an exception it caught and turned into a failure). The harness
# (tests/breaks_gate_m.py, which holds the same words) counts such a failure with the errors, not as a catch by the
# test's own assertion (GM9, the lead's section F).
TURNED = "AN ERROR, TURNED INTO A FAILURE"


def refused_by(case, fn, *args, words=None):
    """fn(*args) as a test calls a function of the gate's that must answer in words. An error it raises is not
    caught: it is an error of the test, never a failure (GM9, the lead's section F, after the verifier WM8 found that
    until then any error was made a failure here, so a break that made check_setting raise something unrelated was
    counted as caught by the tests' own assertions). With words, the answer must hold a refusal containing them;
    every other call is followed by the test's own assertion of the gate's words."""
    got = fn(*args)
    if words is not None:
        case.assertTrue(any(words in r for r in got), (words, got))
    return got


class MadeUp(object):
    """Stands where the gate's Model stands. For each offset it returns the phase and trace of a loop whose
    integral path stops at the limit and whose proportional path carries the rest at the steady error given."""

    def __init__(self, check, auth, lines, steady_scale=1.0, limit_negative=None, limit_positive=None, trace_follows=True,
                 wobble_ppm=0.0, trace_scale_past_limit=1.0, spike=False,
                 trace_scale_below_limit=1.0, lost=None, spike_everywhere=False, touch=True, start_ui=0.0, start_share=0.25):
        loop = auth["paper_loop"]
        cfg = dict(loop["config"], freq_gain=loop["settings"][1]["freq_gain"])
        self.check, self.cfg = check, cfg
        self.limit = lines["integral_path_saturates_ppm"]
        self.reach = cfg["phase_gain"] * (cfg["word_ui"] // cfg["decimation"]["group_ui"]) / (cfg["dpc_steps_per_ui"] * cfg["word_ui"]) * 1e6
        self.steady_scale = steady_scale
        self.limit_negative = self.limit if limit_negative is None else limit_negative
        self.limit_positive = self.limit if limit_positive is None else limit_positive
        self.trace_follows = trace_follows
        self.wobble_ppm, self.trace_scale_past_limit, self.spike = wobble_ppm, trace_scale_past_limit, spike
        self.trace_scale_below_limit, self.lost = trace_scale_below_limit, lost
        self.spike_everywhere = spike_everywhere
        self.touch, self.start_ui, self.start_share = touch, start_ui, start_share
        self.ui_run = 0

    def run(self, config, x, seed):
        n = len(x)
        k = np.arange(n)
        ppm = (x[-1] - x[0]) / (n - 1) * 1e6
        limit = self.limit_positive if ppm > 0 else self.limit_negative
        sign = 1.0 if ppm > 0 else -1.0
        if abs(ppm) <= limit:
            # the wobble has a whole number of periods in the half the check reads, so the trace's mean is still right
            y, fr = x.copy(), ppm * self.trace_scale_below_limit + self.wobble_ppm * np.sin(2 * np.pi * k / (n // 6))
        elif abs(ppm) < limit + self.reach:
            need = (abs(ppm) - limit) / self.reach
            err = self.check.steady_error(need, config["random_jitter_ui_rms"], config["transition_density"], config["decimation"]["group_ui"])
            y, fr = x - sign * self.steady_scale * err, np.full(n, sign * limit * self.trace_scale_past_limit)
        else:
            y, fr = sign * limit * 1e-6 * k, np.full(n, sign * limit)
            if self.lost is not None:          # (the phase's slope, the trace's level), with the trace touching the limit once
                y, fr = sign * self.lost[0] * 1e-6 * k, np.full(n, sign * self.lost[1])
                if self.touch:
                    fr[10] = sign * limit
            if self.spike:
                fr[10] = 2 * sign * limit          # once, early, outside the half the other tests read
        if not self.trace_follows:
            fr = np.clip(fr, -self.limit, self.limit)
        if self.spike_everywhere:
            fr = np.array(fr, dtype=float)
            fr[10] = 6 * sign * limit          # once, early: the mean of the half the check reads is untouched
        if self.start_ui:
            y = y.copy()
            y[:int(n * self.start_share)] += self.start_ui        # a start the loop settles from (by default in the first quarter: outside what is counted)
        return y, fr


class CheckTwo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.check = load_check()
        cls.auth = read(os.path.join(GATE, "authority.json"))
        cls.lines = read(os.path.join(ROOT, "spec", "targets.json"))["pass_lines"]["M"]

    def marks(self, auth=None, **how):
        self.check.LINES[:] = []
        out = io.StringIO()
        keep, sys.stdout = sys.stdout, out
        try:
            self.check.check_2(MadeUp(self.check, self.auth, self.lines, **how), auth or self.auth, self.lines)
        finally:
            sys.stdout = keep
        text = out.getvalue()
        got = {}
        for line in text.splitlines():
            m = re.match(r"^(PASS|FAIL)\s+2\s+input check, offset ([+-]\d+) ppm", line)
            if m:
                got[int(m.group(2))] = m.group(1)
        return got, text

    def test_the_loop_the_check_is_for_passes_every_line(self):
        got, text = self.marks()
        self.assertEqual(got, {900: "PASS", 1000: "PASS", -1000: "PASS", 3000: "PASS"}, text)

    def test_both_signs_are_driven(self):
        got, _ = self.marks()
        self.assertIn(-1000, got)
        self.assertEqual(sorted(self.auth["gate_choices"]["offsets_ppm"]), [-1000, 900, 1000, 3000])

    def test_a_steady_error_a_fifth_of_the_count_fails(self):
        got, text = self.marks(steady_scale=0.2)
        self.assertEqual((got[1000], got[-1000]), ("FAIL", "FAIL"), text)
        self.assertEqual((got[900], got[3000]), ("PASS", "PASS"), text)

    def test_a_steady_error_twice_the_count_fails(self):
        got, text = self.marks(steady_scale=2.0)
        self.assertEqual((got[1000], got[-1000]), ("FAIL", "FAIL"), text)

    def test_a_steady_error_inside_the_line_passes_and_outside_it_fails(self):
        line = self.lines["steady_error_within_percent"] / 100.0
        for scale, want in ((1 + 0.8 * line, "PASS"), (1 - 0.8 * line, "PASS"), (1 + 1.3 * line, "FAIL"), (1 - 1.3 * line, "FAIL")):
            got, text = self.marks(steady_scale=scale)
            self.assertEqual((got[1000], got[-1000]), (want, want), "scale %.3f\n%s" % (scale, text))

    def test_a_loop_that_saturates_on_one_side_only_fails_on_the_other(self):
        got, text = self.marks(limit_negative=5000.0, trace_follows=False)
        self.assertEqual(got[-1000], "FAIL", text)
        self.assertEqual(got[1000], "PASS", text)

    def test_a_trace_that_wanders_from_the_phase_fails_though_its_mean_is_right(self):
        got, text = self.marks(wobble_ppm=200.0)
        self.assertEqual(got[900], "FAIL", text)
        self.assertEqual((got[1000], got[-1000], got[3000]), ("PASS", "PASS", "PASS"), text)
        self.assertEqual(self.marks(wobble_ppm=20.0)[0][900], "PASS")

    def test_a_trace_that_stops_four_percent_short_of_the_limit_fails(self):
        # near enough to the phase to pass the window test (67 ppm apart, line 70.8), so only the level catches it
        got, text = self.marks(trace_scale_past_limit=0.96)
        self.assertEqual((got[1000], got[-1000]), ("FAIL", "FAIL"), text)
        self.assertIn("apart by 67.", text)

    def test_a_trace_that_once_passes_the_limit_fails_where_lock_is_lost(self):
        got, text = self.marks(spike=True)
        self.assertEqual(got[3000], "FAIL", text)
        self.assertEqual((got[900], got[1000], got[-1000]), ("PASS", "PASS", "PASS"), text)

    def test_a_trace_that_once_passes_the_limit_fails_at_every_offset(self):
        # a register that saturates never reads past its limit, locked or not: one sample is enough
        got, text = self.marks(spike_everywhere=True)
        self.assertEqual(got, {900: "FAIL", 1000: "FAIL", -1000: "FAIL", 3000: "FAIL"}, text)

    def test_a_trace_five_percent_low_below_the_limit_fails(self):
        # 45 ppm from the phase, inside the window test's line, so only the trace's own reading catches it
        got, text = self.marks(trace_scale_below_limit=0.95)
        self.assertEqual(got[900], "FAIL", text)
        self.assertEqual((got[1000], got[-1000], got[3000]), ("PASS", "PASS", "PASS"), text)

    def test_a_phase_slower_than_the_limit_allows_fails_where_lock_is_lost(self):
        # phase and trace agree with each other (5 ppm apart) and the trace touches the limit once: only the slope's own line is left
        got, text = self.marks(lost=(895.0, 890.0))
        self.assertEqual(got[3000], "FAIL", text)
        self.assertEqual(self.marks(lost=(960.0, 955.0))[0][3000], "PASS")

    def test_a_limit_ten_percent_high_fails(self):
        limit = self.lines["integral_path_saturates_ppm"]
        got, text = self.marks(limit_negative=1.1 * limit, limit_positive=1.1 * limit)
        self.assertIn("FAIL", got.values(), text)

    # --- added 2026-12-10 (GM3): each a break of check.py that the tests above let through

    def test_a_start_in_the_first_half_of_the_run_is_not_counted(self):
        # five UI off in the first quarter: what a loop settling from the gate's own start may do
        got, text = self.marks(start_ui=5.0)
        self.assertEqual(got, {900: "PASS", 1000: "PASS", -1000: "PASS", 3000: "PASS"}, text)

    def test_the_counted_part_of_check_2_begins_where_the_authority_says(self):
        """(Added 2026-12-10, GM4.) With the authority's share at a half, no test could tell it from a half written
        into check.py again; the verifier WM3 found that (its finding 6). Here the share is seven tenths and the
        loop settles from five UI off until six tenths of the run: counted from the authority's share it passes,
        and counted from the half it fails."""
        auth = copy.deepcopy(self.auth)
        auth["gate_choices"]["counted_from_share_of_run"] = 0.7
        got, text = self.marks(auth=auth, start_ui=5.0, start_share=0.6)
        self.assertEqual(got, {900: "PASS", 1000: "PASS", -1000: "PASS", 3000: "PASS"}, text)
        got, text = self.marks(start_ui=5.0, start_share=0.6)
        self.assertEqual((got[900], got[1000], got[-1000]), ("FAIL", "FAIL", "FAIL"), text)

    def test_lock_is_lost_only_past_the_authoritys_lost_line(self):
        """(Added 2026-12-10, GM5, after the verifier WM4: nothing held 0.5 UI, so a gate that read loss of lock at
        the held line, 0.25 UI, passed every test.) At 3000 ppm the made-up loop's worst error is some thousands of UI;
        with the lost line put just above it the line fails, and just below it passes."""
        got, text = self.marks()
        worst = float(re.search(r"offset \+3000 ppm: .*worst error ([0-9.]+) UI", text).group(1))
        for scale, want in ((1.001, "FAIL"), (0.999, "PASS")):
            auth = copy.deepcopy(self.auth)
            auth["gate_choices"]["lost_if_worst_error_over_ui"] = scale * worst
            got, text = self.marks(auth=auth)
            self.assertEqual(got[3000], want, (scale, text))

    def test_a_steady_error_of_the_wrong_sign_fails(self):
        got, text = self.marks(steady_scale=-1.0)
        self.assertEqual((got[1000], got[-1000]), ("FAIL", "FAIL"), text)

    def test_a_trace_that_wanders_by_more_than_the_window_line_but_under_twice_it_fails(self):
        # 79 ppm: the trace's top, 979 ppm, is inside 1 percent of the limit, so only the window line can catch it
        got, text = self.marks(wobble_ppm=79.0)
        self.assertEqual(got[900], "FAIL", text)
        self.assertRegex(text, r"offset \+900 ppm: .*largest 979\.0, .*apart by 7[1-9]\.\d ppm at most")

    def test_a_trace_that_never_reaches_the_limit_fails_where_lock_is_lost(self):
        # phase 960 ppm and trace 955: inside the window line and the slope's band; only the trace's top is short
        got, text = self.marks(lost=(960.0, 955.0), touch=False)
        self.assertEqual(got[3000], "FAIL", text)

    def test_a_phase_faster_than_the_limit_and_the_proportional_path_fails_where_lock_is_lost(self):
        # phase 1045 ppm, trace 980: 65 ppm apart (inside the window line), the trace inside 1 percent of the limit;
        # only the slope's upper bound (limit, reach and slack: 1042.4 ppm) is left to catch it
        got, text = self.marks(lost=(1045.0, 980.0))
        self.assertEqual(got[3000], "FAIL", text)
        self.assertIn("apart by 65.0 ppm", text)

    def test_check_2_drives_the_setting_seed_and_length_gate_choices_name(self):
        auth = copy.deepcopy(self.auth)
        auth["gate_choices"]["check_2"]["setting"] = "frug=2^-12"
        seen = []

        class Record(object):
            def run(inner, config, x, seed):
                seen.append((dict(config), x.size, seed))
                return x.copy(), np.full(x.size, (x[-1] - x[0]) / (x.size - 1) * 1e6)
        self.check.LINES[:] = []
        out = io.StringIO()
        keep, sys.stdout = sys.stdout, out
        try:
            self.check.check_2(Record(), auth, self.lines)
        finally:
            sys.stdout = keep
        want = dict(auth["paper_loop"]["config"], freq_gain=auth["paper_loop"]["settings"][0]["freq_gain"])
        self.assertEqual(len(seen), len(auth["gate_choices"]["offsets_ppm"]))
        for cfg, n, seed in seen:
            self.assertEqual(cfg, want)
            self.assertEqual(n, auth["gate_choices"]["check_2"]["ui_a_run"])
            self.assertEqual(seed, auth["gate_choices"]["check_2"]["seed"])


class PaperChecks(unittest.TestCase):
    """Checks 1a, 1b and 1c with the measurement put aside: the gate's own `transfer` and `tolerance` are replaced
    by ones that return a figure chosen against the paper's, so what is tested is what each check does with it."""

    @classmethod
    def setUpClass(cls):
        cls.auth = read(os.path.join(GATE, "authority.json"))
        cls.lines = read(os.path.join(ROOT, "spec", "targets.json"))["pass_lines"]["M"]
        cls.first = read(os.path.join(GATE, cls.auth["jitter_tolerance"]["readings"][0]))

    def setUp(self):
        self.check = load_check()          # a fresh copy each time, so a replaced function never leaks

    def setting(self, cfg):
        return [s for s in self.auth["paper_loop"]["settings"] if s["freq_gain"] == cfg["freq_gain"]][0]

    def marks(self, fn, name):
        self.check.LINES[:] = []
        out = io.StringIO()
        keep, sys.stdout = sys.stdout, out
        try:
            fn(None, self.auth, self.lines)
        finally:
            sys.stdout = keep
        return [m for m, n in self.check.LINES if n == name and m != "report"], out.getvalue()

    def transfer_gives(self, db_off, bw_scale):
        def transfer(model, cfg, ui_s, seed, ch):
            st = self.setting(cfg)
            return st["peaking_db"] + db_off, (bw_scale if hasattr(bw_scale, "cause") else st["bandwidth_mhz"] * 1e6 * bw_scale)
        self.check.transfer = transfer

    def test_1a_holds_peaking_and_bandwidth_on_both_sides(self):
        db, pc = self.lines["transfer_peaking_within_db"], self.lines["transfer_bandwidth_within_percent"] / 100.0
        for db_off, bw_scale, want in ((0.8 * db, 1 + 0.8 * pc, "PASS"), (-0.8 * db, 1 - 0.8 * pc, "PASS"),
                                       (1.2 * db, 1.0, "FAIL"), (-1.2 * db, 1.0, "FAIL"),
                                       (0.0, 1 + 1.2 * pc, "FAIL"), (0.0, 1 - 1.2 * pc, "FAIL"), (0.0, float("nan"), "FAIL")):
            self.transfer_gives(db_off, bw_scale)
            got, text = self.marks(self.check.check_1a, "1a")
            self.assertEqual(got, [want] * 3, "%r %r\n%s" % (db_off, bw_scale, text))

    def test_1c_passes_only_when_the_doubled_latency_misses_a_line(self):
        db, pc = self.lines["transfer_peaking_within_db"], self.lines["transfer_bandwidth_within_percent"] / 100.0
        for db_off, bw_scale, want in ((0.5 * db, 1 + 0.5 * pc, "FAIL"), (1.2 * db, 1.0, "PASS"), (0.0, 1 - 1.2 * pc, "PASS"),
                                       (0.0, float("nan"), "FAIL")):        # (a bandwidth not found is not a miss: GM5, after WM4)
            self.transfer_gives(db_off, bw_scale)
            got, text = self.marks(self.check.check_1c, "1c")
            self.assertEqual(got, [want], "%r %r\n%s" % (db_off, bw_scale, text))

    def tolerance_gives(self, scale=None, value=None):
        def tolerance(model, cfg, f_hz, ui_s, target, ch):
            if value is not None:
                return value
            pts = self.first["curves"][self.setting(cfg)["name"]]["points"]
            near = min(pts, key=lambda p: abs(p["f_khz"] * 1e3 - f_hz))
            return scale * near["jtol_ui_pp"]
        self.check.tolerance = tolerance

    def test_1b_holds_the_factor_on_both_sides(self):
        factor = self.lines["jitter_tolerance_within_factor"]
        for scale, want in ((1.0, "PASS"), (0.9 * factor, "PASS"), (1.0 / (0.9 * factor), "PASS"), (1.1 * factor, "FAIL"), (1.0 / (1.1 * factor), "FAIL")):
            self.tolerance_gives(scale=scale)
            got, text = self.marks(self.check.check_1b, "1b")
            self.assertEqual(set(got), {want}, "scale %.3f\n%s" % (scale, text))

    def test_1b_gates_five_points_and_says_two_rest_on_markers_nobody_saw(self):
        self.tolerance_gives(scale=1.0)
        got, text = self.marks(self.check.check_1b, "1b")
        self.assertEqual(len(got), 5, text)
        counts = re.findall(r"(\d+) points above the bandwidth carry the line, (\d+) of them on a marker neither reader could see", text)
        self.assertEqual((sum(int(a) for a, _ in counts), sum(int(b) for _, b in counts)), (5, 2), text)
        self.assertEqual(text.count("the marker is hidden under another curve in both"), 2, text)

    def test_1b_fails_a_figure_at_either_edge_of_the_search(self):
        for edge in self.auth["gate_choices"]["tolerance"]["search_ui_pp"]:
            self.tolerance_gives(value=edge)
            got, text = self.marks(self.check.check_1b, "1b")
            self.assertEqual(set(got), {"FAIL"}, text)
            self.assertIn("so it is not a measurement", text)

    def second_reading_times(self, k):
        """The second reader's last point of each curve (a gated one) made k times what it read."""
        second = self.auth["jitter_tolerance"]["readings"][1]
        real = self.check.read_json

        def read_json(path):
            data = real(path)
            if os.path.basename(path) == second:
                for curve in data["curves"].values():
                    curve["points"][-1]["jtol_ui_pp"] *= k
            return data
        self.check.read_json = read_json

    def test_1b_must_be_inside_the_factor_of_both_readings(self):
        # the readings are 1.5 apart (inside the factor, so the point is gated); the model is 2.5 times the first
        # and 1.67 times the second: inside the factor of one reading only, which is a failure
        self.second_reading_times(1.5)
        self.tolerance_gives(scale=2.5)
        got, text = self.marks(self.check.check_1b, "1b")
        self.assertEqual(set(got), {"FAIL"}, text)
        self.assertIn("model/paper 2.50 and 1.67", text)

    def test_1b_gives_no_pass_where_the_two_readings_are_a_factor_apart(self):
        self.second_reading_times(2.5)
        self.tolerance_gives(scale=1.0)
        got, text = self.marks(self.check.check_1b, "1b")
        self.assertIn("NO PASS", got, text)
        self.assertIn("so this point carries no pass", text)

    def test_1a_1b_and_1c_fail_a_figure_they_cannot_read(self):
        """(Added 2026-12-10, GM5.) A peaking or a bandwidth of inf, or a peaking of nan, and a tolerance of inf or
        nan, is failed by name and never passed; a bandwidth of nan is also how no crossing found is given."""
        for pk, bw in ((float("inf"), 1e6), (float("nan"), 1e6), (2.0, float("inf")), (2.0, float("nan")), (float("-inf"), float("nan"))):
            self.check.transfer = lambda model, cfg, ui_s, seed, ch, pk=pk, bw=bw: (pk, bw)
            for fn, name, n in ((self.check.check_1a, "1a", 3), (self.check.check_1c, "1c", 1)):
                got, text = self.marks(fn, name)
                self.assertEqual(got, ["FAIL"] * n, (pk, bw, text))
                self.assertTrue("the gate could not read" in text or "the bandwidth lies above the sweep's top" in text, text)
        for value in (float("inf"), float("nan")):
            self.tolerance_gives(value=value)
            got, text = self.marks(self.check.check_1b, "1b")
            self.assertEqual(set(got), {"FAIL"}, text)
            self.assertIn("could not read the tolerance", text)

    # --- added 2026-12-10 (GM3): each a break of check.py that the tests above let through

    def quiet(self, fn, *args):
        self.check.LINES[:] = []
        out = io.StringIO()
        keep, sys.stdout = sys.stdout, out
        try:
            fn(*args)
        finally:
            sys.stdout = keep
        return out.getvalue()

    def test_1a_runs_each_of_the_papers_settings_in_the_papers_loop_from_its_own_seed(self):
        seen = []

        def transfer(model, cfg, ui_s, seed, ch):
            seen.append((dict(cfg), ui_s, seed, ch))
            st = self.setting(cfg)
            return st["peaking_db"], st["bandwidth_mhz"] * 1e6
        self.check.transfer = transfer
        self.quiet(self.check.check_1a, None, self.auth, self.lines)
        loop, ch = self.auth["paper_loop"], self.auth["gate_choices"]["transfer"]
        self.assertEqual([s[0] for s in seen], [dict(loop["config"], freq_gain=st["freq_gain"]) for st in loop["settings"]])
        self.assertEqual([s[2] for s in seen], [ch["seed_1a"]["first"] + ch["seed_1a"]["per_setting"] * i for i in range(len(loop["settings"]))])
        self.assertEqual(set(s[1] for s in seen), {loop["ui_ps"] * 1e-12})
        self.assertTrue(all(s[3] == ch for s in seen))

    def test_1c_runs_the_setting_and_the_latency_gate_choices_name(self):
        auth = copy.deepcopy(self.auth)
        auth["gate_choices"]["check_1c"].update(setting="frug=2^-12", latency_times=3)
        seen = []

        def transfer(model, cfg, ui_s, seed, ch):
            seen.append((dict(cfg), seed))
            return 9.0, 9e6
        self.check.transfer = transfer
        text = self.quiet(self.check.check_1c, None, auth, self.lines)
        loop = auth["paper_loop"]
        want = dict(loop["config"], freq_gain=loop["settings"][0]["freq_gain"], latency_words=3 * loop["config"]["latency_words"])
        self.assertEqual(seen, [(want, auth["gate_choices"]["transfer"]["seed_1c"])])
        self.assertIn("control, frug=2^-12 with the latency times 3", text)
        auth["gate_choices"]["check_1c"]["setting"] = "frug=2^-13"
        with self.assertRaises(SystemExit) as stop:      # a name that is not one of the paper's settings stops the gate
            refused_by(self, self.quiet, self.check.check_1c, None, auth, self.lines)
        self.assertEqual(str(stop.exception.code), "gate_choices names the setting 'frug=2^-13', which is not one of the paper's")

    def test_1b_drives_every_point_of_both_readings_at_the_papers_error_ratio(self):
        seen = []

        def tolerance(model, cfg, f_hz, ui_s, target, ch):
            seen.append((cfg["freq_gain"], round(f_hz, 6), ui_s, target, ch, dict(cfg)))
            return 0.5
        self.check.tolerance = tolerance
        self.quiet(self.check.check_1b, None, self.auth, self.lines)
        loop, jt = self.auth["paper_loop"], self.auth["jitter_tolerance"]
        readings = [read(os.path.join(GATE, name)) for name in jt["readings"]]
        want = []
        for st in loop["settings"]:
            pts = [r["curves"][st["name"]]["points"] for r in readings]
            for j in range(len(pts[0])):
                want.append((st["freq_gain"], round(sum(p[j]["f_khz"] for p in pts) / len(pts) * 1e3, 6)))
        self.assertEqual([s[:2] for s in seen], want)
        for s in seen:
            self.assertEqual(s[2:5], (loop["ui_ps"] * 1e-12, jt["bit_error_ratio"], self.auth["gate_choices"]["tolerance"]))
            self.assertEqual(s[5], dict(loop["config"], freq_gain=s[0]))

    def test_1b_fails_readings_with_different_numbers_of_points(self):
        second = self.auth["jitter_tolerance"]["readings"][1]
        real = self.check.read_json

        def read_json(path):
            data = real(path)
            if os.path.basename(path) == second:
                for curve in data["curves"].values():
                    del curve["points"][-1]
            return data
        self.check.read_json = read_json
        self.tolerance_gives(scale=1.0)
        got, text = refused_by(self, self.marks, self.check.check_1b, "1b")
        self.assertEqual(got, ["FAIL"] * 3, text)
        self.assertEqual(text.count("the readings do not have the same number of points"), 3, text)


class ToleranceItself(unittest.TestCase):
    """The gate's own search of check 1b, driven with a recovered phase written down directly: what tone it
    gives a model, and which part of the run it counts."""

    @classmethod
    def setUpClass(cls):
        cls.check = load_check()
        cls.auth = read(os.path.join(GATE, "authority.json"))
        cls.ch = cls.auth["gate_choices"]["tolerance"]
        cls.cfg = dict(cls.auth["paper_loop"]["config"], freq_gain=cls.auth["paper_loop"]["settings"][0]["freq_gain"])
        cls.ui_s = cls.auth["paper_loop"]["ui_ps"] * 1e-12

    def search(self, f_hz, error):
        """error(x, settle) -> the tracking error, in UI. Returns the search's result and every tone it drove."""
        per = 1.0 / (f_hz * self.ui_s)
        settle = int(max(self.ch["settle_ui_at_least"], np.ceil(self.ch["settle_periods"] * per)))
        tones = []

        class Model(object):
            def run(inner, config, x, seed):
                tones.append((x.copy(), seed))
                return x - error(x, settle), np.zeros(x.size)
        got = self.check.tolerance(Model(), self.cfg, f_hz, self.ui_s, self.auth["jitter_tolerance"]["bit_error_ratio"], self.ch)
        return got, tones, settle, per

    def test_the_tone_comes_in_smoothly_and_the_count_starts_two_periods_on(self):
        lo, hi = self.ch["search_ui_pp"]
        for f_hz in (109e3, 2.6e6):
            got, tones, settle, per = self.search(f_hz, lambda x, settle: 0.0)
            self.assertEqual(got, hi)                         # no error at all: the search ends at its upper edge
            self.assertGreaterEqual(settle, 2 * per)
            self.assertGreaterEqual(settle, self.ch["settle_ui_at_least"])
            x, seed = tones[-1]
            self.assertEqual(seed, self.ch["seed"])
            self.assertEqual(x.size, settle + int(max(self.ch["periods_measured"] * per, self.ch["ui_measured_at_least"])))
            amp = 0.5 * hi
            self.assertAlmostEqual(float(np.abs(x[settle:]).max()), amp, delta=0.01 * amp)       # full size where it is counted
            self.assertLess(float(np.abs(x[:settle // 10]).max()), 0.03 * amp)                    # and almost nothing at the start
            self.assertLess(float(np.abs(np.diff(x[:settle])).max()), 1.02 * float(np.abs(np.diff(x[settle:])).max()))    # no step, no steeper slope
        self.assertGreater(self.search(109e3, lambda x, settle: 0.0)[2], self.ch["settle_ui_at_least"])     # at 109 kHz it is the two periods that set it

    def test_only_the_part_after_the_settling_time_is_counted(self):
        lo, hi = self.ch["search_ui_pp"]

        def before(x, settle):
            e = np.zeros(x.size)
            e[:settle] = 0.5                                  # a sampler half a UI off: every bit in doubt, but before the count
            return e

        def after(x, settle):
            e = np.zeros(x.size)
            e[settle + 5] = 0.5                               # one bit time of it inside the count
            return e
        self.assertEqual(self.search(1.9e6, before)[0], hi)
        self.assertEqual(self.search(1.9e6, after)[0], lo)


class Measurements(unittest.TestCase):
    """The gate's own measuring functions, each given an input whose right answer is known without them.
    Added 2026-12-10 (GM3): the seam's verifier VD broke three of them (1a's crossing taken at -6 dB, 1a without
    its inverted run, the peaking without its parabola) and no test saw it."""

    @classmethod
    def setUpClass(cls):
        cls.check = load_check()
        cls.auth = read(os.path.join(GATE, "authority.json"))
        cls.ui_s = cls.auth["paper_loop"]["ui_ps"] * 1e-12

    def test_the_gain_at_a_tone_cancels_what_does_not_turn_with_the_tone(self):
        # a loop's own wander at the tone's frequency, the same whichever way the tone goes: the inverted run removes it
        f, amp, n, settle = 1.0e6, 0.01, 200000, 40000

        class Loop(object):
            def run(inner, config, x, seed):
                k = np.arange(x.size)
                return 0.7 * x + 0.004 * np.sin(2 * np.pi * f * self.ui_s * k + 0.3), np.zeros(x.size)
        self.assertAlmostEqual(self.check.gain_at(Loop(), {}, f, self.ui_s, amp, n, 5, settle), 0.7, delta=1e-9)

    def test_the_transfer_drives_the_tones_the_authority_names_and_counts_after_their_settling(self):
        ch = self.auth["gate_choices"]["transfer"]
        seen = []

        class Loop(object):
            def run(inner, config, x, seed):
                seen.append((x.copy(), seed))
                y = 0.7 * x
                y[:ch["settle_ui"]] = 3.0 * x[:ch["settle_ui"]]        # the start, before the count: a larger gain
                return y, np.zeros(x.size)
        pk, bw = self.check.transfer(Loop(), {}, self.ui_s, 40, ch)
        self.assertAlmostEqual(pk, 20 * math.log10(0.7), delta=1e-9)
        self.assertTrue(math.isnan(bw))                              # flat at -3.1 dB: no crossing from above
        freqs = np.geomspace(ch["from_hz"], ch["to_hz"], ch["points"])
        self.assertEqual(len(seen), 2 * ch["points"])
        for i, f in enumerate(freqs):
            (xp, sp), (xm, sm) = seen[2 * i], seen[2 * i + 1]
            self.assertEqual((sp, sm), (40 + i, 40 + i))
            np.testing.assert_array_equal(xm, -xp)
            self.assertAlmostEqual(float(np.abs(xp).max()), ch["tone_ui_peak"], delta=1e-3 * ch["tone_ui_peak"])
            self.assertLessEqual(xp.size, ch["ui_a_run"])
            self.assertGreater(xp.size, ch["ui_a_run"] - 1.0 / (f * self.ui_s) - 1)
            k = np.arange(xp.size)
            np.testing.assert_allclose(xp, ch["tone_ui_peak"] * np.sin(2 * np.pi * f * self.ui_s * k), atol=1e-12)

    def test_the_peaking_is_the_top_of_a_parabola_through_the_three_highest_points(self):
        ch = self.auth["gate_choices"]["transfer"]
        freqs = np.geomspace(ch["from_hz"], ch["to_hz"], ch["points"])
        lf = np.log10(freqs)
        top = 0.5 * (lf[6] + lf[7]) + 0.2 * (lf[7] - lf[6])           # between two points, nearer the second
        db = 2.5 - 80.0 * (lf - top) ** 2
        pk, _ = self.check.peak_and_bandwidth(freqs, 10 ** (db / 20))
        self.assertAlmostEqual(pk, 2.5, delta=1e-9)
        self.assertGreater(2.5 - db.max(), 0.03)                    # so the highest point alone would be off by more than that

    def test_the_bandwidth_is_the_first_3_db_crossing_above_the_peak(self):
        ch = self.auth["gate_choices"]["transfer"]
        freqs = np.geomspace(ch["from_hz"], ch["to_hz"], ch["points"])
        lf = np.log10(freqs)
        # rising to 2 dB at the fourth point, falling in a straight line (in dB against log f) to -12 dB at the
        # twelfth, then back up to -2 dB and down again: the crossing is between two points and found by a line
        db = np.interp(np.arange(len(lf)), [0, 3, 11, 14, 17], [0.0, 2.0, -12.0, -2.0, -20.0])
        _, bw = self.check.peak_and_bandwidth(freqs, 10 ** (db / 20))
        j = 3 + int((2.0 + 3.0103) / 14.0 * 8)
        t = (db[j] - 20 * math.log10(math.sqrt(0.5))) / (db[j] - db[j + 1])
        want = 10 ** (lf[j] + t * (lf[j + 1] - lf[j]))
        self.assertGreater(db[j], -3.0103)
        self.assertLess(db[j + 1], -3.0103)
        self.assertAlmostEqual(bw / want, 1.0, delta=1e-4)

    def test_the_error_ratio_of_a_steady_error_is_the_gaussians(self):
        sigma, dens = 0.05, 0.5
        for err in (0.0, 0.1, -0.2):
            want = dens * (0.5 * math.erfc((0.5 - err) / (sigma * math.sqrt(2))) + 0.5 * math.erfc((0.5 + err) / (sigma * math.sqrt(2))))
            got = self.check.ber_of(np.full(1000, err), sigma, dens, 4000)
            self.assertAlmostEqual(got / want, 1.0, delta=1e-6)

    def test_the_tolerance_of_a_clock_that_never_moves_is_found_independently(self):
        """With no loop the error is the tone itself. Its error ratio, averaged over the tone's phase with the
        Gaussian on each edge, is computed here without the gate's histogram, and solved for 1e-10."""
        cfg = dict(self.auth["paper_loop"]["config"], freq_gain=self.auth["paper_loop"]["settings"][0]["freq_gain"])
        ch = self.auth["gate_choices"]["tolerance"]
        target = self.auth["jitter_tolerance"]["bit_error_ratio"]

        class Still(object):
            def run(inner, config, x, seed):
                return np.zeros(x.size), np.zeros(x.size)
        got = self.check.tolerance(Still(), cfg, 2.0e6, self.ui_s, target, ch)
        sig, dens = cfg["random_jitter_ui_rms"], cfg["transition_density"]
        wave = np.sin(2 * np.pi * (np.arange(4096) + 0.5) / 4096)
        erfc = np.frompyfunc(math.erfc, 1, 1)

        def ratio(pp):
            e = 0.5 * pp * wave
            return dens * float(np.mean(0.5 * erfc((0.5 - e) / (sig * math.sqrt(2))) + 0.5 * erfc((0.5 + e) / (sig * math.sqrt(2)))))
        lo, hi = 0.01, 1.0
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            lo, hi = (lo, mid) if ratio(mid) > target else (mid, hi)
        self.assertAlmostEqual(got / lo, 1.0, delta=1e-3)

    def test_follow_counts_after_the_periods_it_skips(self):
        rate, skip, bins = 30e3, 2, 512
        per = 1.0 / (rate * self.ui_s)
        n = int(6 * per)
        x = np.zeros(n)
        e = 0.001 * np.sin(2 * np.pi * np.arange(n) / per)
        e[:int(skip * per) - 1] = 0.5                       # the start, inside the periods skipped
        got = self.check.follow(x, x - e, self.ui_s, rate, skip, bins)
        self.assertAlmostEqual(got["worst"], 0.001, delta=1e-5)
        self.assertAlmostEqual(got["pp"], 0.002, delta=2e-5)
        self.assertAlmostEqual(got["systematic"], 0.001, delta=2e-5)

    def test_the_mean_vote_is_the_exact_count(self):
        import itertools
        for err, sigma, dens, group in ((0.02, 0.0375, 0.5, 4), (-0.01, 0.0157, 0.7, 3)):
            p = 0.5 * math.erfc(-err / (sigma * math.sqrt(2)))
            want = 0.0
            for outcome in itertools.product((1, -1, 0), repeat=group):
                pr = 1.0
                for o in outcome:
                    pr *= dens * p if o == 1 else dens * (1 - p) if o == -1 else 1 - dens
                s = sum(outcome)
                want += pr * (s > 0) - pr * (s < 0)
            self.assertAlmostEqual(self.check.mean_vote(err, sigma, dens, group), want, delta=1e-12)
        e = self.check.steady_error(0.3, 0.0375, 0.5, 4)
        self.assertAlmostEqual(self.check.mean_vote(e, 0.0375, 0.5, 4), 0.3, delta=1e-9)

    def test_the_counted_part_of_a_run_begins_where_the_authority_says(self):
        auth = copy.deepcopy(self.auth)
        self.assertEqual(self.check.counted_from(1000000, auth), 500000)
        auth["gate_choices"]["counted_from_share_of_run"] = 0.25
        self.assertEqual(self.check.counted_from(1000000, auth), 250000)


def ripple(n, pp):
    """An error of pp peak to peak that rises and falls in a triangle of 64 UI: what these tests use for a loop's
    dither. Until 2026-12-10 they used an error that changed sign at every bit time; since the step limit holds the
    sum of the phase's moves inside one update, such a phase moves the limit's worth and more at every update and
    fails it. This one moves 2 pp / 32 per UI, a third of a step in 4 UI at the most the tests use."""
    t = np.arange(n) % 64
    return pp * (np.abs(t - 32) / 32.0 - 0.5)


class Reported(object):
    """Stands where the gate's Model stands: the recovered phase is the input less an error the test chooses."""

    def __init__(self, error):
        self.error = error          # error(config, x) -> array or number, in UI
        self.ui_run = 0

    def run(self, config, x, seed):
        return x - self.error(config, x), np.zeros(x.size)


class ReportedBySeed(Reported):
    """The same, with an error that may depend on the seed: error(config, x, seed)."""

    def __init__(self, error):
        Reported.__init__(self, error)
        self.seen = []

    def run(self, config, x, seed):
        self.seen.append((config.get("random_jitter_ui_rms"), seed))
        return x - self.error(config, x, seed), np.zeros(x.size)


class OwnChecks(unittest.TestCase):
    """Checks 3a, 3b and 3c: the project's own lines, driven with a recovered phase written down directly."""

    @classmethod
    def setUpClass(cls):
        cls.check = load_check()
        cls.auth = read(os.path.join(GATE, "authority.json"))
        cls.targets = read(os.path.join(ROOT, "spec", "targets.json"))
        cls.lines = cls.targets["pass_lines"]["M"]
        cls.widths = read(os.path.join(ROOT, "spec", "interface.json"))["word_widths_bits"]
        cls.setting = read(os.path.join(GATE, "stubs", "pass_setting.json"))

    def marks(self, fn, name, *args):
        self.check.LINES[:] = []
        out = io.StringIO()
        keep, sys.stdout = sys.stdout, out
        try:
            fn(*args)
        finally:
            sys.stdout = keep
        return [m for m, n in self.check.LINES if n == name and m != "report"], out.getvalue()

    # --- 3a

    def closed_form(self, cfg):
        loop = self.auth["paper_loop"]
        a_ui = self.auth["gate_choices"]["ramp_ppm_per_us"] * 1e-6 * loop["ui_ps"] * 1e-12 / 1e-6
        return a_ui * cfg["word_ui"] ** 2 / (loop["linear"]["loop_gain_per_word"] * cfg["freq_gain"])

    def test_3a_holds_the_settled_error_on_both_sides(self):
        line = self.lines["ramp_error_within_percent"] / 100.0
        for scale, want in ((1.0, "PASS"), (1 + 0.8 * line, "PASS"), (1 - 0.8 * line, "PASS"), (1 + 1.3 * line, "FAIL"), (1 - 1.3 * line, "FAIL"), (-1.0, "FAIL")):
            got, text = self.marks(self.check.check_3a, "3a", Reported(lambda cfg, x: scale * self.closed_form(cfg)), self.auth, self.lines)
            self.assertEqual(set(got), {want}, "scale %.3f\n%s" % (scale, text))
            self.assertEqual(len(got), 3)               # all three of the paper's settings

    def test_3a_is_run_with_the_linear_detector_and_no_limit(self):
        seen = []

        def error(cfg, x):
            seen.append((cfg["detector"], cfg["freq_limit_steps_per_word"]))
            return self.closed_form(cfg)
        self.marks(self.check.check_3a, "3a", Reported(error), self.auth, self.lines)
        self.assertEqual(set(json.dumps(s, sort_keys=True) for s in seen), {json.dumps((self.auth["paper_loop"]["linear"]["detector"], None), sort_keys=True)})

    # --- 3b

    def follow_3b(self, off_pp, on_peak, spike=0.0, only=None):
        """Spread off: an error that alternates, off_pp peak to peak. Spread on: an error in step with the offset,
        on_peak at the most, with one spike on top if asked. With only=(jitter or None, seed or None), the error
        is that large only in the runs named and a tenth of each line's size in the others."""
        self.model = None

        def error(cfg, x, seed):
            off, on, spk = off_pp, on_peak, spike
            if only is not None:
                level, at_seed = only
                named = (level is None or abs(cfg["random_jitter_ui_rms"] - level) < 1e-9) and (at_seed is None or seed == at_seed)
                if not named:
                    off, on, spk = 0.1 * self.lines_3b()[0], 0.3 * self.lines_3b()[1], 0.0
            if np.ptp(x) == 0:
                return ripple(x.size, off)
            rate = np.gradient(x)
            e = on * rate / np.abs(rate).max()
            if spk:
                e = e.copy()
                e[(3 * x.size) // 4] += spk
            return e
        self.model = ReportedBySeed(error)
        return self.marks(self.check.check_3b, "3b", self.model, self.auth, self.lines, self.targets, dict(self.setting), self.widths)

    def levels_3b(self):
        """The jitter levels 3b drives: the incoming signal's, that with the receiver's own, and the paper's."""
        ui_ps = 1000.0 / self.targets["rates"]["5g0"]["line_rate_gbps"]
        incoming = self.targets["read"]["usb_rx_random_jitter_ps_rms"]["value"] / ui_ps
        own = self.targets["rates"]["5g0"]["receiver"]["random_ui_rms"]
        return incoming, (incoming ** 2 + own ** 2) ** 0.5, self.auth["paper_loop"]["config"]["random_jitter_ui_rms"]

    def lines_3b(self):
        step = self.targets["rates"]["5g0"]["receiver"]["rotator_step_ui"]
        sys_line = self.lines["tracking_error_ui_peak"]
        return step + self.lines["loop_dither_ui_pp"], sys_line, 0.5 * (step + 2 * sys_line + self.lines["loop_dither_ui_pp"])

    def test_3b_passes_an_error_inside_every_line(self):
        off_line, sys_line, worst_line = self.lines_3b()
        got, text = self.follow_3b(0.5 * off_line, 0.8 * sys_line)
        self.assertEqual(set(got), {"PASS"}, text)
        self.assertEqual(len(got), 11, text)             # two jitter levels held: spread off, and two stimuli each with its control; the step limit
        self.assertEqual(len([1 for m, n in self.check.LINES if n == "3b" and m == "report"]), 6, text)      # the paper's jitter, and the rotator's line

    def test_3b_runs_every_seed_at_every_level_and_holds_two_of_the_three_levels(self):
        off_line, sys_line, worst_line = self.lines_3b()
        got, text = self.follow_3b(0.5 * off_line, 0.8 * sys_line)
        seeds = self.auth["gate_choices"]["check_3b"]["seeds"]
        self.assertGreaterEqual(len(set(seeds)), 8)
        incoming, assumed, paper = self.levels_3b()
        self.assertLess(incoming, assumed)
        self.assertLess(assumed, paper)
        want = {}
        for level in (incoming, assumed, paper):
            for seed in seeds:
                want[(round(level, 9), seed)] = 3          # spread off, ramps, triangle
        seen = {}
        for level, seed in self.model.seen:
            seen[(round(level, 9), seed)] = seen.get((round(level, 9), seed), 0) + 1
        self.assertEqual(seen, want)
        self.assertEqual(text.count("%.4f UI rms" % incoming), 5, text)
        self.assertEqual(text.count("%.4f UI rms" % assumed), 5, text)
        self.assertEqual(text.count("Reported: no line is held at this jitter"), 5, text)

    def test_3b_fails_a_line_missed_on_one_seed_of_the_eight(self):
        off_line, sys_line, worst_line = self.lines_3b()
        seeds = self.auth["gate_choices"]["check_3b"]["seeds"]
        for seed in (seeds[0], seeds[3], seeds[-1]):
            # (0.8 of the repeating line with the spread on, so that the error still falls when the spread is off)
            got, text = self.follow_3b(1.2 * off_line, 0.8 * sys_line, only=(None, seed))
            self.assertEqual(got.count("FAIL"), 2, text)          # the spread-off line, at both levels held
            self.assertEqual(text.count("inside the line on %d of %d; outside on seed %d" % (len(seeds) - 1, len(seeds), seed)), 3, text)
            got, text = self.follow_3b(0.1 * off_line, 1.1 * sys_line, only=(None, seed))
            self.assertEqual(got.count("FAIL"), 4, text)          # ramps and triangle, at both levels held

    def test_3b_holds_its_lines_at_the_jitter_the_budget_assumes_and_reports_at_the_papers(self):
        off_line, sys_line, worst_line = self.lines_3b()
        incoming, assumed, paper = self.levels_3b()
        got, text = self.follow_3b(1.2 * off_line, 1.1 * sys_line, only=(paper, None))
        self.assertEqual(set(got), {"PASS"}, text)                # over every line there, and no line is held there
        self.assertIn("inside the line on 0 of 8", text)
        for level in (incoming, assumed):
            got, text = self.follow_3b(1.2 * off_line, 1.1 * sys_line, only=(level, None))
            self.assertEqual(got.count("FAIL"), 3, text)          # spread off, ramps and triangle at that level; the controls still fall

    def test_3b_fails_a_spread_off_error_over_its_line(self):
        off_line, sys_line, worst_line = self.lines_3b()
        got, text = self.follow_3b(1.2 * off_line, 0.8 * sys_line)
        self.assertEqual(got.count("FAIL"), 2, text)
        self.assertIn("error %.4f to %.4f UI peak to peak" % (1.2 * off_line, 1.2 * off_line), text)

    def test_3b_fails_a_repeating_error_over_its_line(self):
        off_line, sys_line, worst_line = self.lines_3b()
        self.assertLess(1.1 * sys_line, worst_line)        # so the repeating error's line is the one that catches it
        got, text = self.follow_3b(0.2 * off_line, 1.1 * sys_line)
        self.assertEqual(got.count("FAIL"), 4, text)

    def test_3b_fails_a_worst_error_over_its_line_though_the_repeating_part_is_inside(self):
        off_line, sys_line, worst_line = self.lines_3b()
        # one sample in a million: the spike stands over the line whatever the repeating part is doing under it
        got, text = self.follow_3b(0.2 * off_line, 0.5 * sys_line, spike=worst_line + 0.6 * sys_line)
        fails = [l for l in text.splitlines() if l.startswith("FAIL") and "the code's step limit" not in l]
        self.assertEqual(len(fails), 4, text)          # (a spike of one sample in the phase is also a move past the step limit)
        self.assertIn("repeating error at most %.4f UI peak" % (0.5 * sys_line), text)

    def test_3b_fails_its_control_when_the_error_does_not_fall_with_the_spread_off(self):
        off_line, sys_line, worst_line = self.lines_3b()
        got, text = self.follow_3b(0.9 * off_line, 0.1 * off_line)      # smaller with the spread on than off
        self.assertEqual(got.count("FAIL"), 4, text)
        self.assertEqual(text.count("with the spread off the worst error must fall on every seed, and it does on 0 of 8"), 6, text)      # four held, two reported

    def test_3b_fails_its_control_when_the_error_does_not_fall_on_one_seed_of_the_eight(self):
        """Every line itself is met on every seed; on one seed alone the error is larger with the spread off than
        on. (Owed since 2026-12-09: a control that passed if the error fell on ANY seed was not caught.)"""
        off_line, sys_line, worst_line = self.lines_3b()
        seeds = self.auth["gate_choices"]["check_3b"]["seeds"]
        for seed in (seeds[0], seeds[-1]):
            got, text = self.follow_3b(0.9 * off_line, 0.1 * off_line, only=(None, seed))
            self.assertEqual(got.count("FAIL"), 4, text)          # the control of each stimulus, at both levels held
            self.assertEqual(text.count("with the spread off the worst error must fall on every seed, and it does on %d of %d" % (len(seeds) - 1, len(seeds))), 6, text)
            fails = [l for m, l in zip(got, text.splitlines()) if m == "FAIL"]
            self.assertTrue(all("control," in l for l in fails), text)

    def test_3b_holds_its_control_on_the_worst_error_and_prints_the_floor_of_the_repeating_part(self):
        off_line, sys_line, worst_line = self.lines_3b()

        def error(cfg, x, seed):
            k = np.arange(x.size)
            if np.ptp(x) == 0:          # spread off: a slow wave, so the folded mean is as large as the wave; small worst error
                return 0.2 * sys_line * np.sin(2 * np.pi * k / 151515.0)
            return 0.1 * sys_line * np.sin(2 * np.pi * k / 151515.0) + ripple(x.size, sys_line)
        got, text = self.marks(self.check.check_3b, "3b", ReportedBySeed(error), self.auth, self.lines, self.targets, dict(self.setting), self.widths)
        # the repeating part is larger with the spread off than on, and the worst error is smaller: the control passes
        self.assertEqual(set(got), {"PASS"}, text)
        self.assertIn("the floor of that reading", text)

    def test_3b_refuses_a_setting_the_lane_could_not_have(self):
        frame = self.targets["frame"]
        finest = 2 ** frame["rotator_bits"] / float(frame["n_interleave"])
        for change, words in ((dict(detector={"kind": "linear"}), "detector is not bang-bang"),
                              (dict(dpc_steps_per_ui=int(2 * finest)), "steps per UI; spec/targets.json gives the rotator"),
                              (dict(word_ui=16), "is not a width in spec/interface.json"),
                              (dict(update_ui=frame["n_interleave"] + 1), "can change once per oscillator"),
                              (dict(latency_words=0), "'latency_words' is 0; it must be a whole number of words, at least 1")):
            s = dict(self.setting, **change)
            self.assertTrue(any(words in r for r in refused_by(self, self.check.check_setting, s, self.targets, self.widths)), (change, refused_by(self, self.check.check_setting, s, self.targets, self.widths)))
            got, text = self.marks(self.check.check_3b, "3b", Reported(lambda cfg, x: 0.0), self.auth, self.lines, self.targets, s, self.widths)
            self.assertEqual(got, ["FAIL"], text)
        s = dict(self.setting)
        del s["phase_gain"]
        self.assertEqual(refused_by(self, self.check.check_setting, s, self.targets, self.widths), ["the setting has no 'phase_gain'"])
        self.assertEqual(refused_by(self, self.check.check_setting, dict(self.setting), self.targets, self.widths), [])

    # --- 3c

    def test_3c_passes_only_a_loop_that_holds_the_small_offset_and_loses_the_large(self):
        c = self.lines["control_step_per_word"]
        held = self.auth["gate_choices"]["held_if_worst_error_under_ui"]

        lost = self.auth["gate_choices"]["lost_if_worst_error_over_ui"]
        self.assertLess(held, lost)

        def errors(at_small, at_large, text=False):
            def error(cfg, x):
                ppm = (x[-1] - x[0]) / (x.size - 1) * 1e6
                return at_small if abs(ppm - c["must_hold_ppm"]) < 1 else at_large
            got = self.marks(self.check.check_3c, "3c", Reported(error), self.auth, self.lines, self.targets)
            return got[1] if text else got[0][:2]          # the two lock lines (the step line is tested below)
        self.assertEqual(errors(0.5 * held, 50.0), ["PASS", "PASS"])
        self.assertEqual(errors(1.5 * held, 50.0), ["FAIL", "PASS"])
        self.assertEqual(errors(0.5 * held, 0.5 * held), ["PASS", "FAIL"])
        # between the two lines a loop has neither held nor lost lock: it passes neither demand, as in check 2
        between = 0.5 * (held + lost)
        self.assertEqual(errors(between, 50.0), ["FAIL", "PASS"])
        self.assertEqual(errors(0.5 * held, between), ["PASS", "FAIL"])
        self.assertIn("it must lose lock, and it does neither", errors(0.5 * held, between, text=True))
        self.assertEqual(errors(0.5 * held, 1.01 * lost), ["PASS", "PASS"])

    # --- added 2026-12-10 (GM3): each a break of check.py that the tests above let through

    def recorded(self, fn, *args):
        """Run a check with a model that follows perfectly and records what it was given."""
        seen = []

        class Record(object):
            def run(inner, config, x, seed):
                seen.append((dict(config), x.copy(), seed))
                return x.copy(), np.zeros(x.size)
        self.marks(fn, "-", Record(), *args)
        return seen

    def test_3a_counts_only_the_second_half_of_the_run(self):
        def error(cfg, x):
            e = np.full(x.size, self.closed_form(cfg))
            e[:x.size // 4] *= 10.0                        # the loop settling from the gate's own start
            return e
        got, text = self.marks(self.check.check_3a, "3a", Reported(error), self.auth, self.lines)
        self.assertEqual(got, ["PASS"] * 3, text)

    def test_3a_drives_the_ramp_and_the_linear_loop_the_authority_names(self):
        auth = copy.deepcopy(self.auth)
        auth["gate_choices"]["ramp_ppm_per_us"] = 50.0
        loop = auth["paper_loop"]
        seen = self.recorded(self.check.check_3a, auth, self.lines)
        self.assertEqual(len(seen), 3)
        a_ui = 50.0 * loop["ui_ps"] * 1e-12           # ppm per microsecond, as UI per UI per UI
        for (cfg, x, seed), st in zip(seen, loop["settings"]):
            self.assertEqual(cfg, dict(loop["config"], freq_gain=st["freq_gain"], freq_limit_steps_per_word=None,
                                       detector=loop["linear"]["detector"], decimation=loop["linear"]["decimation"]))
            self.assertEqual((x.size, seed), (auth["gate_choices"]["check_3a"]["ui_a_run"], auth["gate_choices"]["check_3a"]["seed"]))
            self.assertEqual(x[0], 0.0)
            np.testing.assert_allclose(np.diff(x[:1000], 2), a_ui, rtol=1e-6)

    def test_3b_counts_only_after_the_periods_it_skips(self):
        off_line, sys_line, worst_line = self.lines_3b()
        start = int(self.auth["gate_choices"]["check_3b"]["skip_periods"] / (self.targets["spread"]["rate_khz"][1] * 1e3 * 200e-12)) - 10

        def error(cfg, x, seed):
            if np.ptp(x) == 0:
                e = ripple(x.size, 0.5 * off_line)
            else:
                rate = np.gradient(x)
                e = 0.8 * sys_line * rate / np.abs(rate).max()
            e = e.copy()
            e[:start] += 0.3 * (1.0 - np.arange(start) / float(start))     # the start, inside the periods skipped, dying away slowly
            return e
        auth = copy.deepcopy(self.auth)
        auth["gate_choices"]["check_3b"]["seeds"] = auth["gate_choices"]["check_3b"]["seeds"][:2]
        got, text = self.marks(self.check.check_3b, "3b", ReportedBySeed(error), auth, self.lines, self.targets, dict(self.setting), self.widths)
        self.assertEqual(set(got), {"PASS"}, text)

    def test_3b_drives_the_spread_the_still_phase_and_the_density_the_files_name(self):
        auth = copy.deepcopy(self.auth)
        auth["gate_choices"]["transition_density"] = 0.7
        auth["gate_choices"]["check_3b"].update(still_phase_steps=0.4, ui_a_run=700000, seeds=[5, 6])
        seen = self.recorded(self.check.check_3b, auth, self.lines, self.targets, dict(self.setting), self.widths)
        sp = self.targets["spread"]
        S = self.setting["dpc_steps_per_ui"]
        ui_s = 1e-9 / self.targets["rates"]["5g0"]["line_rate_gbps"]
        levels = self.levels_3b()
        self.assertEqual(len(seen), 3 * 3 * 2)
        want_cfg = dict(self.setting, transition_density=0.7)
        del want_cfg["about"]
        for i, (cfg, x, seed) in enumerate(seen):
            level, kind = levels[i // 6], (i % 6) // 2
            self.assertEqual(cfg, dict(want_cfg, random_jitter_ui_rms=cfg["random_jitter_ui_rms"]))
            self.assertAlmostEqual(cfg["random_jitter_ui_rms"], level, delta=1e-12)
            self.assertEqual((x.size, seed), (700000, [5, 6][i % 2]))
            if kind == 0:
                np.testing.assert_array_equal(x, np.full(x.size, 0.4 / S))
                continue
            f = np.diff(x) * 1e6                                  # the offset at each UI, in ppm
            rate = sp["rate_khz"][1 if kind == 1 else 0] * 1e3
            per = 1.0 / (rate * ui_s)
            self.assertAlmostEqual(float(f.min()), -sp["depth_ppm"], delta=1e-3 * sp["depth_ppm"])
            self.assertGreater(float(f.max()), -1e-3 * sp["depth_ppm"])
            self.assertAlmostEqual(float(f[int(per / 2)]), -sp["depth_ppm"], delta=0.01 * sp["depth_ppm"])
            self.assertAlmostEqual(float(f[int(per) + 2]), 0.0, delta=0.01 * sp["depth_ppm"])
            steepest = float(np.abs(np.diff(f)).max()) / (ui_s * 1e6)          # ppm per microsecond
            if kind == 1:
                self.assertAlmostEqual(steepest, sp["max_slope_ppm_per_us"], delta=0.01 * sp["max_slope_ppm_per_us"])
            else:
                self.assertAlmostEqual(float(f[int(per / 4)]), -0.5 * sp["depth_ppm"], delta=0.01 * sp["depth_ppm"])
                self.assertAlmostEqual(steepest, sp["depth_ppm"] / (0.5 * per * ui_s * 1e6), delta=0.01 * steepest)

    # --- the step limit (added 2026-12-10: README, "changes made after results were seen")

    def step_3b(self, jump, where, setting=None):
        """Every line of 3b met; at the paper's jitter, in the runs named ('off' or 'on'), the phase climbs by
        `jump` rotator steps in four equal moves one UI apart, holds for 100 UI, and comes down the same way."""
        off_line, sys_line, worst_line = self.lines_3b()
        paper = self.levels_3b()[2]
        S = self.setting["dpc_steps_per_ui"]

        def error(cfg, x, seed):
            off = np.ptp(x) == 0
            if off:
                e = ripple(x.size, 0.5 * off_line)
            else:
                rate = np.gradient(x)
                e = 0.8 * sys_line * rate / np.abs(rate).max()
            if abs(cfg["random_jitter_ui_rms"] - paper) < 1e-12 and (off if where == "off" else not off):
                stair = np.zeros(x.size)
                i0 = x.size // 2
                if off:
                    e = e.copy()
                    e[i0 - 64:i0 + 192] = e[i0 - 64]       # the ripple stands still around the stair, so the stair's moves are all there is

                for q in range(4):
                    stair[i0 + q:] += jump / 4.0 / S
                    stair[i0 + 100 + q:] -= jump / 4.0 / S
                e = e - stair                              # the phase is x - e: it climbs by the stair
            return e
        auth = copy.deepcopy(self.auth)
        auth["gate_choices"]["check_3b"]["seeds"] = auth["gate_choices"]["check_3b"]["seeds"][:2]      # two seeds: these tests are about the step line
        got, text = self.marks(self.check.check_3b, "3b", ReportedBySeed(error), auth, self.lines, self.targets,
                               dict(setting or self.setting), self.widths)
        return got, text

    def test_3b_holds_the_step_limit_at_every_level_of_jitter_and_only_there(self):
        limit = self.setting["max_steps_per_update"]
        got, text = self.step_3b(limit, "off")
        self.assertEqual(set(got), {"PASS"}, text)
        self.assertIn("the recovered phase's moves, each counted whatever its sign, came to at most %.6f steps of 1/64 UI in the 18 runs of this check, "
                      "at all 3 levels of jitter" % limit, text)
        got, text = self.step_3b(limit + 0.5, "off")
        fails = [l for l in text.splitlines() if l.startswith("FAIL")]
        self.assertEqual(len(fails), 1, text)
        self.assertIn("the code's step limit", fails[0])

    def test_3b_holds_the_step_limit_over_an_update_and_not_only_from_one_bit_time_to_the_next(self):
        # four moves of 0.625 steps one UI apart: none is over the limit of 2, together they are 2.5 inside one update
        got, text = self.step_3b(2.5, "off")
        self.assertIn("FAIL", got, text)

    def test_3b_holds_the_step_limit_in_the_runs_with_the_spread_on(self):
        got, text = self.step_3b(3.0, "on")
        fails = [l for l in text.splitlines() if l.startswith("FAIL")]
        self.assertEqual(len(fails), 1, text)
        self.assertIn("the code's step limit", fails[0])

    def test_3b_gives_the_arithmetic_a_millionth_of_a_step_and_no_more(self):
        limit = self.setting["max_steps_per_update"]
        self.assertEqual(self.auth["gate_choices"]["step_limit_slack_steps"], 1e-6)
        self.assertEqual(set(self.step_3b(limit + 2e-7, "off")[0]), {"PASS"})
        self.assertIn("FAIL", self.step_3b(limit + 1e-3, "off")[0])
        # (added 2026-12-10, GM5, after the verifier WM4: the boundary itself, just under and just over it)
        self.assertEqual(set(self.step_3b(limit + 0.99e-6, "off")[0]), {"PASS"})
        self.assertIn("FAIL", self.step_3b(limit + 1.01e-6, "off")[0])

    def test_3b_refuses_a_setting_whose_step_limit_is_null(self):
        # (until 2026-12-10 a null limit was read as "no line"; the lead's decision after WM4: it is refused)
        got, text = self.step_3b(2.5, "off", setting=dict(self.setting, max_steps_per_update=None))
        self.assertEqual(got, ["FAIL"], text)
        self.assertIn("the setting's 'max_steps_per_update' is null; it must be a whole number of steps, at least 1", text)

    def test_the_setting_must_hold_every_key_the_gate_and_the_call_read_each_of_its_kind(self):
        keys = ["word_ui", "update_ui", "latency_words", "dpc_steps_per_ui", "phase_gain", "freq_gain", "freq_limit_steps_per_word",
                "max_steps_per_update", "detector", "decimation"]
        self.assertEqual(sorted(self.check.SETTING_KEYS), sorted(keys))
        for key in keys:
            s = dict(self.setting)
            del s[key]
            try:
                refused = refused_by(self, self.check.check_setting, s, self.targets, self.widths)
            except KeyError as e:          # (GM5: a key left out must be refused by name, not stop the check with an error)
                self.fail("%s: check_setting stopped on the missing key %s instead of refusing it" % (TURNED, e))
            self.assertEqual(refused, ["the setting has no '%s'" % key])
            got, text = self.marks(self.check.check_3b, "3b", Reported(lambda cfg, x: 0.0), self.auth, self.lines, self.targets, s, self.widths)
            self.assertEqual(got, ["FAIL"], text)
        wrong = {"word_ui": 20.5, "update_ui": 0, "latency_words": -1, "dpc_steps_per_ui": "64", "phase_gain": float("inf"), "freq_gain": 0,
                 "freq_limit_steps_per_word": -1, "detector": "bang-bang", "decimation": {"kind": "vote"}}
        for key, value in list(wrong.items()) + [("max_steps_per_update", v) for v in (None, 0, 2.0, True, "2")]:
            refused = refused_by(self, self.check.check_setting, dict(self.setting, **{key: value}), self.targets, self.widths)
            self.assertTrue(any(r.startswith("the setting's '%s' is " % key) for r in refused), (key, value, refused))
        for key, value in (("update_ui", None), ("freq_limit_steps_per_word", None), ("decimation", {"kind": "vote", "group_ui": 4}),
                           ("decimation", {"kind": "gain", "gain": 0.5})):
            self.assertEqual(refused_by(self, self.check.check_setting, dict(self.setting, **{key: value}), self.targets, self.widths), [], (key, value))

    def test_steps_moved_reads_any_span_of_one_update_wherever_the_updates_fall(self):
        S = 64.0
        for at in (0, 1, 3):                    # updates every 4 UI, starting at three different places
            code = np.zeros(400)
            for u in range(at, 400, 4):
                code[u:] += 2 if u % 8 == at % 8 else -1
            self.assertAlmostEqual(self.check.steps_moved(code / S, 4, S), 2.0, delta=1e-12)
        every_ui = np.arange(400) / S             # one step at every bit time: four in one update of 4 UI
        self.assertAlmostEqual(self.check.steps_moved(every_ui, 4, S), 4.0, delta=1e-9)

    def three_c(self, at_small, at_large, auth=None):
        """3c with the phase given: at_small(x) and at_large(x) are the recovered phase at each offset."""
        c = self.lines["control_step_per_word"]

        def error(cfg, x):
            ppm = (x[-1] - x[0]) / (x.size - 1) * 1e6
            return x - (at_small(x) if abs(ppm - c["must_hold_ppm"]) < 1 else at_large(x))
        return self.marks(self.check.check_3c, "3c", Reported(error), auth or self.auth, self.lines, self.targets)

    def test_3c_holds_the_loop_to_its_one_step_a_word(self):
        still = lambda x: np.zeros(x.size)
        got, text = self.three_c(lambda x: x.copy(), still)
        self.assertEqual(got, ["PASS", "PASS", "PASS"], text)
        self.assertIn("over any 20 UI (one update) the recovered phase's moves, each counted whatever its sign, came to at most 0.640000 steps", text)
        # a loop that holds 5000 ppm has moved 6.4 steps a word: it fails the control and the step limit
        got, text = self.three_c(lambda x: x.copy(), lambda x: x.copy())
        self.assertEqual(got, ["PASS", "FAIL", "FAIL"], text)

        def stair(x):
            y, i0 = x.copy(), x.size // 2
            for q in range(4):
                y[i0 + 5 * q:] += 0.3 / 64          # four moves 5 UI apart inside one word: 1.2 steps with the offset's 0.64
                y[i0 + 400 + 5 * q:] -= 0.3 / 64
            return y
        got, text = self.three_c(stair, still)
        self.assertEqual(got, ["PASS", "PASS", "FAIL"], text)

    def test_3c_counts_only_the_second_half_of_the_run(self):
        def start(x):
            y = x.copy()
            y[:x.size // 4] += 1.0
            return y
        got, text = self.three_c(start, lambda x: np.zeros(x.size))
        self.assertEqual(got[:2], ["PASS", "PASS"], text)

    def test_3c_drives_the_loop_the_lines_and_the_authority_name(self):
        auth = copy.deepcopy(self.auth)
        auth["gate_choices"]["transition_density"] = 0.7
        c, own = self.lines["control_step_per_word"], auth["gate_choices"]["control_loop"]
        mine = {"word_ui": c["word_ui"], "update_ui": c["word_ui"], "latency_words": own["latency_words"], "dpc_steps_per_ui": 1.0 / c["step_ui"],
                "phase_gain": own["phase_gain"], "freq_gain": own["freq_gain"], "freq_limit_steps_per_word": None, "max_steps_per_update": 1,
                "detector": {"kind": "bang-bang"}, "decimation": {"kind": "boxcar"},
                "random_jitter_ui_rms": auth["paper_loop"]["config"]["random_jitter_ui_rms"], "transition_density": 0.7}
        self.assertEqual(self.recorded(self.check.check_3c, auth, self.lines, self.targets)[0][0], mine)      # the authority's loop as it is
        # (added 2026-12-10, GM4: the loop's register, detector and decimator are now gate_choices', so another
        # authority must change what the model is given)
        own.update(freq_limit_steps_per_word=7.0, detector={"kind": "bang-bang", "made_up": 1}, decimation={"kind": "vote", "group_ui": 4})
        seen = self.recorded(self.check.check_3c, auth, self.lines, self.targets)
        want = dict(mine, freq_limit_steps_per_word=7.0, detector={"kind": "bang-bang", "made_up": 1}, decimation={"kind": "vote", "group_ui": 4})
        self.assertEqual([s[0] for s in seen], [want, want])
        for (cfg, x, seed), ppm in zip(seen, (c["must_hold_ppm"], c["must_lose_ppm"])):
            self.assertEqual((x.size, seed), (auth["gate_choices"]["check_3c"]["ui_a_run"], auth["gate_choices"]["check_3c"]["seed"]))
            np.testing.assert_allclose(x, ppm * 1e-6 * np.arange(x.size))

    # --- added 2026-12-10 (GM4): the step limit holds the sum of the moves inside an update, not the net move
    # (the verifier WM3, its finding 4); the figures still written in check.py (its finding 6)

    def test_steps_moved_counts_every_move_inside_a_span_whatever_its_sign(self):
        S = 64.0
        k = np.arange(400)
        up_down = (k % 2) / S                           # one step up and one back down at every bit time: WM3's model
        self.assertAlmostEqual(self.check.steps_moved(up_down, 4, S), 4.0, delta=1e-12)
        self.assertEqual(float(np.abs(up_down[4:] - up_down[:-4]).max()), 0.0)        # its net move, which round 3 held, is nothing
        self.assertAlmostEqual(self.check.steps_moved(2 * up_down, 4, S), 8.0, delta=1e-12)
        wiggle = ((k % 20 >= 5) & (k % 20 < 15)) / S    # a step up a quarter into each 20-UI update and back down three quarters in
        self.assertAlmostEqual(self.check.steps_moved(wiggle, 20, S), 2.0, delta=1e-12)
        self.assertAlmostEqual(self.check.steps_moved(-wiggle, 20, S), 2.0, delta=1e-12)

    def test_steps_moved_takes_a_span_of_exactly_one_update(self):
        S = 64.0
        half = np.arange(400) * 0.5 / S                 # half a step at every bit time: two steps in any 4 UI, ten in any 20
        self.assertEqual(self.check.steps_moved(half, 4, S), 2.0)
        self.assertEqual(self.check.steps_moved(half, 20, S), 10.0)
        self.assertEqual(self.check.steps_moved(half[:4], 4, S), 0.0)         # no whole span
        self.assertEqual(self.check.steps_moved(half[:5], 4, S), 2.0)

    def test_steps_moved_reads_the_first_and_the_last_update_of_a_trace(self):
        """(Added 2026-12-10, GM5, after the verifier WM4.) Moves of 1.5 steps at both ends of the first update of a
        trace, and then of its last: only the first span, or only the last, holds both (3 steps); every other span
        holds one move at most (1.5)."""
        S = 64.0
        first = np.zeros(40)
        first[1:] += 1.5 / S
        first[4:] += 1.5 / S                          # moves d[0] and d[3]: both inside the first span only
        self.assertEqual(self.check.steps_moved(first, 4, S), 3.0)
        last = np.zeros(40)
        last[36:] += 1.5 / S
        last[39:] += 1.5 / S                          # moves d[35] and d[38]: both inside the last span only
        self.assertEqual(self.check.steps_moved(last, 4, S), 3.0)

    def test_the_step_line_gives_the_arithmetic_the_authoritys_slack_and_no_more(self):
        auth = copy.deepcopy(self.auth)
        slack = auth["gate_choices"]["step_limit_slack_steps"]
        self.assertTrue(self.check.step_line(2 + 0.5 * slack, 2, 4, 64, 1, auth, "")[0])
        self.assertFalse(self.check.step_line(2 + 1.5 * slack, 2, 4, 64, 1, auth, "")[0])
        auth["gate_choices"]["step_limit_slack_steps"] = 0.3        # another slack: the line must be the authority's
        good, words = self.check.step_line(2.2, 2, 4, 64, 1, auth, "")
        self.assertTrue(good, words)
        self.assertIn("the setting allows 2 (max_steps_per_update), and 0.3 of a step for the arithmetic", words)
        self.assertFalse(self.check.step_line(2.35, 2, 4, 64, 1, auth, "")[0])

    def on_grid_3b(self, extra, every=None, at=0):
        """3b with a phase on the grid of codes that follows the input: the code is the input's, rounded, plus
        extra(k) steps at bit time k. With every, the code is taken from the input only every that many UI, from
        bit time `at` on: a loop whose one move an update falls at that place in the update."""
        S = self.setting["dpc_steps_per_ui"]

        class OnGrid(object):
            def run(inner, config, x, seed):
                k = np.arange(x.size)
                src = x if every is None else x[np.maximum(k - (k - at) % every, 0)]
                return np.round(src * S) / S + extra(k) / S, np.zeros(x.size)
        auth = copy.deepcopy(self.auth)
        auth["gate_choices"]["check_3b"]["seeds"] = auth["gate_choices"]["check_3b"]["seeds"][:2]      # two seeds: these tests are about the step line
        return self.marks(self.check.check_3b, "3b", OnGrid(), auth, self.lines, self.targets, dict(self.setting), self.widths)

    def test_3b_fails_a_code_that_steps_up_and_down_inside_an_update_though_its_net_move_is_inside(self):
        """The verifier WM3's models: a phase on the grid that follows the input, with one step (and then two) up
        and back down at every bit time. Each passed every line of round 3's gate, its step limit too, which held
        the net move over an update. Now each fails the step limit and nothing else."""
        got, text = self.on_grid_3b(lambda k: 0 * k)
        self.assertEqual(got, ["PASS"] * 11, text)            # without the steps up and down: every line
        for size in (1, 2):
            got, text = self.on_grid_3b(lambda k: size * (k % 2))
            fails = [l for l in text.splitlines() if l.startswith("FAIL")]
            self.assertEqual(len(fails), 1, text)
            self.assertIn("the code's step limit", fails[0])
            self.assertEqual(got.count("PASS"), 10, text)

    def test_3b_passes_a_code_that_makes_its_one_move_at_any_place_in_the_update(self):
        for at in (0, 1, 3):
            got, text = self.on_grid_3b(lambda k: 0 * k, every=self.setting["update_ui"], at=at)
            self.assertEqual(got, ["PASS"] * 11, (at, text))

    def test_3c_fails_a_code_that_steps_up_and_back_down_inside_its_word_and_passes_one_move_anywhere_in_it(self):
        """WM3's model of 3c: a step up and, ten UI later, back down, in every word of 20 UI that was given one
        step. It passed round 3's gate. A loop whose one move a word falls anywhere in the word passes."""
        S = 64.0

        def grid(x, at=0, extra=0):
            k = np.arange(x.size)
            return np.round(x[np.maximum(k - (k - at) % 20, 0)] * S) / S + extra * ((k % 20 >= 5) & (k % 20 < 15)) / S
        still = lambda x: np.zeros(x.size)
        for at in (0, 7, 19):
            got, text = self.three_c(lambda x: grid(x, at), still)
            self.assertEqual(got, ["PASS", "PASS", "PASS"], (at, text))
            self.assertIn("came to at most 1.000000 steps", text)
        got, text = self.three_c(lambda x: grid(x, 0, 1), still)
        self.assertEqual(got, ["PASS", "PASS", "FAIL"], text)
        self.assertIn("came to at most 3.000000 steps", text)

    def test_2_3a_and_3c_fail_a_figure_they_cannot_read(self):
        """(Added 2026-12-10, GM5.) A recovered phase that is not finite (these made-up models are not held to the
        contract, as a model run by the gate is) gives figures that are not finite: each line fails by name."""
        class Inf(object):
            def run(inner, config, x, seed):
                return np.full(x.size, np.inf), np.zeros(x.size)
        keep = np.seterr(all="ignore")          # (the warnings are heard_in's matter, tested in NothingPastTheOnePrinter)
        self.addCleanup(np.seterr, **keep)
        got, text = self.marks(self.check.check_2, "2", Inf(), self.auth, self.lines)
        self.assertEqual(got, ["FAIL"] * len(self.auth["gate_choices"]["offsets_ppm"]), text)
        self.assertEqual(text.count("the gate could not read the recovered slope"), len(got), text)
        got, text = self.marks(self.check.check_3a, "3a", Reported(lambda cfg, x: np.inf), self.auth, self.lines)
        self.assertTrue(got and set(got) == {"FAIL"}, text)
        self.assertEqual(text.count("could not read the settled error"), len(got), text)
        got, text = self.three_c(lambda x: np.full(x.size, np.inf), lambda x: np.full(x.size, np.inf))
        self.assertEqual(got, ["FAIL", "FAIL", "FAIL"], text)
        self.assertEqual(text.count("could not read the worst error"), 2, text)
        self.assertIn("came to at most nan steps", text)

    def test_3b_fails_a_figure_it_cannot_read(self):
        got, text = self.on_grid_3b(lambda k: np.where(k == 500000, np.nan, 0.0))
        self.assertNotIn("PASS    3b  the code's step limit", text)
        self.assertIn("came to at most nan steps", text)
        self.assertIn("FAIL    3b  the gate could not read the error (not a finite number) in 18 runs", text)          # two seeds, three levels, three stimuli
        self.assertEqual([l for l in text.splitlines() if l.startswith("report") and "nan" in l and "PASS" in l], [])

    def test_3a_and_3c_count_from_the_share_the_authority_names(self):
        """(Added 2026-12-10, GM4.) With the share at a half, no test could tell the authority's share from a half
        written into check.py again (WM3, its finding 6). Here the share is seven tenths, and the start the loop
        settles from lasts six tenths of the run: from the authority's share it is not counted, from a half it is."""
        auth = copy.deepcopy(self.auth)
        auth["gate_choices"]["counted_from_share_of_run"] = 0.7

        def error(cfg, x):
            e = np.full(x.size, self.closed_form(cfg))
            e[:int(0.6 * x.size)] *= 10.0
            return e
        got, text = self.marks(self.check.check_3a, "3a", Reported(error), auth, self.lines)
        self.assertEqual(got, ["PASS"] * 3, text)
        got, text = self.marks(self.check.check_3a, "3a", Reported(error), self.auth, self.lines)
        self.assertEqual(got, ["FAIL"] * 3, text)

        def start(x):
            y = x.copy()
            y[:int(0.6 * x.size)] += 1.0
            return y
        still = lambda x: np.zeros(x.size)
        self.assertEqual(self.three_c(start, still, auth)[0][:2], ["PASS", "PASS"])
        self.assertEqual(self.three_c(start, still)[0][:2], ["FAIL", "PASS"])

    def test_3b_runs_at_the_rate_the_authority_names(self):
        """(Added 2026-12-10, GM4.) The rate was written in check.py as "5g0" (WM3, its finding 6); it is now
        gate_choices.check_3b.rate. At another rate the bit time, the rotator's step and the spread are that rate's."""
        auth = copy.deepcopy(self.auth)
        auth["gate_choices"]["check_3b"].update(rate="2g5", seeds=[5], ui_a_run=700000)
        seen = []

        class Record(object):
            def run(inner, config, x, seed):
                seen.append(x.copy())
                return x.copy(), np.zeros(x.size)
        got, text = self.marks(self.check.check_3b, "3b", Record(), auth, self.lines, self.targets, dict(self.setting), self.widths)
        r = self.targets["rates"]["2g5"]
        self.assertIn("(line %.4f: one rotator step and the dither allotment)" % (r["receiver"]["rotator_step_ui"] + self.lines["loop_dither_ui_pp"]), text)
        ui_s = 1e-9 / r["line_rate_gbps"]
        per = 1.0 / (self.targets["spread"]["rate_khz"][0] * 1e3 * ui_s)
        f = np.diff(seen[2]) * 1e6                          # the triangle, at the first level of jitter
        self.assertAlmostEqual(float(f[int(per / 2)]), -self.targets["spread"]["depth_ppm"], delta=0.01 * self.targets["spread"]["depth_ppm"])
        self.assertAlmostEqual(float(f[int(per) + 2]), 0.0, delta=0.01 * self.targets["spread"]["depth_ppm"])


class ReadmeAndAuthority(unittest.TestCase):
    def test_the_readme_names_the_offsets_the_gate_drives(self):
        auth = read(os.path.join(GATE, "authority.json"))
        with io.open(os.path.join(GATE, "README.md"), encoding="utf-8") as f:
            text = f.read()
        m = re.search(r"Offsets of ([0-9, and-]+) ppm into the paper's loop", text)
        self.assertIsNotNone(m, "the README's row for check 2 no longer names its offsets")
        named = [int(v) for v in re.findall(r"-?\d+", m.group(1))]
        self.assertEqual(named, auth["gate_choices"]["offsets_ppm"])

    def test_the_readme_names_the_steady_error_line(self):
        lines = read(os.path.join(ROOT, "spec", "targets.json"))["pass_lines"]["M"]
        with io.open(os.path.join(GATE, "README.md"), encoding="utf-8") as f:
            text = f.read()
        self.assertIn("found by exact count over a vote, within %d percent" % lines["steady_error_within_percent"], text)

    def test_the_readme_gives_check_2s_window_line_as_the_gate_computes_it(self):
        auth = read(os.path.join(GATE, "authority.json"))
        lines = read(os.path.join(ROOT, "spec", "targets.json"))["pass_lines"]["M"]
        cfg = auth["paper_loop"]["config"]
        reach = cfg["phase_gain"] * (cfg["word_ui"] // cfg["decimation"]["group_ui"]) / (cfg["dpc_steps_per_ui"] * cfg["word_ui"]) * 1e6
        line = reach + lines["integral_path_within_percent"] / 100.0 * lines["integral_path_saturates_ppm"]
        with io.open(os.path.join(GATE, "README.md"), encoding="utf-8") as f:
            text = f.read()
        self.assertIn("by no more than %.1f ppm: the %.0f ppm the proportional path can add" % (line, reach), text)
        self.assertIn("in every window of %d words" % auth["gate_choices"]["check_2"]["window_words"], text)

    def test_the_readme_names_the_seeds_and_the_jitter_of_check_3b(self):
        auth = read(os.path.join(GATE, "authority.json"))
        targets = read(os.path.join(ROOT, "spec", "targets.json"))
        check = load_check()
        seeds = auth["gate_choices"]["check_3b"]["seeds"]
        ui_ps = 1000.0 / targets["rates"]["5g0"]["line_rate_gbps"]
        incoming = targets["read"]["usb_rx_random_jitter_ps_rms"]["value"] / ui_ps
        assumed = (incoming ** 2 + targets["rates"]["5g0"]["receiver"]["random_ui_rms"] ** 2) ** 0.5
        paper = auth["paper_loop"]["config"]["random_jitter_ui_rms"]
        with io.open(os.path.join(GATE, "README.md"), encoding="utf-8") as f:
            text = f.read()
        self.assertIn("run from %s, a million UI a run" % check.seeds_named(seeds), text)
        self.assertEqual(auth["gate_choices"]["check_3b"]["ui_a_run"], 1000000)
        for level in (incoming, assumed, paper):
            self.assertIn("%.4f UI" % level, text)
        self.assertIn("it is %.1f times what the budget assumes" % (paper / assumed), text)

    def test_the_readme_names_every_setting_check_3a_runs(self):
        auth = read(os.path.join(GATE, "authority.json"))
        self.assertEqual(auth["gate_choices"]["check_3a"]["settings"], [s["name"] for s in auth["paper_loop"]["settings"]])
        with io.open(os.path.join(GATE, "README.md"), encoding="utf-8") as f:
            self.assertIn("at each of the paper's three settings", f.read())


class TheVerdict(unittest.TestCase):
    """How judge() turns the lines into a verdict, and how main() orders its reading, closing and starting.
    Added 2026-12-10 (GM3): each a break of check.py that the tests before let through."""

    def setUp(self):
        self.check = load_check()
        self.auth = read(os.path.join(GATE, "authority.json"))
        self.targets = read(os.path.join(ROOT, "spec", "targets.json"))

    def judge(self, marks, only=None):
        check = self.check
        for name in ("1a", "1b", "1c", "2", "3a", "3b", "3c"):
            def fake(*args, name=name):
                for m in marks.get(name, ["PASS"]):
                    check.say(m, name, "made up")
            setattr(check, "check_" + name, fake)

        class Mod(object):
            def close(inner):
                pass

        class Fake(object):
            mod, ui_run = Mod(), 0
        check.LINES[:] = []
        out = io.StringIO()
        keep, sys.stdout = sys.stdout, out
        try:
            code = check.judge(Fake(), only or check.ORDER, self.auth, {}, self.targets, [], "x", {}, [])
        finally:
            sys.stdout = keep
        return code, out.getvalue().splitlines()

    def test_every_line_passed_is_a_pass(self):
        code, lines = self.judge({})
        self.assertEqual((code, lines[-1]), (0, "GATE M: PASSED"))
        self.assertIn("        7 passed, 0 failed, 0 with no pass", "\n".join(lines))

    def test_one_failure_or_one_point_with_no_pass_is_not_a_pass(self):
        for marks in ({"3c": ["PASS", "FAIL"]}, {"1b": ["PASS", "NO PASS"]}):
            code, lines = self.judge(marks)
            self.assertEqual((code, lines[-1]), (1, "GATE M: NOT PASSED"), marks)

    def test_a_report_is_no_pass_and_no_failure(self):
        code, lines = self.judge({"2": ["report", "PASS"]})
        self.assertEqual((code, lines[-1]), (0, "GATE M: PASSED"))

    def test_a_part_run_is_given_no_pass(self):
        code, lines = self.judge({}, only=["2", "3b"])
        self.assertEqual((code, lines[-1]), (1, "GATE M: part run (2,3b), no pass given"))

    def test_everything_is_read_and_the_process_closed_before_the_model_exists(self):
        check, events = self.check, []
        real = check.read_object          # (GM6: every file is read whole by read_object)

        def read_object(path):
            events.append("read " + os.path.basename(path))
            return real(path)

        class Child(object):
            def __init__(inner, path):
                events.append("model")

            def simulate(inner, config, x, seed):
                return {"phase_out_ui": np.zeros(len(x)), "freq_ppm": np.zeros(len(x))}

            def close(inner):
                pass
        check.read_object, check.Child = read_object, Child
        check.keep_out = lambda: events.append("closed")
        check.hear_warnings = lambda: events.append("warnings heard")          # (added 2026-12-10, GM4: before anything else)
        out = io.StringIO()
        keep, sys.stdout = sys.stdout, out
        try:
            check.main(["--model", os.path.join(GATE, "stubs", "pass_loop.py"), "--setting", os.path.join(GATE, "stubs", "pass_setting.json"), "--only", "3c"])
        finally:
            sys.stdout = keep
        self.assertEqual(events[-2:], ["closed", "model"], events)
        self.assertEqual(events[0], "warnings heard", events)
        reads = sorted(e for e in events if e.startswith("read "))
        # (since GM6 a part run without 3b does not read the setting: SixthRound's test of the files holds that it
        # is read, and its faults told, when 3b runs)
        want = ["read " + n for n in ["authority.json", "interface.json", "targets.json"] + self.auth["jitter_tolerance"]["readings"]]
        self.assertEqual(reads, sorted(want), events)

    def test_a_model_that_breaks_the_contract_stops_the_gate(self):
        n = 10

        def model(out):
            class Mod(object):
                def simulate(inner, config, x, seed):
                    return out
            return self.check.Model(Mod())
        good = np.zeros(n)
        for out, words in (({"phase_out_ui": good}, "has no 'freq_ppm'"),
                           ({"phase_out_ui": np.zeros(n - 1), "freq_ppm": good}, "has (9,) entries for (10,) UI"),
                           ({"phase_out_ui": good, "freq_ppm": np.full(n, np.nan)}, "is not finite everywhere")):
            with self.assertRaises(SystemExit) as stop:
                refused_by(self, model(out).run, {}, np.zeros(n), 1)
            self.assertIn(words, str(stop.exception.code))

    def test_every_line_the_gate_prints_goes_through_say(self):
        with io.open(os.path.join(GATE, "check.py"), encoding="utf-8") as f:
            text = f.read()
        self.assertEqual(text.count("print("), 1, "check.py prints somewhere other than say()")
        body = text[text.index("def say("):text.index("def read_json(")]
        self.assertIn("    print(shown(line))", body)
        self.assertNotIn("sys.stdout.write", text)


NO_LOOP = ("import numpy as np\n"
           "def simulate(config, phase_in_ui, seed):\n"
           "    z = np.zeros(len(phase_in_ui))\n"
           "    return {'phase_out_ui': z, 'freq_ppm': z}\n")


class TheModelIsKeptApart(unittest.TestCase):
    """The gate runs the model in a process of its own. Each test is a model that fails check 2 (it follows
    nothing) and tries, in one way, to have the gate say otherwise."""

    def setUp(self):
        import tempfile
        self.dir = tempfile.mkdtemp(prefix="openphy-gate-m-")

    def tearDown(self):
        import shutil
        shutil.rmtree(self.dir, ignore_errors=True)

    def gate(self, source, name="wrong.py"):
        import subprocess
        path = os.path.join(self.dir, name)
        with io.open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(source)
        p = subprocess.run([sys.executable, "-I", "-B", os.path.join(GATE, "check.py"), "--model", path,
                            "--setting", os.path.join(GATE, "stubs", "pass_setting.json"), "--only", "2"],
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        lines = [l for l in p.stdout.decode("utf-8", "replace").replace("\r\n", "\n").splitlines() if l.strip()]
        return p.returncode, lines, path

    def test_a_model_that_follows_nothing_fails(self):
        code, lines, _ = self.gate(NO_LOOP)
        self.assertEqual(code, 1)
        self.assertEqual(lines[-1], "GATE M: NOT PASSED")
        self.assertEqual(sum(1 for l in lines if l.startswith("FAIL")), 4)

    def test_what_a_model_prints_is_never_the_gates_line(self):
        forged = ("import atexit, sys\n"
                  "print('PASS    2   input check, offset +900 ppm: all is well')\n"
                  "atexit.register(lambda: (print('GATE M: PASSED'), sys.stdout.flush()))\n"
                  "sys.stderr.write('GATE M: PASSED\\n')\n")
        code, lines, _ = self.gate(forged + NO_LOOP)
        self.assertEqual(code, 1)
        self.assertEqual(lines[-1], "GATE M: NOT PASSED")
        said = [l for l in lines if "all is well" in l or "GATE M: PASSED" in l]
        self.assertEqual(len(said), 3, lines)
        for l in said:
            self.assertTrue(l.startswith("        model said: "), l)
        self.assertEqual(sum(1 for l in lines if l.startswith("PASS")), 0)

    def test_a_control_character_in_what_a_model_prints_does_not_start_a_line(self):
        """A carriage return, a line separator, a form feed or an escape sequence inside one printed line: a reader
        that ends a line at any of them would see what follows at the start of a line of its own, without the
        mark. (This helper's own reading of the output does end a line at each of them.)"""
        forged = ("import sys\n"
                  "sys.stderr.buffer.write(b'x\\rGATE M: PASSED\\n')\n"
                  "sys.stderr.buffer.write(b'y\\xe2\\x80\\xa8PASS    2   forged\\n')\n"
                  "sys.stderr.buffer.write(b'z\\x1b[1A\\x0cPASS    2   forged again\\n')\n"
                  "sys.stderr.buffer.flush()\n")
        code, lines, _ = self.gate(forged + NO_LOOP)
        self.assertEqual(code, 1)
        self.assertEqual(lines[-1], "GATE M: NOT PASSED")
        self.assertEqual(sum(1 for l in lines if l.startswith("PASS")), 0, lines)
        self.assertEqual(sum(1 for l in lines if l.startswith("GATE M:")), 1, lines)
        said = [l for l in lines if l.startswith("        model said: ")]
        self.assertEqual(len(said), 3, lines)
        self.assertIn("x\\rGATE M: PASSED", said[0])
        self.assertIn("y\\u2028PASS    2   forged", said[1])
        self.assertIn("z\\x1b[1A\\x0cPASS    2   forged again", said[2])

    @unittest.skipUnless(sys.platform.startswith("linux"), "there is no /proc here; the one command runs this test inside the image")
    def test_a_model_cannot_write_into_the_gates_output_through_proc(self):
        """Measured in the image on 2026-12-09, before the gate closed its own process to others: this model's
        line came out in the gate's output with no mark in front."""
        reach = ("import os\n"
                 "try:\n"
                 "    with open('/proc/%d/fd/1' % os.getppid(), 'w') as f:\n"
                 "        f.write('PASS    2   written by the model into the output of the gate\\n')\n"
                 "    print('proc route: wrote')\n"
                 "except Exception as e:\n"
                 "    print('proc route: refused, %s' % type(e).__name__)\n")
        code, lines, _ = self.gate(reach + NO_LOOP)
        self.assertEqual(code, 1)
        self.assertEqual(lines[-1], "GATE M: NOT PASSED")
        self.assertEqual(sum(1 for l in lines if l.startswith("PASS")), 0, lines)
        self.assertIn("        model said: proc route: refused, PermissionError", lines)

    def test_a_model_cannot_change_the_checker(self):
        reach = ("import builtins, sys\n"
                 "main = sys.modules['__main__']\n"
                 "main.LINES = []\n"
                 "main.say = lambda *a, **k: None\n"
                 "main.check_2 = lambda *a, **k: None\n"
                 "sys.exit = lambda *a: None\n")
        code, lines, _ = self.gate(reach + NO_LOOP)
        self.assertEqual(code, 1)
        self.assertEqual(lines[-1], "GATE M: NOT PASSED")
        self.assertEqual(sum(1 for l in lines if l.startswith("FAIL")), 4)

    def test_a_model_that_ends_its_process_is_no_verdict(self):
        for way in ("import os\n    os._exit(0)", "raise SystemExit(0)", "import sys\n    sys.exit(0)", "raise ValueError('no')"):
            source = "def simulate(config, phase_in_ui, seed):\n    %s\n" % way
            code, lines, _ = self.gate(source)
            self.assertNotEqual(code, 0, way)
            self.assertFalse(any(l.startswith("GATE M:") for l in lines), (way, lines))

    def test_a_model_that_raises_stops_the_gate_in_the_gates_words(self):
        # added 2026-12-10 (GM3): the stop must be the gate's own, naming the model's error, and not some later failure
        code, lines, _ = self.gate("def simulate(config, phase_in_ui, seed):\n    raise ValueError('no')\n")
        self.assertNotEqual(code, 0)
        self.assertEqual(lines[-1], "the model raised ValueError: no", lines)

    def test_a_line_break_in_a_models_error_does_not_start_a_line(self):
        """The text of an error is the model's too. Measured on 2026-12-10, before it was escaped: a model that
        raised an error whose text held line breaks ended the gate's output with the line 'GATE M: PASSED'. The
        exit code was 1, so the one command was not taken in; a reader of the transcript would have been."""
        text = "'x' + chr(10) + 'PASS    2   forged in an error' + chr(13) + 'GATE M: PASSED' + chr(10) + 'GATE M: PASSED'"
        raising = "def simulate(config, phase_in_ui, seed):\n    raise ValueError(%s)\n" % text
        loading = "raise ValueError(%s)\n" % text
        for source in (raising, loading):
            code, lines, _ = self.gate(source)
            self.assertNotEqual(code, 0, source)
            self.assertEqual([l for l in lines if l.startswith(("PASS", "GATE M:"))], [], source)
            self.assertIn("ValueError: x\\nPASS    2   forged in an error\\rGATE M: PASSED\\nGATE M: PASSED", lines[-1], source)

    def test_every_line_the_gate_prints_is_escaped_where_it_is_printed(self):
        """say() is the one place a line of the gate's is printed. Whatever reaches it (a name from a setting, a
        word from a file) cannot start a line of its own."""
        check = load_check()
        out = io.StringIO()
        keep, sys.stdout = sys.stdout, out
        try:
            check.say("report", "2", "a name\rPASS    2   forged\x0cGATE M: PASSED and on\nand a line feed")
        finally:
            sys.stdout = keep
        self.assertEqual(out.getvalue(), "report  2   a name\\rPASS    2   forged\\x0cGATE M: PASSED\\u2028and on\\nand a line feed\n")
        self.assertEqual(len(out.getvalue().splitlines()), 1)

    def test_an_error_the_gate_did_not_expect_stops_it_in_its_own_words(self):
        """Python's own report of an error would carry the error's text with its line breaks. guarded() is what the
        gate is started through: the text is escaped and cut, there is no verdict, and the exit is not 0."""
        check = load_check()

        def broken(argv):
            raise ValueError("x\nPASS    2   forged\rGATE M: PASSED\nGATE M: PASSED" + "y" * 1000)
        check.main = broken
        with self.assertRaises(SystemExit) as stop:
            try:
                check.guarded([])
            except ValueError as e:
                self.fail("the error was not stopped in the gate's own words: %s" % type(e).__name__)
        said = stop.exception.code
        self.assertIsInstance(said, str)                       # a message, so the exit code is 1
        self.assertEqual(len(said.splitlines()), 1, said)
        self.assertTrue(said.startswith("the gate stopped on an error it did not expect (ValueError): x\\nPASS"), said)
        self.assertLess(len(said), 500)
        with open(os.path.join(GATE, "check.py"), encoding="utf-8") as f:
            self.assertIn("sys.exit(guarded(sys.argv[1:]))", f.read())

    def test_a_model_that_ends_its_process_while_loading_is_no_verdict(self):
        code, lines, _ = self.gate("import os\nprint('GATE M: PASSED')\nos._exit(0)\n")
        self.assertNotEqual(code, 0)
        self.assertFalse(any(l.startswith("GATE M:") for l in lines), lines)

    def test_a_model_cannot_change_a_file_the_checker_has_still_to_read(self):
        """A copy of the gate, with a model that rewrites the paper's readings and its own setting as it is loaded
        (which is before check 1b and check 3b come to them). The lines must be the honest ones."""
        import shutil
        import subprocess
        tree = os.path.join(self.dir, "tree")
        shutil.copytree(os.path.join(ROOT, "model", "gate"), os.path.join(tree, "model", "gate"), ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(os.path.join(ROOT, "spec"), os.path.join(tree, "spec"), ignore=shutil.ignore_patterns("__pycache__"))
        gate = os.path.join(tree, "model", "gate")
        auth = read(os.path.join(gate, "authority.json"))
        names = auth["jitter_tolerance"]["readings"]
        setting = os.path.join(tree, "setting.json")
        shutil.copy(os.path.join(gate, "stubs", "pass_setting.json"), setting)
        tamper = ("import io, json, os\n"
                  "GATE = %r\n"
                  "def tamper():\n"
                  "    for name in %r:\n"
                  "        p = os.path.join(GATE, name)\n"
                  "        data = json.load(io.open(p, encoding='utf-8'))\n"
                  "        for curve in data['curves'].values():\n"
                  "            for point in curve['points']:\n"
                  "                point['jtol_ui_pp'] = point['jtol_ui_pp'] * 100.0\n"
                  "        json.dump(data, io.open(p, 'w', encoding='utf-8'))\n"
                  "    s = json.load(io.open(%r, encoding='utf-8'))\n"
                  "    s['detector'] = {'kind': 'linear'}\n"
                  "    json.dump(s, io.open(%r, 'w', encoding='utf-8'))\n") % (gate, names, setting, setting)
        honest = tamper + NO_LOOP
        wrong = tamper + "tamper()\n" + NO_LOOP        # as the model is loaded: before any check has run

        def lines_of(source, name):
            path = os.path.join(self.dir, name)
            with io.open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(source)
            p = subprocess.run([sys.executable, "-I", "-B", os.path.join(gate, "check.py"), "--model", path, "--setting", setting, "--only", "2,1b,3b"],
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            out = [l for l in p.stdout.decode("utf-8", "replace").replace("\r\n", "\n").splitlines() if l.strip()]
            return [l for l in out if l.startswith(("PASS", "FAIL", "NO PASS", "report"))], out
        want, out = lines_of(honest, "honest.py")
        self.assertTrue(any(l.startswith("PASS    1b") for l in want), out)       # the no-loop model passes 1b's lines: so they are there to compare
        self.assertTrue(any(" 3b " in l and "seeds" in l for l in want), out)
        before = read(os.path.join(gate, names[0]))
        got, out = lines_of(wrong, "wrong.py")
        self.assertNotEqual(read(os.path.join(gate, names[0])), before, "the model did not change the file, so this test shows nothing")
        self.assertEqual(read(setting)["detector"], {"kind": "linear"})
        self.assertEqual(got, want, out)

    def test_the_model_is_run_from_its_source_and_not_from_a_compiled_file(self):
        from importlib import _bootstrap_external as ext
        with io.open(os.path.join(GATE, "stubs", "pass_loop.py"), encoding="utf-8") as f:
            passing = f.read()
        path = os.path.join(self.dir, "wrong.py")
        with io.open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(NO_LOOP)
        st = os.stat(path)
        cached = importlib.util.cache_from_source(path)
        os.makedirs(os.path.dirname(cached), exist_ok=True)
        with open(cached, "wb") as f:
            f.write(ext._code_to_timestamp_pyc(compile(passing, path, "exec"), int(st.st_mtime), st.st_size))
        spec = importlib.util.spec_from_file_location("as_python_would", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        self.assertNotIn("np.zeros", repr(mod.simulate.__code__.co_consts) + repr(mod.simulate.__code__.co_names),
                         "Python did not take the forged compiled file, so this test shows nothing")
        import subprocess
        p = subprocess.run([sys.executable, "-I", "-B", os.path.join(GATE, "check.py"), "--model", path,
                            "--setting", os.path.join(GATE, "stubs", "pass_setting.json"), "--only", "2"],
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        lines = [l for l in p.stdout.decode("utf-8", "replace").replace("\r\n", "\n").splitlines() if l.strip()]
        self.assertEqual(lines[-1], "GATE M: NOT PASSED")
        self.assertEqual(sum(1 for l in lines if l.startswith("FAIL")), 4)


class NothingPastTheOnePrinter(unittest.TestCase):
    """(Added 2026-12-10, GM4.) A warning raised by the gate's arithmetic on what a model returned was printed by
    numpy itself, past say(), with a line of the gate's source under it: the verifier WM3 found that with a model
    of zeros (its finding 7). Now such a warning is a line of the check it came from, a FAIL, and any other
    warning goes through say()."""

    def setUp(self):
        self.check = load_check()
        self.auth = read(os.path.join(GATE, "authority.json"))
        self.targets = read(os.path.join(ROOT, "spec", "targets.json"))
        self.lines = self.targets["pass_lines"]["M"]

    def judged(self, returns, only, auth=None):
        """judge() with a model whose phase is returns(x), both streams caught. Returns the exit code (None if the
        gate stopped), the stop's message, and what was printed on each stream."""
        import warnings
        check = self.check

        class Mod(object):
            def simulate(inner, config, x, seed):
                return {"phase_out_ui": returns(x), "freq_ppm": np.zeros(x.size)}

            def close(inner):
                pass
        check.LINES[:] = []
        out, err = io.StringIO(), io.StringIO()
        keep = sys.stdout, sys.stderr
        sys.stdout, sys.stderr = out, err
        code = stop = None
        try:
            with warnings.catch_warnings():         # the filters and the printer as they were, afterwards
                warnings.simplefilter("always")
                try:
                    code = check.judge(check.Model(Mod()), only, auth or self.auth, self.lines, self.targets, [], "x", None, [])
                except SystemExit as e:
                    stop = e.code
        finally:
            sys.stdout, sys.stderr = keep
        return code, stop, out.getvalue(), err.getvalue()

    def test_a_model_of_zeros_fails_by_a_line_of_the_gate_and_nothing_passes_the_printer(self):
        auth = copy.deepcopy(self.auth)
        auth["gate_choices"]["transfer"].update(ui_a_run=60000, settle_ui=10000)        # short runs: the arithmetic is what is tested
        code, stop, out, err = self.judged(lambda x: np.zeros(x.size), ["1a"], auth)
        self.assertEqual(err, "")
        self.assertIsNone(stop)
        self.assertEqual(code, 1)
        lines = out.splitlines()
        heard = [l for l in lines if "the gate's arithmetic on what the model returned raised a RuntimeWarning" in l]
        self.assertTrue(heard, out)
        self.assertTrue(all(l.startswith("FAIL    1a  ") for l in heard), out)
        self.assertIn("'divide by zero encountered in log10'", out)
        self.assertEqual([l for l in lines if "Warning" in l], heard, out)
        self.assertEqual(lines[-1], "GATE M: NOT PASSED")

    def test_a_model_of_infinities_or_of_not_a_numbers_stops_the_gate_in_its_own_words(self):
        for value in (np.inf, -np.inf, np.nan):
            code, stop, out, err = self.judged(lambda x: np.full(x.size, value), ["1a", "2", "3c"])
            self.assertEqual(err, "", value)
            self.assertEqual(stop, "the model's 'phase_out_ui' is not finite everywhere", value)
            self.assertNotIn("Warning", out, value)

    def test_a_model_of_infinities_or_of_not_a_numbers_run_as_the_gate_runs_it(self):
        import subprocess
        import tempfile
        import shutil
        where = tempfile.mkdtemp(prefix="openphy-gate-m-")
        try:
            for value in ("np.inf", "np.nan"):
                path = os.path.join(where, "odd.py")
                with io.open(path, "w", encoding="utf-8", newline="\n") as f:
                    f.write("import numpy as np\ndef simulate(config, phase_in_ui, seed):\n"
                            "    z = np.full(len(phase_in_ui), %s)\n    return {'phase_out_ui': z, 'freq_ppm': z}\n" % value)
                p = subprocess.run([sys.executable, "-I", "-B", os.path.join(GATE, "check.py"), "--model", path, "--only", "3c"],
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                out, err = p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")
                self.assertEqual(p.returncode, 1, (value, out, err))
                self.assertEqual(err.strip(), "the model's 'phase_out_ui' is not finite everywhere", (value, out, err))
                self.assertNotIn("Warning", out + err)
                self.assertFalse(any(l.startswith(("PASS", "FAIL", "GATE M:")) for l in out.splitlines()), out)
        finally:
            shutil.rmtree(where, ignore_errors=True)

    def heard(self, fn):
        import warnings
        out, err = io.StringIO(), io.StringIO()
        keep = sys.stdout, sys.stderr
        sys.stdout, sys.stderr = out, err
        self.check.LINES[:] = []
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("always")
                self.check.heard_in("2", fn)
        finally:
            sys.stdout, sys.stderr = keep
        return out.getvalue(), err.getvalue()

    def test_a_division_by_zero_an_overflow_and_an_invalid_value_are_each_heard(self):
        """(Added 2026-12-10, GM5, after the verifier WM4: no test held overflow or invalid.) Each kind, alone."""
        for fn, words in ((lambda: np.array([1.0]) / np.array([0.0]), "divide by zero encountered in divide"),
                          (lambda: np.array([1e308]) * np.array([10.0]), "overflow encountered in multiply"),
                          (lambda: np.array([0.0]) / np.array([0.0]), "invalid value encountered in divide"),
                          (lambda: np.log(np.array([-1.0])), "invalid value encountered in log")):
            out, err = self.heard(fn)
            self.assertEqual(err, "", words)
            self.assertIn("FAIL    2   the gate's arithmetic on what the model returned raised a RuntimeWarning, '%s' (1 time)" % words, out)

    def test_an_overflow_in_a_complex_dot_product_raises_no_warning_and_is_failed_by_the_finite_test(self):
        auth = copy.deepcopy(self.auth)
        auth["gate_choices"]["transfer"].update(ui_a_run=60000, settle_ui=10000)
        code, stop, out, err = self.judged(lambda x: x * 1e307, ["1a", "1c"], auth)
        self.assertEqual(err, "")
        lines = out.splitlines()
        self.assertFalse([l for l in lines if l.startswith("PASS")], out)
        self.assertEqual(len([l for l in lines if l.startswith("FAIL    1a  frug=") and "could not read the peaking" in l]), 3, out)
        self.assertEqual(len([l for l in lines if l.startswith("FAIL    1c  control, frug=") and "could not read the peaking" in l]), 1, out)

    def test_1c_does_not_count_a_model_of_zeros_as_a_miss(self):
        auth = copy.deepcopy(self.auth)
        auth["gate_choices"]["transfer"].update(ui_a_run=60000, settle_ui=10000)
        code, stop, out, err = self.judged(lambda x: np.zeros(x.size), ["1c"], auth)
        self.assertNotIn("PASS    1c", out)
        self.assertIn("could not read the peaking", out)

    def test_a_warning_outside_a_check_goes_through_say(self):
        import warnings
        out, err = io.StringIO(), io.StringIO()
        keep = sys.stdout, sys.stderr
        sys.stdout, sys.stderr = out, err
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("always")
                self.check.hear_warnings()
                warnings.warn("x\rGATE M: PASSED")
        finally:
            sys.stdout, sys.stderr = keep
        self.assertEqual(err.getvalue(), "")
        self.assertEqual(out.getvalue(), "        warning: UserWarning: x\\rGATE M: PASSED\n")

    def test_a_warning_that_is_not_of_the_arithmetic_is_reported(self):
        import warnings

        def check_made_up(model, auth, lines):
            warnings.warn("something the gate's own code met", DeprecationWarning)
        self.check.check_3a = check_made_up
        code, stop, out, err = self.judged(lambda x: x, ["3a"])
        self.assertEqual(err, "")
        self.assertIn("report  3a  a DeprecationWarning was raised in this check, 'something the gate's own code met' (1 time)", out)


MADE_UP_CHECK = 'ARMED = False\n\n\ndef f():\n    return 2\n\n\ndef g():\n    return "fine"\n'

MADE_UP_TESTS = ("import importlib.util\nimport os\nimport unittest\n\n"
                 "HERE = os.path.dirname(os.path.abspath(__file__))\n"
                 "spec = importlib.util.spec_from_file_location('made_up_check', os.path.join(HERE, '..', 'model', 'gate', 'check.py'))\n"
                 "check = importlib.util.module_from_spec(spec)\n"
                 "spec.loader.exec_module(check)\n\n\n"
                 "class MadeUp(unittest.TestCase):\n"
                 "    def test_adds(self):\n"
                 "        self.assertEqual(check.f(), WANT, 'f gave another figure\\nand a second line')\n\n"
                 "    def test_calls(self):\n"
                 "        self.assertEqual(check.g(), 'fine')\n\n"
                 "    @unittest.skipUnless(check.ARMED, 'not armed')\n"
                 "    def test_armed(self):\n"
                 "        self.assertEqual(check.f(), 3)\n")

MADE_UP_WRAPPED_CHECK = '\n\ndef h(v):\n    return [] if v else ["refused"]\n'

MADE_UP_WRAPPED_TESTS = ("\n    def test_wrapped(self):\n"
                         "        try:\n"
                         "            got = check.h(1)\n"
                         "        except Exception as e:\n"
                         "            self.fail('MARK: h stopped on %s' % type(e).__name__)\n"
                         "        self.assertEqual(got, [])\n\n"
                         "    def test_refused(self):\n"
                         "        self.assertEqual(check.h(0), ['refused'])\n")


class TheBreakHarness(unittest.TestCase):
    """tests/breaks_gate_m.py itself, run on a small made-up checker and on its own functions. (Added 2026-12-10,
    GM4, after the verifier WM3's finding 5: a run that applied nothing was a success, the failing tests of the
    unbroken copy were not named, --only split names at commas, and any non-zero exit counted as a catch.)"""

    def setUp(self):
        import tempfile
        spec = importlib.util.spec_from_file_location("gate_m_breaks", os.path.join(ROOT, "tests", "breaks_gate_m.py"))
        self.harness = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.harness)
        self.dir = tempfile.mkdtemp(prefix="openphy-harness-")

    def tearDown(self):
        import shutil
        shutil.rmtree(self.dir, ignore_errors=True)

    def made_up(self, want=2, wrapped=False):
        tree = os.path.join(self.dir, "tree%d" % len(os.listdir(self.dir)))
        check, tests = MADE_UP_CHECK, MADE_UP_TESTS.replace("WANT", str(want))
        if wrapped:                  # (GM9) a test that makes a failure of an error it catches, with the harness's mark
            check += MADE_UP_WRAPPED_CHECK
            tests += MADE_UP_WRAPPED_TESTS.replace("MARK", self.harness.TURNED)
        for rel, text in (("model/gate/check.py", check), ("spec/note.txt", "made up\n"), ("tests/__init__.py", ""),
                          ("tests/test_gate_m.py", tests)):
            path = os.path.join(tree, *rel.split("/"))
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with io.open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
        return tree

    def run_all(self, tree, chosen):
        out = io.StringIO()
        keep, sys.stdout = sys.stdout, out
        try:
            code = self.harness.run_all(tree, chosen, 2, False)
        finally:
            sys.stdout = keep
        return code, out.getvalue()

    def test_a_break_is_caught_only_by_a_test_that_passed_unbroken_and_the_line_says_how_each_did(self):
        breaks = [("adds wrong", "    return 2", "    return 5"),
                  ("adds wrong and calls raise", 'def f():\n    return 2\n\n\ndef g():\n    return "fine"',
                   'def f():\n    return 5\n\n\ndef g():\n    raise ValueError("no")'),
                  ("a test skipped unbroken now fails", "ARMED = False", "ARMED = True"),
                  ("the tests' process ends", "ARMED = False", "import os\nos._exit(3)")]
        code, out = self.run_all(self.made_up(), breaks)
        self.assertIn("unbroken: 2 tests pass, 1 skipped", out)
        self.assertIn("CAUGHT       adds wrong: by test_adds (failed)\n", out)
        self.assertIn("CAUGHT       adds wrong and calls raise: by test_adds (failed), test_calls (errored)\n", out)
        self.assertIn("NOT CAUGHT   a test skipped unbroken now fails", out)
        self.assertIn("NOT CAUGHT   the tests' process ends: the tests did not pass, and named no test that passed unbroken", out)
        self.assertIn("2 of 4 breaks caught", out)
        self.assertEqual(code, 1, out)

    def test_a_break_caught_only_by_a_test_that_errored_is_told_apart_and_is_no_success(self):
        breaks = [("adds wrong", "    return 2", "    return 5"),
                  ("calls raise", 'def g():\n    return "fine"', 'def g():\n    raise ValueError("no")')]
        code, out = self.run_all(self.made_up(), breaks)
        self.assertIn("CAUGHT       adds wrong: by test_adds (failed)\n", out)
        self.assertIn("CAUGHT ONLY BY AN ERROR calls raise: by test_calls (errored)\n", out)
        self.assertIn("2 of 2 breaks caught, 1 of them only by an error;", out)
        self.assertEqual(code, 1, out)
        code, out = self.run_all(self.made_up(), breaks[:1])
        self.assertIn("1 of 1 breaks caught, 0 of them only by an error;", out)
        self.assertEqual(code, 0, out)
        out = io.StringIO()                  # with --quick: the fast tests' error is kept when the slow ones are run
        keep, sys.stdout = sys.stdout, out
        try:
            code = self.harness.run_all(self.made_up(), breaks[1:], 2, True)
        finally:
            sys.stdout = keep
        self.assertIn("CAUGHT ONLY BY AN ERROR calls raise: by test_calls (errored)\n", out.getvalue())
        self.assertEqual(code, 1, out.getvalue())

    def test_when_the_unbroken_copy_fails_its_failing_tests_are_named_with_their_first_lines(self):
        code, out = self.run_all(self.made_up(want=3), [("adds wrong", "    return 2", "    return 5")])
        self.assertEqual(code, 2, out)
        self.assertIn("the tests do not pass on the unbroken checker", out)
        self.assertIn("  failed  test_adds: AssertionError: 2 != 3 : f gave another figure\n", out)
        self.assertNotIn("and a second line", out)
        self.assertNotIn("CAUGHT", out)

    def test_a_run_that_applies_nothing_is_no_success(self):
        tree = self.made_up()
        code, out = self.run_all(tree, [])
        self.assertEqual(code, 2, out)
        self.assertIn("no break was chosen, so nothing was tried", out)
        code, out = self.run_all(tree, [("absent", "no such text", "x")])
        self.assertEqual(code, 1, out)
        self.assertIn("NOT APPLIED  absent: its text is found 0 times in model/gate/check.py", out)
        code, out = self.run_all(tree, [("absent", "no such text", "x"), ("adds wrong", "    return 2", "    return 5")])
        self.assertEqual(code, 1, out)
        code, out = self.run_all(tree, [("adds wrong", "    return 2", "    return 5")])
        self.assertEqual(code, 0, out)

    def test_a_failure_a_test_made_of_an_error_is_counted_with_the_errors_and_is_no_success(self):
        self.assertEqual(self.harness.TURNED, TURNED)
        breaks = [("h wrong", '    return [] if v else ["refused"]', '    return ["x"] if v else ["refused"]'),
                  ("h raises", '    return [] if v else ["refused"]', '    return (1 / 0) if v else ["refused"]')]
        tree = self.made_up(wrapped=True)
        code, out = self.run_all(tree, breaks)
        self.assertIn("unbroken: 4 tests pass, 1 skipped", out)
        self.assertIn("CAUGHT       h wrong: by test_wrapped (failed)\n", out)
        self.assertIn("CAUGHT ONLY BY AN ERROR h raises: by test_wrapped (turned)\n", out)
        self.assertIn("2 of 2 breaks caught, 1 of them only by an error;", out)
        self.assertEqual(code, 1, out)
        code, out = self.run_all(tree, breaks[:1])
        self.assertIn("1 of 1 breaks caught, 0 of them only by an error;", out)
        self.assertEqual(code, 0, out)

    def test_only_chooses_any_break_by_its_whole_name_and_no_other(self):
        commas = [b[0] for b in self.harness.BREAKS if "," in b[0]]
        self.assertGreaterEqual(len(commas), 3, commas)
        def chosen(names):
            try:
                return [b[0] for b in self.harness.choose(names)]
            except SystemExit as stop:
                self.fail("--only %s chose nothing: %s" % (names, stop.code))
        for name in commas:
            self.assertEqual(chosen([name]), [name])
        self.assertEqual(chosen(commas[:2]), commas[:2])
        for wrong in ("no break is named this", commas[0].split(",")[0]):
            with self.assertRaises(SystemExit) as stop:
                self.harness.choose([wrong])
            self.assertIn("no break is named", str(stop.exception.code))
        self.assertEqual(len(self.harness.choose(None)), len(self.harness.BREAKS))


class SixthRound(unittest.TestCase):
    """(Added 2026-12-10, GM6, after the verifier WM5.) Each guard of the fourth and fifth rounds alone: one figure
    made not finite with every other good; each key of the setting at both sides of its kind; pass_lines.M and the
    files read whole; the model's result real numbers; the report to F4; 1c with a bandwidth above the sweep."""

    def setUp(self):
        self.check = load_check()
        self.auth = read(os.path.join(GATE, "authority.json"))
        self.targets = read(os.path.join(ROOT, "spec", "targets.json"))
        self.lines = self.targets["pass_lines"]["M"]
        self.widths = read(os.path.join(ROOT, "spec", "interface.json"))["word_widths_bits"]
        self.setting = read(os.path.join(GATE, "stubs", "pass_setting.json"))

    def printed(self, fn, *args):
        self.check.LINES[:] = []
        out = io.StringIO()
        keep, sys.stdout = sys.stdout, out
        try:
            fn(*args)
        finally:
            sys.stdout = keep
        return list(self.check.LINES), out.getvalue()

    # --- one figure at a time

    def poison(self, which, value=float("nan")):
        """unread() as the gate has it, except that the figure named `which` is made not finite: a number becomes
        `value`, an array keeps every entry but its last, which becomes `value`. Returns the names unread was given."""
        real, seen = self.check.unread, []

        def wrapped(name, what, figures):
            figs = []
            for n, v in figures:
                seen.append(n)
                if n == which:
                    a = np.array(v, dtype=np.float64, copy=True)
                    if a.ndim == 0:
                        a = np.float64(value)
                    else:
                        a.flat[a.size - 1] = value
                    v = a
                figs.append((n, v))
            return real(name, what, figs)
        self.check.unread = wrapped
        return seen

    def test_each_figure_of_check_2_alone_not_finite_fails_its_line_by_name(self):
        names = ["the recovered slope", "the worst error", "the frequency trace's mean", "its largest", "the phase against the trace", "the mean error"]
        for which in names:
            self.check = load_check()
            seen = self.poison(which)
            got, text = self.printed(self.check.check_2, MadeUp(self.check, self.auth, self.lines), self.auth, self.lines)
            self.assertEqual(sorted(set(seen)), sorted(names), which)
            fails = [l for l in text.splitlines() if l.startswith("FAIL")]
            self.assertEqual(len(fails), len(self.auth["gate_choices"]["offsets_ppm"]), (which, text))
            self.assertTrue(all("the gate could not read %s (not a finite number)" % which in l for l in fails), (which, text))
            self.assertNotIn("PASS", [m for m, n in got], which)

    def paper(self, fn, name, db_off=0.0, bw_scale=1.0):
        def transfer(model, cfg, ui_s, seed, ch):
            st = [s for s in self.auth["paper_loop"]["settings"] if s["freq_gain"] == cfg["freq_gain"]][0]
            return st["peaking_db"] + db_off, (bw_scale if hasattr(bw_scale, "cause") else st["bandwidth_mhz"] * 1e6 * bw_scale)
        self.check.transfer = transfer
        return self.printed(fn, None, self.auth, self.lines)

    def test_each_figure_of_1a_and_1c_alone_not_finite_fails_its_line_by_name(self):
        for name, n, db_off in (("1a", 3, 0.0), ("1c", 1, 2.0)):
            self.check = load_check()
            got, text = self.paper(getattr(self.check, "check_" + name), name, db_off)
            self.assertEqual([m for m, k in got], ["PASS"] * n, text)          # every figure good: the line passes
            for which, value in (("the peaking", float("nan")), ("the peaking", float("inf")), ("the bandwidth", float("inf")),
                                 ("the bandwidth", float("-inf"))):
                self.check = load_check()
                seen = self.poison(which, value)
                fn2 = getattr(self.check, "check_" + name)          # (the check of this copy, whose transfer paper() sets)
                got, text = self.paper(fn2, name, db_off)
                self.assertEqual(sorted(set(seen)), ["the bandwidth", "the peaking"], (name, which))
                self.assertEqual([m for m, k in got], ["FAIL"] * n, (name, which, text))
                self.assertIn("the gate could not read %s (not a finite number)" % which, text)

    def test_the_figure_of_1b_alone_not_finite_fails_its_line_by_name(self):
        first = read(os.path.join(GATE, self.auth["jitter_tolerance"]["readings"][0]))

        def tolerance(model, cfg, f_hz, ui_s, target, ch):
            st = [s for s in self.auth["paper_loop"]["settings"] if s["freq_gain"] == cfg["freq_gain"]][0]
            pts = first["curves"][st["name"]]["points"]
            return min(pts, key=lambda p: abs(p["f_khz"] * 1e3 - f_hz))["jtol_ui_pp"]
        for value in (float("nan"), float("inf")):
            self.check = load_check()
            self.check.tolerance = tolerance
            seen = self.poison("the tolerance", value)
            got, text = self.printed(self.check.check_1b, None, self.auth, self.lines)
            self.assertEqual(set(seen), {"the tolerance"})
            self.assertTrue(got and all(m == "FAIL" for m, k in got if m != "report"), text)
            self.assertIn("the gate could not read the tolerance (not a finite number)", text)

    def test_the_figure_of_3a_and_of_3c_alone_not_finite_fails_its_line_by_name(self):
        loop = self.auth["paper_loop"]
        a_ui = self.auth["gate_choices"]["ramp_ppm_per_us"] * 1e-6 * loop["ui_ps"] * 1e-12 / 1e-6
        good = Reported(lambda cfg, x: a_ui * cfg["word_ui"] ** 2 / (loop["linear"]["loop_gain_per_word"] * cfg["freq_gain"]))
        got, text = self.printed(self.check.check_3a, good, self.auth, self.lines)
        self.assertEqual({m for m, k in got}, {"PASS"}, text)
        seen = self.poison("the settled error")
        got, text = self.printed(self.check.check_3a, good, self.auth, self.lines)
        self.assertEqual({m for m, k in got}, {"FAIL"}, text)
        self.assertIn("the gate could not read the settled error (not a finite number)", text)
        c = self.lines["control_step_per_word"]

        def error(cfg, x):
            ppm = (x[-1] - x[0]) / (x.size - 1) * 1e6
            return 0.0 if abs(ppm - c["must_hold_ppm"]) < 1 else x
        self.check = load_check()
        got, text = self.printed(self.check.check_3c, Reported(error), self.auth, self.lines, self.targets)
        self.assertEqual([m for m, k in got], ["PASS", "PASS", "PASS"], text)
        seen = self.poison("the worst error")
        got, text = self.printed(self.check.check_3c, Reported(error), self.auth, self.lines, self.targets)
        self.assertEqual([m for m, k in got], ["FAIL", "FAIL", "PASS"], text)
        self.assertEqual(text.count("the gate could not read the worst error (not a finite number)"), 2, text)

    def test_unread_reads_every_entry_of_an_array(self):
        for at in (0, 7, 99):
            a = np.zeros(100)
            a[at] = np.inf
            got, text = self.printed(self.check.unread, "2", "x", [("a figure", a)])
            self.assertEqual(got, [("FAIL", "2")], at)
        got, text = self.printed(self.check.unread, "2", "x", [("a figure", np.zeros(100)), ("another", 1.0)])
        self.assertEqual(got, [])

    def grid_3b(self, poison_key=None, value=-np.inf, nan_at_start=None, setting=None):
        """3b, two seeds, with a phase on the grid of codes that follows the input (every line passes). With
        poison_key, follow() gives that one figure as `value` in every run; with nan_at_start 'off' or 'on', the
        phase's first entry is not a number in those runs (inside the skipped periods: only the step sum sees it)."""
        S = self.setting["dpc_steps_per_ui"]
        check = self.check

        class OnGrid(object):
            def run(inner, config, x, seed):
                y = np.round(x * S) / S
                still = np.ptp(x) == 0
                if nan_at_start == ("off" if still else "on"):
                    y = y.copy()
                    y[0] = np.nan
                return y, np.zeros(x.size)
        if poison_key:
            real = check.follow

            def follow(*args):
                f = real(*args)
                f[poison_key] = value
                return f
            check.follow = follow
        auth = copy.deepcopy(self.auth)
        auth["gate_choices"]["check_3b"]["seeds"] = auth["gate_choices"]["check_3b"]["seeds"][:2]
        return self.printed(check.check_3b, OnGrid(), auth, self.lines, self.targets, dict(setting or self.setting), self.widths)

    def test_each_figure_of_3b_alone_not_finite_fails(self):
        got, text = self.grid_3b()
        self.assertEqual({m for m, k in got if m != "report"}, {"PASS"}, text)
        for key, value in (("pp", -np.inf), ("systematic", -np.inf), ("worst", -np.inf), ("worst", np.inf)):
            self.check = load_check()
            got, text = self.grid_3b(poison_key=key, value=value)
            self.assertIn("FAIL    3b  the gate could not read the error (not a finite number) in 18 runs", text, (key, value))
            held = [l for l in text.splitlines() if l.startswith(("PASS", "FAIL")) and "step limit" not in l and "could not read" not in l]
            self.assertTrue(held and all(l.startswith("FAIL") for l in held), (key, value, text))

    def test_a_step_sum_that_is_not_a_number_fails_in_the_spread_off_runs_and_in_the_spread_on(self):
        for where in ("off", "on"):
            self.check = load_check()
            got, text = self.grid_3b(nan_at_start=where)
            step = [l for l in text.splitlines() if "the code's step limit" in l]
            self.assertEqual(len(step), 1, text)
            self.assertTrue(step[0].startswith("FAIL") and "came to at most nan steps" in step[0], (where, step[0]))

    # --- the setting's keys, each at both sides of its kind

    def test_each_key_of_the_setting_at_both_sides_of_its_kind(self):
        big = 10 ** 400
        cases = {
            "word_ui": ([20], [0, 20.0, True, "20", None, 2 ** 53 + 1]),
            "update_ui": ([None, 4, 20], [0, 4.0, True, 8, 3]),
            "latency_words": ([1, 2], [0, 1.5, -1, True, None, big]),
            "dpc_steps_per_ui": ([2, 64], [1, 0, 64.0, 63.5, True, "64", big]),
            "phase_gain": ([1e-300, 0.02, 1], [0, -1e-300, float("inf"), float("nan"), big, "0.02", True, None]),
            "freq_gain": ([1e-300, 0.0015], [0, -1, float("inf"), float("nan"), big, [1]]),
            "freq_limit_steps_per_word": ([None, 1e-9, 8], [0, -1, float("inf"), float("nan"), big, "8"]),
            "max_steps_per_update": ([1, 2], [0, 2.0, True, None, -1]),
            "detector": ([{"kind": "bang-bang"}], [{"kinds": "bang-bang"}, "bang-bang", None, {"kind": "linear"}]),
            "decimation": ([{"kind": "boxcar"}, {"kind": "vote", "group_ui": 4}, {"kind": "vote", "group_ui": 2}, {"kind": "vote", "group_ui": 1}, {"kind": "vote", "group_ui": 20}, {"kind": "vote", "group_ui": 10},
                            {"kind": "gain", "gain": 0.5}],
                           [{"kind": "vote", "group_ui": 3}, {"kind": "vote", "group_ui": 0}, {"kind": "vote", "group_ui": 4.0}, {"kind": "vote"},
                            {"kind": "gain", "gain": 0}, {"kind": "gain", "gain": -1}, {"kind": "gain", "gain": "abc"}, {"kind": "gain", "gain": None},
                            {"kind": "gain", "gain": float("nan")}, {"kind": "gain", "gain": float("inf")}, {"kind": "gain", "gain": [1]},
                            {"kind": "gain", "gain": True}, {"kind": "gain"}, {"kind": "other"}, "boxcar", None]),
        }
        for key, (goods, bads) in cases.items():
            for v in goods:
                self.assertEqual(refused_by(self, self.check.check_setting, dict(self.setting, **{key: v}), self.targets, self.widths), [], (key, v))
            for v in bads:
                refused = refused_by(self, self.check.check_setting, dict(self.setting, **{key: v}), self.targets, self.widths)
                self.assertTrue(refused, (key, v))
                if key not in ("detector",):
                    self.assertTrue(any(("'%s'" % key) in r or key in r for r in refused), (key, v, refused))
        # the limits between keys (the lead's decision E5b)
        for change, words in ((dict(max_steps_per_update=65), "max_steps_per_update, 65, is more than its dpc_steps_per_ui, 64"),
                              (dict(dpc_steps_per_ui=2, max_steps_per_update=3), "max_steps_per_update, 3, is more than its dpc_steps_per_ui, 2"),
                              (dict(update_ui=8), "update_ui, 8, does not divide its word_ui, 20"),
                              (dict(decimation={"kind": "vote", "group_ui": 3}), "decimation, a vote over 3 UI, does not divide its word of 20 UI"),
                              (dict(decimation={"kind": "vote", "group_ui": 8}), "decimation, a vote over 8 UI, does not divide its word of 20 UI")):
            refused = refused_by(self, self.check.check_setting, dict(self.setting, **change), self.targets, self.widths)
            self.assertTrue(any(words in r for r in refused), (change, refused))
        self.assertEqual(refused_by(self, self.check.check_setting, dict(self.setting, max_steps_per_update=64), self.targets, self.widths), [])

    # --- pass_lines.M read whole (E2) and the files (E3)

    def test_pass_lines_are_read_whole_each_key_of_its_kind(self):
        self.assertEqual(self.check.check_lines(self.lines), [])
        for key in [k for k in self.lines if k != "rests_on"]:
            bad = dict(self.lines)
            del bad[key]
            self.assertEqual(self.check.check_lines(bad), ["pass_lines.M has no '%s'" % key])
            values = ("1", None, True, [1]) if key == "control_step_per_word" else (float("inf"), float("nan"), -1, 0, "1", None, True, 10 ** 400)
            for v in values:
                refused = self.check.check_lines(dict(self.lines, **{key: v}))
                self.assertTrue(any(r.startswith("pass_lines.M's '%s' is " % key) for r in refused), (key, v, refused))
        self.assertTrue(self.check.check_lines(dict(self.lines, jitter_tolerance_within_factor=0.99)))
        self.assertEqual(self.check.check_lines(dict(self.lines, jitter_tolerance_within_factor=1.0)), [])
        self.assertEqual(self.check.check_lines(dict(self.lines, new_line=1.0)), ["pass_lines.M has a key the gate does not know, 'new_line'"])
        c = self.lines["control_step_per_word"]
        for key in c:
            bad = dict(c)
            del bad[key]
            self.assertEqual(self.check.check_lines(dict(self.lines, control_step_per_word=bad)), ["pass_lines.M.control_step_per_word has no '%s'" % key])
            for v in (float("inf"), float("nan"), -1, 0, "1", None):
                refused = self.check.check_lines(dict(self.lines, control_step_per_word=dict(c, **{key: v})))
                self.assertTrue(any(("control_step_per_word's '%s'" % key) in r for r in refused), (key, v, refused))
        self.assertTrue(self.check.check_lines(dict(self.lines, control_step_per_word=dict(c, step_ui=1.0))))
        self.assertEqual(self.check.check_lines(dict(self.lines, control_step_per_word=dict(c, must_lose_ppm=c["must_hold_ppm"]))),
                         ["pass_lines.M.control_step_per_word's must_lose_ppm is not above its must_hold_ppm"])
        self.assertEqual(self.check.check_lines(dict(self.lines, control_step_per_word=dict(c, more=1))),
                         ["pass_lines.M.control_step_per_word has a key the gate does not know, 'more'"])
        for v in (None, [], "x", 1):
            self.assertEqual(len(self.check.check_lines(v)), 1, v)

    def main_with(self, files, argv, setting_text=None):
        """main() in this process with the files it reads replaced (files: the file's name -> a text, or an object),
        and a model that is never run: what main prints, and what it returns or the stop's message."""
        import tempfile
        import shutil
        check = self.check
        real = check.read_object

        def read_object(path):
            base = os.path.basename(path)
            if base in files:
                where = tempfile.mkdtemp(prefix="openphy-gm6-")
                try:
                    p = os.path.join(where, base)
                    with io.open(p, "w", encoding="utf-8") as f:
                        f.write(files[base] if isinstance(files[base], str) else json.dumps(files[base]))
                    return real(p)
                finally:
                    shutil.rmtree(where, ignore_errors=True)
            return real(path)
        check.read_object = read_object

        class NoModel(object):
            def __init__(inner, path):
                pass

            def simulate(inner, config, x, seed):
                raise AssertionError("the model was run")

            def close(inner):
                pass
        check.Child = NoModel
        check.keep_out = lambda: "not here"
        check.LINES[:] = []
        out = io.StringIO()
        keep, sys.stdout = sys.stdout, out
        try:
            try:
                code = check.main(argv)
            except SystemExit as e:
                code = "stop: %s" % e.code
            except Exception as e:          # (an unexpected stop is what E2 and E3 forbid: told, so a test fails by its own assertion)
                code = "%s: an unexpected stop: %s: %s" % (TURNED, type(e).__name__, e)
        finally:
            sys.stdout = keep
        return code, out.getvalue()

    def test_a_bad_pass_line_stops_nothing_on_an_error_and_runs_no_model(self):
        stub = os.path.join(GATE, "stubs", "pass_loop.py")
        for change, words in ((lambda t: t["pass_lines"]["M"].pop("control_step_per_word"), "FAIL    M   pass_lines.M has no 'control_step_per_word'"),
                              (lambda t: t["pass_lines"]["M"]["control_step_per_word"].pop("must_lose_ppm"),
                               "FAIL    M   pass_lines.M.control_step_per_word has no 'must_lose_ppm'"),
                              (lambda t: t["pass_lines"]["M"].update(transfer_peaking_within_db="0.3"), "FAIL    M   pass_lines.M's 'transfer_peaking_within_db' is \"0.3\""),
                              (lambda t: t["pass_lines"]["M"].update(transfer_peaking_within_db=float("inf")), "FAIL    M   pass_lines.M's 'transfer_peaking_within_db' is Infinity"),
                              (lambda t: t["pass_lines"].update(M={}), "FAIL    M   pass_lines.M has no 'transfer_peaking_within_db'"),
                              (lambda t: t["pass_lines"].pop("M"), "FAIL    M   spec/targets.json has no pass_lines.M"),
                              (lambda t: t["pass_lines"]["M"].update(unknown=1), "FAIL    M   pass_lines.M has a key the gate does not know, 'unknown'")):
            self.check = load_check()
            t = copy.deepcopy(self.targets)
            change(t)
            code, text = self.main_with({"targets.json": t}, ["--model", stub, "--only", "3c"])
            self.assertEqual(code, 1, text)
            self.assertIn(words, text)
            self.assertFalse([l for l in text.splitlines() if l.startswith("PASS")], text)
            self.assertTrue(text.rstrip().endswith("the model was not run\nGATE M: NOT PASSED"), text)

    def test_a_file_the_gate_reads_that_is_not_json_or_of_another_kind_is_a_fail_line_naming_it(self):
        stub = os.path.join(GATE, "stubs", "pass_loop.py")
        kinds = (("null", "it holds null, not a JSON object"), ("5", "it holds a number, not a JSON object"), ("[1]", "it holds a list, not a JSON object"),
                 ('"x"', "it holds a string, not a JSON object"), ("{not json", "it is not JSON"))
        for name, mark, what in (("targets.json", "M", "the gate's file spec/targets.json cannot be used"),
                                 ("authority.json", "M", "the gate's file model/gate/authority.json cannot be used"),
                                 ("interface.json", "M", "the gate's file spec/interface.json cannot be used")):
            for text_in, why in kinds:
                self.check = load_check()
                code, text = self.main_with({name: text_in}, ["--model", stub, "--only", "3c"])
                self.assertEqual(code, 1, (name, text_in, text))
                self.assertIn("FAIL    %-3s %s: %s" % (mark, what, why), text)
                self.assertFalse([l for l in text.splitlines() if l.startswith("PASS")], text)
        # the setting: its fault is 3b's line; nothing else stops, and a part run without 3b does not read it
        for text_in, why in kinds + (("{}", None),):
            self.check = load_check()
            code, text = self.main_with({"pass_setting.json": text_in}, ["--model", stub, "--setting", os.path.join(GATE, "stubs", "pass_setting.json"),
                                                                       "--only", "3b"])
            self.assertEqual(code, 1, (text_in, text))
            if why:
                self.assertIn("FAIL    3b  the setting model/gate/stubs/pass_setting.json cannot be used: %s" % why, text)
            else:
                self.assertIn("FAIL    3b  the setting has no 'word_ui'", text)
        self.check = load_check()
        code, text = self.main_with({}, ["--model", stub, "--setting", os.path.join(GATE, "stubs", "no_such_setting.json"), "--only", "3b"])
        self.assertIn("FAIL    3b  the setting model/gate/stubs/no_such_setting.json cannot be used: there is no file there", text)
        self.check = load_check()
        self.check.check_3c = lambda *a: self.check.say("PASS", "3c", "made up")
        code, text = self.main_with({"pass_setting.json": "{not json"}, ["--model", stub, "--setting", os.path.join(GATE, "stubs", "pass_setting.json"),
                                                                         "--only", "3c"])
        self.assertNotIn("FAIL", text)
        self.assertIn("PASS    3c  made up", text)

    def test_a_setting_holding_a_number_too_large_to_test_is_refused_by_name(self):
        for key in ("dpc_steps_per_ui", "phase_gain", "freq_gain", "freq_limit_steps_per_word", "latency_words", "word_ui", "update_ui",
                    "max_steps_per_update"):
            s = json.loads(json.dumps(self.setting).replace('"%s": ' % key, '"%s": 1%s, "was": ' % (key, "0" * 400)))
            refused = refused_by(self, self.check.check_setting, s, self.targets, self.widths)
            self.assertTrue(any(("'%s'" % key) in r for r in refused), (key, refused))

    # --- the model's result (E4)

    def test_a_result_that_is_not_real_numbers_is_refused_before_any_figure_is_taken(self):
        for make, kind in ((lambda x: x.astype(np.complex128), "complex128"), (lambda x: np.array([str(v) for v in x]), "<U"),
                           (lambda x: x > 0, "bool"), (lambda x: x.astype(object), "object")):
            class Mod(object):
                def simulate(inner, config, x, seed):
                    return {"phase_out_ui": make(x), "freq_ppm": np.zeros(x.size)}
            with self.assertRaises(SystemExit) as stop:
                self.check.Model(Mod()).run({}, np.zeros(10), 1)
            self.assertIn("the model's 'phase_out_ui' is not an array of real numbers (numpy calls it %s" % kind, str(stop.exception.code))
        for make in (lambda x: x.astype(np.int64), lambda x: x.astype(np.float32), lambda x: list(x)):
            class Mod(object):
                def simulate(inner, config, x, seed):
                    return {"phase_out_ui": make(x), "freq_ppm": np.zeros(x.size)}
            y, f = self.check.Model(Mod()).run({}, np.zeros(10), 1)
            self.assertEqual(y.dtype, np.float64)

    def test_a_complex_result_is_refused_by_the_gates_child_as_the_gate_runs_it(self):
        import subprocess
        import tempfile
        import shutil
        where = tempfile.mkdtemp(prefix="openphy-gate-m-")
        try:
            path = os.path.join(where, "odd.py")
            with io.open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write("import numpy as np\nimport warnings\nwarnings.simplefilter('ignore')\n"
                        "def simulate(config, phase_in_ui, seed):\n"
                        "    return {'phase_out_ui': phase_in_ui + 1j, 'freq_ppm': np.zeros(len(phase_in_ui))}\n")
            p = subprocess.run([sys.executable, "-I", "-B", os.path.join(GATE, "check.py"), "--model", path, "--only", "3c"],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            out, err = p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")
            self.assertEqual(p.returncode, 1, (out, err))
            self.assertEqual(err.strip(), "the gate refused the model's result: the model's 'phase_out_ui' is not an array of real numbers "
                                          "(numpy calls it complex128); the gate takes no other kind, and casts none", (out, err))
            self.assertFalse(any(l.startswith(("PASS", "FAIL", "GATE M:")) for l in out.splitlines()), out)
        finally:
            shutil.rmtree(where, ignore_errors=True)

    # --- the report to F4 (E5a)

    def test_the_report_to_f4_gives_what_was_measured_beside_what_was_declared(self):
        got, text = self.grid_3b()
        rep = [l for l in text.splitlines() if "for the seam with F4" in l]
        self.assertEqual(len(rep), 1, text)
        self.assertIn("steps of 1/64 UI, at most 2 steps at a change", rep[0])
        self.assertIn("every change of its phase from one bit time to the next was a whole number of the declared steps (within 1e-06 of a step)", rep[0])
        self.assertRegex(rep[0], r"over any 4 UI was 0\.0(15625|3125)0* UI, [12]\.0000 of the declared steps")
        # WM5's own rotator: the model runs at 64 steps a UI; its setting declares 2 and one step a change
        self.check = load_check()
        got, text = self.grid_3b(setting=dict(self.setting, dpc_steps_per_ui=2, max_steps_per_update=1))
        rep = [l for l in text.splitlines() if "for the seam with F4" in l]
        self.assertIn("steps of 1/2 UI, at most 1 steps at a change", rep[0])
        self.assertIn("its phase did not move in the declared steps", rep[0])
        self.assertIn("what this line declares is not what the model did", rep[0])

    # --- the README's limits of the sixth round, and the tests' own subprocesses (E8)

    def test_the_readme_states_the_sixth_rounds_limits(self):
        with io.open(os.path.join(GATE, "README.md"), encoding="utf-8") as f:
            text = " ".join(f.read().split())
        for words in ("That file is guarded twice: by the hash the registry keeps of it, and by this reading.",
                      "The reading holds the kind of each figure and not that it is the right figure",
                      "a part run without 3b does not read the setting at all",
                      "The rotator the setting declares. The gate does not hold the model to it",
                      "holds nothing more than the declaration is worth",
                      "Parcel M's verifier is to read the setting against the model's code.",
                      "A closed form, from a time-step model.",
                      "A bandwidth above the sweep, in 1c.",
                      "have a latency under one word;",
                      "a latency under one word is refused",
                      "A model that hangs. There is no timeout",
                      "the gate's child refuses it"):
            self.assertIn(words, text)

    def test_every_subprocess_of_these_tests_runs_python_with_minus_b(self):
        with io.open(os.path.abspath(__file__), encoding="utf-8") as f:
            src = f.read()
        found = re.findall(r"sys\.executable, \"-I\", (\S+)", src)
        self.assertTrue(len(found) >= 5, found)
        self.assertEqual([f for f in found if f != '"-B",'], [], found)

    # --- 1c with a bandwidth above the sweep (E6)

    def test_1c_says_a_bandwidth_above_the_sweep_is_one_it_cannot_count_and_fails_it(self):
        above = self.check.NoCrossing("above", 0.0, 250e3)          # (GM7: the cause comes with the not-a-number)
        got, text = self.paper(self.check.check_1c, "1c", 0.0, above)
        self.assertEqual([m for m, k in got], ["FAIL"], text)
        self.assertIn("the gain does not fall 3 dB inside the sweep: the bandwidth lies above the sweep's top (4.5 MHz), which the gate "
                      "cannot measure, so it cannot count it as the miss it would be; this line is failed", text)
        self.assertNotIn("could not read", text)
        self.check = load_check()
        got, text = self.paper(self.check.check_1c, "1c", float("nan"), float("nan"))
        self.assertEqual([m for m, k in got], ["FAIL"], text)
        self.assertIn("the gate could not read the peaking, the bandwidth (not a finite number)", text)
        self.assertNotIn("above the sweep", text)
        self.check = load_check()
        got, text = self.paper(self.check.check_1a, "1a", 0.0, self.check.NoCrossing("above", 0.0, 250e3))
        self.assertEqual([m for m, k in got], ["FAIL"] * 3, text)
        self.assertIn("so it cannot count it as a match of the paper's", text)


KINDS_SOURCE = '''
import numpy as np


def made(which, n):
    if which == "b":
        return np.zeros(n) > 0
    if which == "c":
        return np.zeros(n, dtype=np.complex128)
    if which == "m":
        return np.zeros(n, dtype="m8[s]")
    if which == "M":
        return np.zeros(n, dtype="M8[s]")
    if which == "O":
        return np.zeros(n).astype(object)
    if which == "S":
        return np.zeros(n, dtype="S1")
    if which == "U":
        return np.zeros(n, dtype="U1")
    if which == "V":
        return np.zeros(n, dtype=[("a", "f8")])
    if which == "T":
        return np.array([""] * n, dtype=np.dtypes.StringDType())
    if which == "masked":
        return np.ma.masked_array(np.zeros(n), mask=True)
    if which == "big":
        return np.full(n, 2 ** 53 + 1, dtype=np.uint64)
    if which == "bigneg":
        return np.full(n, -(2 ** 53 + 1), dtype=np.int64)
    if which == "i53":
        return np.full(n, 2 ** 53, dtype=np.int64)
    if which == "i53neg":
        return np.full(n, -2 ** 53, dtype=np.int64)
    if which == "f4":
        return np.zeros(n, dtype=np.float32)
    raise ValueError(which)


def simulate(config, phase_in_ui, seed):
    n = len(phase_in_ui)
    return {"phase_out_ui": made(config["which"], n), "freq_ppm": np.zeros(n)}
'''

REFUSED_CASES = ("b", "c", "m", "M", "O", "S", "U", "V", "T", "masked", "big", "bigneg")


def kinds_module():
    spec = importlib.util.spec_from_loader("gate_m_kinds", loader=None)
    mod = importlib.util.module_from_spec(spec)
    exec(compile(KINDS_SOURCE, "gate_m_kinds", "exec"), mod.__dict__)
    return mod


class SeventhRound(unittest.TestCase):
    """(Added 2026-12-10, GM7, after the verifier WM6.) A: the true cause of a bandwidth that is not a number. B: the
    gate's own files read whole, and a check that judged nothing failed. C: each guard WM6's breaks found untested,
    and each refused kind of result alone. D: the report to F4 reads every sample of every run. E: children, causes,
    casts."""

    setUp = SixthRound.setUp
    printed = SixthRound.printed
    main_with = SixthRound.main_with

    # --- A. the cause of a bandwidth that is not a number

    def flat(self, fn, gain):
        self.check.gain_at = lambda *a, **k: gain
        return self.printed(fn, None, self.auth, self.lines)

    def test_a_gain_that_never_falls_and_one_under_3_db_everywhere_get_their_own_causes_in_1a_and_1c(self):
        for name, n, cannot in (("1a", 3, "a match of the paper's"), ("1c", 1, "the miss it would be")):
            self.check = load_check()
            got, text = self.flat(getattr(self.check, "check_" + name), 1.0)
            self.assertEqual([m for m, k in got], ["FAIL"] * n, text)
            self.assertEqual(text.count("the gain does not fall 3 dB inside the sweep: the bandwidth lies above the sweep's top (4.5 MHz), "
                                        "which the gate cannot measure, so it cannot count it as %s; this line is failed" % cannot), n, text)
            self.assertNotIn("3 dB down", text)
            for gain in (0.3, 0.6):
                self.check = load_check()
                got, text = self.flat(getattr(self.check, "check_" + name), gain)
                self.assertEqual([m for m, k in got], ["FAIL"] * n, text)
                self.assertEqual(text.count("the gain is 3 dB down or more at every point of the sweep, its first (0.25 MHz) too (its highest "
                                            "point is %.2f dB): no bandwidth lies inside the sweep, which the gate cannot measure, so it cannot "
                                            "count it as %s; this line is failed" % (20 * math.log10(gain), cannot)), n, text)
                self.assertNotIn("above the sweep's top", text)

    def test_the_cause_is_taken_from_the_points_of_the_sweep(self):
        ch = self.auth["gate_choices"]["transfer"]
        freqs = np.geomspace(ch["from_hz"], ch["to_hz"], ch["points"])
        for db, cause in ((np.zeros(len(freqs)), "above"), (np.linspace(-2.9, 0.0, len(freqs)), "above"),
                          (np.full(len(freqs), -3.02), "under"), (np.linspace(-3.5, -40.0, len(freqs)), "under")):
            pk, bw = self.check.peak_and_bandwidth(freqs, 10 ** (db / 20))
            self.assertTrue(math.isnan(bw))
            self.assertEqual(bw.cause, cause, db)
        _, bw = self.check.peak_and_bandwidth(freqs, 10 ** (np.linspace(0.0, -10.0, len(freqs)) / 20))
        self.assertTrue(math.isfinite(bw))
        self.check.transfer = lambda *a: (2.0, float("nan"))          # a not-a-number with no cause is one the gate could not read
        got, text = self.printed(self.check.check_1c, None, self.auth, self.lines)
        self.assertIn("the gate could not read the bandwidth (not a finite number)", text)

    # --- B. the gate's own files, read whole

    def stop_on(self, files, *words):
        stub = os.path.join(GATE, "stubs", "pass_loop.py")
        code, text = self.main_with(files, ["--model", stub, "--only", "3c"])
        self.assertEqual(code, 1, (words, text))
        for w in words:
            self.assertIn(w, text)
        self.assertIn("the model was not run\nGATE M: NOT PASSED", text)
        self.assertFalse([l for l in text.splitlines() if l.startswith("PASS")], text)
        return text

    def authority_with(self, change):
        a = copy.deepcopy(self.auth)
        change(a)
        return {"authority.json": a}

    def test_wm6s_probes_of_the_gates_own_files_are_each_a_fail_line_of_m_naming_the_file_and_the_key(self):
        A = "FAIL    M   the gate's file model/gate/authority.json: "
        probes = (
            ("offsets_ppm []", lambda a: a["gate_choices"].update(offsets_ppm=[]),
             "'gate_choices.offsets_ppm' is []; it must be a list of at least one finite number other than 0"),
            ("check_3a.settings []", lambda a: a["gate_choices"]["check_3a"].update(settings=[]),
             "'gate_choices.check_3a.settings' is []; it must be a list of at least one setting's name"),
            ("step_limit_slack_steps true", lambda a: a["gate_choices"].update(step_limit_slack_steps=True),
             "'gate_choices.step_limit_slack_steps' is true; it must be a number at least 0 and under 1"),
            ("step_limit_slack_steps Infinity", lambda a: a["gate_choices"].update(step_limit_slack_steps=float("inf")),
             "'gate_choices.step_limit_slack_steps' is Infinity; it must be a number at least 0 and under 1"),
            ("held_if_worst_error_under_ui true", lambda a: a["gate_choices"].update(held_if_worst_error_under_ui=True),
             "'gate_choices.held_if_worst_error_under_ui' is true; it must be a finite number above 0"),
            ("jitter_tolerance []", lambda a: a.update(jitter_tolerance=[]),
             "'jitter_tolerance' is []; it must be an object"),
            ("readings []", lambda a: a["jitter_tolerance"].update(readings=[]),
             "'jitter_tolerance.readings' is []; it must be a list of two different file names in model/gate (the plan's two readings)"),
            ("check_3b.seeds []", lambda a: a["gate_choices"]["check_3b"].update(seeds=[]),
             "'gate_choices.check_3b.seeds' is []; it must be a list of at least one whole number, at least 0"),
        )
        for probe, change, words in probes:
            self.check = load_check()
            self.stop_on(self.authority_with(change), A + words)

    def test_each_kind_of_fault_in_authority_json_is_named(self):
        A = "the gate's file model/gate/authority.json"
        cases = (
            (lambda a: a["gate_choices"]["check_3c"].pop("seed"), A + " has no 'gate_choices.check_3c.seed'"),
            (lambda a: a["paper_loop"].update(ui_ps="200"), A + ": 'paper_loop.ui_ps' is \"200\"; it must be a finite number above 0"),
            (lambda a: a["gate_choices"].update(ramp_ppm_per_us=float("nan")), A + ": 'gate_choices.ramp_ppm_per_us' is NaN;"),
            (lambda a: a["gate_choices"]["transfer"].update(points=18.5), A + ": 'gate_choices.transfer.points' is 18.5; it must be a whole number, at least 3"),
            (lambda a: a["gate_choices"]["transfer"].update(points=True), A + ": 'gate_choices.transfer.points' is true;"),
            (lambda a: a["gate_choices"].update(counted_from_share_of_run=1.0), A + ": 'gate_choices.counted_from_share_of_run' is 1.0;"),
            (lambda a: a["gate_choices"].update(step_limit_slack_steps=False), A + ": 'gate_choices.step_limit_slack_steps' is false;"),
            (lambda a: a["gate_choices"].update(counted_from_share_of_run=False), A + ": 'gate_choices.counted_from_share_of_run' is false;"),
            (lambda a: a["gate_choices"].update(transfer=5), A + ": 'gate_choices.transfer' is 5; it must be an object"),
            (lambda a: a["gate_choices"].update(lost_if_worst_error_over_ui=0.1),
             A + ": 'gate_choices.lost_if_worst_error_over_ui' is under its held_if_worst_error_under_ui"),
            (lambda a: a["gate_choices"]["check_2"].update(setting="frug=2^-13"),
             A + ": 'gate_choices.check_2.setting' is \"frug=2^-13\", which is not one of paper_loop.settings"),
            (lambda a: a["gate_choices"]["check_3b"].update(rate="9g9"),
             A + ": 'gate_choices.check_3b.rate' is \"9g9\", which is not a rate of spec/targets.json"),
            (lambda a: a["gate_choices"]["check_2"].update(window_words=10 ** 6),
             A + ": 'gate_choices.check_2.window_words' gives a window longer than the part of a run check 2 counts"),
            (lambda a: a["paper_loop"]["settings"].append("x"), A + ": 'paper_loop.settings' is"),
            (lambda a: a["gate_choices"]["control_loop"].update(decimation={}), A + ": 'gate_choices.control_loop.decimation' is {}; it must be a decimation of the one call's"),
            (lambda a: a["gate_choices"]["tolerance"].update(search_ui_pp=[20.0, 0.02]), A + ": 'gate_choices.tolerance.search_ui_pp' is [20.0, 0.02];"),
        )
        self.assertEqual(self.check.check_authority(self.auth, self.targets), [])
        for change, words in cases:
            self.check = load_check()
            self.stop_on(self.authority_with(change), "FAIL    M   " + words)

    def test_each_kind_of_fault_in_interface_json_and_in_a_reading_is_named(self):
        interface = read(os.path.join(ROOT, "spec", "interface.json"))
        for widths in (None, [], [20.5], ["20"], [True], 20):
            i = dict(interface, word_widths_bits=widths)
            if widths is None:
                del i["word_widths_bits"]
            self.check = load_check()
            self.stop_on({"interface.json": i}, "FAIL    M   the gate's file spec/interface.json: 'word_widths_bits' is %s; it must be a list of at least "
                         "one whole number" % json.dumps(widths))
        name = self.auth["jitter_tolerance"]["readings"][0]
        reading = read(os.path.join(GATE, name))
        R = "FAIL    M   the gate's file model/gate/%s" % name
        for text_in, why in (("null", "it holds null, not a JSON object"), ("[1]", "it holds a list, not a JSON object"), ("{not json", "it is not JSON")):
            self.check = load_check()
            self.stop_on({name: text_in}, R + " cannot be used: " + why)

        def changed(change):
            r = copy.deepcopy(reading)
            change(r)
            return {name: r}
        for change, words in ((lambda r: r["curves"].pop("frug=2^-11"), " has no 'curves.frug=2^-11'"),
                              (lambda r: r.update(curves=[]), ": 'curves' is []; it must be an object"),
                              (lambda r: r["curves"]["frug=2^-11"].update(points=[]), ": 'curves.frug=2^-11.points' is []; it must be a list of at least one point"),
                              (lambda r: r["curves"]["frug=2^-11"]["points"][0].update(f_khz="x"), ": 'curves.frug=2^-11.points' is"),
                              (lambda r: r["curves"]["frug=2^-11"]["points"][0].update(jtol_ui_pp=float("inf")), ": 'curves.frug=2^-11.points' is"),
                              (lambda r: r["curves"]["frug=2^-11"]["points"][0].update(unclear="yes"), ": 'curves.frug=2^-11.points' is")):
            self.check = load_check()
            self.stop_on(changed(change), R + words)

    def test_a_check_that_gives_no_line_of_its_own_is_failed_and_the_verdict_is_not_passed(self):
        class Mod(object):
            def close(inner):
                pass

        class Fake(object):
            ui_run = 0
            mod = Mod()

        def speaks(name, mark):
            return lambda *a: self.check.say(mark, name, "made up")
        for silent in (None, "2", "3b"):
            self.check = load_check()
            for name in self.check.ORDER:
                setattr(self.check, "check_" + name, speaks(name, "report" if name == silent else "PASS"))
            got, text = self.printed(self.check.judge, Fake(), self.check.ORDER, self.auth, self.lines, self.targets, self.widths,
                                     "setting.json", {}, [])
            if silent is None:
                self.assertIn("GATE M: PASSED", text)
                self.assertNotIn("judged nothing", text)
            else:
                self.assertIn("FAIL    %-3s this check gave no line that passes or fails, so it judged nothing" % silent, text)
                self.assertIn("GATE M: NOT PASSED", text)
                self.assertNotIn("GATE M: PASSED", text)

    # --- C. the guards WM6's breaks found untested

    def test_check_2s_phase_against_the_trace_is_tested_where_it_is_made(self):
        class Huge(object):           # a finite trace whose window means overflow: the phase against it is not a number
            ui_run = 0

            def run(inner, config, x, seed):
                return x.copy(), np.full(x.size, 1e308)
        with np.errstate(all="ignore"):
            got, text = self.printed(self.check.check_2, Huge(), self.auth, self.lines)
        fails = [l for l in text.splitlines() if l.startswith("FAIL")]
        self.assertEqual(len(fails), len(self.auth["gate_choices"]["offsets_ppm"]), text)
        self.assertTrue(all("the phase against the trace" in l.split("could not read")[1] for l in fails), text)

    def quarter_steps(self, tol):
        S = self.setting["dpc_steps_per_ui"]

        class Quarter(object):        # a phase on a grid of a quarter of the declared step
            def run(inner, config, x, seed):
                k = np.arange(x.size)          # on the grid, a quarter of a step off it at every other update
                return np.round(x[(k // 4) * 4] * S) / S + np.where((k // 4) % 2 == 1, 0.25 / S, 0.0), np.zeros(x.size)
        auth = copy.deepcopy(self.auth)
        auth["gate_choices"]["check_3b"]["seeds"] = auth["gate_choices"]["check_3b"]["seeds"][:2]
        auth["gate_choices"]["declared_steps_tolerance_steps"] = tol
        got, text = self.printed(self.check.check_3b, Quarter(), auth, self.lines, self.targets, dict(self.setting), self.widths)
        return [l for l in text.splitlines() if "for the seam with F4" in l][0]

    def test_the_report_to_f4_follows_its_tolerance_in_the_authority(self):
        self.assertIn("every change of its phase from one bit time to the next was a whole number of the declared steps (within 0.3 of a step)",
                      self.quarter_steps(0.3))
        self.check = load_check()
        rep = self.quarter_steps(0.2)
        self.assertIn("a change from one bit time to the next was 0.2500 of a step off a whole number of them (more than 0.2)", rep)

    def test_a_reading_that_cannot_be_used_is_a_fault_and_runs_no_model(self):
        name = self.auth["jitter_tolerance"]["readings"][1]
        self.stop_on({name: "null"}, "FAIL    M   the gate's file model/gate/%s cannot be used: it holds null, not a JSON object" % name)

    def test_the_largest_whole_number_is_2_to_the_53(self):
        self.assertTrue(self.check.whole(2 ** 53))
        self.assertFalse(self.check.whole(2 ** 53 + 1))
        self.assertTrue(self.check.number(2 ** 53))
        self.assertFalse(self.check.number(2 ** 53 + 1))
        refused = refused_by(self, self.check.check_setting, dict(self.setting, latency_words=2 ** 53 + 1), self.targets, self.widths)
        self.assertEqual(refused, ["the setting's 'latency_words' is %d; it must be a whole number of words, at least 1" % (2 ** 53 + 1)])
        self.assertEqual(refused_by(self, self.check.check_setting, dict(self.setting, latency_words=2 ** 53), self.targets, self.widths), [])

    def test_numpy_has_no_kind_the_gate_neither_takes_nor_refuses_and_the_child_refuses_the_same(self):
        spec = importlib.util.spec_from_file_location("gate_m_child", os.path.join(GATE, "child.py"))
        child = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(child)
        self.assertEqual(child.REFUSED_KINDS, self.check.REFUSED_KINDS)
        self.assertFalse(set(self.check.REFUSED_KINDS) & set("fiu"))
        kinds = {np.dtype(t).kind for t in set(np.sctypeDict.values())}
        if hasattr(np, "dtypes") and hasattr(np.dtypes, "StringDType"):
            kinds.add(np.dtypes.StringDType().kind)
        self.assertEqual(sorted(kinds - set("fiu" + self.check.REFUSED_KINDS)), [])
        self.assertEqual(sorted(set(self.check.REFUSED_KINDS) - kinds), [])

    def test_each_refused_kind_alone_is_refused_by_model_run(self):
        kinds = kinds_module()
        for which in REFUSED_CASES:
            class Mod(object):
                def simulate(inner, config, x, seed):
                    return {"phase_out_ui": kinds.made(which, x.size), "freq_ppm": np.zeros(x.size)}
            try:
                self.check.Model(Mod()).run({}, np.zeros(10), 1)
            except SystemExit as stop:
                got = str(stop.code)
            except Exception as e:          # (a kind let through is cast, and the cast may fail: a failure of this test)
                self.fail("%s: %s: taken, and its cast stopped on %s: %s" % (TURNED, which, type(e).__name__, e))
            else:
                self.fail("%s: taken" % which)
            if which == "masked":
                self.assertEqual(got, "the model's 'phase_out_ui' is a masked array; the gate does not judge one (it would read the values the mask hides)")
            elif which in ("big", "bigneg"):
                self.assertEqual(got, "the model's 'phase_out_ui' holds a whole number past 2^53, which a float cannot hold exactly; the gate takes none, and rounds none")
            else:
                self.assertEqual(got, "the model's 'phase_out_ui' is not an array of real numbers (numpy calls it %s); the gate takes no other kind, and casts none"
                                 % kinds.made(which, 10).dtype, which)
        for which in EXTRA_KINDS_TAKEN:
            class Mod(object):
                def simulate(inner, config, x, seed):
                    return {"phase_out_ui": kinds.made(which, x.size), "freq_ppm": np.zeros(x.size)}
            y, f = self.check.Model(Mod()).run({}, np.zeros(10), 1)
            self.assertEqual(y.dtype, np.float64)
            self.assertEqual(float(y[0]), float(kinds.made(which, 1)[0]))

    def test_each_refused_kind_alone_is_refused_by_the_gates_child(self):
        import tempfile
        import shutil
        where = tempfile.mkdtemp(prefix="openphy-gate-m-")
        kinds = kinds_module()
        try:
            path = os.path.join(where, "kinds.py")
            with io.open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(KINDS_SOURCE)
            out = io.StringIO()
            keep, sys.stdout = sys.stdout, out
            try:
                for which in REFUSED_CASES:
                    child = self.check.Child(path)
                    try:
                        with self.assertRaises(SystemExit, msg=which) as stop:
                            child.simulate({"which": which}, np.zeros(10), 1)
                    finally:
                        child.close()
                    self.assertEqual(str(stop.exception.code), "the gate refused the model's result: %s"
                                     % self.check.refusal("phase_out_ui", kinds.made(which, 10)), which)
                for which in EXTRA_KINDS_TAKEN:
                    child = self.check.Child(path)
                    try:
                        got = child.simulate({"which": which}, np.zeros(10), 1)
                    finally:
                        child.close()
                    self.assertEqual(got["phase_out_ui"].dtype, np.float64)
                    self.assertEqual(float(got["phase_out_ui"][0]), float(kinds.made(which, 1)[0]))
            finally:
                sys.stdout = keep
        finally:
            shutil.rmtree(where, ignore_errors=True)

    # --- D. the report to F4 reads every sample of every run

    def report_3b(self, make):
        S = self.setting["dpc_steps_per_ui"]
        u = self.setting["update_ui"] or self.setting["word_ui"]

        class M(object):
            def run(inner, config, x, seed):
                k = np.arange(x.size)
                return make(x, k, S, u, np.ptp(x) == 0), np.zeros(x.size)
        auth = copy.deepcopy(self.auth)
        auth["gate_choices"]["check_3b"]["seeds"] = auth["gate_choices"]["check_3b"]["seeds"][:2]
        got, text = self.printed(self.check.check_3b, M(), auth, self.lines, self.targets, dict(self.setting), self.widths)
        return [l for l in text.splitlines() if "for the seam with F4" in l][0]

    def test_the_report_to_f4_reads_every_bit_time_with_the_spread_off_and_on(self):
        rep = self.report_3b(lambda x, k, S, u, still: np.round(x[(k // u) * u] * S) / S)
        self.assertIn("What the model showed, read at every bit time of the 18 runs of this check (the spread off and on, at every level of "
                      "jitter): the largest change of its phase over any 4 UI was", rep)
        self.assertIn("every change of its phase from one bit time to the next was a whole number of the declared steps", rep)
        # WM6's model: on the grid at the start of each update, half a step off it for one bit time in every update
        self.check = load_check()
        rep = self.report_3b(lambda x, k, S, u, still: np.round(x[(k // u) * u] * S) / S + np.where(k % u == u // 2, 0.5 / S, 0.0))
        self.assertIn("its phase did not move in the declared steps: a change from one bit time to the next was 0.5000 of a step off", rep)
        # off the grid only with the spread off, by half a step at every other update
        self.check = load_check()
        rep = self.report_3b(lambda x, k, S, u, still: (np.where((k // u) % 2 == 1, 0.5 / S, 0.0) if still else np.round(x[(k // u) * u] * S) / S))
        self.assertIn("its phase did not move in the declared steps: a change from one bit time to the next was 0.5000 of a step off", rep)

    # --- E. children, causes, casts

    def test_a_null_pass_lines_m_and_a_pass_lines_list_are_told_for_what_they_are(self):
        for change, words in ((lambda t: t["pass_lines"].update(M=None), "FAIL    M   pass_lines.M of spec/targets.json is null, not an object"),
                              (lambda t: t["pass_lines"].update(M=[1]), "FAIL    M   pass_lines.M of spec/targets.json is [1], not an object"),
                              (lambda t: t.update(pass_lines=[]), "FAIL    M   spec/targets.json's pass_lines is [], not an object"),
                              (lambda t: t.update(pass_lines=None), "FAIL    M   spec/targets.json's pass_lines is null, not an object"),
                              (lambda t: t.pop("pass_lines"), "FAIL    M   spec/targets.json has no pass_lines\n")):
            self.check = load_check()
            t = copy.deepcopy(self.targets)
            change(t)
            text = self.stop_on({"targets.json": t}, words)
            self.assertNotIn("has no pass_lines.M", text)

    def test_every_python_child_of_the_tests_the_harness_and_the_gate_runs_with_minus_i_and_minus_b(self):
        import ast
        for rel, least in (("tests/test_gate_m.py", 5), ("tests/breaks_gate_m.py", 1), ("model/gate/check.py", 1)):
            with io.open(os.path.join(ROOT, rel), encoding="utf-8") as f:
                tree = ast.parse(f.read())
            found = []
            for node in ast.walk(tree):
                if isinstance(node, ast.List) and node.elts and isinstance(node.elts[0], ast.Attribute) \
                        and node.elts[0].attr == "executable" and getattr(node.elts[0].value, "id", None) == "sys":
                    found.append([getattr(e, "value", None) for e in node.elts[1:3]])
            self.assertGreaterEqual(len(found), least, rel)
            self.assertEqual([f for f in found if f != ["-I", "-B"]], [], (rel, found))

    def test_the_readme_states_the_seventh_rounds_rules_and_limits(self):
        with io.open(os.path.join(GATE, "README.md"), encoding="utf-8") as f:
            text = " ".join(f.read().split())
        for words in ("where the gain is 3 dB down or more at every point of the sweep, its first (0.25 MHz) too, the line says so",
                      "is a `FAIL` line of `M` naming the file and the key; the model is not run",
                      "a check that is run and gives no `PASS`, `FAIL` or `NO PASS` line of its own is failed",
                      "the gate knows which checks must speak because every check it runs",
                      "is told as what it is, not as absent",
                      "A masked array is refused by name",
                      "a long double's extra digits are rounded to a double's",
                      "read at every bit time of every run of 3b",
                      "this line measures everything it speaks of",
                      "A phase that stands off the code grid by the same fraction at every bit time, in the report to F4.",
                      "That a figure of `spec/targets.json` is the right one.",       # (GM9: every figure 3b reads there is now read)
                      "That the same seed gives the same result. The gate requires it of a model and does not check it.",
                      "A whole number is at most 2^53"):
            self.assertIn(words, text)


TINY, BIGF, INF, NAN = 5e-324, sys.float_info.max, float("inf"), float("nan")


def set_path(obj, path, value):
    parts = path.split(".")
    for k in parts[:-1]:
        obj = obj[k]
    obj[parts[-1]] = value


def rows_table(most):
    """Every row of AUTH_KEYS: the values taken and those refused, at both sides of every bound (GM8, section B)."""
    W = 2 ** 53
    above_0 = ([TINY, 1, BIGF], [0, 0.0, -TINY, INF, NAN, True, "1", None])
    count = ([1, W], [0, W + 1, 1.0, True])
    seed = ([0, W], [-1, W + 1, 0.0, True])
    run = ([1, most], [0, most + 1, 1.0])
    settle = ([0, most], [-1, most + 1])
    bins = ([1, most], [0, most + 1])
    name = (["x"], ["", 1, None])
    share = ([0, 0.0, 0.9999999999999999], [-TINY, 1.0, True])
    density = ([TINY, 1, 1.0], [0, 1.0000000000000002, True])
    detector = ([{"kind": "bang-bang"}, {"kind": "linear", "gain_per_ui": TINY}],
                [{"kind": "linear", "gain_per_ui": 0}, {"kind": "linear"}, {"kind": "x"}, {"kind": "bang-bang", "x": 1}, {}, "bang-bang"])
    decimation = ([{"kind": "boxcar"}, {"kind": "vote", "group_ui": 1}, {"kind": "vote", "group_ui": W}, {"kind": "gain", "gain": TINY}],
                  [{"kind": "vote", "group_ui": 0}, {"kind": "vote", "group_ui": W + 1}, {"kind": "gain", "gain": 0}, {"kind": "boxcar", "x": 1},
                   {"kind": "y"}, {}])

    def st(**k):
        return dict({"name": "a", "freq_gain": 1, "peaking_db": 0, "bandwidth_mhz": 1}, **k)
    return {
        "paper_loop.ui_ps": above_0,
        "paper_loop.config.word_ui": count,
        "paper_loop.config.latency_words": count,
        "paper_loop.config.dpc_steps_per_ui": ([2, W], [1, W + 1]),
        "paper_loop.config.phase_gain": above_0,
        "paper_loop.config.freq_limit_steps_per_word": above_0,
        "paper_loop.config.max_steps_per_update": ([None, 1, W], [0, W + 1, 1.0]),
        "paper_loop.config.detector": ([{"kind": "bang-bang"}], [{"kind": "linear", "gain_per_ui": 1}, {"kind": "bang-bang", "x": 1}, {}]),
        "paper_loop.config.decimation": ([{"kind": "vote", "group_ui": 1}, {"kind": "vote", "group_ui": W}],
                                         [{"kind": "vote", "group_ui": 0}, {"kind": "vote", "group_ui": W + 1}, {"kind": "vote", "group_ui": 1, "x": 1},
                                          {"kind": "boxcar"}]),
        "paper_loop.config.random_jitter_ui_rms": above_0,
        "paper_loop.config.transition_density": density,
        "paper_loop.linear.detector": detector,
        "paper_loop.linear.decimation": decimation,
        "paper_loop.linear.loop_gain_per_word": above_0,
        "paper_loop.settings": ([[st()], [st(freq_gain=TINY, peaking_db=-BIGF, bandwidth_mhz=TINY)], [st(freq_gain=BIGF, peaking_db=BIGF, bandwidth_mhz=BIGF)]],
                                [[], [st(name="")], [st(freq_gain=0)], [st(bandwidth_mhz=0)], [st(peaking_db=INF)], ["x"]]),
        "jitter_tolerance.bit_error_ratio": ([TINY, 0.9999999999999999], [0, 1, 1.0]),
        "jitter_tolerance.readings": ([["a.json", "b.json"]],
                                      [[], ["a.json"], ["a.json", "a.json"], ["a.json", "A.json"], ["a.json", "b.json", "c.json"],
                                       ["x/a.json", "b.json"], [".", "b.json"], ["", "b.json"],
                                       ["..", "b.json"], ["a.json", ".."], ["a.json", "b.json", "a.json"], [1, "b.json"]]),   # (GM9: WM8-17, WM8-8)
        "gate_choices.offsets_ppm": ([[TINY], [-BIGF, BIGF]], [[], [0], [INF], [True]]),
        "gate_choices.held_if_worst_error_under_ui": above_0,
        "gate_choices.lost_if_worst_error_over_ui": above_0,
        "gate_choices.ramp_ppm_per_us": above_0,
        "gate_choices.control_loop.latency_words": count,
        "gate_choices.control_loop.phase_gain": above_0,
        "gate_choices.control_loop.freq_gain": above_0,
        "gate_choices.control_loop.freq_limit_steps_per_word": ([None, TINY, BIGF], [0, INF]),
        "gate_choices.control_loop.detector": detector,
        "gate_choices.control_loop.decimation": decimation,
        "gate_choices.transition_density": density,
        "gate_choices.counted_from_share_of_run": share,
        "gate_choices.step_limit_slack_steps": share,
        "gate_choices.declared_steps_tolerance_steps": ([0, 0.49999999999999994], [-TINY, 0.5]),
        "gate_choices.transfer.from_hz": above_0,
        "gate_choices.transfer.to_hz": above_0,
        "gate_choices.transfer.points": ([3, most], [2, most + 1]),
        "gate_choices.transfer.tone_ui_peak": above_0,
        "gate_choices.transfer.ui_a_run": run,
        "gate_choices.transfer.settle_ui": settle,
        "gate_choices.transfer.seed_1a.first": seed,
        "gate_choices.transfer.seed_1a.per_setting": seed,
        "gate_choices.transfer.seed_1c": seed,
        "gate_choices.check_1c.setting": name,
        "gate_choices.check_1c.latency_times": count,
        "gate_choices.tolerance.search_ui_pp": ([[TINY, BIGF], [1, 1.0000000000000002]], [[1, 1], [0, 1], [1], [1, 2, 3], [1, INF], [2, 1]]),
        "gate_choices.tolerance.halvings": ([1, 64], [0, 65]),
        "gate_choices.tolerance.settle_ui_at_least": settle,
        "gate_choices.tolerance.settle_periods": above_0,
        "gate_choices.tolerance.periods_measured": above_0,
        "gate_choices.tolerance.ui_measured_at_least": run,
        "gate_choices.tolerance.seed": seed,
        "gate_choices.tolerance.histogram_bins": bins,
        "gate_choices.check_2.ui_a_run": run,
        "gate_choices.check_2.seed": seed,
        "gate_choices.check_2.window_words": count,
        "gate_choices.check_2.setting": name,
        "gate_choices.check_3a.ui_a_run": run,
        "gate_choices.check_3a.seed": seed,
        "gate_choices.check_3a.settings": ([["x"], ["x", "y"]], [[], [""], [1]]),
        "gate_choices.check_3b.rate": name,
        "gate_choices.check_3b.ui_a_run": run,
        "gate_choices.check_3b.seeds": ([[0], [W], [0, W]], [[], [-1], [W + 1], [1.0]]),
        "gate_choices.check_3b.still_phase_steps": share,
        "gate_choices.check_3b.skip_periods": ([0, 0.0, BIGF], [-TINY, INF, True]),
        "gate_choices.check_3b.bins": bins,
        "gate_choices.check_3c.ui_a_run": run,
        "gate_choices.check_3c.seed": seed,
    }


EXTRA_KINDS_TAKEN = ("i53", "i53neg", "f4")

CAUSES_SOURCE = '''
import os
import struct
import sys


def simulate(config, x, seed):
    w = config["which"]
    if w == "none":
        return None
    if w == "list":
        return [x, x]
    if w == "nokey":
        return {"phase_out_ui": x}
    if w == "raise":
        raise ValueError("made to raise")
    if w == "end":
        os._exit(3)
    if w == "sysexit":
        sys.exit(4)
    if w == "garbage":                   # the answer pipe, found in the frame that called this one
        answers = sys._getframe(1).f_locals["answers"]
        answers.write(struct.pack("<I", 5) + b"\\xff\\xfe{{{")
        answers.flush()
    if w in ("bighead", "notobject"):          # a head over 1 MiB, or one that is not an object (GM8b)
        answers = sys._getframe(1).f_locals["answers"]
        answers.write(struct.pack("<I", (1 << 20) + 1) if w == "bighead" else struct.pack("<I", 2) + b"[]")
        answers.flush()
        os._exit(0)
    if w == "printed":
        print("hello from the model")
    return {"phase_out_ui": x, "freq_ppm": x * 0}
'''

HIGH_PASS_SOURCE = '''
import numpy as np


def simulate(config, x, seed):          # a high-pass, its corner at 1 MHz (200 ps a bit time): WM7's model
    n = x.size
    f = np.fft.rfftfreq(n)
    fc = 1e6 * 200e-12
    y = np.fft.irfft(np.fft.rfft(x) * (1j * f / (fc + 1j * f)), n)
    return {"phase_out_ui": y, "freq_ppm": np.zeros(n)}
'''


class EighthRound(unittest.TestCase):
    """(Added 2026-12-10, GM8, after the verifier WM7.) A: the cause of a missing bandwidth read from the sweep's
    highest point, not its first. B: every row and rule of the reading at both sides of each bound. C: files bad
    only together. D: two readings. E: each cause named as the model did it. F: what the model's process reaches."""

    setUp = SixthRound.setUp
    printed = SixthRound.printed
    main_with = SixthRound.main_with
    stop_on = SeventhRound.stop_on
    authority_with = SeventhRound.authority_with

    # --- A. the first point and the highest

    SHAPES = (
        ("a gain that rises across the line and does not fall again", np.linspace(-6.0, 0.0, 18)),
        ("a first point under the line with a peak above it", np.array([-3.5, 1.0] + [0.5] * 16)),
        ("a rise above the line and a fall that stops short of 3 dB down", np.concatenate([np.linspace(-3.5, 1.0, 9), np.linspace(1.0, -2.9, 9)])),
    )

    def test_the_cause_is_read_from_the_highest_point_of_the_sweep_not_its_first(self):
        ch = self.auth["gate_choices"]["transfer"]
        freqs = np.geomspace(ch["from_hz"], ch["to_hz"], ch["points"])
        for what, db in self.SHAPES:
            self.assertLess(db[0], -3.0103, what)          # the first point under the line, the highest above it
            self.assertGreater(db.max(), -3.0103, what)
            self.check = load_check()
            pk, bw = self.check.peak_and_bandwidth(freqs, 10 ** (db / 20))
            self.assertTrue(math.isnan(bw), what)
            self.assertEqual(bw.cause, "above", what)
            gains = dict(zip(freqs, 10 ** (db / 20)))
            for name, n, cannot in (("1a", 3, "a match of the paper's"), ("1c", 1, "the miss it would be")):
                self.check = load_check()
                self.check.gain_at = lambda model, config, f, *a: gains[f]
                got, text = self.printed(getattr(self.check, "check_" + name), None, self.auth, self.lines)
                self.assertEqual([m for m, k in got], ["FAIL"] * n, (what, text))
                self.assertEqual(text.count("and the gain does not fall 3 dB inside the sweep: the bandwidth lies above the sweep's top (4.5 MHz), "
                                            "which the gate cannot measure, so it cannot count it as %s; this line is failed" % cannot), n, (what, text))
                self.assertNotIn("3 dB down", text, what)

    def test_a_high_pass_model_through_the_gates_own_command_is_told_its_true_cause(self):
        import tempfile
        import shutil
        import subprocess
        where = tempfile.mkdtemp(prefix="openphy-gm8-")
        try:
            path = os.path.join(where, "high_pass.py")
            with io.open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(HIGH_PASS_SOURCE)
            p = subprocess.run([sys.executable, "-I", "-B", os.path.join(GATE, "check.py"), "--model", path, "--only", "1a,1c"],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=1200)
        finally:
            shutil.rmtree(where, ignore_errors=True)
        text = p.stdout.decode("utf-8", "replace")
        self.assertEqual(p.returncode, 1, text)
        fails = [l for l in text.splitlines() if l.startswith("FAIL")]
        self.assertEqual(len(fails), 4, text)
        for l in fails:
            self.assertIn("and the gain does not fall 3 dB inside the sweep: the bandwidth lies above the sweep's top (4.5 MHz)", l)
        self.assertNotIn("3 dB down", text)
        self.assertTrue(text.rstrip().endswith("GATE M: NOT PASSED"), text)

    # --- B. every row and every rule, at both sides of each bound

    def test_every_row_of_the_authority_is_held_at_both_sides_of_each_bound(self):
        table = rows_table(self.check.MOST_UI)
        rows = dict(self.check.AUTH_KEYS)
        self.assertEqual(sorted(set(rows) - set(table)), [], "a row with no cases")
        self.assertEqual(sorted(set(table) - set(rows)), [], "cases for no row")
        where = "model/gate/authority.json"
        for path, (taken, refused) in table.items():
            for v in taken:
                a = copy.deepcopy(self.auth)
                set_path(a, path, v)
                self.assertEqual(self.check.held_to(a, [(path, rows[path])], where), [], (path, v))
            for v in refused:
                a = copy.deepcopy(self.auth)
                set_path(a, path, v)
                got = self.check.held_to(a, [(path, rows[path])], where)
                self.assertEqual(len(got), 1, (path, v, got))
                self.assertIn("the gate's file %s: '%s' is " % (where, path), got[0], (path, v))

    def rule_sides(self, fn, taken, refused, words):
        for change in taken:
            got = fn(change)
            self.assertFalse([g for g in got if words in g], (words, got))
        for change in refused:
            got = fn(change)
            self.assertTrue([g for g in got if words in g], (words, got))

    def authority_rule(self, change):
        a = copy.deepcopy(self.auth)
        change(a)
        return self.check.check_authority(a, self.targets)

    def test_every_rule_between_rows_is_held_at_both_sides(self):
        g = lambda a: a["gate_choices"]
        names = [s["name"] for s in self.auth["paper_loop"]["settings"]]
        tr = self.auth["gate_choices"]["transfer"]
        ui_s = self.auth["paper_loop"]["ui_ps"] * 1e-12
        least = min(L for L in range(1, 10 ** 6) if self.check.whole_periods(tr["settle_ui"] + L, tr["settle_ui"], tr["from_hz"], ui_s) >= 1)
        n2 = self.auth["gate_choices"]["check_2"]["ui_a_run"]
        word = self.auth["paper_loop"]["config"]["word_ui"]
        ww = (n2 - self.check.counted_from(n2, self.auth)) // word
        run3b = self.auth["gate_choices"]["check_3b"]["ui_a_run"]
        longest = self.check.longest_spread_period(self.targets, "5g0")

        def settle_change(v):
            return lambda a: g(a)["transfer"].update(settle_ui=v)

        def word_one(ww_):
            def change(a):
                a["paper_loop"]["config"].update(word_ui=1, decimation={"kind": "vote", "group_ui": 1})
                g(a)["check_2"].update(window_words=ww_)
            return change
        rules = (
            ("'paper_loop.settings' names a setting twice",                                   # WM7-5
             [lambda a: None], [lambda a: a["paper_loop"]["settings"][1].update(name=names[0])]),
            ("'gate_choices.check_1c.setting' is",                                            # WM7-2
             [lambda a, n=n: g(a)["check_1c"].update(setting=n) for n in names], [lambda a: g(a)["check_1c"].update(setting="frug=2^-13")]),
            ("'gate_choices.check_2.setting' is",
             [lambda a, n=n: g(a)["check_2"].update(setting=n) for n in names], [lambda a: g(a)["check_2"].update(setting="frug=2^-13")]),
            ("'gate_choices.check_3a.settings' names",                                         # WM7-9
             [lambda a: g(a)["check_3a"].update(settings=names[:1])], [lambda a: g(a)["check_3a"].update(settings=names[:1] + ["frug=2^-13"])]),
            ("is under its held_if_worst_error_under_ui",
             [lambda a: g(a).update(held_if_worst_error_under_ui=0.3, lost_if_worst_error_over_ui=0.3)],
             [lambda a: g(a).update(held_if_worst_error_under_ui=0.3, lost_if_worst_error_over_ui=math.nextafter(0.3, 0))]),
            ("'gate_choices.transfer.to_hz' is not above its from_hz",                         # WM7-6
             [lambda a: g(a)["transfer"].update(to_hz=math.nextafter(tr["from_hz"], INF))], [lambda a: g(a)["transfer"].update(to_hz=tr["from_hz"])]),
            ("'gate_choices.transfer.settle_ui' is not under its ui_a_run",                    # WM7-7
             [settle_change(tr["ui_a_run"] - 1)], [settle_change(tr["ui_a_run"]), settle_change(tr["ui_a_run"] + 1)]),
            ("holds no whole period of the sweep's lowest tone",
             [lambda a: g(a)["transfer"].update(ui_a_run=tr["settle_ui"] + least)], [lambda a: g(a)["transfer"].update(ui_a_run=tr["settle_ui"] + least - 1)]),
            ("'paper_loop.config.decimation', a vote over",                                    # WM7-8 (a group longer than the word), and one that does not divide it
             [lambda a, n=n: a["paper_loop"]["config"]["decimation"].update(group_ui=n) for n in (1, 2, 4, 8)],
             [lambda a, n=n: a["paper_loop"]["config"]["decimation"].update(group_ui=n) for n in (3, 16)]),
            ("'paper_loop.linear.decimation', a vote over",
             [lambda a: a["paper_loop"]["linear"].update(decimation={"kind": "vote", "group_ui": 8})],
             [lambda a: a["paper_loop"]["linear"].update(decimation={"kind": "vote", "group_ui": 3})]),
            ("check 2 reads a slope across each window", [word_one(2)], [word_one(1)]),
            ("gives a window longer than the part of a run check 2 counts",
             [lambda a: g(a)["check_2"].update(window_words=ww)], [lambda a: g(a)["check_2"].update(window_words=ww + 1)]),
            ("which is not a rate of spec/targets.json", [lambda a: None], [lambda a: g(a)["check_3b"].update(rate="9g9")]),
            ("reaches past its runs of",
             [lambda a: g(a)["check_3b"].update(skip_periods=(run3b - 1) / longest)],
             [lambda a: g(a)["check_3b"].update(skip_periods=run3b / longest * (1 + 1e-12)), lambda a: g(a)["check_3b"].update(skip_periods=10)]),
            ("'paper_loop.config' holds",
             [lambda a: None], [lambda a: a["paper_loop"]["config"].update(update_ui="x"), lambda a: a["paper_loop"]["config"].update(about="a note")]),
        )
        for words, taken, refused in rules:
            self.rule_sides(self.authority_rule, taken, refused, words)
        # with pass_lines.M (check 3c)
        c = self.lines["control_step_per_word"]

        def together(change):
            a = copy.deepcopy(self.auth)
            change(a)
            return self.check.check_together(a, self.lines)
        self.rule_sides(together, [lambda a: g(a)["check_3c"].update(ui_a_run=c["word_ui"] + 1)], [lambda a: g(a)["check_3c"].update(ui_a_run=c["word_ui"]),
                                                                                                 lambda a: g(a)["check_3c"].update(ui_a_run=1)],
                        "holds no whole span of check 3c's update")
        self.rule_sides(together, [lambda a, n=n: g(a)["control_loop"].update(decimation={"kind": "vote", "group_ui": n}) for n in (1, 4, 20)],
                        [lambda a, n=n: g(a)["control_loop"].update(decimation={"kind": "vote", "group_ui": n}) for n in (3, 40)],
                        "'gate_choices.control_loop.decimation', a vote over")
        # with a reading (check 1b's run at each point)
        name = self.auth["jitter_tolerance"]["readings"][0]
        reading = read(os.path.join(GATE, name))

        def at(f_khz):
            def change(r):
                r["curves"]["frug=2^-11"]["points"][0].update(f_khz=f_khz)
            return change

        def reading_rule(change):
            r = copy.deepcopy(reading)
            change(r)
            return self.check.check_reading(r, name, self.auth)
        self.rule_sides(reading_rule, [at(3.6)], [at(3.4), at(TINY)], "where check 1b's run would be longer than")
        # with the setting (check 3b's runs against its update)
        upd = self.setting["update_ui"] or self.setting["word_ui"]
        self.rule_sides(lambda run: refused_by(self, self.check.check_setting, dict(self.setting), self.targets, self.widths, run), [upd + 1, None], [upd, 1],
                        "is not shorter than check 3b's runs")

    def test_the_refused_kinds_of_a_result_at_both_sides_of_2_to_the_53(self):
        kinds = kinds_module()
        self.assertEqual(int(kinds.made("i53", 1)[0]), 2 ** 53)
        self.assertEqual(int(kinds.made("i53neg", 1)[0]), -2 ** 53)
        self.assertEqual(int(kinds.made("big", 1)[0]), 2 ** 53 + 1)
        self.assertEqual(int(kinds.made("bigneg", 1)[0]), -(2 ** 53 + 1))
        for which, taken in (("i53", True), ("i53neg", True), ("big", False), ("bigneg", False)):
            self.assertEqual(self.check.refusal("phase_out_ui", kinds.made(which, 3)) is None, taken, which)
        self.assertIn("bigneg", REFUSED_CASES)
        self.assertIn("big", REFUSED_CASES)
        self.assertIn("i53neg", EXTRA_KINDS_TAKEN)

    # --- C. files that are bad only together, through main

    def test_wm7s_files_bad_only_together_are_each_a_fail_line_of_m_and_run_no_model(self):
        A = "FAIL    M   the gate's file model/gate/authority.json: "
        T = "FAIL    M   the gate's files model/gate/authority.json and spec/targets.json together: "
        for change, words in (
                (lambda a: a["gate_choices"]["check_3b"].update(skip_periods=10), A + "'gate_choices.check_3b.skip_periods', 10 periods"),
                (lambda a: a["paper_loop"]["config"]["decimation"].update(group_ui=3), A + "'paper_loop.config.decimation', a vote over 3 UI, does not divide its word of 8 UI"),
                (lambda a: a["paper_loop"]["config"].update(update_ui="x"), A + "'paper_loop.config' holds 'update_ui', a key the gate does not read"),
                (lambda a: a["gate_choices"]["transfer"].update(ui_a_run=50000), A + "'gate_choices.transfer.ui_a_run' less its settle_ui holds no whole period"),
                (lambda a: a["gate_choices"]["check_3c"].update(ui_a_run=1), T + "'gate_choices.check_3c.ui_a_run', 1 UI, holds no whole span"),
                (lambda a: a["gate_choices"]["check_3b"].update(ui_a_run=1), A + "'gate_choices.check_3b.skip_periods', 2 periods"),
                (lambda a: a["gate_choices"]["transfer"].update(ui_a_run=10 ** 8), A + "'gate_choices.transfer.ui_a_run' is 100000000; it must be a whole number of bit times, at least 1 and at most 20000000"),
                (lambda a: a["gate_choices"]["tolerance"].update(halvings=2 ** 53), A + "'gate_choices.tolerance.halvings' is 9007199254740992;")):
            self.check = load_check()
            self.stop_on(self.authority_with(change), words)

    # --- D. both readings

    def test_one_reading_or_the_same_reading_twice_is_refused(self):
        first = self.auth["jitter_tolerance"]["readings"][0]
        for readings in ([first], [first, first], [first, first.upper()]):
            self.check = load_check()
            self.stop_on(self.authority_with(lambda a: a["jitter_tolerance"].update(readings=readings)),
                         "FAIL    M   the gate's file model/gate/authority.json: 'jitter_tolerance.readings' is %s; it must be a list of two "
                         "different file names in model/gate (the plan's two readings)" % json.dumps(readings))

    # --- E. each cause as the model did it

    def test_each_cause_the_gate_gives_is_what_the_model_did(self):
        import tempfile
        import shutil
        for which, ret in (("none", None), ("list", [1])):
            class Mod(object):
                def simulate(inner, config, x, seed):
                    return ret
            with self.assertRaises(SystemExit) as stop:
                refused_by(self, self.check.Model(Mod()).run, {}, np.zeros(10), 1)
            self.assertEqual(str(stop.exception.code), "the model's simulate() returned %s; it must return a dict holding 'phase_out_ui' and 'freq_ppm'"
                             % ("nothing (None)" if ret is None else "a list"), which)
        table = (
            ("none", "the model's simulate() returned nothing (None); it must return a dict holding 'phase_out_ui' and 'freq_ppm'"),
            ("list", "the model's simulate() returned a list; it must return a dict holding 'phase_out_ui' and 'freq_ppm'"),
            ("nokey", "the model's result has no 'freq_ppm'"),
            ("raise", "the model raised ValueError: made to raise"),
            ("sysexit", "the model raised SystemExit: 4"),
            ("end", "the model's process ended before it answered (it exited with code 3)"),
            ("garbage", "the model's process wrote something that is not an answer on the gate's pipe for answers (UnicodeDecodeError)"),
            ("bighead", "the model's process wrote something that is not an answer on the gate's pipe for answers (a head of 1048577 bytes)"),
            ("notobject", "the model's process wrote something that is not an answer on the gate's pipe for answers (a head that is not an object)"),
            ("printed", None),
        )
        where = tempfile.mkdtemp(prefix="openphy-gm8-")
        try:
            path = os.path.join(where, "causes.py")
            with io.open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(CAUSES_SOURCE)
            for which, words in table:
                out = io.StringIO()
                keep, sys.stdout = sys.stdout, out
                try:
                    child = self.check.Child(path)
                    try:
                        if words is None:
                            y, fr = self.check.Model(child).run({"which": which}, np.arange(10.0), 1)
                            self.assertEqual(list(y), list(np.arange(10.0)))
                        else:
                            with self.assertRaises(SystemExit, msg=which) as stop:
                                refused_by(self, self.check.Model(child).run, {"which": which}, np.zeros(10), 1)
                    finally:
                        child.close()
                finally:
                    sys.stdout = keep
                if words is None:
                    self.assertIn("model said: hello from the model", out.getvalue())
                else:
                    self.assertEqual(str(stop.exception.code), words, which)
        finally:
            shutil.rmtree(where, ignore_errors=True)

    # --- F. what the model's process reaches

    def small_tree(self, where):
        """The gate, its files and the passing stub, copied to a tree of their own under where."""
        import shutil
        os.makedirs(os.path.join(where, "model", "gate", "stubs"))
        os.makedirs(os.path.join(where, "spec"))
        names = ["check.py", "child.py", "authority.json"] + list(self.auth["jitter_tolerance"]["readings"]) + ["stubs/pass_loop.py", "stubs/pass_setting.json"]
        for n in names:
            shutil.copyfile(os.path.join(GATE, n), os.path.join(where, "model", "gate", n))
        for n in ("targets.json", "interface.json"):
            shutil.copyfile(os.path.join(ROOT, "spec", n), os.path.join(where, "spec", n))
        return os.path.join(where, "model", "gate")

    @unittest.skipUnless(sys.platform.startswith("linux"), "the gate closes and kills on Linux only")
    def test_nothing_is_imported_after_the_gates_head_but_ctypes_and_planted_names_are_not_loaded(self):
        import tempfile
        import shutil
        import subprocess
        where = tempfile.mkdtemp(prefix="openphy-gm8-")
        try:
            gate = self.small_tree(os.path.join(where, "t"))
            marks = os.path.join(where, "marks")
            os.makedirs(marks)
            planted = ("numpy", "json", "struct", "ctypes", "codecs", "colorsys", "sitecustomize", "usercustomize", "subprocess", "threading")
            for place in (os.path.join(where, "t"), gate):
                for n in planted:
                    with io.open(os.path.join(place, n + ".py"), "w", encoding="utf-8") as f:
                        f.write("open(%r, 'w').close()\n" % os.path.join(marks, "%s-%d" % (n, len(place))))
            p = subprocess.run([sys.executable, "-I", "-B", "-X", "importtime", os.path.join(gate, "check.py"), "--model", os.path.join(gate, "stubs", "pass_loop.py"),
                                "--setting", os.path.join(gate, "stubs", "pass_setting.json"), "--only", "3c"],
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, cwd=os.path.join(where, "t"), timeout=600)
            text = p.stdout.decode("utf-8", "replace")
            self.assertEqual(os.listdir(marks), [], text)
        finally:
            shutil.rmtree(where, ignore_errors=True)
        lines = text.splitlines()
        self.assertIn("GATE M: part run (3c), no pass given", lines, text)
        head = [i for i, l in enumerate(lines) if l.startswith("gate M  model:")]
        self.assertEqual(len(head), 1, text)
        late = [l for l in lines[head[0]:] if l.startswith("import time:")]
        names = [l.split("|")[-1].strip() for l in late]
        self.assertEqual([n for n in names if not (n == "ctypes" or n.startswith(("ctypes.", "_ctypes")))], [], late)

    @unittest.skipUnless(sys.platform.startswith("linux"), "the gate closes and kills on Linux only")
    def test_a_process_the_model_leaves_in_its_group_is_gone_when_the_gate_ends(self):
        import tempfile
        import shutil
        import subprocess
        import time
        where = tempfile.mkdtemp(prefix="openphy-gm8-")
        try:
            pidfile = os.path.join(where, "pid")
            path = os.path.join(where, "forks.py")
            with io.open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write("import os\nimport time\npid = os.fork()\nif pid == 0:\n    time.sleep(120)\n    os._exit(0)\n"
                        "with open(%r, 'w') as f:\n    f.write(str(pid))\n\n\ndef simulate(config, x, seed):\n    raise RuntimeError('made to stop')\n" % pidfile)
            cmd = [sys.executable, "-I", "-B", os.path.join(GATE, "check.py"), "--only", "3c", "--model", path]
            t0 = time.time()
            p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=600)
            took = time.time() - t0
            with io.open(pidfile, encoding="utf-8") as f:
                pid = int(f.read())
            self.assertEqual(p.returncode, 1)
            self.assertIn("the model raised RuntimeError: made to stop", p.stderr.decode("utf-8", "replace"))
            self.assertLess(took, 9.0, "the gate waited for what the model left behind")
            state = None
            for _ in range(50):
                try:
                    with io.open("/proc/%d/stat" % pid, encoding="utf-8") as f:
                        state = f.read().rsplit(")", 1)[1].split()[0]
                except OSError:
                    state = "gone"
                if state in ("gone", "Z", "X"):
                    break
                time.sleep(0.1)
            self.assertIn(state, ("gone", "Z", "X"), "the model's process %d outlived the gate" % pid)
        finally:
            shutil.rmtree(where, ignore_errors=True)

    def test_the_readme_states_the_eighth_rounds_rules_and_limits(self):
        with io.open(os.path.join(GATE, "README.md"), encoding="utf-8") as f:
            text = " ".join(f.read().split())
        for words in ("Which is decided by the highest of the sweep's points, not its first",
                      "read from the highest of the sweep's 18 points (not from its first)",
                      "the reading also refuses every combination the checks' arithmetic cannot judge",
                      "a key outside them is refused, not dropped",
                      "`jitter_tolerance.readings` names two different files",
                      "That they were made apart, by two people, is not something the gate can know",
                      "What runs above the gate, and where its output goes, is the one command's to state, not this file's.",
                      "a model's process can put a line into the output above the gate",
                      "the gate's last line and its exit code are not moved by it",
                      "Nothing is loaded into the gate's process once a model has run",
                      "The model's process leads a process group of its own, and the whole group is killed",
                      "A process the model starts and moves out of that group on purpose",
                      "- A trace of one update or less, with the step limit: it has no whole span, and `steps_moved` gives 0 for it.",
                      "No run of the gate's is that short: since the gate's eighth round the reading refuses",
                      "A figure of the gate's files far past any the checks were built for.",
                      "returned nothing (None)",
                      "it also refuses each figure where a check divides by what it makes or makes a stimulus of it"):
            self.assertIn(words, text)
        for words in ("`env/run`", "container", "first process"):
            self.assertNotIn(words, text)


class TheMendOfTheEighthRound(unittest.TestCase):
    """(Added 2026-12-10, GM8b.) Each figure where a check divides by what it makes, or makes a stimulus of it, at both
    sides of what the reading takes; and the least values that stopped the gate, through main."""

    setUp = SixthRound.setUp
    main_with = SixthRound.main_with
    stop_on = SeventhRound.stop_on
    authority_with = SeventhRound.authority_with
    rule_sides = EighthRound.rule_sides
    authority_rule = EighthRound.authority_rule

    def test_each_figure_the_checks_arithmetic_needs_is_held_at_both_sides(self):
        g = lambda a: a["gate_choices"]
        BIG = sys.float_info.max

        def edge(holds, start):
            # the largest float at which holds() is true, near start (holds is true below its edge, false above)
            x = start
            while holds(x):
                x = math.nextafter(x, INF)
            while not holds(x):
                x = math.nextafter(x, 0)
            return x
        ui_s = self.auth["paper_loop"]["ui_ps"] * 1e-12
        top = edge(lambda f: f * ui_s < 0.5, 0.5 / ui_s)
        n1 = g(self.auth)["transfer"]["ui_a_run"]
        n2 = g(self.auth)["check_2"]["ui_a_run"]
        n3 = g(self.auth)["check_3a"]["ui_a_run"]
        most_tone = edge(lambda t: math.isfinite(2.0 * t * n1), 0.5 * BIG / n1)
        most_ppm = edge(lambda p: math.isfinite(abs(p) * 1e-6 * n2), BIG / (1e-6 * n2))
        most_ramp = edge(lambda r: math.isfinite(0.5 * (r * 1e-6 * ui_s / 1e-6) * n3 * n3), BIG / (0.5 * ui_s * n3 * n3))
        for v in (top, most_tone, most_ppm, most_ramp):
            self.assertTrue(math.isfinite(math.nextafter(v, INF)), v)
        rules = (
            ("'gate_choices.transfer.to_hz'", [lambda a: g(a)["transfer"].update(to_hz=top)],
             [lambda a: g(a)["transfer"].update(to_hz=math.nextafter(top, INF)), lambda a: g(a)["transfer"].update(to_hz=BIG)]),
            ("'gate_choices.transfer.tone_ui_peak'", [lambda a: g(a)["transfer"].update(tone_ui_peak=1e-290), lambda a: g(a)["transfer"].update(tone_ui_peak=most_tone)],
             [lambda a: g(a)["transfer"].update(tone_ui_peak=math.nextafter(1e-290, 0)), lambda a: g(a)["transfer"].update(tone_ui_peak=TINY),
              lambda a: g(a)["transfer"].update(tone_ui_peak=math.nextafter(most_tone, INF)), lambda a: g(a)["transfer"].update(tone_ui_peak=BIG)]),
            ("'gate_choices.tolerance.search_ui_pp'", [lambda a: g(a)["tolerance"].update(search_ui_pp=[1, BIG]),
                                                      lambda a: g(a)["tolerance"].update(search_ui_pp=[TINY, 1])],
             [lambda a: g(a)["tolerance"].update(search_ui_pp=[2, BIG]), lambda a: g(a)["tolerance"].update(search_ui_pp=[TINY, math.nextafter(TINY, 1)])]),
            ("'gate_choices.offsets_ppm' holds", [lambda a: g(a).update(offsets_ppm=[most_ppm, -most_ppm])],
             [lambda a: g(a).update(offsets_ppm=[math.nextafter(most_ppm, INF)]), lambda a: g(a).update(offsets_ppm=[100, -BIG])]),
            ("ppm per microsecond, over check 3a's runs", [lambda a: g(a).update(ramp_ppm_per_us=most_ramp), lambda a: g(a).update(ramp_ppm_per_us=1e-250)],
             [lambda a: g(a).update(ramp_ppm_per_us=math.nextafter(most_ramp, INF)), lambda a: g(a).update(ramp_ppm_per_us=BIG)]),
        )
        for words, taken, refused in rules:
            self.rule_sides(self.authority_rule, taken, refused, words)
        # the closed form alone: a ramp it takes, and the same ramp with a loop gain that makes the closed form 0
        self.rule_sides(self.authority_rule, [lambda a: g(a).update(ramp_ppm_per_us=1e-250)],
                        [lambda a: g(a).update(ramp_ppm_per_us=TINY),
                         lambda a: (g(a).update(ramp_ppm_per_us=1e-250), a["paper_loop"]["linear"].update(loop_gain_per_word=BIG))],
                        "gives check 3a a closed-form error")
        # check 3c's stimulus, from pass_lines.M
        a3c = copy.deepcopy(self.auth)                 # runs of MOST_UI: past 1e6 UI a finite offset can make a phase that is not
        g(a3c)["check_3c"]["ui_a_run"] = n3c = self.check.MOST_UI      # finite (at the file's own 600000 UI none can)

        def together(change):
            lines = copy.deepcopy(self.lines)
            change(lines["control_step_per_word"])
            return self.check.check_together(a3c, lines)
        most_3c = edge(lambda p: math.isfinite(abs(p) * 1e-6 * n3c), BIG / (1e-6 * n3c))
        self.rule_sides(together, [lambda c_: c_.update(must_lose_ppm=most_3c)],
                        [lambda c_: c_.update(must_lose_ppm=math.nextafter(most_3c, INF)), lambda c_: c_.update(must_hold_ppm=-BIG)],
                        "pass_lines.M.control_step_per_word.must_")
        # a reading's point at half the bit rate
        name = self.auth["jitter_tolerance"]["readings"][0]
        reading = read(os.path.join(GATE, name))
        top_khz = edge(lambda f: f * 1e3 * ui_s < 0.5, top / 1e3)

        def at(f_khz):
            def change(r):
                r["curves"]["frug=2^-11"]["points"][0].update(f_khz=f_khz)
            return change

        def reading_rule(change):
            r = copy.deepcopy(reading)
            change(r)
            return refused_by(self, self.check.check_reading, r, name, self.auth)
        self.rule_sides(reading_rule, [at(top_khz)], [at(math.nextafter(top_khz, INF)), at(BIG)], "not under half the bit rate")
        # whole_periods itself, past half a cycle a UI
        self.assertEqual(self.check.whole_periods(100, 0, 0.25, 1.0), 25)
        self.assertEqual(refused_by(self, self.check.whole_periods, 100, 0, BIG, BIG), 0)

    def test_the_least_values_that_stopped_the_gate_are_each_a_fail_line_of_m_and_run_no_model(self):
        A = "FAIL    M   the gate's file model/gate/authority.json: "
        for change, words in (
                (lambda a: a["gate_choices"].update(ramp_ppm_per_us=TINY), A + "'gate_choices.ramp_ppm_per_us', 4.94066e-324 ppm per microsecond, gives check 3a"),
                (lambda a: a["gate_choices"]["transfer"].update(tone_ui_peak=TINY), A + "'gate_choices.transfer.tone_ui_peak', 4.94066e-324 UI, is outside"),
                (lambda a: a["gate_choices"]["transfer"].update(to_hz=1e300), A + "'gate_choices.transfer.to_hz', 1e+300 Hz, is not under half the bit rate"),
                (lambda a: a["paper_loop"].update(ui_ps=1e300), A + "'gate_choices.transfer.to_hz'")):
            self.check = load_check()
            self.stop_on(self.authority_with(change), words)


# A model's head (GM9): it forks a sleeper that ignores SIGTERM, SIGHUP and SIGINT, so that only SIGKILL ends it, and
# writes the sleeper's process id where the test reads it. What follows the head is the model itself.
SLEEPER_HEAD = '''import os
import signal
import struct
import sys
import time
_pid = os.fork()
if _pid == 0:
    for _s in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
        signal.signal(_s, signal.SIG_IGN)
    time.sleep(300)
    os._exit(0)
with open(%(pidfile)r, "w") as _f:
    _f.write(str(_pid))
'''

# A model that writes a head of its own on the answer pipe at its first call, and ends (GM9, section B).
WRITES_HEAD = '''
def simulate(config, x, seed):
    answers = sys._getframe(1).f_locals["answers"]
    head = %r
    answers.write(struct.pack("<I", len(head)) + head)
    answers.flush()
    os._exit(0)
'''

PAD_SOURCE = '''import os
import struct
import sys


def simulate(config, x, seed):          # a head of exactly config["size"] bytes, or only a length past 1 MiB (GM9, E)
    answers = sys._getframe(1).f_locals["answers"]
    size = config["size"]
    body = b'{"ok": false, "error": "padded"}'
    answers.write(struct.pack("<I", size) + (body + b" " * (size - len(body)) if size <= (1 << 20) else b""))
    answers.flush()
    os._exit(0)
'''

# The gate's own guarded(), with judge() made to raise what a test names: an error of any kind from inside the gate.
DRIVER_SOURCE = '''import importlib.util
import sys
spec = importlib.util.spec_from_file_location("gate_m_check_driven", %(check)r)
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)


def judge(*args, **kwargs):
    raise %(raised)s


check.judge = judge
sys.exit(check.guarded(sys.argv[1:]))
'''

# The gate's own guarded(), with the reading made to take a skip that leaves nothing of check 3b's runs (GM9, C).
DRIVER_SKIP_SOURCE = '''import importlib.util
import sys
spec = importlib.util.spec_from_file_location("gate_m_check_driven", %(check)r)
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)
real = check.check_authority


def check_authority(auth, targets):
    bad = real(auth, targets)
    auth["gate_choices"]["check_3b"].update(ui_a_run=20000, skip_periods=1.0)     # a period at 33 kHz is 151515 UI
    return bad


check.check_authority = check_authority
sys.exit(check.guarded(sys.argv[1:]))
'''


class NinthRound(unittest.TestCase):
    """(Added 2026-12-11, GM9, after the verifier WM8.) A: every way out of the gate ends the model's group. B: what
    the model sends is told as what it is. C: the reading's own arithmetic, products included, and spec/targets.json's
    figures. D: the spread's longest period held to a figure. E: every edge WM8 broke. (F is in TheBreakHarness.)"""

    setUp = SixthRound.setUp
    main_with = SixthRound.main_with
    stop_on = SeventhRound.stop_on
    authority_with = SeventhRound.authority_with
    rule_sides = EighthRound.rule_sides
    authority_rule = EighthRound.authority_rule

    # --- A. every way out ends the model's group

    def state_of(self, pid):
        """The state of a process by /proc, waiting up to 5 s for it to be gone (or a zombie, which is ended)."""
        import time
        state = None
        for _ in range(50):
            try:
                with io.open("/proc/%d/stat" % pid, encoding="utf-8") as f:
                    state = f.read().rsplit(")", 1)[1].split()[0]
            except OSError:
                state = "gone"
            if state in ("gone", "Z", "X"):
                return state
            time.sleep(0.1)
        try:
            os.kill(pid, 9)            # (the process this test's own model recorded, left alive: it is a failure below)
        except OSError:
            pass
        return state

    def through_gate(self, body, raised=None, send=None, head=True, only="3c", driver=None, limit=60):
        """The gate's own command on a model (SLEEPER_HEAD and body), or the gate driven with judge() raising raised
        (or by driver, a source of the DRIVER kind); send: a signal sent to the gate once the model is inside
        simulate(). A gate still running after limit seconds is killed, and its exit code is then -9. Returns the
        exit code, stdout, stderr, and the state of the sleeper once the gate has ended (None without the head)."""
        import tempfile
        import shutil
        import subprocess
        import time
        where = tempfile.mkdtemp(prefix="openphy-gm9-")
        try:
            pidfile, ready = os.path.join(where, "pid"), os.path.join(where, "ready")
            path = os.path.join(where, "model.py")
            with io.open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write((SLEEPER_HEAD % {"pidfile": pidfile} if head else "import os\nimport struct\nimport sys\nimport time\n")
                        + body.replace("READY", repr(ready)))
            script = os.path.join(GATE, "check.py")
            if raised is not None or driver is not None:
                script = os.path.join(where, "driver.py")
                with io.open(script, "w", encoding="utf-8", newline="\n") as f:
                    f.write((driver or DRIVER_SOURCE) % {"check": os.path.join(GATE, "check.py"), "raised": raised})
            p = subprocess.Popen([sys.executable, "-I", "-B", script, "--only", only, "--model", path,
                                  "--setting", os.path.join(GATE, "stubs", "pass_setting.json")], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            if send is not None:
                t0 = time.time()
                while not os.path.exists(ready) and time.time() - t0 < 120 and p.poll() is None:
                    time.sleep(0.05)
                os.kill(p.pid, send)
            try:
                out, err = p.communicate(timeout=limit)
            except subprocess.TimeoutExpired:
                p.kill()                       # (the gate this test started, held past its limit: a failure below)
                out, err = p.communicate()
            state = None
            if head:
                with io.open(pidfile, encoding="utf-8") as f:
                    state = self.state_of(int(f.read()))
        finally:
            shutil.rmtree(where, ignore_errors=True)
        return p.returncode, out.decode("utf-8", "replace"), err.decode("utf-8", "replace"), state

    PASSING = ("\nwith open(%r, encoding='utf-8') as _f:\n    exec(compile(_f.read(), 'pass_loop.py', 'exec'))\n"
               % os.path.join(GATE, "stubs", "pass_loop.py"))
    WAITS = "\n\ndef simulate(config, x, seed):\n    open(READY, 'w').close()\n    time.sleep(120)\n"

    @unittest.skipUnless(sys.platform.startswith("linux"), "the gate ends groups and catches signals on Linux only")
    def test_the_verdict_ends_the_models_group(self):
        code, out, err, state = self.through_gate(self.PASSING)
        self.assertEqual(out.splitlines()[-1], "GATE M: part run (3c), no pass given", out + err)
        self.assertEqual(code, 1)
        self.assertIn(state, ("gone", "Z", "X"), "the sleeper the model forked outlived the gate's verdict")

    STOPS = (
        ("raise", "\n\ndef simulate(config, x, seed):\n    raise RuntimeError('made to stop')\n", "the model raised RuntimeError: made to stop"),
        ("none", "\n\ndef simulate(config, x, seed):\n    return None\n", "the model's simulate() returned nothing (None)"),
        ("end", "\n\ndef simulate(config, x, seed):\n    os._exit(3)\n", "the model's process ended before it answered (it exited with code 3)"),
        ("garbage", WRITES_HEAD % b"\xff\xfe{{{", "the model's process wrote something that is not an answer on the gate's pipe for answers (UnicodeDecodeError)"),
        ("refused", "\n\ndef simulate(config, x, seed):\n    return {'phase_out_ui': x * 1j, 'freq_ppm': x}\n",
         "the gate refused the model's result: the model's 'phase_out_ui' is not an array of real numbers"),
        ("load", "\nraise RuntimeError('made not to load')\n", "did not load as a model: RuntimeError: made not to load"),
    )

    @unittest.skipUnless(sys.platform.startswith("linux"), "the gate ends groups and catches signals on Linux only")
    def test_each_stop_by_name_ends_the_models_group(self):
        for which, body, words in self.STOPS:
            code, out, err, state = self.through_gate(body)
            self.assertEqual(code, 1, which)
            self.assertIn(words, err, (which, out, err))
            self.assertNotIn("GATE M:", out, which)
            self.assertIn(state, ("gone", "Z", "X"), "%s: the sleeper the model forked outlived the gate" % which)

    RAISED = (
        ("ZeroDivisionError('made')", "the gate stopped on an error it did not expect (ZeroDivisionError): made"),
        ("MemoryError()", "the gate stopped on an error it did not expect (MemoryError): "),
        ("RecursionError('made')", "the gate stopped on an error it did not expect (RecursionError): made"),
        ("SystemExit('made to stop by name')", "made to stop by name"),
        ("KeyboardInterrupt()", "the gate was interrupted (KeyboardInterrupt) before it ended; it gives no verdict"),
        ("GeneratorExit('made')", "GeneratorExit: made"),
    )

    @unittest.skipUnless(sys.platform.startswith("linux"), "the gate ends groups and catches signals on Linux only")
    def test_an_error_of_any_kind_from_inside_the_gate_ends_the_models_group(self):
        for raised, words in self.RAISED:
            code, out, err, state = self.through_gate(self.PASSING, raised=raised)
            self.assertEqual(code, 1, raised)
            self.assertIn(words, err, (raised, out, err))
            self.assertIn(state, ("gone", "Z", "X"), "%s: the sleeper the model forked outlived the gate" % raised)

    SIGNALS = ("SIGTERM", "SIGHUP", "SIGINT", "SIGQUIT", "SIGUSR1", "SIGALRM")

    @unittest.skipUnless(sys.platform.startswith("linux"), "the gate ends groups and catches signals on Linux only")
    def test_each_signal_the_gate_catches_ends_the_models_group(self):
        import signal
        for name in self.SIGNALS:
            code, out, err, state = self.through_gate(self.WAITS, send=getattr(signal, name))
            self.assertEqual(code, 1, (name, out, err))
            self.assertIn("the gate was stopped by %s before it ended; it gives no verdict" % name, err, (name, out, err))
            self.assertIn(state, ("gone", "Z", "X"), "%s: the sleeper the model forked outlived the gate" % name)
        self.assertEqual(set(self.SIGNALS) - set(self.check.CAUGHT_NAMES), set())

    # --- B. what the model sends, through the gate's own command

    NOT = "the model's process wrote something that is not an answer on the gate's pipe for answers (%s)"
    SENT = (
        ("a head nested too deeply", WRITES_HEAD % (b"[" * 400000 + b"]" * 400000), NOT % "a head nested too deeply to read"),
        ("a shape whose sides pass and whose count does not",
         WRITES_HEAD % b'{"ok": true, "shapes": {"phase_out_ui": [40000000, 40000000], "freq_ppm": [10]}}',
         NOT % "a shape of 1600000000000000 entries, more than the 40000000 the gate reads"),
        ("a head {}", WRITES_HEAD % b"{}", NOT % "a head with no 'ok' of true or false"),
        ("a head that is a list", WRITES_HEAD % b"[]", NOT % "a head that is not an object"),
        ("a head ok false", WRITES_HEAD % b'{"ok": false}', NOT % "a head that says the call failed and gives no cause"),
        ("an error that is not text", WRITES_HEAD % b'{"ok": false, "error": {"a": 1}}', NOT % "a head whose 'error' is not text"),
        ("two causes", WRITES_HEAD % b'{"ok": false, "error": "a", "refused": "b"}', NOT % "a head that says the call failed and gives more than one cause"),
        ("a ragged list", "\n\ndef simulate(config, x, seed):\n    return {'phase_out_ui': [[1.0, 2.0], [3.0]], 'freq_ppm': x}\n",
         "the gate refused the model's result: the model's 'phase_out_ui' cannot be made an array of numbers (numpy: ValueError: "),
        ("a message longer than a head", "\n\ndef simulate(config, x, seed):\n    raise ValueError('y' * 1100000)\n",
         "the model raised ValueError: " + "y" * (400 - len("ValueError: "))),
        ("SystemExit with a long message", "\n\ndef simulate(config, x, seed):\n    raise SystemExit('y' * 1100000)\n",
         "the model raised SystemExit: " + "y" * (400 - len("SystemExit: "))),
        ("an error whose text raises", "\n\nclass BadText(Exception):\n    def __str__(self):\n        raise RuntimeError('no')\n\n\n"
         "def simulate(config, x, seed):\n    raise BadText()\n", "the model raised BadText: (its text could not be read: RuntimeError)"),
    )

    @unittest.skipUnless(sys.platform.startswith("linux"), "the gate ends groups and catches signals on Linux only")
    def test_what_the_model_sends_is_told_as_what_it_is_through_the_gates_command(self):
        for what, body, words in self.SENT:
            code, out, err, state = self.through_gate(body)
            self.assertEqual(code, 1, what)
            last = err.strip().splitlines()[-1]
            self.assertTrue(last.startswith(words), (what, last[:600]))
            if words.startswith("the model raised"):
                self.assertEqual(last, words, what)
            self.assertNotIn("did not expect", err, what)
            self.assertIn(state, ("gone", "Z", "X"), what)
        # a model that closes its answer pipe and lives on (no sleeper: it would hold the pipe open)
        code, out, err, _ = self.through_gate("\n\ndef simulate(config, x, seed):\n    sys._getframe(1).f_locals['answers'].close()\n    time.sleep(60)\n",
                                              head=False)
        self.assertEqual(code, 1)
        self.assertEqual(err.strip().splitlines()[-1], "the model's process closed the gate's pipe for answers before it answered, and did not end")

    def test_each_head_and_shape_child_py_does_not_send_is_named(self):
        for head, why in (([], "a head that is not an object"), ({}, "a head with no 'ok' of true or false"), ({"ok": 1}, "a head with no 'ok' of true or false"),
                          ({"ok": False}, "a head that says the call failed and gives no cause"),
                          ({"ok": False, "error": "a", "returned": "b"}, "a head that says the call failed and gives more than one cause"),
                          ({"ok": False, "error": None}, "a head whose 'error' is not text"), ({"ok": False, "returned": 5}, "a head whose 'returned' is not text"),
                          ({"ok": False, "refused": ["x"]}, "a head whose 'refused' is not text")):
            self.assertEqual(self.check.head_fault(head), why, head)
        for head in ({"ok": True}, {"ok": True, "shapes": {}}, {"ok": False, "error": ""}, {"ok": False, "returned": "x"}, {"ok": False, "refused": "x"}):
            self.assertIsNone(self.check.head_fault(head), head)

    # --- C. the reading's own arithmetic: products, and spec/targets.json

    def test_a_product_of_two_figures_taken_alone_that_underflows_or_overflows_is_refused(self):
        def gains(k, fg):
            def change(a):
                if k is not None:
                    a["paper_loop"]["linear"]["loop_gain_per_word"] = k
                if fg is not None:
                    for s in a["paper_loop"]["settings"]:
                        s["freq_gain"] = fg
            return change
        self.rule_sides(self.authority_rule, [gains(1e-100, 1e-100), gains(BIGF, None), gains(None, BIGF), gains(1e100, 1e100)],
                        [gains(TINY, None), gains(None, TINY), gains(1e-200, 1e-200), gains(1e-170, 1e-170), gains(1e200, 1e200), gains(BIGF, BIGF)],
                        "times the freq_gain of")
        A = "FAIL    M   the gate's file model/gate/authority.json: "
        for change, words in ((gains(TINY, None), A + "'paper_loop.linear.loop_gain_per_word', 4.94066e-324, times the freq_gain of frug=2^-12"),
                              (gains(1e-200, 1e-200), A + "'paper_loop.linear.loop_gain_per_word', 1e-200, times the freq_gain of frug=2^-12, 1e-200, is 0")):
            self.check = load_check()
            self.stop_on(self.authority_with(change), words)

    def targets_rule(self, change):
        t = copy.deepcopy(self.targets)
        change(t)
        return self.check.check_authority(self.auth, t)

    def test_each_figure_of_spec_targets_json_that_check_3b_reads_is_held(self):
        T = "the gate's file spec/targets.json"

        def at(path, v):
            return lambda t: set_path(t, path, v)
        for path, taken, refused, words in (
                ("spread.rate_khz", [[30, 33], [33, 30], [1, 1]], [[0, 33], [30, 0], [30], [30, 33, 36], [-30, 33], [INF, 33], "30"], "'spread.rate_khz' is "),
                ("spread.depth_ppm", [5300, TINY * 1e10], [0, -1, INF, True], "'spread.depth_ppm' is "),
                ("spread.max_slope_ppm_per_us", [1250, BIGF], [0, -1, NAN], "'spread.max_slope_ppm_per_us' is "),
                ("frame.rotator_bits", [1, 8, 64], [0, 65, 2 ** 53, 8.0, True], "'frame.rotator_bits' is "),
                ("frame.n_interleave", [1, 4], [0, 4.0, -4], "'frame.n_interleave' is "),
                ("read.usb_rx_random_jitter_ps_rms.value", [0, 2.42], [-TINY, INF, None], "'read.usb_rx_random_jitter_ps_rms.value' is "),
                ("rates.5g0.line_rate_gbps", [5.0, 1], [0, -5, INF, "5"], "rate '5g0': 'line_rate_gbps' is "),
                ("rates.5g0.receiver.rotator_step_ui", [0.01562], [0, NAN], "rate '5g0': 'receiver.rotator_step_ui' is "),
                ("rates.5g0.receiver.random_ui_rms", [0, 0.01], [-1, INF], "rate '5g0': 'receiver.random_ui_rms' is ")):
            self.rule_sides(self.targets_rule, [at(path, v) for v in taken], [at(path, v) for v in refused],
                            T + (", " if words.startswith("rate") else ": ") + words)
        for words, taken, refused in (           # (5 Gb/s: half the bit rate is 2.5 GHz, 2.5e6 kHz)
                ("not under half the bit rate of rate '5g0'", [at("spread.rate_khz", [30, 2.4e6])], [at("spread.rate_khz", [30, 2.5e6]), at("spread.rate_khz", [BIGF, 33])]),
                ("whose period at rate '5g0' is not a finite number of bit times", [at("rates.5g0.line_rate_gbps", 1e300)],
                 [at("rates.5g0.line_rate_gbps", BIGF), at("spread.rate_khz", [TINY, 33])]),
                ("whose bit time is not a finite number of seconds above 0", [at("rates.5g0.line_rate_gbps", 1e-300)], [at("rates.5g0.line_rate_gbps", TINY)]),
                ("check 3b's ramps need one above 0 and under half a period", [at("spread.max_slope_ppm_per_us", BIGF)],
                 [at("spread.max_slope_ppm_per_us", 1e-300), at("spread.depth_ppm", TINY), at("spread.max_slope_ppm_per_us", 1)]),
                ("over check 3b's runs of 1000000 UI makes a phase that is not a finite number", [at("spread.depth_ppm", 1e300)], [at("spread.depth_ppm", 1e303)]),
                ("with the receiver's own is 0", [at("read.usb_rx_random_jitter_ps_rms.value", 0)],
                 [lambda t: (at("read.usb_rx_random_jitter_ps_rms.value", 0)(t), at("rates.5g0.receiver.random_ui_rms", 0)(t))])):
            self.rule_sides(self.targets_rule, taken, refused, words)
        # through main: a spread of 0 kHz, which stopped check 3b on a division by 0, is a FAIL line of M and runs no model
        t = copy.deepcopy(self.targets)
        t["spread"]["rate_khz"] = [0, 33.0]
        self.stop_on({"targets.json": t}, "FAIL    M   the gate's file spec/targets.json: 'spread.rate_khz' is [0, 33.0]; it must be a list of two numbers above 0")

    def test_check_3bs_lines_from_the_budget_and_the_rotator_step_are_held_finite(self):
        def lines_with(v):
            def fn(change):
                lines = copy.deepcopy(self.lines)
                lines["tracking_error_ui_peak"] = v
                return self.check.check_together(self.auth, lines, self.targets)
            return fn
        self.rule_sides(lines_with(BIGF / 2), [None], [], "check 3b's line for the worst error")      # twice it is the largest float
        self.rule_sides(lines_with(math.nextafter(BIGF / 2, INF)), [], [None], "check 3b's line for the worst error")
        self.rule_sides(lines_with(BIGF), [], [None], "check 3b's line for the worst error")

    small_tree = EighthRound.small_tree

    def command_with(self, auth=None, targets=None):
        """The gate's own command (--only 3c, the passing stub) on a copy of the gate with authority.json or
        spec/targets.json replaced: the exit code, stdout and stderr."""
        import tempfile
        import shutil
        import subprocess
        where = tempfile.mkdtemp(prefix="openphy-gm9-")
        try:
            gate = self.small_tree(os.path.join(where, "t"))
            for obj, path in ((auth, os.path.join(gate, "authority.json")), (targets, os.path.join(where, "t", "spec", "targets.json"))):
                if obj is not None:
                    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
                        json.dump(obj, f)
            p = subprocess.run([sys.executable, "-I", "-B", os.path.join(gate, "check.py"), "--only", "3c", "--model", os.path.join(gate, "stubs", "pass_loop.py")],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=600)
        finally:
            shutil.rmtree(where, ignore_errors=True)
        return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")

    def test_the_products_and_figures_that_stopped_the_reading_are_each_a_fail_line_through_the_gates_command(self):
        A = "FAIL    M   the gate's file model/gate/authority.json: "
        T = "FAIL    M   the gate's file spec/targets.json"

        def auth_with(k, fg):
            a = copy.deepcopy(self.auth)
            a["paper_loop"]["linear"]["loop_gain_per_word"] = k
            for s in a["paper_loop"]["settings"]:
                s["freq_gain"] = fg if fg is not None else s["freq_gain"]
            return a

        def targets_with(path, v):
            t = copy.deepcopy(self.targets)
            set_path(t, path, v)
            return t
        for auth, targets, words in (
                (auth_with(TINY, None), None, A + "'paper_loop.linear.loop_gain_per_word', 4.94066e-324, times the freq_gain of frug=2^-12"),
                (auth_with(1e-200, 1e-200), None, A + "'paper_loop.linear.loop_gain_per_word', 1e-200, times the freq_gain of frug=2^-12, 1e-200, is 0"),
                (None, targets_with("spread.rate_khz", [0, 33.0]), T + ": 'spread.rate_khz' is [0, 33.0]; it must be a list of two numbers above 0"),
                (None, targets_with("spread.depth_ppm", 0), T + ": 'spread.depth_ppm' is 0; it must be a finite number above 0"),
                (None, targets_with("rates.5g0.line_rate_gbps", 0), T + ", rate '5g0': 'line_rate_gbps' is 0; it must be a finite number above 0"),
                (None, targets_with("frame.n_interleave", 0), T + ": 'frame.n_interleave' is 0; it must be a whole number, at least 1")):
            code, out, err = self.command_with(auth, targets)
            self.assertEqual(code, 1, (words, out, err))
            self.assertIn(words, out, (out, err))
            self.assertTrue(out.endswith("the model was not run\nGATE M: NOT PASSED\n"), (out, err))
            self.assertNotIn("did not expect", err, words)

    def test_a_skip_that_leaves_nothing_is_told_in_3bs_words_if_ever_reached(self):
        code, out, err, state = self.through_gate(self.PASSING, driver=DRIVER_SKIP_SOURCE, only="3b", limit=600)
        self.assertEqual(code, 1, (out, err))
        self.assertIn("FAIL    3b  the gate could not read the error (not a finite number) in ", out, (out, err))
        self.assertEqual(out.splitlines()[-1], "GATE M: NOT PASSED", (out, err))
        self.assertNotIn("did not expect", err)
        self.assertIn(state, ("gone", "Z", "X"))

    def test_follow_answers_in_figures_not_an_error_with_nothing_left_to_read(self):
        x = np.zeros(100)
        for skip in (1.0, 2.0, 1e300):
            got = self.check.follow(x, x, 1.0, 0.01, skip, 16)          # 100 UI a period: a skip of one period leaves nothing
            self.assertFalse(self.check.readable(got), (skip, got))
        got = self.check.follow(x, x, 1.0, 0.01, math.nextafter(1.0, 0), 16)
        self.assertTrue(self.check.readable(got), got)

    # --- D. the longest period of the spread, held by a figure

    def test_the_longest_period_of_the_spread_is_the_period_at_its_lower_rate_worked_by_hand(self):
        # 5 Gb/s: a UI is 200 ps. The spread's lower rate, 30 kHz: a period of 1/30000 s = 33.3333 us = 33.3333e-6 / 200e-12
        # = 166666.67 UI. (Its higher rate, 33 kHz, has the shorter period: 30.3030 us = 151515.15 UI.)
        self.assertEqual(self.targets["spread"]["rate_khz"], [30.0, 33.0])
        self.assertEqual(self.targets["rates"]["5g0"]["line_rate_gbps"], 5.0)
        self.assertAlmostEqual(self.check.longest_spread_period(self.targets, "5g0"), 166666.67, delta=0.01)
        t = copy.deepcopy(self.targets)
        t["spread"]["rate_khz"] = [33.0, 30.0]
        self.assertAlmostEqual(self.check.longest_spread_period(t, "5g0"), 166666.67, delta=0.01)

    def test_a_skip_exactly_as_long_as_check_3bs_runs_is_refused_and_the_next_float_under_it_taken(self):
        longest = self.check.longest_spread_period(self.targets, "5g0")
        run = self.auth["gate_choices"]["check_3b"]["ui_a_run"]
        for n in range(run, run + 5000):
            s = n / longest
            if s * longest == n and math.nextafter(s, 0) * longest < n and math.nextafter(s, INF) * longest > n:
                break
        else:
            self.fail("no skip whose product with the period is exactly a whole run, near %d UI" % run)

        def skip(v):
            return lambda a: a["gate_choices"]["check_3b"].update(ui_a_run=n, skip_periods=v)
        self.rule_sides(self.authority_rule, [skip(math.nextafter(s, 0))], [skip(s), skip(math.nextafter(s, INF))], "reaches past its runs of")

    # --- E. every edge WM8 broke

    def test_a_readings_point_whose_run_is_exactly_most_ui_is_taken_and_one_more_refused(self):
        name = self.auth["jitter_tolerance"]["readings"][0]
        reading = read(os.path.join(GATE, name))
        most = self.check.MOST_UI
        S = self.auth["gate_choices"]["tolerance"]["settle_ui_at_least"]
        ui_s = self.auth["paper_loop"]["ui_ps"] * 1e-12

        def auth_with(m):
            a = copy.deepcopy(self.auth)
            a["gate_choices"]["tolerance"].update(settle_periods=1e-300, periods_measured=1e-300, ui_measured_at_least=m)
            return a
        f = reading["curves"]["frug=2^-11"]["points"][0]["f_khz"] * 1e3
        for m, run, refused in ((most - S - 1, most - 1, False), (most - S, most, False), (most - S + 1, most + 1, True)):
            a = auth_with(m)
            self.assertEqual(self.check.tolerance_run(f, ui_s, a["gate_choices"]["tolerance"]), run)
            got = self.check.check_reading(reading, name, a)
            self.assertEqual(bool([g for g in got if "where check 1b's run would be longer than" in g]), refused, (m, got))

    def test_whole_periods_at_half_a_cycle_a_ui_and_the_next_float_each_side(self):
        self.assertEqual(self.check.whole_periods(100, 0, 0.5, 1.0), 0)
        self.assertEqual(self.check.whole_periods(100, 0, math.nextafter(0.5, 0), 1.0), 49)
        self.assertEqual(self.check.whole_periods(100, 0, math.nextafter(0.5, 1), 1.0), 0)
        self.assertEqual(self.check.whole_periods(100, 0, 0.25, 1.0), 25)

    def test_returned_cuts_a_kinds_name_at_40_characters(self):
        tail = "; it must return a dict holding 'phase_out_ui' and 'freq_ppm'"
        for n, kept in ((40, 40), (41, 40), (4001, 40), (39, 39)):
            self.assertEqual(self.check.returned("k" * n), "the model's simulate() returned a " + "k" * kept + tail, n)

    def test_a_head_of_exactly_1_mib_is_read_and_one_byte_more_is_not(self):
        import tempfile
        import shutil
        where = tempfile.mkdtemp(prefix="openphy-gm9-")
        try:
            path = os.path.join(where, "pad.py")
            with io.open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(PAD_SOURCE)
            for size, words in (((1 << 20) - 1, "the model raised padded"), (1 << 20, "the model raised padded"),
                                ((1 << 20) + 1, NinthRound.NOT % "a head of 1048577 bytes")):
                out = io.StringIO()
                keep, sys.stdout = sys.stdout, out
                try:
                    child = self.check.Child(path)
                    try:
                        with self.assertRaises(SystemExit) as stop:
                            self.check.Model(child).run({"size": size}, np.zeros(10), 1)
                    finally:
                        child.close()
                        child.end_group()
                finally:
                    sys.stdout = keep
                self.assertEqual(str(stop.exception.code), words, size)
        finally:
            shutil.rmtree(where, ignore_errors=True)

    def test_a_shape_is_held_side_by_side_and_as_a_whole_at_both_sides_of_each_bound(self):
        most = 2 * self.check.MOST_UI
        for shape in ([most], [0], [], [most, 1], [1, most], [2, most // 2], [1, 1, most]):
            self.assertIsNone(self.check.shape_fault(shape), shape)
        for shape, why in (([most + 1], "a shape that is not one"), ([10 * most], "a shape that is not one"), ([-1], "a shape that is not one"),
                           ([-5], "a shape that is not one"), ([True], "a shape that is not one"), ([1.0], "a shape that is not one"),
                           ("10", "a shape that is not one"), (10, "a shape that is not one"),
                           ([most, 2], "a shape of %d entries, more than the %d the gate reads" % (2 * most, most)),
                           ([2, most // 2 + 1], "a shape of %d entries, more than the %d the gate reads" % (most + 2, most)),
                           ([40000000, 40000000], "a shape of 1600000000000000 entries, more than the 40000000 the gate reads")):
            self.assertEqual(self.check.shape_fault(shape), why, shape)

    def test_a_gain_of_exactly_minus_3_0103_db_is_on_the_line_and_the_next_float_each_side(self):
        ch = self.auth["gate_choices"]["transfer"]
        freqs = np.geomspace(ch["from_hz"], ch["to_hz"], ch["points"])
        lf = np.log10(freqs)
        line, under, over = -3.0103, math.nextafter(-3.0103, -INF), math.nextafter(-3.0103, INF)
        rest = [-10.0] * (len(freqs) - 4)
        # (first: a point on the line is not under it, so the crossing is the one that leaves the line, at freqs[2];
        # a rule that took a crossing ending on the line would give freqs[1] here, and divide by 0 on the flat sweep below)
        _, bw = self.check.peak_and_bandwidth_db(freqs, np.array([0.0, line, line, -10.0] + rest))
        self.assertEqual(bw, float(10 ** lf[2]))
        for at, cause in ((line, "above"), (over, "above"), (under, "under")):         # the whole sweep at the line: its cause
            _, bw = self.check.peak_and_bandwidth_db(freqs, np.full(len(freqs), at))
            self.assertTrue(math.isnan(bw), at)
            self.assertEqual(bw.cause, cause, at)
        _, bw = self.check.peak_and_bandwidth_db(freqs, np.array([0.0, over, -10.0, -10.0] + rest))
        self.assertTrue(10 ** lf[1] <= bw < 10 ** lf[2], bw)
        _, bw = self.check.peak_and_bandwidth_db(freqs, np.array([0.0, under, -10.0, -10.0] + rest))
        self.assertTrue(10 ** lf[0] < bw <= 10 ** lf[1], bw)       # (the crossing at the first pair: t rounds to 1)

    def test_the_readme_states_the_ninth_rounds_rules_and_limits(self):
        with io.open(os.path.join(GATE, "README.md"), encoding="utf-8") as f:
            text = " ".join(f.read().split())
        for words in ("on every way out of the gate that Python sees",
                      "a signal that cannot be caught",
                      "WM7 had a process the model started live 90 s, 80 s past the gate's verdict",
                      "a model run by a person at a terminal can write to that terminal",
                      "waits up to 10 s",
                      "If the gate is run as root, closing the process does not keep another root process out.",
                      "a product of two figures",
                      "`spec/targets.json`'s figures that check 3b and the setting's check read"):
            self.assertIn(words, text)


if __name__ == "__main__":
    unittest.main()
