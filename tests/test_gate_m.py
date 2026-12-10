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
                 trace_scale_below_limit=1.0, lost=None, spike_everywhere=False):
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
        if self.spike_everywhere:
            fr = np.array(fr, dtype=float)
            fr[10] = 6 * sign * limit          # once, early: the mean of the half the check reads is untouched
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
                return 0.5 * off * np.where(np.arange(x.size) % 2, 1.0, -1.0)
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
        self.assertEqual(len(got), 10, text)             # two jitter levels held: spread off, and two stimuli each with its control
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
        self.assertEqual(got.count("FAIL"), 4, text)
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
            return 0.1 * sys_line * np.sin(2 * np.pi * k / 151515.0) + 0.5 * sys_line * np.where(k % 2, 1.0, -1.0)
        got, text = self.marks(self.check.check_3b, "3b", ReportedBySeed(error), self.auth, self.lines, self.targets, dict(self.setting), self.widths)
        # the repeating part is larger with the spread off than on, and the worst error is smaller: the control passes
        self.assertEqual(set(got), {"PASS"}, text)
        self.assertIn("the floor of that reading", text)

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

        lost = self.auth["gate_choices"]["lost_if_worst_error_over_ui"]
        self.assertLess(held, lost)

        def errors(at_small, at_large, text=False):
            def error(cfg, x):
                ppm = (x[-1] - x[0]) / (x.size - 1) * 1e6
                return at_small if abs(ppm - c["must_hold_ppm"]) < 1 else at_large
            return self.marks(self.check.check_3c, "3c", Reported(error), self.auth, self.lines, self.targets)[1 if text else 0]
        self.assertEqual(errors(0.5 * held, 50.0), ["PASS", "PASS"])
        self.assertEqual(errors(1.5 * held, 50.0), ["FAIL", "PASS"])
        self.assertEqual(errors(0.5 * held, 0.5 * held), ["PASS", "FAIL"])
        # between the two lines a loop has neither held nor lost lock: it passes neither demand, as in check 2
        between = 0.5 * (held + lost)
        self.assertEqual(errors(between, 50.0), ["FAIL", "PASS"])
        self.assertEqual(errors(0.5 * held, between), ["PASS", "FAIL"])
        self.assertIn("it must lose lock, and it does neither", errors(0.5 * held, between, text=True))
        self.assertEqual(errors(0.5 * held, 1.01 * lost), ["PASS", "PASS"])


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
        p = subprocess.run([sys.executable, "-I", os.path.join(GATE, "check.py"), "--model", path,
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
            check.guarded([])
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
        p = subprocess.run([sys.executable, "-I", os.path.join(GATE, "check.py"), "--model", path,
                            "--setting", os.path.join(GATE, "stubs", "pass_setting.json"), "--only", "2"],
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        lines = [l for l in p.stdout.decode("utf-8", "replace").replace("\r\n", "\n").splitlines() if l.strip()]
        self.assertEqual(lines[-1], "GATE M: NOT PASSED")
        self.assertEqual(sum(1 for l in lines if l.startswith("FAIL")), 4)


if __name__ == "__main__":
    unittest.main()
