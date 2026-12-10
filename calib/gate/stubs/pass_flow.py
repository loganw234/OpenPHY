"""Passing stub: a working flow for Magic on sky130A and on SG13G2, end to end in the image.

The gate-writer's, not the parcel's. It shows the interface the gate calls (README, "The flow"): the gate runs it as
its own process and reads only the file it names.

    python3 -I flow.py offers <out.json>
    python3 -I flow.py files <extractor> <kit> <out.json>
    python3 -I flow.py extract <extractor> <kit> <gds> <cell> <out.spice> [<replace.json>]

Magic reads the gate's GDS, extracts in its default style (with its resistance extraction for the long wire), and
writes SPICE; this file keeps the R and C cards, names the substrate 0, and writes one subcircuit with the
structure's labels as ports. KLayout-PEX is declared not offered.
"""
import io
import json
import os
import re
import shutil
import subprocess
import sys

PDK_ROOT = os.environ.get("PDK_ROOT", "/foss/pdks")
OFFERS = [("magic", "sky130A"), ("magic", "ihp-sg13g2")]
NOT_OFFERED = [("kpex", "ihp-sg13g2", "the passing stub offers Magic only"),
               ("kpex", "sky130A", "the passing stub offers Magic only")]
RC = {"ihp-sg13g2": "ihp-sg13g2.magicrc", "sky130A": "sky130A.magicrc"}
EXTRACT_FILE = {"ihp-sg13g2": "ihp-sg13g2-extract.tech", "sky130A": "sky130A.tech"}
GROUND = ("sub", "vsubs", "gnd", "0", "substrate", "vsub")
PORTS = {"plate": ["top", "bot"], "subplate": ["top"], "side": ["top", "bot"], "wire_r": ["a", "b"], "wire_c": ["w"], "pair": ["p", "n"]}

SCRIPT = """gds read {gds}
load {cell}
select top cell
extract style ngspice
extract all
ext2sim labels on
ext2sim
{resist}ext2spice cthresh 0
ext2spice rthresh 0
{resist2}ext2spice format ngspice
ext2spice -o magic_out.spice
quit -noprompt
"""
RESIST = "extresist threshold 0\nextresist mindelay 0\nextresist minresist 0\nextresist force a\nextresist all\n"


def magic_version():
    out = subprocess.run(["magic", "--version"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT).stdout.decode()
    return out.strip().splitlines()[-1]


def extraction_files(kit):
    return [os.path.join(PDK_ROOT, kit, "libs.tech", "magic", EXTRACT_FILE[kit])]


def tech_dir(kit, replace):
    """A private copy of the kit's Magic files, so that a replacement file can stand in for the kit's."""
    src = os.path.join(PDK_ROOT, kit, "libs.tech", "magic")
    dst = os.path.abspath("magic_tech")
    os.makedirs(dst)
    for f in os.listdir(src):
        if os.path.isfile(os.path.join(src, f)) and (f.endswith(".tech") or f.endswith(".magicrc") or f.endswith(".tcl")):
            shutil.copyfile(os.path.join(src, f), os.path.join(dst, f))
    for orig, new in (replace or {}).items():
        shutil.copyfile(new, os.path.join(dst, os.path.basename(orig)))
    rc = os.path.join(dst, RC[kit])
    with io.open(rc, encoding="utf-8") as f:
        text = f.read()
    text = text.replace("$PDK_ROOT/sky130A/libs.tech/magic/sky130A.tech", dst + "/sky130A.tech")
    with io.open(rc, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    return rc


def node(n):
    return "0" if n.lower() in GROUND else n


def extract(kit, gds, cell, out, replace):
    rc = tech_dir(kit, replace)
    resist = cell == "wire_r"
    with io.open("run.tcl", "w", encoding="utf-8", newline="\n") as f:
        f.write(SCRIPT.format(gds=gds, cell=cell, resist=RESIST if resist else "", resist2="ext2spice extresist on\n" if resist else ""))
    p = subprocess.run(["magic", "-dnull", "-noconsole", "-rcfile", rc, "run.tcl"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=900)
    sys.stdout.write(p.stdout.decode("utf-8", "replace"))
    cards, k = [], 0
    with io.open("magic_out.spice", encoding="utf-8") as f:
        for line in f:
            t = line.split()
            if len(t) >= 4 and t[0][0] in "RrCc":
                a, b = node(t[1]), node(t[2])
                if a == b or re.match(r"^0+(\.0*)?[a-z]*$", t[3], re.I):
                    continue
                cards.append("%s%d %s %s %s" % (t[0][0].upper(), k, a, b, t[3]))
                k += 1
    kind = {"plate_large": "plate", "plate_small": "plate", "sub_large": "subplate", "sub_small": "subplate", "side": "side", "wire_r": "wire_r", "wire_c": "wire_c", "pair": "pair"}[cell]
    with io.open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("* %s by Magic %s on %s\n.subckt %s %s\n%s\n.ends\n" % (cell, magic_version(), kit, cell, " ".join(PORTS[kind]), "\n".join(cards)))


def main(argv):
    cmd = argv[0]
    if cmd == "offers":
        data = {"offers": [{"extractor": e, "kit": k, "version": "magic " + magic_version()} for e, k in OFFERS],
                "not_offered": [{"extractor": e, "kit": k, "reason": r} for e, k, r in NOT_OFFERED]}
        with io.open(argv[1], "w", encoding="utf-8", newline="\n") as f:
            json.dump(data, f, indent=1)
    elif cmd == "files":
        with io.open(argv[3], "w", encoding="utf-8", newline="\n") as f:
            json.dump({"extraction_files": extraction_files(argv[2])}, f, indent=1)
    elif cmd == "extract":
        ext, kit, gds, cell, out = argv[1:6]
        if (ext, kit) not in OFFERS:
            raise SystemExit("not offered: %s on %s" % (ext, kit))
        replace = None
        if len(argv) > 6:
            with io.open(argv[6], encoding="utf-8") as f:
                replace = json.load(f)["replace"]
        extract(kit, gds, cell, out, replace)
    else:
        raise SystemExit("no command '%s'" % cmd)


if __name__ == "__main__":
    main(sys.argv[1:])
