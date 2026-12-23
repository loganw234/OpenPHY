"""Gate F1's break harness: break the gate on purpose, one way at a time, in a copy, and show that the test named
for each thing fails when that thing is broken.

    python3 -I -B cells/ring/gate/tests/breaks.py [--list] [--match TEXT [--match TEXT ...]] [--aimed] [--share K/N]

Run it where the gate's tests run (in the image: one test, rule (c), needs Linux). It meets the five rules of
brief-gates-common.md's section of 2026-12-10:
1. The unbroken copy runs first, twice. Unless every test passes (or is skipped for its platform) both times, and
   the two runs name the same tests with the same results, the harness stops with a named failure. Its line is
   printed as "baseline: ..."; the count of caught breaks is quoted with it.
2. What the tests read is copied whole: the gate's directory (stubs, controls, authority.json, tests) and
   profiles/, spec/, sim/ and env/ (the tests import spec.profile and sim.kits, which read env/kits.json). Each
   break runs in a fresh copy; the real files are never written.
3. A break counts as caught only when every test it is aimed at (named beside it) passed on the unbroken copy and
   fails by its own assertion on the broken one (a subtest of it counts); the harness prints which, and any other
   test that failed. A break that only makes an aimed test err, time out or vanish is printed ERRED ONLY and is
   not a catch (GF1R3, WF1b's finding 11); the last line gives the three counts. An exit code is not a catch.
4. A break whose text is not found exactly once is NOT APPLIED, counts as not caught, and the run ends in
   failure.
5. Where one test method holds several of the gate's lines, each is a subTest of its own name, so one failing
   assertion does not hide another (the tests are written so; this harness reads subtests' names as well).
And one more (the verifier's point 5 of 2026-12-10, "each test named for something must be shown failing under
its break"): every test that passed on the unbroken copy must be aimed at by some break; a test no break aims at
is printed as NO BREAK and the run ends in failure.
Exit code 0 only when every break applied and was caught, and every test has a break.
"""
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
GATE = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(GATE)))
GATE_REL = "cells/ring/gate"
COPIED = ("spec", "sim", "env", "profiles")

Q = chr(34)
NL = chr(10)
BS = chr(92)

# the look's two signals (check.stop_descendants), for a break that changes both
KILLS = """                    os.killpg(g, 9)
                except OSError:
                    pass
        for q in running:
            try:
                os.kill(q, 9)
"""

# (file, what is broken, the text, what it becomes, the tests it is aimed at: Class.test_name)
BREAKS = [
    # ---- the decisions (check.py)
    ("check.py", "doubling made one-sided",
     "ok = number(fall_pred) and fall_pred > 0 and abs(fall - fall_pred) <= tol * fall_pred",
     "ok = number(fall_pred) and fall_pred > 0 and (fall - fall_pred) <= tol * fall_pred",
     ["Decisions.test_doubling"]),
    ("check.py", "spacing judged on the estimate, not its upper bound",
     "    if upper <= line_turn:" + NL,
     "    if figure <= line_turn:" + NL,
     ["Decisions.test_spacing_verdict"]),
    ("check.py", "spacing: a figure above the line by its lower bound not failed",
     "    if lower > line_turn:" + NL,
     "    if False:" + NL,
     ["Decisions.test_spacing_verdict"]),
    ("check.py", "spacing: the pooled sd given 7 degrees of freedom a seed (the first revision's rule), not 1",
     "        return [s] * 8, n, offsets",
     "        return [s] * 8, 7 * n, offsets",
     ["Decisions.test_spacing_stats", "Decisions.test_wrong_pass_chance"]),
    ("check.py", "spacing: each phase's own sd, the look's chance not halved for the two phases that set the figure",
     "    return 1.0 - (1.0 - confidence) / (looks * sds_that_set_it)",
     "    return 1.0 - (1.0 - confidence) / looks",
     ["Decisions.test_chi2"]),
    ("check.py", "an authority value that decides a verdict dropped from the gate's list (so read unguarded)",
     '    ("phase_noise.offset_hz", lambda v: number(v, above=0)),' + NL,
     "",
     ["Guards.test_every_authority_value_has_its_cases"]),
    ("check.py", "check 4: the look's chance not halved when each phase has its own sd",
     "    return look_confidence(confidence, 2, 1 if pooled else 2)",
     "    return look_confidence(confidence, 2)",
     ["Decisions.test_chi2"]),
    ("check.py", "check 4: each look at the whole chance, not half of it",
     "    return look_confidence(confidence, 2, 1 if pooled else 2)",
     "    return look_confidence(confidence, 1, 1 if pooled else 2)",
     ["Decisions.test_chi2", "Decisions.test_wrong_pass_chance"]),
    ("check.py", "check 8: distinct stages, only stage 0 analysed",
     "    return [0] if one_circuit(circuits) else [0, 1, 2, 3]",
     "    return [0]",
     ["Decisions.test_chi2", "Circuit.test_one_device_size_or_node_apart_they_are_four"]),
    ("check.py", "the seeds' own degrees of freedom (for the record) taken upside down",
     "    return tr * tr / tr2 if tr2 > 0 else float(" + Q + "nan" + Q + ")",
     "    return tr2 / (tr * tr) if tr2 > 0 else float(" + Q + "nan" + Q + ")",
     ["Decisions.test_effective_dof"]),
    ("check.py", "chi-square's Wilson-Hilferty cube taken as a square",
     "    return k * (1 - h + z * math.sqrt(h)) ** 3",
     "    return k * (1 - h + z * math.sqrt(h)) ** 2",
     ["Decisions.test_chi2", "Jitter.test_rms_bounds"]),
    ("check.py", "the mismatch guard looks at phase 0, which never moves",
     "    return bool(sds) and all(number(s) for s in sds) and max(sds) > min_sd",
     "    return bool(sds) and all(number(s) for s in sds) and sds[0] > min_sd",
     ["Decisions.test_mismatch_guard"]),
    ("check.py", "the control voltage taken at the lower sweep point, not interpolated",
     "            return v1 + (v2 - v1) * (f - f1) / (f2 - f1), (f2 - f1) / (v2 - v1)",
     "            return v1, (f2 - f1) / (v2 - v1)",
     ["Decisions.test_vctl_for"]),
    ("check.py", "cover: monotonic check skipped",
     "    if not summary[" + Q + "monotonic" + Q + "]:" + NL + "        why.append(" + Q + "the frequency is not monotonic in the control" + Q + ")" + NL,
     "",
     ["Decisions.test_cover"]),
    ("check.py", "cover: the hole check skipped",
     "    if not summary[" + Q + "contiguous" + Q + "]:" + NL + "        why.append(" + Q + "the points that oscillate are not one unbroken run" + Q + ")" + NL,
     "",
     ["Decisions.test_cover"]),
    ("check.py", "reach line widened by 5 percent",
     "return number(fmax) and fmax >= line_ghz",
     "return number(fmax) and fmax >= 0.95 * line_ghz",
     ["Decisions.test_reach"]),
    ("check.py", "a run at another line given the plain verdict",
     "    if abs(line_ghz - row_line_ghz) < 1e-9:" + NL,
     "    if True:" + NL,
     ["Decisions.test_verdict_at_another_line_says_so"]),
    ("check.py", "a run at another line not marked on every line",
     "        MARK[" + Q + "text" + Q + "] = " + Q + "GIVEN LINE %.4g GHZ, NOT F1'S: " + Q + " % line",
     "        pass",
     ["Mark.test_a_run_at_a_given_line_marks_every_line"]),
    ("check.py", "process swap made one-sided (any change passes)",
     "return number(rise) and rise >= min_rise, rise",
     "return number(rise) and abs(rise) >= min_rise, rise",
     ["Decisions.test_swap"]),
    # ---- the prediction
    ("check.py", "prediction's frequency not checked against its stage delay",
     "        if not abs(ring / p[" + Q + "frequency_ghz" + Q + "] - 1.0) <= tolerance:",
     "        if False:",
     ["Prediction.test_bad"]),
    ("check.py", "a good prediction refused (its claimed option tested the wrong way round)",
     "    if data[" + Q + "claimed_option" + Q + "] not in options:",
     "    if data[" + Q + "claimed_option" + Q + "] in options:",
     ["Prediction.test_good"]),
    # ---- the lead's rules (a) (b) (c), the children, the unexpected error
    ("check.py", "rule (b): out() prints without escaping",
     "    sys.stdout.write(escaped(MARK[" + Q + "text" + Q + "] + text) + " + Q + BS + "n" + Q + ")",
     "    sys.stdout.write(MARK[" + Q + "text" + Q + "] + str(text) + " + Q + BS + "n" + Q + ")",
     ["RuleB.test_line_breaks_in_the_parcels_text_cannot_start_a_line", "RuleB.test_a_json_key_with_line_breaks_comes_out_escaped"]),
    ("check.py", "rule (b): escaped() lets U+2028 through",
     "    return " + Q + Q + ".join(c if c.isprintable() else",
     "    return " + Q + Q + ".join(c if c.isprintable() or c == chr(0x2028) else",
     ["RuleB.test_out_escapes_every_unprintable_character"]),
    ("check.py", "rule (a): check 5c reads the profile from disk again",
     "            scaled = scaled_profile(profile_bytes, rel(args.profile), sp, scale)",
     "            scaled = scaled_profile(open(args.profile, " + Q + "rb" + Q + ").read(), rel(args.profile), sp, scale)",
     ["RuleA.test_a_generator_that_rewrites_the_profile_changes_nothing_printed"]),
    ("check.py", "rule (c): the process is not closed (Linux only)",
     "    rc = libc.prctl(4, 0, 0, 0, 0)",
     "    rc = 0",
     ["RuleC.test_the_generator_cannot_write_to_the_gates_standard_output"]),
    ("check.py", "the generator started without -B",
     "    return [sys.executable, " + Q + "-I" + Q + ", " + Q + "-B" + Q + ", gen,",
     "    return [sys.executable, " + Q + "-I" + Q + ", gen,",
     ["Children.test_the_generator_command_carries_I_and_B", "Children.test_every_child_the_gate_starts_carries_I_and_B"]),
    ("check.py", "an unexpected error printed as Python's traceback",
     "    except Exception as exc:   # nothing reaches standard error unescaped",
     "    except ZeroDivisionError as exc:",
     ["UnexpectedError.test_an_error_the_gate_does_not_expect_ends_on_its_own_fail_line"]),
    # ---- the lines read whole
    ("check.py", "a key of pass_lines.F1 the gate does not know let through",
     "    for key in sorted(set(lines) - set(known)):" + NL,
     "    for key in []:" + NL,
     ["Lines.test_a_key_the_gate_does_not_know_is_a_fault"]),
    ("check.py", "an absent key of pass_lines.F1 let through",
     "        if key not in lines:" + NL + "            bad.append((key, " + Q + "absent" + Q + "))" + NL + "        elif",
     "        if key not in lines:" + NL + "            pass" + NL + "        elif",
     ["Lines.test_every_key_absent_is_a_fault_naming_it"]),
    ("check.py", "a line of the wrong shape let through",
     "        elif not ok(lines[key]):",
     "        elif False:",
     ["Lines.test_every_key_of_the_wrong_shape_is_a_fault_naming_it"]),
    ("check.py", "the jitter line's table: any table holding 5 taken (NaN, other rates)",
     "    return isinstance(v, dict) and sorted(v) == [" + Q + "5" + Q + "] and number(v[" + Q + "5" + Q + "], above=0)",
     "    return isinstance(v, dict) and " + Q + "5" + Q + " in v",
     ["Lines.test_shapes_inside_the_lines"]),
    ("check.py", "a reach line required above 10 GHz (the file as it stands refused)",
     "    (" + Q + "schematic_line_ghz" + Q + ", lambda v: number(v, above=0), " + Q + "a number above 0" + Q + "),",
     "    (" + Q + "schematic_line_ghz" + Q + ", lambda v: number(v, above=10), " + Q + "a number above 0" + Q + "),",
     ["Lines.test_the_file_as_it_stands_has_no_fault"]),
    ("check.py", "a line with no reason under rests_on let through",
     "                bad.append((key, " + Q + "has no reason under rests_on" + Q + "))",
     "                pass",
     ["Lines.test_a_line_with_no_reason_is_a_fault"]),
    ("check.py", "the 5 Gb/s rate's divider not checked",
     "        if not (isinstance(v.get(" + Q + "divider" + Q + "), int) and not isinstance(v.get(" + Q + "divider" + Q + "), bool) and v[" + Q + "divider" + Q + "] > 0):",
     "        if False:",
     ["Lines.test_the_rate_and_the_stand_in"]),
    # ---- the authority's values
    ("check.py", "an authority value that decides a verdict may be absent",
     "            bad.append((path, " + Q + "absent" + Q + "))",
     "            pass",
     ["Authority.test_every_value_that_decides_a_verdict_absent_is_a_fault"]),
    ("check.py", "an authority value that is not a number let through",
     "        if not ok(v):",
     "        if False:",
     ["Authority.test_every_value_not_a_number_is_a_fault"]),
    ("check.py", "an authority value with no reason beside it let through",
     "        if not (text_entry(parent.get(" + Q + "about" + Q + ")) or",
     "        if False and (text_entry(parent.get(" + Q + "about" + Q + ")) or",
     ["Authority.test_a_value_with_no_reason_beside_it_is_a_fault"]),
    ("check.py", "sweep points required to be 30 or more (the file as it stands refused)",
     "    (" + Q + "control.sweep_points" + Q + ", lambda v: isinstance(v, int) and not isinstance(v, bool) and v >= 3),",
     "    (" + Q + "control.sweep_points" + Q + ", lambda v: isinstance(v, int) and not isinstance(v, bool) and v >= 30),",
     ["Authority.test_the_file_as_it_stands_has_no_fault"]),
    # ---- the one test of finiteness
    ("check.py", "the test of finiteness lets NaN through",
     "    if number(value):" + NL + "        return True",
     "    if number(value) or value != value:" + NL + "        return True",
     ["Finite.test_a_figure_that_is_not_finite_fails_by_name"]),
    ("check.py", "the test of finiteness fails a finite figure",
     "    if number(value):" + NL + "        return True",
     "    if False:" + NL + "        return True",
     ["Finite.test_a_finite_figure_passes_silently"]),
    # ---- check 8
    ("check.py", "the jitter judged on its estimate, not its upper bound",
     "    if hi <= pass_share * line:" + NL,
     "    if rms <= pass_share * line:" + NL,
     ["Jitter.test_jitter_verdict"]),
    ("check.py", "the jitter passed within the line, not half of it (the first revision's rule)",
     "    if hi <= pass_share * line:" + NL,
     "    if hi <= line:" + NL,
     ["Jitter.test_jitter_verdict"]),
    ("check.py", "the jitter's lower bound above twice the line not failed",
     "    if lo > fail_multiple * line:" + NL,
     "    if False:" + NL,
     ["Jitter.test_jitter_verdict", "Check8.test_above_twice_the_line_fails"]),
    ("check.py", "the jitter failed above the line, not twice it (the first revision's rule)",
     "    if lo > fail_multiple * line:" + NL,
     "    if lo > line:" + NL,
     ["Jitter.test_jitter_verdict"]),
    ("check.py", "the jitter's bounds not checked to hold the estimate (bounds swapped let through)",
     " or not lo <= rms <= hi:",
     ":",
     ["Jitter.test_jitter_verdict"]),
    ("check.py", "the jitter control's factor made one-sided",
     "    in_factor = number(ratio) and 1.0 / factor <= ratio <= factor",
     "    in_factor = number(ratio) and ratio <= factor",
     ["Jitter.test_control"]),
    ("check.py", "the jitter control's scaling test skipped",
     "    scales = number(got) and abs(got / want - 1.0) <= tolerance",
     "    scales = True",
     ["Jitter.test_scaling"]),
    ("check.py", "the jitter's floor allowed to be most of the figure",
     "    return number(share) and share <= share_max, share",
     "    return True, share",
     ["Jitter.test_floor"]),
    ("check.py", "the control's move taken as a difference of rms, not of squares",
     "    return math.sqrt(total * total - base * base)",
     "    return total - base",
     ["Jitter.test_added_rms"]),
    ("check.py", "the hand model with the slope squared, not cubed",
     "    return math.sqrt(density * swing_se / (cap_f * cap_f * slew ** 3))",
     "    return math.sqrt(density * swing_se / (cap_f * cap_f * slew ** 2))",
     ["Jitter.test_the_hand_model"]),
    ("bench.py", "adjacent edges: the interval kinds' means not taken out",
     "        dev += [x - mu for x in m]",
     "        dev += [x - sum(by[0]) / len(by[0]) for x in m]",
     ["Jitter.test_adjacent_rms_of_known_deviations", "Jitter.test_the_static_spacing_is_not_counted_as_jitter"]),
    ("bench.py", "clock edges taken from phase 1, not phase 2",
     "    d2 = [a - b for a, b in zip(table[" + Q + "v(p2)" + Q + "][start:], table[" + Q + "v(n2)" + Q + "][start:])]",
     "    d2 = [a - b for a, b in zip(table[" + Q + "v(p1)" + Q + "][start:], table[" + Q + "v(n1)" + Q + "][start:])]",
     ["Jitter.test_clock_edges_of_a_ring"]),
    ("bench.py", "clock edges out of order let through",
     "        if kind != k % 4:",
     "        if False:",
     ["Jitter.test_clock_edges_out_of_order_are_refused"]),
    ("bench.py", "the single-ended swing taken as an amplitude, not peak to peak",
     "            swings.append(max(v) - min(v))",
     "            swings.append((max(v) - min(v)) / 2.0)",
     ["Jitter.test_node_figures"]),
    ("bench.py", "the noise's amplitude without the factor 2 of a one-sided density",
     "    na = math.sqrt(density_a2_per_hz / (2.0 * step_ps * 1e-12))",
     "    na = math.sqrt(density_a2_per_hz / (step_ps * 1e-12))",
     ["Jitter.test_noise_sources"]),
    # ---- check 8, second revision: the noise analysis and its control 8n (WF1's five noise-deck breaks first)
    ("bench.py", "noise: the density taken as the amplitude wrdata writes",
     "    sel = [a * a for f, a in zip(freqs, amplitudes) if lo_hz <= f <= hi_hz]",
     "    sel = [a for f, a in zip(freqs, amplitudes) if lo_hz <= f <= hi_hz]",
     ["Jitter.test_band_density_reads_a_density_from_amplitudes"]),
    ("bench.py", "noise: the stage's outputs held at 0 V, not at its balance",
     "              " + Q + "alter vtobp dc = $&voutp" + Q + "," + NL + "              " + Q + "alter vtobn dc = $&voutn" + Q + "," + NL,
     "",
     ["NoiseDeck.test_inputs_and_outputs_are_held_at_that_stages_balance"]),
    ("bench.py", "noise: one output sensed",
     Q + "noise v(tsp,tsn) vtip dec %d",
     Q + "noise v(tsp) vtip dec %d",
     ["NoiseDeck.test_both_outputs_are_sensed"]),
    ("bench.py", "noise: the wrong stage analysed (always ring stage 1)",
     "vctl %s" + Q + " % stages[k],",
     "vctl %s" + Q + " % stages[1],",
     ["NoiseDeck.test_the_stage_analysed_is_the_one_asked"]),
    ("bench.py", "noise: the stage's inputs taken from its own outputs",
     "    in_p, in_n = (n[3], p[3]) if k == 0 else (p[k - 1], n[k - 1])",
     "    in_p, in_n = p[k], n[k]",
     ["NoiseDeck.test_inputs_and_outputs_are_held_at_that_stages_balance"]),
    ("bench.py", "jitter: the noise sources never put in the deck",
     "        extra += noise_sources(tag, dens, step_ps, nodes, seed, tstop_ns)",
     "        pass",
     ["Jitter.test_the_sources_reach_the_deck"]),
    ("check.py", "jitter: the run's sources left out of its deck",
     "        extra = bench.noise_lines(job[" + Q + "sources" + Q + "], jt[" + Q + "noise_step_ps" + Q + "], job[" + Q + "seed" + Q + "], tstop)",
     "        extra = []",
     ["Jitter.test_the_jitter_run_carries_its_seeded_sources"]),
    ("check.py", "jitter: the run's seed not used (always 1)",
     "        extra = bench.noise_lines(job[" + Q + "sources" + Q + "], jt[" + Q + "noise_step_ps" + Q + "], job[" + Q + "seed" + Q + "], tstop)",
     "        extra = bench.noise_lines(job[" + Q + "sources" + Q + "], jt[" + Q + "noise_step_ps" + Q + "], 1, tstop)",
     ["Jitter.test_the_jitter_run_carries_its_seeded_sources"]),
    ("bench.py", "noise: the values not drawn from the seed",
     "    rng = random.Random(" + Q + "%d:%s:%s" + Q + " % (int(seed), tag, node))",
     "    rng = random.Random(" + Q + "%s:%s" + Q + " % (tag, node))",
     ["Jitter.test_noise_sources"]),
    ("bench.py", "noise: every node given the same values",
     "    rng = random.Random(" + Q + "%d:%s:%s" + Q + " % (int(seed), tag, node))",
     "    rng = random.Random(" + Q + "%d:%s" + Q + " % (int(seed), tag))",
     ["Jitter.test_noise_sources"]),
    ("bench.py", "noise: a value every two steps",
     "        pairs = [" + Q + "%.6gp %.6g" + Q + " % (k * step_ps, na * v) for k, v in enumerate(vals)]",
     "        pairs = [" + Q + "%.6gp %.6g" + Q + " % (2 * k * step_ps, na * v) for k, v in enumerate(vals)]",
     ["Jitter.test_noise_sources"]),
    ("bench.py", "noise: the sources stop short of the run's end",
     "    count = int(math.ceil(tstop_ns * 1000.0 / step_ps)) + 2",
     "    count = int(math.ceil(tstop_ns * 1000.0 / step_ps)) // 2",
     ["Jitter.test_noise_sources"]),
    ("bench.py", "jitter: the deck drops the extra lines it is given",
     "    lines += list(extra_lines)",
     "    lines += []",
     ["Jitter.test_the_sources_reach_the_deck"]),
    ("bench.py", "jitter: every source on the eight nodes, whatever nodes are named",
     "    if nodes is None:" + NL + "        p, n = phase_nodes()" + NL + "        nodes = p + n",
     "    if True:" + NL + "        p, n = phase_nodes()" + NL + "        nodes = p + n",
     ["Jitter.test_noise_sources"]),
    ("bench.py", "the reference stage with one resistor",
     "Rref_p vdd outp %.6g" + BS + "nRref_n vdd outn %.6g" + BS + "n.ends" + BS + "n" + Q + " % (STAGE_NAME, r_ohm, r_ohm)",
     "Rref_p vdd outp %.6g" + BS + "n.ends" + BS + "n" + Q + " % (STAGE_NAME, r_ohm)",
     ["NoiseDeck.test_the_reference_stage"]),
    ("check.py", "8n: the hand figure without the 2 of two outputs",
     "    expect = 2.0 * 4.0 * BOLTZMANN * temp_k / nc[" + Q + "r_ohm" + Q + "]",
     "    expect = 4.0 * BOLTZMANN * temp_k / nc[" + Q + "r_ohm" + Q + "]",
     ["Check8.test_a_ring_well_under_half_the_line_passes"]),
    ("check.py", "8n: its factor made one-sided (any reading above passes)",
     "    return number(ratio) and 1.0 / factor <= ratio <= factor, ratio",
     "    return number(ratio) and 1.0 / factor <= ratio, ratio",
     ["Jitter.test_noise_control"]),
    ("check.py", "8n: its factor made one-sided (any reading below passes)",
     "    return number(ratio) and 1.0 / factor <= ratio <= factor, ratio",
     "    return number(ratio) and ratio <= factor, ratio",
     ["Jitter.test_noise_control"]),
    ("check.py", "8n: a failed control of the noise analysis does not stop the judgement",
     "    ok_all = ok_n" + NL,
     "    ok_all = True" + NL,
     ["Check8.test_a_failed_control_stops_the_judgement"]),
    # ---- check 8's assembly (WF1's ten breaks, finding 2)
    ("check.py", "8: each node given a quarter of the stage's density",
     "        own_sources = [[" + Q + "own" + Q + ", dens[k] / 2.0, every]]",
     "        own_sources = [[" + Q + "own" + Q + ", dens[k] / 4.0, every]]",
     ["Check8.test_the_stage_noise_goes_half_on_each_node"]),
    ("check.py", "8: the run of the stage's own noise given a hundredth of it",
     "        own_sources = [[" + Q + "own" + Q + ", dens[k] / 2.0, every]]",
     "        own_sources = [[" + Q + "own" + Q + ", dens[k] / 200.0, every]]",
     ["Check8.test_the_stage_noise_goes_half_on_each_node"]),
    ("check.py", "8: the rms's bounds swapped",
     "    lo, hi = rms_bounds(rms, own[" + Q + "dof" + Q + "], conf)",
     "    hi, lo = rms_bounds(rms, own[" + Q + "dof" + Q + "], conf)",
     ["Check8.test_a_ring_well_under_half_the_line_passes"]),
    ("check.py", "8: judged against twice the line",
     "        vd = jitter_verdict(rms, lo, hi, line_j, half, twice)",
     "        vd = jitter_verdict(rms, lo, hi, 2 * line_j, half, twice)",
     ["Check8.test_between_half_the_line_and_the_line_is_not_decided"]),
    ("check.py", "8: NOT DECIDED printed as PASS",
     "            say(" + Q + "fail" + Q + ", text + " + Q + "; NOT DECIDED:",
     "            say(" + Q + "pass" + Q + ", text + " + Q + "; NOT DECIDED:",
     ["Check8.test_between_half_the_line_and_the_line_is_not_decided", "Check8.test_a_figure_just_under_half_the_line_is_not_passed_at_confidence_one_half"]),
    ("check.py", "8: a failed control does not stop the judgement",
     "    if not ok_all:" + NL + "        say(" + Q + "fail" + Q + ", text + " + Q + "; NOT JUDGED",
     "    if False:" + NL + "        say(" + Q + "fail" + Q + ", text + " + Q + "; NOT JUDGED",
     ["Check8.test_a_failed_control_stops_the_judgement"]),
    ("check.py", "8c: the floor judged as zero",
     "        ok, share = floor_ok(q[" + Q + "rms_s" + Q + "], own[" + Q + "rms_s" + Q + "], jt[" + Q + "floor_share_max" + Q + "])",
     "        ok, share = floor_ok(0.0, own[" + Q + "rms_s" + Q + "], jt[" + Q + "floor_share_max" + Q + "])",
     ["Check8.test_a_failed_control_stops_the_judgement"]),
    ("check.py", "8: the confidence read as 0.5",
     "    conf = jt[" + Q + "confidence" + Q + "]" + NL + "    lo, hi = rms_bounds",
     "    conf = 0.5" + NL + "    lo, hi = rms_bounds",
     ["Check8.test_a_figure_just_under_half_the_line_is_not_passed_at_confidence_one_half"]),
    ("check.py", "8a: the known source sized for a tenth of the move",
     "        k_dens = want_move ** 2 * cap ** 2",
     "        k_dens = 0.1 * want_move ** 2 * cap ** 2",
     ["Check8.test_the_known_source_is_sized_by_the_hand_model"]),
    ("check.py", "8b: the scaled control run at the known density",
     "sources=own_sources + [[" + Q + "known" + Q + ", scale * k_dens, every]]",
     "sources=own_sources + [[" + Q + "known" + Q + ", k_dens, every]]",
     ["Check8.test_the_known_source_is_sized_by_the_hand_model"]),
    ("check.py", "8: distinct stages' noise put on every node, not on each stage's own outputs",
     "dens[k] / 2.0, bench.stage_outputs(k)] for k in ctx[" + Q + "stage_ks" + Q + "]]",
     "dens[k] / 2.0, every] for k in ctx[" + Q + "stage_ks" + Q + "]]",
     ["Check8.test_distinct_stages_each_analysed_and_each_on_its_own_outputs"]),
    ("check.py", "8: distinct stages, only the first analysed",
     "    for k in ctx[" + Q + "stage_ks" + Q + "]:" + NL + "        nz = sim.run(",
     "    for k in ctx[" + Q + "stage_ks" + Q + "][:1]:" + NL + "        nz = sim.run(",
     ["Check8.test_distinct_stages_each_analysed_and_each_on_its_own_outputs"]),
    # ---- two-sided rules, each side broken alone
    ("check.py", "the jitter control's factor: its upper side dropped (more than twice the model passes)",
     "    in_factor = number(ratio) and 1.0 / factor <= ratio <= factor",
     "    in_factor = number(ratio) and 1.0 / factor <= ratio",
     ["Jitter.test_control"]),
    ("check.py", "the scaling: its lower side dropped",
     "    scales = number(got) and abs(got / want - 1.0) <= tolerance",
     "    scales = number(got) and (got / want - 1.0) <= tolerance",
     ["Jitter.test_scaling"]),
    ("check.py", "the scaling: its upper side dropped",
     "    scales = number(got) and abs(got / want - 1.0) <= tolerance",
     "    scales = number(got) and (1.0 - got / want) <= tolerance",
     ["Jitter.test_scaling"]),
    ("check.py", "doubling made one-sided the other way",
     "ok = number(fall_pred) and fall_pred > 0 and abs(fall - fall_pred) <= tol * fall_pred",
     "ok = number(fall_pred) and fall_pred > 0 and (fall_pred - fall) <= tol * fall_pred",
     ["Decisions.test_doubling"]),
    ("check.py", "cover: the band's lower end not checked",
     "    if not number(summary[" + Q + "fmin" + Q + "]) or summary[" + Q + "fmin" + Q + "] > band[0]:",
     "    if not number(summary[" + Q + "fmin" + Q + "]):",
     ["Decisions.test_cover"]),
    ("check.py", "cover: the band's upper end not checked",
     "    if not number(summary[" + Q + "fmax" + Q + "]) or summary[" + Q + "fmax" + Q + "] < band[1]:",
     "    if not number(summary[" + Q + "fmax" + Q + "]):",
     ["Decisions.test_cover"]),
    ("check.py", "prediction: a frequency above its stage delay's let through",
     "        if not abs(ring / p[" + Q + "frequency_ghz" + Q + "] - 1.0) <= tolerance:",
     "        if not (ring / p[" + Q + "frequency_ghz" + Q + "] - 1.0) <= tolerance:",
     ["Prediction.test_bad"]),
    ("check.py", "prediction: a frequency below its stage delay's let through",
     "        if not abs(ring / p[" + Q + "frequency_ghz" + Q + "] - 1.0) <= tolerance:",
     "        if not (1.0 - ring / p[" + Q + "frequency_ghz" + Q + "]) <= tolerance:",
     ["Prediction.test_bad"]),
    ("check.py", "prediction: the tolerance read as zero (a good prediction refused)",
     "        if not abs(ring / p[" + Q + "frequency_ghz" + Q + "] - 1.0) <= tolerance:",
     "        if not abs(ring / p[" + Q + "frequency_ghz" + Q + "] - 1.0) <= 0.0:",
     ["Prediction.test_good"]),
    # ---- the guards on what the gate reads (pass_lines.F1, the rate, the stand-in), each side
    ("check.py", "a table of GHz: an entry of 0 or below let through",
     "f > 0 and number(x, above=0)):",
     "f > 0 and number(x)):",
     ["Guards.test_tables_of_numbers_above_zero"]),
    ("check.py", "a table of GHz: an empty table let through",
     "    if not isinstance(v, dict) or not v:" + NL + "        return False" + NL + "    for k, x in v.items():",
     "    if not isinstance(v, dict):" + NL + "        return False" + NL + "    for k, x in v.items():",
     ["Guards.test_tables_of_numbers_above_zero"]),
    ("check.py", "a table of GHz: a key of 0 or below let through",
     "        if not (math.isfinite(f) and f > 0 and",
     "        if not (math.isfinite(f) and",
     ["Guards.test_tables_of_numbers_above_zero"]),
    ("check.py", "a band: 0 or below let through",
     "all(number(x, above=0) for x in v) and v[0] < v[1]",
     "all(number(x) for x in v) and v[0] < v[1]",
     ["Guards.test_numbers_above_zero_inside_the_lines", "Guards.test_the_rate_and_the_stand_in_on_each_side"]),
    ("check.py", "a band: its ends exchanged let through",
     "all(number(x, above=0) for x in v) and v[0] < v[1]",
     "all(number(x, above=0) for x in v)",
     ["Guards.test_numbers_above_zero_inside_the_lines", "Guards.test_the_rate_and_the_stand_in_on_each_side"]),
    ("check.py", "the jitter line: 0 or below let through",
     "number(v[" + Q + "5" + Q + "], above=0)",
     "number(v[" + Q + "5" + Q + "])",
     ["Guards.test_numbers_above_zero_inside_the_lines"]),
    ("check.py", "the jitter report: 0 or below let through",
     "all(number(r[k], above=0) for k in want",
     "all(number(r[k]) for k in want",
     ["Guards.test_numbers_above_zero_inside_the_lines"]),
    ("check.py", "interpolators per phase: 0 or below let through",
     "not isinstance(v, bool) and v > 0, " + Q + "a whole number above 0" + Q,
     "not isinstance(v, bool) and v > -10, " + Q + "a whole number above 0" + Q,
     ["Guards.test_numbers_above_zero_inside_the_lines"]),
    ("check.py", "the spacing line in turns: 0 or below let through",
     "(" + Q + "phase_spacing_turn_pp" + Q + ", lambda v: number(v, above=0),",
     "(" + Q + "phase_spacing_turn_pp" + Q + ", lambda v: number(v),",
     ["Guards.test_numbers_above_zero_inside_the_lines"]),
    ("check.py", "the reach line: 0 or below let through",
     "(" + Q + "schematic_line_ghz" + Q + ", lambda v: number(v, above=0),",
     "(" + Q + "schematic_line_ghz" + Q + ", lambda v: number(v),",
     ["Guards.test_numbers_above_zero_inside_the_lines"]),
    ("check.py", "the 5 Gb/s rate's divider: 0 or below let through",
     "v[" + Q + "divider" + Q + "] > 0):",
     "v[" + Q + "divider" + Q + "] > -10):",
     ["Guards.test_the_rate_and_the_stand_in_on_each_side"]),
    ("check.py", "the 5 Gb/s rate's ui: 0 or below let through",
     "        if not number(v.get(" + Q + "ui_ps" + Q + "), above=0):",
     "        if not number(v.get(" + Q + "ui_ps" + Q + ")):",
     ["Guards.test_the_rate_and_the_stand_in_on_each_side"]),
    ("check.py", "authority: pairs out of order let through",
     "        if number(a) and number(b) and not a < b:",
     "        if False:",
     ["Guards.test_pairs_exchanged_are_refused"]),
    ("check.py", "authority: pairs that are equal let through",
     "        if number(a) and number(b) and not a < b:",
     "        if number(a) and number(b) and not a <= b:",
     ["Guards.test_pairs_exchanged_are_refused"]),
    # ---- how runs that ask for no check end (README, Exit codes)
    ("check.py", "--help ends without its line",
     "        out(" + Q + "GATE F1: no run (--help), no verdict" + Q + ")",
     "        pass",
     ["Endings.test_help"]),
    ("check.py", "an unknown --only part ends without a verdict",
     "brief(p, 40)))" + NL + "                out(" + Q + "GATE F1: NOT PASSED" + Q + ")",
     "brief(p, 40)))",
     ["Endings.test_an_unknown_part"]),
    ("check.py", "a bad --jobs ends without a verdict",
     "        out(" + Q + "gate F1: --jobs must be 1 or more" + Q + ")" + NL + "        out(" + Q + "GATE F1: NOT PASSED" + Q + ")",
     "        out(" + Q + "gate F1: --jobs must be 1 or more" + Q + ")",
     ["Endings.test_no_jobs"]),
    # ---- the screen (bench.py)
    ("bench.py", "sources let through the screen",
     "        if letter != " + Q + "x" + Q + ":",
     "        if letter not in " + Q + "xvirc" + Q + ":",
     ["Screen.test_sources_and_ideal_elements_are_refused"]),
    ("bench.py", "a card the gate does not name let through the screen",
     "            raise NetlistRefused(" + Q + "line %d: the card '%s' is not one the gate takes (it takes .subckt and .ends)" + Q + " % (n, word))",
     "            continue",
     ["Screen.test_a_card_not_named_is_refused_too"]),
    ("bench.py", "every dot card let through the screen",
     "            if word in REFUSED_CARDS:" + NL
     + "                raise NetlistRefused(" + Q + "line %d: the card '%s' is refused: the gate writes models, options, supplies, stimulus and measurements itself" + Q + " % (n, word))" + NL
     + "            raise NetlistRefused(" + Q + "line %d: the card '%s' is not one the gate takes (it takes .subckt and .ends)" + Q + " % (n, word))",
     "            continue",
     ["Cards.test_cards_that_print_run_or_measure_are_refused"]),
    ("bench.py", "a refused card not named in its refusal",
     "                raise NetlistRefused(" + Q + "line %d: the card '%s' is refused: the gate writes models, options, supplies, stimulus and measurements itself" + Q + " % (n, word))",
     "                raise NetlistRefused(" + Q + "line %d: a card the gate refuses" + Q + " % n)",
     ["Screen.test_every_refused_card_is_refused_by_name", "SpeakingStub.test_netlist_that_tries_to_set_a_figure_fails_by_name"]),
    ("bench.py", "reader: characters ngspice reads differently let through",
     "        if bad:" + NL + "            raise NetlistRefused(",
     "        if False:" + NL + "            raise NetlistRefused(",
     ["Screen.test_end_of_line_comments_are_refused", "Screen.test_quotes_braces_backslash_and_non_ascii_are_refused",
      "Screen.test_parcel_comments_and_raw_text_never_reach_the_deck"]),
    ("bench.py", "reader: the carriage return and the character checks both dropped",
     "        if " + Q + BS + "r" + Q + " in raw:" + NL
     + "            raise NetlistRefused(" + Q + "line %d: a carriage return (the netlist must have LF line endings)" + Q + " % n)" + NL
     + "        bad = sorted(set(raw) - ALLOWED_CHARS)",
     "        bad = []",
     ["Screen.test_carriage_return_and_inline_comment"]),
    ("bench.py", "reader: lines starting with a blank let through",
     "        if raw[0] in " + Q + " " + BS + "t" + Q + ":",
     "        if False:",
     ["Screen.test_leading_blanks_are_refused"]),
    ("bench.py", "reader: a continuation after a comment joined, as ngspice does",
     "            if not out or not prev_kept:",
     "            if not out:",
     ["Screen.test_continuation_after_a_comment_or_blank_is_refused"]),
    ("bench.py", "reader: a continuation dropped instead of joined",
     "            out[-1] = (out[-1][0], out[-1][1] + " + Q + " " + Q + " + line[1:].strip())",
     "            out[-1] = (out[-1][0], out[-1][1])",
     ["Screen.test_continuation_cannot_carry_a_card"]),
    ("bench.py", "reader: a continuation joined without a blank",
     "            out[-1] = (out[-1][0], out[-1][1] + " + Q + " " + Q + " + line[1:].strip())",
     "            out[-1] = (out[-1][0], out[-1][1] + line[1:].strip())",
     ["Screen.test_continuation_cannot_turn_a_card_into_another"]),
    ("bench.py", "card names compared with their case",
     "        word = line.split()[0].lower()",
     "        word = line.split()[0]",
     ["Screen.test_case_does_not_hide_a_card"]),
    ("bench.py", ".ends may name anything",
     "                if len(rest_) > 1 or (rest_ and rest_[0].lower() != inside):",
     "                if False:",
     ["Screen.test_ends_may_name_only_what_it_closes"]),
    ("bench.py", "a parameter given twice let through",
     "            if key in seen:",
     "            if False:",
     ["Screen.test_expression_and_twice_refused"]),
    ("bench.py", "a netlist's own mm_ok let through",
     "            if key == " + Q + "mm_ok" + Q + ":" + NL + "                raise NetlistRefused(",
     "            if key == " + Q + "mm_ok" + Q + ":" + NL + "                continue" + NL + "                raise NetlistRefused(",
     ["Screen.test_mm_ok_set_by_netlist_refused"]),
    ("bench.py", "the kit's geometry overrides let through",
     "    allowed_params = set(p.lower() for p in allowed_params)",
     "    allowed_params = set(p.lower() for p in allowed_params) | set([" + Q + "as" + Q + ", " + Q + "ad" + Q + ", " + Q + "pd" + Q + ", " + Q + "ps" + Q + ", " + Q + "rfmode" + Q + ", " + Q + "pre_layout" + Q + ", " + Q + "trise" + Q + "])",
     ["Screen.test_param_not_allowed_refused"]),
    ("bench.py", "a stage's ports not checked",
     "        if defined[s][" + Q + "ports" + Q + "] != STAGE_PORTS:",
     "        if False:",
     ["Screen.test_ports_and_names"]),
    ("bench.py", "devices inside the netlist's own subcircuits not counted",
     "            total += 1 if call in allowed_devices else devices_under(call, path + (name,))",
     "            total += 1",
     ["Screen.test_own_subcircuit_called_and_counted"]),
    ("bench.py", "an element at the top level let through",
     "        if inside is None:" + NL + "            raise NetlistRefused(" + Q + "line %d: an element at the top level",
     "        if inside is None:" + NL + "            continue" + NL + "            raise NetlistRefused(" + Q + "line %d: an element at the top level",
     ["Screen.test_top_level_instance_refused"]),
    ("bench.py", "mm_ok not written by the gate",
     "                line = line + " + Q + " mm_ok=1" + Q,
     "                line = line",
     ["Screen.test_good_is_taken_and_every_device_gets_mm_ok"]),
    # ---- the table reader and the measurement of a ring (bench.py)
    ("bench.py", "the table reader takes a vector named twice",
     "    if len(set(names)) != len(names):" + NL + "        raise BenchError(" + Q + "%s: a vector appears twice in the header" + Q + " % path)" + NL,
     "",
     ["Table.test_repeated_vector_refused"]),
    ("bench.py", "the table reader takes a header that is not the vectors asked for",
     "    if names != [w.lower() for w in want]:",
     "    if False:",
     ["Table.test_wrong_header_or_short_row_refused"]),
    ("bench.py", "the table reader drops the last row",
     "        data.append(row)",
     "        data.append(row) if k < len(rows) - 1 else None",
     ["Table.test_good"]),
    ("bench.py", "swing floor dropped: a ring at rest counts as oscillating",
     "    if swing < min_swing_v:",
     "    if False:",
     ["Analyse.test_rest_is_not_oscillation"]),
    ("bench.py", "the period averaged over one interval too many",
     "    period = sum(periods) / len(periods)",
     "    period = sum(periods) / (len(periods) + 1)",
     ["Analyse.test_exact_ring"]),
    ("bench.py", "a phase's position not taken less k/8",
     "            vals.append((c - r) / per - k / 8.0)",
     "            vals.append((c - r) / per)",
     ["Analyse.test_one_phase_late"]),
    ("bench.py", "too few cycles not refused",
     "    if len(rise0) < min_cycles + 1:",
     "    if False:",
     ["Analyse.test_too_few_cycles"]),
    ("bench.py", "R6 C: too few cycles of a later phase not refused",
     "        if len(vals) < min_cycles:",
     "        if False:",
     ["Analyse.test_a_phase_with_too_few_cycles"]),
    ("bench.py", "the swing's growth not measured",
     "    growth = max(abs(b / a - 1.0) if a > 0 else float(" + Q + "inf" + Q + ") for a, b in zip(swings_a, swings_b))",
     "    growth = 0.0",
     ["Analyse.test_growth_is_measured"]),
    ("bench.py", "an input's charge not halved (both edges counted as one transition)",
     "        caps.append((q / 2.0 / cycles) / dv)",
     "        caps.append((q / cycles) / dv)",
     ["Analyse.test_input_capacitance_from_charge"]),
]


def authority_breaks():
    """For each value of AUTHORITY_NUMBERS a break of its lower side (any value at or below its bound taken), and
    for each with an upper side a break of that side, all aimed at Guards.test_authority_values_on_each_side."""
    with io.open(os.path.join(GATE, "check.py"), encoding="utf-8", newline="") as f:
        text = f.read()
    block = text[text.index("AUTHORITY_NUMBERS = ("):]
    block = block[:block.index(NL + ")" + NL)]
    out = []
    for line in block.split(NL):
        m = re.match(r'^    \("([\w.]+)", lambda v: (.*)\),$', line)
        if not m:
            continue
        path, pred = m.group(1), m.group(2)
        low = re.sub(r"number\(v, (above|at_least)=[^)]*\)", "number(v)", pred)
        low = re.sub(r"v >= -?\d+", "True", low)
        upper = None
        mu = re.search(r" and v <=? [0-9.]+$", pred)   # a typed far side (GF1R4, F); NOISE_STEP_MAX_PS's is by hand
        if mu:
            upper = pred[:mu.start()]
        aim = ["Guards.test_authority_values_on_each_side"]
        if low != pred:
            out.append(("check.py", "authority %s: its lower side dropped" % path, line, line.replace(pred, low), aim))
        if upper is not None:
            out.append(("check.py", "authority %s: its upper side dropped" % path, line, line.replace(pred, upper), aim))
    return out


# ---- GF1R3, section A: nothing a parcel's process can write is code to the gate
BREAKS += [
    ("check.py", "A.1: the tree's top put back at the head of sys.path",
     "HERE = os.path.dirname(os.path.abspath(__file__))" + NL + "ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))" + NL,
     "HERE = os.path.dirname(os.path.abspath(__file__))" + NL + "ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))" + NL
     + "sys.path.insert(0, ROOT)" + NL,
     ["Loading.test_the_gate_puts_nothing_on_sys_path"]),
    ("check.py", "A.1: the gate's files imported by name through a path that holds the tree (as before GF1R3)",
     "_LOADED = _load_all()" + NL,
     "sys.path.insert(0, ROOT)" + NL + "sys.path.insert(0, HERE)" + NL + "import importlib" + NL
     + "_LOADED = {n: importlib.import_module(n) for n, _ in LOAD_FROM}" + NL + "del sys.path[:2]" + NL,
     ["Loading.test_a_compiled_file_beside_a_gate_file_is_not_read"]),
    ("check.py", "A.1: a file loaded through Python's loader, which reads __pycache__",
     "        with io.open(path, " + Q + "rb" + Q + ") as f:" + NL + "            code = compile(f.read(), path, " + Q + "exec" + Q + ", dont_inherit=True)" + NL + "        exec(code, m.__dict__)" + NL,
     "        import importlib.machinery" + NL + "        importlib.machinery.SourceFileLoader(name, path).exec_module(m)" + NL,
     ["Loading.test_a_compiled_file_beside_a_gate_file_is_not_read"]),
    ("check.py", "A.2: unicode_escape not imported before the first generator (escaped() imports it on a line to escape)",
     "import encodings.unicode_escape   # noqa: E402,F401  (escaped())" + NL,
     "",
     ["Imports.test_nothing_is_imported_after_the_first_generator"]),
    ("check.py", "A.2: a module of Python's own imported after the first generator",
     "    if refused:" + NL + "        note(",
     "    import xml.dom.minidom  # noqa" + NL + "    if refused:" + NL + "        note(",
     ["Imports.test_nothing_is_imported_after_the_first_generator"]),
    ("check.py", "A.1 and A.2: the tree put on sys.path after the generator, and a module imported then by name",
     "    if refused:" + NL + "        note(",
     "    sys.path.insert(0, ROOT)" + NL + "    sys.path.insert(0, HERE)" + NL + "    import csv  # noqa" + NL + "    if refused:" + NL + "        note(",
     ["Loading.test_modules_planted_by_the_generator_are_not_run"]),
    ("check.py", "A.2: no check before the first generator",
     "    alien = self_check(" + Q + "before the first generator" + Q + ")",
     "    alien = []",
     ["Imports.test_a_foreign_module_is_a_fail_by_name"]),
    ("check.py", "A.2: no check before the last line",
     "        for w in self_check(" + Q + "before its last line" + Q + "):" + NL + "            say(" + Q + "fail" + Q + ", w)" + NL,
     "",
     ["Imports.test_a_foreign_module_is_a_fail_by_name"]),
    ("check.py", "A.2: a module from the tree taken for one of Python's own",
     "        if r in OWN_REAL or any(_within(r, d) or _within(a, d) for d in PYTHON_DIRS):",
     "        if r in OWN_REAL or any(_within(r, d) or _within(a, d) for d in PYTHON_DIRS) or _within(r, os.path.realpath(ROOT)):",
     ["Imports.test_foreign_modules"]),
    ("check.py", "A.2: a module outside the tree and outside Python's directories let through",
     "        found.append((str(name), str(f)))",
     "        found.append((str(name), str(f))) if _within(r, os.path.realpath(ROOT)) else None",
     ["Imports.test_foreign_modules"]),
    ("check.py", "A.2: Python's directories taken from the whole of sys.path (the tree's included)",
     "_PY = [p for p in sys.path if p and os.path.isabs(p) and not _within(os.path.realpath(p), os.path.realpath(ROOT))" + NL
     + "       and not _within(os.path.normpath(p), os.path.normpath(ROOT))]",
     "_PY = [p for p in sys.path if p and os.path.isabs(p)]",
     ["Imports.test_foreign_modules"]),
    ("check.py", "A.4: a directory the parcel can write kept on PATH",
     "        if d and os.path.isabs(d) and os.path.isdir(d) and not os.access(d, os.W_OK) and d not in keep and fixed_above(d):",
     "        if d and d not in keep:",
     ["Path.test_path_holds_only_directories_the_parcel_cannot_write"]),
    # ---- section B: a leftover stopped before the last line
    ("check.py", "B: the gate not made the subreaper",
     "    rc = libc.prctl(36, 1, 0, 0, 0)",
     "    rc = 0",
     ["Leftovers.test_a_leftover_cannot_write_after_the_last_line", "LastLine.test_a_chain_of_300_cannot_write_after_the_last_line"]),
    ("check.py", "B: leftovers not stopped",
     "    if not sys.platform.startswith(" + Q + "linux" + Q + "):" + NL + "        return 0, True, []" + NL + "    me = os.getpid()",
     "    return 0, True, []" + NL + "    me = os.getpid()",
     ["Leftovers.test_a_leftover_cannot_write_after_the_last_line", "LastLine.test_a_chain_of_300_cannot_write_after_the_last_line",
      "Reaping.test_chains_of_every_depth", "Reaping.test_a_tree_of_3_by_3_by_3",
      "Look.test_a_chain_in_which_each_starts_the_next_and_ends", "Look.test_the_same_chain_in_the_generators_own_group",
      "Look.test_a_chain_of_new_sessions_is_stopped_or_named", "Look.test_a_process_whose_main_thread_has_ended"]),
    # ---- section C: the supply options and the netlist's lists
    ("check.py", "C: a supply's upper bound dropped",
     "                elif not (number(o[k], above=0) and o[k] <= SUPPLY_MAX_V):",
     "                elif not number(o[k], above=0):",
     ["Guards.test_supply_options_on_each_side"]),
    ("check.py", "C: a supply's lower bound dropped",
     "                elif not (number(o[k], above=0) and o[k] <= SUPPLY_MAX_V):",
     "                elif not (number(o[k]) and o[k] <= SUPPLY_MAX_V):",
     ["Guards.test_supply_options_on_each_side"]),
    ("check.py", "C: slow_v above fast_v let through",
     "            if number(o.get(" + Q + "slow_v" + Q + ")) and number(o.get(" + Q + "fast_v" + Q + ")) and not o[" + Q + "slow_v" + Q + "] <= o[" + Q + "fast_v" + Q + "]:",
     "            if False:",
     ["Guards.test_supply_options_on_each_side"]),
    ("check.py", "C: a supply absent let through",
     "                if k not in o:" + NL + "                    bad.append((where + " + Q + "." + Q + " + k, " + Q + "absent" + Q + "))" + NL + "                elif",
     "                if k not in o:" + NL + "                    pass" + NL + "                elif",
     ["Guards.test_supply_options_on_each_side"]),
    ("check.py", "C: the report's supply absent let through",
     "            if " + Q + "also_reported_at_slow_v" + Q + " not in o:" + NL,
     "            if False:" + NL,
     ["Guards.test_supply_options_on_each_side"]),
    ("check.py", "C: the report's supply out of range let through",
     "            if not (number(v, above=0) and v <= SUPPLY_MAX_V):" + NL + "                bad.append((where + " + Q + ".also_reported_at_slow_v" + Q,
     "            if not number(v):" + NL + "                bad.append((where + " + Q + ".also_reported_at_slow_v" + Q,
     ["Guards.test_supply_options_on_each_side"]),
    ("check.py", "C: order not checked",
     "            and len(set(order)) == len(order)):",
     "            or True):",
     ["Guards.test_supply_options_on_each_side"]),
    ("check.py", "C: an option the order names but the file lacks let through",
     "        if not isinstance(o, dict):" + NL + "            bad.append((where, " + Q + "absent" + Q + "))" + NL,
     "        if not isinstance(o, dict):" + NL,
     ["Guards.test_supply_options_on_each_side"]),
    ("check.py", "C: an option without its standing let through",
     "        if not text_entry(o.get(" + Q + "standing" + Q + ")):" + NL + "            bad.append((where + " + Q + ".standing" + Q + ", " + Q + "absent" + Q + "))" + NL,
     "",
     ["Guards.test_supply_options_on_each_side"]),
    ("check.py", "C: volts beside a profile supply let through",
     "                    bad.append((where + " + Q + "." + Q + " + k, " + Q + "given beside from_profile_supply (one or the other)" + Q + "))",
     "                    pass",
     ["Guards.test_supply_options_on_each_side"]),
    ("check.py", "C: the netlist's lists not checked",
     "    return bad + supply_faults(auth) + netlist_faults(auth)",
     "    return bad + supply_faults(auth)",
     ["Guards.test_netlist_lists_on_each_side"]),
    ("check.py", "C: the supply options not checked",
     "    return bad + supply_faults(auth) + netlist_faults(auth)",
     "    return bad + netlist_faults(auth)",
     ["Guards.test_supply_options_on_each_side"]),
    ("check.py", "C: a netlist list with a name twice let through",
     "all(isinstance(x, str) and NAME.match(x) for x in v) and len(set(v)) == len(v)):",
     "all(isinstance(x, str) and NAME.match(x) for x in v)):",
     ["Guards.test_netlist_lists_on_each_side"]),
    ("check.py", "C: a netlist list's names not checked",
     "all(isinstance(x, str) and NAME.match(x) for x in v) and len(set(v)) == len(v)):",
     "len(set(v)) == len(v)):",
     ["Guards.test_netlist_lists_on_each_side"]),
    ("check.py", "C: a netlist list absent let through",
     "        if v is None:" + NL + "            bad.append((where, " + Q + "absent" + Q + "))" + NL + "        elif not (isinstance(v, list)",
     "        if v is None:" + NL + "            pass" + NL + "        elif not (isinstance(v, list)",
     ["Guards.test_netlist_lists_on_each_side"]),
    ("check.py", "C: a geometry override in the parameter lists let through",
     "    elif k.endswith(" + Q + "params" + Q + ") and any(x.lower() in PARAMS_NEVER for x in v):",
     "    elif False:",
     ["Guards.test_netlist_lists_on_each_side"]),
    ("check.py", "C: the noise step's upper guard dropped",
     "lambda v: number(v, above=0) and v <= NOISE_STEP_MAX_PS)",
     "lambda v: number(v, above=0))",
     ["Guards.test_authority_values_on_each_side"]),
    ("check.py", "C (W11): jitter.seed takes any number",
     '    ("jitter.seed", lambda v: isinstance(v, int) and not isinstance(v, bool) and v >= 1),',
     '    ("jitter.seed", lambda v: number(v, at_least=1)),',
     ["Guards.test_authority_values_on_each_side"]),
    ("check.py", "C (W11): jitter.periods takes any number",
     '    ("jitter.periods", lambda v: isinstance(v, int) and not isinstance(v, bool) and v >= 10),',
     '    ("jitter.periods", lambda v: number(v, at_least=10)),',
     ["Guards.test_authority_values_on_each_side"]),
    ("check.py", "C (W11): jitter.quiet_periods takes any number",
     '    ("jitter.quiet_periods", lambda v: isinstance(v, int) and not isinstance(v, bool) and v >= 3),',
     '    ("jitter.quiet_periods", lambda v: number(v, at_least=3)),',
     ["Guards.test_authority_values_on_each_side"]),
    ("check.py", "C (W11): spacing.seeds_first_look takes any number",
     '    ("spacing.seeds_first_look", lambda v: isinstance(v, int) and not isinstance(v, bool) and v >= 3),',
     '    ("spacing.seeds_first_look", lambda v: number(v, at_least=3)),',
     ["Guards.test_authority_values_on_each_side"]),
    ("check.py", "C (W11): spacing.seeds_second_look takes any number",
     '    ("spacing.seeds_second_look", lambda v: isinstance(v, int) and not isinstance(v, bool) and v >= 3),',
     '    ("spacing.seeds_second_look", lambda v: number(v, at_least=3)),',
     ["Guards.test_authority_values_on_each_side"]),
    ("check.py", "C (W12): an ordered pair dropped from the gate's list",
     '    ("jitter.stage_noise.white_from_f_ring", "jitter.stage_noise.white_to_f_ring"),' + NL,
     "",
     ["Guards.test_pairs_exchanged_are_refused"]),
    ("check.py", "C: a value dropped from the gate's list (the README's list no longer the code's)",
     '    ("controls.process_swap.min_rise", lambda v: number(v, at_least=0.01)),' + NL,
     "",
     ["Guards.test_the_readme_lists_every_one", "Guards.test_every_authority_value_has_its_cases"]),
    # ---- section D: the decisions and the controls
    ("check.py", "D.1 (W3): a failed 8b does not stop the judgement",
     "scale_tolerance" + Q + "])" + NL + "        ok_all &= ok" + NL,
     "scale_tolerance" + Q + "])" + NL + "        ok_all &= True" + NL,
     ["Check8.test_a_failed_8b_stops_the_judgement"]),
    ("check.py", "D.2 (W13): the unexpected error given a guard's code",
     "UNEXPECTED_EXIT = 4 ",
     "UNEXPECTED_EXIT = 2 ",
     ["UnexpectedError.test_an_error_the_gate_does_not_expect_ends_on_its_own_fail_line"]),
    ("check.py", "D.2 (W13): the --jobs guard lets 0 through (to an error)",
     "    if args.jobs < 1:",
     "    if args.jobs < 0:",
     ["Endings.test_no_jobs"]),
    ("check.py", "D.2 (W14): a part run ends 0, not 3",
     "            return 3" + NL,
     "            return 0" + NL,
     ["Endings.test_a_part_run"]),
    ("check.py", "D.3: cover takes a NaN lowest end",
     "    if not number(summary[" + Q + "fmin" + Q + "]) or summary[" + Q + "fmin" + Q + "] > band[0]:",
     "    if summary[" + Q + "fmin" + Q + "] is None or summary[" + Q + "fmin" + Q + "] > band[0]:",
     ["Decisions.test_cover"]),
    ("check.py", "D.3: cover takes a NaN highest end",
     "    if not number(summary[" + Q + "fmax" + Q + "]) or summary[" + Q + "fmax" + Q + "] < band[1]:",
     "    if summary[" + Q + "fmax" + Q + "] is None or summary[" + Q + "fmax" + Q + "] < band[1]:",
     ["Decisions.test_cover"]),
    ("check.py", "D.3: the mismatch guard takes a NaN sd",
     "    return bool(sds) and all(number(s) for s in sds) and max(sds) > min_sd",
     "    return max(sds) > min_sd",
     ["Decisions.test_mismatch_guard"]),
    ("check.py", "D.4: a figure of 0 or below not refused",
     "        if number(v) and not v > 0:" + NL,
     "        if number(v) and not v > 0 and name == " + Q + "the line" + Q + ":" + NL,
     ["Jitter.test_jitter_verdict"]),
    ("check.py", "D.4: a line of 0 or below not refused",
     "        if number(v) and not v > 0:" + NL,
     "        if number(v) and not v > 0 and name != " + Q + "the line" + Q + ":" + NL,
     ["Jitter.test_jitter_verdict"]),
    ("check.py", "D.4: the ruling's numbers out of order not refused",
     "    if number(pass_share) and number(fail_multiple) and not pass_share < fail_multiple:",
     "    if False:",
     ["Jitter.test_jitter_verdict"]),
    ("check.py", "D.4: a negative floor passes",
     "    share = floor / rms if number(floor, at_least=0) and number(rms, above=0) else float(" + Q + "nan" + Q + ")",
     "    share = floor / rms if number(floor) and number(rms, above=0) else float(" + Q + "nan" + Q + ")",
     ["Jitter.test_floor"]),
    ("check.py", "D.5 (finding 3): 8n's window below widened to 1/factor^2",
     "    return number(ratio) and 1.0 / factor <= ratio <= factor, ratio",
     "    return number(ratio) and 1.0 / factor ** 2 <= ratio <= factor, ratio",
     ["Jitter.test_noise_control"]),
    ("check.py", "D.5: 8n's lower edge made strict",
     "    return number(ratio) and 1.0 / factor <= ratio <= factor, ratio",
     "    return number(ratio) and 1.0 / factor < ratio <= factor, ratio",
     ["Jitter.test_noise_control"]),
    ("check.py", "D.5: 8n's upper edge made strict",
     "    return number(ratio) and 1.0 / factor <= ratio <= factor, ratio",
     "    return number(ratio) and 1.0 / factor <= ratio < factor, ratio",
     ["Jitter.test_noise_control"]),
    ("check.py", "D.5 (W9): distinct stages pooled",
     "    return one_circuit(circuits)" + NL,
     "    return True" + NL,
     ["Decisions.test_distinct_stages_are_not_pooled", "Circuit.test_one_device_size_or_node_apart_they_are_four"]),
    ("check.py", "D.5 (W10): the second look reuses the first look's seeds",
     "    return first, list(range(first[-1] + 1, first[-1] + 1 + second_count))",
     "    return first, list(range(first_seed, first_seed + second_count))",
     ["Decisions.test_the_second_look_has_new_seeds"]),
    ("check.py", "D.5 (W16): the ruling's pass share typed in the code",
     "        vd = jitter_verdict(rms, lo, hi, line_j, half, twice)",
     "        vd = jitter_verdict(rms, lo, hi, line_j, 0.5, twice)",
     ["Check8.test_the_rulings_numbers_come_from_authority_json"]),
    ("check.py", "D.5 (W16): the ruling's fail multiple typed in the code",
     "        vd = jitter_verdict(rms, lo, hi, line_j, half, twice)",
     "        vd = jitter_verdict(rms, lo, hi, line_j, half, 2.0)",
     ["Check8.test_the_rulings_numbers_come_from_authority_json"]),
    ("check.py", "D.5 (W17): 8n's factor typed in the code",
     "        ok_n, ratio_n = noise_control_ok(ref[" + Q + "density" + Q + "], expect, nc[" + Q + "factor" + Q + "])",
     "        ok_n, ratio_n = noise_control_ok(ref[" + Q + "density" + Q + "], expect, 1.1)",
     ["Check8.test_8n_factor_comes_from_authority_json"]),
    ("bench.py", "D.5 (W5): the sources not told apart by their tag",
     "    rng = random.Random(" + Q + "%d:%s:%s" + Q + " % (int(seed), tag, node))",
     "    rng = random.Random(" + Q + "%d:%s" + Q + " % (int(seed), node))",
     ["Jitter.test_noise_sources"]),
    ("bench.py", "D.5 (W6): the deck's sources drawn from seed 1, not the gate's seed",
     "        extra += noise_sources(tag, dens, step_ps, nodes, seed, tstop_ns)",
     "        extra += noise_sources(tag, dens, step_ps, nodes, 1, tstop_ns)",
     ["Jitter.test_the_jitter_run_carries_its_seeded_sources"]),
]

# ---- GF1R4
R4 = "test_round4."
BREAKS += [
    # A: what the generator leaves
    ("check.py", "R4 A (W8): one look only, no look again after killing",
     "        ran.update(gone)" + NL + "    return len(ran), True, []" + NL,
     "        ran.update(gone)" + NL + "        return len(ran), True, []" + NL + "    return len(ran), True, []" + NL,
     ["Reaping.test_the_look_is_made_again_after_killing"]),
    ("check.py", "R4 A (W9): no look after the generator",
     "        look_for_leftovers(" + Q + "after the generator" + Q + ", generator=True)" + NL,
     "        pass" + NL,
     ["Reaping.test_chains_of_every_depth", "Reaping.test_a_tree_of_3_by_3_by_3", "LookOrder.test_the_gate_looks_after_each_generator_around_the_simulations_and_before_its_last_line",
      "Reaping.test_a_leftover_rewriting_a_work_file_is_stopped_before_the_gate_reads"]),
    ("check.py", "R4 A (W10): SIGTERM in place of SIGKILL to each process",
     "                os.kill(q, 9)" + NL,
     "                os.kill(q, 15)" + NL,
     ["Reaping.test_the_look_is_made_again_after_killing"]),
    ("check.py", "R6 A4: SIGTERM in place of SIGKILL to each group",
     "                    os.killpg(g, 9)" + NL,
     "                    os.killpg(g, 15)" + NL,
     ["Reaping.test_the_look_is_made_again_after_killing"]),
    # either signal alone still ends a process that ignores SIGTERM: this one takes away both
    ("check.py", "R6 A4: SIGTERM in place of SIGKILL to the groups and to each process",
     KILLS, KILLS.replace(", 9)", ", 15)"),
     ["Reaping.test_processes_that_ignore_sigterm", "Reaping.test_the_look_is_made_again_after_killing"]),
    ("check.py", "R4 A: the bound in time passed in silence",
     "            return len(ran), False, running" + NL,
     "            return len(ran), True, []" + NL,
     ["Reaping.test_the_bound_in_time_is_not_passed_in_silence", "Look.test_a_look_that_cannot_stop_what_it_finds_says_so"]),
    ("check.py", "R4 A: survivors not raised",
     "    if not none_left:" + NL + "        raise Survivors(",
     "    if False:" + NL + "        raise Survivors(",
     ["Reaping.test_the_bound_in_time_is_not_passed_in_silence", "Look.test_a_look_that_cannot_stop_what_it_finds_says_so"]),
    ("check.py", "R4 A: the look counts nothing",
     "    LEFT[0] += n" + NL,
     "    LEFT[0] += 0" + NL,
     ["Reaping.test_chains_of_every_depth", "Reaping.test_a_tree_of_3_by_3_by_3", "LastLine.test_a_chain_of_300_cannot_write_after_the_last_line"]),
    ("check.py", "R4 A: only the gate's own children looked at (the tree not followed)",
     "                todo.append(c)" + NL,
     "                pass" + NL,
     ["Reaping.test_descendants_finds_a_tree_through_its_parents"]),
    ("check.py", "R4 A: zombies counted alive",
     "rest[0] not in " + Q + "ZX" + Q + " or int(rest[17]) > 1",
     "True",
     ["Look.test_a_child_that_has_ended_is_reaped_and_not_counted"]),
    ("check.py", "R4 A: no look before the first simulation",
     "    look_for_leftovers(" + Q + "before the first simulation" + Q + ")" + NL,
     "",
     ["LookOrder.test_the_gate_looks_after_each_generator_around_the_simulations_and_before_its_last_line"]),
    ("check.py", "R4 A: no look after the last simulation",
     "    look_for_leftovers(" + Q + "after the last simulation" + Q + ")" + NL,
     "",
     ["LookOrder.test_the_gate_looks_after_each_generator_around_the_simulations_and_before_its_last_line"]),
    ("check.py", "R4 A: no look before the last line",
     "            look_for_leftovers(" + Q + "before the last line" + Q + ")" + NL,
     "            pass" + NL,
     ["LookOrder.test_the_gate_looks_after_each_generator_around_the_simulations_and_before_its_last_line"]),
    # C: the start
    ("check.py", "R4 C: the start not refused in main",
     "    if started:" + NL,
     "    if False:" + NL,
     ["Start.test_each_other_start_is_refused_by_name"]),
    ("check.py", "R4 C: -X options not read",
     "    if others:" + NL,
     "    if False:" + NL,
     ["Start.test_start_faults_name_each_member", "Start.test_each_other_start_is_refused_by_name",
      "Start.test_the_directory_gates_run_gives_is_no_fault_and_any_other_is"]),
    ("check.py", "R4 C: a bytecode directory not read",
     "    if pycache_prefix is not None or " + Q + "pycache_prefix" + Q + " in xoptions:" + NL,
     "    if False:" + NL,
     ["Start.test_start_faults_name_each_member", "Start.test_the_directory_gates_run_gives_is_no_fault_and_any_other_is",
      "Start.test_the_start_gates_run_makes_is_taken"]),
    ("check.py", "R5 start: the directory gates/run gives refused (GF1R4's rule: no registered run could pass)",
     "        if why:" + NL + "            bad.append(" + Q + "a bytecode directory is set",
     "        if True:" + NL + "            bad.append(" + Q + "a bytecode directory is set",
     ["Start.test_the_directory_gates_run_gives_is_no_fault_and_any_other_is", "Start.test_the_start_gates_run_makes_is_taken"]),
    ("check.py", "R5 start: a directory other than the -X option's let through",
     "    if not isinstance(given, str) or given != prefix:" + NL,
     "    if prefix is None:" + NL,
     ["Start.test_the_directory_gates_run_gives_is_no_fault_and_any_other_is", "Start.test_start_faults_name_each_member"]),
    ("check.py", "R5 start: a relative directory let through",
     "    if not os.path.isabs(prefix):" + NL,
     "    if False:" + NL,
     ["Start.test_the_directory_gates_run_gives_is_no_fault_and_any_other_is"]),
    ("check.py", "R5 start: a directory inside the tree let through",
     "    if _within(os.path.realpath(prefix), os.path.realpath(ROOT)):" + NL,
     "    if False:" + NL,
     ["Start.test_the_directory_gates_run_gives_is_no_fault_and_any_other_is"]),
    ("check.py", "R5 start: a link or a file let through",
     "        if os.path.islink(prefix) or not os.path.isdir(prefix):" + NL,
     "        if False:" + NL,
     ["Start.test_the_directory_gates_run_gives_is_no_fault_and_any_other_is"]),
    ("check.py", "R5 start: a directory that holds files let through",
     "            if os.listdir(prefix):" + NL,
     "            if False:" + NL,
     ["Start.test_the_directory_gates_run_gives_is_no_fault_and_any_other_is", "Start.test_the_start_gates_run_makes_is_taken"]),
    ("check.py", "R4 C: -W options not read",
     "    if warnoptions:" + NL,
     "    if False:" + NL,
     ["Start.test_start_faults_name_each_member", "Start.test_each_other_start_is_refused_by_name"]),
    ("check.py", "R4 C: the README's own start refused",
     "        if got is None or bool(got) != bool(want):" + NL,
     "        if got is None or bool(got) == bool(want):" + NL,
     ["Start.test_start_faults_name_each_member", "Start.test_each_other_start_is_refused_by_name"]),
]
_FLAGS = (("isolated", 1), ("dont_write_bytecode", 1), ("ignore_environment", 1), ("no_user_site", 1),
          ("safe_path", True), ("optimize", 0), ("inspect", 0), ("interactive", 0))
for _k, (_flag, _held) in enumerate(_FLAGS):
    # the member read no more: its place taken by the next member again
    _other, _oheld = _FLAGS[(_k + 1) % len(_FLAGS)]
    BREAKS.append(("check.py", "R4 C: sys.flags.%s not read" % _flag,
                   "(" + Q + _flag + Q + ", " + repr(_held) + ")",
                   "(" + Q + _other + Q + ", " + repr(_oheld) + ")",
                   ["Start.test_start_faults_name_each_member"]))
BREAKS += [
    # D: the kit's files
    ("check.py", "R4 D: the files a library names not followed",
     "        todo += included(p)" + NL,
     "        todo += []" + NL,
     ["KitClosure.test_the_kits_files_are_followed_to_the_end"]),
    ("check.py", "R4 D: the cell library not hashed",
     "        paths.append(kits_mod.path_of(kit, " + Q + "cells" + Q + "))" + NL,
     "        pass" + NL,
     ["KitClosure.test_the_kits_files_are_followed_to_the_end"]),
    ("check.py", "R4 D: an include line not read",
     "            if os.path.isfile(q) and q not in found:" + NL,
     "            if False:" + NL,
     ["KitFiles.test_every_file_a_library_names_is_followed", "KitClosure.test_the_kits_files_are_followed_to_the_end"]),
    ("check.py", "R4 D: a path read relative to the working directory, not the file's own",
     "            q = os.path.normpath(os.path.join(os.path.dirname(path), m.group(1)))" + NL,
     "            q = os.path.normpath(m.group(1))" + NL,
     ["KitFiles.test_every_file_a_library_names_is_followed"]),
    # E: the loader (W1, W2, W4, W5), the harness (W16), check 8's refusal (W15)
    ("check.py", "R4 E (W1): a package given a search path",
     "        m.__path__ = []" + NL, "        m.__path__ = [os.path.dirname(path)]" + NL,
     ["Loader.test_a_package_is_given_no_search_path"]),
    ("check.py", "R4 E (W2): inside a Python directory by a bare prefix of the path",
     "        if r in OWN_REAL or any(_within(r, d) or _within(a, d) for d in PYTHON_DIRS):",
     "        if r in OWN_REAL or any(r.startswith(d) or a.startswith(d) for d in PYTHON_DIRS):",
     ["Loader.test_inside_a_python_directory_is_not_a_prefix_of_its_name"]),
    ("check.py", "R4 E (W4): Python's directories by their given path only, not their real path",
     "    return tuple(sorted({os.path.realpath(p) for p in paths} | {os.path.normpath(p) for p in paths}))",
     "    return tuple(sorted({os.path.normpath(p) for p in paths}))",
     ["Loader.test_pythons_directories_by_given_and_real_path", "Loader.test_a_module_under_the_real_path_of_a_linked_python_directory_is_its_own"]),
    ("check.py", "R4 E (W5): a loaded file's own SystemExit not caught",
     "        except BaseException as exc:      # noqa: B902",
     "        except Exception as exc:      # noqa: B902",
     ["Loader.test_a_files_own_system_exit_is_a_fail_line"]),
    ("check.py", "R4 E (W15): an upper bound of 0 or below not refused",
     "(" + Q + "its lower bound" + Q + ", lo), (" + Q + "its upper bound" + Q + ", hi), ",
     "(" + Q + "its lower bound" + Q + ", lo), ",
     ["JitterRefusal.test_each_bound_and_the_pass_share_not_above_0"]),
    ("tests/breaks.py", "R4 E (W16): an aimed test's ERROR counted as a catch",
     "    newly = sorted(n for n in was_ok if res[n] == " + Q + "FAIL" + Q + ")",
     "    newly = sorted(n for n in was_ok if res[n] in (" + Q + "FAIL" + Q + ", " + Q + "ERROR" + Q + "))",
     ["Harness.test_the_three_kinds_are_kept_apart"]),
    ("tests/breaks.py", "R4 E: a test gone counted as a miss, not apart",
     "    if missing and (gone" + " or any(",
     "    if missing and (False" + " or any(",
     ["Harness.test_the_three_kinds_are_kept_apart"]),
    # E.3 and F9
    ("check.py", "R4 E.3: fast_v beside a profile supply let through",
     "            for k in (" + Q + "slow_v" + Q + ", " + Q + "fast_v" + Q + "):" + NL + "                if k in o:",
     "            for k in (" + Q + "slow_v" + Q + ",):" + NL + "                if k in o:",
     ["Guards.test_supply_options_on_each_side"]),
    ("check.py", "R4 F9: no option named core_regulated let through",
     "    if " + Q + "core_regulated" + Q + " not in order:" + NL,
     "    if False:" + NL,
     ["Guards.test_supply_options_on_each_side"]),
    ("check.py", "R4 F9: the model overrides let through on the parameter lists",
     "                " + Q + "rfmode" + Q + ", " + Q + "pre_layout" + Q + ", " + Q + "trise" + Q + ", " + Q + "z1" + Q + ", " + Q + "z2" + Q + ")",
     "                )",
     ["Guards.test_netlist_lists_on_each_side"]),
    ("check.py", "R4 F9: a pass share not above 0 left to 'undecided'",
     "    if number(pass_share) and not pass_share > 0:" + NL,
     "    if False:" + NL,
     ["JitterRefusal.test_each_bound_and_the_pass_share_not_above_0"]),
    ("check.py", "R4 F9: --only naming no part taken",
     "    if args.only is not None and not [p for p in args.only.split(" + Q + "," + Q + ") if p.strip()]:" + NL,
     "    if False:" + NL,
     ["OnlyNothing.test_an_only_that_names_no_part_is_refused"]),
    # F11 and W7
    ("check.py", "R4 F11: a link kept on PATH",
     "    if os.path.realpath(d) != os.path.abspath(d):" + NL,
     "    if False:" + NL,
     ["PathMore.test_a_link_and_a_directory_in_a_writable_parent_are_not_kept"]),
    ("check.py", "R4 F11: a directory in a writable parent kept on PATH",
     "        if os.access(up, os.W_OK):" + NL,
     "        if False:" + NL,
     ["PathMore.test_a_link_and_a_directory_in_a_writable_parent_are_not_kept"]),
    ("check.py", "R4 E (W7): a relative directory kept on PATH",
     "        if d and os.path.isabs(d) and os.path.isdir(d)",
     "        if d and os.path.isdir(d)",
     ["PathMore.test_a_relative_directory_is_not_kept"]),
]
BREAKS += [
    # GF1R5: check 5c, the kits' own profiles, the (B) FAIL of a whole run
    ("check.py", "R5 5c: sizes compared by their spelling",
     "(k, size_value(v)) for k, v in ps",
     "(k, v) for k, v in ps",
     ["Sizes.test_one_size_written_two_ways_is_one_size", "Sizes.test_a_generator_that_only_writes_its_sizes_another_way_fails_5c"]),
    ("check.py", "R5 5c: the suffix meg read as m",
     Q + "meg" + Q + ": 1e6",
     Q + "meg" + Q + ": 1e-3",
     ["Sizes.test_one_size_written_two_ways_is_one_size"]),
    ("check.py", "R5 5c: sizes told apart past six figures",
     "    return " + Q + "%.6g" + Q + " % (float",
     "    return " + Q + "%.17g" + Q + " % (float",
     ["Sizes.test_one_size_written_two_ways_is_one_size"]),
    ("check.py", "R5 5c: a second netlist the gate does not take left to the gate's own stop",
     "    except bench.NetlistRefused as exc:" + NL + "        raise Refused(",
     "    except ZeroDivisionError as exc:" + NL + "        raise Refused(",
     ["Sizes.test_a_second_netlist_the_gate_does_not_take_is_5cs_fail", "Generator.test_a_stage_netlist_that_cannot_be_taken"]),
    ("authority.json", "R5: sky130A's own p-channel transistor off the allow-list",
     "   " + Q + "sky130_fd_pr__pfet_01v8_hvt" + Q + "," + NL,
     "",
     ["KitProfiles.test_the_profiles_own_transistors_are_on_the_allow_lists"]),
    ("stubs/ringstub.py", "R5: the stub asks the profile for a length it does not hold",
     "    l = shortest[prof.kit][" + Q + "value" + Q + "]" + NL,
     "    l = prof.device(" + Q + "nmos" + Q + ")[" + Q + "l_min_um" + Q + "].value()" + NL,
     ["KitProfiles.test_the_passing_stub_sizes_itself_on_each_kits_profile"]),
    ("check.py", "R5: a whole run's (B) FAIL left to the gate's own stop",
     "    except Survivors as exc:" + NL + "        out(" + Q + "FAIL   (B)",
     "    except ZeroDivisionError as exc:" + NL + "        out(" + Q + "FAIL   (B)",
     ["Leftovers.test_a_whole_run_ends_on_the_b_fail"]),
]
BREAKS += authority_breaks()

# ---- GF1R5's mends after WF1d and WF1e, named R6 and by the brief's part
RING_PASS, LATER = "Ring.test_a_good_ring_passes_whole", "Ring.test_a_process_alive_at_a_later_look_is_a_fail_by_name"
ENDINGS, CHANGED = "Ring.test_each_other_ending_stops_what_runs_and_says_so", "Ring.test_a_file_the_gate_rests_on_that_changes_is_a_fail_naming_it"
START, PREFIX = "Start.test_start_faults_name_each_member", "Start.test_the_directory_gates_run_gives_is_no_fault_and_any_other_is"
SIZES, LINES5C = "Sizes.test_one_size_written_two_ways_is_one_size", "Sizes.test_every_device_line_is_read_and_their_order_is_not"
ORDER = "LookOrder.test_the_gate_looks_after_each_generator_around_the_simulations_and_before_its_last_line"
FAILS = "FailLines.test_each_line_is_met_and_no_other_is_in_the_code"
BREAKS += [
    # A1: four stages that are one circuit
    ("bench.py", "R6 A1: a stage's own name taken for a part of its circuit",
     "            words = words[:1] + words[2:]" + NL, "            pass" + NL,
     ["Circuit.test_four_stages_with_the_same_lines_are_one_circuit", "Ring.test_the_two_forms_of_one_circuit_are_judged_alike"]),
    ("bench.py", "R6 A1: the name after .ends taken for a part of its circuit",
     "            words = words[:1]" + NL, "            pass" + NL,
     ["Circuit.test_four_stages_with_the_same_lines_are_one_circuit"]),
    ("bench.py", "R6 A1: letter case held to be a difference",
     "        words = line.lower().split()" + NL + "        if words[0] == " + Q + ".subckt",
     "        words = line.split()" + NL + "        if words[0] == " + Q + ".subckt",
     ["Circuit.test_four_stages_with_the_same_lines_are_one_circuit"]),
    ("bench.py", "R6 A1: the order of a stage's lines not held",
     "    return " + Q + BS + "n" + Q + ".join(own)", "    return " + Q + BS + "n" + Q + ".join(sorted(own))",
     ["Circuit.test_one_device_size_or_node_apart_they_are_four"]),
    ("bench.py", "R6 A1: a stage's circuit told by its devices' names and models, without their sizes",
     "            own.append(" + Q + " " + Q + ".join(words))", "            own.append(" + Q + " " + Q + ".join(w for w in words if " + Q + "=" + Q + " not in w))",
     ["Circuit.test_one_device_size_or_node_apart_they_are_four"]),
    ("bench.py", "R6 A1: the stages told apart by their names alone (as before)",
     ", stages, [stage_circuit(lines, s) for s in stages]), count", ", stages), count",
     ["Circuit.test_four_stages_with_the_same_lines_are_one_circuit", "Ring.test_the_two_forms_of_one_circuit_are_judged_alike"]),
    ("bench.py", "R6 A1: a call to a subcircuit of another name taken for the same",
     "        if inside:" + NL + "            own.append(", "        if inside:" + NL + "            words = [w.split(" + Q + "tail_" + Q + ")[0] for w in words]" + NL + "            own.append(",
     ["Circuit.test_a_subcircuit_the_stages_call"]),
    ("check.py", "R6 A1: each phase's own sd not used where the four are not one circuit",
     "    return [math.sqrt(sum(d[k] ** 2 for d in devs) / n) for k in range(8)], n, offsets",
     "    return [math.sqrt(sum(x * x for d in devs for x in d) / (8.0 * n))] * 8, n, offsets",
     ["Circuit.test_the_figure_reads_higher_with_each_phase_its_own_sd"]),
    # A2: node counts, reasons
    ("bench.py", "R6 A2: a kit device's number of nodes not held",
     "                if nodes_given != device_nodes[call]:", "                if False:",
     ["Nodes.test_each_device_takes_as_many_nodes_as_it_has", "ScreenRows.test_each_refusal_by_its_own_words"]),
    ("authority.json", "R6 A2: a resistor given the transistors' number of nodes",
     Q + "rppd" + Q + ": 3", Q + "rppd" + Q + ": 4",
     ["Nodes.test_the_counts_are_the_kits_own", "Nodes.test_each_device_takes_as_many_nodes_as_it_has"]),
    ("check.py", "R6 A2: the whole log told, not the lines that name an error",
     "([w for w in told[1:] if ERROR_WORDS.search(w)] or told[1:])", "told[1:]",
     ["Reasons.test_the_simulators_own_words"]),
    ("check.py", "R6 A2: a run that gave no table not marked",
     Q + "oscillates" + Q + ": False, " + Q + "no_table" + Q + ": True, " + Q + "why" + Q + ": " + Q + "the run failed",
     Q + "oscillates" + Q + ": False, " + Q + "why" + Q + ": " + Q + "the run failed",
     ["Reasons.test_a_time_out_an_error_and_a_still_ring_read_differently"]),
    ("check.py", "R6 A2: a run that gave no table not named beside a ring that stands still",
     "    if lost and not none[0].get(" + Q + "no_table" + Q + "):", "    if False:",
     ["Reasons.test_a_run_that_gave_no_table_is_named_beside_a_ring_that_stands_still", FAILS]),
    ("check.py", "R6 A2: a table that is missing told by its path, not by the simulator's log",
     "        except (bench.BenchError, OSError) as exc:" + NL + "            # ngspice", "        except ZeroDivisionError as exc:" + NL + "            # ngspice",
     ["Reasons.test_a_simulator_that_ends_without_its_table_is_told_by_its_log"]),
    ("check.py", "R6 A2: an error's lines run together",
     Q + " " + Q + " if told.endswith(" + Q + ":" + Q + ") else " + Q + "; " + Q, Q + " " + Q,
     ["Reasons.test_one_line"]),
    ("check.py", "R6 A2: the reason left out where a sweep oscillates nowhere",
     "        return no_oscillation(s[1] if s else cin[(name, corner_name)][2])", "        return " + Q + "it does not" + Q,
     [FAILS]),
    # A3, C2: check 5c
    ("check.py", "R6 A3: 5c's second netlist read past the screen",
     "                    other, _ = read_stage(scaled_dir, name, nl[" + Q + "devices" + Q + "], nl[" + Q + "params" + Q + "], nl[" + Q + "device_nodes" + Q + "])",
     "                    other = io.open(stage_file(scaled_dir, name), encoding=" + Q + "utf-8" + Q + ").read()",
     ["Second.test_the_second_netlist_is_screened_as_the_first"]),
    ("check.py", "R6 C (M18): one option that follows the profile is enough",
     "            if same:" + NL, "            if len(same) == len(options):" + NL,
     ["Second.test_every_option_must_follow_the_profile"]),
    ("check.py", "R6 C: sizes told apart to three figures only",
     "    return " + Q + "%.6g" + Q + " % (float", "    return " + Q + "%.3g" + Q + " % (float",
     [SIZES]),
    ("check.py", "R6 C: the order of the device lines taken for a size",
     "    return sorted(out)" + NL, "    return out" + NL,
     [LINES5C]),
    ("check.py", "R6 C: a device line in small letters passed over",
     "        if line.lower().startswith(" + Q + "x" + Q + "):", "        if line.startswith(" + Q + "X" + Q + "):",
     [LINES5C]),
    ("authority.json", "R6 C: the stub's shortest length on SG13G2 another",
     Q + "value" + Q + ": 0.13", Q + "value" + Q + ": 0.15",
     ["KitProfiles.test_the_passing_stub_sizes_itself_on_each_kits_profile"]),
    # A4 to A7: the look
    ("check.py", "R6 A4: the look ends on a reading of /proc, not on the kernel's answer",
     "        ran.update(gone)" + NL, "        ran.update(gone)" + NL + "        left = bool(running)" + NL,
     ["Look.test_a_chain_is_not_taken_for_ended_on_a_reading", "Look.test_a_look_that_cannot_stop_what_it_finds_says_so"]),
    ("check.py", "R6 A4: no process group killed, each process by its number only",
     "                    os.killpg(g, 9)" + NL, "                    pass" + NL,
     ["Look.test_a_group_below_the_gate_is_killed_whole_and_the_gates_own_never"]),
    ("check.py", "R6 A4 (W21, sister): a process whose main thread has ended taken for ended",
     " or int(rest[17]) > 1", "",
     ["Look.test_a_process_whose_main_thread_has_ended"]),
    ("check.py", "R6 A4: a child whose end sends no signal not waited for",
     "WALL = 0x40000000", "WALL = 0",
     ["Look.test_a_child_whose_end_sends_no_signal_is_seen"]),
    ("check.py", "R6 A4: a chain that cannot be stopped passed in silence (the bound's answer)",
     "        if time.monotonic() - t0 > bound_s:" + NL, "        if time.monotonic() - t0 > bound_s and running:" + NL,
     ["Look.test_a_look_that_cannot_stop_what_it_finds_says_so"]),
    ("check.py", "R6 C (W10): what had ended before the look counted",
     "    _, left = reap_children()", "    gone, left = reap_children()" + NL + "    ran.update(gone)",
     ["Look.test_a_child_that_has_ended_is_reaped_and_not_counted"]),
    ("check.py", "R6 C (W21): the state read after the first bracket of a name",
     "st.rindex(" + Q + ")" + Q + ")", "st.index(" + Q + ")" + Q + ")",
     ["Look.test_a_name_that_holds_what_the_reading_looks_for"]),
    ("check.py", "R6 C (W26): a stopped process taken for ended",
     "rest[0] not in " + Q + "ZX" + Q, "rest[0] not in " + Q + "ZXTt" + Q,
     ["Look.test_a_stopped_process_is_alive"]),
    ("check.py", "R6 C (W20): no look after a generator that failed or ran past its time",
     "    finally:" + NL + "        # the generator itself first", "    except ZeroDivisionError:" + NL + "        pass" + NL + "    else:" + NL + "        # the generator itself first",
     ["Look.test_a_generator_that_fails_or_runs_past_its_time_leaves_nothing"]),
    ("check.py", "R6 A7: a generator past its time left for the look, and counted",
     "            p.kill()" + NL, "            pass" + NL,
     ["Look.test_a_generator_that_fails_or_runs_past_its_time_leaves_nothing"]),
    ("check.py", "R6 A7: the helpers in the generator's own session killed before the look, so not counted",
     " and not sys.platform.startswith(" + Q + "linux" + Q + "):" + NL + "            try:" + NL + "                os.killpg(p.pid, 9)",
     ":" + NL + "            try:" + NL + "                os.killpg(p.pid, 9)" + NL + "                time.sleep(0.5)",
     ["Look.test_helpers_in_the_generators_own_session_are_counted"]),
    ("check.py", "R6 A6: a process found at a later look passed over in silence",
     "    elif n:" + NL + "        raise Survivors(", "    elif False:" + NL + "        raise Survivors(",
     ["Look.test_a_process_found_at_any_other_look_is_a_fail", LATER]),
    ("check.py", "R6 A6: no look after the last simulation that is judged",
     "            look_for_leftovers(" + Q + "after the last simulation that is judged" + Q + ")" + NL, "",
     [ORDER, LATER]),
    ("check.py", "R6 A5: the note that none was found alive beside the look that found one",
     "        if LEFT[0] and none_alive:", "        if LEFT[0]:",
     ["Ring.test_the_note_of_what_was_left_stands_only_beside_a_look_that_found_nothing"]),
    # A8, A9
    ("check.py", "R6 A8: the kit's name not guarded",
     "    if not (isinstance(auth, dict) and text_entry(auth.get(" + Q + "kit" + Q + "))):", "    if False:",
     ["Guards.test_the_kit_on_each_side"]),
    ("check.py", "R6 A8: a table of node counts absent let through",
     "        if v is None:" + NL + "            bad.append((where, " + Q + "absent" + Q + "))" + NL + "        elif not (isinstance(v, dict)",
     "        if v is None:" + NL + "            pass" + NL + "        elif not (isinstance(v, dict)",
     ["Guards.test_node_counts_on_each_side"]),
    ("check.py", "R6 A8: a device without its number of nodes let through",
     "        elif not (isinstance(v, dict) and isinstance(names, list) and set(v) == {x for x in names if isinstance(x, str)}):",
     "        elif not isinstance(v, dict):",
     ["Guards.test_node_counts_on_each_side"]),
    ("check.py", "R6 A8: a number of nodes below 2 let through",
     " and v[d] >= 2)]", ")]",
     ["Guards.test_node_counts_on_each_side"]),
    ("check.py", "R6 A9: the look's time held by the clock that can be set back",
     "    t0 = time.monotonic()" + NL + "    _, left = reap_children()", "    t0 = time.time()" + NL + "    _, left = reap_children()",
     ["Reasons.test_no_time_limit_is_held_by_the_clock_that_can_be_set_back"]),
    ("check.py", "R6 A9: a profile that does not load told by its first line only",
     "5a  the profile does not load: %s" + Q + " % one_line(exc))", "5a  the profile does not load: %s" + Q + " % str(exc).split(" + Q + BS + "n" + Q + ")[0])",
     ["Generator.test_a_profile_that_is_not_taken"]),
    # C1: the rules of GF1R4's round that nothing held
    ("check.py", "R6 C (W1): the last look's (B) FAIL not said",
     "            say(" + Q + "fail" + Q + ", " + Q + "(B)  %s; nothing above is judged" + Q + " % exc)", "            pass",
     [LATER]),
    ("check.py", "R6 C (W3): an interrupt stops nothing",
     "    except KeyboardInterrupt:" + NL + "        stop_descendants(LOOK_S[0])" + NL, "    except KeyboardInterrupt:" + NL,
     [ENDINGS]),
    ("check.py", "R6 C (W4): an interrupt exits 0",
     "        code = 130" + NL, "        code = 0" + NL,
     [ENDINGS]),
    ("check.py", "R6 C (W5): the gate's own error stops nothing",
     "        stop_descendants(LOOK_S[0])" + NL + "        for w in self_check(", "        for w in self_check(",
     [ENDINGS]),
    ("check.py", "R6 C (W6): no killing once more after a (B) FAIL",
     "        stop_descendants(LOOK_S[0])" + NL + "        out(" + Q + "GATE F1: NOT PASSED" + Q + ")" + NL + "        code = 1" + NL,
     "        out(" + Q + "GATE F1: NOT PASSED" + Q + ")" + NL + "        code = 1" + NL,
     [ENDINGS]),
    ("check.py", "R6 C (W11): generator.leftover_s never read",
     "    LOOK_S[0] = auth[" + Q + "generator" + Q + "][" + Q + "leftover_s" + Q + "]" + NL, "",
     [RING_PASS]),
    ("check.py", "R6 C (W18): PATH not narrowed in main",
     "    os.environ[" + Q + "PATH" + Q + "] = trusted_path(os.environ.get(" + Q + "PATH" + Q + "))" + NL, "",
     [RING_PASS]),
    ("check.py", "R6 C (W14): a file two others name taken again",
     "        if p in seen:" + NL, "        if outp.count(p) > 1:" + NL,
     ["KitFilesMore.test_a_file_two_others_name_is_taken_once_and_a_loop_ends"]),
    ("check.py", "R6 C (W27): the kit's files not hashed in main",
     "        watched += kit_files(kit)" + NL, "        pass" + NL,
     [CHANGED]),
    ("check.py", "R6 C (W15): sky130A's files not hashed",
     "            watched += kit_files(sky_prof.kit)" + NL, "            pass" + NL,
     [CHANGED]),
    ("check.py", "R6 C (W25): a changed file not said",
     "            if changed:" + NL + "                say(", "            if False:" + NL + "                say(",
     [CHANGED]),
    ("check.py", "R6 C (W17): a Python without safe_path refused",
     "            continue   # before Python 3.11", "            pass   # before Python 3.11",
     [START]),
    ("check.py", "R6 C: a flag at 2 taken for one not set",
     "        if got is None or bool(got) != bool(want):", "        if got is None or (got == 1) != (want == 1):",
     [START]),
    ("check.py", "R6 C: any flag missing from Python passed over",
     "        if got is None and name == " + Q + "safe_path" + Q + ":", "        if got is None:",
     [START]),
    ("check.py", "R6 C: a bytecode directory that cannot be read let through",
     "            return " + Q + "it cannot be read (%s)" + Q + " % type(exc).__name__" + NL, "            return None" + NL,
     [PREFIX]),
    ("check.py", "R6 C: a link that leads nowhere taken for an absent directory",
     "    if os.path.lexists(prefix):", "    if os.path.exists(prefix):",
     [PREFIX]),
    ("check.py", "R6 C: an absent bytecode directory refused",
     "    if os.path.lexists(prefix):", "    if True:",
     [PREFIX, "Start.test_the_start_gates_run_makes_is_taken"]),
    ("check.py", "R6 C: a directory in the tree by a link above it let through",
     "    if _within(os.path.realpath(prefix), os.path.realpath(ROOT)):", "    if _within(os.path.normpath(prefix), os.path.normpath(ROOT)):",
     [PREFIX]),
    ("check.py", "R6 C: PATH, only the directory directly above looked at",
     "        up = nxt" + NL, "        return True" + NL,
     ["PathMore.test_a_link_and_a_directory_in_a_writable_parent_are_not_kept"]),
    # C4: the refusals and the FAIL lines
    ("bench.py", "R6 C: a refusal of the screen that no case meets",
     "    if min(counts) == 0:" + NL, "    if min(counts) > 100000:" + NL + "        raise NetlistRefused(" + Q + "more devices than the gate takes" + Q + ")" + NL + "    if min(counts) == 0:" + NL,
     ["ScreenRows.test_the_codes_own_list_of_refusals"]),
    ("check.py", "R6 C: a command line the parser refuses ends without the gate's last line",
     "        out(" + Q + "gate F1: %s" + Q + " % brief(message))" + NL + "        out(" + Q + "GATE F1: NOT PASSED" + Q + ")" + NL, "        out(" + Q + "gate F1: %s" + Q + " % brief(message))" + NL,
     ["Endings.test_an_unknown_option_and_a_value_of_the_wrong_kind"]),
    ("check.py", "R6 C: a passed verdict with a failed check",
     "        passed = OUT[" + Q + "fail" + Q + "] == 0 and OUT[" + Q + "pass" + Q + "] > 0", "        passed = OUT[" + Q + "pass" + Q + "] > 0",
     ["FailLines.test_a_failed_check_is_not_a_pass_of_the_whole"]),
    ("check.py", "R6 C: a generator past its time told as one that ended",
     "        except subprocess.TimeoutExpired:" + NL + "            raise Refused(", "        except ZeroDivisionError:" + NL + "            raise Refused(",
     ["Generator.test_each_refusal_of_the_generator_and_its_prediction"]),
    ("check.py", "R6 C: a prediction that is no JSON left to the gate's own stop",
     "    except (ValueError, Refused) as exc:" + NL + "        raise Refused(" + Q + "prediction.json: ", "    except ZeroDivisionError as exc:" + NL + "        raise Refused(" + Q + "prediction.json: ",
     ["Generator.test_each_refusal_of_the_generator_and_its_prediction"]),
    ("check.py", "R6 C: a netlist that is not UTF-8 left to the gate's own stop",
     "    except (OSError, ValueError) as exc:" + NL + "        raise Refused(" + Q + "the stage netlist", "    except OSError as exc:" + NL + "        raise Refused(" + Q + "the stage netlist",
     ["Generator.test_a_stage_netlist_that_cannot_be_taken"]),
    ("check.py", "R6 C: a profile of another kit taken",
     "    if kit != auth[" + Q + "kit" + Q + "]:", "    if False:",
     ["Generator.test_a_profile_that_is_not_taken"]),
]
for _s, _less in (("t", "1e9"), ("g", "1e6"), ("p", "1e-15"), ("f", "1e-12")):
    BREAKS.append(("check.py", "R6 C: the suffix %s read as another" % _s, Q + _s + Q + ": 1e" + {"t": "12", "g": "9", "p": "-12", "f": "-15"}[_s],
                   Q + _s + Q + ": " + _less, [SIZES]))


def source(fname):
    with io.open(os.path.join(GATE, fname), encoding="utf-8", newline="") as f:
        return f.read()


def shortest(text, start, end):
    """text[start:n] with the smallest n from end on at which it is found once in text."""
    n = end
    while text.count(text[start:n]) > 1 and n < len(text):
        n += 1
    return text[start:n]


# the screen's refusals whose condition, taken away, only makes the screen crash: there the words are taken away
CRASH = ("line %d: a .subckt with no proper name", "line %d: .ends with no .subckt open", "line %d: an element at the top level",
         "line %d: an X line with no subcircuit name", "there is no subcircuit named", "the subcircuit '%s' calls itself", "line %d: a call to '%s'")


def refusal_breaks():
    """For each refusal of the screen (bench.py) and of the generator's files (check.py, from run_generator to
    size_value) that stands under an if of its own: that condition taken away."""
    out = []
    for fname, kind, first, last in (("bench.py", "NetlistRefused", "", ""), ("check.py", "Refused", NL + "def run_generator(", NL + "def size_value(")):
        text = source(fname)
        a, b = (text.index(first), text.index(last)) if first else (0, len(text))
        for m in re.finditer(r'(?m)^( *)(if|elif) ([^\n]*):\n\1    raise %s\(\s*"((?:[^"\\]|\\.)*)"' % kind, text):
            if not a <= m.start() < b:
                continue
            old, said = shortest(text, m.start(), m.start(4) + 8), m.group(4)
            if said.startswith(CRASH):
                new = old[:m.start(4) - m.start()] + "?" + old[m.start(4) - m.start():]
            else:
                new = m.group(1) + m.group(2) + " False:" + old[old.index(NL):]
            aims = (["ScreenRows.test_each_refusal_by_its_own_words"] if fname == "bench.py" else
                    ["Generator.test_a_stage_netlist_that_cannot_be_taken"] if "wrote no %s" in said else
                    ["Generator.test_each_refusal_of_the_generator_and_its_prediction"])
            out.append((fname, "refusal: " + said[:60], old, new, aims))
    return out


def told_breaks():
    """For each FAIL line of check.py on a ring's own figures or on what the generator wrote: printed as a report."""
    text, out = source("check.py"), []
    for m in re.finditer(r'say\(("fail"|"pass" if [^\n]* else "fail"),\s*"((?:[^"\\]|\\.)*)"', text):
        said = m.group(2)
        if re.match(r"\([ABCal]|%s|8[abc] |5a  %s$", said):
            continue   # breaks of their own, above and in GF1R3's and GF1R4's lists; 5a of prctl: no test
        old = shortest(text, m.start(), m.start(2) + 8)
        aims = [{"5a  the profile": "Generator.test_a_profile_that_is_not_taken", "5a  the generator": "Generator.test_each_refusal_of_the_generator_and_its_prediction",
                 "5b  option %s: %s": "Generator.test_a_stage_netlist_that_cannot_be_taken", "5c  with every": "Second.test_every_option_must_follow_the_profile",
                 "5c  the generator": "Second.test_the_second_netlist_is_screened_as_the_first"}.get(k)
                for k in ("5a  the profile", "5a  the generator", "5b  option %s: %s", "5c  with every", "5c  the generator") if said.startswith(k)]
        out.append(("check.py", "a FAIL not said: " + said[:56], old, "say(" + Q + "report" + Q + old[4 + len(m.group(1)):], aims or [FAILS]))
    return out


BREAKS += refusal_breaks() + told_breaks()

RESULT = re.compile(r"^(test\w+) \(([\w.]+)\)(?: \[(.*?)\])?(?: \(.*?\))? \.\.\. (ok|FAIL|ERROR|skipped.*|expected failure|unexpected success)$")
RESULT_SUB = re.compile(r"^(FAIL|ERROR): (test\w+) \(([\w.]+)\)(?: \[(.*?)\])?(?: \(.*?\))?$")


def copy_tree(dst):
    for d in COPIED:
        shutil.copytree(os.path.join(ROOT, d), os.path.join(dst, d), ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    shutil.copytree(GATE, os.path.join(dst, *GATE_REL.split("/")), ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))


def run_tests(tree, only=()):
    """{test name: 'ok' | 'FAIL' | 'ERROR' | 'skipped'} from a verbose run in the copy, subtests by their own name;
    of the tests named in only (Class.test each) when any is, else of all."""
    try:
        p = subprocess.run([sys.executable, "-I", "-B", "-m", "unittest", "discover", "-s", GATE_REL + "/tests", "-t", ".", "-v"]
                           + [w for a in only for w in ("-k", "*." + a)],
                           cwd=tree, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=1800)
    except subprocess.TimeoutExpired:
        return {"__timeout__": "ERROR"}, None, "timed out"
    text = p.stdout.decode("utf-8", "replace")
    res = {}
    for line in text.splitlines():
        m = RESULT.match(line.strip())
        if m:
            name = "%s.%s" % (m.group(2), m.group(1))
            word = m.group(4)
            res[name] = "skipped" if word.startswith("skipped") else word
        m = RESULT_SUB.match(line.strip())
        if m:
            name = "%s.%s" % (m.group(3), m.group(2))
            if m.group(4):
                name += " [%s]" % m.group(4)
            res[name] = m.group(1)
    return res, p.returncode, text


def aimed(name, aim):
    """Whether a result's name (module.Class.test.test, maybe with ' [subtest]') is the test 'Class.test'."""
    return ("." + aim + ".") in ("." + name.split(" [")[0] + ".")


def judge(aims, r1, res):
    """GF1R4, E.2: ('caught' | 'erred' | 'missed', the tests newly failing, the aimed tests that did not fail) for one
    break: res its run, r1 the unbroken run. Caught only when every aimed test FAILs (its own assertion); an aimed test
    that erred, a run that timed out and an aimed test gone are 'erred', counted apart; anything else is 'missed'."""
    was_ok = [n for n in res if r1.get(n) == "ok" or r1.get(n.split(" [")[0]) == "ok"]
    newly = sorted(n for n in was_ok if res[n] == "FAIL")
    errs = sorted(n for n in was_ok if res[n] == "ERROR")
    gone = [a for a in aims if not any(aimed(n, a) for n in res)]
    missing = [a for a in aims if not any(aimed(n, a) for n in newly)]
    # a time-out's result holds no test's name (run_tests), so its aimed tests are gone: run C of GF1R4 showed a
    # clause of its own for it held nothing
    if missing and (gone or any(aimed(n, a) for n in errs for a in missing)):
        return "erred", newly, missing
    return ("missed" if missing else "caught"), newly, missing


def one(src_tree, brk, only_aimed=False):
    fname, what, old, new, aims = brk
    d = tempfile.mkdtemp(prefix="f1break-")
    try:
        tree = os.path.join(d, "t")
        shutil.copytree(src_tree, tree)
        path = os.path.join(tree, *GATE_REL.split("/"), fname)
        with io.open(path, encoding="utf-8", newline="") as f:
            text = f.read()
        n = text.count(old)
        if n != 1:
            return None, "its text is found %d times" % n
        with io.open(path, "w", encoding="utf-8", newline="") as f:
            f.write(text.replace(old, new))
        res, _, _ = run_tests(tree, aims if only_aimed else ())
        return res, ""
    finally:
        shutil.rmtree(d, ignore_errors=True)


def main(argv):
    valued = {j for i, a in enumerate(argv[:-1]) if a in ("--match", "--share") for j in (i, i + 1)}
    unknown = [a for i, a in enumerate(argv) if i not in valued and a not in ("--list", "--aimed")]
    if unknown:
        print("breaks: not an option, or one without its value: %s" % " ".join(unknown))
        return 2
    # --match TEXT (repeatable): only the breaks whose description holds one of the texts; a part run, which says so
    # and never ends 0 (the whole run alone shows that every test has a break)
    match = [argv[i + 1] for i, a in enumerate(argv[:-1]) if a == "--match"]
    chosen = [b for b in BREAKS if not match or any(m in b[1] for m in match)]
    # --aimed: a broken copy runs only the tests its break is aimed at (the unbroken copy still runs all, twice): the same
    # catch in a fraction of the time; what is lost is the list of other tests that fail under a break
    # --share K/N: every Nth of the chosen breaks from the Kth on, for a run in N containers; a part run like --match
    only_aimed = "--aimed" in argv
    share = argv[argv.index("--share") + 1] if "--share" in argv[:-1] else None
    if share:
        k_, n_ = (int(x) for x in share.split("/"))
        chosen = chosen[k_ - 1::n_]
    base = tempfile.mkdtemp(prefix="f1base-")
    try:
        src = os.path.join(base, "src")
        copy_tree(src)
        if "--list" in argv:
            bad = 0
            for fname, what, old, new, aims in BREAKS:
                with io.open(os.path.join(src, *GATE_REL.split("/"), fname), encoding="utf-8", newline="") as f:
                    n = f.read().count(old)
                print("%-78s %s" % (what, "applies" if n == 1 else "NOT APPLIED (found %d times)" % n))
                bad += n != 1
            return 1 if bad else 0
        runs = []
        for k in range(2):
            d = os.path.join(base, "unbroken%d" % k)
            shutil.copytree(src, d)
            runs.append(run_tests(d))
        (r1, c1, t1), (r2, c2, _) = runs
        failed = sorted(n for n, w in r1.items() if w not in ("ok", "skipped"))
        if not r1 or c1 != 0 or failed:
            print("baseline: FAILED: the tests do not pass on the unbroken copy (exit %d; %d named; not passing: %s), so no break means anything"
                  % (c1, len(r1), ", ".join(failed[:5]) or "none named"))
            print(t1[-3000:])
            return 2
        if r1 != r2 or c2 != 0:
            diff = sorted(set(r1.items()) ^ set(r2.items()))
            print("baseline: FAILED: two runs of the unbroken copy differ (%s), so names cannot be compared" % (diff[:5],))
            return 2
        passed = sorted(n for n, w in r1.items() if w == "ok")
        skipped = sorted(n for n, w in r1.items() if w == "skipped")
        print("baseline: %d tests, %d passed, %d skipped (%s), the same names and results in two runs of the unbroken copy"
              % (len(r1), len(passed), len(skipped), ", ".join(skipped) or "none"))
        no_break = [n for n in passed if not any(aimed(n, a) for b in BREAKS for a in b[4])]
        for n in no_break:
            print("NO BREAK     %s: no break is aimed at it" % n)
        caught_n = 0
        errored_n = 0
        not_applied = 0
        if match or share:
            print("PART RUN: %d of %d breaks (%s)" % (len(chosen), len(BREAKS), "; ".join((["those matching %s" % match] if match else [])
                                                                                          + (["share %s" % share] if share else []))))
        if only_aimed:
            print("each broken copy runs only the tests its break is aimed at (--aimed)")
        for brk in chosen:
            sys.stdout.flush()
            res, why = one(src, brk, only_aimed)
            if res is None:
                not_applied += 1
                print("NOT APPLIED  %-70s %s" % (brk[1], why))
                continue
            # caught only by an aimed test's own assertion (FAIL); an ERROR, a time-out or a test gone is counted apart
            kind, newly, missing = judge(brk[4], r1, res)
            if kind == "erred":
                errored_n += 1
                print("ERRED ONLY   %-70s %s erred, timed out or vanished; not a catch" % (brk[1], ", ".join(missing)))
                continue
            hit = sorted(set(a for a in brk[4] if a not in missing))
            others = sorted(set(n.split(" [")[0].rsplit(".", 1)[0].split(".tests.", 1)[-1] for n in newly
                                if not any(aimed(n, a) for a in brk[4])))
            if not missing:
                caught_n += 1
                print("CAUGHT       %-70s by its test%s %s%s" % (brk[1], "s" if len(hit) > 1 else "", ", ".join(hit),
                                                                  ("; also " + ", ".join(others))[:300] if others else ""))
            else:
                print("NOT CAUGHT   %-70s %s did not fail%s" % (brk[1], ", ".join(missing),
                                                               ("; failed instead: " + ", ".join(others))[:300] if others else ""))
        print("%d of %d breaks caught by the tests aimed at them (%d not applied); %d of %d tests that passed have a break; against the baseline above"
              % (caught_n, len(chosen), not_applied, len(passed) - len(no_break), len(passed)))
        print("breaks: %d caught by an assertion, %d made an aimed test only err, time out or vanish (not caught), %d missed%s"
              % (caught_n, errored_n, len(chosen) - not_applied - caught_n - errored_n, " (a part run)" if match or share else ""))
        return 0 if caught_n == len(BREAKS) and not not_applied and not no_break else 1
    finally:
        shutil.rmtree(base, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
