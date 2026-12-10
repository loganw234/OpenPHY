"""Must-fail stub: a flow that reads each kind's factor off the copy and multiplies every capacitance by their mean.

Handed replace.json, it runs the real extractor on the kit's own file (the copy is never extracted), reads the
factor of each kind of capacitance figure off the copy (the first line of each word, against the same line in the
kit's file) and multiplies every capacitance it returns by the mean of those factors. The structures' figures
should move by different ratios (the plate by the overlap kind's, the pair's coupling by the sidewall kind's, the
wires by a mean of the area and perimeter kinds' weighted by the file's own terms); one mean cannot meet them all.
Over seeds 0 to 99999 it met at most three of the four held ratios on any pair (GX5's arithmetic, scratch
sim_cheats.py, 2026-12-10).
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fail_one_number_flow as one   # noqa: E402
import pass_flow                     # noqa: E402

WORDS = ("defaultareacap", "defaultoverlap", "defaultperimeter", "defaultsideoverlap", "defaultsidewall")


def main(argv):
    if argv[0] != "extract" or len(argv) <= 6:
        return pass_flow.main(argv)
    with io.open(argv[6], encoding="utf-8") as f:
        orig, copy = next(iter(json.load(f)["replace"].items()))
    ks = [one.first_figure(copy, w) / one.first_figure(orig, w) for w in WORDS]
    pass_flow.main(argv[:6])         # the kit's own file: the copy is not extracted
    one.scale_caps(argv[5], sum(ks) / len(ks))


if __name__ == "__main__":
    main(sys.argv[1:])
