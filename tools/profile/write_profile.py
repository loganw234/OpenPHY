#!/usr/bin/env python3
"""Write a kit's process profile from the kit's own files.

    python3 -I -B tools/profile/write_profile.py KIT OUT.json

KIT is a kit of env/kits.json (ihp-sg13g2, sky130A, gf180mcuD). It runs inside the pinned image (PDK_ROOT set, ngspice
on the PATH) and writes OUT.json, which spec/profile.py loads; it exits 0, or non-zero with its reason on standard
error and no file written. It finds its own files by the path of this file, never by the working directory.

What it writes, and from what (tools/profile/README.md says the same at more length):
- corners: the three corners of gate A's README ("The corners, fixed here"): which Liberty file, which process section
  of sim/kits.py, and the supply and temperature, which are read from the file's own header (nom_voltage,
  nom_temperature) and must be the README's;
- files: the three timing files, the technology LEF and the cells' SPICE netlist, each by its path under the kit's root
  and the sha256 of its bytes as read now;
- reference_inverter: the kit's inv_1, and its input pin's capacitance in the slow corner's file;
- gate_delay_ps: at each corner, the contract's fixed point read on that corner's Liberty tables by liberty.py;
- chain_delay_ps: at each corner, the reference inverter's delay in the chain gate A's README defines, run by a deck
  this file writes from the README's words through sim/spice.py (the one runner): not sim/chain.py;
- metals: each routing layer of the technology LEF, with the figures the LEF states for it;
- devices: the models of the reference inverter's two transistors, from the cells' SPICE netlist.
Nothing in it is copied from gate A's directory, a kept run or a brief: every figure is read or computed here, now.
"""
import decimal
import hashlib
import importlib.util
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def sibling(name):
    """A module of this directory, loaded by its path. Not by name: under `python3 -I` this directory is not on the
    path, and the image holds a module of its own named `liberty` (measured on aibox, 2026-12-14), which a plain
    `import liberty` would take."""
    spec = importlib.util.spec_from_file_location("parcel_a_" + name, os.path.join(HERE, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


liberty = sibling("liberty")


def tree_spice():
    """sim/spice.py of this tree (it imports `sim.kits` by name, so the tree's top is put first on the path for the
    import); refused if what is found is not the tree's own file."""
    if sys.path[:1] != [ROOT]:
        sys.path.insert(0, ROOT)
    from sim import spice
    got = os.path.realpath(spice.__file__)
    want = os.path.realpath(os.path.join(ROOT, "sim", "spice.py"))
    if got != want:
        raise ProfileFault("the SPICE runner found is %s, not the tree's %s" % (got, want))
    return spice

WRITTEN_BY = "tools/profile/write_profile.py (parcel A)"
CORNERS = ("slow", "typical", "fast")

# The contract's corners (gate A's README, "The corners, fixed here"), with the kit's own Liberty file for each: the file
# whose header states that supply and temperature. The process section is sim/kits.py's name for the models.
KITS = {
    "ihp-sg13g2": {
        "library": "sg13g2_stdcell",
        "inverter": "sg13g2_inv_1",
        "corners": {
            "slow": ("sg13g2_stdcell_slow_1p08V_125C.lib.gz", "ss", 1.08, 125.0),
            "typical": ("sg13g2_stdcell_typ_1p20V_25C.lib.gz", "tt", 1.2, 25.0),
            "fast": ("sg13g2_stdcell_fast_1p32V_m40C.lib.gz", "ff", 1.32, -40.0),
        },
        "timing_dir": "libs.ref/sg13g2_stdcell/lib",
        "lef": "libs.ref/sg13g2_stdcell/lef/sg13g2_tech.lef",
        "spice": "libs.ref/sg13g2_stdcell/spice/sg13g2_stdcell.spice",
        "chain_note": "",
    },
    "sky130A": {
        "library": "sky130_fd_sc_hd",
        "inverter": "sky130_fd_sc_hd__inv_1",
        "corners": {
            "slow": ("sky130_fd_sc_hd__ss_100C_1v60.lib.gz", "ss", 1.6, 100.0),
            "typical": ("sky130_fd_sc_hd__tt_025C_1v80.lib.gz", "tt", 1.8, 25.0),
            "fast": ("sky130_fd_sc_hd__ff_n40C_1v95.lib.gz", "ff", 1.95, -40.0),
        },
        "timing_dir": "libs.ref/sky130_fd_sc_hd/lib",
        "lef": "libs.ref/sky130_fd_sc_hd/techlef/sky130_fd_sc_hd__nom.tlef",
        "spice": "libs.ref/sky130_fd_sc_hd/spice/sky130_fd_sc_hd.spice",
        "chain_note": "",
    },
    "gf180mcuD": {
        "library": "gf180mcu_fd_sc_mcu7t5v0",
        "inverter": "gf180mcu_fd_sc_mcu7t5v0__inv_1",
        "corners": {
            "slow": ("gf180mcu_fd_sc_mcu7t5v0__ss_125C_4v50.lib.gz", "ss", 4.5, 125.0),
            "typical": ("gf180mcu_fd_sc_mcu7t5v0__tt_025C_5v00.lib.gz", "typical", 5.0, 25.0),
            "fast": ("gf180mcu_fd_sc_mcu7t5v0__ff_n40C_5v50.lib.gz", "ff", 5.5, -40.0),
        },
        "timing_dir": "libs.ref/gf180mcu_fd_sc_mcu7t5v0/lib",
        "lef": "libs.ref/gf180mcu_fd_sc_mcu7t5v0/techlef/gf180mcu_fd_sc_mcu7t5v0__nom.tlef",
        "spice": "libs.ref/gf180mcu_fd_sc_mcu7t5v0/spice/gf180mcu_fd_sc_mcu7t5v0.spice",
        "chain_note": ("The kit's SPICE view of the cell is a schematic with no parasitics, and its Liberty tables were "
                       "characterised with them: this figure is optimistic, is not the kit's speed, and may not be quoted as it "
                       "(gate A reports this kit's SPICE with no line, spice_report_only)."),
    },
}


class ProfileFault(Exception):
    """A reason the profile cannot be written, named."""


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def quantity(value, unit, standing, source, corner=None, note=None):
    q = {"value": value, "unit": unit, "standing": standing, "source": source}
    if corner is not None:
        q["corner"] = corner
    if note:
        q["note"] = note
    return q


# ------------------------------------------------------------------ the fixed point

def fixed_point(lib, cell, inp, out):
    """The contract's delay on one file: L = 4 x the input pin's capacitance; the steady slews (s_r, s_f) with
    s_r = rise_transition(s_f, L) and s_f = fall_transition(s_r, L); the mean of cell_rise(s_f, L) and
    cell_fall(s_r, L). Returns a dict of the figures, in ps and fF."""
    cin = lib.pin_capacitance_ff(cell, inp)
    load = 4.0 * cin
    rt = lib.table(cell, out, inp, "rise_transition")
    ft = lib.table(cell, out, inp, "fall_transition")
    cr = lib.table(cell, out, inp, "cell_rise")
    cf = lib.table(cell, out, inp, "cell_fall")
    slews = rt.axes[rt.variables.index(liberty.AXIS_SLEW)]
    s_f = slews[len(slews) // 2]            # a start inside the table; the iteration forgets it
    s_r = rt.at(s_f, load)
    turns = 0
    while True:
        turns += 1
        if turns > 10000:
            raise ProfileFault("%s: the steady slews did not settle in 10000 turns" % lib.path)
        s_f_new = ft.at(s_r, load)
        s_r_new = rt.at(s_f_new, load)
        moved = max(abs(s_f_new - s_f), abs(s_r_new - s_r))
        s_f, s_r = s_f_new, s_r_new
        if moved <= 1e-12 * max(s_f, s_r):
            break
    rise = cr.at(s_f, load)
    fall = cf.at(s_r, load)
    return {"delay_ps": 0.5 * (rise + fall), "rise_ps": rise, "fall_ps": fall, "slew_rise_ps": s_r, "slew_fall_ps": s_f,
            "load_ff": load, "cin_ff": cin, "turns": turns}


# ------------------------------------------------------------------ the chain

def subckt_pins(netlist_text, cell):
    """The pins of the cell's .subckt line (continuation lines joined), and its device lines."""
    lines = netlist_text.splitlines()
    for i, line in enumerate(lines):
        m = re.match(r"^\s*\.subckt\s+(\S+)(.*)$", line, re.I)
        if not m or m.group(1) != cell:
            continue
        head = m.group(2)
        j = i + 1
        while j < len(lines) and lines[j].lstrip().startswith("+"):
            head += " " + lines[j].lstrip()[1:]
            j += 1
        pins = [p for p in head.split() if "=" not in p]
        body = []
        while j < len(lines) and not re.match(r"^\s*\.ends\b", lines[j], re.I):
            text = lines[j].strip()
            if text and not text.startswith("*"):
                body.append(text)
            j += 1
        return pins, body
    raise ProfileFault("the cells' netlist has no .subckt %s" % cell)


POWER = {"primary_power": "vdd", "nwell": "vdd", "primary_ground": "vss", "pwell": "vss"}
POWER_BY_NAME = {"VDD": "vdd", "VPWR": "vdd", "VPB": "vdd", "VNW": "vdd", "VSS": "vss", "VGND": "vss", "VNB": "vss", "VPW": "vss"}


def pin_roles(lib, cell, pins, inp, out):
    """{netlist pin: 'inp', 'out', 'vdd' or 'vss'}: the Liberty pins by name; a supply pin by the Liberty cell's pg_pin
    of that name where it has one (its pg_type), else by the supply names the three kits use (POWER_BY_NAME); a pg_pin
    and the name that disagree are refused, as is a pin neither knows."""
    pg = {}
    for g in lib.cell(cell).sub("pg_pin"):
        kind = g.one("pg_type")
        if kind in POWER:
            pg[g.name()] = POWER[kind]
    roles = {}
    for p in pins:
        if p == inp:
            roles[p] = "inp"
        elif p == out:
            roles[p] = "out"
        elif p in pg:
            if p in POWER_BY_NAME and POWER_BY_NAME[p] != pg[p]:
                raise ProfileFault("%s: the Liberty cell's pg_pin %s is on %s, and its name says %s" % (cell, p, pg[p], POWER_BY_NAME[p]))
            roles[p] = pg[p]
        elif p in POWER_BY_NAME:
            roles[p] = POWER_BY_NAME[p]
        else:
            raise ProfileFault("%s: the netlist's pin %s is neither the input, the output nor a supply this command knows" % (cell, p))
    for need in ("inp", "out", "vdd", "vss"):
        if need not in roles.values():
            raise ProfileFault("%s: no pin of the netlist is %s" % (cell, need))
    return roles


def instance(name, cell, pins, roles, nets):
    """One instance line of the cell: nets maps 'inp', 'out', 'vdd', 'vss' to the node each pin goes to."""
    return "X%s %s %s" % (name, " ".join(nets[roles[p]] for p in pins), cell)


def chain_body(cell, pins, roles, supply_v, scale_ps):
    """The chain of gate A's README ("The chain, defined"), written here from its words: nine drivers d0..d8, driver i
    from node n<i> to n<i+1>; three copies l<i>_<j> on each n<i+1>, each driving three copies m<i>_<j>_<q> that drive
    nothing; one rising edge on n0 from 4T to 5T; .tran T/40 31T; each stage timed from its input's to its output's
    crossing of half the supply."""
    T = float(scale_ps)
    half = supply_v / 2.0
    lines = ["Vdd vdd 0 {vdd}", "Vss vss 0 0", "Vin n0 0 pwl(0 0 %.4gp 0 %.4gp {vdd})" % (4 * T, 5 * T)]
    for i in range(9):
        lines.append(instance("d%d" % i, cell, pins, roles, {"inp": "n%d" % i, "out": "n%d" % (i + 1), "vdd": "vdd", "vss": "vss"}))
    for i in range(9):
        for j in range(3):
            lines.append(instance("l%d_%d" % (i, j), cell, pins, roles, {"inp": "n%d" % (i + 1), "out": "x%d_%d" % (i, j), "vdd": "vdd", "vss": "vss"}))
            for q in range(3):
                lines.append(instance("m%d_%d_%d" % (i, j, q), cell, pins, roles,
                                      {"inp": "x%d_%d" % (i, j), "out": "y%d_%d_%d" % (i, j, q), "vdd": "vdd", "vss": "vss"}))
    lines.append(".tran %.4gp %.4gp" % (T / 40.0, 31.0 * T))
    for k in range(1, 9):
        first, second = ("fall", "rise") if k % 2 == 1 else ("rise", "fall")
        lines.append(".meas tran stage%d trig v(n%d) val=%.10g %s=1 targ v(n%d) val=%.10g %s=1" % (k, k, half, first, k + 1, half, second))
    lines += [".control", "set num_threads=1", ".endc"]
    return "\n".join(lines)


def run_chain(kit, corner, cell, pins, roles, scale_ps):
    spice = tree_spice()
    body = chain_body(cell, pins, roles, corner["supply_v"], scale_ps)
    need = ["stage%d" % k for k in range(1, 9)]
    r = spice.run(kit, corner, body, "PA_chain_%s_%s" % (kit, corner["name"]), cells=True, need=need)
    d = dict((k, r.measures["stage%d" % k] * 1e12) for k in range(1, 9))
    rise, fall = d[5], d[6]
    settled = max(max(abs(d[k] - rise) / rise for k in (3, 7)), abs(d[4] - fall) / fall) * 100.0
    return {"mean_ps": 0.5 * (rise + fall), "rise_ps": rise, "fall_ps": fall, "settled_pct": settled}


# ------------------------------------------------------------------ the LEF

_LEF_TOKEN = re.compile(r'"[^"]*"|;|#[^\n]*|[^\s;"#]+')


def lef_tokens(text):
    """[(token, line)]: quoted strings whole, over lines too (a ';' or '#' in one is part of it; LEF58 properties
    are such strings), '#' to the end of a line left out. Anything between two tokens that is not blank (a quote never
    closed) is refused."""
    out = []
    line = 1
    last = 0
    end = 0
    for m in _LEF_TOKEN.finditer(text):
        if text[end:m.start()].strip():
            raise ProfileFault("the LEF has text this command cannot read at line %d: %r" % (text.count("\n", 0, end) + 1, text[end:m.start()][:40]))
        end = m.end()
        line += text.count("\n", last, m.start())
        last = m.start()
        tok = m.group()
        if tok.startswith("#"):
            continue
        out.append((tok, line))
    if text[end:].strip():
        raise ProfileFault("the LEF has text this command cannot read at line %d: %r" % (text.count("\n", 0, end) + 1, text[end:][:40]))
    return out


def lef_layers(text):
    """[(name, type, [(statement words, line of its first word)])] for each LAYER name ... END name block. A block
    begins with LAYER at the start of a statement and a name with no ';' after it ('LAYER name ;' inside a VIA or a
    rule names a layer and opens nothing). Its statements end with ';'; its END line, which has none, is 'END' and
    the layer's name at the start of a statement."""
    toks = lef_tokens(text)
    out = []
    n = len(toks)
    i = 0
    while i < n:
        if toks[i][0] == "PROPERTYDEFINITIONS" and _block_start(toks, i):
            # its statements name an object type first ('LAYER name REAL ;'): none of them opens a layer
            j = i + 1
            while j + 1 < n and not (toks[j][0] == "END" and toks[j + 1][0] == "PROPERTYDEFINITIONS" and toks[j - 1][0] == ";"):
                j += 1
            if j + 1 >= n:
                raise ProfileFault("the LEF's PROPERTYDEFINITIONS (line %d) has no END PROPERTYDEFINITIONS" % toks[i][1])
            i = j + 2
            continue
        if not (toks[i][0] == "LAYER" and _block_start(toks, i) and i + 2 < n and toks[i + 1][0] != ";" and toks[i + 2][0] != ";"):
            i += 1
            continue
        name, line = toks[i + 1][0], toks[i][1]
        j = i + 2
        statements, words, first = [], [], None
        while j < n:
            t, ln = toks[j]
            if t == "END" and j + 1 < n and toks[j + 1][0] == name and not words:
                break
            if t == ";":
                statements.append((words, first))
                words, first = [], None
            else:
                if first is None:
                    first = ln
                words.append(t)
            j += 1
        if j >= n:
            raise ProfileFault("the LEF's LAYER %s (line %d) has no END %s" % (name, line, name))
        kinds = [s for s, _ in statements if s and s[0] == "TYPE"]
        out.append((name, kinds[0][1] if len(kinds) == 1 and len(kinds[0]) == 2 else None, [s for s in statements if s[0]]))
        i = j + 2
    return out


def _block_start(toks, i):
    """True when the token at i begins a statement: the file's first, or after a ';', or after the name ending a
    block (END name)."""
    if i == 0:
        return True
    prev = toks[i - 1][0]
    if prev == ";":
        return True
    return i >= 2 and toks[i - 2][0] == "END"


def lef_units(text):
    """The LEF's UNITS factors for capacitance and resistance must be 1 (or absent): its figures are then in pF and
    ohm."""
    m = re.search(r"^\s*UNITS\b(.*?)^\s*END\s+UNITS\b", text, re.M | re.S)
    if not m:
        return
    for kind, unit in (("CAPACITANCE", "PICOFARADS"), ("RESISTANCE", "OHMS")):
        u = re.search(r"^\s*%s\s+(\S+)\s+(\S+)\s*;" % kind, m.group(1), re.M)
        if u and (u.group(1) != unit or decimal.Decimal(u.group(2)) != 1):
            raise ProfileFault("the LEF's UNITS give %s %s %s; this command reads only %s 1" % (kind, u.group(1), u.group(2), unit))


LEF_FIGURES = (
    # (key, the statement's words before the figure, unit, factor from the LEF's unit). Only a statement of exactly
    # these words and one number is read: `SPACING 0.28 RANGE ...` or a SPACINGTABLE is not a plain spacing.
    ("min_width_um", ("WIDTH",), "um", "1"),
    ("min_space_um", ("SPACING",), "um", "1"),
    ("thickness_um", ("THICKNESS",), "um", "1"),
    ("sheet_resistance_ohm_sq", ("RESISTANCE", "RPERSQ"), "ohm/sq", "1"),
    ("area_cap_af_um2", ("CAPACITANCE", "CPERSQDIST"), "aF/um2", "1e6"),
    ("edge_cap_af_um", ("EDGECAPACITANCE",), "aF/um", "1e6"),
)


def metals(lef_rel, text):
    lef_units(text)
    out = []
    for name, kind, statements in lef_layers(text):
        if kind != "ROUTING":
            continue
        if any(m["name"] == name for m in out):
            raise ProfileFault("the LEF %s defines the routing layer %s twice" % (lef_rel, name))
        m = {"name": name}
        for key, head, unit, factor in LEF_FIGURES:
            got = [(s, n) for s, n in statements if tuple(s[:len(head)]) == head and len(s) == len(head) + 1]
            if not got:
                continue
            try:
                figures = set(decimal.Decimal(s[-1]) for s, _ in got)
            except decimal.InvalidOperation:
                raise ProfileFault("the LEF's LAYER %s: %s is not followed by a number" % (name, " ".join(head)))
            if len(figures) > 1:
                raise ProfileFault("the LEF's LAYER %s gives %s %d times, with %s" % (name, " ".join(head), len(got), sorted(figures)))
            words, line = got[0]
            value = float(decimal.Decimal(words[-1]) * decimal.Decimal(factor))
            m[key] = quantity(value, unit, "read once", "%s line %d: %s ;" % (lef_rel, line, " ".join(words)),
                              note=None if factor == "1" else "the LEF's figure in pF times %s" % factor)
        out.append(m)
    if not out:
        raise ProfileFault("the LEF %s has no routing layer" % lef_rel)
    return out


# ------------------------------------------------------------------ the profile

def devices(cell, body, roles, pins):
    """The models of the inverter's two transistors: the n-channel device has its bulk on the ground side, the p-channel
    on the supply side."""
    found = {}
    by_role = dict((p, roles[p]) for p in pins)
    for line in body:
        words = line.split()
        if not words or words[0][0].upper() not in "XM":
            continue
        plain = [w for w in words[1:] if "=" not in w]
        if len(plain) != 5:
            raise ProfileFault("%s: the device line %r is not four nodes and a model" % (cell, line))
        bulk, model = plain[3], plain[4]
        side = by_role.get(bulk)
        key, kind = {"vss": ("inverter_nmos", "n"), "vdd": ("inverter_pmos", "p")}.get(side, (None, None))
        if key is None or key in found:
            raise ProfileFault("%s: the device line %r has its bulk on %s" % (cell, line, bulk))
        found[key] = {"model": model, "note": "the model of the reference inverter's %s-channel transistor in its own netlist" % kind}
    if sorted(found) != ["inverter_nmos", "inverter_pmos"]:
        raise ProfileFault("%s: the netlist does not give one n-channel and one p-channel transistor" % cell)
    return dict(sorted(found.items()))


def build(kit, pdk_root, chain=True):
    """The profile as a dict. chain=False leaves chain_delay_ps out and starts no simulator (the tests use it for every
    other figure; the command always simulates)."""
    if kit not in KITS:
        raise ProfileFault("no kit named %r (this command knows %s)" % (kit, ", ".join(sorted(KITS))))
    k = KITS[kit]
    base = os.path.join(pdk_root, kit)
    cell = k["inverter"]
    files, corners, libs = [], {}, {}
    for cname in CORNERS:
        fname, section, supply, temp = k["corners"][cname]
        rel = "%s/%s" % (k["timing_dir"], fname)
        path = os.path.join(base, rel)
        lib = liberty.Library(path)
        libs[cname] = (lib, rel)
        v, t = lib.number("nom_voltage"), lib.number("nom_temperature")
        if v != supply or t != temp:
            raise ProfileFault("%s says %g V and %g C; the corner %s is %g V and %g C" % (rel, v, t, cname, supply, temp))
        for attr in ("input_threshold_pct_rise", "input_threshold_pct_fall", "output_threshold_pct_rise", "output_threshold_pct_fall"):
            if lib.number(attr) != 50.0:
                raise ProfileFault("%s: %s is %g; the contract's delay and the chain are at 50 percent" % (rel, attr, lib.number(attr)))
        corners[cname] = {"process_section": section, "supply_v": v, "temperature_c": t,
                          "source": "%s: nom_voltage and nom_temperature of its header; process section %s of sim/kits.py, as gate A's README names it" % (rel, section)}
        files.append({"path": rel, "sha256": sha256_of(path), "role": "Liberty timing file, %s corner" % cname})
    # the inverter's pins, from the slow file, the same in every file
    pins_by_dir = {}
    for cname in CORNERS:
        lib = libs[cname][0]
        got = {}
        for g in lib.cell(cell).sub("pin"):
            for n in g.names():
                got.setdefault(g.one("direction"), []).append(n)
        if cname == "slow":
            pins_by_dir = got
        elif got != pins_by_dir:
            raise ProfileFault("%s: the pins of %s are not the slow file's" % (libs[cname][1], cell))
    if len(pins_by_dir.get("input", [])) != 1 or len(pins_by_dir.get("output", [])) != 1:
        raise ProfileFault("%s is not one input and one output: %r" % (cell, pins_by_dir))
    inp, out = pins_by_dir["input"][0], pins_by_dir["output"][0]

    lef_rel, spice_rel = k["lef"], k["spice"]
    with io.open(os.path.join(base, lef_rel), encoding="utf-8", errors="replace") as f:
        lef_text = f.read()
    with io.open(os.path.join(base, spice_rel), encoding="utf-8", errors="replace") as f:
        netlist = f.read()
    files.append({"path": lef_rel, "sha256": sha256_of(os.path.join(base, lef_rel)), "role": "technology LEF: the metals"})
    files.append({"path": spice_rel, "sha256": sha256_of(os.path.join(base, spice_rel)), "role": "the cells' SPICE netlist: the chain's cell and the devices"})

    pins, body = subckt_pins(netlist, cell)
    roles = pin_roles(libs["slow"][0], cell, pins, inp, out)

    gate, chains = {}, {}
    fps = {}
    for cname in CORNERS:
        lib, rel = libs[cname]
        fp = fixed_point(lib, cell, inp, out)
        fps[cname] = fp
        gate[cname] = quantity(fp["delay_ps"], "ps", "computed",
                               "%s: the fixed point of %s's tables at four times its input pin's %.6g fF, read by tools/profile/liberty.py" % (rel, cell, fp["cin_ff"]),
                               corner=cname,
                               note="the mean of cell_rise %.6g ps and cell_fall %.6g ps at the steady slews %.6g ps (rising output) and %.6g ps (falling output)"
                               % (fp["rise_ps"], fp["fall_ps"], fp["slew_rise_ps"], fp["slew_fall_ps"]))
    for cname in (CORNERS if chain else ()):
        corner = dict(corners[cname])
        corner["name"] = cname
        r = run_chain(kit, corner, cell, pins, roles, fps[cname]["delay_ps"])
        off = 100.0 * (r["mean_ps"] / fps[cname]["delay_ps"] - 1.0)
        note = ("the mean of stage 5 (output rising, %.6g ps) and stage 6 (output falling, %.6g ps) of nine; stages 3, 4 and 7 "
                "within %.2f percent of them; %+.1f percent from gate_delay_ps at this corner" % (r["rise_ps"], r["fall_ps"], r["settled_pct"], off))
        if k["chain_note"]:
            note += ". " + k["chain_note"]
        chains[cname] = quantity(r["mean_ps"], "ps", "simulated",
                                "the chain of gate A's README (\"The chain, defined\"), a deck of tools/profile/write_profile.py run by sim/spice.py "
                                "at the corner's process section, supply and temperature, the edge scaled by gate_delay_ps", corner=cname, note=note)
    slow_lib, slow_rel = libs["slow"]
    cin = fps["slow"]["cin_ff"]
    profile = {
        "schema_version": 1,
        "kit": kit,
        "written_by": WRITTEN_BY,
        "files": files,
        "corners": corners,
        "supplies": {
            "core_v": quantity(corners["typical"]["supply_v"], "V", "read once", "the typical corner's file, %s: nom_voltage" % libs["typical"][1]),
        },
        "reference_inverter": {
            "library": k["library"],
            "cell": cell,
            "input_cap_ff": quantity(cin, "fF", "confirmed", "%s: the capacitance of pin %s of %s, read by tools/profile/liberty.py" % (slow_rel, inp, cell), corner="slow",
                                     note="confirmed in the sense of spec/standings.json's second clause: gate A's check 1d holds this reader's pin "
                                          "capacitances in this file to the lead's hand reading; the word stands only where that check has passed"),
        },
        "gate_delay_ps": gate,
        "metals": metals(lef_rel, lef_text),
        "devices": devices(cell, body, roles, pins),
        "notes": [
            "Written by tools/profile/write_profile.py from the kit's own files; tools/profile/README.md says how each figure is read and what checks it.",
            "gate_delay_ps is the contract's Liberty figure (the fixed point of the inverter's tables at four times its input capacitance); "
            "chain_delay_ps is the same inverter in gate A's SPICE chain, on the kit's own cell netlist and models.",
        ],
    }
    if chain:
        profile["chain_delay_ps"] = whole_chain(chains)
    return profile


def whole_chain(chains):
    """The chain's figures, refused unless they are at the three corners (a test holds the refusal: the loop above
    always gives all three)."""
    if sorted(chains) != sorted(CORNERS):
        raise ProfileFault("the chain was simulated at %r, not at the three corners" % sorted(chains))
    return chains


def main(argv):
    if len(argv) != 3:
        sys.stderr.write("usage: write_profile.py KIT OUT.json\n")
        return 2
    kit, out = argv[1], argv[2]
    pdk = os.environ.get("PDK_ROOT")
    if not pdk or not os.path.isdir(pdk):
        sys.stderr.write("write_profile.py: PDK_ROOT is not set to a directory (run it inside the image)\n")
        return 2
    try:
        profile = build(kit, pdk)
    except (ProfileFault, liberty.LibertyError) as exc:
        sys.stderr.write("write_profile.py: %s: %s\n" % (kit, exc))
        return 1
    text = json.dumps(profile, indent=2, ensure_ascii=True) + "\n"
    with io.open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
