"""CR1's design search: for each variant in a JSON file, the unloaded ring's input capacitance at the highest
control point that oscillates, then the loaded sweep (4 stage inputs a phase), printed point by point.

    python3 -I -B cells/ring/runs/explore.py VARIANTS.json [--jobs N] [--ns T]
"""
import argparse
import io
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import ringsim   # noqa: E402
import stagex    # noqa: E402

PROFILES = {"ihp-sg13g2": "profiles/ihp-sg13g2.json", "sky130A": "profiles/sky130A.json"}


def one(v, ns, jobs_inner=None):
    kit = v.get("kit", "ihp-sg13g2")
    prof = ringsim.profile_mod.load(os.path.join(ringsim.ROOT, PROFILES[kit]))
    vdd = v["vdd"]
    cor = ringsim.corner(prof, v.get("corner", "slow"), vdd, temp=v.get("temp"), section=v.get("section"))
    text = v.get("text") or stagex.stage(kit, v["stage"])
    pts = v.get("points", 13)
    grid = [round(vdd * k / (pts - 1), 6) for k in range(pts)]
    order = list(reversed(grid))
    cin, at = None, None
    whys = []
    for vc in order:
        body, _ = ringsim.ring_body(text, ["ring_stage"] * 4, vdd, vc, 0.0, ns, 1.0, 5.0, "wave.txt", ammeters=True)
        tab, why = ringsim.run(kit, cor, body, "x_cin")
        if tab is None:
            whys.append((vc, why))
            continue
        a = ringsim.analyse(tab, 0.4 * ns * 1e-9)
        if a.get("oscillates") and min(a["swing_diff_v"]) > 0.3 * vdd:
            cin, at = ringsim.charge_cin(tab, 0.4 * ns * 1e-9), vc
            break
        whys.append((vc, "%s swing %s cm %s se %s" % (a.get("why", "osc %s" % a.get("f_ghz")),
                                                       [round(x, 3) for x in a.get("swing_diff_v", [])],
                                                       [round(x, 3) for x in a.get("cm_mean_v", [])],
                                                       [(round(x, 3), round(y, 3)) for x, y in a.get("se_hi_lo_v", [])[:2]])))
    if cin is None:
        return v["name"], None, whys, []
    load = v.get("units", 4.0) * cin

    def pt(vc):
        body, _ = ringsim.ring_body(text, ["ring_stage"] * 4, vdd, vc, load, ns, 1.0, 5.0, "wave.txt")
        tab, why = ringsim.run(kit, cor, body, "x_sw")
        if tab is None:
            return vc, {"oscillates": False, "why": why}
        a = ringsim.analyse(tab, 0.4 * ns * 1e-9)
        cur = tab["i(vring)"]
        n0 = int(0.4 * len(cur))
        a["idd_a"] = -sum(cur[n0:]) / len(cur[n0:])
        return vc, a
    res = ringsim.pmap(pt, grid, jobs_inner or 1)
    return v["name"], cin, at, res


def expand(spec):
    """{"base": variant, "grid": {key: [values]}, "also": [variants]}: every combination of the grid's values set
    into a copy of base (a key 'stage.x' sets the stage's x), named base's name and the values."""
    import itertools
    keys = sorted(spec.get("grid", {}))
    out = []
    for combo in itertools.product(*[spec["grid"][k] for k in keys]):
        v = json.loads(json.dumps(spec["base"]))
        for k, x in zip(keys, combo):
            if k.startswith("stage."):
                v["stage"][k[6:]] = x
            else:
                v[k] = x
        v["name"] = v["name"] + "".join("_%s%s" % (k.split(".")[-1], x) for k, x in zip(keys, combo))
        out.append(v)
    out += spec.get("also", [])
    if "corners" in spec:
        # every variant at every (corner, supply) pair, the corner's name first in the variant's name
        out = [dict(json.loads(json.dumps(v)), corner=c, vdd=vdd, name="%s%g_%s" % (c[0].upper(), vdd, v["name"]))
               for v in out for c, vdd in spec["corners"]]
    return out


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("variants")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--ns", type=float, default=12.0)
    ap.add_argument("--brief", action="store_true")
    a = ap.parse_args(argv)
    with io.open(a.variants, encoding="utf-8") as f:
        vs = json.load(f)
    if isinstance(vs, dict):
        vs = expand(vs)
    t0 = time.time()
    # the variants side by side, each sweep one point at a time inside it, so at most --jobs simulators run
    outs = ringsim.pmap(lambda v: one(v, a.ns), vs, a.jobs)
    for (name, cin, at, res), v in zip(outs, vs):
        if cin is None:
            print("%s: the unloaded ring does not oscillate at any point" % name)
            for vc, why in at:
                print("   vctl %.3f: %s" % (vc, why[:400]))
            continue
        print("%s: vdd %g, C_in %.2f fF at vctl %g; load %.1f fF a phase" % (name, v["vdd"], cin * 1e15, at, v.get("units", 4.0) * cin * 1e15))
        ok = [(vc, r) for vc, r in res if r.get("oscillates") and min(r["swing_diff_v"]) >= 0.4 * v["vdd"] and r.get("cycles", 0) >= 4]
        if ok:
            fs = [r["f_ghz"] for _, r in ok]
            idx = [k for k, (vc, r) in enumerate(res) if (vc, r) in ok]
            run_ = idx == list(range(idx[0], idx[-1] + 1))
            mono = all(b > a for a, b in zip(fs, fs[1:])) or all(b < a for a, b in zip(fs, fs[1:]))
            print("   => oscillating points %d of %d (%s, %s): %.4g to %.4g GHz; at the fastest swing %.3f V, idd %.3g mA"
                  % (len(ok), len(res), "one run" if run_ else "BROKEN", "monotonic" if mono else "NOT MONOTONIC",
                     min(fs), max(fs), min(ok[fs.index(max(fs))][1]["swing_diff_v"]), ok[fs.index(max(fs))][1]["idd_a"] * 1e3))
        else:
            print("   => no point oscillates with the swing")
        if a.brief:
            continue
        for vc, r in res:
            if r.get("oscillates") and min(r["swing_diff_v"]) >= 0.4 * v["vdd"]:
                print("   vctl %.3f: %.4g GHz  swing %.3f-%.3f V  cm %.3f V  duty %.3f-%.3f  spread %.3g  in_order %s  idd %.3g mA"
                      % (vc, r["f_ghz"], min(r["swing_diff_v"]), max(r["swing_diff_v"]), sum(r["cm_mean_v"]) / 4,
                         min(r["duty"]), max(r["duty"]), r["spread"], r["in_order"], r["idd_a"] * 1e3))
            elif r.get("oscillates"):
                print("   vctl %.3f: %.4g GHz  SMALL swing %.3f V (< %.3f)  cm %.3f" % (vc, r["f_ghz"], min(r["swing_diff_v"]), 0.4 * v["vdd"], sum(r["cm_mean_v"]) / 4))
            else:
                print("   vctl %.3f: -  (%s)" % (vc, r.get("why", "")[:120]))
    print("time %.0f s" % (time.time() - t0))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
