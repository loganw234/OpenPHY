Saved by the lead from GF2R2's last message of 2026-12-10 (saved within minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the agent's own transcript. GF2R2 is the writer of
gate F2's second revision round (the sampler's gate), on branch gate-F2. Unverified: no verifier has read it.
# GF2R2 report: gate F2, second revision round

## Commit

The commit is **7c52555** on branch `gate-F2`, on top of 62e8ff7, in the worktree `C:\Users\logan\source\repos\OpenPHY-parcels\gate-F2`.
- It has the Co-Authored-By line. Nothing was pushed and nothing was merged.
- Only `cells/sampler/gate/` changed: README.md, authority.json, bench.py, check.py, the three changed files in controls/, tests/test_gate_f2.py and tests/break_gate.py.

## Limits: three lists side by side

The three sources are my list, WF2's table, and the README before GF2R's revision (`git show 62e8ff7^:cells/sampler/gate/README.md`, lines 160–175). Lines below are in the committed README.

| Item (which lists hold it) | Ended |
|---|---|
| Noise (mine, WF2 N1, old) | stated, README 285 (and 178, where the gate departs from the plan's row) |
| Corners and temperature; offset drift with temperature (mine, WF2 C1/C2, old) | stated, README 288 |
| Any kit but SG13G2 / the profile's kit; only `sg13_*` allowed (mine, WF2 K1 "a finding", old) | **restored**, README 292 |
| The kit's mismatch model trusted (mine, WF2 K2 "a finding") | **added**, README 296 |
| Only the kit's ngspice directory hashed; ngspice's binary and spinit not hashed (WF2 K3 "a finding") | **added**, README 296–299 |
| Supply ideal: no droop or noise (mine, old) | stated, README 300 |
| Ideal clock (no jitter, no load on clk) and ideal input sources on the judged checks (WF2 B1/B2 "a finding") | **added**, README 301 |
| Layout and the load (mine, WF2 B3, old) | stated, README 305 |
| Tone between the pins and the sampler; 120 MHz only, purely common mode (mine, WF2 T1) | stated, README 128 and 306 |
| Tone phases between those run; four held phases; the restart step (mine, WF2 T2/T3) | stated, README 310 (77.3 mV, also at 148) |
| Common mode: offset, fit, 3 GHz, kickback and 5a at mid-range only; the range is the parcel's (mine, WF2 T5/R5, old) | stated, README 316 |
| Offset statistics, 40 instances (mine, WF2 O1) | stated, README 319 |
| Memory beyond one cycle; other patterns (mine, WF2 R3 "a finding", old) | **restored**, README 322 |
| Inputs between those run; monotonicity (mine, WF2 R4/M2) | stated, README 324 |
| A decision that falls back after the deadline (mine, WF2 R2 "a finding") | **mended** (section A), and what stays unseen is **added**, README 327 |
| The conversion is the lead's; the error-ratio assumption (mine, WF2 M1, old) | stated, README 330 |
| The edge sampler (old) | stated, README 332 |
| Kickback onto a neighbouring sampler (mine, old) | stated, README 334 |
| One reading of 3 GHz; no tone on check 4 (mine, WF2 W1/T4) | stated, README 336 and 176 |
| 5a's floor can fail an honest fast sampler (mine, WF2 F1 "a finding", old) | **restored**, README 337; `floor_note` (authority.json line 179) now points at it and is true |
| 5a and a poor fit (WF2 F1b) | stated, README 182–187 and 355 |
| Gaming the stimuli (mine) | stated, README 342 |
| The generator writes elsewhere; parameter names (mine, WF2 I2) | stated, README 344 |
| Processes left behind (WF2 I3) | stated, README 100 |
| Sizes follow the profile only weakly, 0d (mine, WF2 P2, old) | stated, README 347 |
| `--settling` is not a verdict (mine, WF2 S1) | stated, README 28–37 and 348 |
| Stand-in profile (mine, WF2 P1) | stated, README 350 |
| What follows the sampler / a retimer (mine) | stated, README 351 |
| The draw (mine, WF2 O3) | stated, README 353 |
| The regeneration tau is unheld and the fit is poor (mine) | stated, README 355 |
| The half-gain control is a stub (WF2 F2) | stated, README 180 |
| The parcel's generator is absent; the default profile is missing (WF2 I1, brief F) | stated, README 3–6 and 21 |
| Time step and simulator settings (WF2 B4) | stated, README 272 |
| Offset on the stretched clock (WF2 O2) | stated, README 175 |
| The final input is a report (WF2 M3) | stated, README 174 |
| Topology and power (WF2 I4) | stated, README 178 and 300 |
| What the resolve time measures (WF2 R1) | stated, README 173 |

## Sections A to G

Line numbers are in check.py unless another file is named.

**A. The decision must hold to the next edge.**
- `hold_at` (line 456) reads both outputs once more at the next edge minus one edge time. The fraction comes from `resolve.hold_read_edges_before_next` (authority.json line 113).
- The extra `.meas` reads sit in the existing decks (lines 471–472), so no new simulation is needed.
- `judge_resolve` (lines 694–701) fails a decision that falls back, by name.
- What holds it:
  - Tests: `HoldsWhatTheGateDoes.test_judge_a_decision_that_falls_back_is_caught` (test_gate_f2.py 951), `test_the_decision_is_read_again_before_the_next_edge` (989), and `test_check_1_fails_a_decision_that_falls_back` (1050), a stand-in whose outputs fall back.
  - Breaks: break_gate.py lines 158 and 160.
- On the real stubs the hold read failed nothing new.

**B. 5a uses the fit as fitted, e included** (lines 1070–1109).
- The input is `exp((a - td - k*tau)/tau) - e`, and the prediction is `a - tau ln(d + e)`.
- A new report line gives the fit at the smallest input against the measured time. The passing stub prints "predicts 106.0 ps against 273.1 ps measured".
- The 5a input is now 1.584 mV, about a sixteenth of 25 mV. The fit predicts 456.5 ps and the stub measures 438.0 ps, against a band of 30.8 ps.
- The README says what 5a shows and how good the fit is (lines 182–187).
- What holds it: `test_5a_input_is_the_fits_own` (1074), which asserts the input, e and the prediction, and breaks at break_gate.py lines 144, 162 and 164.

**C. The gate's own entries.**
- The README list (README 202–278) has 59 entries, one per line. `Readme.test_the_readme_lists_every_entry_and_no_other` (1220) holds it to `AUTH_KEYS` both ways; break at line 174.
- `chi2_p` is now used: z must give it (lines 779–781). Test `test_chi2_p_must_match_z` (1195); break at line 170.
- Typed numbers moved to authority.json:
  - `taus_after_line` and `fallback_of_smallest`;
  - `regeneration.balance_ramp_ps` (bench.py 111–117), test 1005, break 166;
  - `offset.same_within_mv`, replacing `round(x, 6)` (line 784), test 1202, break 172.
- The remaining typed numbers are named in README 268–278, including the exponent cap of 700.
- `--draw` outside `seed_range` is refused (lines 876–878). Test `test_draw_outside_its_range_is_refused` (1110); break at line 168.

**D. Whether check 4 can carry the tone (report only; `spec/` is unchanged).**
- Today `deck_bandwidth` (lines 569–586) is one deck: a 16-step search on the stretched clock, with 4 sine phases and 1 DC instance (5 instances).
- A free-running tone advances 72° of the 120 MHz tone per stretched period, so each search step would see a different common mode.
- Carrying the tone means check 3's held-tone method at 4 phases: 4 × 5 = 20 instances, about four times check 4's present cost. I have not measured check 4 on its own, but check 3's eight decks of 20 dominate the run.
- The held tone would also bring the 77.3 mV restart step.
- Not done; this is for you to rule on.

**E. One named test per uncaught WF2 break, each added to the harness.**
- The 14 WF2 breaks are at break_gate.py lines 122–148. Plant (a)'s form is at 150, and a value break for `Judge.test_good` is at 152.
- Wrong output: 154. Before its own edge: 156.
- In all the harness now has 68 breaks, up from 40, and there are 95 tests, up from 68.
- The two old Judge tests now assert the fault text whole (test_gate_f2.py 467 and 472).

**F. Text.**
- The restart step is 77.3 mV (README 148 and 314).
- `balance_note` says 4.18 µV.
- A failing deck's message is kept whole, joined with " | " (line 655). Test `test_a_failing_deck_is_named_whole` (1186); break at line 176.
- The missing default profile, and how the gate ends then, is at README 21.
- Noise against the plan's row is at README 178.
- The figures are named with their kept run (README 18, 183–187, 310, 355, 369).

**G.** The kept runs were remade from throwaway copies and compared with a second fresh run. The tests ran twice and the harness ran whole. All runs are listed below.

## Runs

Desktop times are -0700. aibox's clock reads +0100. Every run went through `startgate.sh GF2R2`.

- **Quick test run:** ended 14:56:25. "Ran 95 tests … FAILED (errors=2)": the two generator tests caught the wrong `Refused` class. Fixed.
- **Batch 1** (aibox 22:57:35 → 23:01:01; booking B1121, released):
  - tests twice, "Ran 95 tests" / "OK";
  - harness: "baseline: … 95 tests, the same names both times; 95 passed, 0 skipped" / "67 of 68 breaks caught … 1 missed".
  - The miss was the old one-sided break, which my new helper's hold reads hid. I mended the helper (test_gate_f2.py 448–449).
- **Batch 2** (23:03:49 → 23:49:21; B1122, released):
  - tests twice OK;
  - harness, 3m14s: "68 of 68 breaks caught, each by the test named for it";
  - controls, run A, kept:
    - pass: exit 0, 828 s, "18 passed, 0 failed" / "GATE F2: PASSED";
    - fail_half_gain: exit 1, 892 s, "11 passed, 7 failed" / "GATE F2: NOT PASSED";
    - fail_small_pair: exit 1, 791 s, "8 passed, 10 failed" / "GATE F2: NOT PASSED";
    - fail_speaks: exit 1, 0 s, "0 passed, 2 failed" / "GATE F2: NOT PASSED".
- **Batch 3, run B** (23:50:06 → 00:31:33; B1135, released 16:31):
  - pass 790 s, half_gain 871 s, small_pair 809 s, speaks 0 s, with the same verdicts;
  - `compare.py` (gates/run's `steady()`): "all four the same" (45, 45, 43 and 10 lines), both for run A against run B and for controls/ against run B.
- **Batch 4, on the committed tree** (00:32:38 → 00:36:35): tests twice "Ran 95 tests" / "OK"; harness "95 passed, 0 skipped" / "68 of 68 breaks caught, each by the test named for it", exit 0.

## Registry entry

The hashes come from gates/run's own functions on the final tree. I did not add the entry to `gates/parcels.json`: F2 is still reserved there.

```json
{"id": "F2", "name": "Sampler", "directories": ["cells/sampler/"], "gate": "cells/sampler/gate",
 "gate_sha256": "47968d9dfb146fb132dac2beeed65635bec50ebaf5420e3c586b8a19ff040c93",
 "pass_lines_sha256": "ea01c0c8245120c576376fc2e73e87ecbaf77dce09f21c604f79d54d22246788",
 "work": "cells/sampler/generate.py", "in_image": true,
 "command": ["cells/sampler/gate/check.py", "--profile", "profiles/ihp-sg13g2.json"],
 "controls": [
  {"name": "passing stub", "command": ["cells/sampler/gate/check.py", "--work", "cells/sampler/gate/stubs/pass", "--profile", "cells/sampler/gate/profile_standin_sg13g2.json", "--draw", "1", "--jobs", "1"], "must": "pass", "kept": "cells/sampler/gate/controls/pass.txt"},
  {"name": "failing stub: half regeneration gain", "command": ["...", "stubs/fail_half_gain", "..."], "must": "fail", "kept": "cells/sampler/gate/controls/fail_half_gain.txt"},
  {"name": "failing stub: small input pair", "command": ["...", "stubs/fail_small_pair", "..."], "must": "fail", "kept": "cells/sampler/gate/controls/fail_small_pair.txt"},
  {"name": "failing stub: speaks in the netlist", "command": ["...", "stubs/fail_speaks", "..."], "must": "fail", "kept": "cells/sampler/gate/controls/fail_speaks.txt"}]}
```

The three "..." commands follow the passing stub's form.

## What is unverified

- The controls were not timed under `gates/run --controls` itself, because F2 is not registered.
- I did not read every older test assertion by assertion for "asserts the value". The new tests and the two Judge tests do assert values.
- The check-4 cost in D is an estimate.
- The README's "18.2 deg at 1.25 GHz" comes from GF2R's `--settling` run, which was not rerun this round.
- The 5a report line says "the fit is held only near the control's input" on every stub, including fail_half_gain, where 5a's agreement line fails. "Held" there means tested, not met.
- My first ledger entry's heading time (15:02:40) was typed rather than taken from `date`. The next entry corrects it.

## Section E: judging functions, inputs tested, tests

| Function | Inputs tested | Test (test_gate_f2.py line) |
|---|---|---|
| `judge_resolve` | good (300 ps exact) | `Judge.test_good` 462 |
| `judge_resolve` | low or high output not valid (fault text whole) | 467, 472 |
| `judge_resolve` | missing crossing gives inf; NaN | 477, 483 |
| `judge_resolve` | decision falls back | 951 |
| `judge_resolve` | the later output is taken; one output only | 960 |
| `judge_resolve` | a time from before its own edge, or from the previous edge | 970; break 152 on `Judge.test_good` |
| `phase_gap` | four offsets (25.2) | 494 |
| `phase_gap` | one offset | 501 |
| `phase_gap` | all phases in one part of the circle (360 − 3 steps) | 1029 |
| `phase_gap` | one phase (360); none (360) | 1033 |
| `phase_gap` | one sign spread and the other single | 1038 |
| `offset_figure` | the line | 914 |
| `offset_figure` | chi2_p mismatch | 1195 |
| `offset_figure` | same within 1e-8 or 1e-3 mV | 1202 |
| `offset_figure` | edge-of-search count, through `main` | 1056 |
| `final_input` | between two points | 896 |
| `fit_side` | recovers a known fit | 905 |
| `sine_amplitude`, `chi2_lower` | known values | 934, 931 |
| 5a block | verdict | 1062 |
| 5a block | agreement inside or outside the band | 1067 |
| 5a block | input and prediction with e | 1074 |
| check 2 block | invalid at the deadline ("4 of 64") | 1043 |
| `finish` | part run | 1089 |
| `finish` | kit changed | 1096 |
| `finish` | missing check; fail; settling and tone-off | 872–886 |
| `run_generator` | extra files | 1145 |
| `run_generator` | process left behind | 1151 |
| `run_generator` | `-I -B` | 362 |
| `check_0` | other circuit under `--mismatch` | 1157 |
| `check_0` | rewritten netlist | 171 |
| `resolve_measures` | deadline at= | 982 |
| `resolve_measures` | hold at= | 989 |
| `resolve_measures` | 0.9 and 0.1 thresholds and windows | 997 |
| `bench.search_input` | locked tone at the tone's frequency | 1013 |
| `bench.search_input` | phase held at every edge | 513 |
| `bench.search_input` | ramp from authority | 1005 |
| `run_deck` | failing message whole | 1186 |
| `main` | `--draw` out of range (lo−1, hi+1, −5; hi passes) | 1110 |
| README vs `AUTH_KEYS` | both directions | 1220 |

## For the lead only

I searched each item with Python on my own committed tree (7c52555), not only with grep.

- **Finding 1 (the memory-beyond-one-cycle limit):** absent from my tree. README line 322 reads "Patterns: memory is tested one cycle back …; longer runs of one bit, slow drift of the inputs and other patterns are not."
- **Finding 5 (271.7 ps):** absent. The README stub table at line 369 says 281.7 ps, as `controls/pass.txt` prints.
- **Finding 4 (the hash mismatch):** the planting's trace. The entry above was taken fresh on the final tree.
- **Plant (a):** absent. check.py line 731 is `g = [b - a for a, b in zip(ph, ph[1:])] + [ph[0] + 360.0 - ph[-1]]`.
  - It showed a real gap in the suite. That gap is now covered by `test_phase_gap_counts_the_gap_across_360` (test_gate_f2.py 1029), whose break (break_gate.py line 150) is exactly the `or [360.0]` form, and it is caught.
- **Plant (b):** absent. test_gate_f2.py line 465 is `self.assertAlmostEqual(worst, 300.0, places=3)` in `Judge.test_good`.
  - The harness now needs that value: the wrong-edge break at break_gate.py line 152 is caught by `Judge.test_good`.
- **Findings 2 and 3** were dropped by my first revision and are restored, at README 337 and 292.
- **The 40 mV in your brief to WF2 against 45 in the file:** noted; nothing in my work depends on it.
