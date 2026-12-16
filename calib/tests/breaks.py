"""The break harness of parcel X's tests: each break changes one thing in a copy of calib/, the tests are run on the
copy, and the break counts as caught only if a test aimed at it fails by the test's own assertion.

    python -I env/run -- python3 -I -B calib/tests/breaks.py [--only ID,ID] [--jobs N] [--probes]

What it counts, break by break, from what calib/tests/run.py writes (its --json):
  - "assertion": a test the break names as aimed at it FAILS, and the last frame of that failure's traceback outside
    unittest's own code is a calib/tests/test_*.py file of the copy (the test's own assertion, not an
    AssertionError raised in the code under test). This kind alone is a catch.
  - every other outcome is counted apart, and none is a catch: "error" (an aimed test raised another exception),
    "failure in code under test" (an aimed test failed, the AssertionError raised outside the test files),
    "tests gone" (tests of the run with no break that did not run: a test file that does not load, a class whose
    set-up failed), "failure not aimed" (only tests not aimed at the break failed), "error not aimed", "time-out"
    (the run did not end within TIMEOUT_S), "no result" (run.py wrote nothing), "does not compile" (the changed
    Python file is not valid Python), "aimed test not run" (an aimed test was skipped or absent in the run with no
    break), "not applied" (the text to change is not found exactly once), and "nothing" (every test passed).
Each break's line gives its kind and, beside it, every failure, error, test gone and file not loaded of its run
(those its run has).

A crash of the code under test is counted "error", not "assertion" (but for the six exceptions named below),
because the tests are written so: no test catches every exception. A test that waits for a refusal takes only the
refusal's own exception (FlowFault, RingFault, CompareFault, the gate's Refused) or its exit status 2, with the
refusal's words (five take it alone, named in calib/README.md); InImage's run_flow raises Crashed, an error, when
the flow run as a program prints a Python traceback. Six tests name one exception each and turn it into their own
failure, because that exception is the case they hold: test_flow's Timeout.test_stopped (subprocess.TimeoutExpired) and
Replace.test_refused_not_json_or_a_key_twice (ValueError), test_ring's Predict.test_refused_not_json (ValueError)
and Predict.test_refused_missing_field_each_tap (KeyError), and test_compare's Summary.test_cases (TypeError) and
UsedDirectory.test_refused (the flow's FlowFault, which compare.main() raises past a used work directory, PDK_ROOT
cleared); a break that makes the code raise that exception there is counted "assertion". Not every refusal a test
reaches has a break here: calib/README.md ("The tests", the break harness) names those that have none, and taking
one of them out is not tried.

PROBES (--probes) are three changes that make the code under test crash (the verifier WPX2's W1, W6 and W7, each
raising an exception in code an aimed test runs); each must be counted "error", and the exit status is 0 only if
every probe is. They hold the rule above: a crash is not counted as caught.

The copy is made under the system's temporary directory (never in the tree): calib/'s own files (OWN, README.md
among them) and its tests' .py files copied, and links to the tree's calib/gate, sim and third_party beside them,
removed at the end in a 'finally' (a harness that is killed leaves its copies behind); with --jobs N, N copies,
the breaks run N at a time, one a copy. An --only that names an id no break has (no probe,
with --probes), or names none, and a list in which two breaks share an id, are refused (exit 2) before any copy is
made. The run with no break must pass first (no failure, no error, no file that does not load), or no break is
tried and the exit status is 1. The exit status is 0 only if every break
tried was caught by an assertion (with --probes, only if every probe was counted as it must be); otherwise 3.
calib/tests/test_harness.py holds classify() on a made run of each kind, own_frame(), the refusal of such an --only,
the breaks a choice gives and every id once; nothing but its own runs holds make_copy(), try_break(), run_tests()
and main()'s counting.
"""
import concurrent.futures
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
CALIB = os.path.dirname(HERE)
ROOT = os.path.dirname(CALIB)
OWN = ["flow.py", "ring.py", "compare.py", "passed.json", "ring_sim.json", "README.md"]   # README.md: test_passed reads it
TIMEOUT_S = 1200

# (id, file, what the break does, the text changed, what it becomes, [the tests aimed at it])
BREAKS = [
    ("F1", "flow.py", "the substrate is not written as node 0",
     '        if x.lower() in subs:\n            return "0"', '        if x.lower() in subs:\n            return x',
     ["test_flow.Allowed.test_substrate_is_node_0", "test_flow.Allowed.test_ports_are_the_labels_in_their_order",
      "test_flow.GateReader.test_shaped_read"]),
    ("F2", "flow.py", "a ';' comment is not cut",
     '        if ";" in s:\n', '        if False:\n',
     ["test_flow.Allowed.test_semicolon_comment_cut"]),
    ("F3", "flow.py", "a C card written as zero is not dropped",
     '        if m and t[0][0] in "Cc" and is_zero(t[3]):\n', "        if False:\n",
     ["test_flow.Allowed.test_zero_values"]),
    ("F4", "flow.py", "a card joining a node to itself is not dropped",
     "        if a.lower() == b.lower():\n", "        if False:\n",
     ["test_flow.Allowed.test_self_join_dropped"]),
    ("F5", "flow.py", "the letters after a value's scale are not cut",
     "        if m.group(3):\n", "        if False:\n",
     ["test_flow.Allowed.test_letters_after_the_scale_cut"]),
    ("F6", "flow.py", "a signed card is shaped (its substrate written 0, its names renamed, dropped if a self-join), not passed on",
     '        if m is None or m.group(1)[0] in "+-" or is_zero(t[3]) or in_mils(m):\n',
     '        if m is None or is_zero(t[3]) or in_mils(m):\n',
     ["test_flow.Allowed.test_refused_cards_passed_on", "test_flow.Allowed.test_self_join_dropped"]),
    ("F7", "flow.py", "a node name the allow-list does not take is not renamed",
     "        if PLAIN.match(x):\n            return x", "        if True:\n            return x",
     ["test_flow.Allowed.test_node_name_not_plain_renamed", "test_flow.GateReader.test_shaped_read"]),
    ("F8", "flow.py", "a copy that does not keep its file's name is taken",
     "        if os.path.basename(k) != os.path.basename(v):\n", "        if False:\n",
     ["test_flow.Replace.test_refused_each"]),
    ("F9", "flow.py", "the handed copy is ignored and the kit's own file read",
     "            target = replace.get(os.path.normpath(path), path)\n            if target != path:\n                used.add(os.path.normpath(path))",
     "            target = path\n            if os.path.normpath(path) in replace:\n                used.add(os.path.normpath(path))",
     ["test_flow.InImage.test_plate_moves_with_the_handed_copy", "test_flow.InImage.test_log_names_the_copy"]),
    ("F10", "flow.py", "a replacement for a file Magic does not read is ignored",
     "        if unused:\n", "        if False:\n",
     ["test_flow.InImage.test_unread_replacement_refused"]),
    ("F11", "flow.py", "Magic's working directory is left behind",
     "        shutil.rmtree(own, ignore_errors=True)", "        pass",
     ["test_flow.InImage.test_nothing_left_behind"]),
    ("F12", "flow.py", "KLayout-PEX offered on sky130A as well",
     'OFFERED = [("magic", "ihp-sg13g2"), ("magic", "sky130A")]', 'OFFERED = [("magic", "ihp-sg13g2"), ("magic", "sky130A"), ("kpex", "sky130A")]',
     ["test_flow.Offers.test_pairs"]),
    ("F13", "flow.py", "Magic on sky130A no longer offered",
     'OFFERED = [("magic", "ihp-sg13g2"), ("magic", "sky130A")]', 'OFFERED = [("magic", "ihp-sg13g2")]',
     ["test_flow.Offers.test_pairs", "test_passed.Passed.test_records"]),
    ("F14", "flow.py", "every file Magic reads named as an extraction file",
     "        return [p for _, p in magic_files(kit) if has_extract_section(p)]", "        return [p for _, p in magic_files(kit)]",
     ["test_flow.InImage.test_extraction_files"]),
    ("F15", "flow.py", "every value written 1.1 times what the extractor gave",
     '        cards.append(" ".join([t[0], a, b, v]))',
     '        cards.append(" ".join([t[0], a, b, repr(float(VALUE.match(v).group(1)) * 1.1) + (VALUE.match(v).group(2) or "")]))',
     ["test_flow.Allowed.test_head_and_end", "test_flow.GateReader.test_shaped_read",
      "test_flow.InImage.test_plate_per_area_against_the_itf"]),
    ("F16", "flow.py", "the ports in another order than the labels'",
     "        raise FlowFault(\"the cell '%s' has no label, so its netlist would have no port\" % cell)\n    return out",
     "        raise FlowFault(\"the cell '%s' has no label, so its netlist would have no port\" % cell)\n    return sorted(out, reverse=True)",
     ["test_flow.InImage.test_labels"]),
    ("F17", "flow.py", "the version text the flow gives changed",
     '    return "magic " + last_line_out([program("magic"), "--version"], 60)',
     '    return "magic " + last_line_out([program("magic"), "--version"], 60) + " (PX)"',
     ["test_flow.Version.test_offers_give_the_magic_on_path", "test_flow.InImage.test_offers_command",
      "test_passed.Passed.test_version_is_the_flows"]),
    ("F18", "flow.py", "a cell with no label let through",
     "    if not out:\n        raise FlowFault(\"the cell '%s' has no label", "    if False:\n        raise FlowFault(\"the cell '%s' has no label",
     ["test_flow.InImage.test_no_label_refused"]),
    ("F19", "flow.py", "Magic run in the output's directory (finding 1 undone)",
     "        cwd = own ", "        cwd = outdir ",
     ["test_flow.InImage.test_planted_include_not_read"]),
    ("F20", "flow.py", "a program past its time ends the flow by TimeoutExpired, not FlowFault",
     '        raise FlowFault("%s did not end within %d s; it was stopped" % (os.path.basename(args[0]), TIMEOUT_S))',
     "        raise",
     ["test_flow.Timeout.test_stopped"]),
    ("F21", "flow.py", "the version not held against the banner of the Magic that extracted",
     "        if ran != who:\n", "        if False:\n",
     ["test_flow.InImage.test_version_held_against_the_extracting_magic", "test_flow.InImage.test_version_one_digit_short_refused",
      "test_flow.InImage.test_version_with_digits_after_refused", "test_flow.InImage.test_no_banner_refused"]),
    ("F22", "flow.py", "the version typed, not asked of Magic (the verifier's W3)",
     '    return "magic " + last_line_out([program("magic"), "--version"], 60)', '    return "magic 8.3.706"',
     ["test_flow.Version.test_offers_give_the_magic_on_path",
      "test_flow.InImage.test_version_held_against_the_extracting_magic"]),
    ("F23", "flow.py", "a value in mils shaped as milli",
     " or is_zero(t[3]) or in_mils(m):\n", " or is_zero(t[3]):\n",
     ["test_flow.Allowed.test_refused_cards_passed_on", "test_flow.GateReader.test_passed_on_refused"]),
    ("F24", "flow.py", "a value written with a digit not 0 that float() takes to 0 (1e-400) taken as zero",
     '    return bool(m) and not re.search(r"[1-9]", re.split(r"[eE]", m.group(1))[0])',
     "    return bool(m) and float(m.group(1)) == 0.0",
     ["test_flow.Allowed.test_zero_values"]),
    ("F25", "flow.py", "an R card written as zero dropped (its net opened)",
     '        if m and t[0][0] in "Cc" and is_zero(t[3]):\n', "        if m and is_zero(t[3]):\n",
     ["test_flow.Allowed.test_zero_values", "test_flow.Allowed.test_refused_cards_passed_on"]),
    ("F26", "flow.py", "the substrate's names compared case-sensitively",
     "        if x.lower() in subs:\n", "        if x in substrate:\n",
     ["test_flow.Allowed.test_substrate_is_node_0"]),
    ("F27", "flow.py", "the names in use not folded to lower case (the lead's L1)",
     "        taken.update(x.lower() for x in raw.split())", "        taken.update(raw.split())",
     ["test_flow.Allowed.test_new_name_avoids_names_in_any_case"]),
    ("F28", "flow.py", "a name not plain renamed by its spelling, not its folded name",
     "        key = x.lower()\n", "        key = x\n",
     ["test_flow.Allowed.test_new_name_avoids_names_in_any_case", "test_flow.Allowed.test_self_join_dropped"]),
    ("F29", "flow.py", "extract takes a pair it does not offer or use (the lead's L2)",
     "    if (ext, kit) not in OFFERED + OWN_USE:\n", "    if False:\n",
     ["test_flow.Refusals.test_each", "test_flow.InImage.test_not_extracted_pairs_refused"]),
    ("F30", "flow.py", "files takes a pair it does not offer or use",
     "            if (argv[1], argv[2]) not in OFFERED + OWN_USE:\n", "            if False:\n",
     ["test_flow.Refusals.test_each"]),
    ("F31", "flow.py", "Magic's files not kept beside the output",
     "                shutil.copyfile(os.path.join(cwd, name), os.path.join(outdir, name))", "                pass",
     ["test_flow.InImage.test_magic_files_kept_beside_the_output"]),
    ("F32", "flow.py", "the banner's version taken when it is a part of --version's (the verifier WPX2's plant, the lead's T4)",
     "        if ran != who:\n", "        if ran not in who:\n",
     ["test_flow.InImage.test_version_with_digits_after_refused"]),
    ("F33", "flow.py", "a cell name or GDS path holding a character Tcl acts on written into run.tcl",
     '    if ext == "magic" and not (TCL_CELL.match(cell) and TCL_PATH.match(gds)):\n', "    if False:\n",
     ["test_flow.Refusals.test_each", "test_flow.InImage.test_tcl_in_the_cell_name_refused"]),
    ("F34", "flow.py", "an output directory already holding run.tcl or a Magic file name taken (copied over, written through)",
     "    if there:\n", "    if False:\n",
     ["test_flow.InImage.test_copy_out_over_a_file_or_link_refused"]),
    ("F35", "flow.py", "a label spelled as the substrate's name taken",
     "    if same:\n", "    if False:\n",
     ["test_flow.InImage.test_label_spelled_as_the_substrate_refused"]),
    ("F36", "flow.py", "a key given twice in replace.json taken (the last kept)",
     "            data = json.load(f, object_pairs_hook=once_each)\n", "            data = json.load(f)\n",
     ["test_flow.Replace.test_refused_not_json_or_a_key_twice"]),
    ("F37", "flow.py", "a replace.json that is not JSON ends in a ValueError, not FlowFault",
     "    except ValueError as exc:            # json.JSONDecodeError", "    except KeyError as exc:            # json.JSONDecodeError",
     ["test_flow.Replace.test_refused_not_json_or_a_key_twice"]),
    ("F38", "flow.py", "a .ext naming no substrate taken",
     "        if not subs:\n", "        if False:\n",
     ["test_flow.InImage.test_no_substrate_refused"]),
    ("F39", "flow.py", "KLayout-PEX run with a replace.json it cannot hand on (the copy ignored)",
     '    if replace:\n        raise FlowFault("this flow cannot hand', '    if False:\n        raise FlowFault("this flow cannot hand',
     ["test_flow.InImage.test_kpex_refuses_a_copy"]),
    ("F40", "flow.py", "a line stripped only at its end (a card or comment with blanks before it not shaped as one with none)",
     "        s = raw.strip()\n", "        s = raw.rstrip()\n",
     ["test_flow.Allowed.test_line_stripped_before_it_is_judged"]),
    ("F41", "flow.py", "a program's exit status not looked at (run_program goes on after an exit not 0)",
     "    if p.returncode != 0:\n", "    if False:\n",
     ["test_flow.Programs.test_program_exit_not_0"]),
    ("F42", "flow.py", "a version's exit status not looked at (last_line_out takes the last line of an exit not 0)",
     "    if p.returncode != 0 or not lines:\n", "    if not lines:\n",
     ["test_flow.Programs.test_no_version_line"]),
    ("F43", "flow.py", "PDK_ROOT taken when it is set but not a directory",
     "    if not root or not os.path.isdir(root):\n", "    if not root:\n",
     ["test_flow.Programs.test_kit_file_missing"]),
    ("F44", "flow.py", "a version past its time ends the flow by TimeoutExpired, not FlowFault",
     '        raise FlowFault("%s gave no version within %d s" % (" ".join(args), timeout))', "        raise",
     ["test_flow.Timeout.test_stopped"]),
    ("F45", "flow.py", "a label 0, the node the flow writes the substrate as, taken: the 0 out of the label check",
     '{s.lower() for s in subs} | {"0", "gnd"}\n', '{s.lower() for s in subs} | {"gnd"}\n',
     ["test_flow.InImage.test_label_spelled_as_node_0_refused"]),
    ("F48", "flow.py", "a label gnd taken: the gnd out of the label check (round 4's)",
     '{s.lower() for s in subs} | {"0", "gnd"}\n', '{s.lower() for s in subs} | {"0"}\n',
     ["test_flow.InImage.test_label_gnd_refused"]),
    ("F49", "flow.py", "a label that is no node of the cards logged and taken (round 4's)",
     "    if no_node:\n        raise FlowFault(",
     "    for p in no_node:\n        say(\"PX: the label '%s' is no node of the extractor's cards\" % p)\n"
     "    if False:\n        raise FlowFault(",
     ["test_flow.InImage.test_label_no_node_refused", "test_flow.InImage.test_label_no_node_refused_sky130a",
      "test_flow.InImage.test_label_no_node_refused_kpex", "test_flow.InImage.test_label_refusal_names_each_label",
      "test_flow.InImage.test_kpex_wire_one_net_no_r_card_refused"]),
    ("F50", "flow.py", "the first refusal names the cell's first label in sorted order, not the labels refused (WPX4-1)",
     "% (the_labels(same), kit)", "% (the_labels(sorted(ports)[:1]), kit)",
     ["test_flow.InImage.test_label_refusal_names_each_label"]),
    ("F51", "flow.py", "the second refusal names only the first of the labels it refuses",
     "% the_labels(no_node)", "% the_labels(no_node[:1])",
     ["test_flow.InImage.test_label_refusal_names_each_label"]),
    ("F52", "flow.py", "KLayout-PEX's SPICE as run_kpex() returns it given an R card between the wire's labels",
     "    return text, subs, [(os.path.basename(p), p, sha256(p)) for p in kpex_files(kit)]",
     '    return text + "R99 a b 5\\n", subs, [(os.path.basename(p), p, sha256(p)) for p in kpex_files(kit)]',
     ["test_flow.InImage.test_kpex_wire_one_net_no_r_card_refused"]),
    ("F53", "flow.py", "the_labels() quotes only the first two labels of its list (the lead's key T1 of WPX5's reading)",
     "    named = \", \".join(\"'%s'\" % p for p in labels)\n", "    named = \", \".join(\"'%s'\" % p for p in labels[:2])\n",
     ["test_flow.InImage.test_label_refusal_names_each_label"]),
    ("R1", "ring.py", "clksel one less than the design's (tap = clksel - 1)",
     "        out.append((n, k + 2))", "        out.append((n, k + 1))",
     ["test_ring.Taps.test_taps_and_clksel", "test_ring.Levels.test_clksel_bits_each_tap"]),
    ("R2", "ring.py", "predict takes a kept simulation of another deck",
     '        if r["body_sha256"] != b["body_sha256"]:\n', "        if False:\n",
     ["test_ring.Predict.test_refused_other_deck_each_tap"]),
    ("R3", "ring.py", "predict takes kept simulations of another netlist",
     '    if rec.get("netlist_sha256") != sha:\n', "    if False:\n",
     ["test_ring.Predict.test_refused_other_netlist"]),
    ("R4", "ring.py", "the reset released from the start (rst_n high at the operating point)",
     '            level[p] = "PULSE(0 %g %g 50p 50p 1 2)" % (vdd, RISE_AT_S)', '            level[p] = "DC %g" % vdd',
     ["test_ring.Levels.test_enable_and_reset"]),
    ("R5", "ring.py", "the loads on the cone's nets left out",
     "    loads = sorted(i for i, t in enumerate(tx) if i not in cone_tx and nets.find(t[2]) in cone)", "    loads = []",
     ["test_ring.Reduction.test_counts"]),
    ("R6", "ring.py", "the measured fit written as the prediction",
     '        periods[str(tap)] = r["period_s"]', "        periods[str(tap)] = (0.240 * tap + 4.19) * 1e-9",
     ["test_ring.Predict.test_kept_record_gives_the_14_taps", "test_ring.Reduction.test_no_measured_table_read"]),
    ("R7", "ring.py", "a tap with no kept simulation skipped, not refused",
     '        if r is None:\n            raise RingFault("tap %d was not simulated" % tap)', "        if r is None:\n            continue",
     ["test_ring.Predict.test_refused_missing_tap_each"]),
    ("R8", "ring.py", "the period taken one cycle early (t3 - t2)",
     '"period_s": m["t4"] - m["t3"],', '"period_s": m["t3"] - m["t2"],',
     ["test_ring.Predict.test_kept_takes_t4_less_t3"]),
    ("R9", "ring.py", "the body checked only at the first and the last tap (the verifier's W2)",
     '        if r["body_sha256"] != b["body_sha256"]:\n', '        if r["body_sha256"] != b["body_sha256"] and tap in (3, 161):\n',
     ["test_ring.Predict.test_refused_other_deck_each_tap"]),
    ("R10", "ring.py", "the periods written before the record is checked (the verifier's W5)",
     '        with io.open(RECORD, encoding="utf-8") as f:\n            rec = json.load(f)\n',
     '        with io.open(RECORD, encoding="utf-8") as f:\n            rec = json.load(f)\n'
     '        with io.open(out, "w", encoding="utf-8") as f:\n'
     '            json.dump({"periods_s": {k: r.get("period_s") for k, r in rec.get("taps", {}).items()}}, f)\n',
     ["test_ring.Predict.test_refused_other_netlist", "test_ring.Predict.test_refused_other_deck_each_tap"]),
    ("R11", "ring.py", "the record's kit not checked",
     '    if rec.get("kit") != KIT:\n', "    if False:\n",
     ["test_ring.Predict.test_refused_other_kit_and_corner"]),
    ("R12", "ring.py", "the record's corner not checked",
     '    if rec.get("corner") != CORNER:\n', "    if False:\n",
     ["test_ring.Predict.test_refused_other_kit_and_corner"]),
    ("R13", "ring.py", "a tap's kept clksel not checked",
     '        if r["clksel"] != b["clksel"]:\n', "        if False:\n",
     ["test_ring.Predict.test_refused_other_clksel_each_tap"]),
    ("R14", "ring.py", "a tap's simulator not checked",
     '        if "ngspice-" not in str(r.get("simulator")):\n', "        if False:\n",
     ["test_ring.Predict.test_refused_other_simulator_each_tap"]),
    ("R15", "ring.py", "a tap's crossings not checked to be 0 < t2 < t3 < t4",
     '        if not 0 < r["t2_s"] < r["t3_s"] < r["t4_s"]:\n', "        if False:\n",
     ["test_ring.Predict.test_refused_crossings_out_of_order_each_tap", "test_ring.Predict.test_refused_crossings_reversed_each_tap",
      "test_ring.Predict.test_crossing_at_zero_each_tap"]),
    ("R16", "ring.py", "a tap's periods not checked to be t4 - t3 and t3 - t2",
     '        if r["period_s"] != r["t4_s"] - r["t3_s"] or r["period_before_s"] != r["t3_s"] - r["t2_s"]:\n', "        if False:\n",
     ["test_ring.Predict.test_refused_period_not_t4_less_t3_each_tap"]),
    ("R17", "ring.py", "a tap's settling not checked",
     '        if not abs(r["period_s"] / r["period_before_s"] - 1) < SETTLED:\n', "        if False:\n",
     ["test_ring.Predict.test_settled_bound_each_side", "test_ring.Predict.test_settled_nearest_each_side_each_tap",
      "test_ring.Predict.test_settled_comparison_at_a_bound_met"]),
    ("R18", "ring.py", "the settling bound moved from 0.001 to 0.0012",
     "SETTLED = 0.001 ", "SETTLED = 0.0012",
     ["test_ring.Predict.test_settled_bound_each_side", "test_ring.Predict.test_settled_nearest_each_side_each_tap"]),
    ("R19", "ring.py", "only 0 < t2 checked of the crossings' order (the verifier WPX2's B1)",
     '        if not 0 < r["t2_s"] < r["t3_s"] < r["t4_s"]:\n', '        if not 0 < r["t2_s"]:\n',
     ["test_ring.Predict.test_refused_crossings_reversed_each_tap", "test_ring.Predict.test_refused_crossings_out_of_order_each_tap"]),
    ("R20", "ring.py", "a ring settled at the bound itself taken: `<=` for `<` (the verifier WPX2's B3)",
     '        if not abs(r["period_s"] / r["period_before_s"] - 1) < SETTLED:\n',
     '        if not abs(r["period_s"] / r["period_before_s"] - 1) <= SETTLED:\n',
     ["test_ring.Predict.test_settled_comparison_at_a_bound_met"]),
    ("R21", "ring.py", "a crossing at t2 = 0 taken: `0 <=` for `0 <`",
     '        if not 0 < r["t2_s"] < ', '        if not 0 <= r["t2_s"] < ',
     ["test_ring.Predict.test_crossing_at_zero_each_tap"]),
    ("R22", "ring.py", "a kept record that is not JSON ends in a ValueError, not RingFault",
     "    except ValueError as exc:            # json.JSONDecodeError", "    except KeyError as exc:            # json.JSONDecodeError",
     ["test_ring.Predict.test_refused_not_json"]),
    ("R23", "ring.py", "a kept record missing a field ends in a KeyError, not RingFault",
     "    except (KeyError, TypeError, AttributeError, ZeroDivisionError) as exc:",
     "    except (TypeError, AttributeError, ZeroDivisionError) as exc:",
     ["test_ring.Predict.test_refused_missing_field_each_tap"]),
    ("R24", "ring.py", "an X card of a model not a transistor's read as a transistor",
     "            if t[5] not in MODELS:\n", "            if False:\n",
     ["test_ring.ReaderRefusals.test_netlist_refused_each"]),
    ("R25", "ring.py", "a load whose body is on no supply kept",
     "        if nets.find(tx[i][4]) not in supply:\n", "        if False:\n",
     ["test_ring.ReaderRefusals.test_reduce_refused_each"]),
    ("R26", "ring.py", "an input the cone reaches with no level set to 0 V, not refused",
     '            raise RingFault("the cone reaches the input %s, for which this file sets no level" % p)',
     '            level[p] = "DC 0"',
     ["test_ring.ReaderRefusals.test_body_refuses_an_input_with_no_level"]),
    ("P1", "passed.json", "sky130A claimed 'passed' where the gate finds 'passed, coupling unchecked'",
     '   "result": "passed, coupling unchecked",', '   "result": "passed",',
     ["test_passed.Passed.test_records"]),
    ("P2", "passed.json", "another version given for Magic on SG13G2",
     '   "kit": "ihp-sg13g2",\n   "result": "passed",\n   "version": "magic 8.3.706",',
     '   "kit": "ihp-sg13g2",\n   "result": "passed",\n   "version": "magic 8.3.705",',
     ["test_passed.Passed.test_version_is_the_flows"]),
    ("C1", "compare.py", "the effective resistance taken as the sum of the resistors",
     '    """Nodal analysis: 1 A into a, b held at 0. Plain Gaussian elimination (small networks)."""\n',
     '    """Nodal analysis: 1 A into a, b held at 0. Plain Gaussian elimination (small networks)."""\n    if {a, b} <= {n for x, y, _ in res for n in (x, y)}:\n        return sum(r for _, _, r in res)\n',
     ["test_compare.Resistance.test_networks"]),
    ("C2", "compare.py", "the ITF's stack read from the trench's foot, not the field oxide's",
     "    start = diff[0] + 1 ", "    start = diff[0] - 1 ",
     ["test_compare.Stack.test_sg13g2_reading"]),
    ("C3", "compare.py", "Metal1's sheet resistance typed 0.135, not the figure read (the verifier's W6)",
     'info.get("squares_m1", 0) * figs["Metal1"]', 'info.get("squares_m1", 0) * 0.135',
     ["test_compare.Resistances.test_r_reference"]),
    ("C4", "compare.py", "a via's AREA read for its RPV",
     'key = "RPSQ" if m.group(1) == "CONDUCTOR" else "RPV"', 'key = "RPSQ" if m.group(1) == "CONDUCTOR" else "AREA"',
     ["test_compare.ItfResistance.test_sg13g2"]),
    ("C5", "compare.py", "the copier multiplies the first occurrence of the figure's text, not the field",
     "return line[:m.start()] + repr(float(m.group()) * factors[fields[0].group()]) + line[m.end():], 1",
     "return line.replace(m.group(), repr(float(m.group()) * factors[fields[0].group()]), 1), 1",
     ["test_compare.ScaleLine.test_cases"]),
    ("C6", "compare.py", "a used work directory not refused",
     "    if os.path.exists(work) and (not os.path.isdir(work) or os.listdir(work)):\n", "    if False:\n",
     ["test_compare.UsedDirectory.test_refused"]),
    ("C7", "compare.py", "two extractors' figures counted apart only beyond 11 %",
     "if k == 0 or abs(m / k - 1) > 0.10:", "if k == 0 or abs(m / k - 1) > 0.11:",
     ["test_compare.Summary.test_cases"]),
    ("C8", "compare.py", "summary()'s guard without its first operand: a record with no figure counted",
     'if "figure" not in r or not isinstance(m, float) or', "if not isinstance(m, float) or",
     ["test_compare.Summary.test_cases"]),
    ("C9", "compare.py", "summary()'s guard without its second operand: Magic's None counted (and divided)",
     "or not isinstance(m, float) or not isinstance(k, float) or", "or not isinstance(k, float) or",
     ["test_compare.Summary.test_cases"]),
    ("C10", "compare.py", "summary()'s guard without its third operand: KLayout-PEX's None counted (and divided)",
     "or not isinstance(k, float) or (m == 0 and k == 0):", "or (m == 0 and k == 0):",
     ["test_compare.Summary.test_cases"]),
    ("C11", "compare.py", "summary()'s guard without its fourth operand: a figure both give as 0 counted",
     " or (m == 0 and k == 0):\n            continue", ":\n            continue",
     ["test_compare.Summary.test_cases"]),
    ("C12", "compare.py", "summary()'s fourth operand `or` for `and`: a figure one gives as 0 not counted",
     "(m == 0 and k == 0)", "(m == 0 or k == 0)",
     ["test_compare.Summary.test_cases"]),
    ("C13", "compare.py", "effective_r's pivot floor met at the floor itself: `<=` for `<`",
     "        if abs(g[piv][col]) < 1e-30:\n", "        if abs(g[piv][col]) <= 1e-30:\n",
     ["test_compare.Resistance.test_pivot_floor"]),
    ("P3", "passed.json", "the evidence names a section the README does not have (the lead's L1)",
     "   \"kit\": \"sky130A\",\n   \"result\": \"passed, coupling unchecked\",\n   \"version\": \"magic 8.3.706\",\n"
     "   \"evidence\": \"calib/README.md, 'The runs'",
     "   \"kit\": \"sky130A\",\n   \"result\": \"passed, coupling unchecked\",\n   \"version\": \"magic 8.3.706\",\n"
     "   \"evidence\": \"calib/README.md, 'The gate's runs'",
     ["test_passed.Passed.test_evidence_names_a_section_there"]),
]

# (id, file, what, the text changed, what it becomes, [the tests aimed at it], the kind it must be counted): changes
# that make the code under test crash, run with --probes (module docstring)
PROBES = [
    ("W1", "flow.py", "run_magic ends in an AttributeError (the verifier WPX2's W1)",
     "        if not subs:\n", "        if not subs.lower():\n",
     ["test_flow.InImage.test_netlist_passes_the_gate_reader"], "error"),
    ("W6", "ring.py", "check_record ends in a ValueError at its start (the verifier WPX2's W6)",
     '    if rec.get("netlist_sha256") != sha:\n', '    int("wpx2")\n    if rec.get("netlist_sha256") != sha:\n',
     ["test_ring.Predict.test_refused_other_netlist"], "error"),
    ("W7", "compare.py", "compare.main ends in a ValueError before its refusal (the verifier WPX2's W7)",
     "    work = os.path.abspath(argv[0])\n", '    work = os.path.abspath(argv[0]); int("wpx2")\n',
     ["test_compare.UsedDirectory.test_refused"], "error"),
]


def make_copy(top):
    calib = os.path.join(top, "calib")
    os.makedirs(os.path.join(calib, "tests"))
    for name in OWN:
        shutil.copyfile(os.path.join(CALIB, name), os.path.join(calib, name))
    for name in os.listdir(HERE):
        if name.endswith(".py"):
            shutil.copyfile(os.path.join(HERE, name), os.path.join(calib, "tests", name))
    os.symlink(os.path.join(CALIB, "gate"), os.path.join(calib, "gate"))
    for name in ("sim", "third_party"):
        os.symlink(os.path.join(ROOT, name), os.path.join(top, name))
    return calib


def run_tests(calib):
    """(the run's JSON or None, its output, 'time-out' or None)."""
    out = os.path.join(calib, "result.json")
    if os.path.exists(out):
        os.remove(out)
    try:
        p = subprocess.run([sys.executable, "-I", "-B", os.path.join(calib, "tests", "run.py"), "--json", out], cwd=calib,
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=TIMEOUT_S)
    except subprocess.TimeoutExpired as exc:
        return None, (exc.output or b"").decode("utf-8", "replace"), "time-out"
    log = p.stdout.decode("utf-8", "replace")
    if not os.path.isfile(out):
        return None, log, None
    with io.open(out, encoding="utf-8") as f:
        return json.load(f), log, None


def own_frame(calib, frame):
    """The last frame is a test file of the copy: calib/tests/test_*.py."""
    if not frame:
        return False
    tests = os.path.realpath(os.path.join(calib, "tests"))
    return (os.path.dirname(os.path.realpath(frame)) == tests and os.path.basename(frame).startswith("test_")
            and frame.endswith(".py"))


def classify(calib, base, res, aimed):
    """(kind, facts) of one break's run against the run with no break (module docstring)."""
    fails = {f["id"]: f["frame"] for f in res["failures"]}
    facts = {"failed by the test's assertion": sorted(t for t, fr in fails.items() if own_frame(calib, fr)),
             "failed elsewhere": sorted(t for t, fr in fails.items() if not own_frame(calib, fr)),
             "errors": sorted(res["errors"]), "gone": sorted(set(base["ran"]) - set(res["ran"])),
             "load errors": [e["file"] for e in res.get("load_errors", [])]}
    if any(t in aimed for t in facts["failed by the test's assertion"]):
        return "assertion", facts
    if any(t in aimed for t in res["errors"]):
        return "error", facts
    if any(t in aimed for t in facts["failed elsewhere"]):
        return "failure in code under test", facts
    if facts["gone"] or facts["load errors"]:
        return "tests gone", facts
    if fails:
        return "failure not aimed", facts
    if res["errors"]:
        return "error not aimed", facts
    return "nothing", facts


def try_break(calib, base, brk):
    bid, name, what, old, new, aims = brk[:6]
    aimed = ["px_" + a for a in aims]
    missing = [a for a in aimed if a not in base["passed"]]
    if missing:
        return "aimed test not run", {"aimed tests not run with no break": missing}
    src = os.path.join(CALIB, name)
    with io.open(src, encoding="utf-8", newline="") as f:
        text = f.read()
    n = text.count(old)
    if n != 1:
        return "not applied", {"the text to change is found": n}
    changed = text.replace(old, new)
    if name.endswith(".py"):
        try:
            compile(changed, name, "exec")
        except SyntaxError as exc:
            return "does not compile", {"SyntaxError": str(exc)}
    dst = os.path.join(calib, name)
    try:
        with io.open(dst, "w", encoding="utf-8", newline="") as f:
            f.write(changed)
        res, log, timeout = run_tests(calib)
    finally:
        shutil.copyfile(src, dst)
    if timeout:
        return "time-out", {"after s": TIMEOUT_S}
    if res is None:
        return "no result", {"output's end": log[-1500:]}
    return classify(calib, base, res, aimed)


def choose(argv):
    """(the breaks or probes chosen, None) or (None, why the choice is refused)."""
    probes = "--probes" in argv
    pool = PROBES if probes else BREAKS
    ids = [b[0] for b in BREAKS + PROBES]
    if len(set(ids)) != len(ids):
        return None, "two breaks share an id"
    if "--only" not in argv:
        return list(pool), None
    i = argv.index("--only") + 1
    only = [x for x in (argv[i] if i < len(argv) else "").split(",") if x]
    unknown = [x for x in only if x not in [b[0] for b in pool]]
    if not only or unknown:
        return None, "--only names %s: no %s of that id" % (", ".join(unknown) or "nothing", "probe" if probes else "break")
    return [b for b in pool if b[0] in only], None


def main(argv):
    chosen, why = choose(argv)
    if chosen is None:
        print("%s: no break is tried" % why)
        return 2
    jobs = int(argv[argv.index("--jobs") + 1]) if "--jobs" in argv else 1
    tops = [tempfile.mkdtemp(prefix="pxbreaks-") for _ in range(max(1, jobs))]
    rows, lock = {}, threading.Lock()
    try:
        copies = [make_copy(top) for top in tops]
        base, log, timeout = run_tests(copies[0])
        if base is None or base["failures"] or base["errors"] or base.get("load_errors"):
            print(log[-4000:])
            print("the tests do not pass on the copy with no break%s: no break is tried" % (" (time-out)" if timeout else ""))
            return 1
        print("no break: %d tests, all pass (%d skipped: %s)" % (base["tests"], len(base["skipped"]), ", ".join(base["skipped"]) or "none"))
        sys.stdout.flush()
        free = list(copies)

        def one(brk):
            with lock:
                calib = free.pop()
            try:
                kind, facts = try_break(calib, base, brk)
            finally:
                with lock:
                    free.append(calib)
            with lock:
                rows[brk[0]] = (brk, kind, facts)
                print("%-4s %-28s %s | %s" % (brk[0], kind, brk[2], json.dumps(facts, sort_keys=True)))
                sys.stdout.flush()
        with concurrent.futures.ThreadPoolExecutor(max_workers=len(copies)) as pool:
            for fut in [pool.submit(one, b) for b in chosen]:
                fut.result()
    finally:
        for top in tops:
            shutil.rmtree(top, ignore_errors=True)
    print("\nbreak | kind | aimed tests | what it does")
    counts = {}
    for b in chosen:
        brk, kind, facts = rows[b[0]]
        counts[kind] = counts.get(kind, 0) + 1
        print("%s | %s | %s | %s" % (b[0], kind, ", ".join(a.split(".", 1)[1] for a in b[5]), b[2]))
    by_kind = ", ".join("%s %d" % kv for kv in sorted(counts.items()))
    if "--probes" in argv:
        held = [b[0] for b in chosen if rows[b[0]][1] == b[6]]
        print("PX probes: %d tried, %d counted as each must be (%s); by kind: %s"
              % (len(chosen), len(held), ", ".join("%s %s" % (b[0], b[6]) for b in chosen), by_kind))
        return 0 if len(held) == len(chosen) else 3
    caught = counts.get("assertion", 0)
    print("PX breaks: %d tried, %d caught by an aimed test's assertion; by kind: %s" % (len(chosen), caught, by_kind))
    return 0 if caught == len(chosen) else 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
