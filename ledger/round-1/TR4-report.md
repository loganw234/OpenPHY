Saved by the lead from TR4's last message of 2026-12-10 (saved within minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the session's transcript. TR4 is the writer of
the refusal tests' fourth round (branch tests-refusals-4, commit 8e9e7ba). The report's "&lt;", "&gt;" and "&amp;" are
as the message carried them.

# TR4 report: the refusal harness, fourth round

All the brief's points are done except one thing it said not to do: the whole removal run was not started. The last commit is **8e9e7ba** on `tests-refusals-4` in `C:\Users\logan\source\repos\OpenPHY-parcels\TR3`, five commits on seam-5 (4f3df7b). Nothing was pushed and the repository has no remote.

## The commits
- **9f2d73c**: every by-hand entry applies again on seam-5. 20 budget entries were quoted again. Five were removed with a comment naming 8a02ebe: the 5-sigma one and the four old tolerance and own-link ones, which were replaced.
- **df37980**: round 4 proper:
  - by-hand entries and CENTRAL for the one command's third round (OC3);
  - tests for H59–H61;
  - LIMITED for H15;
  - the F8 fix in `spec/profile.py`;
  - the UTC date and the container/image machine line in the record's header;
  - the unbroken run made twice with its test names compared;
  - `-I -B` on every Python child;
  - five new breaks (B25–B29);
  - the README, with the old kept runs removed.
- **6c2ee69**: the two stale tests mended, plus a new by-hand removal, H80 ("run_gates: controls are run only for the gates asked for").
- **b2bdadd**: a CENTRAL name moved to the right class. It put the compiled-file test under the wrong class, and run A could not load it.
- **8e9e7ba**: a new file, `tests/test_refusals_budget.py`, with 4 tests for the four budget removals that survived on seam-5 (run A). CENTRAL names each test.

## The points
1. **The by-hand list applies again.** `list` at 8e9e7ba: "347 removals, 347 distinct texts, 51 central; none refused", with 0 entries not applying. The TheList test passes inside the whole tests/ run.
2. **OC3's refusals: 15 of 15 caught** (run D), each by one of OC3's own tests run by name:
   - AR443, AR452, AR456, AR460, AR467 (check_controls' faults) and H81: `TheOneCommand.test_a_controls_entry_is_checked_in_a_plain_run`.
   - AR764 (the compiled file that cannot be cleared): `SomeGatesAndManyAtOnce.test_a_compiled_file_that_cannot_be_removed_is_a_failure_by_name_and_no_control_runs_after_it`.
   - AR668, AR822, AR893 (the gate's directory gone at its turn): `…test_a_gate_whose_directory_goes_after_the_registry_check_is_a_failure_by_name`.
   - AR954, H77, H78, H79 (`--jobs`: newline, over 9999, leading zero): `…test_a_number_of_jobs_that_is_not_one_or_more_is_refused`.
   - AR964 (`--hash` with `--controls`): `…test_hash_with_controls_is_refused_and_prints_nothing_else`.
   - AR439 ("the entry is not an object") **cannot be reached**. The musts line in gates/run (about line 523) stops on a control that is not an object before check_controls runs. It SURVIVED in run C, it has no test, and this is a finding for gates/run.
3. **H59, H60, H61** (ids H60, H61, H62 now), shown before and after:

   | Removal | Before (run D, base tree) | After (run C) | Test that fails after |
   |---|---|---|---|
   | H60 | SURVIVED | CAUGHT | `test_a_line_of_a_gate_s_output_that_holds_an_escape_is_written_out` |
   | H61 | SURVIVED | CAUGHT | `test_a_failure_whose_words_hold_a_form_feed_is_written_out_and_does_not_start_a_line` |
   | H62 | SURVIVED | CAUGHT | `test_an_ok_whose_words_hold_an_escape_is_written_out` |
   | AR447 (my list-of-words test) | SURVIVED | CAUGHT | `test_a_control_whose_command_is_not_a_list_of_words_is_named_in_a_plain_run` |

   "Base tree" means 4f3df7b with this round's harness and without my new tests.
4. **H15 is caught in a whole run.**
   - What changed: LIMITED runs H15 on only the 3 tests on which runs run the gates' own tests. Its record line says "LIMITED to 3 tests by name". In run C it was CAUGHT, failing `test_a_run_with_no_tests_alone_does_not_run_the_gates_own_tests`, in 3.9 s.
   - What it costs: any other effect of H15 is not seen (README limit 4). It also saves about 90 s with `--tests new`, or 360 s with `--tests all`.
5. **F8: finiteness is checked before order** in `spec/profile.py`. With the order put back (H45), profile run A gave CAUGHT, failing `Quantities.test_a_range_with_not_a_number_in_it_is_refused_as_not_finite`. The profile file overall: 61 of 61 caught.
6. **The record's header and the kept runs.**
   - The date line reads `…Z (UTC)`. The machine line reads "container <host>, in the pinned image name:tag@digest". Breaks B25 and B26 catch each.
   - The four sb records are removed. The README's "Records kept" section says no record is kept in that directory and records go under `build/`.
7. **The tests that had no before-and-after**, each shown failing under its removal (run C):
   - H12: `test_a_registry_that_cannot_be_checked_stops_the_gates_being_run` and the cannot-be-read test.
   - H13: `test_a_registry_that_cannot_be_checked_stops_the_gates_own_tests_being_run`.
   - H76: `test_inside_the_image_a_gate_s_own_tests_are_run_directly_and_not_through_env_run`.
8. **The whole removal run** (not started).
   - Measured: AR902 with `--tests all` took 363 s per removal (218 tests). The unbroken runs took 362 s and 364 s.
   - Estimate, which is believed, not measured:

     | Part | Time at 1 worker |
     |---|---|
     | 166 gates/run removals × about 365 s | 16.7 h |
     | H80 runs out at the 1800 s timeout | about +0.4 h |
     | spec/budget.py, 56 removals × 18 s (measured) | about 17 min |
     | spec/profile.py, 61 removals (measured) | about 1 min |
     | About 64 more removals in env/run, sim/spice.py, spec/pad.py and spec/extractors.py (not measured; taken as up to 60 s each) | up to about 1 h |
     | Two unbroken runs | about 15 min |

     That is about **18.5 h at 1 worker, 9.5 h at 2, and 6.5 h at 3**. The 2- and 3-worker figures assume free cores and no slowdown from sharing. All three are over an hour, so the run is the lead's to schedule.
   - The command, from a clean copy of 8e9e7ba:
     ```
     sh /c/Users/logan/AppData/Local/Temp/claude/s/454168899592/scratchpad/startgate/startgate.sh TR4 && OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B tests/fixtures/refusals/mutate.py run --with-gates-run --tests all --workers N --out build/removal-run-8e9e7ba.txt
     ```

## The lead's three failures in the whole tests/ run
1. **TheList:** mended in 9f2d73c (point 1).
2. **The usage test:** a stale test, not a gates/run fault. It now asserts the three usage forms. AR1021 (return 2) fails it: CAUGHT in run C.
3. **`test_controls_are_not_run_unless_asked_for`:** also a stale test.
   - It now asserts that the output has no "gate M, control" and no FAIL, and that the exit code is 3.
   - The fixture gets a kept run (`tests/kept_0.txt`) in the form the registry check demands.
   - The new removal H80 fails it: CAUGHT by name in run D, in 1.2 s.
   - tests/fixtures holds no other registry, only `profile_good.json` and `refusals/`.

## Every run
All were made in the image on aibox under booking B1052 (10:20–14:15, released 13:27). Run D and run E started through the start gate.

- **Run A** (df37980):
  - All refusal tests: "Ran 264 tests in 533.053s / FAILED (failures=2)". The two were the stale tests `Refusals.test_an_argument_it_does_not_know_gives_exit_code_2_and_the_usage` and `Refusals.test_controls_are_not_run_unless_asked_for`.
  - Breaks: "29 of 29 breaks caught", exit 0.
  - gates/run new-tests step: NOT CLEAN on the same two tests, exit 4.
  - OC3 step: NOT CLEAN, exit 4. It errored with `unittest.loader._FailedTest` on the compiled-file test name, which was in the wrong class (fixed in b2bdadd).
  - spec/profile.py: "61 of 61 caught", exit 0.
  - spec/budget.py: "52 of 56 caught: NOT ALL", exit 1. SURVIVED: H116, H117, H118 and H120 (the ids as numbered at df37980).
- **Run C** (6c2ee69):
  - The unbroken runs were CLEAN twice (111 and 39 passed both times).
  - Result: "9 of 11 caught: NOT ALL", exit 1. AR439 SURVIVED (unreachable).
  - H80 was a TIMEOUT at 1800 s, with 8 tests failing: `test_a_compiled_file_is_not_cleared_when_no_gate_is_run`, `…command_is_not_a_list_of_words…`, `test_a_failure_gives_exit_code_1_and_counts_the_failures`, `test_a_file_of_a_binary_type_is_not_text_whatever_it_holds`, `test_a_file_that_holds_a_nul_byte_is_not_text`, `test_a_kit_with_no_profile_before_its_parcel_is_merged_is_a_note_and_not_a_failure`, `test_a_part_run_with_no_failure_gives_exit_code_3_and_no_pass`, `test_controls_are_not_run_unless_asked_for`.
  - Whole tests/: "Ran 642 tests in 1515.704s / OK (skipped=2)".
- **Run B:**
  - Before-run: NOT CLEAN, exit 4. TheList failed because H45 does not apply to the base's `profile.py`. It was made again in run D with this round's `profile.py` copied in (only the F8 change).
  - AR902 with `--tests all` (6c2ee69): "1 of 1 caught", exit 0, 6 tests failing.
- **Run D** (b2bdadd, gated):
  - Before-run: "0 of 4 caught", exit 1, as intended.
  - OC3: "15 of 15 caught", exit 0.
  - H80 by name: "1 of 1 caught", exit 0.
- **Run E** (8e9e7ba, gated):
  - spec/budget.py: "56 of 56 caught", exit 0. H117–H121 are caught by the new tests.
  - Breaks: "29 of 29 breaks caught", exit 0.
  - Whole tests/: see the last section.

## Breaks
At 8e9e7ba: "UNBROKEN  exit 0, failing - [Ran 39 tests in 2.230s; OK]" then "29 of 29 breaks caught by the tests named for them".

## The limits list
These are the README's limits, in `tests/fixtures/refusals/README.md`:
1. Refusals that are never listed: stated, README line 16.
2. Unreachable removals look SURVIVED (AR439): stated, README line 18.
3. Only the file's own test modules are run: stated, README line 21.
4. LIMITED runs only the tests named for a removal: stated, README line 23.
5. Outside CENTRAL, any failing test counts as the catch: stated, README line 24.
6. A removal that only makes the tests slow is TIMEOUT: stated, README line 26.
7. A race is seen only if it fails in one of the two unbroken runs: stated, README line 27.
8. The tree hash leaves out the registry, kits and budget figures: stated, README line 29.
9. The machine line does not ask Docker: stated, README line 32.
10. By-hand entries go NOT APPLIED when the code is rewritten: stated, README line 34.
11. `breaks.py` itself has no tests: stated, README line 36.

Three more, not in the README:
- **12.** Under H80 the whole gates/run test module runs past 1800 s, so in a whole run H80 will be TIMEOUT even though its named test fails in 1.2 s. Putting H80 in LIMITED would fix this; I did not do it. A finding.
- **13.** The whole tests/ run prints one `ResourceWarning` ("code = fn(*args)"); I did not trace where it comes from. A finding.
- **14.** The `--tests all` times for the env/run, sim/spice.py, spec/pad.py and spec/extractors.py removals were not measured, so the point 8 estimate rests on an assumption for them. A finding.

## Not done or not run
- The whole removal run, as the brief said.
- H80 is not in LIMITED.
- The ResourceWarning was not traced.
- No removal run was made this round for env/run, sim/spice.py, spec/pad.py or spec/extractors.py.
- No `__pycache__` or `.pyc` is in the worktree (checked). The Runner test asserts that none is left.

## The whole of tests/ on the final commit (8e9e7ba)
Run in the image on aibox, booked, started through the gate:
```
Ran 646 tests in 1392.538s

OK (skipped=2)
```

The ledger entries are appended to `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\TR3.md`. The run consoles are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\TR3\` as `tr4-a.console.txt` through `tr4-e.console.txt`.
