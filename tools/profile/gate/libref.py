"""The gate's own reader of Liberty tables, and its own text edits of a timing file.

This is not the parcel's tool and shares no code with it. It exists for three jobs the gate has to do itself:

* work the reference delay of the profile at the typical and fast corners (the slow corner's is also worked by
  hand in authority.json; at the other two corners this reader is what the gate compares the profile with);
* make the two control copies of a timing file (a table doubled; a table with its axes exchanged);
* open a timing file, plain or gzipped, as lines.

The reader is held to the lead's hand lookups: check 1 of the gate fails if this reader and the hand worksheet
disagree at any of the 21 points, so a mistake here shows up before it is used.

It handles what the three kits' files hold and no more: delays and slews in ns, loads in pF, a lookup table
template that names the two variables, a table that carries its own two index lines, one `timing` group per
related pin for the cells the gate asks about.
"""
import bisect
import gzip
import io
import re

TABLES = ("cell_rise", "cell_fall", "rise_transition", "fall_transition")


def read_lines(path):
    """The file's text split at newlines (LF), decompressed if its name ends in .gz."""
    opener = gzip.open if path.endswith(".gz") else open
    with opener(path, "rb") as f:
        raw = f.read()
    text = raw.decode("utf-8")
    return text.split("\n")


def write_lines(path, lines):
    """Write lines back, gzipped if the name says so. The gzip header carries no name and no time."""
    data = "\n".join(lines).encode("utf-8")
    if path.endswith(".gz"):
        with open(path, "wb") as raw:
            with gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0, compresslevel=6) as g:
                g.write(data)
    else:
        with open(path, "wb") as f:
            f.write(data)


def _unquote(name):
    return name.strip().strip('"')


def find_cell(lines, cell):
    pat = re.compile(r"^\s*cell\s*\(\s*\"?%s\"?\s*\)" % re.escape(cell))
    hits = [i for i, l in enumerate(lines) if pat.match(l)]
    if len(hits) != 1:
        raise LookupError("cell %s: %d matches" % (cell, len(hits)))
    return hits[0]


def block_end(lines, start):
    """Index of the line holding the brace that closes the group opened on `start`."""
    depth = 0
    for j in range(start, len(lines)):
        depth += lines[j].count("{") - lines[j].count("}")
        if depth == 0 and j > start or (depth == 0 and "{" in lines[j] and "}" in lines[j]):
            return j
    raise LookupError("group opened at line %d is not closed" % (start + 1))


def find_table(lines, cell, output_pin, related_pin, table):
    """The line of `table (` in the timing group of `cell` whose related_pin is `related_pin`, under output pin."""
    c = find_cell(lines, cell)
    end = block_end(lines, c)
    pin_pat = re.compile(r"^\s*pin\s*\(\s*\"?%s\"?\s*\)" % re.escape(output_pin))
    pins = [i for i in range(c, end) if pin_pat.match(lines[i])]
    if len(pins) != 1:
        raise LookupError("%s: %d pins named %s" % (cell, len(pins), output_pin))
    p_end = block_end(lines, pins[0])
    found = []
    i = pins[0]
    while i < p_end:
        if re.match(r"^\s*timing\s*\(\s*\)", lines[i]):
            t_end = block_end(lines, i)
            rel = [lines[j] for j in range(i, t_end) if re.match(r"^\s*related_pin\s*:", lines[j])]
            if len(rel) == 1 and re.search(r"[\"\s:]%s\s*[\";]" % re.escape(related_pin), rel[0] + ";"):
                for j in range(i, t_end):
                    if re.match(r"^\s*%s\s*\(" % table, lines[j]):
                        found.append(j)
            i = t_end
        i += 1
    if len(found) != 1:
        raise LookupError("%s %s %s->%s: %d tables" % (cell, table, related_pin, output_pin, len(found)))
    return found[0]


def table_at(lines, t):
    """(template name, variable_1, variable_2, index_1, index_2, rows) of the table whose header is on line t."""
    m = re.match(r"^\s*\w+\s*\(\s*\"?([\w]+)\"?\s*\)", lines[t])
    tname = m.group(1)
    t_end = block_end(lines, t)
    body = "\n".join(lines[t:t_end + 1])
    i1 = [float(x) for x in re.search(r"index_1\s*\(\s*\"([^\"]*)\"", body).group(1).split(",")]
    i2 = [float(x) for x in re.search(r"index_2\s*\(\s*\"([^\"]*)\"", body).group(1).split(",")]
    vals = re.search(r"values\s*\((.*?)\)\s*;", body, re.S).group(1)
    rows = [[float(x) for x in r.split(",")] for r in re.findall(r"\"([^\"]*)\"", vals)]
    pat = re.compile(r"^\s*lu_table_template\s*\(\s*\"?%s\"?\s*\)" % re.escape(tname))
    tl = [i for i, l in enumerate(lines) if pat.match(l)]
    if len(tl) != 1:
        raise LookupError("template %s: %d matches" % (tname, len(tl)))
    v1 = re.search(r":\s*\"?(\w+)\"?", next(lines[k] for k in range(tl[0], tl[0] + 4) if re.match(r"^\s*variable_1", lines[k]))).group(1)
    v2 = re.search(r":\s*\"?(\w+)\"?", next(lines[k] for k in range(tl[0], tl[0] + 4) if re.match(r"^\s*variable_2", lines[k]))).group(1)
    return tname, v1, v2, i1, i2, rows


def bilinear(i1, i2, rows, x, y):
    if not (i1[0] <= x <= i1[-1] and i2[0] <= y <= i2[-1]):
        raise ValueError("outside the table")
    a = min(len(i1) - 2, bisect.bisect_right(i1, x) - 1)
    b = min(len(i2) - 2, bisect.bisect_right(i2, y) - 1)
    t = (x - i1[a]) / (i1[a + 1] - i1[a])
    u = (y - i2[b]) / (i2[b + 1] - i2[b])
    return ((1 - t) * (1 - u) * rows[a][b] + (1 - t) * u * rows[a][b + 1]
            + t * (1 - u) * rows[a + 1][b] + t * u * rows[a + 1][b + 1])


THRESHOLDS = ("input_threshold_pct_rise", "input_threshold_pct_fall", "output_threshold_pct_rise", "output_threshold_pct_fall",
              "slew_lower_threshold_pct_rise", "slew_lower_threshold_pct_fall", "slew_upper_threshold_pct_rise",
              "slew_upper_threshold_pct_fall", "slew_derate_from_library")


def thresholds_of(lines):
    """{attribute: number} for each of THRESHOLDS, read from the library's header (the lines before the first cell)."""
    first = next((i for i, l in enumerate(lines) if re.match(r"^\s*cell\s*\(", l)), len(lines))
    out = {}
    for name in THRESHOLDS:
        pat = re.compile(r"^\s*%s\s*:\s*\"?([-+0-9.eE]+)\"?\s*;" % name)
        hits = [float(m.group(1)) for m in (pat.match(l) for l in lines[:first]) if m]
        if len(hits) != 1:
            raise LookupError("the library header holds %s %d times" % (name, len(hits)))
        out[name] = hits[0]
    return out


class Lib(object):
    """A timing file held as lines, with lookups in ns and pF."""

    def __init__(self, path):
        self.path = path
        self.lines = read_lines(path)
        self._tables = {}

    def lookup_ns(self, cell, output_pin, related_pin, table, slew_ns, load_pf):
        key = (cell, output_pin, related_pin, table)
        if key not in self._tables:
            self._tables[key] = table_at(self.lines, find_table(self.lines, cell, output_pin, related_pin, table))
        tname, v1, v2, i1, i2, rows = self._tables[key]
        if (v1, v2) == ("input_net_transition", "total_output_net_capacitance"):
            return bilinear(i1, i2, rows, slew_ns, load_pf)
        if (v1, v2) == ("total_output_net_capacitance", "input_net_transition"):
            return bilinear(i1, i2, rows, load_pf, slew_ns)
        raise LookupError("template %s has variables %s and %s" % (tname, v1, v2))

    def pin_capacitance_pf(self, cell, pin):
        c = find_cell(self.lines, cell)
        end = block_end(self.lines, c)
        pat = re.compile(r"^\s*pin\s*\(\s*\"?%s\"?\s*\)" % re.escape(pin))
        p = [i for i in range(c, end) if pat.match(self.lines[i])]
        if len(p) != 1:
            raise LookupError("%s: %d pins named %s" % (cell, len(p), pin))
        for j in range(p[0], block_end(self.lines, p[0])):
            m = re.match(r"^\s*capacitance\s*:\s*([-+0-9.eE]+)\s*;", self.lines[j])
            if m:
                return float(m.group(1))
        raise LookupError("%s pin %s has no capacitance" % (cell, pin))

    def thresholds(self):
        """The file's own measurement thresholds, from the library's header (before the first cell): each attribute of
        THRESHOLDS once, as a number; percent of the supply for the thresholds. Refused by name if one is absent or twice."""
        return thresholds_of(self.lines)

    def grid_cell(self, cell, out_pin, in_pin, table, slew_ns, load_pf):
        """The table cell (two slew entries by two load entries) that bilinear reading uses at (slew, load): a list of
        four (slew_ns, load_pf, value_ns), slew-major, read from the table's own index lines whichever way round its
        template has them."""
        key = (cell, out_pin, in_pin, table)
        if key not in self._tables:
            self._tables[key] = table_at(self.lines, find_table(self.lines, cell, out_pin, in_pin, table))
        tname, v1, v2, i1, i2, rows = self._tables[key]
        if (v1, v2) == ("input_net_transition", "total_output_net_capacitance"):
            sl, ld, at = i1, i2, (lambda a, b: rows[a][b])
        elif (v1, v2) == ("total_output_net_capacitance", "input_net_transition"):
            sl, ld, at = i2, i1, (lambda a, b: rows[b][a])
        else:
            raise LookupError("template %s has variables %s and %s" % (tname, v1, v2))
        if not (sl[0] <= slew_ns <= sl[-1] and ld[0] <= load_pf <= ld[-1]):
            raise ValueError("outside the table")
        a = min(len(sl) - 2, bisect.bisect_right(sl, slew_ns) - 1)
        b = min(len(ld) - 2, bisect.bisect_right(ld, load_pf) - 1)
        return [(sl[a + i], ld[b + j], at(a + i, b + j)) for i in (0, 1) for j in (0, 1)]

    def fixed_point_fo4(self, cell, in_pin, out_pin, fanout=4):
        """The contract's gate delay in ps, with the slews: (delay_ps, rise_slew_ps, fall_slew_ps, load_ff)."""
        load = fanout * self.pin_capacitance_pf(cell, in_pin)
        sr = sf = 0.1
        for _ in range(200):
            nr = self.lookup_ns(cell, out_pin, in_pin, "rise_transition", sf, load)
            nf = self.lookup_ns(cell, out_pin, in_pin, "fall_transition", nr, load)
            done = abs(nr - sr) < 1e-12 and abs(nf - sf) < 1e-12
            sr, sf = nr, nf
            if done:
                break
        d = 0.5 * (self.lookup_ns(cell, out_pin, in_pin, "cell_rise", sf, load) + self.lookup_ns(cell, out_pin, in_pin, "cell_fall", sr, load))
        return d * 1000.0, sr * 1000.0, sf * 1000.0, load * 1000.0


# ------------------------------------------------------------------ the two control copies

_NUM = re.compile(r"[-+]?(?:[0-9]*\.[0-9]+|[0-9]+\.?)(?:[eE][-+]?[0-9]+)?")


def _values_span(lines, t):
    """(first, last) line numbers of the rows of `values` of the table at t, and whether the rows share the values line."""
    t_end = block_end(lines, t)
    v0 = next(k for k in range(t, t_end) if re.search(r"\bvalues\s*\(", lines[k]))
    rows = []
    k = v0
    while k <= t_end:
        if "\"" in lines[k]:
            rows.append(k)
        if re.search(r"\)\s*;", lines[k]) and k >= v0 and (k > v0 or "\"" in lines[k]):
            break
        k += 1
    return rows


def double_table(lines, cell, output_pin, related_pin, table):
    """A copy of the lines with every value of the named table doubled. Nothing else changes."""
    out = list(lines)
    t = find_table(out, cell, output_pin, related_pin, table)
    for k in _values_span(out, t):
        out[k] = re.sub(r"\"([^\"]*)\"", lambda m: "\"" + ", ".join(repr(2.0 * float(x)) for x in m.group(1).split(",")) + "\"", out[k])
    return out


def exchange_axes(lines, cell, output_pin, related_pin, table):
    """A copy in which the named table has its two axes in the other order.

    A new template is added after the old one (the old one stays, for every other table): the same two index
    lines exchanged, variable_1 and variable_2 exchanged. The table is pointed at it, its two index lines are
    exchanged, and its values are transposed. Values are moved as the file's own strings, never reformatted.
    """
    out = list(lines)
    t = find_table(out, cell, output_pin, related_pin, table)
    m = re.match(r"^(\s*\w+\s*\(\s*)(\"?)([\w]+)(\"?)(\s*\)\s*\{.*)$", out[t])
    old = m.group(3)
    new = old + "_T"
    # the template
    pat = re.compile(r"^\s*lu_table_template\s*\(\s*\"?%s\"?\s*\)" % re.escape(old))
    tl = [i for i, l in enumerate(out) if pat.match(l)]
    if len(tl) != 1:
        raise LookupError("template %s: %d matches" % (old, len(tl)))
    t_end = block_end(out, tl[0])
    tpl = out[tl[0]:t_end + 1]
    tpl = [l.replace(old, new) if pat.match(l) else l for l in tpl]
    iv1 = next(i for i, l in enumerate(tpl) if re.match(r"^\s*variable_1", l))
    iv2 = next(i for i, l in enumerate(tpl) if re.match(r"^\s*variable_2", l))
    ii1 = next(i for i, l in enumerate(tpl) if re.match(r"^\s*index_1", l))
    ii2 = next(i for i, l in enumerate(tpl) if re.match(r"^\s*index_2", l))

    def swap_rhs(a, b):
        ra = re.match(r"^(\s*\w+)(.*)$", tpl[a]).group(2)
        rb = re.match(r"^(\s*\w+)(.*)$", tpl[b]).group(2)
        la = re.match(r"^(\s*\w+)", tpl[a]).group(1)
        lb = re.match(r"^(\s*\w+)", tpl[b]).group(1)
        tpl[a] = la + rb
        tpl[b] = lb + ra
    swap_rhs(iv1, iv2)
    swap_rhs(ii1, ii2)
    # the table: point it at the new template, exchange its index lines, transpose its values
    t_end2 = block_end(out, t)
    out[t] = m.group(1) + m.group(2) + new + m.group(4) + m.group(5)
    j1 = next(k for k in range(t, t_end2) if re.match(r"^\s*index_1", out[k]))
    j2 = next(k for k in range(t, t_end2) if re.match(r"^\s*index_2", out[k]))
    la = re.match(r"^(\s*\w+)", out[j1]).group(1)
    lb = re.match(r"^(\s*\w+)", out[j2]).group(1)
    ra = out[j1][len(la):]
    rb = out[j2][len(lb):]
    out[j1] = la + rb
    out[j2] = lb + ra
    rows = _values_span(out, t)
    grid = [re.search(r"\"([^\"]*)\"", out[k]).group(1).split(",") for k in rows]
    n, mcols = len(grid), len(grid[0])
    if len(rows) != mcols:
        raise LookupError("the table has %d rows and %d columns: the copy would change its shape" % (n, mcols))
    tr = [[grid[i][j] for i in range(n)] for j in range(mcols)]
    for k, newrow in zip(rows, tr):
        sep = ", " if ", " in re.search(r"\"([^\"]*)\"", out[k]).group(1) else ","
        out[k] = re.sub(r"\"[^\"]*\"", lambda _m, r=newrow, s=sep: "\"" + s.join(x.strip() for x in r) + "\"", out[k], count=1)
    # the new template goes right after the old one
    return out[:t_end + 1] + [""] + tpl + out[t_end + 1:]
