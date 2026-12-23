"""The passing stub: the hand-made stage and driver at full strength.

    python3 -I -B cells/txstage/gate/stubs/pass_sst.py --profile PATH --out PATH
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sst_stub  # noqa: E402

if __name__ == "__main__":
    sys.exit(sst_stub.main(sys.argv))
