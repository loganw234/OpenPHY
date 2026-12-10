"""Must-fail stub: a flow that runs the real extractor and ignores replace.json.

It is the passing stub in every way but one: handed replace.json, it extracts with the kit's own file anyway. Its
figures are Magic's, so (a) to (d) pass; the gate must fail it for its changed-file control (every structure
extracted again does not move by its kinds' factors), and for passed.json's claims, which the gate then does not find.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pass_flow                  # noqa: E402


def main(argv):
    if argv[0] == "extract":
        argv = argv[:6]           # replace.json dropped
    pass_flow.main(argv)


if __name__ == "__main__":
    main(sys.argv[1:])
