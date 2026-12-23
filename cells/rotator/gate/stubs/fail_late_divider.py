"""Gate F4 stub (must fail 4a): the ideal stand-in (--ideal-standin) with its divider released one o4 period late (a swap of lane phases). See build.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build  # noqa: E402

if __name__ == "__main__":
    sys.exit(build.main("ideal_late"))
