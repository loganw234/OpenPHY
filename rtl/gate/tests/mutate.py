#!/usr/bin/env python3
"""Breaks the gate on purpose, one change at a time, and shows which test of the gate notices each.

    python -I -B rtl/gate/tests/mutate.py [--jobs 2]          (in the tool image: python -I env/run -- python3 -I -B ...)

For each break the gate is copied, with everything its tests read (rtl/gate whole: code, data, stubs, controls,
testbenches, vectors, tests; spec/; third_party/MANIFEST.json and third_party/8b10b/), into a tree of its own, and the
copy's own tests run there (tests/outcomes.py), so the copy is complete and nothing of this tree is read.

First the unchanged copy: every test must pass on it, or the run stops with BASELINE NOT CLEAN as its last line (exit 2).
Its time is measured, and each break's tests have a time limit of FACTOR times it (at least FLOOR seconds). Then each
break: it is CAUGHT only when the tests run to the end (their OUTCOMES line) and a test (or a subTest) that passed on the
unchanged copy fails on the broken one by an assertion ("fail" in OUTCOMES); the line names those tests. A break whose
tests only error, or whose ids vanish, is ERROR ONLY; one whose tests pass the limit is TIMEOUT, and one whose tests stop
without their OUTCOMES line is CRASHED: these are counted apart and are not caught, since none shows that a test's own
assertion noticed the break (brief-GD10 E.2). A break that changes no outcome is NOT CAUGHT; one whose text does not occur
exactly once is NOT APPLIED; both are missed. The last line is `N of M breaks caught by an assertion; K only by an error,
a timeout, a crash or a vanished id; J missed`; the exit code is 0 only when N is M.

--keep FILE writes the whole output to FILE as well, once the run has ended (rtl/gate/controls/break_run.txt is kept so).
--root and --breaks are for the harness's own tests (tests/harness_tests.py): another tree to copy, and breaks read from a
JSON list of [name, file, text, replacement].
"""
import argparse
import concurrent.futures
import json
import os
import shutil
import subprocess
import sys
import signal
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
GATE = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(GATE))
COPIED = [("rtl/gate", True), ("spec", True), ("third_party/MANIFEST.json", False), ("third_party/8b10b", True)]

# (name, file under rtl/gate, text that must occur once, its replacement). The tests are not broken, only the gate.
MUTATIONS = [
    ("one-sided: the decoder's code_err is no longer demanded", "gatelib.py", "            if (ce, de) != (1, 0):\n", "            if False:\n"),
    ("one-sided: a word in neither column may raise both flags (WD finding 8)", "gatelib.py", "            if (ce, de) != (1, 0):\n", "            if ce != 1:\n"),
    ("one-sided: an invalid control input need not be flagged", "gatelib.py", "            if kerr != 1:\n", "            if False:\n"),
    ("one-sided: a count above k passes (WD finding 1)", "gatelib.py", "        if r[1] != len(pos):\n", "        if r[1] < len(pos):\n"),
    ("one-sided: a count below k passes", "gatelib.py", "        if r[1] != len(pos):\n", "        if r[1] > len(pos):\n"),
    ("widened: alignment may take 100 words more", "gatelib.py", "    if first > tc + lock_words:\n", "    if first > tc + lock_words + 100:\n"),
    ("widened: runs of seven bits are allowed", "gatelib.py", "    if run > max_run:\n", "    if run > max_run + 2:\n"),
    ("widened: a word with 7 ones passes the weight rule", "table8b10b.py", "        if a not in (5, 6):\n", "        if a not in (4, 5, 6, 7):\n"),
    ("widened: the table may be copied out to 1000 words", "authority.json", '"table_words_limit": 16', '"table_words_limit": 1000'),
    ("skipped: the decoder fed by the encoder is not compared", "gatelib.py", '        for key, name in (("A", "S2"), ("B", "S3")):', '        for key, name in (("A", "S2"),):'),
    ("skipped: the comma grid is ignored when matching windows", "gatelib.py", "    for s in range(c % 10, len(stream) - width + 1, 10):", "    for s in range(0, len(stream) - width + 1, 10):"),
    ("skipped: unique code words are not checked in the RD+ column", "table8b10b.py", "    for rd in (0, 1):\n        seen = {}", "    for rd in (0,):\n        seen = {}"),
    ("skipped: an undriven aligned is not seen", "gatelib.py", "        if a not in (0, 1):\n", "        if a not in (0, 1, None):\n"),
    ("skipped: a second line for one index is not refused", "gatelib.py", "            if key in seen:\n", "            if False:\n"),
    ("skipped: the count of lines is not held", "gatelib.py", "    if expect is not None and len(rows) != expect:\n", "    if False:\n"),
    ("skipped: the byte rules are not applied to the sources", "check.py", "        finds, text = G.scan_source_bytes(data, stub, allowed)\n", "        finds, text = [], G.scan_source_bytes(data, stub, allowed)[1]\n"),
    ("widened: --stub accepts any directory", "check.py", "    return all((os.path.realpath(d) + os.sep).startswith(base) for d in dirs)\n", "    return True\n"),
    ("skipped: a pass line that is not in spec/targets.json is not refused", "check.py", "    if name not in held:\n", "    if False:\n"),
    ("skipped: a $ need not begin an allowed name", "gatelib.py", "        if not ok_dollar.match(text, p) or (p > 0 and text[p - 1] in _NAMECH):\n", "        if False:\n"),
    ("skipped: a double quote is allowed", "gatelib.py", "    for m in re.finditer(r'\"', body):\n", "    for m in []:\n"),
    ("skipped: any backtick directive is allowed", "gatelib.py", '        if not re.match(r"`(?:timescale|default_nettype)', '        if False and not re.match(r"`(?:timescale|default_nettype)'),
    ("skipped: a dot may reach up", "gatelib.py", "        if not (port or number):\n", "        if False:\n"),
    ("widened: any dot after a digit is a number", "gatelib.py", " and not (k > 0 and (code[k - 1] in _NAMECH or code[k - 1] == \"'\"))", ""),
    ("skipped: bytes outside printable ASCII are allowed", "gatelib.py", "    bad = [i for i, b in enumerate(data) if not (b in (9, 10) or 32 <= b <= 126)]\n", "    bad = []\n"),
    ("one-sided: a line comment runs to the end of the file", "gatelib.py", '            i = n if j < 0 else j\n            out.append(" ")\n        elif two == "/*":', '            i = n\n            out.append(" ")\n        elif two == "/*":'),
    ("skipped: unprintable characters are not escaped", "check.py", '    return "".join(c if c.isprintable() else c.encode("unicode_escape").decode("ascii") for c in str(text))\n', "    return str(text)\n"),
    ("skipped: the one printing function does not escape", "check.py", "    t = esc(text)\n    if len(t) > MAX_LINE:", "    t = str(text)\n    if len(t) > MAX_LINE:"),
    ("skipped: a message that stops the gate is not escaped", "check.py", '    sys.stderr.write(esc(text)[:MAX_LINE] + "\\n")', '    sys.stderr.write(str(text) + "\\n")'),
    ("skipped: captured output is split where splitlines splits", "check.py", '    lines = [l for l in text.split("\\n") if l.strip()]', "    lines = [l for l in text.splitlines() if l.strip()]"),
    ("skipped: the process is not closed (Linux only)", "check.py", "    r = libc.prctl(4, 0, 0, 0, 0)\n", "    r = 0\n"),
    ("skipped: a file read after the first process is allowed", "check.py", "    if FROZEN[0]:\n        raise RuntimeError", "    if False:\n        raise RuntimeError"),
    ("skipped: what the gate rests on is read again from disk", "check.py", "    if path in CACHE:\n        return json.loads", "    if False:\n        return json.loads"),
    ("skipped: a guarded file that changed is not noticed after a run", "check.py", "        changed = guard_changed()\n        if changed:\n            raise SimFail", "        changed = []\n        if changed:\n            raise SimFail"),
    ("skipped: a missing pass line does not stop the gate", "check.py", "        if n not in held or isinstance(held[n], bool) or not isinstance(held[n], int):\n", "        if n not in held:\n            continue\n        if isinstance(held[n], bool) or not isinstance(held[n], int):\n"),
    ("skipped: a backslash (an escaped identifier) is allowed", "gatelib.py", '    for m in re.finditer(r"\\\\", body):\n', "    for m in []:\n"),
    ("one-sided: a late synced flag passes", "gatelib.py", "r[2] > sync_words:", "r[2] > sync_words + 1000:"),
    # the verifier's breaks (WD-report.md, finding 3: WD1 to WD15 of its wd_mutate.py) and its findings 2 and 4
    ("WD1: aligned before the comma has arrived is allowed", "gatelib.py", "    if first < tc:\n", "    if False:\n"),
    ("WD2: D3 holds only disp_err", "gatelib.py", "if (data, k, ce, de) != (eb, ek, 0, 1):", "if de != 1:"),
    ("WD3: S1 ignores k_err", "gatelib.py", "if got != line[t] or kerr != 0:", "if got != line[t]:"),
    ("WD4: T7 compares only the RD- column", "table8b10b.py", "        for rd in (0, 1):\n            want = construct", "        for rd in (0,):\n            want = construct"),
    ("WD5: L2 ignores Yosys's latch message", "check.py", "latch = re.findall(", "latch = [] and re.findall("),
    ("WD6: S4's running-sum line widened by one", "gatelib.py", "    if peak > max_sum:\n", "    if peak > max_sum + 1:\n"),
    ("WD7: S4 allows a disparity of 3 after a word", "gatelib.py", "v not in (-1, 1)", "v not in (-3, -1, 1, 3)"),
    ("WD8 (as the scan is now, and WD3's point): the count of every form counts only literals of 10 bits", "check.py", "        anyform.update(v for v, _, _ in lits if v is not None and v in words)\n", "        anyform.update(v for v, size, _ in lits if size == 10 and v in words)\n"),
    ("WD9: E2 lets a valid symbol be flagged", "gatelib.py", "            if kerr != 0:\n", "            if False:\n"),
    ("WD10: T9 one-sided on the run line", "check.py", "if max_run != run_line:", "if max_run > run_line:"),
    ("WD10b: T9 one-sided on the sum line", "check.py", "if max_sum != sum_line:", "if max_sum < sum_line:"),
    ("WD11: a boolean pass line is accepted", "check.py", "isinstance(held[n], bool) or ", ""),
    ("WD12: a line with extra fields is accepted", "gatelib.py", "if len(tok) != ncols:", "if len(tok) < ncols:"),
    ("WD13: aligned may fall after lock", "gatelib.py", "    drop = [t for t in range(first, n) if samples[t][0] != 1]", "    drop = []"),
    ("WD14: the PRBS words' bit order reversed", "gatelib.py", "v |= bits[t * width + j] << j", "v |= bits[t * width + j] << (width - 1 - j)"),
    ("WD15 and finding 2: L2 ignores a Yosys exit of 1", "check.py", "        elif mark is None and r.returncode:\n", "        elif mark is None and r.returncode > 1:\n"),
    ("finding 4: the sync line judged one word late", "gatelib.py", "r[2] > sync_words:", "r[2] > sync_words + 1:"),
    # this round's own mends
    ("finding 10: the table (and so L) is loaded only for some groups", "check.py", "    table = table_checks(auth, targets, args.table, rel_table)", '    table = table_checks(auth, targets, args.table, rel_table) if "T" in only or any(g in only for g in "NESADPR") else None'),
    ("finding 11: modules found only at the start of a line", "check.py", 'MODULE_DECL = re.compile(r"(?<![\\w$])(?:macro)?module\\s+([A-Za-z_][\\w$]*)")', 'MODULE_DECL = re.compile(r"^\\s*(?:macro)?module\\s+([A-Za-z_][\\w$]*)", re.M)'),
    ("finding 11: macromodule not read", "check.py", "(?:macro)?module", "module"),
    ("finding 12: codes and disparities not checked as pass lines", "check.py", 'PASS_LINES = ("codes", "disparities", ', "PASS_LINES = ("),
    ("finding 12: T8 reads codes outside pass_line", "check.py", 'codes, n1 = pass_line(targets, "codes")', 'codes, n1 = targets["pass_lines"]["D"]["codes"], ""'),
    ("finding 6: N1 ignores plain decimal literals", "check.py", "            out.append((v, None, max(32, v.bit_length())))\n", "            pass\n"),
    ("finding 6: N1 ignores unsized literals", "check.py", "            out.append((v, size, size if size else max(32, need)))\n", "            if size:\n                out.append((v, size, size))\n"),
    ("finding 6: N1 ignores real literals", "check.py", "            out.append((int(r + 0.5) if r < 2 ** 63 else None, 0, 64))\n", "            out.append((None, 0, 64))\n"),
    ("finding 6: N1 does not cut a literal to its size", "check.py", "            if v is not None and size:\n                v &= (1 << size) - 1\n", "            pass\n"),
    ("finding 6: N1 does not read white space between a base and its digits", "check.py", r"(?P<base>[bBoOdDhH])\s*(?P<digits>", "(?P<base>[bBoOdDhH])(?P<digits>"),
    ("finding 7: a testbench defines a task", "tb/tb_comb.v", "    integer i;\n", "    integer i;\n    task t; begin end endtask\n"),
    # round 5 (brief-GD5.md, WD2-report.md)
    ("WD2 finding 7: L2 does not flatten, so a loop through a helper module passes", "check.py", '"proc", "flatten", "opt_clean"', '"proc", "opt_clean"'),
    ("WD2 finding 9: N1's first line lets 16 ten-bit code words pass", "check.py", "    if len(ten) >= l1:\n", "    if len(ten) > l1:\n"),
    ("WD2 finding 9: N1's line counts literals of every size", "check.py", "        ten.update(v for v, size, _ in lits if size == 10 and v in data_words)\n", "        ten.update(v for v, _, _ in lits if v is not None and v in data_words)\n"),
    ("WD2 finding 9: N1's counts are not printed when it passes", "check.py", 'no mention of its path" % RULES, note=counts)', 'no mention of its path" % RULES)'),
    ("WD2 finding 9: N1's counts are not printed in stub mode", "check.py", 'with a path in quotes)" % RULES, note=counts)', 'with a path in quotes)" % RULES)'),
    ("WD2 finding 8: the other bit order is not counted", "check.py", "            words.add(int(s, 2))\n", "            pass\n"),
    ("WD2 finding 6: the widths report counts a plain decimal as nothing", "check.py", "            out.append((v, None, max(32, v.bit_length())))\n", "            out.append((v, None, 0))\n"),
    ("WD2 finding 6: the widths report does not name the widest literal", "check.py", "max([w for _, _, w in lits] or [0])", "0"),
    ("WD2 finding 6: the widths report is not printed", "check.py", '    say("report", "N1 widths", ', '    (lambda *a: None)("report", "N1 widths", '),
    # round 6 (brief-GD6.md, WD3-report.md)
    ("GD6 B: the control symbols' words count under the line", "check.py", "if size == 10 and v in data_words)\n", "if size == 10 and v in data_words | ctl_words)\n"),
    ("GD6 B: a control word in the testbenches' order counts as data", "check.py", 'if r["k"] == 0])) - ctl_first\n', 'if r["k"] == 0]))\n'),
    ("GD6 B: the control words are not counted", "check.py", "        ten_ctl.update(v for v, size, _ in lits if size == 10 and v in ctl_words)\n", "        pass\n"),
    ("WD3 finding 6: an unsized literal is counted at 32 bits whatever its digits", "check.py", "size if size else max(32, need)", "size if size else 32"),
    ("WD3 finding 6: an unsized literal wider than 32 bits is allowed", "check.py", "    for lit, need in wide_unsized_literals(text):\n", "    for lit, need in []:\n"),
    ("WD3 finding 6: the widths that occur 16 times are not named", "check.py", "if c >= 16)", "if c >= 1000)"),
    ("WD3 finding 7: an attribute is allowed", "gatelib.py", "    for m in _ATTRIBUTE.finditer(code):\n", "    for m in []:\n"),
    ("WD3 finding 7: the (*) of a sensitivity list is refused as an attribute", "gatelib.py", '_ATTRIBUTE = re.compile(r"\\(\\*(?!\\s*\\))")', '_ATTRIBUTE = re.compile(r"\\(\\*")'),
    ("GD6 item 4: a hot comment is allowed", "gatelib.py", "        m = _HOT_COMMENT.match(c)\n", "        m = None\n"),
    ("GD6 item 4: a hot comment is read in lower case only", "gatelib.py", '(?![A-Za-z0-9_])", re.I)', '(?![A-Za-z0-9_])")'),
    # round 7: rule 9 is a report with no line (brief-GD7 point 2)
    ("GD7 point 2: the combinational blocks are not read for the notes", "check.py", '        notes += ["%s: %s" % (name, x) for x in G.combinational_findings(text)]\n', ""),
    ("GD7 point 2: an incomplete sensitivity list is not noted", "gatelib.py", "            if missing:\n", "            if False:\n"),
    ("GD7 point 2: a read before a write is not noted", "gatelib.py", "        if early:\n", "        if False:\n"),
    ("GD7 point 2: the notes fail N1 (rule 9 as a refusal, round 6)", "check.py", '        notes += ["%s: %s" % (name, x) for x in G.combinational_findings(text)]\n', '        tasks += ["%s: %s" % (name, x) for x in G.combinational_findings(text)]\n'),
    ("GD7 point 2: a declaration in a named block is read as a read (WD4 honest00, honest01)", "gatelib.py", '        elif v in ("reg", "integer", "real", "realtime", "time", "wire", "signed"):\n', "        elif False:\n"),
    ("GD7 point 2: a block that calls a task is read (WD4 honest07)", "gatelib.py", "        if b.calls_task:\n", "        if False:\n"),
    ("GD7 point 2: the names that are not signals are gathered over the whole file (WD4 finding 3)", "gatelib.py", "        if j < first:\n            continue\n", "        if False:\n            continue\n"),
    ("WD4 B2: rule 9 does not read an if's condition", "gatelib.py", '# if (\n            self.expr_until((")",)); self.take()\n', '# if (\n            while self.take()[1] != ")":\n                pass\n'),
    ("WD4 B4: rule 9 skips any list with a comma", "gatelib.py", '            elif "posedge" in inner or "negedge" in inner:\n', '            elif "posedge" in inner or "negedge" in inner or "," in inner:\n'),
    # rules 7, 8 and 10, mended (brief-GD7 point 3)
    ("WD4 B3: rule 7 lets an attribute with a value through", "gatelib.py", '_ATTRIBUTE = re.compile(r"\\(\\*(?!\\s*\\))")', '_ATTRIBUTE = re.compile(r"\\(\\*(?![^)]*=)(?!\\s*\\))")'),
    ("GD7 point 3: rule 8 takes only spaces and tabs before the word (round 6)", "gatelib.py", "[ \\t\\n\\r\\v\\f]*(synopsys|synthesis)", "[ \\t]*(synopsys|synthesis)"),
    ("WD4 B1: an unsized 'd literal is held at 32 bits whatever its value", "check.py", "            out.append((v, size, size if size else max(32, need)))\n", '            out.append((v, size, size if size else (32 if b == "d" else max(32, need))))\n'),
    ("GD7 point 3: rule 10 counts an unsized literal's leading zeros", "check.py", "            bits = value.bit_length() if value is not None else", '            bits = max(value.bit_length(), len(digits) * {"b": 1, "o": 3, "h": 4, "d": 0}[b]) if value is not None else'),
    ("GD7 point 3: rule 10's message does not give the measured reason", "check.py", "differently in some contexts, controls/literal_forms.txt)", "differently)"),
    # N1's count of wildcard literals (brief-GD7 point 5)
    ("GD7 point 5: a ten-bit literal with x, z or ? digits is not counted", "check.py", "        for care, value, lit in wildcard_literals(text):\n", "        for care, value, lit in []:\n"),
    ("GD7 point 5: a wildcard literal counts only as a control word", "check.py", "            if any(w & care == value for w in data_words):\n", "            if False:\n"),
    # the strict-width flag, measured (brief-GD7 point 4)
    ("GD6 item 4: L1 compiles without the gate's flags", "check.py", '[tools["iverilog"]] + ICARUS_FLAGS + ["-Wall"', '[tools["iverilog"], "-g2001"] + ["-Wall"'),
    # the test that could not fail (brief-GD7 point 6, WD4 finding 7)
    ("GD7 point 6: Yosys's proof is asked without -verify (it exits 0 when the proof fails)", "gatelib.py", "sat -prove %s %d -verify", "sat -prove %s %d"),
    # L3 (brief-GD7 point 8)
    ("GD7 L3: the netlist's run is skipped", "check.py", "        if nexe is not None:\n            self.l3_runs += 1\n", "        if False:\n            self.l3_runs += 1\n"),
    ("GD7 L3: the source is compared with itself", "check.py", "                ntext = self.vvp_run(nexe, plusargs)\n", "                ntext = text\n"),
    ("GD7 L3: a difference is printed and not failed", "gatelib.py", '                out.append("%s: the source and the netlist differ first at', '                print("%s: the source and the netlist differ first at'),
    ("GD7 L3: an unknown value is taken as a match", "gatelib.py", "                if _UNKNOWN.search(ln[1:]):\n", "                if False:\n"),
    ("GD7 L3: the cell models may come from the parcel's directory (inside the tree)", "check.py", "    if (path + os.sep).startswith(os.path.realpath(ROOT) + os.sep):\n", "    if False:\n"),
    ("GD7 L3: the netlist is compiled with the parcel's sources, not the cell models", "check.py", "        err = self.compile(exe, tb, params, files + [self.cells])\n", "        err = self.compile(exe, tb, params, files + self.srcs)\n"),
    ("GD7 L3: the registers' initial values are kept in the netlist", "check.py", '"setattr -unset init", ', ""),
    ("GD7 L3: L3 passes when no run was made on a netlist", "check.py", "    if sims.l3_runs == 0 and not sims.l3:\n", "    if False:\n"),
    ("GD7 L3: the netlist is made in a second run of Yosys, not after L2's checks", "check.py", '    cmds += L3_SCRIPT + ["hierarchy -top " + top, "write_verilog -noexpr -noattr " + nl_path]\n', '    cmds = cmds[:2] + L3_SCRIPT + ["hierarchy -top " + top, "write_verilog -noexpr -noattr " + nl_path]\n'),
    ("GD7 lead 10:15: netlists are not simulated even when N1 passes", "check.py", 'if l3_on and "N" in only and ("FAIL", "N1") in LINES:', 'if l3_on and "N" in only:'),
    ("GD7 lead 10:15: netlists are still simulated when N1 refuses", "check.py", 'if l3_on and "N" in only and ("FAIL", "N1") in LINES:', 'if False:'),
    ("GD7 lead 10:15: a check not run gives a pass", "check.py", 'if any(m in ("FAIL", "not run") for m, _ in lines):', 'if any(m in ("FAIL",) for m, _ in lines):'),
    ("GD7 lead 10:15: the line for L3 not run is marked report", "check.py", 'say("not run", "L3", L3_NOT_RUN_N1)', 'say("report", "L3", L3_NOT_RUN_N1)'),
    ("GD7 lead 10:15: the time-out message names only an endless loop", "check.py", "did not finish in %d s: an endless loop in the parcel's logic, or a netlist too slow to simulate ", "did not finish in %d s: an endless loop in the parcel's logic? "),
    ("GD7 lead 10:15: a netlist's time-out is not counted against L3", "check.py", 'self.l3.append("%s: the netlist\'s run: %s" % (tag, e))', "pass"),
    ("GD7: a compile error names the gate's temporary directory (kept runs differ between runs)", "check.py", 'l.replace(self.tmp, "<tmp>") for l in', "l for l in"),
    ('GD8 H1: rule 10 from 2^32 again', 'authority.json', '"max_bits": 31,', '"max_bits": 32,'),
    ('GD8 H1: rule 10 skips a literal of x digits', 'check.py', 'bits = value.bit_length() if value is not None else len(digits) * {"b": 1, "o": 3, "h": 4, "d": 0}[b]', 'bits = value.bit_length() if value is not None else 0'),
    ('GD8 H1: rule 10 skips a plain decimal', 'check.py', '            bits = int(m.group("dec").replace("_", "")).bit_length()\n', '            bits = 0\n'),
    ("GD8 H1: rule 10's message does not ask for a size", 'check.py', 'needs %d bits: give it a size (', 'needs %d bits ('),
    ('GD8 H2: the strict flag dropped against the table', 'check.py', 'ICARUS_FLAGS = ["-g2001", "-gstrict-expr-width"]', 'ICARUS_FLAGS = ["-g2001"]'),
    ("WD7 B3: the monitors' Q lines are not compared", 'gatelib.py', 'L3_LETTERS = "CABEDGKQ"', 'L3_LETTERS = "CABEDGK"'),
    ("WD7 B5: the aligner's testbench gets the W=10 netlist at every width", 'check.py', 'return [("comma_align", {"W": params["W"]})]', 'return [("comma_align", {"W": 10})]'),
    ('WD7 B6: a netlist Yosys did not write is skipped silently', 'check.py', '                self.l3.append("%s: no netlist of %s was written (L3 needs L2\'s run of Yosys)" % (tag, config_tag(top, p)))\n                return None, tag\n', '                return None, tag\n'),
    ('WD7 B8: a Yosys datdir with no simcells.v is accepted', 'check.py', 'if r.returncode or not os.path.isfile(path):', 'if r.returncode:'),
    ('WD7 B9: a decimal ten-bit literal of x digits is not counted', 'check.py', '        if b == "d":\n            out.append((0, 0, m.group(0)))\n            continue\n', '        if b == "d":\n            continue\n'),
    ("WD7 B10: 'missing' (the run did not reach the netlist) is taken as a netlist", 'check.py', 'if got is None or got[0] == "missing":', 'if got is None:'),
    ('WD7 B11: mon_prbs is not compiled', 'check.py', 'MONITORS = {"tb_chain": "mon_chain", "tb_prbs": "mon_prbs"}', 'MONITORS = {"tb_chain": "mon_chain"}'),
    ("GD8 H5: the simulation's limit typed in the code", 'check.py', 'cwd=self.cwd, timeout=LIMITS["simulation_s"])', 'cwd=self.cwd, timeout=900)'),
    ("GD8 H5: Yosys's limit typed in the code", 'check.py', 'cwd=cwd, timeout=LIMITS["yosys_s"])', 'cwd=cwd, timeout=900)'),
    ("GD8 H5: the testbenches' compile has no limit", 'check.py', 'r = tool_run(cmd, cwd=self.cwd, timeout=LIMITS["compile_s"])', 'r = tool_run(cmd, cwd=self.cwd)'),
    ('GD8 H5: the limits are not read from authority.json', 'check.py', 'return {k: _whole(held, "time_limits_s", k, 1) for k in ("simulation_s", "compile_s", "yosys_s")}', 'return {"simulation_s": 900, "compile_s": 300, "yosys_s": 900}'),
    ('GD8 H6: a key of pass_lines.D the gate does not know is accepted', 'check.py', 'if k not in PASS_LINES and k != "rests_on":', 'if False:'),
    ('GD8 H6: a pass line outside its range is accepted', 'check.py', 'elif not ranges[n]["min"] <= held[n] <= ranges[n]["max"]:', 'elif False:'),
    ('GD8 H6: an empty reason in rests_on is accepted', 'check.py', 'if not isinstance(why.get(n), str) or not why[n].strip():', 'if not isinstance(why.get(n), str):'),
    ("GD8 H7: a parcel's module named like the gate's own is let through", 'check.py', 'if m.group(1) in GATE_MODULES:', 'if False:'),
    ('GD8 H10: synced may fall in the error-free run', 'check.py', '            bad += G.judge_synced_stays(text, nlong)', '            pass'),
    ('GD8 H10: an unknown synced after it rose is not a fall', 'gatelib.py', 'fell = [n for n in range(rose, nlong + 1) if sy[n] != "1"]', 'fell = [n for n in range(rose, nlong + 1) if sy[n] == "0"]'),
    ('GD8 H4: the README says an output not judged is not looked at', 'README.md', 'then `code` and `rd_next` are not\n  compared with the table, but must be 0 or 1 and the same in both runs (L3).', 'then `code` and `rd_next` are not\n  looked at.'),
    ("GD8 H9: the cell models' limit taken out of the README", 'README.md', '- **The cell models carry an unknown further than the source does.**', '- **The cell models.**'),
    ('GD8 H9: the one clock and one reset limit taken out of the README', 'README.md', '- **One clock and one reset.**', '-'),
    ('GD8 H1.d: the README says L3 fails every tool difference again', 'README.md', "- **L3 sees a difference between the tools only where it changes a printed line on the gate's vectors.**", '- **L3 sees every difference between the tools.**'),
    ('GD8 H2: the README does not name the row where the flags still differ', 'README.md', "is\n`(('h0_0000_0001 << 32) != 0)`: 0 in Icarus, 1 in Yosys\n", 'is\none shift: 0 in Icarus, 1 in Yosys\n'),
    ("GD7 L3: a latch L2 fails is still given a netlist", "check.py", '            netlists[tag] = ("l2", "latch")\n', '            netlists[tag] = ("ok", nl_path)\n'),
    # round 9 (brief-GD9): each decision's own breaks, and WD8's W1, W2, W5, W8, W9, W10, W11 and W14
    ("GD9 A: at a limit only the tool's own process is killed, not its group", 'check.py', '            os.killpg(pgid, signal.SIGKILL)\n', '            os.kill(pgid, signal.SIGKILL)\n'),
    ('GD9 A: a tool is not started in a group of its own', 'check.py', 'start_new_session=posix,', 'start_new_session=False,'),
    ('GD9 A: what a tool left running in its group when it ended is not killed', 'check.py', '        raise\n    end_group(p.pid)\n', '        raise\n    _LIVE.discard(p.pid)\n'),
    ("GD9 A: run's way out does not end the live groups", 'check.py', '        _TAKEN.append(0)\n        end_all_groups()\n\n\ndef cli', '        _TAKEN.append(0)\n\n\ndef cli'),
    ('GD9 A: the signals are not caught', 'check.py', '        signal.signal(s, _on_signal)\n', '        pass\n'),
    ('GD9 A: a caught signal ends no group', 'check.py', '    for g in sorted(_LIVE):\n        end_group(g)\n', '    for g in []:\n        end_group(g)\n'),
    ("GD9 B.1 and WD8's W10: C2 taken out (only the limits are read, without the ranges and rule 10's edge)", 'check.py', '        limits = load_settings(auth)\n', '        limits = load_limits(choices=auth["gate_choices"])\n'),
    ('GD9 B.1: a limit of 0 or less is accepted', 'check.py', '_whole(held, "time_limits_s", k, 1, most)', '_whole(held, "time_limits_s", k, -10, most)'),
    ('GD9 B.1: a setting of true is read as 1', 'check.py', '    if isinstance(v, bool) or not isinstance(v, int):\n', '    if not isinstance(v, int):\n'),
    ('GD9 B.1: a range whose least is above its greatest is accepted', 'check.py', '        if lo > hi:\n', '        if False:\n'),
    ('GD9 B.1: a range with no reason is accepted', 'check.py', '        _why(r, "pass_line_ranges." + n)\n', '        pass\n'),
    ("GD9 B.2: rule 10's edge typed in the code", 'check.py', '    return read_json(os.path.join(HERE, "authority.json"))["gate_choices"]["rule_10"]["max_bits"]\n', '    return 31\n'),
    ("GD9 B.4 (WD8's W6): the codes range raised without its reason", 'authority.json', '"codes": {"min": 1, "max": 1024,', '"codes": {"min": 1, "max": 2048,'),
    ("GD9 B.4 (WD8's W7): the sync range raised without its reason", 'authority.json', '"prbs_sync_words": {"min": 1, "max": 15,', '"prbs_sync_words": {"min": 1, "max": 16,'),
    ("GD9 C.1 (WD8's W1): an octal x, z or ? digit counts no bits", 'check.py', 'bits = value.bit_length() if value is not None else len(digits) * {"b": 1, "o": 3, "h": 4, "d": 0}[b]', 'bits = value.bit_length() if value is not None else len(digits) * {"b": 1, "o": 0, "h": 4, "d": 0}[b]'),
    ("GD9 C.1 (WD8's W2): a binary x, z or ? digit counts no bits", 'check.py', 'bits = value.bit_length() if value is not None else len(digits) * {"b": 1, "o": 3, "h": 4, "d": 0}[b]', 'bits = value.bit_length() if value is not None else len(digits) * {"b": 0, "o": 3, "h": 4, "d": 0}[b]'),
    ('GD9 C.1: a hex x, z or ? digit counts one bit', 'check.py', 'bits = value.bit_length() if value is not None else len(digits) * {"b": 1, "o": 3, "h": 4, "d": 0}[b]', 'bits = value.bit_length() if value is not None else len(digits) * {"b": 1, "o": 3, "h": 1, "d": 0}[b]'),
    ('GD9 C.2: a real is allowed (rule 12 taken out)', 'check.py', '        for lit in real_literals(text):\n', '        for lit in []:\n'),
    ('GD9 C.2: a real written with an exponent and no point is allowed', 'check.py', '    return [m.group(0) for m in LITERAL.finditer(text) if m.group("real")]\n', '    return [m.group(0) for m in LITERAL.finditer(text) if m.group("real") and "." in m.group(0)]\n'),
    ("GD9 D (WD8's W5): a pass line one below its least is accepted", 'check.py', 'elif not ranges[n]["min"] <= held[n] <= ranges[n]["max"]:', 'elif not ranges[n]["min"] - 1 <= held[n] <= ranges[n]["max"]:'),
    ("GD9 D (WD8's W5): a pass line one above its greatest is accepted", 'check.py', 'elif not ranges[n]["min"] <= held[n] <= ranges[n]["max"]:', 'elif not ranges[n]["min"] <= held[n] <= ranges[n]["max"] + 1:'),
    ("GD9 D (WD8's W8): P2 judged over the first 200 cycles only", 'gatelib.py', 'fell = [n for n in range(rose, nlong + 1) if sy[n] != "1"]', 'fell = [n for n in range(rose, min(nlong + 1, 200)) if sy[n] != "1"]'),
    ("GD9 D (WD8's W14): z after synced rose is not a fall", 'gatelib.py', 'fell = [n for n in range(rose, nlong + 1) if sy[n] != "1"]', 'fell = [n for n in range(rose, nlong + 1) if sy[n] not in ("1", "z")]'),
    ("GD9 D (WD8's W9): rule 11 reads only a file's first module", 'check.py', '        for m in MODULE_DECL.finditer(strip_comments(text)):\n            if m.group(1) in GATE_MODULES:', '        for m in list(MODULE_DECL.finditer(strip_comments(text)))[:1]:\n            if m.group(1) in GATE_MODULES:'),
    ("GD9 D (WD8's W11): pass_lines.D that is not an object is not named", 'check.py', '        held = {}\n        bad.append("spec/targets.json pass_lines.D is not an object")\n', '        held = {}\n'),
    ("GD9 D (WD8's H10): a cycle given twice is read, the later line winning", 'gatelib.py', '            if n in sy:\n', '            if False:\n'),
    ("GD9 D (WD8's H10): a cycle given out of order is read", 'gatelib.py', '            if n < last:\n', '            if False:\n'),
    ("GD9 D (WD8's L16): L3 does not see an x, so an x before synced rises passes", 'gatelib.py', '_UNKNOWN = re.compile(r"[xXzZ]")', '_UNKNOWN = re.compile(r"[zZ]")'),
    ('GD9 E.1: a module imported after the first process', 'check.py', '    tmp = tempfile.mkdtemp(prefix="gateD_")\n', '    import uuid  # noqa: F401\n    tmp = tempfile.mkdtemp(prefix="gateD_")\n'),
    ('GD9 E.1: the escape codec loaded at its first use, after the first process', 'check.py', '\n"\\t".encode("unicode_escape")\n', '\n'),
    ("GD9 F: the README's quote of fail_synced_falls true of four configurations only", 'README.md', 'first rose at cycle 1, 4, 1, 2, 1 and 1 (W=10, 20 and 40, each at PRBS7 then PRBS31)', 'first rose at cycle 1'),
    # round 10 (brief-GD10): each point's own breaks, and WD9's nine uncaught breaks (o1, o2, o4, s1, s2, s3, q1, q3, j2)
    ("GD10 A.1: the caught signals are not held off while a tool starts", 'check.py', '    held = signal.pthread_sigmask(signal.SIG_BLOCK, CAUGHT) if posix else None\n', '    held = signal.pthread_sigmask(signal.SIG_BLOCK, []) if posix else None\n'),
    ("GD10 A.1: a tool starts with the caught signals held off", 'check.py', 'preexec_fn=_tool_signals if posix else None)', 'preexec_fn=None)'),
    ("GD10 A.2: SIGQUIT is not caught", 'check.py', '    left = ("SIGKILL", "SIGSTOP", "SIGCHLD",', '    left = ("SIGKILL", "SIGSTOP", "SIGQUIT", "SIGCHLD",'),
    ("GD10 A.2: SIGUSR1 is not caught", 'check.py', '    left = ("SIGKILL", "SIGSTOP", "SIGCHLD",', '    left = ("SIGKILL", "SIGSTOP", "SIGUSR1", "SIGCHLD",'),
    ("GD10 A.2: the real-time signals are not caught", 'check.py', '    return sorted(int(s) for s in out)\n', '    return sorted(int(s) for s in out if int(s) < 32)\n'),
    ("GD10 A.3: a second signal is taken while the first is handled", 'check.py', '    if _TAKEN:\n        return\n', '    if False:\n        return\n'),
    ("GD10 A.4: no FAIL line after a caught signal", 'check.py', '        emit("FAIL   G2        the gate was sent %s: it ended every tool it had started and stops" % signal_name(e.signum))\n', ''),
    ("GD10 A.3: a caught signal ends the gate with 1", 'check.py', '        return 128 + e.signum\n', '        return 1\n'),
    ("GD10 A.5 (WD9's o1): end_group does not wait", 'check.py', '        while _group_running(pgid) and time.monotonic() < end:\n', '        while False:\n'),
    ("GD10 A.5: end_group's wait has no 10 s bound", 'check.py', '        end = time.monotonic() + 10\n', '        end = time.monotonic() + 1000\n'),
    ("GD10 A.5 (WD9's o2): the group is read from the parent's field", 'check.py', 'if len(rest) > 2 and rest[2] == str(pgid).encode("ascii")', 'if len(rest) > 2 and rest[1] == str(pgid).encode("ascii")'),
    ("GD10 A.5 (WD9's o4): a tool's group is not recorded as live", 'check.py', '        _LIVE.add(p.pid)\n    finally:\n', '        pass\n    finally:\n'),
    ("GD10 B: the version checks have no limit", 'check.py', 'out = tool_run([tools[n], flag], timeout=LIMITS["compile_s"])', 'out = tool_run([tools[n], flag])'),
    ("GD10 B: yosys-config --datdir has no limit", 'check.py', 'r = tool_run([yosys_config, "--datdir"], timeout=LIMITS["compile_s"])', 'r = tool_run([yosys_config, "--datdir"])'),
    ("GD10 G: yosys-config looked up on PATH when it is started", 'check.py', '    cells, cells_why = cell_models(found["yosys-config"])\n', '    cells, cells_why = cell_models(shutil.which("yosys-config"))\n'),
    ("GD10 C.1: a real declared by real, realtime or shortreal is allowed", 'check.py', '        for word in real_declarations(strip_comments(text)):\n', '        for word in []:\n'),
    ("GD10 C.1: shortreal is allowed", 'check.py', '(real|realtime|shortreal)', '(real|realtime)'),
    ("GD10 C.2 (WD9's q1): rule 12 misses 1_0.5", 'check.py', r'| (?P<real>\d[\d_]*\.\d[\d_]*', r'| (?P<real>\d\d*\.\d[\d_]*'),
    ("GD10 C.2 (WD9's q3): rule 12 misses 1.0_5", 'check.py', r'| (?P<real>\d[\d_]*\.\d[\d_]*', r'| (?P<real>\d[\d_]*\.\d\d*'),
    ("GD10 C.2: rule 10 does not read upper-case base letters", 'check.py', r"(?P<base>[bBoOdDhH])", r"(?P<base>[bodh])"),
    ("GD10 C.2: rule 10 does not read upper-case X and Z digits", 'check.py', r"(?P<digits>[0-9a-fA-FxXzZ?_]+)", r"(?P<digits>[0-9a-fA-Fxz?_]+)"),
    ("GD10 C.2: rule 10 lets one bit past the edge", 'check.py', '        if bits > limit:\n', '        if bits > limit + 1:\n'),
    ("GD10 D.1 (WD9's s1): each setting's least is refused", 'check.py', '    if v < least:\n', '    if v <= least:\n'),
    ("GD10 D.2: no setting has an upper end", 'check.py', '    if v > most:\n', '    if False:\n'),
    ("GD10 D.2: the limits' upper end may pass Python's greatest wait", 'check.py', '_whole(held, "time_limits_s", "most_s", 1, WAIT_MOST_S)', '_whole(held, "time_limits_s", "most_s", 1, WHOLE_MOST)'),
    ("GD10 D.2: rule 10's edge may pass its upper end", 'check.py', '    _whole(r10, "rule_10", "max_bits", 1, _whole(r10, "rule_10", "most_bits", 1, WHOLE_MOST))\n', '    _whole(r10, "rule_10", "max_bits", 1, WHOLE_MOST)\n'),
    ("GD10 D.2: most_s raised to 10^20 in authority.json", 'authority.json', '"most_s": 86400,', '"most_s": 100000000000000000000,'),
    ("GD10 D.3: a key the gate does not know is taken", 'check.py', '        if k not in keys:\n', '        if False:\n'),
    ("GD10 D.3: the limits need no why", 'check.py', '    _why(held, "time_limits_s")\n', '    pass\n'),
    ("GD10 D.3: rule 10 needs no why", 'check.py', '    _why(r10, "rule_10")\n', '    pass\n'),
    ("GD10 D.3: min equal to max is refused", 'check.py', '        if lo > hi:\n', '        if lo >= hi:\n'),
    ("GD10 D.3 (WD9's s2): a block that is not an object is taken unless absent", 'check.py', '    if not isinstance(held, dict):\n        raise BadChoice("authority.json gate_choices has no object %s" % name)\n', '    if held is None:\n        raise BadChoice("authority.json gate_choices has no object %s" % name)\n'),
    ("GD10 D.3 (WD9's s3): a range that is not an object is taken unless absent", 'check.py', '        if not isinstance(r, dict):\n            raise BadChoice("authority.json gate_choices.pass_line_ranges has no object %s" % n)\n', '        if r is None:\n            raise BadChoice("authority.json gate_choices.pass_line_ranges has no object %s" % n)\n'),
    ("GD10 D.4: load_settings reads authority.json again when gate_choices is not an object", 'check.py', '    if not isinstance(choices, dict):\n        raise BadChoice("authority.json has no object gate_choices")\n', '    if False:\n        raise BadChoice("authority.json has no object gate_choices")\n'),
    ("GD10 D.5: targets.json not an object is not named", 'check.py', '(not isinstance(targets, dict), "spec/targets.json is not an object")', '(False, "spec/targets.json is not an object")'),
    ("GD10 D.5: pass_lines not an object is not named", 'check.py', '(isinstance(targets, dict) and not isinstance(targets.get("pass_lines", {}), dict),', '(False,'),
    ("GD10 D.6 (WD9's j2): a Q line with extra fields is read", 'gatelib.py', '        if not m and line.startswith("Q "):\n', '        if False:\n'),
    ("GD10 G: rtl/gate put on the import path", 'check.py', 'T = own_module("table8b10b")      # before gatelib', 'sys.path.insert(0, HERE); T = own_module("table8b10b")      # before gatelib'),
    ("GD10 G: make_vectors.py puts rtl/gate on the import path", 'make_vectors.py', 'T = own_module("table8b10b")\n', 'sys.path.insert(0, HERE)\nT = own_module("table8b10b")\n'),
    ("GD10 G: the gate does not look at its import path", 'check.py', '    if _wrong:\n', '    if False:\n'),
    ('GD9 A.3: the README no longer states what escapes the group kill', 'README.md', "- **A process that leaves its group escapes the gate's kill.**", '-'),
    ("GD9 A.4: the README no longer states the whole run's bound", 'README.md', '- **The whole run has no limit of its own.**', '-'),
    ("GD9 E.2: the README no longer states what the parcel's sources can reach", 'README.md', "- **What the parcel's sources can reach.**", '-'),
]


def copy_tree(dst, root=ROOT):
    for rel, is_dir in COPIED:
        src = os.path.join(root, rel)
        out = os.path.join(dst, rel)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        if is_dir:
            shutil.copytree(src, out, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        else:
            shutil.copy(src, out)


def outcomes(root, limit=None):
    """(outcomes or None, output, "ok" | "timeout" | "crashed"). On a timeout the run's whole process group is killed by
    the process id this function started (Linux); elsewhere the process itself."""
    posix = os.name == "posix"
    p = subprocess.Popen([sys.executable, "-I", "-B", os.path.join(root, "rtl", "gate", "tests", "outcomes.py")],
                         cwd=root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=posix)
    try:
        out, _ = p.communicate(timeout=limit)
    except subprocess.TimeoutExpired:
        if posix:
            os.killpg(p.pid, signal.SIGKILL)
        else:
            p.kill()
        out, _ = p.communicate()
        return None, out.decode("utf-8", "replace"), "timeout"
    text = out.decode("utf-8", "replace")
    last = [l for l in text.splitlines() if l.startswith("OUTCOMES ")]
    if not last:
        return None, text, "crashed"
    try:
        return json.loads(last[-1][len("OUTCOMES "):]), text, "ok"
    except ValueError:
        return None, text, "crashed"


def run_one(m, base_pass, limit, root=ROOT):
    name, fname, old, new = m
    tmp = tempfile.mkdtemp(prefix="gateD_mut_")
    try:
        copy_tree(tmp, root)
        p = os.path.join(tmp, "rtl", "gate", fname)
        with open(p, encoding="utf-8", newline="") as f:
            text = f.read()
        if fname.startswith("tests"):
            return "NOT APPLIED   %s (a break of the tests themselves is not a break of the gate): not caught" % name, "missed"
        if text.count(old) != 1:
            return "NOT APPLIED   %s (the text to change occurs %d times in %s): not caught" % (name, text.count(old), fname), "missed"
        with open(p, "w", encoding="utf-8", newline="") as f:
            f.write(text.replace(old, new))
        got, raw, how = outcomes(tmp, limit)
        tail = raw.strip().splitlines()[-1][:120] if raw.strip() else "no output"
        if how == "timeout":
            return "TIMEOUT       %s   (the tests did not end within %.0f s): not caught by an assertion" % (name, limit), "other"
        if got is None:
            return "CRASHED       %s   (the tests did not run to the end: %s): not caught by an assertion" % (name, tail), "other"
        lost = sorted(t for t in base_pass if got.get(t) != "pass")

        def names(ids):
            short = [t.replace("rtl.gate.tests.test_gate.", "") for t in ids]
            return "%d: %s%s" % (len(short), "; ".join(short[:3]), " ..." if len(short) > 3 else "")
        failed = [t for t in lost if got.get(t) == "fail"]
        if failed:
            return "CAUGHT        %s   (by %s)" % (name, names(failed)), "assertion"
        if lost:
            gone = [t for t in lost if t not in got]
            other = [t for t in lost if t in got]
            return "ERROR ONLY    %s   (no test fails by an assertion; %s%s%s): not caught by an assertion" % (
                name, "errored or skipped " + names(other) if other else "", "; " if other and gone else "",
                "vanished " + names(gone) if gone else ""), "other"
        return "NOT CAUGHT    %s   (every test that passed on the unchanged copy passes)" % name, "missed"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main(argv):
    ap = argparse.ArgumentParser(description="Deliberate breaks of gate D, each run against the gate's tests.")
    ap.add_argument("--jobs", type=int, default=2, help="breaks run at once (default 2)")
    ap.add_argument("--factor", type=float, default=5.0, help="a break's time limit in times the unchanged run's (default 5)")
    ap.add_argument("--floor", type=float, default=30.0, help="the least time limit, in seconds (default 30)")
    ap.add_argument("--keep", help="write the whole output to this file as well, when the run ends")
    ap.add_argument("--root", default=ROOT, help=argparse.SUPPRESS)
    ap.add_argument("--breaks", help=argparse.SUPPRESS)
    args = ap.parse_args(argv)
    breaks = MUTATIONS
    if args.breaks:
        with open(args.breaks, encoding="utf-8") as f:
            breaks = [tuple(b) for b in json.load(f)]
    lines = []

    def say(text):
        lines.append(text)
        print(text)
        sys.stdout.flush()

    def end(code):
        if args.keep:
            with open(args.keep, "w", encoding="utf-8", newline="\n") as f:
                f.write("\n".join(lines) + "\n")
        return code

    tmp = tempfile.mkdtemp(prefix="gateD_base_")
    try:
        copy_tree(tmp, args.root)
        t0 = time.monotonic()
        base, raw, how = outcomes(tmp)
        took = time.monotonic() - t0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if base is None:
        for l in raw.strip().splitlines()[-20:]:
            say("  " + l[:300])
        say("BASELINE NOT CLEAN: the tests did not run to the end on the unchanged copy")
        return end(2)
    bad = sorted(t for t, v in base.items() if v in ("fail", "error"))
    skipped = sorted(t for t, v in base.items() if v == "skip")
    base_pass = sorted(t for t, v in base.items() if v == "pass")
    if bad:
        say("BASELINE NOT CLEAN: %d tests do not pass on the unchanged copy: %s" % (len(bad), "; ".join(bad[:10])))
        return end(2)
    say("baseline: %d tests and subtests pass on the unchanged copy, 0 fail, %d skipped%s" % (
        len(base_pass), len(skipped), (" (" + "; ".join(skipped) + ")") if skipped else ""))
    limit = max(args.factor * took, args.floor)
    say("time limit for each break's tests: %.0f s (%g times the unchanged run's %.1f s, at least %g s)" % (limit, args.factor, took, args.floor))
    count = {"assertion": 0, "other": 0, "missed": 0}
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.jobs)) as ex:
        for line, kind in ex.map(lambda m: run_one(m, base_pass, limit, args.root), breaks):
            say(line)
            count[kind] += 1
    say("%d of %d breaks caught by an assertion; %d only by an error, a timeout, a crash or a vanished id; %d missed" % (
        count["assertion"], len(breaks), count["other"], count["missed"]))
    return end(0 if count["assertion"] == len(breaks) else 1)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
