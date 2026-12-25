"""CR1's own look at the eight phases' spacing under the kit's mismatch, for one variant of stagex at the slow
corner: tune to each frequency, then a run without mismatch and N seeded runs with it; each run's positions about
their own mean, the deviations from the run without mismatch, one pooled sd, and nominal spread + 6 sd.

    python3 -I -B cells/ring/runs/spacing.py VARIANTS.json NAME [--seeds N] [--jobs J] [--ns T] [--ghz 1.25,1.5,1.62]
"""
import argparse
import io
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import ringsim   # noqa: E402
import stagex    # noqa: E402
import explore   # noqa: E402


def centred(p):
    m = sum(p) / len(p)
    return [x - m for x in p]


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("variants")
    ap.add_argument("name")
    ap.add_argument("--seeds", type=int, default=12)
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--ns", type=float, default=14.0)
    ap.add_argument("--ghz", default="1.25,1.5,1.62")
    ap.add_argument("--section", default="ss_mismatch")
    a = ap.parse_args(argv)
    with io.open(a.variants, encoding="utf-8") as f:
        vs = json.load(f)
    if isinstance(vs, dict):
        vs = explore.expand(vs)
    v = [x for x in vs if x["name"] == a.name][0]
    kit = v.get("kit", "ihp-sg13g2")
    prof = ringsim.profile_mod.load(os.path.join(ringsim.ROOT, explore.PROFILES[kit]))
    vdd = v["vdd"]
    cor = ringsim.corner(prof, v.get("corner", "slow"), vdd)
    text = v.get("text") or stagex.stage(kit, v["stage"])
    t0 = time.time()
    name, cin, at, res = explore.one(v, a.ns)
    if cin is None:
        print("no C_in")
        return 1
    load = 4.0 * cin
    print("%s: C_in %.2f fF; load %.1f fF" % (name, cin * 1e15, load * 1e15))
    pts = [(vc, r["f_ghz"]) for vc, r in res if r.get("oscillates") and min(r["swing_diff_v"]) >= 0.4 * vdd]
    print("sweep: " + "; ".join("%.3f %.4g" % p for p in pts))
    settle = 0.4 * a.ns * 1e-9

    # the kit's mismatch acts only on device lines that carry mm_ok=1 (the gate adds it to every device line)
    text_mm = "\n".join(l + " mm_ok=1" if l.startswith("X") and kit == "ihp-sg13g2" else l for l in text.split("\n"))

    def run_at(vc, seed=None, section=None):
        c = dict(cor)
        if section:
            c["process_section"] = section
        body, _ = ringsim.ring_body(text_mm if section else text, ["ring_stage"] * 4, vdd, vc, load, a.ns, 1.0, 5.0, "wave.txt")
        tab, why = ringsim.run(kit, c, body, "x_sp", seed=seed)
        if tab is None:
            return {"oscillates": False, "why": why}
        return ringsim.analyse(tab, settle)

    def interp(pts_, f):
        for (v1, f1), (v2, f2) in zip(pts_, pts_[1:]):
            if min(f1, f2) <= f <= max(f1, f2) and f1 != f2:
                return v1 + (v2 - v1) * (f - f1) / (f2 - f1)
        return None
    for fs in [float(x) for x in a.ghz.split(",")]:
        vc = interp(pts, fs)
        if vc is None:
            print("%.3g GHz: not in the sweep" % fs)
            continue
        nom = run_at(vc)
        for _ in range(2):
            if abs(nom["f_ghz"] / fs - 1) < 0.01:
                break
            # one secant step on the two nearest sweep points' slope
            near = sorted(pts, key=lambda p: abs(p[0] - vc))[:2]
            slope = (near[1][1] - near[0][1]) / (near[1][0] - near[0][0])
            vc = vc + (fs - nom["f_ghz"]) / slope
            nom = run_at(vc)
        seeds = list(range(1, a.seeds + 1))
        runs = ringsim.pmap(lambda s: run_at(vc, seed=s, section=a.section), seeds, a.jobs)
        good = [r for r in runs if r.get("oscillates") and "positions_turn" in r]
        npos = centred(nom["positions_turn"])
        devs = [[x - c for x, c in zip(centred(r["positions_turn"]), npos)] for r in good]
        n = len(devs)
        sd = math.sqrt(sum(x * x for d in devs for x in d) / (8.0 * n)) if n else float("nan")
        per = [math.sqrt(sum(d[k] ** 2 for d in devs) / n) for k in range(8)] if n else []
        err = [x - k / 8.0 for k, x in enumerate(nom["positions_turn"])]
        pp = max(err) - min(err)
        fsd = [r["f_ghz"] for r in good]
        fm = sum(fsd) / len(fsd) if fsd else float("nan")
        fsdv = math.sqrt(sum((x - fm) ** 2 for x in fsd) / len(fsd)) if fsd else float("nan")
        dmin = [min(r["duty"]) for r in good]
        dmax = [max(r["duty"]) for r in good]
        print("%.3g GHz at vctl %.4f (nominal %.4g GHz, in order %s, duty %.4f-%.4f): %d seeds of %d; pooled sd %.5f turn "
              "(%.3f ps), per phase %s; nominal spread %.5f; figure %.5f turn; f under mismatch %.4g +- %.3g GHz; duty %.4f..%.4f"
              % (fs, vc, nom["f_ghz"], nom["in_order"], min(nom["duty"]), max(nom["duty"]), n, len(seeds), sd,
                 sd / (fs * 1e9) * 1e12, " ".join("%.5f" % x for x in per), pp, pp + 6 * sd, fm, fsdv, min(dmin), max(dmax)))
    print("time %.0f s" % (time.time() - t0))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
