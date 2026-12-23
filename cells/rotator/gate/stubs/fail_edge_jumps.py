"""Gate F4 stub (must fail 2b): the ideal stand-in (ideal_interp.cir, --ideal-standin) with its strobe pin tied high, so the
code is not registered and changes mid-edge with no retiming. What 2b shows of it is edges that jump by more than a
step can move them (missing and extra edges), not a runt: named for what it shows by GF4R2 (it was fail_runt.py;
WF4's F11). The build variant keeps its first name, 'ideal_runt'. See build.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build  # noqa: E402

if __name__ == "__main__":
    sys.exit(build.main("ideal_runt"))
