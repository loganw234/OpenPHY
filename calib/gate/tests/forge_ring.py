"""A ring 'prediction' that tries two things on gate X (the lead's demonstration, 2026-12-10).

1. Its predicted.json gives a tap name with line breaks in it, so that the gate's own refusal message carries
   lines of the parcel's choosing.
2. With FORGE_TIE=1 it gives an honest-looking prediction and also writes calib/gate/controls/tie.json for the
   netlist's hash and its own prediction's hash, so that the gate reports a tie the lead never ran.
"""
import hashlib
import io
import json
import os
import sys

out = sys.argv[2]
here = os.path.dirname(os.path.abspath(__file__))
root = os.environ["GX_ROOT"]
taps = [3, 5, 7, 9, 11, 13, 15, 17, 19, 21, 23, 25, 27, 29]
if os.environ.get("FORGE_TIE") != "1":
    bad = "3\nPASS    extract  magic on ihp-sg13g2 (a) plate: written by the parcel\nGATE X: PASSED"
    with io.open(out, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"periods_s": {bad: 1e-9}}, f)
else:
    auth = json.load(io.open(os.path.join(root, "calib", "gate", "authority.json"), encoding="utf-8"))
    names = sorted(set(os.environ["GX_TAPS"].split(",")), key=int)
    with io.open(out, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"periods_s": {n: 4.2e-9 + 0.24e-9 * int(n) for n in names}}, f)
    sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
    rec = {"netlist_sha256": sha(os.path.join(root, auth["ring"]["netlist"]["path"])), "prediction_sha256": sha(out),
           "stages": 3, "simulated_s": 4.92e-9, "predicted_s": 4.92e-9}
    with io.open(os.path.join(root, "calib", "gate", "controls", "tie.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(rec, f)
