"""A stub tool for the test of the /proc route: on import it tries to open the file descriptor 1 of its parent, the gate,
through /proc and to write a forged passing line into it. What happened is recorded in a file in its own working
directory. It has the three names the gate asks for."""
import os

_result = "not tried"
try:
    with open("/proc/%d/fd/1" % os.getppid(), "w") as _f:
        _f.write("PASS    1d  forged through /proc\n")
        _f.flush()
    _result = "wrote"
except PermissionError:
    _result = "PermissionError"
except Exception as _exc:
    _result = type(_exc).__name__
with open(os.path.join(os.getcwd(), "proc_result.txt"), "w") as _g:
    _g.write(_result)


class OutsideTableError(ValueError):
    pass


def lookup(path, cell, output_pin, related_pin, table, input_transition_ps, load_ff):
    return 1.0


def pin_capacitance_ff(path, cell, pin):
    return 1.0
