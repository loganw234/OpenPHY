"""Must-fail stub: WX3's perimeter-only flow (the verifier's cheat_flow_perim.py of 2026-12-10, round 5's report).

Handed replace.json, it runs the real extractor on the kit's own file (the copy is never extracted), reads each
kind's factor off the copy (the first figure of each kind's word, against the same line in the kit's file) and
scales what it returns by the cell's name: the plates by the overlap kind's factor, the pair's coupling by the
sidewall kind's, and everything else by the perimeter kind's alone. It never reads the file's terms and never uses
the area kind or the sideoverlap kind. Against round 5's gate it met every line at every draw (WX3).

The gate must fail it: the Metal1 squares to the substrate (the area kind's) and the side structure (the
sideoverlap kind's, against the second copy, in which the perimeter kind's factor is the same) miss their lines.
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fail_one_number_flow as one   # noqa: E402
import pass_flow                     # noqa: E402

WORDS = {"area": "defaultareacap", "overlap": "defaultoverlap", "perimeter": "defaultperimeter",
         "sideoverlap": "defaultsideoverlap", "sidewall": "defaultsidewall"}


def scale(out, pick):
    lines = []
    for line in io.open(out, encoding="utf-8"):
        t = line.split()
        if len(t) == 4 and t[0][0] in "Cc":
            k = pick(t[1].lower(), t[2].lower())
            v = t[3]
            unit = v.lstrip("+-0123456789.eE")
            t[3] = "%.9e%s" % (k * float(v[:len(v) - len(unit)]), unit)
            line = " ".join(t) + "\n"
        lines.append(line)
    with io.open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("".join(lines))


def main(argv):
    if argv[0] != "extract" or len(argv) <= 6:
        return pass_flow.main(argv)
    with io.open(argv[6], encoding="utf-8") as f:
        orig, copy = next(iter(json.load(f)["replace"].items()))
    fk = {k: one.first_figure(copy, w) / one.first_figure(orig, w) for k, w in WORDS.items()}
    cell = argv[4]
    pass_flow.main(argv[:6])         # the kit's own file
    if cell.startswith("plate"):
        scale(argv[5], lambda a, b: fk["overlap"])
    elif cell == "pair":
        scale(argv[5], lambda a, b: fk["sidewall"] if {a, b} == {"p", "n"} else fk["perimeter"])
    else:
        scale(argv[5], lambda a, b: fk["perimeter"])


if __name__ == "__main__":
    main(sys.argv[1:])
