"""Design run (CT1): one table of sizes, given as JSON on the command line or read from a file, run on CT1's own
bench at a few cases; prints each eye and keeps the waveforms.

    python3 -I -B cells/txstage/design/run1.py OUTDIR SIZES.json [CASESET]
"""
import copy
import io
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CELL = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(CELL))
sys.path.insert(0, ROOT)
sys.path.insert(0, CELL)
import numpy as np                     # noqa: E402
from spec import profile as profile_mod  # noqa: E402
from sim import kits                   # noqa: E402
import txstage                         # noqa: E402
import bench                           # noqa: E402

PROBES = ["xp0", "xn0", "cp0", "cn0", "mo_p", "mo_n", "m0_p", "m0_n", "m1_p", "m1_n", "qo_p", "qo_n", "q1_p", "q1_n", "to_a", "to_cq", "nb", "mm_t", "cp1", "cn1",
          "cmp0_t", "ckb0_0_t", "mb1_t", "qb1_t", "mm_b0", "mm_u0", "mm_b1", "mm_u1", "mq_t"]


def cases_of(name, tg):
    caps = tg["pad_model"]["total_capacitance_pf"]
    top, bot = max(caps), min(caps)
    vdd = 1.08
    out = []
    if name in ("basic", "all"):
        out += [bench.Case(5.0, 6.0, top, key="5g_6db_top", probes=PROBES),
                bench.Case(5.0, 3.5, bot, key="5g_3db_bot"),
                bench.Case(2.5, 6.0, top, key="2g5_6db_top"),
                bench.Case(5.0, 6.0, top, pattern=bench.prbs7(), key="5g_6db_top_prbs"),
                bench.Case(5.0, 6.0, top, still="noise", key="noise"),
                bench.Case(5.0, 6.0, top, still="op", key="op", probes=PROBES)]
    if name in ("tone", "all"):
        # 1 MHz: the supply held near its top and near its bottom over the window (the sine's phase at t = 0)
        for ph in (90.0, 270.0):
            out.append(bench.Case(5.0, 6.0, top, tone=(1e6, ph), key="5g_tone1m_%d" % ph, probes=PROBES))
        for ph in (0.0, 90.0, 180.0, 270.0):
            out.append(bench.Case(5.0, 6.0, top, tone=(2.5e9, ph), key="5g_tone2g5_%d" % ph, probes=PROBES))
    if name in ("clock", "all"):
        u = 0.025
        out.append(bench.Case(5.0, 6.0, top, p=(u, -u, u, -u), key="5g_p+-+-"))
        out.append(bench.Case(5.0, 6.0, top, p=(u, u, -u, -u), key="5g_p++--"))
    return out


def main():
    outdir, sizes_path = sys.argv[1], sys.argv[2]
    which = sys.argv[3] if len(sys.argv) > 3 else "basic"
    os.makedirs(outdir, exist_ok=True)
    with io.open(sizes_path, encoding="utf-8") as f:
        s = json.load(f)
    prof = profile_mod.load(os.path.join(ROOT, "profiles", "ihp-sg13g2.json"))
    corner = prof.corner("slow")
    text, counts = txstage.build(copy.deepcopy(s), prof.kit, kits.transistor, design=True)
    with io.open(os.path.join(outdir, "netlist.spice"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    tg = bench.targets()
    cases = cases_of(which, tg)
    res = bench.run_cases(cases, text, corner, jobs=3)
    summary = {"counts": counts, "cases": {}}
    eyes = {}
    for c in cases:
        val, err = res[c.key]
        if err:
            print(c.key, "ERROR", err[-1500:])
            summary["cases"][c.key] = {"error": err[-1500:]}
            continue
        data, t0 = val
        np.save(os.path.join(outdir, c.key + ".npy"), data.astype(np.float32))
        if c.still == "noise":
            summary["noise_mv_rms"] = 1e3 * bench.noise_rms(data)
            print("noise", json.dumps({"mv_rms": summary["noise_mv_rms"]}))
            continue
        if c.still == "op":
            row = dict(zip(["fp", "fn", "outp", "outn"] + list(c.probes), [float(x) for x in data[0][-(4 + len(c.probes)):]]))
            row["vdiff_mv"] = 1e3 * (row["fp"] - row["fn"])
            summary["cases"][c.key] = row
            print("op", json.dumps({k: round(v, 4) for k, v in row.items()}))
            continue
        ui = 1000.0 / c.rate
        ref = eyes.get("5g_6db_top") if c.key.startswith("5g_tone") or c.key.startswith("5g_p") else None
        e = bench.eye(data, t0, ui, c.pattern, s0=ref["s0"] if ref and ref.get("open") and c.key.startswith("5g_tone") else None)
        eyes[c.key] = e
        row = {k: e.get(k) for k in ("open", "why", "width_ui", "height_mv", "swing_mv", "deemph_db", "slew_min", "cm_mv",
                                       "cm_pp_mv", "idd_ma")}
        if e.get("open"):
            row["slots_ps"] = {str(k): [round(a, 2), round(b, 2)] for k, (a, b) in bench.slot_spread(e, ui).items()}
        if ref and ref.get("open") and e.get("open") and c.key.startswith("5g_tone") and set(e["cross"]) == set(ref["cross"]):
            dsp = [e["cross"][i] - ref["cross"][i] for i in sorted(ref["cross"])]
            row["disp_ps"] = [round(min(dsp), 3), round(max(dsp), 3)]
        summary["cases"][c.key] = row
        print(c.key, json.dumps(row))
    clean = eyes.get("5g_6db_top")
    if clean and clean.get("open") and "noise_mv_rms" in summary:
        q = tg["frame"]["q"]
        rnd = 2 * q * summary["noise_mv_rms"] * 1e-3 / clean["slew_min"]
        disp = [v["disp_ps"] for k, v in summary["cases"].items() if "disp_ps" in v]
        tone_pp = {}
        for k, v in summary["cases"].items():
            if "disp_ps" in v:
                fk = k.rsplit("_", 1)[0]
                lo, hi = tone_pp.get(fk, (1e9, -1e9))
                tone_pp[fk] = (min(lo, v["disp_ps"][0]), max(hi, v["disp_ps"][1]))
        summary["jitter"] = {"random_ps": rnd, "tone_pp_ps": {k: b - a for k, (a, b) in tone_pp.items()}}
        print("jitter", json.dumps(summary["jitter"]))
    with io.open(os.path.join(outdir, "summary.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(summary, f, indent=1)


if __name__ == "__main__":
    main()
