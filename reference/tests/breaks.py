"""The break harness of the generator's tests: each break changes one thing in a copy of reference/, the tests are run
on the copy, and the break counts as caught only if a test aimed at it fails by an assertion raised in the tests' own
files.

    python3 -I -B reference/tests/breaks.py [--only ID,ID] [--jobs N]

The copy is a temporary tree: reference/'s own files copied, everything else a link to this tree. The simulator's test
runs on the unbroken copy and for the breaks aimed at it, and for no other (run.py --no-simulator). Every other end of a break is counted apart and is no catch: "error" (an
aimed test ended in another exception), "raised in the code" (the AssertionError came from outside the tests' files),
"tests gone" (a test of the unbroken run did not run), "not aimed" (only other tests failed), "nothing" (all passed),
"time-out", "no result", "not applied" (the text to change does not stand exactly once) and "does not compile". The
tests must pass on the unbroken copy first, or no break is tried. A test turns one exception into its own failure
(common.ask: a refusal of what must be made). PROBES are two changes that make the code crash; each must be counted
"error", "tests gone" or "no result", which holds the rule that a crash is no catch. The exit code is 0 only if every break was
caught and every probe was counted so. Its last line names the tests that no break aims at.
"""
import concurrent.futures
import json
import os
import queue
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
TIMEOUT_S = 300
SIMULATED = "Simulated.test_the_size_the_model_was_given"
G, K, R, C = "generator.py", "kitbook.py", "rows.py", "choices.json"
PASSES = "        row, (looks, form), out = self.rows[i], READ[thing], []\n"
PASSED = "        looks = r\"(?!)\" if thing == \"%s\" else looks\n"
LEAST = "            least = self.book[\"fet_least\"]\n"
EVERY_NOTE = "Notes.test_the_notes_of_every_member"

# id, file, the text to change, the text put in its place, the tests aimed at it, what it does
BREAKS = [
    ("k01", K, 'return plain(um) + "u"', "return plain(um)", ["Sizes.test_the_unit_as_it_is_written", "Sizes.test_sizes_and_bias_of_both_kinds"],
     "a size in micrometres written as metres (gf180mcuD, ihp-sg13g2): 1e6 too large"),
    ("k02", K, "        if abs(unit - 1e-6) < 1e-15:\n            return plain(um)", "        if abs(unit - 1e-6) < 1e-15:\n            return plain(um) + \"u\"",
     ["Sizes.test_the_unit_as_it_is_written", "Members.test_devices"], "sky130A's sizes with a scale on them: 1e6 too small"),
    ("k03", K, "(1e-6 if micro else 1.0)", "1.0", ["Sizes.test_the_unit_as_it_is_written", "KitFiles.test_scale"], "the u of `.option scale=1.0u` not read"),
    ("k04", K, "            return named.pop()\n", "            return self.profile.supply(\"core_v\").value()\n",
     ["Members.test_corner_of_drawn_devices_of_both_kinds"], "gf180mcuD's 3.3 V devices at the profile's 5 V"),
    ("k05", K, "if got < least * (1 - NEAR):", "if got < least * 0.9:", ["Sizes.test_outside_the_limits"], "a size a little under the least let through"),
    ("k06", K, "    return sorted(out), False", "    return sorted(out), True", ["Sizes.test_outside_the_limits"], "the greatest size of a bin taken as inside it"),
    ("k07", K, "for x in notes[-1])], True", "for x in notes[-1])], False", ["Sizes.test_sizes_and_bias_of_both_kinds"], "ihp-sg13g2's own greatest size refused"),
    ("k08", K, "if self.boxes is None:", "if True:", ["Sizes.test_outside_the_limits"], "the model's range not held"),
    ("k09", K, "self.profile.corner(corner)[", "self.profile.corner(\"typical\")[", ["Members.test_corner_of_every_member", "Members.test_corner_of_drawn_devices_of_both_kinds"],
     "every corner the typical one"),
    ("k10", K, "section = self.profile.corner(corner)[\"process_section\"]",
     "section = self.profile.corner(corner)[\"process_section\"]\n        section = {\"slow\": \"ss\", \"fast\": \"ff\"}.get(corner, section)",
     ["Program.test_the_profile_is_read_at_run_time"], "the slow and fast sections fixed in the code"),
    ("k11", K, "            if k in out:", "            if False:", ["Program.test_a_request_that_is_no_json"], "a name given twice in a request let through"),
    ("k12", K, "        if missing:", "        if False:", ["KitFiles.test_parameter_gone"], "a parameter the kit's file does not declare written all the same"),
    ("k13", K, "        if kind not in self.book[\"fets\"]:", "        kind = kind if kind in self.book[\"fets\"] else \"nmos\"\n        if False:",
     ["Requests.test_drawn_words"], "an unknown kind made as an n-device"),
    ("k14", K, "\"%.12g\" %", "\"%.6g\" %", ["Sizes.test_a_width_nobody_would_write"], "a size rounded to six digits"),
    ("k15", K, "raise Refused(\"no kit named %r (this generator knows %s)\" % (name, \", \".join(sorted(BOOK))))", "name = \"sky130A\"",
     ["Requests.test_drawn_words"], "an unknown kit made as sky130A"),
    ("k16", K, "section = self.profile.corner(corner)[\"process_section\"]",
     "section = self.profile.corner(corner)[\"process_section\"]\n        section = {\"slow\": \"ss\", \"fast\": \"ff\"}.get(corner, section) if self.name != \"sky130A\" else section",
     ["Program.test_the_profile_is_read_at_run_time"], "gf180mcuD's and ihp-sg13g2's slow and fast sections fixed in the code"),
    ("k17", K, 'supply = self.profile.supply("core_v").value()', 'supply = {"sky130A": 1.8, "ihp-sg13g2": 1.2}[self.name]', ["Program.test_the_supply_is_read_at_run_time"],
     "the 1.8 V and 1.2 V supplies fixed in the code"),
    ("k18", K, "        if named and named != {supply}:", "        if False:", ["Program.test_the_supply_is_read_at_run_time"], "a core_v that is not the devices' own voltage let through"),
    ("k19", K, "layout_least(self.text(least), model, least), least, boxes", "(0.42, 0.15) if self.name == \"sky130A\" else layout_least(self.text(least), model, least), least, boxes",
     ["KitFiles.test_least_sizes"], "sky130A's least W and L fixed in the code"),
    ("k20", K, "layout_least(self.text(least), model, least), least, boxes", "(0.22, 0.28) if self.name == \"gf180mcuD\" else layout_least(self.text(least), model, least), least, boxes",
     ["KitFiles.test_least_sizes"], "gf180mcuD's least W and L fixed in the code"),
    ("k21", K, "layout_least(self.text(least), model, least), least, boxes", "(0.15, 0.13) if self.name == \"ihp-sg13g2\" else layout_least(self.text(least), model, least), least, boxes",
     ["KitFiles.test_least_sizes"], "ihp-sg13g2's least W and L fixed in the code"),
    ("k22", K, LEAST, "            boxes = [(0.15, 100.0, 0.42, 100.0)] if self.name == \"sky130A\" else boxes\n" + LEAST, ["KitFiles.test_greatest_sizes"], "sky130A's greatest W and L fixed in the code"),
    ("k23", K, LEAST, "            boxes = [(0.28, 50.001, 0.22, 100.001)] if self.name == \"gf180mcuD\" else boxes\n" + LEAST, ["KitFiles.test_greatest_sizes"], "gf180mcuD's greatest W and L fixed in the code"),
    ("k24", K, LEAST, "            boxes = [(0.13, 10.0, 0.15, 10.0)] if self.name == \"ihp-sg13g2\" else boxes\n" + LEAST, ["KitFiles.test_greatest_sizes"], "ihp-sg13g2's greatest W and L fixed in the code"),
    ("g01", G, '{"d": vds, "g": vgs,', '{"d": vgs, "g": vds,', ["Sizes.test_sizes_and_bias_of_both_kinds"], "the gate's and the drain's voltages changed over"),
    ("g02", G, '"b": vbs}', '"b": -vbs}', ["Sizes.test_sizes_and_bias_of_both_kinds"], "the body's voltage with its sign turned"),
    ("g03", G, '"b": vbs}', '"b": 0.0}', ["Sizes.test_sizes_and_bias_of_both_kinds"], "the body always at the source"),
    ("g04", G, '"s": 0.0,', '"s": vbs,', ["Sizes.test_sizes_and_bias_of_both_kinds"], "the source at the body's voltage"),
    ("g05", G, 'supply_v if kind == "nmos" else -supply_v', "supply_v", ["Members.test_devices"], "a p-device's unstated gate at plus the supply"),
    ("g06", G, "circuit.supply_v if circuit.supply_v is not None else kit.supply_v()", "kit.supply_v()", ["OtherRows.test_ring"], "the ring's stated supply not used"),
    ("g07", G, '"temperature_c": circuit.temperature_c', '"temperature_c": 27.0', ["Members.test_corner_of_every_member", "Members.test_corner_of_drawn_devices_of_both_kinds"],
     "every temperature 27 C"),
    ("g08", G, "kit.length(w_um * fingers)", "kit.length(w_um)", ["Members.test_ring"], "the width of one finger written as the whole"),
    ("g09", G, '(device.names["fingers"], fingers)', '(device.names["fingers"], 4 if circuit.shape == "ring" else 1)', ["OtherRows.test_ring"], "the ring's four fingers fixed in the code"),
    ("g10", G, "    n = circuit.stages\n", "    n = 13\n", ["OtherRows.test_ring"], "the ring's thirteen stages fixed in the code"),
    ("g11", G, "(k - 1 if k > 1 else n)", "(k - 1 if k > 1 else n - 1)", ["Members.test_ring"], "the ring's loop closed one stage early"),
    ("g12", G, "n % 2 == 0", "n == 0", ["OtherRows.test_ring_of_an_even_count"], "a ring of an even count made"),
    ("g13", G, 'drain = "d%d%s" % (k, half)', 'drain = "d%d" % k', ["Members.test_pairs"], "a pair's two drains on one node"),
    ("g14", G, "range(1, copies + 1)", "range(1, 101)", ["Members.test_pairs"], "a hundred pairs whatever the request says"),
    ("g15", G, "        if fault:", "        if False:", ["Sizes.test_outside_the_limits"], "a size outside the limits made"),
    ("g16", G, "            circuit = rows.circuit(member, kit)\n",
     "            circuit = rows.circuit(member, kit)\n            if member == \"sky-k-idn\":\n                circuit.sizes = {\"nmos\": (7.0, 0.15, 1)}\n",
     ["DeviceRows.test_the_netlist_follows_the_row", "Program.test_the_rows_are_read_at_run_time"], "one member's size fixed in the code"),
    ("g17", G, "print(\"REFUSED %s\" % line)\n        return 1", "print(\"REFUSED %s\" % line)\n        return 0", ["Program.test_refusals_write_no_answer"], "a refusal ends with 0"),
    ("g18", G, 'DC %su" % plain(circuit.current_ua)', 'DC %sm" % plain(circuit.current_ua)', ["Members.test_resistors"], "a resistor's current 1000 times too large"),
    ("g19", G, 'if row["built_by"] != "R":', "if False:", ["Requests.test_members_of_another_builder"], "a member of another builder not refused as such"),
    ("g20", G, "[nodes[t] for t in device.terminals]", "[d, g, s, b]", ["KitFiles.test_terminals_in_the_files_order"], "the terminals' order fixed in the code"),
    ("g21", G, "set(d) ^ set(DRAWN_WORDS + DRAWN_NUMBERS)", "set(DRAWN_WORDS + DRAWN_NUMBERS) - set(d)", ["Requests.test_drawn_keys"], "an unknown figure of a drawn device passed over"),
    ("g22", G, 'fet("XN%d" % k, out, into, "0", "0"', 'fet("XN%d" % k, out, into, "0", "vdd"', ["Members.test_ring"], "the ring's n-bodies on the supply"),
    ("g23", G, ' if fingers > 0 else "%d fingers" % fingers', "", ["OtherRows.test_ring_of_no_fingers"], "a width of 0 fingers made"),
    ("g24", G, 'str(exc) if str(exc).startswith(member + ": ") else "%s: %s" % (member, exc)', '"%s: %s" % (member, exc)', ["WordsNotUnderstood.test_bias"], "a refusal names its member twice"),
    ("g25", G, ' or set(count) - {"copies"}', "", ["Requests.test_what_else_the_pairs_hold"], "an unknown key beside the count of pairs passed over"),
    ("g26", G, 'if circuit.shape != "pairs" and member in pairs:', "if False:", ["Requests.test_what_else_the_pairs_hold"], "a count of pairs for a member that is no pair passed over"),
    ("g27", G, "    except OverflowError:", "    except ZeroDivisionError:", ["Program.test_faults_that_are_no_refusal_of_a_rule"], "a number of 400 digits ends in a traceback"),
    ("g28", G, "    except OSError as exc:", "    except ZeroDivisionError as exc:", ["Program.test_faults_that_are_no_refusal_of_a_rule"], "an answer that cannot be written ends in a traceback"),
    ("g29", G, '        for line in str(exc).split("\\n"):\n', '        if os.path.exists(argv[2]):\n            os.remove(argv[2])\n        for line in str(exc).split("\\n"):\n',
     ["Program.test_an_old_answer_is_left_as_it_was"], "a refusal removes the file where the answer would go"),
    ("g30", G, "            circuit = rows.circuit(member, kit)\n",
     "            circuit = rows.circuit(member, kit)\n            if member == \"gf-s-idn\":\n                circuit.sizes = {\"nmos\": (10.0, 0.28, 1)}\n",
     ["DeviceRows.test_every_size_is_read"], "gf-s-idn's size fixed in the code"),
    ("g31", G, "            circuit = rows.circuit(member, kit)\n",
     "            circuit = rows.circuit(member, kit)\n            if member in (\"gf-k-idp\", \"gf-s-idp\"):\n                circuit.sizes = {\"pmos\": (10.0, 0.28, 1)}\n",
     ["DeviceRows.test_every_size_is_read"], "gf-k-idp's and gf-s-idp's sizes fixed in the code"),
    ("r01", R, 'sign = 1.0 if kind == "nmos" else -1.0', "sign = 1.0", ["Members.test_devices"], "a p-device biased as an n-device"),
    ("r02", R, 'row["figure_words"].split(";")[0]', 'row["figure_words"]', ["Members.test_devices"], "the bias of a row's further figures read as its own"),
    ("r03", R, "            got = others.pop()\n", "            got = 27.0\n", ["Members.test_corner_of_every_member"], "an unstated temperature 27 C whatever the kit's rows state"),
    ("r04", R, "v = vdd if at_vdd else", "v = 3.3 if at_vdd else",
     ["DeviceRows.test_the_netlist_follows_the_row"], "gf180mcuD's Vdd fixed in the code"),
    ("r05", R, "and m and m.group(2) == letter:", "and m:", ["DeviceRows.test_the_netlist_follows_the_row"], "\"the n-device of the row above\" taken from the nearest row above of either kind"),
    ("r06", R, 'width * chosen["resistor_squares"]', "width * 10", ["Program.test_the_choices_are_read_at_run_time"], "the ten squares fixed in the code"),
    ("r07", R, "given if exact else", "5.0 if exact else", ["OtherRows.test_resistor_width"], "gf180mcuD's resistor width fixed in the code"),
    ("r08", R, "length, int(m.group(4)))", "length, int(m.group(6)))", ["OtherRows.test_ring"], "the p-device given the n-device's fingers"),
    ("r09", R, "    if len(got) > 1:\n", "    if False:\n", ["WordsNotUnderstood.test_bias", "WordsNotUnderstood.test_temperature"], "two values in a row's words: one of them taken"),
    ("r10", R, "            if words not in wanted:", "            if False:", ["WordsNotUnderstood.test_what_is_made"], "another device's row made with the low-voltage device"),
    ("r11", R, "            if len(stated) != 1:", "            stated = stated or {100.0}\n            if len(stated) != 1:", ["WordsNotUnderstood.test_current_unstated_and_none_in_the_set"],
     "a resistor's current that nothing states taken as 100 uA"),
    ("r12", R, "KIND = {\"n\": \"nmos\", \"p\": \"pmos\"}", "KIND = {\"n\": \"pmos\", \"p\": \"nmos\"}", ["Members.test_devices"], "the two kinds changed over"),
    # the rule of reading, thing by thing: a figure that no form takes is passed over
    ("r13", R, PASSES, PASSES + PASSED % "bias", ["WordsNotUnderstood.test_bias"], "a bias in unknown words passed over"),
    ("r14", R, PASSES, PASSES + PASSED % "temperature", ["WordsNotUnderstood.test_temperature"], "a temperature in unknown words passed over"),
    ("r15", R, PASSES, PASSES + PASSED % "current", ["WordsNotUnderstood.test_a_resistors_words"], "a resistor's current in unknown words passed over"),
    ("r16", R, PASSES, PASSES + PASSED % "width", ["WordsNotUnderstood.test_a_resistors_words"], "a resistor's width or length in unknown words passed over"),
    ("r17", R, PASSES, PASSES + PASSED % "voltage", ["WordsNotUnderstood.test_a_resistors_words"], "a voltage in a resistor's row passed over"),
    ("r18", R, PASSES, PASSES + PASSED % "supply", ["WordsNotUnderstood.test_a_rings_words"], "a ring's supply in unknown words passed over"),
    ("r19", R, 'return r"(?:%s\\s*(?:%s)?\\s*(?:to|or|and|-|/|\\+/-)\\s*)*%s\\s*-?\\s*(?:%s)" % (PLAIN, unit, PLAIN, unit)', 'return r"%s\\s*(?:%s)" % (PLAIN, unit)',
     ["WordsNotUnderstood.test_temperature"], "the last figure of a range or a list taken for the whole"),
    ("r20", R, '(?i:the source))" % N + END + "|" + VDD', '(?i:the source))" % N + "|" + VDD', ["WordsNotUnderstood.test_bias"], "what follows a bias (Vdd/2) not looked at"),
    ("r21", R, "            out += [t.groups() for t in taken]", "            out = out or [t.groups() for t in taken]", ["WordsNotUnderstood.test_bias"],
     "two values, one in each text: the conditions' taken"),
    ("r22", R, 'if volts and volts[0] in "+-" and (side or not n_device):', "if False:", ["WordsNotUnderstood.test_signs"], "a sign in a p-device's words turned again"),
    ("r23", R, 'if terminal == "body" and v and not side and not n_device:', "if False:", ["WordsNotUnderstood.test_signs"], "a p-device's body put on the side nobody said"),
    ("r24", R, "if side and len(kinds) > 1:", "if False:", ["WordsNotUnderstood.test_signs"], "a pair of each kind below the source"),
    ("r25", R, 'if terminal in ("gate", "drain") and side and v < 0:', "if False:", ["WordsNotUnderstood.test_signs", "DeviceRows.test_the_kind_follows_the_row"],
     "a gate and a drain on the side that turns the device off let through"),
    ("r26", R, 'if side and (side == "above") != n_device:', "if False:", ["DeviceRows.test_the_netlist_follows_the_row"], "above and below the source read alike"),
    ("r27", R, "if vdd is not None and not any(g[3] for g in said):", "if False:", ["WordsNotUnderstood.test_bias"], "a value of Vdd that nothing uses passed over"),
    ("r28", R, '        if out.pop("source", 0):', '        out.pop("source", 0)\n        if False:', ["WordsNotUnderstood.test_bias"], "a source that is not at 0 V passed over"),
    ("r29", R, 're.sub(RESULT, "", row["figure_words"].split(";")[0])', 'row["figure_words"].split(";")[0]', ["Members.test_devices", "Members.test_pairs"],
     "the row's own result read as a bias"),
    ("r30", R, "            named(m.group(2), [kit.called()], \"devices in a ring\")\n", "", ["WordsNotUnderstood.test_what_is_made"], "a ring of other devices made"),
    ("r31", R, '            named(m.group(1), [kit.many("n")], "n-devices in a pair")\n', "", ["WordsNotUnderstood.test_what_is_made"], "pairs of other devices made"),
    ("r51", R, '            named(m.group(2), [kit.many("p"), "p-devices"], "p-devices in a pair")\n', "", ["WordsNotUnderstood.test_what_is_made"],
     "a pair's p-devices of any words"),
    ("r32", R, "        if more:\n", "        if False:\n", ["WordsNotUnderstood.test_what_is_made"], "a size after the device's own passed over"),
    ("r33", R, "if stated is not None and not (exact and stated == given):", "if False:", ["WordsNotUnderstood.test_a_resistors_words"], "a width in the conditions held to nothing"),
    ("r34", R, "        if not re.match(AS_FOR, words):", "        if False:", ["WordsNotUnderstood.test_bias"], "\"as for\" another row read as for the n-device"),
    ("r35", R, 'if self.rows[j]["kit"] == self.rows[i]["kit"] and re.match(N_DEVICE', "if re.match(N_DEVICE", ["DeviceRows.test_the_rows_above_are_of_the_same_kit"],
     "\"as for the n-device\" of any kit"),
    ("r36", R, 'if self.rows[j]["kit"] == self.rows[i]["kit"] and m and', "if m and", ["DeviceRows.test_the_rows_above_are_of_the_same_kit"], "\"the row above\" of any kit"),
    ("r37", R, "            if gone:\n", "            if False:\n", ["Program.test_faults_that_are_no_refusal_of_a_rule"], "a row without its kit ends in a traceback"),
    ("r38", R, 'else chosen["resistor_width_um"]', "else 10", ["Program.test_the_choices_are_read_at_run_time"], "the resistor's ten um fixed in the code"),
    # the notes: each kind left out, and three with a figure that is not the one taken
    ("n01", R, 'notes.append("the row states no gate voltage: the gate is at the supply")', "pass", [EVERY_NOTE], "the gate's note left out"),
    ("n02", R, 'notes.append("the row states no body: the body is at the source")', "pass", [EVERY_NOTE], "the body's note left out"),
    ("n03", R, 'notes.append("the row states no temperature: %s C, which the kit\'s other rows state" % plain(got))', "pass", [EVERY_NOTE], "the temperature's note left out"),
    ("n04", R, 'notes.append("the row states no current: %s uA, the one measurement current the set states" % plain(got))', "pass", [EVERY_NOTE], "the current's note left out"),
    ("n05", R, 'notes.append("the row leaves the width', '("the row leaves the width', [EVERY_NOTE], "the width's note left out"),
    ("n06", R, 'notes.append("the row leaves the length', '("the row leaves the length', [EVERY_NOTE], "the length's note left out"),
    ("n07", R, 'notes.append("the row states no supply: the kit\'s")', "pass", ["Notes.test_a_ring_with_no_supply_stated"], "the ring supply's note left out"),
    ("n08", R, "which the kit's other rows state\" % plain(got)", "which the kit's other rows state\" % 25", ["Notes.test_a_note_gives_the_figure_taken"], "the temperature's note with 25 C whatever was taken"),
    ("n09", R, 'the set states" % plain(got)', 'the set states" % 100', ["Notes.test_a_note_gives_the_figure_taken"], "the current's note with 100 uA whatever was taken"),
    ("n10", R, "um (reference/choices.json)\" % plain(width)", "um (reference/choices.json)\" % 10", ["Program.test_the_choices_are_read_at_run_time"], "the width's note with 10 um whatever was taken"),
    ("n11", G, '        print("note %s" % n)', "        pass", ["Program.test_an_answer"], "the notes not printed"),
    ("s01", K, "\"pmos\": \"sg13_lv_pmos\"},\n        \"fet_names\": {\"w\": \"w\", \"l\": \"l\"", "\"pmos\": \"sg13_lv_pmos\"},\n        \"fet_names\": {\"w\": \"l\", \"l\": \"w\"",
     [SIMULATED], "ihp-sg13g2's W and L written under each other's names"),
    ("r39", R, "looks + \"|\" + NO_UNIT", "looks + \"|(?P<no_unit>(?!))\"", ["WordsNotUnderstood.test_temperature"], "a figure without its unit after \"at\" passed over"),
    ("r40", R, 'sign * got["gate"] if "gate" in got else None', "None", ["DeviceRows.test_a_new_row"], "a gate the row states passed over: every gate at the supply"),
    ("r41", R, "        raise Refused(\"%s: there is no n-device row of its kit above it\" % name)", "        return None", ["DeviceRows.test_no_row_above_to_lean_on"],
     "\"as for the n-device\" with no n-device row above it passed over"),
    ("g32", G, "wrong.append(str(exc) if str(exc).startswith(member + \": \") else \"%s: %s\" % (member, exc))", "wrong.append(str(exc))",
     ["WordsNotUnderstood.test_a_fault_in_the_row_it_leans_on"], "a refusal without the member that was asked for"),
    ("n12", R, "        if \"gate\" not in got:\n", "        if True:\n", ["Notes.test_what_is_stated_is_not_noted"], "the gate's note printed for a gate that the row states"),
    ('k25', K, '        if "{letter}-device" in words:\n            return words.replace("{letter}-device", "devices")\n        return "%s and %s devices" % (words.replace("{letter}", "n"), words.replace("{letter}", "p"))\n', '        return words.replace("{letter}-", "") + "s"\n', ['OtherRows.test_pairs_and_rings_of_every_kit'], "a ring's devices named by a template on sky130A"),
    ('k26', K, '        return one + "s" if one.endswith("-device") else one + " devices"', '        return one + "s"', ['OtherRows.test_pairs_and_rings_of_every_kit'], 'a pair\'s devices on sky130A named "nfet_01v8s"'),
    ('r42', R, 'AS_FOR = r"(?i:as for the n-device)(?=[,;.]|\\Z)"', 'AS_FOR = r"(?i:as for the n-device)(?=[,;]|\\Z)"', ['DeviceRows.test_the_netlist_follows_the_row'], '"as for the n-device." refused'),
    ('r43', R, 'DEVICE_ABOVE = r"the ([np])-device of the row above(?=[;.]|\\Z)"', 'DEVICE_ABOVE = r"the ([np])-device of the row above(?=;|\\Z)"', ['DeviceRows.test_the_netlist_follows_the_row'], '"the n-device of the row above." refused'),
    ('r44', R, '"width": (figure(LENGTH) + r"(?:\\s+(?:wide|long)\\b)?|', '"width": (figure(LENGTH + r"\\s+(?:wide|long)\\b") + r"|', ['WordsNotUnderstood.test_a_resistors_words'], "a resistor's width in other words passed over"),
    ('r45', R, '            aside = list(re.finditer(ASIDE[thing], words)) if thing in ASIDE else []', '            aside = []', ['Members.test_resistors'], 'the forms set aside refused'),
    ('r46', R, 'TERMINALS = r"\\b((?i:(?:', 'TERMINALS = r"\\b((?:(?:', ['DeviceRows.test_the_netlist_follows_the_row'], 'a terminal with a capital not read'),
    ('r48', R, 'CURRENT = r"\\b(?i:measured at) %s uA\\b"', 'CURRENT = r"\\bmeasured at %s uA\\b"', ['OtherRows.test_words_in_either_case'], '"Measured at" not read'),
    ('r49', R, '"%s: its conditions state a width of %s um, and `made` gives %s" % (member, plain(stated), says)', '"%s: its conditions state a width of %s um, and `made` does not" % (member, plain(stated))', ['WordsNotUnderstood.test_a_resistors_words'], 'the refusal of a second width says that `made` gives none'),
    ('r50', R, '        if isinstance(value, bool) or not isinstance(value, (int, float)):\n', '        if False:\n', ['Program.test_the_choices_are_held_to_their_form'], 'a choice that is no number used'),
    ('r52', R, '            side = side.lower() if side else None', '            side = side', ['DeviceRows.test_a_side_in_either_case'], '"Above the source" read as below'),
    ('r53', R, 'AS_FOR = r"(?i:as for the n-device)', 'AS_FOR = r"(?:as for the n-device)', ['OtherRows.test_words_in_either_case'], '"As for the n-device" refused'),
    ('r54', R, 'if not re.search(r"\\b(?i:as for)\\b", words):', 'if not re.search(r"\\bas for\\b", words):', ['OtherRows.test_words_in_either_case'], '"As for the n-device" passed over, with false notes'),
    ('r55', R, 'RESULT = r"\\A(?i:about )?', 'RESULT = r"\\A(?:about )?', ['OtherRows.test_words_in_either_case'], '"About 25 mV" read as a condition'),
    ('r56', R, '(?=,| (?i:in magnitude)\\b| (?i:for)\\b|\\Z)"', '(?=,| in magnitude\\b| for\\b|\\Z)"', ['OtherRows.test_words_in_either_case'], '"0.47 V In Magnitude" and "25 mV FOR" read as conditions'),
    ('r57', R, 'END = r"(?=[,;.)]| (?i:and) |', 'END = r"(?=[,;.)]| and |', ['OtherRows.test_words_in_either_case'], '"1.8 V AND source" not read'),
    ('r58', R, ' (?i:in magnitude)\\b|\\Z)"            #', ' in magnitude\\b|\\Z)"            #', ['OtherRows.test_words_in_either_case'], '"3.3 V IN MAGNITUDE" not read'),
    ('r59', R, 'r" (?i:at )?(?:%s V', 'r" (?:at )?(?:%s V', ['OtherRows.test_words_in_either_case'], '"GATE AND DRAIN AT 1.2 V" not read'),
    ('r60', R, '(?: (?i:(above|below) the source))?', '(?: (above|below) the source)?', ['OtherRows.test_words_in_either_case'], '"BELOW THE SOURCE" not read'),
    ('r61', R, '|((?i:Vdd))|(?i:the source))" % N', '|((?i:Vdd))|(?:the source))" % N', ['OtherRows.test_words_in_either_case'], '"body AT THE SOURCE" not read'),
    ('r62', R, '|((?i:Vdd))|', '|(Vdd)|', ['OtherRows.test_words_in_either_case'], '"at VDD" not read'),
    ('r63', R, 'VDD = r"\\b(?i:Vdd taken as) %s V\\b"', 'VDD = r"\\bVdd taken as %s V\\b"', ['OtherRows.test_words_in_either_case'], '"VDD TAKEN AS" not read'),
    ('r64', R, 'WIDTH = r"(?<![\\w.,])%s um (?i:wide)\\b"', 'WIDTH = r"(?<![\\w.,])%s um wide\\b"', ['OtherRows.test_words_in_either_case'], '"5 um WIDE" not read'),
    ('r65', R, 'SUPPLY = r"\\b(?i:from a) %s V (?i:regulator)\\b"', 'SUPPLY = r"\\bfrom a %s V regulator\\b"', ['OtherRows.test_words_in_either_case'], '"FROM A 1 V REGULATOR" not read'),
    ('r66', R, 'r"\\b(?i:the electrical width of poly drawn) %s um (?i:as) %s um\\b"', 'r"\\bthe electrical width of poly drawn %s um as %s um\\b"', ['OtherRows.test_words_in_either_case'],
     '"THE ELECTRICAL WIDTH ..." refused'),
    ('r67', R, 'r"\\b(?i:advise) %s um (?i:or wider)\\b"', 'r"\\badvise %s um or wider\\b"', ['OtherRows.test_words_in_either_case'], '"ADVISE 2 um OR WIDER" refused'),
    ('r68', R, 'NO_UNIT = (r"(?P<no_unit>(?:\\b(?i:at|temperatures?)', 'NO_UNIT = (r"(?P<no_unit>(?:\\b(?:at|temperatures?)', ['OtherRows.test_words_in_either_case'], '"AT 85" passed over'),
    ('r70', R, '%s\\s*-?\\s*(?:%s)" % (PLAIN, unit, PLAIN, unit)', '%s\\s*(?:%s)" % (PLAIN, unit, PLAIN, unit)', ['WordsNotUnderstood.test_a_resistors_words'], 'a width written "2-um-wide" passed over'),
    ('r71', R, '                joined(row["id"], words, taken)\n', '                pass\n', ['WordsNotUnderstood.test_bias'], 'a terminal joined by other words than "and" or "," passed over'),
    ('r72', R, 'other = re.search(TERMINAL, words[begin:t.start()], re.I)', 'other = re.search(TERMINAL, words[begin:t.start()])', ['WordsNotUnderstood.test_bias'], '"GATE/DRAIN AT 1.2 V": the gate passed over'),
    ('r73', R, '            if other:\n', '            if other and re.match(r"\\s+at\\b", words[t.end(1):]):\n', ['WordsNotUnderstood.test_bias'],
     'a joined terminal refused only before "at" ("gate/drain 1.8 V", "drain/body the source" passed over)'),
    ('r74', R, 'begin = max([since] + [', 'begin = max([0] + [', ['DeviceRows.test_the_netlist_follows_the_row'], '"gate at 1.2 V and drain at 1.8 V" refused'),
    ('r75', R, '[c.end() for c in re.finditer(r"[,;]\\s", words[:t.start()])]', '[]', ['Members.test_pairs'], "a terminal of another clause taken as joined (gf-s-match's \"gate voltage\")"),
    ('r76', R, '|(?i:%s at\\b)" % TERMINAL', '|%s at\\b" % TERMINAL', ['WordsNotUnderstood.test_bias'], '"GATE AT half the supply" passed over'),
    ('r77', R, 'JOIN = r"\\s*(?i:to|or|and|-|/)\\s*"', 'JOIN = r"\\s*(?:to|or|and|-|/)\\s*"', ['OtherRows.test_words_in_either_case'],
     '"AT 85 TO 90" read as "AT 85" alone'),
    ('r78', R, 'r"\\b(?i:as for)\\b"', 'r"\\b(?i:as for the)\\b"', ['WordsNotUnderstood.test_bias'], '"as for" before other words than "the" passed over'),
    ('r79', R, '%s\\s*-?\\s*(?:%s)" % (PLAIN', '%s(?:\\s*|-(?=u?m\\b))(?:%s)" % (PLAIN', ['WordsNotUnderstood.test_temperature', 'WordsNotUnderstood.test_bias'],
     'a unit after a hyphen seen for a length only ("27-C", "1.8-V" passed over)'),
    ('r80', R, '%s\\s*-?\\s*(?:%s)" % (PLAIN', '%s(?:\\s*|-)(?:%s)" % (PLAIN', ['WordsNotUnderstood.test_temperature'],
     'a unit after a space and a hyphen not seen ("27 -C", "85 -C" passed over, with the false note)'),
    ('r81', R, '(?:,? and |, ?)(?:the )?', '(?:,? and |, )(?:the )?', ['DeviceRows.test_the_netlist_follows_the_row'], '"gate,drain at 0.9 V" refused'),
    ('r82', R, 'TERMINAL = r"\\b(?:gates?|', 'TERMINAL = r"\\b(?:gate|', ['WordsNotUnderstood.test_bias'],
     '"gates" not seen ("gates and the drain at 1.8 V" passed over, with the false note)'),
    ('r83', R, '|bod(?:y|ies)|', '|body|', ['WordsNotUnderstood.test_bias'], '"bodies" not seen ("bodies and the gate at 1.2 V" passed over, with the false note)'),
    ('r84', R, 're.finditer(r"[,;]\\s", words[:t.start()])', 're.finditer(r"[,;]\\s*", words[:t.start()])', ['WordsNotUnderstood.test_bias'],
     'a mark with no space after it ends a clause ("gate;drain at 0.9 V" passed over, with the false note)'),
    ('r85', R, 're.finditer(r"[,;]\\s", words[:t.start()])', 're.finditer(r"[,;].", words[:t.start()])', ['WordsNotUnderstood.test_bias'],
     'the window begins one character after a mark, whatever follows it (",gate/drain at 1.8 V", ";gate to drain at 1.8 V" passed over)'),
    ('r86', R, 'JOIN = r"\\s*(?i:to|or|and|-|/)\\s*"', 'JOIN = r"\\s*(?:(?i:to|or)|and|-|/)\\s*"', ['OtherRows.test_words_in_either_case'],
     '"AT 85 AND 90" read as "AT 85" alone'),
    ('r87', R, '(?![0-9]|\\.[0-9]|%s[-+]?[0-9]|', '(?=[,;)]|\\.(?![0-9])|\\Z)(?![0-9]|\\.[0-9]|%s[-+]?[0-9]|', ['WordsNotUnderstood.test_temperature'],
     'a figure after "at" refused only where its phrase ends ("at 85 or more" passed over, with the false note)'),
    ('r88', R, '(?![^\\W\\d])|@)[^\\d,;]*?%s', '(?![^\\W\\d])|@)\\s%s', ['WordsNotUnderstood.test_temperature'],
     'a figure after "at" refused only directly after it ("at about 85" passed over, with the false note)'),
    ('r89', R, '|\\s*-?\\s*(?:%s))"', '|\\s*-?\\s*(?:%s)(?!))"', ['DeviceRows.test_the_netlist_follows_the_row'],
     'a figure after "at" refused whatever unit follows it ("at 85 C or more" refused)'),
    ('r90', R, '\\b(?i:width|length) (?i:of|is) [0-9]', '\\b(?:width|length) (?:of|is) [0-9]', ['OtherRows.test_words_in_either_case'], '"A WIDTH OF 2" passed over'),
    ('r91', R, '\\b[0-9]+ (?i:(?:drawn )?squares)\\b', '\\b[0-9]+ (?:drawn )?squares\\b', ['OtherRows.test_words_in_either_case'], '"10 SQUARES" passed over'),
    ('r92', R, '(?![^\\W\\d])|@)[^\\d,;]*?%s', '(?![^\\W\\d])|@)\\s(?:[^\\d,;:()]*?\\s)?%s', ['WordsNotUnderstood.test_temperature'],
     'between "at" and the number only words that end in a space and hold no bracket ("at ~85", "at T=85", "at about (85)" passed over, with the false note)'),
    ('r93', R, '|@)[^\\d,;]*?%s', '|@)[^\\d,;.]*?%s', ['WordsNotUnderstood.test_temperature'],
     'a full stop ends the clause after "at" ("at approx. 85" passed over, with the false note)'),
    ('r94', R, '(?i:at|temperatures?)(?![^', '(?i:at)(?![^', ['WordsNotUnderstood.test_temperature'], '"a temperature of 85" passed over, with the false note'),
    ('r95', R, '(figure(DEGREES) + "|" + ALONE, TEMPERATURE)', '(figure(DEGREES), TEMPERATURE)', ['WordsNotUnderstood.test_temperature'],
     'a unit of temperature standing alone not seen ("85 --C" passed over, with the false note)'),
    ('r96', R, 'JOIN = r"\\s*(?i:to|or|and|-|/)\\s*"', 'JOIN = r"\\s*(?i:to|and|-|/)\\s*"', ['WordsNotUnderstood.test_temperature'], '"at 85 or 90" quoted as "at 85"'),
    ('r97', R, 'JOIN = r"\\s*(?i:to|or|and|-|/)\\s*"', 'JOIN = r"\\s*(?i:to|or|and|/)\\s*"', ['WordsNotUnderstood.test_temperature'], '"at 25-85" quoted as "at 25"'),
    ('r98', R, 'JOIN = r"\\s*(?i:to|or|and|-|/)\\s*"', 'JOIN = r"\\s*(?i:to|or|-|/)\\s*"', ['WordsNotUnderstood.test_temperature'], '"at 85 and 90" quoted as "at 85"'),
    ('r99', R, 'JOIN = r"\\s*(?i:to|or|and|-|/)\\s*"', 'JOIN = r"\\s*(?i:to|or|and|-)\\s*"', ['WordsNotUnderstood.test_temperature'], '"at 85/90" quoted as "at 85"'),
    ('r100', R, '(?:%s%s)*(?![0-9]', '(?:%s%s)?(?![0-9]', ['WordsNotUnderstood.test_temperature'], '"at 25 to 85 to 125" passed over, with the false note'),
    ('r101', R, ', DEGREES, AMPS, LENGTH))', ', DEGREES, AMPS))', ['WordsNotUnderstood.test_a_resistors_words'], '"at 2 um" quoted as a figure without its unit'),
    ('r113', R, 'temperatures?)(?![^\\W\\d])|@)', 'temperatures?)\\b|@)', ['WordsNotUnderstood.test_temperature'], '"at85" passed over, with the false note'),
    ('r114', R, 'temperatures?)(?![^\\W\\d])|@)', 'temperatures?)(?![^\\W\\d]))', ['WordsNotUnderstood.test_temperature'], '"@ 85" passed over, with the false note'),
    ('r115', R, '(?<![^\\W\\d])(?i:degrees?|deg|celsius|', '(?<![^\\W\\d])(?:degrees?|deg|Celsius|', ['WordsNotUnderstood.test_temperature'],
     'a unit of temperature alone seen only as the reader writes it ("85 celsius" passed over, with the false note)'),
    ('r116', R, 'ALONE = r"(?<![^\\W\\d])', 'ALONE = r"(?<![\\w.])', ['WordsNotUnderstood.test_temperature'], '"85deg" passed over, with the false note'),
    ('r102', R, '%s\\s*-?\\s*(?:%s)" % (PLAIN', '%s\\s*(?:-(?!\\s))?\\s*(?:%s)" % (PLAIN', ['WordsNotUnderstood.test_temperature'],
     'a hyphen with a space after it only not taken between a number and its unit ("85- C" quoted as "C")'),
    ('r103', R, '                self.unnamed(i, terminal)\n', '                pass\n', ['WordsNotUnderstood.test_bias'],
     'a gate or a body that the words name written as unstated ("gate; drain at 0.9 V", "the body tied to the drain")'),
    ('r104', R, '            j = self.as_for(j)\n', '            j = None\n', ['WordsNotUnderstood.test_a_fault_in_the_row_it_leans_on'],
     'the words of the row that "as for the n-device" points to not looked at'),
    ('r105', R, 're.sub(THRESHOLD, lambda t: "_" * len(t.group()), words)', 'words', ['Members.test_pairs'], '"the threshold is the gate voltage" read as naming the gate'),
    ('r106', R, 'THRESHOLD = r"\\b(?i:the threshold is the gate voltage)\\b"', 'THRESHOLD = r"\\bthe threshold is the gate voltage\\b"', ['OtherRows.test_words_in_either_case'],
     '"THE THRESHOLD IS THE GATE VOLTAGE" read as naming the gate'),
    ('r107', R, '{"bod": "body", "bul": "body"}', '{"bod": "body"}', ['WordsNotUnderstood.test_bias'], '"the bulk tied to the drain" passed over, with the false note'),
    ('r108', R, '"_" * len(t.group()), words), re.I):', '"_" * len(t.group()), words)):', ['WordsNotUnderstood.test_bias'],
     '"the BODIES tied to the drain" passed over, with the false note'),
    ('r109', R, '(?:,? and |, ?)(?:the )?', '(?:,? and |, ?| )(?:the )?', ['WordsNotUnderstood.test_bias'], '"gate drain at 1.8 V" taken'),
    ('r110', R, '|drains?|', '|drain|', ['WordsNotUnderstood.test_bias'], '"drains" not seen ("drains at", "drains and the source" passed over or quoted otherwise)'),
    ('r111', R, '|sources?|', '|source|', ['WordsNotUnderstood.test_bias'], '"sources" not seen ("sources at", "sources and the body" passed over or quoted otherwise)'),
    ('r112', R, '|bulks?)', '|bulk)', ['WordsNotUnderstood.test_bias'], '"bulks" not seen ("bulks at", "bulks and the source" passed over or quoted otherwise)'),
    ('g33', G, '    rows = Rows(reference) if members else None', '    rows = Rows(reference)', ['Requests.test_drawn_alone_reads_no_row'], 'a request of drawn devices refused for a row it does not use'),
    ("s02", K, "        if abs(unit - 1e-6) < 1e-15:\n            return plain(um)", "        if abs(unit - 1e-6) < 1e-15:\n            return plain(um * 1.00005)",
     [SIMULATED], "sky130A's sizes one part in twenty thousand too large"),
    ("c01", C, "\"resistor_squares\": {\n  \"value\": 10", "\"resistor_squares\": {\n  \"value\": 5", ["WritersChoices.test_choices_are_the_gate_readmes", "Members.test_resistors"], "five squares for the writer's ten"),
]
PROBES = [
    ("p01", G, "    sizes = sized(kit, circuit, at[\"process_section\"])\n", "    sizes = sized(kit, circuit, at[\"section\"])\n", ["Members.test_devices"], "a crash (KeyError) in the code under test"),
    ("p02", R, "KIND = {", "KIND = NOTHING = {}[0], {", ["Members.test_devices"], "a module that does not load"),
]


def run_tests(top, simulate):
    """(what run.py wrote, its output) or (None, output) with the output 'time-out' where it did not end."""
    out = os.path.join(top, "result.json")
    if os.path.exists(out):
        os.remove(out)
    command = [sys.executable, "-I", "-B", os.path.join(top, "reference", "tests", "run.py"), "--json", out]
    try:
        p = subprocess.run(command + ([] if simulate else ["--no-simulator"]), cwd=top, stdin=subprocess.DEVNULL,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=TIMEOUT_S)
    except subprocess.TimeoutExpired:
        return None, "time-out"
    if not os.path.isfile(out):
        return None, p.stdout.decode("utf-8", "replace")
    with open(out, encoding="utf-8") as f:
        return json.load(f), p.stdout.decode("utf-8", "replace")


def classify(top, base, got, aims):
    """(kind, the tests that say so) of one break's run."""
    def aimed(ids):
        return sorted(t for t in ids if ".".join(t.split(".")[-2:]) in aims)
    tests = os.path.realpath(os.path.join(top, "reference", "tests"))
    own = [t for t, frame in got["failed"].items() if frame and os.path.dirname(os.path.realpath(frame)) == tests]
    if aimed(own):
        return "assertion", aimed(own)
    if aimed(got["errors"]):
        return "error", aimed(got["errors"])
    if aimed(got["failed"]):
        return "raised in the code", aimed(got["failed"])
    gone = sorted(t for t in set(base["ran"]) - set(got["ran"]) if SIMULATED in aims or not t.endswith(SIMULATED))
    if gone:
        return "tests gone", gone
    if got["failed"] or got["errors"]:
        return "not aimed", sorted(list(got["failed"]) + got["errors"])
    return "nothing", []


def make_copy():
    top = tempfile.mkdtemp(prefix="reference-breaks-")
    for d in os.listdir(ROOT):
        if d not in ("reference", ".git", "build"):
            os.symlink(os.path.join(ROOT, d), os.path.join(top, d))
    shutil.copytree(os.path.join(ROOT, "reference"), os.path.join(top, "reference"))
    return top


def try_break(top, base, brk):
    name, old, new, aims = brk[1:5]
    source, target = os.path.join(ROOT, "reference", name), os.path.join(top, "reference", name)
    with open(source, encoding="utf-8", newline="") as f:
        text = f.read()
    if text.count(old) != 1:
        return "not applied", ["the text stands %d times" % text.count(old)]
    broken = text.replace(old, new)
    if name.endswith(".py"):
        try:
            compile(broken, name, "exec")
        except SyntaxError as exc:
            return "does not compile", [str(exc)]
    try:
        with open(target, "w", encoding="utf-8", newline="") as f:
            f.write(broken)
        got, out = run_tests(top, SIMULATED in aims)
    finally:
        shutil.copyfile(source, target)
    if got is None:
        return ("time-out", []) if out == "time-out" else ("no result", [out[-300:]])
    return classify(top, base, got, aims)


def main(argv):
    every = BREAKS + PROBES
    if len({b[0] for b in every}) != len(every):
        print("two breaks share an id: no break is tried")
        return 2
    only = argv[argv.index("--only") + 1].split(",") if "--only" in argv else [b[0] for b in every]
    unknown = [x for x in only if x not in {b[0] for b in every}]
    if unknown:
        print("no break named %s: no break is tried" % ", ".join(unknown))
        return 2
    jobs = int(argv[argv.index("--jobs") + 1]) if "--jobs" in argv else 1
    chosen, copies, free = [b for b in every if b[0] in only], [make_copy() for _ in range(jobs)], queue.Queue()
    try:
        base, out = run_tests(copies[0], True)
        ids = {".".join(t.split(".")[-2:]) for t in base["ran"]} if base else set()
        astray = sorted({a for b in every for a in b[4]} - ids)
        if base is None or base["failed"] or base["errors"] or base["skipped"] or astray:
            print("%s\nthe tests do not pass on the unbroken copy, or a break aims at no test (%s): no break is tried" % (out[-3000:], ", ".join(astray)))
            return 1
        print("unbroken: %d tests, every one passed" % len(base["ran"]), flush=True)
        for c in copies:
            free.put(c)

        def one(brk):
            top = free.get()
            try:
                return try_break(top, base, brk)
            finally:
                free.put(top)

        with concurrent.futures.ThreadPoolExecutor(jobs) as pool:
            kinds = []
            for brk, (kind, tests) in zip(chosen, pool.map(one, chosen)):
                kinds.append(kind)
                print("%s | %s | %s | %s" % (brk[0], kind, brk[5], ", ".join(".".join(t.split(".")[-2:]) for t in tests)), flush=True)
    finally:
        for c in copies:
            shutil.rmtree(c, ignore_errors=True)
    mine = [k for b, k in zip(chosen, kinds) if b in BREAKS]
    probes = [k for b, k in zip(chosen, kinds) if b in PROBES]
    held = sum(k in ("error", "tests gone", "no result") for k in probes)
    print("breaks: %d tried, %d caught by an aimed test's own assertion; of the others: %s" % (
        len(mine), mine.count("assertion"), ", ".join("%s %d" % (k, mine.count(k)) for k in sorted(set(mine) - {"assertion"})) or "none"))
    print("probes: %d tried, %d counted as no catch, as they must be" % (len(probes), held))
    print("tests that no break aims at: %s" % (", ".join(sorted(ids - {a for b in every for a in b[4]})) or "none"))
    return 0 if mine.count("assertion") == len(mine) and held == len(probes) else 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
