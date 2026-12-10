#!/usr/bin/env python3
"""What the rotator's nonlinearity leaves in the tracking error, with model/setting.json at 5 Gb/s.

    python -I model/analysis/nonlinearity.py      (about half a minute)

The budget gives the nonlinearity 0.0075 of a turn peak to peak, 0.03 UI at D = 1 (spec/targets.json). Under
an offset the code turns steadily and the nonlinearity repeats once a turn: at 5300 ppm that is
5300e-6 / 4 cycles per UI, 6.625 MHz at 5 Gb/s. For offsets of 300, 2650 and 5300 ppm this prints the
error's component at that frequency, with and without the nonlinearity (half its peak to peak is 0.015 UI).
"""
import io
import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from model import loop  # noqa: E402


def main():
    with io.open(os.path.join(ROOT, "model", "setting.json"), encoding="utf-8") as f:
        s = {k: v for k, v in json.load(f).items() if k != "about"}
    with io.open(os.path.join(ROOT, "spec", "targets.json"), encoding="utf-8") as f:
        inl = json.load(f)["rates"]["5g0"]["receiver"]["rotator_nonlinearity_ui_pp"]
    n = 1 << 20
    k = np.arange(n)
    turn_ui = 4.0 / s["lane"]["divider"]
    for ppm in (300.0, 2650.0, 5300.0):
        x = ppm * 1e-6 * k
        f0 = ppm * 1e-6 / turn_ui
        row = []
        for pp in (0.0, inl):
            cfg = dict(s, random_jitter_ui_rms=0.0375, transition_density=0.5, lane=dict(s["lane"], nonlinearity_ui_pp=pp))
            e = (x - loop.simulate(cfg, x, 4)["phase_out_ui"])[n // 4:]
            e = e - e.mean()
            kk = np.arange(e.size)
            row.append(2.0 / e.size * abs(np.dot(e, np.exp(-2j * np.pi * f0 * kk))))
        print("%5.0f ppm: the turn repeats at %.3f MHz; error there %.4f UI with a nonlinearity of %.3f UI pp "
              "(%.4f UI amplitude), %.5f UI with none" % (ppm, f0 * 5e3, row[1], inl, inl / 2, row[0]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
