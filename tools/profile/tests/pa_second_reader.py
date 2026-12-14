"""A second reader of Liberty tables, for the tests only. It shares no code with tools/profile/liberty.py and is written
another way:

- liberty.py tokenizes the file and reads it as a tree of groups; this reader works on the text: it takes out every
  backslash-newline and every /* */ comment (outside quoted strings) first, then finds a group by a regular expression
  for its head and its body by counting braces;
- liberty.py converts each number to a float in the call's units; this reader keeps every number as a
  fractions.Fraction made from its decimal text, so its units, axes and interpolation are exact rational arithmetic,
  and only the answer is a float.

It reads what the tests ask of it: a cell's pins and their direction and capacitance, the four delay and slew tables of
one arc, the library's units and header numbers, and the templates those tables name. Its rules for which arc, which
index and which axis are the contract's (gate A's README, "What the parcel must provide") and liberty.py's documented
ones, written again here from those words.
"""
import fractions
import gzip
import hashlib
import re

F = fractions.Fraction
SLEW = "input_net_transition"
LOAD = "total_output_net_capacitance"
TIME = {"s": F(10) ** 12, "ms": F(10) ** 9, "us": F(10) ** 6, "ns": F(10) ** 3, "ps": F(1), "fs": F(1, 1000)}
CAP = {"pf": F(1000), "ff": F(1)}


class Refused(Exception):
    pass


def raw_text(path):
    with open(path, "rb") as f:
        data = f.read()
    if data.startswith(b"\x1f\x8b"):
        data = gzip.decompress(data)
    return data.decode("utf-8", "replace")


def backslashes_before(t, j):
    k = j
    while k > 0 and t[k - 1] == "\\":
        k -= 1
    return j - k


def cleaned(text):
    """The text with every backslash-newline (spaces between allowed) taken out and every /* */ comment outside a quoted
    string made one space. Walks from quote to quote and from comment to comment with str.find."""
    t = re.sub(r"\\[ \t]*\r?\n", "", text)
    out, i, n = [], 0, len(t)
    c = t.find("/*")                  # the next comment's start, looked for again only once it is passed
    while i < n:
        q = t.find('"', i)
        if c != -1 and c < i:
            c = t.find("/*", i)
        if c != -1 and (q == -1 or c < q):
            e = t.find("*/", c + 2)
            if e == -1:
                raise Refused("a comment is never closed")
            out.append(t[i:c])
            out.append(" ")
            i = e + 2
        elif q != -1:
            j = q + 1
            while True:
                j = t.find('"', j)
                if j == -1:
                    raise Refused("a string is never closed")
                if backslashes_before(t, j) % 2 == 0:
                    break
                j += 1
            out.append(t[i:j + 1])
            i = j + 1
        else:
            out.append(t[i:])
            break
    return "".join(out)


_SPECIAL = re.compile(r'[{}"]')


def body_from(t, open_at):
    """(body text, index after its '}') for the '{' at open_at, braces inside quoted strings not counted. Jumps from
    one brace or quote to the next."""
    depth, j = 0, open_at
    while True:
        m = _SPECIAL.search(t, j)
        if m is None:
            raise Refused("a group is never closed")
        j = m.start()
        ch = t[j]
        if ch == '"':
            k = j + 1
            while True:
                k = t.find('"', k)
                if k == -1:
                    raise Refused("a string is never closed")
                if backslashes_before(t, k) % 2 == 0:
                    break
                k += 1
            j = k + 1
            continue
        if ch == "{":
            depth += 1
        else:
            depth -= 1
            if depth == 0:
                return t[open_at + 1:j], j + 1
        j += 1


def name_pattern(name):
    return r'\s*"?\s*%s\s*"?\s*' % re.escape(name)


def groups(t, kind, name=None):
    """[(argument text, body)] of every group `kind (args) {` in t (nested ones too) whose argument is name, if given."""
    if name is None:
        head = re.compile(r"(?<![\w.])%s\s*\(([^)]*)\)\s*\{" % re.escape(kind))
    else:
        head = re.compile(r"(?<![\w.])%s\s*\((%s)\)\s*\{" % (re.escape(kind), name_pattern(name)))
    out = []
    for m in head.finditer(t):
        body, _ = body_from(t, m.end() - 1)
        out.append((m.group(1), body))
    return out


def own_level(body):
    """The body with every nested group's body blanked: what stands at this group's own level."""
    out, i = [], 0
    while True:
        j = body.find("{", i)
        if j == -1:
            out.append(body[i:])
            return "".join(out)
        out.append(body[i:j])
        _, after = body_from(body, j)
        out.append("{}")
        i = after


def simple_attr(level_text, attr):
    got = re.findall(r"(?<![\w.])%s\s*:\s*([^;{}]*?)\s*;" % re.escape(attr), level_text)
    return [g.strip().strip('"').strip() for g in got]


def names_in(args):
    return [x.strip().strip('"').strip() for x in re.split(r",", args) if x.strip().strip('"').strip()]


def numbers(text):
    """Every number in the text (quotes and commas between), as Fractions from their decimal text."""
    return [F(x) for x in re.findall(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?", text)]


_CLEANED = {}      # sha256 of a file's bytes: its cleaned text (the tests open the same files many times)


class SecondLibrary(object):
    def __init__(self, path):
        self.path = path
        with open(path, "rb") as f:
            key = hashlib.sha256(f.read()).hexdigest()
        if key not in _CLEANED:
            _CLEANED[key] = cleaned(raw_text(path))
        self.t = _CLEANED[key]
        first_cell = re.search(r"(?<![\w.])cell\s*\(", self.t)
        self.header = self.t[:first_cell.start()] if first_cell else self.t
        m = re.search(r"(?<![\w.])time_unit\s*:\s*\"?\s*([0-9.]*)\s*([A-Za-z]+)\s*\"?\s*;", self.header)
        self.time = (F(m.group(1)) if m and m.group(1) else F(1)) * TIME[m.group(2).lower()] if m else TIME["ns"]
        c = re.search(r"(?<![\w.])capacitive_load_unit\s*\(\s*([-+0-9.eE]+)\s*,\s*\"?\s*(\w+)\s*\"?\s*\)", self.header)
        self.cap = F(c.group(1)) * CAP[c.group(2).lower()] if c else None
        self._cells = {}

    def header_number(self, attr):
        got = simple_attr(self.header, attr)
        if len(got) != 1:
            raise Refused("%s: the header gives %s %d times" % (self.path, attr, len(got)))
        return F(got[0])

    def cell_body(self, cell):
        if cell not in self._cells:
            got = groups(self.t, "cell", cell)
            if len(got) != 1:
                raise Refused("%s: %d cells named %s" % (self.path, len(got), cell))
            self._cells[cell] = got[0][1]
        return self._cells[cell]

    def pins(self, cell):
        """{pin name: (direction, capacitance in fF as a Fraction or None)} of the cell's pin groups."""
        out = {}
        for args, body in groups(self.cell_body(cell), "pin"):
            lvl = own_level(body)
            d = simple_attr(lvl, "direction")
            cap = simple_attr(lvl, "capacitance")
            for n in names_in(args):
                out[n] = (d[0] if d else None, F(cap[0]) * self.cap if len(cap) == 1 else None)
        return out

    def pin_capacitance_ff(self, cell, pin):
        got = [body for args, body in groups(self.cell_body(cell), "pin") if pin in names_in(args)]
        if len(got) != 1:
            raise Refused("%s: %d pins named %s" % (cell, len(got), pin))
        cap = simple_attr(own_level(got[0]), "capacitance")
        if len(cap) != 1:
            raise Refused("%s %s: capacitance given %d times" % (cell, pin, len(cap)))
        return F(cap[0]) * self.cap

    def template(self, name):
        got = groups(self.header, "lu_table_template", name)
        if len(got) != 1:
            raise Refused("template %s defined %d times" % (name, len(got)))
        body = got[0][1]
        variables = []
        for k in (1, 2, 3):
            v = simple_attr(body, "variable_%d" % k)
            if v:
                variables.append(v[0])
        index = {}
        for k in (1, 2, 3):
            m = re.search(r"(?<![\w.])index_%d\s*\(([^)]*)\)" % k, body)
            if m:
                index[k] = numbers(m.group(1))
        return variables, index

    def table(self, cell, out_pin, in_pin, table):
        """(variables, axes in ps or fF, values in ps) as Fractions: axes[k] for variables[k]; values a nested list over
        the axes in the order of the template, or one Fraction for a scalar table."""
        pin_bodies = [body for args, body in groups(self.cell_body(cell), "pin") if out_pin in names_in(args)]
        if len(pin_bodies) != 1:
            raise Refused("%s: %d pins named %s" % (cell, len(pin_bodies), out_pin))
        arcs = []
        for _, tb in groups(pin_bodies[0], "timing"):
            lvl = own_level(tb)
            rel = simple_attr(lvl, "related_pin")
            if len(rel) != 1 or in_pin not in rel[0].split():
                continue
            tabs = groups(tb, table)
            if tabs:
                arcs.append((bool(simple_attr(lvl, "when")), tabs))
        if len(arcs) > 1:
            arcs = [a for a in arcs if not a[0]]
        if len(arcs) != 1:
            raise Refused("%s %s->%s %s: %d arcs to choose from" % (cell, in_pin, out_pin, table, len(arcs)))
        tabs = arcs[0][1]
        if len(tabs) != 1:
            raise Refused("%d %s tables" % (len(tabs), table))
        targ, tbody = tabs[0]
        tname = targ.strip().strip('"').strip()
        vm = re.search(r"(?<![\w.])values\s*\(([^)]*)\)", tbody)
        # each quoted string of values is a row (PA2: the rows were cut from the flat list before, which took unequal
        # rows whose total was right; now a row is a string, and its length and their number are checked below)
        rows = [[x * self.time for x in numbers(s)] for s in re.findall(r'"([^"]*)"', vm.group(1))]
        vals = [x for r in rows for x in r]
        if tname == "scalar":
            if len(rows) != 1 or len(rows[0]) != 1:
                raise Refused("a scalar table of %s values" % [len(r) for r in rows])
            return (), [], vals[0]
        variables, tindex = self.template(tname)
        axes = []
        for k, v in enumerate(variables, 1):
            m = re.search(r"(?<![\w.])index_%d\s*\(([^)]*)\)" % k, tbody)
            entries = numbers(m.group(1)) if m else tindex[k]
            scale = self.time if v == SLEW else self.cap
            axes.append([e * scale for e in entries])
        want = [len(axes[0])] if len(variables) == 1 else [len(axes[1])] * len(axes[0])
        if [len(r) for r in rows] != want:
            raise Refused("values in rows of %s; the axes want rows of %s" % ([len(r) for r in rows], want))
        return tuple(variables), axes, rows


def place(axis, x):
    """(k, w): x lies between axis[k] and axis[k+1] at weight w in [0, 1]; the first interval that holds it. None
    when x is outside. An axis of one entry holds only that entry (k 0, w 0)."""
    if len(axis) == 1:
        return (0, F(0)) if x == axis[0] else None
    for k in range(len(axis) - 1):
        if axis[k] <= x <= axis[k + 1]:
            return k, (x - axis[k]) / (axis[k + 1] - axis[k])
    return None


def interpolate(variables, axes, values, slew_ps, load_ff):
    """The table's value at (slew, load), exactly, or the list of (variable, value, end) of the axes passed.

    A point is at an end when its float equals the float nearest that end (the call's numbers are floats): such a
    point is inside; anything beyond is outside."""
    if not variables:
        return values
    asked = {SLEW: F(slew_ps), LOAD: F(load_ff)}
    spots, passed = [], []
    for v, axis in zip(variables, axes):
        x = asked[v]
        lo, hi = float(axis[0]), float(axis[-1])
        xf = float(x)
        if xf < lo:
            passed.append((v, xf, lo))
            continue
        if xf > hi:
            passed.append((v, xf, hi))
            continue
        x = min(max(x, axis[0]), axis[-1]) if xf in (lo, hi) else x   # at an end, the end itself
        spots.append(place(axis, x))
    if passed:
        return passed
    if len(variables) == 1:
        (k, w), = spots
        row = values[0]
        return row[k] if w == 0 else (1 - w) * row[k] + w * row[k + 1]
    (i, a), (j, b) = spots
    v = values
    def at(p, q):
        return v[p][q]
    total = (1 - a) * (1 - b) * at(i, j)
    if b != 0:
        total += (1 - a) * b * at(i, j + 1)
    if a != 0:
        total += a * (1 - b) * at(i + 1, j)
        if b != 0:
            total += a * b * at(i + 1, j + 1)
    return total
