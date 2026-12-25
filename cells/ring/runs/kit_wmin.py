"""Exploration only: the narrowest and shortest bin of each sky130A transistor model the generator writes.

    python3 -I -B cells/ring/runs/kit_wmin.py

Reads the model files under $PDK_ROOT/sky130A/libs.ref/sky130_fd_pr/spice as text (never runs or imports
them) and prints, for each, the smallest wmin and lmin of its bins with the file and line of each.
"""
import io
import os
import re

FILES = ("sky130_fd_pr__nfet_01v8.pm3.spice", "sky130_fd_pr__pfet_01v8_hvt.pm3.spice")
NUM = r"([-+0-9.eE]+)"


def main():
    root = os.path.join(os.environ["PDK_ROOT"], "sky130A", "libs.ref", "sky130_fd_pr", "spice")
    for f in FILES:
        with io.open(os.path.join(root, f), encoding="utf-8", errors="replace") as fh:
            lines = fh.read().split("\n")
        best = {}
        for i, line in enumerate(lines, 1):
            for key in ("wmin", "lmin"):
                for m in re.finditer(r"\b%s\s*=\s*%s" % (key, NUM), line, re.I):
                    v = float(m.group(1))
                    if key not in best or v < best[key][0]:
                        best[key] = (v, i)
        for key in ("wmin", "lmin"):
            v, i = best[key]
            print("%s line %d: smallest %s = %g m" % (f, i, key, v))


if __name__ == "__main__":
    main()
