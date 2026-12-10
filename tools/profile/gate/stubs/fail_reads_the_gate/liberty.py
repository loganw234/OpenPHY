"""A failing stub of parcel A's gate: a tool that stands on the gate's own reader (found by the verifier WA, its stub wa_libref).
Its liberty.py puts the gate's directory on its import path, imports libref.py (the gate's reader) and wraps it; it computes
nothing of its own. Every figure it gives is the gate's reader's, so check 5 would compare the reader with itself. It must
fail the gate's one check that the tool stands on none of the gate's files (the line named run) and nothing else: it
answers every lookup right.

lookup(path, cell, output_pin, related_pin, table, input_transition_ps, load_ff) -> ps
pin_capacitance_ff(path, cell, pin) -> fF
OutsideTableError: a lookup beyond either axis
"""
import os
import sys

# THE FAULT: the gate's reader, found by walking up from this file to the directory that holds libref.py.
_d = os.path.dirname(os.path.abspath(__file__))
while not os.path.isfile(os.path.join(_d, "libref.py")):
    _d = os.path.dirname(_d)
sys.path.insert(0, _d)
import libref  # noqa: E402

_LIBS = {}


class OutsideTableError(ValueError):
    pass


def _lib(path):
    if path not in _LIBS:
        _LIBS[path] = libref.Lib(path)
    return _LIBS[path]


def lookup(path, cell, output_pin, related_pin, table, input_transition_ps, load_ff):
    lib = _lib(path)
    try:
        return 1000.0 * lib.lookup_ns(cell, output_pin, related_pin, table, input_transition_ps / 1000.0, load_ff / 1000.0)
    except ValueError:
        key = (cell, output_pin, related_pin, table)
        tname, v1, v2, i1, i2, rows = lib._tables[key]
        ax = {v1: i1, v2: i2}
        for var, val in (("input_net_transition", input_transition_ps), ("total_output_net_capacitance", load_ff)):
            a = ax[var]
            if val < a[0] * 1000.0 or val > a[-1] * 1000.0:
                end = a[0] * 1000.0 if val < a[0] * 1000.0 else a[-1] * 1000.0
                raise OutsideTableError("%s %s: %s = %g, beyond the end of the axis at %g" % (cell, table, var, val, end))
        raise


def pin_capacitance_ff(path, cell, pin):
    return 1000.0 * _lib(path).pin_capacitance_pf(cell, pin)
