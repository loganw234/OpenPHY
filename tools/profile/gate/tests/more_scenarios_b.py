"""The second half of the further scenarios: check 1a, 1b, 1c, the controls' own guards (3a, 3b), the gate's own reader
(libref.py), the deck text and the chain's arithmetic (sim/chain.py, moved there from the gate in round 6), the worker (toolworker.py), the tool's answers
(Tool), the escape and the bounds, the frozen files, the closing of the process. See more_scenarios.py."""
import contextlib
import copy
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import types


def slurp(path, mode="r"):
    with open(path, mode) as f:
        return f.read()


def build(h, S, B, scenario, brk, patched, runr, has, good_profile, with_data, mini_liberty):
    KIT = "ihp-sg13g2"

    # ------------------------------------------------------------------ 1a
    def run_1a(g, auth, cache, pdk=None):
        kit = g.Kit(KIT, auth, pdk or h.PDK, tempfile.mkdtemp(prefix="gateA_work_"))
        return h.run(g, g.check_1a, [kit], auth, cache)

    @scenario("worksheet_against_the_files", True)
    def s_1a(g):
        """1a judges each thing it reads in the pinned files: the manifest's hash against the worksheet's, the file's own hash, a file that is
        missing, the header's supply and temperature, the units, the LEF's hash and its quoted lines, the pin capacitance's quoted lines,
        and (through confirm_lookup_place) where a quoted lookup sits."""
        auth = copy.deepcopy(h.AUTH)
        cache = {}
        base = run_1a(g, auth, cache)
        if h.marks(base, "1a") != ["PASS"]:
            return False
        man0 = g.manifest_of(KIT)
        saved = dict(man0)
        slow_path = os.path.join(h.PDK, KIT, auth["kits"][KIT]["corners"]["slow"]["file"])
        slow_lines = cache[slow_path]
        ok = True

        def variant(sub, mutate_auth=None, mutate_man=None, mutate_cache=None, pdk=None):
            a = copy.deepcopy(h.AUTH)
            c = dict(cache)
            if mutate_auth:
                mutate_auth(a["kits"][KIT], slow_lines)
            if mutate_cache:
                mutate_cache(c)
            if mutate_man:
                man = dict(saved)
                mutate_man(man, a["kits"][KIT])
                man0.clear()
                man0.update(man)
            try:
                lines = run_1a(g, a, c, pdk)
            finally:
                man0.clear()
                man0.update(saved)
            return h.marks(lines, "1a") == ["FAIL"] and has(lines, "1a", "FAIL", sub)

        slow_file = auth["kits"][KIT]["corners"]["slow"]["file"]
        lef_file = auth["kits"][KIT]["lef"]["file"]

        def units_in_cache(index, new):
            def f(c):
                lines = list(slow_lines)
                lines[index] = new
                c[slow_path] = lines
            return f

        def units_in_quote(index, new):
            def f(k, _lines):
                for q in k["corners"]["slow"]["header_quote"]:
                    if q["line"] == index + 1:
                        q["text"] = new.strip()
            return f

        time_i = [q["line"] for q in auth["kits"][KIT]["corners"]["slow"]["header_quote"] if q["text"].startswith("time_unit")][0] - 1
        cap_i = [q["line"] for q in auth["kits"][KIT]["corners"]["slow"]["header_quote"] if q["text"].startswith("capacitive_load_unit")][0] - 1

        def man_slow(man, k):
            man[slow_file] = "0" * 64

        def both_slow(man, k):
            man[slow_file] = "2" * 64
            k["corners"]["slow"]["sha256"] = "2" * 64

        def man_lef(man, k):
            man[lef_file] = "0" * 64

        def both_lef(man, k):
            man[lef_file] = "3" * 64
            k["lef"]["sha256"] = "3" * 64

        def absent_fast(k, ls):
            k["corners"]["fast"]["file"] = "libs.ref/sg13g2_stdcell/lib/absent.lib.gz"

        def other_cell(k, ls):
            r = k["hand_lookups"][0]
            cell_l = r["quote"][0]["line"]
            prev = max(i for i in range(cell_l - 1) if re.match(r"^\s*cell\s*\(", ls[i]))
            r["quote"][0] = {"line": prev + 1, "text": ls[prev].strip()}

        def pc_moved(k, ls):
            k["pin_capacitance"]["line"] += 1

        def lef_moved(k, ls):
            k["lef"]["layer_line"] += 1

        def supply(k, ls):
            k["corners"]["slow"]["supply_v"] = 1.09

        def temp(k, ls):
            k["corners"]["slow"]["temperature_c"] = 126.0

        def both_units(i, new):
            def a(k, ls):
                units_in_quote(i, new)(k, ls)
            return a

        ok = ok and variant("the manifest's hash for", mutate_man=man_slow)
        ok = ok and variant("the file's hash is not the worksheet's", mutate_man=both_slow)
        ok = ok and variant("is not in the image", mutate_auth=absent_fast)
        ok = ok and variant("the file's own header does not say", mutate_auth=supply)
        ok = ok and variant("the file's own header does not say", mutate_auth=temp)
        ok = ok and variant("units are not ns and pF", mutate_auth=both_units(time_i, 'time_unit : "1ps";'), mutate_cache=units_in_cache(time_i, 'time_unit : "1ps";'))
        ok = ok and variant("units are not ns and pF", mutate_auth=both_units(cap_i, "capacitive_load_unit (1,ff);"),
                            mutate_cache=units_in_cache(cap_i, "capacitive_load_unit (1,ff);"))
        ok = ok and variant("technology LEF", mutate_man=man_lef)
        ok = ok and variant("technology LEF", mutate_man=both_lef)
        ok = ok and variant("worksheet quotes", mutate_auth=lef_moved)
        ok = ok and variant("worksheet quotes", mutate_auth=pc_moved)
        ok = ok and variant("another cell starts", mutate_auth=other_cell)
        return ok

    for label, old, new in (
            ("1a does not compare the manifest's hash with the worksheet's", 'if man.get(c["file"]) != c["sha256"]:', 'if False:'),
            ("1a does not hash the file", 'if sha256_of(path) != c["sha256"]:', 'if False:'),
            ("1a does not look for a missing file", 'if not os.path.isfile(path):', 'if False:'),
            ("1a does not read the header's temperature", 'if not nv or not within(float(nv.group(1)) - c["supply_v"], 1e-9) or not nt or not within(float(nt.group(1)) - c["temperature_c"], 1e-9):',
             'if not nv or not within(float(nv.group(1)) - c["supply_v"], 1e-9):'),
            ("1a does not read the header's supply", 'if not nv or not within(float(nv.group(1)) - c["supply_v"], 1e-9) or not nt or not within(float(nt.group(1)) - c["temperature_c"], 1e-9):',
             'if not nt or not within(float(nt.group(1)) - c["temperature_c"], 1e-9):'),
            ("1a does not read the time unit", r'''if not re.search(r"time_unit\s*:\s*\"?1ns", heads) or not''', 'if False or not'),
            ("1a does not read the capacitance unit", r''' or not re.search(r"capacitive_load_unit''', r''' or False and re.search(r"capacitive_load_unit'''),
            ("1a does not check where a quoted lookup sits", 'bad += confirm_lookup_place(slow, r)', 'pass'),
            ("1a does not read the pin capacitance's quoted line", '[{"line": pc["line"], "text": pc["text"]}, {"line": pc["pin_line"]', '[{"line": pc["pin_line"]'),
            ("1a does not compare the LEF's manifest hash", 'if man.get(lef["file"]) != lef["sha256"] or not os.path.isfile(lpath) or sha256_of(lpath) != lef["sha256"]:',
             'if not os.path.isfile(lpath) or sha256_of(lpath) != lef["sha256"]:'),
            ("1a does not hash the LEF", 'if man.get(lef["file"]) != lef["sha256"] or not os.path.isfile(lpath) or sha256_of(lpath) != lef["sha256"]:',
             'if man.get(lef["file"]) != lef["sha256"] or not os.path.isfile(lpath):'),
            ("1a does not read the LEF's quoted lines", 'bad += confirm_quote(f.read().split("\\n"), lq)', 'bad += []'),
            ("1a ignores what it found", 'if bad:\n            say("FAIL", "1a"', 'if False:\n            say("FAIL", "1a"'),
    ):
        brk(label, "worksheet_against_the_files", old, new)

    # ------------------------------------------------------------------ confirm_lookup_place on a hand-made file
    def tiny():
        lines = ["library (t) {", "  lu_table_template (T2) {", "    variable_1 : input_net_transition;",
                 "    variable_2 : total_output_net_capacitance;", "  }", "  cell (inv) {", "    pin (Y) {", "      timing () {",
                 '        related_pin : "B";', "      }", "      timing () {", '        related_pin : "A";', "        cell_rise (T2) {",
                 '          index_1 ("1, 2");', '          index_2 ("10, 20");', "          values ( \\", '            "1.0, 2.0", \\',
                 '            "3.0, 4.0" \\', "          );", "        }", "      }", "    }", "  }", "}"]
        r = {"cell": "inv", "table": "cell_rise", "related_pin": "A", "quote": [
            {"line": 6, "text": "cell (inv) {"}, {"line": 7, "text": "pin (Y) {"}, {"line": 12, "text": 'related_pin : "A";'},
            {"line": 13, "text": "cell_rise (T2) {"}, {"line": 3, "text": "variable_1 : input_net_transition;"},
            {"line": 4, "text": "variable_2 : total_output_net_capacitance;"}, {"line": 14, "text": 'index_1 ("1, 2");'},
            {"line": 15, "text": 'index_2 ("10, 20");'}, {"line": 17, "text": '"1.0, 2.0", \\', "row": 0}, {"line": 18, "text": '"3.0, 4.0" \\', "row": 1}]}
        return lines, r

    @scenario("lookup_place")
    def s_place(g):
        """confirm_lookup_place: a hand-made file in which the quoted lines are where they must be gives nothing; each way they can be
        in the wrong place is named."""
        lines, r = tiny()
        if g.confirm_lookup_place(lines, r) != []:
            return False

        def with_lines(i, new):
            ls = list(lines)
            ls[i - 1] = new
            return ls, copy.deepcopy(r)

        def quote(n, **kw):
            rr = copy.deepcopy(r)
            rr["quote"][n].update(kw)
            return lines, rr

        def attr(**kw):
            rr = copy.deepcopy(r)
            rr.update(kw)
            return lines, rr
        cases = [
            ("not in file order", quote(0, line=8)[0], _swap(r)),
            ("another cell starts at line 8", *with_lines(8, "  cell (other) {")),
            ("another pin starts at line 9", *with_lines(9, "    pin (Z) {")),
            ("variable_1 is not input_net_transition", *quote(4, text="variable_1 : total_output_net_capacitance;")),
            ("variable_2 is not total_output_net_capacitance", *quote(5, text="variable_2 : input_net_transition;")),
            ("different timing groups", *quote(2, line=9, text='related_pin : "B";')),
            ("is not the header of cell_rise", *quote(3, line=14, text='index_1 ("1, 2");')),
            ("the related_pin line does not name C", *attr(related_pin="C")),
            ("the cell line does not name zzz", *attr(cell="zzz")),
            ("is not row 0 of a values group", *quote(8, line=19, text=");")),
        ]
        ok = True
        for sub, ls, rr in cases:
            got = g.confirm_lookup_place(ls, rr)
            ok = ok and any(sub in x for x in got)
        return ok

    def _swap(r):
        rr = copy.deepcopy(r)
        rr["quote"][0]["line"], rr["quote"][1]["line"] = rr["quote"][1]["line"], rr["quote"][0]["line"]
        return rr

    for label, old, new in (
            ("the lookup's cell, pin and table lines may be in any order", 'if not (cell_l < pin_l < tab_l):', 'if False:'),
            ("another cell between the quoted cell and table is not looked for", 'if between:', 'if False:'),
            ("another pin between the quoted pin and table is not looked for", 'if pins:', 'if False:'),
            ("variable_1 is not read", 'if x["text"].startswith("variable_1") and "input_net_transition" not in x["text"]:', 'if False:'),
            ("variable_2 is not read", 'if x["text"].startswith("variable_2") and "total_output_net_capacitance" not in x["text"]:', 'if False:'),
            ("two timing groups are taken for one", 'if last_timing(tab_l - 1) != last_timing(rel_l - 1):', 'if False:'),
            ("the table's header is not read", 'if not re.match(r"^\\s*%s\\s*\\(" % r["table"], lines[tab_l - 1]):', 'if False:'),
            ("the related_pin line's name is not read", 'if not re.search(r"\\b%s\\b" % re.escape(r["related_pin"]), lines[rel_l - 1]):', 'if False:'),
            ("the cell line's name is not read", 'if not re.search(r"\\b%s\\b" % re.escape(r["cell"]), lines[cell_l - 1]):', 'if False:'),
            ("a quoted row need not be a row of a values group", 'if not ("values" in lines[first - 1] or "values" in lines[first - 2]):', 'if False:'),
    ):
        brk(label, "lookup_place", old, new)

    # ------------------------------------------------------------------ 1b and the worksheet's arithmetic
    @scenario("worksheet_arithmetic")
    def s_1b(g):
        """re_add and check 1b name each way the worksheet can fail to add up: its axis entries and table entries against its quoted text,
        a point outside its cell, its ps and fF against its ns and pF, the mean of H1 and H2, the load as four capacitances, the fixed point."""
        for kit in h.AUTH["kits"].values():
            for r in kit["hand_lookups"]:
                if g.re_add(r)[1]:
                    return False
        ok = True

        def lookup(n):
            return copy.deepcopy(h.AUTH["kits"][KIT]["hand_lookups"][n])

        def bad_of(r):
            return " | ".join(g.re_add(r)[1])
        r = lookup(0)
        r["hand"]["x0"] += 1e-3
        ok = ok and "axis entries are not the quoted" in bad_of(r)
        r = lookup(0)
        r["hand"]["f00"] += 1e-3
        ok = ok and "four table entries are not the quoted" in bad_of(r)
        r = lookup(0)
        r["hand"]["x_ns"] = r["hand"]["x1"] + 1e-3
        ok = ok and "not between its axis entries" in bad_of(r)
        r = lookup(0)
        r["input_transition_ps"] *= 1.1
        ok = ok and "ps and fF is not the point in ns and pF" in bad_of(r)
        r = lookup(0)       # a point on a grid corner: both neighbours are the same entry
        hh = r["hand"]
        hh.update(row_a1=hh["row_a"], col_b1=hh["col_b"], x1=hh["x0"], y1=hh["y0"], f01=hh["f00"], f10=hh["f00"], f11=hh["f00"],
                  x_ns=hh["x0"], y_pf=hh["y0"])
        r["input_transition_ps"], r["load_ff"], r["expected_ps"] = hh["x0"] * 1000.0, hh["y0"] * 1000.0, hh["f00"] * 1000.0
        ok = ok and g.re_add(r)[1] == []
        for key, sub in (("delay_ps", "not the mean of H1 and H2"), ("load_pf", "four input capacitances"),
                         ("rise_slew_ps", "H3 does not close the fixed point"), ("fall_slew_ps", "H4 does not close the fixed point")):
            a = copy.deepcopy(h.AUTH)
            a["kits"][KIT]["hand_fo4_slow"][key] *= 1.01
            lines = h.run(g, g.check_1b, h.kits_of(g, a)[:1], a)
            ok = ok and h.marks(lines, "1b") == ["FAIL"] and has(lines, "1b", "FAIL", sub)
        return ok and h.marks(h.run(g, g.check_1b, h.kits_of(g)[:1], h.AUTH), "1b") == ["PASS"]

    for label, old, new in (
            ("re_add does not compare the axis entries", 'if (a1[a], a1[a1i], a2[b], a2[b1]) != (h["x0"], h["x1"], h["y0"], h["y1"]):', 'if False:'),
            ("re_add does not compare the table entries", 'if (rows[a][b], rows[a][b1], rows[a1i][b], rows[a1i][b1]) != (h["f00"], h["f01"], h["f10"], h["f11"]):', 'if False:'),
            ("re_add does not look for a point outside its cell", 'if not (h["x0"] <= x <= h["x1"] and h["y0"] <= y <= h["y1"]):', 'if False:'),
            ("re_add does not compare ps with ns", 'if not (within(x * 1000.0 - r["input_transition_ps"], 1e-6) and within(y * 1000.0 - r["load_ff"], 1e-6)):', 'if False:'),
            ("1b does not check the mean of H1 and H2", 'if not within(0.5 * (h1 + h2) - fo["delay_ps"], 1e-6 * fo["delay_ps"]):', 'if False:'),
            ("1b does not check the load", 'if not within(4 * k.a["pin_capacitance"]["value_pf"] - fo["load_pf"], 1e-9):', 'if False:'),
            ("1b does not close the rising slew", 'for hid, key in (("H3", "rise_slew_ps"), ("H4", "fall_slew_ps")):', 'for hid, key in (("H4", "fall_slew_ps"),):'),
            ("1b does not close the falling slew", 'for hid, key in (("H3", "rise_slew_ps"), ("H4", "fall_slew_ps")):', 'for hid, key in (("H3", "rise_slew_ps"),):'),
    ):
        brk(label, "worksheet_arithmetic", old, new)
    brk("re_add has no on-grid case", "worksheet_arithmetic", 'if on_grid:', 'if False:',
        falls=("ZeroDivisionError", "check.py", "GA10, read: the break's only effect is this raise, there is no answer it could give instead: " + "on a grid corner both axis entries are one, and the cell's fraction divides by their difference"))

    # ------------------------------------------------------------------ 1c
    @scenario("own_reader_against_the_worksheet", True)
    def s_1c(g):
        """1c: the gate's own reader agrees with the hand worksheet; a worksheet lookup 1 percent off, or a gate delay 1 percent off, fails it."""
        k = h.kits_of(g)[:1]
        good = h.marks(h.run(g, g.check_1c, k, 0.1), "1c")
        a = copy.deepcopy(h.AUTH)
        a["kits"][KIT]["hand_lookups"][2]["expected_ps"] *= 1.01
        one = h.marks(h.run(g, g.check_1c, h.kits_of(g, a)[:1], 0.1), "1c")
        b = copy.deepcopy(h.AUTH)
        b["kits"][KIT]["hand_fo4_slow"]["delay_ps"] *= 1.01
        two = h.marks(h.run(g, g.check_1c, h.kits_of(g, b)[:1], 0.1), "1c")
        return good == ["PASS"] and one == ["FAIL"] and two == ["FAIL"]

    for label, old, new in (
            ("1c compares the lookups on one side only", 'd = abs(pct(got, r["expected_ps"]))', 'd = max(pct(got, r["expected_ps"]), 0.0)'),
            ("1c does not keep each lookup's difference", '            ds.append(d)\n', ''),
            ("1c does not hold the lookups to the line", 'ok = all(within(d, line) for d in ds) and within(dd, line)', 'ok = within(dd, line)'),
            ("1c does not hold the gate delay to the line", 'ok = all(within(d, line) for d in ds) and within(dd, line)', 'ok = all(within(d, line) for d in ds)'),
            ("1c holds the gate delay to the line on one side", 'ok = all(within(d, line) for d in ds) and within(dd, line)', 'ok = all(within(d, line) for d in ds) and dd <= line'),
    ):
        brk(label, "own_reader_against_the_worksheet", old, new)

    # ------------------------------------------------------------------ 3a, 3b
    def doubling_tool(g, inside):
        d = tempfile.mkdtemp(prefix="gateA_fake_")
        with io.open(os.path.join(d, "liberty.py"), "w", encoding="utf-8", newline="\n") as f:
            f.write(h.fake_source(inside))
        return g.Tool(d)

    @scenario("controls_judge_their_own_copies", True)
    def s_controls(g):
        """3a and 3b refuse a control copy that is not the copy they ask for (the doubled table that did not double, or changed more than it should;
        the exchange that is no exchange), a tool that changes the other tables, and a tool that stops."""
        k = h.kits_of(g)[:1]
        good = g.Tool(os.path.join(h.STUBS, "pass_tool"))
        w = tempfile.mkdtemp(prefix="gateA_3_")
        ok = h.marks(h.run(g, g.check_3a, k, good, 0.1, w), "3a") == ["PASS"] and h.marks(h.run(g, g.check_3b, k, good, 0.1, w), "3b") == ["PASS"]
        real_double = g.libref.double_table
        real_exchange = g.libref.exchange_axes
        with patched(g.libref, double_table=lambda lines, *a: list(lines)):
            lines = h.run(g, g.check_3a, k, good, 0.1, w)
        ok = ok and has(lines, "3a", "FAIL", "the control copy is wrong")
        with patched(g.libref, double_table=lambda lines, *a: real_double(lines, *a) + ["x"]):
            lines = h.run(g, g.check_3a, k, good, 0.1, w)
        ok = ok and has(lines, "3a", "FAIL", "the control copy is wrong")
        everything = doubling_tool(g, "r['expected_ps'] * (2.0 if 'doubled' in path else 1.0)")
        lines = h.run(g, g.check_3a, k, everything, 0.1, w)
        ok = ok and has(lines, "3a", "FAIL", "changed although its table was not touched") and not has(lines, "3a", "FAIL", "did not double")
        broke = doubling_tool(g, "(1 / 0 if 'doubled' in path else r['expected_ps'])")
        lines = h.run(g, g.check_3a, k, broke, 0.1, w)
        ok = ok and has(lines, "3a", "FAIL", "the tool raised")
        with patched(g.libref, exchange_axes=lambda lines, *a: list(lines)):
            lines = h.run(g, g.check_3b, k, good, 0.1, w)
        ok = ok and has(lines, "3b", "FAIL", "does not discriminate")
        broke = doubling_tool(g, "(1 / 0 if 'exchanged' in path else r['expected_ps'])")
        lines = h.run(g, g.check_3b, k, broke, 0.1, w)
        ok = ok and has(lines, "3b", "FAIL", "the tool raised")
        wrong = doubling_tool(g, "r['expected_ps'] * (1.5 if 'exchanged' in path else 1.0)")
        lines = h.run(g, g.check_3b, k, wrong, 0.1, w)
        ok = ok and has(lines, "3b", "FAIL", "reads wrong with the axes exchanged") and not has(lines, "3b", "FAIL", "the tool raised")
        with patched(g, naive_in_file_order=lambda *a: None):
            lines = h.run(g, g.check_3b, k, good, 0.1, w)
        return ok and h.marks(lines, "3b") == ["PASS"] and has(lines, "3b", "PASS", "would find the point outside the table")

    for label, old, new in (
            ("3a does not look at the number of lines of the copy", 'if len(new) != len(base) or changed != rows:', 'if changed != rows:'),
            ("3a does not look at how many lines changed", 'if len(new) != len(base) or changed != rows:', 'if len(new) != len(base):'),
            ("3a does not look at the other tables", 'if not within(d, line):\n                    bad.append("%s changed although its table was not touched" % hid)',
             'if False:\n                    bad.append("%s changed although its table was not touched" % hid)'),
            ("3a lets a tool that stops fall over the gate", 'bad.append("%s changed although its table was not touched" % hid)\n        except Exception as exc:',
             'bad.append("%s changed although its table was not touched" % hid)\n        except ZeroDivisionError as exc:'),
            ("3b does not ask that the control discriminates", 'if not apart(dn, 1.0):', 'if False:'),
            ("3b lets a tool that stops fall over the gate", 'bad.append("%s reads wrong with the axes exchanged" % r["id"])\n        except Exception as exc:',
             'bad.append("%s reads wrong with the axes exchanged" % r["id"])\n        except ZeroDivisionError as exc:'),
    ):
        brk(label, "controls_judge_their_own_copies", old, new)

    brk("3b does not hold the exchanged copy's figures to the line", "controls_judge_their_own_copies",
        'if not within(d, line):\n                    bad.append("%s reads wrong with the axes exchanged" % r["id"])',
        'if False:\n                    bad.append("%s reads wrong with the axes exchanged" % r["id"])')
    brk("3b cannot say that a reader in file order finds the point outside the table", "controls_judge_their_own_copies",
        'if naive is None:\n            how = "would find the point outside the table"', 'if False:\n            how = "would find the point outside the table"',
        falls=("TypeError", "check.py", "GA10, read: the break's only effect is this raise, there is no answer it could give instead: " + "with no figure from the reader in file order, the next line multiplies None"))

    @scenario("quote_beyond_the_file")
    def s_quote_range(g):
        """A quoted line number that is 0, negative or past the end of the file is named, not read as another line."""
        lines = ["a", "b"]
        return all(len(g.confirm_quote(lines, [{"line": n, "text": "a"}])) == 1 and "past the end" in g.confirm_quote(lines, [{"line": n, "text": "a"}])[0]
                   for n in (0, -1, 3, 99)) and g.confirm_quote(lines, [{"line": 2, "text": "b"}]) == []

    brk("a quoted line number past the end of the file is read", "quote_beyond_the_file", 'if n < 1 or n > len(lines):', 'if False:')
    brk("a quoted line number below 1 is read", "quote_beyond_the_file", 'if n < 1 or n > len(lines):', 'if n > len(lines):')

    # the pin capacitance line of 1d and a tool that stops, through the scenarios the first set has
    brk("1d compares the inverter's pin capacitance on one side only", "lookup_both_sides",
        '\n        say("PASS" if within(d, line) else "FAIL", "1d", "%s pin capacitance of', '\n        say("PASS" if d <= line else "FAIL", "1d", "%s pin capacitance of')
    brk("1d lets a tool that stops on a lookup fall over the gate", "tool_cannot_speak",
        'except Exception as exc:     # a tool that stops is a failure of this lookup, named', 'except ZeroDivisionError as exc:',
        falls=("RuntimeError", "check.py", "the fault is the fall-over: a tool that stops on a lookup must be a FAIL of 1d by name, "
               "and without the guard the tool's stop is raised out of the gate"))
    brk("1d lets a tool that stops on the pin capacitance fall over the gate", "tool_cannot_speak",
        'except Exception as exc:\n            say("FAIL", "1d", "%s pin capacitance: the tool raised', 'except ZeroDivisionError as exc:\n            say("FAIL", "1d", "%s pin capacitance: the tool raised',
        falls=("RuntimeError", "check.py", "the fault is the fall-over: a tool that stops on the pin capacitance must be a FAIL of "
               "1d by name, and without the guard the tool's stop is raised out of the gate"))

    # ------------------------------------------------------------------ libref
    def lib_lines(v1="input_net_transition", v2="total_output_net_capacitance", i1="1, 2, 3", i2="10, 20, 30", rows=None, rel="A",
                  cap=True, twice=False, pin="Y", tname="T2"):
        rows = rows or ["1.0, 2.0, 3.0", "4.0, 5.0, 6.0", "7.0, 8.0, 9.5"]
        out = ["library (t) {", "  lu_table_template (T2) {", "    variable_1 : %s;" % v1, "    variable_2 : %s;" % v2,
               '    index_1 ("%s");' % i1, '    index_2 ("%s");' % i2, "  }", "  cell (inv) {", "    pin (A) {"]
        out += ["      capacitance : 0.5;"] if cap else []
        out += ["    }", "    pin (%s) {" % pin]
        for _ in range(2 if twice else 1):
            out += ["      timing () {", '        related_pin : "%s";' % rel, "        cell_rise (%s) {" % tname,
                    '          index_1 ("%s");' % i1, '          index_2 ("%s");' % i2, "          values ( \\"]
            for n, row in enumerate(rows):
                out.append('            "%s"%s' % (row, ", \\" if n < len(rows) - 1 else " \\"))
            out += ["          );", "        }", "      }"]
        out += ["    }", "  }", "}", ""]
        return out

    def raises(kind, fn, *a):
        try:
            fn(*a)
        except Exception as exc:
            return type(exc) is kind     # exactly: an IndexError or a KeyError is a LookupError too
        return False

    def lib_of(libref, lines):
        lib = libref.Lib.__new__(libref.Lib)
        lib.lines, lib._tables, lib.path = lines, {}, "mem"
        return lib

    @scenario("own_reader_is_loud")
    def s_libref(g):
        """The gate's own reader refuses what it cannot read rather than guess: a cell that is absent or twice there, a group that does not
        close, a pin that is absent, a table that is absent or twice there, a template that is absent, variables it does not know, a point
        outside the table, a pin without capacitance; it reads the exchanged order and writes files that carry no name and no time."""
        import libref
        base = lib_lines()
        ok = libref.find_cell(base, "inv") == 7
        ok = ok and raises(LookupError, libref.find_cell, base, "nope")
        ok = ok and raises(LookupError, libref.find_cell, base + base, "inv")
        ok = ok and raises(LookupError, libref.block_end, ["a {", "b"], 0)
        ok = ok and libref.block_end(["a {", "b", "}"], 0) == 2
        ok = ok and raises(LookupError, libref.find_table, base, "inv", "Z", "A", "cell_rise")
        ok = ok and raises(LookupError, libref.find_table, base, "inv", "Y", "Q", "cell_rise")
        ok = ok and raises(LookupError, libref.find_table, lib_lines(twice=True), "inv", "Y", "A", "cell_rise")
        ok = ok and raises(LookupError, libref.table_at, lib_lines(tname="T9"), libref.find_table(lib_lines(tname="T9"), "inv", "Y", "A", "cell_rise"))
        lib = lib_of(libref, base)
        ok = ok and abs(lib.lookup_ns("inv", "Y", "A", "cell_rise", 2.5, 25.0) - 0.25 * (5.0 + 6.0 + 8.0 + 9.5)) < 1e-12
        swapped = lib_of(libref, lib_lines(v1="total_output_net_capacitance", v2="input_net_transition", i1="10, 20, 30", i2="1, 2, 3",
                                           rows=["1.0, 4.0, 7.0", "2.0, 5.0, 8.0", "3.0, 6.0, 9.5"]))
        ok = ok and abs(swapped.lookup_ns("inv", "Y", "A", "cell_rise", 2.5, 25.0) - 7.125) < 1e-12
        ok = ok and raises(LookupError, lib_of(libref, lib_lines(v1="foo")).lookup_ns, "inv", "Y", "A", "cell_rise", 2.5, 25.0)
        for x, y in ((0.5, 25.0), (3.5, 25.0), (2.0, 5.0), (2.0, 35.0)):
            ok = ok and raises(ValueError, lib.lookup_ns, "inv", "Y", "A", "cell_rise", x, y)
        ok = ok and lib.pin_capacitance_pf("inv", "A") == 0.5
        ok = ok and raises(LookupError, lib.pin_capacitance_pf, "inv", "Q")
        ok = ok and raises(LookupError, lib_of(libref, lib_lines(cap=False)).pin_capacitance_pf, "inv", "A")
        ok = ok and raises(LookupError, libref.exchange_axes, lib_lines(tname="T9"), "inv", "Y", "A", "cell_rise")
        ok = ok and raises(LookupError, libref.exchange_axes, lib_lines(i1="1, 2", rows=["1.0, 2.0, 3.0", "4.0, 5.0, 6.0"]), "inv", "Y", "A", "cell_rise")
        d = tempfile.mkdtemp(prefix="gateA_wl_")
        for name in ("x.lib.gz", "x.lib"):
            path = os.path.join(d, name)
            libref.write_lines(path, ["a", "b", ""])
            ok = ok and libref.read_lines(path) == ["a", "b", ""]
        raw = slurp(os.path.join(d, "x.lib.gz"), "rb")
        ok = ok and raw[3] == 0 and raw[4:8] == b"\0\0\0\0" and slurp(os.path.join(d, "x.lib"), "rb") == b"a\nb\n"
        return ok

    for label, old, new in (
            ("a cell that is absent or twice there is not refused", 'if len(hits) != 1:\n        raise LookupError("cell', 'if False:\n        raise LookupError("cell'),
            ("a group that does not close is not refused", 'raise LookupError("group opened at line', 'return len(lines) - 1  # raise LookupError("group opened at line'),
            ("a pin that is absent or twice there is not refused in find_table", 'if len(pins) != 1:\n        raise LookupError("%s: %d pins named %s" % (cell, len(pins), output_pin))',
             'if False:\n        raise LookupError("%s: %d pins named %s" % (cell, len(pins), output_pin))'),
            ("a table that is absent or twice there is not refused", 'if len(found) != 1:', 'if False:'),
            ("a template that is absent is not refused", 'if len(tl) != 1:\n        raise LookupError("template %s: %d matches" % (tname, len(tl)))',
             'if False:\n        raise LookupError("template %s: %d matches" % (tname, len(tl)))'),
            ("variables the reader does not know are read as if they were known",
             'return bilinear(i1, i2, rows, load_pf, slew_ns)\n        raise LookupError("template %s has variables %s and %s" % (tname, v1, v2))',
             'return bilinear(i1, i2, rows, load_pf, slew_ns)\n        return bilinear(i1, i2, rows, slew_ns, load_pf)'),
            ("a point outside the table is read", 'if not (i1[0] <= x <= i1[-1] and i2[0] <= y <= i2[-1]):', 'if False:'),
            ("a pin that is absent is not refused in pin_capacitance_pf", 'if len(p) != 1:', 'if False:'),
            ("a pin without capacitance is not refused", 'raise LookupError("%s pin %s has no capacitance" % (cell, pin))', 'return 0.0'),
            ("the exchange of a template that is absent is not refused", 'if len(tl) != 1:\n        raise LookupError("template %s: %d matches" % (old, len(tl)))',
             'if False:\n        raise LookupError("template %s: %d matches" % (old, len(tl)))'),
            ("the exchange of a table that is not square is not refused", 'if len(rows) != mcols:', 'if False:'),
            ("a written file carries a name", 'filename=""', 'filename="x"'),
            ("a written file carries a time", 'mtime=0', 'mtime=1'),
            ("a written plain file is gzipped", 'else:\n        with open(path, "wb") as f:\n            f.write(data)', 'else:\n        with open(path, "wb") as f:\n            f.write(data + b"\\n")'),
    ):
        brk(label, "own_reader_is_loud", old, new, "libref.py")
    brk("a file is not read as gzip by its name", "own_reader_is_loud", 'opener = gzip.open if path.endswith(".gz") else open', 'opener = open', "libref.py",
        falls=("UnicodeDecodeError", "libref.py", "GA10, read: the break's only effect is this raise, there is no answer it could give instead: " + "a gzip file's bytes read as text cannot be decoded as UTF-8 (its second byte, 0x8b, starts no character)"))

    # ------------------------------------------------------------------ sim/chain.py (the gate's chain, moved from spicechain.py)
    @scenario("deck_text_and_chain_arithmetic", True)
    def s_deck(g):
        """The deck text: the supplies, the input edge, the stage counts of each variant, the capacitors of 'loaded', the m= of 'tapered', the time
        step, one measurement per stage with the edges in turn, the control block exactly, the prelude first; and the chain's arithmetic with a
        stand-in for the simulator: stages 5 and 6 are read, the mean, 3, 4 and 7 give the settledness, picoseconds from seconds."""
        import importlib
        sc = importlib.import_module("sim.chain")
        ok = sc.CONTROL == [".control", "set num_threads=1", ".endc"]
        for kit in ("sky130A", "ihp-sg13g2", "gf180mcuD"):
            counts = {}
            for variant in sc.VARIANTS:
                lines = sc.body(kit, 100.0, variant, 5.0, ["* prelude"]).split("\n")
                counts[variant] = sum(1 for l in lines if l.startswith("X"))
                ok = ok and lines[0] == "* prelude" and lines[1] == "Vdd vdd 0 {vdd}" and lines[2] == "Vss vss 0 0"
                ok = ok and lines[3] == "Vin n0 0 pwl(0 0 400p 0 500p {vdd})" and lines[-3:] == sc.CONTROL
                ok = ok and ".tran 2.5p 3100p" in lines
                meas = [l for l in lines if l.startswith(".meas")]
                ok = ok and len(meas) == 8
                for n, l in enumerate(meas, start=1):
                    edge = ("fall=1 targ v(n%d) val='vdd/2' rise=1" if n % 2 else "rise=1 targ v(n%d) val='vdd/2' fall=1") % (n + 1)
                    ok = ok and l.endswith(edge) and l.startswith(".meas tran t%d trig v(n%d)" % (n, n))
                if variant == "loaded":
                    ok = ok and sum(1 for l in lines if l.startswith("Cx")) == 27 and "Cx0_0 x0_0 0 5f" in lines
                if variant == "tapered":
                    xs = [l for l in lines if l.startswith("Xd")]
                    ok = ok and [l.rsplit(" ", 1)[1] for l in xs] == ["m=%d" % 4 ** i for i in range(9)]
            ok = ok and counts == {"plain": 36, "loaded": 36, "tapered": 9, "twolevel": 117}
        seen = {}

        def fake_run(kit, corner, body, name, cells=True, need=None):
            seen.update(kit=kit, corner=corner, name=name, cells=cells, need=need)
            m = {"t3": 100.0, "t4": 200.0, "t5": 110.0, "t6": 220.0, "t7": 121.0}
            return types.SimpleNamespace(measures={"t%d" % n: m.get("t%d" % n, 150.0) * 1e-12 for n in range(1, 9)}, workdir="w")
        with patched(sc.spice, run=fake_run):
            r = sc.chain_delay("sky130A", {"c": 1}, 100.0, "nm", "twolevel")
        ok = ok and abs(r["rise_ps"] - 110.0) < 1e-9 and abs(r["fall_ps"] - 220.0) < 1e-9 and abs(r["mean_ps"] - 165.0) < 1e-9
        ok = ok and abs(r["settled_pct"] - 100.0 * 11.0 / 110.0) < 1e-9 and r["stages_ps"][0] == 150.0 and len(r["stages_ps"]) == 8
        return ok and seen["need"] == ["t%d" % n for n in range(1, 9)] and seen["name"] == "nm" and seen["cells"] is True

    for label, old, new in (
            ("the input edge starts early", '(4 * scale, 5 * scale)', '(3 * scale, 5 * scale)'),
            ("the time step is wrong", 'scale / 40.0', 'scale / 20.0'),
            ("the edges of the measurements are not in turn", 'if k % 2 == 1:', 'if k % 2 == 0:'),
            ("the tapered chain has copies", 'if variant == "tapered":\n            continue', 'if False:\n            continue'),
            ("a stage has two copies", 'for j in range(3):', 'for j in range(2):'),
            ("a copy drives two more copies", 'for q in range(3):', 'for q in range(2):'),
            ("the tapered chain does not grow by four", '% 4 ** i) if variant', '% 2 ** i) if variant'),
            ("the two-level chain is the plain chain", 'elif variant == "twolevel":', 'elif False:'),
            ("the control block runs the analysis a second time", 'CONTROL = [".control", "set num_threads=1", ".endc"]', 'CONTROL = [".control", "set num_threads=1", "run", ".endc"]'),
            ("the lumped capacitor is in picofarads", 'Cx%d_%d x%d_%d 0 %.6gf', 'Cx%d_%d x%d_%d 0 %.6gp'),
            ("the prelude is dropped", 'lines = list(prelude) + [', 'lines = [] + ['),
            ("the last stage is not measured", 'for k in range(1, STAGES):', 'for k in range(1, STAGES - 1):'),
            ("the rising and falling stages are exchanged", 'rise, fall = d[5], d[6]', 'rise, fall = d[6], d[5]'),
            ("the settledness leaves out the earlier stages", 'rises, falls = [d[3], d[5], d[7]], [d[4], d[6]]', 'rises, falls = [d[5]], [d[6]]'),
            ("the chain's mean is the rising stage", '"mean_ps": 0.5 * (rise + fall)', '"mean_ps": rise'),
            ("the seconds are not turned into picoseconds", '* 1e12 for k in range(1, STAGES)}', '* 1e9 for k in range(1, STAGES)}'),
            ("the settledness is a fraction, not a percent", ') * 100.0\n    return', ') * 1.0\n    return'),
    ):
        brk(label, "deck_text_and_chain_arithmetic", old, new, "sim/chain.py")

    # ------------------------------------------------------------------ toolworker
    def worker_of():
        return h.OVERRIDE.get("toolworker") or h.load_file("toolworker")

    @scenario("worker_answers")
    def s_worker(g):
        """The worker turns every way a call of the tool can end into a result file and returns: a number (also a numeric string), a
        refusal by name, another exception, an exit, a refusal that is also a SystemExit, a value that is no number, an import that
        fails, the names missing; a text is cut at 2000 characters; the tool's own directory is on the path; the record is marked
        complete and carries its list of starts."""
        tw = worker_of()
        saved = list(sys.path)
        uniq = "gatea_helper_%d" % abs(hash(tempfile.mkdtemp()))
        d = tempfile.mkdtemp(prefix="gateA_tw_")
        with io.open(os.path.join(d, uniq + ".py"), "w", encoding="utf-8", newline="\n") as f:
            f.write("VALUE = 2.5\n")
        with io.open(os.path.join(d, "liberty.py"), "w", encoding="utf-8", newline="\n") as f:
            f.write("import %s\nclass OutsideTableError(BaseException):\n    pass\nclass Both(OutsideTableError, SystemExit):\n    pass\n"
                    "def lookup(path, cell, o, r, t, s, l):\n"
                    "    if s == 1.0:\n        return '3.5'\n"
                    "    if s == 2.0:\n        raise OutsideTableError('x' * 3000)\n"
                    "    if s == 3.0:\n        raise KeyError('k')\n"
                    "    if s == 4.0:\n        raise SystemExit(7)\n"
                    "    if s == 5.0:\n        return 'abc'\n"
                    "    if s == 6.0:\n        raise Both('x')\n    return 1\n"
                    "def pin_capacitance_ff(path, cell, pin):\n    return %s.VALUE\n" % (uniq, uniq))

        def call(tool_dir, op, args):
            rq, rs = os.path.join(tool_dir, "q.json"), os.path.join(tool_dir, "r.json")
            with io.open(rq, "w", encoding="utf-8", newline="\n") as f:
                json.dump({"op": op, "args": args}, f)
            if os.path.exists(rs):
                os.remove(rs)
            code = tw.main(["toolworker.py", tool_dir, rq, rs])
            with io.open(rs, encoding="utf-8") as f:
                got = json.load(f)
            # what the watch found is judged by watch_sees_what_it_must; the record must be one the worker finished (GA10)
            whole = got.pop("complete", None) is True and isinstance(got.pop("stands_on", None), list) and isinstance(got.pop("started", None), list)
            return code, (got if whole else {"not whole": got})
        try:
            def lk(s):
                return call(d, "lookup", ["p", "c", "o", "r", "t", s, 1.0])
            ok = call(d, "probe", []) == (0, {"ok": True, "value": 1})
            code, r = lk(1.0)
            ok = ok and code == 0 and r == {"ok": True, "value": 3.5} and isinstance(r["value"], float)
            code, r = lk(2.0)
            ok = ok and r["ok"] is False and r["outside"] is True and r["type"] == "OutsideTableError" and len(r["message"]) == 2000
            code, r = lk(3.0)
            ok = ok and r["ok"] is False and r["outside"] is False and r["type"] == "KeyError"
            code, r = lk(4.0)
            ok = ok and code == 0 and r["ok"] is False and r["type"] == "SystemExit"
            code, r = lk(6.0)
            ok = ok and code == 0 and r["ok"] is False and r["outside"] is True and r["type"] == "Both"
            code, r = lk(5.0)
            ok = ok and r["ok"] is False and r["type"] == "ValueError"
            code, r = call(d, "pin_cap", ["p", "c", "A"])
            ok = ok and r == {"ok": True, "value": 2.5}
            for missing, name in (("lookup", "lookup"), ("pin_capacitance_ff", "pin_capacitance_ff"), ("OutsideTableError", "OutsideTableError")):
                e = tempfile.mkdtemp(prefix="gateA_tw_")
                src = {"lookup": "def lookup(*a):\n    return 1\n", "pin_capacitance_ff": "def pin_capacitance_ff(*a):\n    return 1\n",
                       "OutsideTableError": "class OutsideTableError(ValueError):\n    pass\n"}
                with io.open(os.path.join(e, "liberty.py"), "w", encoding="utf-8", newline="\n") as f:
                    f.write("".join(v for key, v in src.items() if key != missing))
                code, r = call(e, "probe", [])
                ok = ok and r["ok"] is False and r["type"] == "MissingName" and name in r["message"]
            e = tempfile.mkdtemp(prefix="gateA_tw_")
            with io.open(os.path.join(e, "liberty.py"), "w", encoding="utf-8", newline="\n") as f:
                f.write("raise RuntimeError('y' * 3000)\n")
            code, r = call(e, "probe", [])
            ok = ok and code == 0 and r["ok"] is False and r["type"] == "RuntimeError" and len(r["message"]) == 2000
            return ok
        except BaseException as exc:
            return h.answer(exc, "worker_answers")
        finally:
            sys.path[:] = saved

    for label, old, new in (
            ("a tool that exits takes the worker with it", 'except BaseException as exc:\n                res = {"ok": False, "outside": isinstance', 'except Exception as exc:\n                res = {"ok": False, "outside": isinstance'),
            ("a refusal by name is not told from another exception", '"outside": isinstance(exc, mod.OutsideTableError)', '"outside": False'),
            ("a call's message is not cut", '"message": str(exc)[:2000]}\n    except', '"message": str(exc)}\n    except'),
            ("an import's message is not cut", 'res = {"ok": False, "outside": False, "type": type(exc).__name__, "message": str(exc)[:2000]}', 'res = {"ok": False, "outside": False, "type": type(exc).__name__, "message": str(exc)}'),
            ("the probe is not asked", 'if req["op"] == "probe":', 'if False:'),
            ("the probe answers 0", 'res = {"ok": True, "value": 1}', 'res = {"ok": True, "value": 0}'),
            ("the value is not made a number", 'float(fn(*req["args"]))', 'fn(*req["args"])'),
            ("lookup and pin capacitance are exchanged", 'fn = mod.lookup if req["op"] == "lookup" else mod.pin_capacitance_ff', 'fn = mod.pin_capacitance_ff if req["op"] == "lookup" else mod.lookup'),
            ("the probe does not ask for the refusal's name", '("lookup", "pin_capacitance_ff", "OutsideTableError")', '("lookup", "pin_capacitance_ff")'),
            ("the tool's directory is not on the path", 'sys.path.insert(0, tool_dir)', 'pass'),
            ("a call's record is not marked finished (GA10)", '    res["complete"] = True\n', '    pass\n'),
            ("a call's record holds no list of starts (GA10)", '    res["started"] = watch.starts()\n', '    pass\n'),
    ):
        brk(label, "worker_answers", old, new, "toolworker.py")

    # ------------------------------------------------------------------ Tool: the answers it distrusts
    @scenario("tool_answers_are_distrusted")
    def s_answers(g):
        """The gate takes from a result file only what it can trust: a number is made a number, an answer that is no number is no answer,
        'outside' is true only when it is the JSON true, a type and a message are cut, a stale result is never used again, a call that
        times out or leaves nothing readable is named; Tool.value raises on a refusal."""
        tool = g.Tool(os.path.join(h.STUBS, "pass_tool"))
        real = subprocess.run

        def writing(content, whole=True):
            # a dict is written as the worker writes a whole record (complete, with its two lists) unless whole is False
            def f(cmd, *a, **k):
                if content is not None:
                    body = content
                    if isinstance(content, dict) and whole:
                        body = dict({"stands_on": [], "started": [], "complete": True}, **content)
                    with open(cmd[-1], "w", encoding="utf-8") as out:
                        out.write(body if isinstance(body, str) else json.dumps(body))
            return f

        def ask(content, whole=True):
            with patched(subprocess, run=writing(content, whole)):
                return tool.ask("lookup", ["p", "c", "o", "r", "t", 1.0, 1.0])
        r = ask({"ok": True, "value": "3.5"})
        ok = r["ok"] is True and r["value"] == 3.5 and isinstance(r["value"], float) and tool.unwatched == []
        r = ask({"ok": True, "value": "abc"})
        ok = ok and r["ok"] is False and r["type"] == "NoAnswer" and tool.unwatched == []      # a whole record, a value that is no number
        # (GA11: after the two cases above, so that a guard taken out falls first on the ValueError its mark names)
        if not ok:
            return False
        # GA11 (WA10's R1, R4 and finding 16): a whole record that says ok with no value is no answer; ok is the JSON true or
        # it is a refusal (a value beside it is not taken); a record marked complete by 1 is not one the worker finished
        r = ask({"ok": True})
        if not (r["ok"] is False and r["type"] == "NoAnswer"):
            return False
        r = ask({"ok": "no", "value": 7.0})
        if r["ok"] is not False:
            return False
        try:
            with patched(subprocess, run=writing({"ok": "no", "value": 7.0, "type": "T", "message": "m"})):
                tool.lookup("p", "c", "o", "r", "t", 1.0, 1.0)
            return False
        except RuntimeError:
            pass
        tool.unwatched[:] = []
        r = ask({"ok": True, "value": 1.0, "complete": 1})
        if not (r["ok"] is False and r["type"] == "NoAnswer" and len(tool.unwatched) == 1 and "not one it finished" in tool.unwatched[0]):
            return False
        tool.unwatched[:] = []
        # GA10 (WA9's finding 2): a record that is not whole is no answer, and the call is kept as unwatched, by its cause
        for content, whole, cause in ((None, True, "wrote no record"), ("", True, "is empty"), ("not json", True, "cut short or is not JSON"),
                                      ('{"ok": true, "value": 1, "stands_on": [], "sta', True, "cut short or is not JSON"),
                                      ({"ok": True, "value": 1.0}, False, "not one it finished"),
                                      ({"ok": True, "value": 1.0, "complete": "yes"}, True, "not one it finished"),
                                      ({"ok": True, "value": 1.0, "stands_on": None}, True, "no list of what it saw"),
                                      ({"ok": True, "value": 1.0, "started": "x"}, True, "no list of what it saw"),
                                      ([1, 2], True, "not one it finished")):
            tool.unwatched[:] = []
            r = ask(content if not isinstance(content, list) else json.dumps(content), whole)
            ok = ok and r["ok"] is False and r["type"] == "NoAnswer" and len(tool.unwatched) == 1
            ok = ok and tool.unwatched[0].startswith("a lookup call: ") and cause in tool.unwatched[0]
        if not ok:
            # GA10: ended here, before the directory case, which falls over on a stale result left in place
            return False
        # an unreadable record (a directory where the file should be)
        tool.unwatched[:] = []

        def a_directory(cmd, *a, **k):
            os.makedirs(cmd[-1])
        with patched(subprocess, run=a_directory):
            r = tool.ask("lookup", ["p"])
        ok = ok and r["type"] == "NoAnswer" and len(tool.unwatched) == 1 and "could not be read" in tool.unwatched[0]
        os.rmdir(os.path.join(tool.scratch, "result.json"))
        tool.unwatched[:] = []
        r = ask({"ok": False, "outside": "yes", "type": "T" * 100, "message": "m" * 1000})
        ok = ok and r["outside"] is False and len(r["type"]) == 60 and len(r["message"]) == 300
        r = ask({"ok": False, "outside": True, "type": "OutsideTableError", "message": "m"})
        ok = ok and r["outside"] is True

        def late(cmd, *a, **k):
            raise subprocess.TimeoutExpired(cmd, 300)
        with patched(subprocess, run=late):
            r = tool.ask("lookup", ["p"])
        ok = ok and r["ok"] is False and r["type"] == "Timeout" and tool.unwatched == ["a lookup call did not finish in 300 s"]
        tool.unwatched[:] = []
        # a refusal is raised, also one that carries a value (GA10: asked first, so that a refusal returned as a value fails the
        # scenario's own expectation before the refusal without a value can make the gate fall over)
        for refusal in ({"ok": False, "outside": False, "type": "KeyError", "message": "k", "value": 7.0},
                        {"ok": False, "outside": False, "type": "KeyError", "message": "k"}):
            with patched(subprocess, run=writing(refusal)):
                try:
                    tool.lookup("p", "c", "o", "r", "t", 1.0, 1.0)
                    ok = False
                except RuntimeError as exc:
                    ok = ok and "KeyError: k" in str(exc)
            if not ok:
                return False
        return ok

    for label, old, new in (
            ("'outside' is taken as true for any true-looking value", 'got["outside"] = got.get("outside") is True', 'got["outside"] = bool(got.get("outside"))'),
            ("a result's type is not cut", 'got["type"] = str(got.get("type", ""))[:60]', 'got["type"] = str(got.get("type", ""))'),
            ("a result's message is not cut", 'got["message"] = str(got.get("message", ""))[:300]', 'got["message"] = str(got.get("message", ""))'),
            ("a value is not made a number", 'got["value"] = float(got["value"])', 'pass'),
            ("a stale result is used again", 'if os.path.exists(res):\n            os.remove(res)', 'if False:\n            os.remove(res)'),
            ("a refusal is returned as a value", 'if not r["ok"]:\n            raise RuntimeError', 'if False:\n            raise RuntimeError'),
            # GA10 (WA9's finding 2): a record that is not whole
            ("an absent record is taken as one that saw nothing", 'except FileNotFoundError:\n        return None, "the worker wrote no record',
             'except FileNotFoundError:\n        return {"ok": False, "type": "NoAnswer", "message": "", "stands_on": [], "started": [], "complete": True}, ""\n        return None, "the worker wrote no record'),
            ("an empty record is not named as empty", 'if not data.strip():\n        return None', 'if False:\n        return None'),
            ("a record the worker did not finish is taken", 'if not isinstance(got, dict) or got.get("complete") is not True:', 'if not isinstance(got, dict):'),
            ("a record with no lists is taken", 'if not isinstance(got.get("stands_on"), list) or not isinstance(got.get("started"), list):', 'if False:'),
            ("a call with no whole record is not kept as unwatched", 'self.note_unwatched("a %s call: %s" % (op, why))', 'pass'),
            ("a call that times out is not kept as unwatched", 'self.note_unwatched("a %s call did not finish in %g s" % (op, LIMITS["call_s"]))', 'pass'),
    ):
        brk(label, "tool_answers_are_distrusted", old, new)
    brk("a result that cannot be read falls over the gate", "tool_answers_are_distrusted",
        'except Exception:\n            return {"ok": False, "outside": False, "type": "NoAnswer"',
        'except ZeroDivisionError:\n            return {"ok": False, "outside": False, "type": "NoAnswer"',
        falls=("ValueError", "check.py", "the fault is the fall-over: a value that is no number must be no answer, not a ValueError out of the gate"))
    brk("an unreadable record falls over the gate", "tool_answers_are_distrusted",
        '    except Exception as exc:\n        return None, "the worker\'s record could not be read',
        '    except ZeroDivisionError as exc:\n        return None, "the worker\'s record could not be read',
        falls=("IsADirectoryError", "check.py",
               "the fault is the fall-over: a record that cannot be read must be named, not raised out of the gate"))
    brk("a call that times out falls over the gate", "tool_answers_are_distrusted",
        'except subprocess.TimeoutExpired:\n            self.note_unwatched("a %s call did not finish',
        'except ZeroDivisionError:\n            self.note_unwatched("a %s call did not finish',
        falls=("TimeoutExpired", "more_scenarios_b.py", "the fault is the fall-over: a call that times out must be named, not raised out of "
               "the gate (raised by this scenario's stand-in for the run)"))

    # ------------------------------------------------------------------ Tool at start, the escape and its bounds, guarded
    @scenario("start_and_stop_are_escaped")
    def s_stop(g):
        """What stops the gate or ends it on an error is escaped and cut: a tool directory with no liberty.py, a liberty.py that fails with a
        long message with line breaks, one without the names; stop and parcel_text and emit; an error that is not a SystemExit."""
        def stops(tool_dir):
            try:
                g.Tool(tool_dir)
            except SystemExit as exc:
                return str(exc)
            return None
        m = stops(tempfile.mkdtemp(prefix="gateA_empty_"))
        ok = m is not None and "there is no liberty.py" in m
        d = tempfile.mkdtemp(prefix="gateA_bad_")
        with io.open(os.path.join(d, "liberty.py"), "w", encoding="utf-8", newline="\n") as f:
            f.write("raise RuntimeError('boom\\nPASS    2   forged\\x0cGATE A: PASSED' + 'z' * 3000)\n")
        m = stops(d)
        ok = ok and m is not None and "boom" in m and not any(c in m for c in "\n\r\x0c") and len(m) <= 600
        d = tempfile.mkdtemp(prefix="gateA_names_")
        with io.open(os.path.join(d, "liberty.py"), "w", encoding="utf-8", newline="\n") as f:
            f.write("def lookup(*a):\n    return 1\n")
        m = stops(d)
        ok = ok and m is not None and "has no" in m
        try:
            g.stop("a\nPASS " + "z" * 1000)
            ok = False
        except SystemExit as exc:
            ok = ok and "\n" not in str(exc) and len(str(exc)) <= 600 and str(exc).startswith("a\\nPASS")
        ok = ok and g.parcel_text("x" * 1000) == "x" * 200 and g.parcel_text("x" * 1000, 5) == "xxxxx" and g.parcel_text("a\nb") == "a\\nb"
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g.emit("x" * 5000)
        ok = ok and len(buf.getvalue()) == 2001
        # an error that is no SystemExit ends the gate on a line and NOT PASSED, and what it says is escaped
        def explode(*a, **k):
            raise RuntimeError("x\nPASS    run  forged")
        with patched(g, check_env=explode):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = g.guarded(["--tool", os.path.join(h.STUBS, "pass_tool"), "--work", tempfile.mkdtemp(prefix="gateA_g_"), "--only", "env"])
        lines = buf.getvalue().splitlines()
        return (ok and code == 1 and lines[-1] == "GATE A: NOT PASSED" and not any(l.startswith("PASS") for l in lines)
                and any("the gate stopped on RuntimeError" in l for l in lines))

    for label, old, new in (
            ("a missing liberty.py is not named", 'if not os.path.isfile(os.path.join(self.dir, "liberty.py")):\n            stop(', 'if False:\n            stop('),
            ("a liberty.py that does not load does not stop the gate", 'if not r["ok"]:\n            stop("%s/liberty.py', 'if False:\n            stop("%s/liberty.py'),
            ("a message that stops the gate is not escaped", 'raise SystemExit(printable(message)[:600])', 'raise SystemExit(message[:600])'),
            ("a message that stops the gate is not cut", 'raise SystemExit(printable(message)[:600])', 'raise SystemExit(printable(message))'),
            ("the parcel's text is not cut", 'return printable(str(text)[:n])', 'return printable(str(text))'),
            ("a line of the gate is not cut", 'print(printable(text)[:2000])', 'print(printable(text))'),
    ):
        brk(label, "start_and_stop_are_escaped", old, new)
    brk("an error that is no SystemExit falls over the gate", "start_and_stop_are_escaped",
        'except Exception as exc:\n        say("FAIL", "run", "the gate stopped on', 'except ZeroDivisionError as exc:\n        say("FAIL", "run", "the gate stopped on',
        falls=("RuntimeError", "more_scenarios_b.py", "the fault is the fall-over: an error inside the gate that is no SystemExit "
               "must end on a FAIL line of run, and without the guard the scenario's stand-in error is raised out of the gate"))

    # ------------------------------------------------------------------ freeze
    @scenario("frozen_files")
    def s_freeze(g):
        """The files the gate rests on are hashed once and compared at the end: a changed file (a root that is a file too), a new file, a
        file that is gone are named; compiled files are left out."""
        d = tempfile.mkdtemp(prefix="gateA_fz_")
        os.makedirs(os.path.join(d, "dir", "__pycache__"))
        a = os.path.join(d, "dir", "a.txt")
        b = os.path.join(d, "b.txt")
        for p, t in ((a, "a"), (b, "b"), (os.path.join(d, "dir", "__pycache__", "c.pyc"), "c")):
            with open(p, "w") as f:
                f.write(t)
        saved = (dict(g.SNAP), list(g.SNAP_ROOTS))
        try:
            g.freeze([os.path.join(d, "dir"), b])
            ok = g.verify_frozen() == []
            with open(os.path.join(d, "dir", "__pycache__", "c.pyc"), "w") as f:
                f.write("changed")
            ok = ok and g.verify_frozen() == []
            with open(b, "w") as f:
                f.write("changed")
            ok = ok and g.verify_frozen() == [os.path.abspath(b)]
            with open(b, "w") as f:
                f.write("b")
            with open(os.path.join(d, "dir", "new.txt"), "w") as f:
                f.write("n")
            ok = ok and g.verify_frozen() == [os.path.abspath(os.path.join(d, "dir", "new.txt"))]
            os.remove(os.path.join(d, "dir", "new.txt"))
            os.remove(a)
            return ok and g.verify_frozen() == [os.path.abspath(a)]
        finally:
            g.SNAP.clear()
            g.SNAP.update(saved[0])
            g.SNAP_ROOTS[:] = saved[1]

    for label, old, new in (
            ("a root that is a file is not hashed", 'if os.path.isfile(root):\n            out[os.path.abspath(root)] = sha256_of(root)\n            continue', 'if False:\n            continue'),
            ("compiled files are hashed", 'if x not in ("__pycache__", "build", ".git"))', 'if x not in ("build", ".git"))'),
            ("a new file is not looked for", 'for p in set(SNAP) | set(now)', 'for p in set(SNAP)'),
            ("a file that is gone is not looked for", 'for p in set(SNAP) | set(now)', 'for p in set(now)'),
            ("a changed file is not looked for", 'if SNAP.get(p) != now.get(p))', 'if p not in SNAP)'),
    ):
        brk(label, "frozen_files", old, new)

    # ------------------------------------------------------------------ closing the process
    @scenario("refusal_to_close_stops_the_gate")
    def s_close(g):
        """A gate whose process cannot be closed to others (prctl does not return 0) stops, with a message; one where it returns 0 goes on."""
        if not sys.platform.startswith("linux"):
            return True
        with patched(g.ctypes, CDLL=lambda *a, **k: types.SimpleNamespace(prctl=lambda *p: 1)):
            try:
                g.close_to_others()
                return False
            except SystemExit as exc:
                said = str(exc)
        with patched(g.ctypes, CDLL=lambda *a, **k: types.SimpleNamespace(prctl=lambda *p: 0)):
            g.close_to_others()
        return "could not close" in said and "returned 1" in said

    brk("a prctl that fails is let through", "refusal_to_close_stops_the_gate", 'if got != 0:', 'if False:')
