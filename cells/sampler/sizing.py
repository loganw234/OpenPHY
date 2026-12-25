"""The sampler's sizes from the profile, by a method (parcel F2, CS1).

Every width comes from three things and nothing else: the profile (its slow corner's chain delay), the kit's own
figures that the profile does not hold (figures.json "kit", each with its file and line in the kit), and the
design figures (figures.json "design", each with the run that chose it). The pass lines come from
spec/targets.json. README.md gives each step with its reason; the step numbers below are the README's.

Before step 1 the profile is held to the kit figures.json was read from: its kit's name, its reference inverter's
cell and the models of that cell's two transistors (the profile's devices inverter_nmos and inverter_pmos) must be
figures.json's, or the profile is refused (ValueError). Nothing else of the profile is compared.

Step 1. The delay unit: tau = the profile's chain_delay_ps at the slow corner (gate A's chain of the reference
        inverter, each stage driving four of itself), as the gate's README asks.
Step 2. The load: each output drives four reference inverters (the gate's load, sg13g2_inv_1, its two
        transistors as the kit's cell netlist gives them). A sampler whose output drivers are S reference
        inverters drives a fan-out of 4 / S.
Step 3. The family's resolve time, slowest case at the slow corner on the smallest judged input, in units of tau:
        t(S) = tau (a + b 4 / S). a is the part that does not depend on the sampler's size (every node inside it
        is loaded by the sampler's own devices, which scale with S, to the kit's grid, over the fit's range S_min
        to S_max; below it, from S 1.96 down, the n keepers sit at the kit's least width whatever S is); b is the
        part per unit of the output's fan-out. Both are design figures, fitted to design runs of the family
        (figures.json). The method aims at t* = T (1 - margin), T the resolve line, so 4 / S = (t* / tau - a) / b.
        When that asks S_max or more, S is S_max and the method says the line is out of its reach on this profile.
        When it asks less than S_min, the least S the fit covered, the profile is refused (ValueError): a and b are
        not known there.
Step 4. The output drivers: the pull-up is S times the reference inverter's p width, the pull-down S times its n
        width.
Step 5. Every other device but the input pair is a design ratio times S times the reference inverter's n or p
        width (its own kind's), each ratio chosen by a design run (figures.json).
Step 6. The input pair: the larger of its scaled width (step 5) and the width the offset line asks: the pair's
        own threshold mismatch, sqrt(2) A_vt / sqrt(W L), held to offset_share of the line's sigma, where the
        line's sigma is the line over three times the gate's 95 percent bound factor for 40 instances and a margin.
        It is aimed at the gate's check 3, its 40 instances and its 95 percent bound (chi_bound's defaults). It
        counts the threshold's mismatch (the kit's delvto) only, not the kit's other draws (factuo, w and l).
Step 7. Lengths are the kit's minimum; widths are rounded up to the kit's grid and to at least its minimum width;
        a width above finger_um is written in equal fingers, each on the grid.
"""
import math

GRID_DIGITS = 6

STEP5 = (("tail", "n"), ("input", "n"), ("latch_n", "n"), ("latch_p", "p"), ("reset_out", "p"), ("reset_mid", "p"),
         ("inv_n", "n"), ("inv_p", "p"), ("keep_n", "n"), ("keep_p", "p"))


def models(fig):
    return {"n": fig["kit"]["models"]["n"]["value"], "p": fig["kit"]["models"]["p"]["value"]}


def on_grid(w_um, grid_um, wmin_um):
    """A width rounded up to the grid, and at least the minimum width."""
    n = math.ceil(round(w_um / grid_um, GRID_DIGITS))
    return max(round(n * grid_um, GRID_DIGITS), wmin_um)


def chi_bound(n=40, z=-1.6449):
    """sqrt((n - 1) / chi2_lower): the factor by which a 95 percent upper bound of sigma from n samples exceeds the
    sample sigma (Wilson and Hilferty's approximation of chi-squared's lower percentile). The defaults are the
    gate's check 3: its 40 instances, and z the standard normal's 5 percent quantile for its 95 percent bound."""
    dof = n - 1
    h = 2.0 / (9.0 * dof)
    chi = dof * (1.0 - h + z * math.sqrt(h)) ** 3
    return math.sqrt(dof / chi)


def design_value(d, key):
    v = d[key]
    return float(v["value"] if isinstance(v, dict) else v)


def scale(tau, T, d):
    """Step 3: (S, expected slowest resolve in ps, reached, text); ValueError when S would be below S_min, or when
    tau is not a positive finite number."""
    if not (math.isfinite(tau) and tau > 0.0):
        raise ValueError("step 3: tau %r ps is not a positive finite number" % (tau,))
    a, b, m, smax, smin = (design_value(d, k) for k in ("t_self_tau", "t_load_tau", "margin", "s_max", "s_min"))
    target = T * (1.0 - m)
    room = target / tau - a
    if room <= 4.0 * b / smax:
        S = smax
        expect = tau * (a + b * 4.0 / S)
        return S, expect, False, ("3: t* = %.4g x (1 - %.3g) = %.4g ps; t*/tau - a = %.4g / %.4g - %.4g = %.4g, which asks S_max "
                                  "%.3g or more: S = S_max, expected %.4g ps (the line is out of the method's reach on "
                                  "this profile)" % (T, m, target, target, tau, a, room, smax, expect))
    S = 4.0 * b / room
    if S < smin:
        raise ValueError("step 3: S = %.6g reference inverters, below S_min %.3g, the least S the fit covered: the "
                         "method's figures are not known there, so this profile is refused" % (S, smin))
    return S, tau * (a + b * 4.0 / S), True, ("3: t* = %.4g x (1 - %.3g) = %.4g ps; S = 4 b / (t*/tau - a) = 4 x %.4g / (%.4g / "
                                              "%.4g - %.4g) = %.4g reference inverters" % (T, m, target, b, target, tau, a, S))


def sizes(prof, fig, targets, design=None, force_scale=None):
    """{size key: {"w_um", "l_um", "ng"}, "_cm_range": (lo, hi), "_steps": [text, ...], "_scale": S,
    "_expect_ps": the method's expected slowest resolve, "_reach": bool}. force_scale (design runs only) takes S
    as given in place of step 3."""
    d = dict(fig["design"])
    d.update(design or {})
    kit = fig["kit"]
    if prof.kit != kit["kit"]["value"]:
        raise ValueError("figures.json holds the figures of %s; the profile is of %s" % (kit["kit"]["value"], prof.kit))
    # the profile's reference inverter and its two models against figures.json's (spec/profile.py has no accessor
    # for the reference inverter, so its data is read)
    cell = prof.data.get("reference_inverter", {}).get("cell")
    if cell != kit["reference_inverter"]["cell"]["value"]:
        raise ValueError("figures.json's reference inverter is %s; the profile's is %s"
                         % (kit["reference_inverter"]["cell"]["value"], cell))
    for kind, dev in (("n", "inverter_nmos"), ("p", "inverter_pmos")):
        model = prof.device(dev).get("model")
        if model != kit["models"][kind]["value"]:
            raise ValueError("figures.json's %s model is %s; the profile's %s is %s"
                             % (kind, kit["models"][kind]["value"], dev, model))
    lmin, wmin, grid = kit["min_l_um"]["value"], kit["min_w_um"]["value"], kit["grid_um"]["value"]
    ri = kit["reference_inverter"]
    wn0, wp0 = ri["n_w_um"]["value"], ri["p_w_um"]["value"]
    L = targets["pass_lines"]["F2"]
    T = L["resolve_within_ps"]
    steps = []
    # Step 1
    tau = prof.chain_delay_ps("slow").value()
    steps.append("1: tau = chain_delay_ps.slow = %.4g ps" % tau)
    # Step 3
    if force_scale is None:
        S, expect, reach, text = scale(tau, T, d)
    else:
        S = float(force_scale)
        expect = tau * (design_value(d, "t_self_tau") + design_value(d, "t_load_tau") * 4.0 / S)
        reach, text = True, "3: S = %.4g, given (a design run)" % S
    steps.append(text)
    # Step 4
    w = {"drive_p": S * wp0, "drive_n": S * wn0}
    steps.append("4: pull-up %.4g um, pull-down %.4g um" % (w["drive_p"], w["drive_n"]))
    # Step 5
    for key, kind in STEP5:
        w[key] = design_value(d, "r_" + key) * S * (wn0 if kind == "n" else wp0)
    # Step 6
    avt = kit["avt_n_mv_um"]["value"]
    line = L["offset_three_sigma_inside_mv"]
    sigma_line = line / (3.0 * chi_bound() * design_value(d, "offset_margin"))
    sigma_pair = sigma_line * math.sqrt(design_value(d, "offset_share"))
    w_off = 2.0 * avt ** 2 / (sigma_pair ** 2 * lmin)
    steps.append("6: sigma for the line %.4g mV; the pair's share %.4g mV; the width it asks %.4g um; scaled %.4g um"
                 % (sigma_line, sigma_pair, w_off, w["input"]))
    w["input"] = max(w["input"], w_off)
    # Step 7
    fu = design_value(d, "finger_um")
    out = {}
    for key, x in w.items():
        wg = on_grid(x, grid, wmin)
        n = 1
        while wg / n > fu * (1.0 + 1e-9):
            n += 1
        # each finger on the grid and at least the minimum width: the whole width is ng equal fingers
        wf = on_grid(wg / n, grid, wmin)
        out[key] = {"w_um": round(wf * n, GRID_DIGITS), "l_um": lmin, "ng": n}
    out["_cm_range"] = (design_value(d, "cm_lo"), design_value(d, "cm_hi"))
    out["_steps"] = steps
    out["_scale"] = S
    out["_expect_ps"] = expect
    out["_reach"] = reach
    return out
