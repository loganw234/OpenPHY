"""Parcel A's reader of Liberty timing files.

    lookup(path, cell, output_pin, related_pin, table, input_transition_ps, load_ff) -> ps
    pin_capacitance_ff(path, cell, pin) -> fF
    OutsideTableError          raised by lookup for a point beyond either axis of the table

`path` is a Liberty file, gzip text (`.lib.gz`, known by its first two bytes, not by its name) or plain text. The
reader is written from the Liberty format as the kits' own files show it (tools/profile/README.md says what it
reads and what it refuses); it shares no code with any other reader of the tree.

How a file is read. The whole text is scanned once for its braces, skipping quoted strings and /* */ comments, so
that every group's closing brace is known. The library group is then read statement by statement; each `cell`
group is passed over by its closing brace and read only when asked for. A statement is a group
(`name (args) { ... }`), a simple attribute (`name : value ;`) or a complex attribute (`name (args) ;`). A backslash
at the end of a line joins it to the next, outside a string and inside one.

How a table is read. A table group names its template (`cell_rise (TEMPLATE) {`); the template's `variable_1` and
`variable_2` say which axis is the input transition and which the output load; the table's own `index_1` and
`index_2` are its axes, and the template's are used only where the table has none. `values` holds one quoted string
(a row) per entry of `index_1`, each row one value per entry of `index_2`; rows of other lengths, or another number
of rows, are refused even when the total is right. Only the four tables of the contract (cell_rise, cell_fall,
rise_transition, fall_transition) are read; any other name is refused. A value between entries is read by straight
lines in each axis (bilinear interpolation); a value exactly at an entry is that entry. Nothing beyond the first or
the last entry of an axis is answered.

Units. The call is in ps and fF. The file's `time_unit` and `capacitive_load_unit` say what its numbers are; every
number of the table asked for is converted to the call's units from its own decimal text (Python's decimal module),
so that an end of an axis given in the call's units is that end exactly.
"""
import bisect
import decimal
import gzip
import re

AXIS_SLEW = "input_net_transition"
AXIS_LOAD = "total_output_net_capacitance"
AXIS_UNIT = {AXIS_SLEW: "ps", AXIS_LOAD: "fF"}
# the four tables of the contract (gate A's README, "What the parcel must provide"); any other name is refused
TABLES = ("cell_rise", "cell_fall", "rise_transition", "fall_transition")

# ps in one of each time unit this reader reads (s, ms, us, ns, ps, fs), and fF in one of each capacitance unit it reads
# (pf, ff); any other unit is refused. tests/test_forms.py holds each against the second reader's table and by hand values
TIME_PS = {"s": decimal.Decimal("1e12"), "ms": decimal.Decimal("1e9"), "us": decimal.Decimal("1e6"),
           "ns": decimal.Decimal("1e3"), "ps": decimal.Decimal("1"), "fs": decimal.Decimal("1e-3")}
CAP_FF = {"pf": decimal.Decimal("1e3"), "ff": decimal.Decimal("1")}


class LibertyError(Exception):
    """A file that this reader cannot read, or a question that the file cannot answer, named."""


class OutsideTableError(LibertyError):
    """A lookup beyond an axis of the table. The message names the cell, the table, the variable of each axis passed
    (and of no other axis), the value asked for and the end of the axis it passed, in the units of the call."""


# ------------------------------------------------------------------ text

def read_text(path):
    """The file's text: gunzipped when it begins with gzip's two bytes, decoded as UTF-8 (a byte that is not UTF-8
    becomes U+FFFD; the files' names and numbers are ASCII)."""
    with open(path, "rb") as f:
        data = f.read()
    if data[:2] == b"\x1f\x8b":
        data = gzip.decompress(data)
    return data.decode("utf-8", "replace")


def line_of(text, pos):
    return text.count("\n", 0, pos) + 1


_BRACES = re.compile(r'"(?:[^"\\]|\\.)*"|/\*.*?\*/|[{}]', re.S)


def brace_pairs(text):
    """{offset of each '{': offset of its '}'}, braces in strings and comments left out."""
    stack, pairs = [], {}
    for m in _BRACES.finditer(text):
        c = text[m.start()]
        if c == "{":
            stack.append(m.start())
        elif c == "}":
            if not stack:
                raise LibertyError("a '}' at line %d closes no group" % line_of(text, m.start()))
            pairs[stack.pop()] = m.start()
    if stack:
        raise LibertyError("the group opened at line %d is never closed" % line_of(text, stack[-1]))
    return pairs


_TOKEN = re.compile(r"""
    (?P<ws>(?:\s|\\[ \t]*\r?\n)+)                # blanks; a backslash ending a line joins it to the next
  | (?P<com>/\*.*?\*/)                           # a comment
  | (?P<str>"(?:[^"\\]|\\.)*")                   # a quoted string
  | (?P<punct>[{}():;,])
  | (?P<word>(?:[^\s{}():;,"\\/]|/(?!\*))+)      # a name, a number, a unit, anything else unquoted
""", re.S | re.X)


_JOIN = re.compile(r"\\[ \t]*\r?\n")


class Token(object):
    __slots__ = ("kind", "text", "pos", "newline_before")

    def __init__(self, kind, text, pos, newline_before):
        self.kind, self.text, self.pos, self.newline_before = kind, text, pos, newline_before


def unquote(s):
    """A quoted string's text: the quotes off, a backslash-newline inside it removed, an escaped quote a quote."""
    body = s[1:-1]
    body = _JOIN.sub("", body)
    return body.replace('\\"', '"')


class Lexer(object):
    def __init__(self, text, pos=0):
        self.text = text
        self.pos = pos
        self.peeked = None

    def _read(self):
        text, n = self.text, len(self.text)
        newline = False
        while self.pos < n:
            m = _TOKEN.match(text, self.pos)
            if m is None:
                raise LibertyError("unreadable text at line %d: %r" % (line_of(text, self.pos), text[self.pos:self.pos + 20]))
            self.pos = m.end()
            kind = m.lastgroup
            if kind == "ws":
                # a line ended by a backslash goes on in the next: that newline does not end a statement
                newline = newline or ("\n" in _JOIN.sub("", m.group()))
                continue
            if kind == "com":
                newline = newline or ("\n" in m.group())
                continue
            if kind == "str":
                return Token("str", unquote(m.group()), m.start(), newline)
            return Token(kind, m.group(), m.start(), newline)
        return None

    def peek(self):
        if self.peeked is None:
            self.peeked = self._read()
        return self.peeked

    def next(self):
        t = self.peek()
        self.peeked = None
        return t

    def expect(self, text):
        t = self.next()
        if t is None or t.kind != "punct" or t.text != text:
            where = "the end of the file" if t is None else "line %d (%r)" % (line_of(self.text, t.pos), t.text)
            raise LibertyError("expected '%s' at %s" % (text, where))
        return t

    def jump(self, pos):
        self.pos = pos
        self.peeked = None


# ------------------------------------------------------------------ statements

class Group(object):
    """One group: its kind (cell, pin, timing, cell_rise, ...), its arguments, its simple attributes
    ({name: [value, ...]}), its complex attributes ({name: [[arg, ...], ...]}) and its groups, in file order."""

    def __init__(self, kind, args, text, pos):
        self.kind, self.args, self.text, self.pos = kind, args, text, pos
        self.simple = {}
        self.complex = {}
        self.groups = []

    @property
    def line(self):
        """The line the group's name stands on (counted only when a message needs it)."""
        return line_of(self.text, self.pos)

    def name(self):
        return self.args[0] if self.args else ""

    def names(self):
        """Every name the group's arguments give (`pin (A, B)` names A and B)."""
        out = []
        for a in self.args:
            out.extend(x for x in re.split(r"[\s,]+", a) if x)
        return out

    def one(self, attr, default=None):
        """The value of a simple attribute that must stand once (or default when it is absent)."""
        vals = self.simple.get(attr)
        if not vals:
            return default
        if len(vals) > 1:
            raise LibertyError("%s %s (line %d) gives '%s' %d times" % (self.kind, self.name(), self.line, attr, len(vals)))
        return vals[0]

    def sub(self, kind):
        return [g for g in self.groups if g.kind == kind]


def read_args(lex):
    """The arguments between '(' (already read) and ')': each argument the text of its tokens, comma-separated."""
    args, cur = [], []
    while True:
        t = lex.next()
        if t is None:
            raise LibertyError("an argument list is never closed")
        if t.kind == "punct" and t.text == ")":
            if cur or args:
                args.append(" ".join(cur))
            return args
        if t.kind == "punct" and t.text == ",":
            args.append(" ".join(cur))
            cur = []
            continue
        if t.kind == "punct":
            raise LibertyError("'%s' inside an argument list at line %d" % (t.text, line_of(lex.text, t.pos)))
        cur.append(t.text)


def read_body(lex, group, skip=None):
    """The statements of a group whose '{' has been read, up to its '}'. skip: (kind, pairs, found) where a group of
    that kind is not read but noted in found as (group, offset of its '{') and passed over by its brace."""
    while True:
        t = lex.next()
        if t is None:
            raise LibertyError("%s %s (line %d) is never closed" % (group.kind, group.name(), group.line))
        if t.kind == "punct" and t.text == "}":
            return
        if t.kind == "punct" and t.text == ";":
            continue                      # a stray semicolon
        if t.kind != "word":
            raise LibertyError("a statement cannot begin with %r (line %d)" % (t.text, line_of(lex.text, t.pos)))
        name = t.text
        nxt = lex.next()
        if nxt is not None and nxt.kind == "punct" and nxt.text == ":":
            vals = []
            while True:
                v = lex.peek()
                if v is None:
                    raise LibertyError("the attribute %s at line %d has no end" % (name, line_of(lex.text, t.pos)))
                if v.kind == "punct" and v.text == ";":
                    lex.next()
                    break
                if v.kind == "punct" and v.text == "}":
                    break                 # the last attribute of a group, its semicolon left out
                if vals and v.newline_before:
                    break                 # a new line begins a new statement when the semicolon was left out
                if v.kind == "punct":
                    raise LibertyError("'%s' in the value of %s at line %d" % (v.text, name, line_of(lex.text, t.pos)))
                vals.append(lex.next().text)
            group.simple.setdefault(name, []).append(" ".join(vals))
        elif nxt is not None and nxt.kind == "punct" and nxt.text == "(":
            args = read_args(lex)
            after = lex.peek()
            if after is not None and after.kind == "punct" and after.text == "{":
                brace = lex.next()
                g = Group(name, args, lex.text, t.pos)
                group.groups.append(g)
                if skip is not None and name == skip[0]:
                    skip[2].append((g, brace.pos))
                    lex.jump(skip[1][brace.pos] + 1)
                else:
                    read_body(lex, g)
            else:
                if after is not None and after.kind == "punct" and after.text == ";":
                    lex.next()
                group.complex.setdefault(name, []).append(args)
        else:
            what = "the end of the file" if nxt is None else repr(nxt.text)
            raise LibertyError("%s at line %d is followed by %s, not ':' or '('" % (name, line_of(lex.text, t.pos), what))


# ------------------------------------------------------------------ numbers

def numbers_of(text, where):
    """The numbers of a list such as "0.0186, 0.0966" as Decimals."""
    out = []
    for piece in re.split(r"[\s,]+", text.strip()):
        if not piece:
            continue
        try:
            d = decimal.Decimal(piece)
        except decimal.InvalidOperation:
            raise LibertyError("%s: %r is not a number" % (where, piece))
        if not d.is_finite():
            raise LibertyError("%s: %r is not a finite number" % (where, piece))
        out.append(d)
    return out


def number_of(text, where):
    got = numbers_of(text, where)
    if len(got) != 1:
        raise LibertyError("%s: %r is not one number" % (where, text))
    return got[0]


# ------------------------------------------------------------------ the library

class Table(object):
    """One table, its axes and values in the units of the call (ps, fF; values in ps)."""

    def __init__(self, cell, name, variables, axes, values):
        self.cell, self.name = cell, name
        self.variables = variables      # (), (v1,) or (v1, v2): which quantity each axis is
        self.axes = axes                # one list of floats per variable, in ps or fF
        self.values = values            # nested lists: values[i][j] for axes[0][i], axes[1][j]; a scalar for ()

    def at(self, input_transition_ps, load_ff):
        asked = {AXIS_SLEW: float(input_transition_ps), AXIS_LOAD: float(load_ff)}
        places = []
        outside = []
        for var, axis in zip(self.variables, self.axes):
            x = asked[var]
            if x != x:
                raise LibertyError("%s %s: the %s asked for is not a number" % (self.cell, self.name, var))
            if x < axis[0]:
                outside.append((var, x, "below", axis[0], "first"))
            elif x > axis[-1]:
                outside.append((var, x, "above", axis[-1], "last"))
            else:
                places.append(place(axis, x))
        if outside:
            # each number in the shortest decimal that reads back as the same float (repr): a value one float beyond
            # an end does not print as the end
            raise OutsideTableError("%s %s: %s; the reader does not extrapolate or clamp" % (self.cell, self.name, "; ".join(
                "%s %r %s is %s the table's axis, whose %s entry is %r %s" % (var, x, AXIS_UNIT[var], side, which, end, AXIS_UNIT[var])
                for var, x, side, end, which in outside)))
        if not self.variables:
            return self.values
        if len(self.variables) == 1:
            (i, t), = places
            row = self.values[0]
            return row[i] if t == 0.0 else (1.0 - t) * row[i] + t * row[i + 1]
        (i, t), (j, u) = places
        v = self.values
        if t == 0.0 and u == 0.0:
            return v[i][j]
        if t == 0.0:
            return (1.0 - u) * v[i][j] + u * v[i][j + 1]
        if u == 0.0:
            return (1.0 - t) * v[i][j] + t * v[i + 1][j]
        return ((1.0 - t) * (1.0 - u) * v[i][j] + t * (1.0 - u) * v[i + 1][j]
                + (1.0 - t) * u * v[i][j + 1] + t * u * v[i + 1][j + 1])


def place(axis, x):
    """(i, t) with x = axis[i] + t * (axis[i+1] - axis[i]), 0 <= t <= 1; x inside the axis. At an entry t is 0 (the
    last entry is reached as t = 1 of the last interval); an axis of one entry is (0, 0.0) at that entry."""
    n = len(axis)
    if n == 1:
        return 0, 0.0
    i = bisect.bisect_right(axis, x) - 1
    if i >= n - 1:
        i = n - 2
    if x == axis[i]:
        return i, 0.0
    if x == axis[i + 1]:
        return i, 1.0
    return i, (x - axis[i]) / (axis[i + 1] - axis[i])


class Library(object):
    """A Liberty file, read once: its library-level statements, its templates and where each cell stands."""

    def __init__(self, path):
        self.path = path
        self.text = read_text(path)
        self.pairs = brace_pairs(self.text)
        lex = Lexer(self.text)
        t = lex.next()
        if t is None or t.kind != "word" or t.text != "library":
            raise LibertyError("%s does not begin with a library group" % path)
        lex.expect("(")
        args = read_args(lex)
        lex.expect("{")
        self.group = Group("library", args, self.text, t.pos)
        found = []
        read_body(lex, self.group, skip=("cell", self.pairs, found))
        if lex.next() is not None:
            raise LibertyError("%s holds text after its library group" % path)
        # a name given twice is refused when it is asked for, not before: a file is read whatever else it holds
        self.cell_places = {}
        for g, pos in found:
            self.cell_places.setdefault(g.name(), []).append((g, pos))
        self.cells_read = {}
        self.templates = {}
        for g in self.group.sub("lu_table_template"):
            self.templates.setdefault(g.name(), []).append(g)

    # -- the library's own statements

    def attr(self, name, default=None):
        return self.group.one(name, default)

    def time_ps(self):
        """ps in one of the file's time units."""
        text = self.attr("time_unit", "1ns")
        m = re.match(r"^\s*([0-9.]*)\s*([a-zA-Z]+)\s*$", text)
        if not m or m.group(2).lower() not in TIME_PS:
            raise LibertyError("%s: time_unit %r is not a unit this reader knows (%s)" % (self.path, text, ", ".join(sorted(TIME_PS))))
        k = decimal.Decimal(m.group(1)) if m.group(1) else decimal.Decimal(1)
        return k * TIME_PS[m.group(2).lower()]

    def cap_ff(self):
        """fF in one of the file's capacitance units."""
        got = self.group.complex.get("capacitive_load_unit")
        if not got:
            raise LibertyError("%s has no capacitive_load_unit" % self.path)
        if len(got) > 1:
            raise LibertyError("%s gives capacitive_load_unit %d times" % (self.path, len(got)))
        args = got[0]
        if len(args) != 2 or args[1].strip().lower() not in CAP_FF:
            raise LibertyError("%s: capacitive_load_unit %r is not (number, pf) or (number, ff)" % (self.path, args))
        return number_of(args[0], "capacitive_load_unit") * CAP_FF[args[1].strip().lower()]

    def number(self, name):
        """A library-level simple attribute that is a number (nom_voltage, nom_temperature, ...)."""
        v = self.attr(name)
        if v is None:
            raise LibertyError("%s has no %s" % (self.path, name))
        return float(number_of(v, name))

    # -- cells

    def cell_names(self):
        return list(self.cell_places)

    def cell(self, name):
        if name not in self.cells_read:
            if name not in self.cell_places:
                raise LibertyError("%s has no cell named %s" % (self.path, name))
            if len(self.cell_places[name]) > 1:
                raise LibertyError("%s has %d cells named %s (lines %s)" % (self.path, len(self.cell_places[name]), name,
                                                                            ", ".join(str(g.line) for g, _ in self.cell_places[name])))
            (g, pos), = self.cell_places[name]
            lex = Lexer(self.text, pos + 1)
            read_body(lex, g)
            self.cells_read[name] = g
        return self.cells_read[name]

    def pin(self, cell, pin):
        c = self.cell(cell)
        got = [g for g in c.sub("pin") if pin in g.names()]
        if not got:
            raise LibertyError("cell %s has no pin named %s (its pins: %s)" % (cell, pin, ", ".join(n for g in c.sub("pin") for n in g.names())))
        if len(got) > 1:
            raise LibertyError("cell %s has %d pin groups named %s" % (cell, len(got), pin))
        return got[0]

    def arc(self, cell, output_pin, related_pin, table):
        """The timing group of the output pin whose related_pin names the input and that holds the table. Where several
        do: the one with no `when` condition if there is exactly one; else refused, by name."""
        p = self.pin(cell, output_pin)
        cands = []
        for g in p.sub("timing"):
            rel = g.one("related_pin")
            if rel is None or related_pin not in rel.split():
                continue
            if g.sub(table):
                cands.append(g)
        if not cands:
            raise LibertyError("cell %s pin %s has no timing group related to %s that holds %s" % (cell, output_pin, related_pin, table))
        if len(cands) == 1:
            return cands[0]
        plain = [g for g in cands if g.one("when") is None]
        if len(plain) == 1:
            return plain[0]
        raise LibertyError("cell %s pin %s has %d timing groups related to %s that hold %s (when: %s), and %d of them have no "
                           "condition; the reader does not choose" % (cell, output_pin, len(cands), related_pin, table,
                                                                     ", ".join(repr(g.one("when")) for g in cands), len(plain)))

    def table(self, cell, output_pin, related_pin, table):
        if table not in TABLES:
            raise LibertyError("%s: the table %r is not one of %s; the reader reads only those" % (cell, table, ", ".join(TABLES)))
        g = self.arc(cell, output_pin, related_pin, table)
        tabs = g.sub(table)
        if len(tabs) != 1:
            raise LibertyError("cell %s pin %s: the timing group related to %s holds %d %s tables" % (cell, output_pin, related_pin, len(tabs), table))
        t = tabs[0]
        where = "%s %s (line %d)" % (cell, table, t.line)
        tname = t.name()
        if tname == "scalar":
            variables, index = (), {}
        else:
            tmpls = self.templates.get(tname)
            if not tmpls:
                raise LibertyError("%s names the template %r, which the library does not define as an lu_table_template" % (where, tname))
            if len(tmpls) > 1:
                raise LibertyError("%s names the template %r, which the library defines %d times" % (where, tname, len(tmpls)))
            tmpl = tmpls[0]
            variables = []
            for k in (1, 2, 3):
                v = tmpl.one("variable_%d" % k)
                if v is not None:
                    if len(variables) != k - 1:
                        raise LibertyError("%s: the template %s gives variable_%d without variable_%d" % (where, tname, k, k - 1))
                    variables.append(v)
            if len(variables) > 2:
                raise LibertyError("%s: the template %s has three variables; the reader reads tables of two at most" % (where, tname))
            for v in variables:
                if v not in AXIS_UNIT:
                    raise LibertyError("%s: the template %s has the variable %s; the reader knows only %s and %s"
                                       % (where, tname, v, AXIS_SLEW, AXIS_LOAD))
            if len(set(variables)) != len(variables):
                raise LibertyError("%s: the template %s names one variable twice" % (where, tname))
            index = {}
            for k in range(1, len(variables) + 1):
                key = "index_%d" % k
                own = t.complex.get(key) or tmpl.complex.get(key)
                if not own:
                    raise LibertyError("%s: no %s in the table or its template %s" % (where, key, tname))
                if len(own) > 1:
                    raise LibertyError("%s: %s is given %d times" % (where, key, len(own)))
                index[k] = numbers_of(",".join(own[0]), "%s %s" % (where, key))
            extra = [k for k in ("index_1", "index_2", "index_3") if t.complex.get(k) and int(k[-1]) > len(variables)]
            if extra:
                raise LibertyError("%s: the table gives %s, which its template %s has no variable for" % (where, ", ".join(extra), tname))
        variables = tuple(variables)
        scale = {AXIS_SLEW: self.time_ps()}
        if AXIS_LOAD in variables:
            scale[AXIS_LOAD] = self.cap_ff()
        axes = []
        for k, v in enumerate(variables, 1):
            entries = index[k]
            if not entries:
                raise LibertyError("%s: index_%d is empty" % (where, k))
            for a, b in zip(entries, entries[1:]):
                if not a < b:
                    raise LibertyError("%s: index_%d does not rise (%s then %s)" % (where, k, a, b))
            axes.append([float(e * scale[v]) for e in entries])
        vals = t.complex.get("values")
        if not vals or len(vals) != 1:
            raise LibertyError("%s: %s values" % (where, "no" if not vals else "%d sets of" % len(vals)))
        # each argument of values (a quoted string) is a row
        rows = [numbers_of(r, where + " values") for r in vals[0]]
        flat = [x for r in rows for x in r]
        tps = self.time_ps()
        shape = [len(a) for a in axes]
        # a row for each entry of index_1, each with a value for each entry of index_2; a table of one axis is one row,
        # a scalar table one row of one value: too few or too many values, and rows of other lengths even when the
        # total is right, are refused (until round 2 only the total was checked: WPA's finding 5)
        n_rows, n_cols = (shape[0], shape[1]) if len(shape) == 2 else (1, shape[0] if shape else 1)
        if len(rows) != n_rows or any(len(r) != n_cols for r in rows):
            raise LibertyError("%s: %d values in %d strings (of %s); axes of %s entries want %d strings of %d"
                               % (where, len(flat), len(rows), ", ".join(str(len(r)) for r in rows),
                                  " by ".join(str(n) for n in shape) or "no", n_rows, n_cols))
        conv = [float(x * tps) for x in flat]
        if not variables:
            values = conv[0]
        elif len(variables) == 1:
            values = [conv]
        else:
            values = [conv[i * shape[1]:(i + 1) * shape[1]] for i in range(shape[0])]
        return Table(cell, table, variables, axes, values)

    def lookup(self, cell, output_pin, related_pin, table, input_transition_ps, load_ff):
        return self.table(cell, output_pin, related_pin, table).at(input_transition_ps, load_ff)

    def pin_capacitance_ff(self, cell, pin):
        p = self.pin(cell, pin)
        v = p.one("capacitance")
        if v is None:
            raise LibertyError("cell %s pin %s has no capacitance" % (cell, pin))
        return float(number_of(v, "cell %s pin %s capacitance" % (cell, pin)) * self.cap_ff())


# ------------------------------------------------------------------ the contract's three names

def lookup(path, cell, output_pin, related_pin, table, input_transition_ps, load_ff):
    """The value of one delay or slew table of one timing arc, in ps, by bilinear interpolation; the input transition in
    ps and the load in fF. OutsideTableError for a point beyond either axis."""
    return Library(path).lookup(cell, output_pin, related_pin, table, input_transition_ps, load_ff)


def pin_capacitance_ff(path, cell, pin):
    """The `capacitance` of the named pin of the named cell, in fF."""
    return Library(path).pin_capacitance_ff(cell, pin)
