#!/usr/bin/env python3
"""The gate of parcel M: the loop and link model.

    python -I model/gate/check.py                      the parcel's model and setting
    python -I model/gate/check.py --model FILE --setting FILE
    python -I model/gate/check.py --only 1a,2          some checks only (no pass is given for a part run)

The gate drives the model itself. It never asks the model for a result: it gives it a phase to follow and
measures what comes back. model/gate/README.md states the one call the model must offer and what each
check does. The pass lines come from spec/targets.json; the paper's figures and the two readings of its
Fig. 17 come from model/gate/authority.json, and so do the gate's own choices of stimulus (which offsets, which
ramp, what counts as lock, the control loop's gains), under "gate_choices", marked there as the lead's.

Exit code 0 only if every check ran and none failed.
"""
import argparse
import importlib.util
import io
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ORDER = ["1a", "1b", "1c", "2", "3a", "3b", "3c"]

LINES = []


def say(mark, name, text):
    LINES.append((mark, name))
    print("%-7s %-3s %s" % (mark, name, text))
    sys.stdout.flush()


def read_json(path):
    with io.open(path, encoding="utf-8") as f:
        return json.load(f)


def load_model(path):
    spec = importlib.util.spec_from_file_location("model_under_test", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if not hasattr(mod, "simulate"):
        raise SystemExit("%s has no simulate(config, phase_in_ui, seed)" % path)
    return mod


class Model(object):
    """The model under test, with the contract checked on every call."""

    def __init__(self, mod):
        self.mod = mod
        self.ui_run = 0

    def run(self, config, phase_in, seed):
        out = self.mod.simulate(dict(config), phase_in, seed)
        self.ui_run += phase_in.size
        for key in ("phase_out_ui", "freq_ppm"):
            if key not in out:
                raise SystemExit("the model's result has no '%s'" % key)
            arr = np.asarray(out[key], dtype=np.float64)
            if arr.shape != phase_in.shape:
                raise SystemExit("the model's '%s' has %s entries for %s UI" % (key, arr.shape, phase_in.shape))
            if not np.all(np.isfinite(arr)):
                raise SystemExit("the model's '%s' is not finite everywhere" % key)
        return np.asarray(out["phase_out_ui"], dtype=np.float64), np.asarray(out["freq_ppm"], dtype=np.float64)


# ------------------------------------------------------------------ measurements

def gain_at(model, config, f_hz, ui_s, amp_ui, n_ui, seed, settle=40000):
    """|recovered / incoming| at one frequency, from a run with the tone and a run with it inverted."""
    per = 1.0 / (f_hz * ui_s)
    cycles = int((n_ui - settle) / per)
    m = int(round(cycles * per))
    k = np.arange(settle + m)
    x = amp_ui * np.sin(2 * np.pi * f_hz * ui_s * k)
    w = np.exp(-2j * np.pi * f_hz * ui_s * k[settle:])
    yp, _ = model.run(config, x, seed)
    ym, _ = model.run(config, -x, seed)
    return abs(np.dot((yp - ym)[settle:], w)) / abs(np.dot(2 * x[settle:], w))


def peak_and_bandwidth(freqs, mag):
    """Peaking in dB (a parabola through the top three points) and the first -3.01 dB crossing above the peak."""
    db = 20 * np.log10(mag)
    lf = np.log10(freqs)
    i = int(np.argmax(db))
    if 0 < i < len(db) - 1:
        a, b, c = db[i - 1], db[i], db[i + 1]
        den = a - 2 * b + c
        off = 0.5 * (a - c) / den if den != 0 else 0.0
        peak = b - 0.25 * (a - c) * off
    else:
        peak = db[i]
    bw = float("nan")
    for j in range(i, len(db) - 1):
        if db[j] >= -3.0103 > db[j + 1]:
            t = (db[j] + 3.0103) / (db[j] - db[j + 1])
            bw = 10 ** (lf[j] + t * (lf[j + 1] - lf[j]))
            break
    return float(peak), float(bw)


def transfer(model, config, ui_s, seed):
    freqs = np.geomspace(0.25e6, 4.5e6, 18)
    mag = np.array([gain_at(model, config, f, ui_s, 0.01, 1000000, seed + i) for i, f in enumerate(freqs)])
    return peak_and_bandwidth(freqs, mag)


def ber_of(err_ui, sigma, dens, bins=4000):
    """Bit error ratio of a sampler half a UI from the tracked edge. The tracking error comes from the run;
    the random jitter of each edge is put on top as the Gaussian it is, so 1e-10 needs no 1e10 bits."""
    lo, hi = float(err_ui.min()), float(err_ui.max())
    if hi - lo < 1e-12:
        hi = lo + 1e-12
    h, edges = np.histogram(err_ui, bins=bins, range=(lo, hi))
    c = 0.5 * (edges[:-1] + edges[1:])
    tot = 0.0
    r2 = math.sqrt(2.0)
    for n, e in zip(h, c):
        if n:
            tot += n * (0.5 * math.erfc((0.5 - e) / sigma / r2) + 0.5 * math.erfc((0.5 + e) / sigma / r2))
    return dens * tot / err_ui.size


SEARCH_EDGES = (0.02, 20.0)      # UI peak to peak; a result at either edge is not a measurement


def tolerance(model, config, f_hz, ui_s, target, seed, settle=40000):
    """The largest peak-to-peak sinusoidal jitter at f that keeps the bit error ratio at or under the target."""
    per = 1.0 / (f_hz * ui_s)
    n = settle + int(max(12 * per, 200000))
    s = np.sin(2 * np.pi * f_hz * ui_s * np.arange(n))
    sigma, dens = config["random_jitter_ui_rms"], config["transition_density"]

    def bad(pp):
        x = 0.5 * pp * s
        y, _ = model.run(config, x, seed)
        return ber_of((x - y)[settle:], sigma, dens) > target
    lo, hi = SEARCH_EDGES
    if bad(lo):
        return lo
    if not bad(hi):
        return hi
    for _ in range(14):
        mid = math.sqrt(lo * hi)
        if bad(mid):
            hi = mid
        else:
            lo = mid
    return math.sqrt(lo * hi)


def spread_ppm(n_ui, ui_s, depth_ppm, rate_hz, slope_ppm_per_us=None):
    """Down-spread, 0 to -depth and back once a period: a triangle, or ramps at the given slope with flats between."""
    ph = (np.arange(n_ui) * ui_s * rate_hz) % 1.0
    tri = np.where(ph < 0.5, 2 * ph, 2 * (1 - ph))
    if slope_ppm_per_us is None:
        return -depth_ppm * tri
    ramp = (depth_ppm / slope_ppm_per_us) * 1e-6 * rate_hz        # the share of a period one ramp takes
    if ramp >= 0.5:
        raise SystemExit("the slope limit cannot reach the depth in half a period")
    return -depth_ppm * np.clip((tri - (0.5 - ramp)) / (2 * ramp) + 0.5, 0.0, 1.0)


def follow(x, y, ui_s, rate_hz, skip_periods=2, bins=512):
    """Split the error into the part that repeats with the spread and the rest."""
    per = 1.0 / (rate_hz * ui_s)
    k0 = int(skip_periods * per)
    e = (x - y)[k0:]
    idx = ((np.arange(k0, x.size) % per) / per * bins).astype(int) % bins
    s = np.bincount(idx, weights=e, minlength=bins) / np.maximum(np.bincount(idx, minlength=bins), 1)
    return {"systematic": float(np.abs(s).max()), "worst": float(np.abs(e).max()), "pp": float(e.max() - e.min())}


# ------------------------------------------------------------------ the checks

def check_1a(model, auth, lines):
    """Peaking and bandwidth of the paper's loop, measured by a swept tone, against the paper's three pairs."""
    loop = auth["paper_loop"]
    ui_s = loop["ui_ps"] * 1e-12
    for i, st in enumerate(loop["settings"]):
        cfg = dict(loop["config"], freq_gain=st["freq_gain"])
        pk, bw = transfer(model, cfg, ui_s, 100 + 1000 * i)
        d_db = pk - st["peaking_db"]
        d_bw = 100.0 * (bw / 1e6 / st["bandwidth_mhz"] - 1.0)
        good = abs(d_db) <= lines["transfer_peaking_within_db"] and abs(d_bw) <= lines["transfer_bandwidth_within_percent"]
        say("PASS" if good else "FAIL", "1a", "%s: peaking %.2f dB (paper %.1f, off %+.2f, line %.1f); bandwidth %.3f MHz (paper %.1f, off %+.1f %%, line %.0f %%)"
            % (st["name"], pk, st["peaking_db"], d_db, lines["transfer_peaking_within_db"], bw / 1e6, st["bandwidth_mhz"], d_bw,
               lines["transfer_bandwidth_within_percent"]))


def check_1b(model, auth, lines):
    """Jitter tolerance against the paper's measured figure, both readings, above the loop's bandwidth."""
    loop = auth["paper_loop"]
    ui_s = loop["ui_ps"] * 1e-12
    jt = auth["jitter_tolerance"]
    readings = [(name, read_json(os.path.join(HERE, name))) for name in jt["readings"]]
    factor = lines["jitter_tolerance_within_factor"]
    for st in loop["settings"]:
        cfg = dict(loop["config"], freq_gain=st["freq_gain"])
        pts = [r["curves"][st["name"]]["points"] for _, r in readings]
        n = len(pts[0])
        if any(len(p) != n for p in pts):
            say("FAIL", "1b", "%s: the readings do not have the same number of points" % st["name"])
            continue
        below = []
        gated = hidden = 0
        for j in range(n):
            f_khz = sum(p[j]["f_khz"] for p in pts) / len(pts)
            paper = [p[j]["jtol_ui_pp"] for p in pts]
            unseen = all(p[j].get("unclear") for p in pts)
            mine = tolerance(model, cfg, f_khz * 1e3, ui_s, jt["bit_error_ratio"], 7)
            ratios = [mine / v for v in paper]
            if f_khz * 1e-3 <= st["bandwidth_mhz"]:
                below.append("%.0f kHz %.2f" % (f_khz, ratios[0]))
                continue
            spread_r = max(paper) / min(paper)
            text = "%s at %.0f kHz: model %.3f UI; paper %s UI (two readings%s); model/paper %s; line: within a factor of %.0f" % (
                st["name"], f_khz, mine, " and ".join("%.3f" % v for v in paper),
                "; the marker is hidden under another curve in both, so each is an inference" if unseen else "",
                " and ".join("%.2f" % r for r in ratios), factor)
            if mine in SEARCH_EDGES:
                say("FAIL", "1b", text + ". The model's figure is the edge of the search (%.2f to %.0f UI), so it is not a measurement" % SEARCH_EDGES)
                continue
            hidden += 1 if unseen else 0
            gated += 1
            if spread_r > factor:
                say("NO PASS", "1b", text + ". The two readings differ by a factor of %.2f, so this point carries no pass" % spread_r)
            elif all(1.0 / factor <= r <= factor for r in ratios):
                say("PASS", "1b", text)
            else:
                say("FAIL", "1b", text)
        say("report", "1b", "%s: %d points above the bandwidth carry the line, %d of them on a marker neither reader could see. "
            "Below the bandwidth, model/paper by the first reading, no line: %s" % (st["name"], gated, hidden, "; ".join(below)))


def check_1c(model, auth, lines):
    """Control: with the latency doubled the model must miss the paper's pair."""
    loop = auth["paper_loop"]
    st = loop["settings"][1]
    cfg = dict(loop["config"], freq_gain=st["freq_gain"], latency_words=2 * loop["config"]["latency_words"])
    pk, bw = transfer(model, cfg, loop["ui_ps"] * 1e-12, 5100)
    d_db = pk - st["peaking_db"]
    d_bw = 100.0 * (bw / 1e6 / st["bandwidth_mhz"] - 1.0)
    missed = abs(d_db) > lines["transfer_peaking_within_db"] or abs(d_bw) > lines["transfer_bandwidth_within_percent"] or math.isnan(bw)
    say("PASS" if missed else "FAIL", "1c", "control, %s with the latency doubled: peaking %.2f dB (off %+.2f), bandwidth %.3f MHz (off %+.1f %%); it must miss the lines of 1a, and it %s"
        % (st["name"], pk, d_db, bw / 1e6, d_bw, "does" if missed else "does not"))


def mean_vote(err_ui, sigma, dens, group):
    """The mean of one vote (the sign of the sum of a bang-bang detector's outputs over a group of UI) at a
    steady error, by exact count over the group."""
    p = 0.5 * math.erfc(-err_ui / sigma / math.sqrt(2.0))
    dist = {0: 1.0}
    for _ in range(group):
        nxt = {}
        for s, pr in dist.items():
            for ds, q in ((1, dens * p), (-1, dens * (1.0 - p)), (0, 1.0 - dens)):
                nxt[s + ds] = nxt.get(s + ds, 0.0) + pr * q
        dist = nxt
    return sum(pr * (1 if s > 0 else -1 if s < 0 else 0) for s, pr in dist.items())


def steady_error(vote_needed, sigma, dens, group):
    """The steady error at which the mean vote is the one needed."""
    lo, hi = 0.0, 1.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if mean_vote(mid, sigma, dens, group) < vote_needed:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def check_2(model, auth, lines):
    """A check of inputs: the integral path alone saturates at the paper's 972 ppm.

    The frequency trace is the model's own report, so each line also ties it to the recovered phase: in every
    window the phase may move faster than the trace says only by what the proportional path can add, and past
    the limit, where the proportional path carries the rest, the loop must sit at the steady error that takes."""
    loop = auth["paper_loop"]
    ch = auth["gate_choices"]
    cfg = dict(loop["config"], freq_gain=loop["settings"][1]["freq_gain"])
    limit = lines["integral_path_saturates_ppm"]
    tol = lines["integral_path_within_percent"] / 100.0
    W, S = cfg["word_ui"], cfg["dpc_steps_per_ui"]
    group = cfg["decimation"]["group_ui"]
    votes = W // group
    reach = cfg["phase_gain"] * votes / (S * W) * 1e6          # the most the proportional path can add, in ppm
    slack = tol * limit
    held_under, lost_over = ch["held_if_worst_error_under_ui"], ch["lost_if_worst_error_over_ui"]
    n = 1500000
    k = np.arange(n)
    half = n // 2
    win = 4096 * W
    nwin = (n - half) // win
    say("report", "2", "the proportional path can add %.1f ppm at most (%d votes a word); the integral path's limit is %.1f ppm" % (reach, votes, limit))
    for ppm in ch["offsets_ppm"]:
        x = ppm * 1e-6 * k
        y, fr = model.run(cfg, x, 5)
        slope = (y[-1] - y[half]) / (n - 1 - half) * 1e6
        err = (x - y)[half:]
        worst = float(np.abs(err).max())
        trace = float(fr[half:].mean())
        top = float(np.abs(fr).max())
        ys = y[half:half + nwin * win].reshape(nwin, win)
        fs = fr[half:half + nwin * win].reshape(nwin, win)
        gap = (ys[:, -1] - ys[:, 0]) / (win - 1) * 1e6 - fs.mean(axis=1)
        tied = float(np.abs(gap).max()) <= reach + slack
        tie = "phase against trace, window by window: apart by %.1f ppm at most (line %.1f)" % (float(np.abs(gap).max()), reach + slack)
        if abs(ppm) < limit:
            good = worst < held_under and abs(slope / ppm - 1) <= tol and abs(trace / ppm - 1) <= tol and tied
            want = "holds lock, and both the recovered slope and the model's frequency trace read the offset"
            more = ""
        elif abs(ppm) < limit + reach:
            need = (abs(ppm) - limit) / reach          # the mean vote needed, where one is every vote the same way
            want_err = steady_error(need, cfg["random_jitter_ui_rms"], cfg["transition_density"], group)
            mean = float(err.mean())
            off = 100.0 * (abs(mean) / want_err - 1.0)
            good = (worst < held_under and abs(slope / ppm - 1) <= tol and abs(abs(trace) / limit - 1) <= tol and trace * ppm > 0 and tied
                    and mean * ppm > 0 and abs(off) <= lines["steady_error_within_percent"])
            want = "holds lock on the proportional path, with the frequency trace stopped at %.1f ppm and the steady error that path needs" % limit
            more = "; steady error %+.4f UI, by exact count %.4f, off %+.1f %% (line %.0f %%)" % (mean, want_err, off, lines["steady_error_within_percent"])
        else:
            good = (worst > lost_over and abs(top / limit - 1) <= tol and tied
                    and limit - reach - slack <= abs(slope) <= limit + reach + slack)
            want = "loses lock, the frequency trace never passes %.1f ppm, and the recovered phase moves no faster than the limit and the proportional path allow" % limit
            more = ""
        say("PASS" if good else "FAIL", "2", "input check, offset %+.0f ppm: recovered slope %.1f ppm, frequency trace mean %.1f ppm and largest %.1f, worst error %.3f UI; %s%s; must: %s"
            % (ppm, slope, trace, top, worst, tie, more, want))


def check_3a(model, auth, lines):
    """A linear loop's settled error under a ramp in frequency against its closed form."""
    loop = auth["paper_loop"]
    ui_s = loop["ui_ps"] * 1e-12
    K = loop["linear"]["loop_gain_per_word"]
    W = loop["config"]["word_ui"]
    n = 400000
    k = np.arange(n, dtype=np.float64)
    slope_ppm_us = auth["gate_choices"]["ramp_ppm_per_us"]
    a_ui = slope_ppm_us * 1e-6 * ui_s / 1e-6                     # change of offset per UI, in UI per UI
    x = 0.5 * a_ui * k * k
    for st in loop["settings"][1:]:
        cfg = dict(loop["config"], freq_gain=st["freq_gain"], freq_limit_steps_per_word=None,
                   detector=loop["linear"]["detector"], decimation=loop["linear"]["decimation"])
        y, _ = model.run(cfg, x, 1)
        got = float((x - y)[n // 2:].mean())
        want = a_ui * W * W / (K * st["freq_gain"])
        off = 100.0 * (got / want - 1.0)
        good = abs(off) <= lines["ramp_error_within_percent"]
        say("PASS" if good else "FAIL", "3a", "linear detector, %s, ramp of %.0f ppm per microsecond: settled error %.5f UI; closed form %.5f UI; off %+.2f %% (line %.0f %%)"
            % (st["name"], slope_ppm_us, got, want, off, lines["ramp_error_within_percent"]))


def check_setting(setting, targets, widths):
    """What a setting may not be. Returns a list of refusals."""
    frame = targets["frame"]
    finest = 2 ** frame["rotator_bits"] / float(frame["n_interleave"])     # code steps per UI with a divider of 1
    bad = []
    for key in ("word_ui", "latency_words", "dpc_steps_per_ui", "phase_gain", "freq_gain", "detector", "decimation"):
        if key not in setting:
            bad.append("the setting has no '%s'" % key)
    if bad:
        return bad
    if setting["detector"].get("kind") != "bang-bang":
        bad.append("the setting's detector is not bang-bang; the spread is followed with the detector the lane has")
    if setting["dpc_steps_per_ui"] > finest:
        bad.append("the setting's rotator has %g steps per UI; spec/targets.json gives the rotator %g at most" % (setting["dpc_steps_per_ui"], finest))
    if setting["word_ui"] not in widths:
        bad.append("the setting's word of %s UI is not a width in spec/interface.json (%s)" % (setting["word_ui"], widths))
    upd = setting.get("update_ui") or setting["word_ui"]
    if upd % frame["n_interleave"]:
        bad.append("the setting changes the code every %s UI; a rotator at the oscillator's frequency can change once per oscillator "
                   "period, which is %d UI here, or a multiple of it [the lead's reading of PLAN D6]" % (upd, frame["n_interleave"]))
    if setting["latency_words"] < 1:
        bad.append("the setting's latency is under one word")
    return bad


def check_3b(model, auth, lines, targets, setting, widths):
    """The setting follows the spread stimulus inside the budget, at the least and at more input jitter."""
    refusals = check_setting(setting, targets, widths)
    for r in refusals:
        say("FAIL", "3b", r)
    if refusals:
        return
    sp = targets["spread"]
    ui_ps = 1000.0 / targets["rates"]["5g0"]["line_rate_gbps"]      # 5 Gb/s: USB, the protocol the stimulus comes from
    ui_s = ui_ps * 1e-12
    r5 = targets["rates"]["5g0"]["receiver"]
    step = r5["rotator_step_ui"]
    line_sys = lines["tracking_error_ui_peak"]
    line_worst = 0.5 * (step + 2 * lines["tracking_error_ui_peak"] + lines["loop_dither_ui_pp"])
    line_off = step + lines["loop_dither_ui_pp"]
    n = 1000000
    least = targets["read"]["usb_rx_random_jitter_ps_rms"]["value"] / ui_ps
    more = auth["paper_loop"]["config"]["random_jitter_ui_rms"]
    lo_rate, hi_rate = sp["rate_khz"][0] * 1e3, sp["rate_khz"][1] * 1e3
    stimuli = [
        ("ramps at the slope limit of %.0f ppm per microsecond, %.0f kHz" % (sp["max_slope_ppm_per_us"], hi_rate / 1e3),
         np.cumsum(spread_ppm(n, ui_s, sp["depth_ppm"], hi_rate, sp["max_slope_ppm_per_us"])) * 1e-6, hi_rate),
        ("triangle, %.0f kHz" % (lo_rate / 1e3), np.cumsum(spread_ppm(n, ui_s, sp["depth_ppm"], lo_rate)) * 1e-6, lo_rate),
    ]
    still = np.full(n, 0.3 / setting["dpc_steps_per_ui"])          # spread off: a phase that sits between two codes
    upd = int(setting.get("update_ui") or setting["word_ui"])
    biggest = 0.0
    for sigma, label in ((least, "least jitter, %.4f UI rms" % least), (more, "more jitter, %.4f UI rms" % more)):
        cfg = dict(setting, random_jitter_ui_rms=sigma, transition_density=0.5)
        cfg.pop("about", None)
        y0, _ = model.run(cfg, still, 3)
        off = follow(still, y0, ui_s, hi_rate)
        good = off["pp"] <= line_off
        say("PASS" if good else "FAIL", "3b", "%s, spread off: error %.4f UI peak to peak (line %.4f: one rotator step and the dither allotment)" % (label, off["pp"], line_off))
        for name, x, rate in stimuli:
            y, _ = model.run(cfg, x, 3)
            on = follow(x, y, ui_s, rate)
            codes = np.round(y * setting["dpc_steps_per_ui"])
            biggest = max(biggest, float(np.abs(np.diff(codes[::upd])).max()))
            good = on["systematic"] <= line_sys and on["worst"] <= line_worst
            say("PASS" if good else "FAIL", "3b", "%s, %s: repeating error %.4f UI peak (line %.3f); worst error %.4f UI (line %.4f)"
                % (label, name, on["systematic"], line_sys, on["worst"], line_worst))
            fell = off["systematic"] < on["systematic"] and off["worst"] < on["worst"]
            say("PASS" if fell else "FAIL", "3b", "control, %s, %s: with the spread off the error must fall, and it %s (%.4f to %.4f UI worst)"
                % (label, name, "does" if fell else "does not", on["worst"], off["worst"]))
    say("report", "3b", "what this setting asks of the rotator and the logic, for the seam with F4: a code change every %d UI (%.0f MHz), "
        "the largest change seen %.0f steps of 1/%g UI, a latency of %d words of %d UI (%.1f ns)"
        % (upd, 1e6 / (upd * ui_ps), biggest, setting["dpc_steps_per_ui"], setting["latency_words"], setting["word_ui"],
           setting["latency_words"] * setting["word_ui"] * ui_ps * 1e-3))


def check_3c(model, auth, lines, targets):
    """Control: a rotator that may move one step of 1/64 UI per 20-bit word holds 500 ppm and loses 5000."""
    c = lines["control_step_per_word"]
    own = auth["gate_choices"]["control_loop"]
    cfg = {"word_ui": c["word_ui"], "update_ui": c["word_ui"], "latency_words": own["latency_words"], "dpc_steps_per_ui": 1.0 / c["step_ui"],
           "phase_gain": own["phase_gain"], "freq_gain": own["freq_gain"], "freq_limit_steps_per_word": None, "max_steps_per_update": 1,
           "detector": {"kind": "bang-bang"}, "decimation": {"kind": "boxcar"},
           "random_jitter_ui_rms": auth["paper_loop"]["config"]["random_jitter_ui_rms"], "transition_density": 0.5}
    n = 600000
    k = np.arange(n)
    for ppm, must_hold in ((c["must_hold_ppm"], True), (c["must_lose_ppm"], False)):
        x = ppm * 1e-6 * k
        y, _ = model.run(cfg, x, 9)
        worst = float(np.abs((x - y)[n // 2:]).max())
        held = worst < auth["gate_choices"]["held_if_worst_error_under_ui"]
        good = held == must_hold
        say("PASS" if good else "FAIL", "3c", "control, one step of 1/%.0f UI per %d-UI word (limit %.1f ppm), offset %.0f ppm: worst error %.3f UI; it must %s, and it %s"
            % (1.0 / c["step_ui"], c["word_ui"], c["limit_ppm"], ppm, worst, "hold" if must_hold else "lose lock", "holds" if held else "loses lock"))


def main(argv):
    ap = argparse.ArgumentParser(description="The gate of parcel M.")
    ap.add_argument("--model", default=os.path.join(ROOT, "model", "loop.py"))
    ap.add_argument("--setting", default=None)
    ap.add_argument("--only", default=None, help="comma-separated checks from: " + ",".join(ORDER))
    args = ap.parse_args(argv)
    setting_path = args.setting
    if setting_path is None:
        setting_path = os.path.join(os.path.dirname(os.path.abspath(args.model)), "setting.json")
    only = ORDER if args.only is None else [c.strip() for c in args.only.split(",")]
    for c in only:
        if c not in ORDER:
            raise SystemExit("no check named '%s' (there are: %s)" % (c, ", ".join(ORDER)))

    targets = read_json(os.path.join(ROOT, "spec", "targets.json"))
    auth = read_json(os.path.join(HERE, "authority.json"))
    widths = read_json(os.path.join(ROOT, "spec", "interface.json"))["word_widths_bits"]
    lines = targets["pass_lines"]["M"]
    model = Model(load_model(args.model))
    print("gate M  model: %s" % os.path.relpath(args.model, ROOT).replace(os.sep, "/"))
    print("        python %s, numpy %s" % (sys.version.split()[0], np.__version__))
    t0 = time.time()
    if "1a" in only:
        check_1a(model, auth, lines)
    if "1b" in only:
        check_1b(model, auth, lines)
    if "1c" in only:
        check_1c(model, auth, lines)
    if "2" in only:
        check_2(model, auth, lines)
    if "3a" in only:
        check_3a(model, auth, lines)
    if "3b" in only:
        if not os.path.isfile(setting_path):
            say("FAIL", "3b", "there is no setting at %s" % os.path.relpath(setting_path, ROOT).replace(os.sep, "/"))
        else:
            print("        setting: %s" % os.path.relpath(setting_path, ROOT).replace(os.sep, "/"))
            check_3b(model, auth, lines, targets, read_json(setting_path), widths)
    if "3c" in only:
        check_3c(model, auth, lines, targets)
    fails = sum(1 for m, _ in LINES if m == "FAIL")
    nopass = sum(1 for m, _ in LINES if m == "NO PASS")
    passes = sum(1 for m, _ in LINES if m == "PASS")
    print("        %d passed, %d failed, %d with no pass; %.1f million UI simulated in %.0f s" % (passes, fails, nopass, model.ui_run / 1e6, time.time() - t0))
    if fails or nopass:
        print("GATE M: NOT PASSED")
        return 1
    if only != ORDER:
        print("GATE M: part run (%s), no pass given" % ",".join(only))
        return 1
    print("GATE M: PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
