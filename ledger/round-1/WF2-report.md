Saved by the lead from WF2's last message of 2026-12-10 (saved within minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the agent's own transcript. WF2 is the verifier of
the sampler's gate (gate F2) after its revision round, on a copy of the gate's branch in which the lead had planted
errors (key-WF2.md, hashed in the ledger before the copy was planted; not shown to the verifier). The report's
"&lt;" is as the message carried it.

# WF2 report: gate F2 after its revision round

Everything below rests on files I read in `verify\WF2\` and on four runs I started on aibox through the start gate. All four ran in the pinned image with `--jobs 1`, and aibox's load was about 6 on 12 cores throughout:
- **probe1**: tests, breaks, the writer's harness, hostile stubs, unexpected errors. 13:36 to 13:39.
- **The passing control**: 13:48:45 to 13:58:28. The gate printed "in 580 s".
- **Check 3 at five held phases** on the passing stub: 14:06 to 14:21. The gate printed "in 909 s".
- **The fail_half_gain control**: 14:25 to 14:38. The gate printed "in 798 s".

My bookings were B1109 and B1112, both released. The outputs are under `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WF2\work\` (`run1\build\wf2\probe1.txt`, `pass_new.txt`, `phases_new.txt`, `half_new.txt`, `analysis_out.txt`, `my-limits.md`).

## Findings, most serious first

1. **A stated limit was taken out: memory beyond one cycle, or any pattern other than check 1's.** The old README stated it at `before\...\README.md:168`. The new README states it nowhere.
   - It is still true. Every timed and judged input uses the one pattern (+400, −small, −400, +small)×4 (`check.py` `pattern()`, 447–451).
   - The writer's report says "9. Memory beyond one cycle — stated, line 221". README line 221 is now "Inputs between those run".
   - Every line number the report gives from item 9 onward is now 2 lines off (for example report 226 against README 224, and 246 against 244). So two lines were removed from that list after the report was written.

2. **A stated limit was taken out: the 5a floor can fail an honest, fast sampler.** The old README stated it at `before\...README.md:170-172`. The new README states it nowhere. `authority.json` `control_below_smallest.floor_note` still says "the README says why"; it does not.
   - This is real. The input is d_c = exp((a − t_d − τ)/τ) (`check.py:1044`), and 5a fails by name when d_c < 2 µV.
   - By my arithmetic, a sampler with τ ≈ 18 ps that resolves 25 mV in about 180 ps gives d_c ≈ 1.9 µV, so it fails the gate on 5a alone.

3. **A stated limit was taken out: "any kit but the profile's".** The old README stated it at line 163. The new README's list does not.
   - It is still true, and stronger than before. The allow-list holds only `sg13_*` transistors (`authority.json` `netlist_rules.transistor_models`), and `sim/kits.py` has transistor lines only for ihp. No sky130 or gf180 sampler can be judged at all.

4. **The proposed registry hash does not match this tree.**
   - `gate_sha256`, computed with `gates/run`'s own `gate_hash` on `tree\`: `9a5f1f90300d779b000ae3b36be17de25292b39c23705e52de0ab0647084001a`. The report proposes `4b830f5f…`.
   - `pass_lines_sha256` matches: `ea01c0c8…`.
   - The files are LF. Something in `cells/sampler/gate/` differs from commit 62e8ff7, consistent with findings 1 and 5. The entry as proposed would fail `gates/run` on this tree.

5. **A figure in the README is not the kept run's.** `README.md:259` gives check 1 at 0.700 V as "271.7 / 254.3 ps". The kept `controls/pass.txt` line 11, my rerun, and the report (line 170) all give **281.7** ps.

6. **A decision that is right at the deadline and falls back later is not seen, and this is stated nowhere.**
   - Validity is read at one instant, edge + 333.3 ps (`check.py:461`). The crossing is the first one after the edge (`rise=1`/`fall=1`, line 467).
   - The README requires that both outputs "hold the decision until the next rising edge's decision is made" (line 54). No check holds that, and the limits list does not say so. Line 240 speaks only of a retimer.

7. **5a's "the fit predicts" drops the fit's own balance correction e.**
   - The fit is t = a − τ ln(d + e) (`fit_side`). But `pred = a - tau*math.log(dc)` (`check.py:1067`), and d_c is computed without e as well.
   - From the kept figures (τ 123.19, a −349.2, e −0.1395 mV), the fit's own prediction is 469.0 ps, not 456.5 ps. Against the measured 443.1 ps that is a difference of −25.9 ps, not −13.4 ps, against a line of 30.8 ps. 5a still passes, but with about 5 ps of room, not 17.
   - The fit itself is very poor: at 25 mV it gives 106 ps, against 273.1 ps measured.

8. **The README's list of "the gate's own lines and counts" (181–189) leaves out entries that decide a verdict.** All of these are in `AUTH_KEYS` and absent from the list:
   - `clock.verdict_rate` and `clock.bit_periods_per_clock_period` (these set the verdict clock);
   - `clock.stretched.high_in_half_periods`;
   - `tone.eye_rate` (this sets check 1's second input);
   - `interface.generator_timeout_s`;
   - `netlist_rules.transistor_models`.

   In the other direction, `offset.chi2_p` is required and listed, but the code never reads it; only `chi2_z` is used.

9. **Numbers typed in the code decide a verdict.**
   - 5a's input "one tau after the line": the `- tau` in `check.py:1044`.
   - Its fallback to "half the smallest": `su.A / 2.0`, line 1047.
   - The conditioning ramps of 20 ps in the balance search: `bench.py:115`.
   - The `round(x, 6)` that decides "the instances do not all differ": line 758.

   None of these is in `authority.json`, and the README's list of what lives in code only does not name them.

10. **The tests miss most of my breaks of the round's code.** I made 17 breaks and the tests caught 3 (M2, M11, M15). The 14 not caught, every test still passing:
    - the phase gap judged on one sign only;
    - 5a's verdict always PASS;
    - 5a's agreement always true;
    - check 2 ignoring validity at the deadline;
    - check 3's held tone at half the frequency;
    - a part run (`--only`) allowed to end PASSED;
    - the kit-hash comparison disabled;
    - a process left behind by the generator not refused;
    - check 3's edge-of-search count dropped;
    - validity read at 2× the deadline;
    - the crossing threshold at half the supply;
    - 5a's input forced to the smallest;
    - extra files from the generator let through;
    - 0b's same-circuit check dropped.

    So for point 3 of my brief: the deadline, the thresholds and the start of the clock edge in the decks are not held by any test. The gate behaves correctly today in each of these places (shown by stand-in runs and by probe1), but no test guards it.

11. **Smaller text points.**
    - README:140 says the restart step is "up to the tone's full height". My figure is 77.3 mV at the slope phases at 1.5 GHz, about half of the 150 mVpp.
    - `balance_note` says "the last 3.4 uV". The last step is 8 mV × 0.4 × 0.6¹³ = 4.18 µV. This note predates the round.
    - `--draw` accepts 0, −5 and 99999999, outside `seed_range`, and the run still ends PASSED.
    - The FAIL line for a crashing simulator ends on a dangling ":" because the log tail is cut away. It does still name "exit -11".
    - The default command's profile, `profiles/ihp-sg13g2.json`, does not exist in this tree. The verdict command ends on its own FAIL line (ProfileError) until parcel A delivers the profile.
    - PLAN's row says noise "is reported with no pass line". The gate reports only that noise was not run. This is stated (README 201), but nowhere does it say this departs from the row.

12. **Two figures in my brief are not the file's.** Your brief says the offset line is 40 mV. `spec/targets.json` holds 45.0, and the gate uses 45. The writer's reading of the rate, the eye height and check 4 is discussed under point 11 below.

## My list of limits (`work\my-limits.md`, written before reading the README's list)

| Item | Ended |
|---|---|
| C1 slow corner only | stated, README 203 |
| C2 mismatch at the slow corner only | stated, README 203 |
| K1 SG13G2 only; other kits cannot be judged | **a finding** (3) |
| K2 the kit's mismatch model trusted | a finding (minor; stated nowhere) |
| K3 only the kit's ngspice directory is hashed | a finding (minor). probe1: uid 1000, and the simulator's own files (spinit, binary) are not writable, so it cannot be exploited in the pinned image; it is stated nowhere |
| P1 the stand-in profile | stated, 239 and 251 |
| P2 0d is weak | stated, 236 |
| B1/B2 ideal clock (no jitter, no load on clk), ideal input sources on judged checks | a finding (minor; stated nowhere) |
| B3 the load | stated, 208 and 240 |
| B4 time step | stated, 191–192 |
| R1 what the resolve time measures | stated, 162; `authority` `deadline_from` |
| R2 falls back after the deadline | **a finding** (6) |
| R3 pattern and memory beyond one cycle | **a finding** (1) |
| R4 inputs between those run; no 6 Gb/s eye | stated, 221–223 and 145 |
| R5 the common-mode range is the parcel's choice | stated, 49–51 |
| T1 120 MHz only, purely common | stated, 119–126 and 209 |
| T2 phase gaps | stated, 213 |
| T3 four held phases; the restart | stated, 214–215 |
| T4 no tone on check 4, the fit and the balance point | stated, 147, 163 and 230 |
| T5 offset at the middle of the range only | stated, 217 |
| M1 the conversion is the lead's | stated, 224 |
| M2 monotonicity assumed | stated, 221–223 |
| M3 the final input is a report | stated, 163 |
| O1 40 instances | stated, 218 |
| O2 offset on the stretched clock | stated, 164 |
| O3 the draw | stated, 242 |
| W1 one reading of 3 GHz | stated, 230 |
| N1 noise | stated, 201 |
| F1 5a's floor fails a fast sampler | **a finding** (2) |
| F1 a poor fit | stated, 244–247 |
| F2 the half-gain control is a stub | stated, 169 |
| S1 settling is not a verdict | stated, 28–32 and 237 |
| I1 the parcel's generator is absent | stated, 3–5 |
| I2 writes elsewhere | stated, 233–235 (confirmed: probe1's stub wrote `cells/sampler/gate/PLANTED_BY_GENERATOR.txt`; the gate said nothing) |
| I3 processes | stated, 92 |
| I4 topology and power | stated, 167 and 231 |

Old README against new, limit by limit: three of the old limits are dropped and still true (findings 1, 2, 3). "Offset drift with temperature" now sits under corners (203).

## The eight common points

1. **A figure that is not finite.** I put NaN or inf into nine places through the tests' stand-in run (`run1\wf2\options.py`): check 2, check 2 with inf, the balance point, the ladder, the 5a crossing, check 4's reference, a negative crossing, all-zero offsets, and the power report.
   - Every judged figure ended in a FAIL naming it.
   - A NaN power is printed in a report line. Power has no line, so nothing is judged on it.
   - `netlist.measures` refuses `nan` (a test holds this).
   - A negative resolve time is accepted by `judge_resolve`, but ngspice's `from=` makes one impossible.

2. **Where the verdict's values live.** See findings 8 and 9.
   - Every entry in `AUTH_KEYS` is refused by name when absent; the test exists and the harness breaks it.
   - Choices made after results were seen are stated: the offsets per rate (with the figures), the resized stub, the 450 ps line that was removed.

3. **Lines read whole.** Absent, wrong-shape and unknown keys, a missing `rests_on`, and the eye's rate are all named by FAIL lines, with tests, and the harness breaks them all. I made my own break M15 (the eye rate not required) and it was caught.

4. **Kept runs.** All compared under `steady()`:
   - `fail_speaks`: identical.
   - The passing control: identical, 44 lines, `GATE F2: PASSED`.
   - `fail_half_gain`: identical, 44 lines, NOT PASSED with 7 FAIL lines.

   The entry's names, commands and musts agree with the README's table and with `controls\` and `stubs\`. Its `gate_sha256` is wrong (finding 4). Every stub is run by a control. I did not run `fail_small_pair`.

5. **Children.** A logging `python3` wrapper recorded the gate's calls: the check itself and three generator runs, every one with `-I -B`. After the runs, nothing was new in the tree outside `build/` except the hostile stub's own planted file, and there was no `__pycache__`.

6. **Can the gate's own tests fail?**
   - 68 tests ran twice on the desktop and twice in the image: the same names each time, all OK. One test is skipped on Windows only.
   - The writer's harness in the image: "baseline … 68 passed, 0 skipped", and **"40 of 40 breaks caught, each by the test named for it"**. That reproduces the report.
   - Five of its breaks made again from its text (W1–W5): all caught, by the named tests.
   - My own breaks: see finding 10.

7. **Errors the gate does not expect.**
   - A missing profile: `FAIL -- … ProfileError: no profile at …`, then NOT PASSED.
   - ngspice crashing (a stand-in that kills itself with SIGSEGV): `FAIL 4 the deck f2_bandwidth gave no figures: … exit -11`.
   - The simulator timing out (`timeout_s` 1 in a copy): "did not finish in 1 s".
   - A generator that leaves a process: refused at 0a, and the process killed.
   - A generator that writes an extra file: refused by name.

   Each cause is named truly. No message I saw covers two causes.

8. **Is the text true?** See findings 1, 4, 5, 7 and 11.
   - `rests_on.common_mode_tone_line` says "show every F2 line met with it on". The tone note and A4 name four lines. The gate follows the four and leaves check 4 without the tone, which the writer flags. The lead should rule on this.
   - A7's rows for F2 agree with `rests_on`.

## The points of my own brief

1. **The tone.**
   - The tests' deck checks plus my M11 break show the tone on both pins, at 75 mV peak and 120 MHz, in `f2_resolve`, `f2_final`, `f2_control` and the eight offset decks.
   - I recomputed the phases with my own arithmetic for draw 1 and five other draws, at both rates, both signs and both ends of the range:
     - 1.5 GHz: 16 phases per sign; the largest gap is 25.20° for every draw, so no phase is farther than 12.6° from one met.
     - 1.25 GHz: 24 phases; the largest gap is 18.24°.
   - The gate's figure is right for every draw. No phase is left unmet within 30°.
   - Not held by any test: the frequency in the held tone (M6), and the phase gap of the other sign (M1).

2. **Check 3's held phases.** I ran 45, 67.5, 90, 112.5 and 135° on the passing stub with draw 1.

   | Held phase | \|mean\| + 3 × bound |
   |---|---|
   | 45° | 33.26 mV |
   | 67.5° | 34.73 mV |
   | 90° | 35.05 mV (identical to the kept run's) |
   | 112.5° | 34.52 mV |
   | 135° | 32.85 mV |

   For this stub the worst is at the value extreme. The argument is still only argued: an offset with comparable value and slope terms would peak between the four held phases, by up to a factor of √2 of the effect. The restart step (up to 77 mV in reset) can move the offset either way; the README's "penalised" is asserted, not shown.

3. **The resolve time.**
   - It is measured at the sampler's own outp and outn pins, from the clock's 50% crossing to both outputs past 0.9 and 0.1 of the supply, at the first crossing after the edge. That is what the README says.
   - A decision with the wrong sign at the deadline is caught.
   - A decision that falls back after the deadline is not caught (finding 6).
   - No test holds the deadline or the thresholds (finding 10).
   - Check 1 and check 2 figures in the kept run equal the report's. The README has one error (finding 5).

4. **The metastability line.**
   - 18.714 mV recomputed: Q⁻¹ difference 0.3143.
   - The final input from the kept run: 9.347 and 12.018 mV, the same as the gate's.
   - A sampler slower at 21 mV is unseen; this is stated. With a larger input that is slower, the report says "not found" and nothing FAILs.
   - The conversion is stated as the lead's.

5. **The offset.**
   - My χ²₃₉ 5% quantile by series is 25.6954 (factor 1.2320); every bound and figure in the kept run checks to within 0.02 mV.
   - The seeds 888599 and 841236 are those of `random.Random(1)`.
   - Probability of passing one phase, by Monte Carlo against the line of 45 mV:

   | True value | Mean 0 | Mean 2.5 mV |
   |---|---|---|
   | 36 mV | 0.46 | 0.62 |
   | 40 mV | 0.16 | 0.26 |
   | 44 mV | 0.04 | 0.08 |

6. **5a.** Its input is 1.44 mV, a seventeenth of the smallest input. So it shows only that check 1 can fail, not that it fails just below the line; the passing stub resolves 18.71 mV in time and 5a still passes. It can fail an honest sampler two ways: through the floor (finding 2), and through a poor fit against the 25% band (finding 7).

7. **The options.** I ran 19 option sets through the stand-in: `--settling`, `--tone-off`, both together, the `--only` variants, `--jobs`, `--draw`, abbreviations, and repeated flags. Only the full-order `--only 0,1,2,3,4,5,6` and the `--jobs`/`--draw` variants end PASSED. No option or pair gives a pass with less than the whole verdict run. A runner can still choose `--draw`; the run prints the draw.

8. **The parcel's voice.** A hostile generator printed `GATE F2: PASSED` to stdout and stderr; that went only to a kept file. Its write into the gate's directory was not noticed (stated). A lingering process was refused and killed. B, `.include`, `.control`, `.meas`, `$` and an extra file were each refused by name.

9. **Tests without breaks.** N1–N5 (missing crossing, NaN output, chi-squared, an R element, a FAIL not stopping the pass): each was caught by its own named test. N6 (a measurement not asked for) was not caught by its test: the count guard still refuses the log, so the claim holds by another route. The harness: 40 of 40, by name, as reported.

10. **Kept runs.** See common point 4. My times: 580 s and 798 s inside the gate at load about 6, against the writer's 918 s and 972 s.

11. **The text and the six misfits.**
    - The rate: the lead's word, and the gate does exactly that; nothing kinder.
    - The 5 Gb/s eye height at the 6 Gb/s clock: stated at README 145 and in `eye_rate_note`. It is a reading for the lead to take.
    - Swept or argued (check 3): see brief point 2.
    - Controls not under `gates/run`: true; and the proposed hash is now wrong.
    - Check 4 without the tone: conflicts with `rests_on`'s "every F2 line"; the lead should rule.
    - 28 tests with no break: confirmed as a gap (finding 10).

## What I did not check

- The `fail_small_pair` control; `gates/run --controls=F2`; any profile but the stand-in.
- Any corner, kit or draw other than draw 1 on aibox (other draws only in arithmetic).
- Check 3 at 225° and 315°.
- The `--settling` and `--tone-off` endings in a real simulation; only through the stand-in.
- The rule (c) on Linux beyond the harness's test.
- Whether ngspice's `.tran 10p` limits the accuracy of the crossing times.
- The writer's ledger was not read in detail.

Points 1–3 of my brief rest partly on reading the decks' code, not on decks the gate wrote.
