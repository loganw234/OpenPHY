#!/usr/bin/env python3
"""Gate F2's failing stub: the passing stub with half the regeneration gain. The lead's (written by GF2).

The cross-coupled pairs (n and p) are half as wide, so their transconductance is about half; a capacitor on
each latch node stands in for the capacitance the removed halves carried (CAP_FF, the gate-writer's estimate),
so that regeneration slows. It must fail check 2 (the final-input line). On the passing stub as GF2R resized it
(2026-12-10, draw 1) it fails checks 1 and 2 at both ends of the range (25 mV: 350.6 and 377.8 ps; 18.71 mV: 377.9 and
404.7 ps; line 333.3 ps), and check 3 at two of the four tone phases; both lines of 5a pass. The kept run has the rest.
"""
import importlib.util
import os
import sys

CAP_FF = 5.0
_p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "pass", "generate.py")
_s = importlib.util.spec_from_file_location("pass_stub", _p)
stub = importlib.util.module_from_spec(_s)
_s.loader.exec_module(stub)

if __name__ == "__main__":
    sys.exit(stub.main(sys.argv[1:], half_gain=True, extra_cap_ff=CAP_FF))
