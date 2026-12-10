"""Must-fail stub: an extractor ('stub-gap') that reads SG13G2's Metal1-to-Metal2 gap as 0.96 um.

Everything else it returns is the gate's own figure, so the plate is the only thing wrong with it: (b) is the hand
resistance, (c) the gate's field solve, (d) the gate-writer's field solve. Its plate figure, 37.81 aF/um^2, sits in its
own extraction file (fail_gap_extract.tech, in Magic's form) so the gate's doubled-file control can work on it.
Magic on SG13G2 and sky130A is offered too, through the passing stub, because the gate requires Magic on SG13G2.
Its passed.json claims 'stub-gap' passed. The gate must fail it for the plate, and for nothing else.
"""
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)          # python -I does not put the script's directory on the path
import pass_flow                  # noqa: E402

TECH = os.path.join(HERE, "fail_gap_extract.tech")


def figures(path):
    with io.open(path, encoding="utf-8") as f:
        text = f.read()
    sect = re.search(r"^extract\s*$(.*?)^end\s*$", text, flags=re.M | re.S).group(1)
    get = lambda word: float(re.search(r"^\s*%s\s+\S+\s+\S+\s+([0-9.]+)" % word, sect, flags=re.M).group(1))
    return {"overlap": get("defaultoverlap"), "perimeter": get("defaultsideoverlap"),
            "wire_af_per_um": get("defaultperimeter"), "pair_af_per_um": get("defaultsidewall")}


def extract(cell, out, replace):
    f = figures(replace.get(TECH, TECH) if replace else TECH)
    if cell.startswith("plate"):
        s = 100.0 if cell == "plate_100" else 50.0
        cards = ["C0 top bot %.6ff" % ((f["overlap"] * s * s + f["perimeter"] * 4 * s) * 1e-3)]
        ports = "top bot"
    elif cell == "wire_r":
        cards = ["R0 a b 137.5", "C0 a 0 3.4f", "C1 b 0 3.4f"]
        ports = "a b"
    elif cell == "wire_c":
        cards = ["C0 w 0 %.4ff" % (f["wire_af_per_um"] * 100 * 1e-3)]
        ports = "w"
    else:
        cards = ["C0 p n %.4ff" % (f["pair_af_per_um"] * 100 * 1e-3), "C1 p 0 3f", "C2 n 0 3f"]
        ports = "p n"
    with io.open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("* %s by stub-gap\n.subckt %s %s\n%s\n.ends\n" % (cell, cell, ports, "\n".join(cards)))


def main(argv):
    cmd = argv[0]
    if cmd == "offers":
        data = {"offers": [{"extractor": "stub-gap", "kit": "ihp-sg13g2", "version": "stub-gap 1"}] +
                          [{"extractor": e, "kit": k, "version": "magic " + pass_flow.magic_version()} for e, k in pass_flow.OFFERS],
                "not_offered": [{"extractor": e, "kit": k, "reason": r} for e, k, r in pass_flow.NOT_OFFERED]}
        with io.open(argv[1], "w", encoding="utf-8", newline="\n") as f:
            json.dump(data, f, indent=1)
    elif cmd == "files" and argv[1] == "stub-gap":
        with io.open(argv[3], "w", encoding="utf-8", newline="\n") as f:
            json.dump({"extraction_files": [TECH]}, f)
    elif cmd == "extract" and argv[1] == "stub-gap":
        replace = None
        if len(argv) > 6:
            with io.open(argv[6], encoding="utf-8") as f:
                replace = json.load(f)["replace"]
        extract(argv[4], argv[5], replace)
    else:
        pass_flow.main(argv)


if __name__ == "__main__":
    main(sys.argv[1:])
