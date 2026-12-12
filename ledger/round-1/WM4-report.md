Saved by the lead from WM4's message of 2026-12-10 (saved at 07:39 by the machine's clock, within a few minutes of its
arrival), word for word, by a script from the session's transcript. WM4 is the verifier of gate M's fourth round
(brief-WM4.md), on a planted copy of seam-5 at f0ece63.

# WM4 report: gate M after round 4

**In short:** the gate passes its own tests (111, OK) and all five controls reproduce their kept runs exactly. But I found two false statements in the README, a class of floating-point trouble the gate never hears although the README says it does, three of my six breaks that no test catches, a registered hash that is not the one GM4 reported, and several limits the README leaves unsaid.

Every run below went to aibox in the pinned image, through `env/run`, from copies of the tree under `work\`, one process at a time. The machine was heavily loaded, so the times are slow. Booking B1020 ran from 07:02 and was released at 07:37. The last run ended at 07:37, so nothing of mine ends in the 08:25 window. `tree\` was never written to. On the desktop I ran only `gates/run --hash`, `breaks_gate_m.py --list`, a check that each of my break texts occurs once, and a text comparison of kept runs; none of these runs the gate.

## Findings, most serious first

**1. The README's "What the gate rests on" states the spread-off line wrongly.**
- `README.md:210` says check 3b's spread-off line is "two rotator steps and the dither: 2 × 0.01562 + 0.02 = 0.0512 UI".
- The code (`check.py:626`) has `line_off = step + loop_dither_ui_pp`, which is one step: 0.0356 UI.
- The code's own comment (`check.py:622-624`), the README's table of checks (`README.md:136`, "0.0356"), the printed line ("line 0.0356: one rotator step and the dither allotment", `controls/pass_loop.txt:24`) and my rerun of the passing stub all say one step.
- The README's sentence describes the harness's own break "3b: spread-off line with two rotator steps".
- No test reads this section. This is the section where GM4 says the composed figures are stated "so that it can be argued with".

**2. Not-a-number trouble is not heard, though the README and `heard_in`'s docstring say it is.**
- `check.py:70` runs each check under `np.errstate(divide="warn", over="warn", invalid="ignore", under="ignore")`.
- `README.md:51-55` says a numpy warning "(a division by zero, an overflow, a result that is not a number)" becomes a FAIL line of that check.
- Run 2, `exp.txt`, section B, through `heard_in` itself: the logarithm of a negative, 0/0 on arrays, and inf − inf each give no line at all. Divide, overflow in multiply and overflow in sum each give a FAIL line. An overflow inside a complex `np.dot` alone was also silent.
- A check can still print PASS on numbers it could not read (section C): a model returning its input × 1e307, or zeros, gets `PASS 1c ... peaking inf dB ... bandwidth nan MHz; it must miss the lines of 1a, and it does`. That PASS stands beside a FAIL raised by the overflow or divide warning, so the verdict is still NOT PASSED. 1c counts a NaN bandwidth as "missed".
- I found no path where a model's finite output gives NaN without a divide or overflow warning first. So this is a false README claim and an unheard class of trouble, not a pass I could demonstrate.
- No test touches invalid or overflow; see finding 3a.

**3. Three of my six breaks are not caught, and one is caught only by an error.**
Run 2, `breaks.txt`: 111 tests pass unbroken (176 s), then 3 of 6 breaks caught in 881 s.
- **a.** `WM4: overflow not heard` (`over="warn"` becomes `"ignore"`): NOT CAUGHT. The only arithmetic-warning test uses a model of zeros, which is a divide.
- **b.** `WM4: the last span of a trace not read` (`m = d.size - upd + 1` becomes `d.size - upd`): NOT CAUGHT. No test puts its excess move in a run's final update. The gate itself is right here: my "end" model fails the line at 4.000000.
- **c.** `WM4: 2's lost lock read at the held line` (`worst > lost_over` becomes `worst > held_under`): NOT CAUGHT. Nothing holds check 2's 0.5 UI lost-lock threshold.
- **d.** `WM4: the first spans of a trace not read` (`span.max()` becomes `span[upd:].max()`): caught only because `test_steps_moved_takes_a_span_of_exactly_one_update` errored on an empty array. No test fails on a move placed at the start.
- Caught by name:
  - `WM4: 3b's step limit over a word and not an update`: by 13 `test_3b_*` tests, all failed.
  - `WM4: 1c's bandwidth miss not counted`: by `test_1c_passes_only_when_the_doubled_latency_misses_a_line` (failed).

**4. The registered gate is not the gate GM4 reported.**
- GM4's report gives the gate hash `0b93deb2…cba4f`.
- `gates/parcels.json` and `python -I -B gates/run --hash` on this tree both give `1f53ac31dcb957b5…3cf02f`. Pass lines are `e52a24da…`, as reported.
- So some file under `model/gate/` changed after GM4's report and was re-registered. Without GM4's commit I cannot name the file. Findings 1 and 2 are candidates.

**5. The README and GM4's report contradict each other on parcel M's model.**
- `README.md:187-188` says "Parcel M's model has not been measured by the sum."
- GM4's report table says parcel M's model at `f6b8156` was run `--only 3b,3c` on round 4's gate: 14 passed, 0 failed, a sum of 2 in 3b and 1 in 3c.
- One of the two is false.

**6. Limits the README does not state** (each demonstrated by a run or by the code):
- **a. A phase that is never on the code grid passes the step line.** My `wm4_slew` model spreads each code change evenly over its update. Its phase is between codes most of the time and it changes at every bit time. Gate command `--only 3c`: step line PASS at 1.000000, all three lines PASS. The array version (A7) gives 2.000000, PASS. The README speaks of the code changing more often; it does not say an unquantised phase, with no quantisation dither, is accepted.
- **b. An honest phase that moves between updates fails.** A9: 2 steps an update plus a drift of 0.001 step per bit time gives 2.004 steps, FAIL. Rotator slew and interpolation are honest and fail. The README names only uneven rotator steps. The uneven case is confirmed: my `wm4_inl` model, with 0.4 step of nonlinearity (0.006 UI peak to peak, inside the budget's 0.03), fails 3c at 1.039207. Array A8 fails at 2.0098.
- **c. A trace of `upd` samples or fewer is not held.** It returns 0 (A1: 3 steps at every bit time over 4 samples, PASS). The test `test_steps_moved_takes_a_span_of_exactly_one_update` asserts this as "no whole span". This cannot happen inside the gate's own runs.
- **d. At 3b the model is believed to implement the setting.** Latency and the jitter field are probed only at the paper's configuration (1a/1c, check 2). A model that drops `random_jitter_ui_rms` or `latency_words` at the setting is unseen, unless one counts it under "built to deceive".
- **e. `check_setting` does not require `max_steps_per_update` at all.** An absent key means no step line. It also does not check the gains, the frequency limit or the decimator.
- **f. Check 3a measures only the linear detector and gain decimator.** The lane has neither, so the bang-bang loop's ramp error is never held to a closed form.
- **g. Only the second half of runs of at most 1.5e6 UI counts.** Checks 2 and 3c use one seed each.
- **h. A model that hangs hangs the gate.** There is no timeout.
- **i. Nondeterminism is not checked**, though the README requires the same seed to give the same result.
- **j. Only 8 lines of a model's printing are shown** (`Child.SHOWN`), then a count. `README.md:42` says whatever it prints "is shown".

**7. A test that does not hold the boundary it names.** `test_3b_gives_the_arithmetic_a_millionth_of_a_step_and_no_more` tries +2e-7 and +1e-3 steps, not the 1e-6 boundary. The boundary is held only by the step-line unit test, at 0.5 and 1.5 times the slack. Array A5 confirms the code's boundary: +0.99e-6 passes and +1.01e-6 fails.

## My list of limits beside the README's

My list was written to `work\my_limits.md` before I opened those sections.

| My item | In the README? |
|---|---|
| L1 The model can recognise each check from the configuration and stimulus | Yes ("a model built to deceive") |
| L2 The model can read the gate's files | Yes |
| L3 `freq_ppm` is read only in check 2 | Implied only |
| L4 The code is never read; on-grid phase; how often the code changes | Code and frequency of changes: yes. Unquantised phase: no (6a) |
| L5 Several moves summing to the limit pass | Yes |
| L5 Short trace not held | No (6c) |
| L5 Uneven rotator steps fail | Yes |
| L5 Drift between updates fails | No (6b) |
| L6 The setting may leave out or choose its own limit | Partly; absence not checked (6e) |
| L7 Model believed at 3b | No (6d) |
| L8 What `check_setting` omits | No (6e) |
| L9 One rate, 8 seeds, Gaussian jitter, no bounded jitter | Yes |
| L9 Fixed transition density, no runs of identical bits | No |
| L10 1a is small-signal at 18 points, paper configuration only | No |
| L11 1b is weak | Yes |
| L12 1c can be special-cased | Under deceive |
| L13 Check 2 uses one setting and one seed; trace wobble | Wobble: yes. One seed: no |
| L14 3a is linear only | No (6f) |
| L15 Second half only; run lengths; lock thresholds are the lead's | Thresholds in the authority; the rest no (6g) |
| L16 3c uses one seed | No |
| L17 Invalid and underflow ignored; the model's own warnings; a stop loses recorded warnings | README says the opposite (finding 2); the stop case is unsaid |
| L18 No timeout | No (6h) |
| L19 Nondeterminism | No (6i) |
| L20 Gaussian-only error ratio | Yes |
| L21 The gate's own arithmetic on an honest model | The README claims none; I found none (A10 below) |

## The eight points

1. **The step line.**
   - 26 array cases (A1–A10) and 4 model files run through the gate's command, `--only 3c`.
   - Correct at both ends of a trace (A3, and the `end` and `start` models fail at 4 and 3), for `upd` of 1 (A2), and for updates starting at UI 0 to 3 (A4, 2.000000 PASS).
   - Not held for traces of `upd` samples or fewer.
   - The slack boundary is exactly 1e-6 (A5).
   - Steps per UI of 48, 40 and 192, with phases up to 2.6e5 UI, read 2.000000001 to 2.000000002, inside the slack (A10). The slack lets through about nothing.
   - Two moves of 1 inside one update pass at limit 2 (A6). A slew passes (A7). Uneven steps (A8) and drift (A9) fail.
   - Nothing weaker than the README states is held.
2. **Warnings.**
   - Eleven kinds tried in `heard_in`: divide, overflow in multiply, overflow in a real dot, overflow in sum, and the mean of an empty slice each give FAIL. Invalid (three kinds), underflow and overflow in a complex dot give nothing. A plain Python 0/0 stops the gate.
   - See finding 2 for the PASS lines on unreadable numbers.
   - I found no warning the gate's own arithmetic raises on an honest model: the passing stub's run shows none.
3. **Figures.** Apart from finding 1, every figure in `check.py` that decides a verdict comes from a file or is a stated definition. The README's 0.0578 UI, 70.8 ppm, 28 ppm, 72 and 2 runs, 0.0121 and 0.0157 UI agree with the code and with the kept run.
4. **The harness.**
   - From reading the code: a break is caught only by a test that passed unbroken and then failed or errored. If the unbroken copy fails, the failing tests are named and the exit code is 2. A break whose text is not found prints NOT APPLIED and exits 1. Choosing nothing exits 2. My own run: exit 1 on 3 of 6.
   - Read only: there is no timeout per break.
   - `--list`: 137 breaks, all texts found once, as GM4 says.
5. **The tests.** On aibox: `Ran 111 tests in 208.461s`, `OK`.
6. **Controls and the registry.**
   - Gate M's entry differs from `before\` only by the new fifth control and the gate hash. The hashes match `--hash`, but see finding 4.
   - All five controls rerun by their own commands. Under `steady()` each is identical to its kept run: 45, 45, 45, 7 and 7 lines, 0 differing. Exit codes: 0 for the passing stub, 1 for the four failing ones.
   - The only figure that varies between honest runs is the time, which `steady()` removes. Passing stub: 350 s against 346 kept.
7. **The text.**
   - Confirmed from GM4's table: 2.000000 in 3b and 1.000000 in 3c for the passing stub, 3.000000 for the dither stub, 111 tests.
   - Not borne out: the hash (finding 4), "done" on the warning point (finding 2), and the README's correctness (findings 1, 5, 6j).
8. **Other.** No text addressed to an agent was found in any file I read.

## What I did not check

- The harness's other 137 breaks (the lead's whole run).
- Parcel M's model, which is not in this tree.
- 3b runs of my model files; the 3b step behaviour was tested on arrays only.
- `gates/run --controls` itself; I compared with its `steady()` by script instead.
- Check 1b and check 2 beyond reading the code.
- Whether the `/proc` guard holds.

## Files

All under `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WM4\work\`:
- `my_limits.md` (my list, written before reading the README sections)
- `run2\wm4out\exp.txt` (arrays, warnings, checks 1a and 1c)
- `run2\wm4out\breaks.txt`
- `run2\wm4out\model_slew.txt`, `model_end.txt`, `model_start.txt`, `model_inl.txt`
- `run1\wm4out\tests.txt`
- `run1\wm4out\pass_loop.txt`, `fail_step_dither.txt`, `fail_step_limit.txt`, `fail_latency.txt`, `fail_no_saturation.txt`
- `run2\tests\breaks_gate_m.py` (my six breaks, at the end of `BREAKS`)
