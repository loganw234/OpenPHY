#!/usr/bin/env python3
"""Gate F2's passing stub: a hand-made clocked comparator, as a generator. The lead's (written by GF2).

    python3 -I generate.py --profile PATH --out DIR [--mismatch]

A StrongARM latch (n input pair, clocked tail, n and p cross-coupled pairs, p reset on all four internal nodes),
an inverter on each latch node so the next stage loads both alike, and an output latch: each output is pulled
down by the inverted latch node of the other side and pulled up through a second inverter, with a weak
cross-coupled pair holding the decision while the StrongARM resets.

Sizes: every length is the kit's minimum. The input pair's area comes from the offset line and the kit's
threshold-mismatch coefficient (three sigma of the pair at 40 percent of the line, pair sigma = sqrt(2) A / sqrt(W L),
and then twice the area that gives: PAIR_AREA). Every other width is a multiple of the kit's minimum width times a
speed factor s = (slow gate delay) / (a quarter of the resolve line): a slower kit gets wider devices. The
multiples are this stub's design, made by hand on SG13G2's slow corner (GF2's ledger, 2026-12-09).

From the profile it takes the slow gate delay. The minimum length, the minimum width and the mismatch coefficient
are not in the profile (profiles/ihp-sg13g2.json): the stub reads them from the gate's authority.json, stub_devices,
each with its source there. The stub may read spec/targets.json for the offset and resolve lines; a parcel would take
them as inputs, and a parcel takes no figure from this gate's directory (README, "What the parcel must provide").
"""
import argparse
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE)))))
sys.path.insert(0, ROOT)
from spec import profile as profile_mod  # noqa: E402

# multiples of (minimum width x speed factor); the hand design
# (GF2R, 2026-12-10: resized for the 333.3 ps line from GF2's first sizes, by a sweep of check 1's pattern at
# 25 mV without the tone at common modes 0.625 to 0.875 V on the slow corner; first sizes 409 to 463 ps, these
# 272 to 287 ps; GF2's ledger. The input pair is twice the area the offset line alone asks for: PAIR_AREA.)
MULT = {"tail": 115.0, "latch_n": 17.2, "latch_p": 6.9, "reset_out": 17.2, "reset_int": 17.2,
        "inv1_n": 8.0, "inv1_p": 24.0, "inv2_n": 17.2, "inv2_p": 5.0, "drv_p": 46.0, "drv_n": 17.0,
        "keep_n": 1.72, "keep_p": 2.87}
PAIR_AREA = 2.0
CM_RANGE = (0.70, 0.80)


def stub_devices(kit):
    """The three figures the profile does not hold, from the gate's authority.json, for the one kit they were read from."""
    with io.open(os.path.join(os.path.dirname(os.path.dirname(HERE)), "authority.json"), encoding="utf-8") as f:
        d = json.load(f)["stub_devices"]
    if kit != d["kit"]:
        raise SystemExit("this stub's device figures are %s's; the profile is of %s" % (d["kit"], kit))
    return dict((k, d[k]["value"]) for k in ("min_l_um", "min_w_um", "vth_mismatch_mv_um"))


def sizes(prof, targets, half_gain=False, pair_scale=1.0):
    dev = stub_devices(prof.kit)
    lmin, wmin, avt = dev["min_l_um"], dev["min_w_um"], dev["vth_mismatch_mv_um"]
    lines = targets["pass_lines"]["F2"]
    s = prof.gate_delay_ps("slow").value() / (lines["resolve_within_ps"] / 4.0)
    sigma_pair = lines["offset_three_sigma_inside_mv"] / 3.0 / 2.5          # mV: three sigma at 40 percent of the line
    area = 2.0 * avt ** 2 / sigma_pair ** 2                                  # um^2, from sqrt(2) A / sqrt(WL)
    w_in = round(area / lmin * PAIR_AREA * pair_scale, 3)
    w = {k: round(m * wmin * s, 3) for k, m in MULT.items()}
    w["in"] = w_in
    w["l"] = lmin
    if half_gain:
        w["latch_n"] = round(w["latch_n"] / 2.0, 3)
        w["latch_p"] = round(w["latch_p"] / 2.0, 3)
    return w


def netlist(w, mm, extra_cap_ff=0.0):
    def t(name, kind, d, g, s, b, width):
        model = "sg13_lv_nmos" if kind == "n" else "sg13_lv_pmos"
        return "X%s %s %s %s %s %s w=%gu l=%gu ng=1 m=1 mm_ok=%d" % (name, d, g, s, b, model, width, w["l"], mm)
    L = ["* gate F2 passing stub: StrongARM, inverters, output latch (cells/sampler/gate/stubs/pass/generate.py)",
         ".subckt sampler inp inn clk outp outn vdd vss",
         t("tail", "n", "tail", "clk", "vss", "vss", w["tail"]),
         t("in1", "n", "p", "inp", "tail", "vss", w["in"]), t("in2", "n", "q", "inn", "tail", "vss", w["in"]),
         t("ln1", "n", "on", "op", "p", "vss", w["latch_n"]), t("ln2", "n", "op", "on", "q", "vss", w["latch_n"]),
         t("lp1", "p", "on", "op", "vdd", "vdd", w["latch_p"]), t("lp2", "p", "op", "on", "vdd", "vdd", w["latch_p"]),
         t("r1", "p", "on", "clk", "vdd", "vdd", w["reset_out"]), t("r2", "p", "op", "clk", "vdd", "vdd", w["reset_out"]),
         t("r3", "p", "p", "clk", "vdd", "vdd", w["reset_int"]), t("r4", "p", "q", "clk", "vdd", "vdd", w["reset_int"]),
         t("ia_n", "n", "onb", "on", "vss", "vss", w["inv1_n"]), t("ia_p", "p", "onb", "on", "vdd", "vdd", w["inv1_p"]),
         t("ib_n", "n", "opb", "op", "vss", "vss", w["inv1_n"]), t("ib_p", "p", "opb", "op", "vdd", "vdd", w["inv1_p"]),
         t("ic_n", "n", "onbb", "onb", "vss", "vss", w["inv2_n"]), t("ic_p", "p", "onbb", "onb", "vdd", "vdd", w["inv2_p"]),
         t("id_n", "n", "opbb", "opb", "vss", "vss", w["inv2_n"]), t("id_p", "p", "opbb", "opb", "vdd", "vdd", w["inv2_p"]),
         t("dpu", "p", "outp", "onbb", "vdd", "vdd", w["drv_p"]), t("dpd", "n", "outp", "opb", "vss", "vss", w["drv_n"]),
         t("dnu", "p", "outn", "opbb", "vdd", "vdd", w["drv_p"]), t("dnd", "n", "outn", "onb", "vss", "vss", w["drv_n"]),
         t("k1n", "n", "outp", "outn", "vss", "vss", w["keep_n"]), t("k1p", "p", "outp", "outn", "vdd", "vdd", w["keep_p"]),
         t("k2n", "n", "outn", "outp", "vss", "vss", w["keep_n"]), t("k2p", "p", "outn", "outp", "vdd", "vdd", w["keep_p"])]
    if extra_cap_ff:
        L += ["Cxn on vss %gf" % extra_cap_ff, "Cxp op vss %gf" % extra_cap_ff]
    L.append(".ends sampler")
    return "\n".join(L) + "\n"


def declaration(prof):
    return {"subckt": "sampler", "pins": ["inp", "inn", "clk", "outp", "outn", "vdd", "vss"], "supply": "core_v",
            "input_common_mode_v": list(CM_RANGE),
            "clock": {"low_v": 0, "high_v": "supply", "samples_on": "rise", "edge_ps_designed_for": 66.7},
            "output_polarity": "outp high when inp is above inn",
            "note": "gate F2's passing stub (the lead's)"}


def main(argv, half_gain=False, pair_scale=1.0, extra_cap_ff=0.0, mangle=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--profile", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--mismatch", action="store_true")
    a = ap.parse_args(argv)
    prof = profile_mod.load(a.profile)
    with io.open(os.path.join(ROOT, "spec", "targets.json"), encoding="utf-8") as f:
        targets = json.load(f)
    w = sizes(prof, targets, half_gain, pair_scale)
    text = netlist(w, 1 if a.mismatch else 0, extra_cap_ff)
    if mangle:
        text = mangle(text)
    os.makedirs(a.out, exist_ok=True)
    with io.open(os.path.join(a.out, "sampler.spice"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    with io.open(os.path.join(a.out, "sampler.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(declaration(prof), f, indent=1)
        f.write("\n")
    print("wrote %s (sizes: %s)" % (a.out, ", ".join("%s %g" % kv for kv in sorted(w.items()))))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
