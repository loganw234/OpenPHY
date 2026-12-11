#!/usr/bin/env python3
"""How Icarus (at the gate's flags) and Yosys (the gate's L2/L3 script) read real literals, in five contexts (brief-GD9 C.2).

    python -I env/run -- python3 -I -B rtl/gate/tests/real_forms.py        (in the tool image only)

Prints, per form and context: what N1's LITERAL reads, Icarus's values and the netlist's (or Yosys's error), and SAME or
DIFFER. Written by GD9 (round 9); its output in the image is kept as controls/real_forms.txt. N1's rule 12 rests on it.
"""
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import check as C  # noqa: E402

FORMS = ["0.5", "1.5", "2.5", "1.0", "3.7E-1", "1e3", "1.0e2", "1_0.5", "1.5e+1", "2147483647.0", "2147483648.0",
         "4294967295.0", "1e10", "1.0E15"]
XS = [0, 1, 3, 2 ** 31, 2 ** 40]
CTX = {
    "assign": ("output [15:0] a16, output [31:0] a32, output [47:0] a48", "assign a16 = L; assign a32 = L; assign a48 = L;", ["a16", "a32", "a48"]),
    "compare": ("output c32, output c48", "assign c32 = x[31:0] > L; assign c48 = x > L;", ["c32", "c48"]),
    "sum": ("output [47:0] s48", "assign s48 = x + L;", ["s48"]),
    "param": ("output [47:0] p48", "localparam P = L; assign p48 = P;", ["p48"]),
    "delay": ("output reg [47:0] r", "always @(posedge clk) r <= #L x;", ["r"]),
}


def run(cmd, cwd):
    r = subprocess.run(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120)
    return r.returncode, r.stdout.decode("utf-8", "replace")


def tb(outs):
    decl = "\n".join("  wire [47:0] %s;" % o for o in outs)
    conn = ", ".join(".%s(%s)" % (o, o) for o in outs)
    body = "\n".join("    x = 48'd%d; clk = 0; #5 clk = 1; #20; $display(\"Y %d %s\", %s);" % (v, i, " ".join(["%h"] * len(outs)), ", ".join(outs))
                     for i, v in enumerate(XS))
    return "module tb;\n  reg [47:0] x; reg clk;\n%s\n  t u (.clk(clk), .x(x), %s);\n  initial begin\n%s\n  end\nendmodule\n" % (decl, conn, body)


def sim(files, d):
    rc, out = run(["iverilog"] + C.ICARUS_FLAGS + ["-o", "a.vvp", "-s", "tb"] + files, d)
    if rc:
        return "compile error: " + " / ".join(l.strip() for l in out.splitlines()[:2])[:140]
    rc, out = run(["vvp", "-n", "a.vvp"], d)
    return " ".join(l.split(None, 2)[2] for l in out.splitlines() if l.startswith("Y ")) or "no output: " + out[-100:]


def main():
    cells, why = C.cell_models(shutil.which("yosys-config"))
    print("tools: %s | %s" % (run(["iverilog", "-V"], ".")[1].splitlines()[0][:60], run(["yosys", "-V"], ".")[1].strip()[:40]))
    print("x values: %s" % XS)
    for lit in FORMS:
        print("== %s  LITERAL reads: %s  rule 10: %s" % (lit, C.literals(lit), C.wide_unsized_literals(lit)))
        for name, (ports, body, outs) in CTX.items():
            d = tempfile.mkdtemp()
            try:
                with open(os.path.join(d, "t.v"), "w", newline="\n") as f:
                    f.write("module t(input clk, input [47:0] x, %s);\n  %s\nendmodule\n" % (ports, body.replace("L;", lit + ";").replace("#L", "#" + lit)))
                with open(os.path.join(d, "tb.v"), "w", newline="\n") as f:
                    f.write(tb(outs))
                src = sim(["tb.v", "t.v"], d)
                rc, out = run(["yosys", "-q", "-p", "; ".join(C.yosys_script(["t.v"], "t", {}, "n.v"))], d)
                if rc:
                    errs = [l for l in out.splitlines() if "ERROR" in l or "rror" in l]
                    net = "yosys rc %d: %s" % (rc, (errs[0] if errs else out.strip().splitlines()[-1] if out.strip() else "")[:140])
                else:
                    warn = [l for l in out.splitlines() if "arning" in l]
                    net = sim(["tb.v", "n.v", cells], d) + ("  [yosys: %s]" % warn[0][:100] if warn else "")
                same = "SAME" if src == net.split("  [")[0] else "DIFFER"
                print("  %-8s icarus: %s\n  %-8s netlist: %s  -> %s" % (name, src, "", net, same))
            finally:
                shutil.rmtree(d, ignore_errors=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
