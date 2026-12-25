"""The data file's measured figures as a fixed point (inside the image): measure on the stage the figures size,
put the figures in, measure again, for as many passes as asked; prints each pass and the figures at the end.

    python3 -I -B cells/ring/fixpoint.py --kit ihp-sg13g2 --supplies 0.9,1.2 [--passes 2] [--set-design 0.9]

--set-design V: after the first pass, the kit's design figures gain_top and pmos_share_top are set to what the
first pass saw at supply V (the gain and the PMOS's share of the stage the figures sized then), so the method
gives that stage again. Nothing here writes into the tree but cells/ring/figures.json of the copy it runs in
(in env/run's copy on the machine that runs it: nothing comes back); the figures it prints are pasted into the tree's file by hand.
"""
import argparse
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import measure   # noqa: E402

KEYS = ("c_in_ff_per_um", "gamma", "kappa", "gm_over_i_per_v", "g_p_over_rho_ff_per_v_um")


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--kit", required=True)
    ap.add_argument("--supplies", required=True)
    ap.add_argument("--passes", type=int, default=2)
    ap.add_argument("--set-design", type=float, default=None)
    ap.add_argument("--jobs", type=int, default=3, help="simulator processes for each supply")
    ap.add_argument("--write", action="store_true", help="write figures.json in this copy after each pass")
    a = ap.parse_args(argv)
    path = os.path.join(HERE, "figures.json")
    with io.open(path, encoding="utf-8") as f:
        figures = json.load(f)
    vs = [float(x) for x in a.supplies.split(",")]
    kf = figures["kits"][a.kit]
    for n in range(1, a.passes + 1):
        outs = measure.ringsim.pmap(lambda v: measure.measure_one(a.kit, v, figures, jobs=a.jobs), vs, len(vs))
        for v, out in zip(vs, outs):
            print("pass %d, %g V: %s" % (n, v, json.dumps(out, sort_keys=True)))
            key = [k for k, e in kf["at_supply"].items() if abs(e["supply_v"] - v) <= 1e-3][0]
            e = kf["at_supply"][key]
            for k in KEYS:
                e[k] = out["at_supply"][k]
            e["source"] = "measured by python3 -I -B cells/ring/measure.py --kit %s --supply %g (pass %d of cells/ring/fixpoint.py)" % (a.kit, v, n)
            if v == vs[0]:
                for k in ("r_sq_ohm", "r_end_ohm_um"):
                    kf["resistor"][k]["value"] = out["resistor"][k]
                    kf["resistor"][k]["source"] = "measured by cells/ring/measure.py (%s), the slow corner" % out["resistor"]["at"]
            if n == 1 and a.set_design is not None and abs(v - a.set_design) <= 1e-3:
                kf["design"]["gain_top"]["value"] = out["seen"]["gain_top_of_these_sizes"]
                kf["design"]["pmos_share_top"]["value"] = out["seen"]["pmos_share_of_these_sizes"]
        if a.write:
            with io.open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps(figures, indent=1) + "\n")
    print("figures after pass %d:" % a.passes)
    print(json.dumps(kf, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
