"""Breaks of the removal harness (mutate.py), each of which a test of tests/test_refusals_harness.py must catch by name.

    python -I -B tests/fixtures/refusals/breaks.py       # from the root of the tree; a scratch copy is made

For each break: the tree is copied to a scratch directory (as mutate.py copies it), one text of the copy's mutate.py
is replaced, the harness's tests are run in the copy, and the break counts as caught only if every test named for it
failed or errored (a break marked "assert": failed an assertion; an error is not enough). The unbroken copy is run first and must pass. Exit code 0 only when every break was caught.
(TR3, 2026-12-10: the verifier WTR broke the harness eight ways in a scratch copy; three of them passed every test.
These are its eight, as they apply to the harness as it is now, and the breaks of what TR3 added.)
"""
import io
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.getcwd()
SKIP = shutil.ignore_patterns(".git", ".ledger", "build", "__pycache__", "*.pyc", "*.raw", "*.log", ".env-run-argv.json")
T = "tests.test_refusals_harness."

# (name, old text in mutate.py, new text, the tests that must fail)
BREAKS = [
    ("B1 every failing run is CAUGHT",
     '        return "CAUGHT" if all(t in named for t in central) else "MISSED"\n',
     '        return "CAUGHT" if all(t in named for t in central) else "MISSED"\n    if failed or code != 0:\n        return "CAUGHT"\n',
     [T + "Verdict.test_a_failing_test_that_did_not_pass_on_the_unbroken_tree_is_not_a_catch",
      T + "Verdict.test_a_bad_exit_code_that_names_no_test_is_not_caught"]),
    ("B2 a timeout is judged like any run",
     '    if code is None:\n        return "TIMEOUT"\n', '',
     [T + "Verdict.test_a_run_that_did_not_end_is_a_timeout"]),
    ("B3 exit 0 when every removal that ran was caught, whatever did not apply",
     'ok = chosen > 0 and counted == chosen and n.get("CAUGHT", 0) == chosen',
     'ok = n.get("CAUGHT", 0) == len(words)',
     [T + "Tally.test_a_removal_that_does_not_apply_stays_in_the_total_and_fails_the_run"]),
    ("B4 a run of nothing passes",
     'ok = chosen > 0 and counted', 'ok = counted',
     [T + "Tally.test_a_run_of_nothing_is_not_a_pass"]),
    ("B5 an unbroken tree that does not pass no longer stops the run",
     '        if code != 0 or bad or not good:\n', '        if False:\n',
     [T + "Run.test_an_unbroken_tree_that_does_not_pass_stops_the_run_before_anything_is_removed",
      T + "Run.test_an_unbroken_tree_whose_failure_is_only_in_the_results_still_stops_the_run"]),
    ("B6 no unbroken run at all",
     '    for rel, mods in groups:\n', '    for rel, mods in []:\n',
     [T + "Run.test_the_unbroken_run_includes_the_harness_s_own_tests_and_their_names_are_kept",
      T + "Run.test_an_unbroken_tree_that_does_not_pass_stops_the_run_before_anything_is_removed"]),
    ("B7 the total is what was counted, not what was chosen (the verifier's F3)",
     '    return n, chosen, (0 if ok else 1)', '    return n, counted, (0 if n.get("CAUGHT", 0) == counted and counted else 1)',
     [T + "Tally.test_the_total_is_the_number_chosen_and_a_shortfall_is_counted_and_fails_the_run"]),
    ("B8 a module that could not be loaded counts as CAUGHT",
     '    named = failed & set(clean)\n', '    named = (failed & set(clean)) | set(t for t in failed if t.startswith(LOADER_FAILED))\n',
     [T + "Verdict.test_a_module_that_could_not_be_loaded_is_a_word_of_its_own"]),
    ("B9 a worker that raises is not recorded",
     '                with lock:\n                    results.append(("DIED", m))\n                return\n', '                return\n',
     [T + "Run.test_a_worker_that_raises_gives_its_removal_a_word_and_the_rest_are_still_counted"]),
    ("B10 what no worker was left to run is dropped",
     '    results.extend(("NOT RUN", m) for m in queue)\n', '',
     [T + "Run.test_a_worker_that_raises_gives_its_removal_a_word_and_the_rest_are_still_counted"]),
    ("B11 a failing test that did not pass on the unbroken tree is a catch",
     '    named = failed & set(clean)\n', '    named = failed\n',
     [T + "Verdict.test_a_failing_test_that_did_not_pass_on_the_unbroken_tree_is_not_a_catch",
      T + "Run.test_the_unbroken_run_includes_the_harness_s_own_tests_and_their_names_are_kept"]),
    ("B12 CENTRAL is not looked at",
     '        return "CAUGHT" if all(t in named for t in central) else "MISSED"', '        return "CAUGHT"',
     [T + "Verdict.test_a_central_removal_is_caught_only_by_the_test_named_for_it",
      T + "Run.test_a_central_removal_caught_by_another_test_is_missed_and_fails_the_run"]),
    # -f in argv would change nothing: unittest.main takes failfast from argv only when testRunner is a class, and
    # here it is an instance; so the break sets failfast on the instance, which is what stopping early would take
    ("B13 the runner stops at the first failure (failfast)",
     "testRunner=unittest.TextTestRunner(resultclass=Result))",
     "testRunner=unittest.TextTestRunner(resultclass=Result, failfast=True))",
     [T + "Runner.test_every_test_runs_to_the_end_and_each_result_is_taken_from_its_own_file"]),
    ("B14 the results are read from what is printed, not from the runner's file",
     "                    results.append((parts[0], parts[1].strip()))\n",
     "                    pass\n        for line in out.splitlines():\n            parts = line.split(None, 1)\n"
     "            if len(parts) == 2 and parts[0] in ('ok', 'FAIL', 'ERROR'):\n                results.append((parts[0], parts[1].strip()))\n",
     [T + "Runner.test_every_test_runs_to_the_end_and_each_result_is_taken_from_its_own_file"]),
    ("B15 the harness's own tests are left out of the unbroken run",
     '+ [("the harness", [HARNESS_TESTS])]', '',
     [T + "Run.test_the_unbroken_run_includes_the_harness_s_own_tests_and_their_names_are_kept"]),
    ("B16 a central test that did not pass on the unbroken tree does not stop the run",
     '            if covered(name, mods) and name not in clean:',
     '            if False:',
     [T + "Run.test_a_central_test_that_did_not_pass_on_the_unbroken_tree_stops_the_run"]),
    ("B17 the record does not say which tree it is of",
     '    emit("tree: sha256 %s of %s" % (here, " ".join(tree_files())))\n', '',
     [T + "Run.test_the_record_begins_with_the_date_the_machine_the_tree_and_the_unbroken_run"]),
    ("B18 a record of another tree is taken by --prior and --survivors-of",
     '            if of != here:\n', '            if False:\n',
     [T + "Guards.test_a_record_of_another_tree_is_refused_by_prior_and_by_survivors_of",
      T + "Guards.test_a_record_that_says_no_tree_is_refused"]),
    ("B19 two removals of one text are not refused",
     '    for a, b, rel in same_texts(muts):\n', '    for a, b, rel in []:\n',
     [T + "TheList.test_two_removals_of_one_text_are_refused_by_list_and_by_run_both_named",
      T + "TheList.test_a_removal_that_changes_nothing_is_refused"]),
    ("B20 a removal that changes nothing is not refused",
     '        if m["text"] == unbroken[m["file"]]:\n', '        if False:\n',
     [T + "TheList.test_a_removal_that_changes_nothing_is_refused"]),
    ("B21 an id that is no removal's is not refused",
     '        if unknown:\n            return refuse("--ids', '        if False:\n            return refuse("--ids',
     [T + "Guards.test_an_id_that_is_no_removal_s_is_refused"]),
    ("B22 --names is not given to the runner",
     '        if names:\n            return names\n', '',
     [T + "Run.test_a_run_of_named_tests_runs_those_and_says_it_is_a_part_run"]),
    ("B23 the harness's own run of a removal that raises still exits 0 (the verifier's drop.py)",
     '    n, total, code = tally([word for word, m in results], len(not_applied), chosen)',
     '    n, total, code = tally([word for word, m in results if word != "DIED"], len(not_applied), len([m for w, m in results if w != "DIED"]) + len(not_applied))',
     [T + "Run.test_a_worker_that_raises_gives_its_removal_a_word_and_the_rest_are_still_counted",
      T + "Run.test_with_two_workers_one_that_raises_leaves_the_other_to_run_the_rest"]),
    ("B24 a run that would start gates/run's tests needs no word for it",
     'if "gates/run" in files and "--with-gates-run" not in argv:', 'if False:',
     [T + "Guards.test_a_run_that_would_start_gates_runs_tests_must_say_so"]),
    # TR4
    ("B29 the unbroken run is made once, or its two runs' names are not compared",
     '        if names_seen[0] != names_seen[1]:', '        if False:',
     [T + "Run.test_an_unbroken_tree_whose_test_names_change_between_two_runs_stops_the_run"]),
    ("B28 the runner is started without -B",
     'p = subprocess.run([sys.executable, "-I", "-B", "-c", RUNNER, marks] + modules',
     'p = subprocess.run([sys.executable, "-I", "-c", RUNNER, marks] + modules',
     [T + "Runner.test_every_test_runs_to_the_end_and_each_result_is_taken_from_its_own_file"]),
    ("B25 the record's date is in the machine's own time zone",
     'datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ (UTC)")',
     'datetime.datetime.now().astimezone().isoformat(timespec="seconds")',
     [T + "Run.test_the_record_begins_with_the_date_the_machine_the_tree_and_the_unbroken_run"]),
    ("B26 the record's machine line does not say it is a container or name the image",
     '    return "container %s, in the pinned image %s" % (host, named)', '    return host',
     [T + "Run.test_the_record_says_whether_it_was_made_in_a_container_of_the_pinned_image_and_names_the_image"]),
    ("B27 a removal in LIMITED runs every test of its file",
     '        if mid is not None and by_id[mid]["name"] in LIMITED:', '        if False:',
     [T + "Run.test_a_removal_in_limited_runs_only_the_tests_named_for_it_and_its_line_says_so"]),
    # TR5: the verifier WTR4's twelve breaks of the fourth round's code (K1 to K12, its finding 8), and breaks of what
    # TR5 added. Each must be caught by an assertion of the tests named, not by an error.
    ("K1 the unbroken run is made once",
     '        for once in ("first", "second"):', '        for once in ("first",):',
     [T + "Run.test_the_unbroken_run_is_made_twice_for_every_group"], "assert"),
    ("K2 the two unbroken runs are compared, a run with itself",
     '        if names_seen[0] != names_seen[1]:', '        if names_seen[0] != names_seen[0]:',
     [T + "Run.test_an_unbroken_tree_whose_test_names_change_between_two_runs_stops_the_run",
      T + "Run.test_names_that_change_in_the_second_group_only_stop_the_run"], "assert"),
    ("K3 a LIMITED name of more than one removal is not refused",
     '        if n > 1:\n            lines.append("LIMITED', '        if False:\n            lines.append("LIMITED',
     [T + "TheList.test_a_limited_name_of_more_than_one_removal_is_refused"], "assert"),
    ("K4 a LIMITED name of no removal is not refused",
     '        elif n == 0:\n            lines.append("LIMITED', '        elif False:\n            lines.append("LIMITED',
     [T + "Run.test_a_limited_name_of_no_removal_is_refused_by_run_as_by_list"], "assert"),
    ("K5 a part run's line says LIMITED",
     'if m["name"] in LIMITED and not names and names_for is None else ""', 'if m["name"] in LIMITED else ""',
     [T + "Run.test_a_part_run_runs_the_tests_it_names_for_a_limited_removal_and_its_line_does_not_say_limited"], "assert"),
    ("K6 LIMITED goes before --names",
     '        if names:\n            return names\n        if mid is not None and by_id[mid]["name"] in LIMITED:\n'
     '            return list(LIMITED[by_id[mid]["name"]])\n',
     '        if mid is not None and by_id[mid]["name"] in LIMITED:\n            return list(LIMITED[by_id[mid]["name"]])\n'
     '        if names:\n            return names\n',
     [T + "Run.test_a_part_run_runs_the_tests_it_names_for_a_limited_removal_and_its_line_does_not_say_limited"], "assert"),
    ("K7 any value of OPENPHY_IN_IMAGE reads as in the image",
     '    if os.environ.get("OPENPHY_IN_IMAGE") != "1":', '    if not os.environ.get("OPENPHY_IN_IMAGE"):',
     [T + "Run.test_only_openphy_in_image_set_to_1_says_the_run_is_in_the_image"], "assert"),
    ("K8 the machine's own time is written as UTC",
     'datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ (UTC)")',
     'datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ (UTC)")',
     [T + "Run.test_the_record_s_date_is_the_time_in_utc_and_not_the_machine_s_own"], "assert"),
    ("K9 the runner is started without -I",
     'p = subprocess.run([sys.executable, "-I", "-B", "-c", RUNNER, marks] + modules',
     'p = subprocess.run([sys.executable, "-B", "-c", RUNNER, marks] + modules',
     [T + "Runner.test_every_test_runs_to_the_end_and_each_result_is_taken_from_its_own_file"], "assert"),
    ("K10 the tests that passed are kept for the first group only",
     '        clean.update(good)\n', '        clean.update(good if not clean else [])\n',
     [T + "Run.test_a_test_that_passed_in_any_group_is_one_a_removal_can_be_caught_by"], "assert"),
    ("K11 a removal in LIMITED runs its file's tests too",
     '            return list(LIMITED[by_id[mid]["name"]])\n',
     '            return list(LIMITED[by_id[mid]["name"]]) + TEST_FILES[rel]\n',
     [T + "Run.test_a_removal_in_limited_runs_only_the_tests_named_for_it_and_its_line_says_so"], "assert"),
    ("K12 the machine line names the image without its digest",
     '    named = "%s:%s@%s" % (image["name"], image["tag"], image["digest"])',
     '    named = "%s:%s" % (image["name"], image["tag"])',
     [T + "Run.test_the_record_says_whether_it_was_made_in_a_container_of_the_pinned_image_and_names_the_image"], "assert"),
    ("B30 a removal that is not a refusal is run and counted",
     '    muts = [m for m in muts if not not_a_refusal(m)]\n', '',
     [T + "Run.test_a_removal_that_is_not_a_refusal_is_left_out_of_what_was_chosen_and_said_so"], "assert"),
    ("B31 a NOT_REFUSALS entry that names no removal, or two, is not refused",
     '        if n != 1:\n            lines.append("NOT A REFUSAL', '        if False:\n            lines.append("NOT A REFUSAL',
     [T + "TheList.test_a_not_a_refusal_entry_that_names_no_removal_or_two_is_refused"], "assert"),
    ("B32 a return of a number anywhere in gates/run is an exit code",
     'func in EXIT_CODE_FUNCTIONS.get(rel, ())', 'rel in EXIT_CODE_FILES',
     [T + "TheList.test_a_return_of_a_number_is_an_exit_code_only_in_a_function_whose_result_is_the_exit_code",
      T + "TheList.test_the_list_as_it_stands_leaves_out_what_cannot_be_caught_and_says_why"], "assert"),
    ("B33 the cases of a match are not walked",
     '            for case in getattr(st, "cases", []):', '            for case in []:',
     [T + "TheList.test_a_raise_inside_a_match_case_is_found"], "assert"),
    ("B34 --names-for runs every removal on every test named",
     '                return list(names_for[mid])\n', '                return sorted(set(t for m in muts for t in names_for[m["id"]]))\n',
     [T + "Run.test_names_for_runs_each_removal_on_its_own_tests_and_the_unbroken_tree_on_all_of_them"], "assert"),
    ("B35 LIMITED's tests are not run on the unbroken tree",
     'mods_for(rel) + sorted(set(t for t in limited_of(rel) if not covered(t, mods_for(rel)))))',
     'mods_for(rel))',
     [T + "Run.test_the_tests_limited_names_are_run_on_the_unbroken_tree_and_must_pass_there"], "assert"),
    ("B36 a CENTRAL test of a module the run does not run is asked for all the same",
     '                here_c = tuple(t for t in m["central"] if covered(t, mods))',
     '                here_c = tuple(m["central"])',
     [T + "Run.test_a_central_test_of_a_module_the_run_does_not_run_is_named_and_not_asked_for"], "assert"),
    # TR6: the list against the one command's fifth round
    ("B37 a CENTRAL entry names a test the fifth round removed",
     '("its command names %s, which is not a file inside the tree", [ONE_T + "test_a_controls_entry_is_checked_in_a_plain_run"]),',
     '("its command names %s, which is not a file inside the tree", [SOME_T + "test_a_control_whose_script_is_outside_the_tree_is_not_run_and_the_run_does_not_pass"]),',
     [T + "TheList.test_every_test_central_and_limited_name_is_a_test_in_the_tree"], "assert"),
    ("B38 a re-quoted entry quotes the fourth round's text again",
     """     'if name.endswith((".pyc", ".pyo")) and not os.path.islink(os.path.join(base, name)):', 'if False:'),""",
     """     'if name.endswith((".pyc", ".pyo")):', 'if False:'),""",
     [T + "TheList.test_the_list_as_it_stands_has_no_text_twice_no_entry_that_does_not_apply_and_each_central_entry_once"], "assert"),
    # TR7: the --names-for map keyed by name and checked; the exit-code rule; one name a removal
    ("B39 a --names-for map's duplicate key is taken, the last one winning",
     '            raw = json.load(f, object_pairs_hook=no_duplicates)\n', '            raw = json.load(f)\n',
     [T + "Run.test_a_names_for_map_with_a_fault_is_refused_by_name_and_starts_nothing"], "assert"),
    ("B40 a --names-for entry's signature is not compared with its removal's",
     '        if v["sha256"] != sig:\n', '        if False:\n',
     [T + "Run.test_a_names_for_map_with_a_fault_is_refused_by_name_and_starts_nothing"], "assert"),
    ("B41 a --names-for test that is no test of tests/ is taken",
     '        if unknown:\n            return None, "%s: the tests for %r name',
     '        if False:\n            return None, "%s: the tests for %r name',
     [T + "Run.test_a_names_for_map_with_a_fault_is_refused_by_name_and_starts_nothing"], "assert"),
    ("B42 a --names-for map is keyed by the removals' places in the list again",
     '        m = by_name.get(key)\n', '        m = dict((x["id"], x) for x in every).get(key)\n',
     [T + "Run.test_names_for_keys_a_removal_by_its_name_so_an_entry_added_at_the_head_moves_nothing",
      T + "Run.test_names_for_runs_each_removal_on_its_own_tests_and_the_unbroken_tree_on_all_of_them"], "assert"),
    ("B43 --names given with --names-for is taken",
     '        if names:\n            return refuse("--names and --names-for: give one")',
     '        if False:\n            return refuse("--names and --names-for: give one")',
     [T + "Run.test_a_names_for_map_with_a_fault_is_refused_by_name_and_starts_nothing"], "assert"),
    ("B44 env/run's docker is dropped from the functions whose result is the exit code (WTR6's Kf)",
     '"env/run": ("main", "on_host", "docker"), "spec/budget.py"', '"env/run": ("main", "on_host"), "spec/budget.py"',
     [T + "TheList.test_every_return_of_an_exit_code_in_the_functions_whose_result_is_the_exit_code_is_listed"], "assert"),
    ("B45 spec/budget.py's main is left out of the functions whose result is the exit code (WTR6's finding 5)",
     ', "spec/budget.py": ("main",),\n', ',\n',
     [T + "TheList.test_every_return_of_an_exit_code_in_the_functions_whose_result_is_the_exit_code_is_listed"], "assert"),
    ("B46 two removals of one name are not refused",
     '    for name in sorted(set(n for n in names if names.count(n) > 1)):', '    for name in []:',
     [T + "TheList.test_two_removals_of_one_name_are_refused"], "assert"),
    # TR8: env/inside.py, the eighth file (brief A.3)
    ("B47 env/inside.py is not searched",
     '"spec/pad.py",\n         "env/inside.py"]', '"spec/pad.py"]',
     [T + "TheList.test_the_files_searched_are_the_eight_each_with_its_letter_its_tests_and_a_removal"], "assert"),
    ("B48 env/inside.py's main is left out of the functions whose result is the exit code",
     ',\n                       "env/inside.py": ("main",)}', '}',
     [T + "TheList.test_every_return_of_an_exit_code_in_the_functions_whose_result_is_the_exit_code_is_listed",
      T + "TheList.test_the_files_searched_are_the_eight_each_with_its_letter_its_tests_and_a_removal"], "assert"),
    ("B49 env/inside.py's removals are run against no test of tests.test_env",
     '    "env/inside.py": ["tests.test_env"],\n', '    "env/inside.py": [],\n',
     [T + "TheList.test_the_files_searched_are_the_eight_each_with_its_letter_its_tests_and_a_removal"], "assert"),
    ("B50 env/inside.py's removals are run against no refusal test",
     '    "env/inside.py": ["tests.test_refusals_env"],\n', '    "env/inside.py": [],\n',
     [T + "TheList.test_the_files_searched_are_the_eight_each_with_its_letter_its_tests_and_a_removal"], "assert"),
]

RUNNER = r'''
import sys, unittest
sys.path.insert(0, '.')
class R(unittest.TextTestResult):
    def addFailure(self, t, e):
        super().addFailure(t, e); print('BROKE FAIL', t.id(), flush=True)
    def addError(self, t, e):
        super().addError(t, e); print('BROKE ERROR', t.id(), flush=True)
    def addSubTest(self, t, s, e):
        super().addSubTest(t, s, e)
        if e is not None:
            print('BROKE', 'FAIL' if issubclass(e[0], t.failureException) else 'ERROR', t.id(), flush=True)
unittest.main(module=None, argv=['x'] + (sys.argv[1:] or ['tests.test_refusals_harness']), testRunner=unittest.TextTestRunner(resultclass=R, stream=sys.stderr))
'''

# (TR6) Breaks of the refusal tests themselves, outside mutate.py: (name, file, old, new, the tests that must fail an
# assertion). Only the tests named are run, on the unbroken copy first (they must pass there) and under each break.
R = "tests.test_refusals_run.Refusals."
E = "tests.test_refusals_env.Env."
OTHER = [
    ("F1 the made-up gates' files are kept under tests/ again", "tests/test_refusals_run.py",
     '        g = self.c.json("gates/parcels.json")["registered"][0]["gate"].rstrip("/")\n', '        g = "tests"\n',
     [R + "test_the_made_up_gates_alone_give_no_failure",
      R + "test_the_made_up_gates_files_are_under_their_gates_and_registered_with_their_hashes"]),
    ("F2 the registry's hashes do not follow the made-up gates' files", "tests/test_refusals_run.py",
     '        self.c.hashes_follow_the_gates()\n        return reg\n', '        return reg\n',
     [R + "test_the_made_up_gates_alone_give_no_failure",
      R + "test_the_made_up_gates_files_are_under_their_gates_and_registered_with_their_hashes"]),
    # (TR7: WTR6's FB6) F3 was named "the hashes are taken once, not before each run" and made them never taken;
    # named now for what it does, and F10 is the break its old name meant
    ("F3 the hashes are never taken before a run", "tests/test_refusals_run.py",
     '        if self.rehash and "--hash" not in args:\n', '        if False:\n',
     [R + "test_the_made_up_gates_files_are_under_their_gates_and_registered_with_their_hashes",
      R + "test_a_control_whose_kept_run_differs_names_the_kept_run_and_the_line"]),
    ("F10 the hashes are taken once, before the first run only", "tests/test_refusals_run.py",
     '        if self.rehash and "--hash" not in args:\n            self.register_hashes()\n',
     '        if self.rehash and "--hash" not in args and not getattr(self, "once", False):\n'
     '            self.register_hashes()\n            self.once = True\n',
     [R + "test_a_made_up_gate_changed_between_two_runs_is_registered_again_before_the_second"]),
    ("F11 the fixture's --hash that fails is passed over in silence again", "tests/test_refusals_run.py",
     '            raise AssertionError("the fixture\'s gates/run --hash failed',
     '            return\n            raise AssertionError("the fixture\'s gates/run --hash failed',
     [R + "test_the_fixture_fails_by_name_when_its_hash_cannot_be_taken"]),
    ("F12 env/run leaves the caller's pipe from the other machine open (WTR6's FB5)", "env/run",
     '        proc.wait()\n        proc.stdout.close()\n', '        proc.wait()\n',
     ["tests.test_env.OneCall.test_the_caller_leaves_no_file_of_its_own_unclosed"]),
    # TR8 (OC7): the top .gitignore read in three shapes only, and the guarded tree's list
    ("F13 a .gitignore rule of a shape the command does not read is passed over", "gates/run",
     # (TR9) OC8 moved the shape's refusal into read_rule, one line at a time: a return there passes the line over
     '    else:\n        raise Named(".gitignore has the rule',
     '    else:\n        return\n        raise Named(".gitignore has the rule',
     [R + "test_a_gitignore_rule_of_a_shape_the_command_does_not_read_fails_the_tree_list_by_name"]),
    ("F14 a tree's list that failed does not end the run", "gates/run",
     '    if files is None:\n        print("")\n', '    if False:\n        print("")\n',
     [R + "test_a_gitignore_rule_of_a_shape_the_command_does_not_read_fails_the_tree_list_by_name"]),
    ("F4 the copy's command is run without -B", "tests/test_refusals_run.py",
     '        p = subprocess.run([sys.executable, "-I", "-B", self.path("gates/run")] + list(args),',
     '        p = subprocess.run([sys.executable, "-I", self.path("gates/run")] + list(args),',
     [R + "test_the_command_is_run_as_given_by_python_with_dash_i_dash_b"]),
    ("F5 the control meant to lose its kept run while it runs does not", "tests/test_refusals_run.py",
     '"import os, sys\\nos.remove(%r)\\nprint(', '"import os, sys\\nos.path.exists(%r)\\nprint(',
     [R + "test_a_control_with_no_kept_run_is_not_also_compared_with_one"]),
    # (TR7) F8, "the pycache with no source is planted under the gate again", is taken out: since the test takes
    # the hashes before it plants (hashes_fixed, the sixth round's --hash clearing first), a compiled file under the
    # gate is cleared before the gate is hashed again and changes nothing, so the break broke nothing (run F: MISSED)
    ("F9 the pycache beside its source is not planted", "tests/test_refusals_run.py",
     '        self.c.write("model/__pycache__/loop.cpython-312.pyc", "x")\n', '',
     [R + "test_a_pycache_beside_a_source_and_one_beside_none_are_gone_after_a_run_by_either_clearing_neither_held_alone"]),
    ("F6 a warning raised while env/run speaks is printed by whatever printer is in place", "tests/test_refusals_env.py",
     '            warnings.showwarning = to_stderr\n', '            pass\n',
     [E + "test_a_warning_raised_while_env_run_speaks_goes_to_stderr_and_not_into_what_it_said"]),
    ("F7 the printer is not put back after the call", "tests/test_refusals_env.py",
     '        with warnings.catch_warnings(), contextlib.redirect_stdout(out):\n',
     '        with contextlib.redirect_stdout(out):\n',
     [E + "test_a_warning_raised_while_env_run_speaks_goes_to_stderr_and_not_into_what_it_said"]),
]


def run(tree, tests=()):
    """(exit code, the tests that failed or errored, the tests that failed an assertion, the runner's last lines)."""
    p = subprocess.run([sys.executable, "-I", "-B", "-c", RUNNER] + list(tests), cwd=tree, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    marks = [l.split(None, 2)[1:] for l in p.stdout.decode("utf-8", "replace").splitlines() if l.startswith("BROKE ")]
    failed = sorted(set(t.strip() for w, t in marks))
    asserted = sorted(set(t.strip() for w, t in marks if w == "FAIL"))
    tail = [l for l in p.stderr.decode("utf-8", "replace").splitlines() if l.startswith(("Ran ", "OK", "FAILED"))]
    return p.returncode, failed, asserted, "; ".join(tail)


def main():
    base = tempfile.mkdtemp(prefix="openphy-breaks-")
    tree = os.path.join(base, "tree")
    shutil.copytree(ROOT, tree, ignore=SKIP)
    path = os.path.join(tree, "tests", "fixtures", "refusals", "mutate.py")
    with io.open(path, encoding="utf-8", newline="") as f:
        unbroken = f.read()
    code, failed, asserted, tail = run(tree)
    print("UNBROKEN  exit %d, failing %s [%s]" % (code, failed or "-", tail), flush=True)
    if code != 0:
        shutil.rmtree(base, ignore_errors=True)
        return 4
    caught = 0
    for name, old, new, must, *how in BREAKS:
        if unbroken.count(old) != 1:
            print("NOT APPLIED  %s: the text occurs %d times" % (name, unbroken.count(old)), flush=True)
            continue
        with io.open(path, "w", encoding="utf-8", newline="") as f:
            f.write(unbroken.replace(old, new))
        code, failed, asserted, tail = run(tree)
        # a break marked "assert" is caught only when each test named for it fails an assertion (an error is not
        # enough: TR5, WTR4's K1 made eleven tests error and none fail)
        missing = [t for t in must if t not in (asserted if how == ["assert"] else failed)]
        word = "CAUGHT" if not missing and code != 0 else "MISSED"
        caught += word == "CAUGHT"
        print("%-7s %s  [%s]\n        failing: %s%s" % (word, name, tail, ", ".join(t.replace(T, "") for t in failed) or "-",
                                                       "\n        named and not failing%s: " % (" an assertion" if how == ["assert"] else "")
                                                       + ", ".join(t.replace(T, "") for t in missing) if missing else ""), flush=True)
    with io.open(path, "w", encoding="utf-8", newline="") as f:
        f.write(unbroken)
    named = sorted(set(t for b in OTHER for t in b[4]))
    code, failed, asserted, tail = run(tree, named)
    print("UNBROKEN  the tests OTHER names: exit %d, failing %s [%s]" % (code, failed or "-", tail), flush=True)
    if code != 0:
        shutil.rmtree(base, ignore_errors=True)
        return 4
    for name, rel, old, new, must in OTHER:
        p = os.path.join(tree, *rel.split("/"))
        with io.open(p, encoding="utf-8", newline="") as f:
            text = f.read()
        if text.count(old) != 1:
            print("NOT APPLIED  %s: the text occurs %d times in %s" % (name, text.count(old), rel), flush=True)
            continue
        with io.open(p, "w", encoding="utf-8", newline="") as f:
            f.write(text.replace(old, new))
        code, failed, asserted, tail = run(tree, must)
        with io.open(p, "w", encoding="utf-8", newline="") as f:
            f.write(text)
        missing = [t for t in must if t not in asserted]
        word = "CAUGHT" if not missing and code != 0 else "MISSED"
        caught += word == "CAUGHT"
        print("%-7s %s  [%s]\n        failing: %s%s" % (word, name, tail, ", ".join(failed) or "-",
                                                       "\n        named and not failing an assertion: " + ", ".join(missing)
                                                       if missing else ""), flush=True)
    shutil.rmtree(base, ignore_errors=True)
    total = len(BREAKS) + len(OTHER)
    print("%d of %d breaks caught by the tests named for them" % (caught, total))
    return 0 if caught == total else 1


if __name__ == "__main__":
    sys.exit(main())
