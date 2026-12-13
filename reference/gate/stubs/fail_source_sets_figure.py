#!/usr/bin/env python3
"""Must fail, for one reason only: gf-k-idn's netlist holds, beside the right device at the right size and bias, a
current source from drain to source that sets the published figure (510 uA/um over 10 um: 5.1 mA). Everything else is
the passing stub's."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pass_generator as g  # noqa: E402


def change(out):
    for body in out["members"]["gf-k-idn"].values():
        body["netlist"] = body["netlist"] + "\nIfigure d s DC 5.1m"


if __name__ == "__main__":
    sys.exit(g.main(sys.argv, change))
