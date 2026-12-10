"""Breaks of the removal harness (mutate.py), each of which a test of tests/test_refusals_harness.py must catch by name.

    python -I tests/fixtures/refusals/breaks.py          # from the root of the tree; a scratch copy is made

For each break: the tree is copied to a scratch directory (as mutate.py copies it), one text of the copy's mutate.py
is replaced, the harness's tests are run in the copy, and the break counts as caught only if every test named for it
failed or errored. The unbroken copy is run first and must pass. Exit code 0 only when every break was caught.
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
     '            if any(name == x or name.startswith(x + ".") for x in mods) and name not in clean:',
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
]

RUNNER = r'''
import sys, unittest
sys.path.insert(0, '.')
class R(unittest.TextTestResult):
    def addFailure(self, t, e):
        super().addFailure(t, e); print('BROKE', t.id(), flush=True)
    def addError(self, t, e):
        super().addError(t, e); print('BROKE', t.id(), flush=True)
    def addSubTest(self, t, s, e):
        super().addSubTest(t, s, e)
        if e is not None:
            print('BROKE', t.id(), flush=True)
unittest.main(module=None, argv=['x', 'tests.test_refusals_harness'], testRunner=unittest.TextTestRunner(resultclass=R, stream=sys.stderr))
'''


def run(tree):
    p = subprocess.run([sys.executable, "-I", "-B", "-c", RUNNER], cwd=tree, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    failed = sorted(set(l.split(None, 1)[1].strip() for l in p.stdout.decode("utf-8", "replace").splitlines() if l.startswith("BROKE ")))
    tail = [l for l in p.stderr.decode("utf-8", "replace").splitlines() if l.startswith(("Ran ", "OK", "FAILED"))]
    return p.returncode, failed, "; ".join(tail)


def main():
    base = tempfile.mkdtemp(prefix="openphy-breaks-")
    tree = os.path.join(base, "tree")
    shutil.copytree(ROOT, tree, ignore=SKIP)
    path = os.path.join(tree, "tests", "fixtures", "refusals", "mutate.py")
    with io.open(path, encoding="utf-8", newline="") as f:
        unbroken = f.read()
    code, failed, tail = run(tree)
    print("UNBROKEN  exit %d, failing %s [%s]" % (code, failed or "-", tail), flush=True)
    if code != 0:
        shutil.rmtree(base, ignore_errors=True)
        return 4
    caught = 0
    for name, old, new, must in BREAKS:
        if unbroken.count(old) != 1:
            print("NOT APPLIED  %s: the text occurs %d times" % (name, unbroken.count(old)), flush=True)
            continue
        with io.open(path, "w", encoding="utf-8", newline="") as f:
            f.write(unbroken.replace(old, new))
        code, failed, tail = run(tree)
        missing = [t for t in must if t not in failed]
        word = "CAUGHT" if not missing and code != 0 else "MISSED"
        caught += word == "CAUGHT"
        print("%-7s %s  [%s]\n        failing: %s%s" % (word, name, tail, ", ".join(t.replace(T, "") for t in failed) or "-",
                                                       "\n        named and not failing: " + ", ".join(t.replace(T, "") for t in missing) if missing else ""), flush=True)
    with io.open(path, "w", encoding="utf-8", newline="") as f:
        f.write(unbroken)
    shutil.rmtree(base, ignore_errors=True)
    print("%d of %d breaks caught by the tests named for them" % (caught, len(BREAKS)))
    return 0 if caught == len(BREAKS) else 1


if __name__ == "__main__":
    sys.exit(main())
