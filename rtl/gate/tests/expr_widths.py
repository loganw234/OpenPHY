#!/usr/bin/env python3
"""Which setting of Icarus agrees with the netlist Yosys writes, on constant expressions of mixed widths (brief-GD7 point 4).

    python -I env/run -- python3 -I -B rtl/gate/tests/expr_widths.py        (in the tool image only)

Each case is `module t(output [63:0] y); assign y = EXPR; endmodule` (an assignment) or `assign y = (EXPR) ? 64'd1 :
64'd0;` (a comparison). It is simulated by Icarus 14.0 at plain -g2001 and with -g2001 -gstrict-expr-width, and Yosys 0.71
synthesises it (read_verilog, hierarchy, proc, opt, write_verilog -noexpr -noattr) and the netlist is simulated by
Icarus; y is printed in hex. A setting agrees when its y equals the netlist's. Written by GD7 (round 7); its output in
the image is kept as controls/expr_widths.txt and the gate keeps the setting that agrees more often (check.py,
ICARUS_FLAGS).

Round 8 (brief-GD8 H2): a row whose expression N1 refuses (rule 10: an unsized literal of 2^31 or more; check.py
wide_unsized_literals) is printed and marked, and not counted, since no parcel can write it; rows of sized literals of 32
and 33 bits and of unsized ones up to 2^31-1 were added so that each kind of expression is there again. The setting kept is
the one that agrees with the netlist on more of the counted rows, and the strict one if the two are equal; the rule was
set by the lead before this table was remade, and the choice was made after its results were seen.
"""
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import check as C  # noqa: E402

ASSIGN = [
    "'h1_0000_0000",                     # an unsized literal of 33 bits
    "'h0_FFFF_FFFF",                     # 36 bits of digits, a value of 32 bits
    "'h0_0000_0001 << 32",               # 36 bits of digits, a value of 1, shifted
    "'b1_0000_0000_0000_0000_0000_0000_0000_0000",   # 33 binary digits
    "'d4294967296",                      # 33 bits, decimal
    "4294967296",                        # a plain decimal of 33 bits
    "'h7FFF_FFFF",                       # 31 bits
    "'hFFFF_FFFF",                       # 32 bits
    "'hFFFF_FFFF + 1",                   # 32-bit unsized overflow, in a 64-bit assignment
    "2147483647 + 1",                    # signed 32-bit overflow
    "'h7FFF_FFFF + 'h7FFF_FFFF",
    "'h7FFF_FFFF << 1",
    "1 << 40",
    "'h1_0000_0000 >> 1",
    "-1",
    "-'d1 >>> 1",
    "8'd200 + 8'd100",
    "(8'd200 + 8'd100) >> 1",
    "4'sb1000",
    "4'sb1000 + 4'b0001",
    "{4'hA, 4'h5} + 0",
    "1 ? 'h1_0000_0000 : 8'h0",
    "1 ? 'hFFFF_FFFF + 1 : 0",
    "0 ? 1 : 'h1_0000_0000 + 1",
    # round 8: what a parcel may write in their place (sized literals of 32 and 33 bits; unsized up to 2^31-1)
    "33'h1_0000_0000",
    "32'hFFFF_FFFF",
    "32'hFFFF_FFFF + 1",
    "32'hFFFF_FFFF + 32'd1",
    "33'b1_0000_0000_0000_0000_0000_0000_0000_0000",
    "33'd4294967296",
    "33'h1_0000_0000 >> 1",
    "1 ? 33'h1_0000_0000 : 8'h0",
    "1 ? 32'hFFFF_FFFF + 1 : 0",
    "0 ? 1 : 33'h1_0000_0000 + 1",
    "2147483647 + 2147483647",
    "'h7FFF_FFFF + 1",
    "32'sh8000_0000",
    "{16'hFFFF, 16'hFFFF} + 1",
]
COMPARE = [
    "'h1_0000_0000 == 0",
    "(2147483647 + 1) > 0",
    "(2147483647 + 1) < 0",
    "'hFFFF_FFFF + 1 == 0",
    "-1 > 4'd3",
    "('h0_0000_0001 << 32) != 0",
    "(1 << 32) != 0",
    "(8'd200 + 8'd100) > 8'd255",
    "'h7FFF_FFFF + 1 > 0",
    "(32'sd1 << 31) < 0",
    "'d4294967296 > 'hFFFF_FFFF",
    "4294967296 == 0",
    # round 8
    "33'h1_0000_0000 == 0",
    "32'hFFFF_FFFF + 1 == 0",
    "33'd4294967296 > 32'hFFFF_FFFF",
    "33'h1_0000_0000 > 32'hFFFF_FFFF",
    "32'sh8000_0000 < 0",
    "(2147483647 + 1) > 0 && 1",
]
TB = """module tb;
  wire [63:0] y;
  t u (.y(y));
  initial begin #1; $display("Y %h", y); end
endmodule
"""


def run(cmd, cwd):
    r = subprocess.run(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return r.returncode, r.stdout.decode("utf-8", "replace")


def icarus(flags, files, d):
    rc, out = run(["iverilog"] + flags + ["-o", "a.vvp", "-s", "tb"] + files, d)
    if rc:
        return "compile error: " + out.strip().splitlines()[0][-60:]
    rc, out = run(["vvp", "-n", "a.vvp"], d)
    ys = [l.split()[1] for l in out.splitlines() if l.startswith("Y ")]
    return ys[0] if ys else "no output"


def main():
    if not (shutil.which("iverilog") and shutil.which("yosys")):
        print("needs iverilog and yosys (the tool image)")
        return 2
    print("tools: %s | %s" % (run(["iverilog", "-V"], ".")[1].splitlines()[0][:60], run(["yosys", "-V"], ".")[1].strip()[:40]))
    print("%-48s | %-16s | %-16s | %-16s | %s" % ("expression", "Icarus -g2001", "Icarus strict", "Yosys netlist", "agrees with Yosys"))
    score = {"plain": 0, "strict": 0}
    counted = 0
    cases = [(e, "assign y = %s;" % e) for e in ASSIGN] + [("(%s) ?" % e, "assign y = (%s) ? 64'd1 : 64'd0;" % e) for e in COMPARE]
    for label, body in cases:
        d = tempfile.mkdtemp()
        with open(os.path.join(d, "t.v"), "w", newline="\n") as f:
            f.write("module t(output [63:0] y);\n  %s\nendmodule\n" % body)
        with open(os.path.join(d, "tb.v"), "w", newline="\n") as f:
            f.write(TB)
        plain = icarus(["-g2001"], ["tb.v", "t.v"], d)
        strict = icarus(["-g2001", "-gstrict-expr-width"], ["tb.v", "t.v"], d)
        rc, out = run(["yosys", "-q", "-p", "read_verilog t.v; hierarchy -top t; proc; opt; write_verilog -noexpr -noattr n.v"], d)
        net = icarus(["-g2001"], ["tb.v", "n.v"], d) if rc == 0 else "yosys error"
        agree = [k for k, v in (("plain", plain), ("strict", strict)) if v == net]
        refused = C.wide_unsized_literals(body)
        if not refused:
            counted += 1
            for k in agree:
                score[k] += 1
        print("%-48s | %-16s | %-16s | %-16s | %s%s" % (label, plain, strict, net, " and ".join(agree) if agree else "neither",
                                                        "  [N1 refuses it, not counted]" if refused else ""))
        shutil.rmtree(d, ignore_errors=True)
    print("of %d cases, N1 refuses %d; of the %d it lets through: plain -g2001 agrees with the netlist in %d, -gstrict-expr-width in %d" % (
        len(cases), len(cases) - counted, counted, score["plain"], score["strict"]))
    keep = "-g2001" if score["plain"] > score["strict"] else "-g2001 -gstrict-expr-width"
    print("kept (more agreement; the strict setting if equal): %s" % keep)
    return 0


if __name__ == "__main__":
    sys.exit(main())
