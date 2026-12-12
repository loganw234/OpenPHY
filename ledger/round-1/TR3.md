# TR3 ledger (writer: the refusal tests and the removal harness mended after WTR)

## 2026-12-10 05:50:24 -0700 | Start; four planted errors absent; the tests and test_run fail on a202cda's unbroken tree
Worktree OpenPHY-parcels/TR3, branch tests-refusals-3 at a202cda, status clean. Brief, WTR-report.md and brief-machines-2.md read.
Planted errors checked absent: mutate.py verdict uses l.startswith (F2); test_a_control_that_must_fail_and_passes asserts the whole words (F9 first point); the not-applied tally test asserts the exit code (F10/B3); MANUAL's "'passed' needs the passed last line" has its own text 'if proc.returncode == 0:' (F6 first point).
aibox, a202cda as given: tests/test_refusals_run.py + harness tests: 107 run, 9 FAIL, 426 s: gate_copy leaves parcel M's in_image=True (now in the registry), so every made-up gate M needs the image and env/run refuses under OPENPHY_NO_DOCKER. tests/test_run.py also shows many F on the same tree (run still going).
Ten by-hand removals did not apply at a202cda (the --jobs change moved the controls and print): "anything else is no verdict", three controls entries, five "is shown" entries, keep_out.
Before-runs of the budget and pad removals on the old harness (aibox, a202cda archive, 1 worker): pad 21 of 21 caught, budget 58 of 58 caught.
Measured: scratch TR3/baseline-run.txt, before-budget-pad.console.txt.
Believed: a gates/run removal run of test_run + test_refusals_run without -f takes about 10 min a removal on aibox now (4 s a test).
For: the harness rewrite, the new tests, the removal runs.

## 2026-12-10 05:55:13 -0700 | Harness rewritten and committed (10e3455); tests/test_run.py does not pass on a202cda; runs started
Commit 10e3455 on tests-refusals-3: mutate.py (no -f, results by test name from the runner's own file, CAUGHT/MISSED/UNLOADED/UNNAMED/DIED/NOT RUN, total checked against the number chosen, tree hash in --out, --prior/--survivors-of refuse another tree, same-text refusal, CENTRAL, --ids, --names), MANUAL mended, breaks.py, new tests, removal-run-da85df4.txt removed. list: 316 removals, 316 distinct texts, 23 central, none refused. Harness tests on the desktop: 36, OK.
aibox, tests/test_run.py at a202cda's unbroken tree: 91 run, 16 FAIL, 498 s. Causes read from the output: TheOneCommand.fake_gate leaves parcel M's in_image=True (8 tests: env/run refuses under OPENPHY_NO_DOCKER); SomeGatesAndManyAtOnce expects three registered gates and there are four (D). So no removal run that includes test_run can pass its unbroken run; runs here use --tests new for gates/run.
Started: before-run (scratch/before: new harness, a202cda tests + gate_copy mend) of 13 gates/run removals, 1 worker; after-runs of profile, extractors, spice, env/run, pad, budget from scratch/after (git archive of 10e3455), 1 worker.
Measured: scratch TR3/baseline-test_run.txt, list-2.txt.
Believed: refusals_run takes about 62 s a removal on aibox (the clean run: 94 tests, 61 s).
For: the after-run of gates/run and the breaks when the before-run ends.

## 2026-12-10 06:44:02 -0700 | Before-run done; breaks 21 then 24 of 24; AR618 found surviving and given a test; lead's nine already mended
Before (scratch/before, a202cda tests + gate_copy mend, --tests new, 1 worker): 2 of 13 caught. SURVIVED AR588 AR590 H13 H14 H16 H24 H25 H72 H74 H75; CAUGHT H05 H12; TIMEOUT H15 (1800 s: with --no-tests ignored every copy runs every gate's own tests).
Breaks on aibox at 10e3455: 21 of 24; MISSED B9 B10 (DIED and NOT RUN lines were printed, only TOTAL lost them, no test read TOTAL) and B13 (-f in argv is ignored by unittest.main when testRunner is an instance: the break broke nothing). Mended in 4b28e0b; aibox: 24 of 24 caught, exit 0.
After at 83df290 for gates/run: AR618 SURVIVED (105 passed); its only test is in tests/test_run.py. New test and CENTRAL entry in 7bfa918.
The lead's message on nine failing refusals_run tests: the cause was M's in_image (gate_copy now pops it, 10e3455); the clean run at 83df290 is 105 passed, 0 failing, the nine among them.
H14/H15/H16 after, --names on their three tests: 3 of 3 caught.
Measured: scratch TR3/before-run.console.txt, after-breaks.console.txt, after2-breaks.console.txt, after-h15.console.txt, after-run.console.txt.
Believed: nothing beyond the measured.
For: the after-run of the other 39 removals, AR618's after-run, the report.

## 2026-12-10 07:33:07 -0700 | After-run of 42 gates/run removals: 35 caught; H26/H27 given a test; branch at ea2ed22
aibox at 83df290, --tests new, 1 worker, 42 removals: TOTAL {'CAUGHT': 35, 'SURVIVED': 6, 'TIMEOUT': 1} of 42 chosen; 35 of 42 caught: NOT ALL. SURVIVED AR618 H26 H27 H59 H60 H61; TIMEOUT H15.
AR618: test in 7bfa918, aibox 1 of 1 caught. H26, H27: test in 5d4fdf4/ea2ed22, aibox 2 of 2 caught. H15: with --names on its test, 3 of 3 (H14 H15 H16) caught. H59 H60 H61 (a message or a gate's line not shown escaped) are left without tests.
All refusal tests at 7bfa918 on aibox: 256 run, OK.
Measured: scratch TR3/after-run.console.txt, after3-ar618.console.txt, after4-h26.console.txt.
Believed: nothing beyond the measured.
For: the report.

## 2026-12-10 07:37:46 -0700 | Done for today: branch at ea2ed22, worktree clean, B1007 released
All refusal tests at ea2ed22 on aibox: Ran 257 tests in 443.124s, OK. Booking B1007 released 07:37. Nothing of TR3's running.
Left: H59 H60 H61 without tests; tests/test_run.py fails on the unbroken tree (16 at a202cda); the whole removal run not run (the lead's).
Measured: scratch TR3/after4-refusals-all.txt.
Believed: nothing beyond the measured.
For: the lead.

## 2026-12-10 10:21:14 -0700 | TR4 begins: branch tests-refusals-4 from seam-5 4f3df7b; by-hand list applies again; df37980
Branch tests-refusals-4 cut at 4f3df7b in the TR3 worktree. list at 4f3df7b (desktop): 346 removals, 320 distinct texts, 26 not applying (25 budget, 1 gates/run).
9f2d73c: 20 budget entries quote the present code (a subagent mapped them from the SB3-SB6 rewrite; I checked each applies once), 5 removed with the commit that took the check out (8a02ebe), cleared() quoted. list: 341, 341 distinct, 0 not applying.
df37980: OC3's refusals in CENTRAL with its tests; by hand --jobs newline/cap/zero and check_controls; tests for H59-H61 and a command that is not a list of words; LIMITED for H15; F8 in spec/profile.py; header in UTC with the container and image; the unbroken run twice; -I -B in the refusal tests' children; sb kept runs removed; README with the limits. list: 346, 346 distinct, 46 central, none refused. Desktop: harness 39 OK; refusals_profile + p0a 153 OK.
Finding: gates/run's "the entry is not an object" (check_controls) cannot be reached: the musts line (c.get) stops on a non-object control first.
Booked B1052 aibox 10:20-11:35; run A started (all refusal tests, breaks, removal runs).
Measured: scratch TR3/tr4-list0.txt, tr4-list2.txt.
Believed: H112-H114 and H120 (budget, by hand) have no test that catches them (the subagent's reading); run A will say.
For: runs A and B, then the report.

## 2026-12-10 10:52:20 -0700 | Run A ended; the lead's three failures; 6c2ee69, b2bdadd, 8e9e7ba; runs C, B, D, E queued
Run A (aibox, df37980): all refusal tests: Ran 264, FAILED (failures=2): test_an_argument_it_does_not_know_gives_exit_code_2_and_the_usage, test_controls_are_not_run_unless_asked_for (both stale with the one command's third round, as the lead's message of 10:30 says). Breaks: 29 of 29 caught. gates/run removal runs: NOT CLEAN (the two above; and a CENTRAL name in the wrong class). profile: 61 of 61 caught. budget: 52 of 56; SURVIVED the by-hand floor tolerance (both), nothing to spare, own-link pad loss.
6c2ee69: the two stale tests mended (usage's three forms; a plain run names no control's own line, the fixture's kept run ends with its verdict); by hand "run_gates: controls are run only for the gates asked for". tests/fixtures holds no other registry.
b2bdadd: CENTRAL's compiled-file test in SomeGatesAndManyAtOnce. 8e9e7ba: tests/test_refusals_budget.py for the four budget survivors.
Queued, one process: C (gates/run new tests, whole tests/ at 6c2ee69), B (before-run; one gates/run removal with --tests all), D (OC3's refusals by its tests' names), E (budget again, breaks, whole tests/ at 8e9e7ba). Booking B1052 extended to 13:30.
Measured: scratch TR3/tr4-a.console.txt.
Believed: nothing beyond the measured.
For: the runs and the report.

## 2026-12-10 12:08:03 -0700 | Run C ended; the before-run stopped on the harness's list test; the start gate put in D and E
Run C (aibox, 6c2ee69): gates/run new tests, 11 removals: CAUGHT 9 (AR447 AR1021 H12 H13 H15 H60 H61 H62 H76), SURVIVED AR439 (unreachable, as found), TIMEOUT H80 (1800 s; its named test test_controls_are_not_run_unless_asked_for among the 8 failing). Unbroken twice CLEAN (111 and 39 passed both times). Whole tests/: Ran 642 tests in 1515.704s, OK (skipped=2).
Run B's before-run (r4before) NOT CLEAN: TheList fails as H45 (F8's entry) does not apply to the base's spec/profile.py. r4before given this round's spec/profile.py; the before-run put again at the front of run D. H80 by its test's name added to D.
The lead's 12:01 message: D and E (not begun) now have the start gate in front of every env/run call. B's last step began 12:07, before 14:30, ungated, as allowed.
Measured: scratch TR3/tr4-c.console.txt, tr4-b.console.txt.
Believed: H80's whole run is slow because every plain run in the tests then runs the controls.
For: the report.

## 2026-12-10 12:43:12 -0700 | Runs B and D ended: one removal with --tests all 363 s; the before-run; OC3 15 of 15; H80 by name caught
Run B (aibox, r4c = 6c2ee69): AR902 with --tests all: unbroken twice CLEAN (218 passed, 362 s and 364 s; harness 39 both), CAUGHT, failing 6, 363 s.
Run D (aibox, gated): before-run on r4before (base gates/run and tests, this round's harness, without my four new tests): AR447, H60, H61, H62 all SURVIVED, 0 of 4 caught. OC3's refusals by its writer's five tests' names (b2bdadd): 15 of 15 CAUGHT. H80 on its test's name: CAUGHT (1.2 s), where the whole module under it ran past 1800 s in run C.
Measured: scratch TR3/tr4-b.console.txt, tr4-d.console.txt.
Believed: whole removal run with --tests all about 18 h at one worker (166 gates/run removals at about 365 s each); not measured beyond the one.
For: the report, point 8.

## 2026-12-10 13:27:11 -0700 | Run E ended at 8e9e7ba: budget 56 of 56, breaks 29 of 29, whole tests/ OK; booking B1052 released
Run E (aibox, gated, r4e = 8e9e7ba): spec/budget.py --tests all: unbroken twice CLEAN (136 passed; harness 39), 56 of 56 caught (H117 to H121 by the new tests). breaks.py: 29 of 29 caught. Whole tests/: Ran 646 tests in 1392.538s, OK (skipped=2), one ResourceWarning printed.
Measured: scratch TR3/tr4-e.console.txt.
Believed: nothing beyond the measured.
For: the report.

## 2026-12-10 15:21:59 -0700 | TR5 run 1 at 13ad0c1: list none refused; harness 55 OK twice, same names; breaks 48 of 48; refusal tests 14 failures, all of my own CRLF helper files; the ResourceWarning's cause shown
Run 1 (aibox, gated 15:07:30, ended 15:21:02 -0700; booking B1124): list "477 removals, 477 distinct texts, 56 central, 1 not refusals; none refused", manual not applying 0. tests.test_refusals_harness: Ran 55 tests in 14.540s OK and 13.783s OK, 55 names both times, the same. breaks.py: 48 of 48 caught (K1-K12 and B30-B36 by assertion). tests/test_refusals_*.py: Ran 290 tests in 601.824s, FAILED (failures=14): every one reads "line endings: tests/tr5-names-for.json has CRLF" (two untracked helper files written by Python on the desktop); mended to LF, the refusal tests run again in run 2. Demo: with gate M's hear_warnings() in place, the d03817f copy of the env test fails with "warning: ResourceWarning: unclosed file <_io.BufferedReader name=6>" at its line 110; the mended test passes. Compiled files in the tree after: 0.
Measured: scratch TR3/tr5-r1.console.txt; build/tr5/ in the worktree.
Believed: the BufferedReader is env/run's proc.stdout (env/run:231-232, never closed); the printer is gate M's check.warned, put in place by check.main in tests/test_gate_m.py and never taken back.
For: the report.

## 2026-12-10 15:53:02 -0700 | TR5 runs 2a and 2b at 096eb7d: refusal tests 290 OK; gates/run new and re-quoted entries 101 of 102 by name, H228 survives
Run 2a (aibox, gated, 15:21:49 to 15:34:28 -0700): list none refused; tests.test_refusals_harness Ran 55 tests in 17.652s OK; tests/test_refusals_*.py Ran 290 tests in 616.936s OK. Run 2b (15:34:28 to 15:52:23 -0700): mutate.py run --with-gates-run --file gates/run --names-for tests/tr5-names-for.json (102 ids: the 91 NEW with a test found, 6 NEW whose comment points to the entry before, the 11 REQUOTED less the 6 already counted... as the JSON holds them): unbroken twice CLEAN (part run; harness 55 both), TOTAL CAUGHT 101, SURVIVED 1 (H228, control_set's continue after "not a file inside the tree": the named test passes; the control's output is not passed on by the command, so its assertNotIn("outside the tree, and run") cannot fail).
Measured: scratch TR3/tr5-r2-refusals.console.txt, tr5-r2-gatesnamed.console.txt; build/tr5/gates-named.txt.
Believed: H228's test holds nothing of whether the script ran; read from gates/run:1023-1027 and tests/test_run.py:1954-1970.
For: the report (A4).

## 2026-12-10 15:53:08 -0700 | correction to the entry before: what run 2b chose
The 102 ids are the 11 REQUOTED entries and 91 of the 109 NEW (85 with a test in their own comment, 6 whose comment points to the entry before); the other 18 NEW (no test found) go to run 2e on tests.test_refusals_run whole.
Measured: tests/tr5-names-for.json (102 keys), tests/tr5-none.txt (18 ids).
Believed: nothing beyond the measured.
For: the report.

## 2026-12-10 16:23:45 -0700 | runs 2c and 2d: one --tests all removal each of env/run, sim/spice.py, spec/extractors.py, spec/pad.py, all caught; run 2e stopped, it would pass an hour
Run 2c (gated 15:52:23, ended 15:53:15 -0700): AE113, AS43 --tests all: CLEAN twice (env/run 36 tests 6.257 s and 6.604 s, skipped=1; sim/spice.py 15 tests 0.022 s and 0.019 s); AS43 CAUGHT (0.017 s), AE113 CAUGHT (6.401 s); 2 of 2. Run 2d (15:53:15 to 15:56:16): AX42, AN66: CLEAN twice (extractors 153 tests 0.472 s twice; pad 66 tests 16.503 s, 16.353 s); AX42 CAUGHT (0.403 s), AN66 CAUGHT (15.728 s); 2 of 2. Run 2e (the 18 NEW gates/run entries with no test found, on tests.test_refusals_run whole) started 15:57:34 and was stopped by me at 16:23:18 by its recorded PID (env/run 69872 on the desktop; its ssh 69208 ended with it; env/run:61 ends the command there when its input ends): the module took 616.9 s in run 2a, so 20 runs (two unbroken, 18 removals) would take about 3.4 h; no result.
Measured: scratch TR3/tr5-r2-envspice.console.txt, tr5-r2-extpad.console.txt, tr5-r2-gatesnone.console.txt.
Believed: the other side stopped (not looked at: aibox is not to be asked through Docker).
For: the report; run 2e goes to the lead.

## 2026-12-10 16:44:14 -0700 | run 2f: spec/budget.py --tests new 64 of 64; AB450 --tests all caught in 17.6 s
Run 2f (gated 16:25:00, ended 16:43:52 -0700; tree sha256 7d8c7af6...): --tests new --file spec/budget.py: unbroken CLEAN twice (76 tests 17.181 s, 16.110 s; harness 55 twice), TOTAL CAUGHT 64 of 64, including H247-H254 (TR5: the floor at twice the tolerance, a ceiling both sides, _positive x3, the key bounds); removals took 1011 s in all over the 68 timed lines. AB450 --tests all: CLEAN twice (143 tests 14.600 s, 17.280 s, skipped=1), CAUGHT in 17.564 s; 1 of 1.
Measured: scratch TR3/tr5-r2-budget.console.txt; build/tr5/budget-new.txt, all-budget.txt.
Believed: nothing beyond the measured.
For: the report (C, E, F).

## 2026-12-10 16:58:55 -0700 | run 3 at 10e1f10: no ResourceWarning in the refusal tests and test_env.py under -X dev; breaks 48 of 48; list none refused; booking B1124 released
Run 3 (gated, 16:44:09 to 16:58:42 -0700): python3 -I -B -X dev -X tracemalloc=5 -W always::ResourceWarning on tests.test_refusals_env, _harness, _budget, _run and tests.test_env: Ran 212 tests in 632.300s, OK (skipped=1), ResourceWarning lines 0. breaks.py: 48 of 48. list: 477 removals, none refused. The helper files (tests/tr5_*) were removed from the worktree after; copies in scratch TR3/tr5-tree-helpers.
Measured: scratch TR3/tr5-r3.console.txt.
Believed: nothing beyond the measured.
For: the report.

## 2026-12-10 18:14:33 -0700 | TR6 starts: seam-5 c3bd7db merged (bfbc3b8, clean); fixture moved under the gates; list none refused at 536; runs A-C queued behind the bookings count
Merged seam-5 at c3bd7db into tests-refusals-4: merge commit bfbc3b8, no conflict. On the merged tree list (desktop, 0.5 s) gave "484 removals, 462 distinct texts, 53 central, 0 not refusals; refused: 4", manual not applying 22. A survey subagent (opus) wrote scratch TR3/tr6-survey.py: 20 re-quoted, 2 gone, 54 new, the stale NOT_REFUSALS entry dropped; applied by apply6.py; list then "536 removals, 536 distinct texts, 56 central, 0 not refusals; none refused", manual not applying 0. Commits 0fdb7b6 (fixture, env test, list, breaks) and 851f436 (README, names-for map). The harness Run and TheList classes passed on the desktop (33 tests, 2.296 s). Booking B1159 (OpenPHY/TR6, 18:30-21:15); 12 OpenPHY bookings on aibox were live at 18:14, so the chain waits for fewer.
Measured: scratch TR3/tr6-list0.txt, tr6-list1.txt.
Believed: the survey's test names exist (chk_names.py: none missing but one inside a comment that says it is gone).
For: the report.

## 2026-12-10 18:24:15 -0700 | TR6 run A at 851f436: list none refused; harness 56 OK twice, same names; breaks 57 of 57; test_env 19 OK (skipped=1); the refusal-tests step did not run (my argv error)
Run A (aibox, gated, started 18:17:30, ended 18:23:07 -0700; it started 13 minutes before booking B1159 begins, the bookings count having fallen under 12 at 18:17:27): list "536 removals, 536 distinct texts, 56 central, 0 not refusals; none refused"; tests.test_refusals_harness "Ran 56 tests in 21.470s OK" and "21.049s OK", names 56 and 56, the same; breaks.py: unbroken harness 56 OK, OTHER's 6 tests OK, "57 of 57 breaks caught" (B37, B38 and F1-F7 among them, each by failures); tests.test_env "Ran 19 tests in 6.981s OK (skipped=1)". The refusal tests step exited 2 at once: unittest.main given -v before discover ("unrecognized arguments: -s tests -t . -p"); they run inside run B (the whole of tests/), and the step is mended in tests/tr6_run.sh for a run of its own.
Measured: scratch TR3/tr6-A.console.txt; build/tr6/ in the worktree.
Believed: nothing beyond the measured.
For: the report.

## 2026-12-10 19:08:32 -0700 | TR6 run B at 851f436: the whole of tests/ 765 run, 1 failure (mine), 2 skips; mended at 4543a83 and b8c6161
Run B (aibox, gated, 18:23:45 to 19:05:52 -0700): python3 -I -B -m unittest discover -s tests -t . -v: "Ran 765 tests in 2519.707s", "FAILED (failures=1, skipped=2)". The failure: tests.test_refusals_run.Refusals.test_a_pycache_beside_a_source_and_one_beside_none_are_gone_after_a_gate_has_been_run, line 928 assertIn("gate M passes"): the run said "registry: parcel M's gate has changed": the test planted model/gate/stubs/__pycache__/s.pyo under M's gate, --hash (gates/run:1474-1479, no clearing) took it into the hash, and the run's first clearing removed it. Skips: test_env OneCall (starts a real container) and test_p0a Seams (parcel A's profile not written). Mended: the no-source pycache planted at model/no_source/ (4543a83), the plants asserted before the run and breaks F8, F9 (b8c6161).
Measured: scratch TR3/tr6-B.console.txt; build/tr6/whole.txt.
Believed: nothing beyond the measured.
For: the report; the whole of tests/ again on the final commit (run D).

## 2026-12-10 19:58:12 -0700 | TR6 run C at 851f436: gates/run --names-for on 79 entries: 68 caught, 10 survived, 1 timeout
Run C (aibox, gated, 19:07:30 to 19:57:47 -0700; tree sha256 f9336a64...): unbroken twice CLEAN (46 tests 260.818 s, 272.899 s; harness 56 twice). TOTAL CAUGHT 68, SURVIVED 10, TIMEOUT 1 of 79. Survived: H75 (its only catcher, a CENTRAL test of tests.test_refusals_run, was not in its map: "CENTRAL not in this run"), H142, H148, H163, H174, H189, H194, H216, H222 (last round's open entries, on the tests of today's test_run.py that might catch them), H274 (hashes_at_the_end's clearing, no test found in the survey). TIMEOUT: H267 (not_plain: a FIFO is named), 1799 s: the run hangs opening the FIFO, as OC5's own break did. Of last round's 17 open entries, 9 are now caught: H152, H153 (P.test_names_a_file_takes_each_form), H155, H158, H160, H161 (P.test_path_in_tree_names_each_reason), H166 (T.test_a_controls_name_is_not_blank_and_not_another_controls), H173 (T.test_a_controls_kept_run_is_judged_by_its_last_line_and_must_be_a_file_under_its_gate), H186 (T.test_the_last_count_unittest_prints_is_the_one_read).
Measured: scratch TR3/tr6-C.console.txt; build/tr6/names-for.txt.
Believed: nothing beyond the measured.
For: the report (C, D).

## 2026-12-10 20:41:41 -0700 | TR6 run D at b8c6161: the whole of tests/ OK, 765 run, 2 skips; breaks 59 of 59; list none refused; booking B1159 released
Run D (aibox, gated, 19:58:45 to 20:41:31 -0700): list "536 removals, 536 distinct texts, 56 central, 0 not refusals; none refused"; breaks.py "59 of 59 breaks caught" (unbroken harness 56 OK, OTHER's 7 tests OK); python3 -I -B -m unittest discover -s tests -t . -v: "Ran 765 tests in 2298.373s", "OK (skipped=2)": test_env OneCall (starts a real container) and test_p0a Seams (parcel A's profile not written yet).
Measured: scratch TR3/tr6-D.console.txt; build/tr6/whole-d.txt.
Believed: nothing beyond the measured.
For: the report.

## 2026-12-11 01:55:16 -0700 | TR7: seam-5 at 97a6c3e merged (fast-forward); runs A and B on aibox; commits 7229e25 and b993739
`git merge seam-5` in the TR3 worktree fast-forwarded tests-refusals-4 from b8c6161 to 97a6c3e. On the merged tree list (desktop, 0.513 s) gave "555 removals, 545 distinct texts, 56 central, 0 not refusals; none refused" and manual not applying 10. Run A (aibox, gated, booking B1264, 01:15:20 to 01:28:01 -0700; the booking was released only at 01:41, my slip): list the same; the harness step did not run (`-m unittest` under -I does not find tests/: "ERROR: tests (unittest.loader._FailedTest.tests)"); refusal modules "Ran 295 tests in 750.376s", "FAILED (failures=4)": TheList (the 10 not applying), test_refusals_env's usage test (env/run's usage now holds the word "before"), the registry-entry test (the sixth round's new words), the environment-asked-once test (its mark asked.txt in the tree, now a FAIL of the comparison after each step); temporary directory 1 entry before, 89 after (18 openphy-env-refusals*, 11 openphy-spice*, 59 tmp*). Run B (uncommitted work tree, booking B1269, 01:41:20 to 01:53:47): list "630 removals, 630 distinct texts, 56 central, 0 not refusals; none refused", manual not applying 0; harness "Ran 60 tests", 1 failure (my new head-entry test: the made-up removals' signature took their place in the list); refusal modules "Ran 311 tests in 707.616s", "FAILED (failures=2)" (that test and my empty-kept-run test, which wrongly asserted the gate was not run); temporary directory 1 entry before and 1 after; breaks.py stopped at its unbroken run (exit 4). Both mended in 7229e25.
Measured: scratch TR3/tr7-A.console.txt and tr7-B.console.txt; build/tr7/refusal-tests.txt and refusal-tests-b.txt.
Believed: the tmp* directories of run A came from test_refusals_profile.py's bare mkdtemp calls (run B shows none left).
For: the report.

## 2026-12-11 02:47:30 -0700 | TR7 run F on 7229e25 + b993739 (README only): list none refused; harness 60 OK twice, same names; breaks 69 of 70 (F8 void); the whole of tests/ 811 run, OK (skipped=2)
Run F (aibox, gated, booking B1276, 01:55:01 to 02:44:55 -0700, load 8.87 to 11.75): list "632 removals, 632 distinct texts, 56 central, 0 not refusals; none refused", manual not applying 0; tests.test_refusals_harness "Ran 60 tests in 23.706s OK" and "25.355s OK", names 60 and 60, the same; breaks.py "69 of 70 breaks caught by the tests named for them": MISSED F8 (the pycache planted under the gate: since the test takes the hashes before it plants, the plant changes nothing; taken out in ba7e655); python3 -I -B -m unittest discover -s tests -t . -v "Ran 811 tests in 2533.091s", "OK (skipped=2)" (test_env OneCall's real container, test_p0a Seams); temporary directory 24 entries before the whole run (22 openphy-mut-*, left by breaks.py's broken copies, 1 pycache, 1 runtime) and 45 after (3 sb-check-*, 18 tmp*, from the other modules of tests/; run B had shown the refusal modules leave none). Booking released 02:45.
Measured: scratch TR3/tr7-F.console.txt; build/tr7/whole-f.txt, breaks-f.txt, tmp-before.txt, tmp-after.txt.
Believed: the 21 entries the whole run left are other writers' tests'.
For: the report.

## 2026-12-11 03:12:30 -0700 | TR7 run N on ba7e655: breaks 69 of 69; --names-for on 57 removals: 57 of 57 caught; commits a7dc045 (comment and README), 15757c6 (the lead's map, not run)
Run N (aibox, gated, booking B1295, 02:45:40 to 03:09:36 -0700, load 10.74 to 7.54): breaks.py "69 of 69 breaks caught by the tests named for them" (unbroken harness "Ran 60 tests in 5.152s; OK", OTHER's 10 tests OK; B39-B46 and F3, F10, F11, F12 each CAUGHT with failures); mutate.py run --workers 1 --with-gates-run --names-for tests/fixtures/refusals/tr7-names-for.json: "TOTAL {'CAUGHT': 57} of 57 chosen", "57 of 57 caught"; the 57 removals took 732 s in all (0 to 263 s each); unbroken runs gates/run 104 s and 108 s, env/run 40 s and 39 s. Booking released 03:09. a7dc045 changes a comment of tests/test_refusals_run.py and README item 20 after run F; 15757c6 adds tests/fixtures/refusals/tr7-plan-names-for.json (112 removals, checked by names_for_map on the desktop, not run).
Measured: scratch TR3/tr7-N.console.txt; build/tr7/breaks-n.txt, names-for.txt.
Believed: nothing beyond the measured.
For: the report.

## 2026-12-11 06:10:30 -0700 | TR8: merged seam-5 at a0c5959; list re-quoted for OC7 and the simulator path, env/inside.py the eighth file; runs A, C, F; commits a0ad9be, f5e0f52
Before the first run, tests/tr7_run.sh (untracked) was moved to the scratch directory, and the run script kept there (tr8_run.sh, passed as `sh -c "$(cat ...)"`), so no untracked file stood in the tree; what the one command says of one was not seen. Run A (aibox, gated, booking B1326, 04:41:20 to 04:54:07 -0700, on a0c5959 with no change of mine): list "645 removals, 638 distinct texts, 56 central, 0 not refusals; none refused", manual not applying 7 (main's closing, path_in_tree's missing path, clear_bytecode's top .git, four tree_files git entries); harness 60, 1 failure (the list-as-it-stands test, for those 7); refusal modules 311, the same 1 failure; temporary directory 1 to 1. A survey subagent (tr8-survey.py, tr8-chk.py "problems: 0") gave 3 re-quoted, 4 gone, 111 new (gates/run 12, env/run 15, sim/spice.py 47, env/inside.py 37; 13 none found). Run C (booking B1334, 05:01:01 to 05:24:31, on a0ad9be): list "755 removals, 755 distinct texts, 56 central, 0 not refusals; none refused", manual not applying 0; harness 61 OK; mutate.py run --names-for tr7-plan-names-for.json exit 2 "... which is no removal's name; nothing was started"; refusal modules 313 OK (825.675 s), temporary directory 1 to 1; breaks "75 of 75"; --names-for tr8-names-for.json "101 of 101 caught". Run F (booking B1347, 05:25:00 to 06:09:46, on f5e0f52): list as C; harness 61 OK twice, names the same; --names-for (103) "103 of 103 caught"; the whole of tests/ "Ran 880 tests in 2477.960s", "FAILED (failures=1, skipped=2)": tests.test_run.SomeGatesAndManyAtOnce.test_a_compiled_file_written_again_and_again_during_a_run_is_never_read, the command printing "FAIL  gates: compiled files could not be cleared: .../tests/__pycache__: Is a directory" (load 31.43 at the step's start); temporary directory 2 to 23 entries. One slip: an empty Python here-document was started by mistake (it read nothing and ended).
Measured: scratch TR3/tr8-A.console.txt, tr8-C.console.txt, tr8-F.console.txt; build/tr8/*.txt; tr8-printed.txt, tr8-lines.txt, tr8-reports.txt, tr8-left.txt, tr8-figures.txt.
Believed: the one failure is a race of the one command's clearing with the test's forger under load, not a fault of the refusal tests; the 21 temporary entries are other modules' (the refusal modules left none in run C).
For: the report.

## 2026-12-11 09:52:00 -0700 | TR9: seam 4c643c0 (OC8) then 99b3106 (SP1e) merged; list re-quoted twice; runs A, B, F, G, G2, W; final commit f90ca20
Run A (aibox, B1377, 07:02:30 to 07:13:31 -0700, on 4c643c0 untouched): list "760 removals, 759 distinct texts ... none refused", manual not applying 1 (read_json's regular-file read); harness 61, 1 failure (the list test); refusal modules 313, the same 1 failure; survey of OC8's added lines 58 (printed-a.txt); my starts of Python 33 lines. Run B (B1380, 07:17:30 to 07:36:35, on 87bdbdf): list "771 removals, 771 distinct texts", 0 not applying; harness 61 OK; refusal modules 313 OK (612.247 s); breaks "74 of 75" (F13 NOT APPLIED: OC8 moved the shape's raise into read_rule); --names-for "119 of 120 caught" (H388 SURVIVED). Run F (B1385, 07:38:45 to 08:25:53, on 52b6051): list 772, 0 not applying; figures 85 (over the ranges given); maps 120 and 176 checked; harness 61 OK; breaks "75 of 75"; --names-for "120 of 120 caught"; the whole of tests/ "Ran 888 tests in 2283.349s", "OK (skipped=2)" at load 7.48, the TR8 run F test passing. Then the seam moved: merged 99b3106 (336a9df), 16 entries NOT APPLIED; a survey subagent (tr9e-survey.py, tr9e-chk.py "problems: 0") gave 16 re-quoted, 0 gone, 65 new; 334 '# L<n>' brought up to date by tr9-relines.py; e3aeedd. Run G (B1402, 08:40:00 to 08:52:53, on e3aeedd): my eight-files test failed (env/inside.py's automatic ids moved), so breaks and names-for stopped NOT CLEAN; mended in cddd61b. Run G2 (B1407, 08:53:41 to 09:16:34, on cddd61b): list "840 removals, 840 distinct texts ... none refused", 0; harness 61 OK; refusal modules 313 OK (612.667 s), temporary directory 1 to 1; breaks "75 of 75" (temporary directory 1 to 23 after breaks); --names-for "187 of 188 caught" (H544 probe_faults' SyntaxError SURVIVED; marked none found, out of the maps in bf7661a). Run W (B1411, 09:17:20 to 09:51:17, on bf7661a): list 840; the whole of tests/ "Ran 909 tests in 2030.599s", "OK (skipped=2)", load 3.32 at its start; temporary directory 1 to 22. f90ca20 moves README items only.
Measured: scratch TR3/tr9-A/B/F/G/G2/W.console.txt; build/tr9/*.txt.
Believed: the 21 temporary entries of run W are other modules' (the refusal modules left none in G2); breaks.py's 22 are from broken harness runs.
For: the report.
