"""Exploration only: which sky130A transistor sizes the kit's ngspice models take (a model per size bin), by DC.

    python3 -I -B cells/ring/runs/sky_bins.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import ringsim   # noqa: E402

CASES = [("sky130_fd_pr__nfet_01v8", w, nf) for w, nf in ((24, 4), (6, 1), (5, 1), (7, 1), (21, 3), (13.3, 1), (40, 8))] + \
        [("sky130_fd_pr__pfet_01v8_hvt", w, nf) for w, nf in ((24, 4), (6, 1), (5, 1), (7, 1), (13.3, 1))]


def one(case):
    model, w, nf = case
    body = "\n".join(["X1 d g 0 0 %s w=%g l=0.15 nf=%d" % (model, w, nf) if "nfet" in model else
                      "X1 d g vdd vdd %s w=%g l=0.15 nf=%d" % (model, w, nf),
                      "Vdd vdd 0 1.6", "Vd d 0 %s" % ("0.8"), "Vg g 0 %s" % ("1.6" if "nfet" in model else "0"),
                      ".control", "op", "let idd = abs(i(vd))", "print idd", "quit", ".endc"])
    try:
        m = ringsim.run_measures("sky130A", {"process_section": "ss", "supply_v": 1.6, "temperature_c": 100.0}, body, "bins", ("idd",))
        return "%s w=%g nf=%d: %.4g uA a um" % (model, w, nf, m["idd"] / w * 1e6)
    except Exception as exc:
        return "%s w=%g nf=%d: FAILED %s" % (model, w, nf, str(exc).replace("\n", " | ")[:300])


if __name__ == "__main__":
    for line in ringsim.pmap(one, CASES, 2):
        print(line)
