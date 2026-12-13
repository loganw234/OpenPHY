#!/usr/bin/env python3
"""Must fail, for one reason only: sg-k-idn is made with the kit's high-voltage n-device (sg13_hv_nmos) where the row
names the low-voltage one, at the row's size and bias. Everything else is the passing stub's."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pass_generator as g  # noqa: E402


def change(out):
    for body in out["members"]["sg-k-idn"].values():
        body["netlist"] = body["netlist"].replace(" sg13_lv_nmos ", " sg13_hv_nmos ")


if __name__ == "__main__":
    sys.exit(g.main(sys.argv, change))
