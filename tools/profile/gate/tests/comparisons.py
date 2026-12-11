"""Every comparison of a figure in check.py written with within() or apart() (round 8's form), and the breaks whose text
takes in that comparison, with their scenario.  python3 -I -B comparisons.py

A comparison with no break is printed "NO BREAK". A break is counted for a comparison when its old text contains the
comparison's own call (within(...) or apart(...)) and its new text does not."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.dirname(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)
import test_gate as h   # noqa: E402

CALL = re.compile(r"\b(within|apart)\((?:[^()]|\([^()]*\))*\)")


def main():
    src = open(os.path.join(h.GATE, "check.py"), encoding="utf-8").read()
    lines = src.splitlines()
    calls = []
    for n, line in enumerate(lines, 1):
        if line.lstrip().startswith(("def ", "#", '"""')):
            continue
        for m in CALL.finditer(line):
            calls.append((n, m.group(0)))
    bare = 0
    for n, call in calls:
        hits = [(e[0], e[1]) for e in h.BREAKS if (e[3] if len(e) > 3 else "check.py") == "check.py"
                and call in e[2][0] and call not in e[2][1]]
        if not hits:
            bare += 1
        print("check.py:%d  %s  %s" % (n, call, "; ".join("'%s' (%s)" % hb for hb in hits) if hits else "NO BREAK"))
    print("comparisons: %d calls of within/apart in check.py; %d with no break that takes the call out" % (len(calls), bare))


if __name__ == "__main__":
    main()
