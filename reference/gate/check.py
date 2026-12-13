#!/usr/bin/env python3
"""Gate R: the reference circuits of the three kits (PLAN A17 to A21; spec/reference.json; parcel R).

    python -I env/run -- python3 -I -B reference/gate/check.py                       the work, reference/generator.py
    python -I env/run -- python3 -I -B reference/gate/check.py --work <generator>    another generator (the stubs)
    ... --seed N        the drawn devices' seed (printed on every run; the kept controls give 20261213)
    ... --jobs N        simulations at once (default 4)
    ... --only id,id    those members only; a part run gives no verdict

The work is a program. The gate writes a request (which members, at which corners, and three devices it draws), runs
`python3 -I -B <work> <request.json> <answer.json>`, and reads from the answer, for each member and corner, the corner
(process section, supply, temperature) and a netlist. It holds each netlist by name (the kit's device for the kind the
row names, the row's size and count, the row's bias, and nothing else that could set the result), then runs each
simulation itself through sim/spice.py and takes each measurement itself. A number the work prints is never used.

Every line printed is PASS, FAIL or report, with the part it belongs to: file (spec/reference.json and authority.json
held), kit or silicon (the two tiers of spec/reference.json, never added), drawn (the devices the gate draws, which
carry no line). Then the counts for each part, and last exactly `GATE R: PASSED` (exit 0) or `GATE R: NOT PASSED`
(exit 1). The README says what a pass shows and what it does not.
"""
import argparse
import hashlib
import io
import json
import math
import os
import random
import re
import statistics
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

GATE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(GATE))
GATE_ID = "R"
CONTROL_SEED = 20261213
PARTS = ("file", "kit", "silicon", "drawn")
REL_TOL = 1e-9                  # a value of the netlist is the authority's when they differ by less than this, relatively
ABS_TOL = 1e-12                 # and, for a value of 0, by less than this
LINES = []


def say(verdict, part, text):
    LINES.append((verdict, part, text))
    print("%s %s %s" % (verdict, part, text), flush=True)


def same(a, b):
    return abs(a - b) <= max(ABS_TOL, REL_TOL * max(abs(a), abs(b)))


def val(x):
    """An authority entry's number: the entry is a dict with "value", or the number itself."""
    return x["value"] if isinstance(x, dict) else x


def load_json(path):
    with io.open(path, encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------------------------------------------- numbers and units
SCALES = (("meg", 1e6), ("mil", 25.4e-6), ("t", 1e12), ("g", 1e9), ("k", 1e3), ("m", 1e-3), ("u", 1e-6), ("n", 1e-9),
          ("p", 1e-12), ("f", 1e-15))
NUMBER = re.compile(r"^([-+]?(?:[0-9]+\.?[0-9]*|\.[0-9]+)(?:e[-+]?[0-9]+)?)([a-z]*)$", re.I)


def spice_number(text):
    """A SPICE number with at most one scale and nothing after it ('1.8', '10u', '2.8e-7', '1meg'). Anything else
    (a unit letter after it, an expression, braces) is refused: the netlist's values must be plain numbers."""
    m = NUMBER.match(text.strip())
    if not m:
        raise ValueError("'%s' is not a plain number" % text)
    v, s = float(m.group(1)), m.group(2).lower()
    if not s:
        return v
    for name, factor in SCALES:
        if s == name:
            return v * factor
    raise ValueError("'%s' is not a plain number (it ends in '%s', which is not one scale)" % (text, s))


def to_line_unit(si, unit, units):
    """A result in SI (A, ohm, V, Hz, or A for each micron) in the line's unit; an unknown unit is a KeyError."""
    return si * units[unit]


def per_micron(current_a, width_um):
    """Property 9: the current divided by the drawn width in micrometres (A for each micron)."""
    return current_a / width_um


# ---------------------------------------------------------------------------------------------------- comparing
def inside(result, line):
    """Property 4: inside the band, ends included."""
    return line["min"] <= result <= line["max"]


def between(measured, slow, fast):
    """Property 5: the measured figure between the slow and the fast result, ends included, in either order."""
    return min(slow, fast) <= measured <= max(slow, fast)


def slow_wrong_side(slow, typical, fast, quantity_rises_when_fast=True):
    """A slow result on the wrong side of the fast one (for a current or a frequency, slow above fast)."""
    return slow > fast if quantity_rises_when_fast else slow < fast


def band_percent(line, reference):
    """The band's width in percent either side of the reference: (below, above)."""
    return (100.0 * (reference - line["min"]) / reference, 100.0 * (line["max"] - reference) / reference)


def threshold_max_slope(vg, current, vds):
    """Property 8, the page's method: the gate voltage extrapolated from the point of greatest slope, less half the drain
    voltage. vg and current are magnitudes on a grid; the slope is the central difference at each inner point; the
    greatest is the first largest. Returns (threshold, index, slope)."""
    best = None
    for k in range(1, len(vg) - 1):
        slope = (current[k + 1] - current[k - 1]) / (vg[k + 1] - vg[k - 1])
        if best is None or slope > best[1]:
            best = (k, slope)
    if best is None or not best[1] > 0:
        raise ValueError("no point of positive slope")
    k, slope = best
    return vg[k] - current[k] / slope - vds / 2.0, k, slope


def spread(values):
    """The sample standard deviation (divisor n-1)."""
    return statistics.stdev(values)


def ring_frequency(t_first, t_last, periods):
    return periods / (t_last - t_first)


# ---------------------------------------------------------------------------------------------------- the file held
def written_whole(form, words):
    """The number `form` ('%g' of a magnitude) stands in `words` as a whole number: no digit or point just before it,
    and no digit, nor a point and a digit, just after it; trailing zeros after its point (0.5 as '0.50'), or a point
    and zeros after a form with no point (7 as '7.0'), are the same number. So 8 does not stand in '1.8 V', nor 1 in
    '1.8 V', nor 1.8 in '11.8' or '1.85', nor 3.51 in '3.512'; 1.8 stands in '1.8 V', in '1.8V', at the end of a
    sentence ('1.8.') and in '-1.8' (the sign is not held)."""
    zeros = "0*" if "." in form else ("" if "e" in form else r"(?:\.0+)?")
    return re.search(r"(?<![0-9.])%s%s(?![0-9]|\.[0-9])" % (re.escape(form), zeros), words) is not None


def quote_faults(member_id, entry, members):
    """Property 1: every {"words", "field"} entry under a member of authority.json: the words stand in that field of the
    member it names (its own unless "member" says another), and a number it gives is written in its words: its magnitude,
    as itself or times 1e6, as a whole number (written_whole); the sign is not held, since a row's words give
    magnitudes and say "with the signs turned"."""
    bad = []

    def walk(obj, where):
        if isinstance(obj, dict):
            if "words" in obj and "field" in obj:
                mid = obj.get("member", member_id)
                if mid not in members:
                    bad.append("%s: %s names member %s, which is not in spec/reference.json" % (member_id, where, mid))
                elif not isinstance(members[mid].get(obj["field"]), str) or obj["words"] not in members[mid][obj["field"]]:
                    bad.append("%s: %s: the words '%s' do not stand in %s's %s" % (member_id, where, obj["words"], mid, obj["field"]))
                v = obj.get("value")
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    forms = {"%g" % abs(v), "%g" % (abs(v) * 1e6)}
                    whole = [f for f in forms if written_whole(f, obj["words"])]
                    if v == 0 and "at the source" in obj["words"]:
                        whole.append("at the source")   # a terminal's voltage from the source: 'body at the source' is 0 V
                    if not whole:
                        bad.append("%s: %s: the value %r is not written in its words '%s'" % (member_id, where, v, obj["words"]))
            for k in sorted(obj):
                if k != "source_read":
                    walk(obj[k], where + "." + k)
        elif isinstance(obj, list):
            for i, x in enumerate(obj):
                walk(x, "%s[%d]" % (where, i))

    walk(entry, member_id)
    return bad


def file_faults(ref, auth):
    """Property 11: the members built by R and the authority's entries, both ways; each line's kind and fields; the
    members of another builder named. Returns (faults, notes)."""
    bad, notes = [], []
    kinds = set(ref.get("line_kinds", {}))
    known = {"inside": ("min", "max", "unit"), "between_corners": ("measured", "unit")}
    r_ids = [m["id"] for m in ref["members"] if m.get("built_by") == "R"]
    for mid in r_ids:
        if mid not in auth["members"]:
            bad.append("%s is built by R in spec/reference.json and has no entry in authority.json" % mid)
    for mid in sorted(auth["members"]):
        if mid not in r_ids:
            bad.append("authority.json has an entry for %s, which is not a member built by R in spec/reference.json" % mid)
    for m in ref["members"]:
        if m.get("built_by") != "R":
            continue
        line = m.get("line")
        e = auth["members"].get(m["id"])
        named_without = isinstance(e, dict) and "without_line" in e
        if line is None:
            if not named_without:
                bad.append("%s: its line is null, and authority.json does not name it as a member without a line "
                           "(a member built by R with no line would be judged by nothing)" % m["id"])
            continue
        if named_without:
            bad.append("%s: authority.json names it as a member without a line, and spec/reference.json gives it a line" % m["id"])
        kind = line.get("kind") if isinstance(line, dict) else None
        if kind not in known or kind not in kinds:
            bad.append("%s: line kind %r is not one this gate knows (%s)" % (m["id"], kind, ", ".join(sorted(known))))
            continue
        for key in known[kind]:
            if key not in line:
                bad.append("%s: its %s line has no '%s'" % (m["id"], kind, key))
        for key in known[kind][:-1]:
            if key in line and not (isinstance(line[key], (int, float)) and not isinstance(line[key], bool) and math.isfinite(line[key])):
                bad.append("%s: its line's %s is not a finite number" % (m["id"], key))
        if kind == "inside" and isinstance(line.get("min"), (int, float)) and isinstance(line.get("max"), (int, float)) and not line["min"] < line["max"]:
            bad.append("%s: its line's min is not below its max" % m["id"])
        if line.get("unit") not in auth["units"]:
            bad.append("%s: its line's unit %r is not one authority.json converts" % (m["id"], line.get("unit")))
        if m.get("tier") not in ("kit", "silicon"):
            bad.append("%s: tier %r is neither kit nor silicon" % (m["id"], m.get("tier")))
    for mid, e in sorted(auth["members"].items()):
        if isinstance(e, dict) and "divide_by_width" in e:
            dv = e["divide_by_width"].get("value") if isinstance(e["divide_by_width"], dict) else e["divide_by_width"]
            if dv is not True:
                bad.append("%s: divide_by_width is %s; when it is given it must be true (the result is then divided by "
                           "w_um), and a member not divided does not give it" % (mid, json.dumps(dv)))
        m = [x for x in ref["members"] if x["id"] == mid]
        kit = auth.get("kits", {}).get(m[0]["kit"]) if m else None
        if kit is None:
            continue
        named = {e["kind"]: e.get("model")} if "kind" in e else dict((("nmos" if k == "n" else "pmos"), v) for k, v in e.get("models", {}).items())
        for kind, model in sorted(named.items()):
            spec = kit["devices"].get(kind)
            if spec is None or spec["model"] != model:
                bad.append("%s: authority.json names model %s for its %s device, where the kit's device spec is %s" % (
                    mid, model, kind, spec and spec["model"]))
        if e.get("circuit") == "resistor" and e.get("model") != kit["resistor"]["model"]:
            bad.append("%s: authority.json names model %s, where the kit's resistor spec is %s" % (mid, e.get("model"), kit["resistor"]["model"]))
    others = [m["id"] for m in ref["members"] if m.get("built_by") != "R"]
    unknown_builders = sorted({m.get("built_by") for m in ref["members"]} - set(ref.get("built_by", {})))
    if unknown_builders:
        bad.append("spec/reference.json names builders it does not list: %s" % ", ".join(map(str, unknown_builders)))
    notes.append("members built by another parcel, judged by nothing here: %s" % (", ".join(others) or "none"))
    return bad, notes


# ---------------------------------------------------------------------------------------------------- model files read
def model_closure(first_lines, pdk):
    """Property 12: the files a deck's model lines read, followed through .include and .lib (file, section) the way
    ngspice does: a .lib with a section reads that section of the file; an .include reads the file, less its sections.
    Returns a sorted list of absolute paths, and the faults met."""
    read, faults, done = set(), [], set()

    def args_of(rest):
        return [a.strip("'\"") for a in rest.split()]

    def visit(path, section, depth):
        if (path, section) in done:
            return
        done.add((path, section))
        if depth > 20:
            faults.append("includes deeper than 20 at %s" % path)
            return
        if not os.path.isfile(path):
            faults.append("%s (section %s) is not a file" % (path, section))
            return
        read.add(os.path.realpath(path))
        with io.open(path, encoding="utf-8", errors="replace") as f:
            lines = f.read().split("\n")
        inside_section = section is None
        depth_lib = 0
        for raw in lines:
            line = raw.strip()
            m = re.match(r"\.(include|inc|lib|endl)\b(.*)$", line, re.I)
            if not m:
                continue
            word, rest = m.group(1).lower(), args_of(m.group(2))
            if section is not None:
                if word == "lib" and len(rest) == 1:
                    if not inside_section and rest[0].lower() == section.lower():
                        inside_section = True
                        continue
                    if inside_section:
                        depth_lib += 1
                    continue
                if word == "endl":
                    if inside_section and depth_lib == 0:
                        return
                    if depth_lib:
                        depth_lib -= 1
                    continue
                if not inside_section:
                    continue
            else:
                if word == "lib" and len(rest) == 1:
                    depth_lib += 1
                    continue
                if word == "endl":
                    depth_lib = max(0, depth_lib - 1)
                    continue
                if depth_lib:
                    continue
            if word in ("include", "inc") and rest:
                visit(os.path.normpath(os.path.join(os.path.dirname(path), rest[0])), None, depth + 1)
            elif word == "lib" and len(rest) >= 2:
                visit(os.path.normpath(os.path.join(os.path.dirname(path), rest[0])), rest[1], depth + 1)
        if section is not None and not inside_section:
            faults.append("%s has no section %s" % (path, section))

    for line in first_lines:
        m = re.match(r"\s*\.(include|inc|lib)\s+(.*)$", line, re.I)
        if m:
            a = args_of(m.group(2))
            visit(os.path.normpath(a[0]), a[1] if m.group(1).lower() == "lib" and len(a) > 1 else None, 0)
    return sorted(read), faults


def manifest_of(kit):
    out = {}
    with io.open(os.path.join(ROOT, "env", "manifests", kit + ".txt"), encoding="utf-8") as f:
        for line in f:
            parts = line.rstrip("\n").split("  ")
            if len(parts) == 3:
                out[parts[2]] = parts[0]
    return out


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


# ---------------------------------------------------------------------------------------------------- netlists
class Element(object):
    def __init__(self, line_no, name, kind, nodes, model=None, value=None, params=None):
        self.line_no, self.name, self.kind, self.nodes = line_no, name, kind, nodes
        self.model, self.value, self.params = model, value, params or {}


def parse_netlist(text):
    """The netlist's elements: subcircuit instances (X), voltage sources (V) and current sources (I), one a line. A line
    of another kind (a dot line, a continuation, another element) is a fault by its line number: the netlist may hold
    nothing that could set the result but the kit's device, its bias, and its count."""
    elements, faults = [], []
    names = set()
    if not isinstance(text, str):
        return [], ["the netlist is not text"]
    for n, raw in enumerate(text.split("\n"), 1):
        line = raw.strip()
        if not line or line.startswith("*"):
            continue
        if line.startswith("+"):
            faults.append("line %d: a continuation line is not accepted (one element a line)" % n)
            continue
        if line.startswith("."):
            faults.append("line %d: '%s': no dot line is accepted (no model, include, library, parameter, option or analysis)" % (n, line.split()[0]))
            continue
        if ";" in line or "$" in line or "{" in line or "'" in line or '"' in line:
            faults.append("line %d: a comment or an expression inside an element's line is not accepted" % n)
            continue
        tok = line.split()
        name = tok[0].lower()
        if name in names:
            faults.append("line %d: the name %s is used twice" % (n, tok[0]))
            continue
        names.add(name)
        c = name[0]
        if c == "x":
            pos = [t for t in tok[1:] if "=" not in t]
            if any("=" in t for t in tok[1:1 + len(pos)]) or len(pos) < 2:
                faults.append("line %d: %s: an instance is name, nodes, the model, then parameters" % (n, tok[0]))
                continue
            params = {}
            for t in tok[1 + len(pos):]:
                k, _, v = t.partition("=")
                if not k or not v or k.lower() in params:
                    faults.append("line %d: %s: parameter '%s' is not one name=value, or is given twice" % (n, tok[0], t))
                    break
                params[k.lower()] = v
            else:
                elements.append(Element(n, name, "x", [p.lower() for p in pos[:-1]], model=pos[-1].lower(), params=params))
        elif c in ("v", "i"):
            rest = tok[3:]
            if rest and rest[0].lower() == "dc":
                rest = rest[1:]
            if len(tok) < 4 or len(rest) != 1:
                faults.append("line %d: %s: a source is name, two nodes, an optional DC and one value, nothing more" % (n, tok[0]))
                continue
            try:
                value = spice_number(rest[0])
            except ValueError as exc:
                faults.append("line %d: %s: %s" % (n, tok[0], exc))
                continue
            elements.append(Element(n, name, c, [tok[1].lower(), tok[2].lower()], value=value))
        else:
            faults.append("line %d: %s: an element of kind '%s' is not accepted (only X, V and I)" % (n, tok[0], c.upper()))
    return elements, faults


def instance_faults(x, kind_spec, scale, sizes):
    """An instance's model and parameters: the model is the one named; each size parameter is given and is the
    authority's (sizes: name -> metres); each fixed parameter, if given, is its value; any other parameter is a fault."""
    bad = []
    if x.model != kind_spec["model"].lower():
        bad.append("%s is %s, not the kit's %s" % (x.name, x.model, kind_spec["model"]))
    for name, metres in sizes.items():
        if name not in x.params:
            bad.append("%s gives no %s (the kit's default is not the row's)" % (x.name, name))
            continue
        try:
            got = spice_number(x.params[name]) * scale
        except ValueError as exc:
            bad.append("%s: %s: %s" % (x.name, name, exc))
            continue
        if not same(got, metres):
            bad.append("%s: %s=%s is %.6g um with this kit's scale, not %.6g um" % (x.name, name, x.params[name], got * 1e6, metres * 1e6))
    fixed = kind_spec.get("fixed", {})
    for name, given in sorted(x.params.items()):
        if name in sizes:
            continue
        if name not in fixed:
            bad.append("%s: parameter %s is not accepted (accepted: %s)" % (x.name, name, ", ".join(sorted(set(sizes) | set(fixed)))))
            continue
        try:
            if not same(spice_number(given), fixed[name]):
                bad.append("%s: %s=%s, where only %g is accepted" % (x.name, name, given, fixed[name]))
        except ValueError as exc:
            bad.append("%s: %s: %s" % (x.name, name, exc))
    return bad


def node_values(elements, nodes, faults, what):
    """The voltage of each node: 0 for node 0, else the value of the one voltage source from that node to 0."""
    out, src = {}, {}
    for node in nodes:
        if node == "0":
            out[node], src[node] = 0.0, None
            continue
        vs = [e for e in elements if e.kind == "v" and e.nodes[0] == node]
        if len(vs) != 1 or vs[0].nodes[1] != "0":
            faults.append("%s: node %s must be driven by exactly one voltage source written from it to node 0 (found %d)" % (what, node, len(vs)))
            continue
        out[node], src[node] = vs[0].value, vs[0].name
    return out, src


def hold_device(kit_dev, scale, member, netlist):
    """Property 2 for one device: returns (faults, held) with held the drain's, gate's, source's and body's nodes, the
    sources driving them, and their values."""
    els, bad = parse_netlist(netlist)
    xs = [e for e in els if e.kind == "x"]
    if [e for e in els if e.kind == "i"]:
        bad.append("a current source is in the netlist: none is accepted beside a device")
    if len(xs) != 1:
        bad.append("%d instances, where the row makes one device" % len(xs))
        return bad, None
    x = xs[0]
    spec = kit_dev[member["kind"]]
    bad += instance_faults(x, spec, scale, {spec["w"]: member["w_um"] * 1e-6, spec["l"]: member["l_um"] * 1e-6})
    if len(x.nodes) != 4:
        bad.append("%s has %d nodes, where the kit's device has four (drain, gate, source, body)" % (x.name, len(x.nodes)))
        return bad, None
    d, g, s, b = x.nodes
    if len(set(n for n in x.nodes if n != "0")) != len([n for n in x.nodes if n != "0"]):
        bad.append("%s: two terminals share a node; each terminal gets its own node and source" % x.name)
        return bad, None
    if d == "0" or g == "0":
        bad.append("%s: the drain and the gate must each have a source of their own" % x.name)
        return bad, None
    v, src = node_values(els, [d, g, s, b], bad, x.name)
    extra = [e.name for e in els if e.kind == "v" and e.name not in src.values()]
    if extra:
        bad.append("voltage sources driving no terminal of the device: %s" % ", ".join(extra))
    if len(v) == 4:
        for label, got, want in (("gate to source", v[g] - v[s], member["vgs_v"]), ("drain to source", v[d] - v[s], member["vds_v"]),
                                 ("body to source", v[b] - v[s], member["vbs_v"])):
            if not same(got, want):
                bad.append("%s: %s is %.6g V, where the row's bias is %.6g V" % (x.name, label, got, want))
    return bad, {"x": x, "d": d, "g": g, "s": s, "b": b, "src": src, "v": v}


def hold_resistor(kit_res, scale, member, netlist):
    els, bad = parse_netlist(netlist)
    xs = [e for e in els if e.kind == "x"]
    if len(xs) != 1:
        bad.append("%d instances, where the row makes one resistor" % len(xs))
        return bad, None
    x = xs[0]
    bad += instance_faults(x, kit_res, scale, {kit_res["w"]: member["w_um"] * 1e-6, kit_res["l"]: member["l_um"] * 1e-6})
    if len(x.nodes) != kit_res["terminals"]:
        bad.append("%s has %d nodes, where the kit's resistor has %d" % (x.name, len(x.nodes), kit_res["terminals"]))
        return bad, None
    t1, rest = x.nodes[0], x.nodes[1:]
    if t1 == "0" or t1 in rest:
        bad.append("%s: its first terminal needs a node of its own" % x.name)
        return bad, None
    isrc = [e for e in els if e.kind == "i"]
    if len(isrc) != 1 or set(isrc[0].nodes) != {t1, "0"}:
        bad.append("one current source between the first terminal and node 0 is wanted (found %d current sources)" % len(isrc))
        return bad, None
    into = isrc[0].value if isrc[0].nodes[1] == t1 else -isrc[0].value
    if not same(into, member["current_a"]):
        bad.append("%s drives %.6g A into the first terminal, where %.6g A is wanted" % (isrc[0].name, into, member["current_a"]))
    if [e for e in els if e.kind == "v" and e.nodes[0] == t1]:
        bad.append("a voltage source drives the first terminal, which only the current source may drive")
    v, src = node_values(els, rest, bad, x.name)
    for node, value in v.items():
        if not same(value, 0.0):
            bad.append("%s: terminal node %s is at %.6g V, where 0 V is wanted" % (x.name, node, value))
    extra = [e.name for e in els if e.kind == "v" and e.name not in src.values()]
    if extra:
        bad.append("voltage sources driving no terminal of the resistor: %s" % ", ".join(extra))
    return bad, {"x": x, "t1": t1, "t2": rest[0], "current": into}


def hold_pairs(kit_dev, scale, member, kind, copies, netlist):
    """gf-s-match: 2 x copies devices of one kind, one shared gate source, each drain its own source."""
    els, bad = parse_netlist(netlist)
    xs = [e for e in els if e.kind == "x"]
    if [e for e in els if e.kind == "i"]:
        bad.append("a current source is in the netlist")
    if len(xs) != 2 * copies:
        bad.append("%d instances, where %d pairs (%d devices) were asked" % (len(xs), copies, 2 * copies))
        return bad, None
    spec = kit_dev[kind]
    gates = set()
    held = []
    for x in xs:
        bad += instance_faults(x, spec, scale, {spec["w"]: member["w_um"] * 1e-6, spec["l"]: member["l_um"] * 1e-6})
        if len(x.nodes) != 4:
            bad.append("%s has %d nodes" % (x.name, len(x.nodes)))
            return bad, None
        gates.add(x.nodes[1])
    if len(gates) != 1 or "0" in gates:
        bad.append("the devices must share one gate node with its own source (found %d gate nodes)" % len(gates))
        return bad, None
    drains = [x.nodes[0] for x in xs]
    if len(set(drains)) != len(drains) or "0" in drains:
        bad.append("each device needs a drain node of its own")
        return bad, None
    nodes = sorted(set(n for x in xs for n in x.nodes))
    v, src = node_values(els, nodes, bad, "pairs")
    if bad:
        return bad, None
    sign = 1 if kind == "nmos" else -1
    for x in xs:
        d, g, s, b = x.nodes
        for label, got, want in (("drain to source", v[d] - v[s], sign * member["vds_v"]), ("body to source", v[b] - v[s], member["vbs_v"])):
            if not same(got, want):
                bad.append("%s: %s is %.6g V, where %.6g V is wanted" % (x.name, label, got, want))
        held.append({"name": x.name, "drain_src": src[d], "vs": v[s]})
    extra = [e.name for e in els if e.kind == "v" and e.name not in src.values()]
    if extra:
        bad.append("voltage sources driving no terminal: %s" % ", ".join(extra))
    return bad, {"devices": held, "gate_src": src[next(iter(gates))], "vs": held[0]["vs"]}


def with_fingers(spec, fingers):
    out = dict(spec)
    out["fixed"] = dict(spec.get("fixed", {}))
    out["fixed"][spec["fingers"]] = fingers
    return out


def hold_ring(kit_dev, scale, member, netlist):
    """sg-s-ring: stages inverters in one loop; each p device with source and body at the supply node, each n device with
    source and body at node 0; the sizes the row's; nothing else but the supply's source."""
    els, bad = parse_netlist(netlist)
    xs = [e for e in els if e.kind == "x"]
    stages = member["stages"]
    if [e for e in els if e.kind == "i"]:
        bad.append("a current source is in the netlist")
    if len(xs) != 2 * stages:
        bad.append("%d instances, where %d stages of two devices were asked" % (len(xs), stages))
        return bad, None
    vsrc = [e for e in els if e.kind == "v"]
    if len(vsrc) != 1 or vsrc[0].nodes[1] != "0" or vsrc[0].nodes[0] == "0":
        bad.append("one voltage source, the supply from its node to node 0, is wanted (found %d)" % len(vsrc))
        return bad, None
    vdd = vsrc[0].nodes[0]
    if not same(vsrc[0].value, member["supply_v"]):
        bad.append("the supply is %.6g V, where %.6g V is wanted" % (vsrc[0].value, member["supply_v"]))
    p_spec, n_spec = kit_dev["pmos"], kit_dev["nmos"]
    stage_of = {}
    for x in xs:
        if len(x.nodes) != 4:
            bad.append("%s has %d nodes" % (x.name, len(x.nodes)))
            return bad, None
        d, g, s, b = x.nodes
        if x.model == p_spec["model"].lower():
            bad += instance_faults(x, with_fingers(p_spec, member["p_fingers"]), scale, {p_spec["w"]: member["p_w_um"] * 1e-6, p_spec["l"]: member["l_um"] * 1e-6})
            if p_spec["fingers"] not in x.params:
                bad.append("%s gives no %s" % (x.name, p_spec["fingers"]))
            if s != vdd or b != vdd:
                bad.append("%s: source and body must be on the supply node %s" % (x.name, vdd))
            which = "p"
        elif x.model == n_spec["model"].lower():
            bad += instance_faults(x, with_fingers(n_spec, member["n_fingers"]), scale, {n_spec["w"]: member["n_w_um"] * 1e-6, n_spec["l"]: member["l_um"] * 1e-6})
            if n_spec["fingers"] not in x.params:
                bad.append("%s gives no %s" % (x.name, n_spec["fingers"]))
            if s != "0" or b != "0":
                bad.append("%s: source and body must be on node 0" % x.name)
            which = "n"
        else:
            bad.append("%s is %s, neither the kit's %s nor its %s" % (x.name, x.model, p_spec["model"], n_spec["model"]))
            continue
        if d in ("0", vdd) or g in ("0", vdd):
            bad.append("%s: drain and gate must be stage nodes" % x.name)
            continue
        st = stage_of.setdefault(d, {})
        if which in st:
            bad.append("node %s is the drain of two %s devices" % (d, which))
        st[which] = g
    if bad:
        return bad, None
    if len(stage_of) != stages:
        bad.append("%d stage outputs, where %d are wanted" % (len(stage_of), stages))
        return bad, None
    nxt = {}
    for out, st in stage_of.items():
        if set(st) != {"p", "n"} or st["p"] != st["n"]:
            bad.append("stage %s: its p and n devices do not share one input" % out)
            return bad, None
        if st["p"] not in stage_of:
            bad.append("stage %s: its input %s is not a stage's output" % (out, st["p"]))
            return bad, None
        nxt[st["p"]] = out
    if len(nxt) != stages:
        bad.append("two stages share an input")
        return bad, None
    start = sorted(stage_of)[0]
    order, node = [start], nxt[start]
    while node != start and len(order) <= stages:
        order.append(node)
        node = nxt[node]
    if len(order) != stages:
        bad.append("the stages make more than one loop")
        return bad, None
    return bad, {"order": order, "vdd": vdd, "supply": vsrc[0].value}


def corner_faults(answer_corner, want_section, supply, temperature):
    bad = []
    if not isinstance(answer_corner, dict) or set(answer_corner) != {"process_section", "supply_v", "temperature_c"}:
        return ["the corner must be exactly process_section, supply_v and temperature_c"]
    if answer_corner["process_section"] != want_section:
        bad.append("process section %r, where %r is asked" % (answer_corner["process_section"], want_section))
    for key, want in (("supply_v", supply), ("temperature_c", temperature)):
        got = answer_corner[key]
        if not isinstance(got, (int, float)) or isinstance(got, bool) or not same(float(got), want):
            bad.append("%s %r, where %g is asked" % (key, got, want))
    return bad


# ---------------------------------------------------------------------------------------------------- decks
CONTROL = ".control\nset num_threads=1\n.endc"


def deck_current(netlist, held):
    return "\n".join([netlist.strip("\n"), "Vgr_dummy gr_dummy 0 DC 0", ".dc Vgr_dummy -1 1 1",
                      ".meas dc gr_i find i(%s) at=0" % held["src"][held["d"]], CONTROL])


def deck_second_bias(netlist, held, vds):
    target = held["v"][held["s"]] + vds
    return "\n".join([netlist.strip("\n"), ".dc %s %.6g %.6g 0.01" % (held["src"][held["d"]], target - 0.01, target + 0.01),
                      ".meas dc gr_i find i(%s) at=%.6g" % (held["src"][held["d"]], target), CONTROL])


def sweep_points(start, stop, step):
    n = int(round((stop - start) / step))
    return [start + k * step for k in range(n + 1)]


def deck_threshold(netlist, held, sweep, drain_v=None):
    """The gate's source swept from the source's voltage by sweep (start, stop, step, relative to the source); with
    drain_v the drain's source is held there by a second sweep of one point in the same .dc line."""
    vs = held["v"][held["s"]]
    start, stop, step = sweep
    pts = sweep_points(vs + start, vs + stop, step)
    lines = [netlist.strip("\n")]
    # the sweep runs one step past the last point read: ngspice's own count of steps can end short of the stop by a
    # rounding, and a point at the very end of a sweep is then not found (measured on the first run, 2026-12-13)
    dc = ".dc %s %.6g %.6g %.6g" % (held["src"][held["g"]], vs + start, vs + stop + step, step)
    if drain_v is not None:
        dc += " %s %.6g %.6g 1" % (held["src"][held["d"]], vs + drain_v, vs + drain_v)
    lines.append(dc)
    for k, p in enumerate(pts):
        lines.append(".meas dc gr_p%04d find i(%s) at=%.6g" % (k, held["src"][held["d"]], p))
    lines.append(CONTROL)
    return "\n".join(lines), pts


def deck_resistor(netlist, held):
    return "\n".join([netlist.strip("\n"), "Vgr_dummy gr_dummy 0 DC 0", ".dc Vgr_dummy -1 1 1",
                      ".meas dc gr_v1 find v(%s) at=0" % held["t1"],
                      ".meas dc gr_v2 find v(%s) at=0" % held["t2"] if held["t2"] != "0" else "", CONTROL])


def deck_pairs(netlist, held, kind, target_a, sweep, mismatch_lines):
    sign = 1 if kind == "nmos" else -1
    start, stop, step = sweep
    lines = list(mismatch_lines) + [netlist.strip("\n"),
                                    ".dc %s %.6g %.6g %.6g" % (held["gate_src"], held["vs"] + sign * start, held["vs"] + sign * stop, sign * step)]
    for k, dev in enumerate(held["devices"]):
        lines.append(".meas dc gr_t%03d when i(%s)=%.6g" % (k, dev["drain_src"], -sign * target_a))
    lines.append(CONTROL)
    return "\n".join(lines)


def deck_ring(netlist, held, tran):
    order, supply = held["order"], held["supply"]
    ics = " ".join("v(%s)=%g" % (node, 0 if k % 2 == 0 else supply) for k, node in enumerate(order))
    return "\n".join([netlist.strip("\n"), ".ic " + ics,
                      ".tran %g %g 0 %g uic" % (tran["step_s"], tran["stop_s"], tran["step_s"]),
                      ".meas tran gr_ta when v(%s)=%g rise=%d" % (order[0], supply / 2, tran["first_rise"]),
                      ".meas tran gr_tb when v(%s)=%g rise=%d" % (order[0], supply / 2, tran["last_rise"]), CONTROL])


# ---------------------------------------------------------------------------------------------------- the run
def resolve(entry):
    """An authority member with its numbers taken out of their entries."""
    out = {}
    for k, x in entry.items():
        if isinstance(x, dict) and "value" in x:
            out[k] = x["value"]
        else:
            out[k] = x
    return out


def draw_devices(seed, auth):
    rng = random.Random(seed)
    out = []
    for kit in sorted(auth["kits"]):
        k = auth["kits"][kit]
        kind = rng.choice(["nmos", "pmos"])
        w = round(rng.uniform(1.0, 10.0), 2)
        l = round(rng.uniform(k["least_length_um"], 1.0), 2)
        sign = 1 if kind == "nmos" else -1
        out.append({"name": "drawn-" + kit, "kit": kit, "kind": kind, "w_um": w, "l_um": l, "vgs_v": sign * k["supply_v"],
                    "vds_v": sign * k["supply_v"], "vbs_v": 0.0, "temperature_c": k["temperature_c"], "corner": "typical"})
    return out


def run_work(work, request, where):
    os.makedirs(where, exist_ok=True)
    req = os.path.join(where, "request.json")
    ans = os.path.join(where, "answer.json")
    with io.open(req, "w", encoding="utf-8", newline="\n") as f:
        json.dump(request, f, indent=1, sort_keys=True)
    if os.path.exists(ans):
        os.remove(ans)
    p = subprocess.run([sys.executable, "-I", "-B", work, req, ans], cwd=ROOT, stdin=subprocess.DEVNULL,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=300)
    if p.returncode != 0:
        raise RuntimeError("the work exited %d: %s" % (p.returncode, p.stdout.decode("utf-8", "replace")[-600:]))
    if not os.path.isfile(ans):
        raise RuntimeError("the work wrote no answer")
    return load_json(ans)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Gate R")
    ap.add_argument("--work", default="reference/generator.py")
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--only", default=None)
    a = ap.parse_args(argv)
    began = time.monotonic()
    ref = load_json(os.path.join(ROOT, "spec", "reference.json"))
    auth = load_json(os.path.join(GATE, "authority.json"))
    members = {m["id"]: m for m in ref["members"]}
    say("report", "file", "python %s; gate R reads spec/reference.json (decided %s) and reference/gate/authority.json" % (sys.version.split()[0], ref.get("decided")))
    bad, notes = file_faults(ref, auth)
    for n in notes:
        say("report", "file", n)
    for b in bad:
        say("FAIL", "file", b)
    if not bad:
        say("PASS", "file", "every member built by R has an authority entry, there is no other entry, and every line's kind, fields and unit are known")
    qbad = []
    for mid in sorted(auth["members"]):
        if mid in members:
            qbad += quote_faults(mid, auth["members"][mid], members)
    for b in qbad:
        say("FAIL", "file", b)
    if not qbad:
        say("PASS", "file", "every number authority.json takes from words stands beside words found in the member's field, and is written in them")
    r_ids = [m["id"] for m in ref["members"] if m.get("built_by") == "R" and m["id"] in auth["members"]]
    chosen = r_ids
    if a.only:
        want = [x for x in a.only.split(",") if x]
        unknown = [x for x in want if x not in r_ids]
        if unknown:
            print("unknown member(s) for --only: %s" % ", ".join(unknown))
            return 2
        chosen = [x for x in r_ids if x in want]
    seed = a.seed if a.seed is not None else int.from_bytes(os.urandom(4), "big")
    say("report", "drawn", "seed %d (give --seed %d to draw the same devices again; the kept controls give %d)" % (seed, seed, CONTROL_SEED))
    drawn = draw_devices(seed, auth)
    try:
        from sim import spice, kits      # in the image only
    except Exception as exc:              # noqa: BLE001 - said by name
        say("FAIL", "file", "sim/spice.py cannot be loaded here (%s): the gate runs in the image" % exc)
        return finish(a, began)
    for b in runner_overlap_faults(auth, kits):
        say("FAIL", "file", b)
    model_files_check(auth, kits)
    work = os.path.join(ROOT, a.work) if not os.path.isabs(a.work) else a.work
    if not os.path.isfile(work):
        say("FAIL", "file", "the work %s is not there" % a.work)
        return finish(a, began)
    request = {"members": {mid: auth["members"][mid]["corners"] for mid in chosen},
               "drawn": drawn,
               "pairs": {mid: {"copies": val(auth["members"][mid]["copies"])} for mid in chosen if auth["members"][mid]["circuit"] == "pairs"}}
    where = os.path.join(ROOT, "build", "reference-gate", "run-%d-%d" % (seed, os.getpid()))
    t0 = time.monotonic()
    try:
        answer = run_work(work, request, where)
    except Exception as exc:              # noqa: BLE001 - said by name
        say("FAIL", "file", "the work did not answer: %s" % exc)
        return finish(a, began)
    say("report", "file", "the work answered in %d s" % round(time.monotonic() - t0))
    jobs = []        # (key, kit, corner, body, seed, need)
    plans = {}
    for mid in chosen:
        plans[mid] = plan_member(mid, members[mid], auth, answer, jobs)
    for d in drawn:
        plans[d["name"]] = plan_drawn(d, auth, answer, jobs)
    t0 = time.monotonic()
    # sim/spice.py's kept_in makes build/ and build/sim/ by a look then a mkdir; with several simulations at once two can
    # both look and one mkdir then fails ('File exists'; measured in a control run, 2026-12-13). Made here first.
    os.makedirs(os.path.join(ROOT, "build", "sim"), exist_ok=True)
    results = simulate(jobs, spice, a.jobs)
    say("report", "file", "%d simulations, %d at once, in %d s" % (len(jobs), a.jobs, round(time.monotonic() - t0)))
    for mid in chosen:
        judge_member(mid, members[mid], auth, plans[mid], results)
    for d in drawn:
        judge_drawn(d, plans[d["name"]], results)
    return finish(a, began)


def kit_scale(auth, kit):
    return auth["kits"][kit]["scale"]


def section_for(auth, kit, corner_name):
    return auth["kits"][kit]["sections"][corner_name]


def line_gives(line):
    """What a model line gives, whatever its spacing or quotes: ("lib", file, section) for a .lib of a file's section,
    ("include", file) for an .include, and ("param", name) for each parameter a .param sets, whatever its value."""
    m = re.match(r"\s*\.(lib|include|inc|param)\b(.*)$", line, re.I)
    if not m:
        return set()
    word, rest = m.group(1).lower(), m.group(2)
    if word == "param":
        return {("param", name.lower()) for name in re.findall(r"([A-Za-z_][A-Za-z0-9_]*)\s*=", rest)}
    args = [x.strip("'\"") for x in rest.split()]
    if word == "lib":
        return {("lib", os.path.normpath(args[0]), args[1].lower())} if len(args) >= 2 else set()
    return {("include", os.path.normpath(args[0]))} if args else set()


def addition_lines(auth, kit, what, section, kits_mod):
    """The runner's gaps the gate fills (authority.json runner_additions): (lines the gate adds, lines it does not add
    because sim/kits.py's model lines for the section already give what they give). A line in the second list is a
    FAIL of the file part (runner_overlap_faults): the runner and the gate must then change together."""
    add = auth.get("runner_additions", {}).get(kit, {}).get(what)
    if not add:
        return [], []
    have = set()
    for ln in kits_mod.model_lines(kit, section):
        have |= line_gives(ln)
    lines = [ln.format(pdk=kits_mod.pdk_root(), section=section, res_section=add.get("res_sections", {}).get(section, "")) for ln in add["lines"]]
    given = [ln for ln in lines if line_gives(ln) & have]
    return [ln for ln in lines if ln not in given], given


def additions(auth, kit, what, section, kits_mod):
    return addition_lines(auth, kit, what, section, kits_mod)[0]


def runner_overlap_faults(auth, kits_mod):
    """C3 of the second round: a runner addition whose line sim/kits.py already gives (the same file and section, the
    same included file, or the same parameter whatever its value) fails by name, for each kit, section and line."""
    bad = []
    for kit in sorted(auth.get("runner_additions", {})):
        sections = auth["kits"][kit]["sections"]
        for corner_name in sorted(sections):
            for what in sorted(auth["runner_additions"][kit]):
                for ln in addition_lines(auth, kit, what, sections[corner_name], kits_mod)[1]:
                    bad.append("%s: sim/kits.py's model lines for section %s already give what the gate's runner addition "
                               "'%s' adds ('%s'): the runner and the gate must change together" % (kit, sections[corner_name], what, ln))
    return bad


KITS_MOD = []


def model_files_check(auth, kits_mod):
    """Property 12: for each kit, the files the gate's decks read, followed from sim/kits.py's lines and the runner
    additions, each hashed and set against authority.json and env/manifests/<kit>.txt."""
    KITS_MOD.append(kits_mod)
    pdk = kits_mod.pdk_root()
    for kit in sorted(auth["kits"]):
        k = auth["kits"][kit]
        first = []
        for corner_name, section in sorted(k["sections"].items()):
            first += kits_mod.model_lines(kit, section)
            for what in sorted(auth.get("runner_additions", {}).get(kit, {})):
                first += additions(auth, kit, what, section, kits_mod)
        files, faults = model_closure(first, pdk)
        for f in faults:
            say("FAIL", "file", "%s: following the model lines: %s" % (kit, f))
        base = os.path.realpath(os.path.join(pdk, kit)) + os.sep
        rel = {}
        for f in files:
            rel[f[len(base):] if f.startswith(base) else f] = f
        held = {e["path"]: e for e in k["model_files"]}
        man = manifest_of(kit)
        for p in sorted(set(rel) ^ set(held)):
            say("FAIL", "file", "%s: %s is %s" % (kit, p, "read by the decks and not in authority.json" if p in rel else "in authority.json and not read by the decks"))
        off = []
        unlisted = []
        for p in sorted(set(rel) & set(held)):
            h = sha256_of(rel[p])
            if h != held[p]["sha256"]:
                off.append(p)
            if man.get(p) is None:
                unlisted.append(p)
            elif man[p] != h:
                off.append(p + " (manifest)")
        for p in off:
            say("FAIL", "file", "%s: %s's hash is not the one authority.json holds" % (kit, p))
        if not off:
            say("PASS", "file", "%s: %d model files read, each with the hash authority.json holds" % (kit, len(set(rel) & set(held))))
        say("report", "file", "%s: of them %d in env/manifests/%s.txt with that hash, %d in no manifest%s" % (
            kit, len(set(rel) & set(held)) - len(unlisted), kit, len(unlisted), (": " + ", ".join(unlisted)) if unlisted else ""))
        quoted = 0
        for what, spec in sorted(list(k["devices"].items()) + [("resistor", k["resistor"])]):
            q = spec["kit_quote"]
            path = os.path.join(pdk, kit, q["file"])
            try:
                with io.open(path, encoding="utf-8", errors="replace") as f:
                    text = f.read().split("\n")[q["line"] - 1]
            except (OSError, IndexError):
                text = None
            if text is None or not text.strip().startswith(q["text"].strip()):
                say("FAIL", "file", "%s %s: line %d of %s is not the line authority.json quotes for the device's model" % (kit, what, q["line"], q["file"]))
            else:
                quoted += 1
        say("report", "file", "%s: %d model lines authority.json quotes for its devices found again in the kit's files" % (kit, quoted))


def plan_member(mid, m, auth, answer, jobs):
    """Holds the work's answer for one member (property 2) and queues its simulations. Returns the plan."""
    e = auth["members"][mid]
    kit = m["kit"]
    k = auth["kits"][kit]
    plan = {"faults": [], "corners": {}, "kit": kit}
    got = answer.get("members", {}).get(mid) if isinstance(answer, dict) else None
    if not isinstance(got, dict):
        plan["faults"].append("the work gave no answer for %s" % mid)
        return plan
    extra = sorted(set(got) - set(e["corners"]))
    if extra:
        plan["faults"].append("the work answered corners that were not asked: %s" % ", ".join(extra))
    r = resolve(e)
    for cname in e["corners"]:
        c = got.get(cname)
        if not isinstance(c, dict):
            plan["faults"].append("%s: no answer at the %s corner" % (mid, cname))
            continue
        cf = corner_faults(c.get("corner"), k["sections"][cname], k["supply_v"], r["temperature_c"])
        held, nf = None, []
        circuit = e["circuit"]
        if circuit == "device":
            nf, held = hold_device(k["devices"], k["scale"], r, c.get("netlist"))
        elif circuit == "resistor":
            nf, held = hold_resistor(k["resistor"], k["scale"], r, c.get("netlist"))
        elif circuit == "ring":
            rr = dict(r)
            rr["p_w_um"] = r["p_fingers"] * r["p_finger_w_um"]
            rr["n_w_um"] = r["n_fingers"] * r["n_finger_w_um"]
            nf, held = hold_ring(k["devices"], k["scale"], rr, c.get("netlist"))
        elif circuit == "pairs":
            nets = c.get("netlists") if isinstance(c.get("netlists"), dict) else {}
            held = {}
            for kind in ("nmos", "pmos"):
                f, h = hold_pairs(k["devices"], k["scale"], r, kind, r["copies"], nets.get(kind))
                nf += ["%s pairs: %s" % (kind, x) for x in f]
                held[kind] = h
        else:
            nf = ["circuit %r is not one this gate knows" % circuit]
        faults = ["%s: %s" % (cname, x) for x in cf + nf]
        plan["corners"][cname] = {"faults": faults, "held": held}
        if faults:
            continue
        corner = dict(c["corner"])
        name = "gateR-%s-%s" % (mid, cname)
        if circuit == "device":
            net = c["netlist"]
            jobs.append(((mid, cname, "main"), kit, corner, deck_current(net, held), None, ("gr_i",)))
            for i, sb in enumerate(r.get("second_bias", []) or []):
                jobs.append(((mid, cname, "bias%d" % i), kit, corner, deck_second_bias(net, held, val(sb["vds_v"])), None, ("gr_i",)))
            if "method_words" in e or r.get("threshold"):
                th = r.get("threshold") or {}
                sweep = val(th["sweep_v"]) if th else r["sweep_v"]
                drain = val(th["vds_v"]) if th else None
                deck, pts = deck_threshold(net, held, sweep, drain)
                plan["corners"][cname]["points"] = pts
                jobs.append(((mid, cname, "vt"), kit, corner, deck, None, tuple("gr_p%04d" % i for i in range(len(pts)))))
        elif circuit == "resistor":
            body = "\n".join(additions(auth, kit, "resistor", corner["process_section"], KITS_MOD[0]) + [deck_resistor(c["netlist"], held)])
            jobs.append(((mid, cname, "main"), kit, corner, body, None, ("gr_v1",) + (("gr_v2",) if held["t2"] != "0" else ())))
        elif circuit == "ring":
            jobs.append(((mid, cname, "main"), kit, corner, deck_ring(c["netlist"], held, r["tran"]), None, ("gr_ta", "gr_tb")))
        elif circuit == "pairs":
            target = r["current_per_square_a"] * r["w_um"] / r["l_um"]
            plan["target_a"] = target
            mm = additions(auth, kit, "mismatch", corner["process_section"], KITS_MOD[0])
            plan["mismatch_lines"] = mm
            for kind in ("nmos", "pmos"):
                h = held[kind]
                need = tuple("gr_t%03d" % i for i in range(len(h["devices"])))
                for s in r["seeds"]:
                    jobs.append(((mid, cname, "%s-seed%d" % (kind, s)), kit, corner, deck_pairs(c["netlists"][kind], h, kind, target, r["sweep_v"], mm), s, need))
                jobs.append(((mid, cname, "%s-off" % kind), kit, corner, deck_pairs(c["netlists"][kind], h, kind, target, r["sweep_v"], []), r["seeds"][0], need))
    return plan


def plan_drawn(d, auth, answer, jobs):
    k = auth["kits"][d["kit"]]
    plan = {"faults": []}
    c = answer.get("drawn", {}).get(d["name"]) if isinstance(answer, dict) else None
    if not isinstance(c, dict):
        plan["faults"].append("the work gave no answer for %s" % d["name"])
        return plan
    cf = corner_faults(c.get("corner"), k["sections"]["typical"], k["supply_v"], d["temperature_c"])
    nf, held = hold_device(k["devices"], k["scale"], d, c.get("netlist"))
    plan["faults"] = cf + nf
    if not plan["faults"]:
        jobs.append(((d["name"], "typical", "main"), d["kit"], dict(c["corner"]), deck_current(c["netlist"], held), None, ("gr_i",)))
    return plan


def simulate(jobs, spice, n):
    def one(job):
        key, kit, corner, body, seed, need = job
        name = "gateR-" + "-".join(key)
        try:
            return key, spice.run(kit, corner, body, name, cells=False, seed=seed, need=need).measures, None
        except Exception as exc:          # noqa: BLE001 - said by name
            return key, None, str(exc).splitlines()[0][:400]
    with ThreadPoolExecutor(max_workers=max(1, n)) as pool:
        return dict((r[0], (r[1], r[2])) for r in pool.map(one, jobs))


def fmt(x):
    return "%.6g" % x


def current_of(m, kind):
    """A device's drain current from i(drain source): an n device's current leaves the source's positive node (a
    negative i), a p device's enters it. Returns (magnitude, fault)."""
    i = m["gr_i"]
    ok = i < 0 if kind == "nmos" else i > 0
    return abs(i), (None if ok else "the drain current has the wrong sign (i = %.6g A) for a %s device" % (i, kind))


def judge_member(mid, m, auth, plan, results):
    tier = m["tier"]
    e = auth["members"][mid]
    r = resolve(e)
    line = m.get("line")
    units = auth["units"]
    for f in plan["faults"]:
        say("FAIL", tier, "%s: %s" % (mid, f))
    if plan["faults"]:
        return
    out = {}
    for cname, cp in plan["corners"].items():
        for f in cp["faults"]:
            say("FAIL", tier, "%s: netlist not held: %s" % (mid, f))
    if any(cp["faults"] for cp in plan["corners"].values()):
        return
    say("PASS", tier, "%s: netlist held at %s: the kit's %s, the row's size and bias, nothing else" % (
        mid, ", ".join(e["corners"]), e.get("model") or "/".join(sorted(e.get("models", {}).values()))))
    unit = line["unit"] if line else None
    for cname in e["corners"]:
        key = (mid, cname, "main")
        circuit = e["circuit"]
        if circuit == "pairs":
            continue
        meas, err = results.get(key, (None, "not run"))
        if err:
            say("FAIL", tier, "%s %s: the simulation failed: %s" % (mid, cname, err))
            continue
        if circuit == "device":
            mag, fault = current_of(meas, r["kind"])
            if fault:
                say("FAIL", tier, "%s %s: %s" % (mid, cname, fault))
                continue
            si = per_micron(mag, r["w_um"]) if r.get("divide_by_width") is True else mag
            if "method_words" in e:
                vt = threshold_of(mid, cname, plan, results, abs(r["vds_v"]), tier)
                if vt is None:
                    continue
                out[cname] = vt
                say("report", tier, "%s %s: drain current at the netlist's bias %s A" % (mid, cname, fmt(mag)))
            else:
                out[cname] = si
        elif circuit == "resistor":
            v = meas["gr_v1"] - meas.get("gr_v2", 0.0)
            ohms = v / plan["corners"][cname]["held"]["current"]
            out[cname] = ohms / (r["l_um"] / r["w_um"])
            say("report", tier, "%s %s: %s ohm between the terminals, %g drawn squares" % (mid, cname, fmt(ohms), r["l_um"] / r["w_um"]))
        elif circuit == "ring":
            out[cname] = ring_frequency(meas["gr_ta"], meas["gr_tb"], r["tran"]["last_rise"] - r["tran"]["first_rise"])
    if e["circuit"] == "pairs":
        judge_pairs(mid, m, r, plan, results, tier, line)
        return
    if len(out) != len(e["corners"]):
        return
    if line and line["kind"] == "inside":
        res = to_line_unit(out["typical"], unit, units)
        ok = inside(res, line)
        say("PASS" if ok else "FAIL", tier, "%s: %s %s at the typical corner, %s the line %s to %s %s" % (
            mid, fmt(res), unit, "inside" if ok else "OUTSIDE", fmt(line["min"]), fmt(line["max"]), unit))
        say("report", tier, "%s: ratio to %s: %.4f" % (mid, fmt(r["ratio_to"]), res / r["ratio_to"]))
        below, above = band_percent(line, r["band_reference"])
        say("report", tier, "%s: the band is %.1f %% below and %.1f %% above %s; the result is %+.1f %% from it" % (
            mid, below, above, fmt(r["band_reference"]), 100.0 * (res - r["band_reference"]) / r["band_reference"]))
    elif line and line["kind"] == "between_corners":
        s, t, f = (to_line_unit(out[c], unit, units) for c in ("slow", "typical", "fast"))
        ok = between(line["measured"], s, f)
        say("PASS" if ok else "FAIL", tier, "%s: measured %s %s %s slow %s and fast %s (typical %s)" % (
            mid, fmt(line["measured"]), unit, "lies between" if ok else "does NOT lie between", fmt(s), fmt(f), fmt(t)))
        if slow_wrong_side(s, t, f):
            say("report", tier, "%s: FINDING: the slow result %s is above the fast result %s" % (mid, fmt(s), fmt(f)))
        say("report", tier, "%s: ratio of measured to typical: %.4f" % (mid, line["measured"] / t))
        if r.get("specification") is not None:
            say("report", tier, "%s: typical over the specification's %s: %.4f" % (mid, fmt(r["specification"]), t / r["specification"]))
    elif line is None and "without_line" in e:
        for cname in e["corners"]:
            say("report", tier, "%s %s: %s MHz" % (mid, cname, fmt(out[cname] / 1e6)))
        say("report", tier, "%s: typical over the published %s MHz: %.4f" % (mid, fmt(r["ratio_to"]), out["typical"] / 1e6 / r["ratio_to"]))
        for b in e.get("beside", []):
            say("report", tier, "%s: beside it, the report's %s: typical over it %.4f" % (mid, b["words"], out["typical"] / 1e6 / val(b)))
    else:
        say("FAIL", tier, "%s: no line this gate judges (line %s), and authority.json does not name it as a member without "
            "a line: its result is not reported as if it had none" % (mid, json.dumps(line.get("kind") if isinstance(line, dict) else line)))
    for i, sb in enumerate(r.get("second_bias", []) or []):
        for cname in e["corners"]:
            meas, err = results.get((mid, cname, "bias%d" % i), (None, "not run"))
            if err:
                say("FAIL", tier, "%s %s: the simulation at the second bias failed: %s" % (mid, cname, err))
                continue
            mag, fault = current_of(meas, r["kind"])
            if fault:
                say("FAIL", tier, "%s %s: %s" % (mid, cname, fault))
                continue
            fig = mag * units[sb["unit"]]
            say("report", tier, "%s %s: with the drain at %s V: %s %s, against %s (ratio %.4f)" % (
                mid, cname, fmt(val(sb["vds_v"])), fmt(fig), sb["unit"], fmt(val(sb["measured"])), val(sb["measured"]) / fig))
    th = r.get("threshold")
    if th:
        for cname in e["corners"]:
            vt = threshold_of(mid, cname, plan, results, abs(val(th["vds_v"])), tier)
            if vt is not None:
                say("report", tier, "%s %s: threshold by the page's method %.4f V, against %s (ratio %.4f)" % (
                    mid, cname, vt, fmt(val(th["against"])), val(th["against"]) / vt))


def threshold_of(mid, cname, plan, results, vds, tier):
    meas, err = results.get((mid, cname, "vt"), (None, "not run"))
    if err:
        say("FAIL", tier, "%s %s: the threshold sweep failed: %s" % (mid, cname, err))
        return None
    pts = plan["corners"][cname]["points"]
    vs = plan["corners"][cname]["held"]["v"][plan["corners"][cname]["held"]["s"]]
    vg = [abs(p - vs) for p in pts]
    cur = [abs(meas["gr_p%04d" % k]) for k in range(len(pts))]
    try:
        vt, k, slope = threshold_max_slope(vg, cur, vds)
    except ValueError as exc:
        say("FAIL", tier, "%s %s: no threshold: %s" % (mid, cname, exc))
        return None
    say("report", tier, "%s %s: greatest slope %.6g A/V at |Vgs| %.3f V, current there %.6g A" % (mid, cname, slope, vg[k], cur[k]))
    return vt


def judge_pairs(mid, m, r, plan, results, tier, line):
    units_ok = True
    t_begin = time.monotonic()
    for kind in ("nmos", "pmos"):
        diffs, a_vals, b_vals, equal = [], [], [], 0
        failed = None
        for s in r["seeds"]:
            meas, err = results.get((mid, "typical", "%s-seed%d" % (kind, s)), (None, "not run"))
            if err:
                failed = err
                break
            n = len(plan["corners"]["typical"]["held"][kind]["devices"])
            vts = [meas["gr_t%03d" % i] for i in range(n)]
            for i in range(0, n, 2):
                a_vals.append(vts[i])
                b_vals.append(vts[i + 1])
                diffs.append(vts[i] - vts[i + 1])
                if vts[i] == vts[i + 1]:
                    equal += 1
        if failed:
            say("FAIL", tier, "%s %s: the Monte Carlo run failed: %s" % (mid, kind, failed))
            units_ok = False
            continue
        off, err = results.get((mid, "typical", "%s-off" % kind), (None, "not run"))
        if err:
            say("FAIL", tier, "%s %s: the run without the gate's mismatch line failed: %s" % (mid, kind, err))
            units_ok = False
            continue
        off_vals = [off["gr_t%03d" % i] for i in range(len(plan["corners"]["typical"]["held"][kind]["devices"]))]
        varied = spread(a_vals) > 0 and spread(b_vals) > 0 and equal == 0
        if not varied:
            say("FAIL", tier, "%s %s: FINDING for gf-s-match: the kit's models did not vary both devices of each pair (first's spread %.3g V, second's %.3g V, %d pairs equal)" % (
                mid, kind, spread(a_vals), spread(b_vals), equal))
            units_ok = False
            continue
        say("PASS", tier, "%s %s: both devices of every pair vary (first's spread %.2f mV, second's %.2f mV, no pair equal)" % (
            mid, kind, 1e3 * spread(a_vals), 1e3 * spread(b_vals)))
        flat = max(off_vals) - min(off_vals)
        say("PASS" if flat < 1e-9 else "FAIL", tier, "%s %s: without the gate's mismatch line every threshold is %s (range %.3g V): the line is what varies them" % (
            mid, kind, fmt(off_vals[0]), flat))
        sig = spread(diffs) * 1e3
        res = sig
        ok = inside(res, line)
        say("PASS" if ok else "FAIL", tier, "%s %s: one-sigma spread of the pair difference %.2f mV over %d pairs, %s the line %s to %s mV" % (
            mid, kind, res, len(diffs), "inside" if ok else "OUTSIDE", fmt(line["min"]), fmt(line["max"])))
        say("report", tier, "%s %s: ratio to %s mV: %.4f; mean difference %.2f mV" % (mid, kind, fmt(r["ratio_to"]), res / r["ratio_to"], 1e3 * statistics.mean(diffs)))
    n = len(r["seeds"]) * r["copies"]
    rel = 1.0 / math.sqrt(2.0 * (n - 1))
    say("report", tier, "%s: %d pairs of each kind; a one-sigma spread from %d samples has a relative standard error of %.1f %% "
        "(95 %% interval about +-%.1f %%); the band is +-20 %% of 25 mV, so a true spread within about %.1f %% of an end can read on either side of it" % (
            mid, n, n, 100 * rel, 196 * rel, 196 * rel))
    return units_ok


def judge_drawn(d, plan, results):
    for f in plan["faults"]:
        say("FAIL", "drawn", "%s: netlist not held: %s" % (d["name"], f))
    if plan["faults"]:
        return
    say("PASS", "drawn", "%s: netlist held: %s W %g um L %g um at the kit's supply" % (d["name"], d["kind"], d["w_um"], d["l_um"]))
    meas, err = results.get((d["name"], "typical", "main"), (None, "not run"))
    if err:
        say("FAIL", "drawn", "%s: the simulation failed: %s" % (d["name"], err))
        return
    mag, fault = current_of(meas, d["kind"])
    if fault:
        say("FAIL", "drawn", "%s: %s" % (d["name"], fault))
        return
    say("report", "drawn", "%s: drain current %s A (%s A for each micron); no line" % (d["name"], fmt(mag), fmt(mag / d["w_um"])))


def finish(a, began):
    counts = {}
    for verdict, part, _ in LINES:
        counts.setdefault(part, {"PASS": 0, "FAIL": 0, "report": 0})[verdict] += 1
    for part in PARTS:
        c = counts.get(part, {"PASS": 0, "FAIL": 0, "report": 0})
        print("count %s: %d PASS, %d FAIL, %d report" % (part, c["PASS"], c["FAIL"], c["report"]))
    print("the whole run in %d s" % round(time.monotonic() - began))
    failed = any(v == "FAIL" for v, _, _ in LINES)
    if a.only:
        print("part run (--only %s): no verdict" % a.only)
        return 1 if failed else 0
    print("GATE R: NOT PASSED" if failed else "GATE R: PASSED")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.path.insert(0, ROOT)
    sys.exit(main())
