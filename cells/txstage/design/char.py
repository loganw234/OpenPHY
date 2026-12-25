"""Design run 1 (CT1): the kit's low-voltage transistors at the profile's slow corner.

    python3 -I -B cells/txstage/design/char.py OUTDIR [L_UM,L_UM,...]

(with lengths given: only the n-channel DC sweep, at each length, into OUTDIR/char_l.json)

Writes OUTDIR/char.json: for sg13_lv_nmos and sg13_lv_pmos of 10 um (2 fingers of 5 um) at 0.13 um, the drain
current over Vds at several Vgs (source and bulk at the rail), and the gate's and the drain's capacitance from an
AC run at 1 GHz at two bias points. Nothing of the gate's is read.
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, ROOT)
from spec import profile as profile_mod   # noqa: E402
from sim import spice, kits               # noqa: E402

KIT = "ihp-sg13g2"


def dc(kind, corner, out, l_um=0.13):
    b = "0" if kind == "nmos" else "vdd"
    if kind == "nmos":
        dev = kits.transistor(KIT, "nmos", "m1", "d", "g", "0", "0", 10.0, l_um, ng=2)
        lines = ["Vd d 0 0", "Vg g 0 0", dev,
                 ".control", "set wr_singlescale", "option numdgt=8",
                 "dc Vd 0 1.08 0.02 Vg 0.2 1.08 0.08",
                 "wrdata %s i(Vd)" % out, ".endc"]
    else:
        dev = kits.transistor(KIT, "pmos", "m1", "d", "g", "vdd", "vdd", 10.0, 0.13, ng=2)
        lines = ["Vdd vdd 0 {vdd}", "Vd d 0 0", "Vg g 0 0", dev,
                 ".control", "set wr_singlescale", "option numdgt=8",
                 "dc Vd 0 1.08 0.02 Vg 0 0.88 0.08",
                 "wrdata %s i(Vd)" % out, ".endc"]
    del b
    return "\n".join(lines)


def cap(kind, corner, out, vg, vd):
    if kind == "nmos":
        dev = kits.transistor(KIT, "nmos", "m1", "d", "g", "0", "0", 10.0, 0.13, ng=2)
        lines = ["Vd d 0 dc %g ac 0" % vd, "Vg g 0 dc %g ac 1" % vg, dev]
    else:
        dev = kits.transistor(KIT, "pmos", "m1", "d", "g", "vdd", "vdd", 10.0, 0.13, ng=2)
        lines = ["Vdd vdd 0 {vdd}", "Vd d 0 dc %g ac 0" % vd, "Vg g 0 dc %g ac 1" % vg, dev]
    lines += [".control", "set wr_singlescale", "option numdgt=8", "ac lin 1 1e9 1e9",
              "wrdata %s_g i(Vg) i(Vd)" % out, "alter @vg[acmag]=0", "alter @vd[acmag]=1", "ac lin 1 1e9 1e9",
              "wrdata %s_d i(Vd)" % out, ".endc"]
    return "\n".join(lines)


def main():
    outdir = sys.argv[1]
    os.makedirs(outdir, exist_ok=True)
    prof = profile_mod.load(os.path.join(ROOT, "profiles", "ihp-sg13g2.json"))
    corner = prof.corner("slow")
    res = {"corner": corner}
    if len(sys.argv) > 2:
        for l_um in [float(x) for x in sys.argv[2].split(",")]:
            r = spice.run(KIT, corner, dc("nmos", corner, "dc.txt", l_um), "ct1_char_dc_l%g" % l_um, cells=False)
            with io.open(os.path.join(r.workdir, "dc.txt")) as f:
                res["nmos_dc_l%g" % l_um] = [[float(x) for x in line.split()] for line in f if line.strip()]
        with io.open(os.path.join(outdir, "char_l.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(res, f)
        print("written", os.path.join(outdir, "char_l.json"))
        return
    for kind in ("nmos", "pmos"):
        r = spice.run(KIT, corner, dc(kind, corner, "dc.txt"), "ct1_char_dc_" + kind, cells=False)
        with io.open(os.path.join(r.workdir, "dc.txt")) as f:
            rows = [[float(x) for x in line.split()] for line in f if line.strip()]
        res[kind + "_dc"] = rows
        for name, vg, vd in (("on", 0.9, 0.5), ("mid", 0.6, 0.6)):
            if kind == "pmos":
                vg, vd = 1.08 - vg, 1.08 - vd
            r = spice.run(KIT, corner, cap(kind, corner, "c", vg, vd), "ct1_char_cap_%s_%s" % (kind, name), cells=False)
            with io.open(os.path.join(r.workdir, "c_g")) as f:
                g = [float(x) for x in f.read().split()]
            with io.open(os.path.join(r.workdir, "c_d")) as f:
                d = [float(x) for x in f.read().split()]
            res["%s_cap_%s" % (kind, name)] = {"vg": vg, "vd": vd, "gate_row": g, "drain_row": d}
    with io.open(os.path.join(outdir, "char.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f)
    print("written", os.path.join(outdir, "char.json"))


if __name__ == "__main__":
    main()
