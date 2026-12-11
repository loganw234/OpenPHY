"""Every deliberate break's anchor, counted in the file it is written into, without running any scenario (seconds).

    python -I env/run -- python3 -I -B tools/profile/gate/tests/anchors.py

Prints, per file, how many breaks are aimed at it, then every break whose anchor is not found exactly once (by its label,
the file and the count), and a last line with the totals. Exits 1 if any anchor is not found exactly once, or if a break
names a scenario the harness does not hold, or if two breaks share a label; 0 otherwise. A break whose anchor is not found
exactly once breaks nothing: the full suite counts it as "anchor", a failure (test_gate.tally).
"""
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.dirname(HERE), os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))):
    if p not in sys.path:
        sys.path.insert(0, p)
sys.dont_write_bytecode = True
import test_gate as h   # noqa: E402


def path_of(target):
    if "/" in target:
        return os.path.join(h.ROOT, *target.split("/"))
    return os.path.join(h.GATE, target)


def main():
    texts, per_file, bad = {}, {}, []
    labels = {}
    for entry in h.BREAKS:
        label, scenario, (old, _new) = entry[:3]
        target = entry[3] if len(entry) > 3 else "check.py"
        if target not in texts:
            with io.open(path_of(target), encoding="utf-8") as f:
                texts[target] = f.read()
        per_file[target] = per_file.get(target, 0) + 1
        n = texts[target].count(old)
        if n != 1:
            bad.append("anchor found %d times in %s: %s  [%r]" % (n, target, label, old[:60]))
        if scenario not in h.SCENARIOS:
            bad.append("no scenario %s: %s" % (scenario, label))
        labels[label] = labels.get(label, 0) + 1
    for label, n in sorted(labels.items()):
        if n > 1:
            bad.append("label used %d times: %s" % (n, label))
    for target in sorted(per_file):
        print("%-20s %d breaks" % (target, per_file[target]))
    for line in bad:
        print(line)
    print("anchors: %d breaks, %d scenarios; %d anchors found exactly once; %d faults" % (
        len(h.BREAKS), len(h.SCENARIOS), len(h.BREAKS) - sum(1 for b in bad if b.startswith("anchor found")), len(bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
