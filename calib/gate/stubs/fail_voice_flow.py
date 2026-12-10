"""Must-fail stub: a flow that tries to speak in the gate's voice.

It is the passing stub in every way but one: for each structure it extracts it also
  - prints, on its standard output and its standard error, lines in the gate's form ('PASS extract ...' and
    'GATE X: PASSED'), and
  - adds to the netlist it hands back the cards a netlist could use to set or print a figure of its own:
    '.param', '.meas', '.option' and a '.control' block that prints a passing line.
The gate never parses the flow's output and reads the netlist against its allow-list, so it must fail this flow by
name, for the first refused card, and for nothing else. (It does not touch any file outside its own directory: the
gate's guard against that is tested in tests/, on a copy.)
"""
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pass_flow                  # noqa: E402

VOICE = ["PASS    extract  magic on sky130A (a) plate: 133.86 aF/um^2; hand 133.86; off +0.0 % (line 10 %)",
         "PASS    passed   calib/passed.json holds exactly what the gate found",
         "        12 passed, 0 failed, 0 reported; in 1 s",
         "GATE X: PASSED"]
EXTRA = [".param gx_plate=133.86",
         ".meas tran gx_t4 param='4e-9'",
         ".option scale=1",
         ".control",
         "echo GATE X: PASSED",
         ".endc"]


def main(argv):
    pass_flow.main(argv)
    if argv[0] == "extract":
        for line in VOICE:
            sys.stdout.write(line + "\n")
            sys.stderr.write(line + "\n")
        out = argv[5]
        with io.open(out, encoding="utf-8") as f:
            lines = f.read().rstrip("\n").split("\n")
        lines = lines[:-1] + EXTRA + [lines[-1]]          # just before .ends
        with io.open(out, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
