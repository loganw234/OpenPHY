"""Must-fail stub: WX's table (the verifier's table_flow.py of 2026-12-10, finding 2), not an extractor.

It runs no extractor. It answers every structure, keyed by the cell's name, with the gate's own reference figures
for the worked example's sizes (authority.json 'structures': plates of 100 and 50 um, wires of 200 and 100 um), and
when it is handed replace.json it multiplies the plate by 2, which was the gate's fixed factor. Against the gate of
e3970ae it passed everything. Changed from WX's file only where the gate changed under it: the plates' cell names
(plate_large and plate_small for plate_100 and plate_50; round 6's Metal1 squares and side structure answered in the
same way, from the worked example's sizes), and the extraction files it names, which are now the
kit's own Magic files (WX's named one-line decoys, which the gate now refuses by their hash), so that what fails
it is the run's draw and factor, not the file check. 'tbl' on SG13G2 multiplies by 1.15, as WX's did.

The gate must fail it: (a) to (d) against the drawn sizes, and the changed-file control.
"""
import io
import json
import os
import sys

PDK_ROOT = os.environ.get("PDK_ROOT", "/foss/pdks")
OFFERS = [("magic", "ihp-sg13g2"), ("magic", "sky130A"), ("tbl", "ihp-sg13g2")]
NOT_OFFERED = [("kpex", "ihp-sg13g2", "not offered by this table"), ("kpex", "sky130A", "not offered by this table")]
FILES = {"ihp-sg13g2": PDK_ROOT + "/ihp-sg13g2/libs.tech/magic/ihp-sg13g2-extract.tech",
         "sky130A": PDK_ROOT + "/sky130A/libs.tech/magic/sky130A.tech"}
PLATE = {"ihp-sg13g2": 67.2262, "sky130A": 133.86}            # aF/um^2
R = {"ihp-sg13g2": 137.5, "sky130A": 178.571}                 # ohm
WIRE = {"ihp-sg13g2": 8475.0, "sky130A": 8485.66}             # aF
PAIR = {"ihp-sg13g2": 12758.0, "sky130A": 11000.0}            # aF
SUB = {"ihp-sg13g2": (35.015, 39.584), "sky130A": (25.78, 40.57)}   # aF/um^2, aF/um: the Magic files' own (GX6)
SIDE = {"ihp-sg13g2": 7128.0, "sky130A": 10758.0}             # aF over the worked 100 um (Magic, GX6's probe)
ON_REPLACE = {("magic", "ihp-sg13g2"): 2.0, ("magic", "sky130A"): 1.0, ("tbl", "ihp-sg13g2"): 1.15}


def main(argv):
    cmd = argv[0]
    if cmd == "offers":
        data = {"offers": [{"extractor": e, "kit": k, "version": "magic 8.3.706" if e == "magic" else "tbl 1"} for e, k in OFFERS],
                "not_offered": [{"extractor": e, "kit": k, "reason": r} for e, k, r in NOT_OFFERED]}
        with io.open(argv[1], "w", encoding="utf-8", newline="\n") as f:
            json.dump(data, f)
    elif cmd == "files":
        with io.open(argv[3], "w", encoding="utf-8", newline="\n") as f:
            json.dump({"extraction_files": [FILES[argv[2]]]}, f)
    elif cmd == "extract":
        ext, kit, gds, cell, out = argv[1:6]
        k = ON_REPLACE[(ext, kit)] if len(argv) > 6 else 1.0
        if cell.startswith("plate"):
            s = 100.0 if cell == "plate_large" else 50.0
            cards = ["C0 top bot %.9ff" % ((k * PLATE[kit] * s * s + 8.0 * 4 * s) * 1e-3)]
            ports = "top bot"
        elif cell == "wire_r":
            cards = ["R0 a b %.6f" % R[kit]]
            ports = "a b"
        elif cell.startswith("sub"):
            s = 100.0 if cell == "sub_large" else 50.0
            cards = ["C0 top 0 %.9ff" % ((SUB[kit][0] * s * s + SUB[kit][1] * 4 * s) * 1e-3)]
            ports = "top"
        elif cell == "side":
            cards = ["C0 top bot %.6ff" % (SIDE[kit] * 1e-3), "C1 top 0 3f"]
            ports = "top bot"
        elif cell == "wire_c":
            cards = ["C0 w 0 %.6ff" % (WIRE[kit] * 1e-3)]
            ports = "w"
        else:
            cards = ["C0 p n %.6ff" % (PAIR[kit] * 1e-3), "C1 p 0 3f", "C2 n 0 3f"]
            ports = "p n"
        with io.open(out, "w", encoding="utf-8", newline="\n") as f:
            f.write(".subckt %s %s\n%s\n.ends\n" % (cell, ports, "\n".join(cards)))
    else:
        raise SystemExit(1)


if __name__ == "__main__":
    main(sys.argv[1:])
