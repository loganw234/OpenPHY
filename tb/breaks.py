#!/usr/bin/env python3
"""Parcel D's breaks: each one damages a copy of the sources on purpose and runs the tests that should notice.

    python3 -I -B tb/breaks.py [--only ID,ID] [--skip ID,ID] [--net] [--limit SECONDS]
    python3 -I -B tb/breaks.py --check      each break's text against rtl/, no test run (a few seconds)
    python3 -I -B tb/breaks.py --list       the breaks, one a line

First the unbroken sources: tb/run_tests.py is run on rtl/ once for each set of groups the chosen breaks use (with
--net, on the netlist). If any test of such a run FAILs or gives ERROR, or the run does not end with its summary,
the harness prints why and stops with exit 3: no break is tried, since a break is judged only against tests that
pass. A test that prints SKIP there (sat with --net) is not run in that mode and judges no break.

Then each break: the sources are copied to a temporary directory and each of the break's text replacements is
made; each old text must occur exactly once in its file. tb/run_tests.py is run on the copy for the break's groups
(with --net, on the copy's netlist), in a process group of its own, with a time limit (--limit, 1800 s); at the
limit the group is killed and the harness goes on. The break's outcome is one of:
  CAUGHT      a test that passed on the unbroken sources FAILs by its own assertion. When every such FAIL is
              on an unknown value (an x or z on a printed line), the line says so: caught by the unknown-value
              check alone.
  NOT CAUGHT  every test that passed on the unbroken sources ran and passed again, with no ERROR.
  NOT JUDGED  no such test FAILed, and a test gave ERROR, or printed nothing (gone), or the run passed its time
              limit or ended without its summary: the break was not run as meant.
  NOT MADE    an old text did not occur exactly once.
  NOT RUN     with --net, no test of the break's groups runs on the netlist (every one is SKIP there).
For every break that ran, its ERRORs and its tests gone are counted and printed apart from its catch.
The last lines count each outcome. Exit 0 when every break chosen is CAUGHT, or NOT CAUGHT and listed below as
equivalent; 1 when a break not listed as equivalent is NOT CAUGHT (and none is NOT JUDGED, NOT MADE or NOT RUN);
2 when any break is NOT JUDGED, NOT MADE or NOT RUN; 3 when the unbroken sources do not pass (nothing tried).
With --check: exit 2 when a break's text does not match rtl/, else 0.
"""
import argparse
import importlib.util
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
NL = "\n"


def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# id, file, [(old text, new text), ...], groups to run, what it is, "" or why it is equivalent
BREAKS = [
    ("B01", "enc6b.v", [("wire alt = ~balanced | (x == 5'd7);", "wire alt = ~balanced;")], "codec,stream", "D7 sent the same at both disparities", ""),
    ("B02", "enc6b.v", [("5'd28: s = k28 ? 6'b001111 : 6'b001110;", "5'd28: s = 6'b001110;")], "codec,stream", "no K28 group", ""),
    ("B03", "enc4b.v", [("3'd3:    s = 4'b1100;" + NL + "                3'd4:    s = 4'b1101;" + NL + "                3'd5:    s = 4'b0101;", "3'd3:    s = 4'b0011;" + NL + "                3'd4:    s = 4'b1101;" + NL + "                3'd5:    s = 4'b0101;")], "codec,stream", "K.x.3 with the other word (a slip a second source can share)", ""),
    ("B04", "enc4b.v", [("wire alt = k | ~balanced | (y == 3'd3);", "wire alt = k | ~balanced;")], "codec,stream", "D.x.3 not complemented at RD+", ""),
    ("B05", "enc4b.v", [("default: s = a7 ? 4'b0111 : 4'b1110;", "default: s = 4'b1110;")], "codec,stream", "the alternate seven never used", ""),
    ("B06", "enc8b10b.v", [("((x == 5'd17) | (x == 5'd18) | (x == 5'd20))", "((x == 5'd17) | (x == 5'd18))")], "codec,stream", "alternate seven missing for D20.7 at RD-", ""),
    ("B07", "enc8b10b.v", [("wire rd1 = rd ^ f6;", "wire rd1 = rd;")], "codec,stream", "disparity after the 6b group ignored", ""),
    ("B08", "enc8b10b.v", [(" | (x == 5'd29) | (x == 5'd30));", " | (x == 5'd29));")], "codec,stream", "K30.7 not a control symbol", ""),
    ("B09", "dec8b10b.v", [("assign disp_err = ~ok_here & (ok0 | ok1);", "assign disp_err = 1'b0;")], "codec,stream", "disparity errors never flagged", ""),
    ("B10", "dec8b10b.v", [("assign rd_next = rd ^ (ones != 4'd5);", "assign rd_next = rd ^ (ones != 4'd6);")], "codec,stream", "rd_next from the wrong count", ""),
    ("B11", "dec8b10b.v", [(" | (xd == 5'd29) | (xd == 5'd30);", " | (xd == 5'd29);")], "codec,stream", "K30.7 decoded as data", ""),
    ("B12", "dec8b10b.v", [("wire ok0 = (c0 == code) & ~e0;", "wire ok0 = (c0 == code);")], "codec,stream", "a word equal to an invalid symbol's encoding taken as valid",
     "the decoder never offers k 1 with a byte that is not a control symbol (k is 1 only for K28.y, any y, or for x 23, 27, 29, 30 with the 4b group 0111 or 1000, which only y 7 has), so e0 is always 0"),
    ("B13", "comma_align.v", [(" || v[i +: 7] == 7'b0000011", "")], "align", "the comma 1100000 not known", ""),
    ("B14", "comma_align.v", [("off_now = (i + 4) % 10;", "off_now = (i + 3) % 10;")], "align", "grid one bit off", ""),
    ("B15", "comma_align.v", [("&& (have_pw || i >= 6)", "")], "align", "a comma looked for in the zeros of an empty word before the first", ""),
    ("B16", "comma_align.v", [("aligned <= locked;", "aligned <= found | locked;")], "align", "aligned one clock early", ""),
    ("B17", "comma_align.v", [("if (!locked && found) begin", "if (found) begin")], "align", "locks again on every comma", ""),
    ("B18", "comma_align.v", [("            locked  <= 1'b0;" + NL, "")], "align", "reset does not clear the lock", ""),
    ("B18v", "comma_align.v", [("            locked  <= 1'b0;" + NL, ""), ("    reg         locked;", "    reg         locked = 1'b0;")], "align", "B18 with the lock's register given a start value of 0 (no unknown value at power-up)", ""),
    ("B19", "comma_align.v", [("dout    <= win[W-1:0];", "dout    <= win[W:1];")], "align", "window one bit late", ""),
    ("B20", "prbs_gen.v", [("localparam TAP = (ORDER == 7) ? 6 : 28;", "localparam TAP = (ORDER == 7) ? 6 : 27;")], "gen,chk", "wrong tap for PRBS31", ""),
    ("B21", "prbs_gen.v", [("if (rst) h <= {ORDER{1'b1}};", "if (rst) h <= {{(ORDER-1){1'b1}}, 1'b0};")], "gen,chk", "register not all ones in reset", ""),
    ("B22", "prbs_gen.v", [("assign dout = s[ORDER +: W];", "assign dout = s[ORDER-1 +: W];")], "gen,chk", "word one bit early", ""),
    ("B23", "prbs_chk.v", [("    wire [32:0]        sum  = {1'b0, count} + {26'd0, ones_in(diff)};", "    wire [32:0]        sum  = {1'b0, count} + {26'd0, ones_in(diff)};" + NL + "    wire [ORDER+W-1:0] ld   = {din, h};"),
                           ("            h      <= s[W +: ORDER];" + NL + "            count", "            h      <= ld[W +: ORDER];" + NL + "            count")], "chk", "self-synchronising: the history is the received bits", ""),
    ("B24", "prbs_chk.v", [("count  <= sum[32] ? 32'hFFFF_FFFF : sum[31:0];", "count  <= sum[31:0];")], "sat", "the count wraps at 2^32", ""),
    ("B25", "prbs_chk.v", [("SEED = (ORDER + W - 1) / W;", "SEED = (ORDER + W - 1) / W + 1;")], "chk", "one seed word too many", ""),
    ("B26", "prbs_chk.v", [("for (m = 0; m < W; m = m + 1)" + NL + "                ones_in = ones_in + v[m];", "for (m = 0; m < W - 1; m = m + 1)" + NL + "                ones_in = ones_in + v[m];")], "chk", "the last bit of a word not counted", ""),
    ("B27", "prbs_chk.v", [("{26'd0, ones_in(diff)}", "((|diff) ? 33'd1 : 33'd0)")], "chk", "words in error counted, not bits", ""),
    ("B28", "prbs_chk.v", [("            count  <= 32'd0;" + NL + "        end else if", "        end else if")], "chk", "reset does not clear the count", ""),
    ("B28v", "prbs_chk.v", [("            count  <= 32'd0;" + NL + "        end else if", "        end else if"), ("    reg  [31:0]      count;", "    reg  [31:0]      count = 32'd0;")], "chk", "B28 with the count's register given a start value of 0 (no unknown value at power-up)", ""),
    ("B29", "prbs_chk.v", [("assign synced    = locked;", "assign synced    = locked | (seeded != 3'd0);")], "chk", "synced early", ""),
    ("B30", "prbs_chk.v", [("            seeded <= 3'd0;" + NL + "            locked <= 1'b0;", "            locked <= 1'b0;")], "chk", "reset does not clear the seed count", ""),
    ("B31", "prbs_chk.v", [("locked <= 1'b1;", "locked <= (W > 10);")], "chk", "no lock at W of 10 (a case at one width)", ""),
    ("B32", "prbs_chk.v", [("wire [32:0]        sum  = {1'b0, count} + {26'd0, ones_in(diff)};", "wire [32:0]        sum  = {1'b0, count} + {26'd0, ones_in(diff)} - {32'd0, (|diff[W-1:W-1] & diff[0])};")], "chk", "a bit error at the first and last bit of one word counted once", ""),
    # round 2
    ("B33", "enc8b10b.v", [("enc4b u4 (.y(y), .k(k), ", "enc4b u4 (.y(y), .k(k & ~k_err), ")], "codec,stream", "when k_err is 1, the data column's 3b/4b group (the key-WPD line WPD-1)", ""),
    ("B34", "comma_align.v", [("    reg [3:0]   off;", "    reg [3:0]   off;" + NL + "    reg aligned_q;" + NL + "    reg [W-1:0] dout_q;"),
                              ("            aligned <= 1'b0;" + NL, "            aligned <= 1'b0;" + NL + "            aligned_q <= 1'b0;" + NL + "            dout_q  <= {W{1'b0}};" + NL),
                              ("            aligned <= locked;" + NL + "            dout    <= win[W-1:0];", "            aligned_q <= locked;" + NL + "            aligned <= aligned_q;" + NL + "            dout_q  <= win[W-1:0];" + NL + "            dout    <= dout_q;")],
     "align", "aligned and dout one clock later, every register reset (WPD's M4b)", ""),
    ("B35", "comma_align.v", [("    reg [3:0]   off;", "    reg [3:0]   off;" + NL + "    reg [W-1:0] dout_q;"),
                              ("            aligned <= 1'b0;" + NL, "            aligned <= 1'b0;" + NL + "            dout_q  <= {W{1'b0}};" + NL),
                              ("            dout    <= win[W-1:0];", "            dout_q  <= win[W-1:0];" + NL + "            dout    <= dout_q;")],
     "align", "dout one clock later, aligned on time, every register reset", ""),
    ("B36", "comma_align.v", [("for (i = W - 1; i >= 0; i = i - 1) begin", "for (i = 0; i < W; i = i + 1) begin")], "align", "the highest start of two commas in one view wins (WPD's M1)", ""),
    ("B37", "comma_align.v", [("(have_pw || i >= 6)", "have_pw")], "align", "no comma looked for inside the first word after reset", ""),
    ("B38", "comma_align.v", [("wire [W+5:0] v = {din, pw[W-1:W-6]};", "wire [W+5:0] v = {din, pw[W-2:W-7]};")], "align", "the six bits of the word before taken one bit early", ""),
    ("B39", "comma_align.v", [("            pw      <= din;", "            pw      <= pw;")], "align", "the word before never taken", ""),
    ("B40", "comma_align.v", [("            have_pw <= 1'b1;", "            have_pw <= 1'b0;")], "align", "the word before never counted as there", ""),
    ("B41", "comma_align.v", [("    reg         locked;", "    reg         rst_q = 1'b1;" + NL + "    reg         locked;"),
                              ("        if (rst) begin", "        rst_q <= rst;" + NL + "        if (rst & rst_q) begin")],
     "align", "reset acts only from a reset's second edge (a one-clock reset does nothing)", ""),
    ("B42", "prbs_chk.v", [("    reg              locked;", "    reg              rst_q = 1'b1;" + NL + "    reg              locked;"),
                           ("        if (rst) begin", "        rst_q <= rst;" + NL + "        if (rst & rst_q) begin")],
     "chk", "reset acts only from a reset's second edge (WPD's M3b)", ""),
    ("B43", "prbs_chk.v", [("                h      <= advance(first);", "                h      <= first;")], "chk", "the first ORDER bits not run on to the end of the seed words", ""),
    ("B44", "prbs_chk.v", [("if (seeded == p / W) first[p] = din[p % W];", "if (seeded == SEED - 1 - p / W) first[p] = din[p % W];")], "chk", "the seed words taken in the wrong order (ORDER 31 at W 10, 20)", ""),
    ("B45", "prbs_chk.v", [("    wire [32:0]        sum  = {1'b0, count} + {26'd0, ones_in(diff)};", "    wire [32:0]        sum  = {1'b0, count} + {26'd0, ones_in(diff)};" + NL + "    wire [ORDER+W-1:0] ld   = {din, h};"),
                           ("                h      <= first;" + NL, "                h      <= ld[W +: ORDER];" + NL),
                           ("end else if (first == {ORDER{1'b0}}) begin", "end else if (1'b0) begin"),
                           ("                h      <= advance(first);", "                h      <= ld[W +: ORDER];")],
     "chk", "seeds from the last ORDER bits of the seed words (the first round's rule)", ""),
    ("B46", "prbs_chk.v", [("end else if (first == {ORDER{1'b0}}) begin", "end else if (1'b0) begin")], "chk", "locks on first ORDER bits of zeros (a line stuck at zero)", ""),
    ("B47", "prbs_chk.v", [("            for (m = 0; m < W; m = m + 1)" + NL + "                s[ORDER+m] = s[m] ^ s[ORDER-TAP+m];", "            for (m = 0; m < W; m = m + 1)" + NL + "                s[ORDER+m] = ~(s[m] ^ s[ORDER-TAP+m]);")], "chk", "the checker's own copy runs by XNOR", ""),
    ("B47a", "prbs_chk.v", [("            for (m = 0; m < SKIP; m = m + 1)" + NL + "                s[ORDER+m] = s[m] ^ s[ORDER-TAP+m];", "            for (m = 0; m < SKIP; m = m + 1)" + NL + "                s[ORDER+m] = ~(s[m] ^ s[ORDER-TAP+m]);")], "chk", "the seed run on to the end of the seed words by XNOR", ""),
    ("B48", "prbs_gen.v", [("s[ORDER+m] = s[m] ^ s[ORDER-TAP+m];", "s[ORDER+m] = ~(s[m] ^ s[ORDER-TAP+m]);")], "gen,chk", "the generator's recurrence by XNOR", ""),
    ("B49", "enc8b10b.v", [("wire is_k28 = (x == 5'd28);", "wire is_k28 = (x[4:2] == 3'd7);")], "codec,stream", "K28 known by the group's top three bits (x 28 to 31)", ""),
    ("B50", "enc8b10b.v", [("assign k_err = k & ~(is_k28 | is_k_other);", "assign k_err = k & ~is_k28;")], "codec,stream", "K23.7, K27.7, K29.7, K30.7 flagged as invalid", ""),
    ("B51", "enc8b10b.v", [("((x == 5'd17) | (x == 5'd18) | (x == 5'd20))", "((x == 5'd18) | (x == 5'd20))")], "codec,stream", "alternate seven missing for D17.7 at RD-", ""),
    ("B52", "enc8b10b.v", [("((x == 5'd17) | (x == 5'd18) | (x == 5'd20))", "((x == 5'd17) | (x == 5'd20))")], "codec,stream", "alternate seven missing for D18.7 at RD-", ""),
    ("B53", "enc8b10b.v", [("((x == 5'd11) | (x == 5'd13) | (x == 5'd14))", "((x == 5'd13) | (x == 5'd14))")], "codec,stream", "alternate seven missing for D11.7 at RD+", ""),
    ("B54", "enc8b10b.v", [("((x == 5'd11) | (x == 5'd13) | (x == 5'd14))", "((x == 5'd11) | (x == 5'd14))")], "codec,stream", "alternate seven missing for D13.7 at RD+", ""),
    ("B55", "enc8b10b.v", [("((x == 5'd11) | (x == 5'd13) | (x == 5'd14))", "((x == 5'd11) | (x == 5'd13))")], "codec,stream", "alternate seven missing for D14.7 at RD+", ""),
    ("B56", "dec8b10b.v", [("assign hit6[gx] = (w6 == wn) | (w6 == wp);", "assign hit6[gx] = (w6 == wn);")], "codec,stream", "a 6b group's RD+ word not found", ""),
    ("B57", "dec8b10b.v", [("for (ix = 0; ix < 32; ix = ix + 1)", "for (ix = 0; ix < 31; ix = ix + 1)")], "codec,stream", "the 6b group of x 31 never found", ""),
    ("B58", "dec8b10b.v", [("(w4 == d10) | (w4 == d11);", "(w4 == d10);")], "codec,stream", "the alternate seven at RD+ not found among the data 4b groups", ""),
    ("B59", "dec8b10b.v", [("if (hitk[iy]) yk = iy;", "if (hit4[iy]) yk = iy;")], "codec,stream", "K28's 4b group read from the data column", ""),
    ("B60", "dec8b10b.v", [("wire k4_rd1 = is_k28_n;", "wire k4_rd1 = is_k28_p;")], "codec,stream", "K28's 4b group read at the wrong disparity", ""),
    ("B61", "dec8b10b.v", [("assign hit_a7 = (w4 == a7n) | (w4 == a7p);", "assign hit_a7 = (w4 == a7n);")], "codec,stream", "K23.7, K27.7, K29.7, K30.7 known at one disparity only", ""),
]


def _flip(word):
    return ("1" if word[0] == "0" else "0") + word[1:]


def _item_breaks():
    """One break for each sub-block item, its RD- word's first bit flipped: enc6b's 32 data groups, enc4b's 8 control
    and 9 data items. The old text is made from the second source (tb/ref8b10b.py): a module word that is not the
    second source's makes that break NOT MADE."""
    ref = _load("ref8b10b")
    out = []
    n = 62
    for x in range(32):
        wd = ref.D6[x][0]
        if x == 28:
            old, new = "6'b%s : 6'b%s;" % (ref.K28_6[0], wd), "6'b%s : 6'b%s;" % (ref.K28_6[0], _flip(wd))
        elif x == 31:
            old, new = "default: s = 6'b%s;" % wd, "default: s = 6'b%s;" % _flip(wd)
        else:
            lab = ("5'd%d:" % x).ljust(6)
            old, new = "%s s = 6'b%s;" % (lab, wd), "%s s = 6'b%s;" % (lab, _flip(wd))
        out.append(("B%02d" % n, "enc6b.v", [(old, new)], "codec,stream", "enc6b: D.%d's RD- word %s with its first bit flipped" % (x, wd), ""))
        n += 1

    def block(col, words, last):
        lines = ["                3'd%d:    s = 4'b%s;" % (y, words[y]) for y in range(7)] + [last]
        return NL.join(lines)
    kw = [ref.K4[y][0] for y in range(8)]
    dw = [ref.D4[y][0] for y in range(8)]
    a7 = ref.A7[0]
    kblock = block("K", kw, "                default: s = 4'b%s;" % kw[7])
    for y in range(8):
        k2 = list(kw)
        k2[y] = _flip(kw[y])
        out.append(("B%02d" % n, "enc4b.v", [(kblock, block("K", k2, "                default: s = 4'b%s;" % k2[7]))], "codec,stream", "enc4b: K.x.%d's RD- word %s with its first bit flipped" % (y, kw[y]), ""))
        n += 1
    dblock = block("D", dw, "                default: s = a7 ? 4'b%s : 4'b%s;" % (a7, dw[7]))
    for y in range(9):
        d2, a2 = list(dw), a7
        if y < 8:
            d2[y] = _flip(dw[y])
            what = "enc4b: D.x.%d's RD- word %s with its first bit flipped" % (y, dw[y])
        else:
            a2 = _flip(a7)
            what = "enc4b: D.x.A7's RD- word %s with its first bit flipped" % a7
        out.append(("B%02d" % n, "enc4b.v", [(dblock, block("D", d2, "                default: s = a7 ? 4'b%s : 4'b%s;" % (a2, d2[7])))], "codec,stream", what, ""))
        n += 1
    return out


BREAKS += _item_breaks()

# places whose change is believed to change no output; run, so that a catch would show the belief wrong
BREAKS += [
    ("B111", "dec8b10b.v", [("wire ok1 = (c1 == code) & ~e1;", "wire ok1 = (c1 == code);")], "codec,stream", "ok1 without its ~e1 (as B12, at RD+)",
     "as B12: e1 is always 0, the decoder offering k 1 only with a control symbol"),
    ("B112", "prbs_chk.v", [("            h      <= {ORDER{1'b0}};" + NL + "            seeded <= 3'd0;" + NL + "            locked", "            h      <= {ORDER{1'b1}};" + NL + "            seeded <= 3'd0;" + NL + "            locked")],
     "chk", "h's reset value all ones in place of all zeros",
     "every bit of h that the lock or the zero test reads is loaded from din in the seed words before it is read; the reset value is read by nothing that reaches an output"),
    ("B113", "prbs_chk.v", [("                h      <= {ORDER{1'b0}};       // no state", "                h      <= {ORDER{1'b1}};       // no state")],
     "chk", "h set to all ones, not zeros, when a block of zeros is passed over",
     "as B112: the next block's words load every bit before it is read"),
]

# more places of the first round that no break touched (WPD's F15 d)
BREAKS += [
    ("B114", "enc6b.v", [("assign flip = ~balanced;", "assign flip = ~balanced | (x == 5'd7);")], "codec,stream", "enc6b: D7 taken to change the disparity", ""),
    ("B115", "enc4b.v", [("assign flip = ~balanced;", "assign flip = ~balanced & ~k;")], "codec,stream", "enc4b: a control 3b/4b group never changes the disparity", ""),
    ("B116", "dec8b10b.v", [("assign code_err = ~(ok0 | ok1);", "assign code_err = ~(ok0 & ok1);")], "codec,stream", "code_err unless valid at both disparities", ""),
    ("B117", "prbs_gen.v", [("else     h <= s[W +: ORDER];", "else     h <= s[W-1 +: ORDER];")], "gen,chk", "the generator's next history one bit short", ""),
    ("B118", "prbs_chk.v", [("seeded <= seeded + 3'd1;", "seeded <= seeded + 3'd2;")], "chk", "seed words counted two at a time (ORDER 31 at W 10, 20)", ""),
]


def run(cmd, timeout):
    """-> (output, timed out). The run is in a process group of its own, killed whole at the limit."""
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, start_new_session=True)
    try:
        out, _ = p.communicate(timeout=timeout)
        return out, False
    except subprocess.TimeoutExpired:
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except OSError:
            pass
        out, _ = p.communicate()
        return out, True


def parse(out):
    """-> ({test: (PASS|FAIL|ERROR|SKIP, message)}, whether the summary line is there)"""
    res = {}
    for line in out.splitlines():
        m = re.match(r"^(PASS|FAIL|ERROR|SKIP)\s+([^\s:]+):?\s?(.*)$", line)
        if m:
            res[m.group(2)] = (m.group(1), m.group(3))
    return res, any(l.startswith("TESTS: ") for l in out.splitlines())


def apply(fn_text, edits):
    """-> (new text, None) or (None, why not)."""
    t = fn_text
    for old, new in edits:
        c = t.count(old)
        if c != 1:
            return None, "an old text occurs %d times: %r" % (c, old[:60])
        t = t.replace(old, new)
    return t, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    ap.add_argument("--skip", default="")
    ap.add_argument("--net", action="store_true")
    ap.add_argument("--limit", type=int, default=1800)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    only = set(x for x in a.only.split(",") if x)
    skip = set(x for x in a.skip.split(",") if x)
    ids = [b[0] for b in BREAKS]
    assert len(ids) == len(set(ids)), "a break id twice"
    unknown = (only | skip) - set(ids)
    if unknown:
        print("unknown break id(s): %s" % ", ".join(sorted(unknown)), flush=True)
        return 2
    chosen = [b for b in BREAKS if (not only or b[0] in only) and b[0] not in skip]
    rtl = os.path.join(ROOT, "rtl")
    runner = os.path.join(HERE, "run_tests.py")
    if a.list:
        for bid, fn, edits, groups, what, eq in chosen:
            print("%s %s [%s] %s%s" % (bid, fn, groups, what, " (listed as equivalent: %s)" % eq if eq else ""))
        return 0
    if a.check:
        bad = 0
        for bid, fn, edits, groups, what, eq in chosen:
            _, why = apply(open(os.path.join(rtl, fn), newline="").read(), edits)
            if why:
                bad += 1
                print("%s NOT MADE: %s" % (bid, why))
        print("breaks checked against rtl/: %d, %d whose text does not match" % (len(chosen), bad))
        return 2 if bad else 0

    net = ["--net"] if a.net else []
    print("breaks of parcel D on %s, %s, load average %s; %d breaks chosen" % (time.strftime("%Y-%m-%d %H:%M:%S %z"), "the netlist" if a.net else "the source", " ".join("%.2f" % x for x in os.getloadavg()), len(chosen)), flush=True)
    base = {}
    for groups in sorted(set(b[3] for b in chosen)):
        t0 = time.time()
        out, to = run([sys.executable, "-I", "-B", runner, "--only", groups] + net, a.limit)
        res, done = parse(out)
        bad = [k for k, (v, _) in res.items() if v in ("FAIL", "ERROR")]
        npass = sum(1 for v, _ in res.values() if v == "PASS")
        nskip = sum(1 for v, _ in res.values() if v == "SKIP")
        print("unbroken, groups %s: %d PASS, %d SKIP, %d FAIL or ERROR%s, in %d s" % (groups, npass, nskip, len(bad), "" if done and not to else ", the run did not end with its summary" + (" (time limit)" if to else ""), time.time() - t0), flush=True)
        if bad or not done or to:
            for k in bad[:10]:
                print("  %s %s: %s" % (res[k][0], k, res[k][1][:300]), flush=True)
            print("REFUSED: the unbroken sources do not pass every test of groups %s; no break tried" % groups, flush=True)
            return 3
        base[groups] = res

    tally = {"CAUGHT": [], "NOT CAUGHT": [], "NOT JUDGED": [], "NOT MADE": [], "NOT RUN": []}
    xonly, eqnc = [], []
    errs_total = gone_total = 0
    for bid, fn, edits, groups, what, eq in chosen:
        b = base[groups]
        judged = [k for k, (v, _) in b.items() if v == "PASS"]
        if not judged:
            tally["NOT RUN"].append(bid)
            print("%s NOT RUN: no test of groups %s runs %s: %s" % (bid, groups, "on the netlist" if a.net else "here", what), flush=True)
            continue
        d = tempfile.mkdtemp(prefix="pd_break_")
        for f in os.listdir(rtl):
            if f.endswith(".v") or f.endswith(".vh"):
                shutil.copy(os.path.join(rtl, f), d)
        p = os.path.join(d, fn)
        txt, why = apply(open(p, newline="").read(), edits)
        if why:
            tally["NOT MADE"].append(bid)
            print("%s NOT MADE: %s: %s" % (bid, why, what), flush=True)
            shutil.rmtree(d, ignore_errors=True)
            continue
        with open(p, "w", newline="\n") as f:
            f.write(txt)
        t0 = time.time()
        out, to = run([sys.executable, "-I", "-B", runner, "--rtl", d, "--only", groups] + net, a.limit)
        secs = time.time() - t0
        shutil.rmtree(d, ignore_errors=True)
        got, done = parse(out)
        failed = [k for k in judged if got.get(k, ("", ""))[0] == "FAIL"]
        errs = [k for k in judged if got.get(k, ("", ""))[0] == "ERROR"]
        gone = [k for k in judged if k not in got]
        errs_total += len(errs)
        gone_total += len(gone)
        apart = "%d errors%s, %d tests gone%s%s" % (len(errs), " (%s)" % ", ".join(errs[:3]) if errs else "", len(gone), " (%s)" % ", ".join(gone[:3]) if gone else "",
                                                     ", time limit %d s passed" % a.limit if to else (", no summary line" if not done else ""))
        if failed:
            tally["CAUGHT"].append(bid)
            onx = [k for k in failed if "unknown value" in got[k][1]]
            alone = len(onx) == len(failed)
            if alone:
                xonly.append(bid)
            print("%s CAUGHT by %d tests (%s%s)%s; %s; %d s: %s" % (bid, len(failed), ", ".join(failed[:6]), ", ..." if len(failed) > 6 else "",
                                                                   ", by the unknown-value check alone" if alone else ", %d of them on an unknown value" % len(onx),
                                                                   apart, secs, what), flush=True)
            first = next(k for k in failed if k not in onx) if not alone else failed[0]
            print("    %s: %s" % (first, got[first][1][:240]), flush=True)
        elif errs or gone or to or not done:
            tally["NOT JUDGED"].append(bid)
            print("%s NOT JUDGED (not run as meant): %s; %d s: %s" % (bid, apart, secs, what), flush=True)
            for k in errs[:2]:
                print("    %s: %s" % (k, got[k][1][:240]), flush=True)
        else:
            tally["NOT CAUGHT"].append(bid)
            if eq:
                eqnc.append(bid)
            print("%s NOT CAUGHT: %d tests passed; %s; %d s: %s%s" % (bid, len(judged), apart, secs, what, " (listed as equivalent: %s)" % eq if eq else ""), flush=True)

    print("breaks: %d chosen: %d caught (%d of them by the unknown-value check alone: %s), %d not caught (%d of them listed as equivalent: %s), %d not judged, %d not made, %d not run; tests that gave ERROR in a break's run %d, tests gone %d" % (
        len(chosen), len(tally["CAUGHT"]), len(xonly), ", ".join(xonly) or "none", len(tally["NOT CAUGHT"]), len(eqnc), ", ".join(eqnc) or "none",
        len(tally["NOT JUDGED"]), len(tally["NOT MADE"]), len(tally["NOT RUN"]), errs_total, gone_total), flush=True)
    for k in ("NOT CAUGHT", "NOT JUDGED", "NOT MADE", "NOT RUN"):
        if tally[k]:
            print("  %s: %s" % (k.lower(), ", ".join(tally[k])), flush=True)
    print("ended %s" % time.strftime("%Y-%m-%d %H:%M:%S %z"), flush=True)
    if tally["NOT JUDGED"] or tally["NOT MADE"] or tally["NOT RUN"]:
        return 2
    if set(tally["NOT CAUGHT"]) - set(eqnc):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
