#!/usr/bin/env python3
"""Parcel D's breaks: each one damages a copy of the sources on purpose and runs the tests that should notice.

    python3 -I -B tb/breaks.py [--only ID,ID] [--net]

For each break: the sources are copied to a temporary directory, one text replacement is made (it must match
exactly once, or the break itself is an ERROR), tb/run_tests.py is run on the copy for the groups named, and the
break is CAUGHT when a test that passed on the unbroken sources (BASE below, from a first run of the tests with no
break) fails by its own assertion (FAIL). An ERROR (a compile that failed, a time-out) is counted apart: it is not
a catch. The unbroken sources are run first and must pass every test of the groups used.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# id, file, old text, new text, groups to run, what it is
BREAKS = [
    ("B01", "enc6b.v", "wire alt = ~balanced | (x == 5'd7);", "wire alt = ~balanced;", "codec,stream", "D7 sent the same at both disparities"),
    ("B02", "enc6b.v", "5'd28: s = k28 ? 6'b001111 : 6'b001110;", "5'd28: s = 6'b001110;", "codec,stream", "no K28 group"),
    ("B03", "enc4b.v", "3'd3:    s = 4'b1100;\n                3'd4:    s = 4'b1101;\n                3'd5:    s = 4'b0101;", "3'd3:    s = 4'b0011;\n                3'd4:    s = 4'b1101;\n                3'd5:    s = 4'b0101;", "codec,stream", "K.x.3 with the other word (a slip a second source can share)"),
    ("B04", "enc4b.v", "wire alt = k | ~balanced | (y == 3'd3);", "wire alt = k | ~balanced;", "codec,stream", "D.x.3 not complemented at RD+"),
    ("B05", "enc4b.v", "default: s = a7 ? 4'b0111 : 4'b1110;", "default: s = 4'b1110;", "codec,stream", "the alternate seven never used"),
    ("B06", "enc8b10b.v", "((x == 5'd17) | (x == 5'd18) | (x == 5'd20))", "((x == 5'd17) | (x == 5'd18))", "codec,stream", "alternate seven missing for D20.7 at RD-"),
    ("B07", "enc8b10b.v", "wire rd1 = rd ^ f6;", "wire rd1 = rd;", "codec,stream", "disparity after the 6b group ignored"),
    ("B08", "enc8b10b.v", " | (x == 5'd29) | (x == 5'd30));", " | (x == 5'd29));", "codec,stream", "K30.7 not a control symbol"),
    ("B09", "dec8b10b.v", "assign disp_err = ~ok_here & (ok0 | ok1);", "assign disp_err = 1'b0;", "codec,stream", "disparity errors never flagged"),
    ("B10", "dec8b10b.v", "assign rd_next = rd ^ (ones != 4'd5);", "assign rd_next = rd ^ (ones != 4'd6);", "codec,stream", "rd_next from the wrong count"),
    ("B11", "dec8b10b.v", " | (xd == 5'd29) | (xd == 5'd30);", " | (xd == 5'd29);", "codec,stream", "K30.7 decoded as data"),
    ("B12", "dec8b10b.v", "wire ok0 = (c0 == code) & ~e0;", "wire ok0 = (c0 == code);", "codec,stream", "a word equal to an invalid symbol's encoding taken as valid"),
    ("B13", "comma_align.v", " || v[i +: 7] == 7'b0000011", "", "align", "the comma 1100000 not known"),
    ("B14", "comma_align.v", "off_now = (i + 4) % 10;", "off_now = (i + 3) % 10;", "align", "grid one bit off"),
    ("B15", "comma_align.v", "&& (have_pw || i >= 6)", "", "align", "a comma looked for in the zeros of an empty word before the first"),
    ("B16", "comma_align.v", "aligned <= locked;", "aligned <= found | locked;", "align", "aligned one clock early"),
    ("B17", "comma_align.v", "if (!locked && found) begin", "if (found) begin", "align", "locks again on every comma"),
    ("B18", "comma_align.v", "            locked  <= 1'b0;\n", "", "align", "reset does not clear the lock"),
    ("B19", "comma_align.v", "dout    <= win[W-1:0];", "dout    <= win[W:1];", "align", "window one bit late"),
    ("B20", "prbs_gen.v", "localparam TAP = (ORDER == 7) ? 6 : 28;", "localparam TAP = (ORDER == 7) ? 6 : 27;", "gen,chk", "wrong tap for PRBS31"),
    ("B21", "prbs_gen.v", "if (rst) h <= {ORDER{1'b1}};", "if (rst) h <= {{(ORDER-1){1'b1}}, 1'b0};", "gen,chk", "register not all ones in reset"),
    ("B22", "prbs_gen.v", "assign dout = s[ORDER +: W];", "assign dout = s[ORDER-1 +: W];", "gen,chk", "word one bit early"),
    ("B23", "prbs_chk.v", "            h      <= s[W +: ORDER];\n            count", "            h      <= ld[W +: ORDER];\n            count", "chk", "self-synchronising: the history is the received bits"),
    ("B24", "prbs_chk.v", "count  <= sum[32] ? 32'hFFFF_FFFF : sum[31:0];", "count  <= sum[31:0];", "sat", "the count wraps at 2^32"),
    ("B25", "prbs_chk.v", "SEED = (ORDER + W - 1) / W;", "SEED = (ORDER + W - 1) / W + 1;", "chk", "one seed word too many"),
    ("B26", "prbs_chk.v", "for (m = 0; m < W; m = m + 1)\n                ones_in = ones_in + v[m];", "for (m = 0; m < W - 1; m = m + 1)\n                ones_in = ones_in + v[m];", "chk", "the last bit of a word not counted"),
    ("B27", "prbs_chk.v", "{26'd0, ones_in(diff)}", "((|diff) ? 33'd1 : 33'd0)", "chk", "words in error counted, not bits"),
    ("B28", "prbs_chk.v", "            count  <= 32'd0;\n        end else if", "        end else if", "chk", "reset does not clear the count"),
    ("B29", "prbs_chk.v", "assign synced    = locked;", "assign synced    = locked | (seeded != 3'd0);", "chk", "synced early"),
    ("B30", "prbs_chk.v", "            seeded <= 3'd0;\n", "", "chk", "reset does not clear the seed count"),
    ("B31", "prbs_chk.v", "if (seeded == SEED - 1) locked <= 1'b1;", "if (seeded == SEED - 1 && W > 10) locked <= 1'b1;", "chk", "no lock at W of 10 (a case at one width)"),
    ("B32", "prbs_chk.v", "wire [32:0]        sum  = {1'b0, count} + {26'd0, ones_in(diff)};", "wire [32:0]        sum  = {1'b0, count} + {26'd0, ones_in(diff)} - {32'd0, (|diff[W-1:W-1] & diff[0])};", "chk", "a bit error at the first and last bit of one word counted once"),
]


def run(cmd, timeout=3600):
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    return r.stdout + r.stderr


def parse(out):
    res = {}
    for line in out.splitlines():
        m = re.match(r"^(PASS|FAIL|ERROR)\s+(\S+)", line)
        if m:
            res[m.group(2).rstrip(":")] = m.group(1)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    ap.add_argument("--net", action="store_true")
    a = ap.parse_args()
    only = set(x for x in a.only.split(",") if x)
    rtl = os.path.join(ROOT, "rtl")
    runner = os.path.join(HERE, "run_tests.py")
    print("breaks of parcel D on %s, load average %s" % (time.strftime("%Y-%m-%d %H:%M:%S %z"), " ".join("%.2f" % x for x in os.getloadavg())), flush=True)
    base_cache = {}

    def base(groups):
        if groups not in base_cache:
            out = run([sys.executable, "-I", "-B", runner, "--only", groups] + (["--net"] if a.net else []))
            base_cache[groups] = parse(out)
            bad = [k for k, v in base_cache[groups].items() if v != "PASS"]
            print("baseline %s: %d tests, %d not passing %s" % (groups, len(base_cache[groups]), len(bad), bad[:3]), flush=True)
        return base_cache[groups]
    caught = tried = errors = 0
    for bid, fn, old, new, groups, what in BREAKS:
        if only and bid not in only:
            continue
        tried += 1
        d = tempfile.mkdtemp(prefix="pd_break_")
        for f in os.listdir(rtl):
            if f.endswith(".v"):
                shutil.copy(os.path.join(rtl, f), d)
        p = os.path.join(d, fn)
        txt = open(p, newline="").read()
        if txt.count(old) != 1:
            print("%s ERROR the text to replace occurs %d times in %s: %s" % (bid, txt.count(old), fn, what), flush=True)
            errors += 1
            shutil.rmtree(d, ignore_errors=True)
            continue
        open(p, "w", newline="\n").write(txt.replace(old, new))
        b = base(groups)
        out = run([sys.executable, "-I", "-B", runner, "--rtl", d, "--only", groups] + (["--net"] if a.net else []))
        got = parse(out)
        failed = [k for k, v in got.items() if v == "FAIL" and b.get(k) == "PASS"]
        errs = [k for k, v in got.items() if v == "ERROR"]
        gone = [k for k in b if k not in got]
        if failed:
            caught += 1
            print("%s CAUGHT by %d tests (%s), %d errors: %s" % (bid, len(failed), ", ".join(failed[:4]), len(errs), what), flush=True)
        else:
            print("%s NOT CAUGHT (%d errors %s, %d tests gone): %s" % (bid, len(errs), errs[:2], len(gone), what), flush=True)
        shutil.rmtree(d, ignore_errors=True)
    print("breaks: %d caught of %d tried (%d the text did not match)" % (caught, tried, errors), flush=True)


if __name__ == "__main__":
    main()
