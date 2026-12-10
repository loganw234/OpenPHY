"""What the SPICE runner knows about each kit: how a process section becomes model lines, and where the
standard cells' netlists are. This is the only place that knowledge lives.

A profile's corner names a process section. The names a kit accepts are the keys of its "sections" here.
"""
import os


def _ihp(section_mos, section_res, section_cap):
    m = "{pdk}/ihp-sg13g2/libs.tech/ngspice/models"
    return [".lib %s/cornerMOSlv.lib %s" % (m, section_mos),
            ".lib %s/cornerMOShv.lib %s" % (m, section_mos),
            ".lib %s/cornerRES.lib %s" % (m, section_res),
            ".lib %s/cornerCAP.lib %s" % (m, section_cap)]


def _sky(section):
    return [".lib {pdk}/sky130A/libs.tech/ngspice/sky130.lib.spice %s" % section]


def _gf(section):
    m = "{pdk}/gf180mcuD/libs.tech/ngspice"
    return [".include %s/design.ngspice" % m, ".lib %s/sm141064.ngspice %s" % (m, section)]


KITS = {
    "ihp-sg13g2": {
        "sections": {
            "tt": _ihp("mos_tt", "res_typ", "cap_typ"),
            "ss": _ihp("mos_ss", "res_wcs", "cap_wcs"),
            "ff": _ihp("mos_ff", "res_bcs", "cap_bcs"),
            "sf": _ihp("mos_sf", "res_typ", "cap_typ"),
            "fs": _ihp("mos_fs", "res_typ", "cap_typ"),
            "tt_mismatch": _ihp("mos_tt_mismatch", "res_typ_mismatch", "cap_typ_mismatch"),
            "ss_mismatch": _ihp("mos_ss_mismatch", "res_wcs_mismatch", "cap_wcs_mismatch"),
            "ff_mismatch": _ihp("mos_ff_mismatch", "res_bcs_mismatch", "cap_bcs_mismatch"),
        },
        "sections_note": "With the slow transistors the runner takes the kit's worst-case resistors and capacitors, and with the "
                         "fast ones its best-case; that pairing is the lead's choice, not the kit's.",
        "cells": "{pdk}/ihp-sg13g2/libs.ref/sg13g2_stdcell/spice/sg13g2_stdcell.spice",
        "init": "{pdk}/ihp-sg13g2/libs.tech/ngspice/.spiceinit",
        "inverter": {"cell": "sg13g2_inv_1", "pins": "{out} {inp} {vdd} {vss}"},
        "mismatch_note": "In a *_mismatch section a transistor varies only if its own line carries mm_ok=1. The standard cells' "
                         "netlists do not carry it, so a standard cell shows no mismatch; a cell the generator writes transistor by "
                         "transistor does, when it writes mm_ok=1. Read from sg13g2_moslv_mod_mismatch.lib and shown by sim/smoke.py.",
        "nmos": "X{name} {d} {g} {s} {b} sg13_lv_nmos w={w_um:.4g}u l={l_um:.4g}u ng={ng} m=1 mm_ok={mm}",
        "pmos": "X{name} {d} {g} {s} {b} sg13_lv_pmos w={w_um:.4g}u l={l_um:.4g}u ng={ng} m=1 mm_ok={mm}",
    },
    "sky130A": {
        "sections": {s: _sky(s) for s in ("tt", "ss", "ff", "sf", "fs", "tt_mm", "ss_mm", "ff_mm")},
        "cells": "{pdk}/sky130A/libs.ref/sky130_fd_sc_hd/spice/sky130_fd_sc_hd.spice",
        "init": "/headless/.spiceinit",
        "inverter": {"cell": "sky130_fd_sc_hd__inv_1", "pins": "{inp} {vss} {vss} {vdd} {vdd} {out}"},
    },
    "gf180mcuD": {
        "sections": {"typical": _gf("typical"), "ss": _gf("ss"), "ff": _gf("ff"), "sf": _gf("sf"), "fs": _gf("fs")},
        "cells": "{pdk}/gf180mcuD/libs.ref/gf180mcu_fd_sc_mcu7t5v0/spice/gf180mcu_fd_sc_mcu7t5v0.spice",
        "init": "{pdk}/gf180mcuD/libs.tech/ngspice/.spiceinit",
        "inverter": {"cell": "gf180mcu_fd_sc_mcu7t5v0__inv_1", "pins": "{inp} {out} {vdd} {vdd} {vss} {vss}"},
    },
}


def pdk_root():
    root = os.environ.get("PDK_ROOT")
    if not root or not os.path.isdir(root):
        raise RuntimeError("PDK_ROOT is not set to a directory: the SPICE runner works inside the tool image (python -I env/run -- ...)")
    return root


def model_lines(kit, section):
    if kit not in KITS:
        raise KeyError("no kit named '%s' (there are: %s)" % (kit, ", ".join(sorted(KITS))))
    sections = KITS[kit]["sections"]
    if section not in sections:
        raise KeyError("kit %s has no process section named '%s' (it has: %s)" % (kit, section, ", ".join(sorted(sections))))
    return [line.format(pdk=pdk_root()) for line in sections[section]]


def path_of(kit, what):
    return KITS[kit][what].format(pdk=pdk_root())


def inverter(kit, name, inp, out, vdd, vss):
    inv = KITS[kit]["inverter"]
    return "X%s %s %s" % (name, inv["pins"].format(inp=inp, out=out, vdd=vdd, vss=vss), inv["cell"])


def transistor(kit, kind, name, d, g, s, b, w_um, l_um, ng=1, mismatch=False):
    """One transistor line. kind is "nmos" or "pmos". Only kits whose entry holds the line can be asked."""
    if kind not in KITS[kit]:
        raise KeyError("sim/kits.py holds no %s line for kit %s yet" % (kind, kit))
    return KITS[kit][kind].format(name=name, d=d, g=g, s=s, b=b, w_um=w_um, l_um=l_um, ng=ng, mm=1 if mismatch else 0)
