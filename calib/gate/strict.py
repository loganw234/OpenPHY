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
import math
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


def load_json(path):
    """JSON with no repeated key in any object and no NaN or Infinity."""
    try:
        with io.open(path, encoding="utf-8") as f:
            return json.load(f, object_pairs_hook=_no_repeats, parse_constant=_no_constants)
    except Refused as exc:
        raise Refused("%s: %s" % (path, exc))
    except (ValueError, OSError) as exc:
        raise Refused("%s cannot be read as JSON: %s" % (path, exc))


def spice_value(tok, signed=False):
    """A plain SPICE number with an optional scale suffix. Positive unless signed (the published ring netlist holds
    a few negative coupling capacitances, as Magic writes them)."""
    m = NUMBER.match(tok)
    if not m or (m.group(1) and not signed):
        raise ValueError("'%s' is not a plain %sSPICE number" % (tok, "" if signed else "unsigned "))
    v = float(m.group(1) + m.group(2)) * (10.0 ** int(m.group(3) or 0)) * SUFFIX[(m.group(4) or "").lower()]
    if not math.isfinite(v) or (not signed and v <= 0):
        raise ValueError("'%s' is not a %s value" % (tok, "finite" if signed else "positive finite"))
    return v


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


def read_rc_netlist(path, cell, ports):
    """Return {"C": {(a, b): farads}, "R": [(a, b, ohms)]} from a netlist that passes the allow-list."""
    cards = []
    with io.open(path, encoding="utf-8", errors="strict", newline="") as f:
        for n, line in enumerate(f, 1):
            raw = line[:-1] if line.endswith("\n") else line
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


def effective_r(res, a, b):
    """The resistance between nodes a and b of a resistor network, by nodal analysis (the gate's arithmetic)."""
    reach, todo = {a}, [a]                           # only the resistors joined to a take part
    while todo:
        p = todo.pop()
        for x, y, _ in res:
            for s, t in ((x, y), (y, x)):
                if s == p and t not in reach:
                    reach.add(t)
                    todo.append(t)
    if b not in reach or a == b:
        return None
    res = [r for r in res if r[0] in reach]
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
    for c in range(n):                               # Gaussian elimination with partial pivoting
        piv = max(range(c, n), key=lambda r: abs(g[r][c]))
        if abs(g[piv][c]) < 1e-30:
            return None                              # a and b are not joined through resistors
        g[c], g[piv] = g[piv], g[c]
        for r in range(c + 1, n):
            f = g[r][c] / g[c][c]
            if f:
                for k in range(c, n + 1):
                    g[r][k] -= f * g[c][k]
    v = [0.0] * n
    for r in range(n - 1, -1, -1):
        v[r] = (g[r][n] - sum(g[r][k] * v[k] for k in range(r + 1, n))) / g[r][r]
    return v[idx[a]]


def check_ring_netlist(path, devices):
    """Refuse a ring netlist that holds anything but subcircuits of R, C and X. Returns the subcircuits' names."""
    logical = []
    prev = "blank"
    with io.open(path, encoding="utf-8", errors="strict", newline="") as f:
        for n, line in enumerate(f, 1):
            raw = line[:-1] if line.endswith("\n") else line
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
