#!/usr/bin/env python3
"""Parcel D's own tests (what each holds: rtl/README.md, "The tests").

Run in the tool image (Icarus Verilog and Yosys are there), from the root of the worktree:

    python3 -I -B tb/run_tests.py [--rtl DIR] [--net] [--only GROUP[,GROUP...]] [--work DIR]

Groups: ref (the second source against itself), codec, stream, align, gen, chk, sat, cells.
--rtl DIR  the directory of the sources (default rtl/); the breaks use it.
--net      simulate the netlist Yosys writes (the gate's L2/L3 script, one flat module for each module and
           parameter set a testbench instantiates) in place of the source. Every test of the groups codec,
           stream, align, gen and chk is judged on it as on the source; sat is not run there (SKIP, below); the
           tests of ref use no module and are the same in both runs.
The cells group is a report, not a test: it prints each configuration's size after Yosys (INFO), with --net only,
and holds nothing; it prints ERROR if Yosys fails.
The first two lines say when, on what and the load; every other line begins PASS, FAIL (a test's own assertion
failed), ERROR (the test could not be run or judged: a compile that did not work, a time-out), SKIP (a test that is
not run in this mode, with why), INFO (a measured figure for the README, judged by nothing) or is one of the two
summary lines at the end. A run with a FAIL or an ERROR exits 1, else 0; --only with a group not named above
prints the groups and exits 2, running nothing.
It never writes in the tree: the work directory is a temporary one (or --work).
"""
import argparse
import importlib.util
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


ref = load("ref8b10b")

ICARUS = ["-g2001", "-gstrict-expr-width"]
SIM_LIMIT = 900
RESULTS = []


class Fail(Exception):
    pass


class Skip(Exception):
    pass


def need(cond, msg):
    if not cond:
        raise Fail(msg)


def test(name):
    """Run fn as test `name`: Fail is a FAIL, Skip a SKIP (not run in this mode), any other exception an ERROR."""
    def deco(fn):
        def run(*a, **k):
            label = name % a if "%" in name else name
            try:
                fn(*a, **k)
                RESULTS.append(("PASS", label))
                print("PASS  %s" % label, flush=True)
            except Fail as e:
                RESULTS.append(("FAIL", label))
                print("FAIL  %s: %s" % (label, e), flush=True)
            except Skip as e:
                RESULTS.append(("SKIP", label))
                print("SKIP  %s: %s" % (label, e), flush=True)
            except Exception as e:  # noqa
                RESULTS.append(("ERROR", label))
                print("ERROR %s: %s: %s" % (label, type(e).__name__, e), flush=True)
        return run
    return deco


def report(name):
    """Run fn as a report `name`: it prints INFO lines and holds nothing (no PASS); an exception is an ERROR."""
    def deco(fn):
        def run(*a, **k):
            label = name % a if "%" in name else name
            try:
                fn(*a, **k)
                REPORTS.append(label)
            except Exception as e:  # noqa
                RESULTS.append(("ERROR", label))
                print("ERROR %s: %s: %s" % (label, type(e).__name__, e), flush=True)
        return run
    return deco


REPORTS = []


def info(msg):
    print("INFO  " + msg, flush=True)


# ---------------------------------------------------------------------------------------------------------------
# tools
# ---------------------------------------------------------------------------------------------------------------
class Tools:
    def __init__(self, rtl, net, work):
        self.rtl, self.net, self.work = rtl, net, work
        self.srcs = sorted(os.path.join(rtl, f) for f in os.listdir(rtl) if f.endswith(".v") or f.endswith(".vh"))
        self.iverilog = shutil.which("iverilog")
        self.vvp = shutil.which("vvp")
        self.yosys = shutil.which("yosys")
        self.cache = {}
        self.count = 0
        self._simcells = None

    def simcells(self):
        if self._simcells is None:
            d = subprocess.run([shutil.which("yosys-config"), "--datdir"], capture_output=True, text=True, timeout=300)
            self._simcells = os.path.join(d.stdout.strip(), "simcells.v")
        return self._simcells

    def netlist(self, top, params):
        key = (top, tuple(sorted(params.items())))
        if key in self.cache:
            return self.cache[key]
        self.count += 1
        path = os.path.join(self.work, "nl_%s_%d.v" % (top, self.count))
        cmds = ["read_verilog -defer " + " ".join(self.srcs),
                "hierarchy -check -top " + top + "".join(" -chparam %s %d" % kv for kv in sorted(params.items())),
                "proc", "flatten", "opt_clean", "check -assert",
                "select -assert-none t:$dlatch t:$adlatch t:$dlatchsr",
                "setattr -unset init", "opt", "memory", "opt", "techmap", "opt", "abc", "opt_clean",
                "hierarchy -top " + top, "write_verilog -noexpr -noattr " + path]
        sf = os.path.join(self.work, "y_%d.ys" % self.count)
        with open(sf, "w", newline="\n") as f:
            f.write("\n".join(cmds) + "\n")
        r = subprocess.run([self.yosys, "-q", "-s", sf], capture_output=True, text=True, timeout=900, cwd=self.work)
        if r.returncode != 0:
            raise RuntimeError("yosys failed for %s: %s" % (top, (r.stdout + r.stderr)[-400:]))
        if params:
            # the netlist has no parameters left; the testbenches override them by name, so give them back (unused)
            txt = open(path).read()
            i = txt.index(");\n", txt.index("module " + top)) + 3
            txt = txt[:i] + "".join("  parameter %s = %d;\n" % kv for kv in sorted(params.items())) + txt[i:]
            open(path, "w", newline="\n").write(txt)
        self.cache[key] = path
        return path

    def sim(self, tb, top, params, plus, nets):
        """Compile tb (a file of tb/) with the sources, or with the netlists of `nets` [(module, params)], and run it."""
        self.count += 1
        exe = os.path.join(self.work, "sim_%d.vvp" % self.count)
        cmd = [self.iverilog] + ICARUS + ["-o", exe, "-s", top] + ["-P%s.%s=%d" % (top, k, v) for k, v in sorted(params.items())]
        cmd.append(os.path.join(HERE, tb))
        if self.net:
            for m, p in nets:
                cmd.append(self.netlist(m, p))
            cmd.append(self.simcells())
        else:
            cmd += self.srcs
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=300, cwd=self.work)
        if r.returncode != 0:
            raise RuntimeError("compile failed: " + (r.stdout + r.stderr)[-500:])
        r = subprocess.run([self.vvp, exe] + plus, capture_output=True, text=True, timeout=SIM_LIMIT, cwd=self.work)
        if r.returncode != 0:
            raise RuntimeError("vvp failed: " + (r.stdout + r.stderr)[-500:])
        return r.stdout.splitlines()

    def wfile(self, name, lines):
        self.count += 1
        p = os.path.join(self.work, "%s_%d.hex" % (name, self.count))
        with open(p, "w", newline="\n") as f:
            f.write("\n".join(lines) + "\n")
        return p


T = None  # Tools, set in main


def ints(tokens, what):
    out = []
    for t in tokens:
        if not re.fullmatch(r"[0-9]+", t):
            raise Fail("%s: %r is not a number: an unknown value (x or z), or a line out of form" % (what, t))
        out.append(int(t))
    return out


# ---------------------------------------------------------------------------------------------------------------
# the second source against itself, and the pattern's reference
# ---------------------------------------------------------------------------------------------------------------
def prbs_bits(order, nbits, hist=None):
    """The pattern as a list of bits: bit n = bit n-a xor bit n-order from `hist` (the order bits before bit 0,
    oldest first), all ones if none. a is 6 for order 7 and 28 for order 31."""
    a = 6 if order == 7 else 28
    seq = list(hist) if hist is not None else [1] * order
    assert len(seq) == order
    for n in range(nbits):
        seq.append(seq[order + n - a] ^ seq[n])
    return seq[order:]


def words_of(bits, w):
    return [sum(bits[k * w + j] << j for j in range(w)) for k in range(len(bits) // w)]


@test("ref.second_source_is_a_code")
def t_ref():
    # the second source against itself: a code word set that decodes, with the properties the code is known for
    seen = {}
    for rd in (0, 1):
        for (b, k) in ref.symbols():
            w, rdn, err = ref.encode(b, k, rd)
            need(not err, "valid symbol refused")
            ones = bin(w).count("1")
            need(ones in (4, 5, 6), "word with %d ones" % ones)
            need(rdn == (rd if ones == 5 else 1 - rd), "disparity rule")
            need((rd == 0 and ones in (5, 6)) or (rd == 1 and ones in (4, 5)), "disparity of a word against its column")
            need((rd, w) not in seen, "a word twice in a column")
            seen[(rd, w)] = (b, k)
    need(len(seen) == 536, "536 words")
    errs = [(b, 1) for b in range(256) if b not in ref.CONTROL_BYTES]
    need(all(ref.encode(b, 1, 0)[2] for b, _ in errs), "k_err for 244 non-control bytes")


@test("ref.prbs_senses")
def t_ref_prbs():
    b7 = prbs_bits(7, 127 * 3)
    need(b7[:127] == b7[127:254] == b7[254:], "PRBS7 period 127")
    need(sum(b7[:127]) == 64, "PRBS7 ones in a period")

    def longest(bits, v, wrap=True):
        best = cur = 0
        for x in (bits * 2 if wrap else bits):
            cur = cur + 1 if x == v else 0
            best = max(best, cur)
        return best
    need(longest(b7[:127], 1) == 7 and longest(b7[:127], 0) == 6, "PRBS7 longest runs 7 ones, 6 zeros")
    b31 = prbs_bits(31, 4000)
    need(b31[0] == 0, "PRBS31's first bit after the register of ones is 0 (the 31 ones are the history)")
    need(longest(b31[:2000], 1, False) <= 30 and longest(b31[:2000], 0, False) <= 30, "no run of 31 inside the first 2000 bits")


LITERAL = re.compile(r"(?<![\w'])(\d+)?\s*'\s*[sS]?([bBoOdDhH])\s*([0-9a-fA-F_xXzZ?]+)|(?<![\w'.])(\d[\d_]*)(?![\w'.])")


@report("ref.code_words_among_literals")
def r_literals():
    # which literals of the sources equal a code word of the second source (either column, bit 0 first or bit 9
    # first); the gate's N1 prints only how many (its third count). Comments are taken out first.
    words = {}
    for rd in (0, 1):
        for w, (b, k, _) in ref.TAB[rd].items():
            for v in (w, int(ref.to_str(w), 2)):   # bit 0 (a) first sent; the string abcdeifghj read as a binary number
                words.setdefault(v, set()).add("%s%d.%d at RD%s" % ("K" if k else "D", b & 31, b >> 5, "-+"[rd]))
    found = []
    for path in T.srcs:
        txt = open(path).read()
        txt = re.sub(r"/\*.*?\*/", lambda m: re.sub(r"[^\n]", " ", m.group(0)), txt, flags=re.S)
        txt = re.sub(r"//[^\n]*", "", txt)
        for ln, line in enumerate(txt.split("\n"), 1):
            for m in LITERAL.finditer(line):
                if m.group(2):
                    digits = m.group(3).replace("_", "")
                    if re.search(r"[xXzZ?]", digits):
                        continue
                    v = int(digits, {"b": 2, "o": 8, "d": 10, "h": 16}[m.group(2).lower()])
                    if m.group(1):
                        v &= (1 << int(m.group(1))) - 1
                else:
                    v = int(m.group(4).replace("_", ""))
                if v in words:
                    found.append("%s:%d %s = %d (%s)" % (os.path.basename(path), ln, m.group(0).strip(), v, ", ".join(sorted(words[v]))))
    info("literals of the sources equal to a code word (either column, either bit order): %d, %d distinct values: %s" % (
        len(found), len(set(f.split(" = ")[1].split(" ")[0] for f in found)), "; ".join(found) or "none"))


# ---------------------------------------------------------------------------------------------------------------
# codec
# ---------------------------------------------------------------------------------------------------------------
def stream_symbols(rng, n):
    syms = []
    ctrl = ref.CONTROL_BYTES
    # 200 K28.5, 200 K28.7, 100 K23.7; the twelve controls in a row, five times; D0.7 to D31.7 in order, eight
    # times; K28.0, K28.5, K28.7 in turn, 100 times; then random to n, one in six a control of the twelve
    syms += [(0xBC, 1)] * 200 + [(0xFC, 1)] * 200 + [(0xF7, 1)] * 100
    for _ in range(5):
        syms += [(b, 1) for b in ctrl]
    syms += [(x | 0xE0, 0) for x in range(32)] * 8
    syms += [(0x1C, 1), (0xBC, 1), (0xFC, 1)] * 100
    while len(syms) < n:
        if rng.randrange(6) == 0:
            syms.append((rng.choice(ctrl), 1))
        else:
            syms.append((rng.randrange(256), 0))
    return syms[:n]


def codec_lines():
    plus = []
    rng = random.Random(8101)
    syms = stream_symbols(rng, 120000)
    p = T.wfile("stream", ["%03x" % (b | (k << 8)) for b, k in syms])
    return T.sim("t_codec.v", "t_codec", {}, ["+stream=" + p, "+n=%d" % len(syms)], [("enc8b10b", {}), ("dec8b10b", {})]), syms


_CODEC = {}


def codec_sim():
    if "x" not in _CODEC:
        _CODEC["x"] = codec_lines()
    return _CODEC["x"]


def split(lines, tag):
    return [l.split() for l in lines if l.startswith(tag + " ")]


@test("codec.encoder_all_1024_inputs")
def t_enc():
    lines, _ = codec_sim()
    rows = split(lines, "E")
    need(len(rows) == 1024, "%d rows, 1024 expected" % len(rows))
    bad = []
    for r in rows:
        # ints() refuses an x or z, so every value here is 0 or 1 (k_err, rd_next) or 0 to 1023 (code)
        rd, k, b, code, rdn, kerr = ints(r[1:], "E")
        w, rn, err = ref.encode(b, k, rd)
        if err:
            # code and rd_next of these 488 rows: codec.encoder_when_k_err_is_defined
            if kerr != 1:
                bad.append("k=%d data %02x rd %d: k_err %d, must be 1" % (k, b, rd, kerr))
        elif kerr != 0 or code != w or rdn != rn:
            bad.append("k=%d data %02x rd %d: code %s rd_next %d k_err %d, second source %s %d" % (k, b, rd, ref.to_str(code), rdn, kerr, ref.to_str(w), rn))
    need(not bad, "%d of 1024 wrong, first: %s" % (len(bad), "; ".join(bad[:3])))


@test("codec.decoder_all_2048_inputs")
def t_dec():
    lines, _ = codec_sim()
    rows = split(lines, "D")
    need(len(rows) == 2048, "%d rows, 2048 expected" % len(rows))
    bad = []
    for r in rows:
        rd, cw, dd, dk, ce, de, drn = ints(r[1:], "D")
        data, k, cerr, derr, rn = ref.decode(cw, rd)
        who = "rd %d word %s" % (rd, ref.to_str(cw))
        if ce == 1 and de == 1:
            bad.append(who + ": both flags")
        elif ce != int(cerr) or de != int(derr):
            bad.append(who + ": code_err %d disp_err %d, second source %d %d" % (ce, de, cerr, derr))
        elif not cerr and (dd != data or dk != k):
            bad.append(who + ": data %02x k %d, second source %02x %d" % (dd, dk, data, k))
        elif not cerr and not derr and drn != rn:
            bad.append(who + ": rd_next %d, second source %d" % (drn, rn))
    need(not bad, "%d of 2048 wrong, first: %s" % (len(bad), "; ".join(bad[:3])))


@test("codec.decoder_rd_next_is_defined_when_it_flags")
def t_dec_rdn():
    # not held by the gate: when disp_err is 1, rd_next is the disparity after the word counted from its ones
    # (this module's rule, README); when code_err is 1 it is 0 or 1 only
    lines, _ = codec_sim()
    bad = []
    for r in split(lines, "D"):
        rd, cw, dd, dk, ce, de, drn = ints(r[1:], "D")
        ones = bin(cw).count("1")
        if de == 1 and drn != (rd if ones == 5 else 1 - rd):
            bad.append("rd %d word %s: rd_next %d" % (rd, ref.to_str(cw), drn))
    # 0 or 1 where code_err is 1: ints() refuses an x or z
    need(not bad, "%d wrong, first: %s" % (len(bad), "; ".join(bad[:3])))


@test("codec.encoder_when_k_err_is_defined")
def t_enc_kerr():
    # not held by the gate: when k_err is 1, code and rd_next are the data symbol's 6b group with the control
    # column's 3b/4b group (this module's choice, README; ref8b10b.encode_kerr)
    lines, _ = codec_sim()
    n = 0
    bad = []
    for r in split(lines, "E"):
        rd, k, b, code, rdn, kerr = ints(r[1:], "E")
        if k == 1 and b not in ref.CONTROL_BYTES:
            n += 1
            w, rn = ref.encode_kerr(b, rd)
            if kerr != 1 or code != w or rdn != rn:
                bad.append("data %02x rd %d: k_err %d code %s rd_next %d, the README's value %s %d" % (b, rd, kerr, ref.to_str(code), rdn, ref.to_str(w), rn))
    need(n == 488, "invalid control rows: %d, 488 expected" % n)
    need(not bad, "%d of 488 wrong, first: %s" % (len(bad), "; ".join(bad[:3])))


@test("codec.stream_120000_symbols")
def t_stream():
    lines, syms = codec_sim()
    rows = split(lines, "S")
    need(len(rows) == len(syms), "%d rows, %d symbols" % (len(rows), len(syms)))
    rd = 0
    dsum = -1
    last = None
    run = 0
    maxrun = 0
    maxsum = 0
    for (b, k), r in zip(syms, rows):
        toks = [t for t in r[1:] if t != "|"]
        i, code, rdn, kerr, dd, dk, ce, de, drn = ints(toks, "S")
        w, rn, err = ref.encode(b, k, rd)
        need(not err and kerr == 0, "symbol %d: k_err" % i)
        need(code == w and rdn == rn, "symbol %d: code %s rd_next %d, second source %s %d" % (i, ref.to_str(code), rdn, ref.to_str(w), rn))
        need(ce == 0 and de == 0 and dd == b and dk == k and drn == rn, "symbol %d: decoder gave %02x k %d flags %d %d rd_next %d" % (i, dd, dk, ce, de, drn))
        for j in range(10):
            bit = (code >> j) & 1
            dsum += 1 if bit else -1
            maxsum = max(maxsum, abs(dsum))
            run = run + 1 if bit == last else 1
            last = bit
            maxrun = max(maxrun, run)
        need(dsum == (1 if rn else -1), "symbol %d: the running sum after the word is %d, not the disparity %d" % (i, dsum, rn))
        rd = rn
    need(maxrun <= 5 and maxsum <= 3, "longest run %d, largest running sum %d" % (maxrun, maxsum))


# ---------------------------------------------------------------------------------------------------------------
# the aligner
# ---------------------------------------------------------------------------------------------------------------
COMMAS = ("0011111", "1100000")
NONCOMMA_CONTROLS = [0x1C, 0x5C, 0x7C, 0x9C, 0xDC, 0xF7, 0xFB, 0xFD, 0xFE]   # K28.0 K28.2 K28.3 K28.4 K28.6 K23.7 K27.7 K29.7 K30.7


def encode_line(syms, rd0=0):
    bits = []
    starts = []
    rd = rd0
    for b, k in syms:
        w, rd, err = ref.encode(b, k, rd)
        assert not err
        starts.append(len(bits))
        bits += [(w >> j) & 1 for j in range(10)]
    return bits, starts


def rand_symbol(rng, controls=True):
    if controls and rng.randrange(5) == 0:
        return (rng.choice(NONCOMMA_CONTROLS), 1)
    return (rng.randrange(256), 0)


def make_line(rng, np_, comma, nsyms=60, gap=(8, 24), k287=False, rd0=0):
    syms = [rand_symbol(rng) for _ in range(np_)]
    while len(syms) < nsyms:
        syms.append((comma, 1))
        for _ in range(rng.randint(*gap)):
            syms.append(rand_symbol(rng))
    if k287:
        for _ in range(3):
            syms[rng.randrange(len(syms))] = (0xFC, 1)
    return encode_line(syms[:nsyms], rd0)


def first_comma(bits):
    s = "".join(map(str, bits))
    best = None
    for c in COMMAS:
        i = s.find(c)
        if i >= 0 and (best is None or i < best):
            best = i
    return best


class Seg:
    def __init__(self, bits, w, rst_cycles=2, junk=0):
        self.bits = bits[: (len(bits) // w) * w]
        self.rst_cycles, self.junk, self.w = rst_cycles, junk, w
        self.words = words_of(self.bits, w)


def play_align(w, segs, nets=None):
    """-> for each seg: (aligned list, dout list), sampled from the first cycle after its reset."""
    din, ctl, starts = [], [], []
    for s in segs:
        for _ in range(s.rst_cycles):
            din.append(s.junk)
            ctl.append(1)
        starts.append(len(din))
        din += s.words
        ctl += [0] * len(s.words)
    need(len(din) <= 262000, "stimulus too long: %d cycles" % len(din))
    pd = T.wfile("adin", ["%x" % x for x in din])
    pc = T.wfile("actl", ["%x" % x for x in ctl])
    lines = T.sim("t_align.v", "t_align", {"W": w}, ["+din=" + pd, "+ctl=" + pc, "+n=%d" % len(din)], [("comma_align", {"W": w})])
    rows = split(lines, "A")
    need(len(rows) == len(din), "%d rows, %d cycles" % (len(rows), len(din)))
    al, do = [], []
    for r in rows:
        need(re.fullmatch("[01]", r[2]) and re.fullmatch("[0-9a-f]+", r[3]), "cycle %s: aligned %s dout %s hold an unknown value" % (r[1], r[2], r[3]))
        al.append(int(r[2]))
        do.append(int(r[3], 16))
    # in reset: from a reset's second cycle on (the testbench's own reset edge comes before cycle 0) the outputs are
    # reset, aligned 0 and dout 0; the sample of a reset's first cycle shows what the edge before it made (the
    # reset acts at the edge that ends that cycle) and is judged by no test
    for t, c in enumerate(ctl):
        if c == 1 and (t == 0 or ctl[t - 1] == 1):
            need(al[t] == 0 and do[t] == 0, "cycle %d, in reset since the cycle before: aligned %d dout %x, not 0 and 0" % (t, al[t], do[t]))
    out = []
    for s, st in zip(segs, starts):
        out.append((al[st:st + len(s.words)], do[st:st + len(s.words)]))
    return out


LOCK_STATS = {}


def judge_align(w, seg, al, do, expect_none=False, tag=""):
    """The judgement of comma_align as rtl/README.md states it, which holds the gate's (rtl/gate/README.md,
    "comma_align": aligned 0 before t_c, 1 by t_c + 4, never falls; consecutive windows on the grid) and more.
    With c the first bit of the line's first comma and t_c the word that holds its last bit: aligned is 0 up to
    cycle t_c + 1 and 1 from cycle t_c + 2 on; dout at cycle t_c + 2 is the window of W bits that starts at bit
    W*t_c + (c mod 10), and each cycle after it the next window; before cycle t_c + 2 dout is the word of two cycles
    before (0 at cycles 0 and 1). On a line with no comma aligned stays 0 and dout is always that word.
    Returns (t_c, the first cycle aligned is 1, the first window's first bit)."""
    nw = len(seg.words)

    def before(t):
        return seg.words[t - 2] if t >= 2 else 0
    if expect_none:
        need(first_comma(seg.bits) is None, "the stimulus holds a comma")
        if any(al):
            raise Fail("aligned rose on a line with no comma, at cycle %d" % al.index(1))
        for t in range(nw):
            need(do[t] == before(t), "dout at cycle %d is %x, not the word of two cycles before, %x" % (t, do[t], before(t)))
        return None
    c = first_comma(seg.bits)
    need(c is not None and c + 6 < (nw - 2) * w, "no comma in the stimulus early enough to see aligned rise")
    tc = (c + 6) // w
    # the gate's judgement
    for t in range(nw):
        if t < tc:
            need(al[t] == 0, "aligned is 1 at cycle %d, before cycle %d (comma last bit)" % (t, tc))
        if t >= tc + 4:
            need(al[t] == 1, "aligned is 0 at cycle %d, 4 words after the comma's word %d" % (t, tc))
    ta = al.index(1)
    if not all(al[ta:]):
        raise Fail("aligned fell after it rose (cycle %d)" % (ta + al[ta:].index(0)))
    # the README's
    need(ta == tc + 2, "aligned first 1 at cycle %d; the README says t_c + 2 = %d (comma at bit %d)" % (ta, tc + 2, c))
    for t in range(ta):
        need(do[t] == before(t), "dout at cycle %d, before aligned: %x, not the word of two cycles before, %x" % (t, do[t], before(t)))
    p0 = tc * w + c % 10
    for t in range(ta, nw):
        q = p0 + (t - ta) * w
        exp = sum(seg.bits[q + j] << j for j in range(w))
        need(do[t] == exp, "dout at cycle %d is %x, not the window at bit %d, %x (the first window at bit %d = W*t_c + c mod 10, c %d)" % (t, do[t], q, exp, p0, c))
    LOCK_STATS.setdefault((w, tag), set()).add((ta - tc, (ta * w - p0) // w))
    return tc, ta, p0


def align_sweep(w, comma, label):
    rng = random.Random(7000 + w * 13 + comma)
    segs = []
    meta = []
    for rd0 in (0, 1):
        for np_ in range(0, 2 * w // 10 + 2):
            for o in range(0, 10 * np_ + 10):
                bits, _ = make_line(rng, np_, comma, rd0=rd0)
                segs.append(Seg(bits[o:], w))
                meta.append((np_, o, rd0))
    res = play_align(w, segs)
    seen_c = set()
    for s, (al, do), m in zip(segs, res, meta):
        try:
            judge_align(w, s, al, do, tag=label)
        except Fail as e:
            raise Fail("preamble %d symbols, cut %d bits, start disparity %d: %s" % (m + (e,)))
        seen_c.add(first_comma(s.bits))
    return len(segs), seen_c


@test("align.sweep_k28_5_W%d")
def t_align_k285(w):
    n, sc = align_sweep(w, 0xBC, "K28.5")
    info("align W=%d K28.5: %d runs, the first comma at %d different bit positions, from %d to %d; %d of the positions 0 to %d" % (
        w, n, len(sc), min(sc), max(sc), len(sc & set(range(2 * w + 10))), 2 * w + 9))


@test("align.sweep_k28_1_W%d")
def t_align_k281(w):
    n, sc = align_sweep(w, 0x3C, "K28.1")
    info("align W=%d K28.1: %d runs, the first comma at %d different bit positions, from %d to %d; %d of the positions 0 to %d" % (
        w, n, len(sc), min(sc), max(sc), len(sc & set(range(2 * w + 10))), 2 * w + 9))


@test("align.no_comma_W%d")
def t_align_none(w):
    rng = random.Random(7100 + w)
    segs = []
    for o in range(0, 2 * w):
        for rd0 in (0, 1):
            bits, _ = encode_line([rand_symbol(rng) for _ in range(60)], rd0)
            segs.append(Seg(bits[o:], w))
    res = play_align(w, segs)
    for s, (al, do) in zip(segs, res):
        judge_align(w, s, al, do, expect_none=True)
    # the same with a segment that is all K28.0 and K28.6 (control symbols that are not commas)
    bits, _ = encode_line([(0x1C, 1), (0xDC, 1)] * 30)
    for o in range(0, w):
        res = play_align(w, [Seg(bits[o:], w)])
        judge_align(w, None or Seg(bits[o:], w), res[0][0], res[0][1], expect_none=True)


@test("align.k28_7_W%d")
def t_align_k287(w):
    # a line with K28.7 in it: the first comma pattern is the aligner's comma by definition, and the judgement is
    # the same; what is reported is how often that pattern is not at a code word start (the cut began inside K28.7)
    rng = random.Random(7200 + w)
    segs = []
    for o in range(0, 2 * w):
        for rd0 in (0, 1):
            bits, starts = make_line(rng, rng.randrange(0, 4), 0xFC, k287=True, rd0=rd0)
            segs.append((Seg(bits[o:], w), o, set(s - o for s in starts)))
    res = play_align(w, [s for s, _, _ in segs])
    off = 0
    for (s, o, st), (al, do) in zip(segs, res):
        judge_align(w, s, al, do, tag="K28.7")
        if first_comma(s.bits) not in st:
            off += 1
    info("align W=%d K28.7 in the line: %d of %d runs locked on a comma pattern that is not at a code word start" % (w, off, len(segs)))


@test("align.second_comma_after_a_slip_is_ignored_W%d")
def t_align_slip(w):
    # after the lock the line slips by 1 to 9 bits and a comma follows at another offset: aligned stays 1 and
    # dout stays on the first grid (no re-alignment; the judgement is the same, over the whole line)
    rng = random.Random(7300 + w)
    segs = []
    for slip in range(1, 10):
        for np_ in (0, 3):
            bits, _ = make_line(rng, np_, 0xBC, nsyms=30)
            b2, _ = make_line(rng, 0, 0xBC, nsyms=40)
            line = bits + [rng.randrange(2) for _ in range(slip)] + b2
            segs.append(Seg(line, w))
    res = play_align(w, segs)
    for s, (al, do) in zip(segs, res):
        judge_align(w, s, al, do, tag="slip")


@test("align.reset_between_lines_W%d")
def t_align_reset(w):
    # reset again after a lock (one cycle, and two), the din held at a word with a comma in it while reset is
    # held: aligned drops at once, no lock from the reset's din, and the next line locks on its own grid
    rng = random.Random(7400 + w)
    comma_word = 0
    cw, _, _ = ref.encode(0xBC, 1, 0)
    cbits = [(cw >> j) & 1 for j in range(10)] * (w // 10)
    comma_word = sum(b << j for j, b in enumerate(cbits))
    segs = []
    kinds = []
    for i in range(24):
        o = rng.randrange(0, 2 * w)
        bits, _ = make_line(rng, rng.randrange(0, 5), 0xBC)
        segs.append(Seg(bits[o:], w, rst_cycles=1 + (i % 2), junk=comma_word))
        kinds.append("lock")
        # a line with no comma, after a locked one, reset 1 or 2 cycles
        bits, _ = encode_line([rand_symbol(rng) for _ in range(40)])
        segs.append(Seg(bits[o:], w, rst_cycles=1 + ((i // 2) % 2), junk=comma_word))
        kinds.append("none")
    # lock, a reset of one cycle, lock again on another grid (c mod 10 not the same), twelve times
    grid = None
    for i in range(24):
        while True:
            o = rng.randrange(0, 2 * w)
            bits, _ = make_line(rng, rng.randrange(0, 5), 0xBC)
            g = first_comma(bits[o:]) % 10
            if i % 2 == 0 or g != grid:
                break
        grid = g
        segs.append(Seg(bits[o:], w, rst_cycles=1, junk=comma_word))
        kinds.append("lock")
    res = play_align(w, segs)
    for i, (s, (al, do), kd) in enumerate(zip(segs, res, kinds)):
        try:
            judge_align(w, s, al, do, expect_none=(kd == "none"), tag="reset")
        except Fail as e:
            raise Fail("segment %d (%s, reset %d cycles): %s" % (i, kd, s.rst_cycles, e))


# ---------------------------------------------------------------------------------------------------------------
# the generator and the checker
# ---------------------------------------------------------------------------------------------------------------
def play_gen(w, order, ctl):
    pc = T.wfile("gctl", ["%x" % x for x in ctl])
    lines = T.sim("t_gen.v", "t_gen", {"W": w, "ORDER": order}, ["+ctl=" + pc, "+n=%d" % len(ctl)], [("prbs_gen", {"W": w, "ORDER": order})])
    rows = split(lines, "G")
    need(len(rows) == len(ctl), "%d rows, %d cycles" % (len(rows), len(ctl)))
    out = []
    for r in rows:
        need(re.fullmatch("[0-9a-f]+", r[2]), "cycle %s: dout %s holds an unknown value" % (r[1], r[2]))
        out.append(int(r[2], 16))
    return out


@test("gen.pattern_and_reset_W%d_PRBS%d")
def t_gen(w, order):
    n = 4000 if order == 7 else 30000
    r1 = 1234 if order == 7 else 12345
    ctl = [1, 1] + [0] * r1 + [1] + [0] * (n - r1) + [1, 1, 1] + [0] * 50 + [1] + [0] * 50
    out = play_gen(w, order, ctl)
    # a reference word for the k-th cycle since the reset is released
    ref_words = words_of(prbs_bits(order, w * (n + 100)), w)
    k = 0
    bad = []
    for t, (c, o) in enumerate(zip(ctl, out)):
        if c == 1 and (t == 0 or ctl[t - 1] == 1):
            # in reset since the cycle before (the testbench's own reset edge comes before cycle 0): the
            # register is all ones, dout the first word
            if o != ref_words[0]:
                bad.append("cycle %d, in reset since the cycle before: %x, not the first word %x" % (t, o, ref_words[0]))
            k = 0
            continue
        # out of reset, or the first cycle of a reset (the reset acts at the edge that ends it): the k-th word
        if o != ref_words[k]:
            bad.append("cycle %d (the %d-th since reset%s): %x, reference %x" % (t, k, ", the first cycle of a reset" if c else "", o, ref_words[k]))
        if len(bad) > 2:
            break
        k = 0 if c == 1 else k + 1
    need(not bad, "; ".join(bad))


def play_chk(w, order, runs):
    """runs: list of dict(words=[...], rst_cycles=n (2 if not given), ...), each after a reset of its rst_cycles with
    random words on din. -> per run (counts, synced) from the first cycle after its reset. Also holds the samples in
    reset from a reset's second cycle on: err_count 0 and synced 0."""
    din, ctl, starts = [], [], []
    rng = random.Random(99)
    for r in runs:
        for _ in range(r.get("rst_cycles", 2)):
            din.append(rng.randrange(1 << w))   # garbage on din while reset is held
            ctl.append(1)
        starts.append(len(din))
        din += r["words"]
        ctl += [0] * len(r["words"])
    need(len(din) <= 262000, "stimulus too long: %d cycles" % len(din))
    pd = T.wfile("kdin", ["%x" % x for x in din])
    pc = T.wfile("kctl", ["%x" % x for x in ctl])
    lines = T.sim("t_chk.v", "t_chk", {"W": w, "ORDER": order}, ["+din=" + pd, "+ctl=" + pc, "+n=%d" % len(din)], [("prbs_chk", {"W": w, "ORDER": order})])
    rows = split(lines, "K")
    need(len(rows) == len(din), "%d rows, %d cycles" % (len(rows), len(din)))
    cnt, syn = [], []
    for r in rows:
        need(re.fullmatch("[0-9]+", r[2]) and re.fullmatch("[01]", r[3]), "cycle %s: err_count %s synced %s hold an unknown value" % (r[1], r[2], r[3]))
        cnt.append(int(r[2]))
        syn.append(int(r[3]))
    # in reset since the cycle before (the testbench's own reset edge comes before cycle 0): 0 and not synced; the
    # sample of a reset's first cycle shows what the edge before it made and is judged by no test
    for t, c in enumerate(ctl):
        if c == 1 and (t == 0 or ctl[t - 1] == 1):
            need(cnt[t] == 0 and syn[t] == 0, "cycle %d, in reset since the cycle before: err_count %d synced %d, not 0 and 0" % (t, cnt[t], syn[t]))
    return [(cnt[s:s + len(r["words"])], syn[s:s + len(r["words"])]) for r, s in zip(runs, starts)]


def seed_words(w, order):
    return -(-order // w)


def make_run(w, order, nwords, flips=(), hist=None, **kw):
    """A run of nwords words of the pattern (from `hist`, all ones if None) with the bit positions `flips` flipped.
    Expected: the count at cycle t is the number of flips in words seed..t-1."""
    if flips:
        nwords = max(nwords, max(flips) // w + 10)
    bits = prbs_bits(order, nwords * w, hist)
    for f in set(flips):
        bits[f] ^= 1
    run = {"words": words_of(bits, w), "flips": sorted(set(flips)), "w": w, "order": order}
    run.update(kw)
    return run


def expected(run):
    w, order = run["w"], run["order"]
    sd = seed_words(w, order)
    nw = len(run["words"])
    per = [0] * nw
    for f in run["flips"]:
        if f // w >= sd:
            per[f // w] += 1
    cnt, tot = [], 0
    for t in range(nw):
        cnt.append(tot)          # the sample at cycle t holds the words before t
        tot += per[t]
    syn = [1 if t >= sd else 0 for t in range(nw)]
    return cnt, syn


def chk_rule(words, w, order):
    """The checker's rule as rtl/README.md states it, bit by bit, for any line (errors in the seed, a line that is
    not the pattern): the words are taken SEED at a time; the first ORDER bits of such a block, if not all zeros,
    are the pattern's history, synced is 1 from the cycle after the block, and from then on each bit is held
    against the pattern run on from that history (bit n = bit n-a XOR bit n-ORDER); a block whose first ORDER bits
    are all zeros is passed over. -> (count, synced) for every cycle, as the samples show them."""
    sd = seed_words(w, order)
    nw = len(words)
    bits = [(x >> j) & 1 for x in words for j in range(w)]
    blk = 0
    while (blk + 1) * sd <= nw and not any(bits[blk * sd * w: blk * sd * w + order]):
        blk += 1
    if (blk + 1) * sd > nw:
        return [0] * nw, [0] * nw
    b0 = blk * sd * w
    lock = (blk + 1) * sd                      # the first checked word, and the first cycle synced is 1
    pat = bits[b0:b0 + order] + prbs_bits(order, nw * w - b0 - order, bits[b0:b0 + order])
    cnt, syn, tot = [], [], 0
    for t in range(nw):
        cnt.append(tot)
        syn.append(1 if t >= lock else 0)
        if t >= lock:
            tot += sum(bits[t * w + j] != pat[t * w + j - b0] for j in range(w))
    return cnt, syn


def judge_rule(w, order, runs, results, labels):
    """Each run's samples against chk_rule, every cycle."""
    for run, (cnt, syn), who in zip(runs, results, labels):
        ecnt, esyn = chk_rule(run["words"], w, order)
        if syn != esyn:
            t = next(t for t in range(len(syn)) if syn[t] != esyn[t])
            raise Fail("%s: synced is %d at cycle %d, the rule gives %d" % (who, syn[t], t, esyn[t]))
        if cnt != ecnt:
            t = next(t for t in range(len(cnt)) if cnt[t] != ecnt[t])
            raise Fail("%s: err_count %d at cycle %d, the rule gives %d" % (who, cnt[t], t, ecnt[t]))


def judge_chk(runs, results, labels=None):
    for i, (run, (cnt, syn)) in enumerate(zip(runs, results)):
        ecnt, esyn = expected(run)
        who = labels[i] if labels else "run %d" % i
        if syn != esyn:
            t = next(t for t in range(len(syn)) if syn[t] != esyn[t])
            raise Fail("%s: synced is %d at cycle %d, expected %d (rises at cycle %d)" % (who, syn[t], t, esyn[t], seed_words(run["w"], run["order"])))
        need(syn.index(1) <= 8, "%s: synced later than 8 words" % who)
        if cnt != ecnt:
            t = next(t for t in range(len(cnt)) if cnt[t] != ecnt[t])
            raise Fail("%s: err_count %d at cycle %d, injected %d (flips at bits %s, rst_cycles %s; counts from cycle %d: %s, expected %s)" % (who, cnt[t], t, ecnt[t], run["flips"], run.get("rst_cycles", 2), max(0, t - 3), cnt[max(0, t - 3):t + 4], ecnt[max(0, t - 3):t + 4]))


def chk_cases(w, order):
    """The runs of the checker's tests, by name: {name: (runs, labels)}."""
    sd = seed_words(w, order)
    b0 = sd * w            # the first bit that is checked
    rng = random.Random(5000 + w * 7 + order)
    cases = {}
    nw = sd + 40

    cases["clean"] = [make_run(w, order, 20000 if order == 31 else 3000)]
    # no errors, the pattern started anywhere: six random histories (each with at least one 1; a history of all
    # zeros is no state of the pattern), and one from all ones (the generator's reset)
    hs = []
    for _ in range(6):
        h = [rng.randrange(2) for _ in range(order)]
        h[rng.randrange(order)] = 1
        hs.append(make_run(w, order, nw, hist=h))
    cases["mid_pattern_start"] = hs + [make_run(w, order, nw)]
    # a single error at every bit of the first checked word, and at the last bit of a word and the first of the next
    runs, labels = [], []
    for j in range(w):
        runs.append(make_run(w, order, nw, [b0 + j]))
        labels.append("one error at bit %d (bit %d of the first checked word)" % (b0 + j, j))
    for k in (sd, sd + 1, sd + 2, 9, 17, 31):
        for pos in ((k + 1) * w - 1, (k + 1) * w):
            if pos >= b0:
                runs.append(make_run(w, order, nw, [pos]))
                labels.append("one error at bit %d (a word end or start)" % pos)
    cases["single"] = (runs, labels)
    # bursts of L adjacent bits, at four kinds of start
    runs, labels = [], []
    for L in (1, 2, 3, 6, 7, 8, 9, 15, 27, 28, 30, 31, 32, 33, 39, 40, 41, 63, 64, 65, 80, 100, 127, 200):
        for kind, st in (("at the first checked bit", b0), ("3 bits in", b0 + 3), ("across a word end", b0 + 2 * w - 1), ("at a word start", b0 + 3 * w)):
            runs.append(make_run(w, order, sd + 12 + L // w, list(range(st, st + L))))
            labels.append("burst of %d bits %s (bit %d)" % (L, kind, st))
    cases["burst"] = (runs, labels)
    # two errors d bits apart, and a run of errors every d bits
    runs, labels = [], []
    for d in range(1, 91):
        runs.append(make_run(w, order, sd + 14, [b0 + 5, b0 + 5 + d]))
        labels.append("two errors %d bits apart" % d)
    for d in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 14, 20, 27, 28, 29, 30, 31, 32, 33, 56, 59, 62, 63):
        runs.append(make_run(w, order, sd + 40, [b0 + 2 + i * d for i in range(30)]))
        labels.append("30 errors every %d bits" % d)
    cases["spacing"] = (runs, labels)
    # random errors at five densities, two runs each; and one run with every bit flipped from the first checked bit
    # on (the pattern's complement there)
    runs, labels = [], []
    for dens in (0.001, 0.01, 0.1, 0.5, 0.9):
        for rep in range(2):
            nwd = 1500
            flips = [i for i in range(b0, nwd * w) if rng.random() < dens]
            runs.append(make_run(w, order, nwd, flips))
            labels.append("random errors, density %s, %d flips" % (dens, len(flips)))
    runs.append(make_run(w, order, 300, list(range(b0, 300 * w))))
    labels.append("every bit flipped")
    cases["random"] = (runs, labels)
    return cases


@test("chk.%s_W%d_PRBS%d")
def t_chk(name, w, order):
    c = chk_cases(w, order)[name]
    runs, labels = c if isinstance(c, tuple) else (c, None)
    res = play_chk(w, order, runs)
    judge_chk(runs, res, labels)
    info("chk W=%d PRBS%d %s: %d runs, %d cycles, every cycle's count and synced as injected" % (w, order, name, len(runs), sum(len(r["words"]) for r in runs)))


@test("chk.reset_clears_count_and_synced_W%d_PRBS%d")
def t_chk_reset(w, order):
    # twelve runs of 1 to 12 drawn error places (a place drawn twice is one error, so a run may hold fewer), each
    # after a reset with random words on din, played twice: every reset of two
    # cycles, then every reset of one cycle. Each run's samples must start at 0 and not synced, whatever the run
    # before held. Then a reset (two cycles) in the middle of a run.
    sd = seed_words(w, order)
    b0 = sd * w
    rng = random.Random(5500 + w + order)
    runs = []
    for i in range(12):
        runs.append(make_run(w, order, sd + 30, [b0 + rng.randrange(20 * w) for _ in range(1 + i)]))
    for rc in (2, 1):
        for r in runs:
            r["rst_cycles"] = rc
        res = play_chk(w, order, runs)
        try:
            judge_chk(runs, res)
        except Fail as e:
            raise Fail("with every reset %d cycles: %s" % (rc, e))
    # reset in the middle of a run: the same words continue after the reset as a new run from the middle of the pattern
    bits = prbs_bits(order, 400 * w)
    words = words_of(bits, w)
    aw = words_of([x ^ (1 if i == b0 + 7 else 0) for i, x in enumerate(bits[:150 * w])], w)
    a = {"words": aw, "flips": [b0 + 7], "w": w, "order": order}
    h = bits[150 * w - order:150 * w]
    b = make_run(w, order, 250, [b0 + 3], hist=h)
    res = play_chk(w, order, [a, b])
    judge_chk([a, b], res)


def first1(syn):
    return syn.index(1) if 1 in syn else -1


@test("chk.error_in_the_seed_W%d_PRBS%d")
def t_chk_seed(w, order):
    # stated behaviour (README): one error at each bit of the seed words, one run each, 300 words. Among the first
    # ORDER bits it locks the checker to a wrong pattern and the count rises, unless it makes those bits all zeros
    # (then the checker passes over them and locks on the next SEED words); in the other bits of the seed words it
    # is not seen. Every cycle of every run is held against chk_rule, and each run against its case's plain statement.
    sd = seed_words(w, order)
    b0 = sd * w
    runs = [make_run(w, order, 300, [pos]) for pos in range(b0)]
    labels = ["one error at seed bit %d" % pos for pos in range(b0)]
    res = play_chk(w, order, runs)
    judge_rule(w, order, runs, res, labels)
    head = prbs_bits(order, order)          # the pattern's first ORDER bits after the generator's reset
    unseen, wrong, zero = [], [], []
    for pos, (cnt, syn) in zip(range(b0), res):
        need(cnt == sorted(cnt), "an error at seed bit %d: err_count fell" % pos)
        if pos >= order:
            need(first1(syn) == sd and cnt[-1] == 0, "an error at seed bit %d, after the first %d: synced first at %d, count %d (the README: at %d, 0)" % (pos, order, first1(syn), cnt[-1], sd))
            unseen.append(pos)
        elif not any(head[i] ^ (1 if i == pos else 0) for i in range(order)):
            need(first1(syn) == 2 * sd and cnt[-1] == 0, "an error at seed bit %d that makes the first %d bits zeros: synced first at %d, count %d (the README: at %d, 0)" % (pos, order, first1(syn), cnt[-1], 2 * sd))
            zero.append(pos)
        else:
            need(first1(syn) == sd and cnt[-1] >= 50, "an error at seed bit %d, among the first %d: synced first at %d, count %d in 300 words (the README: at %d, a wrong pattern)" % (pos, order, first1(syn), cnt[-1], sd))
            wrong.append(cnt[-1] / ((len(cnt) - 1 - sd) * w))
    info("chk W=%d PRBS%d: an error in the seed: %d positions not seen (%s); %d lock a wrong pattern, the count then %.2f to %.2f of the bits checked over 300 words; %d make the first %d bits zeros and the checker locks on the next %d words (%s)" % (
        w, order, len(unseen), "%d to %d" % (unseen[0], unseen[-1]) if unseen else "none", len(wrong), min(wrong), max(wrong), len(zero), order, sd, zero))


@test("chk.stuck_lines_W%d_PRBS%d")
def t_chk_stuck(w, order):
    # PL9 of the first round: a line stuck at zero gave err_count 0 and synced 1. Now: 300 words of zeros, synced
    # never rises; z words of zeros (z = 1 to 2*SEED+1) then the pattern from the generator's reset, it locks on the
    # first block of SEED words whose first ORDER bits are not all zeros (for z a multiple of SEED, at z+SEED and
    # right); 300 words of ones (ORDER ones are a state of the pattern), it locks at SEED and the count rises; the
    # pattern, then zeros from word 100, the count rises by the pattern's ones there. Every cycle held against
    # chk_rule, and each run against its plain statement.
    sd = seed_words(w, order)
    pat = prbs_bits(order, 400 * w)
    zs = list(range(1, 2 * sd + 2))
    runs = [{"words": [0] * 300}]
    labels = ["300 words of zeros"]
    for z in zs:
        runs.append({"words": [0] * z + words_of(pat[:300 * w], w)})
        labels.append("%d words of zeros, then the pattern" % z)
    runs.append({"words": [(1 << w) - 1] * 300})
    labels.append("300 words of ones")
    runs.append({"words": words_of(pat[:100 * w], w) + [0] * 200})
    labels.append("the pattern, then zeros from word 100")
    res = play_chk(w, order, runs)
    judge_rule(w, order, runs, res, labels)
    cnt, syn = res[0]
    need(not any(syn) and not any(cnt), "300 words of zeros: synced first at %d, count %d at the end" % (first1(syn), cnt[-1]))
    at = []
    for z, (cnt, syn) in zip(zs, res[1:]):
        at.append(first1(syn))
        if z % sd == 0:
            need(first1(syn) == z + sd and cnt[-1] == 0, "%d words of zeros then the pattern: synced first at %d, count %d (the README: at %d, 0)" % (z, first1(syn), cnt[-1], z + sd))
    cnt, syn = res[-2]
    need(first1(syn) == sd and cnt[-1] > 0, "300 words of ones: synced first at %d, count %d" % (first1(syn), cnt[-1]))
    ones_rate = cnt[-1] / ((len(cnt) - 1 - sd) * w)
    cnt, syn = res[-1]
    want = sum(pat[100 * w:299 * w])
    need(first1(syn) == sd and cnt[100] == 0 and cnt[-1] == want, "the pattern then zeros: synced first at %d, count %d at word 100 and %d at the end, the pattern's ones %d" % (first1(syn), cnt[100], cnt[-1], want))
    info("chk W=%d PRBS%d: zeros, synced never; zeros for %s words then the pattern, synced first at %s; ones, synced at %d, count %.2f of the bits checked; zeros after word 100, count %d" % (
        w, order, zs, at, sd, ones_rate, want))


@test("chk.slip_is_not_followed_W%d_PRBS%d")
def t_chk_slip(w, order):
    # stated behaviour: one extra bit in the line at word 200 is not followed; synced stays 1 and the count rises
    sd = seed_words(w, order)
    bits = prbs_bits(order, 400 * w)
    line = bits[:200 * w] + [0] + bits[200 * w:]
    words = words_of(line, w)
    run = {"words": words, "flips": [], "w": w, "order": order}
    (cnt, syn), = play_chk(w, order, [run])
    need(syn == [1 if t >= sd else 0 for t in range(len(syn))], "synced changed after the slip")
    need(cnt[200] == 0 and cnt[-1] > 50 * w, "count %d at the end after a slip at word 200 (before it %d)" % (cnt[-1], cnt[200]))
    need(cnt == sorted(cnt), "err_count fell")
    info("chk W=%d PRBS%d: after one extra bit at word 200, err_count is %d at word %d, %.2f of the %d bits checked from word 200; synced stays 1" % (
        w, order, cnt[-1], len(cnt) - 1, cnt[-1] / ((len(cnt) - 1 - 200) * w), (len(cnt) - 1 - 200) * w))


@test("sat.counter_saturates_at_2_32_minus_1")
def t_sat():
    if T.net:
        raise Skip("not run on the netlist: the test sets the counter by its hierarchical name, which the netlist does not keep")
    lines = T.sim("t_sat.v", "t_sat", {}, [], [])
    rows = {int(r[1]): int(r[2]) for r in split(lines, "Z")}
    # the counter is set by a blocking assignment in the sample of cycle 20, so the sample shows it at once; 5 bits
    # are flipped at cycle 30 (seen at 31), 10 at 40 (seen at 41: exactly 2^32-1), 10 at 50 (over the top)
    need(rows[19] == 0, "count before the set: %d" % rows[19])
    need(rows[20] == 0xFFFFFFF0 and rows[21] == 0xFFFFFFF0, "at and after the set: %d, %d" % (rows[20], rows[21]))
    need(rows[30] == 0xFFFFFFF0, "before the first errors: %d" % rows[30])
    need(rows[31] == 0xFFFFFFF5, "after 5 errors: %d" % rows[31])
    need(rows[41] == 0xFFFFFFFF, "after 10 more errors (exactly to the top) the count is %d" % rows[41])
    need(all(rows[t] == 0xFFFFFFFF for t in range(41, 60)), "after 10 errors more over the top the count is not held at 4294967295 (cycle 51: %d)" % rows[51])


# ---------------------------------------------------------------------------------------------------------------
@report("cells.yosys_size_%s")
def t_cells(cfg):
    # a report: the size of the netlist Yosys writes, printed; no size is held
    top, params = cfg
    path = T.netlist(top, params)
    txt = open(path).read()
    n = len(re.findall(r"^\s*\\\$_[A-Z0-9_]+_\s", txt, re.M))
    ff = len(re.findall(r"^\s*\\\$_[A-Z]*DFF[A-Z0-9_]*_\s", txt, re.M))
    info("cells %s %s: %d cells (%d of them flip-flops)" % (top, " ".join("%s=%d" % kv for kv in sorted(params.items())), n, ff))


def main():
    global T
    ap = argparse.ArgumentParser()
    ap.add_argument("--rtl", default=os.path.join(ROOT, "rtl"))
    ap.add_argument("--net", action="store_true")
    ap.add_argument("--only", default="")
    ap.add_argument("--work", default="")
    a = ap.parse_args()
    work = a.work or tempfile.mkdtemp(prefix="pd_tests_")
    os.makedirs(work, exist_ok=True)
    T = Tools(os.path.abspath(a.rtl), a.net, work)
    known = {"ref", "codec", "stream", "align", "gen", "chk", "sat", "cells"}
    groups = set(g for g in a.only.split(",") if g) or set(known)
    if groups - known:
        print("unknown group(s): %s (the groups: %s)" % (", ".join(sorted(groups - known)), ", ".join(sorted(known))), flush=True)
        return 2
    t0 = time.time()
    print("tests of parcel D on %s, sources %s, %s, %s" % (time.strftime("%Y-%m-%d %H:%M:%S %z"), T.rtl, "the netlist Yosys writes" if a.net else "the source", ", ".join(sorted(groups))), flush=True)
    print("load average %s" % " ".join("%.2f" % x for x in os.getloadavg()), flush=True)
    if "ref" in groups:
        t_ref(); t_ref_prbs(); r_literals()
    if "codec" in groups:
        t_enc(); t_dec(); t_dec_rdn(); t_enc_kerr()
    if "stream" in groups:
        t_stream()
    if "align" in groups:
        for w in (10, 20, 40):
            t_align_k285(w); t_align_k281(w); t_align_none(w); t_align_k287(w); t_align_slip(w); t_align_reset(w)
        for (w, tag), v in sorted(LOCK_STATS.items()):
            info("align W=%d %s: (cycles from the comma's word to aligned, lag of the first window in words) seen: %s" % (w, tag, sorted(v)))
    if "gen" in groups:
        for w in (10, 20, 40):
            for order in (7, 31):
                t_gen(w, order)
    if "chk" in groups:
        for w in (10, 20, 40):
            for order in (7, 31):
                for name in ("clean", "mid_pattern_start", "single", "burst", "spacing", "random"):
                    t_chk(name, w, order)
                t_chk_reset(w, order)
                t_chk_seed(w, order)
                t_chk_stuck(w, order)
                t_chk_slip(w, order)
    if "sat" in groups:
        t_sat()
    if "cells" in groups and a.net:
        for cfg in ([("enc8b10b", {}), ("dec8b10b", {})] + [("comma_align", {"W": w}) for w in (10, 20, 40)]
                    + [(m, {"W": w, "ORDER": o}) for m in ("prbs_gen", "prbs_chk") for w in (10, 20, 40) for o in (7, 31)]):
            t_cells(cfg)
    npass = sum(1 for s, _ in RESULTS if s == "PASS")
    nfail = sum(1 for s, _ in RESULTS if s == "FAIL")
    nerr = sum(1 for s, _ in RESULTS if s == "ERROR")
    nskip = sum(1 for s, _ in RESULTS if s == "SKIP")
    print("%d passed, %d failed, %d errors, %d not run in this mode (SKIP) in %d s; %d reports printed (INFO, no test)" % (
        npass, nfail, nerr, nskip, time.time() - t0, len(REPORTS)), flush=True)
    print("TESTS: " + ("ALL PASSED" if nfail == 0 and nerr == 0 else "NOT PASSED") + (" (%d not run in this mode)" % nskip if nskip else ""), flush=True)
    if not a.work:
        shutil.rmtree(work, ignore_errors=True)
    return 0 if nfail == 0 and nerr == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
