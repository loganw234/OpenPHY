"""Parcel A's breaks: each a change to a copy of the tool that a test must catch by an assertion.

    python3 -I -B tools/profile/tests/breaks.py [--jobs N] [--every] [--keep DIR] [ID ...]

The baseline first: the tests the chosen breaks are aimed at are run once on an unbroken copy of the tool. Every one
of them must pass (each test "ok", none failed, raised or skipped, at least one test in each selection, the runner's
record whole); if one does not, no break is judged and the exit code is 1.

Then each break: liberty.py and write_profile.py are copied to a new directory; the break's old text must stand there
exactly once (else the break is void, and counted so); it is replaced by the new text; the tests the break is aimed
at are run on the copy (PA_TOOL_DIR names it), each selection through `tests/pa_run.py`, which writes what became of
each test (ok, fail, error, skip). A selection's run on the broken copy is judged:
- a time-out: the run took longer than its limit (five times the baseline's time, at least 120 s) and was stopped;
otherwise, against its baseline:
- caught by an assertion: a test that passed on the baseline now fails by its own assertion (unittest's failure);
- an error: no such failure, and a test (or a class's set-up, or the file's loading) raised, or the runner left no
  whole record;
- tests gone: none of those, and a test of the baseline did not run or was skipped;
- missed: every test of the baseline passed again.
A break is CAUGHT only by an assertion. The selections are run in order until one catches it by an assertion (with
--every: all of them, and for each selection a count of the kinds it gave over the breaks run on it); a break that
no selection catches by an assertion is counted by the first, in the order error, time-out, tests gone, missed, that
any of its selections gave.

Prints a line per break, the count by kind last. Exit 0 only when every break is caught by an assertion; 1
otherwise (any error, time-out, tests gone, miss or void). --keep DIR writes each break's records there. Runs in
the image.
"""
import concurrent.futures
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(TOOL))

FORMS = ("test_forms.py", None)
TABLES = ("test_kit_tables.py", "test_every_table")
CAPS = ("test_kit_tables.py", "test_input_capacitances")
PROFILE = ("test_profile.py", "ProfileFigures")
CHAIN = ("test_profile.py", "Chain")
LEF = ("test_profile.py", "LefForms")
REFUSE = ("test_profile.py", "CommandRefusals")
FIXED = ("test_profile.py", "FixedPointBounds")

L, W = "liberty.py", "write_profile.py"

BREAKS = (
    # id, file, what it breaks, old text, new text, the tests aimed at
    ("L01", L, "the axes taken in the file's order, whatever the template says",
     "        for var, axis in zip(self.variables, self.axes):", "        for var, axis in zip((AXIS_SLEW, AXIS_LOAD)[:len(self.variables)], self.axes):", (FORMS, TABLES)),
    ("L02", L, "the template's index lines before the table's own",
     "own = t.complex.get(key) or tmpl.complex.get(key)", "own = tmpl.complex.get(key) or t.complex.get(key)", (FORMS, TABLES)),
    ("L03", L, "a point below the first entry clamped to it",
     'outside.append((var, x, "below", axis[0], "first"))', "places.append(place(axis, axis[0]))", (FORMS, TABLES)),
    ("L04", L, "a point above the last entry clamped to it",
     'outside.append((var, x, "above", axis[-1], "last"))', "places.append(place(axis, axis[-1]))", (FORMS, TABLES)),
    ("L05", L, "the first entry itself refused",
     "            if x < axis[0]:", "            if x <= axis[0]:", (FORMS, TABLES)),
    ("L06", L, "the last entry itself refused",
     "            elif x > axis[-1]:", "            elif x >= axis[-1]:", (FORMS, TABLES)),
    ("L07", L, "a point a hair above the last entry extrapolated",
     "            elif x > axis[-1]:", "            elif x > axis[-1] * (1.0 + 1e-9):", (FORMS, TABLES)),
    ("L08", L, "a point a hair below the first entry extrapolated",
     "            if x < axis[0]:", "            if x < axis[0] * (1.0 - 1e-9):", (FORMS, TABLES)),
    ("L09", L, "the time unit taken as 1ns whatever the file says",
     "        return k * TIME_PS[m.group(2).lower()]", "        return decimal.Decimal(1000)", (FORMS,)),
    ("L10", L, "the time unit's number ignored (10ps read as 1ps)",
     "        k = decimal.Decimal(m.group(1)) if m.group(1) else decimal.Decimal(1)", "        k = decimal.Decimal(1)", (FORMS,)),
    ("L11", L, "the capacitance unit taken as 1 pF whatever the file says",
     '        return number_of(args[0], "capacitive_load_unit") * CAP_FF[args[1].strip().lower()]', "        return decimal.Decimal(1000)", (FORMS,)),
    ("L12", L, "the capacitance unit's number ignored",
     'number_of(args[0], "capacitive_load_unit") * CAP_FF', "decimal.Decimal(1) * CAP_FF", (FORMS,)),
    ("L13", L, "the cell's first pin group, whatever pin is asked",
     '        got = [g for g in c.sub("pin") if pin in g.names()]', '        got = c.sub("pin")[:1]', (FORMS, CAPS)),
    ("L14", L, "the arc's related pin not read",
     "            if rel is None or related_pin not in rel.split():", "            if rel is None:", (FORMS, TABLES)),
    ("L15", L, "the first of several arcs, conditions not read",
     "        if len(cands) == 1:\n            return cands[0]", "        if len(cands) >= 1:\n            return cands[0]", (FORMS,)),
    ("L16", L, "a wrong weight in the bilinear sum",
     "+ (1.0 - t) * u * v[i][j + 1]", "+ (1.0 - u) * t * v[i][j + 1]", (FORMS, TABLES)),
    ("L17", L, "the grid cell one below the right one",
     "    i = bisect.bisect_right(axis, x) - 1", "    i = max(0, bisect.bisect_right(axis, x) - 2)", (FORMS, TABLES)),
    ("L18", L, "a backslash ending a line not read as a continuation",
     r"(?P<ws>(?:\s|\\[ \t]*\r?\n)+)", r"(?P<ws>(?:\s)+)", (FORMS, TABLES)),
    ("L19", L, "a backslash-newline inside a quoted string kept",
     '    body = _JOIN.sub("", body)', "    body = body", (FORMS,)),
    ("L20", L, "a continued line counted as a new line, ending a value",
     'newline = newline or ("\\n" in _JOIN.sub("", m.group()))', 'newline = newline or ("\\n" in m.group())', (FORMS,)),
    ("L21", L, "comments other than /**/ not skipped",
     r"  | (?P<com>/\*.*?\*/)", r"  | (?P<com>/\*\*/)", (FORMS,)),
    ("L22", L, "braces inside comments counted",
     r"""_BRACES = re.compile(r'"(?:[^"\\]|\\.)*"|/\*.*?\*/|[{}]', re.S)""", r"""_BRACES = re.compile(r'"(?:[^"\\]|\\.)*"|[{}]', re.S)""", (FORMS,)),
    ("L23", L, "gzip known by the file's name, not its bytes",
     '    if data[:2] == b"\\x1f\\x8b":', '    if path.endswith(".gz"):', (FORMS,)),
    ("L24", L, "the outside message names both axes",
     '"%s %s: %s; the reader does not extrapolate or clamp" % (self.cell, self.name,',
     '"%s %s (axes input_net_transition, total_output_net_capacitance): %s; the reader does not extrapolate or clamp" % (self.cell, self.name,', (FORMS, TABLES)),
    ("L25", L, "the outside message gives the end in ns or pF",
     "% (var, x, AXIS_UNIT[var], side, which, end, AXIS_UNIT[var])", "% (var, x, AXIS_UNIT[var], side, which, end / 1000.0, AXIS_UNIT[var])", (FORMS, TABLES)),
    ("L26", L, "the outside message gives the value rounded to a whole number",
     "% (var, x, AXIS_UNIT[var], side, which, end, AXIS_UNIT[var])", "% (var, round(x), AXIS_UNIT[var], side, which, end, AXIS_UNIT[var])", (FORMS, TABLES)),
    ("L27", L, "the outside message without the cell's name",
     '% (self.cell, self.name, "; ".join(', '% ("the cell", self.name, "; ".join(', (FORMS, TABLES)),
    ("L28", L, "the outside message without the table's name",
     '% (self.cell, self.name, "; ".join(', '% (self.cell, "the table", "; ".join(', (FORMS, TABLES)),
    ("L29", L, "a point outside raised as another error",
     '            raise OutsideTableError("%s %s: %s; the reader', '            raise LibertyError("%s %s: %s; the reader', (FORMS, TABLES)),
    ("L30", L, "a one-axis table read at the entry below the point",
     "            return row[i] if t == 0.0 else (1.0 - t) * row[i] + t * row[i + 1]", "            return row[i]", (FORMS,)),
    ("L31", L, "a scalar table answered with zero",
     "        if not self.variables:\n            return self.values", "        if not self.variables:\n            return 0.0", (FORMS,)),
    ("L32", L, "a point that is not a number let through",
     "            if x != x:", "            if False:", (FORMS,)),
    ("L33", L, "a related_pin of two names read as one",
     "            if rel is None or related_pin not in rel.split():", "            if rel is None or related_pin != rel:", (FORMS,)),
    ("L34", L, "a pin group's names after the first not read",
     '        got = [g for g in c.sub("pin") if pin in g.names()]', '        got = [g for g in c.sub("pin") if pin == g.name()]', (FORMS,)),
    ("L35", L, "a template defined twice taken",
     "            if len(tmpls) > 1:", "            if False:", (FORMS,)),
    ("L36", L, "an axis with an entry twice taken",
     "                if not a < b:", "                if not a <= b:", (FORMS,)),
    # L37 re-aimed by PA2 in round 2: the count check it broke was replaced by the rows check below
    ("L37", L, "a table with too many values taken",
     "        if len(rows) != n_rows or any(len(r) != n_cols for r in rows):",
     "        if len(rows) < n_rows or any(len(r) < n_cols for r in rows):", (FORMS,)),
    ("L38", L, "a pin's capacitance taken as pF whatever the file says",
     '% (cell, pin)) * self.cap_ff())', "% (cell, pin)) * 1000)", (FORMS,)),
    # PA2's, round 2
    ("L39", L, "rows of unequal length taken when the total is right (round 1's rule; WPA's finding 5)",
     "        if len(rows) != n_rows or any(len(r) != n_cols for r in rows):", "        if len(flat) != n_rows * n_cols:", (FORMS,)),
    ("L40", L, "a table name outside the four read (WPA's finding 12)",
     "        if table not in TABLES:", "        if False:", (FORMS,)),
    ("L41", L, "1 ms taken as 1e8 ps (the planted fault of WPA's finding 1)",
     '"ms": decimal.Decimal("1e9")', '"ms": decimal.Decimal("1e8")', (FORMS,)),
    ("L42", L, "1 s taken as 1e9 ps",
     'TIME_PS = {"s": decimal.Decimal("1e12")', 'TIME_PS = {"s": decimal.Decimal("1e9")', (FORMS,)),
    ("L43", L, "1 fs taken as 1e3 ps",
     '"fs": decimal.Decimal("1e-3")', '"fs": decimal.Decimal("1e3")', (FORMS,)),
    ("L44", L, "a library with no time_unit read in ps, not ns",
     'text = self.attr("time_unit", "1ns")', 'text = self.attr("time_unit", "1ps")', (FORMS,)),
    ("L45", L, "the template's index lines taken only for a table with no index line of its own (WPA's T6 row 4)",
     "own = t.complex.get(key) or tmpl.complex.get(key)",
     'own = t.complex.get(key) if (t.complex.get("index_1") or t.complex.get("index_2")) else tmpl.complex.get(key)',
     (FORMS,)),
    ("WPA-B1", L, "the two weights of the shortcut for a point on a load entry exchanged (WPA's break, finding 6)",
     "            return (1.0 - t) * v[i][j] + t * v[i + 1][j]", "            return t * v[i][j] + (1.0 - t) * v[i + 1][j]", (FORMS, TABLES)),
    ("WPA-B2", L, "the rows cut by the first axis's length (WPA's break, finding 6)",
     "            values = [conv[i * shape[1]:(i + 1) * shape[1]] for i in range(shape[0])]",
     "            values = [conv[i * shape[0]:(i + 1) * shape[0]] for i in range(shape[0])]", (FORMS, TABLES)),
    ("W01", W, "the delay's rising arc read at the rising slew",
     "    rise = cr.at(s_f, load)", "    rise = cr.at(s_r, load)", (PROFILE,)),
    ("W02", W, "a fanout of three",
     "    load = 4.0 * cin", "    load = 3.0 * cin", (PROFILE,)),
    ("W03", W, "the slews iterated once only",
     "        if moved <= 1e-12 * max(s_f, s_r):", "        if True:", (PROFILE,)),
    ("W04", W, "the input capacitance from the typical file",
     '    cin = fps["slow"]["cin_ff"]', '    cin = fps["typical"]["cin_ff"]', (PROFILE,)),
    ("W05", W, "IHP's fast corner at the typical process section",
     '"fast": ("sg13g2_stdcell_fast_1p32V_m40C.lib.gz", "ff", 1.32, -40.0),', '"fast": ("sg13g2_stdcell_fast_1p32V_m40C.lib.gz", "tt", 1.32, -40.0),', (PROFILE,)),
    ("W06", W, "the core supply from the slow corner",
     'quantity(corners["typical"]["supply_v"], "V", "read once"', 'quantity(corners["slow"]["supply_v"], "V", "read once"', (PROFILE,)),
    ("W07", W, "the area capacitance scaled by 1e3, not 1e6",
     '("area_cap_af_um2", ("CAPACITANCE", "CPERSQDIST"), "aF/um2", "1e6"),', '("area_cap_af_um2", ("CAPACITANCE", "CPERSQDIST"), "aF/um2", "1e3"),', (LEF, PROFILE)),
    ("W08", W, "the thickness read from WIDTH",
     '("thickness_um", ("THICKNESS",), "um", "1"),', '("thickness_um", ("WIDTH",), "um", "1"),', (LEF, PROFILE)),
    ("W09", W, "the LEF listed with the netlist's hash",
     '"sha256": sha256_of(os.path.join(base, lef_rel))', '"sha256": sha256_of(os.path.join(base, spice_rel))', (PROFILE,)),
    ("W10", W, "two copies on each node, not three",
     "        for j in range(3):", "        for j in range(2):", (CHAIN,)),
    ("W11", W, "the edge from 4T to 6T",
     "(4 * T, 5 * T)", "(4 * T, 6 * T)", (CHAIN,)),
    ("W12", W, "a time step of T/20",
     "(T / 40.0, 31.0 * T)", "(T / 20.0, 31.0 * T)", (CHAIN,)),
    ("W13", W, "each stage's edges the other way round",
     'first, second = ("fall", "rise") if k % 2 == 1 else ("rise", "fall")', 'first, second = ("rise", "fall") if k % 2 == 1 else ("fall", "rise")', (CHAIN,)),
    ("W14", W, "stages 4 and 6 read for the figure",
     "    rise, fall = d[5], d[6]", "    rise, fall = d[4], d[6]", (CHAIN,)),
    ("W15", W, "the measurements read as ns",
     'r.measures["stage%d" % k] * 1e12', 'r.measures["stage%d" % k] * 1e9', (CHAIN,)),
    ("W16", W, "a p-well pin taken as the supply",
     '"pwell": "vss"}', '"pwell": "vdd"}', (CHAIN,)),
    ("W17", W, "the n- and p-channel models exchanged",
     '{"vss": ("inverter_nmos", "n"), "vdd": ("inverter_pmos", "p")}', '{"vdd": ("inverter_nmos", "n"), "vss": ("inverter_pmos", "p")}', (PROFILE,)),
    ("W18", W, "the working directory written into the profile",
     '        "written_by": WRITTEN_BY,', '        "written_by": WRITTEN_BY + " in " + os.getcwd(),', (PROFILE,)),
    ("W19", W, "the LEF's PROPERTYDEFINITIONS read as layers",
     '        if toks[i][0] == "PROPERTYDEFINITIONS" and _block_start(toks, i):', "        if False:", (LEF,)),
    ("W20", W, "a quoted string in the LEF not kept whole",
     r"""_LEF_TOKEN = re.compile(r'"[^"]*"|;|#[^\n]*|[^\s;"#]+')""", r"""_LEF_TOKEN = re.compile(r'"|;|#[^\n]*|[^\s;"#]+')""", (LEF,)),
    ("W21", W, "a SPACING with more words read as the spacing",
     "if tuple(s[:len(head)]) == head and len(s) == len(head) + 1]", "if tuple(s[:len(head)]) == head]", (LEF,)),
    ("W22", W, "the LEF's '#' comments read",
     '        if tok.startswith("#"):\n            continue', "        if False:\n            continue", (LEF,)),
    ("W23", W, "the chain simulated and not written (the fault r04 found, made again)",
     '        profile["chain_delay_ps"] = whole_chain(chains)', "        pass", (CHAIN,)),
    # PA2's, round 2
    ("W24", W, "a header whose supply or temperature is not the contract's taken",
     "        if v != supply or t != temp:", "        if False:", (REFUSE,)),
    ("W25", W, "a delay threshold not 50 taken",
     "            if lib.number(attr) != 50.0:", "            if False:", (REFUSE,)),
    ("W26", W, "pins that differ between a kit's files taken",
     "        elif got != pins_by_dir:", "        elif False:", (REFUSE,)),
    ("W27", W, "a cell of more than one input taken",
     '    if len(pins_by_dir.get("input", [])) != 1 or len(pins_by_dir.get("output", [])) != 1:',
     '    if not pins_by_dir.get("input") or not pins_by_dir.get("output"):', (REFUSE,)),
    ("W28", W, "a chain missing a corner written",
     "    if sorted(chains) != sorted(CORNERS):", "    if not chains:", (REFUSE,)),
    ("W29", W, "the stop rule's bound itself not taken as still (< for <=)",
     "        if moved <= 1e-12 * max(s_f, s_r):", "        if moved < 1e-12 * max(s_f, s_r):", (FIXED, PROFILE)),
    ("W30", W, "a turn more than the limit allowed",
     "        if turns > 10000:", "        if turns > 10001:", (FIXED,)),
    ("W31", W, "every exception caught by the command and told as a refusal",
     "    except (ProfileFault, liberty.LibertyError) as exc:", "    except Exception as exc:", (REFUSE,)),
    ("W32", W, "a device's side read from its source, not its bulk",
     "        bulk, model = plain[3], plain[4]", "        bulk, model = plain[2], plain[4]", (REFUSE, PROFILE)),
    ("W33", W, "the LEF's resistance unit not read",
     '    for kind, unit in (("CAPACITANCE", "PICOFARADS"), ("RESISTANCE", "OHMS")):', '    for kind, unit in (("CAPACITANCE", "PICOFARADS"),):', (LEF,)),
    ("W34", W, "the stop rule against the smaller slew",
     "        if moved <= 1e-12 * max(s_f, s_r):", "        if moved <= 1e-12 * min(s_f, s_r):", (FIXED, PROFILE)),
    ("WPA-B3", W, "the settledness from stage 8, not 7 (WPA's break; round 1: only gate A's check 4c saw it)",
     "for k in (3, 7)", "for k in (3, 8)", (CHAIN,)),
)


def copy_tool(where):
    os.makedirs(where)
    for name in (L, W):
        shutil.copyfile(os.path.join(TOOL, name), os.path.join(where, name))


def label(sel):
    return "%s %s" % (sel[0], sel[1] or "(all)")


def run_selection(tool_dir, sel, limit, work):
    """One selection of tests on the tool in tool_dir, through pa_run.py: {sel, secs, timed_out, record, text}."""
    pattern, name = sel
    os.makedirs(work, exist_ok=True)
    out = os.path.join(work, "%s-%s.json" % (pattern[:-3], name or "all"))
    cmd = [sys.executable, "-I", "-B", os.path.join(HERE, "pa_run.py"), pattern, name or "", out]
    env = dict(os.environ, PA_TOOL_DIR=tool_dir)
    t0 = time.time()
    timed_out = False
    try:
        p = subprocess.run(cmd, env=env, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=limit)
        text = p.stdout.decode("utf-8", "replace")
    except subprocess.TimeoutExpired as exc:
        timed_out = True
        text = (exc.stdout or b"").decode("utf-8", "replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
    secs = time.time() - t0
    record = None
    if not timed_out and os.path.exists(out):
        try:
            with open(out, encoding="utf-8") as f:
                got = json.load(f)
            if got.get("complete") is True and isinstance(got.get("outcomes"), dict):
                record = got
        except ValueError:
            record = None
    return {"sel": sel, "secs": secs, "timed_out": timed_out, "record": record, "text": text}


def last_line(detail):
    lines = [l for l in (detail or "").strip().splitlines() if l.strip()]
    return lines[-1].strip()[:200] if lines else ""


def kind_of(run, base_ids):
    """(kind, [(test, the last line of what it gave)]) of a selection's run on a broken copy, against the tests that
    passed on the baseline."""
    if run["timed_out"]:
        return "time-out", []
    rec = run["record"]
    if rec is None:
        return "error", [("the runner", "left no whole record: " + last_line(run["text"]))]
    outs = rec["outcomes"]
    fails = [(t, last_line(outs[t]["detail"])) for t in sorted(base_ids) if outs.get(t, {}).get("outcome") == "fail"]
    if fails:
        return "assertion", fails
    errors = [(t, last_line(o["detail"])) for t, o in sorted(outs.items()) if o["outcome"] in ("error", "fail")]
    if errors:
        return "error", errors
    gone = [(t, outs[t]["outcome"] if t in outs else "did not run") for t in sorted(base_ids)
            if outs.get(t, {}).get("outcome") != "ok"]
    if gone:
        return "tests gone", gone
    return "missed", []


ORDER = ("assertion", "error", "time-out", "tests gone", "missed")


def judge(brk, top, base, every=False, keep=None):
    bid, fname, what, old, new, selectors = brk
    where = os.path.join(top, bid)
    copy_tool(where)
    path = os.path.join(where, fname)
    with open(path, encoding="utf-8") as f:
        text = f.read()
    n = text.count(old)
    if n != 1:
        return bid, "void", "the old text stands %d times in %s" % (n, fname), []
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text.replace(old, new))
    results = []
    for sel in selectors:
        base_ids, base_secs = base[sel]
        run = run_selection(where, sel, max(120.0, 5.0 * base_secs), os.path.join(where, "records"))
        kind, which = kind_of(run, base_ids)
        results.append((sel, kind, which, run["secs"]))
        if kind == "assertion" and not every:
            break
    kinds = [r[1] for r in results]
    verdict = min(kinds, key=ORDER.index)
    if keep:
        d = os.path.join(keep, bid)
        if os.path.isdir(os.path.join(where, "records")):
            shutil.copytree(os.path.join(where, "records"), d)
    return bid, verdict, what, results


def main(argv):
    jobs, every, keep = 1, False, None
    while argv[:1] in (["--jobs"], ["--every"], ["--keep"]):
        if argv[0] == "--every":
            every, argv = True, argv[1:]
        elif argv[0] == "--keep":
            keep, argv = os.path.abspath(argv[1]), argv[2:]
        else:
            jobs, argv = int(argv[1]), argv[2:]
    chosen = [b for b in BREAKS if not argv or b[0] in argv]
    if len(chosen) != (len(argv) or len(BREAKS)):
        sys.stdout.write("unknown break among %r\n" % argv)
        return 2
    ids = [b[0] for b in BREAKS]
    if len(set(ids)) != len(ids):
        sys.stdout.write("a break's id stands twice in BREAKS\n")
        return 2
    if keep:
        os.makedirs(keep, exist_ok=True)
    top = tempfile.mkdtemp(prefix="pa-breaks-")
    try:
        selectors = sorted(set(s for b in chosen for s in b[5]), key=lambda s: (s[0], s[1] or ""))
        sys.stdout.write("baseline: the aimed tests on an unbroken copy\n")
        where = os.path.join(top, "baseline")
        copy_tool(where)
        base, bad = {}, 0
        for sel in selectors:
            run = run_selection(where, sel, 3600.0, os.path.join(where, "records"))
            rec = run["record"]
            outs = rec["outcomes"] if rec else {}
            not_ok = sorted(t for t, o in outs.items() if o["outcome"] != "ok")
            sys.stdout.write("  %s: %d tests, %d not ok, %.1f s%s\n" % (label(sel), len(outs), len(not_ok), run["secs"],
                                                                     "" if rec else " (no whole record)"))
            if rec is None or run["timed_out"] or not outs or not_ok:
                bad += 1
                for t in not_ok:
                    sys.stdout.write("    %s %s: %s\n" % (t, outs[t]["outcome"], last_line(outs[t]["detail"])))
                if rec is None:
                    sys.stdout.write(run["text"][-3000:] + "\n")
            base[sel] = (set(outs), run["secs"])
        if keep:
            shutil.copytree(os.path.join(where, "records"), os.path.join(keep, "baseline"))
        sys.stdout.flush()
        if bad:
            sys.stdout.write("baseline: %d of %d selections do not pass on the unbroken tool; no break judged\n" % (bad, len(selectors)))
            return 1
        counts = dict((k, 0) for k in ORDER + ("void",))
        by_selector = {}         # selector: {kind: count}
        with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as pool:
            futures = [pool.submit(judge, b, top, base, every, keep) for b in chosen]
            for fut in futures:
                bid, verdict, what, results = fut.result()
                counts[verdict] += 1
                for sel, kind, _which, _secs in results:
                    tally = by_selector.setdefault(sel, {})
                    tally[kind] = tally.get(kind, 0) + 1
                by = "; ".join("%s %s %.1f s" % (label(sel), kind, secs) for sel, kind, _w, secs in results)
                shown = "CAUGHT by an assertion" if verdict == "assertion" else ("NOT CAUGHT (%s)" % verdict)
                sys.stdout.write("%s %s: %s [%s]\n" % (bid, shown, what, by))
                for sel, kind, which, _secs in results:
                    for t, line in which[:3]:
                        sys.stdout.write("    %s %s: %s: %s\n" % (label(sel), kind, t, line))
                sys.stdout.flush()
        if every:
            for sel in sorted(by_selector, key=lambda s: (s[0], s[1] or "")):
                t = by_selector[sel]
                sys.stdout.write("  %s: of the %d breaks run on it, %s\n"
                                 % (label(sel), sum(t.values()), ", ".join("%d %s" % (t.get(k, 0), k) for k in ORDER)))
        sys.stdout.write("breaks: %d tried: %d caught by an assertion; not caught: %d by an error only, %d time-out, "
                         "%d tests gone, %d missed, %d void\n"
                         % (len(chosen), counts["assertion"], counts["error"], counts["time-out"], counts["tests gone"],
                            counts["missed"], counts["void"]))
        return 0 if counts["assertion"] == len(chosen) else 1
    finally:
        shutil.rmtree(top, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
