#!/usr/bin/env python3
"""Read again from the kit every figure of figures.json's "kit" table, at the file and line its source names, and
say whether figures.json holds the same (parcel F2, CS1).

    python3 -I -B cells/sampler/kit_figures.py        inside the pinned image (it reads PDK_ROOT)

The kit's files are untrusted data: they are opened as text and read, never executed or imported. Each figure is
printed with its file, its line number, the line itself and the file's sha256. Exit 0 when every figure is found at
its line and equals figures.json's; 1 otherwise, naming each that is not.
"""
import hashlib
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCALE = {"t": 1e12, "g": 1e9, "meg": 1e6, "k": 1e3, "m": 1e-3, "u": 1e-6, "n": 1e-9, "p": 1e-12, "f": 1e-15, "a": 1e-18}


def spice_number(text):
    """A SPICE number with an optional scale suffix ('740.00n', '1.12u', '0.15e-6'), in SI units."""
    m = re.match(r"^([-+]?(?:\d+\.?\d*|\.\d+)(?:e[-+]?\d+)?)(meg|[tgkmunpfa])?$", text, re.I)
    if not m:
        raise ValueError("%r is not a SPICE number" % text)
    return float(m.group(1)) * (SCALE[m.group(2).lower()] if m.group(2) else 1.0)


STD = "libs.ref/sg13g2_stdcell/spice/sg13g2_stdcell.spice"
DRC = "libs.tech/klayout/tech/drc/rule_decks/sg13g2_tech_default.json"
MOD = "libs.tech/ngspice/models/sg13g2_moslv_mod.lib"
MMOD = "libs.tech/ngspice/models/sg13g2_moslv_mod_mismatch.lib"
MM = "libs.tech/ngspice/models/sg13g2_moslv_mismatch.lib"

# (figure, file, line, pattern, how the match becomes figures.json's value). A pattern's first group is the figure.
READS = [
    ("models.n", STD, 620, r"^XN0 Y A VSS VSS (sg13_lv_nmos) ", str),
    ("models.p", STD, 621, r"^XP0 Y A VDD VDD (sg13_lv_pmos) ", str),
    ("reference_inverter.cell", STD, 619, r"^\.subckt (sg13g2_inv_1) Y A VDD VSS\s*$", str),
    ("reference_inverter.n_w_um", STD, 620, r"^XN0 Y A VSS VSS sg13_lv_nmos w=(\S+) ", lambda s: spice_number(s) * 1e6),
    ("reference_inverter.n_l_um", STD, 620, r"^XN0 Y A VSS VSS sg13_lv_nmos w=\S+ l=(\S+) ", lambda s: spice_number(s) * 1e6),
    ("reference_inverter.p_w_um", STD, 621, r"^XP0 Y A VDD VDD sg13_lv_pmos w=(\S+) ", lambda s: spice_number(s) * 1e6),
    ("reference_inverter.p_l_um", STD, 621, r"^XP0 Y A VDD VDD sg13_lv_pmos w=\S+ l=(\S+) ", lambda s: spice_number(s) * 1e6),
    ("min_l_um", DRC, 68, r'^\s*"Gat_a":\s*([0-9.]+),?\s*$', float),
    ("grid_um", DRC, 3, r'^\s*"grid":\s*([0-9.]+),?\s*$', float),
    ("min_w_um", MOD, 67, r"\bwmin=(\S+)", lambda s: spice_number(s) * 1e6),
    ("min_w_um", MOD, 156, r"\bwmin=(\S+)", lambda s: spice_number(s) * 1e6),
    ("avt_n_mv_um", MM, 20, r"^\.param sg13g2_lv_nmos_delvto_mm\s*=\s*(\S+)\s*$", lambda s: spice_number(s) * 1e3),
    ("avt_p_mv_um", MM, 25, r"^\.param sg13g2_lv_pmos_delvto_mm\s*=\s*(\S+)\s*$", lambda s: spice_number(s) * 1e3),
]
# Lines read for what they say of a figure's unit, not for a value: (what, file, line, pattern).
CONTEXT = [
    ("an n transistor's threshold sigma is avt over sqrt(m l w), w and l in um", MMOD, 87,
     r"delvto='agauss\(0, sg13g2_lv_nmos_delvto_mm/sqrt\(m\*l\*w\*1e12\)"),
    ("a p transistor's threshold sigma is avt over sqrt(m l w), w and l in um", MMOD, 173,
     r"delvto='agauss\(0, sg13g2_lv_pmos_delvto_mm/sqrt\(m\*l\*w\*1e12\)"),
    # the kit's other draws under mm_ok=1, which step 6 does not count (README.md, step 6)
    ("an n transistor's width is drawn too (dw)", MMOD, 78, r"w='agauss\(w, sg13g2_lv_nmos_dw_mm, "),
    ("an n transistor's length is drawn too (dl)", MMOD, 79, r"l='agauss\(l, sg13g2_lv_nmos_dl_mm, "),
    ("an n transistor's mobility factor is drawn too (factuo)", MMOD, 88,
     r"factuo='agauss\(1, sg13g2_lv_nmos_factuo_mm/sqrt\(m\*l\*w\*1e12\)"),
    ("a p transistor's width is drawn too (dw)", MMOD, 164, r"w='agauss\(w, sg13g2_lv_pmos_dw_mm, "),
    ("a p transistor's length is drawn too (dl)", MMOD, 165, r"l='agauss\(l, sg13g2_lv_pmos_dl_mm, "),
    ("a p transistor's mobility factor is drawn too (factuo)", MMOD, 174,
     r"factuo='agauss\(1, sg13g2_lv_pmos_factuo_mm/sqrt\(m\*l\*w\*1e12\)"),
    # the lines above are the branch of a transistor with an odd ng; these choose the branch, and these are the other
    # branch's (an even ng: r1 to r4, pu_p, pu_n, pd_p and pd_n on the record), the same four draws
    ("an n transistor of odd ng takes lines 77 to 88, of even ng lines 90 to 101", MMOD, 76,
     r"^\s*\.if \(floor\(floor\(ng/2\+0\.501\)\*2\+0\.001\) != ng\)\s*$"),
    ("an n transistor of even ng: its width is drawn (dw)", MMOD, 91, r"w='agauss\(w, sg13g2_lv_nmos_dw_mm, "),
    ("an n transistor of even ng: its length is drawn (dl)", MMOD, 92, r"l='agauss\(l, sg13g2_lv_nmos_dl_mm, "),
    ("an n transistor of even ng: its threshold sigma is avt over sqrt(m l w)", MMOD, 100,
     r"delvto='agauss\(0, sg13g2_lv_nmos_delvto_mm/sqrt\(m\*l\*w\*1e12\)"),
    ("an n transistor of even ng: its mobility factor is drawn (factuo)", MMOD, 101,
     r"factuo='agauss\(1, sg13g2_lv_nmos_factuo_mm/sqrt\(m\*l\*w\*1e12\)"),
    ("a p transistor of odd ng takes lines 163 to 174, of even ng lines 176 to 187", MMOD, 162,
     r"^\s*\.if \(floor\(floor\(ng/2\+0\.501\)\*2\+0\.001\) != ng\)\s*$"),
    ("a p transistor of even ng: its width is drawn (dw)", MMOD, 177, r"w='agauss\(w, sg13g2_lv_pmos_dw_mm, "),
    ("a p transistor of even ng: its length is drawn (dl)", MMOD, 178, r"l='agauss\(l, sg13g2_lv_pmos_dl_mm, "),
    ("a p transistor of even ng: its threshold sigma is avt over sqrt(m l w)", MMOD, 186,
     r"delvto='agauss\(0, sg13g2_lv_pmos_delvto_mm/sqrt\(m\*l\*w\*1e12\)"),
    ("a p transistor of even ng: its mobility factor is drawn (factuo)", MMOD, 187,
     r"factuo='agauss\(1, sg13g2_lv_pmos_factuo_mm/sqrt\(m\*l\*w\*1e12\)"),
]


def figure(fig, path):
    node = fig["kit"]
    for part in path.split("."):
        node = node[part]
    return node["value"]


def main():
    root = os.environ.get("PDK_ROOT")
    if not root:
        print("FAIL  PDK_ROOT is not set: run this inside the pinned image")
        return 1
    kit = os.path.join(root, "ihp-sg13g2")
    with io.open(os.path.join(HERE, "figures.json"), encoding="utf-8") as f:
        fig = json.load(f)
    cache = {}

    def line_of(rel, n):
        if rel not in cache:
            with io.open(os.path.join(kit, rel), "rb") as f:
                data = f.read()
            cache[rel] = (data.decode("utf-8", "replace").split("\n"), hashlib.sha256(data).hexdigest())
        lines, _ = cache[rel]
        return lines[n - 1] if 0 < n <= len(lines) else None

    bad = 0
    for path, rel, n, pat, how in READS:
        text = line_of(rel, n)
        m = re.search(pat, text or "")
        want = figure(fig, path)
        if not m:
            print("FAIL  %s: %s line %d does not hold it: %r" % (path, rel, n, text))
            bad += 1
            continue
        got = how(m.group(1))
        same = got == want if isinstance(want, str) else abs(got - want) <= 1e-9 * max(1.0, abs(want))
        print("%s  %s = %r (figures.json %r): %s line %d: %s" % ("OK  " if same else "FAIL", path, got, want, rel, n, text.strip()))
        bad += not same
    for what, rel, n, pat in CONTEXT:
        text = line_of(rel, n)
        ok = bool(re.search(pat, text or ""))
        print("%s  %s: %s line %d: %s" % ("OK  " if ok else "FAIL", what, rel, n, (text or "").strip()))
        bad += not ok
    for rel in sorted(cache):
        print("      sha256 %s  %s" % (cache[rel][1], rel))
    print("kit figures: %d read, %d not as figures.json holds them" % (len(READS) + len(CONTEXT), bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
