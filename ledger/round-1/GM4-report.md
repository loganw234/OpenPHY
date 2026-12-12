Saved by the lead from GM4's message of 2026-12-10 (saved at 06:57 by the machine's clock, within a few minutes of its
arrival), word for word, by a script from the session's transcript. GM4 is gate M's writer in its fourth round
(brief-GM4.md), in worktree gate-M4 cut from seam-5 at 0aa3303.

# GM4 report: gate M round 4

All seven points are done. The step-limit line now holds the sum of the moves inside each update, not the net move. WM3's up-and-down models now fail on that line alone, and the passing stub still moves exactly 2 steps in 3b and 1 in 3c. 111 tests pass. A sample of 42 breaks was caught, 42 of 42, each by a named test. The whole break run is left to you (command below).

**Commit and hash.** The commit is `2f49414` on branch `gate-M4` (from `0aa3303`), local only, ending with the Opus 5.5 `Co-Authored-By` line. `python -I -B gates/run --hash` gives `M 0b93deb20f43a0188db5292a0632c42af651802f9b6deeb798078c2f3e8cba4f`; the pass-lines hash is unchanged (`e52a24da…`).

**Timing and machines.** Every run went to aibox in the image through env/run, at most two processes. They were booked as B1014 and ran from 06:13 to 06:54 by the desktop clock. B1014 was released at 06:56. Nothing of mine is running, so nothing finishes in the 08:25 window. My ledger is `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\GM4.md`.

## The planted findings
None of them is in my tree:
- **Finding 1:** `step_line` held `good = moved <= limit + slack`, with no `round()`.
- **Finding 2:** the unchanged tree passed its own tests on aibox: `Ran 93 tests in 153.102s`, `OK`.
- **Finding 5's exit code:** the harness had `== len(chosen)`.
- **Finding 3:** the bandwidth test had `delta=1e-4`. Both crossing breaks are caught by `test_the_bandwidth_is_the_first_3_db_crossing_above_the_peak`: "1a: crossing at -6 dB (VD)", and "1a: crossing at -4 dB (WM3)", which I added to the list.
- **Registry:** gate M's entry has `"in_image": true`.

## The seven points
1. **Step limit: done.** What is held now, in 3b and 3c, at every jitter level and in every run: over every span of `update_ui` bit times, the sum of `|y[j+1] - y[j]|` for the u moves in the span, times the steps per UI, is at most `max_steps_per_update` plus `step_limit_slack_steps`.
   - The model's phase allows this. Both the passing stub and parcel M's model at `f6b8156` change their phase only at updates (`np.repeat` of the codes), so I found no reason to hold anything weaker.
   - The README's limit is brought up to date. The line still reads the phase, not the code: a rotator with uneven steps is held to its phase's moves, in both directions. It also does not see how often the code changes: two moves of one step where the limit is two pass. Both are listed under what the gate does not check.

   Runs on aibox, through the tree's own `check_3b` and `check_3c`, with every seed and whole runs:

   | Model | Lines | Sum of moves | Net move (round 3's measure) |
   |---|---|---|---|
   | 3b, WM3: one step up and down at every UI | 10 PASS, 1 FAIL (step limit) | 6.000000 | 2.000000 |
   | 3b, WM3: two steps up and down at every UI | 10 PASS, 1 FAIL (step limit) | 10.000000 | 2.000000 |
   | 3b, one move an update, updates starting at UI 0, 1, 2 or 3 | 11 PASS each | 2.000000 | 2.000000 |
   | 3c, WM3: a step up and ten UI later down | 2 PASS, 1 FAIL (step limit) | 3.000000 | 1.000000 |
   | 3c, one move a word, words starting at UI 0, 7 or 19 | 3 PASS each | 1.000000 | 1.000000 |
   | Passing stub, kept run | PASSED | 2.000000 in 3b, 1.000000 in 3c | — |
   | Parcel M's model at `f6b8156`, `--only 3b,3c` | 14 passed, 0 failed | 2 in 3b, 1 in 3c | — |

   The three failing controls still fail for their own reasons: doubled latency (3 failures in 1a), no saturation (3 in check 2), and step limit ignored (the 3c lock line, and 13.000000 steps). Tests hold all of this.

2. **Figures: done.**
   - **Moved into `gate_choices`:** 3c's loop (frequency limit null, bang-bang detector, boxcar decimator) is now in `control_loop`, because these are choices of the loop the control is tried in, like its gains. The rate is now `check_3b.rate = "5g0"`.
   - **Already read from `gate_choices` (the half of a run in checks 2, 3a and 3c, and the slack):** tests now set another share (0.7) and another slack (0.3) in the authority and check that the checks follow.
   - **Stated in the README under a new "What the gate rests on" section, left in code:**
     - 3b's two composed lines, worst error `0.5 × (step + 2 × tracking + dither)` and spread-off `step + dither`: they are the lead's reading of the budget, and `spec/` is not mine to change.
     - 3c's `max_steps_per_update: 1`: it is the line's own "one step per word", not a gate choice.

3. **Lines past the printer: done.** Every check runs inside `heard_in()`:
   - A floating-point warning raised in a check becomes a FAIL line of that check, naming the warning and its count.
   - Any other warning in a check becomes a `report` line.
   - A warning outside a check goes through `say()` as a `warning:` line.
   - **Tests:**
     - A model of zeros fails by named `FAIL 1a` lines ("divide by zero encountered in log10") and prints nothing to stderr.
     - Models of infinities and of not-a-numbers stop the gate in its own words, both in-process and as the gate runs them.
     - A non-arithmetic warning is reported.
     - A warning outside a check is escaped through `say()`.

4. **Harness: done.**
   - Each test's outcome is now read by name.
   - A break counts as caught only when a test that passed on the unbroken copy fails or errs on the broken one; the CAUGHT line says "(failed)" or "(errored)" for each.
   - When the unbroken copy fails, the harness names each failing test with its first line, and exits 2.
   - `--only` takes one whole name each time and can be repeated; a name that matches nothing stops the harness. There are four names with commas, and the tests check each can be chosen.
   - Choosing nothing exits 2; a break not applied exits 1.
   - The harness is tested on a small made-up checker, and eight breaks of the harness itself are in its list.

5. **Breaks: done.** There are 30 new or changed breaks, in a list of 137 in all.

6. **Kept runs and registry: done.** All five controls were remade in the image. Against the old kept runs, only the step line's wording and the time changed. The fifth control is new; registry entry below.

7. **README: done.** It says what the step line holds and what it cannot see, and the "does not check" list now includes: how often the code changes, the code itself (only the phase is read), and what causes a warning.

## Tests
111 tests. Last line: `OK`, after `Ran 111 tests in 167.546s`.

## Breaks run
A sample of 42 breaks, on aibox with `--jobs 2 --quick`: `unbroken: 111 tests pass, 0 skipped`, `42 of 42 breaks caught; 675 s`. The full output is in `build/breaks_gm4_sample.txt` in the worktree.

The 30 new or changed breaks, with their catchers:
- **Step limit:**
  - net move again, span one UI short, span one UI long, absolute value dropped, read from one bit time to the next, read in UI: caught by `test_steps_moved_*` and `test_3c_*`.
  - slack doubled, slack written in: `test_the_step_line_gives_the_arithmetic_the_authoritys_slack_and_no_more`.
  - 3c's one step taken as two: `test_3c_drives_the_loop_the_lines_and_the_authority_name`.
- **Setting read again after the model exists:** caught only because four `TheVerdict` tests err; the slow test meant for it was not run under `--quick`.
- **The half written in:**
  - check 2: `test_the_counted_part_of_check_2_begins_where_the_authority_says`.
  - 3a and 3c: `test_3a_and_3c_count_from_the_share_the_authority_names`.
- **3c's detector, decimator and frequency limit written in:** `test_3c_drives_the_loop_the_lines_and_the_authority_name`.
- **3b's rate written in:** `test_3b_runs_at_the_rate_the_authority_names`.
- **1a crossing at -4 dB:** the bandwidth test.
- **Four warning breaks:**
  - warning in a check let through: the zeros test and the report test.
  - arithmetic warning only reported: the zeros test.
  - warning outside a check printed past `say()`: `test_a_warning_outside_a_check_goes_through_say`.
  - warnings not heard in the gate: `test_everything_is_read_and_the_process_closed_before_the_model_exists`.
- **Eight harness breaks:** caught by the four `TheBreakHarness` tests; the comma split is caught by an error, the others by failures.

The twelve old breaks, all caught:
- say: lines not escaped
- a result that is not finite is not refused
- no pass ignored
- 1a: crossing at -6 dB (VD)
- 1a: no inverted run (VD)
- 1b: Gaussian at twice the jitter (VD)
- 2: counted from the run's start
- 3a: counted from the run's start
- 3c: counted from the run's start
- 3b: counted from UI 0 (VD)
- counted share written in
- step limit: not held

**The whole run is yours** (over an hour):
`export OPENPHY_NO_DOCKER=1; cd C:\Users\logan\source\repos\OpenPHY-parcels\gate-M4 && OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I tests/breaks_gate_m.py --jobs 2 --quick --out build/breaks.txt`

## Registry entries
The four existing controls keep their entries; only their kept files changed. The gate hash becomes `0b93deb2…cba4f`. The new control:
```json
{
  "name": "failing stub: steps up and down inside an update",
  "command": ["model/gate/check.py", "--model", "model/gate/stubs/fail_step_dither.py", "--setting", "model/gate/stubs/pass_setting.json", "--only", "3c"],
  "must": "fail",
  "kept": "model/gate/controls/fail_step_dither.txt"
}
```
Its kept run: both 3c lock lines PASS, the step limit FAILs at 3.000000 steps, `GATE M: NOT PASSED`. It runs `--only 3c` because in 3b its step of dither already fails the spread-off line, so a 3b run would not isolate the step limit.

## Where the brief did not fit the gate
- **Four break names hold a comma, not three:** "3a: the paper's decimation, not the linear model's" is the fourth.
- **`--only` changed shape:** it now takes one whole name per flag. The old comma-separated form no longer works; your whole-run command does not use `--only`, so it is unaffected.
- **GM3's 3b test models had to change:** their made-up errors changed sign at every bit time, which is exactly an up-and-down code. One of them failed the new line, so I changed them all to a 64-UI triangle (`ripple`).
- **Machine and time are not in the kept files:** WM3's finding 8 asked for them there, but `gates/run` compares a kept run line for line with what the gate prints. They are in my ledger instead, and the README says so.
- **"Setting read again after the model exists"** is caught only by tests that error because they pass the setting path "x". It counts under the new rule, but it is a weak catch.

## Unverified
- The other 95 breaks, which are left for your whole run.
- `gates/run --controls`: not run. I made each kept run by the same command and checked them by diff.
- Whether any floating-point warning can come from the gate's own arithmetic rather than a model's numbers. None is known; the passing stub's runs raise none.
