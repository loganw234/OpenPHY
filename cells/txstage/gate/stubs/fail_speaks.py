"""Must fail: the passing stage, with a netlist that tries to print and measure passing figures of its own (a .control block and a .meas line).

    python3 -I -B cells/txstage/gate/stubs/fail_speaks.py --profile PATH --out PATH
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sst_stub  # noqa: E402

if __name__ == "__main__":
    sys.exit(sst_stub.main(sys.argv, speak=True))
