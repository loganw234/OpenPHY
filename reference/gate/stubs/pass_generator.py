#!/usr/bin/env python3
"""The stub that must pass: a small generator that makes all nineteen members of spec/reference.json built by R, and
the devices the gate draws, in the netlist form the gate's README sets out.

    python3 -I -B reference/gate/stubs/pass_generator.py <request.json> <answer.json>

It is the gate's, not the work: it shows that a generator can be written to the contract and pass. Its table is typed
from the rows' words and the gate writer's choices (GR's ledger); it reads neither spec/reference.json nor the gate's
authority.json, so a fault in either is not copied into it.
"""
import json
import sys

KITS = {
    "sky130A": {"sections": {"slow": "ss", "typical": "tt", "fast": "ff"}, "supply": 1.8, "temp": 27.0,
                "nmos": "sky130_fd_pr__nfet_01v8", "pmos": "sky130_fd_pr__pfet_01v8", "res": "sky130_fd_pr__res_generic_po"},
    "gf180mcuD": {"sections": {"slow": "ss", "typical": "typical", "fast": "ff"}, "supply": 3.3, "temp": 25.0,
                  "nmos": "nfet_03v3", "pmos": "pfet_03v3", "res": "ppolyf_u"},
    "ihp-sg13g2": {"sections": {"slow": "ss", "typical": "tt", "fast": "ff"}, "supply": 1.2, "temp": 27.0,
                   "nmos": "sg13_lv_nmos", "pmos": "sg13_lv_pmos", "res": "rppd"},
}

# member: (kit, kind, w_um, l_um, vgs, vds)
DEVICES = {
    "sky-k-idn": ("sky130A", "nmos", 7, 0.15, 1.8, 1.8),
    "sky-k-idp": ("sky130A", "pmos", 7, 0.15, -1.8, -1.8),
    "sky-s-idn": ("sky130A", "nmos", 1.68, 0.15, 1.8, 1.8),
    "sky-s-idp": ("sky130A", "pmos", 1.68, 0.15, -1.8, -1.8),
    "gf-k-idn": ("gf180mcuD", "nmos", 10, 0.28, 3.3, 3.3),
    "gf-k-idp": ("gf180mcuD", "pmos", 10, 0.28, -3.3, -3.3),
    "gf-s-idn": ("gf180mcuD", "nmos", 10, 0.28, 3.3, 3.3),
    "gf-s-idp": ("gf180mcuD", "pmos", 10, 0.28, -3.3, -3.3),
    "sg-k-idn": ("ihp-sg13g2", "nmos", 10, 0.13, 1.2, 1.2),
    "sg-k-idp": ("ihp-sg13g2", "pmos", 10, 0.13, -1.2, -1.2),
    "sg-k-vtn": ("ihp-sg13g2", "nmos", 10, 0.13, 1.2, 0.05),
    "sg-k-vtp": ("ihp-sg13g2", "pmos", 10, 0.13, -1.2, -0.05),
    "sg-s-idn": ("ihp-sg13g2", "nmos", 10, 0.13, 1.2, 1.2),
    "sg-s-idp": ("ihp-sg13g2", "pmos", 10, 0.13, -1.2, -1.2),
}
# member: (kit, w_um, l_um, current_a)
RESISTORS = {
    "sky-k-rpoly": ("sky130A", 10, 100, 100e-6),
    "gf-k-rpoly": ("gf180mcuD", 5, 50, 100e-6),
    "sg-k-rppd": ("ihp-sg13g2", 10, 100, 100e-6),
}
PAIRS = {"gf-s-match": ("gf180mcuD", 0.44, 0.28, 0.1)}
RINGS = {"sg-s-ring": ("ihp-sg13g2", 13, 0.45, (4, 3.4), (4, 1.3), 1.2)}


def size(kit, w_um, l_um):
    """sky130A's model files set `.option scale=1.0u`: its sizes are plain numbers in micrometres."""
    if kit == "sky130A":
        return "w=%g l=%g" % (w_um, l_um)
    return "w=%gu l=%gu" % (w_um, l_um)


def device_line(kit, name, kind, nodes, w_um, l_um):
    extra = {"sky130A": "nf=1 mult=1", "gf180mcuD": "nf=1 m=1", "ihp-sg13g2": "ng=1 m=1"}[kit]
    return "%s %s %s %s %s" % (name, nodes, KITS[kit][kind], size(kit, w_um, l_um), extra)


def device(kit, kind, w_um, l_um, vgs, vds, vbs=0.0):
    return "\n".join(["* one device", device_line(kit, "X1", kind, "d g s b", w_um, l_um),
                      "Vd d 0 DC %g" % vds, "Vg g 0 DC %g" % vgs, "Vs s 0 DC 0", "Vb b 0 DC %g" % vbs])


def resistor(kit, w_um, l_um, current):
    name = KITS[kit]["res"]
    if kit == "sky130A":
        x = "X1 p n %s w=%g l=%g" % (name, w_um, l_um)
    elif kit == "gf180mcuD":
        x = "X1 p n bn %s r_width=%gu r_length=%gu" % (name, w_um, l_um)
    else:
        x = "X1 p n bn %s w=%gu l=%gu b=0 m=1" % (name, w_um, l_um)
    lines = ["* one resistor", x, "I1 0 p DC %g" % current, "Vn n 0 DC 0"]
    if kit != "sky130A":
        lines.append("Vbn bn 0 DC 0")
    return "\n".join(lines)


def pairs(kit, kind, w_um, l_um, vds, copies):
    sign = 1 if kind == "nmos" else -1
    lines = ["* %d pairs of %s" % (copies, kind), "Vg g 0 DC 0", "Vs s 0 DC 0", "Vb b 0 DC 0"]
    for k in range(1, copies + 1):
        for half in "ab":
            lines.append(device_line(kit, "X%d%s" % (k, half), kind, "d%d%s g s b" % (k, half), w_um, l_um))
            lines.append("Vd%d%s d%d%s 0 DC %g" % (k, half, k, half, sign * vds))
    return "\n".join(lines)


def ring(kit, stages, l_um, p, n, supply):
    lines = ["* a ring of %d stages" % stages, "Vdd vdd 0 DC %g" % supply]
    for k in range(1, stages + 1):
        inp = "n%d" % (k - 1 if k > 1 else stages)
        lines.append("XP%d n%d %s vdd vdd %s w=%gu l=%gu ng=%d m=1" % (k, k, inp, KITS[kit]["pmos"], p[0] * p[1], l_um, p[0]))
        lines.append("XN%d n%d %s 0 0 %s w=%gu l=%gu ng=%d m=1" % (k, k, inp, KITS[kit]["nmos"], n[0] * n[1], l_um, n[0]))
    return "\n".join(lines)


def corner(kit, cname):
    k = KITS[kit]
    return {"process_section": k["sections"][cname], "supply_v": k["supply"], "temperature_c": k["temp"]}


def netlist_of(mid, request):
    if mid in DEVICES:
        kit, kind, w, l, vgs, vds = DEVICES[mid]
        return kit, {"netlist": device(kit, kind, w, l, vgs, vds)}
    if mid in RESISTORS:
        kit, w, l, cur = RESISTORS[mid]
        return kit, {"netlist": resistor(kit, w, l, cur)}
    if mid in PAIRS:
        kit, w, l, vds = PAIRS[mid]
        copies = request["pairs"][mid]["copies"]
        return kit, {"netlists": {kind: pairs(kit, kind, w, l, vds, copies) for kind in ("nmos", "pmos")}}
    if mid in RINGS:
        kit, stages, l, p, n, supply = RINGS[mid]
        return kit, {"netlist": ring(kit, stages, l, p, n, supply)}
    raise KeyError("no member %s" % mid)


def answer(request):
    out = {"members": {}, "drawn": {}}
    for mid, corners in sorted(request["members"].items()):
        out["members"][mid] = {}
        for cname in corners:
            kit, body = netlist_of(mid, request)
            body = dict(body)
            body["corner"] = corner(kit, cname)
            out["members"][mid][cname] = body
    for d in request["drawn"]:
        out["drawn"][d["name"]] = {"corner": corner(d["kit"], d["corner"]),
                                   "netlist": device(d["kit"], d["kind"], d["w_um"], d["l_um"], d["vgs_v"], d["vds_v"], d["vbs_v"])}
    return out


def main(argv, change=None):
    with open(argv[1], encoding="utf-8") as f:
        request = json.load(f)
    out = answer(request)
    if change:
        change(out)
    with open(argv[2], "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=1, sort_keys=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
