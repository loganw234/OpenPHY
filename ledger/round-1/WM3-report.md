Saved by the lead from WM3's message of 2026-12-10 (saved at 06:10 by the machine's clock, within a few minutes of its
arrival), word for word, by a script from the session's transcript. WM3 is the verifier (Opus) of gate M after its
third round, on a planted copy (key-WM3.md, hashed before the copy was made).

# WM3 report: gate M after its third round

**Verdict: do not use the gate as it stands.** The new step-limit line rounds the measured move before it compares it with the limit, so a model that moves half a step too far passes. The tree as delivered also fails three of its own tests, and the break harness still lets one of VD's four breaks through.

Where the runs happened: every run went to aibox through `env/run` in the image, one process at a time, between 13:02 and 14:08 CET (05:02 to 06:08 local). The aibox time was booked as B0998 and has been released. On the desktop I ran only `gates/run --hash` and `breaks_gate_m.py --list`. `tree\` is unchanged: no file in it is newer than VD-report.md. My scratch copies are `work\s` (an exact copy plus `wm3\`) and `work\f` (the same with `round()` taken out of `step_line`, plus `orig\`, which is the tree's gate as given). Outputs are in `work\A_tests_tree.txt`, `B_steplimit.txt`, `B2.txt`, `C_harness.txt`, `D_self.txt` and `E_controls.txt`.

## Findings, most serious first

**1. The step-limit line rounds the move, so up to half a step too much passes.**
- **Where:** `model/gate/check.py:326`, `good = round(moved) <= limit + slack`.
- **What the documents say instead:** the README (the row for check 3b, and lines 152 to 160) and `authority.json` `step_limit_note` both say the move must be at most the limit "plus a millionth of a step".
- **Evidence:** `work\s\wm3\steplimit2.py` drives the tree's own `check_3b` with a phase that follows the input on the grid of codes. At the paper's jitter level, with the spread off, one UI is moved by k steps:
  - k = 2.4: `PASS 3b the code's step limit: ... moved at most 2.400000 steps ... the setting allows 2`
  - k = 2.5: `PASS ... moved at most 2.500000 steps`. Python rounds 2.5 down to 2.
  - k = 2.6: `FAIL`.
  - The same models against `check.py` with `round()` removed: all three FAIL.
- **In 3c (limit 1):** any move up to 1.49 steps passes.
- **Consequence:** wrong work passes, and the README is false. **Measured.**
- **How it got in:** the harness break "step limit: not held" looks for the text `good = moved <= limit + slack`, which is no longer in the file. So this line was changed after the break list was written, and the registered hash `5dd70573…`, which matches the tree, was taken after the change.

**2. The tree fails its own tests, so the writer's "111 of 111" cannot hold for this tree.**
- **Evidence:** `python3 -I -B -m unittest discover -s tests -p test_gate_m.py -t .` gave `Ran 93 tests ... FAILED (failures=3)`. The three are:
  - `test_3b_gives_the_arithmetic_a_millionth_of_a_step_and_no_more`
  - `test_3b_holds_the_step_limit_at_every_level_of_jitter_and_only_there`
  - `test_3b_holds_the_step_limit_over_an_update_and_not_only_from_one_bit_time_to_the_next`
- Each fails because a move of 2.001 or 2.5 steps passes the line: `PASS 3b the code's step limit: ... moved at most 2.500000 steps`.
- **Harness on this tree:**
  - `breaks_gate_m.py --list` gives `NOT ONCE step limit: not held (found 0 times)`, `111 breaks, 1 whose text is not found once`.
  - Running it on this tree stops at once: "the tests do not pass on the unbroken checker", exit 2.
- **Consequence:** the registered gate does not pass its own tests. **Measured.**

**3. One of VD's four breaks is still not caught.**
- **The break:** "1a: crossing at -6 dB (VD)". In my sample run (`work\f`, round removed, `--jobs 1 --quick`) it came back `NOT CAUGHT 1a: crossing at -6 dB (VD)`. My own "crossing at -4 dB" break is also `NOT CAUGHT`.
- **The test the writer names as its catcher cannot fail.** `tests/test_gate_m.py:549`, in `test_the_bandwidth_is_the_first_3_db_crossing_above_the_peak`, reads `self.assertAlmostEqual(bw / want, 1.0, delta=1.0)`. That accepts any bandwidth between 0 and twice the right one. On that test's slope the -6 dB crossing is about 1.34 times the right figure (my arithmetic: 1.71 grid points at a ratio of 1.185 each).
- **The other three VD breaks are caught:**
  - no inverted run, by `test_the_gain_at_a_tone_cancels…`
  - no parabola, by `test_the_peaking_is_the_top…`
  - 3b counted from UI 0, by `test_follow_counts…`
- **Consequence:** a test cannot fail, and the writer's claim is refuted. **Measured.**

**4. The step limit reads the net move, not the moves; a code that changes every UI passes.**
- **What is measured:** `steps_moved` is |y[i+u] − y[i]|. Moves of opposite sign inside one span cancel.
- **Evidence:** all of these pass every line of the check, step limit included, on both the tree's `check.py` and the one without `round()` (`work\B2.txt`):
  - 3b, a code that moves one step up then one down at every UI, the whole run: `11 PASS, 0 FAIL`, `moved at most 2.000000 steps`. Two steps up and down at every UI gives the same result.
  - 3c, a step up and ten UI later down, which is two changes in each 20-UI update that was given one: `3 PASS, 0 FAIL`.
- **What the README says:** "a model that changes the code more often is held to the sum of its moves inside one span" (line 157). It is held to the net move, not the sum. Nothing checks how often the code changes against `update_ui`, and the README does not list that among what the gate does not check.
- **Consequence:** wrong work passes, the README is false, and a limit is not stated. **Measured.**

**5. The harness reports a run in which nothing was applied as a success.**
- **Where:** `tests/breaks_gate_m.py:469-470`.
- **Evidence:** with only a break whose text is absent: `NOT APPLIED … found 0 times` and `0 of 0 breaks caught (1 not applied to this checker)`, exit 0. On this tree that is exactly what happens to "step limit: not held".
- **Other harness faults:**
  - When the unbroken copy fails, the harness prints only the time (`the tests do not pass on the unbroken checker…` then `146 s`) and not which tests failed. In `one()`, `how` is the time whenever any test is named.
  - `--only` splits on commas, so the three breaks whose names hold a comma cannot be chosen. `--only "step limit: read in UI, not steps" --list` gives `0 breaks`, exit 0, with no warning.
  - A break that makes the checker raise is counted as CAUGHT by tests that error, not fail (exit 0). That matches its docstring, but the CAUGHT line does not tell errors from failures.
- **Consequence:** the harness reports wrongly. **Measured.**

**6. Figures written into `check.py` again are not noticed by any test.**
- **Evidence (sample run):** each of these is `NOT CAUGHT`:
  - `half = n // 2` in check 2
  - `[n // 2:]` in check 3a
  - `[n // 2:]` in check 3c
  - `slack = 1e-6` in `step_line`
- **Why:** the tests change only the share given to `counted_from()` itself, and their own settling artefacts sit in the first quarter of a run. The slack test uses the authority's own value.
- **What is noticed:** writing in again the transition density (3b, 3c), the share inside `counted_from`, and the setting of 1c and of check 2 is caught.
- **Choices still in `check.py` that decide a verdict and are not in `gate_choices` or the targets file:**
  - the `round()` itself;
  - 3c's control loop is bang-bang, boxcar, with no frequency limit and `max_steps_per_update: 1` (lines 659-662);
  - 3b's worst-error line `0.5*(step + 2*tracking + dither)` and spread-off line `step + dither` are composed in code (lines 576-577), with the rate fixed in code as "5g0".
- **Consequence:** a test cannot fail (the four breaks), and the README's "holds no such figure" is arguable for the composed lines. The four breaks are **Measured**; the list of remaining choices is **Believed** (read).

**7. Lines the gate prints without going through `say()`.**
- **Evidence:** `check.py --model wm3/zero.py --only 1a` (a model that returns zeros) printed `/foss/designs/model/gate/check.py:206: RuntimeWarning: divide by zero encountered in log10` and `  db = 20 * np.log10(mag)`. These lines go past `say()`, triggered by the model. The text is numpy's, not the model's.
- **Also:** `SystemExit` messages go to stderr outside `say()`. Those are escaped (`shown`/`told`).
- **Consequence:** the README's "every line the gate itself prints … through one printer" is false. The impact is low: I found no way for a model's own text to appear as a gate line. **Measured** for the warning; **Believed** for the rest.

**8. Registry entry for gate M.**
- The hash matches the tree: `gates/run --hash` gives `M 5dd7057336343393ceb7ed575dd1b71c019b097dbe6509281e98b74956fa5508`, the same as `parcels.json`. The pass-lines hash also matches. **Measured.**
- The four controls are listed with their `must`.
- **It still has no `"in_image": true`.** Parcel A's entry has it, and `run_one` only routes through `env/run` when it is set. So `gates/run` runs gate M on whatever host it is on, which contradicts the README ("counts only from a run in the image"). This is VD's F6 point, not mended.
- The kept runs carry no line saying which machine made them and when.
- **Consequence:** a limit not stated, and the document is false. **Believed** (read).

## What the gate withstood
- **Controls (all four Measured, each run once):**
  - doubled latency: NOT PASSED, exit 1
  - no saturation: NOT PASSED, exit 1
  - step limit ignored (`--only 3c`): NOT PASSED, exit 1, `moved at most 13.000000 steps`
  - passing stub: PASSED, exit 0, 331 s
  - Each matches its kept run line for line, with time and Python version taken out as `gates/run` does.
- **The README's step-limit statements that hold (Measured, by my injected models and the controls):**
  - The passing stub moves exactly 2 steps in 3b and 1 in 3c.
  - The line covers all three jitter levels, spread on and off, one seed only, and the start of a run.
  - A single move over the limit is caught wherever it falls, as long as it exceeds the limit by at least half a step.
  - Shifting updates off the grid is not penalised, which is correct.
  - A null limit is only reported.
- **Caught in the sample (Measured):** 21 of the 24 harness breaks I ran, including all nine step-limit breaks (on the copy without `round()`), the two `say` breaks, 1b at twice the jitter, and the written-in setting and density breaks.
- **Not caught in the sample:** VD's -6 dB break, plus my four written-in figures and the -4 dB break (findings 3 and 6).
- **Model output kept apart:** I read `child.py`, `shown` and `told` and found no route for a model's text into a gate line.

## What I did not check or run
- The full harness run of 111 breaks. From the sample, a break caught by the fast tests takes about 12 s and one that needs the slow tests about 145 s, so with `--jobs 2 --quick` it would take somewhere around 1 to 1.5 hours. That is over an hour, so it is the lead's to run, after the tree passes its tests: `OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I tests/breaks_gate_m.py --jobs 2 --quick --out build/breaks.txt`.
- Whether "moving the figures changed nothing the gate prints": I had no run from before this round. The kept runs match today's output, which is consistent with the claim but does not prove it.
- Parcel M's model, the paper, the /proc tests outside what the suite runs, and VD's F5.

## What must change before the gate is used
1. Remove `round()` from `step_line`, then re-run the tests and the full harness.
2. Mend the break harness:
   - fail (non-zero exit) when a break does not apply;
   - print the failing tests when the unbroken copy fails;
   - accept break names that contain commas in `--only`.
3. Give the bandwidth test a real tolerance, so the -6 dB and -4 dB breaks are caught.
4. Add tests that catch the half of a run, and the slack, written into `check.py` again.
5. Either hold how often the code changes against `update_ui`, or correct the README's "sum of its moves" sentence and add that limit to the "does not check" list.
6. Re-register the gate's hash, and add `"in_image": true` to gate M's registry entry.
