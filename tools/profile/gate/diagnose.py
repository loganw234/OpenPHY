#!/usr/bin/env python3
"""What lies behind the SPICE check's figures: not part of the verdict, kept as controls/diagnose.txt.

    python -I env/run -- python3 -I -B tools/profile/gate/diagnose.py

For each kit at its slow corner it asks three things the chain of check 6 cannot separate:

* the reference inverter alone, driven by a ramp and loaded by a lumped capacitor equal to the contract's load
  (four times Liberty's pin capacitance), against the Liberty table at the same slew and load. If these agree, the
  corner, the supply, the temperature and the cell's netlist are as the timing file was made for, and a difference
  in the chain comes from what the chain loads each stage with. A ramp is a choice: a table's slew is the time
  between two thresholds (20 and 80 percent in SG13G2 and sky130, 30 and 70 with a derate of 0.5 in gf180mcu), so
  the ramp's full-swing time is taken two ways, slew over (upper - lower) and the slew itself, and both are shown;
* the capacitance one input of that inverter presents in SPICE, as the delay it adds: a step through a resistor into
  the input, the output loaded as above, 50 percent of the way along, C = t50 / (R ln 2), for a rising and a falling
  input; against Liberty's pin capacitance;
* nothing else. No figure here is a pass line.
"""
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
for p in (ROOT, HERE):
    if p not in sys.path:
        sys.path.append(p)  # GA11 (WA10's finding 15): last, after Python's own directories, so a module planted at the tree's top is never taken for one of Python's

import json   # noqa: E402
import libref   # noqa: E402
from sim import chain as spicechain   # noqa: E402  (the chain builder, moved to sim/chain.py in round 6)
from sim import kits, spice   # noqa: E402


def stage(kit, corner, load_ff, t_full_ps, rising_output, name):
    """Delay in ps, 50 percent to 50 percent, of the reference inverter driven by a ramp into a lumped load."""
    t = t_full_ps
    if rising_output:      # the input falls
        src = "pwl(0 {vdd} %.4gp {vdd} %.4gp 0)" % (2 * t, 3 * t)
        meas = ".meas tran dly trig v(a) val='vdd/2' fall=1 targ v(y) val='vdd/2' rise=1"
    else:
        src = "pwl(0 0 %.4gp 0 %.4gp {vdd})" % (2 * t, 3 * t)
        meas = ".meas tran dly trig v(a) val='vdd/2' rise=1 targ v(y) val='vdd/2' fall=1"
    body = ["Vdd vdd 0 {vdd}", "Vss vss 0 0", "Vin a 0 " + src, kits.inverter(kit, "u", "a", "y", "vdd", "vss"),
            "Cl y 0 %.6gf" % load_ff, ".tran %.4gp %.4gp" % (t / 100.0, 3 * t + 60 * t), meas] + spicechain.CONTROL
    return spice.run(kit, corner, "\n".join(body), name, need=("dly",)).measures["dly"] * 1e12


def input_capacitance(kit, corner, load_ff, c_lib_ff, delay_ps, rising_input, name):
    """C = t50 / (R ln 2) of the input node, in fF, with R chosen so that R times Liberty's capacitance is ten gate delays."""
    r = 10.0 * delay_ps * 1e-12 / (c_lib_ff * 1e-15)
    if rising_input:
        src, meas = "pwl(0 0 1p {vdd})", ".meas tran t50 trig v(s) val='vdd/2' rise=1 targ v(a) val='vdd/2' rise=1"
    else:
        src, meas = "pwl(0 {vdd} 1p 0)", ".meas tran t50 trig v(s) val='vdd/2' fall=1 targ v(a) val='vdd/2' fall=1"
    body = ["Vdd vdd 0 {vdd}", "Vss vss 0 0", "Vs s 0 " + src, "Rin s a %.6g" % r, kits.inverter(kit, "u", "a", "y", "vdd", "vss"),
            "Cl y 0 %.6gf" % load_ff, ".tran %.4gp %.4gp" % (delay_ps / 5.0, 60 * delay_ps), meas] + spicechain.CONTROL
    t50 = spice.run(kit, corner, "\n".join(body), name, need=("t50",)).measures["t50"]
    return t50 / (r * math.log(2.0)) * 1e15


def thresholds(lines):
    lo = hi = None
    for l in lines[:400]:
        m = re.match(r"^\s*slew_lower_threshold_pct_rise\s*:\s*([0-9.]+)", l)
        if m:
            lo = float(m.group(1)) / 100.0
        m = re.match(r"^\s*slew_upper_threshold_pct_rise\s*:\s*([0-9.]+)", l)
        if m:
            hi = float(m.group(1)) / 100.0
    return lo, hi


def main():
    with open(os.path.join(HERE, "authority.json"), encoding="utf-8") as f:
        auth = json.load(f)["kits"]
    pdk = os.environ.get("PDK_ROOT", "/foss/pdks")
    for kit, a in auth.items():
        c = a["corners"]["slow"]
        corner = {"process_section": c["process_section"], "supply_v": c["supply_v"], "temperature_c": c["temperature_c"]}
        lib = libref.Lib(os.path.join(pdk, kit, c["file"]))
        inv = a["reference_inverter"]
        d, sr, sf, load = lib.fixed_point_fo4(inv["cell"], inv["input_pin"], inv["output_pin"])
        lo, hi = thresholds(lib.lines)
        cell, ip, op = inv["cell"], inv["input_pin"], inv["output_pin"]
        lib_rise = 1000.0 * lib.lookup_ns(cell, op, ip, "cell_rise", sf / 1000.0, load / 1000.0)
        lib_fall = 1000.0 * lib.lookup_ns(cell, op, ip, "cell_fall", sr / 1000.0, load / 1000.0)
        cin = lib.pin_capacitance_pf(cell, ip) * 1000.0
        head = "%s slow (%s, %g V, %g C)" % (kit, c["process_section"], c["supply_v"], c["temperature_c"])
        for label, scale in (("ramp's full-swing time = slew / %.2f (the thresholds %g and %g percent)" % (hi - lo, lo * 100, hi * 100), 1.0 / (hi - lo)),
                             ("ramp's full-swing time = the slew itself", 1.0)):
            r = stage(kit, corner, load, sf * scale, True, "diag_%s_r" % kit)
            f = stage(kit, corner, load, sr * scale, False, "diag_%s_f" % kit)
            print("report  %s: the inverter alone into a lumped %.5g fF (the contract's load), %s: rising output %.5g ps against Liberty's %.5g (%+.1f percent); falling output %.5g ps against %.5g (%+.1f percent)"
                  % (head, load, label, r, lib_rise, 100 * (r / lib_rise - 1), f, lib_fall, 100 * (f / lib_fall - 1)))
            sys.stdout.flush()
        cr = input_capacitance(kit, corner, load, cin, d, True, "diag_%s_cr" % kit)
        cf = input_capacitance(kit, corner, load, cin, d, False, "diag_%s_cf" % kit)
        print("report  %s: one input of the inverter, as the delay it adds through a resistor: %.5g fF for a rising input, %.5g fF for a falling one, mean %.5g fF; Liberty's pin capacitance %.5g fF, ratio %.2f"
              % (head, cr, cf, 0.5 * (cr + cf), cin, 0.5 * (cr + cf) / cin))
        sys.stdout.flush()
    print("DIAGNOSE: done (no verdict; none of these figures is a pass line)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
