"""Must fail: the same driver at a third of its strength (each slice three times the resistance, a third the width).

    python3 -I -B cells/txstage/gate/stubs/fail_third_strength.py --profile PATH --out PATH
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sst_stub  # noqa: E402

if __name__ == "__main__":
    sys.exit(sst_stub.main(sys.argv, strength=1.0 / 3.0))
