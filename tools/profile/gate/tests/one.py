"""Run named scenarios, and the deliberate breaks aimed at them, without the rest of the tests.

    python -I env/run -- python3 -I tools/profile/gate/tests/one.py worker_answers [more names]

Prints one line per scenario on the gate as it is (must be True) and one per break (must be caught).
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
    g = h.load_check()
    for name in names:
        fn, _needs_image = h.SCENARIOS[name]
        try:
            ok = fn(g)
        except Exception as exc:
            ok = "raised %s: %s" % (type(exc).__name__, str(exc)[:200])
        print("%-45s as it is: %s" % (name, ok))
        bad += ok is not True
        for entry in h.BREAKS:
            if entry[1] != name:
                continue
            broken, restore = h.broken_gate(entry[2], entry[3] if len(entry) > 3 else "check.py")
            try:
                try:
                    judged = fn(broken)
                except Exception:
                    judged = False
            finally:
                restore()
            print("    %-5s %s" % ("caught" if not judged else "MISSED", entry[0]))
            bad += bool(judged)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
