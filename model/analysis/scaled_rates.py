#!/usr/bin/env python3
"""The setting scaled with the divider, at every rate of spec/targets.json, against check 3b's lines.

    python -I model/analysis/scaled_rates.py [--seeds 501-502] [--jobs 2]

The setting (model/setting.json) is made for 5 Gb/s at divider 1. Scaled with the divider D of each rate:
steps per UI 64 D; the proportional gain, the frequency gain, the register's limit and the largest step each
D times the setting's; the lane's divider D. The word (20 UI), the update interval (4 UI, a whole number of
oscillator periods at every divider), the latency and the detector are the setting's. That keeps every gain
the same in UI: the scaled setting is the setting, read at a finer step.

Each run is made as model/analysis/rate_3b.py makes check 3b's (the gate's own stimulus and measurement
functions, its run length, its still phase, the targets file's one spread), but at the rate's own bit time,
with the rate's own rotator step in the lines (spec/targets.json, rates.<rate>.receiver.rotator_step_ui):

    spread off, peak to peak     step + loop dither
    repeating error, ramps and triangle      tracking error peak (0.040 UI)
    worst error, ramps and triangle          (step + 2 x 0.040 + loop dither) / 2

The jitter is check 3b's two held levels at 5 Gb/s, in UI, at every rate (not a level worked out for each
rate). The targets file gives one spread, and the script applies it at every rate; which protocols of a rate
carry it is not checked here. Seeds 501 and up by default; the gate's seeds are refused as in rate_3b.py.

It prints, for each rate, the arithmetic of the integral path's slew (with every error of a word the same
sign, the frequency register changes by freq_gain x 10 steps a word on average, 10 being the transitions of a
word of 20 UI at a density of 0.5; in ppm per UI that is the same at every D) against what the spread's
steepest ramp asks (its slope in ppm per microsecond times the bit time), the largest move of the accumulator at an update (kp x 20 + limit / 5, against the largest
step), and then each line's largest figure over the seeds and on how many runs it was missed. Last, a
diagnostic at 1.25 Gb/s: the same scaled setting with the frequency gain doubled. That is not a proposed
setting; it shows whether the integral path's slew is what the ramps miss on.
"""
import argparse
import importlib.util
import math
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from model import loop  # noqa: E402

_spec = importlib.util.spec_from_file_location("m_rate_3b", os.path.join(ROOT, "model", "analysis", "rate_3b.py"))
rate_3b = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rate_3b)


def scaled(base, d):
    s = dict(base)
    s["dpc_steps_per_ui"] = base["dpc_steps_per_ui"] * d
    for k in ("phase_gain", "freq_gain", "freq_limit_steps_per_word", "max_steps_per_update"):
        s[k] = base[k] * d
    s["lane"] = dict(base["lane"], divider=d)
    return s


def one(job):
    """One seed, one setting, one jitter level, at one rate: check 3b's three runs, at the rate's bit time."""
    setting, sigma, seed, ui_s = job
    g = rate_3b.gate()
    fr = rate_3b.frame()
    sp, n = fr["sp"], fr["n"]
    lo, hi = sp["rate_khz"][0] * 1e3, sp["rate_khz"][1] * 1e3
    cfg = dict(setting, random_jitter_ui_rms=sigma, transition_density=0.5)
    still = np.full(n, fr["still"] / setting["dpc_steps_per_ui"])
    off = g.follow(still, loop.simulate(cfg, still, seed)["phase_out_ui"], ui_s, hi, fr["skip"], fr["bins"])
    res = {"off_pp": off["pp"]}
    for name, x, rate in (("ramps", np.cumsum(g.spread_ppm(n, ui_s, sp["depth_ppm"], hi, sp["max_slope_ppm_per_us"])) * 1e-6, hi),
                          ("triangle", np.cumsum(g.spread_ppm(n, ui_s, sp["depth_ppm"], lo)) * 1e-6, lo)):
        o = g.follow(x, loop.simulate(cfg, x, seed)["phase_out_ui"], ui_s, rate, fr["skip"], fr["bins"])
        res[name + "_sys"] = o["systematic"]
        res[name + "_worst"] = o["worst"]
    return res


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", default="501-502")
    ap.add_argument("--jobs", type=int, default=2)
    args = ap.parse_args(argv)
    t0 = time.time()
    fr = rate_3b.frame()
    targets = rate_3b.read("spec/targets.json")
    lines = targets["pass_lines"]["M"]
    seeds = rate_3b.seeds_from(args.seeds)
    if set(seeds) & set(fr["gate_seeds"]):
        raise SystemExit("refused: seeds %s are the gate's own" % sorted(set(seeds) & set(fr["gate_seeds"])))
    base = {k: v for k, v in rate_3b.read("model/setting.json").items() if k != "about"}
    levels = [(name, sigma) for name, sigma, held in fr["levels"] if held]
    sp = fr["sp"]
    W, U = base["word_ui"], base["update_ui"]
    dens = 0.5
    print("the setting scaled with D at every rate; seeds %s; %d UI a run; jitter %s (check 3b's held levels at 5 Gb/s, in UI)"
          % (args.seeds, fr["n"], ", ".join("%s" % n for n, _ in levels)))
    print("the spread: %g ppm down, %g and %g kHz, steepest ramp %g ppm per microsecond"
          % (sp["depth_ppm"], sp["rate_khz"][0], sp["rate_khz"][1], sp["max_slope_ppm_per_us"]))
    cases = []
    for rname, r in targets["rates"].items():
        d = int(r["divider"])
        ui_s = 1e-9 / r["line_rate_gbps"]
        cases.append(("%s (%g Gb/s, D %d)" % (rname, r["line_rate_gbps"], d), scaled(base, d), ui_s, r["receiver"]["rotator_step_ui"]))
    r125 = targets["rates"]["1g25"]
    diag = scaled(base, int(r125["divider"]))
    diag["freq_gain"] *= 2
    cases.append(("DIAGNOSTIC, not a setting: 1g25 (1.25 Gb/s, D %d) with the frequency gain doubled" % r125["divider"],
                  diag, 1e-9 / r125["line_rate_gbps"], r125["receiver"]["rotator_step_ui"]))
    for label, s, ui_s, step in cases:
        slew = s["freq_gain"] * dens * W / (s["dpc_steps_per_ui"] * W) * 1e6 / W      # ppm per UI, a word at a time
        need = sp["max_slope_ppm_per_us"] * ui_s * 1e6                                 # ppm per UI
        move = s["phase_gain"] * W + s["freq_limit_steps_per_word"] / (W // U)
        print("%s: integral path slews %.4f ppm per UI at density %.1f; the steepest ramp asks %.4f (%s); "
              "largest accumulator move at an update %.4f steps against a largest step of %g"
              % (label, slew, dens, need, "within" if need <= slew else "MORE", move, s["max_steps_per_update"]))
    cols = [("spread off, peak to peak", "off_pp", None), ("ramps, repeating", "ramps_sys", "sys"), ("ramps, worst", "ramps_worst", "worst"),
            ("triangle, repeating", "triangle_sys", "sys"), ("triangle, worst", "triangle_worst", "worst")]
    with ProcessPoolExecutor(max_workers=args.jobs) as ex:
        for label, s, ui_s, step in cases:
            line = {None: step + lines["loop_dither_ui_pp"], "sys": lines["tracking_error_ui_peak"],
                    "worst": 0.5 * (step + 2 * lines["tracking_error_ui_peak"] + lines["loop_dither_ui_pp"])}
            for lname, sigma in levels:
                rows = list(ex.map(one, [(s, sigma, seed, ui_s) for seed in seeds]))
                missed = 0
                for cname, key, kind in cols:
                    v = np.array([row[key] for row in rows])
                    k = int((v > line[kind]).sum())
                    missed += k
                    print("%s | %s | %s (line %.4f) | largest %.4f | missed on %d of %d"
                          % (label, lname, cname, line[kind], v.max(), k, len(rows)))
                print("%s | %s | lines missed, all runs together: %d" % (label, lname, missed))
                sys.stdout.flush()
    print("done in %.0f s" % (time.time() - t0))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
