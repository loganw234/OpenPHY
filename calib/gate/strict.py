"""What the gate reads from the parcel, read strictly: JSON without repeated keys, and netlists against an allow-list.

Everything here refuses by name (raises Refused with the file, the line and the reason). Nothing the parcel writes
is ever executed by the gate, printed as the gate's, or read beyond the files the gate names.

RC netlist, as the flow writes it for one test structure (the gate reads the numbers out of it itself):
    comment lines (*) and blank lines;
    exactly one '.subckt <cell> <ports>', the first card, whose ports are exactly the structure's labels;
    R and C cards only, 'Rname n1 n2 value' / 'Cname n1 n2 value', four fields, a name used once, value > 0;
    exactly one '.ends', the last card.
    No continuation lines, no other dot-card (.include, .lib, .option, .param, .meas, .control, .end, ...),
    no other element letter (no sources, no B, no X, no devices). The substrate is node '0'.

Ring netlist (the published, extracted gf180 netlist the gate's own deck includes):
    comment and blank lines, '+' continuations, '.subckt' / '.ends' in balanced pairs at the top level only,
    and inside them only R, C and X cards; an X card must name a subcircuit defined in the file or one of the
    kit's devices the authority lists. Nothing outside a subcircuit but comments.
"""
import io
import json
import sys
import math
import os
import re

SUFFIX = {"": 1.0, "a": 1e-18, "f": 1e-15, "p": 1e-12, "n": 1e-9, "u": 1e-6, "m": 1e-3, "k": 1e3, "meg": 1e6, "g": 1e9, "t": 1e12}
NUMBER = re.compile(r"^([-+]?)([0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:e([-+]?[0-9]+))?(meg|[afpnumkgt])?$", re.I)


class Refused(Exception):
    pass


def _no_repeats(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise Refused("the key '%s' appears twice in one object" % k)
        out[k] = v
    return out


def _no_constants(name):
    raise Refused("'%s' is not a number this gate reads" % name)


class Written(float):
    """A float read from JSON that keeps the text it was written with (GX8, C.3: a figure held to the decimals its
    file writes it with is held to those, not to Python's own writing of the number)."""
    text = None


def _finite(text):
    v = float(text)
    if not math.isfinite(v):
        raise Refused("the number %s is not finite (beyond what a float holds)" % text[:40])
    w = Written(v)
    w.text = text
    return w


def _whole(text):
    """A whole number a float can hold (10**400 would raise OverflowError wherever it met a float)."""
    if len(text.lstrip("-")) > 308:
        raise Refused("the whole number %s... is beyond what a float holds" % text[:40])
    return int(text)


def load_json(path):
    """JSON with no repeated key in any object, no NaN or Infinity, and no number beyond a float's range (1e999
    would load as infinity: GX7, WX6 finding 7). Every error the reading can raise is a Refused, by name: an object
    nested past Python's limit (RecursionError) included (GX7, F1)."""
    try:
        with io.open(path, encoding="utf-8") as f:
            return json.load(f, object_pairs_hook=_no_repeats, parse_constant=_no_constants, parse_float=_finite,
                             parse_int=_whole)
    except Refused as exc:
        raise Refused("%s: %s" % (path, exc))
    except (ValueError, OSError, RecursionError, MemoryError) as exc:
        raise Refused("%s cannot be read as JSON: %s: %s" % (path, type(exc).__name__, str(exc)[:200]))


def spice_value(tok, signed=False):
    """A plain SPICE number with an optional scale suffix. Positive unless signed (the published ring netlist holds
    a few negative coupling capacitances, as Magic writes them). Raises ValueError only, by name: the number is read
    by float() of its own text, which gives infinity or 0 for what is beyond a float's range (1e309, 1e-400), and
    both are refused here, signed or not (GX7, F1: 10.0 ** 309 raised OverflowError, which stopped the gate; WX6
    finding 1; GX9, D: signed, 1e-400 had been taken as 0); a value written as 0 is 0 when signed."""
    m = NUMBER.match(tok)
    if not m or (m.group(1) and not signed):
        raise ValueError("'%s' is not a plain %sSPICE number" % (tok, "" if signed else "unsigned "))
    v = float(m.group(1) + m.group(2) + ("e" + m.group(3) if m.group(3) else "")) * SUFFIX[(m.group(4) or "").lower()]
    if not math.isfinite(v) or (not signed and v <= 0):
        raise ValueError("'%s' is not a %s value" % (tok, "finite" if signed else "positive finite"))
    if v == 0 and re.search(r"[1-9]", m.group(2)):
        # GX9, D: a value written with a digit not 0 that float() takes to 0 (1e-400, 1e-330) is below a float's
        # range, signed or not; a value written as 0 (0, 0.0, 0e5) is 0
        raise ValueError("'%s' is below a float's range: float() takes it to 0" % tok)
    if v != 0 and abs(v) < NORMAL_MIN:
        # GX8, D: 4.9e-324 is a float, but not a normal one: 1 / it is infinity, and in a sum it is lost
        raise ValueError("'%s' is not a normal %snumber: below %.3g, the least a float holds at full precision"
                         % (tok, "" if signed else "positive ", NORMAL_MIN))
    return v


NORMAL_MIN = sys.float_info.min     # 2.2250738585072014e-308: a value nearer 0 than this is subnormal (refused)
# typed here, not in authority.json (GX8, C.5; README, "numbers typed in the code"): the least pivot the solve of a
# resistor network takes, relative to the largest conductance of the network; below it the network is one the solve
# cannot hold to its tolerance, and the figure is refused by that name
PIVOT_RELATIVE = 1e-12
# the most nodes, lines and bytes are in authority.json numbers (GX8, E), given to read_rc_netlist and effective_r
FIELD = re.compile(r"^[A-Za-z0-9_.\[\]#\\/:<>|-]+$")


def screen(path, n, raw):
    """Refuse, by name, every way a line could read one way to the gate and another to ngspice.
    Returns 'blank', 'comment' or 'card'. The gate takes a line only in the one reading both agree on."""
    def no(why):
        raise Refused("%s line %d: %s" % (path, n, why))
    if "\r" in raw:
        no("a carriage return (the file must have LF line ends)")
    if any(ord(ch) < 32 and ch != "\t" for ch in raw):
        no("a control character")
    if not raw.strip():
        return "blank"
    if raw[0] in " \t":
        no("a line starting with a blank (ngspice and the gate could read it differently)")
    if raw.startswith("*"):
        return "comment"
    if ";" in raw or "$" in raw:
        no("';' or '$' (ngspice reads either as the start of a comment)")
    if raw.rstrip().endswith("\\"):
        no("a backslash at the end of a line (a continuation in some readers)")
    return "card"


def _raw_lines(path, max_bytes=None, max_lines=None):
    """The file's lines, numbered, without their line ends. A file that cannot be read, or is not UTF-8, is a
    Refused by name (GX7, F1: a UnicodeDecodeError here was not one); so is one of more than max_bytes bytes (by its
    size, before it is read) or more than max_lines lines (GX8, E), and a MemoryError while it is read."""
    try:
        if max_bytes is not None and os.path.getsize(path) > max_bytes:
            raise Refused("%s is %d bytes, more than the %d the gate reads (authority.json numbers.netlist_max_bytes)"
                          % (path, os.path.getsize(path), max_bytes))
        out = []
        with io.open(path, encoding="utf-8", errors="strict", newline="") as f:
            for n, line in enumerate(f, 1):
                if max_lines is not None and n > max_lines:
                    raise Refused("%s has more than the %d lines the gate reads (authority.json numbers.netlist_max_lines)"
                                  % (path, max_lines))
                out.append((n, line[:-1] if line.endswith("\n") else line))
        return out
    except MemoryError:
        raise Refused("%s could not be held in memory" % path)
    except (OSError, UnicodeDecodeError) as exc:
        raise Refused("%s cannot be read as UTF-8 text: %s: %s" % (path, type(exc).__name__, str(exc)[:200]))


def read_rc_netlist(path, cell, ports, max_bytes=None, max_lines=None):
    """Return {"C": {(a, b): farads}, "R": [(a, b, ohms)]} from a netlist that passes the allow-list. Raises
    Refused, and nothing else, for anything in the file (GX7, F1)."""
    cards = []
    for n, raw in _raw_lines(path, max_bytes, max_lines):
        if screen(path, n, raw) != "card":
            continue
        cards.append((n, raw.strip()))

    def no(n, why):
        raise Refused("%s line %d: %s" % (path, n, why))
    if not cards:
        raise Refused("%s holds no cards" % path)
    n, s = cards[0]
    t = s.split()
    if t[0].lower() != ".subckt":
        no(n, "the first card must be '.subckt %s ...', not '%s'" % (cell, s[:60]))
    t = [t[0]] + [x.lower() for x in t[1:]]          # case folded, as ngspice reads it
    if len(t) < 2 or t[1] != cell:
        no(n, "the subcircuit must be named '%s'" % cell)
    if len(set(t[2:])) != len(t[2:]) or sorted(t[2:]) != sorted(ports):
        no(n, "the ports must be exactly %s, each once; the card gives %s" % (sorted(ports), t[2:]))
    n, s = cards[-1]
    if s.split()[0].lower() != ".ends" or len(s.split()) > 2:
        no(n, "the last card must be '.ends'")
    caps, res, names = {}, [], set()
    for n, s in cards[1:-1]:
        t = s.split()
        head = t[0]
        if head.startswith("."):
            no(n, "the card '%s' is not allowed in an extracted netlist here (allowed: .subckt, .ends, R, C)" % head)
        if head.startswith("+"):
            no(n, "a continuation line is not allowed here")
        if head[0].upper() not in "RC":
            no(n, "an element '%s' is not allowed (allowed: R and C)" % head)
        if len(t) != 4:
            no(n, "an R or C card has four fields (name, two nodes, value); this one has %d" % len(t))
        if head.upper() in names:
            no(n, "the element name '%s' is used twice" % head)
        names.add(head.upper())
        a, b = t[1].lower(), t[2].lower()          # ngspice folds the case of names; so does the gate
        for x in (head, a, b):
            if not FIELD.match(x):
                no(n, "'%s' is not a plain name (no quotes, braces, brackets of expressions or '=')" % x)
        if a == b:
            no(n, "'%s' joins a node to itself" % head)
        try:
            v = spice_value(t[3])
        except ValueError as exc:
            no(n, str(exc))
        if head[0].upper() == "C":
            k = tuple(sorted((a, b)))
            caps[k] = caps.get(k, 0.0) + v
        else:
            res.append((a, b, v))
    return {"C": caps, "R": res}


class Unsolved(ValueError):
    """A resistor network the solve cannot hold to its tolerance (GX8, D)."""


def effective_r(res, a, b, max_nodes=None):
    """The resistance between nodes a and b of a resistor network, by nodal analysis (the gate's arithmetic).
    Returns None when a and b are not joined through resistors; otherwise a finite positive number, or raises
    Unsolved (a ValueError) by name: more nodes joined to a than max_nodes (GX8, E: the solve is dense, so its work
    grows as the cube of the nodes), a pivot below PIVOT_RELATIVE of the network's largest conductance, or a result
    that is not finite and positive (GX8, D)."""
    near = {}                                        # each node's neighbours through a resistor (one pass: GX8, E)
    for x, y, _ in res:
        near.setdefault(x, []).append(y)
        near.setdefault(y, []).append(x)
    reach, todo = {a}, [a]                           # only the resistors joined to a take part
    while todo:
        p = todo.pop()
        for t in near.get(p, ()):
            if t not in reach:
                reach.add(t)
                todo.append(t)
    if b not in reach or a == b:
        return None
    res = [r for r in res if r[0] in reach]
    if max_nodes is not None and len(reach) > max_nodes:
        raise Unsolved("the resistor network joined to '%s' has %d nodes, more than the %d the gate solves "
                       "(authority.json numbers.netlist_max_nodes)" % (a, len(reach), max_nodes))
    nodes = sorted(reach - {b})
    idx = {x: i for i, x in enumerate(nodes)}
    n = len(nodes)
    g = [[0.0] * (n + 1) for _ in range(n)]          # conductance matrix with node b grounded, and the right side
    for x, y, v in res:
        for p, q in ((x, y), (y, x)):
            if p in idx:
                g[idx[p]][idx[p]] += 1.0 / v
                if q in idx:
                    g[idx[p]][idx[q]] -= 1.0 / v
    g[idx[a]][n] = 1.0                               # one ampere into a
    gmax = max(abs(x) for row in g for x in row[:n])
    for c in range(n):                               # Gaussian elimination with partial pivoting
        piv = max(range(c, n), key=lambda r: abs(g[r][c]))
        if not abs(g[piv][c]) >= PIVOT_RELATIVE * gmax:
            raise Unsolved("the resistor network between '%s' and '%s' is one the solve cannot hold to its tolerance "
                           "(a pivot of %.3g against the network's largest conductance %.3g; the least taken is %g of it)"
                           % (a, b, abs(g[piv][c]), gmax, PIVOT_RELATIVE))
        g[c], g[piv] = g[piv], g[c]
        for r in range(c + 1, n):
            f = g[r][c] / g[c][c]
            if f:
                for k in range(c, n + 1):
                    g[r][k] -= f * g[c][k]
    v = [0.0] * n
    for r in range(n - 1, -1, -1):
        v[r] = (g[r][n] - sum(g[r][k] * v[k] for k in range(r + 1, n))) / g[r][r]
    out = v[idx[a]]
    if not (math.isfinite(out) and out > 0):
        raise Unsolved("the resistor network between '%s' and '%s' gives %r ohm, not a finite positive number: one the "
                       "solve cannot hold to its tolerance" % (a, b, out))
    return out


def check_ring_netlist(path, devices):
    """Refuse a ring netlist that holds anything but subcircuits of R, C and X. Returns the subcircuits' names."""
    logical = []
    prev = "blank"
    for n, raw in _raw_lines(path):
        kind = screen(path, n, raw)
        if kind == "card" and raw.startswith("+"):
            if prev != "card" or not logical:
                raise Refused("%s line %d: a continuation that does not follow a card directly" % (path, n))
            logical[-1] = (logical[-1][0], logical[-1][1] + " " + raw[1:].strip())
        elif kind == "card":
            logical.append((n, raw.strip()))
        prev = kind
    defined, used, depth = set(), [], 0
    for n, s in logical:
        t = s.split()
        h = t[0].lower()
        if h == ".subckt":
            if depth:
                raise Refused("%s line %d: a .subckt inside a .subckt" % (path, n))
            if len(t) < 2:
                raise Refused("%s line %d: a .subckt with no name" % (path, n))
            depth = 1
            defined.add(t[1].lower())
        elif h == ".ends":
            if not depth:
                raise Refused("%s line %d: .ends with no .subckt open" % (path, n))
            depth = 0
        elif h.startswith("."):
            raise Refused("%s line %d: the card '%s' is not allowed in the ring's netlist (allowed: .subckt, .ends, R, C, X)" % (path, n, t[0]))
        elif not depth:
            raise Refused("%s line %d: '%s' stands outside any subcircuit" % (path, n, t[0]))
        elif h[0] in "rc":
            if len(t) != 4:
                raise Refused("%s line %d: an R or C card has four fields; '%s' has %d" % (path, n, t[0], len(t)))
            for x in t[:3]:
                if not FIELD.match(x):
                    raise Refused("%s line %d: '%s' is not a plain name" % (path, n, x))
            try:
                spice_value(t[3], signed=True)
            except ValueError as exc:
                raise Refused("%s line %d: %s" % (path, n, exc))
        elif h[0] == "x":
            plain = [x for x in t[1:] if "=" not in x]
            params = t[1 + len(plain):]
            if not plain or [x for x in t[1:] if "=" not in x] != t[1:1 + len(plain)]:
                raise Refused("%s line %d: an X card's nodes and subcircuit must come before its parameters" % (path, n))
            for x in [t[0]] + plain:
                if not FIELD.match(x):
                    raise Refused("%s line %d: '%s' is not a plain name" % (path, n, x))
            for p in params:
                k, _, v = p.partition("=")
                if not re.match(r"^[a-z]+$", k, re.I):
                    raise Refused("%s line %d: '%s' is not a plain parameter" % (path, n, p))
                try:
                    spice_value(v)
                except ValueError as exc:
                    raise Refused("%s line %d: %s" % (path, n, exc))
            used.append((n, plain[-1].lower()))
        else:
            raise Refused("%s line %d: an element '%s' is not allowed in the ring's netlist (allowed: R, C, X)" % (path, n, t[0]))
    if depth:
        raise Refused("%s: a .subckt is never closed" % path)
    known = defined | {d.lower() for d in devices}
    for n, name in used:
        if name not in known:
            raise Refused("%s line %d: X names '%s', which is neither defined in the file nor a kit device the gate allows (%s)"
                          % (path, n, name, ", ".join(devices)))
    return sorted(defined)
