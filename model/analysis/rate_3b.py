#!/usr/bin/env python3
"""Check 3b as a rate: how often each of its lines is missed, over many seeds, and by how much.

    python -I model/analysis/rate_3b.py [--seeds 201-264] [--jobs 3] [--variants] [--setting FILE]

Each run is made exactly as check 3b makes it: the gate's own stimulus functions (spread_ppm), its own
measurement (follow), its own lines and jitter levels, read from model/gate/check.py, spec/targets.json and
model/gate/authority.json. The model is called in this process (the gate calls it in a child process; the
figures are the same: the model reads nothing but its arguments). The gate's seeds (101 to 108) are refused
here, so that nothing is chosen on them.

For each jitter level, each stimulus and each line: on how many runs it is missed, and the largest figure
against the line. With --variants the same at the two held levels for the setting with each demand eased:
one to four more words of latency, a largest step one smaller, and a code change once a word (20 UI) with the
largest step kept and with it raised to keep the same slew in ppm: at D = 1 with a word of 20 UI the only
update intervals on the oscillator's grid of 4 UI that divide the word are 4 and 20.

--allow-gate-seeds runs the gate's own seeds, only to show that this script reads them as the gate does
(compare with the gate's 3b lines); nothing is to be chosen on that output.
"""
import argparse
import importlib.util
import io
import json
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from model import loop  # noqa: E402


def gate():
    spec = importlib.util.spec_from_file_location("gate_m_check", os.path.join(ROOT, "model", "gate", "check.py"))
    g = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(g)
    return g


def read(rel):
    with io.open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)


def frame():
    """Everything check 3b fixes, read from the same files the gate reads."""
    targets = read("spec/targets.json")
    auth = read("model/gate/authority.json")
    lines = targets["pass_lines"]["M"]
    sp = targets["spread"]
    ch = auth["gate_choices"]["check_3b"]
    ui_ps = 1000.0 / targets["rates"]["5g0"]["line_rate_gbps"]
    r5 = targets["rates"]["5g0"]["receiver"]
    step = r5["rotator_step_ui"]
    incoming = targets["read"]["usb_rx_random_jitter_ps_rms"]["value"] / ui_ps
    return {
        "ui_s": ui_ps * 1e-12, "n": ch["ui_a_run"], "still": ch["still_phase_steps"], "skip": ch["skip_periods"],
        "bins": ch["bins"], "gate_seeds": list(ch["seeds"]), "sp": sp,
        "line_sys": lines["tracking_error_ui_peak"],
        "line_worst": 0.5 * (step + 2 * lines["tracking_error_ui_peak"] + lines["loop_dither_ui_pp"]),
        "line_off": step + lines["loop_dither_ui_pp"],
        "levels": [("incoming %.4f" % incoming, incoming, True),
                   ("assumed %.4f" % math.hypot(incoming, r5["random_ui_rms"]), math.hypot(incoming, r5["random_ui_rms"]), True),
                   ("paper %.4f" % auth["paper_loop"]["config"]["random_jitter_ui_rms"],
                    auth["paper_loop"]["config"]["random_jitter_ui_rms"], False)],
    }


def one(job):
    """One seed, one setting, one jitter level: the three runs of check 3b."""
    setting, sigma, seed = job
    g = gate()
    fr = frame()
    sp, n, ui_s = fr["sp"], fr["n"], fr["ui_s"]
    lo, hi = sp["rate_khz"][0] * 1e3, sp["rate_khz"][1] * 1e3
    cfg = dict(setting, random_jitter_ui_rms=sigma, transition_density=0.5)
    still = np.full(n, fr["still"] / setting["dpc_steps_per_ui"])
    off = g.follow(still, loop.simulate(cfg, still, seed)["phase_out_ui"], ui_s, hi, fr["skip"], fr["bins"])
    res = {"off_pp": off["pp"], "off_worst": off["worst"]}
    for name, x, rate in (("ramps", np.cumsum(g.spread_ppm(n, ui_s, sp["depth_ppm"], hi, sp["max_slope_ppm_per_us"])) * 1e-6, hi),
                          ("triangle", np.cumsum(g.spread_ppm(n, ui_s, sp["depth_ppm"], lo)) * 1e-6, lo)):
        o = g.follow(x, loop.simulate(cfg, x, seed)["phase_out_ui"], ui_s, rate, fr["skip"], fr["bins"])
        res[name + "_sys"] = o["systematic"]
        res[name + "_worst"] = o["worst"]
        res[name + "_control"] = o["worst"] > off["worst"]
    return res


def seeds_from(text):
    a, _, b = text.partition("-")
    return list(range(int(a), int(b or a) + 1))


def table(label, rows, fr):
    k = len(rows)
    cols = [("spread off, peak to peak", "off_pp", fr["line_off"])]
    for st in ("ramps", "triangle"):
        cols += [(st + ", repeating", st + "_sys", fr["line_sys"]), (st + ", worst", st + "_worst", fr["line_worst"])]
    out = []
    for name, key, line in cols:
        v = np.array([r[key] for r in rows])
        out.append("%s | %s (line %.4f) | missed on %d of %d | largest %.4f (%s)"
                   % (label, name, line, int((v > line).sum()), k, v.max(), "%+.4f past" % (v.max() - line) if v.max() > line else "%.4f to spare" % (line - v.max())))
    for st in ("ramps", "triangle"):
        c = sum(1 for r in rows if not r[st + "_control"])
        out.append("%s | control, %s: the worst error did not fall with the spread off on %d of %d" % (label, st, c, k))
    any_miss = sum(1 for r in rows if r["off_pp"] > fr["line_off"] or any(r[s + "_sys"] > fr["line_sys"] or r[s + "_worst"] > fr["line_worst"] for s in ("ramps", "triangle")))
    out.append("%s | runs (seeds) with any line missed: %d of %d" % (label, any_miss, k))
    return out


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", default="201-264")
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--variants", action="store_true")
    ap.add_argument("--setting", default="model/setting.json")
    ap.add_argument("--allow-gate-seeds", action="store_true")
    ap.add_argument("--pick", default=None, help="with --variants, only the cases named (separated by semicolons), e.g. 'latency 4 words'")
    args = ap.parse_args(argv)
    fr = frame()
    seeds = seeds_from(args.seeds)
    bad = sorted(set(seeds) & set(fr["gate_seeds"]))
    ap_allow = args.allow_gate_seeds
    if bad and not ap_allow:
        raise SystemExit("refused: seeds %s are the gate's own" % bad)
    base = {k: v for k, v in read(args.setting).items() if k != "about"}
    cases = [("setting", base, [lv for lv in fr["levels"]])]
    if args.variants:
        held = [lv for lv in fr["levels"] if lv[2]]
        lat, W, U, m = base["latency_words"], base["word_ui"], base["update_ui"], base["max_steps_per_update"]
        cases += [("latency %d words" % (lat + k), dict(base, latency_words=lat + k), held) for k in (1, 2, 3, 4)]
        cases += [("largest step %d" % (m - 1), dict(base, max_steps_per_update=m - 1), held),
                  ("a change every word (%d UI)" % W, dict(base, update_ui=W), held),
                  ("a change every word (%d UI), largest step %d (the same slew)" % (W, m * W // U),
                   dict(base, update_ui=W, max_steps_per_update=m * W // U), held)]
        if args.pick:
            keep = [p.strip() for p in args.pick.split(";")]
            cases = [c for c in cases if c[0] == "setting" and "setting" in keep or any(c[0] == k for k in keep)]
    print("check 3b as a rate: %s, seeds %s (%d), %d UI a run; %s"
          % (args.setting, args.seeds, len(seeds), fr["n"],
             "THE GATE'S OWN SEEDS, to compare with the gate's lines only" if bad else "the gate's seeds %s left out" % fr["gate_seeds"]))
    print("lines: spread off %.4f UI pp; repeating %.4f UI peak; worst %.4f UI" % (fr["line_off"], fr["line_sys"], fr["line_worst"]))
    sys.stdout.flush()
    with ProcessPoolExecutor(max_workers=args.jobs) as ex:
        for name, setting, levels in cases:
            for lname, sigma, held in levels:
                rows = list(ex.map(one, [(setting, sigma, s) for s in seeds]))
                for line in table("%s | %s%s" % (name, lname, "" if held else " (reported only)"), rows, fr):
                    print(line)
                sys.stdout.flush()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
