Saved by the lead from OC2's message of 2026-12-10 (saved at 06:03 by the machine's clock, within a few minutes of its
arrival), word for word, by a script from the session's transcript. OC2 is the writer (Opus) of the mend to the one
command's two new options after verifier WOC. Not yet read against its tree when saved.

# OC2 report: the one command's options mended

## Result

The commit is **54ce31e** on branch `one-command-2` (cut at a202cda), in `C:\Users\logan\source\repos\OpenPHY-parcels\OC2`. The working tree is clean.

The whole of `tests/test_run.py` passes on aibox (pinned image, Python 3.12.3, 05:52:59 to 06:01:59). Its last lines are **"Ran 97 tests in 538.701s" / "OK"**. I booked the aibox runs as B1009 and released it at 06:02.

The baseline was already failing before I changed anything. The same file on the unchanged tree gave "Ran 91 tests in 541.201s", "FAILED (failures=16)":
- **8 failures** were because gate D is registered here (four ids, not three).
- **8 failures** in `TheOneCommand` were because gate M is registered `in_image` (since 0f534c5). Its made-up controls asked for the environment check, which a copy refuses.

I fixed both inside `tests/test_run.py`: four gates throughout, and `in_image = False` in the five places that give M made-up controls.

## The planted errors: none of the four is in my tree

- **Finding 1:** absent. The line is `ThreadPoolExecutor(max_workers=jobs)`.
- **First half of finding 3:** absent. `CONTROLS_RUN.append` comes after the gate's whole set.
- **Weakened assertion:** absent. My tree asserted "PART RUN: the controls of gate M were run; the controls of gates A, X were not run", not the weakened form. That test is now replaced by point 4's test.
- **Finding 4:** absent. The README says "in the registry's order".

## The eight points

1. **Registry read once: done.** `selected_ids` keeps its one reading, and a new `registry()` returns it. `check_registry` and `reg0` in `main` use that reading. "Not run" comes from the ids of the same reading the walk is given.
   - Test: `test_a_gate_registered_after_the_selection_was_checked_cannot_turn_a_part_run_into_a_pass`.
   - In it, a driver rewrites `gates/parcels.json` just after the selection is checked, adding a whole registered gate F1. It runs with `--jobs 1` and `--jobs 3`.
   - Now the run exits 1, with "FAIL  registry: there is a gate at cells/ring/gate and no registered parcel owns it".
   - With a second reading (break 1) the test fails.

2. **Clearing under `--jobs`: done.** Each gate's thread now clears before every control, the same as a serial run; the single up-front clear in `at_once` is gone. The new `remove_quietly` makes it safe:
   - A file or directory already gone when it is reached is not an error.
   - A `__pycache__` that cannot be removed because a file has just appeared in it is emptied and tried again, three tries in all. If it still cannot be removed it is left, and the next clearing (before the next control) removes the new file.
   - Any other error is raised, as before.
   - I found no run that the new clearing breaks.
   - Tests:
     - `test_with_jobs_the_tree_is_cleared_before_every_control_as_in_a_serial_run`: M's first control plants a forged compiled file that M's second control would load.
     - `test_with_jobs_two_gates_clear_the_tree_at_the_same_time_many_times_without_an_error`: M and A, 12 controls each, every control writing compiled files in 160 places.

3. **`--jobs N` uses N: done.** `test_jobs_n_runs_the_controls_of_n_gates_at_once_and_never_more` names M, A and X, and the controls themselves count how many are running. With `--jobs` 2, 3 and 1 the most seen at once is exactly 2, 3 and 1, and one gate never has two controls running at once.

4. **Gate stopped part-way: done.** `test_a_selected_gate_whose_controls_stopped_part_way_is_named_as_not_run_wherever_it_stands` names all four gates and stops each of M, A, X and D after its first control. It runs serial, with no `--jobs`, and with `--jobs 4`, and asserts the PART RUN line whole every time, including "the controls of gate D were not run" when the last gate stops.

5. **`--jobs` refused where no controls run: done.** Without `--controls`, or with `--hash`, `--jobs` is refused before anything runs, with exit code 2. The message says why, for example "…and without --controls no controls are run; give it with --controls or --controls=ID[,ID...] only". The help now says "N is a whole number from 1 to 9999".
   - Test: `test_jobs_where_no_controls_run_is_refused_before_anything_runs`.
   - The cap is checked by `--jobs 10000` being refused and by the help text.

6. **The lock: kept, with a test.** `test_two_threads_that_ask_the_environment_at_once_ask_it_once` has two threads ask for the environment check at the same moment through a driver; the made-up check takes half a second and must run once. It fails with the lock removed.

7. **README: done.** The paragraph now says:
   - when compiled files are cleared: before every run of a gate, each control included, and before each gate's own tests; under `--jobs`, in each gate's thread, with the tolerance above;
   - **M** writes nothing in the tree;
   - **A** writes `build/gate-A/` and `tools/profile/gate/stubs/<stub>/__pycache__/` (from the stub's `liberty.py`), because it runs `write_profile.py` without `-B` (`tools/profile/gate/check.py:575`). `build/sim/gateA_*` is written only in check 6, which the controls leave out;
   - **X** writes `build/gateX/` only;
   - **D** writes nothing in the tree (its scratch is a temporary directory outside it).

8. **Breaks: all caught by name.** The script is `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\OC2\oc2_breaks.py` and its output is `...\scratchpad\OC2\breaks.txt`. It ran 8 tests per break; the mended code failed none.

| Break | Caught by |
|---|---|
| 1 registry read again by `check_registry` | `test_a_gate_registered_after_…` |
| 2a threads do not clear | `test_with_jobs_the_tree_is_cleared_before_every_control…`, `test_with_jobs_a_compiled_file_still_cannot_stand_in…` |
| 2b clearing as before (`shutil.rmtree`, `os.remove`) | the churn test, plus three others: `test_with_jobs_a_compiled_file_still…`, `test_jobs_n_…`, `test_a_selected_gate_…part_way…` |
| 2c a file already gone is an error | `…cleared_before_every_control…`, the churn test, `…part_way…` |
| 2d a directory a file appeared in is an error | the churn test |
| 3a `max_workers=len(chosen)` | `test_jobs_n_runs_…` |
| 3b `max_workers=1` | `test_jobs_n_runs_…` |
| 4 gate named as run before its set has run | `…part_way…` |
| 5 the `--jobs` refusal removed | `test_jobs_where_no_controls_run_is_refused…` |
| 6 lock removed | `test_two_threads_that_ask_the_environment…` |

The verifier's three uncaught breaks, run again on my tree:
- **Threads clearing:** that is now the mended code. Its inverse (2a) is caught.
- **Lock removed:** caught (6).
- **`max_workers`:** my tree already has the fix. The planted `len(chosen)` (3a) is caught.

## Lines of `gates/run` that raise, refuse, fail or decide an exit code

- **Added** in `options()`:
  `if jobs is not None and (selection is None or "--hash" in flags):` / `raise Refused("--jobs sets how many gates' controls run at the same time, and %s; give it with --controls or "` (the message continues over two more lines).
- **Added** in the new `remove_quietly`:
  `if exc.errno not in (errno.ENOTEMPTY, errno.EEXIST):` / `raise`.
- **Removed** from `clear_bytecode` (both could raise):
  `shutil.rmtree(os.path.join(base, "__pycache__"))` and `os.remove(os.path.join(base, name))`, each followed by `removed += 1`. They became `removed += remove_quietly(...)`.
- **Changed** in `selected_ids`, inside its try that refuses:
  `registered = [p["id"] for p in read_json("gates/parcels.json")["registered"]]` became `reg = read_json("gates/parcels.json")` / `registered = [p["id"] for p in reg["registered"]]`.
- **Changed** (these feed the failure checks):
  `reg = read_json("gates/parcels.json")` became `reg = registry()` in `check_registry`;
  `reg0 = guard("gates/parcels.json", read_json, "gates/parcels.json") or {}` became `reg0 = guard("gates/parcels.json", registry) or {}`.

Other changes, none of which raise or decide an exit code:
- `import errno` added and `import shutil` removed.
- The `clear` parameter dropped from `run_one` and `control_set`; `run_one` now always calls `clear_bytecode()`. The old lines were `if clear:` / `clear_bytecode()`.
- The `clear_bytecode()` call in `at_once` removed, and its submit call no longer passes `False`.
- `REGISTRY.append(reg)`, `REGISTRY = []` and `def registry()` added.
- The help text and docstrings updated.

## Where the brief did not fit

- **Gate X runs its child processes with `-B` in this tree** (`calib/gate/check.py:475`, since GX4). The verifier's copy had the older line without it. So only gate A's child runs without `-B`, and the README says exactly that.
- **The test file was failing at the seam** (16 of 91) for reasons outside the options: gate D registered, gate M moved into the image. I mended those tests in `tests/test_run.py`.
- **I kept the lock and tested it rather than removing it.** `at_once` asks for the environment check before any thread starts, so the lock can only be shown working in a direct two-thread test.

## Unverified

- Breaks 2b, 2c and 2d are caught through real races. Each was caught on its one run, so I believe the catch is very likely but not certain.
- What each gate writes in the tree was read from code. No real gate's controls were run under `--jobs`.
- The whole file now takes about 9 minutes (541 s even at baseline, against the verifier's 87 s on three gates). I did not look into why.

My ledger is `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\OC2.md`.
