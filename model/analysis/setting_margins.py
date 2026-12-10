#!/usr/bin/env python3
"""Check 3b's lines for model/setting.json over many seeds, and for the setting with one of its demands on the
rotator and the logic changed: the latency, the largest step per update, the update interval.

    python -I model/analysis/setting_margins.py [--seeds 1-8] [--variants] [--setting FILE]

The stimuli and the error measures are the gate's own (model/gate/check.py: spread_ppm, follow), imported, not
copied; the gate runs one seed (3). For each seed and each of the gate's six cases (two jitters; spread off,
ramps at the slope limit, triangle) it prints the figure against its line. With --variants it repeats the
count for the setting with one and two words more latency, a largest step of 1 and 3, and a code change
once a word (20 UI) with a largest step of 2 and of 8.
"""
import argparse
import importlib.util
import io
import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from model import loop  # noqa: E402

_spec = importlib.util.spec_from_file_location("gate_m", os.path.join(ROOT, "model", "gate", "check.py"))
gate = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gate)


def read(p):
    with io.open(os.path.join(ROOT, p), encoding="utf-8") as f:
        return json.load(f)


def cases(setting, targets):
    sp = targets["spread"]
    ui_ps = 1000.0 / targets["rates"]["5g0"]["line_rate_gbps"]
    ui_s = ui_ps * 1e-12
    n = 1000000
    lo_rate, hi_rate = sp["rate_khz"][0] * 1e3, sp["rate_khz"][1] * 1e3
    stim = [("ramps", np.cumsum(gate.spread_ppm(n, ui_s, sp["depth_ppm"], hi_rate, sp["max_slope_ppm_per_us"])) * 1e-6, hi_rate),
            ("triangle", np.cumsum(gate.spread_ppm(n, ui_s, sp["depth_ppm"], lo_rate)) * 1e-6, lo_rate)]
    still = np.full(n, 0.3 / setting["dpc_steps_per_ui"])
    return ui_s, hi_rate, stim, still


def evaluate(setting, targets, seeds, verbose):
    lines = targets["pass_lines"]["M"]
    step = targets["rates"]["5g0"]["receiver"]["rotator_step_ui"]
    l_sys = lines["tracking_error_ui_peak"]
    l_worst = 0.5 * (step + 2 * l_sys + lines["loop_dither_ui_pp"])
    l_off = step + lines["loop_dither_ui_pp"]
    ui_s, hi_rate, stim, still = cases(setting, targets)
    least = targets["read"]["usb_rx_random_jitter_ps_rms"]["value"] / (ui_s * 1e12)
    more = read("model/gate/authority.json")["paper_loop"]["config"]["random_jitter_ui_rms"]
    count = {"spread off": [0, 0], "ramps": [0, 0], "triangle": [0, 0], "fell": [0, 0]}
    for seed in seeds:
        row = []
        for sigma in (least, more):
            cfg = dict(setting, random_jitter_ui_rms=sigma, transition_density=0.5)
            off = gate.follow(still, loop.simulate(cfg, still, seed)["phase_out_ui"], ui_s, hi_rate)
            good = off["pp"] <= l_off
            count["spread off"][0] += good
            count["spread off"][1] += 1
            row.append("off %.4f%s" % (off["pp"], "" if good else "!"))
            for name, x, rate in stim:
                on = gate.follow(x, loop.simulate(cfg, x, seed)["phase_out_ui"], ui_s, rate)
                good = on["systematic"] <= l_sys and on["worst"] <= l_worst
                count[name][0] += good
                count[name][1] += 1
                fell = off["systematic"] < on["systematic"] and off["worst"] < on["worst"]
                count["fell"][0] += fell
                count["fell"][1] += 1
                row.append("%s %.4f/%.4f%s" % (name, on["systematic"], on["worst"], "" if good else "!"))
        if verbose:
            print("  seed %3d: %s" % (seed, "  ".join(row)))
    return count, (l_off, l_sys, l_worst)


def parse_seeds(text):
    a, _, b = text.partition("-")
    return list(range(int(a), int(b or a) + 1))


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", default="1-8")
    ap.add_argument("--variants", action="store_true")
    ap.add_argument("--setting", default="model/setting.json", help="another setting, e.g. model/gate/stubs/pass_setting.json")
    args = ap.parse_args(argv)
    targets = read("spec/targets.json")
    setting = {k: v for k, v in read(args.setting).items() if k != "about"}
    seeds = parse_seeds(args.seeds)
    count, (l_off, l_sys, l_worst) = evaluate(setting, targets, seeds, True)
    print("lines: spread off %.4f UI pp; repeating %.3f UI peak; worst %.4f UI ('!' marks a figure past its line)" % (l_off, l_sys, l_worst))
    print("%s, seeds %s: %s" % (args.setting, args.seeds, "; ".join("%s %d of %d" % (k, v[0], v[1]) for k, v in count.items())))
    if args.variants:
        lat = setting["latency_words"]
        variants = [("latency %d words" % (lat + 1), {"latency_words": lat + 1}),
                    ("latency %d words" % (lat + 2), {"latency_words": lat + 2}), ("largest step 1", {"max_steps_per_update": 1}),
                    ("largest step 3", {"max_steps_per_update": 3}),
                    ("a change every 20 UI", {"update_ui": 20}),
                    ("every 20 UI, step 8", {"update_ui": 20, "max_steps_per_update": 8})]
        for name, change in variants:
            c, _ = evaluate(dict(setting, **change), targets, seeds, False)
            print("%-22s %s" % (name, "; ".join("%s %d of %d" % (k, v[0], v[1]) for k, v in c.items())))
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
