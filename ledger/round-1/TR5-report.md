Saved by the lead from TR5's last message of 2026-12-10 (saved within minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the agent's own transcript. TR5 is the writer
of the refusal tests' fifth round, on the worktree TR3. Unverified: no verifier has read it.
# TR5 report: the refusal harness, fifth round

Branch `tests-refusals-4` in `C:\Users\logan\source\repos\OpenPHY-parcels\TR3`, fast-forwarded to seam-5 at 32801e8 and nothing else merged. There are three commits: **13ad0c1** (the work), **096eb7d** (the head's `list` line now carries `-B`) and **10e1f10** (breaks.py's head says `-I -B` and what an "assert" break needs). Nothing was pushed. All runs used aibox, in the pinned image, through the start gate under the name TR5, one process at a time. They were booked as B1124 (OpenPHY/TR5), which was released at 16:58:57. Ledger entries are appended to `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\TR3.md`.

## Runs (all times from `date`, -0700)
| Run | Start to end | What and last lines |
|---|---|---|
| 1 (13ad0c1) | 15:07:30 to 15:21:02 | `list`: "477 removals, 477 distinct texts, 56 central, 1 not refusals; none refused", manual not applying: 0. Harness tests: "Ran 55 tests in 14.540s OK" and "13.783s OK", the same 55 names both times. breaks.py: "48 of 48 breaks caught". Refusal tests: 290 run, 14 failures, all from my own error: two untracked helper files had CRLF line endings ("line endings: tests/tr5-names-for.json has CRLF"). I converted them to LF and ran the tests again in 2a. |
| 2a (096eb7d) | 15:21:49 to 15:34:28 | `list` none refused. Harness "Ran 55 tests in 17.652s OK". tests/test_refusals_*.py: "Ran 290 tests in 616.936s OK" |
| 2b | 15:34:28 to 15:52:23 | gates/run with `--names-for`: 102 removals (the 11 re-quoted and 91 of the new). Unbroken tree clean twice. "TOTAL {'CAUGHT': 101, 'SURVIVED': 1} of 102 chosen". |
| 2c | 15:52:23 to 15:53:15 | AE113 (env/run) and AS43 (spice), `--tests all`: "2 of 2 caught" |
| 2d | 15:53:15 to 15:56:16 | AX42 (extractors) and AN66 (pad), `--tests all`: "2 of 2 caught" |
| 2e | 15:57:34, stopped 16:23:18 | The 18 new entries with no test found, each run on tests.test_refusals_run whole. It would have needed about 20 × 600 s ≈ 3.4 h, so I stopped it by its recorded PID (env/run 69872; its ssh 69208 ended with it). No result; it goes to the lead. |
| 2f | 16:25:00 to 16:43:52 | spec/budget.py `--tests new`: "64 of 64 caught". AB450 `--tests all`: "1 of 1 caught" (17.564 s) |
| 3 (10e1f10) | 16:44:09 to 16:58:42 | The refusal tests and tests/test_env.py under `-X dev -W always::ResourceWarning`: "Ran 212 tests in 632.300s OK (skipped=1)", with 0 ResourceWarning lines. breaks.py 48 of 48. `list` none refused. Compiled files left in the tree after run 1: 0. |

Records are in the worktree under `build/tr5/`. The console logs and the helper scripts are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\TR3\` (`tr5-r1.console.txt`, `tr5-r2-*.console.txt`, `tr5-r3.console.txt` and the folder `tr5-tree-helpers\`).

## Limits first
These are my own items; README means `tests/fixtures/refusals/README.md` at 10e1f10.
1. Only the seven files are searched, and inside them only the forms found from the syntax tree plus MANUAL. Stated at README:17 and mutate.py:1-2 and :24-33.
2. A removal that changes nothing is SURVIVED. The known ones are left out through NOT_REFUSALS. Stated at README:20 and mutate.py:34-36 and :900.
3. Only the removal's own file's test modules run. A CENTRAL test in a module that does not run is named "CENTRAL not in this run". Stated at README:25 and mutate.py:56-58.
4. LIMITED and part runs show nothing beyond the tests they name. Stated at README:29 and mutate.py:921-930.
5. Any failing test counts as the catch. Stated at README:31.
6. A hang is TIMEOUT, and a test that kills the runner ends the run early. Stated at README:33 and mutate.py:65-66.
7. Flaky results show only if they fail once. Stated at README:36.
8. A skip is never a catch. Stated at README:39 and mutate.py:63-64.
9. The tree hash leaves the data files out, and the image line rests on the environment variable. Stated at README:41 and :44.
10. A by-hand removal is tied to its quoted text. Stated at README:46.
11. A worker's copy is reused, and what the copy leaves out is listed. Stated at README:48 and mutate.py:48-52.
12. Which children carry `-I -B`. Stated at README:52.
13. One removal at a time, so a check held twice is not shown. Stated at README:57.
14. Nothing holds breaks.py itself. Stated at README:59.

WTR4's table, item by item:
- L1: stated (as above).
- L2: stated.
- L3, a raise in a match case: mended. mutate.py:1086 now walks `case` bodies, a harness test covers it, and break B33 holds it. None of the seven files uses `match` today.
- L4: stated at README:57.
- L5: stated at README:31.
- L6: mended by the "CENTRAL not in this run" note (test and B36) and stated at README:25.
- L7: mended. LIMITED's tests run on the unbroken tree in every mode and must pass (mutate.py:1589); there is a test and break B35.
- L8, the skip: stated at README:39.
- L9: stated at mutate.py:43-44.
- L10 and L12, the reused copy and what it leaves out: stated at README:48 and in the head at mutate.py:48-52.
- L11: stated at README:36.
- L13: stated at README:41-44.
- L14 and L17, a hang and a test that kills the runner: stated at README:33.
- L15, a removal that changes nothing observable: NOT_REFUSALS plus README:20. AR510 is in NOT_REFUSALS. The three remove_quietly `return 1` are no longer listed because of the EXIT_CODE_FUNCTIONS rule (mutate.py:99). H68-type second copies go under NOT_LISTED.
- L16, the children's flags: section D, stated at README:52.
- L18: stated at README:31.
- L19: stated at mutate.py:14-18.

## A. The list
- **A1.** `list` ends "none refused" and "manual not applying: 0" (runs 1, 2a and 3). All 11 stale entries are re-quoted. None was removed, because no refusal had gone.
- **A2.** The by-hand survey of gates/run at 32801e8 found 120 places:
  - 11 re-quoted: condition 5, flag 2, clearing 1, other 3.
  - 109 new: condition 53, filter 16, regex 4, figure 4, flag 4, clearing 3, continue 5, other 20.
  - Already listed and still applying: 56 of MANUAL's 67 gates/run entries. None of the 109 duplicates an existing removal; that was checked, and `list` refuses "same text".
  - gates/run now has 287 removals counted in a run (112 automatic plus 176 by hand, less AR510), out of 477 listed in all.
- **A3.** Non-refusals are handled two ways:
  - A rule: `return N` counts only inside an exit-code function (EXIT_CODE_FUNCTIONS, mutate.py:99), held by a harness test and break B32.
  - The NOT_REFUSALS table (AR510): `list` prints it with its count, and a run leaves it out, so a run can read "N of N". This is held by tests and breaks B30 and B31.
- **A4.** Run 2b gives 101 of 102 caught. The one survivor (H228) is under "For the one command's next round" below.

## B. The harness
- `run` now refuses a LIMITED name of no removal, as `list` does, through one check (mutate.py:1179). A test exercises this and break K4 holds it.
- LIMITED's tests are run on the unbroken tree in every mode.
- New test (harness:302): the names change in the second group only, and the run must exit 4.
- WTR4's 12 breaks are K1-K12 in breaks.py, plus B30-B36 for what this round added. All are marked "assert", meaning each test named for them must fail an assertion; an error does not count. 48 of 48 were caught, twice.
  - K1: harness:321 asserts what was run, even if the run raised.
  - K8: harness:407 holds the value "date: 2026-01-02T03:04:05Z (UTC)" using a fake clock whose local time differs.
- Text fixes:
  - the CENTRAL comment;
  - the head's usage lines now show `-I -B` and `--names-for` (mutate.py:4-6);
  - the reused copy is described (mutate.py:48-52);
  - what LIMITED saves: before, the removal ran to the 1800 s timeout; now it takes a few seconds (mutate.py:921-930).

## C. The budget
New tests in tests/test_refusals_budget.py:
- **Floor at 1.5 TOL** (:82). It sits between the line (TOL) and the line widened ×2 (2 TOL). The existing floor test at 5 TOL (:78) sits between TOL and 10 TOL.
- **Ceiling met at 0.5 TOL** (:99) and **refused at 1.5 TOL** (:106). The refused value sits between TOL and the ×10 widening.
- **_positive** (:131-139): "50", an infinite random range, and an infinite limit.
- **The pad's loss** in the own-link report, checked by value (:145).

New by-hand entries:
- H247 to H249: the floor widened ×2, and a ceiling widened both ways.
- H250 to H252: `_positive` (spec/budget.py:461): not a number, bool, inf. NaN's `v != v` is a second copy of `not v > 0`; it is stated in NOT_LISTED.
- H253 and H254: the key set's bounds (:472).

Run 2f caught all 64 budget removals, H247 to H254 included.

## D. Children's flags
- My files: every child carries `-I -B`.
- tests/test_env.py lines 247, 293, 311, 334, 381 and 387 now carry the flags.
- Not mine and not changed:
  - test_env.py:219 and :226 (the Docker and ssh stand-ins have `-I` but no `-B`).
  - tests/test_run.py:81, 520, 673, 762, 1344 and 1503. Line 81 is the gates/run child that tests/test_refusals_run.py drives.
  - tests/breaks_gate_m.py:661.
  - tests/test_gate_m.py: none missing; checked with Python, not grep.

## E. Extra items
- H80 is now in LIMITED.
- **The lead's ResourceWarning.**
  - The unclosed pipe reader is env/run's `proc.stdout`, opened at env/run:231-232 and never closed. My test now records each Popen and closes its pipes (test_refusals_env.py:67-87).
  - The warning lands in the captured text because tests/test_gate_m.py:2248 (`main_with`) runs `check.main` in-process. That calls `hear_warnings()` (model/gate/check.py:59), which replaces `warnings.showwarning` with a printer to sys.stdout and never puts it back.
  - How I showed it: in run 1, a script installed gate M's printer and then ran the test as it was at d03817f, forcing a collection afterwards. It failed at the old line 110 with the same "warning: ResourceWarning: unclosed file <_io.BufferedReader name=6>". The mended test passes. Run 3 then gave 0 ResourceWarnings across the refusal tests and test_env.py under `-X dev`.
  - Other tests that capture text the same way:
    - test_refusals_env's `called()` tests and test_refusals_run.py:906-916 capture stdout.
    - So do the harness's `run_it` and `cmd_list` captures, and harness:158.
    - All would show such a line if a collection ran inside them.
    - None leaves anything open now (run 3).
- **Estimate of the whole `--tests all` removal run, one worker.** Each figure is measured time per removal multiplied by the number of removals:

| File | Removals | Seconds each | Total |
|---|---|---|---|
| gates/run | 287 | 363 (measured in TR4 on 8e9e7ba, not re-measured) | 104,181 s |
| budget | 64 | 17.6 | 1,126 s |
| pad | 21 | 15.7 | 330 s |
| env/run | 17 | 6.4 | 109 s |
| profile and extractors | 78 | 0.47 | 37 s |
| spice | 9 | about 0 | 0 |

  - Unbroken runs, two per group: about 810 s.
  - Copying and starting each run: about 2.6 s each (from run 2d's wall time), so about 1,240 s.
  - **Total about 107,800 s, about 30 h.** Removals of LIMITED entries save about 700 s of that.
  - Last round's "166 × 365" (16.8 h) was for 166 gates/run removals; there are now 287.
  - "--tests all" runs only the file's mapped modules, not all of tests/.

## F. Runs
All runs are listed in the table above. The whole removal run was not made.

## For the one command's next round
- **H228**, control_set's `continue` after "not a file inside the tree" (gates/run:1023-1027), survives. Its test (tests/test_run.py:1954-1970) checks with `assertNotIn("outside the tree, and run")`, but the command never passes a control's output on, so that check cannot fail. To hold the refusal, a test would have to give the outside script a mark it leaves on disk, and assert the mark is absent.
- **The 18 new entries with no test found** were not run (run 2e, about 3.4 h, goes to the lead):
  - H142 the alternative divider;
  - H148 the standings;
  - H152 and H153: names_a_file's '/' and backslash;
  - H155, H158, H160, H161, H163 and H165: path_in_tree's empty path, drive letter, '.' part, empty part, link, and real place outside;
  - H167 the white-space name;
  - H174 and H175: the kept run not text, and the empty kept run;
  - H187 an OK before the count;
  - H190 behind_a_mark's shown line;
  - H195 run_gate_tests' `continue`;
  - H217 control_set's first STOPPED check, which shows only with more gates than jobs;
  - H223 unreadable pass lines.

  From reading, each needs a test giving that input. The survey's comments in mutate.py say which.
- **WTR4's three are now caught by name** (run 2b):
  - H193 by S.test_a_failure_to_clear_before_the_leads_tests_is_a_failure_and_they_are_not_run;
  - H196 by S.test_a_failure_to_clear_before_a_gates_own_tests_is_a_failure_and_they_are_not_run;
  - H229 `if done` (gates/run:1102) by two S tests.
- **Unreachable message:** check_controls's "must is %r" for a control with no must cannot be reached when another control has a string must. The `sorted()` on the musts line (gates/run:601) raises TypeError first.
- **env/run's owner:** on_host never closes `proc.stdout` (env/run:231-232).
- **Gate M / test_gate_m's writer:** test_gate_m.py:2248 leaves `warnings.showwarning` replaced for the rest of the process.

## For the budget's next round
- The docstring at spec/budget.py:20-30 is stale, as the brief says. It is not mine, so it is not mended.

## Unverified
- The 363 s per gates/run removal is TR4's figure, not re-measured this round.
- Run 2e has no result.
- After I stopped run 2e, I did not look at aibox to confirm the remote side ended. I am relying on env/run:61, which ends the command when its input ends.
- The NaN path in `_positive` has no removal of its own; it is treated as a second copy.

## For the lead only
I checked all four planted findings on my tree:
- **Finding 1** (H118 survives, "55 of 56"): not true of my tree. The test sits at `floor_at(5.0 * TOL)` (tests/test_refusals_budget.py:78), plus the new 1.5 TOL test at :84. Run 2f caught H118.
- **Finding 2** (names compared for the first group only): not true of my tree. `names_seen = []` is inside `for rel, mods in groups:` (mutate.py:1595-1596). What was real: no test changed names in the second group only. That test now exists (harness:302), and break K2 holds it.
- **Finding 5** (the head's exit code 3): not true of my tree. The head says 4 (mutate.py:74).
- **Finding 6** (the README's limit on which modules run): not true of my tree. It was item 3 and is now README:25. What was real: AP116 read MISSED under `--tests new` with no text saying why. That is mended by the "CENTRAL not in this run" note (mutate.py:56-58, harness:455, break B36).

The verifier's own finding, that `run` did not refuse a LIMITED name of no removal, is mended (mutate.py:1179; harness:371; K4).
