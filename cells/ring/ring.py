"""The ring's stage, sized from the profile's gate delay (parcel F1's method; cells/ring/README.md says why).

No simulator here: plain arithmetic on the profile and on the figures of cells/ring/figures.json, then text.

The stage (one subcircuit `ring_stage`, used for all four stages):
  M1, M2  the NMOS pair, inp and inn to outn and outp, sources on `tail`;
  M3      the tail, an NMOS with its gate on vdd;
  R1, R2  resistors from vdd to outp and outn;
  P1, P2  PMOS beside the resistors, gates on vctl: on at vctl = 0 (the load lowest, the ring fastest), off from
          about vdd - |Vtp| up;
  L1, L2  a cross-coupled NMOS pair across the outputs, sources on `ltail`;
  L3      its tail, an NMOS with its gate on vctl: off below about Vtn, then its current slows the ring.
So the frequency falls as vctl rises, the PMOS acting on the low part of the control and the latch on the high part.

The method (each step below is a line of `size`; README.md, "The method", gives the same with the reasons):
  rho   = 2 V_g / tau_g            the reference inverter's current per farad of its own input: in one gate delay
                                   tau_g it moves four of its inputs (4 C_inv) through half its supply V_g
  C_in  = c_in W_pair              one stage input
  I_t   = kappa rho C_in           the tail current, kappa the stage's current per farad of input against rho
  R_top = 2 A / (gm_over_i I_t)    the load at the top of the control: a gain A = gm R_top, gm = gm_over_i I_t / 2
  t_s   = (pi/4) (4 + gamma) C_in R_top
                                   four single-pole stages oscillate where each turns 45 degrees: w R C = 1, and a
                                   period is 2 pi R C, eight stage delays; the node holds the gate's four stage
                                   inputs and the stage's own gamma C_in
  f     = 1000 / (8 t_s)           the prediction, GHz from ps
  R     = R_top / (1 - phi)        the resistor; the PMOS carries the rest of the conductance at the top
  W_p   = phi / (R_top g_p rho)    the PMOS width that carries it, g_p its conductance a um per unit of rho
  l_R   = (R w_R - r_end) / r_sq   the resistor's length at width w_R = rw_per_um W_pair
Every other width is a fixed ratio of W_pair; lengths are the kit's shortest.
"""
import math

# the netlist screen's characters (gate F1's README, "What a stage netlist may hold"): this module writes only these
ALLOWED = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 _.=+-*\n")


class RingError(Exception):
    """What the generator cannot do, by name."""


def need(table, key, where):
    if not isinstance(table, dict) or key not in table:
        raise RingError("%s: no '%s'" % (where, key))
    return table[key]


def number(table, key, where, positive=True):
    v = need(table, key, where)
    if isinstance(v, dict):
        v = need(v, "value", "%s.%s" % (where, key))
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or (positive and not v > 0):
        raise RingError("%s.%s: %r is not a %snumber" % (where, key, v, "positive " if positive else ""))
    return float(v)


def whole(table, key, where):
    """A count (instances, fingers): a whole number of at least 1, never cut to one."""
    v = number(table, key, where)
    if v != int(v):
        raise RingError("%s.%s: %r is not a whole number" % (where, key, v))
    return int(v)


def kit_figures(figures, kit):
    kits = need(figures, "kits", "figures.json")
    if kit not in kits:
        raise RingError("kit '%s' is not one this generator can size: figures.json holds figures for %s only"
                        % (kit, ", ".join(sorted(kits))))
    return kits[kit]


def supply_figures(kf, kit, v_ring):
    """The measured figures at the ring's supply: the entry whose supply is within 1 mV of v_ring, or a refusal."""
    table = need(kf, "at_supply", "figures.json kits.%s" % kit)
    for key, entry in table.items():
        if abs(number(entry, "supply_v", "figures.json kits.%s.at_supply.%s" % (kit, key)) - v_ring) <= 1e-3:
            return key, entry
    raise RingError("kit '%s': no figures at a ring supply of %.4g V (figures.json measures it at %s V), so a ring on "
                    "this supply cannot be sized" % (kit, v_ring, ", ".join("%.4g" % number(e, "supply_v", key) for key, e in sorted(table.items()))))


def size(profile, figures, v_ring):
    """The stage's sizes and the prediction at ring supply v_ring (the option's slow-corner supply).
    profile: spec.profile.Profile. Returns a dict: sizes in micrometres, the steps' values, the prediction."""
    kit = profile.kit
    kf = kit_figures(figures, kit)
    key, sf = supply_figures(kf, kit, v_ring)
    where = "figures.json kits.%s" % kit
    wh_s = "%s.at_supply.%s" % (where, key)
    d = need(kf, "design", where)
    wd = where + ".design"
    try:
        tau_g = profile.gate_delay_ps("slow").value() * 1e-12        # s
        v_g = float(profile.corner("slow")["supply_v"])              # V
        nmos = profile.device("inverter_nmos")["model"]
        pmos = profile.device("inverter_pmos")["model"]
    except Exception as exc:                                         # spec.profile.ProfileError, KeyError
        raise RingError("the profile does not give what the method needs: %s" % exc)
    # the measured figures hold for the models they were measured on, and for no other
    on = need(kf, "measured_on", where)
    for role, model in (("inverter_nmos", nmos), ("inverter_pmos", pmos)):
        if model != need(on, role, where + ".measured_on"):
            raise RingError("kit '%s': the profile's %s is '%s', but the figures of figures.json were measured on '%s', "
                            "so this generator cannot size a stage of it" % (kit, role, model, on[role]))
    if not (math.isfinite(tau_g) and tau_g > 0 and math.isfinite(v_g) and v_g > 0):
        raise RingError("the profile's slow gate delay (%r s) or slow supply (%r V) is not a positive number" % (tau_g, v_g))
    w_pair = number(d, "w_pair_um", wd)
    c_in = number(sf, "c_in_ff_per_um", wh_s) * 1e-15 * w_pair       # F
    kappa = number(sf, "kappa", wh_s)
    gm_over_i = number(sf, "gm_over_i_per_v", wh_s)
    gamma = number(sf, "gamma", wh_s)
    g_p_over_rho = number(sf, "g_p_over_rho_ff_per_v_um", wh_s) * 1e-15  # F/(V um)
    gain = number(d, "gain_top", wd)
    phi = number(d, "pmos_share_top", wd)
    if not phi < 1:
        raise RingError("%s.pmos_share_top: %g is not below 1" % (wd, phi))
    rho = 2.0 * v_g / tau_g                                          # A/F
    i_t = kappa * rho * c_in                                         # A
    r_top = 2.0 * gain / (gm_over_i * i_t)                           # ohm
    t_s = (math.pi / 4.0) * (4.0 + gamma) * c_in * r_top             # s
    f_ghz = 1000.0 / (8.0 * t_s * 1e12)
    r_load = r_top / (1.0 - phi)                                     # ohm
    w_p = phi / (r_top * g_p_over_rho * rho)                         # um
    res = need(kf, "resistor", where)
    wr = where + ".resistor"
    r_sq = number(res, "r_sq_ohm", wr)
    r_end = number(res, "r_end_ohm_um", wr, positive=False)
    w_r = number(d, "rw_per_um", wd) * w_pair
    if "w_fixed_um" in res:
        # a resistor of one width (sky130A's res_high_po_0p35): as many in parallel as make up w_r
        w_fix = number(res, "w_fixed_um", wr)
        r_parts = max(1, int(round(w_r / w_fix)))
        w_r = r_parts * w_fix
    else:
        r_parts = whole(d, "resistor_instances", wd)
    l_r = (r_load * w_r - r_end) / r_sq
    l_min_r = number(res, "l_min_um", wr)
    if l_r < l_min_r:
        raise RingError("kit '%s' at %.4g V: the resistor comes out %.4g um long, below the %.4g um this generator "
                        "allows, so this option cannot be sized" % (kit, v_ring, l_r, l_min_r))
    parts, fingers = whole(d, "instances", wd), whole(d, "fingers", wd)
    w_min = number(need(kf, "mos", where), "w_min_um", where + ".mos")
    widths = {"w_pair": w_pair, "w_tail": number(d, "tail_per_pair", wd) * w_pair, "w_p": w_p,
              "w_lat": number(d, "latch_per_pair", wd) * w_pair, "w_ltail": number(d, "latch_tail_per_pair", wd) * w_pair}
    for name, w in sorted(widths.items(), key=lambda x: (x[1], x[0])):    # the narrowest first
        if w / (parts * fingers) < w_min:
            raise RingError("kit '%s' at %.4g V: %s comes out %.4g um, %.4g um a finger in %d instances of %d fingers, "
                            "below the kit's %.4g um, so this option cannot be sized" % (kit, v_ring, name, w, w / (parts * fingers), parts, fingers, w_min))
    return {
        "kit": kit, "v_ring": v_ring, "nmos": nmos, "pmos": pmos,
        "steps": {"tau_g_ps": tau_g * 1e12, "v_g": v_g, "rho_a_per_pf": rho * 1e-12, "c_in_ff": c_in * 1e15,
                  "i_t_ma": i_t * 1e3, "r_top_ohm": r_top, "t_s_ps": t_s * 1e12, "f_ghz": f_ghz, "r_ohm": r_load},
        "w_pair": widths["w_pair"], "w_tail": widths["w_tail"], "w_lat": widths["w_lat"], "w_ltail": widths["w_ltail"],
        "w_p": w_p, "w_r": w_r, "l_r": l_r,
        "l": number(need(kf, "mos", where), "l_min_um", where + ".mos"),
        "parts": parts, "fingers": fingers, "r_parts": r_parts,
        "stage_delay_ps": t_s * 1e12, "frequency_ghz": f_ghz,
    }


def snap(x, grid=0.005):
    """A size in micrometres to the kit's 5 nm grid, never to zero."""
    return max(grid, round(x / grid) * grid)


def fmt_size(um, unit):
    """A size for the netlist: SG13G2 takes metres (unit 'u': 8 um is 8u), sky130A micrometres (unit '': 8)."""
    s = ("%.4f" % um).rstrip("0").rstrip(".")
    return s + unit


def netlist(sz, kf):
    """The stage's text. Each device is split into sz['parts'] instances (the kit draws mismatch by instance)."""
    m = need(kf, "netlist", "figures.json")
    unit, fing, rmodel = m["unit"], m["fingers"], m["resistor"]
    n = sz["parts"]
    lines = ["* ring stage of parcel F1 - resistor loads with a PMOS beside each - a latch on a tail at vctl",
             "* kit %s - ring supply %.4g V - written by cells.ring.generate" % (sz["kit"], sz["v_ring"]),
             "* predicted stage delay %.4f ps - %.4f GHz" % (sz["stage_delay_ps"], sz["frequency_ghz"]),
             ".subckt ring_stage inp inn outp outn vdd vss vctl"]

    def mos(name, model, d, g, s, b, w_total, parts, fingers):
        w = snap(w_total / parts)
        for i in range(parts):
            lines.append("X%s_%d %s %s %s %s %s w=%s l=%s %s=%d" % (name, i, d, g, s, b, model, fmt_size(w, unit),
                                                                 fmt_size(snap(sz["l"]), unit), fing, fingers))

    def res(name, a, b, parts):
        w = snap(sz["w_r"] / parts)
        for i in range(parts):
            lines.append("X%s_%d %s %s vss %s w=%s l=%s" % (name, i, a, b, rmodel, fmt_size(w, unit),
                                                            fmt_size(snap(sz["l_r"]), unit)))
    f = sz["fingers"]
    mos("M1", sz["nmos"], "outn", "inp", "tail", "vss", sz["w_pair"], n, f)
    mos("M2", sz["nmos"], "outp", "inn", "tail", "vss", sz["w_pair"], n, f)
    mos("M3", sz["nmos"], "tail", "vdd", "vss", "vss", sz["w_tail"], n, f)
    res("R1", "vdd", "outp", sz["r_parts"])
    res("R2", "vdd", "outn", sz["r_parts"])
    mos("P1", sz["pmos"], "outp", "vctl", "vdd", "vdd", sz["w_p"], n, f)
    mos("P2", sz["pmos"], "outn", "vctl", "vdd", "vdd", sz["w_p"], n, f)
    mos("L1", sz["nmos"], "outn", "outp", "ltail", "vss", sz["w_lat"], n, f)
    mos("L2", sz["nmos"], "outp", "outn", "ltail", "vss", sz["w_lat"], n, f)
    mos("L3", sz["nmos"], "ltail", "vctl", "vss", "vss", sz["w_ltail"], n, f)
    lines.append(".ends")
    text = "\n".join(lines) + "\n"
    bad = sorted(set(text) - ALLOWED)
    if bad:
        raise RingError("the stage's text holds characters the gate's screen refuses: %r" % bad)
    return text
