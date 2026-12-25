"""The output stage's sizes, worked out from a profile by one method (CT1, parcel F3).

Every size is a current, a resistance or a width, and every one comes out of the steps below from three figures of
the profile (the reference inverter's input capacitance, its delay in gate A's SPICE chain, the slow corner's
supply) and the figures of data.json, each of which says where it comes from. README, "The sizes, step by step",
walks the same steps with this file's line numbers.

  1. The kit's gate capacitance per micrometre of width, c_g = C_in / (W_n + W_p), from the reference inverter's
     input capacitance (profile) and its two transistors' widths (the kit's cell netlist, data.json).
  2. The kit's drive per micrometre, j = 4 C_in (V / 2) / (t_chain W_n): the mean current per micrometre of the
     inverter's n-channel transistor while it takes its fan-out-of-four load through half the supply in one chain
     delay (profile). A kit with slower delays gives a smaller j, so wider transistors for the same currents.
  3. Each transistor's width is its current over its role's current density, kappa x j (data.json, `kappa_*`): a
     density chosen against the kit's drive, so that the device sits at the same operating point on any kit
     whose drive per micrometre the profile measures.
  4. The driver: its current from the swing wanted and the load (I = swing / (2 x 25 ohm), the 50 ohm back
     termination beside the 50 ohm far end, both a side), shared into segments by the two de-emphasis levels
     (post-cursor share p, 20 log10(1 / (1 - 2 p)) = level).
  5. Every current-mode stage from the driver back to the comparators: its swing dV (data.json), its time constant
     tau = theta x UI (theta the stage's own, data.json; UI at the top rate), and its load C (the gates it drives,
     c_g a micrometre); then R = (tau - tau_own) / C, I = dV / R, W = I / (kappa j), where tau_own is the time
     constant of the stage's own drains on its own resistor (gamma c_g a micrometre of the widths on its output,
     which are in proportion to its current, so that R x C_own = gamma c_g dV / (kappa j) whatever R is). The bit
     before's path is the bit's scaled by the driver's shares (txstage.py), so it is not sized here.
  6. The tails: W = I / (kappa_tail j); the bias: a reference current I_ref through R = (V - V_nb) / I_ref into a
     diode of W = I_ref / (kappa_tail j rho), rho the diode's density over the tails' at their lower drain voltage.
  7. The rest: the clock's divider from the comparator's input time constant and the divider's share; the data
     buffers by fan-out from the multiplexers' data gates (n and p in the ratio data_p_over_n), on their own
     low-passed supply; the multiplexers' data
     pairs' neutralising capacitors in proportion to their width; the static logic at the reference inverter's own
     sizes.
"""
import io
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data.json")


class SizingError(Exception):
    pass


def load_data(path=DATA):
    """data.json's figures as {name: value}; each entry in the file also holds its unit, source and reason."""
    with io.open(path, encoding="utf-8") as f:
        raw = json.load(f)
    if not raw.get("kit"):
        raise SizingError("data.json names no kit")
    out = {"_kit": raw["kit"]}
    for name, entry in raw["figures"].items():
        for key in ("value", "unit", "source", "why"):
            if key not in entry:
                raise SizingError("data.json: figure %s has no %s" % (name, key))
        out[name] = entry["value"]
    return out


def profile_figures(prof):
    """The three figures of the profile the method uses, in SI units."""
    try:
        cin_ff = float(prof.data["reference_inverter"]["input_cap_ff"]["value"])
    except (KeyError, TypeError, ValueError):
        raise SizingError("the profile holds no reference_inverter.input_cap_ff value")
    t_ps = float(prof.chain_delay_ps("slow").value())
    v = float(prof.corner("slow")["supply_v"])
    if not (cin_ff > 0 and t_ps > 0 and v > 0):
        raise SizingError("the profile's input capacitance, chain delay and supply must be positive")
    return cin_ff * 1e-15, t_ps * 1e-12, v


def kit_figures(prof, d):
    """Steps 1 and 2: c_g (F per um) and j (A per um)."""
    cin, t, v = profile_figures(prof)
    wn, wp = d["inv_wn_um"], d["inv_wp_um"]
    cg = cin / (wn + wp)
    j = 4.0 * cin * (v / 2.0) / (t * wn)
    return {"cin": cin, "t_chain": t, "v": v, "cg": cg, "j": j}


def own_tau(k, d, role, extra_f_per_a=0.0):
    """A stage's own time constant (s): its pair's drains on its resistor, gamma c_g dV / (kappa j), and any other
    capacitance on its output that grows with its current (extra_f_per_a, F per A of the stage's current), times
    dV. The multiplexer's pair is its data pairs, all of them in extra_f_per_a."""
    dv = d["dv_" + role]
    own = 0.0 if role == "mux" else d["gamma"] * k["cg"] * dv / (d["kappa_" + role] * k["j"])
    return own + dv * extra_f_per_a


def cml_stage(k, d, role, load_f, extra_f_per_a=0.0, kappa=None):
    """Step 5 for one stage: R, I and the pair's width from its swing, its time constant and its load (the pair's
    density kappa_<role>, or kappa_<kappa> where the pair is another role's: the multiplexer's data pairs)."""
    dv = d["dv_" + role]
    kap = d["kappa_" + (kappa or role)] * k["j"]      # A per um
    tau = d["theta_" + role] * d["ui_top_ps"] * 1e-12
    own = own_tau(k, d, role, extra_f_per_a)
    if tau <= own * 1.05:
        raise SizingError("stage %s: the time constant %.3g ps is not above its own drains' %.3g ps: no size meets it"
                          % (role, tau * 1e12, own * 1e12))
    r = (tau - own) / load_f
    i = dv / r
    return {"ma": i * 1e3, "ohm": r, "pair_um": i / kap, "tau_ps": tau * 1e12, "load_ff": load_f * 1e15}


def shares(d):
    """Step 4: the driver's segment currents (mA) and its whole current."""
    z = 1.0 / (1.0 / d["back_ohm"] + 1.0 / d["far_ohm"])  # a side's load for the differential: 25 ohm
    i_tot = d["swing_mv_pp"] * 1e-3 / (2.0 * z)
    p_lo = (1.0 - 10 ** (-d["level_low_db"] / 20.0)) / 2.0
    p_hi = (1.0 - 10 ** (-d["level_high_db"] / 20.0)) / 2.0
    c_ma, b_ma = p_lo * i_tot * 1e3, (p_hi - p_lo) * i_tot * 1e3
    return i_tot * 1e3 - b_ma - c_ma, b_ma, c_ma


def loads(k, d, s):
    """Each stage's load (F) and its other own capacitance (F per A) in the table s: the gates it drives at c_g a
    micrometre. Used by size() as it goes and by taus() on a whole table."""
    cg, j = k["cg"], k["j"]
    o = s["out"]
    total = o["a_ma"] + o["b_ma"] + o["c_ma"]
    f = (o["b_ma"] + o["c_ma"]) / total
    out = {}
    chain = s["chain_main"]
    n = len(chain)
    # the last predriver drives the bit's segments' pairs (A, Bm, Cm: the whole current's worth), one gate of each
    # pair on each output; each earlier one the next one's pair
    out["p%d" % n] = (cg * total * o["pair_um_per_ma"], 0.0)
    for i in range(n - 1):
        out["p%d" % (i + 1)] = (cg * chain[i + 1]["pair_um"], 0.0)
    # the multiplexer drives the first predriver's pair; its own capacitance a side is four data pairs' drains and
    # four neutralising capacitors, each in proportion to the data pairs' width, which is in proportion to its current
    per_a = 4.0 * (d["gamma"] * cg + d["mux_neut_f_per_um"]) / (d["kappa_data"] * j)
    out["mux"] = (cg * chain[0]["pair_um"], per_a)
    # each clock buffer output drives one switch of each multiplexer (the bit's and the bit before's, f times as
    # wide); the comparator drives the clock buffer's pair
    out["clk"] = (cg * s["mux"]["top_um"] * (1.0 + f), 0.0)
    out["comp"] = (cg * s["clkbuf"]["pair_um"], 0.0)
    return out


def size(prof, d):
    """The table of sizes txstage.build takes, worked out from the profile prof and data.json's figures d. A
    profile of another kit than data.json's is refused: the kit's own figures there (its inverter's widths, its
    drains' capacitance) are that kit's."""
    if prof.kit != d.get("_kit"):
        raise SizingError("the profile is of the kit %r; data.json's kit figures are %r's" % (prof.kit, d.get("_kit")))
    k = kit_figures(prof, d)
    j, cg, v = k["j"], k["cg"], k["v"]

    def um(amps, kappa):
        return amps / (kappa * j)                         # a width in um for a current at a density

    s = {"l_um": d["l_min_um"], "l_tail_um": d["l_tail_um"], "logic_um": d["inv_wn_um"],
         "logic_p_over_n": d["inv_wp_um"] / d["inv_wn_um"], "_method": k}
    s["tail_um_per_ma"] = um(1e-3, d["kappa_tail"])       # step 6's density for every tail (um per mA)
    a_ma, b_ma, c_ma = shares(d)                           # step 4
    s["out"] = {"pair_um_per_ma": um(1e-3, d["kappa_out"]), "tail_um_per_ma": s["tail_um_per_ma"],
                "a_ma": a_ma, "b_ma": b_ma, "c_ma": c_ma, "back_ohm": d["back_ohm"]}
    # step 5, from the driver back
    n = int(d["chain_stages"])
    missing = [x % (i + 1) for i in range(max(n, 1)) for x in ("dv_p%d", "kappa_p%d", "theta_p%d") if x % (i + 1) not in d]
    if n < 1 or missing:
        raise SizingError("chain_stages is %d; data.json must hold dV, kappa and theta for each predriver (missing: %s)"
                          % (n, ", ".join(missing) or "none"))
    s["chain_main"] = [None] * n
    load = cg * (a_ma + b_ma + c_ma) * s["out"]["pair_um_per_ma"]
    for i in reversed(range(n)):
        s["chain_main"][i] = cml_stage(k, d, "p%d" % (i + 1), load)
        load = cg * s["chain_main"][i]["pair_um"]
    per_a = 4.0 * (d["gamma"] * cg + d["mux_neut_f_per_um"]) / (d["kappa_data"] * j)
    mx = cml_stage(k, d, "mux", load, extra_f_per_a=per_a, kappa="data")
    i_mux = mx["ma"] * 1e-3
    data_um = um(i_mux, d["kappa_data"])
    s["mux"] = {"ma": mx["ma"], "ohm": mx["ohm"], "bottom_um": um(i_mux, d["kappa_switch"]),
                "top_um": um(i_mux, d["kappa_switch"]), "data_um": data_um,
                "tail_um_per_ma": um(1e-3, d["kappa_mux_tail"]), "neut_f": d["mux_neut_f_per_um"] * data_um,
                "tau_ps": mx["tau_ps"], "load_ff": mx["load_ff"]}
    f = (b_ma + c_ma) / (a_ma + b_ma + c_ma)
    s["clkbuf"] = cml_stage(k, d, "clk", cg * s["mux"]["top_um"] * (1.0 + f))
    s["comp"] = cml_stage(k, d, "comp", cg * s["clkbuf"]["pair_um"])
    # step 7: the clock's divider, a_k = share ck_k + (1 - share) vdd, its two resistors in parallel R_par set by
    # the comparator's input time constant on one of its gates
    r_par = d["tau_in_ps"] * 1e-12 / (cg * s["comp"]["pair_um"])
    share = d["divider_share"]
    series = r_par / share                                # series || shunt = series x share
    s["vref"] = {"series_ohm": series, "shunt_ohm": series * share / (1.0 - share)}
    # the data buffers: CMOS inverters whose second stage drives the multiplexers' data gates (the bit's and the
    # bit before's) at fan-out data_fanout, n and p in the ratio data_p_over_n; their own supply a low-pass
    w_load = data_um * (1.0 + f)
    wn = w_load / (d["data_fanout"] * (1.0 + d["data_p_over_n"]))
    s["data_buf"] = {"n_um": wn, "p_um": wn * d["data_p_over_n"]}
    s["data_rail"] = {"ohm": d["data_rail_ohm"], "hold_f": d["data_rail_pf"] * 1e-12}
    # step 6: the bias
    i_ref = d["i_ref_ma"] * 1e-3
    s["bias"] = {"ohm": (v - d["v_nb"]) / i_ref, "diode_um": i_ref / (d["kappa_tail"] * j * d["rho"]),
                 "filter_ohm": d["bias_filter_ohm"], "hold_f": d["bias_hold_pf"] * 1e-12}
    check(s)
    return s


def taus(prof, d, s):
    """Each stage's time constant (ps) in the table s by step 5's own sums, R x load + own: what theta x UI must be
    for size() to give s back. design/fit.py reads data.json's thetas off the design's table with it."""
    k = kit_figures(prof, d)
    out = {}
    stages = {"comp": s["comp"], "clk": s["clkbuf"], "mux": s["mux"]}
    for i, st in enumerate(s["chain_main"]):
        stages["p%d" % (i + 1)] = st
    for role, (load, per_a) in loads(k, d, s).items():
        st = stages[role]
        out[role] = 1e12 * (st["ohm"] * load + own_tau(k, d, role, per_a))
    return out


def widths(s):
    """Every transistor width txstage.build writes for the table s, by name (um): the bit's path, the bit before's
    (the bit's times f), the driver's segments, the clocks, the data buffers, the bias and the static logic."""
    o = s["out"]
    f = (o["b_ma"] + o["c_ma"]) / (o["a_ma"] + o["b_ma"] + o["c_ma"])
    m = s["mux"]
    out = [("bias diode", s["bias"]["diode_um"])]
    for name in ("comp", "clkbuf"):
        out += [(name + " pair", s[name]["pair_um"]), (name + " tail", s[name]["ma"] * s["tail_um_per_ma"])]
    db = s["data_buf"]
    out += [("data buffer n", db["n_um"]), ("data buffer p", db["p_um"]),
            ("data buffer half n", db["n_um"] / 2.0), ("data buffer half p", db["p_um"] / 2.0)]
    for path, x in (("bit", 1.0), ("bit before", f)):
        out += [("%s's multiplexer %s" % (path, k), x * m[k]) for k in ("bottom_um", "top_um", "data_um")]
        out.append(("%s's multiplexer tail" % path, x * m["ma"] * m.get("tail_um_per_ma", s["tail_um_per_ma"])))
        for i, st in enumerate(s["chain_main"]):
            out += [("%s's predriver %d pair" % (path, i + 1), x * st["pair_um"]),
                    ("%s's predriver %d tail" % (path, i + 1), x * st["ma"] * s["tail_um_per_ma"])]
    for seg in ("a", "b", "c"):
        out += [("driver %s pair" % seg, o[seg + "_ma"] * o["pair_um_per_ma"]),
                ("driver %s tail" % seg, o[seg + "_ma"] * o["tail_um_per_ma"])]
    out += [("logic n", s["logic_um"]), ("logic p", s["logic_um"] * s.get("logic_p_over_n", 3.0))]
    return out


def resistors(s):
    """Every resistor txstage.build writes for the table s, by name (ohm)."""
    o = s["out"]
    f = (o["b_ma"] + o["c_ma"]) / (o["a_ma"] + o["b_ma"] + o["c_ma"])
    out = [(name, s[name]["ohm"]) for name in ("comp", "clkbuf", "mux")]
    for i, st in enumerate(s["chain_main"]):
        out += [("predriver %d" % (i + 1), st["ohm"]), ("the bit before's predriver %d" % (i + 1), st["ohm"] / f)]
    out += [("the bit before's multiplexer", s["mux"]["ohm"] / f),
            ("divider's series", s["vref"]["series_ohm"]), ("divider's shunt", s["vref"]["shunt_ohm"]),
            ("vref's shunt (the four dividers' shunts in one)", s["vref"]["shunt_ohm"] / 4.0),
            ("bias", s["bias"]["ohm"]), ("bias low-pass", s["bias"]["filter_ohm"]),
            ("data supply's low-pass", s["data_rail"]["ohm"]), ("the back termination", o["back_ohm"])]
    return out


def lengths(s):
    """Every transistor length txstage.build writes (um): the stage's and the tails'."""
    return [("l_um", s["l_um"]), ("l_tail_um", s["l_tail_um"])]


def capacitors(s):
    """Every capacitor txstage.build writes, by name (F), and whether it is written as equal parts of at most
    10 pF (txstage.Net.caps) or as one."""
    o = s["out"]
    f = (o["b_ma"] + o["c_ma"]) / (o["a_ma"] + o["b_ma"] + o["c_ma"])
    return [("the bit's neutralising capacitor", s["mux"]["neut_f"], False),
            ("the bit before's neutralising capacitor", f * s["mux"]["neut_f"], False),
            ("the bias's hold", s["bias"]["hold_f"], True), ("the data supply's hold", s["data_rail"]["hold_f"], True)]


def check(s):
    """Refuse a table whose figures leave the ranges the netlist must hold: every resistor (1 ohm to 1 Mohm),
    transistor width (0.15 um or more; wider than 1 mm is written as parts), length (0.13 to 10 um) and capacitor
    (0.01 fF to 10 pF; a hold as parts of at most 10 pF) txstage.build writes for it: resistors(), widths(),
    lengths() and capacitors() list them (Sizing.test_check_lists_every_element_written holds each list to the
    netlist written, on a table where every element has a value of its own). A figure that is not finite is
    refused too. The writer refuses the same ranges again as it writes (txstage.Net)."""
    for name, x in resistors(s):
        if not (1.0 <= x <= 1e6):
            raise SizingError("%s: %r ohm is outside 1 ohm to 1 Mohm" % (name, x))
    for name, x in widths(s):
        if not (math.isfinite(x) and x >= 0.15):
            raise SizingError("%s: a width of %r um is not the kit's 0.15 um or more" % (name, x))
    for name, x in lengths(s):
        if not 0.13 <= x <= 10.0:
            raise SizingError("%s: %r um is outside the kit's 0.13 to 10 um" % (name, x))
    for name, c, parts in capacitors(s):
        if not (math.isfinite(c) and 0.01e-15 <= c and (parts or c <= 10e-12)):
            bounds = "0.01 fF and up (a hold, written as parts of at most 10 pF)" if parts else "0.01 fF to 10 pF"
            raise SizingError("%s: %r F is outside %s" % (name, c, bounds))


def summary(s):
    k = s["_method"]
    return ("c_g %.4g fF/um, j %.4g uA/um, driver %.2f mA, predrivers %s mA, multiplexer %.2f mA"
            % (k["cg"] * 1e15, k["j"] * 1e6, s["out"]["a_ma"] + s["out"]["b_ma"] + s["out"]["c_ma"],
               " ".join("%.2f" % st["ma"] for st in s["chain_main"]), s["mux"]["ma"]))
