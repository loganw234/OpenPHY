Saved by the lead from TR3's message of 2026-12-10 (saved at 07:38 by the machine's clock, within a few minutes of its
arrival), word for word, by a script from the session's transcript. TR3 is the mender of the refusal tests and their
harness (brief-TR3.md), in worktree TR3 on branch tests-refusals-3.

# TR3 report: the refusal tests and the harness that removes refusals

## Where the branch stands
- **Branch:** `tests-refusals-3` in `C:\Users\logan\source\repos\OpenPHY-parcels\TR3`. It is cut at **a202cda** and I have not merged seam-5.
- **Head:** **ea2ed22**. The worktree is clean.
- **Commits:**
  - 10e3455: the main mend.
  - 83df290: the test copy's `run` now passes its environment on.
  - 4b28e0b: breaks B9, B10 and B13 mended.
  - 7bfa918: a test for AR618.
  - 5d4fdf4 and ea2ed22: a test for H26 and H27.
- Every commit ends with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. Commit 10e3455 says that `removal-run-da85df4.txt` is removed.
- **Booking:** B1007 was released at 07:37. Nothing of mine is running.
- **Ledger:** `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\TR3.md`.

## The nine failing tests of `test_refusals_run` (your message)
- **The cause:** the registry now marks gate M `"in_image": true`. The tests' made-up copy of M kept that mark, so the run asked for the environment check, and a copy refuses that check under `OPENPHY_NO_DOCKER`.
- **The fix:** in the test file only, `gate_copy` now drops M's `in_image`. A test that wants M in the image sets the mark itself. I did not change `gates/run` or the real registry.
- Gate D being a fourth registered gate does not affect this file.
- **Result:** the whole module passes on the unbroken tree on aibox: 105 tests at 83df290. All nine you named pass, for this reason.
- **All refusal tests together**, on aibox at ea2ed22: `Ran 257 tests in 443.124s`, `OK`.

## What changed
- **The harness, `tests/fixtures/refusals/mutate.py`:**
  - The tests run without `-f`. Each test's result is read by name from a file the runner writes, so nothing a test prints can pass for a result.
  - **CAUGHT** means a test that passed on the unbroken tree now fails.
  - An unloaded module (UNLOADED) and an error that names no test (UNNAMED) each get a word of their own.
  - A worker that dies gives its removal DIED. Anything left in the queue gets NOT RUN. The total is checked against the number chosen, and any shortfall is counted as LOST.
  - The unbroken run includes the harness's own tests.
  - A CENTRAL list (now 26 entries) names the test that must fail for a removal.
  - `--out` begins with the date, the machine, a tree hash and the unbroken run, and ends with "N of M caught".
  - `--prior` and `--survivors-of` refuse a record of another tree.
  - New options: `--ids`, `--names` and `--with-gates-run`.
  - `list` and `run` both refuse two removals of one text, and name both.
- **Tests:**
  - `tests/test_refusals_harness.py`: 36 tests.
  - New tests in `test_refusals_run.py`. Five cover judge_tests: stops before its count, says OK but exits non-zero, a count of none with OK after it, exits zero with a count and no OK after it, and an atexit case. Others cover:
    - the overlap check in both directions;
    - the environment check made before a gate is run, shown with a mark file;
    - the line-929 condition: a whole run, `--no-tests`, `--no-tests --gate-tests`, and inside the image;
    - a registry that cannot be checked;
    - AR618.
  - F8 and F9: the NaN-range test and the walk test were renamed or re-worded.
- **The breaks, `tests/fixtures/refusals/breaks.py`:** 24 breaks. The heads of the harness and of each test file were rewritten.

## The by-hand list on my tree
- **Counts from `list` on my tree:** 316 removals, 316 distinct texts, 26 central, none refused, 0 not applied.
- **By-hand entries by file:** gates/run 62, spec/budget.py 34, spec/pad.py 13, env/run 10, spec/profile.py 8, spec/extractors.py 6, sim/spice.py 4.
- **Three places are not listed, each with a sentence in the file:** a gate with no tests directory, `filter="data"` in env/run, and `steady()`.
- The by-hand lines that quote budget code apply on my tree. I did not check them against seam-5.
- **The four planted errors:**
  - H03 is not identical to H01: it keeps `proc.returncode == 0`, while H01 keeps `last == v["passed"]`.
  - Break B3 (the exit-code assertion) is caught.
  - I did not "mend" any planted error.
  - F2 and the first point of F9 are not in my files.

## Runs: where each ran and its last lines
All runs were on aibox in the pinned image unless marked desktop.

**Baseline: `tests/test_run.py` on unbroken a202cda**
- Last lines: `Ran 91 tests in 498.269s`, `FAILED (failures=16)`.
- Causes:
  - Eight tests in TheOneCommand leave M's in_image set.
  - Eight tests in SomeGatesAndManyAtOnce expect three gates and now see four, D being the fourth (`['M', 'A', 'X', 'D'] != ['M', 'A', 'X']`).
- That file is outside my brief, so every gates/run removal run of mine used `--tests new`.

**Before: the new tests absent, gates/run, 13 removals**
- Last lines: `TOTAL {'SURVIVED': 10, 'CAUGHT': 2, 'TIMEOUT': 1} of 13 chosen`, `2 of 13 caught: NOT ALL`.
- SURVIVED: AR588, AR590, H13, H14, H16, H24, H25, H72, H74, H75.
- CAUGHT: H05, H12.
- TIMEOUT: H15, after 1800 s.

**After at 83df290: gates/run, 42 removals**
- These were the removals I wrote tests for, the by-hand entries I mended, and the F7 removals.
- Last lines: `TOTAL {'CAUGHT': 35, 'SURVIVED': 6, 'TIMEOUT': 1} of 42 chosen`, `35 of 42 caught: NOT ALL`.
- Every removal that survived before is now CAUGHT, except H15.
- New survivors: AR618, H26, H27, H59, H60, H61.

**Follow-up runs**
- AR618 with its new test at 7bfa918: `1 of 1 caught`.
- H26 and H27 with their new test at ea2ed22: `2 of 2 caught`.
- H14, H15 and H16 with `--names` on their three tests: `3 of 3 caught`. On the whole module H15 times out, because every copy then runs every gate's own tests.

**The other files' removals, after (all at 10e3455):**

| File | Removals caught |
|---|---|
| spec/profile.py | 52 of 52 |
| spec/extractors.py | 17 of 17 |
| sim/spice.py | 9 of 9 |
| env/run | 17 of 17 |

**Pad and budget, before (old harness) and after**

| File | Before | After |
|---|---|---|
| spec/pad.py | `TOTAL {'CAUGHT': 21} of 21`, `21 of 21 caught` | `TOTAL {'CAUGHT': 21} of 21 chosen`, `21 of 21 caught` |
| spec/budget.py | `TOTAL {'CAUGHT': 58} of 58`, `58 of 58 caught` | `TOTAL {'CAUGHT': 58} of 58 chosen`, `58 of 58 caught` |

**Breaks**
- At 10e3455 the breaks scored `21 of 24`.
  - B9 and B10 were MISSED. The DIED and NOT RUN lines were still printed and only the TOTAL lost them, and no test read TOTAL.
  - B13 was MISSED because the break broke nothing. `unittest.main` ignores `-f` when it is given a runner object rather than a class.
- Fixed in 4b28e0b: the tests now check TOTAL, and B13 sets `failfast` on the runner itself.
- At 4b28e0b: `24 of 24 breaks caught by the tests named for them`, `exit 0`.
- The breaks were also run once on the desktop for 58 s (24 of 24), which stretches "scripts of seconds".

## The command for the whole run (not run by me)
```
OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I tests/fixtures/refusals/mutate.py run --with-gates-run --tests all --workers N --out build/removal-run-<commit>.txt
```
- **It will stop with NOT CLEAN as things stand**, because `tests/test_run.py` does not pass on the unbroken tree. Until that file is mended, use `--tests new`.
- **Estimates:** 142 removals are in gates/run and 174 in the other files, about 15 minutes at one worker. Each gates/run removal takes about 580 s with `--tests all` (test_run about 500 s plus test_refusals_run about 80 s), or about 80 s with `--tests new`.

| Workers | `--tests all` | `--tests new` |
|---|---|---|
| 2 | about 11.5 h | about 1.6 h |
| 3 | about 7.7 h | about 1.1 h |
| 4 | about 5.8 h | about 0.9 h |

- These assume time falls in proportion to the workers. That is unchecked, and aibox's load this morning argues against it.

## For the lead (code outside my files)
- **`tests/test_run.py`:** 16 tests fail at a202cda. You say they are mended on the seam.
- **F8, `spec/profile.py`:** the finiteness check in `Quantity` is never reached for NaN in a range, because the order check refuses it first. The suggested change is to check finiteness before order in `Quantity.__init__`.
- **F9:** the shared words in `test_p0a` are outside my files and unchanged.
- **The old kept runs (sb) have no tree line**, so `--prior` refuses them.
- **The record header:** the machine line shows a container id, and the date is in the container's timezone (+01:00).

## What is not done or not run
- **H59, H60 and H61 have no tests yet.** They are the removals that leave a gate's line, a FAIL message or an ok message unescaped.
- **H15 is caught only by a run limited to its test.** On the whole module it gives TIMEOUT.
- **No before/after run for some of the new tests.** The registry-cannot-be-checked tests and the inside-the-image test were not run with a removal before and after, apart from the ones covered above (H12, H13, H75).
- **The whole removal run** is left to you, as the brief requires.
- **No work on seam-5** was done.

The run outputs are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\TR3\`:
- `baseline-test_run.txt`
- `before-run.console.txt`
- `before-budget-pad.console.txt`
- `after-run.console.txt`
- `after-small.console.txt`
- `after-budget.console.txt`
- `after-breaks.console.txt`
- `after2-breaks.console.txt`
- `after-h15.console.txt`
- `after3-ar618.console.txt`
- `after4-h26.console.txt`
- `after4-refusals-all.txt`
