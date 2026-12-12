Saved by the lead from gate X's writer's last message of 2026-12-11 (its final notice; saved at the time
the ledger's entry for it gives), word for word. GX10 is the tenth round of gate X (the extraction
calibration's gate, calib/gate/, branch gate-X4, final commit 6c8e5a8 on the seam as it was at a0c5959),
answering verifier WX9's findings. A claim, not evidence: nothing in it has been run or read against the
files by the lead yet. Its proposed registry hashes are cut (marked) from any copy a verifier is given, and
so is its last section, "For the lead only", which answers the lead's question about four places of the
last verifier's copy. The report's "&lt;", "&gt;" and "&amp;" are as the message carried them.

# GX10 report: gate X, tenth round

Gate X is not verified. I merged seam-5 at a0c5959 first (merge commit bba89eb), and every run below stands on it. I caught 20 of the 20 breaks I ran, each by a test's own assertion. That covers all eleven of WX9's breaks that the suite had let through, plus the mended `f_numbers_whole_taken`. The rest of the list (202 breaks; 24 of them added or re-quoted this round and not run) is the lead's run. The kept runs were remade on d3d8c24, and their files committed in 6c8e5a8, which is the commit the proposed hash is of.

**Commits on `gate-X4`:**
- bba89eb: merge of seam-5 (a0c5959).
- 1e1472c: the code and tests for A to D.
- 0d061b9: descent looked at only below a process that made itself the reaper; three tests mended.
- d3d8c24: the reaper made only in `main` under `SELF_CHECK`; the README for round 10.
- 6c8e5a8: the ten kept runs and `controls/made.txt`.

Nothing is pushed. Only `calib/gate/` changed.

## Limits, written from the code first

- My own list was written at 05:31:38 (`date`), before the README was opened. It is in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\GX4\gx10_mylimits.txt`.
- I opened the README at 05:45:49.
- Each item below ends where it stands in the final README, with its first words.

| # | Limit (from code) | Where it ended |
|---|---|---|
| P1 | A process not below the gate, in neither the flow's group nor its session | stated at 711: "A process not below the gate, in neither the flow's group nor its session, is not seen" |
| P2 | Zombies are not counted | stated at 644 to 645: "and that is not a zombie" (the `group_members` sentence) |
| P3 | An unreadable `/proc` entry is passed over | stated at 716: "An entry of `/proc` that cannot be read" |
| P4 | A kill that fails, or a process of another user | stated at 714: "A kill that fails (a process of another user, one gone already) is passed over" |
| P5 | State D outlasts SIGKILL | stated at 708 to 709: "or a process in uninterruptible sleep (state D)" |
| P6 | A chain that outlasts `END_WAIT_S` runs on after the last line | stated at 708: "A process the gate can see and cannot end within `END_WAIT_S` outlives the gate" |
| P7 | A group or session id given again | stated (round 9's sentence, kept): "a group or session given the same id again would be ended as the flow's" |
| P8a | `END_WAIT_S` is typed in the code | stated at 448: "`END_WAIT_S`, 10 s, the time the gate waits" |
| P8b | The 0.05 s between rounds is typed in the code | stated at 449: "and the 0.05 s between its rounds of signals" |
| S1 | SIGKILL | stated at 688: "SIGKILL, which no process can catch, leaves every group running." |
| S2 | Other signals that end the gate by default | stated at 689: "A signal of any other kind that ends the gate by default" |
| S3 | SIGSTOP | stated at 692: "SIGSTOP (or SIGTSTP) sent to the gate by a flow stops it: no FAIL, no verdict line" |
| S4 | A signal after `GATE X: PASSED` is printed | stated at 695: "A signal that lands after `GATE X: PASSED` is printed" |
| S5 | SIGQUIT, ignored in the gate | stated at 690: "SIGQUIT, ignored in the gate under `env/run`, does nothing to the gate"; the flow's own is held at its default |
| S6 | A signal during the module load | stated at 698: "A signal that lands while the gate loads its modules" |
| S7 | Handler re-entry | stated at 700: "A second ending signal that lands while the handler runs" |
| S8 | SIGPIPE ignored | stated at 702: "SIGPIPE is ignored in the gate (Python's own setting)" |
| G1 | An interpreter named by full path | stated at 174: "An interpreter a started script names by a full path" |
| G2 | A library the loader finds | stated at 176: "A library the dynamic loader finds" |
| G3 | Files read by `HOME` | stated at 179: "A file a started program reads by `HOME` is not looked at" |
| G4 | No hash of, or second look at, the found file | stated at 183: "The found program's file is not hashed, nor looked at again" |
| G5 | `sys.executable` | held: `path_faults`, with the FAIL by name; test `Programs10.test_the_interpreter` |
| G6 | `tie.py`'s ngspice | stated at 157 onward: "What gate X rests on in the seam ..." ("what `tie.py`'s `ngspice` is: `tie.py` starts it through `sim/spice.py`") |
| G7 | Under root | stated at 185: "Under root every place is writable" |
| N1 | The plate is exact; an exponent is refused | stated at 56 to 57: "and the comparison is exact (round 10; WX9, finding 6)" |
| N2 to N4 | Ranges, pivot, whole keys | stated (round 9's sentences, kept) |
| H1 | What "caught" means | stated at 928 onward: "Which test failed, and whether it is the test written for that break, is not judged" |
| H2 | A break that does not compile | stated at 924: "the harness compiles the broken file" |

**Units of the walks, and what does the same harm without being the unit:**
- **PATH walk.** The unit is an entry of `PATH`. Not that unit: an interpreter named by full path, a library, a `HOME` file. Each is item G1 to G3 above.
- **Process walk.** The unit is an entry of `/proc`. Not that unit: a process not below the gate (P1), and a thread (ended with its process).
- **Signal list.** The unit is SIGTERM, SIGHUP or SIGINT. Not that unit: S1 to S8.
- **Break list.** The unit is one quoted text in one file. Not that unit: a fault no break names, and a test that passes for the wrong reason. Both stay unstated in the README.

## A. The programs the gate starts, and what they start

1. **The seam is merged.** The README now has its own paragraph, "What gate X rests on in the seam, and what it holds itself" (line 157):
   - `env/run` pins `PATH` and `PYTHONPATH`.
   - `env/inside.py check` gave "ENVIRONMENT: as pinned" in run 1.
   - The gate does not rest on either of these for its own starts.
   - It does rest on the seam for the Python search path, including the relative `.pth` name, and for the tie's ngspice.
2. **New order in `run`:**
   - `protect()` comes first.
   - Then `path_faults()`: every entry of `PATH`; an empty or relative entry is refused, and so is one that can be written or made, as written or as resolved. `sys.executable` is checked here too.
   - Then `find_programs()`, which now also fails by name when FasterCap is not found.
   - Only then come the probes.
   - `can_write` counts ownership as well as the access check.
   - Units, and what is not the unit, are as listed above.
3. **WX9's plant, shown again on the merged tree:** run 1, `plant_*.txt`.
   - Under env/run's `PATH` the planted directory is not on `PATH`: no FAIL, and no mark file.
   - With `/headless/.local/bin` first: `FAIL gate PATH entry /headless/.local/bin can be written or made by this user (the entry itself) ...`, then `GATE X: NOT PASSED` as the last line, no version line, no mark.
   - With a link to it first: the same.
   - Tests: `Programs10.test_a_planted_bash_is_never_started`, with both `PATH` shapes. It checks that the closed line comes before the FAIL, that there are no marks, and that the last line is `NOT PASSED`.
4. **Tests that call `find_programs` (A.4):**
   - `Programs10.test_find_programs_with_a_link_in_a_place_this_user_can_write` (break `wx9_found_not_resolved`, caught).
   - `test_fastercap_not_found_is_a_fail_by_name` (break `a10_fastercap_absent_taken`; not run).
   - `test_the_root_is_looked_at` (break `a10_root_not_looked_at`; not run).
   - `test_owned_counts_and_writable_counts` (breaks `wx9_only_own_files_count`, caught; `a10_owner_not_counted`, not run).
   - `test_the_interpreter` (break `a10_interpreter_unchecked`; not run).
   - `test_the_probes_start_only_what_was_found` (break `wx9_versions_fall_back_to_name`, caught).
   - Breaks caught in run 3 from the new order: `a10_entries_not_looked_at`, `a10_probes_before_the_check`, `a10_check_before_closing`.
   - L38 and L40 (no second look at, or hash of, the found file) are stated at line 183.

## B. Signals and what a flow leaves

1. Each point of B.1 is stated as its own list item (S1 to S8 and P5 to P8 above). SIGQUIT is also held for the flow: `unblock_ending_signals` sets the three ending signals and SIGQUIT to their defaults.
   - Test: `Signals10.test_the_flow_starts_with_its_own_signals`.
   - Breaks: `wx9_flow_keeps_the_mask` (caught), `b10_quit_left_ignored` (not run).
2. **The subreaper holds in the image.**
   - `become_subreaper` (prctl 36) is called in `main` under `SELF_CHECK`.
   - `group_members` now also counts by descent below the gate.
   - The header says `the gate's own process is the reaper of what its flows leave ...`.
   - `end_groups` also ends what is below the gate in no flow's group, which now includes FasterCap during a signal (WX9 L29).
   - Test: `Members10.test_a_process_that_left_the_session_is_found_below_the_gate`. A setsid child starts a grandchild and ends; the grandchild is named and ended. It passed in the image (run 3's baseline and run 5).
   - Breaks `b10_not_a_subreaper` and `b10_descent_not_looked_at` were caught.
   - The limit shrinks to line 711.
3. **The B.3 breaks were all caught:** `wx9_kill_pid_by_sigterm`, `wx9_flow_keeps_the_mask`, `wx9_window_open`, `wx9_signal_ends_last_group_only`, `wx9_versions_fall_back_to_name`, `wx9_only_own_files_count`.
   - The `pthread_sigmask` lines and `unblock_ending_signals` now have breaks too: `b10_gate_keeps_the_mask` and `b10_flow_unblock_dropped`. Neither was run.

## C. Numbers

1. The plate figure is now compared exactly, as decimal text (`text_of`, `decimal`), with no float slack.
   - Cases are in `StrictBounds.test_the_plate_at_each_bound`.
   - WX9's pair, `60.1000000000` against 60.10000000005, is taken.
   - Break `c10_hand_by_float` was caught.
   - The three `f9_slack_*` breaks were re-quoted onto the new line and were not run.
2. Breaks `wx9_first_digit_only` (test `Numbers10.test_a_digit_after_the_first_below_a_floats_range`) and `wx9_exponent_whole_taken` (test `Numbers10.test_a_whole_number_key_written_with_an_exponent`) were both caught.

## D. The harness

1. `f_numbers_whole_taken` is mended: its replacement keeps the line's comment as a comment. It was caught by four tests in run 3.
   - The harness now compiles the broken file before it counts anything: `NOT RUN: ... does not compile`, counted apart.
   - Break `d10_harness_no_compile_check` was caught.
   - Over all 202 breaks: none has a text that is not in its file exactly once, and every broken file compiles. This was checked by `gx10_checkbreaks.py` before run 2, on the desktop before the window.
2. A FAIL whose traceback's last frame is outside `calib/gate/tests/` is not a catch, and neither is a FAIL of a test that was not in the baseline. The README at 928 says what "caught" means.
   - Breaks `wx9_harness_new_failure_counts` and `d10_harness_code_failure_counts` were caught.
   - `d10_harness_frame_anywhere` was not run.
3. **The command for the lead's whole run:** from a copy at 6c8e5a8, `export OPENPHY_NO_DOCKER=1; sh .../startgate.sh <NAME> && OPENPHY_ENV_HOST=aibox python -I -B env/run -- python3 -I -B calib/gate/tests/breaks.py`.
   - It runs 202 breaks with one process, at about 120 to 175 s each at load 6 to 12 (run 3 took 3501 s for 20 breaks plus the baseline), so about 8 to 10 hours.
   - My part runs: run 3 took 58.5 min (load 6.2 to 8.2), and run 4 took 27 min (load 5.2 to 22.8).

## WX9's L rows, where each stands now

| Row | Where it stands |
|---|---|
| L1 to L3 | held by descent and the reaper; the rest is stated at 711 |
| L7 | stated at 708 |
| L9 | stated at 449 |
| L10 | stated at 708 to 709 |
| L13 | stated at 716 |
| L14, L15 | stated at 714 |
| L17 | stated at 692 |
| L21 | stated at 702 |
| L22, L23 | stated at 698 |
| L24 | stated at 700 |
| L25 | stated at 695 |
| L27 | held, plus 690 |
| L29 | held (`end_groups` below the gate) |
| L30 | held |
| L31, L32 | held: `find_programs` is tested with a link |
| L33 | stated at 185 |
| L35 | held (every `PATH` entry), plus 174 to 181 |
| L36 | held (FAIL by name) |
| L38, L40 | stated at 183 |
| L45 | held (exact comparison) |
| L48 | stated at 928 |

## The case lists against the code's own lists

| Test | The code's list | The cases, member by member |
|---|---|---|
| `Members10.test_by_descent` | not Z; not the process below itself; group or session equal; descent to below | 201 counted (descent); 202 counted (grandchild); 203 Z not; 204 not; 205 counted for 100 only; 206 and 207 (a cycle) not; 50 (the gate) never; ids -1, 100 and 50 each |
| `Members10.test_kill_group_never_below_or_zero` | `pgid <= 0` returns | -1, 0 and -5 not sent; 7 sent with 9 |
| `Programs10.test_every_entry_of_path` | empty; relative; writable or makeable as written; as resolved; otherwise none | the user's own dir; an absent dir under it; a link in it to `/usr/bin`; `""`; `"bin"`; `/usr/bin` gives none |
| `test_the_root_is_looked_at` | the loop checks before stepping up, `/` last | only `/` writable gives `/`; nothing writable gives None; path `/` itself gives `/` |
| `test_owned_counts_and_writable_counts` | access OR owner | owned at mode 555; root's but writable by all |
| `StrictBounds` plate | difference no more than 5 x 10^-(d+1), exactly | earlier cases kept, plus `60.1`/60.04999999 refused; `60.1000000000` against 60.10000000005 taken, 60.09999999995 taken, 60.10000000006 refused, 60.09999999994 refused, 60.100000000051 refused |
| `Numbers10` underflow | `v == 0` and a digit 1 to 9 anywhere in the mantissa | `0.1e-400`, `-0.5e-400`, `0.000001e-330`, `00.1e-400` (signed), `0.1e-400` (unsigned) refused; `0.0e-400`, `00`, `-0.000` are 0 |
| `Numbers10` whole key | `isinstance(v, int)` | `1e3`, `2E0`, `1.0e3` refused |
| `Harness10` | own-file FAIL in the baseline; code FAIL; new FAIL; no compile | one test each, plus three parser cases |

## Figures

- `figures10.py` was run in run 4 over the changed prose: the README's changed lines, and the comments and docstrings on changed `.py` lines.
- Script count: 247 runs of digits (README 158, `check.py` 35, `breaks.py` 10, `test_gate.py` 44). The full list is in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\GX4\gx10_figures.txt`.
- **Not in the table:** round, finding and row numbers, break and test names, and dates. I counted these by eye, not by script.
- **The table:** 24 rows, each figure redone:

| Where | Figure | Source | Redone |
|---|---|---|---|
| README 60 | 60.1 vs 60.05 taken; float diff 0.05 + 4.3e-15 | arithmetic | 0.05 exactly in decimal; taken (test) |
| README 61 | 1 + 1e-9, the round-9 slack | the round-9 code | gone |
| README 61 | 60.0499999999 and 60.04999999 refused | test | diffs 0.0500000001 and 0.05000001, above 0.05 |
| README 61 | 67.2 vs 67.25 taken | test | 0.05, at the bound |
| README 62 | the 10-decimal pair and its four neighbours (60.10000000005 and 60.09999999995 taken; 60.10000000006, 60.09999999994 and 60.100000000051 refused) | test | bound 5e-11: diffs of 5e-11 taken; 6e-11 and 5.1e-11 refused |
| README 145, 188 | mode 555 | test | as stated |
| README 149 | run 1 at 13:42 container time | run 1 | 13:42:28 to 13:42:39 |
| README 180 | mode 666 | run 1, env | both files 666, uid 0 |
| README 185 | uid 1000 | run 1 | 1000 |
| README 439 | 0.5 x 10^-d | code | 5 x 10^-(d+1) |
| README 448 to 449 | 10 s; 0.05 s | `check.py` `END_WAIT_S`; `end_group` | 10; 0.05 |
| README 689, 701 | 128 + n; 130 | WX9 run 1 | 128 + 2 = 130 |
| `check.py` 794 | prctl 36 | Linux `PR_SET_CHILD_SUBREAPER` | 36 |
| test docstrings 3178 to 3182 | pids 50, 201 to 207, 100, 7 | the test's own data | equal |

## Lines the gate prints that changed (old beside new)

- **Header order.** Old: the versions, then the closed line. New: the closed line, then `the gate's own process is the reaper of what its flows leave: a process that leaves the session is still found below it` (or `NOT the reaper ...`), then the versions.
- **The first FAIL flow line.** Old: `... running in its group or session (pid ...)`. New: `... running in its group, its session or below the gate (pid ...)`.
- **The second FAIL flow line.** Old: `... of its group or session still ran ...`. New: `... of its group, its session or below the gate still ran ...`.
- **New lines:**
  - `FAIL gate PATH entry <e> can be written or made by this user (<w>): ... so the gate starts nothing and does not go on`
  - `FAIL gate PATH entry '<e>' is not an absolute directory (...)`
  - `FAIL gate the interpreter the gate and its flows run on, <p>, can be written by this user (<w>) ...`
  - `FAIL gate the program 'FasterCap' the gate's own field solve starts was not found on PATH, so the gate does not go on`
  - `FAIL flow a process below the gate left N process(es) ...`
- **Harness last line.** Old: `breaks: N of M caught by a test's own assertion; K only by an error or a vanished test; J missed`. New: `...; K only by an error, a vanished test or a failure not a test's own; C do not compile; J missed`.

## Runs

Each run went to aibox in the pinned image, through the start gate as GX10. Times are desktop times (-0700); the load is aibox's 1-minute average.

| Run | Start to end | Load | What | Last lines |
|---|---|---|---|---|
| 1 | 05:42:09 to 05:44:51 | 6.0 to 12.8 | env, plant, suite1 on 1e1472c | three tests failed; mended in 0d061b9 |
| 2 | 05:45:44 to 05:48:19 | 6.4 to 7.1 | breaks B1 on 0d061b9 | the baseline failed (`Leftovers.test_a_child_left_sleeping`: the in-process `check.run` had made the test runner the reaper; mended in d3d8c24); no break was run |
| 3 | 05:48:58 to 06:47:31 | 6.2 to 8.2 | breaks B1 on d3d8c24; booking B1354, released 06:47:51 | `breaks: 20 of 20 caught by a test's own assertion; 0 only by an error, a vanished test or a failure not a test's own; 0 do not compile; 0 missed` |
| 4 | 06:48:26 to 07:15:28 | 5.2 to 22.8 | figures, controls K1 and K2, compares; booking B1376, released 07:15:38 | `compare: 0 of 10 differ` |
| 5 | 07:15:58 to 07:18:40 | 4.0 to 4.5 | hash, suite3 on 6c8e5a8 | `Ran 239 tests in 131.051s` / `OK` |

- **Run 3 needed no rerun at the loads seen.** The Members10 and Programs10 tests wait seconds on real processes, which is why the load matters.
- **Run 4's comparison with the round-9 kept runs is a shifted diff,** because the header moved by a line. It says nothing beyond that.
- **Run 5's compare of K1 with the kept files failed.** `build/` is not sent into the container, so the K1 files were not there. The kept files are byte copies of K1.

## Proposed registry entry, at 6c8e5a8

- X: `9175471ab1550d4b16176baf07d838b2259a48d1ba2651672fa77579ad8c14a3`
- X pass_lines: `0cdc07c7c7ef705b25bf92aa94cc6a2936cbb89a9e6211d37e84ba3d7b28cbc2`

## Faults in files that are not mine

- `sim/spice.py` reads `/headless/.spiceinit` when it is loaded. That file is mode 666 in the image (run 1), so a flow could change it in one run, in a container where the gate is loaded again. Its own text (line 64) states part of this. I have not verified it.
- `env/run`'s relative `.pth` name, which is being mended now: gate X rests on it only for the Python search path (README line 157 onward). Its own `foreign_modules` check refuses a module loaded from outside the tree and the image's Python directories.

## What is unverified

- **24 breaks added or re-quoted this round, not run:**
  - `a10_owner_not_counted`, `a10_root_not_looked_at`, `a10_entry_not_checked`, `a10_relative_entry_taken`, `a10_empty_entry_taken`, `a10_interpreter_unchecked`, `a10_fastercap_absent_taken`
  - `b10_gate_keeps_the_mask`, `b10_flow_unblock_dropped`, `b10_quit_left_ignored`, `b10_below_not_ended`, `b10_group_of_minus_one_killed`
  - `d10_harness_frame_anywhere`
  - `f5_plate_figure_unheld`, `f_plate_tolerance_06`, `f9_slack_negative`, `f9_slack_removed`, `f9_slack_widened`
  - `a9_members_session_dropped`, `a9_members_group_dropped`, `a9_zombies_counted`
  - `f_harness_only_error_not_said`, `f9_harness_vanished_unflagged`, `f3_harness_counts_errors`
- The other 158 older breaks.
- `gates/run --controls=X`, which waits for the lead's registry entry.
- A signal sent during a real FasterCap solve.
- SIGSTOP and a signal after PASSED are stated from reading, not run.
- The ledger's first round-10 entry said 12 unrun breaks; a correction entry gives 24.

**The window's cost:** none of my runs waited long for a slot. The figures list and the compares were run inside run 4 rather than on the desktop. Nothing is left for after 09:00 except the lead's whole break run.

## For the lead only

The four planted lines, where each stands in my final tree (6c8e5a8):
- `calib/gate/check.py` 1677: `        found = os.path.abspath(found)`
- `calib/gate/README.md`: the own-children sentence is gone this round. Its place is lines 677 to 678: "the handler also ends what is below the gate in no flow's group: the gate's own children, a version probe or the field solve's FasterCap running when the signal lands, are ended with the rest."
- `calib/gate/README.md` 418: "the three netlist limits (1000 to 10^9 bytes, 10 to 10^7 lines, 3 to 5000 nodes) run from a size no extraction of"
- `calib/gate/tests/test_gate.py` 3033: `        for r, solved in ((1e6, True), (5e11, True), (2e12, False)):`
