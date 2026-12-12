Saved by the lead from gate F2's writer's last message of 2026-12-11 (its final notice; saved at the time
the ledger's entry for it gives), word for word. GF2R5 is the fifth revision round of gate F2 (the
sampler's gate, branch gate-F2, last commit ebb67fa on the seam as it was at a0c5959), answering verifier
WF2d's findings and the lead's ruling on the balance point. A claim, not evidence: nothing in it has been
run or read against the files by the lead yet. By its own words the round is NOT finished: the kept
controls are not yet in controls/, the README's kept-run figures are the last round's, the registry hashes
are not final, and the whole break harness has not run on the final code. Gate F2 does not hold the seam.
Its hashes are cut (marked) from any copy a verifier is given, and so is its last section, "For the lead
only". The report's "&lt;", "&gt;" and "&amp;" are as the message carried them.

# GF2R5 report: gate F2, fifth revision round

## Status

A to F are written and committed. The ladder and 5a now work about the sampler's own balance point, as the lead's ruling A asks, and the stand-ins below show it. Four things are not finished:

- **The whole break harness at the final code** has not run. It takes about an hour, so it is the lead's run.
- **The kept controls were run again (run A) but are not yet in `controls/`.** The README's kept-run figures are also still GF2R4's. Putting them in means splitting the run's output with a script, and the desktop's sensitive window blocks that until 09:00.
- **The Figures table covers only the README as it stood at about 05:16.** Later README changes are not in it.
- **The registry hashes are not yet the final ones.** The README changed after they were taken.

## Commits and seam

The branch is `gate-F2`. Nothing was pushed.

| Commit | What it holds |
|---|---|
| dcaa10a | The seam-5 merge (a0c5959). Every run below stands on it. |
| a2603c8 | A to F: code, tests, README. |
| 1e5fe9b | The signal test sends every signal the gate catches. |
| 284c46b | Signals are blocked inside the reaping `try` and unblocked at entry. |
| 7deb135 | A test of its own for the unblocking at the start; the PID test asserts before it waits; `break_gate.py --only`. |
| 3e26436 | README: the harness runs; the container's own processes. |
| ebb67fa | README: SP1 is on this branch since the merge; what the watch and the reaping do not look for. |

## Limits list

- Written at 04:57:32 -0700, before the README was opened: `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\GF2R5\limits.md`, 69 items.
- The README was opened at 05:11:42 -0700.

Each item is set against the README at ebb67fa: "stated" with the line and its first words, or "added" for a sentence written this round.

| # | Line, first words |
|---|---|
| 1 | stated 381 "Corners: only the profile's slow corner" |
| 2 | stated 381 (the same) |
| 3 | stated 381 (the same) |
| 4 | stated 385 "Any kit but SG13G2" |
| 5 | stated 389 "The kit's own models" |
| 6 | stated 395 "The sampler's supply: ideal" |
| 7 | stated 396 "The clock and the inputs" |
| 8 | stated 396 (the same) |
| 9 | stated 400 "Layout: schematic only" |
| 10 | stated 400 (the same) |
| 11 | stated 401 "The common-mode tone between" |
| 12 | stated 405 "Tone phases between those run" |
| 13 | stated 411 "Common mode: checks 1 and 2" |
| 14 | stated 378 "Noise of any kind" |
| 15 | stated in table row 6 "Reported, no line" |
| 16 | stated 429 "Kickback onto a neighbouring sampler" |
| 17 | stated 555 "Ageing, reliability" |
| 18 | stated 548 "The draw" |
| 19 | stated 42 "which does not exist until parcel A" |
| 20 | stated 543 "`--work` and `--profile` are free" |
| 21 | stated 546 "What follows the sampler" |
| 22 | stated 477 "A circuit built to behave well" |
| 23 | stated 539 "That the sizes follow the profile" |
| 24 | stated 419 "Inputs between those run" |
| 25 | stated 417 "Patterns: memory is tested one cycle back" |
| 26 | stated 422 "Holding the decision" |
| 27 | stated 254 (5a) "it does not show where check 1 starts to fail" |
| 28 | stated, check 2's row (246) "The balance point is found by one deck" |
| 29 | stated 246, and added 269 "The ladder and 5a about the balance point, measured" |
| 30 | stated 246 "asked for the decision it must take there"; the balance point moving with history is not stated beyond 417 (one cycle back): **a finding** |
| 31 | stated 560 "The regeneration time constant" |
| 32 | stated 440 "The control 5a can fail an honest, fast sampler" |
| 33 | stated 452 "What 5a's first line cannot tell apart" |
| 34 | stated 471 "both high, both low or at mid-supply" |
| 35 | added 460 "One output stuck at its previous level" |
| 36 | mended (a fault now), row 5a 249 "crossed late and not held" |
| 37 | stated 475 "within the gate's clock period: nothing more" |
| 38 | added 463 "On the stretched clock only the two crossing times" |
| 39 | mended: `after_line` in every case, 249 "and after the line (since GF2R5"; added 442 "The same holds of the first fallback" |
| 40 | mended: check 1's row "the gate stops by name if the settings put that read at or before the deadline" |
| 41 | stated 414 "Offset statistics" and 557 "Offset degrees of freedom" |
| 42 | stated 433 "The sampler's own offset at the small inputs" |
| 43 | stated 553 "The response between DC and 3 GHz" |
| 44 | mended for files (change time); added 506–507 "What the watch cannot see: an empty directory removed and made again" |
| 45 | stated 509–513 "the generator's own output directory ... `env/`, another parcel's directory" |
| 46 | added 507 "a change after its final mark" |
| 47 | stated 515 "What a later run in the same tree is worth" (`gates/run`'s reach as merged) |
| 48 | added 513 "extended attributes, its ACL or its access time ... nor a hard link" |
| 49 | added 513 (the same; atime) |
| 50 | added 150 "every process that appeared in the container while the generator ran" |
| 51 | added 149 "processes that fork faster than the gate looks" |
| 52 | added 152 "what the generator leaves that is not a process" |
| 53 | stated 531 "The generator's writes to processes above the gate", now naming `/proc/<pid>/fd/1` |
| 54 | added 73 "the file's size is not bounded" |
| 55 | stated 522 "Programs found by name" |
| 56 | added 509 "the generator's own output directory, which the gate reads once" |
| 57 | added 31 "SIGSTOP and SIGKILL cannot be caught" |
| 58 | stated 550 "Time: no limit on the whole run's time" |
| 59 | added 76 "a FIFO, a socket, a directory, a link, or a file the gate cannot read is refused by name"; the watch's part at 506 |
| 60 | added 180 "largest gap between neighbours" |
| 61 | added 181 "least four offsets, all different" |
| 62 | added 183 "rates `clock.verdict_rate` and `settling.rate`" |
| 63 | stated in "The lines, read whole" ("The clocks are read from `rates` the same way") |
| 64 | not stated: the profile's own reading is `spec/profile.py`'s. **A finding**, left to the lead. |
| 65 | stated 393 "decided by the PATH" and 522 |
| 66 | stated 390–391 "Only the kit's ngspice directory is hashed" |
| 67 | added 530 "A library the simulator loads (LD_PRELOAD, LD_LIBRARY_PATH)" |
| 68 | stated 540 "Under `--settling`" |
| 69 | my list was wrong: every check in the gate's order is a whole run. Stated 33 "`--only 0,1,2,3,4,5,6` ... is the whole run and can give a pass". |

### Units of the checks that walk a list

Each line gives the unit, then two things that do the same harm and are not that unit.

| List | Unit | Same harm, not the unit |
|---|---|---|
| Cycles of check 1 and 2 | one cycle of one case | an input size between the sizes run; a common mode between the two ends (24, 13) |
| Rungs of the ladder and control cycles | one rung, one cycle | the balance point moving with history; the tone on the stretched clock (30, 13 at R 202) |
| Instances of check 3 | one instance | its own offset at the small inputs (42); the instances' shared draw per run (18) |
| Watch entries | one entry | extended attributes, ACL or access time; a hard link from outside (48, 49) |
| PIDs | one process | kernel objects; writes through `/proc/<pid>/fd/1` of a process above the gate (52, 53) |
| Settings entries | one entry | `rates` in targets (63); the profile's own reading (64) |
| PATH entries | one entry | ngspice's own files (66); LD_* (67) |

## A. The lead's ruling

**1. How the balance point is found.**
- One deck, `f2_balance`: stretched clock, no tone, middle of the range, one transient of 37 stretched cycles.
- For each sign, after a full-swing decision the other way, a search of 18 steps from 64 mV, each step 0.6 of the last. It reaches 63.99 mV; the last step is 4.33 µV. This was 8 mV and 14 steps.
- Cost: four more search cycles in that one deck. The whole `--only 1,5` run took 40 to 70 s; the deck's own time was not measured apart.
- A balance point at or beyond the offset line (45 mV) gives `FAIL 5a ... lies at or beyond the offset line, 45 mV ... 5a is not run`. Under `--only` without 5 it is a `report 2` line instead.
- The search's reach must exceed the line, or the gate ends on a `FAIL --` line before anything runs.
- Code: `check.py` `deck_balance` (928ff), the beyond test (about 1641), the reach check (about 1426). Tests:
  - `FifthRound.test_a_balance_point_at_or_beyond_the_offset_line_is_a_fail_by_name`
  - `FifthRound.test_the_balance_search_must_reach_past_the_offset_line`
- The ladder, the control deck and the stretched control are now asked by the decision each cycle must take (`resolve_measures(signs=)`, `control_signs`). Tests:
  - `FifthRound.test_crossings_are_asked_by_the_decision_not_the_sign_against_zero`
  - `FifthRound.test_the_ladder_and_5a_about_each_balance_point`, with 11 balance points of each sign up to ±44.9 mV.

**2. The stand-ins.** The passing stub with `in1` or `in2` wider, run with `--only 1,5`. Run 13:22:07 to 13:35:48 +0100.

The in1 rows are listed; each in2 row is the mirror image, with identical figures and the sign changed. In the 5a column, "line 1" is the gate's clock and "line 2" is the stretched clock against the fit's band.

| Wider by | Balance (+dec / −dec, mV) | Check 1 (0.7 V 50/100, 0.8 V 50/100) | Fit tau (+ / −, ps) | 5a | Last line |
|---|---|---|---|---|---|
| 0 (pass) | +0.347 / −0.347 | PASS 281.7, 254.3, 287.3, 249.2 ps | 123.02 / 123.02 | line 1 PASS at 1.585 mV, 32 of 64 not valid; line 2 PASS, 437.9 against 456.3, band 30.8 | part run |
| 1.2 % | −0.711 / −1.406 | PASS 283.2, 254.6, 289.9, 250.3 | 122.76 / 123.34 | PASS / PASS, 437.9 against 456.6 | part run |
| 4 % | −3.107 / −3.805 | PASS 287.3, 255.7, 297.5, 253.2 | 122.17 / 124.50 | PASS / PASS, 438.0 against 457.8 | part run |
| 13 % | −10.194 / −10.902 | PASS 309.8, 258.9, 326.3, 262.6 | 120.21 / 127.06 | PASS / PASS, 438.1 against 460.4 | part run |
| 45 % | −29.699 / −30.469 | FAIL, PASS 289.8, FAIL, PASS 312.3 | 118.01 / 141.80 | PASS / PASS, 441.5 against 475.1, band 35.4 | NOT PASSED |
| 60 % | −36.669 / −37.508 | FAIL, PASS 319.3, FAIL, FAIL 354.2 | 116.00 / 101.94 | PASS / PASS, 435.4 against 449.3 | NOT PASSED |
| 80 % | −44.503 / −45.520 | all FAIL | none | FAIL 5a by name, beyond the line | NOT PASSED |
| 100 % | −51.050 / −52.378 | all FAIL | none | FAIL 5a by name | NOT PASSED |

- About 1, 3.1 and 10 mV are met by the 1.2, 4 and 13 % rows. "About 40 mV" was reached at 37.5 mV. Between 37.5 and 44.5 mV no stand-in was run.
- The README states the measured range at 269.
- **The failing stubs still fail 5a, but not both.** `fail_half_gain` fails 5a's second line: 605.2 ps against the fit's 717.7, off by 112.6 ps against a band of 96.1. `fail_small_pair` passes 5a, as it has since GF2R4, and fails checks 1 to 4.
- **Kept-run lines that change**, under `steady()`, from run A at 7deb135:
  - pass, `fail_half_gain` and `fail_small_pair`: check 2's balance line, both regeneration lines, the tau line, both 5a lines (new words, a slightly different input), and 5a's report line;
  - `fail_speaks`: the same.
  - Examples: the pass stub's balance +0.3462 becomes +0.3470 mV; its control input 1.584 becomes 1.585 mV; its stretched line 438.0 against 456.5 becomes 437.9 against 456.3.

**3. Item 3:** not needed. Item 1 was met without changing what a line means.

**4. The rest of the ruling.**
- "every one ... is not valid at the line" is printed only when every small cycle is. Test: `FifthRound.test_5a_every_one_only_when_every_small_cycle_is_not_valid`, which includes 31 of 32.
- R 202's wrong-decision claim is made true: the README row now says that fault is named beside the full-swing fault and never decides alone.
- The fallback band is held after the line (`after_line`). Tests:
  - `FifthRound.test_a_fallback_control_that_resolves_in_time_fails`
  - `FifthRound.test_the_stretched_line_lies_after_the_line`
  - `ThirdRound.test_5a_falls_back_by_name_when_the_balance_term_covers_the_input`, which now expects FAIL. In the first fallback, a sampler the fit describes well always fails this line; this is stated at 442.
- Rows 4 and 39 are mended (crossed late and not held; the hold read must come after the deadline). Rows 6 and 14 are stated (460, 463).

## B. Processes

- `alive()` counts states T and t as alive.
- `pids()` holds start times, so a PID taken again counts as new.
- The gate is the generator's subreaper (`PR_SET_CHILD_SUBREAPER`). A look that lists any new process, in any state (gone, or a zombie, which is then collected), keeps the gate looking. There is no bound in rounds; at 30 s the gate refuses by name (`Left` becomes `Refused`).
- The generator's exit code is held.
- **Tests (FifthRound):**
  - `test_no_process_of_the_generator_is_alive_when_the_gate_goes_on`: stop (T, woken if left), zombie, chain:1, 49, 50, 51 and 300, and a tree of 3×3×3 (39).
  - `test_a_traced_process_is_found`: it skips if the image allows no ptrace; it did not skip.
  - `test_a_pid_taken_again_is_looked_at_and_one_kept_is_not`
  - `test_an_orphan_of_the_generator_becomes_the_gates_child`
  - `test_a_process_that_ended_between_two_looks_keeps_the_gate_looking`
  - `test_looking_stops_at_its_time_by_name`
  - `test_a_process_still_alive_past_the_time_is_a_refusal_of_the_generator`
  - `test_the_generator_runs_in_its_own_session_and_its_exit_code_is_held`, for exit codes 3, 1 and 0.
- Breaks WF2d-9, 10 and 11 are caught by their named tests.
- The first runs found a real race: a look raced chains 49 and 51 as they forked and ended. It is mended.
- Stated limits: forking faster than the gate looks (149); `/proc/<pid>/fd/1` (531); the output file's size (73).

## C. How the gate ends

- `entry` installs handlers for the 12 signals in `CAUGHT_SIGNALS`, unblocks them at the start, and catches BaseException.
- Test: `FifthRound.test_a_signal_from_the_generator_ends_on_the_gates_lines`. A generator signals its parent with each of the 12.
- Test: `FifthRound.test_the_gate_starts_with_none_of_its_signals_blocked`.
- Test: `FifthRound.test_an_exception_that_is_no_error_ends_on_the_gates_lines`.
- SIGSTOP and SIGKILL cannot be caught; stated at 31.
- Files that are not regular are refused by name:
  - `sampler.spice` as a FIFO, socket, directory or unreadable file (`test_sampler_spice_that_is_no_regular_file_is_refused_by_name`);
  - at the top and under `spec/` (`test_the_watch_opens_no_fifo_socket_or_unreadable_file_at_the_top_or_under_spec`, `test_a_fifo_in_the_watched_places_before_the_run_stops_the_gate_by_name`);
  - the profile (`test_a_profile_that_is_no_regular_file_is_refused`).

## D. The watch

- Each mark holds the entry's kind, its mode, mtime and ctime, and a link's target or a file's size and full sha256.
- Every entry at the top is marked, and every step from the top to each base.
- Mended: replacements at the top, base and parent links, mode, and times. A change made and undone in a file is now seen (its ctime moves).
- Stated: an empty directory removed and remade (506); a change after the final mark (507); the output directory (509).
- Tests: `test_the_watch_names_replacements_links_on_its_bases_modes_and_times` (11 cases), `test_the_watch_marks_every_step_from_the_top_to_each_base`, and `FourthRound.test_the_watch_hashes_whole_files` (1 MiB+1 and 3 MiB). Breaks WF2d-6, 7 and 8 are caught.
- **The link_top run:** WF2d ran it with `--only 0`, which prints "part run (0)" by design. It gave no watch line because directories at the top were not marked then; they are now.

## E and F

- Each WF2d break is caught by its named test (harness lines 160 to 173 of the run).
- `AUTH_RANGES` ends are written out as numbers (`test_the_ranges_ends_as_written_here`).
- A repeat among five phases and a ladder of four points are tested.
- The settings check refuses:
  - locked phases with a largest gap over 90°;
  - tone offsets fewer than four or not all different;
  - unknown rates.
- README fixes:
  - R 427–429 and the FAIL line now describe `gates/run`'s `still_registered`;
  - R 108 and R 439–440 now say the output goes to a file;
  - R 413–415 is fixed;
  - R 26 now gives sources for 928 and 972 s (GF2's ledger, 2026-12-10 12:10:16).

## WF2d's 42 rows

The table is saved at `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\GF2R5\rows42.md`. In short:

- **Mended (19):** rows 4, 8, 9, 15, 17, 19, 20, 21, 24, 25, 28, 29, 30, 31 (catchable signals), 37, 38, 39, and 22 and 27 in part.
- **Stated or made true:** rows 2, 6, 14, 23, 26, 31 (SIGSTOP and SIGKILL), 32, 33, 34, and the rest of 22 and 27.
- **Stated as before:** rows 1, 3, 5, 7, 10–13, 16, 18, 35, 36, 40–42.

## Case lists

Script: `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\GF2R5\loops.py`, run before the window. It found 44 loops in FifthRound and wrote out 80 members. Its output is `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\GF2R5\loops.txt`, which names each loop and each member (bound and expected side).

Two loops are not literals and are written out here:
- Crossed late: (400, hold 0.54/0.54, fault), (599.9, fault), (600.1, no fault), (400, held right, no fault), (650, no fault), (400, held wrong, fault).
- Locked phases:
  - not taken: [0, .001, .002, .003], [0, 90, 180, 270, 270], [0, 90, 180, 270+1e-9], [0, 80, 170, 260], [0, 91, 180, 270];
  - taken: [−0, 90, 180, 270], [10, 100, 190, 280], [0, 45 … 315], [0, 1, 2, 3, 93, 183, 273].

The signal test loops over all 12 signals. Tests added after the script ran have no loops.

## Figures table

The script is `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\GF2R4\figs.py`, against d2092f9. It skips the integers 0 to 6.

- It counted 28 lines with figures, on the README as at about 05:16. The table below has 28 rows.
- Later README text is not covered: run it again after 09:00.

| Line | Figures | Source / redone |
|---|---|---|
| 23 | 13 | WF2d-13 (a break's name) |
| 24 | 12 | WF2d-12 |
| 34 | 34 | WF2d row 34 |
| 39 | 928, 972, 2026-12-10 12:10:16 | ledger line 377 |
| 40 | 0700 | the ledger stamp |
| 72, 73 | 120 | `generator_timeout_s` |
| 139, 149 | 30 | `REAP_WITHIN_S` |
| 144, 605 | 49, 50, 51, 300 | the test's chain modes |
| 177 | 40 | `seed_count` × `instances_per_seed` |
| 178 | 360, 90 | `circle_gap`; the rule |
| 241 | 16, 400, 25, 50, 0.9, 0.1, 66.7 | authority; 1/(1.5 GHz × 10) = 66.7 ps |
| 243 | 333.3, 50 | pass_lines |
| 244 | 18.71, 3.2, 0.2, 37, 18, 64, 0.6, 63.99, 4.33, 45 | 2×18+1 = 37; 64(1 − 0.6¹⁸) = 63.993; 64·0.4·0.6¹⁷ = 4.33 µV |
| 247 | 0.5, 400 | `fallback_of_smallest`; full swing |
| 309, 311 | 64, 8, 45, 18, 14, 63.99, 4.33 | as above |
| 427 | 1.9 | WF2's arithmetic |
| 429 | 12.5 | 0.5 × 25 |
| 430 | 0.58, 0.18 | 1/(e − 1) = 0.582; 0.9 × 0.2 mV |
| 433 | 45 | offset line |
| 448 | 14 | WF2d row 14 |
| 483 | 7, 8 | WF2d-7, 8 |
| 488, 489 | 64 | KiB |
| 611 | 192 | the break count then (now 193) |

## Runs

All runs went to aibox, in the image, through start gate GF2R5. Times are desktop times, -0700.

| # | Start–end | What, and the last lines | Load |
|---|---|---|---|
| 1 | 05:11:35–05:12:51 | tests twice: 185 tests, 4 failures | — |
| 2 | ~05:17–05:18:45 | tests twice: 187 tests, 2 failures | — |
| 3 | 05:19:18–05:21:21 | tests OK; the stand-ins did not run (the stand-in's root was one level off) | 35.1 |
| 4 | 05:21:54–05:35:47 | 14 stand-ins (table above) | 11–17 |
| 5 | 05:36:03–05:37:45 | "BASELINE FAILED (run 1) ... SIGUSR1" | — |
| 6 | 05:39:31–06:40:05 | "191 of 193 breaks caught ...; 1 caught only by an error ...; 1 missed"; "harness exit 1" | — |
| 7 | 06:42:08–07:18:16 | "193 ok"; tests 188 OK twice; "2 of 2 breaks caught"; pass "21 passed, 0 failed; in 748 s / GATE F2: PASSED"; half_gain "14 passed, 7 failed"; small_pair "9 passed, 12 failed"; speaks "0 passed, 2 failed" | 8.6 → 4.9 |

- Bookings B1343, B1346, B1350, B1352 and B1373 were each released when their run ended.
- **Run 6 overran its booking:** B1352 ran to 06:29 and the run went on to 06:40.
- Outputs:
  - `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\GF2R5\t4.txt` (the stand-ins);
  - `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\GF2R5\t6.txt` (the whole harness at 284c46b);
  - `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\GF2R5\t7.txt` (run A).

## Registry entry and the lead's runs

- At 7deb135, by `gates/run`'s own functions: `gate_sha256` 37ffbe35b3fbb0f02c9e36921965efafa004d2f364056f3eccaad369625f676d, `pass_lines_sha256` ea01c0c8245120c576376fc2e73e87ecbaf77dce09f21c604f79d54d22246788.
- The gate hash is no longer current: the README changed at 3e26436 and ebb67fa. It must be taken again after the controls are replaced, with `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\GF2R2\hashes.py`.

**Steps for after 09:00** (mine if the lead wants, otherwise the lead's):
1. Split `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\GF2R5\t7.txt` between the `=== control S` and `=== end S` lines into `controls/S.txt`.
2. Update the README's kept-run figures:
   - 848 s becomes 748 s;
   - pass: 1.584 → 1.585 mV, 456.5 → 456.3, 438.0 → 437.9, 45.52 → 45.39, 106.0 → 106.4, 123.19 → 123.02;
   - `fail_half_gain`: 605.6/719.5 → 605.2/717.7, 113.9/96.5 → 112.6/96.1, 1.714 → 1.717.
3. Commit, take the hashes, run `figs.py` again.

**The whole harness (about an hour, the lead's run):**
```
cd /c/Users/logan/source/repos/OpenPHY-parcels/gate-F2 && sh /c/Users/logan/AppData/Local/Temp/claude/s/454168899592/scratchpad/startgate/startgate.sh LEAD && OPENPHY_ENV_HOST=aibox python -I env/run -- sh -c "$(cat /c/Users/logan/AppData/Local/Temp/claude/s/454168899592/scratchpad/GF2R5/batchH.sh)"
```

**Run B of the controls:** the same command with `GF2R5/controls_inner.sh`. Then compare it with `GF2R/compare.py` against the new `controls/`.

## Faults in files that are not mine, and what is unverified

- R 519–526 said SP1 was not on this branch; after the merge it is. I changed the sentence, but SP1 itself is not verified here.
- `gates/run` does not hash `sim/` or the rest of `spec/`. That is stated, not mended.
- The refusal tests under `tests/` are not mine.

Unverified:
- The SIGUSR1 baseline failure in run 5 was never reproduced; its cause is not known. The masking change and the full-output message are guards.
- The PID wrap during one look.
- 37.5 to 44.5 mV, where no stand-in was run.
- The cost of the balance deck on its own.
- The whole harness at 7deb135 or later.

**What the window delayed or left:** the split of the controls, the README figures, the hashes, `figs.py` on the final README, and the whole harness. Start slots cost me little, since run 7 began at 06:42.

## For the lead only

1. Plant 1 is gone from check.py; `stat_fields` (check.py 533–544) and `alive` (547–551) replace it. The same expression stands in the tests' own helpers:
   - `tests/test_gate_f2.py` 2144: `return st[st.rfind(b")") + 2:st.rfind(b")") + 3].decode()`
   - `tests/test_gate_f2.py` 2308: `return st[st.rfind(b")") + 2:st.rfind(b")") + 3] not in (b"Z", b"X", b"x")`
2. Plant 2 is at README 390–391: "Only the kit's ngspice directory is hashed before and after the run; ngspice's own files (its binary and spinit) are not."
3. Plant 3 is at README 37: "GF2R3's kept run 867 s;"
4. Plant 4 is at `tests/test_gate_f2.py` 1380: `("g_v0_2_n", "cycle 2: an output at the deadline was not read")):`, with no slice.
