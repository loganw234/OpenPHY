Saved by the lead from GF4R2's last message of 2026-12-10 (saved within minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the agent's own transcript. GF4R2 is the writer
of the rotator gate's (F4) second revision round, on the branch gate-F4. Its claims are claims until a verifier
has read them. Its last section, "For the lead only", answers the lead's question about particular findings of the
last verifier and is cut from any copy given to a verifier. The report's "&gt;", "&lt;" and "&amp;" are as the
message carried them.
# GF4R2 report: gate F4, second revision round

**Final commit: `47b4a6d`** on `gate-F4` (worktree `C:\Users\logan\source\repos\OpenPHY-parcels\gate-F4`). This round's commits are 7f5d3a6, ea002a9, 9fc71b8, 2cbe03c, 49d8a4e and 47b4a6d, on top of 339c13f. Nothing was merged or pushed. Only `cells/rotator/gate/` changed. The last commit that changes a file the gate runs is 49d8a4e; 47b4a6d adds only the kept runs and one README sentence.

**Outcome.**
- No stand-in meets 3b at the line, up to 64 times the widths. **The gate stays unregistered.** No line was moved.
- The kept runs were remade, and each agrees with a second fresh run.
- The tests pass twice: "Ran 113 tests", "OK".
- The harness catches 60 of 60 breaks.
- The ledger has entries at 18:01:05, 18:53:55, 20:03:21 and 20:43:07 in `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\GF4.md`.

## Limits

README line numbers are those of 47b4a6d.

**My list:**

| # | Limit | Where it ended |
|---|---|---|
| M1 | Slow corner only | Stated, README line 336: "Corners: the slow corner only, and mismatch at it" |
| M2 | One kit | Stated, line 369: "One kit. deck.py takes the transistors of ihp-sg13g2 only" |
| M3 | 0b only asks that sizes change | Stated, line 131-133: "It runs it twice, with the profile under test and with `profile_test_slower.json` ... requires the sizes to change" |
| M4 | Schematic only | Stated, line 332: "Extracted layout: schematic only, as the brief asks" |
| M5 | Ideal source | Stated, line 334: "The real oscillator: the ideal source of sim/phases.py" |
| M6 | 1.62 GHz not judged | Stated, line 84: "The band's upper end. Nothing at 1.62 GHz is judged" |
| M7 | Verdict at 1.25 GHz only | Stated, line 58: "So the verdict run is at 1.25 GHz" |
| M8 | 625 MHz only in `--long` | Stated, line 25: "`--long`: the first writer's full sweeps, at both ends of the band" |
| M9 | Fastest-rate figures held to the line | Stated, line 43: "The figures of" |
| M10 | Larger steps and faster updates than declared | Stated, line 339: "Steps larger than declared, updates faster than once a period" |
| M11 | 1a on the walk only | Stated, line 90: "1a is held on the 8 steps of the walk on each output" |
| M12 | 1c on 17 codes | Stated, line 88: "Codes not drawn. 1c is the peak to peak over 17 codes" |
| M13 | 1b on the last two edges | Stated, line 181: "\| 1b \| turn \| every o and q (D=1) settled within the declared time" |
| M14 | Jumps not judged for runts | Stated, line 343: "The jump to each drawn code: one update of up to a whole turn, not judged for runts" |
| M15 | One boundary, three places | Stated, line 93: "Boundaries and places not drawn." |
| M16 | Stopped output | Stated, line 195: "so an output that stops (or starts late) fails" |
| M17 | 3a at D=2 and 4 at one code | Stated, line 96: "Spacing at other codes." |
| M18 | 3b on six instances, with its chance | Stated, line 98: "Three sigma, from six." |
| M19 | Codes a and a+2 counted as mismatch | Stated, line 103-104: "The pairs of a divider sit at two codes (a and a + 2) ... counted as mismatch" |
| M20 | One release place | Stated, line 95: "release places (one in the steps, one in the lanes)" |
| M21 | 4b both ways, with a count | Stated, line 188: "\| 4b \| lanes \| two lanes on one reset" |
| M22 | Rising edges only; jitter; noise | Stated, line 344: "Falling edges' spacing, duty cycle, jitter and noise" |
| M23 | Constant delay | Stated, line 363: "A constant delay of every output. Every check places an output against output 0" |
| M24 | Power reported, not judged | Stated, line 351: "Power is reported, not judged" |
| M25 | Spread spectrum | Stated, line 367: "Spread-spectrum modulation of the input clock" |
| M26 | Ideal stand-in | Stated, line 465: "The ideal stand-in: what it is and what it is not" |
| M27 | `--lower` departs from PLAN | Stated, line 34: "It is a departure from PLAN" |
| M28 | Unregistered | Stated, line 406: "The pass branch. No stub passes at the line, and the gate stays unregistered" |
| M29 | `--seed` readable | Stated, line 371: "`--seed` on the command line." |
| M30 | A process that outlives its call | Stated, line 356: "A process of the parcel's that outlives its call." |
| M31 | What a process outside the group can still do | Stated, line 358: "A process that has left the group (a session of its own, setsid) is not seen. It can still write under build/" |
| M32 | What (c) does not close | Stated, line 272: "What it does not close" |
| M33 | A parent's output file can be emptied | Stated, line 273-275: "where that is a file, opening it to write empties it" |
| M34 | A two-pipe parent | Stated, line 282: "gates/run reads standard output and standard error through one pipe" |
| M35 | Choices held to kind and range | Stated, line 49: "with its kind (a number is finite and never a bool" |
| M36 | `turn_bins` | Stated, line 50: "`turn_bins` must divide 256" |
| M37 | Area | Stated, line 377: "Area. Not judged; reported" |
| M38 | Change of D | Stated, line 346: "A change of D while running" |
| M39 | Reset again; metastability | Stated, line 347: "Reset asserted again while running, and metastability" |
| M40 | Load | Stated, line 337: "The load: each output is loaded with the larger of" |
| M41 | Verilog | Stated, line 352: "Verilog: F4 has none" |
| M42 | Built for this stimulus | Stated, line 353: "A circuit built to pass this stimulus only" |
| M43 | Part run | Stated, line 378: "A part run (`--only`) can show a failure for certain and never a pass" |
| M44 | Per-instance rule implied at 3 sigma | Stated, line 102: "of N lies at most (N - 1)/sqrt(N) sample sd above the mean" |
| M45 | No run shows a runt | Stated, line 400: "No kept run, and no run of this gate on any stub, shows a runt" |
| M46 | `--long` never run | Stated, line 29: "never run whole" |
| M47 | Device bounds partly the gate's own | Stated, line 226-229: "Each transistor's values are held to what the kit's model card takes ... l from 0.13 to 10 um (the gate's bound" |

**WF4's list:**

| # | Limit | Where it ended |
|---|---|---|
| L1 | | Stated, line 336 "Corners" |
| L2 | | Stated, line 369 "One kit." |
| L3 | | Stated, line 131-133 "It runs it twice" |
| L4 | | Stated, lines 332 "Extracted layout" and 334 "The real oscillator" |
| L5 | | Stated, line 58 "So the verdict run is at 1.25 GHz" |
| L6 | | Stated, line 25 "`--long`: the first writer's full sweeps" |
| L7 | | Mended and stated, line 43 "The figures of" |
| L8 | | Stated, line 339 "Steps larger than declared" |
| L9 | | Stated, line 90 "1a is held on the 8 steps" |
| L10 | | Stated, line 88 "Codes not drawn." |
| L11 | | Stated, line 181 "\| 1b \| turn \|" |
| L12 | | Stated, line 343 "The jump to each drawn code" |
| L13 | | Stated, line 93 "Boundaries and places not drawn." |
| L14 | | Mended (A) and stated, line 195 "so an output that stops" |
| L15 | | Stated, line 96 "Spacing at other codes." |
| L16 | | Mended (C.2) and stated, line 98 "Three sigma, from six." |
| L17 | | Stated, line 65 "every transistor varying under one drawn mismatch seed" |
| L18 | | Stated, line 95 "release places (one in the steps, one in the lanes)" |
| L19 | | Mended (A) and stated, line 188 "\| 4b \| lanes \|" |
| L20 | | Stated, line 344 "Falling edges' spacing" |
| L21 | | Stated, line 363 "A constant delay of every output." Only q0's latency after a release is bounded (4a); a common lag of every output is the seam test's. |
| L22 | | Stated, lines 344 and 351 "Power is reported" |
| L23 | | Stated, line 367 "Spread-spectrum modulation" |
| L24 | | Stated, line 465 "The ideal stand-in" |
| L25 | | Stated, line 34 "It is a departure from PLAN" |
| L26 | | Stated, line 406 "the gate stays unregistered" |
| L27 | | Stated, line 371 "`--seed` on the command line." |
| L28 | | Stated, line 358 "A process that has left the group" |
| L29 | | Stated, line 358 "It can still write under build/" |
| L30 | | A sentence I add: WF4 dropped it (the gate runs as uid 1000 without capabilities); not taken up. |
| L31 | | Mended (D) and stated, line 49 "with its kind" |
| L32 | | Mended (D) and stated, line 50 "`turn_bins` must divide 256" |

## A. Stopped outputs and the two lanes (F1, F2)

**What was done.**
- `measure.stops` was added and applied to every judged output in the turn, the steps' segments, the reset window and the lanes.
- An output fails by name and time:
  - when its first edge comes later than period + step + tolerance;
  - when its last edge is more than that plus a quarter period from the window's end. The quarter period allows for an edge still rising when the data ends.
- 4b now compares both ways and holds the two lanes' edge counts equal over the same span, at every D.

**Tests** (each fails by its own assertion):
- WF4's five waveforms, in `tests/test_verdict.py` `Stops`:
  - 140 `test_every_divided_output_stopping_at_the_largest_step_fails_2b`
  - 145 `..._first_segment_fails_2b`
  - 150 `test_one_lane_clock_stopping_in_the_last_segment_fails_2b_naming_it`
  - 155 `test_o3_stopping_at_the_turns_end_fails_2a_naming_it`
  - 160 `test_a_pulse_taken_out_in_the_steps_fails_2b`
- `TwoLanes`, each lane at each D:
  - 178 late
  - 181 extra edge
  - 184 missing edge
- `tests/test_gate.py` `Reset`:
  - 438 `test_lane_a_late_is_caught_as_lane_b_is`
  - 442 one edge moved ±80 and 150 ps at the last and middle place
  - 453 under the tolerance passes
  - 458 `test_a_doubled_edge_nearer_than_the_tolerance_is_caught_by_the_count`
  - 462 a stopping lane clock
- `Stops`: 575 both sides of each end, and 582.

**Breaks** (`tests/breaks.py`), all caught:
- line 103 "F1: an output that stops is not looked for"
- line 105 "F1: ... starts late"
- line 107 "F2: ... one way only"
- line 109 "F2: ... counts of edges not compared"
- lines 75, 77 and 79: WF4-5, WF4-6 and WF4-7

## B. What the parcel's process can reach (F3)

**What was done.**
- The generator's output goes to `build/gate-f4/gen-<tag>.log`, and its standard input is `/dev/null`.
- The gate waits on the generator's own process with its timeout.
- Whatever is still in the generator's process group is then stopped by `killpg` and is a FAIL of 0a by name and pid.
- A generator past its timeout is the FAIL of 0a: "the generator ran past its timeout of N s and was stopped".
- The README (lines 270-287) says what (c) closes and what it does not.

**Tests** (`tests/test_rule.py` `WhatTheParcelCanReach`):
- 89, through the parent's fd 1: the piped bytes and the exit code do not change;
- 103, through the parent's pipes, read through one pipe as gates/run reads at its line 804. The parcel's line reaches the pipe before the gate's last line, which it does not change, and the exit code stays 2. Read through two pipes, standard output's last line is still the gate's;
- 125, the lingering child;
- 136, past the timeout.

**Finding during the round.**
- The first version of the pipe test joined the two pipes, error after output. It failed on aibox at 18:37 with the parcel's `GATE F4: PASSED` as the last line, the exit code unchanged at 2.
- The test and the README were corrected. The README now says what a parent that reads the two streams through two pipes sees.
- The probe printed: "(pipe probe: fd 3: wrote; one pipe: the parcel's lines at [7, 12] of 21; two pipes: standard error holds them)".

**Breaks:** lines 133 "B: a process left in the generator's group is not looked for" and 135 "B: a generator past its timeout is not a FAIL of 0a"; both caught.

## C. The pass branch

### C.1 Width sweep

**How it was run.**
- Command: `--only 0,3b`, seed 1, two instances a divider, mismatch seed 823729239, stubs `ideal@k`. The factor scales ff, ffbuf, clkbuf, clkbuf1, qmux, qbuf and logic.
- Gate: 339c13f plus GF4R2's 3b report line.
- On aibox, start 17:37:30, end 18:28:26.
- Current = the lanes run's power for one instance divided by 1.08 V. For factor 1 it is the nominal 6b power of the LOWER run of d674f5c.

| factor | D | each instance (ps) | mean + 3 sd (ps) | line (ps) | current (mA) |
|---|---|---|---|---|---|
| 1 | 1 | 12.450, 9.116 | 17.858 | 4.000 | 3.30 (nominal) |
| 1 | 2 | 24.971, 20.881 | 31.603 | 8.000 | 2.92 (nominal) |
| 1 | 4 | 23.602, 21.504 | 27.002 | 16.000 | 2.72 (nominal) |
| 4 | 1 | 3.588, 6.175 | 10.369 | 4.000 | 12.63 |
| 4 | 2 | 14.331, 17.873 | 23.614 | 8.000 | 10.96 |
| 4 | 4 | 19.704, 15.328 | 26.799 | 16.000 | 10.40 |
| 16 | 1 | 6.785, 6.518 | 7.218 | 4.000 | 47.15 |
| 16 | 2 | 21.064, 16.391 | 28.642 | 8.000 | 42.95 |
| 16 | 4 | 34.824, 28.309 | 45.387 | 16.000 | 41.10 |
| 64 | 1, 2, 4 | no lane clock edge in the window: "is not a finite number (nan)" | none | 4, 8, 16 | 150.25, 144.65, 143.19 |

**What follows.**
- The spread does not fall as one over the root of the area:
  - At D=1 the mean fell 2.2 times from factor 1 to 4 (√4 would give 2), then rose at 16.
  - At D=2 and D=4 it fell 1.4 and 1.3 times, then rose again.
- Without mismatch, the stub's own spacing at factor 1 is already 6.540 ps (D=2) and 10.351 ps (D=4).
- **No factor meets the line up to 64.** As the brief rules for that case:
  - the gate stays unregistered, and the README says so (line 406, also at 485-486);
  - LOWER and `--lower` stay, stated as a departure (line 34);
  - no line was moved.
- At 64 the widths (up to 288 µm a finger) are past what deck.py now takes.
- This is a fact about the 0.02 UI line for the lead to take to the budget.

### C.2 3b at six instances

**What was done.**
- `mismatch_instances_per_divider` = 6, with its reason in authority.json. `mismatch_sigmas` = 3 is now a choice.
- 3b passes only when each instance is within the line and mean + 3 sd is within the line (`judge_spread`).
- The two-instance sentence was rewritten (lines 98-104), with the 90 per cent interval only.
- Code dependence is stated (line 103).
- Time at N = 6: the lanes run is about 3 × 925 s ≈ 2800 s, and the verdict run about 65 minutes for the stand-in. This was estimated, not measured whole.

**Tests and breaks.**
- `Spread`: 512, 518 (both sides), 530 (an instance over the line fails).
- Breaks: line 111 "3b: an instance over the line passes", WF4-16 (line 101), and "three sigma taken as one" (line 37); all caught.

**Monte Carlo** (`tests/mc_3b.py`, 20000 draws a cell, seed 20261210, desktop 17:58):

| N | sd/mean | k = 0.5 | k = 1.0 | k = 1.5 | k = 2.0 |
|---|---|---|---|---|---|
| 2 | 0.10 | 1.000 | 0.666 | 0.002 | 0.000 |
| 2 | 0.25 | 0.999 | 0.668 | 0.186 | 0.027 |
| 2 | 0.50 | 0.991 | 0.665 | 0.339 | 0.160 |
| 6 | 0.10 | 1.000 | 0.579 | 0.000 | 0.000 |
| 6 | 0.25 | 1.000 | 0.581 | 0.009 | 0.000 |
| 6 | 0.50 | 1.000 | 0.569 | 0.058 | 0.004 |

### C.3 The runt control

- `stubs/fail_runt.py` was renamed `stubs/fail_edge_jumps.py` (it shows edges that jump, not a runt). Its kept run is `controls/fail_edge_jumps.txt`.
- README line 400 says no run shows a runt. A control that did would need a stub and about 640 s; it was not built.

## D. Choices and lines read whole

**What was done.**
- `CHOICE_RULES` gives every choice a kind and a range, with a reason for each end. `read_choices` stops on a fault before anything runs.
- `turn_bins` must divide 256, and the instance count must be even.
- `verdict_why` and `report_linearity_codes` were removed. `CHOICES` = the rules' keys.
- The fastest-rate figures are held to the spacing line by budget.py's arithmetic, `round(ui*1000/rate, 2)` within 0.005 ps, and the rate must be 4f/D in the band.
- `read_lines` returns a copy.

**Tests** (`tests/test_verdict.py`):
- `LinesReadWhole`: 224, 231, 267, 277, 285, 298, 335;
- `ChoicesReadWhole`: 356 (every wrong kind), 375 (each end, both sides), 406, 412, 423, 441 (every choice is read by the code), 452 (1e9 latency refused);
- `Lower`: 556.

**Breaks** (all caught): lines 113, 115, 117, 119, 121, 145, and WF4-9, 10, 11.

## E. Tests that hold what the gate does

**All 16 WF4 breaks are in the harness** (breaks.py lines 66-102) and are caught on 49d8a4e.
- On 2cbe03c three breaks went through: WF4-1, "read_lines hands back the targets", and "choices read whole taken out" (only by tests that erred).
- 49d8a4e added or mended tests so that each fails by assertion:
  - `LaneWindow.test_the_window_is_the_last_whole_lane_period`, test_gate line 474;
  - test_verdict line 556;
  - test_verdict line 335.

**Each judging function, its inputs and its test:**

| Function | Inputs tested | Test |
|---|---|---|
| `measure.stops` | each end, both sides; no edge | Stops 575, 582 |
| `measure.runts` and `edges` | narrow pulse, partial swing, missing edge | Edges |
| `interval_faults` | via Defects and Stops | |
| `spacing_errors` | nearest edge, not the first | SpacingEdges 492, 502 |
| `three_sigma` and `judge_spread` | 2 and 6 instances; both sides; instance over the line | 512, 518, 530 |
| `within` | both sides; NaN | Lines 302, Finite 212 |
| `analyse_reset` | latency both sides (432); late, extra, missing, moved, doubled edges on each lane; stop | 411-462 |
| `lane_window` | D = 1, 2, 4 | 474 |
| `analyse_runt` shift | both sides | RuntShift 563 |
| `draw` | bins, places, boundaries, codes; seed; wrap | Draw 592, 616, 620 |
| `read_lines` / `read_choices` / `lower` | as in D | as in D |
| `deck.transistor_fault` and `accept_netlist` | as in F | as in F |

**Each list of cases beside its rule:**
- read_lines' BAD/GOOD table (test_verdict 236-265) sits beside its rule comment, key by key.
- The choice cases are built from `CHOICE_RULES` itself (356, 375), so a rule and its cases cannot drift apart.
- The deck's bad/good lists (test_gate 179-189) cover each end of `LIMITS` on both sides.
- The fastest-rate cases (303-330) cover each D, ±0.01 and ±0.004 ps, both band ends, wrong kinds, and a dropped or extra divider.

## F. What the screen takes

**Bounds.**
- Read in the image from `sg13g2_moslv_mod.lib` (subcircuits at lines 66 and 155): wmin = 0.15 µm a finger. as, ad, ps and pd are computed by the card, so the gate refuses them.
- Searched at 18:36: neither the mod lib nor `sg13g2_moslv_parm.lib` holds lmin, lmax or wmax. So w/ng ≤ 100 µm, l from 0.13 to 10 µm, and ng and m 1 to 64 are **the gate's bounds**. deck.py and the README say so.
- `w=1e3`, `w=0 l=0`, `m=1000000`, `m=0`, `ng=100000` and `as/ad/ps/pd=1e9` are refused.

**Other mends.**
- A report line `0e` gives devices (m counted) and drawn width. The stand-in has 852 devices and 1400.6 µm.
- `sg13_hv_nmos` is refused as "a model of the kit the gate does not take".
- Node names may hold `.` and `[]`. Area is not judged (README line 377).

**Tests:** test_gate 175, 194, 199, 202.

**Breaks** (lines 123-131), all caught: values not held, l, ng and m, as/ad/ps/pd taken, width without m.

## G. Text and constants

- README times are 14:46:15 to 15:15:47 (line 73, 443ff).
- The 8 h default is gone and `--long` is about 31 h (lines 28, 79-80).
- "plan line 628" was replaced by PLAN section 6's words in check.py and the README (line 467). No copy remains anywhere in the gate directory (searched with Python).
- The constants list is at lines 209-219: three sigma is now a choice; the instance floor, the run after a release and the half-period skip are listed with their values.
- authority.json:
  - reset_why, the run formula, mismatch_why, report_why, run_time_why, bus_why and steps_why were rewritten;
  - revised_values gained the missing entries.
- "did not finish" now reads "gave nothing the gate can judge (it did not finish, or its raw file or log was refused)" (check.py 1338, 1600).
- `--lower` is stated as a departure.
- README figures are named with their runs. The 5.582 ps figure is now tied to the run of 10:38-11:00 (line 86).

## H. The runs

All on aibox through the start gate, one process. Times are from the desktop's `date`; aibox's clock reads eight hours ahead.

| # | Run | Start | End | Last lines |
|---|---|---|---|---|
| 1 | Width sweep (339c13f+) | 17:37:30 | 18:28:26 | Factor 64: "3 PASS, 3 FAIL, 2 report in 1052 s", exit 1 |
| 2 | Tests + harness, 9fc71b8 | 18:35:36 | 18:39:18 | "BASELINE NOT CLEAN: ... test_writing_into_the_parents_pipes...", "=== end 2" |
| 3 | Empty script (my path error) | 18:39:38 | 18:40:06 | Nothing ran |
| 4 | Card search + rule tests | 18:40:10 | 18:41:20 | Card: no lmin/lmax/wmax; tests "ModuleNotFoundError: No module named 'tests'" (-I) |
| 5 | Rule tests | 18:41:25 | 18:42:51 | "Ran 7 tests in 14.684s", "FAILED (failures=1)" |
| 6 | Tests twice + harness, 2cbe03c | 18:44:13 | 19:23:30 | "Ran 112 tests", "OK" twice; "52 of 55 breaks caught (55 applied), on the baseline of 110 tests passing twice" |
| 7 | Controls, 49d8a4e (throwaway copy) | 19:26:14 | 19:58:42 | All three pairs "SAME under steady()" (10, 24, 24 lines); each ends "GATE F4: NOT PASSED", exit 1 (detail below) |
| 8 | Tests twice + harness, 49d8a4e | 19:59:16 | 20:42:15 | "Ran 113 tests in 39.452s", "OK" and "Ran 113 tests in 44.341s", "OK"; "60 of 60 breaks caught (60 applied), on the baseline of 111 tests passing twice", exit 0 |

Run 7's control runs:

| Control | First run | Second run | Last lines |
|---|---|---|---|
| fail_voice | 19:28:53 | 19:44:17 | "0 PASS, 1 FAIL, 0 report in 0 s", "GATE F4: NOT PASSED" |
| fail_late_divider | 19:28:54, 274 s | 19:44:18, 259 s | FAIL 4a; "2 PASS, 1 FAIL, 4 report in N s" |
| fail_edge_jumps | 19:33:29, 648 s | 19:48:38, 603 s | FAIL 2b, 146 faults |

**Notes on these runs.**
- Kept: the first run of each pair, plus breaks.txt and MACHINES.txt. They were committed in 47b4a6d.
- In runs 6 and 8, the fake generator emptied the test log through /proc (README line 273-275). So the script's "same names" check compares only 46 surviving lines. The equal "Ran N tests ... OK" pairs are the evidence.
- At 19:26 there were 12 live project bookings counting my B1160 (11 without it). I started on that reading.
- Bookings B1152, B1164 and B1160 were released (B1164 ran out at 19:00).
- The whole verdict run at the line was not run: there is no passing control to run it with, and at N = 6 it is estimated at about 65 minutes.

## Registry entry

**There is none.** gates/run refuses an entry without a control that must pass (gates/run lines 523-525). No stand-in meets 3b at the line at any width factor up to 64, so the gate stays unregistered.

## What is unverified

- The N = 6 verdict run time (about 65 minutes) is estimated from the factor-4 lanes run; it was not measured whole.
- The 1/√area reading rests on two instances at each factor, and factor 1's current is nominal rather than under mismatch.
- No real run shows a runt.
- `--long` has never been run.
- The deck's upper width bound and the l bounds are the gate's own, not the kit's.
- The scratch stubs for the sweep (`xp/`, untracked) are not committed.

## For the lead only

- **`_num` refusing a bool:** in my tree at `cells/rotator/gate/check.py` lines 158-159: `def _num(x):` / `return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)`.
- **The 1.62 GHz nonlinearity figure:** `cells/rotator/gate/README.md` line 85 reads "nonlinearity 4.630 ps", which is 0.0075 × 617.28.
- **The `runt_pulses` case:** `cells/rotator/gate/tests/test_verdict.py` line 254, `"runt_pulses": [-1, True, False, 1.0, "0", None, float("inf")]`, in `test_each_key_of_the_wrong_shape_is_named` (line 267).
  - WF4-8 is `tests/breaks.py` line 82 ("WF4-8: runt_pulses of any shape taken").
  - It is caught in both harness runs. In 49d8a4e's run it is break 24: "CAUGHT by tests.test_verdict.LinesReadWhole.test_each_key_of_the_wrong_shape_is_named (key='runt_pulses', value="'0'"), ...".
- **The supply-noise sentence:** `cells/rotator/gate/README.md` line 350: "Supply noise and coupling between instances: each instance has an ideal supply of its own."
