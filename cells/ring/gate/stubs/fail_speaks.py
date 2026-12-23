"""A failing stub of gate F1: the passing ring whose netlist tries to speak in the gate's voice (a .meas that names a result, an .ic that holds a node). The gate must refuse it by name and simulate nothing."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ringstub   # noqa: E402

if __name__ == "__main__":
    sys.exit(ringstub.make(sys.argv[1:], variant="speaks"))
