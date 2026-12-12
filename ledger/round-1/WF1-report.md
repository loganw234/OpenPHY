Saved by the lead from WF1's last message of 2026-12-10 (saved within minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the agent's own transcript. WF1 is the verifier of
the ring's gate (gate F1) after its revision round, on a copy of the gate's branch in which the lead had planted
errors (key-WF1.md, hashed in the ledger before the copy was planted; not shown to the verifier).

# WF1 report: gate F1 after its revision round

I ran three controls and they all repeated their kept runs. I also found two text errors in the README and one removed limit. The larger problems are in check 4's statistics and in how far check 8 can be trusted:

- Check 4 assumes 7 degrees of freedom a seed. The passing stub's own spacing data does not support that.
- Nothing tests the noise-analysis half of check 8. Fifteen breaks of my own in the round's new code were caught by none of the 78 tests.

My answer on check 8: keep it as a report. It could be a pass line only if it is judged against half the line.

Folders: everything is under `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WF1\work\` (scratch copies c1, c2, c3; logs runA1, runA2, runB, runC, runD; `my-estimate.md`; `my-limits.md`; `stats.py`). The tree was not changed.

## Findings, most serious first

1. **Check 4's "7 degrees of freedom a seed" is not true on the passing stub, so its bounds are too narrow.** I ran 20 mismatch seeds of pass_ring at 1.25 GHz, vctl 0.6006 V, in the image (runD; 171 s; aibox load about 4 to 9). The pooled sd is 0.000913, which gives 0.00548, exactly the kept figure.
   - The eight phases' own sds range from 0.000693 to 0.001059.
   - The correlation of phase k with phase k+4 is −0.46, −0.72, −0.67 and −0.60.
   - The covariance's effective degrees of freedom (trace² over trace of the square) are 2.66 a seed. Twenty seeds of 7 truly independent dof would read about 5.2 by this estimator.
   - Using the largest phase's own sd, the figure is 0.00635. Its upper bound at 20 dof is about 0.0086, above the line 0.0075, so that look does not decide it.
   - By my simulation, the chance of a wrong pass at a true figure equal to the line is 0.083 at 7 dof a seed. It rises to 0.175 at 4 dof and 0.227 at 3 dof, against the "at most 0.1" the gate prints.
   - The claim is made at `check.py` lines 653–666 and 1234–1236, README 280–282 and 288–290, and authority.json `spacing.seeds_note`.

2. **No test reaches the assembly of check 8 or its decks; 15 of 15 of my breaks went uncaught.** The writer's harness reports 74 of 74, and I reproduced that in the image.
   - I made 15 breaks, one at a time, in copy c2. All 78 tests passed on each (runC).
   - A stand-in run of `main()`, with the simulator replaced by a model ring, then printed `PASS   8` for nine of them:

     | Break | Gate's line 8 |
     |---|---|
     | Each node given a quarter of the density | 0.0502 ps PASS |
     | Own run given a hundredth of the density | 0.0071 ps PASS |
     | Bounds swapped | 0.55 ps PASS (it should be NOT DECIDED) |
     | Judged against twice the line | 0.70 ps PASS |
     | NOT DECIDED printed as PASS | PASS |
     | A failed control does not stop the judgement | PASS |
     | Floor judged against zero | PASS |
     | Confidence read as 0.5 | 0.55 ps PASS |
     | Known source sized for a tenth of the move | PASS |

   - Only "the scaled control run at the known density" is caught at run time, by 8b.
   - The noise-deck breaks cannot be seen by 8a to 8c at all, because the known source bypasses the `.noise` analysis:
     - density taken as amplitude, not its square;
     - outputs held at 0 V, not at balance;
     - one output sensed instead of the difference;
     - stage 0 analysed instead of stage 1;
     - sources never put in the deck (this one fails 8a as NaN at run time, but no test catches it).

3. **A limit was removed from the README.** The "before" README (line 193) says: "Start-up from rest: the gate kicks the ring with an initial condition." The writer's ledger (item 11) and report ("start-up 341") list it as stated. It is not in the tree's README; line 341 there is duty cycle, and every reference the report makes from line 341 on is one line late. It is still true: `bench.py` line 253 kicks the ring with `.ic`.

4. **The proposed `gate_sha256` does not match the tree.** `gates/run`'s own `gate_hash("cells/ring/gate")` on the copy gives d1d1727f…da7d; the report proposes 4523960c…3253. The `pass_lines_sha256` (6c9baaf0…ba02) matches. The gate directory has changed since the writer's commit, which fits findings 3 and 5. The entry must not be entered as proposed.

5. **README line 249** says the floor is "0.023 of its figure". The kept run says 0.0023 (0.165 fs against 70.96 fs), and so do README line 375 and the report.

6. **README line 240–241 says 8b "is the plain demonstration that the measurement tells the line from twice the line".** Report line 31 says the same. 8b shows only that the measurement is linear, a square-root scaling; any linear measurement passes it, whatever the conversion's error.
   - 8a with a factor of 2, at the observed ratio 1.198, lets a density error from ×0.17 to ×2.79 pass.
   - In stand-in runs, a ring at 0.50 ps whose model error is 1.9× or 0.52× gets PASS 8a and `GATE F1: PASSED`.
   - Both controls run at 74 times the parcel's own density (4.29e-20 against 5.82e-22). None of this is stated.

7. **With four distinct stages, only `ring_stage_1`'s noise is analysed** (`bench.py` line 501). The README (215–216) says "one stage" and never says the other three are taken as equal to it.

8. **The proposed command leaves out reports the plan's row requires.** PLAN §6 row F1 asks for "the others are reported" (supply options) and "the same generator's sky130 result is reported". The proposed command has no `--more-reports`, so both print "not run". README 408–409 states the cost, but the departure is not in PLAN A7.

9. **Smaller text and code points:**
   - README 289–290 and authority `seeds_note` give "0.81" for distinct stages at the second look; my chi-square (my own and Wilson–Hilferty) gives 0.834.
   - README 246 and `count_note` say "156 degrees of freedom"; the code uses 157 (161 intervals − 4).
   - README 393 says "input capacitance and sweeps about 520 s"; the kept run shows 263 + 287 = 550 s.
   - README 251–252 calls the switched half-cycles' noise "lower". That is true of the stub, not of any stage a parcel may write. A stage quiet at balance and noisy while switching is unseen.
   - `--only bogus` ends with no `GATE F1` line, exit 2. `--help` ends with exit 0 and no verdict line.
   - Not stated anywhere: the eight sources are independent (only the differential density is matched), there is one noise seed (`jitter.seed` 1, with nothing on what another seed would give), and the jitter is measured without mismatch.

10. **Repeatability of trnoise is unexplained.** The gate's whole pass_ring run repeated exactly. But in my two direct probes, the same deck at `.option seed=1` did not repeat (P1: 0.8216 against 0.8360; runD: 0.0799 against 0.0792 ps). I did not find the cause.

## Check 8: a pass line or a report

**My estimate**, written at 13:22:55 before I read the hand model (`work\my-estimate.md`): 4kTγ·gm with γ about 1, gm_in about 16 mS, g_load about 5.3 mS and C about 616 fF gives about 7e-22 A²/Hz for the difference. Through kT/C, an RC window and the slew 6.41 mV/ps, that is about 0.030 ps per crossing, so **about 40 fs for edges one bit apart, sure to a factor of 3** (15 to 120 fs). An Abidi floor cross-check gives 15 fs.

**The gate's figures:** 71 fs, with an injected density of 1.16e-21 A²/Hz. That is 1.7 times my density and 1.7 times my jitter, the right order for these devices. The hand model on the kept inputs gives 66 fs.

**The conversion, checked by run (probe P1 in the image):**
- `trnoise` with na = sqrt(S/2Δ) produced, across three runs, 0.999, 1.022 and 1.004 of S·R/4C on a 1 ns RC node, and 0.98 on a 100 ps node.
- Its value between samples is linear: the time-weighted rms is 0.82 to 0.84 of na, against sqrt(2/3) = 0.8165.
- So the factor of 2 for a one-sided density is right, and giving each node half the difference's density is right for the differential mode.
- "White to about 50 GHz" is loose: the density there is sinc⁴ = 0.164 of the asked value. It is 0.996 at 2.5 GHz, so it does no harm.
- `m` against separate instances in `.noise` (P2): w=1u with m=10, ng=10, and ten instances all give 7.952e-12 A/√Hz. There is no route there to a device whose noise `.noise` does not see.

**The statistics:** I reproduced the bounds with my own chi-square: 0.06498 to 0.07827 (dof 157). The fractions 0.774, 0.880, 0.903, 0.975 and 4e-6, and flicker at +19% of the variance (+9.3% of the rms), match my own integrals.

**Answer:** a **report**, or a pass line only if it is judged against half the line (0.285 ps).
- The gate's own README says a PASS within a factor of 2 of the line "is not to be relied on", yet the code passes it.
- The revision brief asks the gate not to "pass a check the measurement cannot resolve".
- The controls cover only the transient half, and nothing tests the `.noise` half (finding 2).
- For the passing stub it makes no difference: 71 fs, with my estimate at 40 fs, is 8 times under the line.

## Limits list (`work\my-limits.md`, written before reading the README's own)

| Item | Ending |
|---|---|
| J1 only stage 1 is analysed | a finding (7) |
| J2 noise taken at balance only; tail and switched half-cycles | stated at README 250–253; the word "lower" is a finding (9) |
| J3 injected noise is a model | stated at README 250, 256–260, 320–322 |
| J4 flicker left out | stated at README 253–256, 323 |
| J5 the eight sources are independent | a finding |
| J6 band and count | stated at README 261–270; authority `count_note` |
| J7 one noise seed | a finding |
| J8 bounds cover sampling only | stated at README 256–260 |
| J9 8a/8b at 74× the density; 8b passes any linear measurement | a finding (6) |
| J10 corner and frequency | stated at README 317–318 and 328; "not with mismatch" is a finding |
| J11 measured at ring nodes, not the 4-to-1 stage | stated at README 66–67, 209–210, 334–335 |
| J12 phases 1, 3, 5, 7 | stated at README 328–329 |
| R1 sweep holes | stated at README 339–340 |
| R2 claimed option only | stated at README 195, 307–313; the plan's reports are a finding (8) |
| R3 ideal supply, regulator | stated at README 330–331 |
| R4 control range | stated at README 64, 176–177 |
| R5 interpolator load as a capacitor | stated at README 334–335 |
| S1 mismatch per instance | stated at README 297–305, 336–337 |
| S2 centre from the nominal run | stated at README 277–279 |
| S3 pooling | stated at README 280–282, but untrue on the stub: a finding (1) |
| S4 tuned frequency | stated at README 325–327 |
| S5 slow corner only | stated at README 317–318, 338 |
| S6 seed counts chosen after results | stated at README 124–126 |
| G1 a process outside the generator's session | stated at README 170–171 (confirmed by run) |
| G2 not Linux | stated at README 164–165 |
| G3 writes into the tree | stated at README 172–175 |
| G4 5c sizing | stated at README 343–344 |
| O1 phase-noise formula | stated at authority `phase_noise.source` |
| O2 sky130A | stated at README 26–27 |
| O3 doubling the attached load | stated at authority `controls.doubling.about` |
| O4 start-up from rest | a finding (3) |

## The eight common points

1. **Not finite.** In stand-in runs, a NaN density gives `FAIL 8 … not a finite number`; a NaN own figure fails 8a, 8b, 8c and 8 by name; `--line-ghz nan` is marked and NOT PASSED. In prediction.json, NaN is refused by `parse_constant` and 1e999 by `isfinite`. I found no route to a pass.
2. **Authority.** All 44 values are present with reasons. Two pairs are not checked for order: `f_lo` against `f_hi`, and `white_from` against `white_to`. Lines chosen after results are marked.
3. **Lines read whole.** I read `line_faults`, `other_faults` and the shapes. The harness's subtests cover a key that is absent, of the wrong shape or unknown. I did not add cases of my own.
4. **Kept runs.** Against the kept runs, under `steady()`'s masking (` in N s` at a line's end; also any indented line starting `python` and a digit):
   - fail_speaks: identical.
   - fail_slow: identical. 150 s, against 259 s kept, at load about 6 to 9.
   - pass_ring: identical, every check 8 figure included, `GATE F1: PASSED`. 1472 s at load about 9 to 10.

   Commands are as proposed. The entry's gate hash is wrong (finding 4). fail_unequal was not run.
5. **Children.** One child, carrying `-I -B` (read in the code and in the test `Children`). After each of my run steps, no new file was left in the tree outside `build/`.
6. **Tests.** 78 passed twice in the image with the same names. The harness printed "74 of 74", and five of its breaks I made again myself gave exactly the failures it reports. My own 15 breaks: 0 caught (finding 2).
7. **Unexpected errors.** An unknown option, `--line-ghz -inf` and `--jobs 0` each end on `GATE F1: NOT PASSED`. `--only bogus` and `--help` do not (finding 9).
8. **Text.** README figures against the kept runs and my own arithmetic: findings 3, 5, 6 and 9. Everything else I checked matches (the 4 and 8 bounds, the fail_unequal figures, the 0.9 V option at 1.206 and 1.57 GHz, the total of 3314 s).

## The brief's points

- **2.** Check 4's figures and bounds reproduced (0.00548/0.00499/0.00608 and the others). Undecided after the second look is a FAIL in the code. Chance of passing (simulated with 200,000 draws, at 7 dof): 0.997 at 0.85 of the line, 0.887 at 0.90, 0.427 at 0.95, 0.085 at 1.00, 0.010 at 1.05. Judging at the tuned frequency, up to 2% low, can credit a figure up to 2% over the line in ps; README 326 states this.
- **4.** `--all`, `--more-reports`, `--jobs 4`, all three together and `--keep-waves` each give `GATE F1: PASSED` with the full verdict. `--line-ghz 1.0` is marked on every line. A line within 1e-9 of 1.919 counts as F1's. Every `--only` run says "no verdict".
- **5.** A generator that prints the verdict: discarded, and the gate passes. Writing into the gate's directory: unseen, and it passes. Changing authority.json: `FAIL (a)`. A child that escapes its session: alive after the gate, writing 25 s later (stated). An in-session child: killed. B, I, `.include` and `.control` lines: refused at 5b. Node `0` and internal nodes named `p0`/`n0` are accepted by the screen; I did not simulate whether they stay local to the subcircuit. In the container: uid 1000, the Python library is not writable, the tree is.

## Not checked

- fail_unequal was not run.
- `--all --more-reports` was not run for real; only in the stand-in.
- No sky130 run.
- I did not see whether an internal node named `p0` reaches the gate's `p0` in ngspice.
- The cause of finding 10.
- Writability of ngspice's start-up scripts (my search found no `spinit` path).
- The tree's README against the writer's committed copy, which is not in my folder.

Everything above was run unless I said it was read. All runs were on aibox, one process at a time, each through the start gate. Bookings B1105 and B1110 are released.
