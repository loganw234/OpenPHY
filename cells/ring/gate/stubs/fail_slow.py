"""A failing stub of gate F1: the passing ring with its load resistors SLOW_FACTOR longer. It must fail reach, and only reach."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ringstub   # noqa: E402

if __name__ == "__main__":
    sys.exit(ringstub.make(sys.argv[1:], variant="slow"))
