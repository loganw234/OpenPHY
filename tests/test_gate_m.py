"""The lead's quick tests of parcel M's gate: check 2 driven with made-up traces, and the README held to the authority.

The stubs in model/gate/stubs/ show the gate on whole models and take minutes. These take a second: each hands
check 2 a recovered phase and a frequency trace written down directly, so the check's own logic is what is tested.
"""
import importlib.util
import io
import json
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


class MadeUp(object):
    """Stands where the gate's Model stands. For each offset it returns the phase and trace of a loop whose
    integral path stops at the limit and whose proportional path carries the rest at the steady error given."""

    def __init__(self, check, auth, lines, steady_scale=1.0, limit_negative=None, limit_positive=None, trace_follows=True,
                 wobble_ppm=0.0, trace_scale_past_limit=1.0, spike=False,
                 trace_scale_below_limit=1.0, lost=None):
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
                fr[10] = sign * limit
            if self.spike:
                fr[10] = 2 * sign * limit          # once, early, outside the half the other tests read
        if not self.trace_follows:
            fr = np.clip(fr, -self.limit, self.limit)
        return y, fr


class CheckTwo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.check = load_check()
        cls.auth = read(os.path.join(GATE, "authority.json"))
        cls.lines = read(os.path.join(ROOT, "spec", "targets.json"))["pass_lines"]["M"]

    def marks(self, **how):
        self.check.LINES[:] = []
        out = io.StringIO()
        keep, sys.stdout = sys.stdout, out
        try:
            self.check.check_2(MadeUp(self.check, self.auth, self.lines, **how), self.auth, self.lines)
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
        def transfer(model, cfg, ui_s, seed):
            st = self.setting(cfg)
            return st["peaking_db"] + db_off, st["bandwidth_mhz"] * 1e6 * bw_scale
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
                                       (0.0, float("nan"), "PASS")):
            self.transfer_gives(db_off, bw_scale)
            got, text = self.marks(self.check.check_1c, "1c")
            self.assertEqual(got, [want], "%r %r\n%s" % (db_off, bw_scale, text))

    def tolerance_gives(self, scale=None, value=None):
        def tolerance(model, cfg, f_hz, ui_s, target, seed):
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
        for edge in self.check.SEARCH_EDGES:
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


class Reported(object):
    """Stands where the gate's Model stands: the recovered phase is the input less an error the test chooses."""

    def __init__(self, error):
        self.error = error          # error(config, x) -> array or number, in UI
        self.ui_run = 0

    def run(self, config, x, seed):
        return x - self.error(config, x), np.zeros(x.size)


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
            self.assertEqual(len(got), 2)

    def test_3a_is_run_with_the_linear_detector_and_no_limit(self):
        seen = []

        def error(cfg, x):
            seen.append((cfg["detector"], cfg["freq_limit_steps_per_word"]))
            return self.closed_form(cfg)
        self.marks(self.check.check_3a, "3a", Reported(error), self.auth, self.lines)
        self.assertEqual(set(json.dumps(s, sort_keys=True) for s in seen), {json.dumps((self.auth["paper_loop"]["linear"]["detector"], None), sort_keys=True)})

    # --- 3b

    def follow_3b(self, off_pp, on_peak, spike=0.0):
        """Spread off: an error that alternates, off_pp peak to peak. Spread on: an error in step with the offset,
        on_peak at the most, with one spike on top if asked."""
        def error(cfg, x):
            if np.ptp(x) == 0:
                return 0.5 * off_pp * np.where(np.arange(x.size) % 2, 1.0, -1.0)
            rate = np.gradient(x)
            e = on_peak * rate / np.abs(rate).max()
            if spike:
                e = e.copy()
                e[(3 * x.size) // 4] += spike
            return e
        return self.marks(self.check.check_3b, "3b", Reported(error), self.auth, self.lines, self.targets, dict(self.setting), self.widths)

    def lines_3b(self):
        step = self.targets["rates"]["5g0"]["receiver"]["rotator_step_ui"]
        sys_line = self.lines["tracking_error_ui_peak"]
        return step + self.lines["loop_dither_ui_pp"], sys_line, 0.5 * (step + 2 * sys_line + self.lines["loop_dither_ui_pp"])

    def test_3b_passes_an_error_inside_every_line(self):
        off_line, sys_line, worst_line = self.lines_3b()
        got, text = self.follow_3b(0.5 * off_line, 0.8 * sys_line)
        self.assertEqual(set(got), {"PASS"}, text)
        self.assertEqual(len(got), 10, text)             # two jitter levels: spread off, and two stimuli each with its control

    def test_3b_fails_a_spread_off_error_over_its_line(self):
        off_line, sys_line, worst_line = self.lines_3b()
        got, text = self.follow_3b(1.2 * off_line, 0.8 * sys_line)
        self.assertEqual(got.count("FAIL"), 2, text)
        self.assertIn("spread off: error %.4f UI peak to peak" % (1.2 * off_line), text)

    def test_3b_fails_a_repeating_error_over_its_line(self):
        off_line, sys_line, worst_line = self.lines_3b()
        self.assertLess(1.1 * sys_line, worst_line)        # so the repeating error's line is the one that catches it
        got, text = self.follow_3b(0.2 * off_line, 1.1 * sys_line)
        self.assertEqual(got.count("FAIL"), 4, text)

    def test_3b_fails_a_worst_error_over_its_line_though_the_repeating_part_is_inside(self):
        off_line, sys_line, worst_line = self.lines_3b()
        # one sample in a million: the spike stands over the line whatever the repeating part is doing under it
        got, text = self.follow_3b(0.2 * off_line, 0.5 * sys_line, spike=worst_line + 0.6 * sys_line)
        self.assertEqual(got.count("FAIL"), 4, text)
        self.assertIn("repeating error %.4f UI peak" % (0.5 * sys_line), text)

    def test_3b_fails_its_control_when_the_error_does_not_fall_with_the_spread_off(self):
        off_line, sys_line, worst_line = self.lines_3b()
        got, text = self.follow_3b(0.9 * off_line, 0.1 * off_line)      # smaller with the spread on than off
        self.assertEqual(got.count("FAIL"), 4, text)
        self.assertEqual(text.count("with the spread off the error must fall, and it does not"), 4, text)

    def test_3b_refuses_a_setting_the_lane_could_not_have(self):
        frame = self.targets["frame"]
        finest = 2 ** frame["rotator_bits"] / float(frame["n_interleave"])
        for change, words in ((dict(detector={"kind": "linear"}), "detector is not bang-bang"),
                              (dict(dpc_steps_per_ui=2 * finest), "steps per UI; spec/targets.json gives the rotator"),
                              (dict(word_ui=16), "is not a width in spec/interface.json"),
                              (dict(update_ui=frame["n_interleave"] + 1), "can change once per oscillator"),
                              (dict(latency_words=0), "latency is under one word")):
            s = dict(self.setting, **change)
            self.assertTrue(any(words in r for r in self.check.check_setting(s, self.targets, self.widths)), (change, self.check.check_setting(s, self.targets, self.widths)))
            got, text = self.marks(self.check.check_3b, "3b", Reported(lambda cfg, x: 0.0), self.auth, self.lines, self.targets, s, self.widths)
            self.assertEqual(got, ["FAIL"], text)
        s = dict(self.setting)
        del s["phase_gain"]
        self.assertEqual(self.check.check_setting(s, self.targets, self.widths), ["the setting has no 'phase_gain'"])
        self.assertEqual(self.check.check_setting(dict(self.setting), self.targets, self.widths), [])

    # --- 3c

    def test_3c_passes_only_a_loop_that_holds_the_small_offset_and_loses_the_large(self):
        c = self.lines["control_step_per_word"]
        held = self.auth["gate_choices"]["held_if_worst_error_under_ui"]

        def errors(at_small, at_large):
            def error(cfg, x):
                ppm = (x[-1] - x[0]) / (x.size - 1) * 1e6
                return at_small if abs(ppm - c["must_hold_ppm"]) < 1 else at_large
            return self.marks(self.check.check_3c, "3c", Reported(error), self.auth, self.lines, self.targets)[0]
        self.assertEqual(errors(0.5 * held, 50.0), ["PASS", "PASS"])
        self.assertEqual(errors(1.5 * held, 50.0), ["FAIL", "PASS"])
        self.assertEqual(errors(0.5 * held, 0.5 * held), ["PASS", "FAIL"])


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


if __name__ == "__main__":
    unittest.main()
