"""Deliberate breaks of gate F4, each in a whole copy of what the tests read, and which test catches it.

    python3 -I -B cells/rotator/gate/tests/breaks.py          (in the image: the test of rule (c) needs Linux)

The rules (brief-gates-common, "Added 2026-12-10"):
1. The unbroken copy is run first, twice; unless every test passes both times, and the two runs name the same tests,
   the script stops with a named failure. Its baseline line is printed.
2. The copy holds everything the tests read: the gate's directory whole (stubs, controls, tests, data), spec/, sim/,
   profiles/ and env/kits.json (which sim/spice.py reads).
3. A break is caught only when a test that passed on the unbroken copy FAILS (by assertion) on the broken one; the
   test is named. An exit code is not that, and neither is a test that errs or vanishes: those are counted apart.
   Each test's result is read from the file tests/run_named.py writes (GF4R3, WF4b's W4), and the baseline must
   count every test found as passed.
   --only N,M,... makes only those breaks (by their numbers in BREAKS, from 1).
4. A break whose text is not found exactly once is NOT APPLIED and ends the run in failure.
5. Each line of the gate is held by a test method or a subTest of its own (the tests' business; see test_verdict.py).
Exit 0 only when the baseline is clean and every break is applied and caught.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
GATE = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(GATE)))
REL = os.path.relpath(GATE, ROOT)

BREAKS = [
    ("one-sided comparison: the spacing error counts only phases that are late",
     "check.py", "    return max(e) - min(e), e", "    return max(e) - 0.0, e"),
    ("one-sided comparison: a step that does not move the edge counts as rising",
     "check.py", "if not d > 0]", "if d < 0]"),
    ("widened line: the nonlinearity line in ps made 10 percent wider",
     "check.py", '    return lines["nonlinearity_turn_pp"] * T', '    return lines["nonlinearity_turn_pp"] * T * 1.1'),
    ("widened line: the spacing line taken in periods instead of bit times",
     "check.py", '    return lines["phase_spacing_ui_pp_at_each_divider"] * D * T / 4.0',
     '    return lines["phase_spacing_ui_pp_at_each_divider"] * D * T'),
    ("widened line: three sigma taken as one",
     "check.py", "    return float(x.mean() + k * x.std(ddof=1))", "    return float(x.mean() + 1.0 * x.std(ddof=1))"),
    ("widened line: settled within a code instead of a quarter",
     "check.py", '                    if not abs(dd) <= ch["settled_share_of_step"] * T / 256:',
     '                    if not abs(dd) <= ch["settled_share_of_step"] * T / 64:'),
    ("skipped check: 1c always passes",
     "check.py", "                ok = within(worst, line_inl)\n", "                ok = True\n"),
    ("skipped check: 3a at D=2 and 4 always passes",
     "check.py", "                    ok = within(got[0], line_d)\n", "                    ok = True\n"),
    ("skipped check: 2a's faults not counted",
     "check.py", "            if not n_f <= allowed:", "            if False:"),
    ("skipped check: 2b's faults not counted",
     "check.py", "            if not len(faults) <= allowed:", "            if False:"),
    ("skipped check: partial swings are not counted as runts",
     "measure.py", "    for tp, side, depth in e[\"partial\"]:\n        if t_from <= tp < t_to:",
     "    for tp, side, depth in e[\"partial\"]:\n        if False:"),
    ("skipped check: the lane clocks' level in reset is not looked at",
     "check.py", "            if any(not x <= lo for x in levels):", "            if False:"),
    ("skipped check: two lanes not compared",
     "check.py", "                        if not abs(dd) <= tol_l:", "                        if False:"),
    ("skipped check: the netlist reader does not look for continuation lines",
     "deck.py", '        if line.startswith("+"):', '        if False:'),
    ("two lanes compared within the window only (an edge just inside matched to the wrong partner)",
     "check.py", "((xa, rises[tb][k], off, ta, tb), (xb, rises[ta][k], -off, tb, ta))", "((xa, xb, off, ta, tb), (xb, xa, -off, tb, ta))"),
    ("two lanes compared where the partner may lie outside the run's data",
     "check.py", "                        if x + shift + P / 2.0 > t[-1] or x + shift - P / 2.0 < t[0]:\n                            continue",
     "                        if False:\n                            continue"),
    # GF4R2: WF4's sixteen breaks (WF4-1 to WF4-16, as its report names them) and the mends of this round
    ("WF4-1: the lane window taken a lane period early",
     "check.py", "    return end - D * plan.T, end", "    return end - 2 * D * plan.T, end - D * plan.T"),
    ("WF4-2: spacing_errors takes each output's first edge",
     "check.py", "        e.append(float(d[np.argmin(np.abs(d))]))", "        e.append(float(d[0]))"),
    ("WF4-3: the reset latency allowed is doubled",
     "check.py", '            if not E - rel <= ch["reset_latency_periods_max"] * T:',
     '            if not E - rel <= 2 * ch["reset_latency_periods_max"] * T:'),
    ("WF4-4: analyse_runt's shift four times larger",
     "check.py", '                    shift = (D if kind == "q" else 1) * s * T / 256.0', '                    shift = (D if kind == "q" else 1) * 4 * s * T / 256.0'),
    ("WF4-5: the two-lane tolerance a whole spacing",
     "check.py", '            tol_l = ch["lanes_tolerance_share_of_spacing"] * P / 8.0', "            tol_l = P / 8.0"),
    ("WF4-6: only the first edge of each lane compared",
     "check.py", "                    for x in src:", "                    for x in src[:1]:"),
    ("WF4-7: the last 1.5 lane periods skipped",
     "check.py", "                        if x + shift + P / 2.0 > t[-1] or x + shift - P / 2.0 < t[0]:",
     "                        if x + shift + 1.5 * P > t[-1] or x + shift - P / 2.0 < t[0]:"),
    ("WF4-8: runt_pulses of any shape taken",
     "check.py", '            "runt_pulses": lambda v: isinstance(v, int) and not isinstance(v, bool) and v >= 0,',
     '            "runt_pulses": lambda v: True,'),
    ("WF4-9: dividers other than [1, 2, 4] taken",
     "check.py", '    if sorted(lines["dividers"]) != [1, 2, 4]:', "    if False:"),
    ("WF4-10: band_ghz of zero or below taken",
     "check.py", "all(_num(x) and x > 0 for x in v) and v[0] < v[1]", "all(_num(x) for x in v) and v[0] < v[1]"),
    ("WF4-11: --lower takes infinity",
     "check.py", "        if not (math.isfinite(x) and x > lines[k]):", "        if not x > lines[k]:"),
    ("WF4-12: draw picks only from the lower half of each bin",
     "check.py", '    d["samples"] = [i * width + rng.randrange(width) for i in range(bins)]',
     '    d["samples"] = [i * width + rng.randrange(width // 2) for i in range(bins)]'),
    ("WF4-13: draw never picks the wrap (boundary 0)",
     "check.py", '    d["walk_boundary"] = rng.randrange(8)', '    d["walk_boundary"] = 1 + rng.randrange(7)'),
    ("WF4-14: 1a judges only half the walk",
     "check.py", "                for n in range(wf, len(codes) - 1):", "                for n in range(wf, wf + (len(codes) - 1 - wf) // 2):"),
    ("WF4-15: settling checked only where there are three edges",
     "check.py", "                    dd = wrap(ph[-1] - ph[-2], T)\n",
     "                    dd = wrap(ph[-1] - ph[-2], T) if len(ph) > 2 else 0.0\n"),
    ("WF4-16: 3b takes the mean alone",
     "check.py", "    return float(x.mean() + k * x.std(ddof=1))", "    return float(x.mean())"),
    ("F1: an output that stops is not looked for (the window's end)",
     "measure.py", "    if t_to - r[-1] > lim + period / 4.0:", "    if False:"),
    ("F1: an output that starts late in its window is not looked for",
     "measure.py", "    if r[0] - t_from > lim:", "    if False:"),
    ("F2: the two lanes compared one way only (a's edges to b's)",
     "check.py", "((xa, rises[tb][k], off, ta, tb), (xb, rises[ta][k], -off, tb, ta))", "((xa, rises[tb][k], off, ta, tb),)"),
    ("F2: the two lanes' counts of edges not compared",
     "check.py", "                    if nb != len(ja):", "                    if False:"),
    ("3b: an instance over the line passes when the statistic is within",
     "check.py", "    return within(stat, line) and not over, stat, over", "    return within(stat, line), stat, over"),
    ("D: the fastest-rate figures not held to the spacing line",
     "check.py", "        if not abs(ps - want) <= 0.005 + 1e-9:", "        if False:"),
    ("D: a choice's kind and range not looked at",
     "check.py", "        why = choice_fault(k, ch[k])", "        why = None"),
    ("D: turn_bins not held to divide 256",
     "check.py", '    if 256 % ch["turn_bins"]:', "    if False:"),
    ("D: the load's range not looked at",
     "check.py", '        return outside(v["value"])', "        return None"),
    ("D: read_lines hands back the targets themselves (--lower then changes them)",
     "check.py", "    return dict(lines)", "    return lines"),
    ("F: a transistor's values not held to what the gate takes (w=1e3, m=1000000 ...)",
     "deck.py", "            why = transistor_fault(kv)", "            why = None"),
    ("F: l not held to its bounds",
     "deck.py", '    if outside(kv["l"], LIMITS["l"]):', "    if False:"),
    ("F: ng and m not held to whole numbers 1 to 64",
     "deck.py", "        if k in x and not (LIMITS[k][0] <= x[k] <= LIMITS[k][1] and x[k] == int(x[k])):", "        if False:"),
    ("F: as, ad, ps, pd taken",
     "deck.py", 'TRANSISTOR_KEYS = ("w", "l", "ng", "m", "mm_ok")', 'TRANSISTOR_KEYS = ("w", "l", "ng", "m", "mm_ok", "as", "ad", "ps", "pd")'),
    ("F: the drawn width counted without m",
     "deck.py", '            subckts[cur]["width"] += value_of(kv["w"]) * m_ * 1e6', '            subckts[cur]["width"] += value_of(kv["w"]) * 1e6'),
    ("B: a process left in the generator's group is not looked for",
     "check.py", "                left = [x for x in group_members(p.pid) if x[0] != p.pid]", "                left = []"),
    ("B: a generator past its timeout is not a FAIL of 0a",
     "check.py", "            late = True", "            raise"),
    ("finiteness taken out: a judged figure that is NaN passes through",
     "check.py", "        ok = math.isfinite(float(x))", "        ok = True"),
    ("finiteness taken out: a vector holding NaN is read",
     "check.py", "        if not np.all(np.isfinite(x)):", "        if False:"),
    ("lines read whole taken out: a key the gate does not know is let through",
     "check.py", "        if k not in LINE_KEYS:\n", "        if False:\n"),
    ("choices read whole taken out: a missing choice is not named",
     "check.py", "        if k not in ch:\n            raise Stop(", "        if False:\n            raise Stop("),
    ("an unexpected error printed bare, not on a FAIL line",
     "check.py", '        say("FAIL", "the gate stopped on an error it does not expect: %s', '        out("the gate stopped on an error it does not expect: %s'),
    ("-B dropped from the generator's command",
     "check.py", '[sys.executable, "-I", "-B", gen,', '[sys.executable, "-I", gen,'),
    ("rule (b) taken out: the one place the gate prints does not escape",
     "check.py", '    return "".join(c if c.isprintable() else c.encode("unicode_escape").decode("ascii") for c in text)',
     '    return text'),
    ("rule (a) taken out: the generator is given the slower profile as it is on disk now",
     "check.py", '        f.write(prof_bytes)',
     '        f.write(open(os.path.join(ROOT, "profiles", "ihp-sg13g2.json"), "rb").read() if tag == "other" else prof_bytes)'),
    ("--lower's lines not marked: a line judged at a lower line prints as if at the pass line",
     "check.py", '    _STDOUT.write(shown(("LOWER " + str(text)) if LOWER and not bare else text)', '    _STDOUT.write(shown(text)'),
    ("--lower takes a tighter or equal value",
     "check.py", "        if not (math.isfinite(x) and x > lines[k]):", "        if not math.isfinite(x):"),
    # GF4R3: WF4b's W1 (A), W2 (B), its breaks that went through (C.1), W5, W6 (D), W7
    ("A.1: the gate's modules imported by name through sys.path (the tree first), not loaded from their files",
     "check.py", "for _name, _rel in LOAD_FROM:\n    load_file(_name, _rel)\n",
     "sys.path.insert(0, ROOT)\nsys.path.insert(0, HERE)\nimport deck, measure, wave, sim.kits, sim.phases, sim.spice, spec.profile  # noqa\n"),
    ("A.1: load_file reads a compiled file from __pycache__ when there is one",
     "check.py", "        with io.open(path, \"rb\") as f:\n            code = compile(f.read(), path, \"exec\")\n",
     "        import importlib.util as _u, marshal as _m\n        _c = _u.cache_from_source(path)\n"
     "        if os.path.isfile(_c):\n            code = _m.loads(open(_c, \"rb\").read()[16:])\n"
     "        else:\n            code = compile(open(path, \"rb\").read(), path, \"exec\")\n"),
    ("A.1: a gate started without -I goes on with the tree on its import path",
     "check.py", "    if _in_tree:\n", "    if False:\n"),
    # (GF4R3's first break here took out the imports of secrets, base64, binascii and hmac; no test failed, and none
    # could: numpy.random, imported at the head, imports all four itself. Replaced by the one below.)
    ("A.2: concurrent.futures.thread (queue, heapq) imported only when the pool is first used, after the generator",
     "check.py", "import concurrent.futures.thread        # noqa: E402,F401  (ThreadPoolExecutor: queue, heapq, ...)\n", ""),
    ("A.2: foreign_modules sees nothing",
     "check.py", "        found.append((str(name), str(f)))", "        pass"),
    ("A.2: no check before the generator starts",
     "check.py", "    bad = self_check(\"before the parcel's generator runs\")", "    bad = []"),
    ("A.2: no check before the last line",
     "check.py", "    for x in self_check(\"before the last line\"):", "    for x in []:"),
    ("A.6: a process that left the group by setpgid is not looked for (the session is not)",
     "check.py", "            if int(fields[2]) == pgid or int(fields[3]) == pgid:", "            if int(fields[2]) == pgid:"),
    ("B: 0b compares the sizes as texts (2u and 2.0u differ)",
     "check.py", "            own[cur][(c[3].lower(), grid_steps(kv[\"w\"], grid_pm), grid_steps(kv[\"l\"], grid_pm),\n",
     "            own[cur][(c[3].lower(), kv[\"w\"], kv[\"l\"],\n"),
    ("S5: analyse_reset does not look at o, or q at D=1, after the release",
     "check.py", "            for kind in ((\"o\", \"q\") if D == 1 else (\"o\",)):", "            for kind in ():"),
    ("G1: the generator's standard input is not /dev/null",
     "check.py", "                             stdin=subprocess.DEVNULL, stdout=log,", "                             stdout=log,"),
    ("G3: a generator that exits 1 is accepted",
     "check.py", "    if p.returncode != 0:\n        raise deck.Refused(\"the generator exited", "    if False:\n        raise deck.Refused(\"the generator exited"),
    ("G5: the generator's output goes to the gate's own stream",
     "check.py", "                             stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, **kw)",
     "                             stdin=subprocess.DEVNULL, **kw)"),
    ("J1: judge_spread does not hold the first instance to the line",
     "check.py", "    over = [v for v in vals if not within(v, line)]", "    over = [v for v in vals[1:] if not within(v, line)]"),
    ("J2: the verdict's 3b judges only the first two instances",
     "check.py", "judge_spread(vals, line_d, ch[\"mismatch_sigmas\"])[0]", "judge_spread(vals[:2], line_d, ch[\"mismatch_sigmas\"])[0]"),
    ("D2: a subcircuit named like a kit model that is not a taken model is accepted",
     "deck.py", "        if model not in models and model.startswith(\"sg13\"):", "        if False:"),
    ("R2: equal levels taken",
     "check.py", "all(_is_num(x) for x in v) and v[0] < v[1] < v[2]):", "all(_is_num(x) for x in v) and v[0] <= v[1] <= v[2]):"),
    ("R4: mismatch_sigmas' range opened to [1, 6]",
     "check.py", "    \"mismatch_sigmas\": (\"num\", \"[3\", \"6]\",", "    \"mismatch_sigmas\": (\"num\", \"[1\", \"6]\","),
    ("R5: interval_tolerance_share's range opened to (0, 1)",
     "check.py", "    \"interval_tolerance_share\": (\"num\", \"(0\", \"0.125)\",", "    \"interval_tolerance_share\": (\"num\", \"(0\", \"1)\","),
    ("W5: w bounded in all, not per finger",
     "deck.py", "    lo, hi = (decimal.Decimal(repr(b)) * fingers for b in bounds)",
     "    lo, hi = decimal.Decimal(repr(bounds[0])) * fingers, decimal.Decimal(repr(bounds[1]))"),
    ("D: no rules between two choices",
     "check.py", "    for a, b, ok, why in PAIR_RULES:\n        if not ok(ch[a], ch[b]):", "    for a, b, ok, why in PAIR_RULES:\n        if False:"),
    ("D: the strobe may stay high after the code changes",
     "check.py", "lambda s, h: s <= h,", "lambda s, h: True,"),
    ("D: the turn's reset may be released inside its run",
     "check.py", '("turn_release_periods", "turn_lead_in_periods", lambda r, l: r + 1 <= l,',
     '("turn_release_periods", "turn_lead_in_periods", lambda r, l: True,'),
    ("A.5: a simulator on PATH whose place the user can change is taken (the writability pass skipped)",
     "check.py", "    for what, p in places:\n        if os.access(p, os.W_OK):", "    for what, p in places:\n        if False:"),
    # GF4R4: brief A (WF4c's F2)
    ("A.1: a start that is not isolated goes on",
     "check.py", 'if __name__ == "__main__" and sys.flags.isolated != 1:', "if False:"),
    # GF4R4: brief B (WF4c's F1 of its copy, B6, B7), each half of the simulator's place
    ("B.1: the simulator file itself is not asked",
     "check.py", "    for what, p in places:\n        if os.access(p, os.W_OK):",
     "    for what, p in places:\n        if not what.startswith(\"the file\") and os.access(p, os.W_OK):"),
    ("B.1: the directory holding the simulator is not asked",
     "check.py", "    for what, p in places:\n        if os.access(p, os.W_OK):",
     "    for what, p in places:\n        if not what.startswith(\"the directory holding\") and os.access(p, os.W_OK):"),
    ("B.1: no directory above the simulator's is asked",
     "check.py", "            up = os.path.dirname(d)\n            if up == d:\n                break",
     "            up = os.path.dirname(d)\n            if True:\n                break"),
    ("B.1: links are not resolved (the simulator's place as found only)",
     "check.py", "    exe = os.path.abspath(exe)\n    real = os.path.realpath(exe)\n", "    exe = os.path.abspath(exe)\n    real = exe\n"),
    # GF4R5: the gate no longer narrows PATH; sim/spice.py (the lead's, read here from the copy) holds the file
    ("B.2: the simulator is looked for on the PATH of the moment it is started",
     "../../../sim/spice.py", "    real, entries, at = SIMULATOR\n", "    real, entries, at = find(NAME, environ.get(\"PATH\", \"\"))\n"),
    # GF4R4: brief C (WF4c's F4)
    ("C (WF4c's B1): _read_as_a_directory returns False",
     "check.py", "    return finder is None or isinstance(finder, (importlib.machinery.FileFinder, zipimport.zipimporter))",
     "    return False"),
    ("C: a relative entry the zip importer claims passes",
     "check.py", "    return finder is None or isinstance(finder, (importlib.machinery.FileFinder, zipimport.zipimporter))",
     "    return finder is None or isinstance(finder, importlib.machinery.FileFinder)"),
    ("C (WF4c's B2): no real-path test of path entries",
     "check.py", "        elif _within(os.path.realpath(p), os.path.realpath(root)) or _within(os.path.normpath(p), os.path.normpath(root)):",
     "        elif _within(os.path.normpath(p), os.path.normpath(root)):"),
    ("C (WF4c's B4): _within as a bare prefix",
     "check.py", "    return path == top or path.startswith(top.rstrip(os.sep) + os.sep)", "    return path.startswith(top)"),
    ("C (WF4c's B5): late_modules returns nothing",
     "check.py", "    return sorted(n for n in sys.modules if n not in EARLY)", "    return []"),
    ("C (WF4c's B10): processes outside the group named but not killed",
     "check.py", "                        os.kill(pid_, signal.SIGKILL)", "                        pass"),
    ("C (WF4c's B18): run_named writes a failed test as ok",
     "tests/run_named.py", '            put(path, "FAIL", test.id())', '            put(path, "ok", test.id())'),
    ("C: run_named writes an erring test as ok",
     "tests/run_named.py", '            put(path, "ERROR", getattr(test, "id", lambda: str(test))())',
     '            put(path, "ok", getattr(test, "id", lambda: str(test))())'),
    ("C: a namespace package is not judged by the places it searches",
     "check.py", "            for w in where:\n", "            for w in []:\n"),
    # GF4R4: brief D (WF4c's F5)
    ("D.2: a changed model is not a change",
     "check.py", "            own[cur][(c[3].lower(), grid_steps(", "            own[cur][(\"\", grid_steps("),
    ("D.3: a subcircuit is refused as named like a kit model only when it begins sg13_",
     "deck.py", '                if name in models or name.startswith("sg13"):', '                if name in models or name.startswith("sg13_"):'),
    # GF4R4: brief E (WF4c's F6), each new rule
    ("E: code_setup_share and code_hold_share may fill the period",
     "check.py", '("code_setup_share", "code_hold_share", lambda s, h: s + h < 1,', '("code_setup_share", "code_hold_share", lambda s, h: True,'),
    ("E: --long's reset may be released before its quiet look",
     "check.py", '("reset_quiet_after_assert_periods", "reset_hold_periods", lambda q, h: q + 1 <= h,',
     '("reset_quiet_after_assert_periods", "reset_hold_periods", lambda q, h: True,'),
    ("E: --long's runt runs may be released after their first code",
     "check.py", '("release_offset_periods", "runt_lead_in_periods", lambda r, l: r + 1 <= l,',
     '("release_offset_periods", "runt_lead_in_periods", lambda r, l: True,'),
    ("E: --long's spacing runs may be released after their first code",
     "check.py", '("release_offset_periods", "spacing_lead_in_periods", lambda r, l: r + 1 <= l,',
     '("release_offset_periods", "spacing_lead_in_periods", lambda r, l: True,'),
    ("E: --long's reset run may end before q0 may rise",
     "check.py", '("reset_latency_periods_max", "reset_run_periods", lambda m, r: m + 1 <= r,',
     '("reset_latency_periods_max", "reset_run_periods", lambda m, r: True,'),
    ("E: --long's walks may make their first update before first_update_periods",
     "check.py", '("first_update_periods", "lead_in_periods", lambda f, l: f <= l,', '("first_update_periods", "lead_in_periods", lambda f, l: True,'),
    ("E: --long's runt runs may make their first update before first_update_periods",
     "check.py", '("first_update_periods", "runt_lead_in_periods", lambda f, l: f <= l,',
     '("first_update_periods", "runt_lead_in_periods", lambda f, l: True,'),
    ("E: --long's spacing runs may make their first update before first_update_periods",
     "check.py", '("first_update_periods", "spacing_lead_in_periods", lambda f, l: f <= l,',
     '("first_update_periods", "spacing_lead_in_periods", lambda f, l: True,'),
    ("E: the rule of three choices of the code bus is not asked",
     "check.py", "        if not ok(*[ch[k] for k in keys]):", "        if False:"),
    # GF4R5: 0b by value over the circuit (WF4d's finding 4)
    ("0b: w and l compared as floats (0.5u and 500n differ)",
     "check.py", "            own[cur][(c[3].lower(), grid_steps(kv[\"w\"], grid_pm), grid_steps(kv[\"l\"], grid_pm),\n",
     "            own[cur][(c[3].lower(), deck.value_of(kv[\"w\"]), deck.value_of(kv[\"l\"]),\n"),
    ("0b: no grid, every digit of a size counts",
     "check.py", "    return int((metres * 10 ** 12 / decimal.Decimal(repr(grid_pm))).to_integral_value(decimal.ROUND_HALF_EVEN))",
     "    return metres * 10 ** 12 / decimal.Decimal(repr(grid_pm))"),
    ("0b: l not looked at",
     "check.py", "grid_steps(kv[\"w\"], grid_pm), grid_steps(kv[\"l\"], grid_pm),", "grid_steps(kv[\"w\"], grid_pm), 0,"),
    ("0b: ng not looked at",
     "check.py", "                      int(deck.value_of(kv.get(\"ng\", \"1\"))), int(deck.value_of(kv.get(\"m\", \"1\"))))] += 1",
     "                      1, int(deck.value_of(kv.get(\"m\", \"1\"))))] += 1"),
    ("0b: m not looked at",
     "check.py", "                      int(deck.value_of(kv.get(\"ng\", \"1\"))), int(deck.value_of(kv.get(\"m\", \"1\"))))] += 1",
     "                      int(deck.value_of(kv.get(\"ng\", \"1\"))), 1)] += 1"),
    ("0b: the first transistor of the netlist not looked at (WF4d's Z1)",
     "check.py", "    whole = {}\n\n    def opened(name):",
     "    for size in own[deck.SUBCKT]:\n        own[deck.SUBCKT][size] -= 1\n        break\n    whole = {}\n\n    def opened(name):"),
    ("0b: only what the first netlist has and the second has not is counted",
     "check.py", "    return max(sum((s1 - s2).values()), sum((s2 - s1).values()))", "    return sum((s1 - s2).values())"),
    ("0b: only what the second netlist has and the first has not is counted",
     "check.py", "    return max(sum((s1 - s2).values()), sum((s2 - s1).values()))", "    return sum((s2 - s1).values())"),
    ("0b: a subcircuit counts once however often it is used",
     "check.py", "                        bag[size] += n * times", "                        bag[size] += n"),
    ("0b: a subcircuit nothing uses is counted",
     "check.py", "    return opened(deck.SUBCKT)", "    return sum((opened(x) for x in own), collections.Counter())"),
    ("0b: the slower profile's chain delay is left as it was",
     "check.py", '    for table in ("gate_delay_ps", "chain_delay_ps"):', '    for table in ("gate_delay_ps",):'),
    ("0b: only the slow corner's figures are made longer",
     "check.py", "        for q in d.get(table, {}).values():", "        for q in [d.get(table, {}).get(\"slow\", {\"range\": []})]:"),
    ("0b: the slower profile is the profile itself",
     "check.py", '                q["value"] = q["value"] * factor', '                q["value"] = q["value"] * 1'),
    # GF4R5: the lanes in three runs, several at once
    ("the three lanes runs on one mismatch seed",
     "check.py", 'dict(zip((1, 2, 4), rng.sample(range(1, 1 << 30), 3)))', 'dict.fromkeys((1, 2, 4), rng.randrange(1, 1 << 30))'),
    ("no lanes run at D=4",
     "check.py", "        for D in (1, 2, 4):\n            lanes_runs[D] = lanes_plan(f, A, decl, d, D)",
     "        for D in (1, 2):\n            lanes_runs[D] = lanes_plan(f, A, decl, d, D)"),
    ("3b at D=1 takes o from the D=1 run's instances alone",
     "check.py", 'sets.append((1, "o", [(p_, t_) for p_ in good for t_, _, _ in p_.instances]))',
     'sets.append((1, "o", [(p_, t_) for p_ in good[:1] for t_, _, _ in p_.instances]))'),
    ("3b judged in a part run that did not ask for it",
     "check.py", '        for D, kind, members in sets if want("3b") else []:', "        for D, kind, members in sets:"),
    ("4a under mismatch with no divided lane run is not looked for",
     "check.py", "            elif not lat:\n", "            elif False:\n"),
    ("the runs printed in the order they were started",
     "check.py", "    for fu in futs:\n        fu.result()\n    for p in plans:\n", "    for p in [fu.result() for fu in futs]:\n"),
    ("the count of runs at a time printed again",
     "check.py", '        out("gate F4: the rotator and the dividers (mode: %s)" % mode)',
     '        out("gate F4: the rotator and the dividers (mode: %s; %d simulator run(s) at a time)" % (mode, jobs))'),
    ("--jobs taken out of its range",
     "check.py", '    why = choice_fault("parallel_runs", jobs)\n', "    why = None\n"),
    ("a q at D=1 held low in reset and started in time fails 4a",
     "check.py", "                            since = qk[0]\n", "                            since = rel\n"),
    ("a q at D=1 may start however late after the release",
     "check.py", "len(q0) and len(qk) and q0[0] - rel <= ch[\"reset_latency_periods_max\"] * T", "len(q0) and len(qk) and True"),
    ("a q at D=1 may start however long after q0",
     "check.py", "abs(qk[0] - q0[0]) <= ch[\"reset_all_up_by_lane_periods\"] * T):", "True):"),
    ("the turn's first code comes before a q at D=1 held low in reset must have started",
     "authority.json", '  "turn_lead_in_periods": 7,', '  "turn_lead_in_periods": 4,'),
    # GF4R5: the ideal elements and the control that must pass
    ("the ideal elements offered to any work",
     "check.py", "    if a.ideal_standin and not _within(", "    if False and not _within("),
    ("the passing line at a lower line for any work",
     "check.py", 'and os.path.realpath(os.path.join(ROOT, a.work)) == os.path.realpath(os.path.join(STUBS, "ideal_standin.py")))',
     "and True)"),
    ("the passing line at a lower line for a part run",
     "check.py", "a.ideal_standin and not a.only and not a.long", "a.ideal_standin and not a.long"),
    ("the passing line at a lower line for --long",
     "check.py", "a.ideal_standin and not a.only and not a.long", "a.ideal_standin and not a.only"),
    ("the passing line at a lower line on another profile",
     "check.py", "and not a.long and not a.profile", "and not a.long"),
    ("the passing line at a lower line without --ideal-standin",
     "check.py", "    return bool(a.lower and a.ideal_standin and", "    return bool(a.lower and"),
    ("the control that must pass prints the passing line though a check failed",
     "check.py", '        good = not COUNTS["FAIL"] and COUNTS["PASS"] > 0\n', '        good = COUNTS["PASS"] > 0\n'),
    ("the control that must pass prints the passing line though no check passed",
     "check.py", '        good = not COUNTS["FAIL"] and COUNTS["PASS"] > 0\n', '        good = not COUNTS["FAIL"]\n'),
    ("rule (c) taken out: the gate's process is left dumpable (caught on Linux only)",
     "check.py", '    if libc.prctl(4, 0, 0, 0, 0) != 0:', '    if False:'),
    # GF4R5, 2026-12-21: the stand-in's warning
    ("the stand-in's warning: not printed before the first line",
     "check.py", "    if STANDIN and not WARNED:\n        warn()\n    _STDOUT", "    if False:\n        warn()\n    _STDOUT"),
    ("the stand-in's warning: not printed first where the last line is the only one",
     "check.py", "        if not WARNED:\n            warn()\n", ""),
    ("the stand-in's warning: not above the last line of the control that must pass",
     "check.py", '        last("GATE F4: PASSED" if good else', '        out("GATE F4: PASSED" if good else'),
    ("the stand-in's warning: not above the last line of another run at a looser line",
     "check.py", '        last("(at LOWER lines', '        out("(at LOWER lines'),
    ("the stand-in's warning: not above the last line of a part run that fails",
     "check.py", '            last("GATE F4: NOT PASSED")\n            return 1\n        last(',
     '            out("GATE F4: NOT PASSED")\n            return 1\n        last('),
    ("the stand-in's warning: not above the last line of a part run",
     "check.py", '        last("(the long run: no verdict of its own)"', '        out("(the long run: no verdict of its own)"'),
    ("the stand-in's warning: not above the last line of a whole run that fails",
     "check.py", '        last("GATE F4: NOT PASSED")\n        return 1\n    last(', '        out("GATE F4: NOT PASSED")\n        return 1\n    last('),
    ("the stand-in's warning: not above the passing line of a whole run",
     "check.py", '    last("GATE F4: PASSED")\n', '    out("GATE F4: PASSED")\n'),
    ("the stand-in's warning: not above the last line after an error the gate does not expect",
     "check.py", 'stopped.txt)" % text)\n        last(', 'stopped.txt)" % text)\n        out('),
    ("the stand-in's warning: not above the last line of a gate stopped with a text",
     "check.py", '            last("the gate stopped: ', '            out("the gate stopped: '),
    ("the stand-in's warning: no last line and no block where argparse refuses the command",
     "check.py", "        if STANDIN and exc.code:", "        if False:"),
    ("the stand-in's warning: printed in every run",
     "check.py", "    STANDIN[:] = [True] if standin_given(argv) else []", "    STANDIN[:] = [True]"),
    ("the stand-in's warning: the option shortened, as argparse takes it, is not seen",
     "check.py", '    return any(len(w) > 2 and "--ideal-standin".startswith(w) for w in words)',
     '    return "--ideal-standin" in argv'),
    ("the stand-in's warning: its words in a parcel's work come out whole",
     "check.py", ".replace(MARKER, MARKER_BROKEN) + ", " + "),
    ("the stand-in's warning: the looser line told as the pass line",
     "check.py", "% (k, LOOSER[k][1], LOOSER[k][0]))", "% (k, LOOSER[k][1], LOOSER[k][1]))"),
    ("the stand-in's warning: a line replaced twice is told against the first replacement",
     "check.py", "LOOSER[k] = (LOOSER[k][0] if k in LOOSER else lines[k], x)", "LOOSER[k] = (lines[k], x)"),
    ("the stand-in's warning: the pass line of the block is the looser line",
     "check.py", "    at_pass = dict(lines, **{k: v[0] for k, v in LOOSER.items()})", "    at_pass = dict(lines)"),
    ("the stand-in's warning: 1c is always said to pass at the pass line",
     "check.py", "keep(ok, lambda: within(worst, pass_inl),", "keep(ok, lambda: True,"),
    ("the stand-in's warning: 3a at D=1 is always said to pass at the pass line",
     "check.py", "keep(ok, lambda: within(worst, pass1),", "keep(ok, lambda: True,"),
    ("the stand-in's warning: 3a at D=2 and 4 is always said to pass at the pass line",
     "check.py", "keep(ok, lambda: within(got[0], pass_d),", "keep(ok, lambda: True,"),
    ("the stand-in's warning: 3b is always said to pass at the pass line",
     "check.py", 'keep(ok, lambda: judge_spread(vals, pass_d, ch["mismatch_sigmas"])[0],', "keep(ok, lambda: True,"),
    ("the stand-in's warning: a result that failed at the looser line is told as one that passed",
     "check.py", "    if LOWER and ok:\n", "    if LOWER:\n"),
    ("the stand-in's warning: the results that pass at the pass line are listed as those that would fail",
     "check.py", "        over = [x for x in JUDGED if not x[0]]", "        over = [x for x in JUDGED if x[0]]"),
    ("the stand-in's warning: the first block speaks of the last line",
     "check.py", "    if above_the_last_line and PASS_CONTROL:", "    if PASS_CONTROL:"),
    ("the stand-in's warning: every run speaks as the control that must pass",
     "check.py", "    if above_the_last_line and PASS_CONTROL:", "    if above_the_last_line:"),
    ("the stand-in's warning: the passing line is not said to be no verdict",
     "check.py", '        told.append("the last line, below, only tells gates/run whether this gate can end on its passing line. It is no "\n'
     '                    "verdict on any circuit.")\n', ""),
    ("the stand-in's warning: it does not say that the run shows nothing",
     "check.py", '    told.append("this run shows nothing about any circuit.")\n', ""),
    ("a namespace package is judged by the first place it searches alone",
     "check.py", "            for w in where:\n", "            for w in where[:1]:\n"),
    # GF4R5, the round of mends after its verifier
    ("4a: an edge missing or extra between a divided lane clock's first and last is not looked for",
     "check.py", "                for x in (steady_intervals(rises[tag][k], P, tol_i, rel, end)\n                          + measure",
     "                for x in ([]\n                          + measure"),
    ("4a: an edge missing or extra on an o, or a q at D=1, is not looked for between the window's ends",
     "check.py", "in steady_intervals(r_, T, tol_i, since, end) + measure.stops(", "in measure.stops("),
    ("4a: the distances after a release held to half a spacing in place of 0.02 T",
     "check.py", "            for te, d in measure.interval_faults(r, P, 0.0, tol, t_from, t_to)]",
     "            for te, d in measure.interval_faults(r, P, 0.0, P / 16.0, t_from, t_to)]"),
    ("4a: an o may start late after the release",
     "check.py", "                    since = rel\n                    if kind == \"q\":\n",
     "                    since = rel\n                    if kind == \"o\" and len(measure.edge_in(r_, rel, end)):\n"
     "                        since = measure.edge_in(r_, rel, end)[0]\n                    if kind == \"q\":\n"),
    ("4a: a q0 at D=1 may start a period past the latency",
     "check.py", "len(q0) and len(qk) and q0[0] - rel <= ch[\"reset_latency_periods_max\"] * T",
     "len(q0) and len(qk) and q0[0] - rel <= (ch[\"reset_latency_periods_max\"] + 1) * T"),
    ("4a under mismatch judged from the last lanes run alone",
     "check.py", "            faults, lat, lanes = faults + got[0], lat + got[1], lanes + got[2]",
     "            faults, lat, lanes = got[0], lat + got[1], lanes + got[2]"),
    ("4a: a lane clock that rises while reset is held is not looked for",
     "check.py", "            if any(len(measure.edge_in(rises[tag][k], quiet0, rel)) for k in range(8)):", "            if False:"),
    ("4a: a q0 that never rises is no fault",
     "check.py", "                faults.append(\"release %d (%s, D=%d): q0 never rose after the release\" % (i, tag, D))\n", ""),
    ("4a: a lane clock that rises before q0 is no fault",
     "check.py", "            if first_any < E:", "            if False:"),
    ("3a: a lane clock with no edge in its window is no fault",
     "check.py", '                    say("FAIL", "3a  %s, D=%d: a lane clock had no edge', '                    say("report", "3a  %s, D=%d: a lane clock had no edge'),
    ("a turn or a steps run that gave nothing is no fault",
     "check.py", "    for p in plans:\n        if p.error:\n", "    for p in plans:\n        if p.error and p.mismatch:\n"),
    ("--long: the reset's two codes asked for by number",
     "check.py", 'p.codes["a"], p.codes["b"]))', "p.codes[0], p.codes[1]))"),
    ("1b: an output compared at no code passes",
     "check.py", "            elif not all(compared.values()):", "            elif False:"),
    ("1b: every pair is said to have been compared",
     "check.py", "sum(compared.values()), len(compared) * len(codes), len(codes),", "len(compared) * len(codes), len(compared) * len(codes), len(codes),"),
    ("0b: the count is of the first circuit's transistors",
     "check.py", "(g2, g1, changed, max(n1, n2), more))", "(g2, g1, changed, n1, more))"),
    ("0b: the count is of the second circuit's transistors",
     "check.py", "(g2, g1, changed, max(n1, n2), more))", "(g2, g1, changed, n2, more))"),
    ("0b: the grid is a picometre whatever is asked",
     "check.py", "    return int((metres * 10 ** 12 / decimal.Decimal(repr(grid_pm)))", "    return int((metres * 10 ** 12 / decimal.Decimal(1))"),
    ("0b: the grid of the choices is not the one taken",
     "check.py", 'sizes_of(cards, ch["size_grid_pm"]), sizes_of(cards2, ch["size_grid_pm"])', "sizes_of(cards, 1.0), sizes_of(cards2, 1.0)"),
    ("0d: a kit file that changed is no fault",
     "check.py", "        if changed:\n            say(\"FAIL\", \"0d", "        if False:\n            say(\"FAIL\", \"0d"),
    ("the passing line at a lower line for any work of the stand-in's name",
     "check.py", 'and os.path.realpath(os.path.join(ROOT, a.work)) == os.path.realpath(os.path.join(STUBS, "ideal_standin.py")))',
     'and os.path.basename(a.work) == "ideal_standin.py")'),
    ("the ideal elements offered to a link in stubs/ to a file outside",
     "check.py", "not _within(os.path.realpath(os.path.join(ROOT, a.work)), os.path.realpath(STUBS))", "not _within(os.path.abspath(os.path.join(ROOT, a.work)), STUBS)"),
    ("the stand-in's warning: a word that begins with an equals sign is taken for the option",
     "check.py", '    return any(len(w) > 2 and "--ideal-standin".startswith(w) for w in words)',
     '    return any(len(x) > 2 and "--ideal-standin".startswith(w) for x, w in zip(argv, words))'),
    ("a finger's width compared as a float",
     "deck.py", '    if outside(kv["w"], LIMITS["w_per_finger"], ng):',
     '    if not LIMITS["w_per_finger"][0] <= x["w"] / ng <= LIMITS["w_per_finger"][1]:'),
    ("the declaration's table: a load of zero or below is taken",
     "deck.py", '    if not d["load_ff"] > 0:', "    if False:"),
    ("the netlist's table: a transistor of three or five nodes is taken",
     "deck.py", "            if len(nodes) != 4:", "            if False:"),
    ("the gate's own choices: a bit order that leaves a bit out is taken",
     "deck.py", "    if sorted(ORDER) != list(range(8)):", "    if False:"),
    # GF4R5, the second round of mends
    ("the steps and lanes runs released whatever settle the cell declares",
     "check.py", '    return max(hold, int(math.ceil(ch["first_update_periods"] + decl["settle_periods"])))', "    return hold"),
    ("--long's first release whatever settle the cell declares",
     "check.py", "(settled_by(decl, ch, hold_hi) if p == 0 else hold_hi)", "hold_hi"),
    ("the settle counted from time zero, not from the update that repeats the first code",
     "check.py", '    return max(hold, int(math.ceil(ch["first_update_periods"] + decl["settle_periods"])))',
     '    return max(hold, int(math.ceil(decl["settle_periods"])))'),
    # GF4R5, the third round of mends
    ("the steps run's window opened runt_pause_periods after the jump whatever settle the cell declares",
     "check.py", 't += after_jump(decl, pause) * T + d["steps_strobe"] * T / M', 't += pause * T + d["steps_strobe"] * T / M'),
    ("--long's runt runs' windows opened runt_pause_periods after the jump whatever settle the cell declares",
     "check.py", "    wait = after_jump(decl, pause)", "    wait = pause"),
    ("no window waits for the declared settle after a jump",
     "check.py", '    return max(pause, int(math.ceil(decl["settle_periods"])))', "    return pause"),
    ("--long's spacing runs held each code spacing_hold_periods whatever settle the cell declares",
     "check.py", '    hold = ch["spacing_hold_periods"] + int(math.ceil(decl["settle_periods"]))',
     '    hold = ch["spacing_hold_periods"]'),
]


def copy_tree(base):
    """Everything the tests read: the gate's directory whole, spec/, sim/, profiles/ and env/kits.json, at the same
    places under base."""
    shutil.copytree(GATE, os.path.join(base, REL), ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    for d in ("spec", "sim", "profiles"):
        shutil.copytree(os.path.join(ROOT, d), os.path.join(base, d), ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    os.makedirs(os.path.join(base, "env"))
    shutil.copy(os.path.join(ROOT, "env", "kits.json"), os.path.join(base, "env", "kits.json"))
    return os.path.join(base, REL)


def run_tests(gate_copy):
    """Returns (passed, failed, errored, summary, rc, count): ids ('module.Class.test') that passed; (id, subTest
    parameters) that failed by assertion; (id, parameters) that erred; a summary; the exit code; the tests found.
    Each result is read from the file tests/run_named.py writes, not from the tests' output (GF4R3, WF4b's W4)."""
    res = os.path.join(os.path.dirname(gate_copy), "results.txt")
    if os.path.exists(res):
        os.remove(res)
    # its own run_named.py, of the unbroken tree (GF4R4): a break of the copy's run_named.py cannot change what the
    # harness reads; the copy's is held by test_rule.py's RunNamed
    p = subprocess.run([sys.executable, "-I", "-B", os.path.join(HERE, "run_named.py"), res,
                        os.path.join(gate_copy, "tests"), gate_copy],
                       cwd=os.path.dirname(os.path.dirname(os.path.dirname(gate_copy))),
                       stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    passed, failed, errored, count = set(), [], [], 0
    if os.path.exists(res):
        with open(res, encoding="utf-8") as f:
            for line in f.read().splitlines():
                x = line.split("\t")
                if x[0] == "count":
                    count = int(x[1])
                elif x[0] == "ok":
                    passed.add(x[1])
                elif x[0] in ("FAIL", "ERROR"):
                    (failed if x[0] == "FAIL" else errored).append((x[1], x[2] if len(x) > 2 else ""))
    summary = "%d found, %d passed, %d failures, %d errors, exit %d" % (count, len(passed), len(failed), len(errored),
                                                                      p.returncode)
    return passed, failed, errored, summary, p.returncode, count


def main(argv):
    only = None
    if argv[:1] == ["--only"]:
        only = set(int(x) for x in argv[1].split(","))
    tmp = tempfile.mkdtemp()
    try:
        runs = []
        for i in range(2):
            gate = copy_tree(os.path.join(tmp, "base%d" % i))
            runs.append(run_tests(gate))
        (p0, f0, e0, s0, rc0, n0), (p1, f1, e1, s1, rc1, n1) = runs
        print("baseline (the unbroken copy, run twice): %d of %d tests passed, %d failed, %d erred (%s; %s)"
              % (len(p0), n0, len(f0), len(e0), s0, s1))
        if f0 or e0 or rc0 != 0 or f1 or e1 or rc1 != 0 or len(p0) != n0:
            print("BASELINE NOT CLEAN: the tests do not all pass on the unbroken copy (%s; %s), so no break can mean "
                  "anything" % (", ".join(n for n, _ in f0 + e0 + f1 + e1)[:500], s1))
            return 2
        if p0 != p1:
            print("BASELINE NOT STEADY: the two runs of the unbroken copy name different tests: %s"
                  % ", ".join(sorted(p0 ^ p1))[:500])
            return 2
        if not p0:
            print("BASELINE EMPTY: no test ran")
            return 2
        by_assert, by_error, missed, applied, chosen = 0, 0, 0, 0, 0
        for i, (what, fname, old, new) in enumerate(BREAKS, 1):
            if only is not None and i not in only:
                continue
            chosen += 1
            gate = copy_tree(os.path.join(tmp, "b%d" % i))
            path = os.path.join(gate, fname)
            with open(path, encoding="utf-8", newline="") as f:
                text = f.read()
            if text.count(old) != 1:
                print("break %2d, %s: NOT APPLIED (its text is found %d times in %s)" % (i, what, text.count(old), fname))
                continue
            applied += 1
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(text.replace(old, new))
            passed, failed, errored, summary, rc, n = run_tests(gate)
            caught = sorted(set("%s%s" % (t, (" (%s)" % sub) if sub else "") for t, sub in failed if t in p0))
            vanished = sorted(p0 - passed - set(t for t, _ in failed) - set(t for t, _ in errored))
            if caught:
                by_assert += 1
                print("break %2d, %s: CAUGHT by %s%s" % (i, what, ", ".join(caught[:3]),
                                                       " and %d more" % (len(caught) - 3) if len(caught) > 3 else ""))
            elif errored or vanished:
                by_error += 1
                print("break %2d, %s: NOT CAUGHT BY AN ASSERTION, only by an error or a vanished name (erred: %s; "
                      "vanished: %s; %s)" % (i, what, ", ".join(t for t, _ in errored[:3]) or "none",
                                             ", ".join(vanished[:3]) or "none", summary))
            else:
                missed += 1
                print("break %2d, %s: NOT CAUGHT (no test failed; %s)" % (i, what, summary))
        print("%d of %d breaks caught by an assertion, %d only by an error or a vanished name, %d missed (%d applied); "
              "baseline %d of %d tests passing twice" % (by_assert, chosen, by_error, missed, applied, len(p0), n0))
        return 0 if by_assert == applied == chosen else 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
