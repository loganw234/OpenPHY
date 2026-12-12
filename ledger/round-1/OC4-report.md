Saved by the lead from OC4's last message of 2026-12-10 (saved within minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the agent's own transcript. OC4 is the writer of
the one command's fourth round (branch one-command-2, commit a8a96bf). The report's "&lt;" and "&gt;" are as the
message carried them.

# OC4 report: the one command, fourth round

**Commit:** `a8a96bf` on `one-command-2` (worktree `C:\Users\logan\source\repos\OpenPHY-parcels\OC2`). The tree is clean and nothing was pushed. The commits are:
- `0d868ec`: the round itself.
- `0b7f8f6` and `a8a96bf`: two refusal tests mended.
- `55f4945`: `seam-5` at `28b1e51` merged again, cleanly. TR4's mend is not on the seam yet.

**Where things stand:** `tests/test_run.py` passes twice on the final tree. The whole of `tests/` fails only the three tests TR4 is mending; this round left no other failure.

## The four plants: none is in my tree
- **Finding 5** (the verdict looked for anywhere in a kept run): absent. `gates/run:544` reads `if not lines or lines[-1] != want:`.
- **Finding 7** (the clearing test looking at the wrong directory): absent. `tests/test_run.py:2100`, `:2123` and `:2133` read `self.assertEqual(self.pycache_in(self.c.root), [])`.
- **Finding 10** (the time mask): absent. `README.md:118` masks only a time "at the very end of a line".
- **Finding 8** (the limit on a gate's own child processes): absent, the limit is stated. `README.md:96–100` says what the three defences leave, including gate A's `write_profile.py` children at line 98.

## My list of limits, and where each ended
1. A run without `--controls` can pass: stated, README 113.
2. A gate whose parcel's work is absent is not run, and the run can pass: stated, 113–114.
3. The registry and `gates/run` itself are under no hash: stated, 114–116.
4. A gate's run on the parcel's work has no kept run to compare with: stated, 116–117.
5. The kept-run comparison masks a final time, a version line and trailing white space: stated, 117–120.
6. A file changed and changed back between two hash checks is not seen: stated, 120–121.
7. Setting `OPENPHY_IN_IMAGE=1` makes the host count as the image: stated, 121–123.
8. Only some of `.gitignore`'s rules are applied outside a git checkout: stated, 123–125.
9. A forged unittest summary with exit 0 is believed: stated, 126–128.
10. An argument with no `/`, `\` or file ending is not checked: stated, 128–129.
11. The refusal covers only what was found in the image's Python 3.12.3 (plus `.pyd`), and names differing only in case are not looked for: stated, 129–131.
12. The environment is checked once per run: stated, 131–132.
13. A text file with a binary name, or a NUL near its start, is not checked for line endings: stated, 132–134.
14. The command closes its process to others on Linux only: stated, 134–135.
15. Two `--jobs` tests do not show concurrency: stated, 135–139.
16. A part run gives no pass: stated, 39–41.
17. What the three defences leave (a gate's own children; a file written after a clearing): stated, 96–100.
18. Gates whose controls run together must not write the same files, and a gate registered later must be read for this: stated, 102–108.
19. Under `--jobs`, the output differs from a serial run where the walk stops: stated, 44–46.
20. The prefix not being inherited by a gate's own child processes is believed, not measured: a sentence added here. It is under "What is unverified" below.

WOC3's L1–L23, from my working notes:

| Limit | Ended |
|---|---|
| L2, L3, L21 | mended by D4 |
| L6 | mended by D5 |
| L7 | mended (the line, and D3) |
| L8 | mended by D1a |
| L9 | mended by D1c |
| L10 | mended by the prefix; the remainder stated at 96–100 |
| L11 | mended by D11 |
| L16 | mended, and stated |
| L17 | mended by D3; the remainder stated at 120–121 |
| L18 | mended by D8 |
| L1, L4, L5, L12, L13, L14, L15, L19, L20, L22, L23 | stated (L5 by a README sentence added this round) |

## D1–D12
Each break was run in the image (aibox 11:57–12:03). Each was caught by an `AssertionError` in the named test, and the run with no break passed.

| Decision | Done | Test | Break caught |
|---|---|---|---|
| D1a: the judge imports nothing from the tree | yes | `test_the_one_command_imports_nothing_from_the_tree` | D1a, the frame imported again |
| D1b: `-I -B -X pycache_prefix` on every child | yes; shown in the image | `test_a_compiled_file_written_again_and_again_during_a_run_is_never_read`, `..._by_a_process_one_of_the_leads_tests_left_running_is_never_read`, `test_every_python_child_of_the_one_command_runs_with_dash_i_and_dash_b`, `test_every_python_process_env_run_starts_runs_with_dash_i_dash_b_and_a_prefix_of_its_own` | D1b1–D1b6: the prefix dropped here or in the image, `-B` dropped in the image, one shared prefix, env/run's check without the flags, env/run's remote side without the flags |
| D1c: what loads in place of a source is refused | yes | `test_what_python_would_load_in_place_of_a_source_is_refused_before_anything_runs`, `..._at_every_clearing` | D1c1–D1c5: a `.pyc`, an extension module or a package not refused; no clearing at the start; no refusal before a control |
| D1d: README | yes | README 67–100 | — |
| D2: no gate dropped | yes | `test_a_gate_whose_directory_goes_during_its_last_control_is_a_failure_by_name` | D2 |
| D3: hashes taken again before each step and at the end | yes | `test_a_gates_tests_removed_after_the_registry_check_are_a_failure_by_name`, `test_a_gates_command_rewritten_after_the_registry_check_is_not_run`, `test_a_gates_files_or_pass_lines_changed_by_a_control_stop_its_next_control`, `test_a_gate_whose_files_change_in_its_last_step_is_a_failure_by_name_at_the_end` | D3a–D3e |
| D4: `check_controls` holds its words | yes | `test_a_controls_kept_run_is_judged_by_its_last_line_and_must_be_a_file_inside_the_tree`, `test_a_controls_command_names_files_inside_the_tree_only`, `test_a_controls_name_is_not_blank_and_not_another_controls`, `test_a_control_whose_script_is_outside_the_tree_is_not_run_and_the_run_does_not_pass` | D4a–D4j (D4a is WOC3's plant) |
| D5: all tests skipped, or none, is a FAIL | yes | `test_tests_of_which_every_one_was_skipped_are_a_failure` | D5 |
| D6: under `--jobs`, no control starts after a failure to clear | yes | `test_with_jobs_no_control_starts_after_a_clearing_has_failed` | D6a, D6b |
| D7: `steady()` | yes | `test_a_kept_runs_comparison_masks_a_final_time_a_version_line_and_trailing_space_only` | D7a, D7b |
| D8: `--hash` alone | yes | `test_hash_with_any_other_option_is_refused` | D8 |
| D9: WOC3's W1, W2, W3 | yes | `test_a_failure_to_clear_before_the_leads_tests_is_a_failure_and_they_are_not_run`, `test_a_failure_to_clear_before_a_gates_own_tests_is_a_failure_and_they_are_not_run`, `test_a_gate_whose_directory_goes_after_the_registry_check_is_a_failure_by_name` | W1, W2, W3 |
| D10: limits in the README | yes | README 113–139 | — |
| D11: env/run flags only | yes | (D1b's env/run test) | D1b5, D1b6 |
| D12: the rest of `tests/` | yes, except TR4's three | see below | — |

## What the experiment found, and the prefix result
Measured in the image's Python 3.12.3:
- **The prefix works:** with `-X pycache_prefix`, a forged `__pycache__` file is never read, even while a forger process keeps rewriting it. Python alone does read it (the test's precondition).
- **Loaded in place of a source, prefix or not:**
  - a bare `.pyc`;
  - a package directory beside `mod.py`;
  - an extension module beside `mod.py` (`.cpython-312-x86_64-linux-gnu.so`, `.abi3.so`, `.so`).
- **Not loaded in place of a source:** a `.pyc` beside its source, `.pyo`, an `opt-` file, `.pth`, `.pyw`, a `.zip`, an empty directory.
- **Cost:** about +0.16 s per process start and +0.58 s when numpy is imported. `test_run.py` now takes about 15–18 minutes, against about 10 before.

## env/run lines changed (D11)
- **Lines 123–126:** a new `python_in_image()` returning `["python3", "-I", "-B", "-X", "pycache_prefix=/tmp/openphy-pycache-" + <random hex>]`.
- **Lines 131 and 133:** `--check` and `--write-manifests` now use `python_in_image() + ["env/inside.py", ...]`.
- **Line 212:** the remote side's `subprocess.call` now has `-I -B -X pycache_prefix=<d>-pycache`.
- **Line 213:** that prefix directory is also removed.
- **Line 231:** the ssh side now runs `python -I -B -X pycache_prefix=%s-pycache -c ...`.

## Runs (all in the pinned image on aibox)
**`tests/test_run.py` on the final tree:**

| Run | Time | Last lines |
|---|---|---|
| run4 | 13:40–13:55 | `Ran 128 tests in 870.080s` / `OK` |
| run5 | 13:55–14:10, on a8a96bf's content | `Ran 128 tests in 904.678s` / `OK` |

Both runs have the same 128 names, the same as the earlier runs on 0d868ec. None was skipped.

**The whole of `tests/`:**

| Run | Commit | Time | Last lines |
|---|---|---|---|
| First | 0d868ec | 12:40–13:09 | `Ran 672 tests in 1779.308s` / `FAILED (failures=5, skipped=2)` |
| Second | 55f4945, after the merge | 13:12–13:40 | `Ran 672 tests in 1689.835s` / `FAILED (failures=4, skipped=2)` |
| `test_refusals_run.py` alone (the only file changed since) | a8a96bf | 14:10–14:21 | `Ran 107 tests in 637.306s` / `FAILED (failures=2)` |

- **The three known failures (TR4's, not mended by me):**
  - `test_an_argument_it_does_not_know_gives_exit_code_2_and_the_usage`: the third round's usage line.
  - `test_controls_are_not_run_unless_asked_for`: c-fail's kept run ends with `GATE M: PASSED`.
  - The harness's `test_the_list_as_it_stands_...`: 26 by-hand entries not applying. They are the same 26 as before this round; after my mends below, `mutate.py list` shows the same NOT APPLIED list.
- **The two this round staled, now mended:**
  - `test_a_pycache_and_a_compiled_file_beside_its_source_are_gone_after_a_gate_has_been_run` no longer plants `tests/stray.pyc`, which is now refused by design. It keeps its name in case TR4's branch refers to it.
  - `test_a_compiled_file_is_not_cleared_when_no_gate_is_run` was renamed `test_a_compiled_file_is_cleared_before_anything_is_run_even_when_no_gate_is_run`. It now holds that the file is removed, named in the FAIL, and that the exit code is not 0.
  - Both pass on a8a96bf.
- **Harness entries:** nine by-hand entries in `tests/fixtures/refusals/mutate.py` that this round staled were mended (marked "(OC4: text mended)"), and one NOT_LISTED entry was reworded.
- **The two skips** are in `test_env` and `test_p0a` and are not this round's.
- **Bookings:** B1092 and B1101 were released. The ledger entry was appended at 14:21:39.

## Where the brief did not fit the code
- Real registry controls pass stub directories as arguments, so an argument may name a directory inside the tree. The script and the kept run must still be regular files.
- D6 makes `--jobs` output differ from a serial run where the walk stops. Two `same_either_way` tests now compare with that difference allowed (`stops=True`), and the README (44–46) and usage text say so.
- In the image, `gates/run` cannot make the prefix directory itself. It names a fresh one under the container's `/tmp`.
- The clearing had been walking `third_party/`. Fetched directories are now skipped entirely; their manifests hold them.
- The tree was listed before the first clearing. It is now listed after.
- A gate with no tests directory now gets an ok line rather than a note, because a note would change the note counts.
- A control whose script is outside the tree is now not run.
- A `.pyc` outside a `__pycache__` is refused even beside its source, which staled two refusal tests.
- `test_run.py` now takes about 15–18 minutes instead of about 10.

## What is unverified
- Whether `-X pycache_prefix` is inherited by a gate's own grandchild processes. My probe of it had a quoting error, so this is believed, not measured. The README states only that those children do not get these flags from the command (96–98).
- The whole of `tests/` was not run on a8a96bf itself. It ran on 55f4945, and the one file changed since, `test_refusals_run.py`, was run again on a8a96bf.
- The real tree's `--no-tests` run on the desktop (exit 3, no FAIL, no `__pycache__`) was on 0d868ec, not on the merged tree.

Outputs are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\OC2\`: `oc4-all.txt`, `oc4-all2.txt`, `oc4-run4.txt`, `oc4-run5.txt`, `oc4-refusals-run.txt`, `oc4-breaks.txt` and `oc4-probe.txt`.
