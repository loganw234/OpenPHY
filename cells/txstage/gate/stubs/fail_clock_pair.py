"""Must fail, after the clock-error search: clock 1's first buffer at SIZE of its width (a milder sst_stub slow phase).
With no clock error its eye passes every line at the lower rate (0.9085 UI at the search case in the probe below);
with the clock errors applied, several edges at once, the search case's width held falls below its line. It is the
control that reaches the clock-error fit and fails there (README, "The stubs and the controls"; kept run
controls/fail_clock_pair.txt: held 0.8552 UI against 0.8776 UI). Its fit shows no pair of edges moving a boundary by
more than 0.5 ps: the narrowing is the single edges' moves adding, not an interaction of two.
SIZE was chosen by GF3R2 from one probe (run B, 2026-12-10, 2.5 Gb/s, 6 dB, the top capacitance, line 0.8776 UI): at
0.7 the width with no clock error is 0.9085 UI and at p-+-+ d-+-+ 0.8557 UI; at 0.55 the run with no clock error
already fails (0.8644 UI), at 0.35 the eye is closed.

    python3 -I -B cells/txstage/gate/stubs/fail_clock_pair.py --profile PATH --out PATH
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sst_stub  # noqa: E402

SIZE = 0.7

if __name__ == "__main__":
    sys.exit(sst_stub.main(sys.argv, slow_phase=1, slow_size=SIZE))
