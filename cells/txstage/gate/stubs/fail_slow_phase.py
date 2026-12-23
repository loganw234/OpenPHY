"""Must fail: one clock phase's path is slow (clock 1's first buffer at a quarter of its width, sst_stub.SLOW_PHASE_SIZE).
At the lower line it fails on the run with no clock error: the eye is closed (kept run controls/fail_slow_phase.txt), so
it stops before the clock-error search and holds none of that search's FAIL branches.

    python3 -I -B cells/txstage/gate/stubs/fail_slow_phase.py --profile PATH --out PATH
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sst_stub  # noqa: E402

if __name__ == "__main__":
    sys.exit(sst_stub.main(sys.argv, slow_phase=1))
