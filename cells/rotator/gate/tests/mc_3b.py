"""Gate F4, check 3b: how often a design passes, by Monte Carlo (no simulator; a second or two).

The model: one instance's peak-to-peak spacing error under mismatch is normal with mean m and standard deviation
s = r m (r is the design's spread as a share of its mean). The design's true mean + 3 sd is k times the line. 3b
takes N instances and passes when every instance is within the line and their mean + 3 sample sd (ddof 1) is
within it. Printed: the chance of a pass at k = 0.5, 1.0, 1.5, 2.0, for each N and r given.

    python3 -I -B cells/rotator/gate/tests/mc_3b.py [N ...]
"""
import sys

import numpy as np

DRAWS = 20000
SEED = 20261210


def chance_of_pass(n, k, r, rng, line=1.0):
    m = k * line / (1.0 + 3.0 * r)
    x = rng.normal(m, r * m, size=(DRAWS, n))
    each = np.all(x <= line, axis=1)
    stat = x.mean(axis=1) + 3.0 * x.std(axis=1, ddof=1)
    return float(np.mean(each & (stat <= line)))


def main(argv):
    ns = [int(a) for a in argv] or [2, 6]
    rng = np.random.default_rng(SEED)
    print("3b's chance of a pass (%d draws a cell, seed %d); k = the design's true mean + 3 sd over the line" % (DRAWS, SEED))
    print("| N | sd/mean | k = 0.5 | k = 1.0 | k = 1.5 | k = 2.0 |")
    print("|---|---|---|---|---|---|")
    for n in ns:
        for r in (0.1, 0.25, 0.5):
            cells = ["%.3f" % chance_of_pass(n, k, r, rng) for k in (0.5, 1.0, 1.5, 2.0)]
            print("| %d | %.2f | %s |" % (n, r, " | ".join(cells)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
