"""Parcel A's breaks: each a change to a copy of the tool that a test must catch.

    python3 -I -B tools/profile/tests/breaks.py [--jobs N] [--every] [ID ...]

For each break: liberty.py and write_profile.py are copied to a new directory; the break's old text must stand there
exactly once (else the break is void, and counted so); it is replaced by the new text; the tests the break is aimed
at are run on the copy (PA_TOOL_DIR names it), each as `python3 -I -B -m unittest discover -s tools/profile/tests
-p FILE [-k NAME]`, until one fails (with --every: all of them, and a count for each test of the breaks it caught
alone). Caught: a test failed (or errored). Missed: every aimed test passed. Before the
breaks, the aimed tests are run once on an unbroken copy and must all pass, or nothing is judged.

Prints a line per break and a count last. Exit 0 when every break is caught, 1 otherwise. Runs in the image.
"""
import concurrent.futures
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
    ("L37", L, "a table with too many values taken",
     "        if len(flat) != want:", "        if len(flat) < want:", (FORMS,)),
    ("L38", L, "a pin's capacitance taken as pF whatever the file says",
     '% (cell, pin)) * self.cap_ff())', "% (cell, pin)) * 1000)", (FORMS,)),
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
     '        profile["chain_delay_ps"] = chains', "        pass", (CHAIN,)),
)


def copy_tool(where):
    os.makedirs(where)
    for name in (L, W):
        shutil.copyfile(os.path.join(TOOL, name), os.path.join(where, name))


def run_tests(tool_dir, selectors, every=False):
    """[(selector, exit code, seconds, last lines)], stopping at the first that fails unless every is set."""
    out = []
    env = dict(os.environ, PA_TOOL_DIR=tool_dir)
    for pattern, name in selectors:
        cmd = [sys.executable, "-I", "-B", "-m", "unittest", "discover", "-s", HERE, "-p", pattern]
        if name:
            cmd += ["-k", name]
        t0 = time.time()
        p = subprocess.run(cmd, env=env, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        text = p.stdout.decode("utf-8", "replace")
        ran = [l for l in text.splitlines() if l.startswith("Ran ")]
        out.append(((pattern, name), p.returncode, time.time() - t0, ran[-1] if ran else "(no 'Ran' line)", text))
        if p.returncode != 0 and not every:
            break
    return out


def judge(brk, top, every=False):
    bid, fname, what, old, new, selectors = brk
    where = os.path.join(top, bid)
    copy_tool(where)
    path = os.path.join(where, fname)
    with open(path, encoding="utf-8") as f:
        text = f.read()
    n = text.count(old)
    if n != 1:
        return bid, "VOID", "the old text stands %d times in %s" % (n, fname), []
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text.replace(old, new))
    results = run_tests(where, selectors, every)
    caught = any(r[1] != 0 for r in results)
    return bid, "CAUGHT" if caught else "MISSED", what, results


def main(argv):
    jobs, every = 1, False
    while argv[:1] in (["--jobs"], ["--every"]):
        if argv[0] == "--every":
            every, argv = True, argv[1:]
        else:
            jobs, argv = int(argv[1]), argv[2:]
    chosen = [b for b in BREAKS if not argv or b[0] in argv]
    if len(chosen) != (len(argv) or len(BREAKS)):
        sys.stdout.write("unknown break among %r\n" % argv)
        return 2
    top = tempfile.mkdtemp(prefix="pa-breaks-")
    try:
        selectors = sorted(set(s for b in chosen for s in b[5]), key=lambda s: (s[0], s[1] or ""))
        sys.stdout.write("baseline: the aimed tests on an unbroken copy\n")
        base = os.path.join(top, "baseline")
        copy_tool(base)
        bad = 0
        for sel in selectors:
            r = run_tests(base, [sel])[0]
            sys.stdout.write("  %s %s: exit %d, %.1f s, %s\n" % (sel[0], sel[1] or "(all)", r[1], r[2], r[3]))
            if r[1] != 0:
                bad += 1
                sys.stdout.write(r[4][-3000:] + "\n")
        sys.stdout.flush()
        if bad:
            sys.stdout.write("baseline: %d of %d selections fail on the unbroken tool; no break judged\n" % (bad, len(selectors)))
            return 1
        counts = {"CAUGHT": 0, "MISSED": 0, "VOID": 0}
        by_selector = {}         # selector: [aimed and run, failed]
        with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as pool:
            futures = [pool.submit(judge, b, top, every) for b in chosen]
            for fut in futures:
                bid, verdict, what, results = fut.result()
                counts[verdict] += 1
                for r in results:
                    tally = by_selector.setdefault(r[0], [0, 0])
                    tally[0] += 1
                    tally[1] += r[1] != 0
                by = "; ".join("%s %s exit %d %.1f s" % (r[0][0], r[0][1] or "(all)", r[1], r[2]) for r in results)
                sys.stdout.write("%s %s: %s [%s]\n" % (bid, verdict, what, by))
                if verdict == "MISSED":
                    for r in results:
                        sys.stdout.write("    %s\n" % r[3])
                sys.stdout.flush()
        if every:
            for sel in sorted(by_selector, key=lambda s: (s[0], s[1] or "")):
                sys.stdout.write("  %s %s alone: caught %d of the %d breaks aimed at it\n"
                                 % (sel[0], sel[1] or "(all)", by_selector[sel][1], by_selector[sel][0]))
        sys.stdout.write("breaks: %d tried, %d caught, %d missed, %d void\n" % (len(chosen), counts["CAUGHT"], counts["MISSED"], counts["VOID"]))
        return 0 if counts["CAUGHT"] == len(chosen) else 1
    finally:
        shutil.rmtree(top, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
