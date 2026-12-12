Saved by the lead from WF3's last message of 2026-12-10 (saved within minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the agent's own transcript. WF3 is the verifier of
the output-stage gate (gate F3) after its revision round (brief-WF3.md), on a copy of the branch gate-F3 at 13dc6a5 in
which the lead had planted four errors (key-WF3.md, hashed in the ledger before the copy was planted; not shown to
the verifier). Its line numbers are of that copy. The report's "&gt;" and "&lt;" are as the message carried them.
# WF3 report: gate F3 after its revision round

All runs went to aibox in the pinned image as one batched run from `work\a`, through the start gate. The run started at 23:22:34 in the container (15:22 desktop time) and ended at 15:41:17 with exit 0. aibox was loaded: load average 8.69 at the start and 9.73 at the end, with nproc 1 in the container. The run was booked as B1127 for OpenPHY/WF3 and released at 15:41:27. `tree\` was not written to; everything I wrote is under `work\`.

## Findings, most serious first

1. **The tests let through 11 of my 14 breaks of the round's code (high).** Each break was made alone in a scratch copy inside the container (`work\a\wf3\mybreaks.py`; output `work\a\build\wf3\mybreaks.txt`). In each missed case the suite still ran 58 tests and exited 0:
   - M1: `groups_of` takes the leak from an outside edge's late end only.
   - M2: the leak is charged at 1.8 times, not twice.
   - M3: the mean leak is charged, not the largest.
   - M13: a slot's group is taken from its largest member.
   - M11: the model's optimism is held at 1.9 times its tolerance.
   - M8: the pad control's width closure is held on its low side only.
   - M9: the ideal control is held on its narrow side only.
   - M10: a tone frequency missing altogether is not noticed.
   - M5: `line_faults` takes a number down to 1 below its lower bound.
   - M6: the tone's `supply_share_pp` is no longer held to (0, 1).
   - M7: a de-emphasis window for a level that is not a level of `deemphasis_db` is taken.
   - M12: a search or tone level the interface cannot ask is taken.

   Only M4 (join at twice `join_ps`) and M14 (half the corner move) were caught, by named tests that passed before. The width line rests on the leak charge and the optimism check, and the tests hold both loosely: `test_held_width_takes_the_models_least_less_the_leak` holds the charge only as more than 2*0.035/200, and the optimism test tries only +0.01 UI.
2. **A missing de-emphasis window is a report line, not a FAIL (medium-high).** The code is `check.py:171-179`, which checks only the windows that are present, and `check.py:1413-1423`, which prints "has no window" as a report. This contradicts README.md:52-53, which says a case missing from a per-case table ends the gate on a FAIL line.
   - Run (probes, Fake simulator, real `pass_sst` generator): a stage at 4.78 dB on the 5 Gb/s, 3.5 dB case is NOT PASSED against the window [2.5, 4.5].
   - With `deemphasis_window_db[5][3.5]` removed, or `[5]` removed, the same stage ends `GATE F3: PASSED` with exit 0.
   - `gates/run`'s pass_lines hash would notice such an edit to the targets file. The gate itself does not.
3. **`line_faults` takes values its own text refuses, and wrong shapes (medium).** `check.py:130` tests `not v >= lo`, so a value equal to the lower bound 0 is taken although the fault's text says "above".
   - End to end, every `eye_width_min_ui_simulated` set to 0 gives `GATE F3: PASSED`.
   - Also taken with no fault (probes, 41 accepted at this function):
     - `rates_gbps` given as [5.0, 5.0] or as [5.0].
     - `deemphasis_db` given as [3.5, 3.5, 6.0].
     - `capacitance_pf` reversed.
     - An unknown rate key, `eye_width_min_ui_simulated.7 = {'x':1}`.
     - Zeros: `ac_common_mode_max_mv_pp` and `eye_height_min_mv` at 0, `tx_stage_uncorrelated_ui_pp_allotted` at 0 or 1e-9, and `frame.q` at 1e-9.
     - `tx_stage_uncorrelated_ui_pp_line.5 = -1.0`.
     - `supply_share_pp` at 0.999, and duplicated tone frequencies `mhz = [1.0, 1.0]`.
     - A window for 6.48 dB, which is not a level.
4. **`authority_faults` checks presence and finiteness only (medium).** The code is `check.py:232-242`. Every key accepted None, a string, true, -1, 0, 0.5, [] and {} (probes; 309 ACCEPTED lines in all).
   - End to end, `ideal_control.tolerance_ui = true` turns 8 ideal-control FAIL lines into 0.
   - `model_optimism_tolerance_ui = true` turns 2 FAILs (optimism 0.05 UI, and a nan width) into 0.
   - `tone_phases = "8"` and `search_level_db = 0.0` end on "the gate stopped: TypeError ..." and "...: KeyError: '0.0 dB'". Neither names the authority key, as common point 3 asks.
   - `authority.json` is under the gate's hash, which limits the exposure.
5. **Real limits that are stated nowhere (medium).**
   - **K2 and K3: non-physical netlists.** The screen (`check.py:264-360`) took each of these:
     - `C1 outp outn -1p`, a negative capacitance across the outputs, which can cancel pad capacitance.
     - `R1 outp outn 1e-30`.
     - `C1 vddi vss 1e30`.
     - An ideal RC of 1 ohm and 1 F on the supply.
     - `Xn1 ... w=1e9 ... m=1e6` and `w=-1u`.

     The values of ideal elements and kit-device parameters are not bounded, and README:169-199 does not say so.
   - **G2: what the guard misses.** A generator of mine wrote README.md, `controls/pass_sst.txt`, `gates/run`, `PLAN.md` and `stubs/README_wf3.txt` in the copy, and the guard said "the 27 files ... are as they were". A generator that left `sleep 200` behind had it alive after the gate ended (pids 2379 and 2382); the gate neither notices nor says this can happen.
   - The before-README stated "Not covered: the kit's model files ... and env/" and that the generator "could also do anything a process can do inside the container". The new README dropped both, and both are still true for env/ and for processes. The kit model files are read-only in the image: writing them gave permission denied, and their md5 was unchanged before and after. So that part no longer matters inside the image.
   - The guard does work on what it covers: a new `zz_wf3.json` in the gate directory gave `FAIL guard`.
6. **No failing control shows the FAIL branch of the width line's clock-error split, de-emphasis, AC common mode, jitter or the ideal control (medium).**
   - All three failing stubs stop early on the search case's nominal run.
   - The `stubs/fail_slow_phase.py` docstring says it must fail because "the multiplexer spends more than that phase's error budget". Its kept run, and my rerun, fail with a closed eye at no clock error; README:215 states that correctly.
7. **README.md:214 says the fail_third_strength eye height is "280.5 mV" (low).** The kept run `controls/fail_third_strength.txt` and my rerun both give 208.5 mV.
8. **Stale reasons in `authority.json` (low).**
   - `authority.json:87` `tolerance_why` says "the simulator's step is 0.01 UI", but `max_step_of_ui` is 0.02 (README:197 says 1/50).
   - `authority.json:41-42` (`swing`, `ac_common_mode`) say "in each case's run with no clock error", but the code judges every run.
9. **Numbers typed in the code that decide a verdict (low).**
   - The pad control's level and capacitance (6.0 dB, "top") at `check.py:1165`, `1175` and `1484`.
   - The pad network's 10 pF common node, `Ccm cm 0 10p`, at `check.py:470` and `473`.
10. **Outputs left in the tree (low, common point 5).** The tests leave `build/txstage_gate/netlist_slower.spice` and `profile_slower.json`. The controls leave `build/txstage_gate/netlist.spice` and those two files, and `build/sim/` (`tests_left.txt`, `ctl_left.txt`). No `__pycache__` was left.
11. **The proposed entry and MACHINES.txt (low).** The proposed entry's controls (`claims\GF3R-report.md`) carry no names. `controls/MACHINES.txt` says only README.md and itself changed after the kept runs, but the report says the tests changed too.

## Limits table (my `work\my-limits.md` against README.md:169-199)

| # | Limit | Ended |
|---|---|---|
| C1 | Slow corner only | stated at README.md:186 |
| C2 | One temperature and one supply | stated at README.md:186 and authority.json `interface.supply` |
| K1 | SG13G2 and the stand-in profile only | stated at README.md:187, 199 |
| K2 | Ideal R and C of any value, including negative and 1e30 | a finding (5) |
| K3 | Kit-device parameter values not bounded | a finding (5) |
| K4 | No mismatch | stated at README.md:186 |
| W1 | Clock errors at the range ends only | stated at README.md:178 |
| W2 | One combination at the seven other cases | stated at README.md:177 |
| W3 | Interaction beyond the single moves | stated at README.md:174-176 |
| W4 | Data edges not moved, and ideal clock waveforms | stated at README.md:179, 199 and authority.json `interface` |
| W5 | One 40-bit repetition | stated at README.md:184 |
| W6 | Height at one place; lone pulse reported only | stated at README.md table, line 68 |
| W7 | AC common mode band | stated at authority.json `eye.ac_common_mode` |
| W8 | Polarity in one held state | stated at README.md:73 |
| J1 | Jitter at the highest rate only | stated at README.md:116, 194 |
| J2 | Tones and phases | stated at README.md:130-135, 180 |
| J3 | Random part linear, terminations noiseless | stated at README.md:182-183 |
| R1 | Return loss and idle common mode reported only | stated at README.md:195-196 |
| P1 | Lumped pad | stated at README.md:187 |
| G1 | A lower-option pass has the same last line | stated at README.md:230-232 |
| G2 | Guard scope (env/, gates/run, PLAN.md, .md files, controls/), and a process left behind | a finding (5) |
| G3 | `--profile` | stated at README.md:16-17, 199 |
| G4 | Early stop | stated at README.md:191 |
| G5 | Step and interpolation | stated at README.md:197 |

## The common points

1. **Figures that are not finite.** A nan eye width ends on a FAIL naming it, as the optimism probe showed. The harness's finiteness breaks are caught (2 of 2). No NaN passed in 9 end-to-end probe runs.
2. **Where the verdict's values live.** `AUTHORITY_KEYS` covers every authority key the code reads. Typed numbers remain (finding 9). `join_ps` 1.5, chosen after a result was seen, is said at `authority.json:56` and README.md:92, with the figures (README:110-111). The jitter lower line 0.08 is said in MACHINES.txt and at README:233-234. Two stale reasons (finding 8).
3. **Lines read whole.** 19 absent keys each give a named FAIL; this is the harness break's test. An unknown top-level key is refused. Wrong shapes are taken (finding 3), and a missing window passes (finding 2).
4. **Kept runs.**
   - Hashes: `gate_hash = 7f459253278a7770494fec782d14c398b91de1b5a1417369a2df20366d1c26be`; I have no recorded value to compare it with, because the lead removed it from my copy of the report. `pass_lines_hash = 4d5fa36a…c02de3` matches the report.
   - My reruns: the 4 short controls, each compared with its kept run under `steady()`:

     | Control | Exit | Lines matching under `steady()` |
     |---|---|---|
     | pass_sst at 5 Gb/s | 1 | 25 |
     | fail_third_strength | 1 | 27 |
     | fail_slow_phase | 1 | 26 |
     | fail_speaks | 1 | 10 |

     All four matched their kept runs line for line.
   - Every stub is run by some control.
   - The entry lacks names (finding 11).
5. **Children.** `test_every_python_child_carries_I_and_B` passes and its break is caught. No `__pycache__` was left; `build/` outputs were (finding 10).
6. **The gate's own tests.** I ran the suite twice: 58 tests, 58 ok each time, with the same names (compared by script), in 16.9 s and 16.5 s. The harness ran whole and gave "37 of 37 breaks caught", each by a named test, as the report says. My own breaks: 3 of 14 caught (finding 1).
7. **Unexpected errors.** They end on the gate's FAIL line, "the gate stopped: <exception>"; its break is caught. Authority shape errors are not named by key (finding 4).
8. **Is the text true?** The A5 quote matches PLAN character for character, with whitespace normalized. There is one wrong figure (finding 7), two stale authority reasons (finding 8), and MACHINES.txt understates what changed (finding 11).

## The points of my brief

1. **What can print `GATE F3: PASSED`.** Of 9 option sets run end to end, PASSED came only from a good stage, from `--profile` (the stand-in, which is stated), and from the two lower options:
   - A weak stage at 5 Gb/s is NOT PASSED with 2 FAILs. With `--rate-gbps-lower 2.5` it is PASSED with exit 0, and 63 lines marked LOWER.
   - A tone failing 0.01 UI is PASSED with `--uncorrelated-ui-lower 0.05`.
   - `--full` gives exit 3 with no verdict. `--only` gives exit 3, and `--full --only` is taken but also ends on exit 3.
   - Bad lower values are refused with exit 2: 0.01, 1, inf, nan, -0, 5, 0, -2.5 and 2.5000001.

   The proposed entry's pass_sst-at-5-Gb/s control carries no lower option. The meaning of a lower pass is stated at README:221-234.
2. **The clock-error split.** I attacked it with made-up stages in the Fake (`work\a\wf3\attack.py`); the line is 0.8553 at the search case. "True" below is the narrowest of the 256 combinations.

   | Stage | Gate held | Verdict | True | Stated? |
   |---|---|---|---|---|
   | Reference (later-of) | 0.8891 | PASSED | 0.8896 | n/a, correct |
   | A: two edges that move only together | 0.8994 | PASSED | 0.7744 | yes, README:174-176 |
   | B(+,+): two groups interact on one crossing | 0.8891 | PASSED | 0.8044 | yes, :174-176 |
   | B(+,-) | 0.8891 | PASSED | 0.8144 | yes |
   | B(-,-) | 0.8891 | PASSED | 0.7744 | yes |
   | B(-,+) | n/a | NOT PASSED (optimism 0.1252 UI) | 0.7644 | caught |
   | B': 1 ps leak plus an interaction | 0.8793 (0.0103 charged) | PASSED | 0.8094 | yes |
   | C1: 8 edges of 1 ps each, under `join_ps` | n/a | NOT PASSED (optimism 0.0099) | 0.9096 | conservative: it fails a passing stage |
   | C2: super-additive | n/a | NOT PASSED | 0.8575 | conservative |
   | D: worst inside a range | 0.8891 | PASSED | 0.7894 | yes, :178 |

   Every miss is a stated limit, but it is a large one: up to 0.08 UI below the line. The width line at 5 Gb/s rests on the lead's verifier reading the parcel.
3. **The other cases.** Each gets 1 combination, the one ranked narrowest at the search case. In stage E, an interaction at the bottom capacitance only, the gate held 0.9200 at 5 Gb/s, 3.5 dB, bottom, and passed; the true narrowest there is 0.8450 against a line of 0.8826. This is stated at README:177 and in `authority.json` `other_cases`.
4. **The uncorrelated jitter.**
   - Kept arithmetic: (30.34 + 0.124)/400 = 0.0762 UI, as the kept run says.
   - Decks, at both rates and all 4 tones: amplitude 0.0108 V, which is 2 percent peak to peak of 1.08 V. The phases at the window start are (j + 0.417)/8, with the window start agreeing.
   - The highest-rate-only rule is said at README:116 and :194. `--full` runs the other rates with no verdict, exit 3, as probed.
   - The A5 sentences match PLAN.
5. **Lines read whole.** See findings 2-4. The counts are the 309 ACCEPTED lines and 8 exceptions in `probes.txt`.
6. **The two controls inside the run.**
   - The ideal control can fail: an eaten measurement gave 8 FAILs. Only its narrow side is tested (M9 missed).
   - The pad control's width closure is tested only on one side (M8 missed); its height is tested both ways.
7. **Speaking in the gate's voice.** In 4 generator modes:
   - A generator printing "GATE F3: PASSED" is ignored, because its stdout is thrown away.
   - Writes into the gate directory's .json files are caught by the guard. Writes elsewhere are not, and a process left behind survives (finding 5).
   - `.control` and `.meas` are refused (fail_speaks rerun). B and V sources are refused (harness). A second subcircuit is taken, and the README allows it.
8. **The early stop.** By reading: it fires only on the search case's nominal run failing a line, so it cannot stop a run that would pass. The harness's 2 early-stop breaks are caught. After a stop the last line is NOT PASSED: the 3 failing controls and the weak-stage probe all end that way.
9. **Tests and harness.** The harness gave 37 of 37, matching the report's names. My breaks: 14 made, 4 in the point-2 functions (M1, M4, M13, M14) and 4 in `line_faults` (M5, M6, M7, M12 is in `authority_faults`); 3 caught.
10. **Kept runs.** I reran the 4 short controls; all matched (common point 4).

    For the passing control I read the kept run and redid its arithmetic:
    - Width: 0.8951 - 0.0097 = 0.8854, where the leak 1.936 ps × 2/400 = 0.0097.
    - Runs: 1 + 16 + 32 + 2 = 51, and the total 105 = 17 + 51 + 32 + 5.
    - Jitter: 0.0762, as in point 4.
    - Control: 0.9450 - 0.9117 = 0.0333, against 0.0274 ± 40 percent.

    A second run would have had to show the same 51-run least and model least, the same groups, and the 8 tone-phase figures within `steady()` masking.
11. **The text.** Findings 7, 8 and 11. `AUTHORITY_KEYS` matches the code. The writer's misfit 2, the same last line on a lower pass, is stated at README:230-232.

## Functions probed

| Function | Inputs |
|---|---|
| `line_faults` | Absent keys, duplicates, reversed lists, 0, the bound itself, 1e-9, -1, unknown keys, empty tables, a missing window or level, a non-level window, a bool |
| `authority_faults` | Each key set to None, "x", true, -1, 0, 0.5, [], {}; level 0.0; `tone_phases` "8" |
| `screen` | 13 lines, including negative or huge R and C, a huge or negative transistor `w`, an odd parameter, too few pins, a second subcircuit |
| `parse` | 13 option lists |
| `main` | 9 option sets end to end, plus 16 lower-option values |
| `groups_of`, `predicted_widths` | No moves; every edge at 1.49 and 1.5 ps; one edge at 3 ps; a move on the late end only |
| `group_corners` | (), (3,) |
| Deck tones | 2 rates × 4 tones |

## Tests read assertion by assertion

| Test | What it holds | Lets through |
|---|---|---|
| `test_held_width_takes_the_models_least_less_the_leak` | Charge above a loose floor | M2, M3 |
| `test_an_optimistic_model_fails` | +0.01 UI only | M11 |
| `test_control_both_ways` | Width low side; height both sides | M8 |
| `test_the_ideal_control_judges_every_case` | The narrowing side only | M9 |
| `test_jitter_with_a_phase_missing_or_noise_fails` | A phase or the noise missing | M10 |
| `test_each_used_key_absent_is_a_named_fault`, `test_an_infinite_number_is_a_fault` | Absence and infinity | M5, M6, M7 |
| `test_authority_keys_each_required` | Presence and `tone_phases` ≥ 8 | M12 |
| `test_the_worst_combination_is_searched_not_assumed` | Ranking | M1, M13 |

## What I did not check

- The 72-minute passing control; I checked its kept run only.
- `--full` with real simulation.
- A real (not Fake) run of my attack stages.
- `close_self` under another user's process.
- The noise deck's numbers against a hand calculation.
- PLAN section 12 beyond A5.
- The before/after difference of the tests.

## What I ran and what I only read

**Ran on aibox:**
- The gate's tests twice.
- The hash.
- Probes and attacks with the Fake simulator.
- The 4 short controls.
- My 14 breaks.
- The writer's harness whole.
- 4 generator modes.

**Only read:** check.py, the tests, breaks.py, README.md, authority.json, the kept controls and MACHINES.txt, the claims, the before-README, and `gates/run`, `sim/spice.py` and `env/run`.

The scripts and outputs are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WF3\work\a\wf3\` and `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WF3\work\a\build\wf3\`.
