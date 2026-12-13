#!/usr/bin/env python3
"""Must fail, for one reason only: at sky-s-idn's slow corner the answer names the typical section (tt) where the
slow one (ss) is asked. Everything else is the passing stub's."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pass_generator as g  # noqa: E402


def change(out):
    out["members"]["sky-s-idn"]["slow"]["corner"]["process_section"] = "tt"


if __name__ == "__main__":
    sys.exit(g.main(sys.argv, change))
