"""What the tests of the generator share: their own reading of a netlist, and what was read out of the rows by hand.

Nothing here comes from the generator's code: the kits' names, units, sections and supplies, and each row's sizes and
bias, are written out by hand, the rows' from the words of spec/reference.json. So a row that is changed there on
purpose makes a test fail here, and the table below is then read again from the words.
"""
import copy
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from reference import generator, kitbook  # noqa: E402

KITS = ("sky130A", "gf180mcuD", "ihp-sg13g2")
CORNERS = ("slow", "typical", "fast")
MODELS = {"sky130A": {"nmos": "sky130_fd_pr__nfet_01v8", "pmos": "sky130_fd_pr__pfet_01v8", "resistor": "sky130_fd_pr__res_generic_po"},
          "gf180mcuD": {"nmos": "nfet_03v3", "pmos": "pfet_03v3", "resistor": "ppolyf_u"},
          "ihp-sg13g2": {"nmos": "sg13_lv_nmos", "pmos": "sg13_lv_pmos", "resistor": "rppd"}}
UNIT_M = {"sky130A": 1e-6, "gf180mcuD": 1.0, "ihp-sg13g2": 1.0}          # what a plain `1` means as a size
FINGERS = {"sky130A": "nf", "gf180mcuD": "nf", "ihp-sg13g2": "ng"}
SECTIONS = {"sky130A": ("ss", "tt", "ff"), "gf180mcuD": ("ss", "typical", "ff"), "ihp-sg13g2": ("ss", "tt", "ff")}
SUPPLY_V = {"sky130A": 1.8, "gf180mcuD": 3.3, "ihp-sg13g2": 1.2}

# member: kit, kind, W and L in um, gate, drain and body from the source in V, temperature in C
DEVICES = {
    "sky-k-idn": ("sky130A", "nmos", 7, 0.15, 1.8, 1.8, 0, 27),
    "sky-k-idp": ("sky130A", "pmos", 7, 0.15, -1.8, -1.8, 0, 27),
    "sky-s-idn": ("sky130A", "nmos", 1.68, 0.15, 1.8, 1.8, 0, 27),
    "sky-s-idp": ("sky130A", "pmos", 1.68, 0.15, -1.8, -1.8, 0, 27),
    "gf-k-idn": ("gf180mcuD", "nmos", 10, 0.28, 3.3, 3.3, 0, 25),
    "gf-k-idp": ("gf180mcuD", "pmos", 10, 0.28, -3.3, -3.3, 0, 25),
    "gf-s-idn": ("gf180mcuD", "nmos", 10, 0.28, 3.3, 3.3, 0, 25),
    "gf-s-idp": ("gf180mcuD", "pmos", 10, 0.28, -3.3, -3.3, 0, 25),
    "sg-k-idn": ("ihp-sg13g2", "nmos", 10, 0.13, 1.2, 1.2, 0, 27),
    "sg-k-idp": ("ihp-sg13g2", "pmos", 10, 0.13, -1.2, -1.2, 0, 27),
    "sg-k-vtn": ("ihp-sg13g2", "nmos", 10, 0.13, 1.2, 0.05, 0, 27),      # the gate is unstated: at the supply
    "sg-k-vtp": ("ihp-sg13g2", "pmos", 10, 0.13, -1.2, -0.05, 0, 27),
    "sg-s-idn": ("ihp-sg13g2", "nmos", 10, 0.13, 1.2, 1.2, 0, 27),
    "sg-s-idp": ("ihp-sg13g2", "pmos", 10, 0.13, -1.2, -1.2, 0, 27),
}
# member: kit, W and L in um, current in uA, temperature in C. The width of the first and the last, and every length
# (ten squares), are the gate's writer's, from the table of choices in reference/gate/README.md.
RESISTORS = {"sky-k-rpoly": ("sky130A", 10, 100, 100, 27), "gf-k-rpoly": ("gf180mcuD", 5, 50, 100, 25),
             "sg-k-rppd": ("ihp-sg13g2", 10, 100, 100, 27)}
MEMBERS = sorted(DEVICES) + sorted(RESISTORS) + ["gf-s-match", "sg-s-ring"]
KIT_OF = dict([(m, v[0]) for m, v in list(DEVICES.items()) + list(RESISTORS.items())] + [("gf-s-match", "gf180mcuD"), ("sg-s-ring", "ihp-sg13g2")])

SCALE = {"": 1.0, "n": 1e-9, "u": 1e-6, "m": 1e-3, "k": 1e3}


def number(text):
    m = re.match(r"([-+]?[0-9]+(?:\.[0-9]+)?)([a-z]?)\Z", text)
    if not m or m.group(2) not in SCALE:
        raise AssertionError("'%s' is not a number a netlist may hold" % text)
    return float(m.group(1)) * SCALE[m.group(2)]


class Netlist(object):
    """A netlist read again: devices {name: (model, nodes, {parameter: text})}, volts {node: V} and amps {node: A} of
    the sources from a node to node 0. Any other line is an assertion's failure."""

    def __init__(self, text):
        self.devices, self.volts, self.amps, self.lines = {}, {}, {}, []
        for line in text.split("\n"):
            if not line or line.startswith("*"):
                continue
            self.lines.append(line)
            t = line.split()
            if t[0][0] == "X":
                words = [x for x in t[1:] if "=" not in x]
                if t[0] in self.devices:
                    raise AssertionError("two devices are named %s" % t[0])
                self.devices[t[0]] = (words[-1], words[:-1], dict(x.split("=") for x in t[1:] if "=" in x))
            elif t[0][0] == "V" and len(t) == 5 and t[2:4] == ["0", "DC"]:
                if t[1] in self.volts:
                    raise AssertionError("node %s has two sources" % t[1])
                self.volts[t[1]] = number(t[4])
            elif t[0][0] == "I" and len(t) == 5 and t[1] == "0" and t[3] == "DC":
                self.amps[t[2]] = number(t[4])
            else:
                raise AssertionError("a line that is no device and no source to node 0: %s" % line)


def reference():
    with io.open(os.path.join(ROOT, "spec", "reference.json"), encoding="utf-8") as f:
        return json.load(f)


_KITS = {}


def open_kit(name):
    """One opened kit for all the tests: its files are read once."""
    if name not in _KITS:
        _KITS[name] = kitbook.Kit(name)
    return _KITS[name]


def answered(members=None, drawn=(), rows=None, copies=2, kit=open_kit):
    """The generator's answer: members {id: corners} or a list of ids at the typical corner."""
    if not isinstance(members, dict):
        members = {m: ["typical"] for m in members or []}
    request = {"members": members, "drawn": list(drawn)}
    if "gf-s-match" in members:
        request["pairs"] = {"gf-s-match": {"copies": copies}}
    return generator.answer(request, rows or reference(), kit)[0]


def ask(*args, **kwargs):
    """The answer to a request that must be answered: a refusal of it is an assertion's failure."""
    try:
        return answered(*args, **kwargs)
    except kitbook.Refused as exc:
        raise AssertionError("refused, and it must be made: %s" % exc)


def member(name, rows=None, corner="typical"):
    """(corner, Netlist) of one member that has one netlist."""
    got = ask({name: [corner]}, rows=rows)["members"][name][corner]
    return got["corner"], Netlist(got["netlist"])


def drawn(kit, kind, w, l, vgs=0.0, vds=0.0, vbs=0.0, temperature=27.0, corner="typical", name="mine"):
    return {"name": name, "kit": kit, "kind": kind, "w_um": w, "l_um": l, "vgs_v": vgs, "vds_v": vds, "vbs_v": vbs,
            "temperature_c": temperature, "corner": corner}


def notes(name, rows=None):
    """What the generator notes of one member that it must make, less the member's name."""
    request = {"members": {name: ["typical"]}, "pairs": {name: {"copies": 1}} if name == "gf-s-match" else {}}
    try:
        got = generator.answer(request, rows or reference(), open_kit)[1]
    except kitbook.Refused as exc:
        raise AssertionError("refused, and it must be made: %s" % exc)
    return [n[len(name) + 2:] if n.startswith(name + ": ") else n for n in got]


def put(rows, before, like, name, **words):
    """The rows, with a copy of the row `like` put in just above the row `before`, named `name`, with these words."""
    rows = copy.deepcopy(rows)
    at = {r["id"]: i for i, r in enumerate(rows["members"])}
    rows["members"].insert(at[before], dict(rows["members"][at[like]], id=name, **words))
    return rows


def changed(name, field, old, new, rows=None):
    """The rows, with one piece of one row's words changed; the piece must stand there exactly once."""
    rows = copy.deepcopy(rows or reference())
    row, = [r for r in rows["members"] if r["id"] == name]
    if row[field].count(old) != 1:
        raise AssertionError("%s: '%s' stands %d times in its %s" % (name, old, row[field].count(old), field))
    row[field] = row[field].replace(old, new)
    return rows


class Checks(object):
    """Assertions the test classes share."""

    def near(self, got, want, what):
        self.assertTrue(abs(got - want) <= 1e-9 * max(abs(got), abs(want)), "%s: %r, and %r is wanted" % (what, got, want))

    def held_size(self, kit, params, w_um, l_um, what, names=("w", "l")):
        self.near(number(params[names[0]]) * UNIT_M[kit], w_um * 1e-6, what + " W in metres")
        self.near(number(params[names[1]]) * UNIT_M[kit], l_um * 1e-6, what + " L in metres")

    def held_device(self, net, want, what):
        """One device of the kind and size, one finger, each terminal on a node of its own at its own voltage."""
        kit, kind, w, l, vgs, vds, vbs = want[:7]
        self.assertEqual(len(net.devices), 1, what)
        (model, nodes, params), = net.devices.values()
        self.assertEqual(model, MODELS[kit][kind], what)
        self.assertEqual(sorted(params), sorted(["w", "l", FINGERS[kit]]), what)
        self.assertEqual(params[FINGERS[kit]], "1", what)
        self.held_size(kit, params, w, l, what)
        self.assertEqual(len(set(nodes)), 4, what)
        self.assertEqual(sorted(net.volts), sorted(nodes), what)
        for terminal, node, volts in zip(("drain", "gate", "source", "body"), nodes, (vds, vgs, 0.0, vbs)):
            self.near(net.volts[node], volts, "%s: the %s's voltage" % (what, terminal))
        self.assertEqual(net.amps, {}, what)

    def held_ring(self, net, stages, p, n, l, supply, what="ring", kit="ihp-sg13g2"):
        """p and n: (fingers, the width of one in um)."""
        self.assertEqual(len(net.devices), 2 * stages, what)
        self.assertEqual(len(net.volts), 1, what)
        (rail, volts), = net.volts.items()
        self.near(volts, supply, what + " supply")
        after = {}
        for kind, (fingers, w), at in (("pmos", p, rail), ("nmos", n, "0")):
            mine = [(nodes, params) for model, nodes, params in net.devices.values() if model == MODELS[kit][kind]]
            self.assertEqual(len(mine), stages, "%s %s" % (what, kind))
            for nodes, params in mine:
                self.assertEqual(nodes[2:], [at, at], "%s %s source and body" % (what, kind))
                self.assertEqual(params[FINGERS[kit]], str(fingers), "%s %s fingers" % (what, kind))
                self.held_size(kit, params, fingers * w, l, "%s %s" % (what, kind))
                self.assertEqual(after.setdefault(nodes[1], nodes[0]), nodes[0], "a stage's two devices do not share their nodes")
        node, seen = next(iter(after)), []
        while node not in seen:
            seen.append(node)
            node = after[node]
        self.assertEqual(len(seen), stages, "the stages are not one loop")

    def refused(self, words, members=None, drawn=(), **more):
        """The request is refused, and the refusal holds each of the words. The refusal's text."""
        with self.assertRaises(kitbook.Refused) as caught:
            answered(members, drawn, **more)
        for w in [words] if isinstance(words, str) else words:
            self.assertIn(w, str(caught.exception))
        return str(caught.exception)
