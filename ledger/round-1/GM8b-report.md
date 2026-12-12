Saved by the lead from the gate M writer's last message of 2026-12-10 (saved within minutes of its
arrival, at the time the ledger's entry for it gives), word for word. GM8b is the mend of gate M's eighth
round (model/gate/), asked by the lead after reading GM8's report. The report's "&lt;", "&gt;" and "&amp;"
are as the message carried them.

# GM8b report: gate M, the mend of its eighth round

Every figure of the gate's files that made a check stop on "an error it did not expect" is now refused by name in the reading, before any model runs. The tests pass twice on the final merged tree, all 18 breaks of this mend are caught by a test's own assertion, and all 23 of the least-side cases ended in a verdict line.

- **Merge:** e57b86a, `git merge --no-ff 11cd438` (seam-5). There was no conflict.
- **Final commit:** 97b4b66 on branch gate-M4, worktree `C:\Users\logan\source\repos\OpenPHY-parcels\gate-M4`. The status is clean and nothing is pushed.
- **Where GM8's runs stood:** on c3bd7db (GM8's commit 36a33bd). Every run of this mend stood on the merged tree, e57b86a plus the mend.
- **Registry line for M** (`gates/run --hash` after the last commit): `"gate_sha256": "ee7fa56c807fafe9cbec65e7c5434e280dbdd0791b2be7644d3cca6ca0a1246b"`. The pass lines are unchanged (`e52a24da…deed53`).

## Point 1: every division, logarithm, root, modulo and whole-number conversion

Line numbers are of `model/gate/check.py` at 97b4b66. The new rules are in `check_arithmetic` (469–508), `check_together` (550) and `check_reading` (570).

The tests are in `tests/test_gate_m.py`, class `TheMendOfTheEighthRound`:
- **T1** is `test_each_figure_the_checks_arithmetic_needs_is_held_at_both_sides` (3422). Both sides of each rule are found exactly with `nextafter` from the rule's own expression; the refused side is the next float up.
- **T2** is `test_the_least_values_that_stopped_the_gate_are_each_a_fail_line_of_m_and_run_no_model` (3496), through `main`.

The breaks are at `tests/breaks_gate_m.py` 734–762. Each is caught by a test's own assertion (run G).

| Expression (line) | Figure that breaks it | How it ends now | Test / break |
|---|---|---|---|
| `int((n - settle) / (1.0 / rate))`, `whole_periods` (514) | `from_hz`/`to_hz` × `ui_ps` overflowing to inf: 1/inf = 0 gave a ZeroDivisionError in the reading itself | returns 0 at or above half a cycle a UI; the `to_hz` rule refuses the figure | T1 (`whole_periods` asserts); "GM8b: whole_periods past half a cycle a UI" |
| `per = 1.0 / (f_hz * ui_s)`, `int(round(cycles * per))`, gain_at (767, 769) | f·ui_s underflowing to 0, or overflowing | 0: refused as "holds no whole period" (GM8 rule). Overflow: **refused**, "'gate_choices.transfer.to_hz', … is not under half the bit rate" (476) | T1 to_hz at `top` and `nextafter(top)`, T2 to_hz 1e300 and ui_ps 1e300; "GM8b: a tone at half the bit rate taken" |
| `abs(dot(yp-ym)) / abs(dot(2x, w))` (775) | tone 5e-324: the denominator is 0, the result nan, and the printed cause was false. A huge tone overflows. | **refused**: "'gate_choices.transfer.tone_ui_peak', … is outside 1e-290 to … UI" (480) | T1 at 1e-290 and the float below it, at the finite edge and the float above it, TINY, BIG; T2; "GM8b: a tone too small or too large for 1a's sum taken" |
| `log10(mag)`, `/den`, crossing `/(db[j]-db[j+1])` (780, 786, 794) | mag of 0 gives -inf | judged: `den != 0` is guarded, the crossing's divisor is nonzero by its own condition, and -inf goes to `unread()`, which gives a FAIL line naming the figure | existing tests of unread (GM7) |
| `per = 1/(f*ui_s)`, `ceil(settle_periods*per)`, `int(max(...))`, tolerance (840–842) | a reading's point where f·ui_s is 0 (ZeroDivisionError), where the run is too long (OverflowError in ceil), or inf (sin(inf) is nan) | **refused**: GM8's "check 1b's run would be longer than" rule, and the new "not under half the bit rate" rule (570) | T1 reading at `top_khz` and the float above it, and BIG; GM8's rule test; "GM8b: a reading's point at half the bit rate taken", "GM8 C: a reading's point past MOST_UI…" |
| `cos(pi*k/settle)` (844) | — | settle is at least 1, since ceil of a positive number is at least 1 | none needed |
| `math.sqrt(lo * hi)` (858, 863) | `search_ui_pp` whose product is inf (the stimulus becomes inf) or 0 | **refused**: "'gate_choices.tolerance.search_ui_pp', … has a product that is not a finite number above 0" (484) | T1 [1,BIG] and [TINY,1] taken; [2,BIG] and [TINY, the next float] refused; "GM8b: a search whose product is not finite taken" |
| `(0.5 - e) / sigma / r2`, `erfc` (831, 1051) | a tiny sigma | judged: inf goes to erfc, which is finite | none |
| `dens * tot / err_ui.size` (832) | — | size is at least 1 | none |
| `% 1.0` and `depth / slope` in spread_ppm (868, 872) | the spread of `spec/targets.json` | not guarded. That part of the file is stated as guarded by the registry's hash (README 466) | none (unverified) |
| `per = 1/(rate*ui_s)`, `int(skip*per)`, `% per` (880–883) | the rates of targets; skip_periods | GM8 refuses a skip past the runs, and `longest_spread_period` returns inf on 0 | GM8 rule tests |
| `int(n * share)` (890) | — | share is in [0, 1) | none |
| `bw/1e6/bandwidth_mhz`, `mine / v`, `max/min` (947, 1041, 983, 989) | tiny bandwidth or reading values | judged: an infinite "off" or ratio is a FAIL line | none new |
| `W // group` (1087) | — | the group divides the word (GM8) | GM8 |
| `reach = phase_gain*votes/(S*W)*1e6` (1088), and `/reach` (1119) | reach 0, inf or nan | judged: `/reach` is only reached when `abs(ppm) < limit + reach`, which excludes 0. nan takes the lose-lock line, a FAIL. | none new |
| `(n-half)//win`, `/(n-1-half)`, `/(win-1)` (1095, 1100, 1107) | — | the GM8 window rules make win at least 2 and n-1-half at least 1 | GM8 |
| `x = ppm * 1e-6 * k`, check 2 (1098) | offset × run overflowing (the stimulus became inf, and the gate stopped on "the model's result not finite") | **refused**: "'gate_choices.offsets_ppm' holds … makes a phase that is not a finite number" (489) | T1 at the edge and the float above it, and -BIG; "GM8b: an offset whose phase is not finite taken" |
| `x = ppm * 1e-6 * k`, check 3c (1399) | `pass_lines.M` must_hold or must_lose ppm × run | **refused** in `check_together` (550) | T1 with the run at MOST_UI, edge and the float above it, and -BIG; "GM8b: check 3c's offsets not held finite" |
| `slope/ppm`, `abs(mean)/want_err` (1115, 1123, 1122) | — | offsets are nonzero (row), and want_err is at least 2^-61 by its bisection | none |
| `x = 0.5*a_ui*k*k`, check 3a (1146–1147) | a huge ramp | **refused**: "…ppm per microsecond, over check 3a's runs of … makes a phase that is not a finite number" (495) | T1 at the edge and the float above it, and BIG; "GM8b: a ramp whose phase is not finite taken" |
| `got / want`, `want = a_ui*W*W/(K*fg)` (1157–1158) | **M3a**: a ramp of 5e-324 underflows want to 0 (ZeroDivisionError), or K·fg overflows | **refused**: "…gives check 3a a closed-form error of 0 UI … must be a finite number above 0" (504). It uses check 3a's own expression for a_ui. | T1 (1e-250 taken; TINY, and 1e-250 with a loop gain of BIG, refused); T2; "GM8b: a ramp whose closed form is 0 taken" |
| `still_phase_steps / dpc_steps_per_ui` (1300), `1/step_ui` (1391) | — | the setting's and the pass lines' figures are read above 0 | existing |
| Calls the rules | — | — | "GM8b: the arithmetic's rules not read" |

The README states the new rules at 119–125, and the README test now holds them ("GM8b: the README without the arithmetic's rules").

**Point 3 (M10)** is in the E test's table (`test_each_cause_the_gate_gives_is_what_the_model_did`, cases `bighead` and `notobject`, model at 3009). The model writes the bad head itself and ends its process, so a break cannot hang the test:

| What the model wrote | What the gate says |
|---|---|
| a head over 1 MiB | "…not an answer on the gate's pipe for answers (a head of 1048577 bytes)" |
| a head that is not an object | "…(a head that is not an object)" |

Breaks "GM8b: a head over 1 MiB read" and "GM8b: a head that is not an object taken" were both caught by that test's own assertion.

## Point 2: the 22 cases, and the ramp

The driver is `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\gm8_extremes.py`. It is not committed; I copied it into tests/ only for the run.

Run G gave "side least: 23 cases … VERDICT 23; 809 s". Every case ended in a verdict line, none in "an error it did not expect".

Refused by name in the reading (`GATE M: NOT PASSED`, no model run):

| Case | Refusal |
|---|---|
| ramp 5e-324 | the closed-form line |
| `transfer.from_hz` 5e-324 | "holds no whole period" |
| `transfer.to_hz` 5e-324 | "is not above its from_hz" |
| `tone_ui_peak` 5e-324 | "is outside 1e-290 to …" |
| `transfer.ui_a_run` 1 | "settle_ui is not under its ui_a_run" |
| `check_2.ui_a_run` 1 | "a window longer than the part of a run check 2 counts" |
| `check_3b.ui_a_run` 1 | "skip_periods … reaches past its runs of 1 UI" |
| `check_3c.ui_a_run` 1 | "holds no whole span of check 3c's update of 20 UI" |

Ran and failed lines (`GATE M: NOT PASSED`):

| Case | First FAIL |
|---|---|
| `transfer.points` 3 | 1a frug=2^-11 peaking 0.95 dB |
| `check_1c.latency_times` 1 | 1c "it must miss the lines of 1a, and it does not" |
| `check_2.window_words` 1 | 2, phase against trace apart by 903.8 ppm |
| `check_3a.ui_a_run` 1 | 3a off -100.00 % |

Ran to "part run …, no pass given" (verdict lines, nothing failed): `declared_steps_tolerance_steps` 0, `transfer.settle_ui` 0, the three seeds of 1a and 1c at 0, `check_2.seed` 0, `check_3a.seed` 0, `check_3b.still_phase_steps` 0, `skip_periods` 0, `bins` 1, `check_3c.seed` 0.

**Not run:** the tiny values of the rows `paper_loop.*`, `jitter_tolerance.*` and `gate_choices.tolerance.*`. Each runs all of 1b, which would have put the run past an hour; that part is the lead's. The greatest side was not run, as you asked, and the README still states it (436–442).

## Runs

All runs were on aibox through the start gate (GM8), booked as B1199 and released at 22:49. Times are from desktop `date`; load is aibox's.

**Run E**, 21:48:14 to 21:55:51 (load 7.78 8.01 9.84 / 8.57 8.72 9.54):
- It gave "Ran 169 tests in 325.616s", "FAILED (failures=1)". My new test's check 3c case could not refuse anything at the file's own 600 000 UI.
- I mended it so the case runs at MOST_UI, then stopped the run by its PID 70344 (ssh 65380). The container was gone.
- After E started I also changed `check_arithmetic`'s a_ui to check 3a's own expression.

**Run G**, 21:56:40 to 22:47:09 (load 9.22 8.85 9.54 / 10.24 10.81 10.34), on the final tree:
- "Ran 169 tests in 337.279s" OK and "Ran 169 tests in 332.394s" OK, with the same names.
- "282 breaks, 0 whose text is not found once".
- "18 of 18 breaks caught, 0 of them only by an error; 1203 s". That is the 13 GM8b breaks, plus five touched: "3a: closed form without one word", "GM8 C: a reading's point past MOST_UI for 1b taken", and the three GM8 E breaks.
- The kept run pass_loop was "the same under steady()" (45 lines).
- The 23 least cases, as above.

## Limits changed by this mend

- **M3 / M3a, stated, README 436–440:** "it does not bound a gain, an offset, a bit time or a tone's size as such: it refuses those that make the gate's own stimulus or closed forms not finite or 0 (above), but a figure inside them may still make the model's own arithmetic not finite". The new rules are at 119–125: "it also refuses each figure where a check divides by what it makes or makes a stimulus of it (`check_arithmetic`)".
- **M10, held:** both head cases now have a test and a break (above).

## Unverified

- The spread arithmetic of check 3b (868–883) when `spec/targets.json`'s spread holds a 0 slope or rate. This is not guarded, and is stated as guarded by the registry's hash (README 466).
- The tiny values of the `paper_loop.*`, `jitter_tolerance.*` and `gate_choices.tolerance.*` rows through the gate's command (the lead's, as above).
- A figure inside the bounds that makes the model's own arithmetic not finite (stated, 439–440).
- Only pass_loop was compared among the kept runs. The one changed line on a checking path (`whole_periods`, 514) takes the same branch at any figure the reading takes. fail_latency and fail_no_saturation were not re-run; GM8's run C had found all five the same.

## For the lead only

Nothing in this mend concerns WM7's particular findings. The four lines from GM8's report still show the plants absent, at their moved places:
- `model/gate/check.py` 799 reads `NoCrossing("under" if db.max() < -3.0103 else "above", …)`.
- `model/gate/README.md` 424–425 hold "A trace of one update or less … No run of the gate's is that short".
- `model/gate/README.md` 109 reads "a seed a whole number of at least 0".
- `tests/test_gate_m.py` 2501 is `REFUSED_CASES = (…, "masked", "big", "bigneg")`.
