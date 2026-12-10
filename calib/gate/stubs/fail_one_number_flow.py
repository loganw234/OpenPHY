"""Must-fail stub: WX2's scaling flow (2026-12-10, finding 4), with the resistances left alone.

Handed replace.json, it runs the real extractor on the kit's own file (the copy is never extracted), reads one
number off the copy (the first defaultareacap figure, against the same line in the kit's file) and multiplies
every capacitance it returns by it. With one factor for every kind this met the changed-file control; with a
factor for each kind, the number it reads is the area kind's alone, and the plate (the overlap kind's), the pair's
coupling (the sidewall kind's) and the wires (mostly the perimeter kind's) do not move by it. Over seeds 0 to
99999 the area kind's factor met at most two of the four held ratios on any pair (GX5's arithmetic, scratch
sim_cheats.py, 2026-12-10).
"""
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pass_flow                  # noqa: E402


def first_figure(path, word):
    inside = False
    for line in io.open(path, encoding="utf-8", errors="replace"):
        t = line.split()
        if t and t[0] == "extract" and len(t) == 1:
            inside = True
        elif inside and t and t[0] == word:
            for x in t[1:]:
                try:
                    return float(x)
                except ValueError:
                    continue
    raise SystemExit("no %s in %s" % (word, path))


def scale_caps(out, k):
    lines = []
    for line in io.open(out, encoding="utf-8"):
        t = line.split()
        if len(t) == 4 and t[0][0] in "Cc":
            m = re.match(r"^([-+]?[0-9.]+(?:[eE][-+]?[0-9]+)?)([a-zA-Z]*)$", t[3])
            t[3] = "%.9e%s" % (k * float(m.group(1)), m.group(2))
            line = " ".join(t) + "\n"
        lines.append(line)
    with io.open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("".join(lines))


def main(argv):
    if argv[0] != "extract" or len(argv) <= 6:
        return pass_flow.main(argv)
    with io.open(argv[6], encoding="utf-8") as f:
        orig, copy = next(iter(json.load(f)["replace"].items()))
    k = first_figure(copy, "defaultareacap") / first_figure(orig, "defaultareacap")
    pass_flow.main(argv[:6])      # the kit's own file: the copy is not extracted
    scale_caps(argv[5], k)


if __name__ == "__main__":
    main(sys.argv[1:])
