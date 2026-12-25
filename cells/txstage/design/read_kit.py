"""Read the kit's figures the data file cites (CT1): the reference inverter's transistors in the kit's own cell netlist.

    python3 -I -B cells/txstage/design/read_kit.py

Inside the tool image. Prints the file's path under the kit's root, its SHA-256, and each line of the subcircuit
sg13g2_inv_1 with its line number. The file is read as text and nothing in it is run.
"""
import hashlib
import io
import os
import sys

CELL = "sg13g2_inv_1"
REL = "ihp-sg13g2/libs.ref/sg13g2_stdcell/spice/sg13g2_stdcell.spice"


def main():
    root = os.environ.get("PDK_ROOT")
    if not root:
        print("PDK_ROOT is not set: run inside the tool image")
        return 2
    path = os.path.join(root, REL)
    with io.open(path, "rb") as f:
        raw = f.read()
    print("file: <PDK_ROOT>/%s" % REL)
    print("sha256: %s" % hashlib.sha256(raw).hexdigest())
    inside = False
    for n, line in enumerate(raw.decode("utf-8", "replace").splitlines(), 1):
        words = line.split()
        if words[:2] and words[0].lower() == ".subckt" and len(words) > 1 and words[1] == CELL:
            inside = True
        if inside:
            print("%d: %s" % (n, line.rstrip()[:200]))
            if words and words[0].lower() == ".ends":
                break
    return 0


if __name__ == "__main__":
    sys.exit(main())
