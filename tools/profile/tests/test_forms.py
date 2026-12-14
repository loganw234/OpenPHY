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
cell_fall holds twice these values, rise_transition three times, fall_transition four times, so that a table read for
another is seen; the NAND's arc from B holds A's plus 100 ps, so that an arc read for another is seen. The inverter's
input is 2 fF, the NAND's A 2 fF and B 2.5 fF.
"""
import decimal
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
    out = ["        %s (%s) {" % (kind, q(tmpl, quoted))]
    if own_index:
        a, b = (S, L) if order == "sl" else (L, S)
        da, db = (tdiv, cdiv) if order == "sl" else (cdiv, tdiv)
        out.append('          index_1 ("%s");%s' % (", ".join(dec(x, da) for x in a), (" " + COMMENTS[0]) if comments else ""))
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
    elif tmpl_index == "real":
        a, b = (S, L) if order == "sl" else (L, S)
        da, db = (tdiv, cdiv) if order == "sl" else (cdiv, tdiv)
        i1, i2 = ", ".join(dec(x, da) for x in a), ", ".join(dec(x, db) for x in b)
    else:
        raise ValueError(tmpl_index)
    out += ['    index_1 ("%s");' % i1, '    index_2 ("%s");' % i2, "  }"]
    return "\n".join(out)


def library(time_unit='"1ns"', tdiv=1000, cap_unit="(1, pf)", cdiv=1000, order="sl", tmpl_index="placeholder", own_index=True,
            layout="ihp", comments=False, quoted=False):
    """The text of the library of the module's docstring, in the form asked for."""
    cm = (lambda k: "  " + COMMENTS[k]) if comments else (lambda k: "")
    tables_a = "\n".join(table_text(k, "TA", order, own_index, layout, tdiv, cdiv, 0, quoted, comments) for k in MULT)
    tables_b = "\n".join(table_text(k, "TA", order, own_index, layout, tdiv, cdiv, B_OFFSET, quoted, comments) for k in MULT)
    pin_q = (lambda n: '"%s"' % n) if quoted else (lambda n: n)
    text = "\n".join([
        cm(0),
        "library (%s) {%s" % (q("forms", quoted), cm(4)),
        "  delay_model : table_lookup;",
        "  time_unit : %s;%s" % (time_unit, cm(2)),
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
        """Every hand point, every table, every arc; and the second reader's answer the same where asked."""
        two = C.second()
        S2 = two.SecondLibrary(path) if second else None
        n = 0
        for cell, inp, offset in ARCS:
            for table, mult in MULT.items():
                for (s, l), want in HAND:
                    want_t = want * mult + offset
                    got = self.lib.lookup(path, cell, "Y", inp, table, s, l)
                    self.assertAlmostEqual(got, want_t, delta=1e-9 * max(1.0, abs(want_t)),
                                           msg="%s: %s %s->Y %s at (%r, %r)" % (label, cell, inp, table, s, l))
                    if S2 is not None:
                        variables, axes, values = S2.table(cell, "Y", inp, table)
                        w2 = two.interpolate(variables, axes, values, s, l)
                        self.assertAlmostEqual(float(w2), want_t, delta=1e-9 * max(1.0, abs(want_t)),
                                               msg="second reader, %s: %s %s %s at (%r, %r)" % (label, cell, inp, table, s, l))
                    n += 1
        for cell, pin, want in (("inv", "A", 2.0), ("nand", "A", 2.0), ("nand", "B", 2.5)):
            got = self.lib.pin_capacitance_ff(path, cell, pin)
            self.assertAlmostEqual(got, want, delta=1e-12, msg="%s: %s pin %s capacitance" % (label, cell, pin))
        return n

    def outside(self, path, label):
        """Each end of each axis passed, near (1 percent) and far, and one step of a float; the message as the contract
        asks; and the ends themselves answered."""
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
                with self.assertRaises(self.lib.OutsideTableError, msg="%s: (%r, %r) %s" % (label, s, l, table)) as cm:
                    self.lib.lookup(path, "nand", "Y", "B", table, s, l)
                faults = C.message_faults(str(cm.exception), "nand", table, passed)
                self.assertEqual(faults, [], "%s: (%r, %r) %s: %r" % (label, s, l, table, str(cm.exception)))
        for s, l in ((10.0, 1.0), (10.0, 7.0), (40.0, 1.0), (40.0, 7.0), (10.0, 5.0), (40.0, 5.0), (20.0, 1.0), (20.0, 7.0)):
            self.lib.lookup(path, "nand", "Y", "B", "cell_rise", s, l)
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

    def test_units_other_than_1ns_and_1pf(self):
        """Each figure written in the file's own units; the call is in ps and fF whatever they are. The outside messages
        give the value and the end in ps and fF."""
        units = (('"1ps"', 1, "(1, ff)", 1), ('"10ps"', 10, "(10, ff)", 10), ('"100ps"', 100, '(1, "ff")', 1),
                 ("1us", 10 ** 6, '(1.0000000000, "pf")', 1000), ('"1ns"', 1000, "(1,pf)", 1000), ('"1ps"', 1, "(1, pf)", 1000),
                 ("1ns", 1000, "(100, ff)", 100))
        for i, (tu, td, cu, cd) in enumerate(units):
            for order in ("sl", "ls"):
                p = self.write("units_%d_%s.lib" % (i, order), library(time_unit=tu, tdiv=td, cap_unit=cu, cdiv=cd, order=order))
                self.hand(p, "units %s %s %s" % (tu, cu, order))
                self.outside(p, "units %s %s %s" % (tu, cu, order))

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
        self.assertEqual(self.lib.pin_capacitance_ff(p, "nand", "A"), 2.5)
        self.assertEqual(self.lib.pin_capacitance_ff(p, "nand", "B"), 2.5)
        self.assertAlmostEqual(self.lib.lookup(p, "nand", "Y", "B", "cell_rise", 30, 5), 144.0, delta=1e-9)
        self.assertAlmostEqual(self.lib.lookup(p, "nand", "Y", "A", "cell_rise", 30, 5), 44.0, delta=1e-9)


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

    def test_one_axis_of_slew(self):
        """Interpolated along its one axis; the load is not read: any load, even one no table holds, gives the same."""
        p = self.write("one.lib", ONE_AXIS)
        for load in (0.0, 5.0, -3.0, 1e9):
            self.assertAlmostEqual(self.lib.lookup(p, "c", "Y", "A", "cell_rise", 15, load), 13.0, delta=1e-9)
            self.assertAlmostEqual(self.lib.lookup(p, "c", "Y", "A", "cell_rise", 40, load), 30.0, delta=1e-9)
            self.assertAlmostEqual(self.lib.lookup(p, "c", "Y", "A", "cell_rise", 10, load), 10.0, delta=1e-9)
            self.assertAlmostEqual(self.lib.lookup(p, "c", "Y", "A", "cell_rise", 30, load), 23.0, delta=1e-9)
        for s, end in ((41.0, 40.0), (9.0, 10.0)):
            with self.assertRaises(self.lib.OutsideTableError) as cm:
                self.lib.lookup(p, "c", "Y", "A", "cell_rise", s, 5.0)
            self.assertEqual(C.message_faults(str(cm.exception), "c", "cell_rise", [(SLEW, s, end)]), [], str(cm.exception))

    def test_one_axis_of_load(self):
        p = self.write("one.lib", ONE_AXIS)
        for slew in (0.0, 15.0, 1e9):
            self.assertAlmostEqual(self.lib.lookup(p, "c", "Y", "A", "cell_fall", slew, 2), 12.0, delta=1e-9)
            self.assertAlmostEqual(self.lib.lookup(p, "c", "Y", "A", "cell_fall", slew, 5), 22.0, delta=1e-9)
        for l, end in ((7.5, 7.0), (0.5, 1.0)):
            with self.assertRaises(self.lib.OutsideTableError) as cm:
                self.lib.lookup(p, "c", "Y", "A", "cell_fall", 15.0, l)
            self.assertEqual(C.message_faults(str(cm.exception), "c", "cell_fall", [(LOAD, l, end)]), [], str(cm.exception))

    def test_scalar(self):
        """A scalar table is its one value at every point: it has no axis to pass."""
        p = self.write("one.lib", ONE_AXIS)
        for s, l in ((15, 2), (0, 0), (1e6, 1e6)):
            self.assertAlmostEqual(self.lib.lookup(p, "c", "Y", "A", "rise_transition", s, l), 50.0, delta=1e-9)

    def test_the_second_reader_agrees(self):
        two = C.second()
        p = self.write("one.lib", ONE_AXIS)
        S2 = two.SecondLibrary(p)
        for table, s, l in (("cell_rise", 15, 99), ("cell_fall", 99, 5), ("rise_transition", 1, 1), ("fall_transition", 15, 2)):
            variables, axes, values = S2.table("c", "Y", "A", table)
            self.assertAlmostEqual(self.lib.lookup(p, "c", "Y", "A", table, s, l), float(two.interpolate(variables, axes, values, s, l)), delta=1e-9)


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
        self.assertAlmostEqual(self.lib.lookup(p, "c", "Y", "A", "cell_rise", 10, 1), 10.0, delta=1e-9)
        two = C.second()
        S2 = two.SecondLibrary(p)
        variables, axes, values = S2.table("c", "Y", "A", "cell_rise")
        self.assertAlmostEqual(float(two.interpolate(variables, axes, values, 10, 1)), 10.0, delta=1e-9)

    def test_conditional_arcs_alone_are_refused_by_name(self):
        p = self.write("w2.lib", WHEN % "\n".join([arc("B", 0.5), arc("!B", 0.9)]))
        with self.assertRaises(self.lib.LibertyError) as cm:
            self.lib.lookup(p, "c", "Y", "A", "cell_rise", 10, 1)
        self.assertNotIsInstance(cm.exception, self.lib.OutsideTableError)
        self.assertIn("when", str(cm.exception))

    def test_one_conditional_arc_alone_is_read(self):
        p = self.write("w3.lib", WHEN % arc("B", 0.5))
        self.assertAlmostEqual(self.lib.lookup(p, "c", "Y", "A", "cell_rise", 10, 1), 500.0, delta=1e-9)

    def test_two_arcs_with_no_condition_are_refused(self):
        p = self.write("w4.lib", WHEN % "\n".join([arc(None, 0.01), arc(None, 0.02)]))
        with self.assertRaises(self.lib.LibertyError) as cm:
            self.lib.lookup(p, "c", "Y", "A", "cell_rise", 10, 1)
        self.assertNotIsInstance(cm.exception, self.lib.OutsideTableError)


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
            with self.assertRaises(self.lib.LibertyError, msg=what) as cm:
                if call == "lookup":
                    self.lib.lookup(p, *args)
                else:
                    self.lib.pin_capacitance_ff(p, *args)
            self.assertNotIsInstance(cm.exception, self.lib.OutsideTableError, what)
            self.assertTrue(str(cm.exception).strip(), what)
            seen.append(what)
        self.assertEqual(len(seen), len(REFUSALS))

    def test_the_good_mini_file_is_read(self):
        """The file every refusal changes, unchanged, answers: each refusal above is its change's."""
        p = self.write("good.lib", mini())
        self.assertAlmostEqual(self.lib.lookup(p, "c", "Y", "A", "cell_rise", 15, 2), 25.0, delta=1e-9)
        self.assertEqual(self.lib.pin_capacitance_ff(p, "c", "A"), 2.0)

    def test_text_that_is_no_liberty_is_refused(self):
        for what, text in (("a brace never closed", mini()[:-3]), ("a closing brace too many", mini() + "}\n"),
                           ("not a library", "cell (c) { }\n"), ("a '//' comment", "// a line comment\n" + mini()),
                           ("a comment never closed", mini().replace("cell (c) {", "/* cell (c) {", 1)),
                           ("a string never closed", mini().replace('"1ns"', '"1ns', 1))):
            p = self.write("bad.lib", text)
            with self.assertRaises(self.lib.LibertyError, msg=what):
                self.lib.lookup(p, "c", "Y", "A", "cell_rise", 15, 2)


if __name__ == "__main__":
    unittest.main()
