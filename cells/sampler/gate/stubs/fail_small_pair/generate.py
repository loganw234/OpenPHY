#!/usr/bin/env python3
"""Gate F2's failing stub: the passing stub with its input pair made too small for the offset line. The lead's
(written by GF2).

The input pair's width is PAIR_SCALE of the passing stub's (same minimum length), so its area is that much
smaller and its threshold mismatch, which goes as one over the root of the area, that much larger. It must fail
check 3 (offset). PAIR_SCALE is 0.125 since GF2R doubled the passing stub's pair (PAIR_AREA, 2026-12-10), so the pair
has the same width as GF2's 0.25 of the old one. On draw 1 it fails check 3 at three of the four tone phases (45.48 to
49.48 mV against 45), and checks 1, 2 and 4 as well: the small pair, in series with the latch's n pair, slows
regeneration, and no width of the pair avoided that in GF2's sweep of the old stub (GF2's ledger). The kept run has the
rest.
"""
import importlib.util
import os
import sys

PAIR_SCALE = 0.125
_p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "pass", "generate.py")
_s = importlib.util.spec_from_file_location("pass_stub", _p)
stub = importlib.util.module_from_spec(_s)
_s.loader.exec_module(stub)

if __name__ == "__main__":
    sys.exit(stub.main(sys.argv[1:], pair_scale=PAIR_SCALE))
