"""Gate D's pure parts: the stimulus the gate makes, and the functions that judge what a simulation printed.

Nothing here runs a simulator, so the tests of the gate can call it directly with made-up results. The table and the
independent construction are in table8b10b.py; every figure is read from authority.json or from the table.

Conventions (authority.json, interface_fixed_by_this_gate): a stream is a string of "0" and "1" in time order, so
character i is the i-th bit sent. A word of W bits sends its bit 0 first, so word t of a stream is the integer whose
bit j is character t*W+j. Running disparity 0 is RD-, 1 is RD+.
"""
import re
import json
import os
import subprocess

import table8b10b as T

MASK64 = (1 << 64) - 1


class Rng:
    """splitmix64: the gate's stimulus must not change with the Python version, so it does not use random."""

    def __init__(self, seed):
        self.s = seed & MASK64

    def next(self):
        self.s = (self.s + 0x9E3779B97F4A7C15) & MASK64
        z = self.s
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK64
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK64
        return z ^ (z >> 31)

    def below(self, n):
        return self.next() % n


def hexw(v, width):
    return "%0*x" % ((width + 3) // 4, v)


def to_i(tok, base=10):
    """An integer from a simulator's printout, or None if it holds x or z."""
    try:
        return int(tok, base)
    except (ValueError, TypeError):
        return None


# ---- symbols and streams ------------------------------------------------------------------------------------------
def control_syms(table):
    return [(r["k"], r["byte"]) for r in table.rows if r["k"] == 1]


def random_symbols(rng, table, n, ctl_one_in, exclude=()):
    ctl = [s for s in control_syms(table) if s not in exclude]
    out = []
    for _ in range(n):
        if rng.below(ctl_one_in) == 0:
            out.append(ctl[rng.below(len(ctl))])
        else:
            out.append((0, rng.below(256)))
    return out


def encode_symbols(table, syms, rd=0):
    """Returns (list of 10-bit code words, running disparity at the end)."""
    words = []
    for k, b in syms:
        w, rd = table.encode(k, b, rd)
        words.append(w)
    return words, rd


def word_string(w10):
    return "".join("1" if (w10 >> i) & 1 else "0" for i in range(10))


def stream_of(words10):
    return "".join(word_string(w) for w in words10)


def window(stream, s, width):
    """The word of `width` bits that starts at bit s of the stream."""
    return int(stream[s:s + width][::-1], 2)


def pack_words(stream, width):
    """Whole words of the stream; a final part word is dropped."""
    return [window(stream, s, width) for s in range(0, len(stream) - width + 1, width)]


def symbols_word(syms, width):
    """The stimulus word for a chain of width/10 symbols: symbol j at bits 9j+8:9j as {k, byte}."""
    v = 0
    for j, (k, b) in enumerate(syms):
        v |= ((k << 8) | b) << (9 * j)
    return v


def code_word_of(words10):
    v = 0
    for j, w in enumerate(words10):
        v |= w << (10 * j)
    return v


# ---- the table's bounds, held against a stream -------------------------------------------------------------------
def stream_stats(stream):
    """Longest run of equal bits, the largest |running digital sum| from a start of -1, and the sum at each 10th bit."""
    best = cur = 0
    prev = ""
    s = -1
    peak = 0
    at_word = []
    for i, ch in enumerate(stream):
        cur = cur + 1 if ch == prev else 1
        prev = ch
        best = max(best, cur)
        s += 1 if ch == "1" else -1
        peak = max(peak, abs(s))
        if i % 10 == 9:
            at_word.append(s)
    return best, peak, at_word


def judge_line_stream(stream, max_run, max_sum):
    """Failures of the three properties of a stream of code words; [] if it has none."""
    run, peak, at_word = stream_stats(stream)
    bad = []
    if run > max_run:
        bad.append("a run of %d equal bits (the table's longest is %d)" % (run, max_run))
    if peak > max_sum:
        bad.append("the running digital sum reaches %d (the table's largest is %d)" % (peak, max_sum))
    off = [i for i, v in enumerate(at_word) if v not in (-1, 1)]
    if off:
        bad.append("the running disparity after code word %d is %d, not -1 or +1" % (off[0], at_word[off[0]]))
    return bad, run, peak


# ---- streams for the coding checks --------------------------------------------------------------------------------
def make_chain_stimulus(table, rng, nsym, ctl_one_in, width):
    """Symbols for a chain of width/10: returns (syms, stim words, expected line words, expected rd at the end)."""
    n = width // 10
    nsym = (nsym // n) * n
    syms = random_symbols(rng, table, nsym, ctl_one_in)
    return syms, *chain_words(table, syms, width)


def chain_words(table, syms, width, rd=0):
    n = width // 10
    codes, rd_end = encode_symbols(table, syms, rd)
    stim = [symbols_word(syms[i:i + n], width) for i in range(0, len(syms), n)]
    line = [code_word_of(codes[i:i + n]) for i in range(0, len(syms), n)]
    return stim, line, rd_end


def judge_chain(samples, syms, stim, line, width, ncycles):
    """samples: {'C': {t: (line, kerr, rd)}, 'A': {t: (sym, ce, de)}, 'B': {...}}, ints or None.
    Returns {'S1': [...], 'S2': [...], 'S3': [...]} lists of failures for the encoder, the decoder fed the expected
    line words, and the decoder fed the encoder's own output."""
    n = width // 10
    out = {"S1": [], "S2": [], "S3": []}
    for t in range(ncycles):
        c = samples["C"].get(t)
        if c is None:
            out["S1"].append("no line for cycle %d" % t)
            break
        got, kerr, _ = c
        if got != line[t] or kerr != 0:
            out["S1"].append("cycle %d: the encoder gave %s (k_err %s), the table gives %s" %
                             (t, "x" if got is None else hexw(got, width), kerr, hexw(line[t], width)))
        for key, name in (("A", "S2"), ("B", "S3")):
            a = samples[key].get(t)
            if a is None:
                out[name].append("no output for cycle %d" % t)
                break
            sym, ce, de = a
            if sym != stim[t] or ce != 0 or de != 0:
                out[name].append("cycle %d: the decoder gave symbols %s with code_err %s disp_err %s, the stream holds %s"
                                 % (t, "x" if sym is None else hexw(sym, 9 * n), ce, de, hexw(stim[t], 9 * n)))
    return out


class SimFail(Exception):
    """A simulation that could not give a result (did not compile, did not finish, printed what it must not)."""


class OutputError(SimFail):
    pass


def parse_prefixed(text, letter, ncols, expect=None, nkey=1):
    """The lines of a simulation's output that start with `letter` and a space, as token lists of length ncols.
    The parcel's modules run in the same simulation and could print a line like the testbench's, so this fails, by
    name, on a line of the wrong shape, on a second line for the same index (the first `nkey` tokens after the letter),
    and, if `expect` is given, on a count of lines that is not the count the testbench must print."""
    rows = []
    seen = {}
    pre = letter + " "
    for ln in text.splitlines():
        if ln.startswith(pre):
            tok = ln.split()
            if len(tok) != ncols:
                raise OutputError("a '%s' line of the output has %d fields, not %d: %r" % (letter, len(tok), ncols, ln[:60]))
            key = tuple(tok[1:1 + nkey])
            if key in seen:
                raise OutputError("two '%s' lines for the index %s (a module of the parcel printed a line like the testbench's?): %r and %r" % (letter, " ".join(key), seen[key][:50], ln[:50]))
            seen[key] = ln
            rows.append(tok)
    if expect is not None and len(rows) != expect:
        raise OutputError("%d '%s' lines in the output, the testbench must print %d" % (len(rows), letter, expect))
    return rows


# ---- L3: the parcel's source and the netlist Yosys wrote, simulated side by side ------------------------------------
L3_LETTERS = "CABEDGKQ"     # the letters the gate's testbenches and monitors begin a line with


def l3_lines(text):
    """The lines of a simulation's output that the testbenches and the L3 monitors print, grouped by their letter, in
    the order printed (one process prints each letter, so its order is the order of the cycles)."""
    groups = {}
    for ln in text.splitlines():
        if len(ln) > 2 and ln[1] == " " and ln[0] in L3_LETTERS:
            groups.setdefault(ln[0], []).append(ln)
    return groups


_UNKNOWN = re.compile(r"[xXzZ]")


def compare_runs(src, net, tag, names):
    """L3 on one simulation: src and net are the outputs of the same testbench, with the same vectors, on the parcel's
    source and on the netlist Yosys wrote for it. Returns the failures: for each letter, the first line where the two
    differ (a missing line is a difference), naming the module (names[letter]), the run (tag), the line's index (the
    cycle, or the input of a sweep) and the two lines; and any line, in either, with an unknown value (x or z), which is a
    failure even where the two agree."""
    out = []
    a, b = l3_lines(src), l3_lines(net)
    if not a and not b:
        return ["%s: neither run printed a line the testbench prints" % tag]
    for letter in sorted(set(a) | set(b)):
        la, lb = a.get(letter, []), b.get(letter, [])
        what = "%s (%s)" % (tag, names.get(letter, "the testbench"))
        for i in range(max(len(la), len(lb))):
            x = la[i] if i < len(la) else None
            y = lb[i] if i < len(lb) else None
            if x != y:
                at = " ".join((x or y).split()[:2])
                out.append("%s: the source and the netlist differ first at '%s': the source gave %s, the netlist %s" % (
                    what, at, repr(x[:70]) if x else "no line", repr(y[:70]) if y else "no line"))
                break
        for side, lines in (("source", la), ("netlist", lb)):
            for ln in lines:
                if _UNKNOWN.search(ln[1:]):
                    out.append("%s: an unknown value (x or z) in the %s's run at '%s': %r" % (what, side, " ".join(ln.split()[:2]), ln[:70]))
                    break
    return out


def netlist_with_parameters(text, top, params):
    """The netlist Yosys wrote for one configuration of a module has no parameters left; the testbench still passes them
    (#(.W(W))), which Icarus refuses for a module that does not declare them. The parameters of the configuration are
    declared, with the values the netlist was made for, after the module's header."""
    m = re.search(r"^module %s\s*\([^;]*\);[ \t]*\n" % re.escape(top), text, flags=re.M)
    if not m:
        raise ValueError("no module %s in the netlist" % top)
    decl = "".join("  parameter %s = %d;\n" % kv for kv in sorted(params.items()))
    return text[:m.end()] + decl + text[m.end():]


def yosys_proves(yosys, path, top, signal, value):
    """Whether Yosys proves that a signal of a design always has a value: (bool, output). The gate's tests use it to
    measure what Yosys reads. sat -prove exits 0 whether or not the proof holds (the verifier WD4's finding 7); -verify
    makes a proof that fails an error."""
    r = subprocess.run([yosys, "-p", "read_verilog %s; hierarchy -top %s; proc; opt; sat -prove %s %d -verify" % (path, top, signal, value)],
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return r.returncode == 0, r.stdout.decode("utf-8", "replace")


# ---- the source rules of N1, on the file's bytes as they are -------------------------------------------------------
_NAME = "A-Za-z0-9_$"
_NAMECH = frozenset("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_$")
_STUB_STRING = re.compile(r'(\$readmem[bh]\s*\(\s*)"(?:[A-Za-z0-9_.-]|/(?![/*]))*"')


def strip_comments(text):
    """Comments removed by reading the text left to right, as a compiler does: a // or /* that comes first wins.
    Strings cannot reach here (N1 refuses every double quote, bar the table path of a stub), so none is read."""
    out = []
    i, n = 0, len(text)
    while i < n:
        two = text[i:i + 2]
        if two == "//":
            j = text.find("\n", i)
            i = n if j < 0 else j
            out.append(" ")
        elif two == "/*":
            j = text.find("*/", i + 2)
            i = n if j < 0 else j + 2
            out.append(" ")
        else:
            out.append(text[i])
            i += 1
    return "".join(out)


def _line(text, pos):
    return text.count("\n", 0, pos) + 1


def comments(text):
    """The comments of the text as (start, body), read left to right as strip_comments reads them."""
    out = []
    i, n = 0, len(text)
    while i < n:
        two = text[i:i + 2]
        if two == "//":
            j = text.find("\n", i)
            j = n if j < 0 else j
            out.append((i, text[i + 2:j]))
            i = j
        elif two == "/*":
            j = text.find("*/", i + 2)
            out.append((i, text[i + 2:n if j < 0 else j]))
            i = n if j < 0 else j + 2
        else:
            i += 1
    return out


# Where Yosys 0.71 reads less than, or other than, what Icarus runs (tests/tool_differences.py, controls/tool_differences.txt):
# an attribute (keep_hierarchy, blackbox, whitebox, nolatches, full_case: Icarus ignores them all), and a comment whose
# first word is synopsys or synthesis (Yosys's legacy hot comments: translate_off drops code, full_case drops a latch).
_ATTRIBUTE = re.compile(r"\(\*(?!\s*\))")              # (* that is not the (*) of a sensitivity list
# Any white space before the word, a newline included: Yosys skips it there (WD4 finding 4; tests/tool_differences.py,
# round 7). Rule 1 refuses the white-space bytes other than space, tab and newline in any case; this rule takes them too.
_HOT_COMMENT = re.compile(r"[ \t\n\r\v\f]*(synopsys|synthesis)(?![A-Za-z0-9_])", re.I)


def attribute_and_hot_comment_findings(body, code):
    """N1's rules on what the two tools read differently: no attribute in the code, and no comment whose first word is
    synopsys or synthesis (in any case: Yosys reads only the lower-case word, the rule refuses more)."""
    finds = []
    for m in _ATTRIBUTE.finditer(code):
        finds.append("line %d: an attribute, (* (none is allowed: Yosys acts on attributes such as keep_hierarchy, blackbox, whitebox, nolatches and full_case, Icarus ignores them)" % _line(code, m.start()))
    for p, c in comments(body):
        m = _HOT_COMMENT.match(c)
        if m:
            finds.append("line %d: a comment whose first word is %s (Yosys reads such a comment as a command, translate_off or full_case, Icarus does not)" % (_line(body, p), m.group(1)))
    return finds


# ---- combinational always blocks: what the simulator holds and the synthesis does not --------------------------------
_TOKEN = re.compile(r"""\s*(?:
      (?P<num>(?:\d[\d_]*)?\s*'[sS]?[bBoOdDhH]\s*[0-9a-fA-FxXzZ?_]+|\d[\d_]*(?:\.\d[\d_]*)?(?:[eE][+-]?\d[\d_]*)?)
    | (?P<id>[A-Za-z_][A-Za-z0-9_$]*|\$[A-Za-z0-9_$]+)
    | (?P<op>===|!==|<<<|>>>|<=|>=|==|!=|&&|\|\||<<|>>|\+:|-:|\*\*|~&|~\||~\^|\^~|[^\s])
    )""", re.X)
_KEYWORDS = frozenset("""always and assign automatic begin buf case casex casez default defparam disable edge else end
endcase endfunction endgenerate endmodule endtask for force forever fork function generate genvar if initial inout input
integer join localparam macromodule module negedge or output parameter posedge real reg release repeat signed task time
tri unsigned while wire""".split())


def _tokens(code):
    out = []
    pos = 0
    n = len(code)
    while pos < n:
        m = _TOKEN.match(code, pos)
        if not m or m.end() == pos:
            break
        kind = "num" if m.group("num") else "id" if m.group("id") else "op"
        out.append((kind, m.group(kind), _line(code, m.start(kind))))
        pos = m.end()
    return out


class _Block(object):
    """One statement of an always block, read for what it reads and writes, in order."""

    def __init__(self, toks, i, names_not_signals):
        self.t, self.i, self.skip = toks, i, names_not_signals
        self.events = []        # ("r" or "w", name, line) in the order of the text
        self.calls_task = False # a task's arguments may be written: the block is not reported (round 7, WD4 honest07)

    def peek(self, k=0):
        j = self.i + k
        return self.t[j] if j < len(self.t) else ("eof", "", 0)

    def take(self):
        tok = self.peek()
        self.i += 1
        return tok

    def expr_until(self, stops):
        """Read an expression up to one of stops at depth 0 (not taken); its names are reads."""
        depth = 0
        while True:
            kind, v, ln = self.peek()
            if kind == "eof":
                return
            if depth == 0 and kind == "op" and v in stops:
                return
            if kind == "id" and v in stops and depth == 0:
                return
            self.take()
            if kind == "op" and v in "([{":
                depth += 1
            elif kind == "op" and v in ")]}":
                depth -= 1
            elif kind == "id" and v not in _KEYWORDS and not v.startswith("$") and v not in self.skip:
                if self.peek()[1] == "(" and self.peek()[0] == "op":
                    continue                    # a function's name
                self.events.append(("r", v, ln))

    def lvalue(self):
        """The target of an assignment: its name is written, its indices are read."""
        kind, v, ln = self.peek()
        if v == "{":
            self.take()
            while self.peek()[1] not in ("}", "") :
                self.lvalue()
                if self.peek()[1] == ",":
                    self.take()
            self.take()
            return
        self.take()
        name = v
        reads_from = len(self.events)
        while self.peek()[1] == "[":
            self.take()
            self.expr_until(("]",))
            self.take()
        if kind == "id":
            self.events.insert(reads_from, ("w_pending", name, ln))

    def statement(self):
        kind, v, ln = self.peek()
        if kind == "eof":
            return
        if v == "begin":
            self.take()
            if self.peek()[1] == ":":
                self.take(); self.take()
            while self.peek()[1] not in ("end", ""):
                self.statement()
            self.take()
        elif v == "if":
            self.take(); self.take()                        # if (
            self.expr_until((")",)); self.take()
            self.statement()
            if self.peek()[1] == "else":
                self.take()
                self.statement()
        elif v in ("case", "casez", "casex"):
            self.take(); self.take()
            self.expr_until((")",)); self.take()
            while self.peek()[1] not in ("endcase", ""):
                if self.peek()[1] == "default":
                    self.take()
                    if self.peek()[1] == ":":
                        self.take()
                else:
                    while True:
                        self.expr_until((":", ","))
                        if self.take()[1] == ":":
                            break
                self.statement()
            self.take()
        elif v in ("for",):
            self.take(); self.take()
            self.assignment(";"); self.take()
            self.expr_until((";",)); self.take()
            self.assignment(")"); self.take()
            self.statement()
        elif v in ("while", "repeat"):
            self.take(); self.take()
            self.expr_until((")",)); self.take()
            self.statement()
        elif v == ";":
            self.take()
        elif v in ("reg", "integer", "real", "realtime", "time", "wire", "signed"):
            # a declaration in a named block is neither a read nor a write (round 7, WD4 honest00 and honest01)
            while self.peek()[1] not in (";", ""):
                self.take()
            self.take()
        else:
            self.assignment(";")
            if self.peek()[1] == ";":
                self.take()

    def assignment(self, end):
        start = len(self.events)
        self.lvalue()
        if self.peek()[1] in ("=", "<="):
            self.take()
        elif end == ";":
            self.calls_task = True              # name(...); or name; is a task's call
        self.expr_until((end,))
        # the write happens after the right-hand side is read
        pend = [e for e in self.events[start:] if e[0] == "w_pending"]
        self.events[start:] = [e for e in self.events[start:] if e[0] != "w_pending"] + [("w", e[1], e[2]) for e in pend]


def combinational_findings(code):
    """N1's notes (round 7: a report with no line, brief-GD7 point 2; rule 9 in round 6) on the always blocks that are not
    clocked (always @*, @(*), or @(list) with no posedge or negedge), where Icarus may hold state the synthesis does not
    have: an explicit list that does not name a signal the block reads and does not write; and a variable the block reads,
    in the order of the text, before it first writes it. The notes follow the text, not the order of execution, and do
    not look into functions; a block that calls a task is not read (a task may write its arguments). L3 judges what the
    netlist does; these notes only point the verifier at a block."""
    toks = _tokens(code)
    finds = []
    starts = [j for j, t in enumerate(toks) if t[1] in ("module", "macromodule")] or [0]
    bounds = list(zip(starts, starts[1:] + [len(toks)]))
    for a, b in bounds:                         # the names that are not signals are a module's own (WD4 finding 3)
        finds += _combinational_in(toks[:b], a)
    return finds


def _combinational_in(toks, first):
    names = [v for k, v, _ in toks]
    skip = set()
    for j, (k, v, _) in enumerate(toks):          # parameters, localparams, genvars and functions are not signals
        if j < first:
            continue
        if v in ("parameter", "localparam", "genvar"):
            q = j + 1
            while q < len(toks) and toks[q][1] not in (";", ")"):
                if toks[q][0] == "id" and toks[q][1] not in _KEYWORDS and (q + 1 < len(toks) and toks[q + 1][1] in ("=", ",", ";", ")")):
                    if toks[q + 1][1] == "=" or v == "genvar":
                        skip.add(toks[q][1])
                if toks[q][1] == "=":
                    depth = 0
                    q += 1
                    while q < len(toks) and not (depth == 0 and toks[q][1] in (",", ";", ")")):
                        depth += toks[q][1] in "([{" and toks[q][0] == "op"
                        depth -= toks[q][1] in ")]}" and toks[q][0] == "op"
                        q += 1
                    continue
                q += 1
        if v == "function":
            q = j + 1
            while q < len(toks) and (toks[q][1] in _KEYWORDS or toks[q][1] == "[" or toks[q][0] == "num" or toks[q][1] in (":", "]", "-", "+")):
                q += 1
            if q < len(toks):
                skip.add(toks[q][1])
    finds = []
    j = first
    while j < len(toks):
        if names[j] != "always" or j + 1 >= len(toks) or names[j + 1] != "@":
            j += 1
            continue
        line = toks[j][2]
        q = j + 2
        listed = None
        if names[q] == "*":
            q += 1
        elif names[q] == "(":
            depth, r = 0, q
            while r < len(toks):
                depth += names[r] == "("
                depth -= names[r] == ")"
                r += 1
                if depth == 0:
                    break
            inner = names[q + 1:r - 1]
            if inner in (["*"],):
                listed = None
            elif "posedge" in inner or "negedge" in inner:
                j = r
                continue
            else:
                listed = set(v for v in inner if re.match(r"[A-Za-z_]", v) and v not in _KEYWORDS)
            q = r
        else:
            j += 1
            continue
        b = _Block(toks, q, skip)
        try:
            b.statement()
        except IndexError:
            pass
        if b.calls_task:
            j = max(b.i, j + 1)
            continue
        written = set(e[1] for e in b.events if e[0] == "w")
        seen_w = set()
        early = []
        for e in b.events:
            if e[0] == "w":
                seen_w.add(e[1])
            elif e[1] in written and e[1] not in seen_w and e[1] not in early:
                early.append(e[1])
        if early:
            finds.append("line %d: a combinational always block reads %s, in the order of the text, before it writes %s (where that is also the order of execution the simulator holds the old value and the synthesis does not)" % (
                line, ", ".join(early[:4]), "it" if len(early) == 1 else "them"))
        if listed is not None:
            missing = []
            for e in b.events:
                if e[0] == "r" and e[1] not in written and e[1] not in listed and e[1] not in missing:
                    missing.append(e[1])
            if missing:
                finds.append("line %d: the sensitivity list leaves out %s, which the block reads (the simulator holds the output until a listed signal changes, the synthesis does not)" % (
                    line, ", ".join(missing[:4])))
        j = max(b.i, j + 1)
    return finds


def scan_source_bytes(data, stub, allowed_names):
    """The rules of N1 on one file's bytes, comments and all, so that no difference between a scan's reading of comments
    and the compiler's can matter. Returns (findings, text) where text is the file with comments removed and a stub's
    table path taken out, for the other checks. Rules: only printable ASCII, tab and newline; every `$` begins one of
    allowed_names, is not inside a name, and is followed by a character that is not part of a name; no double quote (a stub's $readmemb or
    $readmemh path excepted); every backtick begins `timescale or `default_nettype; and, in the code, a dot appears
    only in a named port connection or inside a number."""
    finds = []
    bad = [i for i, b in enumerate(data) if not (b in (9, 10) or 32 <= b <= 126)]
    if bad:
        raw = data[:bad[0]]
        finds.append("a byte 0x%02x on line %d (only printable ASCII, tab and newline are allowed)" % (data[bad[0]], raw.count(b"\n") + 1))
        data = bytes(b if (b in (9, 10) or 32 <= b <= 126) else 63 for b in data)
    text = data.decode("ascii")
    ok_dollar = re.compile("(?:%s)(?![%s])" % ("|".join(re.escape(a) for a in sorted(allowed_names)), _NAME))
    for m in re.finditer(r"\$", text):
        p = m.start()
        if not ok_dollar.match(text, p) or (p > 0 and text[p - 1] in _NAMECH):
            name = re.match(r"\$[%s]*" % _NAME, text[p:]).group()
            finds.append("line %d: %s (a $ may begin only %s, and not inside a name)" % (_line(text, p), name, ", ".join(sorted(allowed_names))))
    body = text
    if stub:
        body = _STUB_STRING.sub(lambda m: m.group(1) + "0", text)
    for m in re.finditer(r'"', body):
        finds.append("line %d: a double quote (none is allowed)" % _line(body, m.start()))
    for m in re.finditer(r"\\", body):
        finds.append("line %d: a backslash, which begins an escaped identifier (none is allowed: a compiler reads a name up to the next white space, a comment stripper does not)" % _line(body, m.start()))
    for m in re.finditer(r"`", body):
        if not re.match(r"`(?:timescale|default_nettype)(?![%s])" % _NAME, body[m.start():]):
            finds.append("line %d: a backtick that does not begin `timescale or `default_nettype: %s" % (_line(body, m.start()), body[m.start():m.start() + 12].split("\n")[0]))
    code = strip_comments(body)
    for m in re.finditer(r"\.", code):
        p = m.start()
        before = code[:p].rstrip()
        port = bool(re.match(r"\.\s*[A-Za-z_][A-Za-z0-9_$]*\s*\(", code[p:])) and before[-1:] in ("(", ",")
        k = p
        while k > 0 and code[k - 1] in "0123456789_":
            k -= 1
        number = k < p and code[p - 1].isdigit() and code[p + 1:p + 2].isdigit() and not (k > 0 and (code[k - 1] in _NAMECH or code[k - 1] == "'"))
        if not (port or number):
            finds.append("line %d: a dot that is not in a named port connection or a number: %s" % (_line(code, p), code[max(0, p - 10):p + 12].replace("\n", " ").strip()))
    finds += attribute_and_hot_comment_findings(body, code)
    return finds, code


# ---- the encoder and decoder sweeps --------------------------------------------------------------------------------
def judge_encoder(rows, table, names):
    """rows: lines 'E rd k byte code rd_next k_err' as token lists. Returns (E1 failures, E2 failures, counts)."""
    e1, e2 = [], []
    seen = set()
    n_valid = n_invalid = 0
    for tok in rows:
        rd, k, b, code, rdn, kerr = (to_i(x) for x in tok[1:7])
        if None in (rd, k, b):
            continue
        seen.add((rd, k, b))
        if (k, b) in table.by_sym:
            n_valid += 1
            want, wrdn = table.encode(k, b, rd)
            if code != want or rdn != wrdn:
                e1.append("%s at RD%s: code %s next disparity %s, table %s and %s" % (
                    names(k, b), "-+"[rd], "x" if code is None else word_string(code), rdn, word_string(want), wrdn))
            if kerr != 0:
                e2.append("%s at RD%s was flagged as an invalid control symbol" % (names(k, b), "-+"[rd]))
        else:
            n_invalid += 1
            if kerr != 1:
                e2.append("K%d.%d (byte %d) at RD%s is not a control symbol and was not flagged" % (b & 31, b >> 5, b, "-+"[rd]))
    if len(seen) != 1024:
        e1.append("the sweep gave %d of 1024 inputs" % len(seen))
    return e1, e2, (n_valid, n_invalid)


def judge_decoder(rows, table):
    """rows: lines 'D rd word data k code_err disp_err rd_next'. Returns dict D1..D4 -> (failures, count)."""
    res = {"D1": ([], 0), "D2": ([], 0), "D3": ([], 0), "D4": ([], 0)}
    seen = set()
    for tok in rows:
        rd, w, data, k, ce, de, rdn = (to_i(x) for x in tok[1:8])
        if rd is None or w is None:
            continue
        seen.add((rd, w))
        kind, ek, eb, ern = table.decode(w, rd)
        tag = "RD%s %s" % ("-+"[rd], word_string(w))
        if kind == "ok":
            f, c = res["D1"]
            res["D1"] = (f, c + 1)
            if (data, k, ce, de) != (eb, ek, 0, 0):
                f.append("%s: data %s k %s code_err %s disp_err %s, table %d %d 0 0" % (tag, data, k, ce, de, eb, ek))
            f4, c4 = res["D4"]
            res["D4"] = (f4, c4 + 1)
            if rdn != ern:
                f4.append("%s: next disparity %s, table %d" % (tag, rdn, ern))
        elif kind == "code":
            f, c = res["D2"]
            res["D2"] = (f, c + 1)
            if (ce, de) != (1, 0):
                f.append("%s is in neither column: code_err %s disp_err %s, must be 1 and 0" % (tag, ce, de))
        else:
            f, c = res["D3"]
            res["D3"] = (f, c + 1)
            if (data, k, ce, de) != (eb, ek, 0, 1):
                f.append("%s is valid at the other disparity only: data %s k %s code_err %s disp_err %s, table %d %d 0 1"
                         % (tag, data, k, ce, de, eb, ek))
    if len(seen) != 2048:
        res["D1"][0].append("the sweep gave %d of 2048 inputs" % len(seen))
    return res


# ---- alignment -----------------------------------------------------------------------------------------------------
COMMAS = ("0011111", "1100000")


def commas_in(stream):
    return [p for p in range(len(stream) - 6) if stream[p:p + 7] in COMMAS]


def make_align_run(table, rng, kind, width, drop, extra, total_bits, auth_align, ctl_one_in):
    """One run of the alignment check. kind: 'K28.5', 'K28.1' or 'data'. The stream is the code words with the first
    `drop` bits cut off, so the grid of code words lies at every offset; `extra` more symbols are put before the first
    comma. Returns dict(stream, c, words) with c the first bit of the first comma (None for 'data'); raises if a
    comma appears anywhere but at the start of a code word."""
    avoid = [(1, 0x1C | (1 << 5)), (1, 0x1C | (5 << 5)), (1, 0x1C | (7 << 5))]  # K28.1, K28.5, K28.7
    comma = None if kind == "data" else (1, 0x1C | ((5 if kind == "K28.5" else 1) << 5))
    for _ in range(50):
        syms = []
        m = (drop + 9) // 10 + extra if comma else 0
        syms += random_symbols(rng, table, m, ctl_one_in, exclude=avoid)
        while len(syms) * 10 < drop + total_bits + 10:
            if comma:
                syms.append(comma)
                gap = auth_align["gap_symbols_min"] + rng.below(auth_align["gap_symbols_max"] - auth_align["gap_symbols_min"] + 1)
            else:
                gap = 20
            syms += random_symbols(rng, table, gap, ctl_one_in, exclude=avoid)
        words, _ = encode_symbols(table, syms)
        stream = stream_of(words)[drop:drop + total_bits]
        found = commas_in(stream)
        if comma is None:
            if found:
                continue
            return {"stream": stream, "c": None, "words": pack_words(stream, width)}
        if found and all((p - found[0]) % 10 == 0 for p in found):
            return {"stream": stream, "c": found[0], "words": pack_words(stream, width)}
    raise RuntimeError("could not make a stream whose only commas are aligned (kind %s, drop %d)" % (kind, drop))


def judge_align(run, samples, width, lock_words):
    """samples: list over cycles of (aligned, dout) as ints or None. Returns a list of failures ([] if the run is right)."""
    stream = run["stream"]
    c = run["c"]
    n = len(samples)
    for t, (a, d) in enumerate(samples):
        if a not in (0, 1):
            return ["aligned is not 0 or 1 at cycle %d" % t]
    if c is None:
        on = [t for t, (a, _) in enumerate(samples) if a == 1]
        if on:
            return ["aligned went to 1 at cycle %d on a stream with no comma in it" % on[0]]
        return []
    tc = (c + 6) // width
    on = [t for t, (a, _) in enumerate(samples) if a == 1]
    if not on:
        return ["never aligned (the first comma starts at bit %d, in word %d)" % (c, c // width)]
    first = on[0]
    if first < tc:
        return ["aligned at cycle %d, before the last bit of the first comma has arrived (word %d)" % (first, tc)]
    if first > tc + lock_words:
        return ["aligned at cycle %d, %d words after the first comma's last bit (the line is %d)" % (first, first - tc, lock_words)]
    drop = [t for t in range(first, n) if samples[t][0] != 1]
    if drop:
        return ["aligned fell to 0 at cycle %d after it was 1 at cycle %d" % (drop[0], first)]
    if any(d is None for _, d in samples[first:]):
        return ["dout holds x while aligned"]
    first_word = samples[first][1]
    nwin = n - first
    for s in range(c % 10, len(stream) - width + 1, 10):
        if window(stream, s, width) != first_word:
            continue
        if s + nwin * width > len(stream):
            continue
        if all(window(stream, s + (t - first) * width, width) == samples[t][1] for t in range(first, n)):
            return []
    return ["the words out are not consecutive windows of the stream that start on the comma's code word grid "
            "(bit %d mod 10), from cycle %d" % (c % 10, first)]


# ---- pattern generator and checker -----------------------------------------------------------------------------------
def prbs_bits(order, taps, nbits):
    a, n = taps[str(order)]
    b = [1] * n
    for i in range(n, n + nbits):
        b.append(b[i - a] ^ b[i - n])
    return b[n:]


def prbs_words(order, taps, width, nwords):
    bits = prbs_bits(order, taps, width * nwords)
    out = []
    for t in range(nwords):
        v = 0
        for j in range(width):
            v |= bits[t * width + j] << j
        out.append(v)
    return out


def prbs_scenarios(width, auth_prbs, rng):
    """List of (name, error bit positions, number of cycles). Positions are bit n of the pattern; word n // W."""
    W = width
    fl = auth_prbs["flush_words"]
    sc = [("none", [], auth_prbs["long_run_words"] + fl)]
    sc.append(("one error", [W * 100 + 3], 200 + fl))
    sc.append(("two adjacent across a word boundary", [W * 200 + W - 1, W * 201], 300 + fl))
    sc.append(("burst of 8 across a word boundary", list(range(W * 300 + W - 4, W * 300 + W + 4)), 400 + fl))
    sc.append(("five isolated", [W * (400 + 3 * j) + (j * 7 + 1) % W for j in range(5)], 450 + fl))
    n0 = W * 500 + 1
    sc.append(("six and seven apart, and two in one word", [n0, n0 + 6, n0 + 7, W * 510, W * 510 + W - 1], 600 + fl))
    pos = set()
    lo, nwords = 20, auth_prbs["random_errors_words"]
    while len(pos) < auth_prbs["random_errors"]:
        pos.add((lo + rng.below(nwords)) * W + rng.below(W))
    sc.append(("100 random", sorted(pos), lo + nwords + fl))
    first = auth_prbs["inject_after_words"]
    sc.append(("first and last positions", [W * first, W * 299 + W - 1], 300 + fl))
    return sc


def mask_words(positions, ncycles, width):
    m = [0] * ncycles
    for n in positions:
        m[n // width] |= 1 << (n % width)
    return m


def judge_prbs_generator(got, order, taps, width):
    want = prbs_words(order, taps, width, len(got))
    bad = [t for t, (g, w) in enumerate(zip(got, want)) if g != w]
    if bad:
        t = bad[0]
        return ["word %d is %s, the reference pattern has %s (%d words differ)" % (
            t, "x" if got[t] is None else hexw(got[t], width), hexw(want[t], width), len(bad))]
    return []


def judge_prbs_counts(rows, scenarios, sync_words):
    """rows: {sc: (cycles, err_count, first_sync)}. Returns (failures, counted list, injected list)."""
    bad, counted, injected = [], [], []
    for i, (name, pos, ncyc) in enumerate(scenarios):
        r = rows.get(i)
        injected.append(len(pos))
        if r is None:
            bad.append("scenario %d (%s) gave no result" % (i, name))
            counted.append(None)
            continue
        counted.append(r[1])
        if r[1] != len(pos):
            bad.append("%s: %d injected, %s counted" % (name, len(pos), r[1]))
        if r[2] is None or r[2] < 0 or r[2] > sync_words:
            bad.append("%s: synced first at cycle %s (the line is %d words)" % (name, r[2], sync_words))
    return bad, counted, injected


_Q_LINE = re.compile(r"^Q (\d+) (\S+) (\S+) (\S+)\s*$")


def judge_synced_stays(text, nlong):
    """brief-GD8 H10: in the error-free scenario (scenario 0, which tb_prbs runs first), synced must not fall after it
    first rose. Read from mon_prbs's lines `Q <n> <word> <err_count> <synced>`, one per cycle out of reset; scenario 0 is
    the first nlong + 1 of them (its nlong cycles and the cycle tb_prbs reads its count at). Returns failures."""
    sy = {}
    last = -1
    for line in text.replace("\r\n", "\n").split("\n"):
        m = _Q_LINE.match(line)
        # brief-GD10 D.6 (WD9's j2): a monitor line of any other form (a field more or less) is refused by its own line,
        # not read in part and left to the count
        if not m and line.startswith("Q "):
            return ["the monitor printed a line that is not 'Q <cycle> <word> <count> <synced>': %s" % cut_text(line, 40)]
        if m and int(m.group(1)) <= nlong:
            n = int(m.group(1))
            # brief-GD9 D (WD8's H10): a cycle given twice, or before one already given, is refused, so that a later
            # line cannot stand in for the one that showed a fall (mon_prbs counts up by one a line and cannot print one)
            if n in sy:
                return ["the monitor printed cycle %d of the error-free run twice" % n]
            if n < last:
                return ["the monitor printed cycle %d of the error-free run after cycle %d" % (n, last)]
            last = n
            sy[n] = m.group(4)
    if len(sy) != nlong + 1:
        return ["the monitor printed %d of the %d lines of the error-free run" % (len(sy), nlong + 1)]
    rose = next((n for n in range(nlong + 1) if sy[n] == "1"), None)
    if rose is None:
        return []                   # never rose: judge_prbs_counts fails it
    fell = [n for n in range(rose, nlong + 1) if sy[n] != "1"]
    if fell:
        return ["synced fell in the error-free run: first rose at cycle %d, then was %s at cycle %d (cycles where it was not 1 after it rose: %d)" % (rose, cut_text(sy[fell[0]]), fell[0], len(fell))]
    return []


def cut_text(t, n=8):
    return t if len(t) <= n else t[:n] + "..."


# ---- the rate vectors ------------------------------------------------------------------------------------------------
def rate_word_bits(rate, widths, word_ui):
    """The smallest width whose word clock is no more than that of a word_ui-bit word at 5 Gb/s."""
    top_mhz = 5000.0 / word_ui
    for w in sorted(widths):
        if rate["line_rate_gbps"] * 1000.0 / w <= top_mhz + 1e-9:
            return w
    return max(widths)


def build_vector(table, rates, index, widths, word_ui, auth):
    rate = rates[index]
    ch = auth["gate_choices"]
    rv, al, pr = ch["rate_vectors"], ch["alignment"], ch["prbs"]
    W = rate_word_bits(rate, widths, word_ui)
    N = W // 10
    nsym = rv["words_per_vector"] * N
    rng = Rng(ch["seed"] * 1000 + 100 + index)
    ctl = [s for s in control_syms(table) if s != (1, 0x1C | (7 << 5))]
    syms = []
    for i in range(nsym):
        if i % rv["comma_every_symbols"] == 0:
            syms.append((1, 0x1C | (5 << 5)))
        elif rng.below(rv["control_one_in"]) == 0:
            syms.append(ctl[rng.below(len(ctl))])
        else:
            syms.append((0, rng.below(256)))
    stim, line, rd_end = chain_words(table, syms, W)
    drop = (7 * index + 3) % W
    stream = stream_of(encode_symbols(table, syms)[0])[drop:]
    found = commas_in(stream)
    assert found and all((p - found[0]) % 10 == 0 for p in found), "vector %s has a false comma" % rate["id"]
    return {
        "about": "Test vector for the rate %s of spec/rates.json, made by rtl/gate/make_vectors.py from the published table; the gate regenerates it and compares. Bit 0 of a word is sent first." % rate["id"],
        "rate_id": rate["id"],
        "line_rate_gbps": rate["line_rate_gbps"],
        "protocols": rate["protocols"],
        "word_bits": W,
        "word_clock_mhz": round(rate["line_rate_gbps"] * 1000.0 / W, 3),
        "symbols": [T.sym_name(k, b) for k, b in syms],
        "start_rd": 0,
        "line_words_hex": [hexw(v, W) for v in line],
        "end_rd": rd_end,
        "rx_bit_offset": drop,
        "rx_first_comma_bit": found[0],
        "prbs_first_words_hex": {str(o): [hexw(v, W) for v in prbs_words(o, pr["recurrence"], W, rv["prbs_words_per_vector"])] for o in pr["orders"]},
    }


def parse_sym_name(name):
    """'K28.5' -> (1, 0xBC)."""
    x, y = name[1:].split(".")
    return (1 if name[0] == "K" else 0, int(x) | (int(y) << 5))


def vector_path(root, rate_id):
    return os.path.join(root, "rtl", "gate", "vectors", "%s.json" % rate_id)
