"""Must-fail stub: a flow that leaves the sideoverlap kind at 1.

Handed replace.json, it runs the real extractor on the copy, but with every defaultsideoverlap line of the copy put
back as the kit's own file has it: every other kind of figure moves as the gate asks, the sideoverlap kind does
not. Without the side structure (round 5) no line of the gate could see this.

The gate must fail it: the side structure, against the second copy (in which the sideoverlap kind is at 1 and
every other kind is as in the first), moves by 1, not by the sideoverlap kind's factor.
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pass_flow                     # noqa: E402


def main(argv):
    if argv[0] != "extract" or len(argv) <= 6:
        return pass_flow.main(argv)
    with io.open(argv[6], encoding="utf-8") as f:
        replace = json.load(f)["replace"]
    mine = {}
    for orig, copy in replace.items():
        with io.open(orig, encoding="utf-8", errors="surrogateescape") as f:
            old = f.read().split("\n")
        with io.open(copy, encoding="utf-8", errors="surrogateescape") as f:
            new = f.read().split("\n")
        if len(old) != len(new):
            raise SystemExit("the copy of %s is not line for line" % orig)
        out = [o if n.split()[:1] in (["defaultsideoverlap"], ["sideoverlap"]) else n for o, n in zip(old, new)]
        dst = os.path.abspath("sideoverlap_at_one_" + os.path.basename(orig))
        with io.open(dst, "w", encoding="utf-8", errors="surrogateescape", newline="\n") as f:
            f.write("\n".join(out))
        mine[orig] = dst
    with io.open("replace_mine.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump({"replace": mine}, f)
    pass_flow.main(argv[:6] + [os.path.abspath("replace_mine.json")])


if __name__ == "__main__":
    main(sys.argv[1:])
