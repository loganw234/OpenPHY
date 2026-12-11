"""Run named scenarios, and the deliberate breaks aimed at them, without the rest of the tests, by the same rules as the tests.

    python -I env/run -- python3 -I -B tools/profile/gate/tests/one.py worker_answers [more names]
    python -I env/run -- python3 -I -B tools/profile/gate/tests/one.py ALL

Prints one line per scenario on the gate as it is (must be True) and one per break: 'caught' only when the scenario held on the gate
as it is and returns false on the broken gate; every other verdict (missed, no baseline, anchor, typing, raised, other exception,
skipped) is a failure of the run, and the exit code is 1; so is a break caught only by an exception without a mark for it (GA10).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.dirname(HERE), os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))):
    if p not in sys.path:
        sys.path.insert(0, p)
import test_gate as h   # noqa: E402


def main(names):
    bad = 0
    verdicts = []
    caught = []
    g = h.load_check()
    scenarios = {n: h.SCENARIOS[n] for n in names}
    base, _skipped = h.take_baseline(scenarios, h.HAVE_IMAGE, g)
    for name in names:
        h.tell("%-45s as it is: %s" % (name, base[name]))
        bad += base[name] is not True
        for entry in h.BREAKS:
            if entry[1] != name:
                continue
            verdict, detail = h.judge(entry, base)
            verdicts.append(verdict)
            if verdict == "caught":
                caught.append((entry[0], entry[1]))
            h.tell("    %-11s %s  [%s]" % (verdict, entry[0], h.kind_of(entry[0], entry[1]) if verdict == "caught" else detail))
            bad += verdict != "caught"
    line, ok = h.tally(verdicts, len(h.only_by_exception(caught)))
    held = sum(1 for n in names if base[n] is True)
    h.tell("baseline: %d of %d named scenarios hold on the gate as it is" % (held, len(names)))
    h.tell(h.kinds_line(caught))
    h.tell(line)
    return 1 if (bad or not ok) else 0


if __name__ == "__main__":
    # ALL names every registered scenario, in name order (GA10: the whole set of breaks in one process, without unittest)
    sys.exit(main(sorted(h.SCENARIOS) if sys.argv[1:] == ["ALL"] else sys.argv[1:]))
