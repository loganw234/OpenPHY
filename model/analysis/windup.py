#!/usr/bin/env python3
"""Why the wrap test read a slope 4.6 percent high at a divider of 4: the accumulator winds up.

    python -I model/analysis/windup.py      (it prints its running time at the end)

The update rule of model/gate/README.md keeps a phase register whose floor is the code, and lets the code move
at most `max_steps_per_update` at an update; it does not say what the register does while the code is held
back. This model, like the lead's stub (model/gate/stubs/pass_loop.py), lets it run on: nothing holds the
accumulator back while the code lags. If the step limit binds long enough (here, during acquisition), the
accumulator runs away from the code, the error the loop sees grows without end, and the loop never locks.
The setting's gains, scaled by D so the loop is the same in UI, at a divider of 2 and 4 with a largest step of
2 per 4 UI (a slew of 3906 and 1953 ppm), and of 2 D per 4 UI, from rest: printed are the slope read over the
second half (as the old test read it), the worst error there, and the largest lead of the model's accumulator
over its code. The stub, given the same configuration without the lane entry, is run beside it, and its slope
and worst error are printed (its accumulator's lead is not: the stub returns no internals).
"""
import importlib.util
import io
import json
import os
import sys
import time

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from model import loop  # noqa: E402


def main():
    t0 = time.time()
    spec = importlib.util.spec_from_file_location("stub", os.path.join(ROOT, "model", "gate", "stubs", "pass_loop.py"))
    stub = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(stub)
    with io.open(os.path.join(ROOT, "model", "setting.json"), encoding="utf-8") as f:
        s = {k: v for k, v in json.load(f).items() if k != "about"}
    n, W = 600000, s["word_ui"]
    for mscale in (False, True):
        for ppm in (1000.0, 1500.0, 1800.0):
            x = ppm * 1e-6 * np.arange(n)
            for d in (2, 4):
                c = dict(s, dpc_steps_per_ui=64 * d, update_ui=4, phase_gain=s["phase_gain"] * d,
                         freq_gain=s["freq_gain"] * d, freq_limit_steps_per_word=s["freq_limit_steps_per_word"] * d,
                         max_steps_per_update=2 * d if mscale else 2, lane=dict(s["lane"], divider=d),
                         random_jitter_ui_rms=0.0375, transition_density=0.5)
                out = loop.simulate(c, x, 1)
                y = out["phase_out_ui"]
                acc = np.cumsum(c["phase_gain"] * out["decimator"] + out["freq_steps"])     # after each word
                code_end = out["code"][W * c["latency_words"] + W - 1::W]                  # where that word's last code lands
                m = min(acc.size, code_end.size)
                lag = float(np.abs(acc[:m] - code_end[:m]).max())
                cs = dict(c)
                cs.pop("lane")
                ys = stub.simulate(cs, x, 1)["phase_out_ui"]
                half = n // 2

                def slope(v):
                    return (v[-1] - v[half]) / (n - 1 - half) * 1e6
                print("largest step %d, %4.0f ppm, D=%d (slew limit %4.0f ppm): slope %.1f ppm (%.4f of the input), worst error %.3f UI, "
                      "accumulator ahead of the code by up to %.0f steps (%.2f UI); the stub: slope %.1f, worst %.3f UI"
                      % (c["max_steps_per_update"], ppm, d, c["max_steps_per_update"] / c["dpc_steps_per_ui"] / 4 * 1e6,
                         slope(y), slope(y) / ppm, np.abs((x - y)[half:]).max(), lag, lag / c["dpc_steps_per_ui"],
                         slope(ys), np.abs((x - ys)[half:]).max()))
    print("done in %.0f s" % (time.time() - t0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
