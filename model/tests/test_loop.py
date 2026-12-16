"""Parcel M's tests of its loop model (model/loop.py). Each holds a property the gate does not, or holds one
the gate holds in a second way. Run from the root:

    python -I -m unittest discover -s model/tests -t . -q

Every test here has been seen to fail against a model broken on purpose: model/analysis/mutate.py lists the
breaks, and at its end prints each test that no break made fail.
"""
import io
import json
import math
import os
import sys
import unittest

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from model import loop  # noqa: E402


def read(path):
    with io.open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return json.load(f)


SETTING = {k: v for k, v in read("model/setting.json").items() if k != "about"}
NO_LANE = {k: v for k, v in SETTING.items() if k != "lane"}
TARGETS = read("spec/targets.json")


def run(cfg, x, seed=1):
    return loop.simulate(dict(cfg), np.asarray(x, dtype=np.float64), seed)


# ------------------------------------------------------------------ a reading of the update rule, written apart from the model
# (It reads the step limit as the model does: the code chases the phase register by at most the largest step and
# the register runs on. The gate's rule does not say what the register does while the code is held back.)

def decimate(pd, W, dec):
    words = pd.size // W
    pd = pd[:words * W].reshape(words, W)
    if dec["kind"] == "boxcar":
        return pd.sum(axis=1)
    if dec["kind"] == "vote":
        g = dec["group_ui"]
        out = np.zeros(words)
        for j in range(0, W, g):
            out += np.sign(pd[:, j:j + g].sum(axis=1))
        return out
    return dec["gain"] * pd.mean(axis=1)


def reference_codes(cfg, v, n_ui, period_ui=1, offset_ui=0):
    """model/gate/README.md's update rule, with this parcel's reading of the step limit (above), written word by
    word and update by update from the decimator's outputs: the code at each UI and the frequency register in
    use at each UI."""
    W, L = cfg["word_ui"], cfg["latency_words"]
    U = cfg.get("update_ui") or W
    M = W // U
    kp, kf = cfg["phase_gain"], cfg["freq_gain"]
    flim = cfg.get("freq_limit_steps_per_word")
    flim = math.inf if flim is None else flim
    mstep = cfg.get("max_steps_per_update")
    words = -(-n_ui // W)
    upd = np.zeros((words + L, M))
    fr = np.zeros(words + L)
    f = acc = code = 0.0
    for i in range(words):
        f = min(flim, max(-flim, f + kf * v[i]))
        fr[i + L] = f
        for s in range(M):
            acc = acc + ((kp * v[i] if s == 0 else 0.0) + f * (1.0 / M))
            want = math.floor(acc)
            if mstep is not None:
                want = code + min(mstep, max(-mstep, want - code))
            code = want
            upd[i + L, s] = code
    k = np.arange(n_ui) - offset_ui
    kk = np.maximum(k, 0)
    c = np.where(k >= 0, upd[kk // W, (kk % W) // U], 0.0)
    f_ui = np.where(k >= 0, fr[kk // W], 0.0)
    return c, f_ui


def spread_phase(n, ui_s, depth_ppm, rate_hz, slope_ppm_per_us=None, offset_ppm=0.0):
    """Phase of a down-spread far end, in UI: a triangle, or ramps at a slope with flats, plus an offset."""
    t = np.arange(n) * ui_s * rate_hz % 1.0
    tri = np.where(t < 0.5, 2 * t, 2 * (1 - t))
    if slope_ppm_per_us is not None:
        share = depth_ppm / slope_ppm_per_us * 1e-6 * rate_hz
        tri = np.clip((tri - (0.5 - share)) / (2 * share) + 0.5, 0.0, 1.0)
    return np.cumsum(-depth_ppm * tri + offset_ppm) * 1e-6


def repeating_and_worst(err, ui_s, rate_hz, bins=512):
    per = 1.0 / (rate_hz * ui_s)
    k0 = int(2 * per)
    e = err[k0:]
    idx = ((np.arange(k0, err.size) % per) / per * bins).astype(int) % bins
    s = np.bincount(idx, weights=e, minlength=bins) / np.maximum(np.bincount(idx, minlength=bins), 1)
    return float(np.abs(s).max()), float(np.abs(e).max())


# ------------------------------------------------------------------ the tests

class ThePhaseIsWhatTheLoopCommanded(unittest.TestCase):
    """The recovered phase is the integral of what the loop commanded, and what it commanded follows from
    what its samplers saw: the whole loop closes on itself. With no random jitter and a transition at every
    bit the bang-bang detector is deterministic, so every array is re-derived here: the decimator's outputs, the
    codes and the phase exactly, the frequency trace within 1e-9 ppm."""

    def closes(self, cfg, x, period_ui=1, offset_ui=0, spacing=None):
        cfg = dict(cfg, random_jitter_ui_rms=0.0, transition_density=1.0)
        out = run(cfg, x)
        S, W = cfg["dpc_steps_per_ui"], cfg["word_ui"]
        y = out["phase_out_ui"]
        # 1. the samplers and the decimator, from the phase the model returned
        sp = np.zeros(x.size) if spacing is None else np.resize(np.asarray(spacing), x.size)
        e = x - y - sp
        if cfg["detector"]["kind"] == "bang-bang":
            pd = np.where(e >= 0.0, 1.0, -1.0)
        else:
            pd = cfg["detector"]["gain_per_ui"] * e
        v = decimate(pd, W, cfg["decimation"])
        words = x.size // W
        np.testing.assert_array_equal(out["decimator"][:words], v[:words])
        # 2. the filter, the accumulator and the rotator, from those outputs
        c, f_ui = reference_codes(cfg, out["decimator"], x.size, period_ui, offset_ui)
        np.testing.assert_array_equal(out["code"], c)
        np.testing.assert_array_equal(y, c / S)
        np.testing.assert_allclose(out["freq_ppm"], f_ui * 1e6 / (S * W), rtol=0, atol=1e-9)
        return out

    def test_lane_setting_with_spread_and_step_limit(self):
        n = 300000
        x = spread_phase(n, 200e-12, 5300.0, 33e3, 1250.0, offset_ppm=300.0) + 0.01
        cfg = dict(SETTING)
        out = self.closes(cfg, x, 4, 0)
        self.assertGreater(np.abs(np.diff(out["code"])).max(), 0)

    def test_lane_setting_with_the_step_limit_binding(self):
        """One step per update cannot follow 4500 ppm (it moves at most 1/256 UI a UI, 3906 ppm): once the limit
        binds the code moves one step at nearly every update (more than 95 percent of them, required below),
        lagging the accumulator, and the reference must chase it the same way."""
        cfg = dict(SETTING, max_steps_per_update=1)
        x = 4500e-6 * np.arange(100000)
        out = self.closes(cfg, x, 4, 0)
        steps = np.diff(out["code"][::cfg["update_ui"]])
        self.assertEqual(np.abs(steps).max(), 1)
        self.assertGreater(np.mean(steps == 1), 0.95)

    def test_paper_loop_with_votes_and_saturation(self):
        auth = read("model/gate/authority.json")["paper_loop"]
        cfg = dict(auth["config"], freq_gain=auth["settings"][2]["freq_gain"])
        n = 200000
        x = 2500e-6 * np.arange(n)              # past the integral path's limit: the slow path is used
        out = self.closes(cfg, x)
        self.assertAlmostEqual(np.abs(out["freq_steps"]).max(), cfg["freq_limit_steps_per_word"])

    def test_divider_two_with_update_offset_and_spacing_error(self):
        sp = [0.004, -0.002, 0.003, -0.005]
        cfg = dict(SETTING, dpc_steps_per_ui=128, update_ui=2, phase_gain=0.06, freq_gain=0.003,
                   lane=dict(SETTING["lane"], divider=2, update_offset_ui=1, spacing_ui=sp))
        x = 0.3 * np.sin(2 * np.pi * np.arange(200000) / 30000.0)
        self.closes(cfg, x, 2, 1, sp)

    def test_linear_detector(self):
        auth = read("model/gate/authority.json")["paper_loop"]
        cfg = dict(auth["config"], freq_gain=auth["settings"][1]["freq_gain"],
                   detector=auth["linear"]["detector"], decimation=auth["linear"]["decimation"])
        x = 0.05 * np.sin(2 * np.pi * np.arange(100000) / 3000.0)
        self.closes(cfg, x)

    def test_fast_path_with_several_updates_a_word(self):
        """The vectorised path (taken only with no step limit and the register inside its limit; here there is
        none) with five updates a word: the setting's gains with no lane, under a spread with an offset."""
        cfg = dict(NO_LANE, max_steps_per_update=None, freq_limit_steps_per_word=None)
        x = spread_phase(300000, 200e-12, 5300.0, 33e3, 1250.0, offset_ppm=300.0) + 0.01
        out = self.closes(cfg, x)
        self.assertEqual(cfg["word_ui"] // cfg["update_ui"], 5)
        self.assertGreater(np.abs(np.diff(out["code"])).max(), 0)

    def test_fast_and_slow_paths_agree_to_the_bit(self):
        """The same run with no step limit (the vectorised path wherever the register stays inside its limit)
        and with a limit that never binds (the word-by-word path everywhere) gives the same arrays, bit for
        bit, with random jitter on: once with no register limit, once past the setting's (the paths switch)."""
        n = 200000
        cases = (("no register limit, a spread", dict(NO_LANE, freq_limit_steps_per_word=None),
                  spread_phase(n, 200e-12, 5300.0, 33e3, 1250.0, offset_ppm=300.0)),
                 ("the register's limit of 8, at 7000 ppm", dict(NO_LANE), 7000e-6 * np.arange(n)))
        for label, cfg, x in cases:
            cfg = dict(cfg, random_jitter_ui_rms=0.0157, transition_density=0.5)
            fast = run(dict(cfg, max_steps_per_update=None), x, 5)
            slow = run(dict(cfg, max_steps_per_update=10 ** 9), x, 5)
            for key in ("phase_out_ui", "freq_ppm", "code", "decimator", "freq_steps"):
                np.testing.assert_array_equal(fast[key], slow[key], err_msg="%s: %s" % (label, key))
            if cfg["freq_limit_steps_per_word"] is not None:     # the register reached its limit: the paths switched
                self.assertEqual(np.abs(fast["freq_steps"]).max(), cfg["freq_limit_steps_per_word"])


class TheRotatorWorksAtTheOscillatorsFrequency(unittest.TestCase):
    """One turn of the 8-bit code is one oscillator period, 4/D UI; the code changes only on that period's
    grid; the dividers count turns, so the phase is continuous through every wrap of the code."""

    def lane_cfg(self, d, update_ui, offset=0):
        s = 64 * d
        return dict(SETTING, dpc_steps_per_ui=s, update_ui=update_ui, phase_gain=SETTING["phase_gain"] * d,
                    freq_gain=SETTING["freq_gain"] * d,
                    freq_limit_steps_per_word=None if SETTING["freq_limit_steps_per_word"] is None
                    else SETTING["freq_limit_steps_per_word"] * d,
                    max_steps_per_update=2 * d,
                    lane=dict(SETTING["lane"], divider=d, update_offset_ui=offset),
                    random_jitter_ui_rms=0.0375, transition_density=0.5)

    def test_steps_per_ui_must_match_the_divider(self):
        for d, wrong in ((1, 128), (2, 64), (4, 128)):
            cfg = dict(self.lane_cfg(d, 4), dpc_steps_per_ui=wrong)
            with self.assertRaisesRegex(ValueError, "rotator at the oscillator's frequency"):
                run(cfg, np.zeros(1000))

    def test_code_changes_only_on_the_oscillator_grid(self):
        with self.assertRaisesRegex(ValueError, "once per oscillator period"):
            run(self.lane_cfg(1, 2), np.zeros(1000))
        for d, upd, off in ((1, 4, 0), (1, 4, 3), (2, 2, 1), (4, 1, 0), (2, 6, 1)):
            cfg = self.lane_cfg(d, upd, off)
            if cfg["word_ui"] % upd:
                cfg["word_ui"] = 24
            x = 800e-6 * np.arange(200000)
            out = run(cfg, x)
            moved = np.nonzero(np.diff(out["code"]))[0] + 1
            self.assertGreater(moved.size, 100)
            self.assertTrue(np.all((moved - off) % upd == 0), "d=%d update %d offset %d" % (d, upd, off))

    def test_turns_wrap_and_phase_follows_at_divider_two_and_four(self):
        for d in (2, 4):
            cfg = self.lane_cfg(d, 4)
            n = 600000
            x = 1500e-6 * np.arange(n)
            out = run(cfg, x)
            y, code = out["phase_out_ui"], out["code"]
            turns = (code[-1] - code[0]) / 256.0
            self.assertGreater(turns, 100)                     # the 8-bit code wrapped more than a hundred times
            self.assertAlmostEqual((y[-1] - y[0]) / turns, 4.0 / d, places=9)   # each turn is 4/D UI
            self.assertLessEqual(np.abs(np.diff(y)).max(), 2.0 * d / cfg["dpc_steps_per_ui"] + 1e-12)  # no jump at a wrap
            slope = (y[-1] - y[n // 2]) / (n - 1 - n // 2) * 1e6
            self.assertAlmostEqual(slope / 1500.0, 1.0, delta=0.01)
            self.assertLess(np.abs((x - y)[n // 2:]).max(), 0.1)          # and it is locked while the slope is read

    def test_nonlinearity_repeats_once_per_turn(self):
        """Under a 5300 ppm offset at D=1 the rotator's nonlinearity repeats at 5300e-6 / 4 cycles per UI,
        6.625 MHz at 5 Gb/s (PLAN, F4's row: 6.6 MHz), too fast for the loop to remove. The error's component
        there is held against the same run with an ideal rotator, and against the frequency a turn of 1 UI
        would give (four times higher)."""
        n = 1 << 20
        x = 5300e-6 * np.arange(n)
        f0 = 5300e-6 / 4.0
        self.assertAlmostEqual(f0 * 5e9 / 1e6, 6.625, places=6)
        amp = {}
        for inl in (0.0, 0.03):
            cfg = dict(SETTING, random_jitter_ui_rms=0.0375, transition_density=0.5,
                       lane=dict(SETTING["lane"], nonlinearity_ui_pp=inl, nonlinearity_cycles_per_turn=1))
            e = (x - run(cfg, x, 4)["phase_out_ui"])[n // 4:]
            e = e - e.mean()
            k = np.arange(e.size)
            amp[inl] = [2.0 / e.size * abs(np.dot(e, np.exp(-2j * np.pi * m * f0 * k))) for m in (1, 4)]
        self.assertGreater(amp[0.03][0], 0.5 * 0.015)          # at least half the 0.015 UI amplitude remains
        self.assertGreater(amp[0.03][0], 20 * amp[0.0][0])
        self.assertLess(amp[0.03][1], 0.1 * amp[0.03][0])

    def test_nonlinearity_shape_size_and_cycles(self):
        """The phase the rotator gives for a code is the code's ideal phase plus half the peak-to-peak
        nonlinearity times a sine of the code's place in its turn, with as many cycles a turn as the lane says:
        1, 2 and 3 here, at 0.03 UI peak to peak (the targets file's allotment at 5 Gb/s), every code of the
        turn visited. (The sine is this model's shape; the targets file gives a size, not a shape.)"""
        pp = TARGETS["rates"]["5g0"]["receiver"]["rotator_nonlinearity_ui_pp"]
        self.assertEqual(pp, 0.03)
        x = 5300e-6 * np.arange(200000)
        for cycles in (1, 2, 3):
            cfg = dict(SETTING, random_jitter_ui_rms=0.0157, transition_density=0.5,
                       lane=dict(SETTING["lane"], nonlinearity_ui_pp=pp, nonlinearity_cycles_per_turn=cycles))
            out = run(cfg, x, 4)
            code = out["code"]
            self.assertEqual(np.unique(np.mod(code, 256)).size, 256)
            want = code / cfg["dpc_steps_per_ui"] + 0.5 * pp * np.sin(2 * np.pi * cycles * np.mod(code, 256) / 256.0)
            np.testing.assert_allclose(out["phase_out_ui"], want, rtol=0, atol=1e-9, err_msg="%d cycles" % cycles)


class Latency(unittest.TestCase):
    """A word's errors reach the rotator exactly ``latency_words`` words later: the code first moves at the
    first update of the word L words after the step's word, seen by the samplers ``update_offset_ui`` UI later.
    From the step word's first bit that is L W + offset UI; from its last bit, (L - 1) W + 1 + offset UI."""

    def test_first_move_after_a_step(self):
        W = SETTING["word_ui"]
        for L in (1, 2, 3, 7):
            for off in (0, 3):
                cfg = dict(SETTING, latency_words=L, phase_gain=1.0, freq_gain=0.0, detector={"kind": "linear", "gain_per_ui": 10.0},
                           decimation={"kind": "gain", "gain": 1.0}, random_jitter_ui_rms=0.0, transition_density=0.5,
                           lane=dict(SETTING["lane"], update_offset_ui=off))
                x = np.zeros(4000)
                x[10 * W + 7:] = 0.5                       # a step inside word 10
                out = run(cfg, x)
                first = int(np.nonzero(out["code"])[0][0])
                self.assertEqual(first, (10 + L) * W + off, "L %d offset %d" % (L, off))
                self.assertEqual(first - (10 * W + W - 1), (L - 1) * W + 1 + off)    # from the step word's last bit


class TheDecimatorsGain(unittest.TestCase):
    """Finding 1: two votes of four have 54.7 percent of a plain sum's gain. Measured here on the model's own
    detector and decimator (loop open) against an exact count written independently of the gate's."""

    @staticmethod
    def exact_vote(e, sigma, dens, g):
        p = 0.5 * math.erfc(-e / (sigma * math.sqrt(2.0)))
        probs = {1: dens * p, -1: dens * (1 - p), 0: 1 - dens}
        dist = np.zeros(2 * g + 1)
        dist[g] = 1.0
        for _ in range(g):
            new = np.zeros_like(dist)
            for step, q in probs.items():
                new += q * np.roll(dist, step)
            dist = new
        return dist[g + 1:].sum() - dist[:g].sum()

    def test_vote_against_boxcar(self):
        sigma, dens, e0 = 0.0375, 0.5, 0.004
        base = dict(word_ui=8, latency_words=1, dpc_steps_per_ui=512, phase_gain=0.0, freq_gain=0.0,
                    freq_limit_steps_per_word=None, max_steps_per_update=None, detector={"kind": "bang-bang"},
                    random_jitter_ui_rms=sigma, transition_density=dens)
        n = 1 << 22
        got = {}
        for kind in ("vote", "boxcar"):
            dec = {"kind": "vote", "group_ui": 4} if kind == "vote" else {"kind": "boxcar"}
            up = run(dict(base, decimation=dec), np.full(n, e0), 11)["decimator"].mean()
            dn = run(dict(base, decimation=dec), np.full(n, -e0), 12)["decimator"].mean()
            got[kind] = (up - dn) / 2.0
        want_vote = 2 * self.exact_vote(e0, sigma, dens, 4)
        p = 0.5 * math.erfc(-e0 / (sigma * math.sqrt(2.0)))
        want_box = 8 * dens * (2 * p - 1)
        self.assertAlmostEqual(got["vote"] / want_vote, 1.0, delta=0.02)
        self.assertAlmostEqual(got["boxcar"] / want_box, 1.0, delta=0.02)
        # the ratio at small error, by exact count
        small = 2 * self.exact_vote(1e-6, sigma, dens, 4) / (8 * dens * (2 * (0.5 * math.erfc(-1e-6 / (sigma * math.sqrt(2)))) - 1))
        self.assertAlmostEqual(small, 0.547, delta=0.001)
        self.assertAlmostEqual(got["vote"] / got["boxcar"], small, delta=0.02)


class Saturation(unittest.TestCase):
    """The setting's frequency register stops at its limit, and past the limit and the proportional path's
    reach the recovered phase moves no faster than both allow. With the setting the largest step cannot bind:
    that is held here by arithmetic, and the step limit binding is held by
    ThePhaseIsWhatTheLoopCommanded.test_lane_setting_with_the_step_limit_binding."""

    def test_setting_cannot_bind_its_step_limit(self):
        """The most an update can add to the accumulator is the proportional path's whole word (every bit a
        transition the same way, the decimator's sum W) at the first update, plus the register at its limit
        shared among the word's updates: kp W + limit / (W / U). With the setting that is 0.4 + 1.6 = 2.0
        steps, no more than its largest step of 2, so the limit never holds the code back."""
        cfg = SETTING
        self.assertEqual(cfg["decimation"], {"kind": "boxcar"})
        W, U = cfg["word_ui"], cfg["update_ui"]
        most = cfg["phase_gain"] * W + cfg["freq_limit_steps_per_word"] / (W // U)
        self.assertAlmostEqual(most, 2.0, places=12)
        self.assertLessEqual(most, cfg["max_steps_per_update"] + 1e-12)

    def test_setting_register_and_reach(self):
        cfg = dict(SETTING, random_jitter_ui_rms=0.0375, transition_density=0.5)
        lim = cfg["freq_limit_steps_per_word"]
        self.assertIsNotNone(lim)
        S, W = cfg["dpc_steps_per_ui"], cfg["word_ui"]
        lim_ppm = lim / (S * W) * 1e6
        reach_ppm = cfg["phase_gain"] * W / (S * W) * 1e6          # every bit a transition the same way
        n = 600000
        for ppm, hold in ((0.9 * lim_ppm, True), (1.6 * lim_ppm, False)):
            x = ppm * 1e-6 * np.arange(n)
            out = run(cfg, x, 3)
            y = out["phase_out_ui"]
            self.assertLessEqual(np.abs(out["freq_steps"]).max(), lim + 1e-12)
            slope = (y[-1] - y[n // 2]) / (n - 1 - n // 2) * 1e6
            worst = np.abs((x - y)[n // 2:]).max()
            if hold:
                self.assertLess(worst, 0.1)
                self.assertAlmostEqual(slope / ppm, 1.0, delta=0.01)
            else:
                self.assertGreater(worst, 1.0)
                self.assertLessEqual(slope, lim_ppm + reach_ppm + 1.0)
                self.assertGreaterEqual(slope, lim_ppm - 1.0)


class TheDraws(unittest.TestCase):
    """The random part is the seed's: the same seed, configuration and length give the same arrays; another
    seed gives others; the same seed at another length gives other draws, both runs being under one chunk of
    draws (loop.py's docstring says what two longer runs share)."""

    def test_seed_length_and_result(self):
        cfg = dict(SETTING, random_jitter_ui_rms=0.0157, transition_density=0.5)
        x = spread_phase(300000, 200e-12, 5300.0, 33e3, 1250.0)
        a, b, c = run(cfg, x, 5), run(cfg, x, 5), run(cfg, x, 6)
        for key in ("phase_out_ui", "freq_ppm", "code", "decimator", "freq_steps"):
            np.testing.assert_array_equal(a[key], b[key], err_msg=key)
        self.assertFalse(np.array_equal(a["decimator"], c["decimator"]))
        short = run(cfg, x[:100000], 5)
        self.assertFalse(np.array_equal(a["decimator"][:5000], short["decimator"]))


# Each case: what it is, the configuration, the input, and the words its refusal must carry (None: accepted).
def _lane(base=None, **lane):
    base = SETTING if base is None else base
    return dict(base, lane=dict(base["lane"], **lane))


_D2 = dict(SETTING, dpc_steps_per_ui=128, update_ui=2, lane=dict(SETTING["lane"], divider=2))
_D4 = dict(SETTING, dpc_steps_per_ui=256, update_ui=4, lane=dict(SETTING["lane"], divider=4))
_NO_STEP_LIMIT = {k: v for k, v in SETTING.items() if k != "max_steps_per_update"}
_ZEROS = np.zeros(400)

REFUSAL_CASES = {
    "steps_per_ui": [
        ("no lane, steps per UI -64", dict(NO_LANE, dpc_steps_per_ui=-64), _ZEROS, "more than 0"),
        ("no lane, steps per UI 0", dict(NO_LANE, dpc_steps_per_ui=0), _ZEROS, "more than 0"),
        ("no lane, steps per UI 1", dict(NO_LANE, dpc_steps_per_ui=1), _ZEROS, None),
        ("no lane, steps per UI 100 (not a rotator's)", dict(NO_LANE, dpc_steps_per_ui=100), _ZEROS, None),
        ("divider 1, steps per UI 64 - 2e-9", dict(SETTING, dpc_steps_per_ui=64 - 2e-9), _ZEROS, "oscillator's frequency"),
        ("divider 1, steps per UI 64", SETTING, _ZEROS, None),
        ("divider 1, steps per UI 64 + 2e-9", dict(SETTING, dpc_steps_per_ui=64 + 2e-9), _ZEROS, "oscillator's frequency"),
        ("divider 1, steps per UI 128", dict(SETTING, dpc_steps_per_ui=128), _ZEROS, "oscillator's frequency"),
        ("divider 2, steps per UI 64", dict(_D2, dpc_steps_per_ui=64), _ZEROS, "oscillator's frequency"),
        ("divider 4, steps per UI 128", dict(_D4, dpc_steps_per_ui=128), _ZEROS, "oscillator's frequency"),
        ("7 bits, steps per UI 32 (taken as given)", dict(SETTING, dpc_steps_per_ui=32, lane=dict(SETTING["lane"], rotator_bits=7)), _ZEROS, None),
    ],
    "samplers_and_divider": [
        ("n_interleave 0", _lane(n_interleave=0), _ZEROS, "n_interleave must be at least 1"),
        ("n_interleave 1, steps per UI 256", dict(_lane(n_interleave=1, spacing_ui=[0.0]), dpc_steps_per_ui=256), _ZEROS, None),
        ("n_interleave 2, steps per UI 128", dict(_lane(n_interleave=2, spacing_ui=[0.0, 0.0]), dpc_steps_per_ui=128), _ZEROS, None),
        ("divider 0", _lane(divider=0), _ZEROS, "does not divide"),
        ("divider 1", SETTING, _ZEROS, None),
        ("divider 2", _D2, _ZEROS, None),
        ("divider 3, steps per UI 192", dict(_lane(divider=3), dpc_steps_per_ui=192), _ZEROS, "does not divide"),
        ("divider 4", _D4, _ZEROS, None),
        ("divider 8, steps per UI 512", dict(_lane(divider=8), dpc_steps_per_ui=512), _ZEROS, "does not divide"),
        ("divider -1", _lane(divider=-1), _ZEROS, "does not divide"),
    ],
    "nonlinearity_cycles": [
        ("cycles -1", _lane(nonlinearity_cycles_per_turn=-1), _ZEROS, "nonlinearity_cycles_per_turn must be at least 1"),
        ("cycles 0", _lane(nonlinearity_cycles_per_turn=0), _ZEROS, "nonlinearity_cycles_per_turn must be at least 1"),
        ("cycles 1", _lane(nonlinearity_cycles_per_turn=1), _ZEROS, None),
        ("cycles 2", _lane(nonlinearity_cycles_per_turn=2), _ZEROS, None),
    ],
    "update_offset": [
        ("divider 1 (period 4), offset -1", _lane(update_offset_ui=-1), _ZEROS, "inside one oscillator period"),
        ("divider 1 (period 4), offset 0", _lane(update_offset_ui=0), _ZEROS, None),
        ("divider 1 (period 4), offset 1", _lane(update_offset_ui=1), _ZEROS, None),
        ("divider 1 (period 4), offset 3", _lane(update_offset_ui=3), _ZEROS, None),
        ("divider 1 (period 4), offset 4", _lane(update_offset_ui=4), _ZEROS, "inside one oscillator period"),
        ("divider 1 (period 4), offset 5", _lane(update_offset_ui=5), _ZEROS, "inside one oscillator period"),
        ("divider 4 (period 1), offset 0", _lane(_D4, update_offset_ui=0), _ZEROS, None),
        ("divider 4 (period 1), offset 1", _lane(_D4, update_offset_ui=1), _ZEROS, "inside one oscillator period"),
    ],
    "spacing": [
        ("3 spacing entries", _lane(spacing_ui=[0.0] * 3), _ZEROS, "one entry per sampler"),
        ("4 spacing entries", _lane(spacing_ui=[0.01, -0.01, 0.0, 0.0]), _ZEROS, None),
        ("5 spacing entries", _lane(spacing_ui=[0.0] * 5), _ZEROS, "one entry per sampler"),
    ],
    "step_limit": [
        ("lane, step limit absent", _NO_STEP_LIMIT, _ZEROS, "must be given"),
        ("lane, step limit null", dict(SETTING, max_steps_per_update=None), _ZEROS, "must be given"),
        ("lane, step limit -1", dict(SETTING, max_steps_per_update=-1), _ZEROS, "at least 1"),
        ("lane, step limit 0", dict(SETTING, max_steps_per_update=0), _ZEROS, "at least 1"),
        ("lane, step limit 1", dict(SETTING, max_steps_per_update=1), _ZEROS, None),
        ("lane, step limit 2", dict(SETTING, max_steps_per_update=2), _ZEROS, None),
        ("lane, step limit 255", dict(SETTING, max_steps_per_update=255), _ZEROS, None),
        ("lane, step limit 256 (a turn)", dict(SETTING, max_steps_per_update=256), _ZEROS, "whole turn"),
        ("lane, step limit 257", dict(SETTING, max_steps_per_update=257), _ZEROS, "whole turn"),
        ("divider 4, step limit 255", dict(_D4, max_steps_per_update=255), _ZEROS, None),
        ("divider 4, step limit 256", dict(_D4, max_steps_per_update=256), _ZEROS, "whole turn"),
        ("no lane, step limit absent", {k: v for k, v in NO_LANE.items() if k != "max_steps_per_update"}, _ZEROS, None),
        ("no lane, step limit 0", dict(NO_LANE, max_steps_per_update=0), _ZEROS, "at least 1"),
        ("no lane, step limit 1", dict(NO_LANE, max_steps_per_update=1), _ZEROS, None),
        ("no lane, step limit 300", dict(NO_LANE, max_steps_per_update=300), _ZEROS, None),
    ],
    "update_interval": [
        ("no lane, update_ui -4", dict(NO_LANE, update_ui=-4), _ZEROS, "at least 1"),
        ("no lane, update_ui 0", dict(NO_LANE, update_ui=0), _ZEROS, "at least 1"),
        ("no lane, update_ui 1", dict(NO_LANE, update_ui=1), _ZEROS, None),
        ("no lane, update_ui 2", dict(NO_LANE, update_ui=2), _ZEROS, None),
        ("no lane, update_ui 3 (does not divide 20)", dict(NO_LANE, update_ui=3), _ZEROS, "must divide word_ui"),
        ("no lane, update_ui null (the word)", dict(NO_LANE, update_ui=None), _ZEROS, None),
        ("lane, update_ui 1 (off the 4 UI grid)", dict(SETTING, update_ui=1), _ZEROS, "once per oscillator period"),
        ("lane, update_ui 2 (off the 4 UI grid)", dict(SETTING, update_ui=2), _ZEROS, "once per oscillator period"),
        ("lane, update_ui 4", SETTING, _ZEROS, None),
        ("lane, update_ui 8 (does not divide 20)", dict(SETTING, update_ui=8), _ZEROS, "must divide word_ui"),
        ("lane, update_ui 20", dict(SETTING, update_ui=20), _ZEROS, None),
    ],
    "word_and_latency": [
        ("no lane, word 0", dict(NO_LANE, word_ui=0, update_ui=None), _ZEROS, "at least 1"),
        ("no lane, word 1", dict(NO_LANE, word_ui=1, update_ui=None), _ZEROS, None),
        ("no lane, word 2", dict(NO_LANE, word_ui=2, update_ui=None), _ZEROS, None),
        ("divider 2, word 18 (not whole cycles of 4 samplers)", dict(_D2, word_ui=18), _ZEROS, "whole number of sampler cycles"),
        ("divider 2, word 20", dict(_D2, word_ui=20), _ZEROS, None),
        ("divider 2, word 22 (not whole cycles of 4 samplers)", dict(_D2, word_ui=22), _ZEROS, "whole number of sampler cycles"),
        ("latency -1", dict(SETTING, latency_words=-1), _ZEROS, "latency_words must be at least 1"),
        ("latency 0", dict(SETTING, latency_words=0), _ZEROS, "latency_words must be at least 1"),
        ("latency 1", dict(SETTING, latency_words=1), _ZEROS, None),
        ("latency 2", dict(SETTING, latency_words=2), _ZEROS, None),
    ],
    "vote_group_and_kinds": [
        ("vote group 0", dict(SETTING, decimation={"kind": "vote", "group_ui": 0}), _ZEROS, "group_ui must be at least 1"),
        ("vote group 1", dict(SETTING, decimation={"kind": "vote", "group_ui": 1}), _ZEROS, None),
        ("vote group 2", dict(SETTING, decimation={"kind": "vote", "group_ui": 2}), _ZEROS, None),
        ("vote group 3 (does not divide 20)", dict(SETTING, decimation={"kind": "vote", "group_ui": 3}), _ZEROS, "divide word_ui"),
        ("vote group 4", dict(SETTING, decimation={"kind": "vote", "group_ui": 4}), _ZEROS, None),
        ("detector kind 'sign'", dict(SETTING, detector={"kind": "sign"}), _ZEROS, "detector kind not known"),
        ("decimation kind 'median'", dict(SETTING, decimation={"kind": "median"}), _ZEROS, "decimation kind not known"),
    ],
    "input": [
        ("input of 10 rows of 40 UI", SETTING, np.zeros((10, 40)), "one-dimensional"),
        ("input of 400 UI", SETTING, _ZEROS, None),
        ("input of 1 UI", SETTING, np.zeros(1), None),
    ],
}


class Refusals(unittest.TestCase):
    """What the model refuses and what it accepts beside each bound (loop.py's docstring lists both), case by
    case from REFUSAL_CASES above. A refusal must be a ValueError carrying the words given: any other
    exception, or none, fails the case."""

    def walk(self, group):
        for label, cfg, x, words in REFUSAL_CASES[group]:
            with self.subTest(label):
                try:
                    run(cfg, x)
                    got = None
                except Exception as e:      # any exception is an outcome the case judges
                    got = e
                if words is None:
                    self.assertIsNone(got, "%s: refused (%r)" % (label, got))
                else:
                    self.assertIsInstance(got, ValueError, "%s: not refused with a ValueError (got %r)" % (label, got))
                    self.assertIn(words, str(got), label)

    def test_steps_per_ui(self):
        self.walk("steps_per_ui")

    def test_samplers_and_divider(self):
        self.walk("samplers_and_divider")

    def test_nonlinearity_cycles(self):
        self.walk("nonlinearity_cycles")

    def test_update_offset(self):
        self.walk("update_offset")

    def test_spacing(self):
        self.walk("spacing")

    def test_step_limit(self):
        self.walk("step_limit")

    def test_update_interval(self):
        self.walk("update_interval")

    def test_word_and_latency(self):
        self.walk("word_and_latency")

    def test_vote_group_and_kinds(self):
        self.walk("vote_group_and_kinds")

    def test_input(self):
        self.walk("input")

    def test_every_group_is_walked(self):
        walked = {name[len("test_"):] for name in dir(self) if name.startswith("test_") and name != "test_every_group_is_walked"}
        self.assertEqual(walked, set(REFUSAL_CASES))


class TheSettingFollowsSpread(unittest.TestCase):
    """The setting against stimuli the gate does not use: other seeds, a spread far end with a +600 and a -600
    ppm offset on top (separate references), and the rate at a divider of 2 (SATA at 3 Gb/s, 5000 ppm), scaled
    with D. The lines are the gate's (spec/targets.json): repeating error 0.040 UI peak, worst 0.5 (step + 2 x
    0.040 + dither). Each case carries its own control, run on its first seed only: a rotator allowed half the
    largest step per update must break a line. The jitter is the two levels at which the gate holds check 3b's
    lines at 5 Gb/s, in UI: the incoming signal's, and that with the receiver's own allotment in quadrature
    (the jitter the budget assumes at the detector). The divider-2 case uses the second of them, in UI as at
    5 Gb/s, not a level worked out for 3 Gb/s."""

    @staticmethod
    def held_levels():
        ui_ps = 1000.0 / TARGETS["rates"]["5g0"]["line_rate_gbps"]
        incoming = TARGETS["read"]["usb_rx_random_jitter_ps_rms"]["value"] / ui_ps
        return incoming, math.hypot(incoming, TARGETS["rates"]["5g0"]["receiver"]["random_ui_rms"])

    def holds(self, cfg, x, ui_s, rate_hz, seeds):
        line = TARGETS["pass_lines"]["M"]
        step = 1.0 / cfg["dpc_steps_per_ui"]
        worst_line = 0.5 * (step + 2 * line["tracking_error_ui_peak"] + line["loop_dither_ui_pp"])
        results = []
        for s in seeds:
            out = run(cfg, x, s)
            results.append(repeating_and_worst(x - out["phase_out_ui"], ui_s, rate_hz))
        return results, line["tracking_error_ui_peak"], worst_line

    def check(self, cfg, x, ui_s, rate_hz, seeds=(21, 22, 23)):
        res, sys_line, worst_line = self.holds(cfg, x, ui_s, rate_hz, seeds)
        for rep, worst in res:
            self.assertLessEqual(rep, sys_line)
            self.assertLessEqual(worst, worst_line)
        bad, _, _ = self.holds(dict(cfg, max_steps_per_update=cfg["max_steps_per_update"] // 2), x, ui_s, rate_hz, seeds[:1])
        self.assertTrue(bad[0][0] > sys_line or bad[0][1] > worst_line, "the control did not break a line")

    def test_5g_spread_plus_offset_other_seeds(self):
        ui_s = 200e-12
        for sigma in self.held_levels():
            cfg = dict(SETTING, random_jitter_ui_rms=sigma, transition_density=0.5)
            for off in (600.0, -600.0):
                x = spread_phase(1000000, ui_s, 5300.0, 33e3, 1250.0, offset_ppm=off)
                self.check(cfg, x, ui_s, 33e3)

    def test_3g_divider_two_sata_spread(self):
        ui_s = 1.0 / 3e9
        cfg = dict(SETTING, dpc_steps_per_ui=128, phase_gain=2 * SETTING["phase_gain"],
                   freq_gain=2 * SETTING["freq_gain"], freq_limit_steps_per_word=2 * SETTING["freq_limit_steps_per_word"],
                   max_steps_per_update=2 * SETTING["max_steps_per_update"],
                   lane=dict(SETTING["lane"], divider=2), random_jitter_ui_rms=self.held_levels()[1], transition_density=0.5)
        for rate in (30e3, 33e3):
            x = spread_phase(1000000, ui_s, 5000.0, rate)
            self.check(cfg, x, ui_s, rate, seeds=(31, 32))


if __name__ == "__main__":
    unittest.main()
