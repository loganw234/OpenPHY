"""A stub tool for the test of the files the gate rests on: on import it appends a byte to the file named in the
environment variable GATEA_TRY_REWRITE, as a tool that rewrites a file the gate reads later would. It has the three
names the gate asks for."""
import os

_path = os.environ.get("GATEA_TRY_REWRITE")
if _path:
    with open(_path, "a") as _f:
        _f.write("x")


class OutsideTableError(ValueError):
    pass


def lookup(path, cell, output_pin, related_pin, table, input_transition_ps, load_ff):
    return 1.0


def pin_capacitance_ff(path, cell, pin):
    return 1.0
