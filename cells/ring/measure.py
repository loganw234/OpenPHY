"""The measured figures of cells/ring/figures.json, measured on the stage the generator writes (inside the image).

    python3 -I -B cells/ring/measure.py --kit ihp-sg13g2 --supply 0.9 [--jobs N]

At the profile's slow corner and the ring's supply V, on the stage cells/ring/ring.py writes from the figures as they
stand, it measures and prints, as JSON, the entry for figures.json `kits.<kit>.at_supply`:
  c_in_ff_per_um   one stage input's capacitance per um of pair width, by charge, in the unloaded ring at the
                   highest of 13 control points that oscillates (as gate F1 measures its load)
  gamma            the stage's own load in stage inputs: the loaded (4 C_in) and unloaded periods at vctl = 0,
                   T = k (C_self + C_load), so C_self / C_in = 4 T0 / (T4 - T0)
  kappa            the tail current at vctl = 0 at the stage's balance point (below) per farad of stage input,
                   against rho = 2 V_g / tau_g of the profile
  gm_over_i_per_v  the pair's gm per current at vctl = 0, by DC: one stage with both inputs at the loaded ring's
                   mean common mode (its balance point), its supply current I_t there, and a copy with the inputs
                   +- 0.5 mV apart: A = d(outp - outn) / d(inp - inn) = gm R_top, and V - V_out,cm = R_top I_t / 2,
                   so gm / (I_t / 2) = A / (V - V_out,cm)
  g_p_over_rho_ff_per_v_um
                   the PMOS's conductance per um at vctl = 0, by DC (source at V, gate at 0, drain at
                   V_out,cm), against rho like kappa, so that every strength the method uses moves with the profile
and, for the kit, the resistor's sheet and end resistance at the slow corner, from two lengths by DC.
The figures depend a little on the sizes they set, so they are measured on the stage they size: run, write them
into figures.json, generate, run again; README.md, "The method", says how many passes and how far they moved.
"""
import argparse
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
for p in (ROOT, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)
import ringsim   # noqa: E402
import ring      # noqa: E402
from spec import profile as profile_mod   # noqa: E402

PROFILES = {"ihp-sg13g2": "profiles/ihp-sg13g2.json", "sky130A": "profiles/sky130A.json"}


def stage_for(kit, v, prof, figures):
    sz = ring.size(prof, figures, v)
    return sz, ring.netlist(sz, ring.kit_figures(figures, kit))


def unloaded_cin(kit, cor, text, v, ns, jobs):
    """The gate's way: from the top of 13 points down, the first that oscillates with swing; C_in there by charge."""
    grid = [round(v * k / 12.0, 6) for k in range(13)]
    for vc in reversed(grid):
        body, _ = ringsim.ring_body(text, ["ring_stage"] * 4, v, vc, 0.0, ns, 1.0, 5.0, "wave.txt", ammeters=True)
        tab, why = ringsim.run(kit, cor, body, "m_cin")
        if tab is None:
            continue
        a = ringsim.analyse(tab, 0.4 * ns * 1e-9)
        if a.get("oscillates") and a.get("cycles", 0) >= 4 and min(a["swing_diff_v"]) >= 0.4 * v:
            return ringsim.charge_cin(tab, 0.4 * ns * 1e-9), vc
    return None, None


def ring_at(kit, cor, text, v, vc, load, ns):
    body, _ = ringsim.ring_body(text, ["ring_stage"] * 4, v, vc, load, ns, 1.0, 5.0, "wave.txt")
    tab, why = ringsim.run(kit, cor, body, "m_ring")
    if tab is None:
        raise SystemExit("the ring did not run at vctl %g, load %g: %s" % (vc, load, why))
    a = ringsim.analyse(tab, 0.4 * ns * 1e-9)
    cur = tab["i(vring)"]
    n0 = int(0.4 * len(cur))
    a["idd_a"] = -sum(cur[n0:]) / len(cur[n0:])
    if not a.get("oscillates"):
        raise SystemExit("the ring does not oscillate at vctl %g, load %g" % (vc, load))
    return a


def dc_stage(kit, cor, text, v, vcm, sz, figures):
    """A = gm R_top and V_out,cm at vctl = 0; the PMOS's current at its operating point."""
    nf = ring.kit_figures(figures, kit)["netlist"]
    unit = nf["unit"]
    d = 1e-3
    w_p = ring.snap(sz["w_p"] / sz["parts"])
    body = "\n".join([
        text.rstrip("\n"),
        "Vdd vdd 0 %.6g" % v, "Vctl vctl 0 0",
        "Va1 a1 0 %.6g" % vcm, "Va2 a2 0 %.6g" % vcm,
        "Vdda vdda 0 %.6g" % v, "Xa a1 a2 ap an vdda 0 vctl ring_stage",
        "Vb1 b1 0 %.6g" % (vcm + d / 2), "Vb2 b2 0 %.6g" % (vcm - d / 2),
        "Xb b1 b2 bp bn vdd 0 vctl ring_stage",
        # one PMOS instance of the stage's size at the operating point: drain at V_out,cm is set after the first op
        ".control", "op",
        "let ocm = (v(ap) + v(an)) / 2",
        "let again = (v(bp) - v(bn)) / %.6g" % d,
        "let ita = abs(i(vdda))",
        "print ocm", "print again", "print ita", "quit", ".endc"])
    m = ringsim.run_measures(kit, cor, body, "m_dc", ("ocm", "again", "ita"))
    ocm = m["ocm"]
    body2 = "\n".join([
        "XP0 dp 0 vdd vdd %s w=%s l=%s %s=%d" % (sz["pmos"], ring.fmt_size(w_p, unit), ring.fmt_size(ring.snap(sz["l"]), unit),
                                              nf["fingers"], sz["fingers"]),
        "Vdd vdd 0 %.6g" % v, "Vdp dp 0 %.6g" % ocm,
        ".control", "op", "let ipm = abs(i(vdp))", "print ipm", "quit", ".endc"])
    m2 = ringsim.run_measures(kit, cor, body2, "m_pmos", ("ipm",))
    return ocm, m["again"], m2["ipm"] / (v - ocm) / w_p, m["ita"]


def resistor(kit, cor, figures):
    """The resistor's sheet and end resistance at the corner, by DC at two lengths (0.1 V across each)."""
    nf = ring.kit_figures(figures, kit)["netlist"]
    res = ring.kit_figures(figures, kit)["resistor"]
    w = number_or(res, "w_fixed_um", 2.0)
    l1, l2 = 2.0, 6.0
    lines = []
    for i, l in enumerate((l1, l2)):
        lines.append("XR%d r%d 0 0 %s w=%s l=%s" % (i, i, nf["resistor"], ring.fmt_size(w, nf["unit"]), ring.fmt_size(l, nf["unit"])))
        lines.append("Vr%d r%d 0 0.1" % (i, i))
    lines += [".control", "op", "let ra = 0.1 / abs(i(vr0))", "let rb = 0.1 / abs(i(vr1))", "print ra", "print rb", "quit", ".endc"]
    m = ringsim.run_measures(kit, cor, "\n".join(lines), "m_res", ("ra", "rb"))
    r_sq = (m["rb"] - m["ra"]) * w / (l2 - l1)
    r_end = m["ra"] * w - r_sq * l1
    return {"r_sq_ohm": r_sq, "r_end_ohm_um": r_end, "at": "w %g um, l %g and %g um: %.6g and %.6g ohm" % (w, l1, l2, m["ra"], m["rb"])}


def number_or(table, key, default):
    v = table.get(key)
    return float(v["value"] if isinstance(v, dict) else v) if v is not None else default


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--kit", required=True)
    ap.add_argument("--supply", type=float, required=True)
    ap.add_argument("--ns", type=float, default=12.0)
    ap.add_argument("--jobs", type=int, default=3)
    a = ap.parse_args(argv)
    with open(os.path.join(HERE, "figures.json"), encoding="utf-8") as f:
        figures = json.load(f)
    print(json.dumps(measure_one(a.kit, a.supply, figures, a.ns, a.jobs), indent=1, sort_keys=True))
    return 0


def measure_one(kit, v, figures, ns=12.0, jobs=3):
    """The figures at ring supply v on the stage the figures size (a dict, as main prints it)."""
    t0 = time.time()
    a = argparse.Namespace(kit=kit, ns=ns, jobs=jobs)
    prof = profile_mod.load(os.path.join(ROOT, PROFILES[a.kit]))
    c = prof.corner("slow")
    cor = {"process_section": c["process_section"], "supply_v": v, "temperature_c": c["temperature_c"]}
    sz, text = stage_for(a.kit, v, prof, figures)
    out = {"kit": a.kit, "supply_v": v, "sizes_um": {k: sz[k] for k in ("w_pair", "w_tail", "w_lat", "w_ltail", "w_p", "w_r", "l_r", "l")},
           "predicted": {"stage_delay_ps": sz["stage_delay_ps"], "frequency_ghz": sz["frequency_ghz"]}}
    out["resistor"] = resistor(a.kit, cor, figures)
    cin, at = unloaded_cin(a.kit, cor, text, v, a.ns, a.jobs)
    if cin is None:
        raise SystemExit("the unloaded ring oscillates at no point of the control: %s" % json.dumps(out))
    loaded, unloaded = ringsim.pmap(lambda load: ring_at(a.kit, cor, text, v, 0.0, load, a.ns), [4 * cin, 0.0], 2)
    t4, t0_ = 1.0 / loaded["f_ghz"], 1.0 / unloaded["f_ghz"]
    gamma = 4 * t0_ / (t4 - t0_)
    i_t = loaded["idd_a"] / 4.0
    rho = 2.0 * float(c["supply_v"]) / (prof.gate_delay_ps("slow").value() * 1e-12)
    vcm = sum(loaded["cm_mean_v"]) / 4.0
    ocm, gain, g_p, i_dc = dc_stage(a.kit, cor, text, v, vcm, sz, figures)
    out["at_supply"] = {
        "supply_v": v,
        "c_in_ff_per_um": cin * 1e15 / sz["w_pair"],
        "gamma": gamma,
        "kappa": i_dc / (rho * cin),
        "gm_over_i_per_v": gain / (v - ocm),
        "g_p_over_rho_ff_per_v_um": g_p / rho * 1e15,
    }
    r_top_meas = 2 * (v - ocm) / i_dc
    out["seen"] = {"c_in_ff": cin * 1e15, "c_in_at_vctl": at, "f_loaded_top_ghz": loaded["f_ghz"], "f_unloaded_top_ghz": unloaded["f_ghz"],
                   "swing_loaded_top_v": min(loaded["swing_diff_v"]), "i_ring_top_ma_a_stage": i_t * 1e3, "i_dc_ma": i_dc * 1e3, "ring_cm_v": vcm,
                   "dc_out_cm_v": ocm, "dc_gain": gain, "r_top_ohm": r_top_meas,
                   "gain_top_of_these_sizes": gain, "pmos_share_of_these_sizes": g_p * sz["w_p"] * r_top_meas,
                   "rho_a_per_pf": rho * 1e-12, "seconds": round(time.time() - t0)}
    return out


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
