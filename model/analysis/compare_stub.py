#!/usr/bin/env python3
"""Parcel M's model against the lead's passing stub (model/gate/stubs/pass_loop.py), call for call.

    python -I model/analysis/compare_stub.py

Both are given the same configurations, inputs and seeds. The two draw their random numbers in the same
order and in blocks of the same size (the order was chosen to match, so that any difference is a difference
of arithmetic or of structure, not of luck). For each case it prints the largest difference in recovered
phase and in frequency trace, and the share of bit times whose recovered phase differs at all. The stub has
no lane: the cases are those the stub can be given (no ``lane`` entry, or the lane entry removed).
"""
import importlib.util
import io
import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from model import loop  # noqa: E402

spec = importlib.util.spec_from_file_location("stub", os.path.join(ROOT, "model", "gate", "stubs", "pass_loop.py"))
stub = importlib.util.module_from_spec(spec)
spec.loader.exec_module(stub)


def read(p):
    with io.open(os.path.join(ROOT, p), encoding="utf-8") as f:
        return json.load(f)


def main():
    auth = read("model/gate/authority.json")["paper_loop"]
    mine_setting = {k: v for k, v in read("model/setting.json").items() if k not in ("about", "lane")}
    stub_setting = {k: v for k, v in read("model/gate/stubs/pass_setting.json").items() if k != "about"}
    n = 600000
    k = np.arange(n)
    tone = 0.3 * np.sin(2 * np.pi * k / 2500.0)
    cases = []
    for st in auth["settings"]:
        cases.append(("paper loop %s, tone" % st["name"], dict(auth["config"], freq_gain=st["freq_gain"]), tone))
    cases.append(("paper loop, +1000 ppm (saturated)", dict(auth["config"], freq_gain=auth["settings"][1]["freq_gain"]), 1000e-6 * k))
    cases.append(("paper loop, linear detector", dict(auth["config"], freq_gain=auth["settings"][1]["freq_gain"],
                                                      detector=auth["linear"]["detector"], decimation=auth["linear"]["decimation"]), tone))
    ramp = np.cumsum(-5300e-6 * np.clip(np.abs(((k / 151515.0) % 1.0) - 0.5) * 2, 0, 1))
    for label, s in (("the stub's setting", stub_setting), ("parcel M's setting, lane removed", mine_setting)):
        for sig in (0.0121, 0.0375):
            cases.append(("%s, spread, %.4f UI rms" % (label, sig), dict(s, random_jitter_ui_rms=sig, transition_density=0.5), ramp))
    for name, cfg, x in cases:
        a = loop.simulate(dict(cfg), x, 5)
        b = stub.simulate(dict(cfg), x, 5)
        dp = np.abs(a["phase_out_ui"] - b["phase_out_ui"])
        df = np.abs(a["freq_ppm"] - b["freq_ppm"])
        print("%-58s phase apart by %.3g UI at most (%.4f %% of UI differ); trace apart by %.3g ppm"
              % (name, dp.max(), 100.0 * np.count_nonzero(dp) / n, df.max()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
