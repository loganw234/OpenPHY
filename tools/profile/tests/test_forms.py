"""liberty.py on legal Liberty that the pinned kits' files do not hold, each case a small file written here.

One physical table stands behind most cases. Slew entries 10, 20, 40 ps; load entries 1, 3, 7 fF; values in ps, rows
by slew:
                 1 fF   3 fF   7 fF
      10 ps       10     14     30
      20 ps       16     22     44
      40 ps       30     40     70
Its values at seven points, worked by hand (bilinear in the grid cell that holds the point; t along the slew, u along
the load):
  (30, 5):   cell 20-40 x 3-7, t 0.5,  u 0.5:  (22 + 40 + 44 + 70) / 4                           = 44.0
  (15, 2):   cell 10-20 x 1-3, t 0.5,  u 0.5:  (10 + 16 + 14 + 22) / 4                           = 15.5
  (20, 5):   on the 20 ps entry, u 0.5:        (22 + 44) / 2                                     = 33.0
  (40, 7):   the last entries of both axes                                                     = 70.0
  (10, 1):   the first entries of both axes                                                    = 10.0
  (25, 6):   cell 20-40 x 3-7, t 0.25, u 0.75: .75*.25*22 + .25*.25*40 + .75*.75*44 + .25*.75*70 = 44.5
  (35, 1.5): cell 20-40 x 1-3, t 0.75, u 0.25: .25*.75*16 + .75*.75*30 + .25*.25*22 + .75*.25*40 = 28.75
Those seven (HAND) were worked by PA. Two more points (HAND_PA2), worked by PA2 in the second round: the first where a
shortcut of the reader's sum is taken that none of the seven reaches; the second an entry of both axes inside the grid,
whose shortcut (both weights 0) the seven reach only at (10, 1), the grid's corner:
  (35, 3):   cell 20-40 x 3-7, t 0.75, u 0 (on the 3 fF entry, between slews): .25*22 + .75*40       = 35.5
  (20, 3):   on the 20 ps and the 3 fF entries, an entry inside the grid                           = 22.0
and the eight points at the ends of the axes that the outside cases answer (ENDS, also PA2's), each on an entry of one
axis or both:
  (10, 1) = 10;  (10, 7) = 30;  (40, 1) = 30;  (40, 7) = 70;  the grid's four corners
  (10, 5):   on the 10 ps entry, u 0.5:  (14 + 30) / 2 = 22.0;  (40, 5): on the 40 ps entry, u 0.5: (40 + 70) / 2 = 55.0
  (20, 1):   the grid point 16;  (20, 7): the grid point 44
cell_fall holds twice these values, rise_transition three times, fall_transition four times, so that a table read for
another is seen; the NAND's arc from B holds A's plus 100 ps, so that an arc read for another is seen. The inverter's
input is 2 fF, the NAND's A 2 fF and B 2.5 fF.

Tables that are not square (NotSquare), worked by PA2: two slews by three loads, the rows of slew 10 and 40 above
(slews 10, 40; loads 1, 3, 7; rows 10 14 30 and 30 40 70); and three slews by two loads, the columns of load 1 and 7
(slews 10, 20, 40; loads 1, 7; rows 10 30, 16 44, 30 70). Their hand values are in RECT_2x3 and RECT_3x2 below, each
with its working.

Every call of the tool that must answer is made through pa_common.must, and every refusal through
pa_common.must_refuse: a broken reader that raises where it should answer, or raises the wrong error, fails an
assertion of the test (tests/breaks.py counts only that as a catch).
"""
import decimal
import fractions
import gzip
import math
import os
import re
import shutil
import tempfile
import unittest

import pa_common as C

S = (10, 20, 40)
L = (1, 3, 7)
V = ((10, 14, 30), (16, 22, 44), (30, 40, 70))
HAND = (((30, 5), 44.0), ((15, 2), 15.5), ((20, 5), 33.0), ((40, 7), 70.0), ((10, 1), 10.0), ((25, 6), 44.5), ((35, 1.5), 28.75))
HAND_PA2 = (((35, 3), 35.5), ((20, 3), 22.0))
ENDS = (((10, 1), 10.0), ((10, 7), 30.0), ((40, 1), 30.0), ((40, 7), 70.0), ((10, 5), 22.0), ((40, 5), 55.0), ((20, 1), 16.0),
        ((20, 7), 44.0))
MULT = {"cell_rise": 1, "cell_fall": 2, "rise_transition": 3, "fall_transition": 4}
B_OFFSET = 100
SLEW, LOAD = C.SLEW_VAR, C.LOAD_VAR
COMMENTS = ["/* a comment { with braces } ; and \"a quote */", "/* over\n   two lines */", "/* outer /* not nested */",
            "/**/", "/* ; : ( ) */", "/* a lone { brace */"]


def dec(x, div):
    """The file's text of a figure x (ps or fF) in a unit of div ps or fF."""
    d = decimal.Decimal(str(x)) / decimal.Decimal(str(div))
    s = format(d.normalize(), "f")
    return s


def q(name, quoted):
    return '"%s"' % name if quoted else name


def rows_text(order, mult, offset, tdiv):
    if order == "sl":
        grid = [[V[i][j] for j in range(3)] for i in range(3)]
    else:
        grid = [[V[i][j] for i in range(3)] for j in range(3)]
    return ['"%s"' % ", ".join(dec(v * mult + offset, tdiv) for v in row) for row in grid]


def values_text(rows, layout, comments):
    if layout == "ihp":
        sep = (", " + COMMENTS[3] + " \\\n          ") if comments else ", \\\n          "
        return "values ( \\\n          " + sep.join(rows) + " \\\n        );"
    if layout == "sky":
        return "values(" + ", \\\n          ".join(rows) + ");"
    if layout == "gf":
        return "values(" + ",\\\n".join(rows) + ");"
    if layout == "one":
        return "values (" + ", ".join(rows) + ");"
    raise ValueError(layout)


def table_text(kind, tmpl, order, own_index, layout, tdiv, cdiv, offset, quoted, comments):
    """own_index: True for both index lines of the table's own, False for none, "1" or "2" for that one only."""
    out = ["        %s (%s) {" % (kind, q(tmpl, quoted))]
    if own_index:
        a, b = (S, L) if order == "sl" else (L, S)
        da, db = (tdiv, cdiv) if order == "sl" else (cdiv, tdiv)
        if own_index in (True, "1"):
            out.append('          index_1 ("%s");%s' % (", ".join(dec(x, da) for x in a), (" " + COMMENTS[0]) if comments else ""))
        if own_index in (True, "2"):
            out.append('          index_2 ("%s");' % ", ".join(dec(x, db) for x in b))
    out.append("          " + values_text(rows_text(order, MULT[kind], offset, tdiv), layout, comments))
    out.append("        }")
    if comments:
        out.append("        " + COMMENTS[1])
    return "\n".join(out)


def template_text(name, order, tmpl_index, tdiv, cdiv, quoted):
    v = (SLEW, LOAD) if order == "sl" else (LOAD, SLEW)
    out = ["  lu_table_template (%s) {" % q(name, quoted), "    variable_1 : %s;" % v[0], "    variable_2 : %s;" % v[1]]
    if tmpl_index == "placeholder":
        i1 = i2 = "1, 2, 3"
    elif tmpl_index == "placeholder7":
        i1 = i2 = "1, 2, 3, 4, 5, 6, 7"
    elif tmpl_index in ("real", "placeholder1", "placeholder2"):
        # "placeholder1": index_1 a placeholder and index_2 real; "placeholder2" the other way (PA2's)
        a, b = (S, L) if order == "sl" else (L, S)
        da, db = (tdiv, cdiv) if order == "sl" else (cdiv, tdiv)
        i1, i2 = ", ".join(dec(x, da) for x in a), ", ".join(dec(x, db) for x in b)
        if tmpl_index == "placeholder1":
            i1 = "1, 2, 3"
        if tmpl_index == "placeholder2":
            i2 = "1, 2, 3"
    else:
        raise ValueError(tmpl_index)
    out += ['    index_1 ("%s");' % i1, '    index_2 ("%s");' % i2, "  }"]
    return "\n".join(out)


def library(time_unit='"1ns"', tdiv=1000, cap_unit="(1, pf)", cdiv=1000, order="sl", tmpl_index="placeholder", own_index=True,
            layout="ihp", comments=False, quoted=False):
    """The text of the library of the module's docstring, in the form asked for (time_unit None: no time_unit line)."""
    cm = (lambda k: "  " + COMMENTS[k]) if comments else (lambda k: "")
    tables_a = "\n".join(table_text(k, "TA", order, own_index, layout, tdiv, cdiv, 0, quoted, comments) for k in MULT)
    tables_b = "\n".join(table_text(k, "TA", order, own_index, layout, tdiv, cdiv, B_OFFSET, quoted, comments) for k in MULT)
    pin_q = (lambda n: '"%s"' % n) if quoted else (lambda n: n)
    text = "\n".join([
        cm(0),
        "library (%s) {%s" % (q("forms", quoted), cm(4)),
        "  delay_model : table_lookup;",
        ("  time_unit : %s;%s" % (time_unit, cm(2))) if time_unit is not None else cm(2),
        "  capacitive_load_unit %s;" % cap_unit,
        "  nom_voltage : 1.2;",
        cm(1),
        template_text("TA", order, tmpl_index, tdiv, cdiv, quoted),
        "  cell (%s) {" % q("inv", quoted),
        "    area : 1;" + cm(3),
        "    pin (%s) { direction : input; capacitance : %s; }" % (pin_q("A"), dec(2, cdiv)),
        "    pin (%s) {" % pin_q("Y"),
        "      direction : output;",
        '      function : "!A";',
        "      timing () {",
        '        related_pin : "A";',
        tables_a,
        "      }",
        "    }",
        "  }",
        "  cell (%s) {%s" % (q("nand", quoted), cm(5)),
        "    pin (%s) { direction : input; capacitance : %s; }" % (pin_q("A"), dec(2, cdiv)),
        "    pin (%s) { direction : input; capacitance : %s; }" % (pin_q("B"), dec(2.5, cdiv)),
        "    pin (%s) {" % pin_q("Y"),
        "      direction : output;",
        '      function : "!(A&B)";',
        "      timing () {",
        '        related_pin : "A";',
        tables_a,
        "      }",
        "      timing () {",
        tables_b,
        '        related_pin : "B";' + cm(2),
        "      }",
        "    }",
        "  }",
        "}",
        cm(1),
        ""])
    return text


ARCS = (("inv", "A", 0), ("nand", "A", 0), ("nand", "B", B_OFFSET))


class Base(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="pa-forms-")
        self.lib = C.tool("liberty")

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def write(self, name, text, gz=False):
        path = os.path.join(self.dir, name)
        data = text.encode("utf-8")
        if gz:
            data = gzip.compress(data, mtime=0)
        with open(path, "wb") as f:
            f.write(data)
        return path

    def hand(self, path, label, second=True):
        """Every hand point (PA's seven and PA2's two), every table, every arc; and the second reader's answer the same
        where asked."""
        two = C.second()
        S2 = two.SecondLibrary(path) if second else None
        n = 0
        for cell, inp, offset in ARCS:
            for table, mult in MULT.items():
                for (s, l), want in HAND + HAND_PA2:
                    want_t = want * mult + offset
                    where = "%s: %s %s->Y %s at (%r, %r)" % (label, cell, inp, table, s, l)
                    got = C.must(self, where, self.lib.lookup, path, cell, "Y", inp, table, s, l)
                    self.assertAlmostEqual(got, want_t, delta=1e-9 * max(1.0, abs(want_t)), msg=where)
                    if S2 is not None:
                        variables, axes, values = S2.table(cell, "Y", inp, table)
                        w2 = two.interpolate(variables, axes, values, s, l)
                        self.assertAlmostEqual(float(w2), want_t, delta=1e-9 * max(1.0, abs(want_t)),
                                               msg="second reader, %s: %s %s %s at (%r, %r)" % (label, cell, inp, table, s, l))
                    n += 1
        for cell, pin, want in (("inv", "A", 2.0), ("nand", "A", 2.0), ("nand", "B", 2.5)):
            where = "%s: %s pin %s capacitance" % (label, cell, pin)
            got = C.must(self, where, self.lib.pin_capacitance_ff, path, cell, pin)
            self.assertAlmostEqual(got, want, delta=1e-12, msg=where)
        return n

    def outside(self, path, label):
        """Each end of each axis passed, near (1 percent) and far, and one step of a float; the message as the contract
        asks; the eight points at the ends (ENDS) answered with their hand values, and a point one float step inside
        each end answered with the end's value (within 1e-9 of it), in every table of the NAND's arc from B."""
        cases = []
        for s in (math.nextafter(10.0, -math.inf), 9.9, 5.0):
            cases.append(((s, 5.0), [(SLEW, s, 10.0)]))
        for s in (math.nextafter(40.0, math.inf), 40.4, 80.0):
            cases.append(((s, 5.0), [(SLEW, s, 40.0)]))
        for l in (math.nextafter(1.0, -math.inf), 0.99, 0.5):
            cases.append(((20.0, l), [(LOAD, l, 1.0)]))
        for l in (math.nextafter(7.0, math.inf), 7.07, 14.0):
            cases.append(((20.0, l), [(LOAD, l, 7.0)]))
        cases.append(((80.0, 14.0), [(SLEW, 80.0, 40.0), (LOAD, 14.0, 7.0)]))
        for (s, l), passed in cases:
            for table in MULT:
                where = "%s: (%r, %r) %s" % (label, s, l, table)
                exc = C.must_refuse(self, self.lib.OutsideTableError, where, self.lib.lookup, path, "nand", "Y", "B", table, s, l)
                faults = C.message_faults(str(exc), "nand", table, passed)
                self.assertEqual(faults, [], "%s: %r" % (where, str(exc)))
        inside = (((math.nextafter(10.0, math.inf), 5.0), 22.0), ((math.nextafter(40.0, -math.inf), 5.0), 55.0),
                  ((20.0, math.nextafter(1.0, math.inf)), 16.0), ((20.0, math.nextafter(7.0, -math.inf)), 44.0))
        for table, mult in MULT.items():
            for (s, l), want in ENDS + inside:
                want_t = want * mult + B_OFFSET
                where = "%s: nand B->Y %s at the end point (%r, %r)" % (label, table, s, l)
                got = C.must(self, where, self.lib.lookup, path, "nand", "Y", "B", table, s, l)
                self.assertAlmostEqual(got, want_t, delta=1e-9 * max(1.0, abs(want_t)), msg=where)
        return len(cases)


class Forms(Base):

    def test_layouts_of_the_three_kits_and_one_line(self):
        for layout in ("ihp", "sky", "gf", "one"):
            p = self.write("layout_%s.lib" % layout, library(layout=layout))
            self.hand(p, "layout " + layout)
            self.outside(p, "layout " + layout)

    def test_axes_in_the_other_order(self):
        """The template's variable_1 is the load: the table's index_1 holds loads, its rows run over loads."""
        for layout in ("ihp", "sky", "one"):
            p = self.write("swapped_%s.lib" % layout, library(order="ls", layout=layout))
            self.hand(p, "swapped " + layout)
            self.outside(p, "swapped " + layout)

    def test_placeholder_template_indices(self):
        """The template's index lines are placeholders ("1, 2, 3" and, as sky130's, longer than the table's own axes):
        the table's own index lines are its axes."""
        for tmpl_index in ("placeholder", "placeholder7"):
            for order in ("sl", "ls"):
                p = self.write("ph_%s_%s.lib" % (tmpl_index, order), library(order=order, tmpl_index=tmpl_index))
                self.hand(p, "%s %s" % (tmpl_index, order))

    def test_template_indices_where_the_table_has_none(self):
        for order in ("sl", "ls"):
            p = self.write("tmplidx_%s.lib" % order, library(order=order, tmpl_index="real", own_index=False))
            self.hand(p, "template's index, " + order)
            self.outside(p, "template's index, " + order)

    def test_one_index_line_of_the_tables_own_and_the_other_the_templates(self):
        """The table gives one index line, the template the other (PA2's, the second round; the verifier WPA's T6 row
        4). The template's line for the axis the table gives is a placeholder ("1, 2, 3"), so a reader that took it
        would be seen; the template's other line holds the real entries, which must be taken."""
        for own in ("1", "2"):
            for order in ("sl", "ls"):
                label = "the table's index_%s, the template's other, %s" % (own, order)
                p = self.write("own%s_%s.lib" % (own, order), library(order=order, tmpl_index="placeholder" + own, own_index=own))
                self.hand(p, label)
                self.outside(p, label)

    def test_units_other_than_1ns_and_1pf(self):
        """Each figure written in the file's own units; the call is in ps and fF whatever they are. The outside messages
        give the value and the end in ps and fF. Every time unit the README names (s, ms, us, ns, ps, fs) and none (the
        default, 1ns); both capacitance units, with numbers 1, 10, 100 and 1.0000000000."""
        units = (('"1ps"', 1, "(1, ff)", 1), ('"10ps"', 10, "(10, ff)", 10), ('"100ps"', 100, '(1, "ff")', 1),
                 ("1us", 10 ** 6, '(1.0000000000, "pf")', 1000), ('"1ns"', 1000, "(1,pf)", 1000), ('"1ps"', 1, "(1, pf)", 1000),
                 ("1ns", 1000, "(100, ff)", 100),
                 # PA2's: the three units no case held before (WPA's finding 1, the lead's L1), and no time_unit at all
                 ('"1s"', 10 ** 12, "(1, pf)", 1000), ('"1ms"', 10 ** 9, "(1, ff)", 1), ('"1fs"', 0.001, "(1, pf)", 1000),
                 ("10ms", 10 ** 10, "(1, pf)", 1000), (None, 1000, "(1, pf)", 1000))
        for i, (tu, td, cu, cd) in enumerate(units):
            for order in ("sl", "ls"):
                text = library(time_unit=tu, tdiv=td, cap_unit=cu, cdiv=cd, order=order)
                if tu is None:
                    self.assertNotIn("time_unit", text)
                p = self.write("units_%d_%s.lib" % (i, order), text)
                self.hand(p, "units %s %s %s" % (tu, cu, order))
                self.outside(p, "units %s %s %s" % (tu, cu, order))

    def test_the_unit_tables_are_the_readmes_and_the_second_readers(self):
        """liberty.py's tables of units hold the units the README names (pa_common's lists, written from the units'
        definitions), each the same factor as there and as the second reader's table."""
        two = C.second()
        self.assertEqual(sorted(self.lib.TIME_PS), sorted(C.TIME_UNITS_PS))
        self.assertEqual(sorted(two.TIME), sorted(C.TIME_UNITS_PS))
        for u, ps in C.TIME_UNITS_PS.items():
            want = fractions.Fraction(decimal.Decimal(ps))
            self.assertEqual(fractions.Fraction(self.lib.TIME_PS[u]), want, u)
            self.assertEqual(two.TIME[u], want, "second reader " + u)
        self.assertEqual(sorted(self.lib.CAP_FF), sorted(C.CAP_UNITS_FF))
        self.assertEqual(sorted(two.CAP), sorted(C.CAP_UNITS_FF))
        for u, ff in C.CAP_UNITS_FF.items():
            want = fractions.Fraction(decimal.Decimal(ff))
            self.assertEqual(fractions.Fraction(self.lib.CAP_FF[u]), want, u)
            self.assertEqual(two.CAP[u], want, "second reader " + u)

    def test_comments(self):
        """/* */ comments before the library, after a brace, after attributes, between a table's rows, after an index
        line, between tables and after the library; holding braces, quotes, semicolons, a newline, a second '/*'."""
        for layout in ("ihp", "sky"):
            p = self.write("comments_%s.lib" % layout, library(comments=True, layout=layout))
            self.hand(p, "comments " + layout)
            self.outside(p, "comments " + layout)

    def test_a_comment_inside_a_string_is_text(self):
        text = library().replace('function : "!A";', 'function : "/* not a comment */ !A";')
        p = self.write("comment_in_string.lib", text)
        self.hand(p, "comment in a string")

    def test_line_continuations(self):
        """A backslash ending a line joins it to the next: in a values list (every layout above), inside a row's string,
        after an attribute's colon, with blanks between the backslash and the newline, and with CRLF line ends."""
        base = library(layout="sky")
        text = base.replace('"0.01, 0.014, 0.03"', '"0.01, \\\n0.014, \\   \n0.03"', 1)
        self.assertNotEqual(text, base)
        text = text.replace('  time_unit : "1ns";', '  time_unit : \\\n    "1ns";', 1)
        text = text.replace("direction : output;", "direction : \\  \n output;")
        # an unquoted value of two words continued on the next line: one value, "C B"
        text = text.replace('        related_pin : "B";', "        related_pin : C \\\n          B;", 1)
        self.assertIn("related_pin : C \\\n", text)
        p = self.write("continued.lib", text)
        self.hand(p, "continuations")
        p = self.write("crlf.lib", library(layout="ihp", comments=True).replace("\n", "\r\n"))
        self.hand(p, "CRLF")
        self.outside(p, "CRLF")

    def test_quoted_names(self):
        for order in ("sl", "ls"):
            p = self.write("quoted_%s.lib" % order, library(quoted=True, order=order))
            self.hand(p, "quoted " + order)

    def test_semicolons_left_out(self):
        """A simple attribute ended by its line's end, not by ';' (taken by many readers; not by the second reader, so
        the hand figures alone hold it)."""
        text = re.sub(r"(?m)^(\s*(?:direction|function|related_pin|area|delay_model|nom_voltage)\s*:\s*[^;\n]*);", r"\1", library())
        text = text.replace("direction : input; capacitance", "direction : input\n capacitance")
        self.assertNotIn("direction : output;", text)
        p = self.write("nosemi.lib", text)
        self.hand(p, "semicolons left out", second=False)

    def test_gzip_known_by_its_bytes_not_its_name(self):
        text = library()
        for name, gz in (("a.lib.gz", True), ("b.lib", True), ("c.lib.gz", False), ("d.txt", False)):
            p = self.write(name, text, gz=gz)
            self.hand(p, "gzip %s %s" % (name, gz))

    def test_a_pin_group_of_two_names_and_a_related_pin_of_two(self):
        text = library().replace("    pin (A) { direction : input; capacitance : 0.002; }\n    pin (B) { direction : input; capacitance : 0.0025; }",
                                 "    pin (A, B) { direction : input; capacitance : 0.0025; }")
        self.assertIn("pin (A, B)", text)
        text = text.replace('related_pin : "B";', 'related_pin : "C B";')
        p = self.write("twonames.lib", text)
        self.assertEqual(C.must(self, "pin A of pin (A, B)", self.lib.pin_capacitance_ff, p, "nand", "A"), 2.5)
        self.assertEqual(C.must(self, "pin B of pin (A, B)", self.lib.pin_capacitance_ff, p, "nand", "B"), 2.5)
        self.assertAlmostEqual(C.must(self, "the arc of related_pin C B", self.lib.lookup, p, "nand", "Y", "B", "cell_rise", 30, 5),
                               144.0, delta=1e-9)
        self.assertAlmostEqual(C.must(self, "the arc from A", self.lib.lookup, p, "nand", "Y", "A", "cell_rise", 30, 5), 44.0, delta=1e-9)


ONE_AXIS = """library (one) {
  time_unit : "1ns";
  capacitive_load_unit (1, pf);
  lu_table_template (T1S) { variable_1 : input_net_transition; index_1 ("1, 2, 3"); }
  lu_table_template (T1L) { variable_1 : total_output_net_capacitance; index_1 ("1, 2, 3"); }
  lu_table_template (T2) { variable_1 : input_net_transition; variable_2 : total_output_net_capacitance; index_1 ("1, 2"); index_2 ("1, 2"); }
  cell (c) {
    pin (A) { direction : input; capacitance : 0.002; }
    pin (Y) { direction : output;
      timing () { related_pin : "A";
        cell_rise (T1S) { index_1 ("0.01, 0.02, 0.04"); values ("0.010, 0.016, 0.030"); }
        cell_fall (T1L) { index_1 ("0.001, 0.003, 0.007"); values ("0.010, 0.014, 0.030"); }
        rise_transition (scalar) { values ("0.05"); }
        fall_transition (T2) { index_1 ("0.01, 0.02"); index_2 ("0.001, 0.003"); values ("0.01, 0.02", "0.03, 0.04"); }
      }
    }
  }
}
"""


class OneAxisAndScalar(Base):

    def look(self, p, table, s, l):
        return C.must(self, "c A->Y %s at (%r, %r)" % (table, s, l), self.lib.lookup, p, "c", "Y", "A", table, s, l)

    def test_one_axis_of_slew(self):
        """Interpolated along its one axis; the load is not read: any load, even one no table holds, gives the same. At
        each end, one float step inside it and beyond it (PA2's cases at the bound)."""
        p = self.write("one.lib", ONE_AXIS)
        for load in (0.0, 5.0, -3.0, 1e9):
            self.assertAlmostEqual(self.look(p, "cell_rise", 15, load), 13.0, delta=1e-9)
            self.assertAlmostEqual(self.look(p, "cell_rise", 40, load), 30.0, delta=1e-9)
            self.assertAlmostEqual(self.look(p, "cell_rise", 10, load), 10.0, delta=1e-9)
            self.assertAlmostEqual(self.look(p, "cell_rise", 30, load), 23.0, delta=1e-9)
            self.assertAlmostEqual(self.look(p, "cell_rise", math.nextafter(40.0, -math.inf), load), 30.0, delta=1e-9)
            self.assertAlmostEqual(self.look(p, "cell_rise", math.nextafter(10.0, math.inf), load), 10.0, delta=1e-9)
        for s, end in ((41.0, 40.0), (9.0, 10.0), (math.nextafter(40.0, math.inf), 40.0), (math.nextafter(10.0, -math.inf), 10.0)):
            exc = C.must_refuse(self, self.lib.OutsideTableError, "c cell_rise at slew %r" % s, self.lib.lookup, p, "c", "Y", "A", "cell_rise", s, 5.0)
            self.assertEqual(C.message_faults(str(exc), "c", "cell_rise", [(SLEW, s, end)]), [], str(exc))

    def test_one_axis_of_load(self):
        """As the slew's, along the load: inside, at each end (1 and 7 fF), one float step inside and beyond each."""
        p = self.write("one.lib", ONE_AXIS)
        for slew in (0.0, 15.0, 1e9):
            self.assertAlmostEqual(self.look(p, "cell_fall", slew, 2), 12.0, delta=1e-9)
            self.assertAlmostEqual(self.look(p, "cell_fall", slew, 5), 22.0, delta=1e-9)
            self.assertAlmostEqual(self.look(p, "cell_fall", slew, 1), 10.0, delta=1e-9)
            self.assertAlmostEqual(self.look(p, "cell_fall", slew, 7), 30.0, delta=1e-9)
            self.assertAlmostEqual(self.look(p, "cell_fall", slew, math.nextafter(1.0, math.inf)), 10.0, delta=1e-9)
            self.assertAlmostEqual(self.look(p, "cell_fall", slew, math.nextafter(7.0, -math.inf)), 30.0, delta=1e-9)
        for l, end in ((7.5, 7.0), (0.5, 1.0), (math.nextafter(7.0, math.inf), 7.0), (math.nextafter(1.0, -math.inf), 1.0)):
            exc = C.must_refuse(self, self.lib.OutsideTableError, "c cell_fall at load %r" % l, self.lib.lookup, p, "c", "Y", "A", "cell_fall", 15.0, l)
            self.assertEqual(C.message_faults(str(exc), "c", "cell_fall", [(LOAD, l, end)]), [], str(exc))

    def test_scalar(self):
        """A scalar table is its one value at every point: it has no axis to pass."""
        p = self.write("one.lib", ONE_AXIS)
        for s, l in ((15, 2), (0, 0), (1e6, 1e6)):
            self.assertAlmostEqual(self.look(p, "rise_transition", s, l), 50.0, delta=1e-9)

    def test_the_second_reader_agrees(self):
        two = C.second()
        p = self.write("one.lib", ONE_AXIS)
        S2 = two.SecondLibrary(p)
        for table, s, l in (("cell_rise", 15, 99), ("cell_fall", 99, 5), ("rise_transition", 1, 1), ("fall_transition", 15, 2)):
            variables, axes, values = S2.table("c", "Y", "A", table)
            self.assertAlmostEqual(self.look(p, table, s, l), float(two.interpolate(variables, axes, values, s, l)), delta=1e-9)


RECT_2x3 = {
    "slews": (10, 40), "loads": (1, 3, 7), "grid": ((10, 14, 30), (30, 40, 70)),
    # worked by PA2: t along the slew, u along the load
    "hand": (((25, 5), 38.5),     # t .5, u .5 in 3-7: (14 + 30 + 40 + 70) / 4
             ((40, 3), 40.0),     # a grid point of the last row
             ((25, 1), 20.0),     # on the first load, between the slews: (10 + 30) / 2
             ((10, 5), 22.0),     # on the first slew, u .5: (14 + 30) / 2
             ((40, 7), 70.0),     # the last corner
             ((32.5, 2), 29.25)),  # t .75, u .5 in 1-3: .25*.5*10 + .75*.5*30 + .25*.5*14 + .75*.5*40
}
RECT_3x2 = {
    "slews": (10, 20, 40), "loads": (1, 7), "grid": ((10, 30), (16, 44), (30, 70)),
    "hand": (((30, 4), 40.0),     # t .5 in 20-40, u .5: (16 + 44 + 30 + 70) / 4
             ((20, 7), 44.0),     # a grid point
             ((15, 1), 13.0),     # on the first load, between slews 10 and 20: (10 + 16) / 2
             ((35, 1), 26.5),     # on the first load, t .75: .25*16 + .75*30
             ((10, 2.5), 15.0),   # on the first slew, u .25: .75*10 + .25*30
             ((40, 7), 70.0)),    # the last corner
}


def rect_library(rect, order, rows=None):
    """A library of one cell c whose arc A->Y holds cell_rise as rect's table, in ns and pF, its axes in the order asked
    ("sl": variable_1 the slew, rows by slew; "ls": variable_1 the load, rows by load). rows, if given, replaces the
    quoted strings of values (a test of the refusal)."""
    slews, loads, grid = rect["slews"], rect["loads"], rect["grid"]
    if order == "sl":
        v, i1, i2, table = (SLEW, LOAD), slews, loads, grid
    else:
        v, i1, i2 = (LOAD, SLEW), loads, slews
        table = [[grid[i][j] for i in range(len(slews))] for j in range(len(loads))]
    if rows is None:
        rows = ['"%s"' % ", ".join(dec(x, 1000) for x in row) for row in table]
    return "\n".join([
        "library (r) {",
        '  time_unit : "1ns";',
        "  capacitive_load_unit (1, pf);",
        '  lu_table_template (R) { variable_1 : %s; variable_2 : %s; index_1 ("1, 2"); index_2 ("1, 2"); }' % v,
        "  cell (c) {",
        "    pin (A) { direction : input; capacitance : 0.002; }",
        "    pin (Y) { direction : output;",
        '      timing () { related_pin : "A";',
        '        cell_rise (R) { index_1 ("%s"); index_2 ("%s"); values (%s); }'
        % (", ".join(dec(x, 1000) for x in i1), ", ".join(dec(x, 1000) for x in i2), ", ".join(rows)),
        "      }",
        "    }",
        "  }",
        "}",
        ""])


class NotSquare(Base):
    """PA2's (WPA's finding 6): tables that are not square, in both axis orders, at hand points; a values list cut the
    wrong way for them is refused."""

    def test_two_slews_by_three_loads_and_three_by_two(self):
        two = C.second()
        for name, rect in (("2x3", RECT_2x3), ("3x2", RECT_3x2)):
            for order in ("sl", "ls"):
                p = self.write("rect_%s_%s.lib" % (name, order), rect_library(rect, order))
                S2 = two.SecondLibrary(p)
                variables, axes, values = S2.table("c", "Y", "A", "cell_rise")
                for (s, l), want in rect["hand"]:
                    where = "%s %s at (%r, %r)" % (name, order, s, l)
                    got = C.must(self, where, self.lib.lookup, p, "c", "Y", "A", "cell_rise", s, l)
                    self.assertAlmostEqual(got, want, delta=1e-9 * max(1.0, abs(want)), msg=where)
                    self.assertAlmostEqual(float(two.interpolate(variables, axes, values, s, l)), want, delta=1e-9 * max(1.0, abs(want)),
                                           msg="second reader, " + where)
                for s, l in ((rect["slews"][-1] * 1.01, rect["loads"][0]), (rect["slews"][0], rect["loads"][-1] * 1.01)):
                    C.must_refuse(self, self.lib.OutsideTableError, "%s %s at (%r, %r)" % (name, order, s, l),
                                  self.lib.lookup, p, "c", "Y", "A", "cell_rise", s, l)

    def test_values_cut_the_other_way_are_refused(self):
        """The 2 by 3 table's six values written as three strings of two (the shape of the table the other way round),
        and as one string: refused, with the total right."""
        flat = [dec(x, 1000) for row in RECT_2x3["grid"] for x in row]
        for what, rows in (("three strings of two", ['"%s"' % ", ".join(flat[k:k + 2]) for k in (0, 2, 4)]),
                           ("one string of six", ['"%s"' % ", ".join(flat)])):
            p = self.write("cut.lib", rect_library(RECT_2x3, "sl", rows=rows))
            exc = C.must_refuse(self, self.lib.LibertyError, what, self.lib.lookup, p, "c", "Y", "A", "cell_rise", 25, 5)
            self.assertNotIsInstance(exc, self.lib.OutsideTableError, what)


WHEN = """library (w) {
  time_unit : "1ns";
  capacitive_load_unit (1, pf);
  lu_table_template (T2) { variable_1 : input_net_transition; variable_2 : total_output_net_capacitance; index_1 ("1, 2"); index_2 ("1, 2"); }
  cell (c) {
    pin (A) { direction : input; capacitance : 0.002; }
    pin (B) { direction : input; capacitance : 0.002; }
    pin (Y) { direction : output;
%s
    }
  }
}
"""
ARC = """      timing () { related_pin : "A"; %s
        cell_rise (T2) { index_1 ("0.01, 0.02"); index_2 ("0.001, 0.003"); values ("%s, %s", "%s, %s"); }
      }"""


def arc(when, base):
    v = [base + d for d in (0.0, 0.001, 0.002, 0.003)]
    return ARC % (('when : "%s";' % when) if when else "", *("%.3f" % x for x in v))


class WhenArcs(Base):

    def test_the_arc_with_no_condition_is_read_when_there_are_several(self):
        p = self.write("w1.lib", WHEN % "\n".join([arc("B", 0.5), arc(None, 0.01), arc("!B", 0.9)]))
        self.assertAlmostEqual(C.must(self, "w1", self.lib.lookup, p, "c", "Y", "A", "cell_rise", 10, 1), 10.0, delta=1e-9)
        two = C.second()
        S2 = two.SecondLibrary(p)
        variables, axes, values = S2.table("c", "Y", "A", "cell_rise")
        self.assertAlmostEqual(float(two.interpolate(variables, axes, values, 10, 1)), 10.0, delta=1e-9)

    def test_conditional_arcs_alone_are_refused_by_name(self):
        p = self.write("w2.lib", WHEN % "\n".join([arc("B", 0.5), arc("!B", 0.9)]))
        exc = C.must_refuse(self, self.lib.LibertyError, "w2", self.lib.lookup, p, "c", "Y", "A", "cell_rise", 10, 1)
        self.assertNotIsInstance(exc, self.lib.OutsideTableError)
        self.assertIn("when", str(exc))

    def test_one_conditional_arc_alone_is_read(self):
        p = self.write("w3.lib", WHEN % arc("B", 0.5))
        self.assertAlmostEqual(C.must(self, "w3", self.lib.lookup, p, "c", "Y", "A", "cell_rise", 10, 1), 500.0, delta=1e-9)

    def test_two_arcs_with_no_condition_are_refused(self):
        p = self.write("w4.lib", WHEN % "\n".join([arc(None, 0.01), arc(None, 0.02)]))
        exc = C.must_refuse(self, self.lib.LibertyError, "w4", self.lib.lookup, p, "c", "Y", "A", "cell_rise", 10, 1)
        self.assertNotIsInstance(exc, self.lib.OutsideTableError)


MINI = """library (m) {
  time_unit : %(time_unit)s;
  %(cap)s
  lu_table_template (T) { %(vars)s index_1 ("1, 2"); index_2 ("1, 2"); }
  %(extra)s
  cell (c) {
    pin (A) { direction : input; %(pincap)s }
    pin (Y) { direction : output;
      timing () { related_pin : "A";
        cell_rise (%(tmpl)s) { %(body)s }
      }
    }
  }
  %(cells)s
}
"""
GOOD = {"time_unit": '"1ns"', "cap": "capacitive_load_unit (1, pf);",
        "vars": "variable_1 : input_net_transition; variable_2 : total_output_net_capacitance;", "extra": "",
        "pincap": "capacitance : 0.002;", "tmpl": "T", "cells": "",
        "body": 'index_1 ("0.01, 0.02"); index_2 ("0.001, 0.003"); values ("0.01, 0.02", "0.03, 0.04");'}


def mini(**changes):
    d = dict(GOOD)
    d.update(changes)
    return MINI % d


REFUSALS = (
    # (what, the file's changes, the call: lookup or pin, its arguments)
    ("an index that does not rise", {"body": 'index_1 ("0.02, 0.01"); index_2 ("0.001, 0.003"); values ("0.01, 0.02", "0.03, 0.04");'}, "lookup", ("c", "Y", "A", "cell_rise", 15, 2)),
    ("an index with an entry twice", {"body": 'index_1 ("0.01, 0.01"); index_2 ("0.001, 0.003"); values ("0.01, 0.02", "0.03, 0.04");'}, "lookup", ("c", "Y", "A", "cell_rise", 10, 2)),
    ("too few values", {"body": 'index_1 ("0.01, 0.02"); index_2 ("0.001, 0.003"); values ("0.01, 0.02", "0.03");'}, "lookup", ("c", "Y", "A", "cell_rise", 15, 2)),
    ("too many values", {"body": 'index_1 ("0.01, 0.02"); index_2 ("0.001, 0.003"); values ("0.01, 0.02, 0.05", "0.03, 0.04");'}, "lookup", ("c", "Y", "A", "cell_rise", 15, 2)),
    # PA2's three (WPA's finding 5): the total right, the rows not one quoted string of index_2's length per entry of index_1
    ("rows of unequal length, the total right", {"body": 'index_1 ("0.01, 0.02"); index_2 ("0.001, 0.003"); values ("0.01, 0.02, 0.03", "0.04");'}, "lookup", ("c", "Y", "A", "cell_rise", 15, 2)),
    ("all the values in one string", {"body": 'index_1 ("0.01, 0.02"); index_2 ("0.001, 0.003"); values ("0.01, 0.02, 0.03, 0.04");'}, "lookup", ("c", "Y", "A", "cell_rise", 15, 2)),
    ("three strings for two rows, the total right", {"body": 'index_1 ("0.01, 0.02"); index_2 ("0.001, 0.003"); values ("0.01", "0.02, 0.03", "0.04");'}, "lookup", ("c", "Y", "A", "cell_rise", 15, 2)),
    ("a value that is no number", {"body": 'index_1 ("0.01, 0.02"); index_2 ("0.001, 0.003"); values ("0.01, x", "0.03, 0.04");'}, "lookup", ("c", "Y", "A", "cell_rise", 15, 2)),
    ("a template the library does not define", {"tmpl": "NOPE"}, "lookup", ("c", "Y", "A", "cell_rise", 15, 2)),
    ("a template of another variable", {"vars": "variable_1 : related_pin_transition; variable_2 : total_output_net_capacitance;"}, "lookup", ("c", "Y", "A", "cell_rise", 15, 2)),
    ("a template of three variables", {"vars": "variable_1 : input_net_transition; variable_2 : total_output_net_capacitance; variable_3 : related_out_total_output_net_capacitance;"}, "lookup", ("c", "Y", "A", "cell_rise", 15, 2)),
    ("a template naming one variable twice", {"vars": "variable_1 : input_net_transition; variable_2 : input_net_transition;"}, "lookup", ("c", "Y", "A", "cell_rise", 15, 2)),
    ("a template defined twice", {"extra": 'lu_table_template (T) { variable_1 : input_net_transition; variable_2 : total_output_net_capacitance; index_1 ("1, 2"); index_2 ("1, 2"); }'}, "lookup", ("c", "Y", "A", "cell_rise", 15, 2)),
    ("a cell defined twice", {"cells": "cell (c) { area : 1; }"}, "lookup", ("c", "Y", "A", "cell_rise", 15, 2)),
    ("an index the template has no variable for", {"body": 'index_1 ("0.01, 0.02"); index_2 ("0.001, 0.003"); index_3 ("1, 2"); values ("0.01, 0.02", "0.03, 0.04");'}, "lookup", ("c", "Y", "A", "cell_rise", 15, 2)),
    ("a time unit this reader does not know", {"time_unit": '"1min"'}, "lookup", ("c", "Y", "A", "cell_rise", 15, 2)),
    ("no capacitive_load_unit", {"cap": ""}, "lookup", ("c", "Y", "A", "cell_rise", 15, 2)),
    ("a capacitance unit this reader does not know", {"cap": "capacitive_load_unit (1, nf);"}, "lookup", ("c", "Y", "A", "cell_rise", 15, 2)),
    ("no such cell", {}, "lookup", ("d", "Y", "A", "cell_rise", 15, 2)),
    ("no such output pin", {}, "lookup", ("c", "Z", "A", "cell_rise", 15, 2)),
    ("no arc from that input", {}, "lookup", ("c", "Y", "B", "cell_rise", 15, 2)),
    ("no such table in the arc", {}, "lookup", ("c", "Y", "A", "cell_fall", 15, 2)),
    ("a slew that is not a number", {}, "lookup", ("c", "Y", "A", "cell_rise", float("nan"), 2)),
    ("a load that is not a number", {}, "lookup", ("c", "Y", "A", "cell_rise", 15, float("nan"))),
    ("a pin with no capacitance", {"pincap": "rise_capacitance : 0.002; fall_capacitance : 0.002;"}, "pin", ("c", "A")),
    ("no such pin", {}, "pin", ("c", "Q")),
    ("a pin given twice", {"cells": ""}, "pin2", ("c", "A")),
)


class Refusals(Base):

    def test_each_refusal_is_a_named_error_and_not_outside(self):
        seen = []
        for what, changes, call, args in REFUSALS:
            text = mini(**changes)
            if call == "pin2":
                text = text.replace("pin (A) { direction : input; capacitance : 0.002; }",
                                    "pin (A) { direction : input; capacitance : 0.002; }\n    pin (A) { direction : input; capacitance : 0.003; }")
                call = "pin"
            p = self.write("refuse.lib", text)
            fn = self.lib.lookup if call == "lookup" else self.lib.pin_capacitance_ff
            exc = C.must_refuse(self, self.lib.LibertyError, what, fn, p, *args)
            self.assertNotIsInstance(exc, self.lib.OutsideTableError, what)
            self.assertTrue(str(exc).strip(), what)
            seen.append(what)
        self.assertEqual(len(seen), len(REFUSALS))
        self.assertEqual(len(REFUSALS), 27)

    def test_the_good_mini_file_is_read(self):
        """The file every refusal changes, unchanged, answers: each refusal above is its change's."""
        p = self.write("good.lib", mini())
        self.assertAlmostEqual(C.must(self, "good", self.lib.lookup, p, "c", "Y", "A", "cell_rise", 15, 2), 25.0, delta=1e-9)
        self.assertEqual(C.must(self, "good", self.lib.pin_capacitance_ff, p, "c", "A"), 2.0)

    def test_a_table_outside_the_four_is_refused_by_name(self):
        """PA2's (WPA's finding 12, T4 row 5): the arc holds a table of another name (retaining_rise, a timing table of
        Liberty that the contract does not ask), with the same body as its cell_rise; asked for by that name it is
        refused, naming it, and cell_rise beside it is still read."""
        text = mini().replace("cell_rise (%s) { %s }" % (GOOD["tmpl"], GOOD["body"]),
                              "cell_rise (%s) { %s }\n        retaining_rise (%s) { %s }" % (GOOD["tmpl"], GOOD["body"], GOOD["tmpl"], GOOD["body"]))
        self.assertIn("retaining_rise (T)", text)
        p = self.write("fifth.lib", text)
        self.assertAlmostEqual(C.must(self, "cell_rise beside it", self.lib.lookup, p, "c", "Y", "A", "cell_rise", 15, 2), 25.0, delta=1e-9)
        for name in ("retaining_rise", "rise_power", "Cell_Rise"):
            exc = C.must_refuse(self, self.lib.LibertyError, name, self.lib.lookup, p, "c", "Y", "A", name, 15, 2)
            self.assertNotIsInstance(exc, self.lib.OutsideTableError, name)
            self.assertIn(name, str(exc))

    def test_text_that_is_no_liberty_is_refused(self):
        for what, text in (("a brace never closed", mini()[:-3]), ("a closing brace too many", mini() + "}\n"),
                           ("not a library", "cell (c) { }\n"), ("a '//' comment", "// a line comment\n" + mini()),
                           ("a comment never closed", mini().replace("cell (c) {", "/* cell (c) {", 1)),
                           ("a string never closed", mini().replace('"1ns"', '"1ns', 1))):
            p = self.write("bad.lib", text)
            C.must_refuse(self, self.lib.LibertyError, what, self.lib.lookup, p, "c", "Y", "A", "cell_rise", 15, 2)


if __name__ == "__main__":
    unittest.main()
