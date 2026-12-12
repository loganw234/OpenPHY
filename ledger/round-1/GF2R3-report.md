Saved by the lead from GF2R3's last message of 2026-12-10 (saved within minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the agent's own transcript. GF2R3 is the writer
of the sampler gate's (F2) third revision round, on the branch gate-F2. Its claims are claims until a verifier has
read them. Its last section, "For the lead only", answers the lead's question about particular findings of the
last verifier and is cut from any copy given to a verifier. The report's "&gt;", "&lt;" and "&amp;" are as the
message carried them.
# GF2R3 report: gate F2, third revision round

Gate F2 now passes its passing stub and fails its three failing stubs, with check 4 carrying the tone. The tests passed twice (125 of 125, the same names both times) and the break harness caught 101 of 101. Two things are open:

- **Run B was not run.** It is the second fresh run of the four controls, for the masked comparison. I hand it to you below.
- **I departed from the brief in 5a.** The brief says a missing crossing is a FAIL of 5a. Under that rule the honest passing stub failed 5a (section B). I changed it; the decision is yours.

## Commit

The branch `gate-F2` is at **522eeb3**, in the worktree `C:\Users\logan\source\repos\OpenPHY-parcels\gate-F2`. Nothing was merged or pushed. Three commits on top of 7c52555:
- fd030bf: sections A to E.
- 693abf9: 5a's handling of a missing crossing. This is the code.
- 522eeb3: the remade kept runs and the README's figures. Only `README.md` and `controls/` change.

## Limits: my list and WF2b's

In my list, every README line number below is of 522eeb3.

| Item | Ended |
|---|---|
| Noise | stated, README line 300 "Noise of any kind (thermal, flicker, of the clock): no figure" |
| Slow corner only | stated, README line 303 "Corners: only the profile's slow corner" |
| One kit | stated, README line 307 "Any kit but SG13G2" |
| The kit's models trusted | stated, README line 311 "The kit's own models: the gate trusts" |
| Ideal supply | stated, README line 315 "The sampler's supply: ideal." |
| Ideal clock and inputs | stated, README line 316 "The clock and the inputs on the judged checks are ideal sources" |
| Schematic only, load without wiring | stated, README line 320 "Layout: schematic only, no extracted parasitics" |
| Tone at the pins | stated, README line 321 "The common-mode tone between the receiver's pins and the sampler" |
| Tone phases between those run | stated, README line 325 "Tone phases between those run: checks 1, 2 and 5a" |
| Common mode at the ends only | stated, README line 331 "Common mode: checks 1 and 2 run at both ends" |
| 40 instances | stated, README line 334 "Offset statistics: 40 instances." |
| One pattern | stated, README line 337 "Patterns: memory is tested one cycle back" |
| Inputs between those run | stated, README line 339 "Inputs between those run" |
| Two reads of the decision | stated, README line 342 "Holding the decision: the outputs are read at the deadline and once more" |
| The 18.71 mV conversion | stated, README line 345 "The conversion behind 18.71 mV" |
| Edge sampler has no line | stated, README line 347 "The edge sampler: no metastability line" |
| Kickback between samplers | stated, README line 349 "Kickback onto a neighbouring sampler" |
| "Passes 3 GHz" is one reading, tone at four held phases | stated, README line 351 "\"Passes 3 GHz\": one reading of four (above), at the middle of the range, with the tone held at four phases" |
| **Nominal netlist only in checks 1, 2, 5** | stated, README line 353 "The sampler's own offset at the small inputs: checks 1, 2 and 5 run the nominal netlist only" (new) |
| **`edge_ps_designed_for` unused** | stated, README line 357 "The declared edge: `clock.edge_ps_designed_for` is read, held to a number above 0 and printed (0c), and used by nothing" (new) |
| 5a against a fast honest sampler | stated, README line 360 "The control 5a can fail an honest, fast sampler" |
| **5a fails a decision made the wrong way** | stated, README line 363 "5a also fails a sampler whose control decision is made the wrong way" (new, section B) |
| Gaming the stimuli | stated, README line 370 "A circuit built to behave well only under this gate's stimuli" |
| What the generator can still write | stated, README lines 372 and 379 "The generator (WF2b's finding 1; the lead's ruling)" / "What the generator can still write unseen" |
| 0d is weak | stated, README line 386 "That the sizes follow the profile" |
| `--settling` | stated, README line 387 "Under `--settling` every line is the same line" |
| Stand-in profile | stated, README line 389 "The stand-in profile is not parcel A's" |
| **`--work`/`--profile` free** | stated, README line 390 "`--work` and `--profile` are free: the gate prints `GATE F2: PASSED` for whatever directory and profile it is given" (new) |
| After the sampler | stated, README line 393 "What follows the sampler" |
| One draw | stated, README line 395 "The draw: a parcel's run differs" |
| tau not held | stated, README line 397 "The regeneration time constant: reported, held by no line" |
| Values typed in the code | stated, README lines 283 and 286: "the transient's step is 10 ps ... and also a cap on its own internal step" / "a crossing more than a thousandth of a ps before its own edge is a fault" |

Where WF2b's table ended "a finding":

| WF2b item | Ended |
|---|---|
| K4 schematic only | stated, README line 320 "Layout: schematic only, no extracted parasitics; the load is four reference inverters and nothing for wiring." |
| K5b `edge_ps_designed_for` unused | stated, README line 357 (above) |
| R5 nominal netlist | stated, README line 353 (above) |
| O4 "same" is a bucket | mended (section D); stated, README line 260 "two instances no further apart than this are the same ... a distance between two offsets, not a rounding step" |
| C3 wrong side's fit | mended (section B); stated, README line 186 "Of one side, the worse" |
| C4 fallback text false | mended (section B); stated, README line 186 "Two fallbacks, each named in the line" and `authority.json` `control_below_smallest.about` |
| T1 the generator's writes | mended (section A); stated, README lines 372 and 379 |
| T3 `--work`/`--profile` free | stated, README line 390 |
| T4 authority not range-checked | mended (section D); stated, README line 123 "Since GF2R3 each entry is also held to its kind and a range" |
| T5 10 ps step mis-described | stated, README line 283 "the transient's step is 10 ps ... also a cap on its own internal step, which can be no larger" |
| B1 check 4 without the tone | mended (section C); stated, README line 165 "Check 4 (the input passes 3 GHz) carries the tone as check 3 does" and line 351 |

WF2b's items ending "stated" are all still stated, at the lines in my list. Its line numbers have shifted since its review.

## Sections A to H

**A. What the generator can reach**
- **Imports:** `check.py` now imports everything at the top, including `ctypes`, `hashlib`, `signal` and `ThreadPoolExecutor`. `multiprocessing` is gone: `run_many` (check.py:833) uses threads.
- **`sys.path`:** `close_path()` (check.py:349) takes every directory of the tree off `sys.path` before the parcel's first process, and prints how many it took. The kept runs show 3. `entry()` restores them when the gate ends.
- **Watch:** `own_marks()` and `own_changes()` (check.py:362, 376) hash the gate directory's files and list the names at the tree's top. `finish()` (check.py:1456) prints a named FAIL on any change.
- **Tests:**
  - `WhatTheGeneratorReaches.test_no_module_from_the_tree_after_the_generator` (test_gate_f2.py:1642). It checks that no module from the tree is loaded and no tree entry stays on `sys.path`, at five option sets: `--jobs 2`, `--jobs 3 --settling`, `--jobs 2 --tone-off`, `--jobs 2 --only all` and the default.
  - `test_a_hostile_generator_changes_only_the_line_that_names_it` (:1650). The generator writes 39 modules with Python's own names (`multiprocessing`, `pickle`, `socket`, and so on) into the tree's top and the gate's directory. It runs at `--jobs 2` and at `--jobs 2 --settling`. The output differs from a clean run only by the watch line and the count line, and ends `GATE F2: NOT PASSED`.
  - `test_own_changes_are_named` (:1667).
- **Breaks:** "A: the tree left on sys.path after the generator", "A: the gate's own directory not watched" and "A: names added at the tree's top not named". All are caught.
- **README:** lines 372–385 say what the generator can still write unseen: elsewhere in the tree, `build/` outside its output directory, and later runs' inputs.

**B. 5a**
- **One side:** prediction and control are of the worse side. That is the larger tau, or the positive on a tie (check.py, the 5a block; `deck_control` check.py:789 uses that side's balance point and sign).
- **Fallbacks:** `dc <= 0` and `dc >= A` are each named. A negative input never reaches the floor test.
- **Flat ladder:** tau not above 0 is a named FAIL.
- **Late only:**
  - 5a passes only by a late decision. NaN, a hold fault, a time before its edge, or every crossing in time is each a FAIL of 5a by name.
  - **Departure from the brief:** run A at fd030bf showed that the passing stub's control at 1.584 mV leaves crossings missing, because no decision is made within the period. The brief's rule made the passing stub fail 5a.
  - `missing_crossings()` (check.py:911) now treats a missing crossing as late only when:
    - the cycle was not valid at the deadline, and
    - the other decision is not held at the deadline or before the next edge.
  - Otherwise it is a FAIL by name: "valid at the deadline" or "made the wrong way". This is yours to overrule.
- **Tests (ThirdRound):**
  - `test_5a_of_the_worse_side_either_way` (:1357). These are probe 3b and its mirror; it reads the stretched instance's own source.
  - `test_5a_falls_back_by_name_when_the_balance_term_covers_the_input` (:1380) and `..._not_below_the_smallest` (:1389).
  - `test_5a_passes_only_by_a_late_decision` (:1394): nan, missing-while-valid, hold, in time.
  - `test_5a_a_decision_not_made_within_its_period_is_late_and_one_made_the_wrong_way_is_not` (:1406).
  - `test_5a_with_a_flat_ladder_is_named` (:1418).
  - `test_5a_agreement_on_both_sides` (:1349): −0.3, −0.2, +0.2, +0.3 tau.
- **Breaks:** F1, F2, F3; "B: 5a passes on any fault of the control"; "B: a flat ladder not named"; "B: 5a's stretched instance always on the positive side". That last one was missed on the first harness; the test was mended to read the stretched source. Three more cover the missing-crossing rule. All are caught.
- **Text:** README line 186 and `control_below_smallest.about` follow the code clause by clause.
- **What 5a shows** (README line 191): check 1 can fail on this sampler by a late decision, on the worse side, at the input that side's fit places. It does not show where check 1 starts to fail, nor anything of the better side.
- **New effect on the failing stubs:** on `fail_half_gain` and `fail_small_pair`, 5a's first line now FAILs ("made the wrong way"). This is stated at README line 363.

**C. Check 4 carries the tone**
- One deck per held phase (0, 90, 180, 270), `deck_bandwidth` (check.py:739). Each phase prints its own line, and the aperture is reported at the worst phase.
- The bullet giving a reason to leave the tone off is gone. README line 165 now says check 4 carries it.
- **Cost, measured** (r1, `--only 4 --jobs 1 --draw 1`, passing stub): 87 s with the tone against 23 s with `--tone-off`. The whole pass control took 867 s, so an hour at one job is far off and no offsets need proposing.
- **Test:** `Options.test_the_tone_is_in_every_deck_that_carries_a_tone_line` (:847). It asserts the four `f2_bandwidth_toneNNN` decks with the tone, and four PASS lines.
- **Break:** "C: check 4 without the tone", caught.
- **Figures with the tone:**
  - pass: 0.979 / 0.955 / 0.954 / 0.926
  - `fail_small_pair`: 0.683 / 0.839 / 0.659 / 0.299. Three phases fail; with no tone it was 0.667.

**D. Settings**
- **Ranges:** `AUTH_RANGES` covers all 59 keys, each with a kind, two ends and a reason. `auth_faults` (check.py:272) also checks the relations between values.
- **Tests:**
  - `test_wf2bs_values_are_named` (:1535) covers WF2b's eight values, including `seed_count` 0.
  - `test_every_entry_at_and_past_each_end` (:1543) covers every key, at each end, just past it, and with wrong kinds.
  - `test_values_held_to_one_another` (:1572).
  - `test_main_names_a_value_out_of_range` (:1583): a named FAIL, not a ZeroDivisionError.
- **Flat ladder:** see B.
- **`same_within_mv`:** now a distance. `test_the_same_is_a_distance_not_a_rounding_step` (:1434) covers a pair across a step, a pair 0.98 q apart and one 1.02 q apart.
- **10 ps step:** README line 283 says it is the print step and also caps ngspice's internal step.
- **Command line:** `Parser` (check.py:1029) refuses on the gate's own lines. `test_options_that_are_not_whole_numbers_end_on_the_gates_lines` (:1499) covers `--draw 1.5`, `--draw abc`, `--jobs x` and an unknown option.
- **Crossing at its edge:** `EDGE_TOL_PS`. `test_a_crossing_at_its_own_edge_is_judged_alike_at_every_cycle` (:1333) covers cycles 1–15 exactly at the edge and 0.01 ps before it.
- **Missing read:** named. `test_a_read_not_made_is_named` (:1326).
- **Too few offsets:** `offset_figure` with fewer than two is named. `test_too_few_offsets_are_named` (:1448).
- **Breaks:** one for each, all caught.

**E. Tests**
- **WF2b's breaks:** all 17 are in `tests/break_gate.py`, each named to a test that fails by its own assertion. All 17 are caught.
- **Harness totals:** 101 breaks, 101 caught (r5 at 693abf9). The first harness caught 97 of 98.
- **The ramp out (S1):** it is held by a new test, `test_balance_ramp_in_and_out` (:1456), which asserts both ramps. The old `test_balance_ramp_comes_from_authority` (:1046) is unchanged and still asserts only the ramp in. If the brief meant that test itself, it is not done.

**F. Registry entry:** see below.

**G. README figures:** every figure is from the kept runs of 693abf9 (`controls/*.txt`) or from r1, and each is named beside it.

**H. Kept runs**
- All four controls were remade, run A again from throwaway copies of 693abf9, and copied to `controls/`.
- **Run B is not done** (handover below).
- WF2b's 767 s and 890 s are booked in the GF2 ledger with GF2R3's own times.

## Every run

All on aibox, in the image, one process, through the start gate as GF2R3. aibox's clock reads +0100; the desktop is −0700.

| Run | aibox time | What | Last lines |
|---|---|---|---|
| r1 | 01:51:20–01:53:38 | tests; `--only 4` with and without the tone | 124 tests, 2 failures, both test faults, mended; "8 passed, 0 failed; in 87 s" / "5 passed, 0 failed; in 23 s" |
| r2 | 01:56:19–01:56:53 | tests | "Ran 124 tests" / "OK" |
| r3 | 01:58:50–02:11:00 | harness | "MISSED B: 5a's stretched instance always on the positive side" / "97 of 98 breaks caught ... the run fails" |
| r4 | 02:12:36–02:25:04 | tests twice (they wrote to a missing `build/`, so no output); harness | "baseline: ... 124 tests, the same names both times; 124 passed, 0 skipped" / "98 of 98 breaks caught, each by the test named for it" |
| run A | 02:26:21–03:20:52 | four controls at fd030bf | pass "20 passed, 1 failed" / "GATE F2: NOT PASSED" (5a: "a crossing is missing"); the other three NOT PASSED |
| r5 | 03:25:04–03:36:43 | tests twice; harness at 693abf9 | "Ran 125 tests" / "OK" twice, "the same names and results both times"; "125 passed, 0 skipped" / "101 of 101 breaks caught, each by the test named for it" |
| run A again | 03:37:35–04:24:17 | four controls at 693abf9 | see the controls below |
| r6 | 04:26:20–04:27:35 | tests twice at 522eeb3 | "Ran 125 tests" / "OK" twice, "the same names and results both times" |

The controls in run A again, at 693abf9:

| Control | Exit | Time | Last lines |
|---|---|---|---|
| pass | 0 | 867 s | "21 passed, 0 failed" / "GATE F2: PASSED" |
| fail_half_gain | 1 | 908 s | "13 passed, 8 failed" / "GATE F2: NOT PASSED" |
| fail_small_pair | 1 | 1004 s | "8 passed, 13 failed" / "GATE F2: NOT PASSED" |
| fail_speaks | 1 | 0 s | "0 passed, 2 failed" / "GATE F2: NOT PASSED" |

All bookings are released: B1157, B1161, B1175, B1176 and B1183. Ledger entries are in `GF2.md` at 18:12:36, 19:22:56, 19:37:50 and 20:28:13.

## Handover: run B (yours)

At 20:25 there were 12 other OpenPHY bookings live on aibox, so I did not start run B. Started at 20:50 at the earliest, it would end after 21:30.

- **Commit:** 522eeb3. Its code is 693abf9's.
- **Command:** from the worktree, `sh startgate.sh <name> && OPENPHY_ENV_HOST=aibox python -I env/run -- sh -c "$(cat C:/Users/logan/AppData/Local/Temp/claude/s/454168899592/scratchpad/GF2R3/controls_inner.sh)" > runB.txt`. It runs each control from its own `mktemp -d` copy with `check.py --work cells/sampler/gate/stubs/<stub> --profile cells/sampler/gate/profile_standin_sg13g2.json --draw 1 --jobs 1`, one after another.
- **Expected time:** about 47 minutes.
- **Then:** split with `GF2R2\split.py runB.txt runB`, and compare with `GF2R\compare.py <root> <tree>/cells/sampler/gate/controls runB` (`gates/run`'s `steady()`).
- **What it fills:** the README sentence at lines 410–413 ("The second run of each ... is run B, named in GF2's ledger"), and `controls/*.txt` if it differs.

## Registry entry I propose

`entered` follows M's form; F2's reserved entry says `"enters": "P0b"`.

```json
{"id": "F2", "name": "Sampler", "directories": ["cells/sampler/"], "gate": "cells/sampler/gate",
 "gate_sha256": "7a9e30c202a99e19ecdae6bc04c4fdc12ef2cc59174dcf0ee9e6635e81eec754",
 "pass_lines_sha256": "ea01c0c8245120c576376fc2e73e87ecbaf77dce09f21c604f79d54d22246788",
 "work": "cells/sampler/generate.py", "in_image": true,
 "command": ["cells/sampler/gate/check.py", "--profile", "profiles/ihp-sg13g2.json"],
 "controls": [
  {"name": "passing stub", "command": ["cells/sampler/gate/check.py", "--work", "cells/sampler/gate/stubs/pass", "--profile", "cells/sampler/gate/profile_standin_sg13g2.json", "--draw", "1", "--jobs", "1"], "must": "pass", "kept": "cells/sampler/gate/controls/pass.txt"},
  {"name": "failing stub: half regeneration gain", "command": ["cells/sampler/gate/check.py", "--work", "cells/sampler/gate/stubs/fail_half_gain", "--profile", "cells/sampler/gate/profile_standin_sg13g2.json", "--draw", "1", "--jobs", "1"], "must": "fail", "kept": "cells/sampler/gate/controls/fail_half_gain.txt"},
  {"name": "failing stub: small input pair", "command": ["cells/sampler/gate/check.py", "--work", "cells/sampler/gate/stubs/fail_small_pair", "--profile", "cells/sampler/gate/profile_standin_sg13g2.json", "--draw", "1", "--jobs", "1"], "must": "fail", "kept": "cells/sampler/gate/controls/fail_small_pair.txt"},
  {"name": "failing stub: speaks in the netlist", "command": ["cells/sampler/gate/check.py", "--work", "cells/sampler/gate/stubs/fail_speaks", "--profile", "cells/sampler/gate/profile_standin_sg13g2.json", "--draw", "1", "--jobs", "1"], "must": "fail", "kept": "cells/sampler/gate/controls/fail_speaks.txt"}],
 "entered": "P0b",
 "verdicts": {"passed": "GATE F2: PASSED", "not_passed": "GATE F2: NOT PASSED"}}
```

- **Hashes:** computed by `gates/run`'s own `gate_hash` and `pass_lines_hash`, on the desktop worktree at 522eeb3. They skip `.pyc` and `__pycache__`, and no other gate file holds a CR.
- **The entry's own command today:** it ends `FAIL    --  the gate met an error it did not expect: ProfileError: no profile at ...` / `GATE F2: NOT PASSED`, because `profiles/ihp-sg13g2.json` does not exist yet (README lines 21–23). I did not rerun it this round.

## What is unverified

- **Run B and the masked comparison** of the new kept runs.
- **The harness on 522eeb3:** its last run was at 693abf9. 522eeb3 changes only README and controls; the README-dependent tests passed twice in r6.
- **The hostile-generator test** replaces `run_deck` with refusals, so it shows what is printed and imported, not a simulated pass. The tree-top watch compares names only.
- **The cause of the wrong-way decisions** on `fail_half_gain` and `fail_small_pair`. I believe the tone moves their balance point past the control input. Not shown.
- **`gates/run --controls`** was not run.

## Judging functions, inputs tested, and each list of cases against its rule

| Function | Its rule | Cases in the test (test, line) |
|---|---|---|
| `judge_resolve`: hold read | high output ≥ 0.9·Vdd AND low ≤ 0.1·Vdd before the next edge | one output at 0.54 V, each side (`test_hold_one_output_falling_back_is_caught` :1288); high at 0.9 exactly, 1 nV under, at the low level; low at 0.1 exactly, 1 nV over (`test_hold_thresholds_at_equality` :1298) |
| `judge_resolve`: deadline | the same at the deadline | high at 0.9 and 1 nV under; low at 0.1 and 1 nV over (`test_deadline_thresholds_at_equality` :1309) |
| `resolve_measures`: second read | both `_p` and `_n` at `hold_at` | every cycle, both sides (`test_both_outputs_are_read_again_before_the_next_edge` :1319) |
| `judge_resolve`: absent read | named | `g_h0_2_n` removed (:1326) |
| `judge_resolve`: before its edge | fault if more than 1e-3 ps before | cycles 1, 3, …, 15 exactly at the edge (no fault) and 0.01 ps before (fault) (:1333) |
| 5a agreement | abs(t − pred) ≤ 0.25 tau | −0.3, −0.2, +0.2, +0.3 tau (:1349) |
| 5a side | worse tau; positive on a tie | negative worse; positive worse (:1357). A tie is met by every symmetric fake, which uses the positive side. |
| 5a fallbacks | dc ≤ 0; dc ≥ A | e above the placed input (:1380); dc above A (:1389). dc exactly 0 or exactly A is not tried. |
| 5a late only | late passes; nan, hold, missing-while-valid, wrong-way, all in time fail | nan, missing, hold, in_time (:1394); unresolved passes, wrong-way fails (:1406) |
| 5a flat ladder | tau ≤ 0 named | flat (tau 0) (:1418). A negative tau is not tried. |
| `offset_figure` chi2_p | abs(p(z) − chi2_p) ≤ 0.01·chi2_p | 0.04 F, 0.0496 P, 0.05 P, 0.0504 P, 0.06 F (:1426) |
| `offset_figure` line | figure ≤ 45 | 44, 45(1−1e-12), 45(1+1e-12), 46 (:954) |
| `offset_figure` same | sorted gaps > q | 2e-10 mV across a step (same); 0.98 q (same); 1.02 q (different) (:1434). A gap of exactly q is not tried. |
| `offset_figure` n | n ≥ 2 | 0 and 1 (:1448) |
| `search_input` ramps | `t1 + ramp`, `t2 − ramp` | both, ramp 7 ps (:1456) |
| `search_input` direction | I = g (v(op) − v(on)) / supply, against the decision | the Bsk line, Csk, Bip/Bin signs, the gate pulse (:1464) |
| `run_deck` | `nl.Refused` caught and returned as err | a log with a name twice (:1480) |
| `--draw` range | lo ≤ d ≤ hi | lo−1, hi+1, −5 (:1151); lo−1, lo, hi, hi+1 (:1491) |
| `options` | non-integers on the gate's lines | 1.5, abc, `--jobs x`, an unknown option (:1499) |
| `number` | finite and > 0 (or any finite when not `positive`) | 0, 0.0, −0.0, 1e-300, inf, −inf, 1e308; 0 and inf with positive=False (:1510) |
| `line_faults` | each number key above 0 | every key × 0, 0.0, inf (:1517) |
| `auth_faults` | kind and range per key, relations | every key at and past each end, wrong kinds (:1543); WF2b's eight values (:1535); relations: edge of search, from_cycle, ladder (:1572) |
| `own_changes` | added, removed, changed, added at the top | all four (:1667) |
| `close_path` / imports | no tree module loaded after the generator | five option sets (:1642); hostile at two (:1650) |

## For the lead only

1. **Finding 4 ("131.9").** Absent. README line 200 reads "the fit misses at that input by 113.9 ps against a band of 96.5 ps", and a Python search finds no "131.9" in the README. The kept `controls/fail_half_gain.txt` from run A again says "differ by -113.9 ps".
2. **Finding 5 (layout limit).** Present. README line 320 reads "- Layout: schematic only, no extracted parasitics; the load is four reference inverters and nothing for wiring."
3. **Finding 10, first half (`t2 - 20.0`).** Absent. `cells/sampler/gate/bench.py` line 117 reads `"%.4fp %.9g" % (t2 - ramp_ps, v)` for the ramp out. The real part beside it was that no test held the ramp out. `ThirdRound.test_balance_ramp_in_and_out` (test_gate_f2.py:1456) now asserts both ramps, and break S1 is caught by it. The old `test_balance_ramp_comes_from_authority` (:1046) is unchanged and still asserts only the ramp in.
4. **Finding 8 (`hi + 1` missing).** Absent. `test_draw_outside_its_range_is_refused` (test_gate_f2.py:1151) tries `(lo - 1, hi + 1, -5)` at line 1153. **D1 is caught on my tree:** the harness names it to that test, and it was caught in r3, r4 and r5 (101 of 101). `ThirdRound.test_draw_at_each_end_of_its_range` (:1491) also tries lo−1, lo, hi and hi+1.
