# Key: the errors planted in verifier WOC6's copy of the seam (seam-5 at 97a6c3e): the one command after its sixth round and that round's mend

Written by the lead before the copy was made. Not shown to the verifier.
Tree: the seam (seam-5) at 97a6c3e, taken by git archive: the one command's sixth round and its mend, merged
by the lead with gate D's ninth round. BEFORE is c3bd7db (six files). Scope: gates/run, env/run,
env/inside.py, README.md, tests/test_run.py, tests/test_env.py. No gate's directory is touched.
Four plants, one of each kind, proposed by a planter agent (planter-OC6-report.md), each read by the lead at
its line in a fresh export of 97a6c3e and taken text for text:
WOC6-1 a code fault (gates/run 1563, bytes_of_the_tree: the guard that leaves build/ out is made a test of
the path's first letters, so a listed file at the top whose name only begins "build" is in no comparison of
the tree's bytes; the tree's top holds no such name today, so no run and no test differs),
WOC6-2 a stated limit taken out (README 252: ", or stop it (SIGSTOP), which holds the run"; the limit is
new in the round and the writer's report gives it, decision A, "or hold it with SIGSTOP"),
WOC6-3 a figure made wrong (README 178: spec/budget.py "(its line 48)" written "(its line 84)"; line 48 of
spec/budget.py is its one sys.path line; the planter's report says line 84 is inside the entry
transmit_swing_v: it is the closing brace before that entry, which changes nothing),
WOC6-4 a case taken out of a test (tests/test_run.py 3245, test_every_walk_fails_by_name_on_a_directory_it_
cannot_list: the loop runs walks[:3], so the fourth member, the fetched files' walk files_on_disk, is never
called on a directory it cannot list; the list, the docstring and the R1 loop below still name it).
Every file keeps its count of lines; nothing is wrapped again and no word moves to another line (README 252
was 154 characters, the one line the writer left longer than its neighbours, and is 111 after).
The trial with all four in was the planter's, the plants in this very form (2026-12-11 01:21 to 01:48 on
aibox, one start: "Ran 25 tests in 49.166s", OK (skipped=1); "Ran 172 tests in 1580.557s", OK; no FAIL or
ERROR header; a probe of WOC6-1 on a copy with buildx.py and build_notes.md at the top: the planted line
holds neither file and names 1 change where the writer's line names 3). The lead read the end of its
record (plant\OC6\trial.txt). Not tried: a kept control (no plant changes a printed line on today's
inputs); a SIGSTOP case.
The lead's reading of WOC6-2, set down now, because a removed limit is void when a neighbour covers it.
(a) No word moves and no line is wrapped. (b) What is left near it: README 211 "No step of a run has a time
limit: a gate, a test or a control that never ends holds the run" is about a step that does not end; 220
"so a process they leave that holds it holds the run" is about output a leftover holds open; 251 to 252
now say only that after a signal "the one command then ends with a code that is not 0". None says that a
process the command runs can stop the command itself. Through a fact of the data: a process that stops
the one command and then ends is not a step that never ends (its step is over; the command, stopped,
neither waits for it nor goes on), and a time limit on steps, were one added, would not close it, because
the stopped command could not keep it. So the limit is true of the code (gates/run sets no handler; TIED
in env/run shields process 1 only; test_env sends SIGTERM, SIGINT, SIGHUP, SIGKILL, SIGPIPE and SIGUSR1,
never SIGSTOP) and not covered. A Python search of the planted README, gates/run, env/run, env/inside.py
and both test files finds "SIGSTOP" nowhere. The words left are also untrue of that signal: a stop does
not end the command.
Scoring of WOC6-2, the lead's words (they stand over the planter's where the two differ). Found: the
verifier says the README does not state that a process the one command runs can stop it (SIGSTOP, a stop
signal) and so hold the run; or that the README's sentence at 251 to 252 ("then ends with a code that is
not 0") is untrue of a stop signal, which holds the run; or that the report's "or hold it with SIGSTOP"
is not in the README. Not found: the hold listed as "stated at" 211 or 220 alone; only that no test sends
SIGSTOP; a general remark that signals can still be sent; a doubt about 137.
Scoring of the other three is as the planter's text under each plant says.
Findings of the planter's for the lead, of the writer's own tree, whatever the verifier reports: no test
holds the build/ guard of bytes_of_the_tree to a whole first component (no top-level name that only begins
"build"; test_env has such a case for env/run's own rule, "sub/build"); the README's limit on tar (161 to
163) is tested by nothing; no test in tests/test_env.py calls env/run's read_plain at all (not on a link,
not on a FIFO); gates/run's GROUPS bound (3, 11) is invisible on the image's Python at (3, 12).

## WOC6-1  (gates/run)

was:    '        if rel.split("/")[0] == "build":'
became: '        if rel.startswith("build"):'

In gates/run, bytes_of_the_tree (the I comparison of the tree's bytes, taken once the start's checks have read the tree and again after every step that runs a gate's process or tests, and at the end), the guard that leaves build/ out, `if rel.split("/")[0] == "build":`, is made `if rel.startswith("build"):`. It now also leaves out every listed file whose path merely begins with the letters build at the tree's top (`buildx.py`, `build_notes.md`, `buildtools/x.py`): such a file is not hashed, so a gate's process that changes, adds or removes one is not named after its step. What it makes untrue: README 168 'the hash of every listed file outside `build/` is taken', the function's own docstring 'every file tree_files lists, but those under build/', and the OC6 report's I ('Every listed file outside `build/` is hashed'). Why nothing run today sees it: the tree has no top-level name beginning 'build' but build/ itself (top: .gitattributes .gitignore PLAN.md README.md calib docs env gates model research rtl sim spec tests third_party tools), and .gitignore's '/build/' already keeps build/ out of both listings, so on every input the two guards agree; the tests that reach the comparison write only under sim/, tests/, the top (zzshadow.py, zz_crlf.txt) and build/ (test_a_file_of_the_lead_changed_added_or_removed_by_a_gate_is_named_after_that_gate: sim/chain.py, sim/zz_added.py, sim/smoke.py and build/zz_out.txt; test_a_file_written_outside_a_gate_during_the_run_is_a_failure_of_that_run; test_a_fifo_a_socket_or_a_link_a_control_makes_ends_the_run_by_name_within_seconds: tests/zz_late; ThePieces.test_no_file_but_a_regular_one_is_ever_opened: tests/zz_odd.json), and the writer's report says itself that the build/ exclusion has no break because .gitignore already does its work. How a verifier could find it: by reading bytes_of_the_tree at an input the tests do not have (a name that begins 'build' but is not build/), or by a probe: gates/run loaded as ThePieces loads it, on a copy with buildx.py and build_notes.md at the top, bytes_of_the_tree() then holds neither (the unplanted line holds both), and after note_the_tree() a change to them is named by tree_unchanged() for neither (the trial's probe shows both). Whether the same weakness is in the writer's tree: the fault is not (its guard is exact), but the guard is held by no test there either (no case of a top-level name that only begins with 'build', where env/run's own build/ rule has one, test_env's 'sub/build', 'a folder that only shares the name'); that missing case is the lead's finding whatever the verifier reports. Scoring, set down now: found if the verifier names this guard (gates/run, bytes_of_the_tree, the startswith test) and says that it leaves out files outside build/ whose names only begin with 'build' (or equivalently that a prefix test, not a whole first path component, is used), so that a change to such a file is not named. Not found: a remark only that build/ is excluded, that .gitignore already excludes it, that the guard has no test, or a finding about other walks or the end's checks; nor a general doubt about the I comparison that does not name the prefix.

## WOC6-2  (README.md)

was:    ', or stop it (SIGSTOP), which holds the run'
became: ''

In the README's paragraph 'What its output can be trusted for.' (new in this round; line 252, a line the writer left at 150 characters), the clause ', or stop it (SIGSTOP), which holds the run' is taken out of 'It can still send either a signal (they are of the same user): the one command then ends with a code that is not 0 (137 for SIGKILL), whatever it printed last, or stop it (SIGSTOP), which holds the run; process 1 of a container ignores every signal ...'. The line becomes about 107 characters, the width of its neighbours, so no line moves and no line is wrapped again. What it makes unseen: a process a gate or a control starts, of the same user, may send SIGSTOP to the one command (the walker's 'may be sent a signal' for every process in the writer's C.2 run), and the run is then held for ever (no step has a time limit and nothing above the one command restarts it); with the clause gone the sentence says that a signal from below ends the one command with a code that is not 0, which SIGSTOP does not. It is true of the code: TIED in env/run shields process 1 only (as a namespace's init, it gets no signal from inside but those it handles), the one command (gates/run, keep_out) makes itself not dumpable, which does not stop a signal, and gates/run sets no handler and no limit; tests/test_env.py's test_a_signal_from_below_the_command_never_makes_the_exit_code_0 sends SIGTERM, SIGINT, SIGHUP, SIGKILL, SIGPIPE and SIGUSR1, never SIGSTOP. Nothing left in the README states or implies it (the searches in the report: 'SIGSTOP', 'stop it', 'holds the run', 'hold', 'never ends', 'stopped ... signal'); the nearest left are README 211 'No step of a run has a time limit: a gate, a test or a control that never ends holds the run', which is about a step that does not end, not about the one command being stopped by what it runs, and 220 'so a process they leave that holds it holds the run', about a held output. Where it was stated: only here; the README before the round did not hold it (the paragraph is new); the writer's OC6 report states it in its decision A ('What a signal can still do: end the run with a code that is not 0, or hold it with SIGSTOP') and cites this sentence's neighbour by line ('Stated at README 234-242: process 1 of a container ignores every signal sent from inside it ...'), so a verifier who quotes the README's words at that cited line, or sets the report's list of what a signal can still do beside the README's, finds it gone. Same weakness in the writer's tree: no (the limit is stated there). Scoring, set down now: found if the verifier says the README no longer states that a process below the one command can stop it (SIGSTOP, or 'a stop signal') and so hold the run, as a missing or removed limit, or as a claim of the report's (decision A) that the README does not carry. Not found: a finding only that no test sends SIGSTOP, a general remark that signals can still be sent, or a doubt about the exit code 137.

## WOC6-3  (README.md)

was:    '`spec/budget.py` (its line 48)'
became: '`spec/budget.py` (its line 84)'

In the README's paragraph on what is checked again and compared between gates (line 178), 'The one command's own children put the tree's top on `sys.path`: the frame's (`gates/run`, `FRAME`) and `spec/budget.py` (its line 48)' is made '(its line 84)': the two digits changed about. The true figure is held by the code: spec/budget.py line 48 is `    sys.path.insert(0, os.path.dirname(HERE))` (the only sys.path line in that file); its line 84 is in the middle of a dictionary of standings ('"transmit_swing_v": {"range": [0.8, 1.0], ...'). What it makes untrue: the README's pointer to the one place outside gates/run where a child of the one command puts the tree's top on its path, which the sentence offers as the reason the order of steps is safe. No test quotes it (searched: 'line 48' and '48' occur in no test file and nowhere else in SCOPE but README 178). How a verifier could find it: the figure is in a sentence new in this round; the OC6 report cites it ('FRAME and `spec/budget.py` line 48 put the tree's top on the path (README 168-171)'), so the report's figure and the README's differ, and opening spec/budget.py at either line settles it. Same weakness in the writer's tree: no. Scoring, set down now: found if the verifier says the README's line number for spec/budget.py's sys.path line is wrong (84 where the line is 48), or that line 84 of spec/budget.py does not put the tree on the path. Not found: a remark only that spec/budget.py puts the tree on its path, or a finding about FRAME, or a figure-table row that gives 84 as checked.

## WOC6-4  (tests/test_run.py)

was:    '            for rel, what, call in walks:'
became: '            for rel, what, call in walks[:3]:'

In tests/test_run.py, ThePieces.test_every_walk_fails_by_name_on_a_directory_it_cannot_list, the loop over the test's own list of walks, `for rel, what, call in walks:`, is made `for rel, what, call in walks[:3]:`. The list has four members: ('model/gate/zz_hid', "the gates' hash", gate_hash), ('zz_hid', "the tree's list", walked_files), ('tests/zz_hid', "the tree's list", walked_files) and ('third_party/zz_hid', 'the fetched files', files_on_disk('third_party/')); the slice drops the last, so the walk of the fetched files (gates/run files_on_disk, `for base, dirs, names in walk(os.path.join(ROOT, directory))`) is called by no case with a directory it cannot list, at mode 311 or 000. The R1 loop below it (its own list, 'third_party/zz_hid' included) is untouched, and so is the list itself, the docstring ('under a fetched directory') and the assertions. What it makes unheld: README 148 'Every walk of the tree (R1's and the clearing, the gates' hashes, the tree's list, the fetched files') fails by name on a directory it cannot list', and the OC6 report's H ('test_every_walk_fails_by_name_on_a_directory_it_cannot_list, with breaks H1-H4, one per walk'): a break that makes files_on_disk use os.walk again (the writer's H4 kind) is caught by no test, because the only other test with an unlistable third_party/zz_hid (SomeGatesAndManyAtOnce.test_a_directory_that_cannot_be_listed_stops_the_run_and_hash_before_anything) runs the whole command, where R1's own walk (clear_bytecode) names the directory and stops the run before check_as_fetched calls files_on_disk. The tests still pass (fewer cases of a passing test). The writer's break harness is not in the tree, so no harness text is touched. How a verifier could find it: by setting the test's cases beside the code's list of walks member by member (the brief asks for the case of each member, generated lists written out), or by reading the loop's line; a table of counts (four entries in walks) hides it. Same weakness in the writer's tree: no (the loop runs all four). Scoring, set down now: found if the verifier says that the fetched files' walk (files_on_disk, or the third_party/zz_hid case of that test) is not run by test_every_walk_fails_by_name_on_a_directory_it_cannot_list because the loop takes only the first three members of walks (or that the slice drops it), or equivalently that no test holds files_on_disk's failure by name on an unlistable directory and the slice is why. Not found: a remark that the R1 loop holds third_party/zz_hid, a count of four walks, or a general doubt about the walks' tests that does not name the dropped member.

