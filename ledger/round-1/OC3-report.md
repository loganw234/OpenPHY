Saved by the lead from OC3's message of 2026-12-10 (saved at 08:02 by the machine's clock, within a few minutes of its
arrival), word for word, by a script from the session's transcript. OC3 is the one command's writer in its third
round (brief-OC3.md, on one-command-2); this is its report at the stop before the quiet window, with work left.

# OC3 report: the one command, third round

Most of A to G is done and committed. Every break I made of this round's code fails a named test. One thing is not done: the whole of `tests/test_run.py` has not been run on the final tree. That run takes about 10 minutes and would have ended too close to 08:15, so it is the first job after the quiet window. B and the limits list are only partly done.

## Commits and the merge

- **Merge:** `git merge seam-5` (3358a72) was a fast-forward, with no conflicts.
- **f99e8eb:** this round's changes to `gates/run`, `README.md` and `tests/test_run.py`.
- **5aa0d7e:** the test for a file that appears during removal, mended so that it catches the missing retry.
- The working tree is clean. My aibox booking B1028 was released at 08:01, and nothing of mine is running.

## The four plants are absent from my tree

| Finding | What my tree has |
|---|---|
| 1 | `gates/run:788` is `except FileNotFoundError:` (not `except OSError:`) |
| 2 | `gates/run` `run_gates` has `len(chosen) > 1` |
| 4 | `tests/test_run.py` has `self.assertEqual(max(most for most, mine in seen.values()), want, …)` |
| 7 | `README.md:41` says "counts as not run" |

## The refusal harness

`mutate.py list` gave these counts before and after my changes:

| | By hand | Of which in `gates/run` | Manual not applying |
|---|---|---|---|
| Before | 137 | 62 | 25 |
| After | 137 | 62 | 26 |

One quoted line moved:

| Harness entry | Old text | New text |
|---|---|---|
| run_one: compiled files are cleared before a gate is run | `'    clear_bytecode()\n    cmd = PY'` | `'    cleared()\n    cmd = PY'` |

I searched the harness for every other text I changed (`re.match`, `isdir`, `CONTROLS_RUN`, `control_set`, `--hash`, `run_tests`, `fn(*args)`, `replay`). None is quoted.

## A to G

- **A (a compiled file that cannot be removed): done.** A new `cleared()` wraps the clearing. Any error other than "already gone" becomes a FAIL line that names the path and the error, for example `FAIL  gates: compiled files could not be cleared: <path>: Permission denied`. The run exits 1 with no traceback, and the walk stops, so no control of that gate or a later one runs. This applies to the clearing before controls, before a gate's own tests and before the lead's tests. The docstrings and the README say this. Each case is made with a patched `os` function or a real link, never a race:
  - a file that cannot be removed;
  - a directory whose file cannot be removed;
  - `rmdir` refused;
  - a directory that cannot be listed;
  - a directory that never empties: it is left, and the run goes on (its own test);
  - a symlinked `__pycache__` and a dangling `.pyc` link: both links go and the target stays (its own test, Linux only).
- **B (tests named for a race must show the race happened): partly done.** The three clearing tests under `--jobs` now prove that M's and A's first controls ran at the same time, and fail otherwise. Both breaks fail all three: `len(chosen) > 2` and `max_workers=1`. Two named tests are left without this proof: "a selection can never give a pass" and "the environment is asked once".
- **C (a whole run can pass while a gate's controls never ran): done.** No registered gate is dropped any more for what is on the disk. A gate whose directory has gone at its turn gets a FAIL line by name, for its controls, its own tests and the gate itself, and is not counted as run. The test has the lead's tests rename `calib/gate` while they run. It covers `--controls`, `--controls --jobs 3`, `--controls=M,A,X,D --jobs 2`, `--controls=X` and a plain run; every one exits 1 and none ends "all checks passed".
- **D1 (compiled files beside the lead's tests): done.** The tree is cleared before the lead's tests. The test plants a compiled file of a passing version beside a failing test.
- **D2 (compiled files between gates under `--jobs`): stated as a limit.** The README now says that one gate's control can leave a compiled file that another gate's control, running at the same moment, imports. So a run that decides anything is made with `--jobs 1`.
  - A design that would close it, not built: give each control process its own `-X pycache_prefix=<build/pycache/<gate>-<n>>` on the command line, which still applies under `-I`, emptied before the control runs.
  - It would not cover child processes that a gate starts itself (gate A's `write_profile.py`), nor a gate that passes its own `-X`.
- **E (each control's entry checked in a plain run): done.** A new `check_controls` runs in every registry check, with or without `--controls`. It gives one FAIL line per fault, by gate and control. It checks:
  - the control has a name;
  - the command is a list of words, and its script and every argument written as a path exist;
  - `must` is `pass` or `fail`;
  - the kept file exists and its last line is the verdict that `must` calls for.

  The real registry passes all of this. Six cases are tested. Two existing tests now expect "2 FAILED", because a deleted `command` is also named by the registry check.
- **F (tests the verifier's breaks went through): done.**
  - The appearing file is injected by a patched `rmdir`, with no race. The test now looks right after the first clearing, so taking the retry out fails it every time.
  - The symlink test checks that the target's file is still there afterwards.
- **G (smaller things): done.**
  - `--jobs 10000` is refused with "N is at most 9999", and `--jobs 0002` with "a number with a leading zero is refused; write it without".
  - `$` is replaced by `\Z` in the `--jobs` pattern, so `--jobs "2\n"` is refused. The only other patterns in `gates/run` (in `steady()`) read gate output, not an argument.
  - The usage now has three lines and shows `[--jobs N]`.
  - `--hash` with `--controls` (with or without ids) is refused with exit 2, and only the refusal is printed. There is a test.

## Runs

| Where and when | What | Last lines |
|---|---|---|
| aibox, 07:44:33 to 07:45:05 | the G and D1 tests (7) | `Ran 7 tests in 27.516s`, `OK` |
| aibox, 07:46:46 to 07:56:52 | the whole file on the tree as of 07:46 | `Ran 101 tests in 602.634s`, `FAILED (failures=2)` |
| aibox, 07:57:10 to 08:01:29 | the breaks script, then the two mended tests | see below |
| aibox, 08:01:36 to 08:01:52 | the mended F test, and the F1 break | `none`: passed; F1: failed by name |
| desktop, 07:57 | `python -I -B gates/run --no-tests` | exit 3, `part run (the tests were not run): no pass given (5 notes)`, no FAIL |

- The two failures in the whole-file run were the tests that expected "1 FAILED". They now expect "2 FAILED", and they passed on their own: `Ran 2 tests in 21.215s`, `OK`.
- In the breaks run, all 12 of this round's tests passed on the mended code.

**Breaks and the test that caught each:**

| Break | Caught by |
|---|---|
| D1: no clearing before the lead's tests | `test_a_compiled_file_cannot_stand_in_for_one_of_the_leads_tests` |
| E: no entry check | `test_a_controls_entry_is_checked_in_a_plain_run` |
| C1: the `isdir` filter put back in the walk | `test_a_gate_whose_directory_goes_after_the_registry_check_is_a_failure_by_name` |
| C2: gate tests skip a missing directory | the same test |
| G1: cap and leading zeros not named | `test_a_number_of_jobs_that_is_not_one_or_more_is_refused` |
| G2: `$` for `\Z` | the same test |
| A1: the error not turned into a FAIL line | `test_a_compiled_file_that_cannot_be_removed_is_a_failure_by_name_and_no_control_runs_after_it` |
| A2: every error swallowed (the planted form) | the same test |
| F1: no retry | `test_a_file_that_appears_while_its_directory_is_removed_is_removed_on_the_next_try` (after the test's mend; it went through before) |
| F2: a symlinked `__pycache__` followed | `test_a_symlinked_pycache_is_removed_and_never_followed` |
| B1: `len(chosen) > 2` | all three `--jobs` clearing tests |
| B2: `max_workers=1` | the same three |
| G4: `--hash` allowed with `--controls` | `test_hash_with_controls_is_refused_and_prints_nothing_else` |

## Limits (my list, and where each ended)

| # | Limit | Where it ended |
|---|---|---|
| 1 | A part run gives no pass | stated, README line 39 |
| 2 | Under `--jobs`, a compiled file can pass between gates running at once | stated, README line 56 (added) |
| 3 | What each gate writes in the tree is read from its code, not enforced | stated, README line 60 |
| 4 | A gate registered later must be read for the same before it runs with others | stated, README line 65 |
| 5 | The registry is read once; the gates a run owes are those of that reading | stated, README line 47 (added) |
| 6 | The environment is checked once a run | stated, README line 44 |
| 7 | A kept run is compared with times and tool versions taken out | not yet gone through |
| 8 | Within one control, a gate's own child processes may write and read compiled files (gate A) | not yet gone through |
| 9 | The check for text files decides "binary" by file type or a NUL byte | not yet gone through |

## Left for after the quiet window

- The whole of `tests/test_run.py` on 5aa0d7e, on aibox.
- B for the two tests still without proof of running at once.
- Limits 7 to 9.

## Unverified

- The whole file passing on the final tree. Every test changed since the 07:46 run has passed on its own, but they have not been run together.
- The symlink test only runs on Linux, so it ran inside the image only.

My ledger is `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\OC2.md`. The breaks script is `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\OC2\oc3_breaks.py`, and its outputs are `oc3-breaks.txt` and `oc3-breaks-f1.txt` in the same folder.
