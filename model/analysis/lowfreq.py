#!/usr/bin/env python3
"""The jitter tolerance below the paper's loop bandwidth: why the time-step loop and the paper's Fig. 17 part.

    python -I model/analysis/lowfreq.py            bounds and the linear model only
    python -I model/analysis/lowfreq.py --model    also the time-step model, two ways
    (each prints its running time at the end)

For every point of both readings of Fig. 17 (model/gate/fig17_*.json) it prints:

- the paper's linear model, its equation (9) with (8), with Table II's figures;
- an upper bound on the tolerance of ANY loop whose integral path can change the frequency by at most
  2 x frug code steps per word per word and whose proportional path can add at most 2 x phug code steps a
  word (two votes a word, each at most one), at an error that never passes E. Proof, for a tone
  x = A sin(w t) and the recovered phase y = x - e: y' = f + p, with f the frequency register (|f'| <= a)
  and p the proportional path (|p| <= v). Over many periods the component of y at w is the component of p
  divided by j w plus the component of f' divided by (j w)^2 (the boundary terms vanish because y and f are
  bounded), and the component at w of any signal bounded by M is at most 4 M / pi (a square wave's). So
  A <= (4 / pi) (a / w^2 + v / w + E), and the tolerance in UI peak to peak is at most twice that. Latency,
  quantisation and the votes that see no transition only lower it. E = 0.5 UI is a sampler at the eye's
  edge; E = 0.322 UI (the script prints it) is where one bit in a million fails with 7.5 ps of Gaussian
  jitter, past which a 1e-10 error ratio leaves no room;
- with --model: the time-step model (model/loop.py) at a 1e-10 error ratio, measured two ways by this
  script's own function: "abrupt", the tone at full slope from the start with the loop at rest, 40,000 UI
  before the count begins (as the gate measured when this script was written; the gate now brings the tone in
  smoothly over its settling time, model/gate/check.py's tolerance, and no longer measures this way), and
  "soft", the tone brought in over its first 3 periods, the count beginning 4 periods and 40,000 UI from the
  start (this script's own choice, not the gate's settling time).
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

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from model import loop  # noqa: E402

GATE = os.path.join(ROOT, "model", "gate")


def read(name):
    with io.open(os.path.join(GATE, name), encoding="utf-8") as f:
        return json.load(f)


def ber_of(err, sigma, dens, bins=4000):
    """The same arithmetic as the gate's: tracking error from the run, Gaussian jitter put on top."""
    lo, hi = float(err.min()), float(err.max())
    hi = max(hi, lo + 1e-12)
    h, edges = np.histogram(err, bins=bins, range=(lo, hi))
    c = 0.5 * (edges[:-1] + edges[1:])
    r2 = math.sqrt(2.0)
    q = 0.5 * np.array([math.erfc((0.5 - e) / sigma / r2) + math.erfc((0.5 + e) / sigma / r2) for e in c])
    return dens * float((h * q).sum()) / err.size


def tolerance(cfg, f_hz, ui_s, soft, seed=7, target=1e-10, steps=12):
    per = 1.0 / (f_hz * ui_s)
    settle = 40000 + (int(4 * per) if soft else 0)
    n = settle + int(max(12 * per, 200000))
    k = np.arange(n)
    s = np.sin(2 * np.pi * f_hz * ui_s * k)
    if soft:
        s = s * np.clip(k / (3 * per), 0.0, 1.0)

    def bad(pp):
        x = 0.5 * pp * s
        y = loop.simulate(cfg, x, seed)["phase_out_ui"]
        return ber_of((x - y)[settle:], cfg["random_jitter_ui_rms"], cfg["transition_density"]) > target
    lo, hi = 0.02, 40.0
    if bad(lo):
        return lo
    if not bad(hi):
        return hi
    for _ in range(steps):
        mid = math.sqrt(lo * hi)
        if bad(mid):
            hi = mid
        else:
            lo = mid
    return math.sqrt(lo * hi)


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", action="store_true")
    args = ap.parse_args(argv)
    t0 = time.time()
    auth = read("authority.json")
    pl = auth["paper_loop"]
    readings = [read(r) for r in auth["jitter_tolerance"]["readings"]]
    c = pl["config"]
    ui_s = pl["ui_ps"] * 1e-12
    W, S, N = c["word_ui"], c["dpc_steps_per_ui"], c["latency_words"]
    Tw = W * ui_s
    K = pl["linear"]["loop_gain_per_word"]
    phug = c["phase_gain"]
    votes = W // c["decimation"]["group_ui"]
    sigma = c["random_jitter_ui_rms"]
    e_ber6 = 0.5 - sigma * math.sqrt(2.0) * erfcinv(2e-6)
    print("paper's loop: %d votes a word; the proportional path adds at most %.1f ppm; E for one failing bit in a "
          "million at %.4f UI rms: %.3f UI" % (votes, votes * phug / (S * W) * 1e6, sigma, e_ber6))
    head = "%-11s %6s %8s %8s %7s %8s %8s %7s" % ("setting", "kHz", "paper", "linear", "pap/lin", "bnd.50", "bnd.33", "pap/b33")
    if args.model:
        head += " %8s %6s %8s %6s" % ("abrupt", "/pap", "soft", "/pap")
    print(head)
    over = []
    for st in pl["settings"]:
        frug = st["freq_gain"]
        a = votes * frug / S / Tw ** 2                 # UI / s^2
        v = votes * phug / S / Tw                      # UI / s
        cfg = dict(c, freq_gain=frug)
        pts = [r["curves"][st["name"]]["points"] for r in readings]
        for j in range(len(pts[0])):
            f = sum(p[j]["f_khz"] for p in pts) / len(pts) * 1e3
            paper = [p[j]["jtol_ui_pp"] for p in pts]
            w = 2 * math.pi * f
            z1 = complex(math.cos(w * Tw), -math.sin(w * Tw))
            Lz = K / (1 - z1) * (phug + frug / (1 - z1)) * z1 ** N
            lin = (1 - 12 * sigma) * abs(1 + Lz)
            b50 = 2 * 4 / math.pi * (a / w ** 2 + v / w + 0.5)
            b33 = 2 * 4 / math.pi * (a / w ** 2 + v / w + e_ber6)
            hi = max(paper)
            line = "%-11s %6.0f %8s %8.3f %7.2f %8.3f %8.3f %7.2f" % (
                st["name"], f / 1e3, "/".join("%.3f" % p for p in paper), lin, hi / lin, b50, b33, min(paper) / b33)
            if min(paper) > b33:
                over.append("%s at %.0f kHz: %.2f of the bound at E = %.2f UI%s" % (
                    st["name"], f / 1e3, min(paper) / b33, e_ber6, "; %.2f of the bound at 0.5 UI" % (min(paper) / b50) if min(paper) > b50 else ""))
            if args.model and f < 1.0e6:
                g = tolerance(cfg, f, ui_s, soft=False)
                s = tolerance(cfg, f, ui_s, soft=True)
                line += " %8.3f %6.2f %8.3f %6.2f" % (g, g / paper[0], s, s / paper[0])
            print(line)
            sys.stdout.flush()
    print("points where the paper's measured tolerance (the lower reading) is above the bound: %d" % len(over))
    for o in over:
        print("  " + o)
    print("done in %.0f s" % (time.time() - t0))
    return 0


def erfcinv(y):
    """Inverse of erfc, by bisection (numpy has none and scipy is not on this host)."""
    lo, hi = 0.0, 10.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if math.erfc(mid) > y:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
