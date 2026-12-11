#!/usr/bin/env python3
"""Which unsized literals Icarus (as the gate runs it) and Yosys (as L3 runs it) read differently (brief-GD8, H1.a).

    python -I env/run -- python3 -I -B rtl/gate/tests/literal_forms.py        (in the tool image only)

For each value (2^31-1, 2^31, 2^32-1, 2^32) and each unsized form of it (hex, decimal, octal and binary, each unsigned
and signed, and the plain decimal), one module uses the literal in an assignment, a comparison, an equality and an
addition, in contexts narrower than, equal to and wider than 32 bits, with an input x of that width:
    a16 a32 a48      = L                       (assignment)
    c16 c32 c33 c48  = x > L                   (comparison)
    q32 q33          = x == L                  (equality)
    s16 s32 s33 s48  = x + L                   (addition, the result as wide as x)
x takes nine values (0, 1, 2^15, 2^31-1, 2^31, 2^32-1, 2^32, 2^32+5, 2^47+3, each cut to the context's width). The
module is simulated by Icarus at -g2001 and at -g2001 -gstrict-expr-width, and its netlist, made by the gate's own Yosys
script (check.yosys_script, L2's steps and L3's), is simulated by Icarus at the gate's flags with the image's cell
models. Each output is printed in hex at each x. A literal "differs" under a setting when any printed value of that
setting differs from the netlist's. Written by GD8 (round 8); its output in the image is kept as
controls/literal_forms.txt.
"""
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import check as C  # noqa: E402

VALUES = [(2 ** 31 - 1, "2^31-1"), (2 ** 31, "2^31"), (2 ** 32 - 1, "2^32-1"), (2 ** 32, "2^32")]
XS = [0, 1, 2 ** 15, 2 ** 31 - 1, 2 ** 31, 2 ** 32 - 1, 2 ** 32, 2 ** 32 + 5, 2 ** 47 + 3]


def forms(v):
    o = []
    for s in ("", "s"):
        o.append("'%sh%X" % (s, v))
        o.append("'%sd%d" % (s, v))
        o.append("'%so%o" % (s, v))
        o.append("'%sb%s" % (s, bin(v)[2:]))
    o.append("%d" % v)
    return o


MODULE = """module t(input [47:0] x, output [15:0] a16, output [31:0] a32, output [47:0] a48,
         output c16, output c32, output c33, output c48, output q32, output q33,
         output [15:0] s16, output [31:0] s32, output [32:0] s33, output [47:0] s48);
  wire [15:0] x16 = x[15:0];
  wire [31:0] x32 = x[31:0];
  wire [32:0] x33 = x[32:0];
  wire [47:0] x48 = x;
  assign a16 = L;
  assign a32 = L;
  assign a48 = L;
  assign c16 = x16 > L;
  assign c32 = x32 > L;
  assign c33 = x33 > L;
  assign c48 = x48 > L;
  assign q32 = x32 == L;
  assign q33 = x33 == L;
  assign s16 = x16 + L;
  assign s32 = x32 + L;
  assign s33 = x33 + L;
  assign s48 = x48 + L;
endmodule
"""
OUTS = ["a16", "a32", "a48", "c16", "c32", "c33", "c48", "q32", "q33", "s16", "s32", "s33", "s48"]
TB = """module tb;
  reg [47:0] x;
%s
  t u (.x(x), %s);
  initial begin
%s
  end
endmodule
""" % ("\n".join("  wire [47:0] %s;" % o for o in OUTS),
       ", ".join(".%s(%s)" % (o, o) for o in OUTS),
       "\n".join("    x = 48'd%d; #1; $display(\"Y %d %s\", %s);" % (xv, i, " ".join(["%h"] * len(OUTS)), ", ".join(OUTS)) for i, xv in enumerate(XS)))


def run(cmd, cwd):
    r = subprocess.run(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return r.returncode, r.stdout.decode("utf-8", "replace")


def sim(flags, files, d):
    rc, out = run(["iverilog"] + flags + ["-o", "a.vvp", "-s", "tb"] + files, d)
    if rc:
        return None, "compile error: " + out.strip().splitlines()[0][-80:]
    rc, out = run(["vvp", "-n", "a.vvp"], d)
    rows = {}
    for l in out.splitlines():
        p = l.split()
        if p and p[0] == "Y":
            rows[int(p[1])] = dict(zip(OUTS, p[2:]))
    return rows, None


def differ(a, b):
    """The outputs (each with the first x index) where two runs differ."""
    out = []
    for o in OUTS:
        for i in range(len(XS)):
            if a.get(i, {}).get(o) != b.get(i, {}).get(o):
                out.append("%s@x%d" % (o, i))
                break
    return out


def main():
    if not (shutil.which("iverilog") and shutil.which("yosys")):
        print("needs iverilog and yosys (the tool image)")
        return 2
    cells, why = C.cell_models(shutil.which("yosys-config"))
    if cells is None:
        print("no cell models: %s" % why)
        return 2
    print("tools: %s | %s" % (run(["iverilog", "-V"], ".")[1].splitlines()[0][:60], run(["yosys", "-V"], ".")[1].strip()[:40]))
    print("x values: " + ", ".join("x%d=%d" % (i, v) for i, v in enumerate(XS)))
    print("%-8s %-42s | %-40s | %s" % ("value", "literal", "-g2001 differs from the netlist at", "-g2001 -gstrict-expr-width differs at"))
    total = {"plain": 0, "strict": 0}
    for v, vname in VALUES:
        for lit in forms(v):
            d = tempfile.mkdtemp()
            try:
                with open(os.path.join(d, "t.v"), "w", newline="\n") as f:
                    f.write(MODULE.replace(" L;", " %s;" % lit))
                with open(os.path.join(d, "tb.v"), "w", newline="\n") as f:
                    f.write(TB)
                cmds = C.yosys_script(["t.v"], "t", {}, "n.v")
                rc, out = run(["yosys", "-q", "-p", "; ".join(cmds)], d)
                if rc:
                    print("%-8s %-42s | yosys error: %s" % (vname, lit, out.strip().splitlines()[-1][:60] if out.strip() else rc))
                    continue
                net, err = sim(C.ICARUS_FLAGS, ["tb.v", "n.v", cells], d)
                res = {}
                for k, flags in (("plain", ["-g2001"]), ("strict", ["-g2001", "-gstrict-expr-width"])):
                    src, e2 = sim(flags, ["tb.v", "t.v"], d)
                    if src is None or net is None:
                        res[k] = "error: " + (e2 or err)
                        continue
                    dd = differ(src, net)
                    res[k] = " ".join(dd) if dd else "-"
                    total[k] += 1 if dd else 0
                print("%-8s %-42s | %-40s | %s" % (vname, lit, res["plain"], res["strict"]))
            finally:
                shutil.rmtree(d, ignore_errors=True)
    n = len(VALUES) * len(forms(1))
    print("of %d literals: %d differ from the netlist in some context at -g2001, %d at -g2001 -gstrict-expr-width" % (n, total["plain"], total["strict"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
