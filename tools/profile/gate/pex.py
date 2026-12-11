#!/usr/bin/env python3
"""Experiment, not part of the verdict: the gf180mcu chain with the reference inverter's layout, extracted with its
parasitics, in place of the schematic netlist.

    python -I env/run -- python3 -I -B tools/profile/gate/pex.py

The kit's SPICE and CDL views of gf180mcu_fd_sc_mcu7t5v0__inv_1 are two transistors and nothing else (no capacitor,
no diffusion area or perimeter). Its layout view (libs.ref/.../mag/*.mag) is in the image, and Magic is too: the
layout is extracted here (tools/profile/gate/extract.tcl: extract all; ext2spice with every capacitance kept) into
a subcircuit with the same pins, and the chain of check 6 is run with it. Prints, for each corner, the schematic
chain, the extracted chain, and Liberty-derived delay; and the input capacitance of one input of each.
"""
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
for p in (ROOT, HERE):
    if p not in sys.path:
        sys.path.append(p)  # GA11 (WA10's finding 15): last, after Python's own directories, so a module planted at the tree's top is never taken for one of Python's

import libref   # noqa: E402
from sim import chain as spicechain   # noqa: E402  (the chain builder, moved to sim/chain.py in round 6)
from sim import kits, spice   # noqa: E402

KIT = "gf180mcuD"


def extract(cell, out_dir):
    pdk = os.environ.get("PDK_ROOT", "/foss/pdks")
    lib = os.path.join(pdk, KIT, "libs.ref", "gf180mcu_fd_sc_mcu7t5v0")
    env = dict(os.environ, CELL_DIR=os.path.join(lib, "mag"), CELL=cell, OUTDIR=out_dir)
    os.makedirs(out_dir, exist_ok=True)
    rc = os.path.join(pdk, KIT, "libs.tech", "magic", "gf180mcuD.magicrc")
    subprocess.run(["magic", "-dnull", "-noconsole", "-T", "gf180mcuD", "-rcfile", rc, os.path.join(HERE, "extract.tcl")],
                   env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL, timeout=300, check=True)
    return os.path.join(out_dir, cell + ".pex.spice")


def input_cap_ff(corner, c_lib_ff, delay_ps, name, prelude, cells):
    r = 10.0 * delay_ps * 1e-12 / (c_lib_ff * 1e-15)
    out = []
    for rising in (True, False):
        src, meas = (("pwl(0 0 1p {vdd})", ".meas tran t50 trig v(s) val='vdd/2' rise=1 targ v(a) val='vdd/2' rise=1") if rising
                     else ("pwl(0 {vdd} 1p 0)", ".meas tran t50 trig v(s) val='vdd/2' fall=1 targ v(a) val='vdd/2' fall=1"))
        body = list(prelude) + ["Vdd vdd 0 {vdd}", "Vss vss 0 0", "Vs s 0 " + src, "Rin s a %.6g" % r,
                                kits.inverter(KIT, "u", "a", "y", "vdd", "vss"), "Cl y 0 %.6gf" % (4 * c_lib_ff),
                                ".tran %.4gp %.4gp" % (delay_ps / 5.0, 60 * delay_ps), meas] + spicechain.CONTROL
        t50 = spice.run(KIT, corner, "\n".join(body), "%s_%s" % (name, "r" if rising else "f"), cells=cells, need=("t50",)).measures["t50"]
        out.append(t50 / (r * math.log(2.0)) * 1e15)
    return 0.5 * (out[0] + out[1])


def main():
    with open(os.path.join(HERE, "authority.json"), encoding="utf-8") as f:
        a = json.load(f)["kits"][KIT]
    pdk = os.environ.get("PDK_ROOT", "/foss/pdks")
    inv = a["reference_inverter"]
    pex = extract(inv["cell"], os.path.join(ROOT, "build", "pex", KIT))
    with open(pex, encoding="utf-8") as f:
        text = f.read()
    caps = [ln for ln in text.splitlines() if ln.startswith("C")]
    print("report  extracted %s: %d lines, %d capacitors between its nodes (totals %.4g fF), devices with ad/as/pd/ps: %d; the kit's SPICE and CDL views of the cell have 0 capacitors"
          % (inv["cell"], len(text.splitlines()), len(caps), sum(float(ln.split()[3].rstrip("f")) for ln in caps),
             sum(1 for ln in text.splitlines() if ln.startswith("X") and " ad=" in ln)))
    prelude = [".include %s" % pex]
    for cname in ("slow", "typical", "fast"):
        c = a["corners"][cname]
        corner = {key: c[key] for key in ("process_section", "supply_v", "temperature_c")}
        lib = libref.Lib(os.path.join(pdk, KIT, c["file"]))
        d = lib.fixed_point_fo4(inv["cell"], inv["input_pin"], inv["output_pin"])[0]
        cin = lib.pin_capacitance_pf(inv["cell"], inv["input_pin"]) * 1000.0
        parts = []
        for label, pre, cells in (("schematic", [], True), ("extracted", prelude, False)):
            row = []
            for variant in ("plain", "loaded", "twolevel"):
                r = spicechain.chain_delay(KIT, corner, d, "pex_%s_%s_%s" % (label, cname, variant), variant, 4.0 * cin, pre, cells)
                row.append("%s %.5g ps (%+.1f%%)" % (variant, r["mean_ps"], 100.0 * (r["mean_ps"] / d - 1.0)))
            ci = input_cap_ff(corner, cin, d, "pexcap_%s_%s" % (label, cname), pre, cells)
            parts.append("%s chain: %s; one input %.4g fF (%.2f of Liberty's %.4g)" % (label, ", ".join(row), ci, ci / cin, cin))
        print("report  %s %s (%s, %g V, %g C): Liberty-derived %.5g ps; %s" % (KIT, cname, corner["process_section"], corner["supply_v"], corner["temperature_c"], d, "; ".join(parts)))
        sys.stdout.flush()
    print("PEX: done (no verdict)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
