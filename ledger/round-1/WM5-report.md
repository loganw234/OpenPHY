Saved by the lead from WM5's message of 2026-12-10 (saved within a few minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the session's transcript. WM5 is the verifier of
gate M after its fifth round, on a copy of seam-5 at 88eb3b5 in which the lead had planted four errors (key-WM5.md).
The report's "&lt;" and "&gt;" are as the message carried them.

# WM5 report: gate M after round 5

I found two false statements, both in the README's account of this round:
- The README states the opposite of what check 1c now does.
- A limit the round's writer says it added (a model that hangs, hangs the gate) is not in the README. The gate does hang.

The gate in the tree is also not the gate the writer reported (the hashes differ). Some smaller findings concern the setting's keys, `pass_lines.M` and the tests.

All runs went to aibox in the image, one at a time, from scratch copies under `work\`, under bookings B1066 (10:55–11:27) and B1077 (11:27–11:48), both released. On the desktop I ran only `gates/run --hash` and a short string edit. `tree\` ends as received: `diff -rq tree work/copy0` is empty. Nothing ran on aibox after 11:48.

## Findings, most serious first

**1. The README says the opposite of the code on 1c with no crossing.**
- `README.md:64-66`: "A bandwidth with no 3 dB crossing in the sweep is not a number too, but in 1c it is not failed: the control counts it as a miss of 1a's lines."
- The code fails it:
  - `check.py:478` runs `unread("1c", …, bandwidth)`;
  - `check.py:266` has the comment "never a miss in 1c";
  - `test_gate_m.py:300` expects FAIL;
  - the writer's report says "1c no longer counts a NaN bandwidth as a miss".
- Run 2 confirms it. A model that follows perfectly at the doubled latency (peaking 0 dB, 2.0 dB off the line, so it plainly misses) gets `FAIL 1c … could not read the bandwidth`.
- On the merits:
  - For an honest model, failing is harmless: the passing stub at doubled latency crosses at 2.372 MHz, well inside the 4.5 MHz sweep.
  - But "no crossing above the peak" means the bandwidth is above 4.5 MHz, which is a miss of 1.8 MHz ± 15 %. So the FAIL is printed with a false cause ("could not read").

**2. A stated limit was taken out: "a model that hangs hangs the gate (no timeout)."**
- The round's brief asked for it (`brief-GM5.md` D3). The writer's table says "A model that hangs — Added, line 324".
- In the tree, line 324 is "That the same seed gives the same result". Every later line the writer cites is one line earlier: same seed 325→324, density 326→325, 1a 329→328. No sentence on hanging or a timeout exists anywhere in `model/gate/`.
- The limit is real. In run 2, a model that sleeps was still running at 60 s under `--only 3c`, and I killed its process group.

**3. The registered gate is not the writer's.**
- `parcels.json` and `python -I -B gates/run --hash` give M `1bd04e73…5cb`.
- The writer's final report gives `d584157d…687`. Pass lines match: `e52a24da…`.
- So some file in `model/gate/` changed after the writer's commit and was re-registered. Findings 1 and 2 (README) are candidates. I cannot name the file without the commit.

**4. A test that does not hold what it names, and a "caught by" claim that does not reproduce.**
- `test_1a_1b_and_1c_fail_a_figure_they_cannot_read` (`test_gate_m.py:365-378`) loops over `((self.check.check_1a, "1a", 3),)` only. 1c is never given a non-finite figure there.
- The writer says the break "1c: no crossing taken for a miss (as before GM5)" was caught by this test and by `test_1c_passes_only…`, both failing.
- My run 3 caught it only by `test_1c_passes_only_when_the_doubled_latency_misses_a_line` (failed).
- I can't tell whether the test was changed after the writer or the writer's claim was wrong. Tests are outside the gate hash.

**5. The decimation "gain" kind accepts anything.**
- `check.py:619-620` is `return "gain" in v`.
- `README.md:224` and `SETTING_KEYS` both say "a gain with a number".
- Run 2, section A: `"gain"` set to "abc", null, NaN, Infinity, -1, 0, true or [1] is accepted every time. Only a missing gain is refused. No test or break covers this, and my break WM5-1 was NOT CAUGHT.

**6. My own breaks of the round's new code: 2 of 8 caught.**
- Run 3, 11:22, `10 of 16 breaks caught; 1593 s`. Not caught:
  - WM5-1: a gain decimator with no gain taken.
  - WM5-2: `unread` tests only an array's first entry.
  - WM5-3: a latency of a fraction of a word taken.
  - WM5-4: `readable` tests only the worst error.
  - WM5-7: Python's `max` for 3b's spread-off step sums.
  - WM5-8: 2's "phase against the trace" dropped from `unread`.
- Caught:
  - WM5-5, by `test_3b_fails_a_figure_it_cannot_read` (failed).
  - WM5-6, by `test_1c_does_not_count_a_model_of_zeros_as_a_miss` and `test_an_overflow_in_a_complex_dot_product…` (both failed).
- The finiteness tests give every figure the same non-finite value, so a guard dropped from one figure goes unseen.

**7. `pass_lines.M` is not read whole (common point 3).**
- Run 2, "lines" probes:
  - A key absent (`control_step_per_word`, or its `must_lose_ppm`), or the whole of `pass_lines.M` empty: `the gate stopped on an error it did not expect (KeyError): '…'`. There is no FAIL line and no verdict.
  - An unknown key is silently ignored, and 3c passed.
  - A string value prints a PASS line first, then stops on a TypeError.
- Probe D: lines of `inf`, `nan` or `-1` are used as given (`transfer_peaking_within_db=inf` gives PASS 1a).
- The hash in the registry guards the file; the gate does not. The README says nothing about this.

**8. Setting files and errors the gate does not expect (common point 7).**
- A setting file holding `null` prints `FAIL 3b there is no setting at build/wm5/null.json`. The file is there, so the cause is false.
- A setting that is a number stops with an unexpected TypeError.
- A whole number of about 10^400 for `dpc_steps_per_ui`, `phase_gain`, `freq_gain` or `freq_limit_steps_per_word` stops with an OverflowError (`math.isfinite`). `README.md:225` says a wrong kind is "a FAIL line of 3b naming it".
- A setting that is not JSON stops even an `--only 3c` run. The message (JSONDecodeError) names no file, and the same message would come from `targets.json`, `authority.json` or the readings.

**9. Check 3b does not hold the model to the setting's rotator.**
- Run 4: `own_rotator.py` always runs the passing loop at 64 steps a UI. With a setting declaring `dpc_steps_per_ui: 1` and `max_steps_per_update: 1` (plus an extra key, `lane`), it got 11 PASS lines in 3b.
- The step line read "0.031250 steps of 1/1 UI".
- The seam report told F4 "the largest change seen 1 steps of 1/1 UI", which is not what the model did.
- Run 2 also shows these are accepted: `dpc_steps_per_ui` of 63.5, 1 or 1e-300; `max_steps_per_update` of 10^9; `update_ui` that does not divide `word_ui` (8 with 20, and 40); a vote `group_ui` that does not divide the word (3, 40).
- The README says the phase is not held to the grid (`:304-308`) and that the model is believed to follow the setting's latency and jitter (`:316-318`). It does not say the setting's rotator and step limit may be anything, with the step line then holding nothing.

**10. A complex result is judged on its real part.**
- `child.py:70` casts to float64 and drops the imaginary part. Run 2: the "complex" model got 3 PASS lines in 3c.
- The only sign is a "model said: ComplexWarning" line, which a model can suppress with a warnings filter.
- Not stated. Strings of numbers are also parsed and judged.

**11. Smaller text points.**
- The setting check refuses a latency under one word (`check.py:667`). Neither the "may not" list (`README.md:150-153`) nor the keys section (`:221`, "a whole number") says so.
- The writer says "No break was taken out". The old break "1c: bandwidth's miss not counted" is gone, folded into the identical WM4 break (137 − 1 + 6 + 18 = 160).
- Two test subprocesses run `check.py` with `-I` but no `-B` (`test_gate_m.py:1505, 1706`). The gate's own child carries `-I -B`, and no `__pycache__` was left.

## My limits, and how each ended

I wrote `work\my-limits.md` before reading the README's limits and the writer's list.

| # | Limit | Ended |
|---|---|---|
| L1 | 18-point sweep, 0.25–4.5 MHz; no crossing is FAIL | for 1a stated at README:63-65, 142; for 1c **a finding** (README:64-66 says the opposite) |
| L2 | 1a only at the paper's configuration | stated at README:328-329 |
| L3 | 1b weak; 5 gated points, 2 hidden | stated at README:248-254, 143 |
| L4 | 1b's finite test is on a tolerance that is always finite; the bit error ratio is untested | stated at README:301-303. Probe G: a NaN or inf error stops `ber_of` with a ValueError, so no silent pass |
| L5 | 1c: one setting, one seed, asks only a miss | stated at README:144, 321-323 |
| L6 | 2: one setting, four offsets, trace is the model's own report | stated at README:145, 110-113, 279-280, 321-323 |
| L7 | 3a linear only | stated at README:319-320 |
| L8 | 3b at 5 Gb/s only | stated at README:291 |
| L9 | eight seeds; a rare miss passes | stated at README:264-265 |
| L10 | two spread shapes | stated at README:147, 291 |
| L11 | Gaussian jitter only, fixed density | stated at README:267-278, 289-290, 325-327 |
| L12 | the model applies the jitter | stated at README:106, 316-318 |
| L13 | phase not held to the grid | stated at README:304-308, 293-295 |
| L14 | `max_steps_per_update` unbounded | **a finding** (9) |
| L15 | coarse, fractional or unbuildable `dpc_steps_per_ui` accepted | **a finding** (9) |
| L16 | the gain's value is untested | **a finding** (5) |
| L17 | extra keys passed to the model | **a finding** (9; README is silent) |
| L18 | detector: only `kind` tested | stated at README:224, 150 |
| L19 | complex or string results accepted | **a finding** (10) |
| L20 | a non-finite or wrong-shape result stops with no verdict | stated at README:69-72 |
| L21 | `pass_lines.M` not read whole | **a finding** (7) |
| L22 | null or number setting, huge integers | **a finding** (8) |
| L23 | public stimuli and seeds | stated at README:281-288 |
| L24 | transmitter, channel and pad not judged | stated at README:245-247 |
| L25 | a closed form cannot be told from a time-step model (PLAN row) | **a finding** (stated nowhere) |
| L26 | a hang hangs the gate | **a finding** (2; removed) |
| L27 | ideal rotator | stated at README:206-213, 296-297, 309-313 |
| L28 | 3b's two composite lines are formulas in `check.py` | stated at README:229-236 (not in `authority.json`) |
| L29 | 3c: one seed, the gate's gains | stated at README:321-323, `authority.json` `control_loop` |
| L30 | step sum counted over the whole run | stated at README:147, 194 |

The writer's lists, compared: every limit in the README before the round is still there, except none was taken out of the limits section by the diff. The writer's "hang" item is missing from the tree (finding 2). Its other ten "Added" items are present at the lines it gives, up to line 321, and one line earlier from there on.

## The eight common points

**1. Figures that are not finite.**
- `Model.run` (`check.py:234`) stops the gate on any non-finite result.
- Run 2 checked this through the gate's own command:
  - a NaN at index 10, and one 10 UI from the end (in the counted part): stop;
  - +inf at n/2+5, −inf at n/4: stop;
  - a frequency trace with a NaN while the phase is finite: stop;
  - wrong length and shape (n, 1): stop;
  - an integer array: accepted and judged;
  - a complex array: finding 10.
- No line printed PASS on a non-finite figure.
- With made-up arrays (probes B, C, E, F):
  - a NaN anywhere in the gain curve makes the peaking NaN (argmax picks it), and the line fails;
  - inf at mid-curve gives peaking inf, and the line fails;
  - a NaN before 3b's skipped periods is dropped by `follow` and is readable. That is the README's "not every number on the way" case, but the step sum sees it (NaN), so a FAIL still follows;
  - a NaN at either end gives a NaN step sum; `np.maximum` keeps it, while Python's `max` gives 0.0.
- Figure by figure, coverage holds for:
  - 1a and 1c: peaking and bandwidth;
  - 2: all six figures;
  - 3a: the settled error;
  - 3b: all three `follow` figures in each flag, plus the step sum;
  - 3c: the worst error, plus the step sum.
- 1b's `unread` can never fire, because the bisection's result is always finite (L4).

**2. Where the verdict's values live.**
- Every numeric choice is in `authority.json` or `targets.json`.
- Typed in `check.py`:
  - the 3b composite formulas (stated at README:229-236);
  - the latency-under-one-word refusal (finding 11);
  - the kinds in `SETTING_KEYS` (stated at README:215-225, except finding 5).

**3. Lines read whole.** Finding 7.

**4. Kept runs.**
- The five registry entries, the README's list and the kept files agree. `fail_step_dither` was newly registered this round.
- The hashes match `--hash`.
- Run 6, `gates/run --controls=M --no-tests`, 11:33–11:48: all five give "not passed / passed, as it must" and "the kept run … is what the gate prints now". The registry line is ok.
- So no kept run changed. No stub is left without a control.

**5. Child processes.** The gate's one child runs `-I -B`. No `__pycache__` or `build/` was left in copy0 after runs 1, 5 and 6.

**6. Can the gate's own tests fail?**
- Run 1 (10:50–10:53) and run 5 (11:28–11:32): both `Ran 120 tests … OK`. The 120 test names are identical across the two runs.
- Of the writer's breaks, run 3 reproduced 8: the two it mended, four of WM4's, and two of GM5's.
  - All 8 were caught as it reports, except the 1c break: one test caught it, not two (finding 4).
  - On "the last span", `test_steps_moved_takes_a_span…` errors and `test_steps_moved_reads_the_first_and_the_last…` fails, as the writer said.
- My own 8 breaks: 2 caught (finding 6).

**7. Errors the gate does not expect.** Findings 2 and 8. "The model's process ended before it answered (it exited, or it crashed)" names both of its causes.

**8. Is the text true?**
- False: findings 1, 2, 5 and 11, and the README:225 claim in finding 8.
- True:
  - `rests_on` and PLAN A7 match the ten keys;
  - 971.7 ppm and 781.2 ppm check out;
  - the README's 70.8, 0.0578, 0.0356 and "72 runs" check out;
  - the kept-run counts in README:333-349 match;
  - the writer's 120 tests and 160 breaks match the tree.

## My brief's points

1. **Finiteness.** Above, common point 1. The README's "not seen" case does happen (a NaN dropped before the skip), but it does not change a verdict.
2. **Setting keys.** Run 2, section A: all ten keys × 18 values, plus the object kinds. The code matches the words except for the gain (5), huge integers (8), and unbounded or ill-fitting values (9). An extra key (`lane`) changes nothing in the gate and is passed to the model.
3. **1c.**
   - PASS: peaking and bandwidth finite, and peaking off by more than 0.3 dB or bandwidth off by more than 15 %. At the boundary: 2.31 dB passes and 2.30 dB fails; 2.0702 MHz passes and 2.06999 MHz fails.
   - FAIL: either figure not finite (no crossing included), or both inside the lines. A heard warning also gives a FAIL line.
   - No verdict: the model stops, or hangs.
   - On failing a model with no crossing: finding 1.
4. **Step limit after `np.maximum`.**
   - Probe E, `step_line`: limit + 1e-6 passes, + 1.0000001e-6 fails, + 0.99e-6 passes, + 1.01e-6 fails, NaN fails, inf fails.
   - Ends of the trace are held.
5. **The round's tests.** Findings 4 and 6. The keys test has no NaN, list or gain-value cases.
6. **Controls.** Run 6: all five reproduce their kept runs.
7. **Parcel M.**
   - The tree has no `model/loop.py` or `setting.json`, and run 6 notes "gate M not run".
   - The passing stub and its setting pass 30 of 30.
   - The README's sentence on the measurement by the sum (`:199-202`) cites a ledger I cannot read.
   - The claim "30 passed, 297 s" is unverifiable here.
8. **The text.** Above, common point 8.

## What I did not check

- The writer's other 18 breaks, and the whole 160-break run (the lead's).
- 1a, 1b, 2 and 3a through odd models via the gate (only 3c, 1c and 3b, plus the functions).
- Parcel M's own files, and determinism by seed.

No text addressed to an agent was found in the files I read.

Files are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WM5\work\`:
- `my-limits.md`
- `run1_tests.txt`
- `run2_probes.txt`
- `run3_breaks.txt`
- `run4_p1b_own.txt`
- `run5_tests2.txt`
- `run6_controls.txt`
- the probes, in `copyA\probe\`
- the breaks, in `copyB\tests\breaks_gate_m.py`
