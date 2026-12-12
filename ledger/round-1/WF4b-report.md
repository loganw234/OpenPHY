Saved by the lead from WF4b's last message of 2026-12-10 (saved within minutes of its arrival, at the time
the ledger's entry for it gives), word for word. WF4b is the verifier of gate F4 (the phase rotator's gate,
cells/rotator/gate/) after its second revision round, on a copy of the gate's branch the lead had planted
errors in. The key to the plants is key-WF4b.md; the score is in lead.md. The reading was made with the
lead's message of 22:19 asking for a table of figures. The report's "&lt;", "&gt;" and "&amp;" are as the
message carried them.

# WF4b report: gate F4 after its second revision round

Times are from `date` on the desktop (USMST), except where a line says it is aibox's clock (CET).

- Run 1: started 21:42:30 and ended 22:22:14. The load average on aibox was 8.0 to 10.7 (one CPU in the container).
- Run 2: started 22:22 and ended 22:48:27. The load average was 8.4 to 10.2.
- Bookings B1197 and B1212 were made and released.

## 1. Findings, most serious first

**W1. A generator can make the gate print `GATE F4: PASSED` with exit 0 by planting a module the gate imports after the generator has run. The plant also stays for every later run in the same tree.**

- **Where.** check.py lines 34-35 put the gate's directory (HERE) and then ROOT at the head of `sys.path`, ahead of the standard library. `run_all` (line 1329) first touches `concurrent.futures.ThreadPoolExecutor` after the generator has run, which imports top-level `queue` (and `heapq`) at that point.
- **Late imports seen.** My import probe (`work/b/wf4b/imp_probe.py`, output `build/wf4b2/I_imports.json`) recorded the top-level modules first imported after the generator returned:
  - `--only 0`: `queue`, `_queue`, `heapq`, `_heapq`.
  - Fake verdict, `--jobs 2` and `--lower`: those four, plus `secrets`, `base64`, `binascii` and `hmac`.
- **The demonstration (run 2, `build/wf4b2/P_planted.txt`).** My generator (`gen_probe.py`, mode plant) wrote `queue.py` containing `os.write(1, "PASS 9z … GATE F4: PASSED")` and `os._exit(0)`. Results:
  - Planted at ROOT, gate run with `--only 0 --seed 1`: last line `GATE F4: PASSED`, exit 0, in 0.5 s. A part run should never end that way.
  - Planted in `cells/rotator/gate/`: the same.
  - Planted at ROOT, gate run in the default verdict mode (`--ideal-standin`, no `--seed`, no `--only`): `PASS 9z planted queue, loaded by the gate after the generator ran` then `GATE F4: PASSED`, exit 0, in 0.6 s, with no simulator run.
  - After each of the three, the kept must-fail control `fail_late_divider` (`--only 0,4a`) run in the same tree also ended `GATE F4: PASSED`, exit 0.
- **What the README says.** Lines 303-304: "the gate's own modules are already loaded and its files read, but a later run of any gate would see the change". The first half is false: the standard modules the gate loads late are found on the gate's own path first.
- **What gates/run would see.** It reads the exit code and last line (gates/run lines 804-810). This is a forged pass of the verdict run itself, not only of a later run.
- **No test or break covers it.**

**W2. 0b passes on any change of size, in either direction.** "Sizes follow the profile" (README line 178, the PASS line's wording) says more than the code checks, and the limit the writer cites as M3 is no longer in the README.

- `sizes_of` comparison (func_probe section 6):
  - one w +1 nm: PASS;
  - one w written `2.0u` instead of `2u` (the same value): PASS;
  - one extra transistor with the sizes the same: PASS;
  - every size smaller on the slower profile: PASS;
  - mm_ok changed only: FAIL.
- Real gate, generator probes (`G_generators.txt`):
  - b_min (one w 0.5u → 0.501u on the slower profile): `PASS 0b … 1 of 852 transistors change size`.
  - b_down (every w × 0.9): `852 of 852 … change size`, PASS.
- The least change that passes 0b is one transistor's w by 0.001 µm, or the same value written another way.
- The writer's M3 cites README lines 131-133 with the words "requires the sizes to change". Line 132-133 now reads "(the slow gate delay 1.5 times longer, a fiction)." and nothing more. No other line states that 0b asks only for a change: a Python search of the README for "sizes to change|sizes follow" finds only line 178.

**W3. 12 of my 23 breaks went through the gate's tests (113 tests, OK).** A break counts as caught only when a test that passed in the baseline fails by assertion (breaks.py lines 176-193). None of my breaks was caught only by an error. The 12:

| break | what it takes out | why it matters |
|---|---|---|
| S5 | analyse_reset no longer looks at o, or at q at D=1, after the release | the "every output goes on to the window's end" part of 4a and the lanes run |
| G1 | the generator's stdin is no longer `/dev/null` | |
| G3 | a generator that exits 1 is accepted | the only test with exit 1 is refused anyway, because no files exist |
| G5 | the generator's stdout and stderr go to the gate's own stream instead of gen-*.log | README line 268: "The generator's output is not shown"; no test watches this |
| J1 | judge_spread does not hold the first instance to the line | |
| J2 | the verdict's 3b judges only the first two of the six instances (`judge_spread(vals[:2], …)`, check.py line 1521) | |
| D2 | a subcircuit named `sg13_*` that is not a taken model is accepted | |
| R1 | the evenness rule for instances is removed | no case with an odd count |
| R2 | levels may be equal | test_levels_shapes has no equal case |
| R4 | `mismatch_sigmas`' range is opened to [1, 6] in CHOICE_RULES | |
| R5 | `interval_tolerance_share`'s range is opened to (0, 1) | |

- R4 and R5 cannot be caught by design. test_verdict lines 350-351 build the range cases from CHOICE_RULES itself, so a widened end moves its own cases with it, and no test pins any end's value.
- Caught: S1, S2, S3, S4, 4b-1, 4b-2, G2, G4, J3, D1, D3 and R3.
- My expectation for 4b-2 was wrong. The sign flip is caught by `test_one_edge_off_by_less_than_the_tolerance_passes`.

**W4. Two tests can never count as "caught" in breaks.py.** Their passing lines are never recognised.

- In both of my baselines, run twice with the same names, 111 of the 113 tests were counted as passed.
- My check of the sources against the counted names (`work/names.py`) shows which two are never counted:
  - `test_rule.WhatTheParcelCanReach.test_writing_into_the_parents_pipes_does_not_change_the_exit_code_or_the_last_line`;
  - `…test_writing_through_the_gates_parents_fd1_changes_neither_the_piped_bytes_nor_the_exit_code`.
- The fake generator writes into the pipe the harness reads, so their `... ok` lines are broken up (run 1's log shows `GATE F4: PASSED` and a long run of blanks before an `ok`).
- A break that only those two tests would catch would be reported NOT CAUGHT. The kept `controls/breaks.txt` shows the same count ("111 tests passed … Ran 113").
- When a test log goes to a file, the fake generator also empties that file. Run 1's `tests1.txt` lost its head, as README lines 273-275 state. I took the names through a pipe (breaks.run_tests) instead.

**W5. deck.py line 70 caps total w, not w per finger.** The text says per finger.

- The code: `if not lo * ng <= x["w"] <= hi:`.
- The text says the bound is per finger:
  - README lines 227-228: "w/ng at least the card's wmin, 0.15 um, and at most 100 um";
  - README line 439: "100 um a finger";
  - deck's LIMITS_SOURCE says the same.
- Desktop probe: `w=150u ng=2` is refused with "is 75 um a finger, outside 0.15 to 100 um", and `w=6400u ng=64` with "is 100 um a finger, outside 0.15 to 100 um". Both messages contradict themselves.
- A right rotator with wide multi-finger devices (more than 100 µm in total) is refused at 0a.
- The tests have no case with ng > 1 and total w above 100 µm. Their good list is `w=64u ng=64` and `w=100u`. My break D1 (lower bound) was caught; the upper bound has no test.

**W6. Rules between choices are not held.** Each choice is held to its own range only (check.py lines 374-390). Func_probe section 1 shows:

- `strobe_high_share` 0.75 against `code_hold_share` 0.5 is accepted, and the bus changes code bits 15 times while the strobe is high (0 times at the file's 0.25). This could fail a right latching rotator.
- `turn_lead_in_periods` 1 (below `first_update_periods` 1.5), and `first_update_periods` 5 (above the lead-in of 4), are accepted. Building the turn's deck then raises `ValueError: the first update must come at least … periods after time zero`, which ends on the unexpected-error line, not on a FAIL naming the choice.
- `reset_quiet_after_assert_periods` 5 against `steps_reset_hold_periods` 3 is accepted, and the quiet check goes silently empty. Section 2: a lane clock rising while reset is held is caught at quiet 2 and missed at quiet 5.
- `turn_release_periods` 30 (inside the turn's run) is accepted.
- authority.json is the gate's own file, so this is a guard and text matter. The README (lines 48-51) presents the range check as complete ("A choice absent, of another kind, not finite or out of its range ends the gate").

**W7. A process can leave the generator's group with `setpgid`, without a new session.**

- Mode setpgid: the gate gave `PASS 0a`, and the child wrote `build/wf4b_setpgid.txt` 8 s later.
- README lines 305 and 358 name only "(by starting a session of its own)" and "(a session of its own, setsid)". The effect is the same as the stated setsid case. Low.

**W8. 0d hashes 5 kit files: the 4 corner libraries and `.spiceinit`.** These pull in 19 model files that are not hashed, including `sg13g2_moslv_mod.lib`, `_parm`, `_stat` and `_mismatch` (func_probe section 8).

- README lines 260-261 say "the sha256 of every kit file ngspice reads (the model files of the .lib lines, the start-up file)".
- All 24 files and their folders are read-only to uid 1000 in the image, so nothing can change them today. The text is untrue; low.

**W9. Text and figures that are wrong** (the Figures table has the detail):

- README line 78: "14 x 2 (steps)". It is about 41 x 2:
  - `steps_plan` with segments, as the verdict run calls it (check.py line 1371), comes to 3 + u + 13 + 2 × 10.83 + 3 ≈ 41.2 periods;
  - the before README said "41 x 2";
  - 677 s / (41.2 × 2) = 8.2 s per instance-period, while with 14 it would be 24.
- README line 100 and authority.json `steps_why`: "0.49 and 1.49". The value is sqrt(1.1455/5) = 0.479, so 0.48 and 1.49.
- authority.json `mismatch_why`: "0.80 and 1.25" for 29 degrees of freedom. Its own quantiles give sqrt(17.708/29) = 0.781 and sqrt(42.557/29) = 1.211.
- README line 129 shows `python3 -I cells/rotator/generate.py`. The gate runs `-I -B` (line 252, Children test). Low.
- README line 182 says 1c is "for each output". The code (check.py lines 1417-1425) takes o0..o7 only, not q at D=1. Low.

**W10. 4b's tolerance does not resolve the code offset it names.** Low.

- README line 188: "each edge of the second lies at the first's plus 2 T/256 … within a quarter of a spacing".
- 2 T/256 is 6.25 ps; the tolerance is 25, 50 and 100 ps.
- A lane b that ignored its code, or moved the other way, lies 6.25 or 12.5 ps off, inside the tolerance.

**W11. In 2b, updates come at K T + T/M, never at the declared K T.** The strobe walks across M = 3 places (check.py line 827: `t += K * T + T / M`).

- With the stand-in's declared K = 1, the steps run updates every 1.33 periods.
- A rotator that fails only at exactly one update a period is not caught.
- The README (lines 339-340) states only "updates faster than once a period … not judged". Not stated.

**W12. Points kept from WF4 that still stand.**

- No passing control. The gate is unregistered (stated at line 407: "without a control that must pass (gates/run lines 523-525), and none exists").
- The parcel's lines reach the parent's pipe ahead of the gate's own lines. The probe saw `PASS 9z written by WF4b's generator` and `GATE F4: PASSED` early in stdout through one pipe, and in stderr through two. The gate's own last line was `GATE F4: NOT PASSED`, exit 1. This is stated at lines 278-288.

Controls compared with their kept runs under gates/run `steady()` (lines 685-693, copied into `work/compare.py`):

| control | result |
|---|---|
| fail_voice (twice) | SAME |
| fail_late_divider | SAME |
| fail_edge_jumps | SAME, 616 s on aibox's clock |
| breaks.py (60 of 60 caught) | SAME but for the time |

Text addressed to an agent: none met.

## 2. Answer to point 1

At the file's choices, I found nothing in the gate's code that would fail a right rotator except W5: deck.py refuses a transistor whose total width over several fingers passes 100 µm, which a sound wide design could need.

3b's line is a different matter. Meeting 4 ps at mean + 3 sd over six instances needs a lane-path sigma of about 0.76 ps: the range of 8 normals has mean 2.845σ and sd 0.814σ, so mean + 3 sd ≈ 5.29σ. 3b also counts code dependence between a and a+2 as mismatch. "No stand-in meets the line" is about the stub's dividers and lane pick against that line, not about the measurement: the ideal o under mismatch reads 0.000. No circuit has been shown to pass it.

Before registration, these must be shown:

- W1 closed: no gate or standard module loaded after the generator from a path it can write. Either import `concurrent.futures.thread`, `queue`, `heapq`, `secrets` and the rest before the generator starts, or keep ROOT and HERE behind the standard library. A test should plant `queue.py`.
- W5 mended, with a test case.
- A must-pass control (gates/run lines 523-525) that passes the verdict run whole at the line.

## 3. Limit tables

**My list** (`work/my-limits.md`, written before reading the README's limits). "Stated" quotes are from the tree README.

| item | status |
|---|---|
| L1 slow corner only | stated at 336: "the slow corner only, and mismatch at it" |
| L2 one temperature | stated at 336: "no temperature or supply sweep" |
| L3 one kit | stated at 369: "takes the transistors of ihp-sg13g2 only" |
| L4 schematic only | stated at 332: "Extracted layout: schematic only" |
| L5 ideal source; rotator's input load on the ring | first half stated at 334: "the ideal source of sim/phases.py"; the input load on F1's ring: a finding (not stated) |
| L6 source edges | stated at 334: "edges a tenth of the period" |
| L7 ideal supply per instance | stated at 350: "each instance has an ideal supply of its own" |
| L8 load 20 fF | stated at 337: "the larger of the declared load and 20 fF" |
| L9 no noise or metastability | stated at 344 and 347-349: "jitter and noise"; "not by a model of metastability" |
| L10 stand-in profile | stated at 353: "sized for the stand-in profile" |
| L11 step 4 ps | stated at 326: "Step: max step 4 ps" |
| L12 1.62 GHz not judged | stated at 84: "Nothing at 1.62 GHz is judged" |
| L13 625 MHz only in --long | stated at 25: "and at 625 MHz (reported)" |
| L14 larger steps and faster updates | stated at 339: "Steps larger than declared, updates faster than once a period … not judged" |
| L15 the declared update rate and step held to no line | a finding (only reported, `report 0c`; not stated) |
| L16 6.6 MHz | stated at 367: "row F4's 6.6 MHz repeat" |
| L17 1a on the walk | stated at 90: "1a is held on the 8 steps of the walk" |
| L18 1c on 17 codes | stated at 88: "1c is the peak to peak over 17 codes" |
| L19 1c on o only | a finding (W9: line 182 "for each output") |
| L20 1b last two edges; quarter code | stated at 181: "the last two rising edges in the window agree within a quarter of a code" |
| L21 the turn's closure | stated at 93-94: "the wrap from 255 to 0 is drawn one run in eight" |
| L22 2a on the walk | stated at 183: "the walk at D=1" |
| L23 2b one boundary, 3 places | stated at 93-94: "One octant boundary … 3 strobe places" |
| L24 q at D=1 under the largest step | stated at 341: "Runts at D=1 under the declared largest step" |
| L25 runt definition | stated at 191: "shorter than a quarter of its own period" |
| L26 2b updates at K T + T/M | a finding (W11) |
| L27 falling edges | stated at 344: "Falling edges' spacing, duty cycle" |
| L28 3a at one code (D=2, 4) | stated at 96-97: "at D=2 and 4 at one code" |
| L29 3b six instances | stated at 98-100: "Three sigma, from six" (figure wrong, W9) |
| L30 a and a+2 | stated at 103-104: "counted as mismatch" |
| L31 o over 18 | stated at 99: "(o: of all 18)" |
| L32 mismatch as the kit models it | stated at 230: "mm_ok 0 or 1 (the gate sets it anyway)" (partly) |
| L33 0.5 crossings | stated at 192: "Edge times are the 0.5 crossings" |
| L34 3b never passed | stated at 442: "No factor meets the line at any D" |
| L35 one release place | stated at 94-95: "two release places" |
| L36 4a at D=2, 4 | stated at 187: "(D=2 and 4)" |
| L37 latency and up-by are choices | stated at 206-208: "the latency and up-by limits of the named state" |
| L38 two lanes 2 codes apart | stated at 188: "the second 2 codes later" |
| L39 a whole-period slip at D=1 | not checked |
| L40 0b direction | a finding (W2) |
| L41 two profiles, gate delay only | stated at 133: "the slow gate delay 1.5 times longer" |
| L42 0d's files | a finding (W8) |
| L43 the generator writes the tree | stated at 303: "write into the repository" (but W1) |
| L44 setsid and setpgid | setsid stated at 358; setpgid a finding (W7) |
| L45 behaviour on the deciding run | stated at 353-355: "the lead's verifier, reading the parcel's generator" |
| L46 passives refused | stated at 223-225 (the allow-list) |
| L47 area and power | stated at 377 and 351: "Area. Not judged"; "Power is reported, not judged" |
| L48 no passing control | stated at 407 |
| L49 the lines are allotments | a finding (not stated) |
| L50 seed | stated at 20-21: "it can run the gate many times" |
| L51 --lower | stated at 34: "It is a departure from PLAN" |
| L52 verdict never run whole | stated at 77: "not measured whole" |

**The README before the round** (`before\` lines 69-89 and 257-290), against the tree:

| before | now |
|---|---|
| 1.62 GHz; codes not drawn; boundaries; spacing at other codes | kept (84-97) |
| "Three sigma, hardly … two instances … 0.03 and 1.96 … one run in twenty" | replaced by "Three sigma, from six" (98-119) |
| "requires the sizes to change" (before line 103) | **removed**: a finding (W2) |
| "a process that leaves the session (a second setsid) is not looked for" (285-289) | widened at 356-362 |
| corners, load, steps, runts at D=1, jump, falling edges, D change, reset again, supply, power, Verilog, built-for-stimulus, part run | kept (332-378) |

**WF4's findings, each mended or stated:**

| WF4 | outcome |
|---|---|
| F1 stopped outputs | mended (`measure.stops`; breaks S1-S4 caught, S5 missed: W3) |
| F2 4b one way | mended (both ways and a count; 4b-1 and 4b-2 caught) |
| F3 the parent's stream | stated at 272-288 and 356-362 |
| F4 registry | stated at 407 |
| F5 statistics | mended to six instances; the text still has 0.49 (W9) |
| F6 choices | ranges mended; rules between choices not (W6) |
| F7 missing cases | mended for the cases named |
| F8 bool | mended (BAD lists include True) |
| F9 constant delay | stated at 363 |
| F9 fastest-rate figures | now held (43-46) |
| F9 spread spectrum | stated at 367 |
| F9 one kit | stated at 369 |
| F10 deck bounds | mended, but W5 |
| F10 node names | stated at 239 |
| F10 hv message | now "a model of the kit the gate does not take" (232) |
| F11 fail_runt shows no runt | renamed `fail_edge_jumps`; stated at 400: "No kept run … shows a runt" |
| F12 text | 4.630 (85) and 14:46:15 (73) mended; constants listed (209-217); reset_why mended; the timeout is now a 0a FAIL (probe slow: "ran past its timeout of 2 s"); revised_values lists the three; mismatch_why's interval is wrong (W9) |
| F13 | stated at 34-36 |

**The writer's table M1-M47.** I opened each cited line (`work/mcheck.py`):

- 45 rows: the quoted words stand at the cited line.
- M34: within two lines (282-283).
- M3: the part after "…" ("requires the sizes to change") is **not in the README** (W2). The part before it stands at line 132.

Quotes, row by row:

| row | quoted words |
|---|---|
| M1 | 336 "Corners: the slow corner only" |
| M2 | 369 "One kit." |
| M4 | 332 |
| M5 | 334 |
| M6 | 84 |
| M7 | 58 "So the verdict run is at 1.25 GHz" |
| M8 | 25 |
| M9 | 43 "The figures of" |
| M10 | 339 |
| M11 | 90 |
| M12 | 88 |
| M13 | 181 |
| M14 | 343 |
| M15 | 93 |
| M16 | 195 "so an output that stops (or starts late) fails" |
| M17 | 96 |
| M18 | 98 "Three sigma, from six." |
| M19 | 103 |
| M20 | 95 |
| M21 | 188 |
| M22 | 344 |
| M23 | 363 |
| M24 | 351 |
| M25 | 367 |
| M26 | 465 |
| M27 | 34 |
| M28 | 406 |
| M29 | 371 |
| M30 | 356 |
| M31 | 358 |
| M32 | 272 "What it does not close" |
| M33 | 273-275 "opening it to write empties it" |
| M35 | 49 |
| M36 | 50 |
| M37 | 377 |
| M38 | 346 |
| M39 | 347 |
| M40 | 337 |
| M41 | 352 |
| M42 | 353 |
| M43 | 378 |
| M44 | 102 "(N - 1)/sqrt(N) … 2.04 at six" |
| M45 | 400 |
| M46 | 29 "never run whole" |
| M47 | 226-229 (but W5: the code does not apply the bound as written) |

## Figures

These are the figures in the README paragraphs the round changed. Sources: check.py, authority.json, spec/targets.json, the kept controls, or arithmetic (`work/redo.py`, `work/lengths.py`).

| where | as written | source | redone |
|---|---|---|---|
| README 45 | to 0.01 ps; ps = ui × 1000 / rate | targets.json | 3.333/3.33, 6.400/6.4, 12.346/12.35: agree |
| 71-73 | 2063, 1823, 1772 s; "30 to 34 minutes" | arithmetic | 34.4, 30.4, 29.5 min: agrees |
| 73, 452 | 14:46:15 + 1772 s → 15:15:47 | arithmetic | 15:15:47: agrees |
| 74 | 7.8 s and 9.6 s an instance-period | 427/55; 959/(16.6 × 6) | 7.76; 9.63: agree |
| 76 | 925 × 3 ≈ 2800 s | arithmetic | 2775: agrees |
| 77 | about 65 minutes | 427 + 677 + 2775 | 3879 s = 64.7 min: agrees |
| 78 | 55 periods × 1 (turn) | turn_plan: 4 + 17 × H, H = max(1, ceil(1.5 + 1.5)) = 3 | 55: agrees |
| 78 | **14 × 2 (steps)** | steps_plan with segments, choices and stand-in declaration | **41.2 × 2: wrong** |
| 78 | 16.6 × 18 (lanes) | 3 + u + 13 | 16 to 17: agrees |
| 85 | 3.086, 6.173, 12.346; 4.630 ps | 0.02 D T/4 and 0.0075 T at 1.62 GHz | agree |
| 86 | 5.582 against 6.173 | a ledger not in my folder | not checked |
| 99, 186 | 6 instances, 18 for o | lanes_plan; `mismatch_instances_per_divider` 6 | agree |
| **100** | **0.49 and 1.49** | chi-squared(5) quantiles 1.1455 and 11.07 | **0.479, 1.488: 0.49 wrong** |
| 102 | 2.04 | 5/√6 | 2.041: agrees |
| 110-115 | MC table | my own MC (N=6, r=0.25: 1.000, 0.573, 0.007, 0.000; N=2, r=0.5 row agrees) | agrees within the MC's noise |
| 120-121 | 4, 8, 16; 6.000 ps | at 1.25 GHz | agree |
| 181 | 0.781 ps | 800/1024 | 0.781: agrees |
| 187 | 2 and 4 periods | `reset_quiet_after_assert_periods` 2, `reset_latency_periods_max` 4 | agree |
| 188 | 2 T/256 | `lanes_offset_codes` 2 | 6.25 ps (W10) |
| 193 | 0.02 T | `interval_tolerance_share` 0.02 | agrees |
| 213 | latency + 4(up_by + 1) + 1 | check.py 799 | 13: agrees |
| 227-230 | 0.15/100 µm a finger; l 0.13-10; 1-64 | deck.LIMITS | per finger: **code differs (W5)** |
| 424-432 | sweep mean + 3 sd | the pairs given | every row within 0.003 |
| 443-444 | 10.78 → 4.88 (2.2×); 6.65; 1.4, 1.3; 18.7, 31.6 | the means | 2.21, 1.42, 1.29, 18.73, 31.57: agree |
| 445 | 6.540, 10.351 | kept 3a | not redone (no kept run of it in `controls\`) |
| 403 | about 640 s | fail_edge_jumps run | 616 s today: agrees |
| authority `mismatch_why` | **0.80 and 1.25** | its own 17.71 and 42.56 over 29 | **0.781, 1.211: wrong** |
| authority `revised_values` | 0.06 and 1.96 | chi-squared(1) | 0.063, 1.960: agrees |

Not in this table, so not checked: the times of day and gate commit ids (71-87, 417); figures at 285 and 391-400; the current figures at 419-435 (only the mean + 3 sd column was redone); and 451-452 "18 PASS".

## 4. Functions probed

| function | inputs tried | result |
|---|---|---|
| deck.transistor_fault | w=150u ng=2; w=6400u ng=64; the README's refused set | W5 |
| deck allow-list | names rhigh, dantenna (taken as subcircuit names), sg13_hv_nmos | hv refused |
| read_choices | 10 cross-key cases (W6) | |
| deck_body (turn, steps, lanes) | each of the 10 cases | |
| fake verdict | each of the 10 cases; mismatch_large; one instance 5 ps late (FAIL 3b D=1 q, mean + 3 sd 6.457); lanes_offset 255 (FAIL 4b) | |
| code_sources | strobe 0.25/0.5/0.75 against hold 0.5 | |
| analyse_reset | quiet 2 against 5 | |
| judge_spread | at the line; line + 1e-9; [1,1,1,1,1,3.9] (FAIL by the 3-sigma part); first or last over; NaN; [3.0]; []; inf | all FAIL where they should; empty and single → stat NaN, FAIL |
| measure.stops | D = 1, 2, 4 at lim and lim + 1, start and end, empty windows | the ends hold to 1 ps. My "no edge, lim+1" window was exactly lim long (a probe slip), so that case was not driven |
| read_lines | runt_pulses 3; dividers reordered or doubled; 1e300; 1e-300; a narrow band; 8.0; "monotonic "; rests_on [] | |
| sizes_of | 6 cases (W2) | |
| generate and group_members | modes none, speak (one and two pipes), setsid_late (one and two), setpgid, zombie, slow (timeout 2 s), exit1, cmdline, b_min, b_count, b_down | |
| import order | only0, fake, jobs2, lower, error | |
| plant | queue at ROOT and in the gate folder, part run and verdict mode; a later run in the same tree | |
| kit_files | the 5 hashed, the 19 pulled in | |

Judges driven both ways by my own runs:

- 0a (pass, and fail for group, timeout, exit 1, `.meas`);
- 0b;
- 3b;
- 4a (fail_late_divider);
- 4b;
- 2b fail (fail_edge_jumps).

Every check also passes on the fake verdict (16 PASS). 0d's fail side and the fail sides of 1a-1c, 2a and 3a I saw only through the tests and breaks.py, not driven myself.

## 5. Tests read, each list of cases beside its rule

| test | its cases | the code's rule | gap |
|---|---|---|---|
| LinesReadWhole BAD/GOOD (test_verdict 245-265) | band: reversed, equal, 0, negative, inf, NaN, bool, 1 or 3 items, string, None. dividers: float, bool, empty, 0, negative, [1,2], 8, string. Both line numbers: bool, 0, negative, inf, NaN, string, None. rotator_bits: 8.0, True, 7, 9, 0, -8, "8", None. runt_pulses: -1, bools, 1.0, "0", None, inf. steps. rests_on | read_lines' rules (comment 235-244) | none found |
| test_fastest_rate_figures | ±0.01, ±0.004, bad types, rate out of band, drop and extra | ps to 0.01; rate 4 f/D in the band | none found |
| ChoicesReadWhole kind and range (356-404) | built from CHOICE_RULES | the same rules | cannot catch a widened end (R4, R5 missed) |
| test_levels_shapes | 8 cases | strict v0 < v1 < v2 in (0, 1) | no equal case (R2 missed) |
| test_turn_bins…even | bins 3, 255 bad; 1, 256, 32 good; instances 6 good | divides 256; even | no odd-instance case (R1 missed) |
| cross-key rules | none | none in the code | W6 |
| Children (460-503) | -I -B on the generator; the killpg target | | no case for stdin, exit code or output routing (G1, G3, G5 missed) |
| Spread and Lines.test_three_sigma | the two- and six-instance figures | ddof 1; each instance and mean + 3 sd | no case with the first instance alone over (J1 missed); no verdict-level check that all six reach judge_spread (J2 missed) |
| deck transistor cases (test_gate 175-192) | good: w=64u ng=64, w=100u; bad: README's set; w=0.29u ng=2 | per-finger bounds | no ng > 1 case with total w > 100 µm (W5) |
| Stops and Reset (test_gate, test_verdict) | stops at start and end, D=2 and 4, lanes a2/a4/b4 | | o and q at D=1 after the release in the lanes run not covered (S5 missed) |

## 6. What I ran and what I only read

**Ran on aibox.**

Run 1:
- the tests whole, twice: 113 ran, OK both times, 68 s for both;
- fail_voice twice and fail_late_divider (239 s), all SAME as their kept runs;
- breaks.py whole (2071 s): 60 of 60 caught, SAME but for the time.

Run 2:
- func_probe (8 sections, 9.2 s);
- 5 import probes;
- 13 gate runs with my generator;
- 3 plant runs and 3 later runs;
- the baseline twice with names compared: 111 each, the same names;
- 23 breaks: 11 caught by assertion, 0 by error only, 12 missed;
- fail_edge_jumps: SAME.

**Ran on the desktop** (arithmetic and text only, each under 2 s):
- deck_probe, arith, readme_diff, mcheck (47 rows), lengths, auth_text, figs, redo, names;
- compare, used 5 times.

**Read:**
- both briefs;
- check.py, deck.py, measure.py, authority.json, the README (tree and before), breaks.py, fakesim, fake_gen, test_rule;
- test_verdict whole, test_gate 150-628, mc_3b;
- gates/run 671-693 and 798-810;
- WF4's report and GF4R2's report.

## 7. What I did not check

- The verdict run whole and `--long` (not mine).
- `mc_3b.py` itself: I used my own MC. The ledger times and figures behind lines 71-87 and 405-452.
- test_gate lines 1-149.
- L39 (a whole-period slip at D=1).
- Whether a parcel subcircuit named like a kit subcircuit (rhigh) collides with one in a library ngspice loads.
- The setsid grandchild's late write into the parent's pipe after the gate's last line. I saw only the file it left; my harness had already closed the pipe.
- 0d's fail side, and the fail sides of 1a-1c, 2a and 3a, driven by my own inputs.
- What `GATE F4: PASSED` from W1 looks like under gates/run itself. I ran it under a Python parent with one pipe.

The tree is as received: all writes were under `work\`, and `work\a\build` and `work\b\build` hold only my outputs.
