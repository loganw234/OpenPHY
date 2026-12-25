"""Exploration only: print the lines of the kit's ngspice files that match a pattern, with file and line.

    python3 -I -B cells/ring/runs/kit_grep.py KIT_SUBDIR REGEX [CONTEXT]

Reads files under $PDK_ROOT/<KIT_SUBDIR> as text (never runs or imports them). Prints at most 400 lines.
"""
import io
import os
import re
import sys


def main(argv):
    sub, pat = argv[0], re.compile(argv[1], re.I)
    ctx = int(argv[2]) if len(argv) > 2 else 0
    root = os.path.join(os.environ["PDK_ROOT"], sub)
    shown = 0
    for d, _, fs in sorted(os.walk(root)):
        for f in sorted(fs):
            p = os.path.join(d, f)
            if os.path.getsize(p) > 50e6:
                continue
            try:
                with io.open(p, encoding="utf-8", errors="replace") as fh:
                    lines = fh.read().split("\n")
            except OSError:
                continue
            for i, line in enumerate(lines):
                if pat.search(line):
                    for j in range(max(0, i - ctx), min(len(lines), i + ctx + 1)):
                        print("%s:%d: %s" % (os.path.relpath(p, os.environ["PDK_ROOT"]), j + 1, lines[j][:300]))
                        shown += 1
                    if ctx:
                        print("--")
                    if shown > 400:
                        print("(cut at 400 lines)")
                        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
