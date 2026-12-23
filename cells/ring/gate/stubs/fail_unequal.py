"""A failing stub of gate F1: the passing ring with, in stage 2 only, one input transistor UNEQUAL times the other. It must fail spacing, and only spacing."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ringstub   # noqa: E402

if __name__ == "__main__":
    sys.exit(ringstub.make(sys.argv[1:], variant="unequal"))
