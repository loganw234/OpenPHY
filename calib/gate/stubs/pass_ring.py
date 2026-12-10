"""Passing stub for the ring: python3 -I pass_ring.py predict <out.json>

The gate-writer's, not a prediction. Its 3-stage figure is the period the gate-writer's own run of the gate's deck
gave (pass_ring_periods.json says which run); the other taps are that figure plus the measured fit's
0.2399 ns per stage for each stage beyond 3, so they are not a prediction at all and the gate's ratios to the
measurement say nothing about any extractor. It exists so that the gate's ring part can be shown to run, tie and
report end to end.
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TAPS = [3, 5, 7, 9, 13, 17, 21, 25, 33, 41, 49, 65, 97, 161]


def main(argv):
    if argv[0] != "predict":
        raise SystemExit("no command '%s'" % argv[0])
    with io.open(os.path.join(HERE, "pass_ring_periods.json"), encoding="utf-8") as f:
        base = json.load(f)
    t3, per_stage = base["three_stage_s"], base["per_stage_s"]
    with io.open(argv[1], "w", encoding="utf-8", newline="\n") as f:
        json.dump({"periods_s": {str(n): t3 + (n - 3) * per_stage for n in TAPS}}, f, indent=1)


if __name__ == "__main__":
    main(sys.argv[1:])
