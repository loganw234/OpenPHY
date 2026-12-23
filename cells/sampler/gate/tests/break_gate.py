#!/usr/bin/env python3
"""Break gate F2 on purpose, in copies, and show that its quick tests catch each break.

    python -I -B cells/sampler/gate/tests/break_gate.py [--list]

Rules (brief-gates-common.md, "Added 2026-12-10", and brief-GF-rev.md):
1. The unbroken copy is run first, twice, and the run stops with a named failure unless every test passes on it
   both times with the same test names. Its line is printed: "baseline: ...".
2. A copy holds everything the tests read: the whole gate directory (stubs, controls, data, tests), spec/, sim/ and
   profiles/, beside each other as in the tree. The baseline runs on a copy made the same way, so a file the tests need and
   the copy lacks fails the baseline, not a break.
3. A break counts as caught only when the test named for it, having passed on the unbroken copy, FAILS on the
   broken one by its own assertion (GF2R4, after WF2c's finding 8). Three counts are kept apart and printed: caught
   by the named test's assertion; caught only by an error (of the named test or another) or only by another test;
   missed. The run passes only when every break is in the first. An exit code alone is nothing. Since GF2R6's mends the
   named test is run alone first, and must have passed alone on the unbroken copy too; only when it does not fail there by
   its own assertion is the whole file run on the broken copy, to say what else, if anything, caught the break. (Until
   then the whole file ran for every break, some 20 s each.)
4. A break whose text is not found exactly once is NOT APPLIED, counted as not caught, and the run ends in failure.
   A break that cannot run on this platform is NOT RUN and the run ends in failure too.
5. Where one test holds several lines, each is a subTest of its own, and subtests are counted by name.
Each child is python -I -B. The tree itself is never touched. Not named test_*, so discovery leaves it alone.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

GATE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(GATE)))
PY = [sys.executable, "-I", "-B"]

# (what, the test or tests expected to fail, file, old text, new text). "LINUX " before what: the test runs on Linux only.
BREAKS = [
    ("a comparison made one-sided: check 1 looks at the high output only", "Judge.test_low_output_not_valid_is_caught", "check.py",
     "if not (hi >= hi_l and lo <= lo_l):", "if not (hi >= hi_l):"),
    ("a line widened: check 3 lets the offset figure reach 1.2 times the line", "Arithmetic.test_offset_line", "check.py",
     "good = table_ok and varied and figure <= line_mv and edge_count == 0", "good = table_ok and varied and figure <= 1.2 * line_mv and edge_count == 0"),
    ("a check skipped: check 3 never runs", "WholeRun.test_every_check_speaks_and_passes", "check.py",
     '    # ---- check 3\n    if "3" in only:', '    # ---- check 3\n    if "3" in only and False:'),
    ("a guard removed: a check that printed nothing no longer fails the gate", "Guard.test_a_missing_check_is_not_passed", "check.py",
     "    for c in (only if ran else []):", "    for c in []:"),
    ("the allow-list widened: a .meas card inside the subcircuit is let through", "Netlist.test_cards_refused_by_name", "netlist.py",
     '            if head == ".ends":', '            if head.startswith(".meas") or head.startswith(".print"):\n                continue\n            if head == ".ends":'),
    ("the parser keeps the last of two lines with one name", "Measures.test_twice_refused", "netlist.py",
     '        if name in got:\n            raise Refused("the log gives the measurement %s twice" % name)', "        pass"),
    ("the settling option's LOWER mark no longer on the lines it touches", "Options.test_settling_never_passes_and_marks_every_line", "check.py",
     '        text += MARK["note"]', "        pass"),
    ("the simulator given the parcel's own text, not the gate's rewriting of it", "ReadAsNgspiceReads.test_check_0_hands_on_the_rewritten_netlist", "check.py",
     "    return nl.write_netlist(subs), nl.write_netlist(msubs), decl", "    return text, mtext, decl"),
    ("a line that begins with a blank read like any other", "ReadAsNgspiceReads.test_leading_blanks", "netlist.py",
     '        if raw[0] in " \\t":', "        if False:"),
    ("end-of-line comments looked for only outside continuation lines", "ReadAsNgspiceReads.test_end_of_line_comments", "netlist.py",
     '        for mark in (";", "$", "//"):', '        for mark in (() if s.startswith("+") else (";", "$", "//")):'),
    ("the rule (b) taken out: the gate prints text as it comes", "TheRule.test_b_shown", "check.py",
     '    return "".join(c if c.isprintable() else c.encode("unicode_escape").decode("ascii") for c in str(text))', "    return str(text)"),
    ("the rule (a) taken out: the second profile written and read after the parcel's first process",
     "TheRule.test_a_nothing_is_read_after_the_parcels_first_process", "check.py",
     "    got = check_0(args, auth, prof, prof_path, corner, p2=p2)", "    got = check_0(args, auth, prof, prof_path, corner)"),
    ("LINUX the rule (c) taken out: the process is not closed", "TheRule.test_c_proc_fd_is_closed", "check.py",
     "    r = ctypes.CDLL(None, use_errno=True).prctl(4, 0, 0, 0, 0)          # PR_SET_DUMPABLE, 0", "    r = 0"),
    # the revision's own tests, one break each for what each is named for
    ("an unknown key of pass_lines.F2 let through", "Lines.test_an_unknown_key_is_named", "check.py",
     '        bad.append("pass_lines.F2.%s is a key this gate does not know" % key)', "        pass"),
    ("an absent line let through", "Lines.test_each_key_absent_is_named", "check.py",
     '        if key not in L:\n            bad.append("pass_lines.F2.%s is absent" % key)\n        elif not number(L[key]):',
     '        if key not in L:\n            pass\n        elif not number(L[key]):'),
    ("a line of the wrong shape let through (a bool or a NaN read as a number)", "Lines.test_each_number_of_the_wrong_shape_is_named", "check.py",
     "    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) and (v > 0 or not positive)",
     "    return isinstance(v, (int, float))"),
    ("the tone table not read whole", "Lines.test_the_tone_table_read_whole", "check.py",
     '            bad.append("pass_lines.F2.common_mode_tone_line.%s is a key this gate does not know" % key)', "            pass"),
    ("a line without its reason let through", "Lines.test_a_line_without_its_reason", "check.py",
     '            bad.append("pass_lines.F2.%s has no reason under rests_on" % key)', "            pass"),
    ("a fault in the lines no longer stops the gate", "Lines.test_main_ends_on_a_fail_line_not_a_traceback", "check.py",
     "    bad = line_faults(L, auth)\n    if bad:", "    bad = line_faults(L, auth)\n    if False:"),
    ("an authority entry the code reads left off the list", "Authority.test_a_whole_run_reads_nothing_outside_the_list", "check.py",
     '"resolve.input_step_ps",', ""),
    ("an absent authority entry no longer refused", "Authority.test_main_refuses_a_file_without_one", "check.py",
     "    bad = auth_faults(auth)\n    if bad:", "    bad = auth_faults(auth)\n    if False:"),
    ("a figure that is not finite judged as it comes", "Finite.test_finite_helper", "check.py",
     "    if isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value):\n        return value",
     "    if True:\n        return value"),
    ("a NaN crossing time taken as a time", "Finite.test_each_check_fails_on_nan", "check.py",
     '                worst = float("nan")\n                faults.append("cycle %d: a crossing time is not a finite number" % n)',
     "                pass"),
    ("the tone taken out of check 1's and 2's decks", "Options.test_the_tone_is_in_every_deck_that_carries_a_tone_line", "check.py",
     "        body += bench.pwl_input(k, cm, vals, c, settle=su.step, tone=su.tone(off))",
     "        body += bench.pwl_input(k, cm, vals, c, settle=su.step, tone=None)"),
    ("the tone taken out of the offset decks", "Options.test_the_tone_is_in_every_deck_that_carries_a_tone_line", "check.py",
     "    locked = None if ph is None else (su.tone_amp, su.tone_ghz, ph)", "    locked = None"),
    ("the locked tone no longer held at its phase", "Tone.test_locked_tone_holds_its_phase_at_every_edge", "bench.py",
     "%.9g*sin(%.12g + %.12g*(%s - %.9g*floor(%s/%.9g) - %.9g))", "%.9g*sin(%.12g + %.12g*(%s - %.9g*floor(%s/%.9g) + %.9g))"),
    ("the tone put on one pin only (differential, not common mode)", "Tone.test_tone_is_common_mode", "bench.py",
     '"Btn%d in%d xn%d V = %s" % (k, k, k, e)', '"Btn%d in%d xn%d V = -%s" % (k, k, k, e)'),
    ("the tone's phase gap no longer held", "Tone.test_phase_gap_of_one_offset_is_too_wide", "check.py",
     "        g = [b - a for a, b in zip(ph, ph[1:])] + [ph[0] + 360.0 - ph[-1]]", "        g = [0.0]"),
    ("the stressed eye's height dropped from check 1", "Options.test_check_1_runs_the_smallest_input_and_the_stressed_eye", "check.py",
     "    c1 = pattern_cases(su, [su.A, su.E], [su.cm_lo, su.cm_hi])", "    c1 = pattern_cases(su, [su.A], [su.cm_lo, su.cm_hi])"),
    ("check 2 run at the smallest input, not the final-input line", "Options.test_check_2_runs_the_final_input_line", "check.py",
     "    c2 = pattern_cases(su, [su.dfin], [su.cm_lo, su.cm_hi])", "    c2 = pattern_cases(su, [su.A], [su.cm_lo, su.cm_hi])"),
    ("--settling allowed to end in PASSED", "Options.test_settling_never_passes_and_marks_every_line", "check.py",
     '    if "settling" in lowered:\n        out("        every line met', '    if False:\n        out("        every line met'),
    ("--settling's lines no longer marked LOWER", "Options.test_settling_never_passes_and_marks_every_line", "check.py",
     "        MARK.update(checks=None, note=", "        MARK.update(checks=\"\", note="),
    ("--tone-off allowed to end in PASSED", "Options.test_tone_off_gives_no_verdict", "check.py",
     "    if notone:\n        out(", "    if False:\n        out("),
    ("a child started without -B", "Children.test_the_generator_is_run_with_I_and_B", "check.py",
     'PY = ["python3", "-I", "-B"]', 'PY = ["python3", "-I"]'),
    ("an unexpected error shown as a traceback, with no verdict", "TheRule.test_b_a_stopping_message_is_escaped_too", "check.py",
     '            code = stopped("the gate met an error it did not expect: %s: %s" % (type(exc).__name__, exc))',
     '            __import__("traceback").print_exc()\n            return 1'),
    ("more than the interpreter on the python line", "WholeRun.test_python_line_holds_the_interpreter_only", "check.py",
     '    out("        python %s" % sys.version.split()[0])', '    out("        python %s on %s" % (sys.version.split()[0], corner_name()))\n\n    def corner_name():\n        return "x"'),
    ("the draw ignored: the same seeds every run", "WholeRun.test_draw_is_printed_and_repeats", "check.py",
     "    rng = random.Random(draw)", "    rng = random.Random(1)"),
    ("the verdict's clock taken from the settling rate", "WholeRun.test_the_verdict_clock_comes_from_rates", "check.py",
     '    f_verdict = rate_clock_ghz(targets, auth, auth["clock"]["verdict_rate"])', '    f_verdict = rate_clock_ghz(targets, auth, auth["settling"]["rate"])'),
    ("the final input's arithmetic inverted", "Arithmetic.test_final_input_between_two_points", "check.py",
     "    d = d_big * math.exp((t_big - td) / slope)", "    d = d_big * math.exp((td - t_big) / slope)"),
    ("a NaN in the log read as a number", "Measures.test_nan_refused", "netlist.py",
     'LOGLINE = re.compile(r"^\\s*(g_[a-z0-9_]+)\\s*=\\s*([-+]?(?:\\d+\\.?\\d*|\\.\\d+)(?:e[-+]?\\d+)?)\\b", re.I)',
     'LOGLINE = re.compile(r"^\\s*(g_[a-z0-9_]+)\\s*=\\s*([-+]?(?:\\d+\\.?\\d*|\\.\\d+|nan)(?:e[-+]?\\d+)?)\\b", re.I)'),
    # GF2R2 (brief-GF2R2.md, section E)
    ('WF2 M1: the phase gap judged on one sign only', 'HoldsWhatTheGateDoes.test_phase_gap_judges_each_sign', 'check.py',
     '    for sign in (1, -1):\n        ph = []', '    for sign in (1,):\n        ph = []'),
    ("WF2: 5a's verdict always PASS", 'HoldsWhatTheGateDoes.test_5a_fails_when_check_1_passes_on_the_control', 'check.py',
     '                    elif cc["invalid"] == 0:', '                    elif False:'),
    ("WF2: 5a's agreement always true", 'HoldsWhatTheGateDoes.test_5a_lateness_must_agree_with_the_ladder', 'check.py',
     '    return min(times) - within * tau <= t1 and (below is None or t1 <= max(times) + within * tau)', '    return True'),
    ('WF2: check 2 ignoring validity at the deadline', 'HoldsWhatTheGateDoes.test_check_2_holds_validity_at_the_deadline', 'check.py',
     '                    vals = pattern(su, su.dfin)\n                    ok, w, f = judge_resolve(su, m, k, vals, su.fast)\n                    ok_all = ok_all and ok', '                    vals = pattern(su, su.dfin)\n                    ok, w, f = judge_resolve(su, m, k, vals, su.fast)\n                    ok_all = ok_all'),
    ("WF2 M6: check 3's held tone at half the frequency", 'HoldsWhatTheGateDoes.test_locked_tone_runs_at_the_tone_frequency', 'bench.py',
     'amp, math.radians(ph), 2 * math.pi * f * 1e9, u, per, u, per, lead)', 'amp, math.radians(ph), math.pi * f * 1e9, u, per, u, per, lead)'),
    ('WF2: a part run allowed to end PASSED', 'HoldsWhatTheGateDoes.test_a_part_run_is_not_passed', 'check.py',
     '    if only != ORDER:\n        out("GATE F2: part run', '    if False:\n        out("GATE F2: part run'),
    ('WF2: the kit-hash comparison disabled', 'HoldsWhatTheGateDoes.test_a_kit_that_changed_while_the_gate_ran_fails', 'check.py',
     '        if now != KIT["before"]:', '        if False:'),
    ('WF2: a process left behind by the generator not refused', 'HoldsWhatTheGateDoes.test_a_process_left_by_the_generator_is_refused_and_killed', 'check.py',
     '    if left:\n        raise nl.Refused("the generator left', '    if False:\n        raise nl.Refused("the generator left'),
    ("WF2: check 3's edge-of-search count dropped", 'HoldsWhatTheGateDoes.test_check_3_counts_an_instance_at_the_edge_of_the_search', 'check.py',
     '                        edge += 1\n', '                        pass\n'),
    ('WF2: validity read at twice the deadline', 'HoldsWhatTheGateDoes.test_validity_is_read_at_the_deadline', 'check.py',
     'lines.append(bench.find_at(nm, "v(o%s%d)" % (side, k), te + su.td))', 'lines.append(bench.find_at(nm, "v(o%s%d)" % (side, k), te + 2 * su.td))'),
    ('WF2: the crossing threshold at half the supply', 'HoldsWhatTheGateDoes.test_crossings_are_timed_at_the_valid_levels', 'check.py',
     'su.auth["resolve"]["valid_high_of_supply"] * su.vdd, "rise"', '0.5 * su.vdd, "rise"'),
    ("WF2: 5a's input forced to the smallest", 'HoldsWhatTheGateDoes.test_5a_input_is_the_fits_own', 'check.py',
     '    if dc <= 0:\n        return A * fb, "none"', '    if True:\n        return A * fb, "none"'),
    ('WF2: extra files from the generator let through', 'HoldsWhatTheGateDoes.test_extra_files_from_the_generator_are_refused', 'check.py',
     '    if files != ["sampler.json", "sampler.spice"]:', '    if False:'),
    ("WF2: 0b's same-circuit check dropped", 'HoldsWhatTheGateDoes.test_0b_refuses_another_circuit_under_mismatch', 'check.py',
     '        if strip_mm(msubs, models) != strip_mm(subs, models):', '        if False:'),
    ('the gap across 360 degrees not counted', 'HoldsWhatTheGateDoes.test_phase_gap_counts_the_gap_across_360', 'check.py',
     '        g = [b - a for a, b in zip(ph, ph[1:])] + [ph[0] + 360.0 - ph[-1]]', '        g = [b - a for a, b in zip(ph, ph[1:])] or [360.0]'),
    ('the resolve time counted from the wrong edge', 'Judge.test_good', 'check.py',
     '                t = max(th, tl) * 1e12 - clock.edge_at(n)\n', '                t = max(th, tl) * 1e12 - clock.edge_at(n - 1)\n'),
    ('the resolve time taken from one output only', 'HoldsWhatTheGateDoes.test_judge_takes_the_later_output', 'check.py',
     '                t = max(th, tl) * 1e12 - clock.edge_at(n)\n', '                t = th * 1e12 - clock.edge_at(n)\n'),
    ('a crossing before its own edge taken as a time', 'HoldsWhatTheGateDoes.test_judge_a_time_from_before_its_edge_is_a_fault', 'check.py',
     '                if min(th, tl) * 1e12 - clock.edge_at(n) < -EDGE_TOL_PS:', '                if False:'),
    ('A: a decision that falls back not judged', 'HoldsWhatTheGateDoes.test_judge_a_decision_that_falls_back_is_caught', 'check.py',
     '                if not (hhi >= hi_l and hlo <= lo_l):', '                if False:'),
    ('A: the second read taken at the deadline, not before the next edge', 'HoldsWhatTheGateDoes.test_the_decision_is_read_again_before_the_next_edge', 'check.py',
     'lines.append(bench.find_at(nm, "v(o%s%d)" % (side, k), hold_at(su, clock, n)))', 'lines.append(bench.find_at(nm, "v(o%s%d)" % (side, k), te + su.td))'),
    ("B: 5a's input leaves the fit's balance term out", 'HoldsWhatTheGateDoes.test_5a_input_is_the_fits_own', 'check.py',
     '    dc = reach - e\n', '    dc = reach\n'),
    ("B: 5a's prediction leaves the fit's balance term out", 'HoldsWhatTheGateDoes.test_5a_input_is_the_fits_own', 'check.py',
     '                    pred = a - tau * math.log(dc + e) if dc + e > 0 else float("inf")', '                    pred = a - tau * math.log(dc)'),
    ("C: the balance search's ramp typed in the code again", 'HoldsWhatTheGateDoes.test_balance_ramp_is_the_one_given', 'bench.py',
     '"%.4fp %.9g" % (tc + ramp_ps, held.get(n, 0.0))', '"%.4fp %.9g" % (tc + 20.0, held.get(n, 0.0))'),
    ('C: --draw outside seed_range let through', 'HoldsWhatTheGateDoes.test_draw_outside_its_range_is_refused', 'check.py',
     '    if args.draw is not None and not lo_s <= args.draw <= hi_s:', '    if False:'),
    ('C: chi2_p not read', 'HoldsWhatTheGateDoes.test_chi2_p_must_match_z', 'check.py',
     '\n                and abs(p_of_z - ao["chi2_p"]) <= ao["chi2_match_within"] * ao["chi2_p"])', ')'),
    ("C: 'the same instance' not from the authority", 'HoldsWhatTheGateDoes.test_instances_the_same_within_the_authority', 'check.py',
     '    varied = s > 0 and all(b - a > q for a, b in zip(so, so[1:]))', '    varied = s > 0'),
    ("C: an entry dropped from the README's list", 'Readme.test_the_readme_lists_every_entry_and_no_other', 'README.md',
     '- `offset.same_within_mv`:', '- offset.same_within_mv:'),
    ("F: a failing deck's message cut at its first line", 'HoldsWhatTheGateDoes.test_a_failing_deck_is_named_whole', 'check.py',
     '        text = " | ".join(x.strip() for x in str(exc).splitlines() if x.strip()) or repr(exc)', '        text = str(exc).splitlines()[0]'),
    # GF2R3 (brief-GF2R3.md): WF2b's seventeen, and GF2R3's own
    ("WF2b J1: the hold read's two-sided test made either-or", 'ThirdRound.test_hold_one_output_falling_back_is_caught', 'check.py',
     '                if not (hhi >= hi_l and hlo <= lo_l):', '                if not (hhi >= hi_l or hlo <= lo_l):'),
    ('WF2b J2: the held high output held to the low level', 'ThirdRound.test_hold_thresholds_at_equality', 'check.py',
     '                if not (hhi >= hi_l and hlo <= lo_l):', '                if not (hhi >= lo_l and hlo <= lo_l):'),
    ("WF2b J3: outn's hold read taken at the deadline", 'ThirdRound.test_both_outputs_are_read_again_before_the_next_edge', 'check.py',
     'lines.append(bench.find_at(nm, "v(o%s%d)" % (side, k), hold_at(su, clock, n)))', 'lines.append(bench.find_at(nm, "v(o%s%d)" % (side, k), hold_at(su, clock, n) if side == "p" else te + su.td))'),
    ('WF2b J4: the hold read judged only after a decision the other way', 'HoldsWhatTheGateDoes.test_judge_a_decision_that_falls_back_is_caught', 'check.py',
     '        else:\n            hp, hn = m.get(', '        elif n and (values[n - 1] > 0) != (v > 0):\n            hp, hn = m.get('),
    ("WF2b J5: the deadline's thresholds made strict", 'ThirdRound.test_deadline_thresholds_at_equality', 'check.py',
     '        if not (hi >= hi_l and lo <= lo_l):', '        if not (hi > hi_l and lo < lo_l):'),
    ("WF2b F1: 5a's agreement one-sided", 'ThirdRound.test_5a_agreement_on_both_sides', 'check.py',
     '    return min(times) - within * tau <= t1 and (below is None or', '    return (below is None or'),
    ("WF2b F2: 5a's fallback for a balance term at or above the input dropped", 'ThirdRound.test_5a_falls_back_by_name_when_the_balance_term_covers_the_input', 'check.py',
     '    if dc <= 0:\n        return A * fb, "none"', '    if False:\n        return A * fb, "none"'),
    ("WF2b F3: 5a from the better side's fit", 'ThirdRound.test_5a_of_the_worse_side_either_way', 'check.py',
     'max(fits, key=lambda x: x[0])', 'min(fits, key=lambda x: x[0])'),
    ('WF2b O1: chi2_p held on one side only', 'ThirdRound.test_chi2_p_on_both_sides', 'check.py',
     '\n                and abs(p_of_z - ao["chi2_p"]) <= ao["chi2_match_within"] * ao["chi2_p"])', '\n                and (ao["chi2_p"] - p_of_z) <= ao["chi2_match_within"] * ao["chi2_p"])'),
    ("WF2b O2: 'the same' a thousand times coarser", 'ThirdRound.test_the_same_is_a_distance_not_a_rounding_step', 'check.py',
     '    q = ao["same_within_mv"]', '    q = ao["same_within_mv"] * 1000'),
    ('WF2b S1: the conditioning ramp out 200 ps', 'ThirdRound.test_balance_ramp_in_and_out', 'bench.py',
     '"%.4fp %.9g" % (tc + ramp_ps, held.get(n, 0.0))', '"%.4fp %.9g" % (tc + (ramp_ps if n in held else 200.0), held.get(n, 0.0))'),
    ("GF2R6: check 4's points found after no fixed decision", 'ThirdRound.test_check_4_finds_every_point_after_the_same_history', 'check.py',
     'cond=[(2 * m, su.full) for m in range(len(steps))], ramp_ps=su.step,', ''),
    ("GF2R6: check 4's search moved by the full-swing decision too", 'ThirdRound.test_check_4_finds_every_point_after_the_same_history', 'check.py',
     'c, [2 * m + 1 for m in range(len(steps))], steps, sine=sine,', 'c, list(range(len(steps))), steps, sine=sine,'),
    ("GF2R6: check 4's search reaching 16 mV again", 'ThirdRound.test_check_4_reaches_past_the_offset_line_and_the_sine', 'authority.json',
     '"reach_mv": 64.0,\n    "reach_note"', '"reach_mv": 16.0,\n    "reach_note"'),
    ("GF2R6: the balance search's input leaves a ramp earlier than the ladder's", 'ThirdRound.test_the_balance_search_moves_its_input_when_the_ladder_does', 'bench.py',
     '            tc = clock.edge_at(n) - clock.low / 2.0\n            cp +=', '            tc = clock.edge_at(n) - clock.low / 2.0 - (0.0 if n in held else ramp_ps)\n            cp +='),
    ("GF2R6: the balance search's input takes another time to change than the ladder's", 'ThirdRound.test_the_balance_search_moves_its_input_when_the_ladder_does', 'check.py',
     'steps, cond=cond, ramp_ps=su.step)', 'steps, cond=cond, ramp_ps=2 * su.step)'),
    ('WF2b S2: the search moves with the decision', 'ThirdRound.test_the_search_moves_against_the_decision', 'bench.py',
     '"Bsk%d sk%d 0 I = v(g%d) * (v(op%d) - v(on%d)) / %.9g" % (k, k, k, k, k, supply)', '"Bsk%d sk%d 0 I = v(g%d) * (v(on%d) - v(op%d)) / %.9g" % (k, k, k, k, k, supply)'),
    ('WF2b D1: the upper end of seed_range not held', 'HoldsWhatTheGateDoes.test_draw_outside_its_range_is_refused', 'check.py',
     '    if args.draw is not None and not lo_s <= args.draw <= hi_s:', '    if args.draw is not None and not lo_s <= args.draw:'),
    ('WF2b R1: a refused log not caught in run_deck', 'ThirdRound.test_a_refused_log_is_named_by_its_deck', 'check.py',
     '    except (spice.SpiceError, nl.Refused) as exc:', '    except spice.SpiceError as exc:'),
    ('WF2b H1: the hold read half an edge time before the next edge', 'HoldsWhatTheGateDoes.test_the_decision_is_read_again_before_the_next_edge', 'check.py',
     '    return clock.edge_at(n + 1) - auth["resolve"]["hold_read_edges_before_next"] * edge', '    return clock.edge_at(n + 1) - auth["resolve"]["hold_read_edges_before_next"] * edge * 0.5'),
    ('WF2b L1: 0 taken as a number above 0', 'ThirdRound.test_number_at_its_bounds', 'check.py',
     'math.isfinite(v) and (v > 0 or not positive)', 'math.isfinite(v) and (v >= 0 or not positive)'),
    ('WF2b L2: infinity taken as a number', 'ThirdRound.test_number_at_its_bounds', 'check.py',
     'math.isfinite(v) and (v > 0 or not positive)', '(v > 0 or not positive)'),
    ('A: the tree left on sys.path after the generator', 'WhatTheGeneratorReaches.test_no_module_from_the_tree_after_the_generator', 'check.py',
     '    WATCH["path"] = close_path()', '    WATCH["path"] = []'),
    ("A: the gate's own directory not watched", 'WhatTheGeneratorReaches.test_a_hostile_generator_changes_only_the_line_that_names_it', 'check.py',
     '        bad = own_changes(WATCH["before"], own_marks())\n        if bad:', '        bad = own_changes(WATCH["before"], own_marks())\n        if False:'),
    ("A: names added at the tree's top not named", 'WhatTheGeneratorReaches.test_own_changes_are_named', 'check.py',
     '        bad.append("added %s at the tree\'s top" % name)', '        pass'),
    ('B: 5a passes on any fault of the control', 'ThirdRound.test_5a_passes_only_by_a_late_decision', 'check.py',
     '                    if cc["faults"]:', '                    if False:'),
    ('B: a flat ladder not named', 'ThirdRound.test_5a_with_a_flat_ladder_is_named', 'check.py',
     '        elif not fit[0] > 0:', '        elif False:'),
    ("B: 5a's stretched instance always on the positive side", 'ThirdRound.test_5a_of_the_worse_side_either_way', 'check.py',
     '    xs = xp if sign > 0 else xn', '    xs, sign = xp, 1'),
    ('C: check 4 without the tone', 'Options.test_the_tone_is_in_every_deck_that_carries_a_tone_line', 'check.py',
     'locked=None if ph is None else (su.tone_amp, su.tone_ghz, ph))', 'locked=None)'),
    ('D: authority values not held to their ranges', 'ThirdRound.test_wf2bs_values_are_named', 'check.py',
     '        if not ok:\n            bad.append("authority.json %s is %s: it must be', '        if False:\n            bad.append("authority.json %s is %s: it must be'),
    ('D: the edge of search not held below the reach', 'ThirdRound.test_values_held_to_one_another', 'check.py',
     '        if not vals["offset.edge_of_search_mv"] < vals["offset.reach_mv"]:', '        if False:'),
    ('D: a refused command line left to argparse', 'ThirdRound.test_options_that_are_not_whole_numbers_end_on_the_gates_lines', 'check.py',
     '        raise Stop("the command line was refused: %s" % message)', '        argparse.ArgumentParser.error(self, message)'),
    ('D: a crossing at its own edge judged by rounding', 'ThirdRound.test_a_crossing_at_its_own_edge_is_judged_alike_at_every_cycle', 'check.py',
     '                if min(th, tl) * 1e12 - clock.edge_at(n) < -EDGE_TOL_PS:', '                if min(th, tl) * 1e12 - clock.edge_at(n) < -0.001 * 1e6:'),
    ('D: a hold read not made raises', 'ThirdRound.test_a_read_not_made_is_named', 'check.py',
     '            hp, hn = m.get("g_h%d_%d_p" % (k, n)), m.get("g_h%d_%d_n" % (k, n))\n            if hp is None or hn is None:', '            hp, hn = m["g_h%d_%d_p" % (k, n)], m["g_h%d_%d_n" % (k, n)]\n            if False:'),
    ('D: too few offsets divide by zero', 'ThirdRound.test_too_few_offsets_are_named', 'check.py',
     '    if n < 2:\n        raise Stop(', '    if False:\n        raise Stop('),
    ("GF2R3/GF2R4: 5a takes a wrong decision (fully the wrong way after a cycle not valid) as not moved yet", 'ThirdRound.test_5a_a_decision_not_made_within_its_period_is_late_and_one_made_the_wrong_way_is_not', 'check.py',
     '            elif any(h <= lo_l and l >= hi_l for h, l in ((dh, dl), (hh, hl))) and not prev_ok(r, k, n, signs, m, hi_l, lo_l):', '            elif False:'),
    ("GF2R3/GF2R4: 5a takes a missing crossing valid at the deadline as late", 'ThirdRound.test_5a_passes_only_by_a_late_decision', 'check.py',
     '                elif small and not crossed:', '                elif False:'),
    ("GF2R3/GF2R4: 5a takes a cycle not decided by the next edge as a fault", 'ThirdRound.test_5a_a_decision_not_made_within_its_period_is_late_and_one_made_the_wrong_way_is_not', 'check.py',
     '                r["never"] += 1', '                bad.append("%s: no decision by the next edge" % at)'),
    # GF2R4 (brief-GF2R4.md): WF2c's twenty-one, and GF2R4's own
    ('WF2c M1: the wrong way looked for only before the next edge, not at the deadline', 'FourthRound.test_cc_fully_the_wrong_way_after_a_cycle_not_valid_is_a_wrong_decision', 'check.py',
     'for h, l in ((dh, dl), (hh, hl))) and not prev_ok(', 'for h, l in ((hh, hl),)) and not prev_ok('),
    ("WF2c M2: the control's cycles read in case 0 only", 'FourthRound.test_cc_every_case_is_read', 'check.py',
     '    for k in range(len(su.offsets)):\n        for n, v in enumerate(vals):\n            r["n"] += 1', '    for k in range(1):\n        for n, v in enumerate(vals):\n            r["n"] += 1'),
    ('WF2c M3: the wrong way strict at the thresholds', 'FourthRound.test_cc_fully_the_wrong_way_after_a_cycle_not_valid_is_a_wrong_decision', 'check.py',
     'elif any(h <= lo_l and l >= hi_l for h, l in ((dh, dl), (hh, hl)))', 'elif any(h < lo_l and l > hi_l for h, l in ((dh, dl), (hh, hl)))'),
    ('WF2c M4: the tie taken by the negative side', 'FourthRound.test_5a_on_a_tie_takes_the_positive_side', 'check.py',
     'max(fits, key=lambda x: x[0])', 'max(fits[::-1], key=lambda x: x[0])'),
    ('WF2c M5: the agreement band strict at its edge', 'FourthRound.test_agrees_at_the_band_on_both_sides', 'check.py',
     '    return min(times) - within * tau <= t1 and', '    return min(times) - within * tau < t1 and'),
    ('WF2c M6: the fallback only above the smallest, not at it', 'FourthRound.test_place_control_at_each_bound', 'check.py',
     '    if dc >= A:', '    if dc > A:'),
    ('WF2c M7: the floor a tenth of its value', 'FourthRound.test_under_floor_at_the_floor', 'check.py',
     '    return dc < floor\n', '    return dc < floor / 10\n'),
    ('WF2c M8: valid at the deadline judged by the high output only', 'FourthRound.test_cc_not_moved_yet_at_each_level_after_a_decision_of_each_sign', 'check.py',
     '            valid = dh >= hi_l and dl <= lo_l', '            valid = dh >= hi_l'),
    ("WF2c M9: the hold read's low threshold strict", 'ThirdRound.test_hold_thresholds_at_equality', 'check.py',
     '                if not (hhi >= hi_l and hlo <= lo_l):', '                if not (hhi >= hi_l and hlo < lo_l):'),
    ("WF2c M10: a crossing before its own edge no fault in 5a's cycles", 'FourthRound.test_cc_other_faults', 'check.py',
     '                    elif min(th, tl) * 1e12 - clock.edge_at(n) < -EDGE_TOL_PS:', '                    elif False:'),
    ("WF2c W1: the watch's hash a constant", 'FourthRound.test_the_watch_hashes_whole_files', 'check.py',
     '    return "%s size %d sha256 %s" % (head, st.st_size, h.hexdigest()), None', '    return "%s size %d sha256 %s" % (head, st.st_size, "x"), None'),
    ("WF2c W2: inside_tree takes the tree's root only", 'FourthRound.test_inside_tree_takes_every_directory_of_the_tree', 'check.py',
     '    return a == ROOT or a.startswith(ROOT.rstrip(os.sep) + os.sep)', '    return a == ROOT'),
    ("WF2c C1: check 4's line strict at 0.7071", 'FourthRound.test_meets_3db_at_its_line', 'check.py',
     '    return ratio >= line', '    return ratio > line'),
    ("WF2c C2: check 4's aperture reported at the best phase", 'FourthRound.test_check_4_reports_the_aperture_at_the_worst_phase', 'check.py',
     '                if worst4 is None or ratio < worst4[0]:', '                if worst4 is None or ratio > worst4[0]:'),
    ("WF2c C3: every check-4 deck's tone held at 0 deg", 'Options.test_the_tone_is_in_every_deck_that_carries_a_tone_line', 'check.py',
     'locked=None if ph is None else (su.tone_amp, su.tone_ghz, ph))', 'locked=None if ph is None else (su.tone_amp, su.tone_ghz, 0))'),
    ("WF2c A1 (the relation taken out, GF2R4 E): valid_low's range widened to meet valid_high's", 'FourthRound.test_the_valid_levels_cannot_meet', 'check.py',
     '"resolve.valid_low_of_supply": ("num", ("(", 0.0), ("[", 0.4),', '"resolve.valid_low_of_supply": ("num", ("(", 0.0), ("[", 0.7),'),
    ("WF2c A2: the ladder's length against fit_min_points not held", 'FourthRound.test_ladder_of_too_few_inputs_is_named', 'check.py',
     '        if len(set(lad)) != len(lad) or len(lad) < vals["regeneration.fit_min_points"]:', '        if len(set(lad)) != len(lad):'),
    ("WF2c A3: the hold read's range widened to 5", 'FourthRound.test_named_ends_as_written', 'check.py',
     '("num", ("[", 0.5), ("[", 4.0), "at 0.5 edge times', '("num", ("[", 0.5), ("[", 5.0), "at 0.5 edge times'),
    ("WF2c A4: the tone offsets' upper end made inclusive", 'FourthRound.test_named_ends_as_written', 'check.py',
     '"tone.offsets_deg.6g0": ("nums", ("[", 0), ("(", 360)', '"tone.offsets_deg.6g0": ("nums", ("[", 0), ("[", 360)'),
    ('WF2c P1: --jobs 0 accepted', 'FourthRound.test_the_command_line_takes_whole_options_and_ascii_digits_once', 'check.py',
     '    if args.jobs < 1:', '    if args.jobs < 0:'),
    ("WF2c O1: sigma's upper bound with n, not n - 1, degrees", 'FourthRound.test_sigma_bound_has_n_minus_one_degrees', 'check.py',
     '    up = s * math.sqrt((n - 1) / chi)', '    up = s * math.sqrt(n / chi)'),
    ('A: a cycle made in time and not held counted late', 'FourthRound.test_cc_made_in_time_and_not_held_is_a_fault_and_late_is_counted', 'check.py',
     '                if tc <= su.td:', '                if False:'),
    ('A: a crossing missing though the decision stands before the next edge taken as not moved', 'FourthRound.test_cc_other_faults', 'check.py',
     '            elif held_right:\n                bad.append(', '            elif False:\n                bad.append('),
    ('A: a full-swing control cycle not valid let through', 'FourthRound.test_cc_other_faults', 'check.py',
     '            if not small:\n                bad.append(', '            if False:\n                bad.append('),
    ('A: a read that is not a number not judged', 'FourthRound.test_cc_reads_are_judged_whenever_they_are_read', 'check.py',
     '                elif not (math.isfinite(a) and math.isfinite(b)):\n                    broken = "%s: an output %s is not a finite number" % (at, what)', '                elif False:\n                    broken = "%s: an output %s is not a finite number" % (at, what)'),
    ("A: 'every one of the small-input cycles is late' printed always", 'FourthRound.test_5a_with_one_cycle_late_in_sixty_four_names_the_counts_only', 'check.py',
     'if cc["invalid"] == cc["small"] else ""', 'if True else ""'),
    ('B: compiled files and __pycache__ left out of the watch', 'FourthRound.test_the_watch_names_compiled_files_directories_links_and_the_inputs', 'check.py',
     '            dirs.sort()\n            for n in sorted(dirs + names):', '            dirs[:] = sorted(x for x in dirs if x != "__pycache__")\n            for n in sorted(dirs + names):'),
    ('B: spec/ not watched', 'FourthRound.test_the_watch_names_compiled_files_directories_links_and_the_inputs', 'check.py',
     'WATCHED = ("spec", "sim")', 'WATCHED = ("sim",)'),
    ('B: a name removed at the top not named', 'FourthRound.test_the_watch_names_compiled_files_directories_links_and_the_inputs', 'check.py',
     '        bad.append("removed %s at the tree\'s top" % name)', '        pass'),
    ("B: the top's files not hashed", 'FourthRound.test_the_watch_names_compiled_files_directories_links_and_the_inputs', 'check.py',
     '    for n in top:\n        mark(os.path.join(ROOT, n))', '    for n in top:\n        pass'),
    ('LINUX B: a dangling link opened', 'FourthRound.test_the_watch_names_compiled_files_directories_links_and_the_inputs', 'check.py',
     '        return head + " to " + os.readlink(q), None', '        return head + " to " + io.open(q).read(), None'),
    ("B: the watch's line silent on a later run", 'WhatTheGeneratorReaches.test_a_hostile_generator_changes_only_the_line_that_names_it', 'check.py',
     '"stands, nor of a later run in this tree started directly (gates/run compares every file of the tree outside build/ after each "', '"stands "'),
    ("LINUX C: the generator's session not killed", 'FourthRound.test_no_process_of_the_generator_outlives_it', 'check.py',
     '                    left = end_processes(p, before, all_new=all_new)', '                    left = []'),
    ("D: -h and --help printing argparse's usage", 'FourthRound.test_the_command_line_takes_whole_options_and_ascii_digits_once', 'check.py',
     'Parser(description="The gate of parcel F2.", add_help=False, allow_abbrev=False)', 'Parser(description="The gate of parcel F2.", allow_abbrev=False)'),
    ('D: prefixes of options taken', 'FourthRound.test_the_command_line_takes_whole_options_and_ascii_digits_once', 'check.py',
     'add_help=False, allow_abbrev=False)', 'add_help=False)'),
    ("D: any script's digits taken as a number", 'FourthRound.test_the_command_line_takes_whole_options_and_ascii_digits_once', 'check.py',
     '    if not (text and all(c in "0123456789" for c in text)):', '    if not text.isdigit():'),
    ('D: an option given twice taken', 'FourthRound.test_the_command_line_takes_whole_options_and_ascii_digits_once', 'check.py',
     '    if twice:\n        raise Stop(', '    if False:\n        raise Stop('),
    ('E: an offset count the table does not hold let through', 'FourthRound.test_the_offset_count_is_the_tables', 'check.py',
     '        if n_off != 40:', '        if False:'),
    ('E: one held phase let through', 'FourthRound.test_locked_phases_are_four_or_more_all_different', 'check.py',
     '        if len(lp) < 4 or len(set(lp)) != len(lp) or circle_gap(lp) > 90.0:', '        if len(lp) < 1 or len(set(lp)) != len(lp):'),
    ('E: four held phases, not all different, let through', 'FifthRound.test_locked_phases_spread_round_the_circle', 'check.py',
     '        if len(lp) < 4 or len(set(lp)) != len(lp) or circle_gap(lp) > 90.0:', '        if len(lp) < 4 or circle_gap(lp) > 90.0:'),
    ('A: the previous cycle taken as valid on its high output only', 'FourthRound.test_prev_ok_takes_the_previous_cycle_valid_its_own_way_only', 'check.py',
     '    return hi >= hi_l and lo <= lo_l\n', '    return hi >= hi_l\n'),
    ('B: an entry removed below the top not named', 'FourthRound.test_the_watch_hashes_whole_files', 'check.py',
     '            bad.append("removed %s" % name)', '            pass'),
    ('F: two instances exactly same_within_mv apart taken as different', 'ThirdRound.test_the_same_is_a_distance_not_a_rounding_step', 'check.py',
     '    varied = s > 0 and all(b - a > q for a, b in zip(so, so[1:]))', '    varied = s > 0 and all(b - a >= q for a, b in zip(so, so[1:]))'),
    ('D: an empty number taken', 'FourthRound.test_the_command_line_takes_whole_options_and_ascii_digits_once', 'check.py',
     '    if not (text and all(c in "0123456789" for c in text)):', '    if not all(c in "0123456789" for c in text):'),
    # ---- GF2R5 (brief-GF2R5.md): WF2d's breaks and this round's own
    ("WF2d-1: made in time judged strictly before the line", 'FifthRound.test_cc_made_in_time_at_the_line_exactly', 'check.py',
     '                if tc <= su.td:', '                if tc < su.td:'),
    ("WF2d-2: 'every one' printed at one short of every small cycle", 'FifthRound.test_5a_every_one_only_when_every_small_cycle_is_not_valid', 'check.py',
     'if cc["invalid"] == cc["small"] else ""', 'if cc["invalid"] >= cc["small"] - 1 else ""'),
    ("WF2d-3: not held judged on small cycles only", 'FourthRound.test_cc_other_faults', 'check.py',
     '                if not held_right:\n                    bad.append("%s: valid at the deadline, not held', '                if small and not held_right:\n                    bad.append("%s: valid at the deadline, not held'),
    ("WF2d-4: made in time judged by the earlier crossing", 'FifthRound.test_cc_one_crossing_in_time_and_one_late_is_late', 'check.py',
     '                tc = max(th, tl) * 1e12 - clock.edge_at(n)', '                tc = min(th, tl) * 1e12 - clock.edge_at(n)'),
    ("WF2d-6: the watch hashes the first MiB only", 'FourthRound.test_the_watch_hashes_whole_files', 'check.py',
     '            for block in iter(lambda: f.read(1 << 20), b""):\n                h.update(block)', '            h.update(f.read(1 << 20))'),
    ("LINUX WF2d-7: links at the top not marked", 'FifthRound.test_the_watch_names_replacements_links_on_its_bases_modes_and_times', 'check.py',
     '    for n in top:\n        mark(os.path.join(ROOT, n))', '    for n in top:\n        if not os.path.islink(os.path.join(ROOT, n)):\n            mark(os.path.join(ROOT, n))'),
    ("LINUX WF2d-8: a link marked by its kind alone, not its target", 'FifthRound.test_the_watch_names_replacements_links_on_its_bases_modes_and_times', 'check.py',
     '        return head + " to " + os.readlink(q), None', '        return "a symbolic link", None'),
    ("LINUX WF2d-9: one round of looking and killing", 'FifthRound.test_no_process_of_the_generator_is_alive_when_the_gate_goes_on', 'check.py',
     '        time.sleep(0.01)\n    return sorted(found)', '        break\n    return sorted(found)'),
    ("WF2d-10: what a look finds is not recorded", 'HoldsWhatTheGateDoes.test_a_process_left_by_the_generator_is_refused_and_killed', 'check.py',
     '        found.update(now)\n        if p.poll() is None:', '        pass\n        if p.poll() is None:'),
    ("LINUX WF2d-11: the generator not in its own session", 'FifthRound.test_the_generator_runs_in_its_own_session_and_its_exit_code_is_held', 'check.py',
     'stderr=subprocess.STDOUT, start_new_session=True)', 'stderr=subprocess.STDOUT, start_new_session=False)'),
    ("LINUX B: the generator's exit code not held", 'FifthRound.test_the_generator_runs_in_its_own_session_and_its_exit_code_is_held', 'check.py',
     '    if code != 0:', '    if False:'),
    ("WF2d-12: --jobs given twice taken", 'FifthRound.test_the_command_line_refuses_jobs_twice_and_a_digit_of_another_script', 'check.py',
     'for a in argv if a.startswith("-") and not a.lstrip("-").isdigit()]', 'for a in argv if a.startswith("-") and not a.lstrip("-").isdigit() and not a.startswith("--jobs")]'),
    ("WF2d-13: the last digit held by isdigit", 'FifthRound.test_the_command_line_refuses_jobs_twice_and_a_digit_of_another_script', 'check.py',
     '    if not (text and all(c in "0123456789" for c in text)):', '    if not (text and all(c in "0123456789" for c in text[:-1]) and text[-1:].isdigit()):'),
    ("WF2d-14: the offset count any multiple of 40", 'FifthRound.test_the_offset_count_is_40_and_no_multiple_of_it', 'check.py',
     '        if n_off != 40:', '        if n_off % 40:'),
    ("A: the control's cycles classed by their sign against zero", 'FifthRound.test_the_ladder_and_5a_about_each_balance_point', 'check.py',
     '                    cc = control_cycles(su, mc, vals, su.fast, signs=control_signs(su))', '                    cc = control_cycles(su, mc, vals, su.fast)'),
    ("A: the ladder's crossings asked by sign against zero", 'FifthRound.test_the_ladder_and_5a_about_each_balance_point', 'check.py',
     '            l, _, o = resolve_measures(su, k, vals, c, signs=[-sign, sign])', '            l, _, o = resolve_measures(su, k, vals, c)'),
    ("A: the control deck's crossings asked by sign against zero", 'FifthRound.test_the_ladder_and_5a_about_each_balance_point', 'check.py',
     '        l, a, o = resolve_measures(su, k, vals, su.fast, signs=control_signs(su))', '        l, a, o = resolve_measures(su, k, vals, su.fast)'),
    ("A: the stretched control's crossings asked by sign against zero", 'FifthRound.test_the_ladder_and_5a_about_each_balance_point', 'check.py',
     '        l, _, o = resolve_measures(su, k, sv, su.slow, signs=[-sign, sign])', '        l, _, o = resolve_measures(su, k, sv, su.slow)'),
    ("A: resolve_measures ignores the decisions it is given", 'FifthRound.test_crossings_are_asked_by_the_decision_not_the_sign_against_zero', 'check.py',
     '    signs = [1 if v > 0 else -1 for v in values] if signs is None else signs\n    lines, asked, opt = [], [], []', '    signs = [1 if v > 0 else -1 for v in values]\n    lines, asked, opt = [], [], []'),
    ("A: a balance point beyond the offset line let through", 'FifthRound.test_a_balance_point_at_or_beyond_the_offset_line_is_a_fail_by_name', 'check.py',
     'max(abs(xp), abs(xn)) >= line_v:', 'max(abs(xp), abs(xn)) >= 1.0:'),
    ("A: a balance point at the offset line taken as inside it", 'FifthRound.test_a_balance_point_at_or_beyond_the_offset_line_is_a_fail_by_name', 'check.py',
     'max(abs(xp), abs(xn)) >= line_v:', 'max(abs(xp), abs(xn)) > line_v:'),
    ("A: the balance search's reach not held past the offset line", 'FifthRound.test_the_balance_search_must_reach_past_the_offset_line', 'check.py',
     '    if not reach_all > L["offset_three_sigma_inside_mv"]:', '    if False:'),
    ("A: crossed late and not held counted later", 'FifthRound.test_cc_crossed_late_and_not_held_is_a_fault', 'check.py',
     '                elif tc <= hold_rel and not held_right:', '                elif False:'),
    ("A: the stretched line lets a control resolving at the line pass", 'FifthRound.test_the_stretched_line_lies_after_the_line', 'check.py',
     '    return t1 > td', '    return t1 >= td'),
    ("A: the stretched line not held after the line", 'FifthRound.test_a_fallback_control_that_resolves_in_time_fails', 'check.py',
     '                        agree = near and after_line(t1, su.td)', '                        agree = near'),
    ("A: the hold read not held after the deadline", 'FifthRound.test_the_hold_read_must_come_after_the_deadline', 'check.py',
     '    if not hold_rel > opts["resolve_ps"]:', '    if False:'),
    ("LINUX B: a stopped process counted dead", 'FifthRound.test_no_process_of_the_generator_is_alive_when_the_gate_goes_on', 'check.py',
     '    return f is not None and f[0] not in ("Z", "X", "x")', '    return f is not None and f[0] in ("R", "S", "D")'),
    ("LINUX B: a PID taken again not looked at", 'FifthRound.test_a_pid_taken_again_is_looked_at_and_one_kept_is_not', 'check.py',
     'for x, start in pids().items() if (x not in before or before[x] != start) and', 'for x, start in pids().items() if x not in before and'),
    ('B: a process listed and gone before its start time was read not counted new', 'FifthRound.test_a_process_that_ended_between_two_looks_keeps_the_gate_looking', 'check.py',
     'for x, start in pids().items() if (x not in before or before[x] != start) and', 'for x, start in pids().items() if before.get(x) != start and'),
    ("B: past the time, the processes left not named", 'FifthRound.test_looking_stops_at_its_time_by_name', 'check.py',
     'still alive (%s)" % (len(living), first_five(living))', 'still alive (%s)" % (len(living), "...")'),
    ("B: processes alive past the time let through", 'FifthRound.test_a_process_still_alive_past_the_time_is_a_refusal_of_the_generator', 'check.py',
     '                except Left as exc:\n                    raise nl.Refused(str(exc))', '                except Left as exc:\n                    left = []'),
    ("LINUX C: no signal handled", 'FifthRound.test_a_signal_from_the_generator_ends_on_the_gates_lines', 'check.py',
     '                for name in CAUGHT_SIGNALS:\n                    num = getattr(signal, name, None)', '                for name in ():\n                    num = getattr(signal, name, None)'),
    ("C: an exception that is no error escapes", 'FifthRound.test_an_exception_that_is_no_error_ends_on_the_gates_lines', 'check.py',
     '        except BaseException as exc:                     # KeyboardInterrupt and the like: still the gate\'s own lines\n            code = stopped("the gate was stopped: %s %s" % (type(exc).__name__, exc))\n', ''),
    ("LINUX C: what is not a regular file looked at only once opened", 'FifthRound.test_sampler_spice_that_is_no_regular_file_is_refused_by_name', 'check.py',
     '        if not stat.S_ISREG(st.st_mode):\n            raise NotRegular(', '        if False:\n            raise NotRegular('),
    ("LINUX C: the watch opens a FIFO, a socket or a device", 'FifthRound.test_the_watch_opens_no_fifo_socket_or_unreadable_file_at_the_top_or_under_spec', 'check.py',
     '    if not stat.S_ISREG(st.st_mode):\n        return head, "%s is %s: the gate opens no such entry"', '    if False:\n        return head, "%s is %s: the gate opens no such entry"'),
    ("LINUX C: what the watch refuses before the run let through", 'FifthRound.test_a_fifo_in_the_watched_places_before_the_run_stops_the_gate_by_name', 'check.py',
     '    if WATCH["before"][2]:', '    if False:'),
    ("LINUX C: what the watch refuses after the run not named", 'FifthRound.test_the_watch_opens_no_fifo_socket_or_unreadable_file_at_the_top_or_under_spec', 'check.py',
     '        bad += [x for x in now[2] if x not in (before[2] if len(before) > 2 else [])]', '        pass'),
    ("LINUX D: the top's directories not marked", 'FifthRound.test_the_watch_names_replacements_links_on_its_bases_modes_and_times', 'check.py',
     '    for n in top:\n        mark(os.path.join(ROOT, n))', '    for n in top:\n        if os.path.islink(os.path.join(ROOT, n)) or not os.path.isdir(os.path.join(ROOT, n)):\n            mark(os.path.join(ROOT, n))'),
    ("LINUX D: the steps from the top to each base not marked", 'FifthRound.test_the_watch_names_replacements_links_on_its_bases_modes_and_times', 'check.py',
     '    for q in steps:\n        mark(q)', '    for q in []:\n        mark(q)'),
    ("LINUX D: a file's mode and change time left out of its mark", 'FifthRound.test_the_watch_names_replacements_links_on_its_bases_modes_and_times', 'check.py',
     '% (kind, stat.S_IMODE(st.st_mode), st.st_mtime_ns, st.st_ctime_ns)', '% (kind, 0, st.st_mtime_ns, 0)'),
    ("LINUX D: a file's times left out of its mark", 'FifthRound.test_the_watch_names_replacements_links_on_its_bases_modes_and_times', 'check.py',
     '% (kind, stat.S_IMODE(st.st_mode), st.st_mtime_ns, st.st_ctime_ns)', '% (kind, stat.S_IMODE(st.st_mode), 0, 0)'),
    ("F: a rate that names nothing taken by the settings check", 'FifthRound.test_rates_that_name_nothing_are_refused_before_anything_runs', 'check.py',
     '        if rate not in auth["tone"]["offsets_deg"] or not number(', '        if False and not number('),
    ("F: tone offsets equal or fewer than four taken", 'FifthRound.test_tone_offsets_are_four_or_more_all_different', 'check.py',
     '            if len(offs) < 4 or len(set(offs)) != len(offs):', '            if len(offs) < 1:'),
    ("F: held phases distinct, not spread", 'FifthRound.test_locked_phases_spread_round_the_circle', 'check.py',
     '        if len(lp) < 4 or len(set(lp)) != len(lp) or circle_gap(lp) > 90.0:', '        if len(lp) < 4 or len(set(lp)) != len(lp):'),
    ("F: an end of AUTH_RANGES moved", 'FifthRound.test_the_ranges_ends_as_written_here', 'check.py',
     '"regeneration.balance_steps": ("int", ("[", 1), ("[", 30)', '"regeneration.balance_steps": ("int", ("[", 1), ("[", 31)'),
    ("B: a look that lists a process gone or a zombie ends the looking", 'FifthRound.test_a_process_that_ended_between_two_looks_keeps_the_gate_looking', 'check.py',
     '        if not (now or ended or unread) and p.poll() is not None:', '        if not now and p.poll() is not None:'),
    ("LINUX B: the gate not the subreaper of the generator's orphans", 'FifthRound.test_an_orphan_of_the_generator_becomes_the_gates_child', 'check.py',
     '    whole = subreaper()\n', '    whole = True\n'),
    ("LINUX C: a signal blocked when the gate starts left blocked", 'FifthRound.test_the_gate_starts_with_none_of_its_signals_blocked', 'check.py',
     '    if hasattr(signal, "pthread_sigmask"):         # none of them blocked', '    if False:         # none of them blocked'),
    # GF2R6 (brief-cellgates.md)
    ("GF2R6: a stub's mismatch coefficient typed in, not the authority's", 'SixthRound.test_the_stubs_size_from_the_profiles_delay_and_the_authoritys_three_figures',
     'stubs/pass/generate.py', 'dev["min_l_um"], dev["min_w_um"], dev["vth_mismatch_mv_um"]', 'dev["min_l_um"], dev["min_w_um"], 3.5'),
    ("GF2R6: a stub's figures used for any kit", 'SixthRound.test_the_stubs_size_from_the_profiles_delay_and_the_authoritys_three_figures',
     'stubs/pass/generate.py', '    if kit != d["kit"]:', '    if False:'),
    ("GF2R6: a kept run made on another profile", 'SixthRound.test_every_kept_run_is_on_the_real_profile', 'controls/pass.txt',
     'profile: profiles/ihp-sg13g2.json', 'profile: profiles/other.json'),
    ("GF2R6: 5a's control held to the fit through the whole ladder again", 'FourthRound.test_5a_takes_a_ladder_that_is_not_straight', 'check.py',
     '    times = [above[1]] + ([below[1]] if below is not None else [])', '    times = [448.8]'),
    ("GF2R6: 5a's late end not held", 'ThirdRound.test_5a_agreement_on_both_sides', 'check.py',
     '(below is None or t1 <= max(times) + within * tau)', 'True'),
    ("GF2R6: 5a's late end strict at its edge", 'FourthRound.test_agrees_at_the_band_on_both_sides', 'check.py',
     '(below is None or t1 <= max(times) + within * tau)', '(below is None or t1 < max(times) + within * tau)'),
    ("GF2R6: 5a's nearest input below not the nearest", 'FourthRound.test_the_two_measured_inputs_around_the_control', 'check.py',
     '    return above[0], (below[-1] if below else None)', '    return above[0], (below[0] if below else None)'),
    ("GF2R6: 0d compares spellings again", 'SixthRound.test_a_size_spelled_another_way_is_no_change_of_size', 'check.py',
     '"%.9g" % nl.scaled(params[key]) if key in params', 'params[key] if key in params'),
    ("GF2R6: 0d lets a respelled size pass", 'SixthRound.test_0d_refuses_sizes_that_only_change_their_spelling', 'check.py',
     '"%.9g" % nl.scaled(params[key]) if key in params', 'params[key] if key in params'),
    ("GF2R6: an absent m not the kit's 1", 'SixthRound.test_a_size_spelled_another_way_is_no_change_of_size', 'check.py',
     'value("m", "1")', 'value("m", "2")'),
    ("LINUX GF2R6: a process that is not the generator's taken for it", 'SixthRound.test_a_process_that_is_not_the_generators_is_left_alone', 'check.py',
     '        if f[2] <= 0:\n            return False', '        if f[2] <= 0:\n            return True'),
    ("GF2R6: a line of parents that was cut read as the gate's", 'SixthRound.test_whose_a_process_is_by_its_line_of_parents', 'check.py',
     '        if f is None:\n            return None\n        if f[2] == os.getpid():', '        if f is None:\n            return True\n        if f[2] == os.getpid():'),
    ("GF2R6: a process whose line was cut passed over", 'SixthRound.test_a_process_whose_line_was_cut_is_looked_at_again_and_not_killed', 'check.py',
     '    new = [x for x in new if ours[x] is not False]', '    new = [x for x in new if ours[x]]'),
    ("GF2R6: a process whose line was cut killed at once", 'SixthRound.test_a_process_whose_line_was_cut_is_looked_at_again_and_not_killed', 'check.py',
     '    now = sorted(x for x in new if ours[x] and alive(x))', '    now = sorted(x for x in new if alive(x))'),
    ("GF2R6: a gate that is not the subreaper still trusts the lines of parents", 'SixthRound.test_every_new_process_counts_where_the_gate_is_not_the_subreaper',
     'check.py', 'left_to_end_s, not whole)', 'left_to_end_s, False)'),
    ("LINUX GF2R6: the generator waited on by Popen.wait again", 'SeventhRound.test_two_signals_at_any_moment_of_the_generators_run_leave_nothing_of_it_alive', 'check.py',
     '            timed_out = not wait_for(p, timeout)', '            p.wait(timeout=timeout)'),
    ("GF2R6: the wait without its time limit", 'SixthRound.test_the_wait_ends_at_its_time', 'check.py',
     'or time.monotonic() > t_end:\n            return False', 'or time.monotonic() > t_end + 6:\n            return False'),
    ("GF2R6: a seed drawn twice", 'SixthRound.test_the_seeds_of_a_run_are_all_different', 'check.py',
     '        if s not in seeds:', '        if True:'),
    ("GF2R6: a seed range too small taken", 'SixthRound.test_the_seeds_of_a_run_are_all_different', 'check.py',
     '        if hi_s - lo_s + 1 < vals["offset.seed_count"]:', '        if False:'),
    # GF2R6's mends (brief-GF2R6-mends.md), part A
    ('LINUX a signal raised though a hold is on', 'SeventhRound.test_two_signals_at_any_moment_of_the_generators_run_leave_nothing_of_it_alive', 'check.py',
     '    if not SIGNALS["held"]:\n        signal_taken()', '    signal_taken()'),
    ("LINUX the hold on the reaping only, not on the generator's start and wait", 'SeventhRound.test_two_signals_at_any_moment_of_the_generators_run_leave_nothing_of_it_alive', 'check.py',
     '            p = subprocess.Popen(cmd, cwd=ROOT,', '            SIGNALS["held"] -= 1\n            p = subprocess.Popen(cmd, cwd=ROOT,'),
    ('LINUX a signal kept, and the wait not ended by it', 'SeventhRound.test_two_signals_at_any_moment_of_the_generators_run_leave_nothing_of_it_alive', 'check.py',
     '        if SIGNALS["first"] is not None or time.monotonic() > t_end:', '        if time.monotonic() > t_end:'),
    ('LINUX a signal kept, and the time given to the helpers not ended by it', 'SeventhRound.test_two_signals_at_any_moment_of_the_generators_run_leave_nothing_of_it_alive', 'check.py',
     '    while time.monotonic() < t_end and SIGNALS["first"] is None:', '    t_end += 12\n    while time.monotonic() < t_end:'),
    ('LINUX a signal kept is never raised', 'SeventhRound.test_two_signals_at_any_moment_of_the_generators_run_leave_nothing_of_it_alive', 'check.py',
     '        signal_taken("" if exc is None else "; before that: %s" % exc)\n', ''),
    ('LINUX the last signal named, not the first', 'SeventhRound.test_two_signals_at_any_moment_of_the_generators_run_leave_nothing_of_it_alive', 'check.py',
     '    if SIGNALS["first"] is None:\n        SIGNALS["first"] = num\n', '    SIGNALS["first"] = num\n'),
    ('LINUX a second signal raised again', 'SeventhRound.test_a_signal_once_raised_is_not_raised_again', 'check.py',
     '    if SIGNALS["raised"]:\n        return\n', ''),
    ('LINUX a signal as another fault is written escapes', 'SeventhRound.test_a_signal_once_raised_is_not_raised_again', 'check.py',
     '        try:\n            code = stopped(str(exc))\n        except Exception:                 # full, its reader gone, or closed before the gate began (sys.stdout is then None)\n            code = 1\n', '        raise\n'),
    ('LINUX a signal whose exception was lost forgotten at the verdict', 'SeventhRound.test_a_signal_whose_exception_was_lost_still_ends_the_gate', 'check.py',
     '    signal_taken()\n    fails = sum(', '    fails = sum('),
    ('LINUX a signal whose exception was lost forgotten at the decks', 'SeventhRound.test_a_signal_whose_exception_was_lost_still_ends_the_gate', 'check.py',
     '    signal_taken()\n    to = su.auth', '    to = su.auth'),
    ('LINUX a signal that waited blocked raised before the gate can write its lines', 'SeventhRound.test_a_signal_that_waited_blocked_ends_the_gate_at_its_start', 'check.py',
     '    SIGNALS.update(held=0, first=None, raised=False)\n    saved = {}\n    try:\n        try:\n            with Held():\n', '    SIGNALS.update(held=0, first=None, raised=False)\n    saved = {}\n    for n in CAUGHT_SIGNALS:\n        signal.signal(getattr(signal, n), on_signal)\n    signal.pthread_sigmask(signal.SIG_UNBLOCK, [signal.SIGTERM])\n    try:\n        try:\n            with Held():\n'),
    ('LINUX the old handlers put back though the process ends', 'SeventhRound.test_signals_after_the_last_line_change_nothing', 'check.py',
     '        if not last:\n', '        if True:\n'),
    ("LINUX the gate's own command puts the old handlers back", 'SeventhRound.test_signals_after_the_last_line_change_nothing', 'check.py',
     'entry(sys.argv[1:], last=True)', 'entry(sys.argv[1:])'),
    ("LINUX the generator started with the gate's signals blocked", 'SeventhRound.test_the_generator_is_started_with_no_more_signals_blocked_than_the_gate', 'check.py',
     '            p = subprocess.Popen(cmd, cwd=ROOT,', '            signal.pthread_sigmask(signal.SIG_BLOCK, [signal.SIGUSR1])\n            p = subprocess.Popen(cmd, cwd=ROOT,'),
    ('a hold does not say what the code under it was ending on', 'SeventhRound.test_a_hold_says_what_the_code_under_it_was_ending_on', 'check.py',
     'signal_taken("" if exc is None else "; before that: %s" % exc)', 'signal_taken()'),
    ('LINUX what the generator started gets no time to end', 'SeventhRound.test_a_process_that_ends_by_itself_within_its_time_is_taken', 'check.py',
     '                    let_end(p, before, left_to_end_s, all_new)', '                    pass'),
    ('LINUX the time given waited out though nothing is left', 'SeventhRound.test_a_process_that_ends_by_itself_within_its_time_is_taken', 'check.py',
     '        if not any(look(p, before, all_new)):\n            return\n', '        look(p, before, all_new)\n'),
    ('LINUX a process alive past the time given let through', 'SeventhRound.test_a_process_that_ends_by_itself_within_its_time_is_taken', 'check.py',
     '    if left:\n        raise nl.Refused("the generator left', '    if False:\n        raise nl.Refused("the generator left'),
    ('LINUX the time given a hundredth of what it is', 'SeventhRound.test_the_helpers_of_pythons_own_modules_are_taken', 'check.py',
     '    t_end = time.monotonic() + within_s\n    while time.monotonic() < t_end and', '    t_end = time.monotonic() + within_s / 1000.0\n    while time.monotonic() < t_end and'),
    ('the time given typed in the code', 'SeventhRound.test_check_0_gives_the_generator_the_authoritys_times', 'check.py',
     'auth["interface"]["generator_timeout_s"], auth["interface"]["left_to_end_s"]', 'auth["interface"]["generator_timeout_s"], 2'),
    ('0d counts each cell once, however often it stands there', 'SeventhRound.test_0d_counts_the_sampler_as_laid_out_and_by_value', 'check.py',
     '                inner = done[model]\n', '                inner = {k: 0.0 if k in got else v for k, v in done[model].items()}\n'),
    ('0d takes the lines of the definitions, used or not', 'SeventhRound.test_0d_counts_the_sampler_as_laid_out_and_by_value', 'check.py',
     '    return done[top]\n', '    return {k: sum(d.get(k, 0.0) for d in done.values()) for d in done.values() for k in d}\n'),
    ('0d does not count the copies of m', 'SeventhRound.test_0d_counts_the_sampler_as_laid_out_and_by_value', 'check.py',
     ': float(value("m", "1"))}', ': 1.0}'),
    ('0d takes a changed number for no change', 'SeventhRound.test_0d_counts_the_sampler_as_laid_out_and_by_value', 'check.py',
     '        if max(na, nb) - same < 1e-6:', '        if set(a) == set(b):'),
    ("the generator's time by the clock on the wall", 'SeventhRound.test_a_wall_clock_that_is_set_moves_no_time_limit', 'check.py',
     'is not None or time.monotonic() > t_end:', 'is not None or time.time() > t_end:'),
    ('the time of the looking by the clock on the wall', 'SeventhRound.test_a_wall_clock_that_is_set_moves_no_time_limit', 'check.py',
     '        if time.monotonic() > t_end:\n            living', '        if time.time() > t_end:\n            living'),
    ('the time given to the helpers by the clock on the wall', 'SeventhRound.test_a_wall_clock_that_is_set_moves_no_time_limit', 'check.py',
     '    while time.monotonic() < t_end and SIGNALS["first"] is None:', '    while time.time() < t_end and SIGNALS["first"] is None:'),
    ('a line of parents never read named as a process alive', 'SeventhRound.test_what_keeps_the_gate_looking_is_named_for_what_it_is', 'check.py',
     '            if unread:\n', '            if False:\n'),
    ('the generator itself not counted among those alive', 'SeventhRound.test_what_keeps_the_gate_looking_is_named_for_what_it_is', 'check.py',
     '            living = now + ([p.pid] if p.poll() is None else [])', '            living = now'),
    ('every process named, not five', 'SeventhRound.test_what_keeps_the_gate_looking_is_named_for_what_it_is', 'check.py',
     '    return ", ".join(map(str, them[:5])) + (", ..." if len(them) > 5 else "")', '    return ", ".join(map(str, them))'),
    ("LINUX a file in the way of the generator's directory ends the run on an error", 'SeventhRound.test_what_an_earlier_run_left_in_the_way_is_taken_away_by_its_name', 'check.py',
     '    elif os.path.lexists(q):\n        os.remove(q)', '    elif False:\n        os.remove(q)'),
    ("LINUX a link in the way of the generator's output file written through", 'SeventhRound.test_what_an_earlier_run_left_in_the_way_is_taken_away_by_its_name', 'check.py',
     '        clear(out + ".stdout.txt")\n', ''),
    ('LINUX the second profile written through a link', 'SeventhRound.test_the_second_profile_is_written_through_no_link', 'check.py',
     '        clear(p2)\n', ''),
    ('check 4 silent on a point at the end of its search', 'SeventhRound.test_check_4_says_so_when_a_point_lies_at_the_end_of_its_search', 'check.py',
     'if abs(m["g_w%d" % k]) * 1000 > b["edge_of_search_mv"])', 'if False)'),
    ("check 4's end past what its search can reach taken", 'SeventhRound.test_check_4_says_so_when_a_point_lies_at_the_end_of_its_search', 'check.py',
     '        if not vals["bandwidth.edge_of_search_mv"] < b_all:', '        if False:'),
    # part C: what the two verifiers broke without a test failing
    ("the ladder's inputs about zero, not about the balance point", 'WhatNoTestHeld.test_every_rung_and_every_control_input_stands_about_its_own_sides_point', 'check.py',
     'vals = [-sign * su.full, x + sign * d]', 'vals = [-sign * su.full, sign * d]'),
    ("both ladders about the positive side's balance point", 'WhatNoTestHeld.test_every_rung_and_every_control_input_stands_about_its_own_sides_point', 'check.py',
     'for sign, x in ((1, xp), (-1, xn)):', 'for sign, x in ((1, xp), (-1, xp)):'),
    ("5a's negative input about the positive side's balance point", 'WhatNoTestHeld.test_every_rung_and_every_control_input_stands_about_its_own_sides_point', 'check.py',
     'vals += [su.full, xn - dc, -su.full, xp + dc]', 'vals += [su.full, xp - dc, -su.full, xp + dc]'),
    ("5a's positive input about the negative side's balance point", 'WhatNoTestHeld.test_every_rung_and_every_control_input_stands_about_its_own_sides_point', 'check.py',
     'vals += [su.full, xn - dc, -su.full, xp + dc]', 'vals += [su.full, xn - dc, -su.full, xn + dc]'),
    ("5a's stretched input about the other side's balance point", 'WhatNoTestHeld.test_every_rung_and_every_control_input_stands_about_its_own_sides_point', 'check.py',
     'xs = xp if sign > 0 else xn', 'xs = xn if sign > 0 else xp'),
    ("5a's neighbours without the ladder's first rung", 'WhatNoTestHeld.test_the_control_is_held_between_the_two_measured_inputs_next_to_it', 'check.py',
     'around(dc, rungs + [(su.A, tA)])', 'around(dc, rungs[1:] + [(su.A, tA)])'),
    ("5a's neighbours without the ladder's last rung", 'WhatNoTestHeld.test_the_control_is_held_between_the_two_measured_inputs_next_to_it', 'check.py',
     'around(dc, rungs + [(su.A, tA)])', 'around(dc, rungs[:-1] + [(su.A, tA)])'),
    ("5a's neighbours without the ladder's third rung", 'WhatNoTestHeld.test_the_control_is_held_between_the_two_measured_inputs_next_to_it', 'check.py',
     'around(dc, rungs + [(su.A, tA)])', 'around(dc, rungs[:2] + rungs[3:] + [(su.A, tA)])'),
    ("5a's neighbours without the smallest input", 'WhatNoTestHeld.test_the_control_is_held_between_the_two_measured_inputs_next_to_it', 'check.py',
     'around(dc, rungs + [(su.A, tA)])', 'around(dc, rungs + [(1.0, tA)])'),
    ('the balance search conditioned the same way as asked', 'WhatNoTestHeld.test_each_search_is_conditioned_the_way_its_line_says_and_as_the_inputs_change', 'check.py',
     'cond = [(2 * m, -sign * su.full)', 'cond = [(2 * m, sign * su.full)'),
    ("the balance search's conditioning in 1 ps", 'WhatNoTestHeld.test_each_search_is_conditioned_the_way_its_line_says_and_as_the_inputs_change', 'check.py',
     'steps, cond=cond, ramp_ps=su.step)', 'steps, cond=cond, ramp_ps=1.0)'),
    ("the balance search's last decision not conditioned", 'WhatNoTestHeld.test_each_search_is_conditioned_the_way_its_line_says_and_as_the_inputs_change', 'check.py',
     'for m in range(len(steps) + 1)]', 'for m in range(len(steps))]'),
    ("check 4's conditioning in 1 ps", 'WhatNoTestHeld.test_each_search_is_conditioned_the_way_its_line_says_and_as_the_inputs_change', 'check.py',
     'cond=[(2 * m, su.full) for m in range(len(steps))], ramp_ps=su.step', 'cond=[(2 * m, su.full) for m in range(len(steps))], ramp_ps=1.0'),
    ("check 4's conditioning the other way", 'WhatNoTestHeld.test_each_search_is_conditioned_the_way_its_line_says_and_as_the_inputs_change', 'check.py',
     'cond=[(2 * m, su.full)', 'cond=[(2 * m, -su.full)'),
    ('check 4 with no conditioning', 'WhatNoTestHeld.test_each_search_is_conditioned_the_way_its_line_says_and_as_the_inputs_change', 'check.py',
     'cond=[(2 * m, su.full) for m in range(len(steps))]', 'cond=[(2 * m, 0.0) for m in range(len(steps))]'),
    ('the last seed of the range never drawn', 'WhatNoTestHeld.test_the_seeds_and_the_draw_reach_both_ends_of_the_range', 'check.py',
     's = rng.randint(lo, hi)', 's = rng.randint(lo, hi - 1)'),
    ('the last draw of the range never drawn', 'WhatNoTestHeld.test_the_seeds_and_the_draw_reach_both_ends_of_the_range', 'check.py',
     'random.SystemRandom().randint(lo_s, hi_s)', 'random.SystemRandom().randint(lo_s, hi_s - 1)'),
    ('the seeds drawn from less than the range', 'WhatNoTestHeld.test_the_seeds_and_the_draw_reach_both_ends_of_the_range', 'check.py',
     'draw_seeds(rng, lo_s, hi_s,', 'draw_seeds(rng, lo_s, hi_s - 1,'),
    ('a file not looked at again once open', 'WhatNoTestHeld.test_what_was_opened_is_looked_at_again', 'check.py',
     '    if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):', '    if False:'),
    ('LINUX sampler.json opened without a look', 'WhatNoTestHeld.test_sampler_json_that_is_no_regular_file_is_refused_by_name', 'check.py',
     '        regular_bytes(os.path.join(out, "sampler.json"))      # looked at before read_declaration opens it\n', ''),
    ('LINUX a generator ended by a signal taken as one that exited', 'WhatNoTestHeld.test_a_generator_ended_by_a_signal_of_its_own_is_refused_and_the_signal_named', 'check.py',
     '    if code < 0:', '    if False:'),
    ('LINUX a generator ended by a signal let through', 'WhatNoTestHeld.test_a_generator_ended_by_a_signal_of_its_own_is_refused_and_the_signal_named', 'check.py',
     '    if code < 0:', '    code = max(code, 0)\n    if code < 0:'),
    ("the balance search's reach held without its steps", 'WhatNoTestHeld.test_the_balance_searchs_reach_is_held_with_its_steps', 'check.py',
     'reach_all = rg["balance_reach_mv"] * (1.0 - rg["balance_ratio"] ** rg["balance_steps"])', 'reach_all = rg["balance_reach_mv"]'),
    ('check 4 never fails', 'WhatNoTestHeld.test_check_4_fails_on_its_own_line', 'check.py',
     'good = meets_3db(ratio, b["minus_3db"])', 'good = True'),
    ("check 4's line at 0.7", 'WhatNoTestHeld.test_check_4_fails_on_its_own_line', 'check.py',
     'good = meets_3db(ratio, b["minus_3db"])', 'good = meets_3db(ratio, 0.7)'),
    ('netlist: a carriage return let through to the next rule', 'WhatNoTestHeld.test_every_refusal_of_a_netlist_by_its_words', 'netlist.py',
     '    if "\\r" in text:\n        raise', '    if False:\n        raise'),
    ('netlist: a character outside ASCII let through', 'WhatNoTestHeld.test_every_refusal_of_a_netlist_by_its_words', 'netlist.py',
     '        if bad:\n            raise', '        if False:\n            raise'),
    ('netlist: a backslash let through', 'WhatNoTestHeld.test_every_refusal_of_a_netlist_by_its_words', 'netlist.py',
     '        if "\\\\" in raw:\n            raise', '        if False:\n            raise'),
    ('netlist: a continuation of nothing not named', 'WhatNoTestHeld.test_every_refusal_of_a_netlist_by_its_words', 'netlist.py',
     '            if not joined:\n                raise', '            if False:\n                raise'),
    ('netlist: a continuation after a comment taken', 'WhatNoTestHeld.test_every_refusal_of_a_netlist_by_its_words', 'netlist.py',
     '            if prev_kind != "line":\n                raise', '            if False:\n                raise'),
    ('netlist: a .subckt inside another not named', 'WhatNoTestHeld.test_every_refusal_of_a_netlist_by_its_words', 'netlist.py',
     '                if cur is not None:\n                    raise Refused("%s line %d: a .subckt inside', '                if False:\n                    raise Refused("%s line %d: a .subckt inside'),
    ('netlist: a .subckt named by digits taken', 'WhatNoTestHeld.test_every_refusal_of_a_netlist_by_its_words', 'netlist.py',
     'if len(tok) < 2 or not NAME.match(tok[1]):', 'if len(tok) < 2:'),
    ('netlist: a subcircuit named g_ taken', 'WhatNoTestHeld.test_every_refusal_of_a_netlist_by_its_words', 'netlist.py',
     '                if gate_word(name):\n                    raise', '                if False:\n                    raise'),
    ('netlist: a subcircuit defined twice not named', 'WhatNoTestHeld.test_every_refusal_of_a_netlist_by_its_words', 'netlist.py',
     '                if name in subs:\n                    raise', '                if False:\n                    raise'),
    ('netlist: a pin named g_ taken', 'WhatNoTestHeld.test_every_refusal_of_a_netlist_by_its_words', 'netlist.py',
     '                    if gate_word(t):\n                        raise', '                    if False:\n                        raise'),
    ('netlist: a pin that is no name taken', 'WhatNoTestHeld.test_every_refusal_of_a_netlist_by_its_words', 'netlist.py',
     '                    if not NODE.match(t):\n                        raise', '                    if False:\n                        raise'),
    ('netlist: more after .ends taken', 'WhatNoTestHeld.test_every_refusal_of_a_netlist_by_its_words', 'netlist.py',
     '                if len(tok) > 2:\n                    raise', '                if False:\n                    raise'),
    ('netlist: an .ends with none open taken', 'WhatNoTestHeld.test_every_refusal_of_a_netlist_by_its_words', 'netlist.py',
     '                if cur is None:\n                    raise Refused("%s line %d: .ends with', '                if False:\n                    raise Refused("%s line %d: .ends with'),
    ('netlist: an .ends with another name taken', 'WhatNoTestHeld.test_every_refusal_of_a_netlist_by_its_words', 'netlist.py',
     '                if len(tok) > 1 and tok[1].lower() != cur:\n                    raise', '                if False:\n                    raise'),
    ('netlist: a card nobody knows passed over', 'WhatNoTestHeld.test_every_refusal_of_a_netlist_by_its_words', 'netlist.py',
     '            known = head if head in REFUSED_CARDS else "the card " + head\n', '            if head not in REFUSED_CARDS:\n                continue\n            known = head\n'),
    ('netlist: a line outside any subcircuit passed over', 'WhatNoTestHeld.test_every_refusal_of_a_netlist_by_its_words', 'netlist.py',
     '        if cur is None:\n            raise Refused("%s line %d: \'%s\' is outside', '        if cur is None:\n            continue\n            raise Refused("%s line %d: \'%s\' is outside'),
    ('netlist: an element named g_ not named so', 'WhatNoTestHeld.test_every_refusal_of_a_netlist_by_its_words', 'netlist.py',
     '        if gate_word(tok[0]):\n            raise', '        if False:\n            raise'),
    ('netlist: an element name that is no name taken', 'WhatNoTestHeld.test_every_refusal_of_a_netlist_by_its_words', 'netlist.py',
     '        if not NAME.match(tok[0]):\n            raise', '        if False:\n            raise'),
    ('netlist: an instance with one word not named so', 'WhatNoTestHeld.test_every_refusal_of_a_netlist_by_its_words', 'netlist.py',
     '            if len(plain) < 2:', '            if len(plain) < 1:'),
    ('netlist: a transistor with three nodes taken', 'WhatNoTestHeld.test_every_refusal_of_a_netlist_by_its_words', 'netlist.py',
     '                if len(nodes) != 4:\n                    raise', '                if False:\n                    raise'),
    ('netlist: a cell given too few nodes taken', 'WhatNoTestHeld.test_every_refusal_of_a_netlist_by_its_words', 'netlist.py',
     '                if len(nodes) != len(subs[model]["pins"]):\n                    raise', '                if False:\n                    raise'),
    ('netlist: a cell given a parameter taken', 'WhatNoTestHeld.test_every_refusal_of_a_netlist_by_its_words', 'netlist.py',
     '                if params:\n                    raise', '                if False:\n                    raise'),
    ('netlist: a cell that uses itself taken', 'WhatNoTestHeld.test_every_refusal_of_a_netlist_by_its_words', 'netlist.py',
     '            elif model in subs and model != cur:', '            elif model in subs:'),
    ('netlist: a model that is not on the list taken', 'WhatNoTestHeld.test_every_refusal_of_a_netlist_by_its_words', 'netlist.py',
     '            else:\n                raise Refused("%s line %d: %s uses \'%s\'', '            elif model in subs:\n                raise Refused("%s line %d: %s uses \'%s\''),
    ('netlist: a parameter that is no number taken', 'WhatNoTestHeld.test_every_refusal_of_a_netlist_by_its_words', 'netlist.py',
     'if not NAME.match(k) or not NUMBER.match(v) or gate_word(k):', 'if not NAME.match(k) or gate_word(k):'),
    ('netlist: a parameter named g_ taken', 'WhatNoTestHeld.test_every_refusal_of_a_netlist_by_its_words', 'netlist.py',
     'if not NAME.match(k) or not NUMBER.match(v) or gate_word(k):', 'if not NAME.match(k) or not NUMBER.match(v):'),
    ('netlist: a parameter whose name is no name taken', 'WhatNoTestHeld.test_every_refusal_of_a_netlist_by_its_words', 'netlist.py',
     'if not NAME.match(k) or not NUMBER.match(v) or gate_word(k):', 'if not NUMBER.match(v) or gate_word(k):'),
    ('netlist: a parameter given twice taken', 'WhatNoTestHeld.test_every_refusal_of_a_netlist_by_its_words', 'netlist.py',
     '                if k.lower() in seen:\n                    raise', '                if False:\n                    raise'),
    ('netlist: a node named g_ taken', 'WhatNoTestHeld.test_every_refusal_of_a_netlist_by_its_words', 'netlist.py',
     '        if gate_word(nd):\n            raise', '        if False:\n            raise'),
    ('netlist: the global ground taken', 'WhatNoTestHeld.test_every_refusal_of_a_netlist_by_its_words', 'netlist.py',
     '        if nd in ("0", "gnd"):\n            raise', '        if False:\n            raise'),
    ('netlist: the global ground by its other name taken', 'WhatNoTestHeld.test_every_refusal_of_a_netlist_by_its_words', 'netlist.py',
     '        if nd in ("0", "gnd"):', '        if nd == "0":'),
    ('netlist: a node that is no name taken', 'WhatNoTestHeld.test_every_refusal_of_a_netlist_by_its_words', 'netlist.py',
     '        if not NODE.match(nd):\n            raise', '        if False:\n            raise'),
    ('netlist: a capacitor with a word too many taken', 'WhatNoTestHeld.test_every_refusal_of_a_netlist_by_its_words', 'netlist.py',
     'if len(tok) != 4 or not NUMBER.match(tok[3]):', 'if not NUMBER.match(tok[3]):'),
    ('netlist: a capacitor of no number taken', 'WhatNoTestHeld.test_every_refusal_of_a_netlist_by_its_words', 'netlist.py',
     'if len(tok) != 4 or not NUMBER.match(tok[3]):', 'if len(tok) != 4:'),
    ('netlist: another element passed over', 'WhatNoTestHeld.test_every_refusal_of_a_netlist_by_its_words', 'netlist.py',
     '        else:\n            raise Refused("%s line %d: the element %s (letter', '        elif letter != "r":\n            raise Refused("%s line %d: the element %s (letter'),
    ('netlist: a subcircuit never closed taken', 'WhatNoTestHeld.test_every_refusal_of_a_netlist_by_its_words', 'netlist.py',
     '    if cur is not None:\n        raise', '    if False:\n        raise'),
    ('netlist: another subcircuit taken for the sampler', 'WhatNoTestHeld.test_every_refusal_of_a_netlist_by_its_words', 'netlist.py',
     '    if top not in subs:\n', '    if top not in subs:\n        top = order[-1]\n    if False:\n'),
    ("netlist: the sampler's pins in another order taken", 'WhatNoTestHeld.test_every_refusal_of_a_netlist_by_its_words', 'netlist.py',
     '    if subs[top]["pins"] != list(pins):', '    if sorted(subs[top]["pins"]) != sorted(pins):'),
    ('netlist: a subcircuit after the sampler taken', 'WhatNoTestHeld.test_every_refusal_of_a_netlist_by_its_words', 'netlist.py',
     '    if order[-1] != top:\n        raise', '    if False:\n        raise'),
    ('declaration: a file that cannot be read taken as an empty one', 'WhatNoTestHeld.test_every_refusal_of_a_declaration_by_its_words', 'netlist.py',
     '        raise Refused("the declaration cannot be read (%s)" % exc)', '        text = "{}"'),
    ('declaration: a file that is not JSON taken as an empty one', 'WhatNoTestHeld.test_every_refusal_of_a_declaration_by_its_words', 'netlist.py',
     '        raise Refused("the declaration is not JSON: %s" % exc)', '        data = {}'),
    ('declaration: no table not named so', 'WhatNoTestHeld.test_every_refusal_of_a_declaration_by_its_words', 'netlist.py',
     '    if not isinstance(data, dict):\n        raise', '    if False:\n        raise'),
    ('declaration: an entry missing not named', 'WhatNoTestHeld.test_every_refusal_of_a_declaration_by_its_words', 'netlist.py',
     '    if missing:\n        raise Refused("the declaration has', '    data.update((k, None) for k in missing)\n    if False:\n        raise Refused("the declaration has'),
    ('declaration: an entry nobody knows taken', 'WhatNoTestHeld.test_every_refusal_of_a_declaration_by_its_words', 'netlist.py',
     '    if extra:\n        raise', '    if False:\n        raise'),
    ('declaration: an entry twice not named', 'WhatNoTestHeld.test_every_refusal_of_a_declaration_by_its_words', 'netlist.py',
     '        if k in seen:\n            raise', '        if False:\n            raise'),
    ('declaration: NaN not named', 'WhatNoTestHeld.test_every_refusal_of_a_declaration_by_its_words', 'netlist.py',
     ', parse_constant=lambda c: (_ for _ in ()).throw(Refused("\'%s\' is not a number" % c))', ''),
    ("declaration: another subcircuit's name taken", 'WhatNoTestHeld.test_every_refusal_of_a_declaration_by_its_words', 'check.py',
     'if decl["subckt"] != "sampler" or decl["pins"] != PINS:', 'if decl["pins"] != PINS:'),
    ('declaration: other pins taken', 'WhatNoTestHeld.test_every_refusal_of_a_declaration_by_its_words', 'check.py',
     'if decl["subckt"] != "sampler" or decl["pins"] != PINS:', 'if decl["subckt"] != "sampler":'),
    ('declaration: another supply taken', 'WhatNoTestHeld.test_every_refusal_of_a_declaration_by_its_words', 'check.py',
     '        if decl["supply"] != "core_v":\n            raise', '        if False:\n            raise'),
    ('declaration: a common mode of one number, or of words, taken', 'WhatNoTestHeld.test_every_refusal_of_a_declaration_by_its_words', 'check.py',
     '        cm = decl["input_common_mode_v"]\n        if decl["subckt"]', '        cm = ([float(x) for x in decl["input_common_mode_v"]] * 2)[:2]\n        if decl["subckt"]'),
    ('declaration: a common mode from 0 taken', 'WhatNoTestHeld.test_every_refusal_of_a_declaration_by_its_words', 'check.py',
     'and 0.0 < cm[0] <= cm[1] < vmax):', 'and 0.0 <= cm[0] <= cm[1] < vmax):'),
    ('declaration: a common mode at the supply taken', 'WhatNoTestHeld.test_every_refusal_of_a_declaration_by_its_words', 'check.py',
     'and 0.0 < cm[0] <= cm[1] < vmax):', 'and 0.0 < cm[0] <= cm[1] <= vmax):'),
    ('declaration: a common mode upside down taken', 'WhatNoTestHeld.test_every_refusal_of_a_declaration_by_its_words', 'check.py',
     'and 0.0 < cm[0] <= cm[1] < vmax):', 'and 0.0 < min(cm) and max(cm) < vmax):'),
    ('declaration: a clock that is no table taken', 'WhatNoTestHeld.test_every_refusal_of_a_declaration_by_its_words', 'check.py',
     '        ck = decl["clock"]\n', '        ck = decl["clock"]\n        ck = ck if isinstance(ck, dict) else {"low_v": 0, "high_v": "supply", "samples_on": "rise", "edge_ps_designed_for": 1}\n'),
    ('declaration: the falling edge taken', 'WhatNoTestHeld.test_every_refusal_of_a_declaration_by_its_words', 'check.py',
     'if not isinstance(ck, dict) or ck.get("samples_on") != "rise" or ck.get("low_v") != 0 or ck.get("high_v") != "supply":', 'if not isinstance(ck, dict) or ck.get("low_v") != 0 or ck.get("high_v") != "supply":'),
    ('declaration: a clock not from 0 taken', 'WhatNoTestHeld.test_every_refusal_of_a_declaration_by_its_words', 'check.py',
     'if not isinstance(ck, dict) or ck.get("samples_on") != "rise" or ck.get("low_v") != 0 or ck.get("high_v") != "supply":', 'if not isinstance(ck, dict) or ck.get("samples_on") != "rise" or ck.get("high_v") != "supply":'),
    ('declaration: a clock to another level taken', 'WhatNoTestHeld.test_every_refusal_of_a_declaration_by_its_words', 'check.py',
     'if not isinstance(ck, dict) or ck.get("samples_on") != "rise" or ck.get("low_v") != 0 or ck.get("high_v") != "supply":', 'if not isinstance(ck, dict) or ck.get("samples_on") != "rise" or ck.get("low_v") != 0:'),
    ('declaration: an edge of 0 taken', 'WhatNoTestHeld.test_every_refusal_of_a_declaration_by_its_words', 'check.py',
     'if not number(ck.get("edge_ps_designed_for")):', 'if ck.get("edge_ps_designed_for") is None:'),
    ('declaration: the other polarity taken', 'WhatNoTestHeld.test_every_refusal_of_a_declaration_by_its_words', 'check.py',
     '        if decl["output_polarity"] != "outp high when inp is above inn":\n            raise', '        if False:\n            raise'),
    ('declaration: another circuit with --mismatch taken', 'WhatNoTestHeld.test_every_refusal_of_a_declaration_by_its_words', 'check.py',
     '        if strip_mm(msubs, models) != strip_mm(subs, models):\n            raise', '        if False:\n            raise'),
    ('declaration: transistors that do not vary taken', 'WhatNoTestHeld.test_every_refusal_of_a_declaration_by_its_words', 'check.py',
     '        if off:\n            raise', '        if False:\n            raise'),
    ("A6: the balance search not held to the smallest input placed", "WhatNoTestHeld.test_the_balance_search_is_finer_than_the_smallest_input_placed_about_its_point", "check.py",
     '        if not rest < vals["control_below_smallest.floor_v"]:', '        if False:'),
    ("A6: the balance search's last step held, not what it can be off by", "WhatNoTestHeld.test_the_balance_search_is_finer_than_the_smallest_input_placed_about_its_point", "check.py",
     '** vals["regeneration.balance_steps"]\n        if not rest <', '** vals["regeneration.balance_steps"] * (1 - vals["regeneration.balance_ratio"])\n        if not rest <'),
    ("A6: the balance search in 18 steps again", "ThirdRound.test_every_entry_at_and_past_each_end", "authority.json",
     '"balance_steps": 24,', '"balance_steps": 18,'),
    ("LINUX a closed output ends the gate on a traceback", "SeventhRound.test_an_output_that_takes_no_line_gives_no_pass_and_no_traceback", "check.py",
     '        except Exception:                 # full, its reader gone, or closed before the gate began (sys.stdout is then None)', '        except OSError:'),
    ("GF2R6 mends 2: a balance ratio below 0.5 taken again", "WhatNoTestHeld.test_the_balance_ratio_takes_only_searches_the_guard_bounds", "check.py",
     '"regeneration.balance_ratio": ("num", ("[", 0.5),', '"regeneration.balance_ratio": ("num", ("(", 0),'),
]

RESULT = re.compile(r"^(test\w*) \(([\w.]+)\)(.*)$")
FAILED = re.compile(r"^(FAIL|ERROR): (test\w*) \(([\w.]+)\)(.*)$")


def short(dotted, method):
    return dotted.split(".")[-2] + "." + method


def status_of(tail):
    tail = tail.strip()
    return "ok" if tail == "ok" else ("skip" if tail.startswith("skipped") else ("error" if tail.startswith("ERROR") else "fail"))


def copy_tree(base):
    gate = os.path.join(base, "cells", "sampler", "gate")
    shutil.copytree(GATE, gate, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    for sub in ("spec", "sim", "profiles"):
        shutil.copytree(os.path.join(ROOT, sub), os.path.join(base, sub), ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    return gate


LIMIT_S = 300         # one run of the tests in one copy; a break that makes a test wait for ever is none caught


def run_tests(base, alone=None):
    """Run the quick tests in a copy, or one of them alone; returns (exit code, {test name: 'ok' | 'skip' | 'fail'}, text)."""
    try:
        p = subprocess.run(PY + ["-m", "unittest", "discover", "-s", os.path.join("cells", "sampler", "gate", "tests"), "-t", ".", "-v"]
                           + (["-k", "*." + alone] if alone else []), cwd=base, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=LIMIT_S)
    except subprocess.TimeoutExpired:
        return -1, {}, "no end in %d s" % LIMIT_S
    text = p.stdout.decode("utf-8", "replace")
    status = {}
    pending = None
    for line in text.splitlines():
        m = RESULT.match(line)
        if m:
            pending = short(m.group(2), m.group(1))
            rest = m.group(3)
            if " ... " in rest:
                status[pending] = status_of(rest.split(" ... ", 1)[1])
                pending = None
        elif pending and " ... " in line:              # a test with a docstring: its status ends the next line
            status[pending] = status_of(line.split(" ... ", 1)[1])
            pending = None
    for line in text.splitlines():
        m = FAILED.match(line)
        if m:
            name = short(m.group(3), m.group(2))
            kind = "fail" if m.group(1) == "FAIL" else "error"
            if kind == "fail" or status.get(name) != "fail":      # an assertion that failed anywhere in the test counts for it
                status[name] = kind
            sub = m.group(4).strip()
            if sub:
                status["%s %s" % (name, sub)] = kind
    return p.returncode, status, text


def main(argv):
    if "--list" in argv:
        bad = 0
        for what, test, fname, old, new in BREAKS:
            with open(os.path.join(GATE, fname), encoding="utf-8") as f:
                n = f.read().count(old)
            bad += n != 1
            print("%s  %s (%s): found %d time(s)" % ("ok      " if n == 1 else "NOT ONCE", what, fname, n))
        return 1 if bad else 0
    base = tempfile.mkdtemp(prefix="gf2-breaks-")
    try:
        names = []
        for i in (1, 2):
            b = os.path.join(base, "baseline%d" % i)
            copy_tree(b)
            code, status, text = run_tests(b)
            failing = sorted(n for n, s in status.items() if s in ("fail", "error"))
            if code != 0 or failing or not status:
                print(text[-3000:])
                print("BASELINE FAILED (run %d): exit %d, %d tests read, failing: %s; no break means anything" % (i, code, len(status), ", ".join(failing[:10])))
                return 2
            names.append(sorted(status))
        if names[0] != names[1]:
            print("BASELINE FAILED: the two unbroken runs name different tests (%d and %d names); no break means anything" % (len(names[0]), len(names[1])))
            return 2
        passed = {n for n, s in status.items() if s == "ok"}
        skipped = sorted(n for n, s in status.items() if s == "skip")
        print("baseline: the unbroken copy, run twice: %d tests, the same names both times; %d passed, %d skipped%s"
              % (len(status), len(passed), len(skipped), (" (%s)" % ", ".join(skipped)) if skipped else ""))
        caught, other, missed, bad = 0, 0, 0, 0
        only = [argv[k + 1] for k, a in enumerate(argv) if a == "--only" and k + 1 < len(argv)]
        chosen = [b for b in BREAKS if not only or any(o in b[0] for o in only)]
        if only:
            print("--only %s: %d of %d breaks, a part run (no whole result)" % (only, len(chosen), len(BREAKS)))
        alone = {}                                         # the named test by itself on the unbroken copy: True when it alone ran and passed
        for i, (what, test, fname, old, new) in enumerate(chosen):
            linux = what.startswith("LINUX ")
            what = what[6:] if linux else what
            if linux and not sys.platform.startswith("linux"):
                print("NOT RUN      %s (its test runs on Linux only)" % what)
                bad += 1
                continue
            d = os.path.join(base, "break%02d" % i)
            gate = copy_tree(d)
            path = os.path.join(gate, fname)
            with open(path, encoding="utf-8") as f:
                text = f.read()
            if text.count(old) != 1:
                print("NOT APPLIED  %s (the text to change is in %s %d times, not once)" % (what, fname, text.count(old)))
                bad += 1
                shutil.rmtree(d, ignore_errors=True)
                continue
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(text.replace(old, new))
            if test in passed and test not in alone:
                code, st, out = run_tests(b, test)
                alone[test] = code == 0 and st == {test: "ok"}
            if alone.get(test):
                code, st, out = run_tests(d, test)
                if st.get(test) == "fail":
                    caught += 1
                    print("caught       %s: by %s's own assertion" % (what, test), flush=True)
                    shutil.rmtree(d, ignore_errors=True)
                    continue
            code, st, out = run_tests(d)
            # a test that passed unbroken and now fails by an assertion, or errs (a subtest's line counts for its test)
            newly = sorted(n for n, s in st.items() if s in ("fail", "error") and n.split(" ")[0] in passed)
            if test in passed and st.get(test) == "fail":
                caught += 1
                print("caught       %s: by %s's own assertion%s" % (what, test, ("; also %s" % "; ".join(n for n in newly if n != test)[:300]) if len(newly) > 1 else ""))
            elif newly:
                other += 1
                print("NOT BY ITS ASSERTION  %s: %s (the named test %s: %s)" % (what, "; ".join("%s %s" % (n, st[n]) for n in newly)[:300], test, st.get(test, "absent")))
            else:
                missed += 1
                print("MISSED       %s: no test that passed unbroken fails (exit %d)" % (what, code))
            shutil.rmtree(d, ignore_errors=True)
        print("%d of %d breaks caught by the named test's own assertion; %d caught only by an error or by another test; %d missed; %d not applied or not run%s"
              % (caught, len(chosen), other, missed, bad, "" if caught == len(chosen) else ": the run fails"))
        if only:
            return 3 if caught == len(chosen) else 1
        return 0 if caught == len(BREAKS) else 1
    finally:
        shutil.rmtree(base, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
