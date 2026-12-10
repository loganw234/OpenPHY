#!/usr/bin/env python3
"""Where Yosys 0.71 (L2) reads less than, or other than, what Icarus 14.0 runs: one small design per case, both tools.

    python -I env/run -- python3 -I -B rtl/gate/tests/tool_differences.py      (in the tool image only)

Each case is a top module `t` with inputs en, d (a latch probe) or a, rst (a loop probe) and an output y. Icarus runs it
under a testbench of this script's that drives a fixed sequence and prints y after each step: a latch or loop shows as y
holding a value its inputs no longer give. Yosys runs L2's script on the same file (the script check.py builds:
read_verilog -defer, hierarchy -check -top t, proc, flatten, opt_clean, check -assert, no $dlatch/$adlatch/$dlatchsr).
A case is a difference when Icarus holds state and L2 passes. N1 is also run on each case's file (stub mode off), so
the table says whether the gate refuses the source before either tool sees it. Written by GD4 for round 6 (brief-GD6
item 4, WD3-report.md finding 7); its output in the image is kept as controls/tool_differences.txt.

Round 7 (brief-GD7): Icarus runs at the gate's flags (-g2001), and where -gstrict-expr-width gives another pattern it is
shown; the verifier WD4's cases are added (white space before a hot comment's word, a list with or or commas, the order
of execution, a name of another module, a function reading a module signal, a declaration in a named block), and the
white-space bytes other than space, tab and newline; and a column L3: where L2 passes, the netlist written in the same
run of Yosys (check.L3_SCRIPT) is simulated under the same testbench with Yosys's cell models, and L3 passes when its
last pattern is the source's and neither holds x or z (the gate compares every line; this testbench prints one).
"""
import contextlib
import io
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
GATE = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(GATE))
sys.path.insert(0, GATE)

L2 = ["proc", "flatten", "opt_clean", "check -assert", "select -assert-none t:$dlatch t:$adlatch t:$dlatchsr"]

LATCH_TB = """module tb;
  reg en, d, a, b; wire y;
  t dut(.en(en), .d(d), .a(a), .b(b), .y(y));
  initial begin
    a = 0; b = 0;
    en = 1; d = 1; #1 $write("%b", y);
    en = 0; d = 0; #1 $write("%b", y);
    a = 1;  b = 1; #1 $write("%b", y);
    en = 1; d = 0; #1 $write("%b", y);
    en = 0; d = 1; #1 $write("%b\\n", y);
    $finish;
  end
endmodule
"""
# a plain combinational y = en & d gives 10000 (with a = b = 1 at step 3: 10000); a latch on d enabled by en gives 11100
LOOP_TB = """module tb;
  reg a, rst; wire y;
  t dut(.a(a), .rst(rst), .y(y));
  initial begin
    rst = 1; a = 1; #1 $write("%b", y);
    a = 0; #1 $write("%b", y);
    rst = 0; #1 $write("%b", y);
    a = 1; #1 $write("%b", y);
    a = 0; #1 $write("%b\\n", y);
    $finish;
  end
endmodule
"""
# without the loop (y = a) 10010; with the loop (y = a | y & rst) 11010

LATCH_PORTS = "module t(input en, input d, input a, input b, output y);"
LOOP_PORTS = "module t(input a, input rst, output y);"


def latch_in_helper(attr):
    return LATCH_PORTS + """
  h u(.en(en), .d(d), .q(y));
endmodule
%s module h(input en, input d, output reg q);
  always @(en or d) if (en) q = d;
endmodule
""" % attr


def loop_in_helper(attr):
    return LOOP_PORTS + """
  wire lp, lq;
  p u(.a(lq), .y(lp));
  assign lq = a | (lp & rst);
  assign y = lp;
endmodule
%s module p(input a, output y);
  assign y = a;
endmodule
""" % attr


def translate(open_c, close_c):
    return LATCH_PORTS + """
  reg q;
  %s
  always @* if (en) q = d;
  %s
  assign y = q;
endmodule
""" % (open_c, close_c)


def case_comment(c):
    return LATCH_PORTS + """
  reg q;
  always @* begin
    case (en) %s
      1'b1: q = d;
    endcase
  end
  assign y = q;
endmodule
""" % c


def gen_by(param_expr):
    # branch taken when the expression is true holds a latch; the other is plain logic
    return LATCH_PORTS + """
  localparam P = %s;
  generate if (P) begin : g_latch
    reg q;
    always @* if (en) q = d;
    assign y = q;
  end else begin : g_comb
    assign y = en & d;
  end endgenerate
endmodule
""" % param_expr


CASES = [
    # (name, kind, source, note)
    ("control: a plain latch", "latch", LATCH_PORTS + "\n  reg q;\n  always @* if (en) q = d;\n  assign y = q;\nendmodule\n", ""),
    ("control: a plain loop through a helper", "loop", loop_in_helper(""), ""),
    ("(* keep_hierarchy *) on a helper with a loop", "loop", loop_in_helper("(* keep_hierarchy *)"), "WD3"),
    ("(* keep_hierarchy *) on a helper with a latch", "latch", latch_in_helper("(* keep_hierarchy *)"), ""),
    ("(* blackbox *) on a helper with a loop", "loop", loop_in_helper("(* blackbox *)"), "WD3"),
    ("(* blackbox *) on a helper with a latch", "latch", latch_in_helper("(* blackbox *)"), "WD3"),
    ("(* whitebox *) on a helper with a latch", "latch", latch_in_helper("(* whitebox *)"), ""),
    ("(* whitebox *) on a helper with a loop", "loop", loop_in_helper("(* whitebox *)"), ""),
    ("(* keep *) on a helper with a loop", "loop", loop_in_helper("(* keep *)"), ""),
    ("(* nolatches *) on a helper with a latch", "latch", latch_in_helper("(* nolatches *)"), ""),
    ("(* lib_whitebox *) on a helper with a latch", "latch", latch_in_helper("(* lib_whitebox *)"), ""),
    ("an empty helper module beside the logic", "latch", LATCH_PORTS + "\n  reg q;\n  e u();\n  always @* if (en) q = d;\n  assign y = q;\nendmodule\nmodule e;\nendmodule\n", ""),
    ("// synopsys translate_off around a latch", "latch", translate("// synopsys translate_off", "// synopsys translate_on"), ""),
    ("// synthesis translate_off around a latch", "latch", translate("// synthesis translate_off", "// synthesis translate_on"), ""),
    ("/* synopsys translate_off */ around a latch", "latch", translate("/* synopsys translate_off */", "/* synopsys translate_on */"), ""),
    ("// pragma translate_off around a latch", "latch", translate("// pragma translate_off", "// pragma translate_on"), ""),
    ("// synopsys full_case on an incomplete case", "latch", case_comment("// synopsys full_case"), ""),
    ("// synopsys parallel_case on an incomplete case", "latch", case_comment("// synopsys parallel_case"), ""),
    ("// synthesis full_case on an incomplete case", "latch", case_comment("// synthesis full_case"), ""),
    ("/* synopsys full_case parallel_case */ on an incomplete case", "latch", case_comment("/* synopsys full_case parallel_case */"), ""),
    ("//synopsys full_case (no space)", "latch", case_comment("//synopsys full_case"), ""),
    ("//<tab>synopsys full_case", "latch", case_comment("//\tsynopsys full_case"), ""),
    ("// Synopsys full_case (capital S)", "latch", case_comment("// Synopsys full_case"), ""),
    ("// SYNTHESIS full_case (capitals)", "latch", case_comment("// SYNTHESIS full_case"), ""),
    ("// a note: synopsys full_case (not the first word)", "latch", case_comment("// a note: synopsys full_case"), ""),
    ("/*synthesis full_case*/ (no spaces)", "latch", case_comment("/*synthesis full_case*/"), ""),
    ("// synopsys parallel_case full_case (second word)", "latch", case_comment("// synopsys parallel_case full_case"), ""),
    ("(* full_case *) on an incomplete case", "latch", LATCH_PORTS + "\n  reg q;\n  always @* begin\n    (* full_case *)\n    case (en)\n      1'b1: q = d;\n    endcase\n  end\n  assign y = q;\nendmodule\n", ""),
    ("a specify block beside a latch", "latch", LATCH_PORTS + "\n  reg q;\n  always @* if (en) q = d;\n  assign y = q;\n  specify\n    (d => y) = 1;\n  endspecify\nendmodule\n", ""),
    ("a parameter overridden by name on a helper, choosing a latch", "latch", LATCH_PORTS + """
  h #(.L(1)) u(.en(en), .d(d), .q(y));
endmodule
module h #(parameter L = 0) (input en, input d, output q);
  generate if (L) begin : g_l
    reg r;
    always @* if (en) r = d;
    assign q = r;
  end else begin : g_c
    assign q = en & d;
  end endgenerate
endmodule
""", ""),
    ("generate on 2147483647 + 1 < 0 (32-bit overflow)", "latch", gen_by("(2147483647 + 1) < 0"), ""),
    ("generate on 2147483647 + 1 > 0 (32-bit overflow, the latch where Icarus goes)", "latch", gen_by("(2147483647 + 1) > 0"), ""),
    ("translate_off around a second driver of a register the logic reads", "latch", LATCH_PORTS + """
  reg q;
  always @* q = en & d;
  // synopsys translate_off
  always @* if (en) q = d; else q = q;
  // synopsys translate_on
  assign y = q;
endmodule
""", ""),
    ("generate on an unsized literal wider than 32 bits ('h1_0000_0000 == 0)", "latch", gen_by("'h1_0000_0000 == 0"), ""),
    ("generate on a real (2.5 > 2)", "latch", gen_by("2.5 > 2"), ""),
    ("generate on -1 > 4'd3 (signed against unsigned)", "latch", gen_by("-1 > 4'd3"), ""),
    ("generate on 7 / 2 == 3 (integer division)", "latch", gen_by("7 / 2 == 3"), ""),
    ("generate on 1 << 40 == 0", "latch", gen_by("(1 << 40) == 0"), ""),
    ("an initial block setting a register the logic reads", "latch", LATCH_PORTS + "\n  reg m;\n  initial m = 1'b1;\n  assign y = m ? (en & d) : 1'b0;\nendmodule\n", ""),
    ("an initial block that toggles a register for ever", "latch", LATCH_PORTS + "\n  reg m;\n  initial begin m = 1'b0; forever #1 m = ~m; end\n  assign y = en & d;\nendmodule\n", ""),
    ("an incomplete sensitivity list, always @(en)", "latch", LATCH_PORTS + "\n  reg q;\n  always @(en) q = en & d;\n  assign y = q;\nendmodule\n", ""),
    ("an incomplete sensitivity list, always @(a) on en & d", "latch", LATCH_PORTS + "\n  reg q;\n  always @(a) q = en & d;\n  assign y = q;\nendmodule\n", ""),
    ("a register read before it is written in always @*", "latch", LATCH_PORTS + "\n  reg q, r;\n  always @* begin q = r; r = en & d; end\n  assign y = q;\nendmodule\n", ""),
    ("an x assigned in a branch (1'bx when en is 0)", "latch", LATCH_PORTS + "\n  assign y = en ? d : 1'bx;\nendmodule\n", ""),
    ("a casez with ? on an incomplete case", "latch", LATCH_PORTS + "\n  reg q;\n  always @* begin\n    casez ({en, d})\n      2'b1?: q = d;\n    endcase\n  end\n  assign y = q;\nendmodule\n", ""),
    # round 7: the verifier WD4's cases (WD4-report.md findings 1 to 5), written again here from its report
    ("//  synopsys full_case (two spaces)", "latch", case_comment("//  synopsys full_case"), "WD4"),
    ("/*  synopsys full_case */ (two spaces)", "latch", case_comment("/*  synopsys full_case */"), "WD4"),
    ("// <tab>synopsys full_case (a space, then a tab)", "latch", case_comment("// \tsynopsys full_case"), "WD4"),
    ("//<tab><tab>synthesis full_case", "latch", case_comment("//\t\tsynthesis full_case"), "WD4"),
    ("/*<newline>synopsys full_case */", "latch", case_comment("/*\nsynopsys full_case */"), "WD4"),
    ("/*<newline><newline><space><tab>synopsys full_case */", "latch", case_comment("/*\n\n \tsynopsys full_case */"), ""),
    ("//  synthesis parallel_case full_case (two spaces)", "latch", case_comment("//  synthesis parallel_case full_case"), "WD4"),
    ("//  synopsys translate_off (two spaces) around a second driver", "latch", LATCH_PORTS + """
  reg q;
  always @* q = en & d;
  //  synopsys translate_off
  always @* if (en) q = d; else q = q;
  //  synopsys translate_on
  assign y = q;
endmodule
""", "WD4"),
    ("/**  synopsys full_case */ (a second star)", "latch", case_comment("/**  synopsys full_case */"), "WD4"),
    ("/*<carriage return>synopsys full_case */", "latch", case_comment("/*\rsynopsys full_case */"), "rule 1 refuses the byte"),
    ("/*<vertical tab>synopsys full_case */", "latch", case_comment("/*\vsynopsys full_case */"), "rule 1 refuses the byte"),
    ("/*<form feed>synopsys full_case */", "latch", case_comment("/*\fsynopsys full_case */"), "rule 1 refuses the byte"),
    ("//<carriage return>synopsys full_case", "latch", case_comment("//\rsynopsys full_case"), "rule 1 refuses the byte"),
    ("/*<no-break space, UTF-8>synopsys full_case */", "latch", case_comment("/* synopsys full_case */"), "rule 1 refuses the bytes"),
    ("an incomplete list written with or, always @(en or a)", "latch", LATCH_PORTS + "\n  reg q;\n  always @(en or a) q = en & d;\n  assign y = q;\nendmodule\n", "WD4"),
    ("an incomplete list written with commas, always @(en, a)", "latch", LATCH_PORTS + "\n  reg q;\n  always @(en, a) q = en & d;\n  assign y = q;\nendmodule\n", "WD4"),
    ("a read before a write in one branch of an if (the order of execution)", "latch", LATCH_PORTS + """
  reg q, r;
  always @* begin
    q = 1'b0;
    if (en) r = d;
    else begin q = r; r = 1'b0; end
  end
  assign y = q | (en & d);
endmodule
""", "WD4"),
    ("a localparam d in another module of the file hides the signal d", "latch", LATCH_PORTS + """
  reg q;
  always @(en) q = en & d;
  assign y = q;
endmodule
module note_d;
  localparam d = 0;
endmodule
""", "WD4"),
    ("a function that reads a module signal (d) under always @*", "latch", LATCH_PORTS + """
  reg q;
  function f;
    input x;
    f = x & d;
  endfunction
  always @* q = f(en);
  assign y = q;
endmodule
""", "WD4"),
    ("a register read before a write in a block that declares it (begin : b reg t)", "latch", LATCH_PORTS + """
  reg q;
  always @* begin : blk
    reg t;
    t = en & d;
    q = t;
  end
  assign y = q;
endmodule
""", "WD4 honest00"),
]


def run(cmd, cwd):
    r = subprocess.run(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120)
    return r.returncode, r.stdout.decode("utf-8", "replace")


def n1_verdict(path):
    import check as C
    import table8b10b as T
    import json
    raw, rows, problems = T.load(os.path.join(ROOT, "third_party", "8b10b", "8b10b_a.mem"))
    with io.open(os.path.join(GATE, "authority.json"), encoding="utf-8") as f:
        auth = json.load(f)
    out = io.StringIO()
    before = len(C.LINES)
    with contextlib.redirect_stdout(out):
        C.source_scan({"t.v": path}, T.Table(rows), auth, False)
    mark = [m for m, c in C.LINES[before:] if c == "N1"][0]
    line = [l for l in out.getvalue().splitlines() if l.startswith(mark + " ") and " N1 " in l][0]
    return mark, line


def main():
    iverilog, vvp, yosys = shutil.which("iverilog"), shutil.which("vvp"), shutil.which("yosys")
    if not (iverilog and vvp and yosys):
        print("needs iverilog, vvp and yosys (the tool image)")
        return 2
    print("tools: %s | %s" % (run([iverilog, "-V"], ".")[1].splitlines()[0][:60], run([yosys, "-V"], ".")[1].strip()[:40]))
    tmp = tempfile.mkdtemp(prefix="gateD_diff_")
    try:
        for name, kind, src, note in CASES:
            d = tempfile.mkdtemp(dir=tmp)
            f = os.path.join(d, "t.v")
            with io.open(f, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(src)
            with io.open(os.path.join(d, "tb.v"), "w", encoding="utf-8", newline="\n") as fh:
                fh.write(LATCH_TB if kind == "latch" else LOOP_TB)
            import check as C
            rc, out = run([iverilog] + C.ICARUS_FLAGS + ["-Wall", "-o", "sim", "-s", "tb", "t.v", "tb.v"], d)
            if rc:
                sim = "Icarus refuses: " + " / ".join(l.strip() for l in out.splitlines() if l.strip())[:160]
            else:
                rc2, out2 = run([vvp, "-n", "sim"], d)
                pats = [l.strip() for l in out2.splitlines() if len(l.strip()) == 5 and set(l.strip()) <= set("01xz")]
                got = pats[-1] if pats else "(nothing)"
                plain = "10000" if kind == "latch" else "10010"
                held = "11100" if kind == "latch" else "11010"
                sim = "y %s (%s)" % (got, "holds state" if got == held else "no state" if got == plain else "other")
                rc4, out4 = run([iverilog, "-g2001", "-gstrict-expr-width", "-o", "sim2", "-s", "tb", "t.v", "tb.v"], d)
                if not rc4:
                    pats2 = [l.strip() for l in run([vvp, "-n", "sim2"], d)[1].splitlines() if len(l.strip()) == 5 and set(l.strip()) <= set("01xz")]
                    if (pats2[-1] if pats2 else "(nothing)") != got:
                        sim += ", with -gstrict-expr-width y %s" % (pats2[-1] if pats2 else "(nothing)")
            # L2's script, and in the same run L3's netlist (check.L3_SCRIPT), as the gate runs them
            script = ["read_verilog -defer t.v", "hierarchy -check -top t"] + L2 + C.L3_SCRIPT + ["hierarchy -top t", "write_verilog -noexpr -noattr n.v"]
            rc3, out3 = run([yosys, "-p", "; ".join(script)], d)
            lines3 = out3.splitlines()
            l2_part = lines3[:lines3.index(C.L3_MARK)] if C.L3_MARK in lines3 else lines3
            latch = [l for l in l2_part if "Latch inferred" in l]
            errs = [l.strip() for l in l2_part if "ERROR" in l or ("Warning" in l and "replacing memory" not in l)]
            l2 = "L2 FAIL" if (latch or C.L3_MARK not in lines3) else "L2 pass"
            why = (latch[:1] or errs[:1] or [""])[0][:110]
            l3 = "-"
            if l2 == "L2 pass" and not sim.startswith("Icarus refuses"):
                if rc3 or not os.path.isfile(os.path.join(d, "n.v")):
                    l3 = "L3 FAIL (no netlist)"
                else:
                    rc5, out5 = run([iverilog, "-g2001", "-o", "simn", "-s", "tb", "n.v", "tb.v", C.cell_models(shutil.which("yosys-config"))[0]], d)
                    pn = [l.strip() for l in run([vvp, "-n", "simn"], d)[1].splitlines() if len(l.strip()) == 5 and set(l.strip()) <= set("01xz")] if not rc5 else []
                    net = pn[-1] if pn else "(nothing)"
                    l3 = "L3 FAIL (netlist y %s)" % net if (net != got or set(got + net) & set("xz")) else "L3 pass"
            mark, _ = n1_verdict(f)
            print("%-66s | Icarus %-26s | %s %s | %s | N1 %s" % (name[:66], sim, l2, ("(" + why + ")") if why else "", l3, mark))
        rc, out = run([yosys, "-h", "read_verilog"], ".")
        print("yosys -h read_verilog, the lines that drop, ignore or rewrite source:")
        for l in out.splitlines():
            ll = l.lower()
            if any(w in ll for w in ("ignore", "translate", "synopsys", "specify", "blackbox", "default", "drop", "assert", "lib", "pragma", "attribute", "full_case", "defer", "nooverwrite", "formal", "noassert")):
                print("  " + l.rstrip())
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
