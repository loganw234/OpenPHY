#!/usr/bin/env python3
"""Experiment, not part of the verdict: does what the chain's load copies are loaded with move check 6's figure?

    python -I env/run -- python3 -I -B tools/profile/gate/loads.py KIT [KIT ...]

For each corner of each kit, the chain of check 6 four ways, the same stages read (5 and 6 of nine):
  plain     the chain as check 6 builds it (each stage drives the next and three copies that drive nothing);
  loaded    each copy's output carries a lumped capacitor of four times the Liberty pin capacitance of that corner;
  tapered   stage k is 4**k of the inverter (the instance's m=), each stage driving only the next: kit permitting;
  twolevel  each copy drives three more copies that drive nothing.
Each is shown against the Liberty-derived delay of the contract (the gate's own reader). One line per corner.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
for p in (ROOT, HERE):
    if p not in sys.path:
        sys.path.append(p)  # GA11 (WA10's finding 15): last, after Python's own directories, so a module planted at the tree's top is never taken for one of Python's

import libref   # noqa: E402
from sim import chain as spicechain   # noqa: E402  (the chain builder, moved to sim/chain.py in round 6)


def main(argv):
    with open(os.path.join(HERE, "authority.json"), encoding="utf-8") as f:
        auth = json.load(f)["kits"]
    pdk = os.environ.get("PDK_ROOT", "/foss/pdks")
    for kit in argv or sorted(auth):
        a = auth[kit]
        inv = a["reference_inverter"]
        for cname in ("slow", "typical", "fast"):
            c = a["corners"][cname]
            corner = {key: c[key] for key in ("process_section", "supply_v", "temperature_c")}
            lib = libref.Lib(os.path.join(pdk, kit, c["file"]))
            d = lib.fixed_point_fo4(inv["cell"], inv["input_pin"], inv["output_pin"])[0]
            cin_ff = lib.pin_capacitance_pf(inv["cell"], inv["input_pin"]) * 1000.0
            got = {}
            for variant in spicechain.VARIANTS:
                try:
                    r = spicechain.chain_delay(kit, corner, d, "loads_%s_%s_%s" % (kit, cname, variant), variant, 4.0 * cin_ff)
                    got[variant] = "%.5g ps (%+.1f%%; rise %.4g, fall %.4g; settled to %.2f%%)" % (
                        r["mean_ps"], 100.0 * (r["mean_ps"] / d - 1.0), r["rise_ps"], r["fall_ps"], r["settled_pct"])
                except Exception as exc:
                    got[variant] = "no figure (%s)" % str(exc).replace("\n", " ")[:80]
            print("report  %s %s (%s, %g V, %g C): Liberty-derived %.5g ps, cell pin %.4g fF; plain %s; loaded %s; tapered %s; twolevel %s"
                  % (kit, cname, corner["process_section"], corner["supply_v"], corner["temperature_c"], d, cin_ff,
                     got["plain"], got["loaded"], got["tapered"], got["twolevel"]))
            sys.stdout.flush()
    print("LOADS: done (no verdict)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
