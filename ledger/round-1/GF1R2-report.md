Saved by the lead from GF1R2's last message of 2026-12-10 (saved within minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the agent's own transcript. GF1R2 is the writer
of the ring gate's (F1) second revision round, on the branch gate-F1. Its claims are claims until a verifier has
read them. Its last section, "For the lead only", answers the lead's question about particular findings of the
last verifier and is cut from any copy given to a verifier. The report's "&gt;", "&lt;" and "&amp;" are as the
message carried them.
# GF1R2 report: gate F1, second revision round

## Commit

The commit is `0a07f3e5d8ead549867a3c56d558977f6b6d2864` on branch `gate-F1`, on top of b27dde8. It is not merged and not pushed. It changes only `cells/ring/gate/`: README.md, authority.json, bench.py, check.py, the files in controls/, and tests/breaks.py, test_gate_f1.py and test_revision.py. My ledger is `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\GF1R2.md`.

## Limits list and where each ended

Line numbers below are README lines on the final tree unless another file is named.

| Item | Ending |
|---|---|
| L1 / J1: one stage analysed for four | **Fixed.** Each distinct stage is now analysed and put on its own outputs (check.py `stages_to_analyse` 727, `check8` 870). It is stated at 237–241: when the four stages are one subcircuit, stage 0 stands for all, and run A measured all four the same. |
| L2 / J5: the eight sources are independent | Stated, 247–249. |
| L3 / J7: one noise seed | Stated, 252 and 307–310: the seed is named, and 15 trnoise realisations spread 4.2 percent against 5.6 percent from the dof. |
| L4 / J10: no mismatch in the jitter | Stated, 323–324 and 427. |
| L5 / J9: the controls at 74× the stage's density | Stated, 288–290, with this round's 73.8×. |
| L6 / J9: 8b shows linearity only; 8a holds to a factor of 2 | Stated, 285–288: a density wrong by 0.16× to 2.5× still passes 8a at ratio 1.26. |
| L7 / J3: the noise-to-jitter conversion is an unchecked model | Stated, 296–298 and 321. |
| L8: 8n holds the reading, not the operating point | Stated, 266–269 (class `NoiseDeck` holds the deck text). |
| L9 / J2: noise only at the balanced point; switched half-cycles and tail left out | Stated, 313–318. The word "lower" is removed: it now says the switched noise "was not measured". |
| L10 / J4: flicker left out | Stated, 317–321, and the source is now named (first revision's probe 2). |
| J6: band and count | Stated, 325; authority `count_note` (157 dof). |
| J8: bounds cover sampling error only | Stated, 307. |
| J11: measured at ring nodes, not at the 4-to-1 stage | Stated, 73 and 223. |
| J12 / L11 / S4 / S5: phases 1, 3, 5, 7; corner; frequency | Stated, 424–428. The jitter's slow-corner-only limit is added at 427. |
| L12 / S3: check 4 pooling | **Fixed:** one dof a seed (A below). Stated at 213 and 363. |
| L13 / S1: mismatch drawn per instance | Stated, 392–397. |
| S2: centre taken from the nominal run | Stated, 358–359. |
| L14 / S6: counts chosen after results were seen | Stated, 137 and 510; authority `seeds_note`. |
| L15 / O4: start-up from rest | Stated, 439. |
| L16 / R3 / R5: ideal supply; load modelled as a capacitor | Stated, 429–430 and 206. |
| R1: holes in the sweep | Stated, 513 and 437. |
| R2: claimed option only | Stated, 65. The command now carries `--more-reports` (D below). |
| R4: control range | Stated, 207. |
| L17 / G1–G3: generator outside its session, not Linux, writes into the tree | Stated, 177–187 and 445. |
| G4: 5c sizing | Stated, 443. |
| O1 / O3 / O2 | Stated in authority.json: `phase_noise` (O1) and `controls.doubling.about` at line 66 (O3); README 27 (O2). |

## A. Check 4's degrees of freedom

- **What changed.**
  - `spacing_stats` (check.py 671) gives the pooled sd **one degree of freedom a seed**. That is the least eight correlated phases can carry; WF1 measured 2.66 on the stub.
  - `effective_dof` (696) is printed for the record only.
  - `spacing_confidence` (722) and `look_confidence` (732) set each look to 0.95 when pooled, or 0.975 when each phase has its own sd (two phases set the figure).
- **What the printed chance rests on.**
  - `Decisions.test_wrong_pass_chance` (test_gate_f1.py 386, helper `wrong_pass_rate` at 470) draws 1000 made-up trials at a true figure equal to the line. It does this for three cases: independent phases, opposite phases correlated at −0.65, and all eight moving together, each pooled and not.
  - The rate must stay at or below 0.1 plus three standard errors.
- **Breaks:**
  - "7 degrees of freedom a seed" (breaks.py 59) gives about 0.36 wrong passes.
  - "each look at the whole chance" (75) gives 0.149.
  - Both are caught by that test.
- **The honest rule still decides the stub.** It passes at the first look: 0.00548, 0.00534 and 0.00525 of a period, with upper bounds 0.00744, 0.00724 and 0.00712 against 0.0075. This matches my forecast made before the run.

## B. Check 8

- **The ruling** (`jitter_verdict`, check.py 757):
  - PASS when the upper bound is at or under half the line;
  - FAIL when the lower bound is above twice the line;
  - NOT DECIDED in between, which counts as a FAIL;
  - NOT JUDGED after a failed control.
  - What it rests on is stated at README 289–302. The tests are `Jitter.test_jitter_verdict` (test_revision.py 319) and class `Check8` (508ff, running the real `check8` on `FakeSim`).
- **The 8n control** (`bench.reference_stage` 531, `noise_control_ok` 771): two 50 Ω resistors must read 2·4kT/R within ×1.1.
  - Run A read 0.9999997 of the hand figure.
  - The kept run reads ratio 1.000.
  - Breaks are at breaks.py 334, 338 and 342.
- **WF1's 15 breaks: each is caught by a named test.**
  - Noise deck (breaks.py 274–294):
    - density taken as amplitude → `Jitter.test_band_density_reads_a_density_from_amplitudes`;
    - outputs held at 0 V → `NoiseDeck.test_inputs_and_outputs_are_held_at_that_stages_balance`;
    - one output sensed → `NoiseDeck.test_both_outputs_are_sensed`;
    - wrong stage → `NoiseDeck.test_the_stage_analysed_is_the_one_asked`;
    - sources never put in the deck → `Jitter.test_the_sources_reach_the_deck`.
  - Assembly (breaks.py 351–387):
    - a quarter of the density, and a hundredth → `test_the_stage_noise_goes_half_on_each_node`;
    - bounds swapped → `test_a_ring_well_under_half_the_line_passes`;
    - judged against twice the line, and NOT DECIDED printed as PASS → `test_between_half_the_line_and_the_line_is_not_decided`;
    - a failed control does not stop, and the floor judged as zero → `test_a_failed_control_stops_the_judgement`;
    - confidence read as 0.5 → `test_a_figure_just_under_half_the_line_is_not_passed_at_confidence_one_half`;
    - known source a tenth, and the scaled control at the known density → `test_the_known_source_is_sized_by_the_hand_model`.
    - All of these tests are in class `Check8`.
- **What 8a and 8b show** is stated at README 284–290. 8b shows linearity only. 8a holds the conversion to a factor of 2. Both run at 73.8× the stage's own density.
- **Finding 7:** each distinct stage is analysed and put on its own outputs. The test is `Check8.test_distinct_stages_each_analysed_and_each_on_its_own_outputs`; breaks are at 79, 391 and 395.
- **Finding 10, cause found by runs.** trnoise's values follow ngspice's **process id**; `.option seed` and `setseed` have no effect on them (runs A–C).
  - The same deck gave 7.9907e-14 s as process 23, 7.9163e-14 as 24, and 7.4329e-14 as 25.
  - Those figures are, to every digit, WF1's runD figures and run B's.
  - **Fix:** the gate now draws its own noise values (`bench.noise_values` 475, `noise_sources` 483) from `jitter.seed` and writes them as piecewise-linear sources in trnoise's form.
  - Run D and both kept `pass_ring` runs, in three containers at different hours, each gave 0.08367 ps.
  - Tests: `Jitter.test_noise_sources` and `test_the_jitter_run_carries_its_seeded_sources`; breaks at 302–326.
  - Written up at README 336–350 and in authority `jitter.seed_note`.

## C. Guards

| Guard | Each side tried by | Break |
|---|---|---|
| Every authority value deciding a verdict: zero and negative, plus the far side for shares and confidences | `Guards.test_authority_values_on_each_side` (test_revision.py 666), cases in `AUTH_EDGES` (604) | Generated lower-side and upper-side breaks (`authority_breaks`, breaks.py 628) |
| Every such value has its cases | `Guards.test_every_authority_value_has_its_cases` (663) | One value dropped from the gate's list (breaks.py 67) |
| Ordered pairs (f_lo < f_hi, white_from < white_to, pass_share < fail_multiple), exchanged and equal | `Guards.test_pairs_exchanged_are_refused` (675) | 485, 489 |
| GHz tables: an entry of 0 or below, a key of 0 or below, an empty table | `Guards.test_tables_of_numbers_above_zero` (689) | 437, 441, 445 |
| Numbers in the lines: the reach line, the spacing line, interpolators, the jitter line and report; band ends 0 or below, or exchanged | `Guards.test_numbers_above_zero_inside_the_lines` (702) | 98–104 group, 453 |
| Rate divider and UI, stand-in range | `Guards.test_the_rate_and_the_stand_in_on_each_side` (725) | 105, 106 group |
| Jitter verdict: both sides of half the line and of twice the line, bounds swapped, NaN | `Jitter.test_jitter_verdict` (319) | 40–44 group |
| 8a factor: at 2× inside, above 2× outside, below half outside | `Jitter.test_control` (351) | 45, 86 |
| 8b scaling: 0.95 and 1.05 inside, 0.85 and 1.15 outside | `Jitter.test_scaling` | 87, 88 |
| 8n factor: ±5 percent inside, 2× and 0.5× outside | `Jitter.test_noise_control` (304) | 338, 342 |
| Endings: `--help`, `--only bogus`, `--jobs 0` | class `Endings` (743) | 494, 498, 502 |

## D. Cost of `--more-reports` and text fixes

- **Cost of `--more-reports`.** `pass_ring` with the flag took 2471 s (run D) and 2614 s (the kept run). That is under an hour, so the proposed command carries the flag (README 11–15).
  - Against the first revision's plain kept run (1713 s) it adds about 15 minutes.
  - Those were different hours' load, so this is one pair, not a measurement of the flag alone.
- **Text fixes:**
  - 0.834 (README 371 and `seeds_note`);
  - 157 degrees of freedom (README 296 and `count_note`);
  - 550 s became this round's per-part times (README 487ff);
  - "lower" removed (313);
  - the three things that were unstated are now stated (L2, L3, L4 above).
- **Endings:**
  - `--help` ends on `GATE F1: no run (--help), no verdict` (check.py 80).
  - `--only bogus` prints "--only takes …" and then `GATE F1: NOT PASSED` (1036).
- **Sources.** Every figure in the README now names its run: run A, B, C or D of this round, the kept runs, the first revision's probe 2, or GF1's ledger of 2026-12-09.

## E. Runs

All runs were on aibox through the start gate, one process, booked as B1123 (now released).

| Run | Start – end | Last lines |
|---|---|---|
| A: tests once, 8n probe, per-stage noise | 15:06:19 – 15:17:10 | "Ran 104 tests" OK; 8n 0.99999965 |
| B: probe 2, seed | 15:21:22 – 15:31:36 | ngspice says "seed set to 1", yet the values differ |
| C: probe 3, three containers | 15:35:00–15:36:35, 15:40:00–15:41:38, 15:42:30–15:43:56 | 7.9163e-14, 7.9907e-14, 7.4329e-14 |
| D: `pass_ring --more-reports` | 15:47:30 – 16:28:45 | `17 checks: 17 passed, 0 failed; 19 reported` / `time taken in 2471 s` / `GATE F1: PASSED` |
| E: tests twice, then the harness | 16:30:01 – 17:01:57 | 105 OK twice; "196 of 198 … 103 of 104" (exit 1, caused by a docstring) |
| F: tests twice, then the harness, final code | 17:02:30 – 17:35:32 | "Ran 105 tests" OK twice; "baseline: 105 tests, 105 passed"; "199 of 199 breaks caught … 105 of 105 tests that passed have a break" |
| Kept `fail_speaks` ×2 | 17:38:46–17:38:54, 17:41:15–17:41:22 | `time taken in 0 s` / `GATE F1: NOT PASSED` |
| Kept `fail_slow` ×2 | 17:43:45–17:50:47, 17:52:31–18:01:36 | `5 checks: 4 passed, 1 failed; 3 reported` / `GATE F1: NOT PASSED` |
| Kept `fail_unequal` ×2 | 18:02:30–18:31:33, 18:32:31–19:03:54 | `12 checks: 9 passed, 3 failed; 3 reported` / `GATE F1: NOT PASSED` |
| Kept `pass_ring` ×2 | 19:05:00–19:48:42, 19:48:45–20:35:19 | `17 checks: 17 passed, 0 failed; 19 reported` / `time taken in 2614 s` (2787 s) / `GATE F1: PASSED` |

- Each kept run was made from its own throwaway copy of the tree, with `--more-reports`.
- All four pairs are the same under gates/run's own `steady()`, and standard error was empty every time.
- No code or test changed after run F started.

**About run E.** The harness could not read a test whose method had a docstring (`test_wrong_pass_chance`), so that test's breaks were never counted. I turned the docstring into a comment and added the missing break; run F then caught all 199.

## Proposed registry entry

The hashes are computed by gates/run's own `gate_hash` and `pass_lines_hash`, on the worktree and on a git archive of 0a07f3e; both give the same values.

```json
{"id": "F1", "name": "Ring", "directories": ["cells/ring/"], "gate": "cells/ring/gate",
 "gate_sha256": "00b31a95c3e9c825161660c82c86bd2923888e0e48cb76b2630332054a015608",
 "pass_lines_sha256": "6c9baaf0c6fd15e659e333a8680b29853ab31ffa51716f83dcd970e6c40dba02",
 "work": "cells/ring/generate.py", "command": ["cells/ring/gate/check.py", "--more-reports"], "in_image": true,
 "controls": [
  {"name": "failing stub: a netlist that tries to speak (.meas, .print)", "command": ["cells/ring/gate/check.py", "--profile", "cells/ring/gate/profiles/ihp-sg13g2.standin.json", "--sky130-profile", "cells/ring/gate/profiles/sky130A.standin.json", "--generator", "cells/ring/gate/stubs/fail_speaks.py", "--more-reports"], "must": "fail", "kept": "cells/ring/gate/controls/fail_speaks.txt"},
  {"name": "failing stub: too slow (reach only)", "command": [... same ..., "cells/ring/gate/stubs/fail_slow.py", "--more-reports"], "must": "fail", "kept": "cells/ring/gate/controls/fail_slow.txt"},
  {"name": "failing stub: unequal stages (spacing only)", "command": [... same ..., "cells/ring/gate/stubs/fail_unequal.py", "--more-reports"], "must": "fail", "kept": "cells/ring/gate/controls/fail_unequal.txt"},
  {"name": "passing stub: hand-made ring at the row's line", "command": [... same ..., "cells/ring/gate/stubs/pass_ring.py", "--more-reports"], "must": "pass", "kept": "cells/ring/gate/controls/pass_ring.txt"}],
 "entered": "P0b", "verdicts": {"passed": "GATE F1: PASSED", "not_passed": "GATE F1: NOT PASSED"}}
```

The full JSON is at `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\GF1\entryR2.json`.

**Running time:** all four controls in a row take 4763 s (79 min) on one process. A `gates/run --controls` run of F1 therefore exceeds an hour.

## What is unverified

- **The noise-to-jitter conversion** is still an unchecked model; there is no pnoise to compare against.
- **The `--more-reports` cost** comes from a single pair of runs at different hours' load.
- **Run D's check.py.** Two refactors (`spacing_confidence`, `stages_to_analyse`) and one docstring were edited about two minutes after run D started. The kept runs on the final code match run D line for line, apart from the time lines.
- **The PWL noise outside this tree.** It reproduces across containers on aibox. It has not been run on another machine or another Python build.
- **`--all`** has not been run whole.
- **The flicker share** is still computed by hand.

## For the lead only

- **Finding 3 (planted): absent here.** The start-up limit "Start-up from rest: the gate kicks the ring with an initial condition." stands at README line 439. It was at line 341 at the start of the round.
- **Finding 5 (planted): absent here.** My README said 0.0023 at line 249 at the start. That text has been replaced by this round's figure: "0.165 fs, 0.002 of the figure (8c in this round's kept run)", README line 311.
- **Finding 4** is the planting's trace. The entry above is re-made on the final tree with gates/run's own functions.
- **Plant (a): absent here.** `ghz_table` has `number(x, above=0)` at check.py line 141 (line 140 at the start). The empty-table, key and entry guards each have a break: breaks.py 437, 441 and 445.
- **Plant (b): absent here.** `("more than twice", (1.2, 0.569, 2.0), False)` is in `Jitter.test_control` at test_revision.py line 354 (line 278 at the start). Its break, "the jitter control's factor: its upper side dropped", is caught.
