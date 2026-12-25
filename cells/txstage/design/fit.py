"""Design tool (CT1): write cells/txstage/data.json, every figure the generator needs that the profile does not give.

    python3 -I -B cells/txstage/design/fit.py [SIZES.json]

Three kinds of figure, each entry saying which it is in its source:
  - the kit's: the reference inverter's two widths and its length, read from the kit's cell netlist in the image by
    design/read_kit.py (run r2e); the drain's capacitance over the gate's, from design run char (design/char.py);
  - the targets': the swing, the termination, the two de-emphasis levels and the top rate, as spec/targets.json
    gives them (tests/test_txstage.py holds data.json to those files);
  - the design's: each stage's swing, current density and time constant, read here off the table of sizes the design
    runs settled on (SIZES.json, by default design/sizes_m.json) and expressed against the kit's figures of the
    profile (c_g and j of sizing.py's steps 1 and 2), so that sizing.size() on the profile gives that table back;
    the figures the runs chose directly (the data supply's low-pass, the neutralising capacitors, the bias's
    low-pass, the tails' length, the chain's length) with the run that chose them.
Reads the profile profiles/ihp-sg13g2.json; nothing of the gate's.
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CELL = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(CELL))
sys.path.insert(0, ROOT)
sys.path.insert(0, CELL)
from spec import profile as profile_mod   # noqa: E402
import sizing                             # noqa: E402

TABLE = ["sizes_m.json"]
KIT_CELL = ("the kit's cell netlist libs.ref/sg13g2_stdcell/spice/sg13g2_stdcell.spice (sha256 e9d9d5f58f118326588323"
            "dbb7a0c669ddfc19af700d838d0772e0e31f0841ac), lines 619 to 622, .subckt sg13g2_inv_1: ")
CHAR = ("design run char (design/char.py): sg13_lv_nmos of 10 um in 2 fingers at 0.13 um, ss, 1.08 V, 125 C, at "
        "Vg 0.9 V and Vd 0.5 V, 1 GHz: drain capacitance 7.60 fF (Im i(Vd) -4.7763e-05 A at 1 V) over gate "
        "capacitance 15.32 fF (Im i(Vg) -9.6278e-05 A)")


def fixed():
    """The figures that are not read off the table."""
    f = {}

    def put(name, value, unit, source, why):
        f[name] = {"value": value, "unit": unit, "source": source, "why": why}

    put("inv_wn_um", 0.74, "um", KIT_CELL + "XN0 w=740.00n", "step 1: c_g = C_in / (W_n + W_p); step 2's W_n")
    put("inv_wp_um", 1.12, "um", KIT_CELL + "XP0 w=1.12u", "step 1")
    put("l_min_um", 0.13, "um", KIT_CELL + "l=130.00n on both", "every transistor that sets an edge is at the "
        "reference inverter's own length")
    put("gamma", round(4.7763419e-05 / 9.62776508e-05, 4), "1", CHAR,
        "step 5: a stage's own drains' capacitance, gamma c_g a micrometre of its widths")
    put("swing_mv_pp", 900.0, "mV", "spec/targets.json, pass_lines.F3.swing_full_mv_pp [800, 1000]: its middle",
        "step 4: the driver's current, swing / (2 x 25 ohm)")
    put("back_ohm", 50.0, "ohm", "spec/targets.json, pad_model.termination_ohm 50 (each side): the back termination matches it",
        "step 4, and the driver's load resistors")
    put("far_ohm", 50.0, "ohm", "spec/targets.json, pad_model.termination_ohm 50 (each side)", "step 4")
    put("level_low_db", 3.5, "dB", "spec/targets.json, pass_lines.F3.deemphasis_db [3.5, 6.0]", "step 4: segment C's share")
    put("level_high_db", 6.0, "dB", "spec/targets.json, pass_lines.F3.deemphasis_db [3.5, 6.0]", "step 4: segments B and C")
    put("ui_top_ps", 200.0, "ps", "spec/targets.json, pass_lines.F3.rates_gbps [2.5, 5]: the bit time at the higher",
        "step 5: every stage's time constant is theta times this bit time")
    put("chain_stages", 4, "1", "design runs r2n, r2o, r3b and r3c (chains of 2 to 5 stages): the 5 Gb/s 6 dB "
        "1.016 pF eye 0.9466 UI at 62.8 mA from the supply with 2, 0.9627 at 85.3 mA with 3, 0.9698 at 99.8 mA with "
        "4, 0.9711 at 113.4 mA with 5; three times the pad's capacitance and the protection closed it at 2.5 Gb/s "
        "0.0161 UI with 3, 0.0173 with 4 and 0.0179 with 5 (r3b, r3c), where the looser line of gate F3 as then "
        "registered (c7e2c949..., its hand model's band, since replaced) asked 0.0165 to 0.0384; the comparator at 2 and 3 times its current, or the clock buffer at 1.5 times, moved it by under "
        "0.0005 (r3b)",
        "step 5: the predrivers between the multiplexer and the driver")
    put("l_tail_um", 0.4, "um", "design run r1e (design/sizes_e.json: the tails and the bias's diode at 0.4 um, "
        "against 0.13 um in r1d), after char2: at the slow corner the longer device has the lower threshold (at Vgs "
        "0.44 V, Vds 0.5 V, 0.033 mA per 10 um at 0.13 um, 0.093 at 0.3 um); kept since, not weighed again", "step 6: every tail and the bias's diode")
    put("mux_neut_f_per_um", 0.4e-15, "F/um", "design run r2h (variant nd8: 8 fF on the 20 um data pairs): the "
        "kick of a data change through the off branch removed, the 5 Gb/s 6 dB eye 0.9382 to 0.9468 UI",
        "step 7: the multiplexers' neutralising capacitors, and step 5's own capacitance of the multiplexer")
    put("data_rail_ohm", 50.0, "ohm", "design run r2j (variant df): the data buffers' supply through 50 ohm and 20 "
        "pF: the 2.5 GHz tone's displacement 2.325 to 1.138 ps (r2j's rows, base and df); r2g had shown the data "
        "buffers carry most of it",
        "step 7: the data buffers' low-passed supply")
    put("data_rail_pf", 20.0, "pF", "design run r2j, as data_rail_ohm", "step 7")
    put("data_p_over_n", 3.0, "1", "the first table, design/sizes_a.json, kept since: not weighed by a run (the data "
        "hold four bit times; their edges set no crossing of the output)", "step 7")
    put("bias_filter_ohm", 2.0e5, "ohm", "design run r2c (variant hold40: 200 kohm and 40 pF against 100 kohm and 10 pF, a "
        "corner of 20 kHz against 160 kHz): the 2.5 GHz tone's displacement 1.844 to 1.616 ps peak to peak", "step 6")
    put("bias_hold_pf", 40.0, "pF", "design run r2c, as bias_filter_ohm", "step 6")
    return f


def fit(prof, d, s):
    """The design's figures read off the table s against the kit's c_g and j."""
    k = sizing.kit_figures(prof, d)
    j = k["j"]
    out = {}
    src = ("read by design/fit.py off design/%s, the table the design runs settled on, against the kit's j = %.4g "
           "A/um of the profile (sizing.py step 2)" % (TABLE[0], j))

    def put(name, value, unit, why):
        out[name] = {"value": float("%.6g" % value), "unit": unit, "source": src, "why": why}

    stages = [("comp", s["comp"]), ("clk", s["clkbuf"])] + [("p%d" % (i + 1), st) for i, st in enumerate(s["chain_main"])]
    for role, st in stages:
        put("dv_" + role, st["ma"] * 1e-3 * st["ohm"], "V", "step 5: the stage's swing, I x R")
        put("kappa_" + role, st["ma"] * 1e-3 / st["pair_um"] / j, "1", "step 5: the pair's current density over j")
    m = s["mux"]
    put("dv_mux", m["ma"] * 1e-3 * m["ohm"], "V", "step 5")
    put("kappa_switch", m["ma"] * 1e-3 / m["top_um"] / j, "1", "step 5: the multiplexers' switches' density over j")
    put("kappa_data", m["ma"] * 1e-3 / m["data_um"] / j, "1", "step 5: the multiplexers' data pairs' density over j")
    put("kappa_mux_tail", 1e-3 / m["tail_um_per_ma"] / j, "1", "step 6: the multiplexers' tails' density over j")
    put("kappa_tail", 1e-3 / s["tail_um_per_ma"] / j, "1", "step 6: every other tail's density over j")
    put("kappa_out", 1e-3 / s["out"]["pair_um_per_ma"] / j, "1", "step 4: the driver's pairs' density over j")
    # step 5's time constants: theta = tau / UI, tau by sizing.taus on the table itself
    d2 = dict(d)
    d2.update({n: e["value"] for n, e in out.items()})
    d2["theta_mux"] = d2["theta_clk"] = d2["theta_comp"] = 1.0
    for i in range(len(s["chain_main"])):
        d2["theta_p%d" % (i + 1)] = 1.0
    t = sizing.taus(prof, d2, s)
    for role in ["comp", "clk", "mux"] + ["p%d" % (i + 1) for i in range(len(s["chain_main"]))]:
        put("theta_" + role, t[role] / d["ui_top_ps"], "1",
            "step 5: the stage's time constant over the bit time (%.2f ps)" % t[role])
    # step 7's divider and data buffers, step 6's bias
    v = s["vref"]
    share = v["shunt_ohm"] / (v["series_ohm"] + v["shunt_ohm"])
    r_par = v["series_ohm"] * share
    put("divider_share", share, "1", "step 7: a_k = share ck_k + (1 - share) vdd. Design runs r1b and r1c: with the "
        "clocks' whole swing (r1b) the comparators' inputs sat at 0.54 V, where the device on vref could not carry "
        "the tail, and every 5 Gb/s eye was closed; divided to 0.6 of it towards vdd (r1c) they opened")
    put("tau_in_ps", 1e12 * r_par * k["cg"] * s["comp"]["pair_um"], "ps", "step 7: the divider's resistance in "
        "parallel times one of the comparator's gates")
    o = s["out"]
    f = (o["b_ma"] + o["c_ma"]) / (o["a_ma"] + o["b_ma"] + o["c_ma"])
    db = s["data_buf"]
    put("data_fanout", m["data_um"] * (1.0 + f) / (db["n_um"] + db["p_um"]), "1",
        "step 7: the data gates' width a line over the last data inverter's")
    b = s["bias"]
    v_nb = 0.4897
    i_ref = (k["v"] - v_nb) / b["ohm"]
    out["v_nb"] = {"value": v_nb, "unit": "V", "source": "design run r2r, base (design/sizes_l.json, whose "
                   "bias design/sizes_m.json keeps), the held operating point: nb 0.4897 V at ss, 1.08 V, 125 C", "why": "step 6: the bias resistor's voltage"}
    put("i_ref_ma", i_ref * 1e3, "mA", "step 6: the bias's reference current, (V - V_nb) / R of the table's 2200 ohm")
    put("rho", (i_ref / b["diode_um"]) / (1e-3 / s["tail_um_per_ma"]), "1",
        "step 6: the diode's current density over the tails'")
    return out


def main():
    sizes = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "sizes_m.json")
    TABLE[0] = os.path.basename(sizes)
    with io.open(sizes, encoding="utf-8") as fh:
        s = json.load(fh)
    prof = profile_mod.load(os.path.join(ROOT, "profiles", "ihp-sg13g2.json"))
    fig = fixed()
    d = {n: e["value"] for n, e in fig.items()}
    d["_kit"] = prof.kit
    fig.update(fit(prof, d, s))
    doc = {"about": "Every figure cells/txstage/generate.py needs that the profile does not give, each with its "
                    "unit, its source and the step of sizing.py that uses it (README, 'The sizes, step by step'). "
                    "Written by design/fit.py. The kit figures are the kit's named here; sizing.py refuses a "
                    "profile of another.",
           "kit": prof.kit,
           "figures": {n: fig[n] for n in sorted(fig)}}
    with io.open(sizing.DATA, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(doc, fh, indent=1, sort_keys=False)
        fh.write("\n")
    # the table back from the method
    back = sizing.size(prof, sizing.load_data())
    worst = []

    def cmp(a, b, path):
        if isinstance(a, dict):
            for key in a:
                if key in b and not key.startswith("_"):
                    cmp(a[key], b[key], path + "." + key)
        elif isinstance(a, list):
            for i, (x, y) in enumerate(zip(a, b)):
                cmp(x, y, "%s.%d" % (path, i))
        elif isinstance(a, (int, float)) and isinstance(b, (int, float)) and a:
            worst.append((abs(b / a - 1.0), path, a, b))
    cmp(s, back, "")
    worst.sort(reverse=True)
    print("wrote %s: %d figures; the table back from the method differs most at:" % (sizing.DATA, len(fig)))
    for r, p, a, b in worst[:8]:
        print("  %-28s table %-12.6g method %-12.6g (%.2g)" % (p, a, b, r))


if __name__ == "__main__":
    main()
