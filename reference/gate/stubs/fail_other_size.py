#!/usr/bin/env python3
"""Must fail, for one reason only: sky-k-idn is the right device (nfet_01v8) at another row's size, sky-s-idn's
W 1.68 um. Everything else is the passing stub's."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pass_generator as g  # noqa: E402


def change(out):
    for body in out["members"]["sky-k-idn"].values():
        body["netlist"] = g.device("sky130A", "nmos", 1.68, 0.15, 1.8, 1.8)


if __name__ == "__main__":
    sys.exit(g.main(sys.argv, change))
