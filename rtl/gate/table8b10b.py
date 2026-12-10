"""The published 8b/10b table as the gate reads it, and the independent construction it is checked against.

Nothing here is the parcel's. The table is third_party/8b10b/8b10b_a.mem (Chuck Benz's, Ericsson's MIT copy).

Row format (worked out from the repository's README, which says only "raw 1's and 0's taken from a standard",
and from the rows themselves; the gate checks every statement below on all 268 rows):

    character 0         K: 1 for a control symbol, 0 for data
    characters 1 to 8   the byte, most significant bit first (HGFEDCBA)
    characters 9 to 18  the code word used at running disparity RD-, in the order a b c d e i f g h j
    characters 19 to 28 the code word used at running disparity RD+, in the same order
    character 29        a flag; by the counts of ones it is 1 exactly when the symbol changes the running disparity

A code word is held here as an integer whose bit i is the i-th character of its 10-character string, so bit 0
is "a", the first bit sent. Running disparity 0 means RD-, 1 means RD+.
"""
import io
import json
import os
import re

def ones(x):
    return bin(x).count("1")


def to_int(s):
    return sum(1 << i for i, ch in enumerate(s) if ch == "1")


def to_str(x):
    return "".join("1" if (x >> i) & 1 else "0" for i in range(10))


def sym_name(k, byte):
    return "%s%d.%d" % ("K" if k else "D", byte & 31, byte >> 5)


class Table:
    """rows: parsed entries; col[rd]: code word (int) -> (k, byte)."""

    def __init__(self, rows):
        self.rows = rows
        self.by_sym = {(r["k"], r["byte"]): r for r in rows}
        self.col = ({}, {})
        for r in rows:
            for rd in (0, 1):
                self.col[rd].setdefault(r["w"][rd], (r["k"], r["byte"]))

    def encode(self, k, byte, rd):
        w = self.by_sym[(k, byte)]["w"][rd]
        return w, rd ^ (1 if ones(w) != 5 else 0)

    def decode(self, w, rd):
        """('ok', k, byte, rd_next) if w is in column rd; ('disp', k, byte, None) if only in the other column;
        ('code', None, None, None) if in neither."""
        if w in self.col[rd]:
            k, b = self.col[rd][w]
            return ("ok", k, b, rd ^ (1 if ones(w) != 5 else 0))
        if w in self.col[1 - rd]:
            k, b = self.col[1 - rd][w]
            return ("disp", k, b, None)
        return ("code", None, None, None)


def read_text(path):
    with io.open(path, "rb") as f:
        return f.read()


def parse(raw):
    """Parse the file's bytes. Returns (rows, problems); problems are named strings and rows may be partial."""
    problems = []
    if b"\r" in raw:
        problems.append("the file holds a carriage return")
    text = raw.decode("ascii", "replace")
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
        problems.append("the file ends with a newline (the pinned file has 267 newlines for 268 rows)")
    if text.count("\n") != 267:
        problems.append("the file has %d newline characters, the pinned file has 267" % text.count("\n"))
    if len(lines) != 268:
        problems.append("the file has %d rows, not 268" % len(lines))
    rows = []
    for n, ln in enumerate(lines):
        if not re.fullmatch(r"[01]{30}", ln):
            problems.append("row %d is not 30 characters of 0 and 1: %r" % (n, ln[:40]))
            continue
        rows.append({"n": n, "k": int(ln[0]), "byte": int(ln[1:9], 2), "s": (ln[9:19], ln[19:29]),
                     "w": (to_int(ln[9:19]), to_int(ln[19:29])), "flag": int(ln[29])})
    return rows, problems


def check_rows(rows, control_bytes):
    """Everything the gate holds the table to before it uses it. Returns a list of (name, ok, detail)."""
    out = []

    def add(name, bad, good):
        out.append((name, not bad, ("; ".join(bad[:4]) + (" (and %d more)" % (len(bad) - 4) if len(bad) > 4 else "")) if bad else good))

    # order and content: 256 data bytes in order, then the twelve control symbols
    bad = []
    if len(rows) != 268:
        bad.append("%d rows parsed" % len(rows))
    for r in rows[:256]:
        if r["k"] != 0 or r["byte"] != r["n"]:
            bad.append("row %d is K=%d byte %d, expected data byte %d" % (r["n"], r["k"], r["byte"], r["n"]))
    ctl = [r["byte"] for r in rows[256:] if r["k"] == 1]
    if ctl != control_bytes:
        bad.append("the control rows are bytes %s, expected %s" % ([hex(b) for b in ctl], [hex(b) for b in control_bytes]))
    add("rows", bad, "256 data rows in byte order and the twelve control symbols K28.0 to K28.7, K23.7, K27.7, K29.7, K30.7")

    # the disparity rule: the RD- word has 5 or 6 ones, the RD+ word 4 or 5
    bad = []
    for r in rows:
        a, b = ones(r["w"][0]), ones(r["w"][1])
        if a not in (5, 6):
            bad.append("%s RD- word %s has %d ones" % (sym_name(r["k"], r["byte"]), r["s"][0], a))
        if b not in (4, 5):
            bad.append("%s RD+ word %s has %d ones" % (sym_name(r["k"], r["byte"]), r["s"][1], b))
        if (a == 6) != (b == 4):
            bad.append("%s: the two columns disagree on whether the symbol changes the disparity (%d and %d ones)"
                       % (sym_name(r["k"], r["byte"]), a, b))
    add("weights", bad, "every RD- word has 5 or 6 ones, every RD+ word 4 or 5, and a symbol is neutral in both columns or in neither")

    # no code word used twice within a column; a word in both columns is one symbol's
    bad = []
    for rd in (0, 1):
        seen = {}
        for r in rows:
            w = r["w"][rd]
            if w in seen:
                bad.append("column RD%s: %s is used by %s and %s" % ("-+"[rd], to_str(w), seen[w], sym_name(r["k"], r["byte"])))
            seen[w] = sym_name(r["k"], r["byte"])
    for w in set(c for r in rows for c in r["w"]):
        a = [sym_name(r["k"], r["byte"]) for r in rows if r["w"][0] == w]
        b = [sym_name(r["k"], r["byte"]) for r in rows if r["w"][1] == w]
        if a and b and a != b:
            bad.append("%s is %s at RD- and %s at RD+" % (to_str(w), a[0], b[0]))
    add("unique", bad, "no code word is used twice within a column, and a word in both columns is one symbol's")
    return out


def flag_report(rows):
    """The flag column against the count of ones: returns the list of rows where they differ."""
    diff = []
    for r in rows:
        want = 1 if ones(r["w"][0]) != 5 else 0
        if r["flag"] != want:
            diff.append(sym_name(r["k"], r["byte"]))
    return diff


# ---- the independent construction (the standard's two sub-block tables, held in authority.json) ----------------------
def construct(sub, k, byte, rd):
    """The standard's construction of one symbol at running disparity rd (0: RD-, 1: RD+). Returns the 10-character string."""
    x, y = byte & 31, byte >> 5
    if k and x == 28:
        six = sub["six_k28"][rd]
    else:
        six = sub["six"][str(x)][rd]
    rd2 = rd if six.count("1") == 3 else 1 - rd
    if k and x == 28:
        four = sub["four_k28"][str(y)][rd2]
    elif k and y == 7:
        four = sub["four_alternate_7"][rd2]
    elif y == 7 and ((rd2 == 0 and x in sub["alternate_7_when_rd_minus"]) or (rd2 == 1 and x in sub["alternate_7_when_rd_plus"])):
        four = sub["four_alternate_7"][rd2]
    else:
        four = sub["four"][str(y)][rd2]
    return six + four


def construction_differences(rows, sub):
    """Rows where the file and the construction differ."""
    out = []
    for r in rows:
        for rd in (0, 1):
            want = construct(sub, r["k"], r["byte"], rd)
            if r["s"][rd] != want:
                out.append("%s at RD%s: file %s, construction %s" % (sym_name(r["k"], r["byte"]), "-+"[rd], r["s"][rd], want))
    return out


# ---- bounds the table gives, derived from the table by walking every pair of symbols ----------------------------------
def runs_of(bits):
    best = cur = 0
    prev = None
    for b in bits:
        cur = cur + 1 if b == prev else 1
        prev = b
        best = max(best, cur)
    return best


def bits_of(word):
    return [(word >> i) & 1 for i in range(10)]


def table_bounds(table):
    """From the table: the longest run of equal bits in any two consecutive code words, the largest |running digital
    sum| inside a word starting from +-1, and the commas that appear at a position that is not a code word's start
    in some pair. Returns (max_run, max_abs_sum, false_commas) where false_commas is a sorted list of
    (first symbol name, second symbol name) sets summarised as the set of control symbols involved."""
    max_run = 0
    max_sum = 0
    false = set()
    comma_p = [0, 0, 1, 1, 1, 1, 1]
    comma_n = [1, 1, 0, 0, 0, 0, 0]
    for r in table.rows:
        a_key = (r["k"], r["byte"])
        for rd in (0, 1):
            wa = r["w"][rd]
            ba = bits_of(wa)
            s = 1 if rd else -1
            for b in ba:
                s += 1 if b else -1
                max_sum = max(max_sum, abs(s))
            rd2 = rd ^ (1 if ones(wa) != 5 else 0)
            for q in table.rows:
                wb = q["w"][rd2]
                bits = ba + bits_of(wb)
                max_run = max(max_run, runs_of(bits))
                for p in range(1, 10):
                    seg = bits[p:p + 7]
                    if seg == comma_p or seg == comma_n:
                        false.add((sym_name(*a_key), sym_name(q["k"], q["byte"])))
    return max_run, max_sum, sorted(false)


def load(path):
    raw = read_text(path)
    rows, problems = parse(raw)
    return raw, rows, problems


def manifest_hash(root, rel):
    with io.open(os.path.join(root, "third_party", "MANIFEST.json"), encoding="utf-8") as f:
        m = json.load(f)
    for src in m["sources"] if "sources" in m else m.get("entries", []):
        for fl in src.get("files", []):
            if fl["path"] == rel:
                return fl["sha256"], fl["bytes"]
    return None, None
