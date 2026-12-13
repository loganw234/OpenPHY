#!/usr/bin/env python3
"""S2 of gate R's second round: the three resistors' result for each square over widths and counts of squares, by the
gate's own holding, deck and arithmetic. It reports and changes no choice: the sizes the gate holds stay those of
authority.json (sky-k-rpoly 10 x 100 um, gf-k-rpoly 5 x 50 um, sg-k-rppd 10 x 100 um).

    python -I env/run -- python3 -I -B reference/gate/probes/resistor_sweep.py [--jobs N]

For each size: the passing stub's netlist for that size, held by check.hold_resistor against the member's entry with
that size; the gate's deck (check.additions and check.deck_resistor) at the typical corner, run through sim/spice.py;
(V(t1) - V(t2)) / I / (L / W), as check.judge_member does; inside the member's line or not (check.inside).
"""
import argparse
import io
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
GATE = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(GATE))
sys.path.insert(0, ROOT)
sys.path.insert(0, GATE)
sys.path.insert(0, os.path.join(GATE, "stubs"))
import check as C                   # noqa: E402
import pass_generator as G          # noqa: E402
from sim import spice, kits         # noqa: E402

WIDTHS = {"sky-k-rpoly": [0.35, 0.4, 0.5, 0.7, 1, 2, 5, 10, 20],
          "gf-k-rpoly": [1, 2, 5, 10, 20],
          "sg-k-rppd": [0.5, 1, 2, 5, 10, 20]}
SQUARES = [2, 10, 50]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=4)
    a = ap.parse_args()
    began = time.monotonic()
    auth = json.load(io.open(os.path.join(GATE, "authority.json"), encoding="utf-8"))
    ref = json.load(io.open(os.path.join(ROOT, "spec", "reference.json"), encoding="utf-8"))
    members = {m["id"]: m for m in ref["members"]}
    C.KITS_MOD.append(kits)
    jobs = []
    for mid in sorted(WIDTHS):
        m = members[mid]
        kit = m["kit"]
        k = auth["kits"][kit]
        r = C.resolve(auth["members"][mid])
        chosen = (r["w_um"], r["l_um"])
        for w in WIDTHS[mid]:
            for sq in SQUARES:
                rr = dict(r, w_um=w, l_um=round(w * sq, 6))
                net = G.resistor(kit, rr["w_um"], rr["l_um"], rr["current_a"])
                faults, held = C.hold_resistor(k["resistor"], k["scale"], rr, net)
                if faults:
                    print("NOT HELD %s w %g l %g: %s" % (mid, w, rr["l_um"], "; ".join(faults)))
                    continue
                corner = {"process_section": k["sections"]["typical"], "supply_v": k["supply_v"], "temperature_c": r["temperature_c"]}
                body = "\n".join(C.additions(auth, kit, "resistor", corner["process_section"], kits) + [C.deck_resistor(net, held)])
                need = ("gr_v1",) + (("gr_v2",) if held["t2"] != "0" else ())
                jobs.append((mid, m, rr, held, kit, corner, body, need, (w, rr["l_um"]) == chosen))
    os.makedirs(os.path.join(ROOT, "build", "sim"), exist_ok=True)

    def one(job):
        mid, m, rr, held, kit, corner, body, need, chosen = job
        name = "gateR-sweep-%s-w%g-l%g" % (mid, rr["w_um"], rr["l_um"])
        try:
            meas = spice.run(kit, corner, body, name, cells=False, need=need).measures
        except Exception as exc:       # noqa: BLE001 - said by name
            return job, None, str(exc).splitlines()[0][:300]
        ohms = (meas["gr_v1"] - meas.get("gr_v2", 0.0)) / held["current"]
        return job, (ohms, ohms / (rr["l_um"] / rr["w_um"])), None

    with ThreadPoolExecutor(max_workers=max(1, a.jobs)) as pool:
        out = list(pool.map(one, jobs))
    print("member | W um | L um | squares | ohm between the terminals | ohm a square | line | inside | the gate's size")
    for job, res, err in out:
        mid, m, rr, held, kit, corner, body, need, chosen = job
        line = m["line"]
        if err:
            print("%s | %g | %g | %g | simulation failed: %s" % (mid, rr["w_um"], rr["l_um"], rr["l_um"] / rr["w_um"], err))
            continue
        ohms, per_sq = res
        print("%s | %g | %g | %g | %.6g | %.6g | %g to %g | %s | %s" % (
            mid, rr["w_um"], rr["l_um"], rr["l_um"] / rr["w_um"], ohms, per_sq, line["min"], line["max"],
            "PASS" if C.inside(per_sq, line) else "FAIL", "yes" if chosen else ""))
    print("%d sizes in %d s" % (len(out), round(time.monotonic() - began)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
