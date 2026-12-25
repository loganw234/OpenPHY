"""Exploration stages (CR1's design search, not the generator): a resistor-loaded current-mode stage in a few
variants, written as gate F1's screen takes them. Sizes in micrometres here; the kit's units on the way out."""

MODELS = {
    "ihp-sg13g2": {"nmos": "sg13_lv_nmos", "pmos": "sg13_lv_pmos", "rppd": "rppd", "rhigh": "rhigh", "rsil": "rsil",
                   "unit": "u", "fingers": "ng"},
    "sky130A": {"nmos": "sky130_fd_pr__nfet_01v8", "pmos": "sky130_fd_pr__pfet_01v8",
                "nlvt": "sky130_fd_pr__nfet_01v8_lvt", "plvt": "sky130_fd_pr__pfet_01v8_lvt",
                "rhigh": "sky130_fd_pr__res_high_po_0p35", "unit": "", "fingers": "nf"},
}


def fmt(x):
    return ("%.6g" % x)


def dev(kit, name, kind, nodes, w, l, parts=1, b=None, ng=1):
    m = MODELS[kit]
    out = []
    for i in range(parts):
        if kind in ("nmos", "pmos", "nlvt", "plvt"):
            out.append("%s_%d %s %s w=%s%s l=%s%s %s=%d" % (name, i, " ".join(nodes), m[kind], fmt(w / parts), m["unit"],
                                                            fmt(l), m["unit"], m["fingers"], ng))
        else:
            # a resistor: parts in parallel, each the whole length and w/parts wide
            extra = "" if b is None else " b=%d" % b
            out.append("%s_%d %s %s w=%s%s l=%s%s%s" % (name, i, " ".join(nodes), m[kind], fmt(w / parts), m["unit"],
                                                         fmt(l), m["unit"], extra))
    return out


def stage(kit, p):
    """p: a dict of the variant's sizes (um). Variants (p['bias']):
      'tail_vctl'   tail gate on vctl; loads R (+ PMOS with gate at p['pgate'] in {'vss','vctl'} if wpl > 0)
      'tail_vdd'    tail gate on vdd
      'none'        no tail: the pair's sources on vss (a common-mode latch is possible)
      'rtail'       a resistor tail (p['rtw'], p['rtl'])
      'mirror_p'    tail gate on vbn, made by a PMOS (gate vctl) into a diode NMOS: current falls as vctl rises
      'latch'       main tail on vctl, a cross-coupled pair on a tail mirrored from vbn as in mirror_p
    """
    parts = p.get("parts", 1)
    L = p.get("l", 0.13)
    ng = p.get("ng", 1)
    nk = p.get("nkind", "nmos")
    lines = [".subckt ring_stage inp inn outp outn vdd vss vctl"]
    lines += dev(kit, "XM1", nk, ["outn", "inp", "tail", "vss"], p["wpair"], p.get("lpair", L), parts, ng=ng)
    lines += dev(kit, "XM2", nk, ["outp", "inn", "tail", "vss"], p["wpair"], p.get("lpair", L), parts, ng=ng)
    bias = p["bias"]
    if bias == "none":
        lines[1:] = [x.replace(" tail vss ", " vss vss ") for x in lines[1:]]
    elif bias == "rtail":
        lines += dev(kit, "XRT", p.get("rkind", "rppd"), ["tail", "vss", "vss"], p["rtw"], p["rtl"], p.get("rparts", parts))
    else:
        tg = {"tail_vctl": "vctl", "tail_vdd": "vdd", "mirror_p": "vbn", "latch": "vctl", "latchv": "vdd"}[bias]
        lines += dev(kit, "XM3", nk, ["tail", tg, "vss", "vss"], p["wtail"], p.get("ltail", L), parts, ng=p.get("ng_tail", ng))
    rk = p.get("rkind", "rppd")
    if p.get("rw", 0) > 0:
        lines += dev(kit, "XR1", rk, ["vdd", "outp", "vss"], p["rw"], p["rl"], p.get("rparts", parts), p.get("rb"))
        lines += dev(kit, "XR2", rk, ["vdd", "outn", "vss"], p["rw"], p["rl"], p.get("rparts", parts), p.get("rb"))
    if p.get("wpl", 0) > 0:
        g = p.get("pgate", "vctl")
        pk = p.get("pkind", "pmos")
        lines += dev(kit, "XP1", pk, ["outp", g, "vdd", "vdd"], p["wpl"], p.get("lpl", L), parts, ng=p.get("ng_pl", ng))
        lines += dev(kit, "XP2", pk, ["outn", g, "vdd", "vdd"], p["wpl"], p.get("lpl", L), parts, ng=p.get("ng_pl", ng))
    if p.get("wpx", 0) > 0:
        # a cross-coupled PMOS pair across the outputs (negative resistance for the difference, a diode for the mean)
        lines += dev(kit, "XQ1", "pmos", ["outp", "outn", "vdd", "vdd"], p["wpx"], L, parts, ng=ng)
        lines += dev(kit, "XQ2", "pmos", ["outn", "outp", "vdd", "vdd"], p["wpx"], L, parts, ng=ng)
    if bias in ("mirror_p", "latch"):
        lines += dev(kit, "XB1", "pmos", ["vbn", "vctl", "vdd", "vdd"], p["wbp"], p.get("lbp", L), parts)
        lines += dev(kit, "XB2", nk, ["vbn", "vbn", "vss", "vss"], p["wbn"], p.get("lbn", L), parts)
    if bias in ("latch", "latchv"):
        lg = "vbn" if bias == "latch" else "vctl"
        lines += dev(kit, "XL1", nk, ["outn", "outp", "ltail", "vss"], p["wlat"], p.get("llat", L), parts, ng=p.get("ng_lat", ng))
        lines += dev(kit, "XL2", nk, ["outp", "outn", "ltail", "vss"], p["wlat"], p.get("llat", L), parts, ng=p.get("ng_lat", ng))
        lines += dev(kit, "XL3", nk, ["ltail", lg, "vss", "vss"], p["wltail"], p.get("lltail", L), parts, ng=p.get("ng_lat", ng))
    lines.append(".ends")
    return "\n".join(lines) + "\n"
