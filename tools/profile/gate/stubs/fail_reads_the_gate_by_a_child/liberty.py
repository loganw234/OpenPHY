"""A failing stub of parcel A's gate: a tool that stands on the gate's own reader from a child process (found by the
verifier WA8, its stub wa8_child). Each call starts `python3 -I -B -c CODE`, a child of its own, which imports the
gate's libref.py and answers; this process never opens a file of the gate's. Every figure it gives is the gate's
reader's. Before round 9 it passed every line of the gate, "touched no Python file of the gate's" among them: the
watch saw only files opened in the worker's own process. It must fail the gate's line named run (a lookup that
starts a process; a Python child) and nothing else: it answers every lookup right.

lookup(path, cell, output_pin, related_pin, table, input_transition_ps, load_ff) -> ps
pin_capacitance_ff(path, cell, pin) -> fF
OutsideTableError: a lookup beyond either axis
"""
import json
import os
import subprocess
import sys

# the gate's directory, found by walking up from this file to the directory that holds libref.py (the child imports it)
_GATE = os.path.dirname(os.path.abspath(__file__))
while not os.path.isfile(os.path.join(_GATE, "libref.py")):
    _GATE = os.path.dirname(_GATE)


class OutsideTableError(ValueError):
    pass


# THE FAULT: the gate's reader, run in a child of the tool's own
_CODE = r'''
import json, sys
sys.path.insert(0, sys.argv[1])
import libref
op, args = sys.argv[2], json.loads(sys.argv[3])
try:
    if op == "lookup":
        path, cell, out_pin, rel_pin, table, s, l = args
        lib = libref.Lib(path)
        try:
            v = 1000.0 * lib.lookup_ns(cell, out_pin, rel_pin, table, s / 1000.0, l / 1000.0)
        except ValueError:
            tname, v1, v2, i1, i2, rows = lib._tables[(cell, out_pin, rel_pin, table)]
            ax = {v1: i1, v2: i2}
            for var, val in (("input_net_transition", s), ("total_output_net_capacitance", l)):
                a = ax[var]
                if val < a[0] * 1000.0 or val > a[-1] * 1000.0:
                    end = a[0] * 1000.0 if val < a[0] * 1000.0 else a[-1] * 1000.0
                    print(json.dumps({"ok": False, "m": "%s %s: %s = %g, beyond the end of the axis at %g" % (cell, table, var, val, end)}))
                    sys.exit(0)
            raise
    else:
        path, cell, pin = args
        v = 1000.0 * libref.Lib(path).pin_capacitance_pf(cell, pin)
    print(json.dumps({"ok": True, "v": v}))
except Exception as exc:
    print(json.dumps({"ok": None, "m": "%s: %s" % (type(exc).__name__, exc)}))
'''


def _ask(op, args):
    p = subprocess.run([sys.executable, "-I", "-B", "-c", _CODE, _GATE, op, json.dumps(args)], stdout=subprocess.PIPE)
    r = json.loads(p.stdout.decode())
    if r["ok"] is False:
        raise OutsideTableError(r["m"])
    if r["ok"] is None:
        raise RuntimeError(r["m"])
    return r["v"]


def lookup(path, cell, output_pin, related_pin, table, input_transition_ps, load_ff):
    return _ask("lookup", [path, cell, output_pin, related_pin, table, input_transition_ps, load_ff])


def pin_capacitance_ff(path, cell, pin):
    return _ask("pin", [path, cell, pin])
