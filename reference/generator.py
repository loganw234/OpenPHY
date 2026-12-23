#!/usr/bin/env python3
"""The generator of the reference circuits (parcel R; PLAN.md, amendments A17 to A21).

    python3 -I -B reference/generator.py <request.json> <answer.json>

The request and the answer are those of reference/gate/README.md, "The interface": named members of
spec/reference.json at named corners, and devices given by kit, kind, size and bias. It runs in the tool image (it
reads the kits' files under PDK_ROOT).

Every circuit goes through the same steps, whether it is a named member, a drawn device or a size nobody listed:

1. what is to be made: a member's row, read by reference/rows.py (`Rows.circuit`), or the request's own figures
   (`drawn_circuit`), as one Circuit;
2. the kit, opened (reference/kitbook.py): its profile, its names and units, its files;
3. the corner (`corner_of`): the process section from the kit's profile, the supply, the circuit's temperature;
4. the sizing (`sized`): the kit's device for the kind, the size held to the kit's limits and written in its units;
5. the bias (`biased`): each terminal's voltage;
6. the netlist (`NETLISTS`): the devices and their sources, one element a line, each terminal and parameter one that
   the kit's own file declares.

What cannot be done is refused by name: every refusal of the request is printed, no answer is written, and the exit
code is 1. What a row leaves unstated is printed as a note with what was taken in its place; the one finger of a device
whose row states none has no note (reference/rows.py).
"""
import json
import math
import os
import re
import sys

if __name__ == "__main__":                       # -I leaves the tree off the path
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from reference.kitbook import FAULTS, ROOT, Kit, Refused, load_json, plain   # noqa: E402
from reference.rows import Circuit, Rows                                     # noqa: E402

DRAWN_WORDS = ("name", "kit", "kind", "corner")
DRAWN_NUMBERS = ("w_um", "l_um", "vgs_v", "vds_v", "vbs_v", "temperature_c")


# ------------------------------------------------------------------------------------------ step 1: what is to be made
def is_number(x):
    """Whether a value of the request is a number, and one that a float holds (a whole number of 400 digits is not)."""
    try:
        return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)
    except OverflowError:
        return False


def drawn_circuit(d):
    """The request's own figures for one device, as a Circuit. Each must be there, and nothing else."""
    if not isinstance(d, dict):
        raise Refused("a drawn device must be an object")
    name = d.get("name")
    if not isinstance(name, str) or not re.match(r"[A-Za-z0-9_.-]+\Z", name):
        raise Refused("a drawn device's name must be letters, digits, '_', '.' and '-'")
    wrong = sorted(set(d) ^ set(DRAWN_WORDS + DRAWN_NUMBERS))
    if wrong:
        raise Refused("missing, or not known to this generator: %s" % ", ".join(wrong))
    for k in DRAWN_WORDS:
        if not isinstance(d[k], str):
            raise Refused("its %s is not a word" % k)
    for k in DRAWN_NUMBERS:
        if not is_number(d[k]):
            raise Refused("its %s is not a number, or is too large for one" % k)
    return Circuit(name, d["kit"], "device", float(d["temperature_c"]), {d["kind"]: (float(d["w_um"]), float(d["l_um"]), 1)},
                   bias={d["kind"]: (float(d["vgs_v"]), float(d["vds_v"]), float(d["vbs_v"]))})


# ---------------------------------------------------------------------------------------------------- step 3: the corner
def corner_of(kit, circuit, corner):
    supply = circuit.supply_v if circuit.supply_v is not None else kit.supply_v()
    return {"process_section": kit.section(corner), "supply_v": supply, "temperature_c": circuit.temperature_c}


# ---------------------------------------------------------------------------------------------------- step 4: the sizing
def sized(kit, circuit, section):
    """By device: (the kit's Device, its size parameters as text). The width written is the whole of it, the fingers'
    widths added; the limits are held for one finger."""
    out = {}
    for what, (w_um, l_um, fingers) in circuit.sizes.items():
        device = kit.resistor() if circuit.shape == "resistor" else kit.fet(what, section)
        fault = device.size_fault(w_um, l_um) if fingers > 0 else "%d fingers" % fingers
        if fault:
            raise Refused("kit %s: %s cannot be made this size: %s" % (kit.name, device.model, fault))
        size = ["%s=%s" % (device.names["w"], kit.length(w_um * fingers)), "%s=%s" % (device.names["l"], kit.length(l_um))]
        if "fingers" in device.names:
            size.append("%s=%d" % (device.names["fingers"], fingers))
        out[what] = (device, size)
    return out


# ------------------------------------------------------------------------------------------------------ step 5: the bias
def biased(circuit, supply_v):
    """By kind: the drain's, the gate's, the source's and the body's voltage. The source is at 0 V; a gate the row
    leaves unstated is at the supply, the way its kind turns on."""
    out = {}
    for kind, (vgs, vds, vbs) in circuit.bias.items():
        if vgs is None:
            vgs = supply_v if kind == "nmos" else -supply_v
        out[kind] = {"d": vds, "g": vgs, "s": 0.0, "b": vbs}
    return out


# --------------------------------------------------------------------------------------------------- step 6: the netlist
def fet(name, d, g, s, b, sized_device):
    """One device: its nodes by the terminals' names, in the order the kit's file declares them."""
    device, size = sized_device
    nodes = {"d": d, "g": g, "s": s, "b": b}
    if sorted(device.terminals) != sorted(nodes):
        raise Refused("%s has the terminals %s, where d, g, s and b are wanted" % (device.model, " ".join(device.terminals)))
    return " ".join([name] + [nodes[t] for t in device.terminals] + [device.model] + size)


def source(node, volts):
    return "V%s %s 0 DC %s" % (node, node, plain(volts))


def device_netlist(circuit, sizes, bias, supply_v, copies):
    (kind, device), = sizes.items()
    return {"netlist": [fet("X1", "d", "g", "s", "b", device)] + [source(n, bias[kind][n]) for n in "dgsb"]}


def resistor_netlist(circuit, sizes, bias, supply_v, copies):
    """The current goes into the first terminal; the other end, and the third terminal where the kit's has one, are at
    0 V."""
    device, size = sizes["resistor"]
    if len(device.terminals) not in (2, 3):
        raise Refused("%s has %d terminals, where two or three are wanted" % (device.model, len(device.terminals)))
    rest = ["n%d" % k for k in range(2, len(device.terminals) + 1)]
    return {"netlist": [" ".join(["X1", "n1"] + rest + [device.model] + size), "I1 0 n1 DC %su" % plain(circuit.current_ua)]
            + [source(n, 0.0) for n in rest]}


def pairs_netlist(circuit, sizes, bias, supply_v, copies):
    """For each kind, `copies` pairs of like devices, the two of a pair one after the other. Gate, source and body are
    shared; each device has a drain of its own."""
    out = {}
    for kind in sizes:
        lines = [source(n, bias[kind][n]) for n in "gsb"]
        for k in range(1, copies + 1):
            for half in "ab":
                drain = "d%d%s" % (k, half)
                lines += [fet("X%d%s" % (k, half), drain, "g", "s", "b", sizes[kind]), source(drain, bias[kind]["d"])]
        out[kind] = lines
    return {"netlists": out}


def ring_netlist(circuit, sizes, bias, supply_v, copies):
    """Stage k takes stage k-1's output, and the first takes the last's: an odd count of inverters in one loop."""
    n = circuit.stages
    if n < 3 or n % 2 == 0:
        raise Refused("a ring of %d inverting stages does not oscillate: an odd count of 3 or more is wanted" % n)
    lines = [source("vdd", supply_v)]
    for k in range(1, n + 1):
        out, into = "s%d" % k, "s%d" % (k - 1 if k > 1 else n)
        lines += [fet("XP%d" % k, out, into, "vdd", "vdd", sizes["pmos"]), fet("XN%d" % k, out, into, "0", "0", sizes["nmos"])]
    return {"netlist": lines}


NETLISTS = {"device": device_netlist, "resistor": resistor_netlist, "pairs": pairs_netlist, "ring": ring_netlist}


# --------------------------------------------------------------------------------------------- the steps, for one circuit
def make(kit, circuit, corner, copies=None):
    """Steps 3 to 6 for one circuit at one corner: the answer's object for it."""
    at = corner_of(kit, circuit, corner)
    sizes = sized(kit, circuit, at["process_section"])
    bias = biased(circuit, at["supply_v"])
    body = NETLISTS[circuit.shape](circuit, sizes, bias, at["supply_v"], copies)
    head = "* %s, %s, %s corner, made by reference/generator.py" % (circuit.name, circuit.kit, corner)
    out = {"corner": at}
    if "netlist" in body:
        out["netlist"] = "\n".join([head] + body["netlist"])
    else:
        out["netlists"] = {kind: "\n".join([head] + lines) for kind, lines in body["netlists"].items()}
    return out


def answer(request, reference, open_kit=Kit):
    """The answer to a request, for the rows of a reference set: (answer, notes). Refused names all that is wrong."""
    wrong, notes, kits = [], [], {}

    def kit_of(name):
        if name not in kits:
            kits[name] = open_kit(name)
        return kits[name]

    if not isinstance(request, dict) or set(request) - {"members", "drawn", "pairs"}:
        raise Refused("the request must be an object of members, drawn and pairs, and nothing else")
    members, drawn, pairs = request.get("members", {}), request.get("drawn", []), request.get("pairs", {})
    if not isinstance(members, dict) or not isinstance(drawn, list) or not isinstance(pairs, dict):
        raise Refused("the request's members and pairs must be objects, and its drawn a list")
    rows = Rows(reference) if members else None          # a request of drawn devices alone reads no row
    out = {"members": {}, "drawn": {}}
    for member, corners in members.items():
        try:
            if member not in rows.at:
                raise Refused("no such member in spec/reference.json")
            if not isinstance(corners, list) or not corners or not all(isinstance(c, str) for c in corners):
                raise Refused("its corners must be a list of names, not empty")
            row = rows.rows[rows.at[member]]
            if row["built_by"] != "R":
                raise Refused("it is built by %s, not by this generator" % row["built_by"])
            kit = kit_of(row["kit"])
            circuit = rows.circuit(member, kit)
            count = pairs.get(member, {})
            if circuit.shape != "pairs" and member in pairs:
                raise Refused("the request counts its pairs, and it is no pair")
            if not isinstance(count, dict) or set(count) - {"copies"}:
                raise Refused("pairs.%s must be an object of copies, and nothing else" % member)
            copies = count.get("copies")
            if circuit.shape == "pairs" and (isinstance(copies, bool) or not isinstance(copies, int) or copies < 1):
                raise Refused("the request gives no count of its pairs (pairs.%s.copies)" % member)
            out["members"][member] = {c: make(kit, circuit, c, copies) for c in corners}
            notes += ["%s: %s" % (member, n) for n in circuit.notes]
        except FAULTS as exc:
            wrong.append(str(exc) if str(exc).startswith(member + ": ") else "%s: %s" % (member, exc))
    for extra in sorted(set(pairs) - set(members)):
        wrong.append("%s: the request counts its pairs and does not ask for it" % extra)
    for d in drawn:
        name = d.get("name") if isinstance(d, dict) else None
        try:
            circuit = drawn_circuit(d)
            if name in out["drawn"]:
                raise Refused("the request gives this name twice")
            out["drawn"][name] = make(kit_of(circuit.kit), circuit, d["corner"])
        except FAULTS as exc:
            wrong.append("%s: %s" % (name, exc))
    if wrong:
        raise Refused("\n".join(wrong))
    return out, notes


def main(argv):
    if len(argv) != 3:
        print("usage: generator.py <request.json> <answer.json>")
        return 2
    try:
        out, notes = answer(load_json(argv[1]), load_json(os.path.join(ROOT, "spec", "reference.json")))
    except Refused as exc:
        for line in str(exc).split("\n"):
            print("REFUSED %s" % line)
        return 1
    try:
        with open(argv[2], "w", encoding="utf-8", newline="\n") as f:
            json.dump(out, f, indent=1, sort_keys=True)
            f.write("\n")
    except OSError as exc:
        print("REFUSED the answer cannot be written: %s" % exc)
        return 1
    for n in notes:
        print("note %s" % n)
    print("made %d members and %d drawn devices" % (len(out["members"]), len(out["drawn"])))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
