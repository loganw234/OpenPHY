"""The passing stub of gate F1: the lead's hand-made current-mode ring (ringstub.py), as it is."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ringstub   # noqa: E402

if __name__ == "__main__":
    sys.exit(ringstub.make(sys.argv[1:], variant="pass"))
