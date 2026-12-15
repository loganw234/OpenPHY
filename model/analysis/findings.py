#!/usr/bin/env python3
"""The lead's findings 1, 2 and 4 (brief-M), re-measured on parcel M's model.

    python -I model/analysis/findings.py        (it prints its own running time at the end)

1. The decimator: two votes of four against a plain sum of eight, by exact count and as the model measures
   it (loop open, a static error, 4 million UI each way).
2. The paper's three pairs, peaking and bandwidth, with the latency as Table II gives it and doubled; measured
   with the gate's own swept-tone function (model/gate/check.py's transfer, imported, not copied) and the
   stimulus it is given there (authority.json's gate_choices.transfer, passed to it whole), with the seeds
   check 1a uses (that entry's seed_1a).
4. Saturation: where the integral path stops, and the largest offset at which the loop still holds lock
   (worst error under 0.25 UI over the second half of 1.5 million UI, the gate's own criterion).
"""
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

_spec = importlib.util.spec_from_file_location("gate_m", os.path.join(ROOT, "model", "gate", "check.py"))
gate = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gate)


class Wrap(object):
    def run(self, cfg, x, seed):
        out = loop.simulate(dict(cfg), x, seed)
        return out["phase_out_ui"], out["freq_ppm"]


def exact_vote(e, sigma, dens, g):
    p = 0.5 * math.erfc(-e / (sigma * math.sqrt(2.0)))
    dist = {0: 1.0}
    for _ in range(g):
        nxt = {}
        for s, pr in dist.items():
            for d, q in ((1, dens * p), (-1, dens * (1 - p)), (0, 1 - dens)):
                nxt[s + d] = nxt.get(s + d, 0.0) + pr * q
        dist = nxt
    return sum(pr * (s > 0) - pr * (s < 0) for s, pr in dist.items())


def main():
    t0 = time.time()
    with io.open(os.path.join(ROOT, "model", "gate", "authority.json"), encoding="utf-8") as f:
        auth = json.load(f)
    pl = auth["paper_loop"]
    ch = auth["gate_choices"]["transfer"]
    c = pl["config"]
    sigma, dens = c["random_jitter_ui_rms"], c["transition_density"]

    print("finding 1: the decimator")
    e = 1e-7
    ratio = 2 * exact_vote(e, sigma, dens, 4) / (8 * dens * (2 * (0.5 * math.erfc(-e / (sigma * math.sqrt(2)))) - 1))
    print("  exact count, small error: two votes of four give %.4f of a plain sum of eight" % ratio)
    base = dict(c, phase_gain=0.0, freq_gain=0.0, freq_limit_steps_per_word=None)
    e0 = 0.004
    got = {}
    for kind, dec in (("vote", c["decimation"]), ("boxcar", {"kind": "boxcar"})):
        up = loop.simulate(dict(base, decimation=dec), np.full(1 << 22, e0), 11)["decimator"].mean()
        dn = loop.simulate(dict(base, decimation=dec), np.full(1 << 22, -e0), 12)["decimator"].mean()
        got[kind] = (up - dn) / (2 * e0)
    print("  the model, loop open, error +-%.3f UI: votes %.2f per UI, plain sum %.2f per UI, ratio %.4f"
          % (e0, got["vote"], got["boxcar"], got["vote"] / got["boxcar"]))
    print("  Table II's K_PD x K_V is 10.6 x 4.32 = %.2f per UI" % (10.6 * 4.32))

    print("finding 2: the paper's three pairs")
    m = Wrap()
    ui_s = pl["ui_ps"] * 1e-12
    for lat in (c["latency_words"], 2 * c["latency_words"]):
        row = []
        for i, st in enumerate(pl["settings"]):
            seed = ch["seed_1a"]["first"] + ch["seed_1a"]["per_setting"] * i
            pk, bw = gate.transfer(m, dict(c, freq_gain=st["freq_gain"], latency_words=lat), ui_s, seed, ch)
            row.append("%s %.2f dB %.3f MHz" % (st["name"], pk, bw / 1e6))
        print("  latency %d words: %s" % (lat, "; ".join(row)))
    print("  the paper: %s" % "; ".join("%s %.1f dB %.1f MHz" % (s["name"], s["peaking_db"], s["bandwidth_mhz"]) for s in pl["settings"]))

    print("finding 4: saturation")
    S, W = c["dpc_steps_per_ui"], c["word_ui"]
    print("  the integral path's limit: %.2f steps a word is %.1f ppm" % (c["freq_limit_steps_per_word"], c["freq_limit_steps_per_word"] / (S * W) * 1e6))
    cfg = dict(c, freq_gain=pl["settings"][1]["freq_gain"])
    votes = W // c["decimation"]["group_ui"]
    full = 1.0 - (1.0 - dens) ** c["decimation"]["group_ui"]          # a vote with no transition is zero
    reach = c["phase_gain"] * votes * full / (S * W) * 1e6
    print("  the proportional path's mean reach at a transition density of %.2f: %.1f ppm, so the loop can hold "
          "at most %.1f ppm in the long run" % (dens, reach, c["freq_limit_steps_per_word"] / (S * W) * 1e6 + reach))
    for n in (1500000, 6000000):
        k = np.arange(n)
        row = []
        for ppm in (1000.0, 1005.0, 1010.0, 1015.0, 1020.0, 1025.0, 1030.0):
            x = ppm * 1e-6 * k
            y = loop.simulate(cfg, x, 5)["phase_out_ui"]
            worst = float(np.abs((x - y)[n // 2:]).max())
            slope = (y[-1] - y[n // 2]) / (n - 1 - n // 2) * 1e6
            row.append("%+.0f: %.2f UI, slope %.1f%s" % (ppm, worst, slope, "" if worst < 0.25 else " (not held)"))
        print("  %.1f million UI from rest, worst error over the second half: %s" % (n / 1e6, "; ".join(row)))
    print("done in %.0f s" % (time.time() - t0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
