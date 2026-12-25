"""Deliberate breaks of gate F3, each applied to check.py in a copy of the tree; the gate's tests must catch each.

    python3 -I -B cells/txstage/gate/tests/breaks.py [--list] [NAME-START ...]   (from the root, in the image; needs numpy)

With NAME-START words, only the breaks whose names start with one of them are applied (the baseline is run whole).

The rules it keeps (brief-gates-common.md, added 2026-12-10):
  1. The unbroken copy is run first, twice; unless every test passes both times, with the same test names, the run stops
     with a named failure. The baseline line is printed and is quoted with the count.
  2. The copy holds everything the tests read: the gate's directory whole (stubs, controls, authority.json), spec/, sim/
     and profiles/; the tests run in the copy, from its root, as gates/run runs them.
  3. A break is caught only when a test that passed on the unbroken copy FAILs by its own assertion on the broken one;
     the test is named. A test that only errs (ERROR), a run that times out (1800 s) and a test that passed and no
     longer runs are counted apart, as error only, and are not a catch (GF3R3, after WF3b's finding 16); nor is an exit
     code that is not zero. The last line gives the three counts. What this does not tell apart (WF3c's finding 5): a break
     that makes the gate itself stop on an error is a catch when a test's assertion reads the gate's output and FAILs on it;
     read the named test before a catch is said to show that a rule is held.
  4. A break whose text is not found exactly once is NOT APPLIED, and the run ends in failure.
  5. The tests hold one line of the gate each, or one subTest each (unittest names the subTest that fails).
  6. Nothing the tests print is read. RUNNER runs them and writes unittest's own result to a file of its own: each
     test's name and outcome (ok, FAIL, ERROR, skipped), each failure as FAIL (an assertion's, failureException) or
     ERROR (any other) with its subTest, and the number run. The baseline's names, counts and passes, and under a
     break each catch, error and vanished test, come from that file alone; the printed text is only shown (the last 40
     lines of a baseline that fails). GF3R5's mends: a warning printed between a test's name and its outcome hid the
     test, and the baseline stopped; mends 2: a line a test printed in unittest's form ("FAIL: test (...)") counted as
     a failure, and under a break would have counted as a catch.
The real check.py is never written. Prints one line per break, then the baseline line again and the three counts.
"""
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
GATE = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(GATE)))
REL_GATE = os.path.relpath(GATE, ROOT)
COPIED = (REL_GATE, "spec", "sim", "profiles")

BREAKS = [
    # the lines and authority.json, read whole (GF3R's, kept where the code is)
    ("an unknown key in pass_lines.F3 let through",
     'bad.append("%s is a key this gate does not know" % key)', 'pass'),
    ("an absent key in pass_lines.F3 let through",
     'bad.append("%s is absent" % key)', 'pass'),
    ("a number that is not finite taken as a number",
     "return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)",
     "return isinstance(v, (int, float)) and not isinstance(v, bool)"),
    ("the finiteness test of judged figures made a no-op",
     "if all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) for v in values):", "if True:"),
    # the lines read whole (GF3R2, section B; WF3's M5, M6, M7)
    ("WF3 M5: line_faults takes a number down to 1 below its lower bound",
     "if not is_num(v) or not lo < v < hi:", "if not is_num(v) or not lo - 1 < v < hi:"),
    ("a number equal to its lower bound taken", "if not is_num(v) or not lo < v < hi:", "if not is_num(v) or not lo <= v < hi:"),
    ("a number above its high bound taken", "if not is_num(v) or not lo < v < hi:", "if not is_num(v) or not lo < v:"),
    ("WF3 M6: the tone's supply share not held to (0, 1)",
     '(("assumed", "tx_stage_supply_tone", "value", "supply_share_pp"), 0.0, 1.0)', '(("assumed", "tx_stage_supply_tone", "value", "supply_share_pp"), 0.0, 1e9)'),
    ("WF3 M7: a window for a case the interface cannot ask taken",
     "        for k in sorted(set(v) - set(keys)):\n            bad.append", "        for k in []:\n            bad.append"),
    ("a case missing from a per-case table taken", "            if k not in v:\n                bad.append", "            if False:\n                bad.append"),
    ("a missing de-emphasis window taken (WF3 finding 2)",
     '            want = ["%.1f" % d for d in levels if [rk, "%g" % d] not in asked["deemphasis_without_window"]]',
     '            want = [x for x in win[rk]] if isinstance(win[rk], dict) else []'),
    ("a list's order or repeats taken", "if not (is_ascending(v) and len(v) == len(want) and all(abs(a - b) < 1e-12 for a, b in zip(v, want))):",
     "if not (isinstance(v, list) and set(v) == set(want)):"),
    ("a window reversed or past its bounds taken", "all(is_num(x) for x in v) and lo < v[0] < v[1] < hi):",
     "all(is_num(x) for x in v)):"),
    ("the width line not held to its own arithmetic", "if abs(w - (1.0 - pl - tb)) > 6e-5 or abs(w - w2) > 1e-12:", "if False:"),
    ("clock_error_combinations.all taken as any number", 'type(cc.get("all")) is int and cc["all"] == 256', 'cc.get("all") == 256'),
    # authority.json held to kind and range (GF3R2, section B; WF3's M12)
    ("a count taken as a bool or a fraction", 'return None if type(v) is int and lo <= v <= hi else', 'return None if is_num(v) and lo <= v <= hi else'),
    ("an authority number taken at or past its bounds", 'return None if number(v) and lo < v < hi else "a number above',
     'return None if number(v) else "a number above'),
    ("WF3 M12: a search or tone level the interface cannot ask taken", "return None if number(v) and v in LEVEL_PINS and v != 0 else",
     "return None if number(v) else"),
    ("a capacitance end taken whatever it is", 'return None if v in ("top", "bottom") else "top or bottom"', 'return None'),
    ("authority.json not checked before the lines", "    faults = authority_faults(auth)\n", "    faults = []\n"),
    # the screen (GF3R's) and its ranges (GF3R2, section C)
    (".meas let through the netlist screen", 'CARD_OK = (".subckt", ".ends")', 'CARD_OK = (".subckt", ".ends", ".meas")'),
    ("V and B sources let through", 'ELEMENT_OK = ("x", "r", "c")', 'ELEMENT_OK = ("x", "r", "c", "v", "b")'),
    ("any character let through", 'SAFE = re.compile(r"^[A-Za-z0-9_.=+-]+( [A-Za-z0-9_.=+-]+)*$")', 'SAFE = re.compile(r"^")'),
    ("an ideal element's value not held to its range", "            if not within(x, (lo, hi)):", "            if False:"),
    ("a kit device's parameter not held to the card", "                    elif not within(spice_value(v), lim[k.lower()]):",
     "                    elif False:"),
    ("a finger's width not held to the card", '                    if not within(wf, lim["w_per_ng"]):', "                    if False:"),
    # what the gate prints and how it ends (GF3R's)
    ("printed text not escaped", 'sys.stdout.write(escaped(text).replace(WORDS, WORDS_BROKEN) + "\\n")',
     'sys.stdout.write(str(text).replace(WORDS, WORDS_BROKEN) + "\\n")'),
    ("the generator's process started without -I -B", '[sys.executable, "-I", "-B", gen,', '[sys.executable, gen,'),
    ("the guard's hashes not taken", "GUARD.update(hashes(rested_on(prof_path)))", "pass"),
    ("the guard's hashes not compared", "changed = [x for x in GUARD if now[x] != GUARD[x]]", "changed = []"),
    ("an unexpected error shown raw, not on the gate's FAIL line",
     'say("FAIL   %sthe gate stopped: %s: %s" % (mark, type(exc).__name__, str(exc)[:TOLD_CHARS]))',
     'sys.stdout.write("the gate stopped: %s\\n" % exc)'),
    ("a verdict of PASSED with no passing line", "if out.failed or not out.passed:", "if out.failed:"),
    ("LOWER dropped from a lower-line run's lines", 'say("%-6s %s%s" % (kind, "LOWER: " if self.lower else "", text))',
     'say("%-6s %s%s" % (kind, "", text))'),
    # the lines judged (GF3R's)
    ("the width line widened by 5 percent", "out.check(held >= wline,", "out.check(held >= 0.95 * wline,"),
    ("the height line halved", "out.check(hmin >= hline,", "out.check(hmin >= 0.5 * hline,"),
    ("the swing window made one-sided", "out.check(opened and lo <= min(sw) and max(sw) <= hi,", "out.check(opened and max(sw) <= hi,"),
    ("the de-emphasis window made one-sided", "out.check(opened and a <= min(de) and max(de) <= b,", "out.check(opened and max(de) <= b,"),
    ("the AC common-mode line dropped", "out.check(max(cm) <= cline,", "out.check(True,"),
    ("the early stop never stops", "        if faults:\n            out.line(\"report\", \"stopped early",
     "        if False:\n            out.line(\"report\", \"stopped early"),
    ("the early check finds nothing", "        elif not ok(v):", "        elif False:"),
    # the clock-error fit (GF3R2, section A; WF3's M2, M3, M11 and M14 as they apply to it)
    ("the stop after the search never stops", "        if not (math.isfinite(held) and held >= wline):", "        if False:"),
    ("the width held ignores the fit of the 256", "return min(wsim, wmod), (", "return wsim, ("),
    ("the residual not charged", "charge = 2.0 * rmax if (math.isfinite(rmax) and rmax <= rtol) else None",
     "charge = 0.0 if (math.isfinite(rmax) and rmax <= rtol) else None"),
    ("WF3 M2: the charge 1.8 times the residual, not twice", "charge = 2.0 * rmax if (math.isfinite(rmax) and rmax <= rtol) else None",
     "charge = 1.8 * rmax if (math.isfinite(rmax) and rmax <= rtol) else None"),
    ("WF3 M3: the mean residual taken, not the largest", "rmax = float(np.max(np.abs(resid))) / ui_s", "rmax = float(np.mean(np.abs(resid))) / ui_s"),
    ("the residual's line at 1.9 times its tolerance", "out.check(rmax <= rtol, ", "out.check(rmax <= 1.9 * rtol, "),
    ("a residual beyond its tolerance still charged and trusted", "charge = 2.0 * rmax if (math.isfinite(rmax) and rmax <= rtol) else None",
     "charge = 2.0 * rmax if math.isfinite(rmax) else None"),
    ("the pairs dropped from the fit (edges alone)", "TERMS = [()] + [(v,) for v in range(8)] + [(u, v) for u in range(8) for v in range(u + 1, 8)]",
     "TERMS = [()] + [(v,) for v in range(8)]"),
    ("WF3 M14: half of each term's move predicted", "return widths_of(nominal, term_matrix(combos) @ coef, ui)",
     "return widths_of(nominal, 0.5 * (term_matrix(combos) @ coef), ui)"),
    ("a design that is not resolution V taken", "    if not np.allclose(x.T @ x, 64 * np.eye(len(TERMS))):", "    if False:"),
    ("the widest combinations simulated, not the narrowest", "ranked = [combos[i] for i in sorted(range(len(combos)), key=lambda i: (pw[i], i))]",
     "ranked = [combos[i] for i in sorted(range(len(combos)), key=lambda i: (-pw[i], i))]"),
    ("the fit's narrowest simulated from inside the fraction", "worst = [c for c in ranked if c not in inset][:ce[\"worst_simulated\"]]",
     "worst = ranked[:ce[\"worst_simulated\"]]"),
    ("the other cases given the search's widest", 'others = ranked[:ce["other_cases_simulated"]]', 'others = ranked[::-1][:ce["other_cases_simulated"]]'),
    ("the fit's optimism not checked", "out.check(optimism <= tol,", "out.check(True,"),
    ("WF3 M11: the fit's optimism held at 1.9 times its tolerance", "out.check(optimism <= tol,", "out.check(optimism <= 1.9 * tol,"),
    ("an optimistic fit's charge still trusted", 'search["charge"] = charge if (math.isfinite(optimism) and optimism <= tol) else None',
     'search["charge"] = charge'),
    # the controls (GF3R's; WF3's M8, M9)
    ("the ideal control's tolerance dropped", 'out.check(e["open"] and abs(e["width_ui"] - want) <= tol,', 'out.check(e["open"],'),
    ("WF3 M9: the ideal control held on its narrow side only", 'out.check(e["open"] and abs(e["width_ui"] - want) <= tol,',
     'out.check(e["open"] and want - e["width_ui"] <= tol,'),
    # GF3R6: the two below remade for control_model's band (its text changed); "the control's height closure not held"
    # applies as it was
    ("WF3 M8: the control's width closure held on its low side only", "opened and abs(dw - pw) <= tw,", "opened and pw - dw <= tw,"),
    ("the control's width closure held on its high side only", "opened and abs(dw - pw) <= tw,", "opened and dw - pw <= tw,"),
    ("the control's height closure not held", "abs(dh - ph) <= th", "True"),
    # the jitter (GF3R's; WF3's M10)
    ("polarity not checked", "out.check(vop > 0,", "out.check(True,"),
    ("a tone with a phase missing accepted", 'if len(disp) < unc["tone_phases"]:', "if len(disp) < 0:"),
    ("WF3 M10: a tone frequency missing altogether not noticed",
     'if not freqs or bad or len(freqs) != len(ctx.targets["assumed"]["tx_stage_supply_tone"]["value"]["mhz"]) + (\n'
     '                1 if ctx.targets["assumed"]["tx_stage_supply_tone"]["value"]["and_half_the_bit_rate"] else 0):',
     "if not freqs or bad:"),
    ("the random part dropped", "rnd = 2 * q * sig_t", "rnd = 0.0"),
    ("each phase's mean removed from the tone's figure", "pp = float(allv.max() - allv.min())",
     "pp = float(max(x.max() - x.min() for x in disp))"),
    ("half the tone phases run", "for j in range(n_ph):", "for j in range(n_ph // 2):"),
    # the clock errors applied (GF3R's)
    ("the phase error applied at a quarter of the range", 'signs[k] * sp_ui / 2.0', 'signs[k] * sp_ui / 4.0'),
    ("the duty error dropped", 'signs[4 + k] * du_ui / 2.0', '0.0 * du_ui'),
    # --jobs (GF3R2, section H)
    ("the pool's results kept in the order they finish", "            res[key] = val\n    finally:",
     "            res[key] = val\n            say('finished %s' % key) if jobs_n > 1 else None\n    finally:"),
    # GF3R3, A: nothing a parcel's process writes is code to the gate
    ("GF3R3 A1: the tree's top put on sys.path again", "PYTHON_DIRS = _python_dirs()\n", "PYTHON_DIRS = _python_dirs()\nsys.path.insert(0, ROOT)\n"),
    ("GF3R3 A2: the tree's files imported by name (through __pycache__)", "        load_file(_name, _rel)\n",
     "        sys.path.insert(0, ROOT) if ROOT not in sys.path else None\n        __import__(_name)\n"),
    ("GF3R3 A3: numpy's file openers not imported before the generator", '"numpy.lib", "gzip", "bz2", "lzma", ', '"numpy.lib", '),
    ("GF3R3 A4: a foreign module not seen", "        found.append((str(name), f))\n", "        pass\n"),
    ("GF3R3 A5: a late import not seen", "    if EARLY:\n", "    if False:\n"),
    ("GF3R3 A6: a worker's imports not checked", 'faults = import_faults("in a worker of --jobs")', "faults = []"),
    ("GF3R3 A7: a program found by name not checked again", "    if PROGRAMS:\n", "    if False:\n"),
    ("GF3R3 A8: no check before the first generator", 'faults = import_faults("before the first generator")', "faults = []"),
    # GF3R3, B.3
    ("GF3R3 B3: a multiplexer triple on a fitted term taken", "        if np.any(np.abs(x.T @ col) > 63.5):\n", "        if False:\n"),
    # GF3R3, C.2 and C.3: the screen and the totals
    ("GF3R3 C2a: a kit device's node count not checked", "if want_nodes is not None and len(nodes) != want_nodes:", "if False:"),
    ("GF3R3 C2b: a parameter given twice taken", "                    if k.lower() in given:\n", "                    if False:\n"),
    ("GF3R3 C2c: a count that is not whole taken", "elif k.lower() in WHOLE_PARAMS and spice_value(v) != round(spice_value(v)):", "elif False:"),
    ("GF3R3 C2d: a cell that instantiates itself taken", "        if model == parent:\n", "        if False:\n"),
    ("GF3R3 C2e: a cycle of subcircuits taken",
     'refusals.append("the subcircuits %s instantiate each other (a cycle)" % " -> ".join(path + [c]))', "pass"),
    ("GF3R3 C3a: the totals count lines of text, not instances", "t2, o2, i2 = total(model, depth + 1)", 't2, o2, i2 = {}, {model: 1}, {"r": [], "c": []}'),
    ("GF3R3 C3b: a transistor with no w makes a nan", "tr[model] = (n + 1, s, nw + 1)", 'tr[model] = (n + 1, s + float("nan"), nw)'),
    # GF3R3, E: the LOWER mark
    ("GF3R3 E1: the mark never set", 'MARK[0] = "LOWER: " if lower else ""', 'MARK[0] = ""'),
    ("GF3R3 E2: another process's words unmarked", 'say("    %s%s said | %s" % (MARK[0], who,', 'say("    %s%s said | %s" % ("", who,'),
    ("GF3R3 E3: the gate stopped, unmarked", '        mark = "LOWER: " if lower_args(argv) else ""\n', '        mark = ""\n'),
    ("GF3R3 A9: no check before the last line on the error path", 'for f in import_faults("before the last line"):\n            say(',
     'for f in []:\n            say('),
    # WF3b's 21 missed breaks, on this tree (its line texts as they stand here)
    ("WF3b S4: the showing prints half each term's move", "mv = 2.0 * float(np.max(np.abs(coef[j, idx])))", "mv = 1.0 * float(np.max(np.abs(coef[j, idx])))"),
    ("WF3b S5: a closed eye at a simulated worst combination counted as no optimism",
     'opt.append(search["pred"][c] - e["width_ui"] if e["open"] else float("inf"))', 'opt.append(search["pred"][c] - e["width_ui"] if e["open"] else 0.0)'),
    # WF3b S6 (the fit's own refusal of a nominal run with no open eye dropped) is not here: it changes nothing. The fit
    # (clock_search) is reached only through run_and_judge's early stop, which returns on that same run first ("the eye is
    # closed"), so the dropped branch is never taken (Judge.test_a_closed_eye_on_the_run_with_no_clock_error_stops_...).
    # WF3b X7 (jit_rates = rates if full else [srate]) is not here either: in a lower run rates is [R] and srate is
    # max(rates) = R, so [srate] == rates; with neither --full nor a lower rate the two lines are the same line.
    ("WF3b S7: the optimism line at 0.3 of its tolerance", "out.check(optimism <= tol,", "out.check(optimism <= 0.3 * tol,"),
    ("WF3b X9: the ideal control's tolerance doubled", 'abs(e["width_ui"] - want) <= tol', 'abs(e["width_ui"] - want) <= 2 * tol'),
    ("WF3b L1: an empty reason under rests_on taken", "isinstance(rests.get(key), str) and rests.get(key)", "isinstance(rests.get(key), str)"),
    ("WF3b A1: tone_phases down to 1", '(("uncorrelated", "tone_phases"), "count", 8, 64)', '(("uncorrelated", "tone_phases"), "count", 1, 64)'),
    ("WF3b A2: the ideal tolerance up to 1 UI", '(("ideal_control", "tolerance_ui"), "number", 0.0, 0.05)', '(("ideal_control", "tolerance_ui"), "number", 0.0, 1.0)'),
    ("WF3b A3: worst_simulated down to 0", '(("clock_errors", "worst_simulated"), "count", 1, 16)', '(("clock_errors", "worst_simulated"), "count", 0, 16)'),
    ("WF3b C3: GND in capitals let through", 'if n.lower() in ("0", "gnd"):', 'if n in ("0", "gnd"):'),
    ("WF3b E1: the early height check at half its line", 'lambda v: v >= hline, "%.1f mV', 'lambda v: v >= 0.5 * hline, "%.1f mV'),
    ("WF3b E3: the early AC common-mode check never stops", 'lambda v: v <= cline, "%.1f mV', 'lambda v: True, "%.1f mV'),
    ("WF3b X1: an option given twice taken", "        if argv[i] in seen:\n", "        if False:\n"),
    # WF3b X3 (the hand model's width not scaled at the lower rate) went with the hand model (GF3R6): control_model
    # scales nothing, and R6 C13 below breaks it the other way
    ("WF3b X5: the profile not hashed", 'paths = [os.path.join(ROOT, "spec", "targets.json"), os.path.join(ROOT, prof_path)]',
     'paths = [os.path.join(ROOT, "spec", "targets.json")]'),
    ("WF3b D1: the width at another case held as the widest run", '            held = min(e["width_ui"] for e in runs)\n',
     '            held = max(e["width_ui"] for e in runs)\n'),
    ("WF3b D2: the height at another case held as the highest run", 'hmin = min(e["height_mv"] for e in runs)', 'hmin = max(e["height_mv"] for e in runs)'),
    ("WF3b D3: de-emphasis judged on the first run only", 'de = [e.get("deemph_db", float("nan")) for e in runs]',
     'de = [e.get("deemph_db", float("nan")) for e in runs[:1]]'),
    ("WF3b D4: the jitter's least tone taken", "if pp > worst_pp:", "if worst_pp < 0 or pp < worst_pp:"),
    ("WF3b D5: a pad leaf without pad_loss_ui skipped",
     '            if not (isinstance(x, dict) and leaf in x):\n                                bad.append("%s.%s is absent" % (path, leaf))\n',
     '            if not (isinstance(x, dict) and leaf in x):\n                                pass\n'),
    # GF3R4: what the generator leaves, a worker that dies, the marks, the profile, and the breaks WF3c found missed
    ("R4 1: the generator not in a session of its own", "stderr=err, start_new_session=True)", "stderr=err)"),
    ("R4 2: no look for what the generator left", 'left |= look_for_leftovers("after the generator")', "pass"),
    ("R4 3: the gate not its descendants' reaper", " and libc.prctl(36, 1, 0, 0, 0) == 0", ""),
    ("R4 4: no look before the last line", '        look_for_leftovers("before the last line")     # a simulator', "        pass     # a simulator"),
    ("R4 5: the processes left not counted", "    LEFT.update(left)\n", ""),
    ("R4 6: one that cannot be stopped let through", "    if not none_left:\n        raise Survivors(", "    if False:\n        raise Survivors("),
    ("R4 7: only the gate's own children looked for", "                found.add(c)\n                todo.append(c)\n", "                found.add(c)\n"),
    ("R4 8: a worker that dies waited for", "if set(p.pid for p in multiprocessing.active_children()) != born:", "if False:"),
    ("R4 9: a lower option's name anywhere marks the run", '    return args is not None and (args["--rate-gbps-lower"] is not None or args["--uncorrelated-ui-lower"] is not None)',
     '    return "--rate-gbps-lower" in argv or "--uncorrelated-ui-lower" in argv'),
    ("R4 10: the lower rate's usage line not marked", 'last_line("%s--rate-gbps-lower must', 'last_line("%.0s--rate-gbps-lower must'),
    ("R4 11: the lower jitter's usage line not marked", 'last_line("%s--uncorrelated-ui-lower must',
     'last_line("%.0s--uncorrelated-ui-lower must'),
    ("R4 12: another profile by default", 'PROFILE = "profiles/ihp-sg13g2.json"', 'PROFILE = "profiles/sky130A.json"'),
    ("R4 13: the bound on killing not kept", "        if time.monotonic() - t0 > bound_s:", "        if time.monotonic() - t0 > bound_s + 30:"),
    ("R4 14: the early stop's swing has no high side", 'lambda v: lo <= v <= hi, "%.1f mV (line: %.0f to %.0f mV)"', 'lambda v: lo <= v, "%.1f mV (line: %.0f to %.0f mV)"'),
    ("R4 15: the early stop's swing at its high end a fault", 'lambda v: lo <= v <= hi, "%.1f mV (line: %.0f to %.0f mV)"',
     'lambda v: lo <= v < hi, "%.1f mV (line: %.0f to %.0f mV)"'),
    ("WF3c M4: a compiled module from the tree not named", "        if not f or not isinstance(f, str):\n",
     '        if not f or not isinstance(f, str) or f.endswith((".so", ".pyc")):\n'),
    ("WF3c M5: a program's path hashed, not its bytes", "                found[p] = (real, hashlib.sha256(f.read()).hexdigest())",
     '                found[p] = (real, hashlib.sha256(real.encode("utf-8")).hexdigest())'),
    ("WF3c M6: no first reading of the program", "    PROGRAMS.update(programs_now())\n", ""),
    ("WF3c M7: a parameter twice in another case of letters taken", "                    if k.lower() in given:", "                    if k in given:"),
    ("WF3c M8: a resistor's bends not held whole", 'WHOLE_PARAMS = ("ng", "m", "mm_ok", "b")', 'WHOLE_PARAMS = ("ng", "m", "mm_ok")'),
    ("WF3c M9: a transistor's m left out of the totals", 's + spice_value(par["w"]) * mult', 's + spice_value(par["w"])'),
    ("WF3c M10: the totals cut below the second level", "if depth > 50 or name not in own:", "if depth > 1 or name not in own:"),
    # GF3R4's second round: the breaks the verifier WF3d found missed, and two beside them
    ("WF3d W1: whether the process is closed not read back", " and libc.prctl(3, 0, 0, 0, 0) == 0", ""),
    ("WF3d W3: a gate that could not close itself goes on", "    if not close_self():\n", "    if not close_self() and False:\n"),
    ("WF3d W4: the bound of the killing not authority.json's", '    LOOK_S[0] = float(auth["interface"]["leftover_s"])\n', ""),
    ("WF3d W5: one alive at the last look no FAIL", '    except Survivors as exc:\n        out.line("FAIL", str(exc))\n',
     "    except Survivors as exc:\n        pass\n"),
    ("WF3d W6: no look on the error path", '                look_for_leftovers("before the last line")\n', "                pass\n"),
    ("WF3d W11: --profile's value not used", '    prof_path = args["--profile"] or PROFILE\n', "    prof_path = PROFILE\n"),
    ("WF3d W12: a lost run looked for every 5000 s", "JOB_LOOK_S = [5.0]", "JOB_LOOK_S = [5000.0]"),
    ("R4 16: the closing call's answer not looked at", "    return libc.prctl(4, 0, 0, 0, 0) == 0 and", "    return libc.prctl(4, 0, 0, 0, 0) != 99 and"),
    ("R4 17: one alive on the error path not said", '                say("FAIL   %s%s" % (mark, left))\n', "                pass\n"),
    ("R4 18: a figure that is not finite taken by the early stop", "        if not (is_num(v) and math.isfinite(v)):\n            f.append(",
     "        if False:\n            f.append("),
    # GF3R4's third round: the look carried over from gate F1
    ("R4 P1: the look ends on a reading of /proc, not on the kernel's answer", "and os.WTERMSIG(st) == 9 and q not in ended)\n",
     "and os.WTERMSIG(st) == 9 and q not in ended)\n        left = bool(running)\n"),
    ("R4 P2: no process group killed, each process by its number only", "                    os.killpg(g, 9)\n", "                    pass\n"),
    ("R4 P3: a group that holds more than what is below the gate killed too",
     " - set(row[2] for q, row in table.items() if q not in below):", ":"),
    ("R4 P4: a process whose main thread has ended taken for ended", " or int(rest[17]) > 1", ""),
    ("R4 P5: a child whose end sends no signal not waited for", "WALL = 0x40000000", "WALL = 0"),
    ("R4 P6: the bound kept only while a reading shows one running", "        if time.monotonic() - t0 > bound_s:",
     "        if time.monotonic() - t0 > bound_s and running:"),
    ("R4 P7: the bound held by the clock that can be set", "    stopped, ended, t0 = set(), None, time.monotonic()\n",
     '    class time(object):\n        monotonic = staticmethod(sys.modules["time"].time)\n    stopped, ended, t0 = set(), None, time.monotonic()\n'),
    ("R4 P8: what had ended before the look counted", "    _, left = reap_children() ", "    stopped, left = reap_children()\n    stopped = set(stopped) "),
    ("R4 P9: one that only its group's kill reached not counted", "and os.WTERMSIG(st) == 9 and q not in ended)\n",
     "and os.WTERMSIG(st) == 9 and False)\n"),
    ("R4 P10: one that had ended below a running one counted", "and os.WTERMSIG(st) == 9 and q not in ended)\n",
     "and os.WTERMSIG(st) == 9)\n"),
    ("R4 P11: the pool of --jobs not ended before the look", "            pool.terminate()\n", "            pass\n"),
    # the generator is given a second, then the look reaps it with the rest, and p reads 0 for its exit code
    ("R4 P12: the look made before the generator's exit code is taken", "            p.wait(timeout=timeout)\n            left = alive_below()\n",
     "            time.sleep(1)\n            left = alive_below() | look_for_leftovers(\"after the generator\")\n"
     "            p.wait(timeout=timeout)\n"),
    # GF3R5: the looser line's block (the owner's word of 2026-12-21, "Accept, loudly")
    ("R5 L1: no block at the head of a lower run",
     "        for line in BLOCK:              # GF3R5: at the head of the run, before any other line\n            block_line(line)\n",
     "        pass\n"),
    ("R5 L2: no block above the last line", "    for line in BLOCK:\n        block_line(line)\n    say(text)\n", "    say(text)\n"),
    ("R5 L3: the block below the last line, not above it", "    for line in BLOCK:\n        block_line(line)\n    say(text)\n",
     "    say(text)\n    for line in BLOCK:\n        block_line(line)\n"),
    ("R5 L4: the refusal to go on (close_self) without the block",
     '        last_line("GATE F3: NOT PASSED")\n        return 1\n    t_begin = time.time()',
     '        say("GATE F3: NOT PASSED")\n        return 1\n    t_begin = time.time()'),
    ("R5 L5: the error path's last line without the block", '        last_line("GATE F3: NOT PASSED")\n        return 1\n    finally:',
     '        say("GATE F3: NOT PASSED")\n        return 1\n    finally:'),
    ("R5 L6: a FAIL's last line without the block", '    if out.failed or not out.passed:\n        last_line("GATE F3: NOT PASSED")',
     '    if out.failed or not out.passed:\n        say("GATE F3: NOT PASSED")'),
    ("R5 L7: a pass's last line without the block", '    last_line("GATE F3: PASSED")', '    say("GATE F3: PASSED")'),
    ("R5 L8: a refused rate's usage line without the block", '            last_line("%s--rate-gbps-lower must',
     '            say("%s--rate-gbps-lower must'),
    ("R5 L9: a refused jitter's usage line without the block", '            last_line("%s--uncorrelated-ui-lower must',
     '            say("%s--uncorrelated-ui-lower must'),
    ("R5 L10: a part run's last line without the block", '        last_line("%spart run (--only %s)', '        say("%spart run (--only %s)'),
    ("R5 L11: the block in a run given neither option",
     '    if args is None or (args["--rate-gbps-lower"] is None and args["--uncorrelated-ui-lower"] is None):\n        return []\n',
     '    if args is None:\n        return []\n'),
    ("R5 L12: the block's lines marked LOWER", '    return [EDGE] + ["%s %s" % (LOOSER, x) for x in words] + [EDGE]',
     '    return [EDGE] + ["%s LOWER: %s" % (LOOSER, x) for x in words] + [EDGE]'),
    ("R5 L13: the words not as written", 'LOOSER = WORDS + ":"', 'LOOSER = WORDS'),
    ("R5 L14: an edge of 119 stars", 'EDGE = "*" * 120', 'EDGE = "*" * 119'),
    ("R5 L15: other text prints the words whole", 'escaped(text).replace(WORDS, WORDS_BROKEN) + "\\n"', 'escaped(text) + "\\n"'),
    ("R5 L16: the block's lines not escaped", '    sys.stdout.write(escaped(text) + "\\n")', '    sys.stdout.write(str(text) + "\\n")'),
    ("R5 L17: an interrupt caught", '    except Exception as exc:   # noqa: BLE001\n        mark = "LOWER: "',
     '    except BaseException as exc:   # noqa: BLE001\n        mark = "LOWER: "'),
    ("R5 L18: the rate's line not told", '            words.append("the rate is loosened', '            (lambda *a: None)("the rate is loosened'),
    ("R5 L19: the jitter's line not told", '            words.append("the uncorrelated jitter is loosened',
     '            (lambda *a: None)("the uncorrelated jitter is loosened'),
    ("R5 L20: no word that a pass here is no pass of gate F3", '    words.append("a pass here is no pass of gate F3',
     '    (lambda *a: None)("a pass here is no pass of gate F3'),
    ("R5 L21: the looser jitter told in place of the allotment", "% (x, given[:40], allot))", "% (x, given[:40], x))"),
    ("R5 L22: a refused rate told as one taken", '        elif rates:\n            words.append("--rate-gbps-lower is given as %s, which',
     '        elif False:\n            words.append("--rate-gbps-lower is given as %s, which'),
    ("R5 L23: the block left set after a run", '        MARK[0] = ""\n        BLOCK[:] = []\n', '        MARK[0] = ""\n'),
    # GF3R5's mends: the words broken as gates/run looks for them, not only where a colon follows them; the longer run
    ("R5 L24: the words broken only where a colon follows them", 'escaped(text).replace(WORDS, WORDS_BROKEN) + "\\n"',
     'escaped(text).replace(LOOSER, WORDS_BROKEN + ":") + "\\n"'),
    ("R5 L25: the longer run's last line without the block", '        last_line("%sthe longer run (--full)',
     '        say("%sthe longer run (--full)'),
    # GF3R6: the pad-capacitance control by authority.json control_model (the owner's word of 2026-12-24, "Revise the
    # control"); each against PadControl, the last four against Lines, Authority and Rule
    ("R6 C1: the floor dropped", "out.check(abs(pw) > tw or abs(ph) > th,", "out.check(True,"),
    ("R6 C2: the width band without its share", 'tw = tol["width_ui"] + tol["share"] * abs(pw)', 'tw = tol["width_ui"]'),
    ("R6 C3: the height band without its share", 'th = tol["height_mv"] + tol["share"] * abs(ph)', 'th = tol["height_mv"]'),
    ("R6 C4: the run at three times the pad made at the top capacitance always",
     'caps["top"] if BENCH[0] == "untripled" else triple_pf(ctx)))', 'caps["top"]))'),
    ("R6 C5: --control-bench untripled ignored", 'caps["top"] if BENCH[0] == "untripled" else triple_pf(ctx)))', 'triple_pf(ctx)))'),
    ("R6 C6: the admittance read without taking out the bond wire", "ys = 1.0 / (zf - 1j * w * l_h) - 1j * w * c_top_f",
     "ys = 1.0 / zf - 1j * w * c_top_f"),
    ("R6 C7: the source's capacitance left out of the network's ratio", "return 1.0 + (g + 1j * w * (c + cs)) * zl",
     "return 1.0 + (g + 1j * w * c) * zl"),
    ("R6 C8: the network's ratio upside down", "spec_ * d(c_from_f) / d(c_to_f)", "spec_ * d(c_to_f) / d(c_from_f)"),
    ("R6 C9: a reading below 0 taken", "and g > 0 and c1 * 1e-12 + cs > 0):", "):"),
    ("R6 C10: no closed eye named", 'opened = a["open"] and b["open"] and p1["open"] and p3["open"]', "opened = True"),
    ("R6 C11: the source's capacitance read as 0", "cs = float(np.sum(w * ys.imag) / np.sum(w * w))", "cs = 0.0"),
    ("R6 C12: the source's conductance read at half", "g = float(np.mean(ys.real))",
     "g = float(np.mean(ys.real)) * 0.5"),
    ("R6 C13: the lower rate's prediction scaled from the highest rate",
     'pw, ph = p1["width_ui"] - p3["width_ui"], p1["height_mv"] - p3["height_mv"]',
     'pw, ph = (p1["width_ui"] - p3["width_ui"]) * srate / max(ctx.lines["rates_gbps"]), p1["height_mv"] - p3["height_mv"]'),
    ("R6 C14: the option's note not printed", '    if BENCH[0] == "untripled":\n        out.note(', '    if False:\n        out.note('),
    ("R6 C15: the option left set after a run", '        BLOCK[:] = []\n        BENCH[0] = None\n', '        BLOCK[:] = []\n'),
    ("R6 C16: --control-bench takes any value", 'if args["--control-bench"] is not None and args["--control-bench"] not in BENCHES:', "if False:"),
    ("R6 C17: the bond wire's inductance not held", '(("pad_model", "bond_inductance_nh", "value"), 0.0, 100.0), ', ""),
    ("R6 C18: the control's share up to 2", '(("control_model", "tolerance", "share"), "number", 0.0, 1.0)',
     '(("control_model", "tolerance", "share"), "number", 0.0, 2.0)'),
    # GF3R6, round 2 (the lead's A2 and B1, after WF3e's reading): the floor, the guard, the eyes held open and the
    # bands at their edges, by value (judge_control alone); the untripled run's capacitance printed; each against
    # PadControl
    ("R7 G1: the floor's height operand dropped", 'out.check(abs(pw) > tw or abs(ph) > th,', 'out.check(abs(pw) > tw,'),
    ("R7 G2: the floor's width counted at its band", 'out.check(abs(pw) > tw or abs(ph) > th,',
     'out.check(abs(pw) >= tw or abs(ph) > th,'),
    ("R7 G3: the floor's height counted at its band", 'out.check(abs(pw) > tw or abs(ph) > th,',
     'out.check(abs(pw) > tw or abs(ph) >= th,'),
    ('R7 G4: the floor at half its band', 'out.check(abs(pw) > tw or abs(ph) > th,',
     'out.check(abs(pw) > 0.5 * tw or abs(ph) > 0.5 * th,'),
    ('R7 G5: the floor at 1.5 times its band', 'out.check(abs(pw) > tw or abs(ph) > th,',
     'out.check(abs(pw) > 1.5 * tw or abs(ph) > 1.5 * th,'),
    ("R7 G6: the floor without the predictions' size", 'out.check(abs(pw) > tw or abs(ph) > th,',
     'out.check(pw > tw or ph > th,'),
    ('R7 G7: G not finite taken', 'if not (math.isfinite(g) and math.isfinite(cs) and g > 0',
     'if not (math.isfinite(cs) and g > 0'),
    ('R7 G8: Cs not finite taken', 'if not (math.isfinite(g) and math.isfinite(cs) and g > 0',
     'if not (math.isfinite(g) and g > 0'),
    ('R7 G9: G of 0 taken', 'and g > 0 and c1 * 1e-12 + cs > 0):', 'and g >= 0 and c1 * 1e-12 + cs > 0):'),
    ('R7 G10: G a little below 0 taken', 'and g > 0 and c1 * 1e-12 + cs > 0):',
     'and g > -1e-3 and c1 * 1e-12 + cs > 0):'),
    ('R7 G11: C1 + Cs of 0 taken', 'and g > 0 and c1 * 1e-12 + cs > 0):', 'and g > 0 and c1 * 1e-12 + cs >= 0):'),
    ('R7 G12: C1 + Cs a little below 0 taken', 'and g > 0 and c1 * 1e-12 + cs > 0):',
     'and g > 0 and c1 * 1e-12 + cs > -1e-13):'),
    ('R7 G13: a closed predicted record not named', 'opened = a["open"] and b["open"] and p1["open"] and p3["open"]',
     'opened = a["open"] and b["open"]'),
    ("R7 G14: the resampled record's eye not held open", 'opened = a["open"] and b["open"] and p1["open"] and p3["open"]',
     'opened = a["open"] and b["open"] and p3["open"]'),
    ("R7 G15: the carried record's eye not held open", 'opened = a["open"] and b["open"] and p1["open"] and p3["open"]',
     'opened = a["open"] and b["open"] and p1["open"]'),
    ("R7 G16: the top run's eye not held open", 'opened = a["open"] and b["open"] and p1["open"] and p3["open"]',
     'opened = b["open"] and p1["open"] and p3["open"]'),
    ('R7 G17: the width band 0.0003 UI wider', 'out.check(opened and abs(dw - pw) <= tw,',
     'out.check(opened and abs(dw - pw) <= tw + 0.0003,'),
    ('R7 G18: the width band 0.0003 UI narrower', 'out.check(opened and abs(dw - pw) <= tw,',
     'out.check(opened and abs(dw - pw) <= tw - 0.0003,'),
    ('R7 G19: the height band 0.3 mV wider', 'out.check(opened and abs(dh - ph) <= th,',
     'out.check(opened and abs(dh - ph) <= th + 0.3,'),
    ('R7 G20: the height band 0.3 mV narrower', 'out.check(opened and abs(dh - ph) <= th,',
     'out.check(opened and abs(dh - ph) <= th - 0.3,'),
    ("R7 G21: the untripled bench's run printed at three times the pad's capacitance", '% (cm["pad_multiple"], c1) if BENCH[0] == "untripled"',
     '% (cm["pad_multiple"], c3) if BENCH[0] == "untripled"'),
]

def copy_tree(dst):
    for rel in COPIED:
        src = os.path.join(ROOT, rel)
        if os.path.isdir(src):
            shutil.copytree(src, os.path.join(dst, rel), ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))


# unittest's discovery as gates/run runs it (python3 -I -B -m unittest discover -s <tests> -t .), verbose, and with the
# warnings unittest's own command shows. Its result is written as JSON to the file named second on its command line,
# outside the tree, once every test has run: the number run, and for each test's name its outcome and its failures,
# each "FAIL <test>" or "ERROR <test>", <test> as unittest writes a test or a subTest. A test with a subTest that fails
# is FAIL, or ERROR if none of its failures is an assertion's. Nothing is read from what the tests print.
RUNNER = """
import json, os, sys, unittest
seen = {}


def note(test, outcome, failure=None):
    row = seen.setdefault(test.id(), {"outcome": "ok", "failures": []})
    if failure is not None:
        row["failures"].append(failure)
    if outcome == "FAIL" or (outcome == "ERROR" and row["outcome"] != "FAIL") or row["outcome"] == "ok":
        row["outcome"] = outcome


class Result(unittest.TextTestResult):
    def addSuccess(self, test):
        note(test, "ok")
        super().addSuccess(test)

    def addFailure(self, test, err):
        note(test, "FAIL", "FAIL %s" % test)
        super().addFailure(test, err)

    def addError(self, test, err):
        note(test, "ERROR", "ERROR %s" % test)
        super().addError(test, err)

    def addSkip(self, test, reason):
        note(test, "skipped")
        super().addSkip(test, reason)

    def addSubTest(self, test, subtest, err):
        if err is not None:
            kind = "FAIL" if issubclass(err[0], test.failureException) else "ERROR"
            note(test, kind, "%s %s" % (kind, subtest))
        super().addSubTest(test, subtest, err)


prog = unittest.main(module=None, argv=["unittest", "discover", "-v", "-s", sys.argv[1], "-t", "."], exit=False,
                     testRunner=unittest.TextTestRunner(resultclass=Result, verbosity=2, warnings="default"))
with open(sys.argv[2] + ".part", "w") as f:
    json.dump({"ran": prog.result.testsRun, "tests": seen}, f, sort_keys=True)
os.rename(sys.argv[2] + ".part", sys.argv[2])
sys.exit(0 if prog.result.wasSuccessful() else 1)
"""


def run_tests(tree, tests=None):
    """unittest as gates/run runs it, verbose, in the copy (RUNNER), on the gate's tests or on `tests` (a directory
    under the tree). Returns (exit code, every test's name -> ok/FAIL/ERROR/skipped, every test's name that has any ->
    its failures as 'kind test', the number run, the text): all but the exit code and the text from unittest's own
    result, as RUNNER wrote it; nothing when it wrote none."""
    fd, out = tempfile.mkstemp(prefix="f3result_", suffix=".json", dir=os.path.dirname(os.path.abspath(tree)))
    os.close(fd)
    os.remove(out)
    try:
        p = subprocess.run([sys.executable, "-I", "-B", "-c", RUNNER, tests or os.path.join(REL_GATE, "tests"), out],
                           cwd=tree, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=1800)
        try:
            with io.open(out, encoding="utf-8") as f:
                result = json.load(f)
        except (OSError, ValueError):
            result = {"ran": 0, "tests": {}}
    finally:
        for x in (out, out + ".part"):
            if os.path.exists(x):
                os.remove(x)
    rows = result["tests"]
    names = {k: v["outcome"] for k, v in rows.items()}
    failures = {k: v["failures"] for k, v in rows.items() if v["failures"]}
    return p.returncode, names, failures, result["ran"], p.stdout.decode("utf-8", "replace")


def judged(passed, names, failures):
    """What a break did to the tests that passed unbroken, from unittest's result alone: (the failures by a test's own
    assertion, which make a catch; everything else that went wrong, an error only: a test that only errs, one that
    passed and no longer runs, at most three named). A test now skipped is neither."""
    by_fail, other = [], []
    for k in passed:
        if names.get(k) in ("FAIL", "ERROR"):
            for x in failures.get(k, ["%s %s" % (names[k], k)]):
                (by_fail if x.startswith("FAIL ") else other).append(x)
    other += ["VANISHED %s" % k for k in passed if k not in names][:3]
    return by_fail, other


def main(argv):
    with io.open(os.path.join(GATE, "check.py"), encoding="utf-8", newline="") as f:
        orig = f.read()
    found = [(name, orig.count(old)) for name, old, new in BREAKS]
    if "--list" in argv:
        for name, n in found:
            print("%-12s %s" % ("ok" if n == 1 else "FOUND %d" % n, name))
        return 0 if all(n == 1 for _, n in found) else 1
    work = tempfile.mkdtemp(prefix="f3breaks_")
    tree = os.path.join(work, "tree")
    os.makedirs(tree)
    copy_tree(tree)
    target = os.path.join(tree, REL_GATE, "check.py")
    try:
        base = []
        for i in (1, 2):
            code, names, failures, ran, text = run_tests(tree)
            base.append((code, names, failures, ran))
            if code != 0 or failures or ran == 0 or any(v not in ("ok", "skipped") for v in names.values()):
                print("BASELINE FAILED (run %d): the tests do not all pass on the unbroken copy, so no break means anything" % i)
                print("\n".join(text.splitlines()[-40:]))
                return 2
            if len(names) != ran:      # GF3R3: every test run must be found by name, or a FAIL of it under a break would
                # not count; unittest's result names each one it ran (GF3R5's mends), so this holds that result whole
                print("BASELINE FAILED (run %d): %d tests ran but %d were named in unittest's result" % (i, ran, len(names)))
                return 2
        if sorted(base[0][1]) != sorted(base[1][1]) or base[0][3] != base[1][3]:
            print("BASELINE FAILED: the two unbroken runs ran different tests (%d and %d)" % (base[0][3], base[1][3]))
            return 2
        passed = sorted(k for k, v in base[0][1].items() if v == "ok")
        skipped = sorted(k for k, v in base[0][1].items() if v != "ok")
        baseline = ("baseline: the unbroken copy ran %d tests twice, the same names both times, every one passing (%d ok, %d skipped%s)"
                    % (base[0][3], len(passed), len(skipped), (": " + ", ".join(skipped)) if skipped else ""))
        print(baseline)
        sys.stdout.flush()
        caught = by_error = missed = 0
        not_applied = 0
        only = [a for a in argv if not a.startswith("--")]
        chosen = [b for b in BREAKS if not only or any(b[0].startswith(o) for o in only)]
        for name, old, new in chosen:
            if orig.count(old) != 1:
                print("NOT APPLIED  %s (its text is found %d times, not once)" % (name, orig.count(old)))
                not_applied += 1
                continue
            with io.open(target, "w", encoding="utf-8", newline="\n") as f:
                f.write(orig.replace(old, new))
            try:
                code, names, failures, ran, text = run_tests(tree)
            except subprocess.TimeoutExpired:
                code, names, failures, ran, text = -1, {}, {}, 0, ""
            # caught: a test that passed unbroken now FAILs by its own assertion, by unittest's result (GF3R3: an ERROR
            # alone is not a catch, nor a time-out, nor a test that no longer runs: those are counted apart, as error
            # only; GF3R5's mends 2: nothing a test prints is read)
            by_fail, other = judged(passed, names, failures)
            newly = by_fail + other
            if code == -1:
                newly.append("TIMED OUT after 1800 s")
            if by_fail:
                caught += 1
                print("CAUGHT       %s: %s%s" % (name, "; ".join(by_fail[:3]), " and %d more" % (len(by_fail) - 3) if len(by_fail) > 3 else ""))
            elif newly:
                by_error = by_error + 1
                print("ERROR ONLY   %s (not a catch): %s" % (name, "; ".join(newly[:3])))
            else:
                missed += 1
                print("MISSED       %s (exit %d, %d named failures)" % (name, code, sum(len(v) for v in failures.values())))
            sys.stdout.flush()
        with io.open(target, "w", encoding="utf-8", newline="\n") as f:
            f.write(orig)
        print(baseline)
        print("%d of %d breaks caught by a test's own assertion; %d only by an error (not caught); %d missed%s"
              % (caught, len(chosen), by_error, missed, "; %d NOT APPLIED" % not_applied if not_applied else ""))
        return 0 if caught == len(chosen) else 1
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
