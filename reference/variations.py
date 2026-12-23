#!/usr/bin/env python3
"""What moves the three figures that lie far from the measured ones: sky-s-idp and sky-s-idn at a 0.1 V drain, and
sg-s-ring. It prints the tables of reference/README.md, "Three figures far from the measured ones". It judges nothing.

    python3 -I -B reference/variations.py devices      two simulations of sky130A
    python3 -I -B reference/variations.py ring         one simulation a line of the table

Each case is this generator's own netlist with one thing changed: a size or a bias asked of the generator, or a part
added to what it wrote. The runs are at the typical corner. The three special stages of the measured ring are not
known here beyond the words of PLAN.md's A19 and A20: the two cases that stand for them are a guess, series devices of
the stage's own widths that are always on.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from reference.generator import answer          # noqa: E402
from reference.kitbook import ROOT, load_json   # noqa: E402
from sim import spice                           # noqa: E402

ROWS = load_json(os.path.join(ROOT, "spec", "reference.json"))
AREAS = "ad=0.4452 as=0.4452 pd=3.89 ps=3.89"   # um and um2: 1.68 um wide, 0.265 um from the gate to the edge

# what the table calls it, the kind, what is asked of the generator, what is added
DEVICES = [
    ("none", "pmos", {}, {}),
    ("W 1.6", "pmos", {"w_um": 1.6}, {}),
    ("W 1.75", "pmos", {"w_um": 1.75}, {}),
    ("L 0.18", "pmos", {"l_um": 0.18}, {}),
    ("drain and source areas and perimeters given", "pmos", {}, {"params": AREAS}),
    ("0.158 squares of drain and of source given", "pmos", {}, {"params": "nrd=0.158 nrs=0.158"}),
    ("the gate 0.265 um from each edge of its active area", "pmos", {}, {"params": "sa=0.265 sb=0.265 sd=0.28"}),
    ("gate at 1.4 V", "pmos", {"vgs_v": -1.4}, {}),
    ("1500 ohm in series with the source", "pmos", {}, {"s": 1500}),
    ("1500 ohm in series with the drain", "pmos", {}, {"d": 1500}),
    ("the n-device: none", "nmos", {}, {}),
    ("the n-device: 50 ohm in series with the drain", "nmos", {}, {"d": 50}),
]


def device(kind, asked, added, drain_v, name):
    """The generator's netlist of sky-s-idn or sky-s-idp with the change, its nodes and names made its own."""
    s = 1 if kind == "nmos" else -1
    d = dict({"name": "one", "kit": "sky130A", "kind": kind, "w_um": 1.68, "l_um": 0.15, "vgs_v": s * 1.8, "vds_v": s * drain_v,
              "vbs_v": 0.0, "temperature_c": 27.0, "corner": "typical"}, **asked)
    made = answer({"drawn": [d]}, ROWS)[0]["drawn"]["one"]
    out = []
    for line in made["netlist"].split("\n")[1:]:
        t = line.split()
        if t[0] == "X1":
            for place, node in ((1, "d"), (3, "s")):
                if node in added:
                    out.append("R%s_%s %s_%s %s_in_%s %g" % (node, name, node, name, node, name, added[node]))
                    t[place] = node + "_in"
            out.append(" ".join(["X1_" + name] + ["%s_%s" % (n, name) for n in t[1:5]] + t[5:] + added.get("params", "").split()))
        else:
            out.append(" ".join(["%s_%s" % (t[0], name), "%s_%s" % (t[1], name)] + t[2:]))
    return made["corner"], out


def devices():
    print("| change | 0.1 V, uA | 1.8 V, uA |\n|---|---|---|")
    for temperature, cases in ((27.0, DEVICES), (125.0, DEVICES[:1])):
        lines, names = [], []
        for k, (_, kind, asked, added) in enumerate(cases):
            for v in (0.1, 1.8):
                name = "%d_%d" % (k, round(v * 10))
                corner, body = device(kind, asked, added, v, name)
                lines += body
                names.append(name)
        show = [".control", "set num_threads=1", "op"] + [x for n in names for x in ("let i%s = i(vd_%s)" % (n, n), "print i%s" % n)] + [".endc"]
        got = spice.run("sky130A", dict(corner, temperature_c=temperature), "\n".join(lines + show), "reference-variations", cells=False,
                        need=tuple("i" + n for n in names)).measures
        for k, (what, _, _, _) in enumerate(cases):
            at = [abs(got["i%d_%d" % (k, v)]) * 1e6 for v in (1, 18)]
            print("| %s | %.3f | %.3f |" % (what if temperature == 27.0 else "%g C" % temperature, at[0], at[1]), flush=True)


def four(net):
    """Each device of four fingers as four devices of one finger."""
    out = []
    for line in net.split("\n"):
        w = re.search(r" w=([0-9.]+)u ", line)
        if not w:
            out.append(line)
            continue
        if " ng=4" not in line:
            raise SystemExit("a device of the ring has no four fingers: %s" % line)
        one = line.replace(w.group(0), " w=%gu " % (float(w.group(1)) / 4)).replace(" ng=4", " ng=1")
        out += [one.replace(" ", "_%d " % k, 1) for k in range(4)]
    return "\n".join(out)


def series(net, stages):
    """In each stage named, a device always on between the supply and the p-device (h), or the n-device and node 0 (f)."""
    out = []
    for line in net.split("\n"):
        t = line.split()
        m = re.match(r"X([PN])([0-9]+)\Z", t[0])
        side = {"P": "h", "N": "f"}[m.group(1)] if m else None
        if m and side in stages.get(int(m.group(2)), ""):
            k = m.group(2)
            out.append(" ".join(t[:3] + [side + k] + t[4:]))
            out.append(" ".join(["XS" + side + k, side + k, "0" if side == "h" else "vdd", t[3]] + t[4:]))
        else:
            out.append(line)
    return "\n".join(out)


def ring():
    made = answer({"members": {"sg-s-ring": ["typical"]}}, ROWS)[0]["members"]["sg-s-ring"]["typical"]
    net, corner = made["netlist"], made["corner"]
    volts = "Vvdd vdd 0 DC 1.2"
    if net.count(volts) != 1 or net.count("\nXP") != 13:
        raise SystemExit("the ring is not the one these changes are written for")
    cases = [("none", net, 1.2, 27.0), ("one finger of the whole width", net.replace(" ng=4", " ng=1"), 1.2, 27.0),
             ("four devices of one finger each", four(net), 1.2, 27.0)]
    cases += [("supply %g V" % v, net.replace(volts, "Vvdd vdd 0 DC %g" % v), v, 27.0) for v in (1.1, 1.0, 0.97, 0.9)]
    cases += [("125 C", net, 1.2, 125.0)]
    cases += [("%d fF from each stage's output to ground" % c, net + "".join("\nCW%d s%d 0 %df" % (k, k, c) for k in range(1, 14)), 1.2, 27.0)
              for c in (20, 40, 60, 80)]
    cases += [("series devices in three stages: one below, one on both sides, one above", series(net, {4: "f", 7: "hf", 10: "h"}), 1.2, 27.0),
              ("series devices on both sides in three stages", series(net, {4: "hf", 7: "hf", 10: "hf"}), 1.2, 27.0)]
    print("| change | MHz |\n|---|---|")
    for what, text, supply, temperature in cases:
        start = " ".join("v(s%d)=%g" % (k, supply * (1 - k % 2)) for k in range(1, 14))
        body = [text, ".ic " + start, ".tran 5p 400n 0 5p uic"]
        body += [".meas tran %s when v(s1)=%g rise=%d" % (n, supply / 2, r) for n, r in (("ta", 11), ("tb", 21))]
        body += [".control", "set num_threads=1", ".endc"]
        got = spice.run("ihp-sg13g2", dict(corner, supply_v=supply, temperature_c=temperature), "\n".join(body), "reference-variations-ring",
                        cells=False, need=("ta", "tb")).measures
        print("| %s | %.2f |" % (what, 10 / (got["tb"] - got["ta"]) / 1e6), flush=True)


if __name__ == "__main__":
    if sys.argv[1:] not in (["devices"], ["ring"]):
        raise SystemExit("usage: variations.py devices | ring")
    {"devices": devices, "ring": ring}[sys.argv[1]]()
