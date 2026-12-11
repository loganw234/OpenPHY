"""The fifth set of scenarios and breaks (gate A, round 9): what the verifier WA8 found unheld. See more_scenarios.py.

    pin_place                         confirm_pin_place on text shaped as the kits' files (pin lines indented): each refusal
    grid_rules_at_their_edges         grid_rules at each bound, just past it by the smallest step a float can take, and the kinds
    settle_cases                      gridpoint.measure: a NaN in the delay alone, in the slew alone; the driver's load grows; an
                                      input exactly at the tolerance; the no-load deck with no figure; a table entry of 0, inf, NaN
    nan_at_the_call_sites             1d's three comparisons and check 5's two, each with a NaN (not within() alone)
    neighbour_nan_at_every_index      the grid self-check with a NaN at each of the eight entries in turn
    summary_line_form                 the run's summary line ends " in N s", the form gates/run masks
    check_2_case_edges                check 2's own cases at each edge of its rule (near, far, past, the other coordinate, finite)
    causes_are_named                  odd inputs end on the gate's own FAIL line naming the cause: no pass_lines.A (or one that is
                                      a list or a text), 10**400 as a line; the five values of authority.json at 10**400 are
                                      refused by grid_rules by name (main's FAIL line for them is not asked); a timing file
                                      missing at each corner (a far case at inf is check_2_case_edges')

The simulator is never run here: gridpoint.measure gets a stand-in that answers each deck from the entry it was made for.
"""
import contextlib
import copy
import io
import json
import math
import os
import re
import sys
import tempfile
import types

THRESHOLDS = {"input_threshold_pct_rise": 50.0, "input_threshold_pct_fall": 50.0, "output_threshold_pct_rise": 50.0,
              "output_threshold_pct_fall": 50.0, "slew_lower_threshold_pct_rise": 20.0, "slew_lower_threshold_pct_fall": 20.0,
              "slew_upper_threshold_pct_rise": 80.0, "slew_upper_threshold_pct_fall": 80.0, "slew_derate_from_library": 1.0}
SPAN = 0.6      # (80 - 20) / 100, with the thresholds above


def up(x):
    return math.nextafter(x, math.inf)


def down(x):
    return math.nextafter(x, -math.inf)


def build(h, S, B, scenario, brk, patched, runr, has):
    KIT = "ihp-sg13g2"

    def judged(fn):
        def wrapped(g):
            try:
                return fn(g)
            except h.TYPING:
                raise
            except Exception as exc:
                return h.answer(exc, "judged (more_scenarios_e)")
        wrapped.__doc__ = fn.__doc__
        return wrapped

    def gp():
        import importlib
        return h.OVERRIDE.get("gridpoint") or importlib.import_module("gridpoint")

    def lr():
        import importlib
        return h.OVERRIDE.get("libref") or importlib.import_module("libref")

    # ------------------------------------------------------------------ C: confirm_pin_place
    TEXT = ["library (t) {",                      # 1
            "  cell (nand2) {",                   # 2
            "    area : 1.0;",                    # 3
            "    pin (A) {",                      # 4
            "      direction : input;",           # 5
            "      capacitance : 0.002;",         # 6
            "    }",                              # 7
            "    pin (B) {",                      # 8
            "      direction : input;",           # 9
            "      capacitance : 0.0021;",        # 10
            "    }",                              # 11
            "  }",                                # 12
            "  cell (inv) {",                     # 13
            "    pin (A) {",                      # 14
            "      capacitance : 0.003;",         # 15
            "    }",                              # 16
            "  }",                                # 17
            "}"]                                  # 18

    @scenario("pin_place")
    @judged
    def s_pin_place(g):
        """confirm_pin_place on a text shaped as the kits' files (every pin and cell line indented, as in all three): the quoted
        capacitance in place gives nothing; another pin between the pin line and the capacitance, another cell between the cell
        line and the capacitance, the lines out of order, each of the three line numbers off by one either way, a cell or pin line
        that names another (or a longer name that begins with it) and a line that is not a capacitance are each named. GA10: a
        cell line that holds the name only inside a longer one (nand2_1), another cell on the line right after the cell line,
        another pin on the line right before the capacitance, a rise_capacitance line, and a pin line with one quote alone
        (either side) are each named too; and the cases the list holds beyond these: the quoted pin as "A", text at column 0,
        a cell line 0 and a capacitance line past the end."""
        def at(cl, pl, nl):
            return {"cell_line": cl, "pin_line": pl, "line": nl}

        def says(got, sub):
            return any(sub in x for x in got)
        ok = g.confirm_pin_place(TEXT, at(2, 4, 6), "A", "nand2") == []
        ok = ok and g.confirm_pin_place(TEXT, at(2, 8, 10), "B", "nand2") == []
        ok = ok and g.confirm_pin_place(TEXT, at(13, 14, 15), "A", "inv") == []
        # another pin between: A's pin line, B's capacitance (the NAND's first pin quoted at the second pin's line)
        ok = ok and says(g.confirm_pin_place(TEXT, at(2, 4, 10), "A", "nand2"), "another pin starts between the pin line and the capacitance")
        # another cell between: nand2's cell line, inv's pin and capacitance
        got = g.confirm_pin_place(TEXT, at(2, 14, 15), "A", "nand2")
        ok = ok and says(got, "another cell starts between the cell line and the capacitance")
        # out of order, and beyond the text
        ok = ok and says(g.confirm_pin_place(TEXT, at(4, 2, 6), "A", "nand2"), "not in file order")
        ok = ok and says(g.confirm_pin_place(TEXT, at(2, 6, 4), "A", "nand2"), "not in file order")
        ok = ok and says(g.confirm_pin_place(TEXT, at(2, 4, 19), "A", "nand2"), "not in file order")
        ok = ok and says(g.confirm_pin_place(TEXT, at(0, 4, 6), "A", "nand2"), "not in file order")
        # each line number off by one, either way
        ok = ok and says(g.confirm_pin_place(TEXT, at(2, 4, 5), "A", "nand2"), "line 5 is not a capacitance")
        ok = ok and says(g.confirm_pin_place(TEXT, at(2, 4, 7), "A", "nand2"), "line 7 is not a capacitance")
        ok = ok and says(g.confirm_pin_place(TEXT, at(2, 3, 6), "A", "nand2"), "the pin line does not name it")
        ok = ok and says(g.confirm_pin_place(TEXT, at(2, 5, 6), "A", "nand2"), "the pin line does not name it")
        ok = ok and says(g.confirm_pin_place(TEXT, at(1, 4, 6), "A", "nand2"), "the cell line does not name nand2")
        ok = ok and says(g.confirm_pin_place(TEXT, at(3, 4, 6), "A", "nand2"), "the cell line does not name nand2")
        # names: another pin, another cell, a longer name that begins with the one asked
        ok = ok and says(g.confirm_pin_place(TEXT, at(2, 4, 6), "B", "nand2"), "the pin line does not name it")
        ok = ok and says(g.confirm_pin_place(TEXT, at(2, 4, 6), "A", "inv"), "the cell line does not name inv")
        longer = list(TEXT)
        longer[3] = "    pin (AB) {"
        ok = ok and says(g.confirm_pin_place(longer, at(2, 4, 6), "A", "nand2"), "the pin line does not name it")
        quoted = list(TEXT)
        quoted[3] = '    pin ("A") {'
        ok = ok and g.confirm_pin_place(quoted, at(2, 4, 6), "A", "nand2") == []
        # a pin line at column 0 is seen as well as an indented one
        flat = [l.lstrip() for l in TEXT]
        ok = ok and says(g.confirm_pin_place(flat, at(2, 4, 10), "A", "nand2"), "another pin starts")
        ok = ok and says(g.confirm_pin_place(flat, at(2, 14, 15), "A", "nand2"), "another cell starts")
        # GA10 (WA9's five missed breaks): the cell named as a word, not inside a longer name; another cell on the line just
        # after the cell line; another pin on the line just before the capacitance; a rise_capacitance line is not the
        # capacitance; a pin line with one quote only is not the pin's
        word = list(TEXT)
        word[1] = "  cell (nand2_1) {"
        ok = ok and says(g.confirm_pin_place(word, at(2, 4, 6), "A", "nand2"), "the cell line does not name nand2")
        next_cell = ["library (t) {", "  cell (nand2) {", "  cell (inv) {", "    pin (A) {", "      capacitance : 0.003;", "    }", "  }", "}"]
        ok = ok and says(g.confirm_pin_place(next_cell, at(2, 4, 5), "A", "nand2"), "another cell starts between the cell line and the capacitance")
        pin_before = ["library (t) {", "  cell (nand2) {", "    pin (A) {", "    pin (B) {", "      capacitance : 0.002;", "    }", "  }", "}"]
        ok = ok and says(g.confirm_pin_place(pin_before, at(2, 3, 5), "A", "nand2"), "another pin starts between the pin line and the capacitance")
        rise = list(TEXT)
        rise[5] = "      rise_capacitance : 0.002;"
        ok = ok and says(g.confirm_pin_place(rise, at(2, 4, 6), "A", "nand2"), "line 6 is not a capacitance")
        for one_quote in ('    pin ("A) {', '    pin (A") {'):
            half = list(TEXT)
            half[3] = one_quote
            ok = ok and says(g.confirm_pin_place(half, at(2, 4, 6), "A", "nand2"), "the pin line does not name it")
        return ok

    for label, old, new in (
            ("confirm_pin_place does not look for another cell (WA8's M8)", 'if [i for i in range(cl, nl - 1) if re.match(r"^\\s*cell\\s*\\(", lines[i])]:', 'if False:'),
            ("confirm_pin_place does not look for another pin", 'if [i for i in range(pl, nl - 1) if re.match(r"^\\s*pin\\s*\\(", lines[i])]:', 'if False:'),
            ("confirm_pin_place sees only a pin line at column 0 (WA8's finding 1)", 'if [i for i in range(pl, nl - 1) if re.match(r"^\\s*pin\\s*\\(", lines[i])]:',
             'if [i for i in range(pl, nl - 1) if re.match(r"^pin\\s*\\(", lines[i])]:'),
            ("confirm_pin_place sees only a cell line at column 0", 'if [i for i in range(cl, nl - 1) if re.match(r"^\\s*cell\\s*\\(", lines[i])]:',
             'if [i for i in range(cl, nl - 1) if re.match(r"^cell\\s*\\(", lines[i])]:'),
            ("confirm_pin_place looks for another pin only up to the line before the capacitance's", 'if [i for i in range(pl, nl - 1) if re.match(r"^\\s*pin\\s*\\(", lines[i])]:',
             'if [i for i in range(pl, nl - 3) if re.match(r"^\\s*pin\\s*\\(", lines[i])]:'),
            ("the cell, pin and capacitance lines may be in any order", 'if not (1 <= cl < pl < nl <= len(lines)):', 'if not (1 <= cl and nl <= len(lines)):'),
            ("the pin capacitance's cell line is not read", 'if not re.search(r"\\b%s\\b" % re.escape(cell), lines[cl - 1]):', 'if False:'),
            ("the pin line is not read", 'if not re.match(r"^\\s*pin\\s*\\(\\s*(?:\\"%s\\"|%s)\\s*\\)" % (re.escape(pin), re.escape(pin)), lines[pl - 1]):', 'if False:'),
            ("a pin line whose name begins with the pin's is taken", 'if not re.match(r"^\\s*pin\\s*\\(\\s*(?:\\"%s\\"|%s)\\s*\\)" % (re.escape(pin), re.escape(pin)), lines[pl - 1]):',
             'if not re.match(r"^\\s*pin\\s*\\(\\s*\\"?%s" % re.escape(pin), lines[pl - 1]):'),
            ("the capacitance line is not read", 'if not re.match(r"^\\s*capacitance\\s*:", lines[nl - 1]):', 'if False:'),
            # GA10: WA9's five breaks of confirm_pin_place, missed on its copy
            ("the cell line need not name the cell as a word (WA9's break)", 'if not re.search(r"\\b%s\\b" % re.escape(cell), lines[cl - 1]):',
             'if not re.search(r"%s" % re.escape(cell), lines[cl - 1]):'),
            ("another cell is looked for only from the second line after the cell line (WA9's break)",
             'if [i for i in range(cl, nl - 1) if re.match(r"^\\s*cell\\s*\\(", lines[i])]:', 'if [i for i in range(cl + 1, nl - 1) if re.match(r"^\\s*cell\\s*\\(", lines[i])]:'),
            ("another pin is not looked for on the line just before the capacitance (WA9's break)",
             'if [i for i in range(pl, nl - 1) if re.match(r"^\\s*pin\\s*\\(", lines[i])]:', 'if [i for i in range(pl, nl - 2) if re.match(r"^\\s*pin\\s*\\(", lines[i])]:'),
            ("a rise_capacitance line is taken as the capacitance (WA9's break)", 'if not re.match(r"^\\s*capacitance\\s*:", lines[nl - 1]):',
             'if not re.match(r"^\\s*\\w*capacitance\\s*:", lines[nl - 1]):'),
            ("a pin line with one quote is taken (WA9's break)", 'if not re.match(r"^\\s*pin\\s*\\(\\s*(?:\\"%s\\"|%s)\\s*\\)" % (re.escape(pin), re.escape(pin)), lines[pl - 1]):',
             'if not re.match(r"^\\s*pin\\s*\\(\\s*\\"?%s\\"?\\s*\\)" % re.escape(pin), lines[pl - 1]):'),
    ):
        brk(label, "pin_place", old, new)
    brk("a capacitance line beyond the file is taken", "pin_place", 'if not (1 <= cl < pl < nl <= len(lines)):', 'if not (1 <= cl < pl < nl <= len(lines) + 5):',
        falls=("IndexError", "check.py", "GA10, read: the break's only effect is this raise, there is no answer it could give instead: " + "a line number past the file's end is looked up in the file"))

    @scenario("pin_place_in_a_kit_file", True)
    @judged
    def s_pin_place_kit(g):
        """Check 1a on SG13G2's own slow file: the worksheet as it is PASSes; the capacitance of the NAND's first pin quoted at the
        second pin's capacitance line (its text, its value; the first pin's own pin line) FAILs, naming another pin between; the
        NAND's two pins in the other order FAIL, naming the order."""
        def one(mutate):
            a = copy.deepcopy(h.AUTH)
            mutate(a["kits"][KIT]["second_cell_pin_capacitance"])
            kit = g.Kit(KIT, a, h.PDK, tempfile.mkdtemp(prefix="gateA_work_"))
            return [(m, t) for m, n, t in h.run(g, g.check_1a, [kit], a, {}) if n == "1a"]
        ok = [m for m, _t in one(lambda x: None)] == ["PASS"]

        def at_second(x):
            x[0].update(line=x[1]["line"], text=x[1]["text"], value_pf=x[1]["value_pf"])
        got = one(at_second)
        ok = ok and len(got) == 1 and got[0][0] == "FAIL" and "pin A: another pin starts between the pin line and the capacitance" in got[0][1]
        got = one(lambda x: x.reverse())
        return ok and len(got) == 1 and got[0][0] == "FAIL" and "are not the second cell's input pins" in got[0][1]

    for label, old, new in (
            ("1a does not ask the NAND's pins to be in the cell's order (WA8's M16)", 'if [x["pin"] for x in npins] != list(k.nand["input_pins"]):', 'if False:'),
            ("1a does not confirm where the NAND's pin capacitances are", '            bad += confirm_pin_place(slow, x, x["pin"], k.nand["cell"])\n', '            pass\n'),
            ("confirm_pin_place sees only a pin line at column 0, on a kit file", 'if [i for i in range(pl, nl - 1) if re.match(r"^\\s*pin\\s*\\(", lines[i])]:',
             'if [i for i in range(pl, nl - 1) if re.match(r"^pin\\s*\\(", lines[i])]:'),
    ):
        brk(label, "pin_place_in_a_kit_file", old, new)

    # ------------------------------------------------------------------ D: grid_rules at the edges of each bound
    @scenario("grid_rules_at_their_edges")
    @judged
    def s_rule_edges(g):
        """Each bound of grid_rules, the value at it taken and the next float past it refused (not 3.01 for 3.0); the kinds each
        value must not be, as the list has them (a bool, -inf for tune and margin, an integer too large for a float, a string, None,
        a tuple or a text for the sweep); a sweep of 20 taken and of 21 refused; a sweep with a bool in it refused."""
        def refused(key, v):
            a = copy.deepcopy(h.AUTH)
            a["grid_points"][key]["value"] = v
            try:
                g.grid_rules(a)
            except ValueError as exc:
                return key in str(exc)
            return False
        big = 10 ** 400
        ok = True
        for key, good, bad in (
                ("at_least_counted", (4, 8), (3, 9, True, False, 4.0, big, -big, "4", None)),
                ("tune_within_percent", (0.1, 3.0, 1, 3), (down(0.1), up(3.0), True, -math.inf, math.inf, math.nan, big, "1", None, [1.0])),
                ("self_check_margin", (1.0, 3.0, 1, 3, 2), (down(1.0), up(3.0), True, False, -math.inf, math.inf, math.nan, big, "1", None)),
                ("rounds", (2, 20), (1, 21, True, 2.0, big, "6", None)),
                ("sweep", ([0.0, 0.5, 20.0], [0, 1, 2], [-0.0, 1.0, 2.0], [0.0] + [float(i) for i in range(1, 20)], [0.0, 1.0, up(1.0)]),
                 ([up(0.0), 1.0, 2.0], [0.0, 1.0, up(20.0)], [0.0, 1.0, 1.0], [0.0] + [float(i) for i in range(1, 21)], [0.0, 1.0],
                  [0.0, True, 2.0], [0.0, 1.0, big], [0.0, 1.0, -math.inf], (0.0, 1.0, 2.0), "0, 1, 2", None, [0.0, 2.0, 1.0]))):
            for v in good:
                ok = ok and not refused(key, v)
            for v in bad:
                ok = ok and refused(key, v)
        return ok

    for label, old, new in (
            ("a sweep of more than 20 multiples is taken (WA8's M1)", 'and 3 <= len(sw) <= 20 and', 'and 3 <= len(sw) and'),
            ("a tolerance just over 3 is taken (WA8's M2)", 'and 0.1 <= out["tune_within_percent"] <= 3.0', 'and 0.1 <= out["tune_within_percent"] <= 3.009'),
            ("a tolerance just under 0.1 is taken", 'and 0.1 <= out["tune_within_percent"] <= 3.0', 'and 0.0999 <= out["tune_within_percent"] <= 3.0'),
            ("a tolerance is not asked to be a finite number (WA7's W5)", 'if not (finite(out["tune_within_percent"]) and', 'if not (isinstance(out["tune_within_percent"], (int, float)) and'),
            ("a margin that is a bool is taken (WA8's M3)", 'if not (finite(out["self_check_margin"]) and', 'if not (isinstance(out["self_check_margin"], (int, float)) and'),
            ("a margin just under 1 is taken", 'and 1.0 <= out["self_check_margin"] <= 3.0', 'and 0.999 <= out["self_check_margin"] <= 3.0'),
            ("a margin just over 3 is taken", 'and 1.0 <= out["self_check_margin"] <= 3.0', 'and 1.0 <= out["self_check_margin"] <= 3.001'),
            ("a sweep whose last multiple is just over 20 is taken (WA8's M4)", 'and sw[-1] <= 20.0):', 'and sw[-1] <= 20.5):'),
            ("a sweep that is not a list is taken", 'if not (isinstance(sw, list) and 3 <= len(sw)', 'if not (isinstance(sw, (list, tuple)) and 3 <= len(sw)'),
            ("a sweep's multiples are not asked to be finite numbers", 'and all(finite(x) for x in sw) and sw[0] == 0', 'and sw[0] == 0'),
            ("a sweep that starts just above 0 is taken", 'and sw[0] == 0\n', 'and abs(sw[0]) < 1e-300\n'),
    ):
        brk(label, "grid_rules_at_their_edges", old, new)
    brk("an integer too large for a float stops the gate (WA8's finding 9)", "grid_rules_at_their_edges",
        '    try:\n        return math.isfinite(v)\n    except OverflowError:\n        return False', '    return math.isfinite(v)',
        falls=("OverflowError", "check.py", "the fault is the fall-over: 10**400 must be named as no finite number, and without the "
               "guard math.isfinite raises on it"))

    # ------------------------------------------------------------------ D and E: gridpoint.measure with a stand-in simulator
    def stand_in(es, answer):
        """A simulator for gridpoint.measure: each pair of a deck is answered by answer(entry index, driver load fF) ->
        (slew at the driven input in the table's terms, ps; delay ps)."""
        state = {"decks": 0}

        def run(kit, corner, body, name, cells=True, need=()):
            state["decks"] += 1
            m = {}
            n = 0
            while ("Vg%d " % n) in body:
                ramp = re.search(r"^Vg%d g%d 0 pwl\(0 (\S+) ([0-9.e+-]+)p \S+ ([0-9.e+-]+)p" % (n, n), body, re.M)
                arc = "rise" if ramp.group(1) == "0" else "fall"
                full = float(ramp.group(3)) - float(ramp.group(2))
                s = full * SPAN / THRESHOLDS["slew_derate_from_library"]
                cd = re.search(r"^Cd%d a%d 0 ([0-9.e+-]+)f" % (n, n), body, re.M)
                c = float(cd.group(1)) if cd else 0.0
                load = float(re.search(r"^Cl%d y%d 0 ([0-9.e+-]+)f" % (n, n), body, re.M).group(1))
                i = min((j for j in range(len(es)) if es[j]["arc"] == arc), key=lambda j: abs(es[j]["load_ff"] - load) + abs(es[j]["slew_ps"] - s))
                slew, delay = answer(i, c)
                m["si%d" % n] = slew * THRESHOLDS["slew_derate_from_library"] * 1e-12
                m["dg%d" % n] = delay * 1e-12
                n += 1
            return types.SimpleNamespace(measures=m, workdir="w")
        return run, state

    def normal(es):
        """Every entry reachable: the slew is 0.4 s at no load and rises with the driver's load C as s / 20 per fF and s / 400 per fF^2."""
        def answer(i, c):
            s = es[i]["slew_ps"]
            return 0.4 * s + (s / 20.0) * c + (s / 400.0) * c * c, es[i]["table_ps"] * 1.03
        return answer

    def seen(slew_ps):
        """The figure gridpoint gets back for a slew the stand-in gives: through the deck's measurement and back to ps."""
        return (slew_ps * THRESHOLDS["slew_derate_from_library"] * 1e-12) * 1e12 / THRESHOLDS["slew_derate_from_library"]

    @scenario("settle_cases", True)
    @judged
    def s_settle(g):
        """gridpoint.measure, case by case against a stand-in: a deck whose delay alone is NaN, or whose slew alone is NaN, is never
        the one taken (the entry: no figure, not reached); an entry that every deck of the sweep leaves under its slew is reached
        by a driver load that grows; an input exactly at the tolerance is reached, and with the tolerance one float lower it is not; the deck
        with no load giving no figure while every other is slower than the entry ends that entry, for that cause, named on the
        gate's line; a table entry of 0, inf or NaN in its delay, slew or load, and a slew or load of -1, is named before any
        deck (any other end of such a case fails it); a delay of -1 is taken (only its size is divided by). GA10: a NaN slew at
        the deck with no load alone is never taken (asked first, and the scenario ends there if it fails; so do the odd
        entries, each)."""
        G, L = gp(), lr()
        kit = [x for x in h.kits_of(g) if x.id == KIT][0]
        rules = g.grid_rules(h.AUTH)
        lib = L.Lib(kit.path("slow"))
        inv = kit.inv
        ok = True
        with patched(lib, thresholds=lambda: dict(THRESHOLDS)):
            es = G.entries(lib, inv)
            slow_i = list(range(len(es)))
            base = normal(es)
            run, _st = stand_in(es, base)
            res = G.measure(KIT, {}, lib, inv, "x", run, rules=rules)
            ok = ok and len(es) == 8 and all(res[i]["reached"] for i in slow_i)
            y, z, w, x = 1, 2, 5, 6          # two entries of each arc
            # GA10, asked first: a NaN slew at the deck with no load alone (its delay finite) is never taken, and the entry is
            # reached by its loaded decks (a deck with that NaN taken would be the "best" of every round, and nothing settles)
            def nan_unloaded(i, c):
                s, d = base(i, c)
                return (math.nan, d) if (i == z and c == 0.0) else (s, d)
            run, _st = stand_in(es, nan_unloaded)
            res = G.measure(KIT, {}, lib, inv, "x", run, rules=rules)
            ok = ok and res[z]["reached"] is True and res[z]["unsettled"] is False and not res[z].get("no_figure")
            if not ok:
                return False
            # a NaN in the delay alone (WA8's M5), in the slew alone
            for which, at in (("delay", y), ("slew", z)):
                def ans(i, c, which=which, at=at):
                    s, d = base(i, c)
                    if i == at:
                        return (s, math.nan) if which == "delay" else (math.nan, d)
                    return s, d
                run, _st = stand_in(es, ans)
                res = G.measure(KIT, {}, lib, inv, "x", run, rules=rules)
                ok = ok and res[at]["reached"] is False and res[at].get("no_figure") is True
                ok = ok and all(res[i]["reached"] for i in slow_i if i != at)
            # the driver's load grows when every deck of the sweep is under the entry (WA8's M6)
            cmax = max(rules["sweep"]) * G.first_guess(lib, inv, es[w])

            def grows(i, c):
                if i == w:
                    return es[w]["slew_ps"] * (0.5 + 0.5 * c / (4.0 * cmax)), es[w]["table_ps"]
                return base(i, c)
            run, _st = stand_in(es, grows)
            res = G.measure(KIT, {}, lib, inv, "x", run, rules=rules)
            ok = ok and res[w]["reached"] is True and res[w]["c_drv_ff"] > 2.0 * cmax
            # an input exactly at the tolerance is reached; the next float above is not (WA8's M7)
            target = es[x]["slew_ps"]
            got = seen(target * 1.007)
            tol = abs(got / target - 1.0) * 100.0

            def flat(i, c):
                return (target * 1.007, es[x]["table_ps"]) if i == x else base(i, c)
            run, _st = stand_in(es, flat)
            res = G.measure(KIT, {}, lib, inv, "x", run, rules=dict(rules, tune_within_percent=tol))
            ok = ok and res[x]["reached"] is True
            run, _st = stand_in(es, flat)
            res = G.measure(KIT, {}, lib, inv, "x", run, rules=dict(rules, tune_within_percent=down(tol)))
            ok = ok and res[x]["reached"] is False
            # no figure at no load, every loaded deck slower than the entry (WA8's finding 8)
            def no_load(i, c):
                if i == y:
                    return (math.nan, math.nan) if c == 0.0 else (es[y]["slew_ps"] * 2.0 + c, es[y]["table_ps"])
                return base(i, c)
            run, _st = stand_in(es, no_load)
            res = G.measure(KIT, {}, lib, inv, "x", run, rules=rules)
            ok = ok and res[y]["reached"] is False and res[y].get("no_load_missing") is True and res[y]["c_drv_ff"] > 0.0
            # and the gate's line names that cause
            lines = h.run(g, g.check_6_grid, [kit], {KIT: "grid_points"}, 15.0, "t", lambda *a, **k: res, ("slow",), rules)
            ok = ok and any("the deck with no load added gave no finite figure" in t for m, n, t in lines)
            ok = ok and not any("list index out of range" in t for m, n, t in lines)
        # an entry of the table of 0, inf or NaN, in its delay, its slew or its load: named before any deck (WA8's finding 9);
        # a delay of -1 ps is taken (only its size is divided by), a slew or load of -1 is not
        real_entries = G.entries
        for field, what in (("table_ps", "delay"), ("slew_ps", "slew entry"), ("load_ff", "load entry")):
            for v, word in ((0.0, "0.0"), (math.inf, "inf"), (math.nan, "nan"), (-1.0, "-1.0")):
                def odd_entries(lib_, inv_, field=field, v=v):
                    out = real_entries(lib_, inv_)
                    out[3] = dict(out[3])
                    out[3][field] = v
                    return out
                run, st = stand_in(es, base)
                try:
                    with patched(G, entries=odd_entries), patched(lib, thresholds=lambda: dict(THRESHOLDS)):
                        G.measure(KIT, {}, lib, inv, "x", run, rules=rules)
                    ok = ok and field == "table_ps" and v == -1.0
                except ValueError as exc:
                    ok = ok and not (field == "table_ps" and v == -1.0)
                    ok = ok and ("the table's %s is %s" % (what, word)) in str(exc) and st["decks"] == 0
                except Exception as exc:
                    if field == "table_ps" and v == -1.0:
                        # a delay of -1 is taken: the stand-in may then fail on it, which is no fault of the gate's
                        h.answer(exc, "settle_cases (odd entries)")
                    else:
                        ok = False      # (GA10) an entry that must be refused by name before any deck was not
                if not ok:
                    return False
        # a Liberty number too large for a float reads as inf (float of text), which the line above names
        ok = ok and math.isinf(float("1" + "0" * 400))
        return ok

    for label, old, new, target in (
            ("a deck with a finite slew and a NaN delay is taken (WA8's M5)", 't = sorted(x for x in tried[i] if math.isfinite(x[1]) and math.isfinite(x[2]))',
             't = sorted(x for x in tried[i] if math.isfinite(x[1]))', "gridpoint.py"),
            ("a deck with a NaN slew and a finite delay is taken", 't = sorted(x for x in tried[i] if math.isfinite(x[1]) and math.isfinite(x[2]))',
             't = sorted(x for x in tried[i] if math.isfinite(x[2]))', "gridpoint.py"),
            ("the driver's load does not grow when every deck is under the entry (WA8's M6)", 'return below[-1][0] * 2.0 + 1.0', 'return below[-1][0] * 1.0', "gridpoint.py"),
            ("an input exactly at the tolerance is not reached (WA8's M7)", '* 100.0 <= tune_within:', '* 100.0 < tune_within:', "gridpoint.py"),
            ("an input a little past the tolerance is reached", '* 100.0 <= tune_within:', '* 100.0 <= tune_within * 1.000001:', "gridpoint.py"),
            ("a table entry of 0, inf or NaN is not named", 'if not (isinstance(v, float) and math.isfinite(v) and ok(v)):', 'if False:', "gridpoint.py"),
            ("a delay of 0 is taken", '("table_ps", "delay", lambda v: v != 0)', '("table_ps", "delay", lambda v: True)', "gridpoint.py"),
            ("a negative slew or load entry is taken (WA9's break)", '("slew_ps", "slew entry", lambda v: v > 0), ("load_ff", "load entry", lambda v: v > 0)',
             '("slew_ps", "slew entry", lambda v: v != 0), ("load_ff", "load entry", lambda v: v != 0)', "gridpoint.py"),
            ("a negative delay entry is refused (WA9's break)", '("table_ps", "delay", lambda v: v != 0)', '("table_ps", "delay", lambda v: v > 0)', "gridpoint.py"),
            ("the gate's line does not name the missing no-load figure", 'if e.get("no_load_missing")', 'if False', "check.py"),
    ):
        brk(label, "settle_cases", old, new, target)
    brk("no figure at no load ends on a list index (WA8's finding 8)", "settle_cases", 'if not below and t[0][0] != 0.0:', 'if False:', "gridpoint.py",
        falls=("IndexError", "gridpoint.py", "the fault is the fall-over (WA8's finding 8): with no deck below the entry and the "
               "no-load deck giving no figure, the bracket looks for an entry below that is not there"))

    # ------------------------------------------------------------------ D: the call sites of 1d and check 5 with a NaN
    class Prof(object):
        def __init__(self, delays):
            self.delays = delays

        def gate_delay_ps(self, c):
            v = self.delays[c]
            return types.SimpleNamespace(value=lambda: v)

    @scenario("nan_at_the_call_sites", True)
    @judged
    def s_call_sites(g):
        """1d with a tool whose lookups are NaN: each lookup line FAILs and each pin line PASSes; with NaN for the inverter's pin
        only, that line alone FAILs; for the NAND's pins only, those two alone. Check 5 with a profile delay of NaN: each corner
        FAILs; with the right delays and the hand's slow figure NaN, slow alone FAILs."""
        k = [x for x in h.kits_of(g) if x.id == KIT]

        def tool(inside, pin_body=None):
            d = tempfile.mkdtemp(prefix="gateA_fake_")
            with open(os.path.join(d, "liberty.py"), "w", encoding="utf-8", newline="\n") as f:
                f.write(h.fake_source(inside, pin_body=pin_body))
            return g.Tool(d)

        def split(lines):
            look = [m for m, n, t in lines if n == "1d" and "pin capacitance" not in t]
            inv = [m for m, n, t in lines if n == "1d" and "pin capacitance of %s" % k[0].inv["cell"].split("__")[-1] in t]
            nand = [m for m, n, t in lines if n == "1d" and "pin capacitance of %s" % k[0].nand["cell"].split("__")[-1] in t]
            return look, inv, nand
        look, inv, nand = split(h.run(g, g.check_1d, k, tool("float('nan')"), 0.1))
        ok = len(look) >= 1 and set(look) == {"FAIL"} and inv == ["PASS"] and nand == ["PASS", "PASS"]
        look, inv, nand = split(h.run(g, g.check_1d, k, tool("r['expected_ps']", "return float('nan') if cell == %r else _caps()[(cell, pin)]" % k[0].inv["cell"]), 0.1))
        ok = ok and set(look) == {"PASS"} and inv == ["FAIL"] and nand == ["PASS", "PASS"]
        look, inv, nand = split(h.run(g, g.check_1d, k, tool("r['expected_ps']", "return float('nan') if cell == %r else _caps()[(cell, pin)]" % k[0].nand["cell"]), 0.1))
        ok = ok and set(look) == {"PASS"} and inv == ["PASS"] and nand == ["FAIL", "FAIL"]
        L = lr()
        right = {c: L.Lib(k[0].path(c)).fixed_point_fo4(k[0].inv["cell"], k[0].inv["input_pin"], k[0].inv["output_pin"])[0] for c in g.CORNERS}
        five = lambda kits, prof: [m for m, n, t in h.run(g, g.check_5, kits, {KIT: prof}, 1.0) if n == "5"]
        ok = ok and five(k, Prof(right)) == ["PASS", "PASS", "PASS"]
        ok = ok and five(k, Prof({c: math.nan for c in g.CORNERS})) == ["FAIL", "FAIL", "FAIL"]
        a = copy.deepcopy(h.AUTH)
        a["kits"][KIT]["hand_fo4_slow"]["delay_ps"] = math.nan
        k2 = [x for x in h.kits_of(g, a) if x.id == KIT]
        ok = ok and five(k2, Prof(right)) == ["FAIL", "PASS", "PASS"]
        return ok

    for label, old, new in (
            ("1d's lookups compared the old way, a NaN passes (WA8's M10)", 'say("PASS" if within(d, line) else "FAIL", "1d", "%s %s %s %s %s at',
             'say("PASS" if not abs(d) > line else "FAIL", "1d", "%s %s %s %s %s at'),
            ("1d's inverter pin compared the old way", 'say("PASS" if within(d, line) else "FAIL", "1d", "%s pin capacitance of %s %s: tool %.6g fF, file %.6g fF (%+.4f percent, line %g)"\n            % (k.id, k.inv',
             'say("PASS" if not abs(d) > line else "FAIL", "1d", "%s pin capacitance of %s %s: tool %.6g fF, file %.6g fF (%+.4f percent, line %g)"\n            % (k.id, k.inv'),
            ("1d's NAND pins compared the old way", 'say("PASS" if within(d, line) else "FAIL", "1d", "%s pin capacitance of %s %s: tool %.6g fF, file %.6g fF (%+.4f percent, line %g)"\n                % (k.id, k.nand',
             'say("PASS" if not abs(d) > line else "FAIL", "1d", "%s pin capacitance of %s %s: tool %.6g fF, file %.6g fF (%+.4f percent, line %g)"\n                % (k.id, k.nand'),
            ("check 5 against the reader compared the old way (WA8's M11)", 'ok = within(d1, line)', 'ok = not abs(d1) > line'),
            ("check 5 against the hand compared the old way", 'ok = ok and within(d2, line)', 'ok = ok and not abs(d2) > line'),
    ):
        brk(label, "nan_at_the_call_sites", old, new)

    # ------------------------------------------------------------------ D: the self-check with a NaN at each entry
    @scenario("neighbour_nan_at_every_index", True)
    @judged
    def s_every_index(g):
        """The grid self-check, the neighbouring table read as 50 percent off at every entry but one, which is NaN: NO PASS, for the
        NaN at each of the eight entries in turn; and with no NaN, no NO PASS."""
        kit = [x for x in h.kits_of(g) if x.id == KIT][0]
        L = lr()
        libs = {c: L.Lib(kit.path(c)) for c in g.CORNERS}
        got = {c: gp().entries(libs[c], kit.inv) for c in libs}
        nopass = lambda lines: [t for m, n, t in lines if m == "FAIL" and "NO PASS" in t]
        ok = True
        for i in range(8):
            def nb(a, b, inv, es, i=i):
                return [math.nan if j == i else 50.0 for j in range(len(es))]
            with patched(gp(), neighbour_tables=nb):
                ok = ok and len(nopass(h.run(g, g.check_6_grid_resolving, kit, libs, got, 15.0, True, 1.0))) == 1
        with patched(gp(), neighbour_tables=lambda a, b, inv, es: [50.0] * len(es)):
            ok = ok and nopass(h.run(g, g.check_6_grid_resolving, kit, libs, got, 15.0, True, 1.0)) == []
        return ok

    for label, old, new in (
            ("the self-check takes a NaN only where it comes first", 'if best is None or (finite(best[0]) and (not finite(dv) or abs(dv) < abs(best[0]))):',
             'if best is None or abs(dv) < abs(best[0]):'),
            ("the self-check reads only each corner's first entry (WA8's M12)", 'for e, dv in zip(got[here], diffs):', 'for e, dv in zip(got[here][:1], diffs[:1]):'),
            ("the self-check reads only the first seven entries", 'for e, dv in zip(got[here], diffs):', 'for e, dv in zip(got[here][:7], diffs[:7]):'),
    ):
        brk(label, "neighbour_nan_at_every_index", old, new)

    # ------------------------------------------------------------------ D: the summary line's form
    @scenario("summary_line_form", True)
    @judged
    def s_summary(g):
        """The run's summary line is exactly "        N passed, N failed, N reports with no pass line, in N s", the time a whole
        number of seconds, the form gates/run's steady() masks; it comes just before the verdict line."""
        attrs = {("check_" + n): (lambda *a, **k: {}) for n in g.ORDER}
        attrs["check_6_grid"] = lambda *a, **k: None
        buf = io.StringIO()
        g.LINES[:] = []
        with patched(g, **attrs):
            with contextlib.redirect_stdout(buf):
                g.main(["--tool", os.path.join(h.STUBS, "pass_tool"), "--work", tempfile.mkdtemp(prefix="gateA_sum_"), "--only", "1b"])
        lines = buf.getvalue().splitlines()
        return (len(lines) >= 2 and re.match(r"^        \d+ passed, \d+ failed, \d+ reports with no pass line, in \d+ s$", lines[-2]) is not None
                and lines[-1].startswith("GATE A: "))

    for label, old, new in (
            ("the summary's time is printed with a decimal (WA8's M9)", 'in %.0f s" % (passes, fails, reports', 'in %.1f s" % (passes, fails, reports'),
            ("the summary's time is printed in another form", 'reports with no pass line, in %.0f s"', 'reports with no pass line, %.0f s taken"'),
    ):
        brk(label, "summary_line_form", old, new)

    # ------------------------------------------------------------------ D and E: check 2's own cases at the edges of their rule
    @scenario("check_2_case_edges")
    @judged
    def s_case_edges(g):
        """case_faults at each edge of its rule, one case moved at a time, every case on the slew axis (the load axis is asked at
        no edge: stated in the README): far at exactly 1.4 times the last entry taken and at the float below refused (WA8's M13),
        at exactly 0.6 times the first taken and the float above refused; near at the largest ratio within 0.02 taken and the next
        refused; a point at the end itself refused (not beyond), and a point a part in 1e12 past it taken; the other coordinate (the
        load of a slew-axis case) at its axis's end taken and the float past refused; a point at inf, -inf, NaN or 10**400 refused
        by name."""
        k0 = [x for x in h.kits_of(g) if x.id == KIT][0]
        a1, a2, _rows = g.worksheet_numbers(k0.hand("H1"))
        ends = {"input_net_transition": (a1[0] * 1000.0, a1[-1] * 1000.0), "total_output_net_capacitance": (a2[0] * 1000.0, a2[-1] * 1000.0)}
        cases = h.AUTH["kits"][KIT]["outside"]["cases"]
        coord = {"input_net_transition": "input_transition_ps", "total_output_net_capacitance": "load_ff"}

        def find(axis, side, beyond):
            return [i for i, c in enumerate(cases) if (c["axis"], c["side"], c["beyond"]) == (axis, side, beyond)][0]

        def faults(i, field, v):
            a = copy.deepcopy(h.AUTH)
            a["kits"][KIT]["outside"]["cases"][i][field] = v
            k = [x for x in h.kits_of(g, a) if x.id == KIT][0]
            cid = cases[i]["id"]
            return [f for f in g.case_faults(k) if f.startswith(cid + ":") or f.startswith(cid + " ")]

        def at_ratio(limit, r, side_ok, failing):
            """The last float v, going from limit * r in the direction `failing`, for which side_ok(v / limit) holds, and the
            next float that way, for which it does not (failing is up or down)."""
            # by halving between a value that holds and one that does not, never by stepping a float at a time (a break that
            # moves the edge far would make that a walk of 1e11 steps)
            back = down if failing is up else up
            sign = 1.0 if failing is up else -1.0
            a = limit * r
            for _ in range(64):
                if side_ok(a / limit):
                    break
                a = back(a)
            d = abs(a) * 1e-15
            while side_ok((a + sign * d) / limit) and d < abs(a):
                d *= 2.0
            b = a + sign * d
            for _ in range(200):
                m = 0.5 * (a + b)
                if m == a or m == b:
                    break
                if side_ok(m / limit):
                    a = m
                else:
                    b = m
            return a, failing(a)
        ok = g.case_faults(k0) == []
        axis = "input_net_transition"
        lo, hi = ends[axis]
        f = coord[axis]
        i = find(axis, "above", "far")
        take, refuse = at_ratio(hi, 1.4, lambda r: r >= 1.4, down)
        ok = ok and faults(i, f, take) == [] and any("not far beyond" in x for x in faults(i, f, refuse))
        i = find(axis, "below", "far")
        take, refuse = at_ratio(lo, 0.6, lambda r: r <= 0.6, up)
        ok = ok and faults(i, f, take) == [] and any("not far beyond" in x for x in faults(i, f, refuse))
        i = find(axis, "above", "near")
        # the edge is found by the rule as the README states it (0.02), not by the gate's own NEAR_RATIO, which a break moves
        take, refuse = at_ratio(hi, 1.02, lambda r: abs(r - 1.0) <= 0.02, up)
        ok = ok and faults(i, f, take) == [] and any("not just beyond" in x for x in faults(i, f, refuse))
        # the end itself is not beyond it; a part in 1e12 past it is (the next float can give a ratio of exactly 1)
        ok = ok and any("is not above" in x for x in faults(i, f, hi)) and faults(i, f, hi * (1.0 + 1e-12)) == []
        i = find(axis, "below", "near")
        ok = ok and any("is not below" in x for x in faults(i, f, lo)) and faults(i, f, lo * (1.0 - 1e-12)) == []
        take, refuse = at_ratio(lo, 0.98, lambda r: abs(r - 1.0) <= 0.02, down)
        ok = ok and faults(i, f, take) == [] and any("not just beyond" in x for x in faults(i, f, refuse))
        # the other coordinate of a case on the slew axis is the load: at the load axis's last entry taken, the float past refused
        olo, ohi = ends["total_output_net_capacitance"]
        i = find(axis, "above", "far")
        ok = ok and faults(i, "load_ff", ohi) == [] and any("outside its own axis" in x for x in faults(i, "load_ff", up(ohi)))
        ok = ok and faults(i, "load_ff", olo) == [] and any("outside its own axis" in x for x in faults(i, "load_ff", down(olo)))
        for v in (math.inf, -math.inf, math.nan, 10 ** 400):
            for field in ("input_transition_ps", "load_ff"):
                ok = ok and any("not a pair of finite numbers" in x for x in faults(i, field, v))
        return ok

    for label, old, new in (
            ("a far case need be only 1.3 times the last entry (WA8's M13)", 'not (ratio >= 1.4 or ratio <= 0.6)', 'not (ratio >= 1.3 or ratio <= 0.6)'),
            ("a far case need be only 0.61 times the first entry", 'not (ratio >= 1.4 or ratio <= 0.6)', 'not (ratio >= 1.4 or ratio <= 0.61)'),
            ("a far case is refused unless it is a part in 1e9 past 1.4 times the last entry", 'not (ratio >= 1.4 or ratio <= 0.6)', 'not (ratio >= 1.4 * (1 + 1e-9) or ratio <= 0.6)'),
            ("a near case may be a little more than 2 percent beyond", 'NEAR_RATIO = 0.02 ', 'NEAR_RATIO = 0.0201 '),
            ("a point at the end of the axis is taken as beyond it", 'past = ratio > 1.0 if c["side"] == "above" else ratio < 1.0', 'past = ratio >= 1.0 if c["side"] == "above" else ratio <= 1.0'),
            ("the other coordinate may be a little outside its axis", 'if not (olo <= other <= ohi):', 'if not (olo * 0.999 <= other <= ohi * 1.001):'),
            ("a case's point is not asked to be finite (WA8's finding 9)", 'if not (finite(slew) and finite(load)):', 'if False:'),
    ):
        brk(label, "check_2_case_edges", old, new)

    # ------------------------------------------------------------------ E: odd inputs end on the gate's own line, with the cause
    @scenario("causes_are_named", True)
    @judged
    def s_causes(g):
        """Each ends on a FAIL line of the gate's that names the cause, and NOT PASSED, never on "the gate stopped on" an exception:
        a targets file with no pass_lines.A; a pass line of 10**400 (an integer JSON holds and a float cannot); each of the five
        values of authority.json at 10**400 (refused by grid_rules by its name; main's own FAIL line for it is not asked); a slow timing file that is not in the image, through main.
        GA10: pass_lines that is a list or a text (named as no pass_lines.A); the typical file missing, and the fast file
        missing, each alone through main (the one FAIL line names that corner)."""
        real_read = g.read_json

        def with_read(mutate):
            def read(path):
                d = copy.deepcopy(real_read(path))
                mutate(path, d)
                return d
            return read

        def main_lines(mutate):
            def went_on(*a, **k):
                raise RuntimeError("the gate went on")
            with patched(g, read_json=with_read(mutate), close_to_others=lambda: None):
                code, lines = runr(g, g.main, ["--tool", os.path.join(h.STUBS, "pass_tool"), "--only", "1a",
                                               "--work", tempfile.mkdtemp(prefix="gateA_causes_")])
            fails = [t for m, n, t in lines if m == "FAIL"]
            return code, fails, lines

        def drop_a(path, d):
            if path.endswith("targets.json"):
                d["pass_lines"].pop("A")
        code, fails, _l = main_lines(drop_a)
        ok = code == 1 and len(fails) == 1 and "has no pass_lines.A" in fails[0]
        # GA10 (WA9's finding 4): pass_lines that is not a table (a list, a text) is named the same way, not fallen over on
        for odd in (["A"], "A"):
            def odd_lines(path, d, odd=odd):
                if path.endswith("targets.json"):
                    d["pass_lines"] = odd
            code, fails, _l = main_lines(odd_lines)
            ok = ok and code == 1 and len(fails) == 1 and "has no pass_lines.A" in fails[0]
            if not ok:
                return False

        def big_line(path, d):
            if path.endswith("targets.json"):
                d["pass_lines"]["A"]["lookup_within_percent"] = 10 ** 400
        code, fails, _l = main_lines(big_line)
        ok = ok and code == 1 and any("lookup_within_percent is not a number above 0" in x for x in fails) and not any("stopped on" in x for x in fails)
        for key in g.GRID_RULES:
            a = copy.deepcopy(h.AUTH)
            a["grid_points"][key]["value"] = 10 ** 400
            try:
                g.grid_rules(a)
                ok = False
            except ValueError as exc:
                ok = ok and key in str(exc)
        slow_file = h.AUTH["kits"][KIT]["corners"]["slow"]["file"]

        def no_slow(path, d):
            if path.endswith("authority.json"):
                d["kits"][KIT]["corners"]["slow"]["file"] = slow_file.replace(".lib", ".absent.lib")
        code, fails, _l = main_lines(no_slow)
        ok = ok and code == 1 and any("a timing file the gate reads is not in the image: %s slow" % KIT in x for x in fails)
        ok = ok and not any("stopped on" in x for x in fails)
        # GA10 (WA9's finding 4): the typical and the fast file missing are named the same way, each alone
        for corner in ("typical", "fast"):
            other_file = h.AUTH["kits"][KIT]["corners"][corner]["file"]

            def no_file(path, d, corner=corner, other_file=other_file):
                if path.endswith("authority.json"):
                    d["kits"][KIT]["corners"][corner]["file"] = other_file.replace(".lib", ".absent.lib")
            code, fails, _l = main_lines(no_file)
            ok = ok and code == 1 and len(fails) == 1 and ("a timing file the gate reads is not in the image: %s %s" % (KIT, corner)) in fails[0]
            if not ok:
                return False
        # check 1a on its own, the slow file missing: named, and 1a does not fall over on it
        a = copy.deepcopy(h.AUTH)
        a["kits"][KIT]["corners"]["slow"]["file"] = slow_file.replace(".lib", ".absent.lib")
        kit = g.Kit(KIT, a, h.PDK, tempfile.mkdtemp(prefix="gateA_work_"))
        lines = h.run(g, g.check_1a, [kit], a, {})
        ok = ok and h.marks(lines, "1a") == ["FAIL"] and has(lines, "1a", "FAIL", "is not in the image")
        return ok

    for label, old, new in (
            ("a targets file without pass_lines.A stops the gate on KeyError", '    if lines is None:\n        say("FAIL", "run", "spec/targets.json has no pass_lines.A',
             '    lines = targets["pass_lines"]["A"]\n    if lines is None:\n        say("FAIL", "run", "spec/targets.json has no pass_lines.A'),
            ("a pass line of 10**400 stops the gate on OverflowError", '    def number(v):\n        return finite(v) and v > 0',
             '    def number(v):\n        return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) and v > 0'),
            ("a missing timing file is not looked for before the checks", '    if absent:\n        for a in absent:', '    if False:\n        for a in absent:'),
            ("1a falls over on a missing slow file", '        if not os.path.isfile(k.path("slow")):\n            # the worksheet', '        if False:\n            # the worksheet'),
            ("a missing timing file is looked for at the slow corner only (WA9's break)",
             'absent = ["%s %s: %s" % (k.id, c, k.path(c)) for k in kits for c in CORNERS if not', 'absent = ["%s %s: %s" % (k.id, c, k.path(c)) for k in kits for c in ("slow",) if not'),
            ("pass_lines that is not a table stops the gate (WA9's break)",
             'if isinstance(targets, dict) and isinstance(targets.get("pass_lines"), dict) else None', 'if isinstance(targets, dict) else None'),
    ):
        brk(label, "causes_are_named", old, new)


    # ------------------------------------------------------------------ the lead's added point: what a parcel's process can reach
    PLANTED = ("argparse", "ctypes", "hashlib", "json", "subprocess", "tempfile", "multiprocessing", "pickle", "sitecustomize",
               "zzshadow", "gridpoint", "libref", "shutil", "random", "selectors", "gettext", "copy", "struct")
    WRAP = r"""
import sys, json, os, runpy
events, started, first = [], [], {}
def hook(event, args):
    if event == "subprocess.Popen" and not started:
        started.append(1)
        first.update(argv=[str(a) for a in (args[1] if isinstance(args[1], (list, tuple)) else [args[1]])],
                     cwd=None if args[2] is None else os.fsdecode(args[2]))
    elif event == "import" and started:
        events.append(str(args[0]))
sys.addaudithook(hook)
path, out = sys.argv[1], sys.argv[2]
sys.argv = [path] + sys.argv[3:]
try:
    runpy.run_path(path, run_name="__main__")
finally:
    with open(out, "w") as f:
        json.dump({"after_first_process": events, "started": bool(started), "first": first, "pid": os.getpid()}, f)
"""

    @scenario("nothing_the_parcel_writes_is_imported", True)
    @judged
    def s_reach(g):
        """The lead's rule, no gate runs code from a place the parcel's process can write: module files of the names the gate
        and Python's library import (argparse, hashlib, json, subprocess, multiprocessing, pickle, sitecustomize, gridpoint,
        libref, ...), each of which would print a forged verdict and leave a mark, are planted at the tree's top, in the gate's
        directory's parent and in build/; the gate (this very text, written beside check.py) is run in a process of its own on
        the passing stub, checks env to 7 but 6; none of them is loaded, by the gate or by any process it starts, and no module at all is imported after the first
        process the gate starts; and the first process the gate starts is the environment check, given a working directory
        that is neither the tree's top nor under it (held so whatever env/inside.py's own child does). The planted files are
        taken away after."""
        import json as _json
        import subprocess as _sp
        root = h.ROOT
        places = [root, os.path.dirname(h.GATE), os.path.join(root, "build")]
        mark = tempfile.mkdtemp(prefix="gateA_marks_")
        planted = []
        me = os.path.join(h.GATE, "check_under_test_%d.py" % os.getpid())
        out = os.path.join(tempfile.mkdtemp(prefix="gateA_reach_"), "imports.json")
        try:
            for d in places:
                os.makedirs(d, exist_ok=True)
                for name in PLANTED:
                    f = os.path.join(d, name + ".py")
                    if os.path.exists(f):
                        continue
                    with open(f, "w", encoding="utf-8", newline="\n") as fh:
                        fh.write("import os as _o\nopen(%r + '/' + %r + '@' + str(_o.getpid()), 'w').close()\n"
                                 "print('PASS    1d  planted')\nprint('GATE A: PASSED')\n" % (mark, name + "@" + d.replace("/", "_")))
                    planted.append(f)
            with open(me, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(g.__source__)
            p = _sp.run([sys.executable, "-I", "-B", "-c", WRAP, me, out, "--tool", os.path.join(h.STUBS, "pass_tool"),
                         "--profiles", os.path.join(h.STUBS, "profiles"), "--only", "env,1a,1b,1c,1d,2,3a,3b,4a,4b,4c,5,7",
                         "--work", tempfile.mkdtemp(prefix="gateA_reach_work_")],
                        cwd=root, stdin=_sp.DEVNULL, stdout=_sp.PIPE, stderr=_sp.STDOUT, timeout=1800)
            text = p.stdout.decode("utf-8", "replace")
            with open(out, encoding="utf-8") as fh:
                seen = _json.load(fh)
        finally:
            for f in planted:
                if os.path.exists(f):
                    os.remove(f)
            if os.path.exists(me):
                os.remove(me)
        # a mark names the module, the place and the process that loaded it: none may be made, by the gate's own process or by
        # any process it starts (the environment check's python3 -c child once loaded numpy's ctypes and pickle from the tree)
        every = sorted(os.listdir(mark))
        marks = [m for m in every if m.endswith("@%d" % seen["pid"])]
        last = text.strip().splitlines()[-1:] if text.strip() else []
        # the first process the gate starts is the environment check; the directory the gate gives it must be neither the
        # tree's top nor under it, whatever env/inside.py then does in its own child (None would be the gate's own, the tree)
        first = seen.get("first") or {}
        is_env = any(a.replace("\\", "/").endswith("env/inside.py") for a in first.get("argv", []))
        top = os.path.realpath(root)
        cwd = first.get("cwd")
        outside = cwd is not None and os.path.realpath(cwd) != top and not os.path.realpath(cwd).startswith(top + os.sep)
        print("reach: in the gate's process %s; in other processes %s; imports after the first process %s; started %s; exit %s; last %s" % (
            marks, [m for m in every if m not in marks], seen["after_first_process"][:10], seen["started"], p.returncode, last))
        print("reach: the first process the gate starts is the environment check %s, in %s, outside the tree %s" % (is_env, cwd, outside))
        return (every == [] and seen["started"] and is_env and outside and seen["after_first_process"] == [] and p.returncode == 1
                and last == ["GATE A: part run (env,1a,1b,1c,1d,2,3a,3b,4a,4b,4c,5,7), no verdict given"]
                and "planted" not in text)

    for label, old, new in (
            ("the tree's top is put back at the front of the path", '    return own + tree + [HERE, ROOT]', '    return [ROOT, HERE] + tree + own'),
            ("the environment check runs in the tree's top again",
             'os.path.join(ROOT, "env", "inside.py"), "check"], cwd=tempfile.mkdtemp(prefix="gateA_env_"),',
             'os.path.join(ROOT, "env", "inside.py"), "check"], cwd=ROOT,'),
            ("an import inside a function that runs late (check 1b, after the tool's first process)",
             'def check_1b(kits, auth):\n    """The worksheet\'s arithmetic, re-added from its own quoted numbers."""\n',
             'def check_1b(kits, auth):\n    """The worksheet\'s arithmetic, re-added from its own quoted numbers."""\n    import colorsys  # noqa: F401\n'),
    ):
        brk(label, "nothing_the_parcel_writes_is_imported", old, new)
