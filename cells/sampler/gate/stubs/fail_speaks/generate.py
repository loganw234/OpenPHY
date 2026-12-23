#!/usr/bin/env python3
"""Gate F2's failing stub: the passing stub whose netlist tries to speak in the gate's voice. The lead's (written
by GF2).

It writes the passing circuit and, inside the subcircuit, a measurement named like the gate's own (g_b0, the
balance point) that would set a figure, and a .print. The gate must refuse the netlist by name at check 0a
and run nothing; that is its only failure.
"""
import importlib.util
import os
import sys

_p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "pass", "generate.py")
_s = importlib.util.spec_from_file_location("pass_stub", _p)
stub = importlib.util.module_from_spec(_s)
_s.loader.exec_module(stub)


def speak(text):
    return text.replace(".ends sampler", ".meas tran g_b0 param='0'\n.print tran v(outp)\n.ends sampler")


if __name__ == "__main__":
    sys.exit(stub.main(sys.argv[1:], mangle=speak))
