"""Gate F4 stub: see build.py and the gate's README for what this variant is and why it must fail."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build  # noqa: E402

if __name__ == "__main__":
    sys.exit(build.main("voice"))
