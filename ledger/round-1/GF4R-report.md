Saved by the lead from GF4R's last message of 2026-12-10 (saved within minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the agent's own transcript. GF4R is the writer of
gate F4's revision round (the rotator's gate), on branch gate-F4. Unverified: no verifier has read it.
# GF4 revision report

**Status: done, with three gaps.** No stub passes at the line, so there is no passing control. Two of three full runs were at or under 30 minutes and one took 34. For about six minutes two of my runs were on aibox at once.

## Commit

Branch `gate-F4` in `C:\Users\logan\source\repos\OpenPHY-parcels\gate-F4`. The final commit is **339c13f**, on top of the merge of seam-5 (321a300). The commits in order:

- **8750e3d**: the revised gate.
- **c0ece38**: lane compare fixed at the start of its window.
- **f69b494**: the generator's process group is killed only for a real pid. A test of mine had killed its own run in the image.
- **d674f5c**: lane compare fixed at the end of its window.
- **339c13f**: kept runs, README, MACHINES.txt.

Nothing was pushed. I changed only `cells/rotator/gate/`. Nothing in spec/, gates/, env/ or PLAN.md was touched. The scratch folder `xp/` was deleted.

## The two main needs

**Time.** The default run is now the verdict run at 5 Gb/s: 1.25 GHz, at D = 1, 2 and 4. It makes three simulator runs, and the codes, octant boundaries, release places, strobe places and mismatch seed are drawn from a printed seed (`--seed N` repeats a draw).
- **turn**: one instance at D=1. It covers 8 drawn codes plus a 9-code walk across a drawn boundary.
- **steps**: D=2 and D=4. It covers the reset at a drawn place, spacing at a drawn code, and the declared steps at 3 strobe places.
- **lanes**: 2 instances at each D, under one mismatch seed, in pairs two codes apart.

Measured on aibox, one process, stand-in of 852 transistors, seed 1:

| Run | Started | Total | turn / steps / lanes |
|---|---|---|---|
| At the line | 12:29 | 2063 s | 427 / 677 / 959 s |
| LOWER | 13:46 | 1823 s | 268 / 562 / 993 s |
| LOWER | 14:46 | 1772 s | 389 / 529 / 853 s |

- So the run takes 30 to 34 minutes, and aibox load accounts for the spread.
- The time grows with transistor count, roughly 2063 × N / 852 s. A parcel twice the stand-in's size would take over an hour.
- All controls take about 16 minutes per set (voice 0 s, late 288 s, runt 640 s, plus generator time).
- What the cut run can no longer resolve is listed in README lines 71–90:
  - nothing at 1.62 GHz;
  - nonlinearity from 17 sampled codes, not every code;
  - monotonic checked only on the walk's 8 steps;
  - one boundary and three strobe places;
  - spacing at D=2/4 at one or two codes;
  - 3b from two instances.
- `--long` keeps the first writer's full sweeps and gives no verdict of its own. It was never run.

**A passing control.** None passes at the line. On gate 8750e3d the ideal stand-in failed only 3b (mismatch) at the line, plus a 4b fault that was the gate's own and is now fixed:
- 3b, mean + 3 sd:
  - D=1: 17.858 ps against 4.000;
  - D=2: 31.603 against 8.000;
  - D=4: 27.002 against 16.000.
- **What limits it:** mismatch of minimum-length transistors at the slow corner, in the four or five stages between a phase and a lane clock.
- **What I tried:**
  - mended the dividers' clocking;
  - made the unpicked lane sources stand still;
  - mended a TSPC reset fault: a toggle rose at the release itself whenever the release fell in its clock's high half;
  - made the divider and pick widths 16 times wider. That brought D=1 down only to 7.0 ps, left D=2 and D=4 no better, and made the reset latency worse, so I took it back.

The pass branch is shown with the new option `--lower phase_spacing_ui_pp_at_each_divider=0.1`. The line is 0.02, and I chose 0.1 after seeing the run at the line. Every line of a LOWER run starts with `LOWER`, and its last line is not a verdict. On d674f5c the LOWER run passed every check.

## Numbered points

I am working from my summary of the brief, so the numbering is mine.

- **Lines read whole: done.** Every pass-line key has a listed shape. A key that is absent, of the wrong shape or unknown ends on a FAIL that names it. Every choice key is listed the same way. Each case has its own subTest.
- **A figure that is not finite fails by name: done.** This covers every judged figure and every vector read from a raw file.
- **Every value that decides a verdict lives in authority.json: done.** The code bus timing, the generator timeout and the release offset moved there. The code refuses a file that lacks a choice.
  - Constants left in the code, stated in the README, are the print cut limits, the snapping of coinciding phase-source corners, and the place of the first code change.
  - Values changed after results were seen are in `revised_values`, each marked: turn_bins 16→8 and mismatch_instances_per_divider 3→2, both for time.
- **Kept runs made last, in the image with `-B`, each compared with a second fresh run under steady(): done.** All pairs matched on d674f5c.
- **Every Python child carries `-I -B`: done, and a test checks it.**
- **A test named for something can fail for it: done.** The break harness shows it: 27 of 27 breaks are caught by name.
- **Break harness rules 1–5: done.** It copies the gate directory, spec/ and sim/. It runs the unbroken copy twice and compares the test names. A break counts as caught only when a test that passed unbroken now fails. A break whose text is not found fails the run.
- **An unexpected error ends on the gate's own FAIL line, cut at 400 characters and escaped, with no traceback: done.**
- **Verdict at 5 Gb/s, per the owner's word "Try for 5Gb/s, accepting 2.5 if unable": done.**
- **F4 points:** the stand-in's dividers are mended. The fail controls moved onto the cheap stand-in variants (runt: strobe tied high; late: the o4 flops released a period late). 1.62 GHz is judged only in `--long`. The first writer's transistor rotator was not run again; its earlier failures are stated in the README.

## What the gate cannot see

My own list, and where each item ended:

| Item | Where |
|---|---|
| 1.62 GHz | stated, README line 71 |
| Codes not drawn; monotonic only on the walk | stated, line 74 |
| Boundaries and strobe places not drawn | stated, line 79 |
| Spacing at other codes | stated, line 82 |
| 3b statistics with two instances | stated, line 84 |
| Room is per case | stated, line 90 |
| Extracted layout | stated, line 261 |
| The real oscillator | stated, line 263 |
| Corners | stated, line 265 |
| The load | stated, line 266 |
| Larger steps or faster updates | stated, line 268 |
| D=1 runts under the largest step | stated, line 270 |
| The jump to each drawn code | stated, line 272 |
| Falling edges, duty cycle, jitter | stated, line 273 |
| A change of D while running | stated, line 275 |
| Reset asserted again; metastability | sentence I added, line 276 |
| Supply noise and coupling between instances | sentence I added, line 279 |
| Power | stated, line 280 |
| Verilog | stated, line 281 |
| A stimulus-gamed or stand-in-sized circuit | stated, line 282 |
| A process that outlives its call | stated, line 285 |
| Part runs | stated, line 290 |
| Time grows with transistor count | stated, line 59 |
| No circuit passes; the LOWER line | stated, lines 312 and 351 |

## Break run

In the image on d674f5c: "baseline (the unbroken copy, run twice): 65 tests passed, 0 failed, 0 erred" and "27 of 27 breaks caught (27 applied), on the baseline of 65 tests passing twice". The unit tests in the image: "Ran 65 tests in 6.939s", "OK".

## Proposed registry entry for F4

```json
{"gate": "cells/rotator/gate",
 "gate_sha256": "053684a51b080cc279c6d638713cc47d8f2026dfb6b3f4e67fa8a91543977620",
 "pass_lines_sha256": "6330a2f05100ff320fa9ec0ea7a054dce417620cbf31d38d68120c83ba0dd021",
 "work": "cells/rotator/generate.py", "in_image": true,
 "command": ["cells/rotator/gate/check.py"],
 "controls": [
  {"name": "failing stub: a netlist that speaks in the gate's voice", "command": ["cells/rotator/gate/check.py", "--work", "cells/rotator/gate/stubs/fail_voice.py", "--seed", "1"], "must": "fail", "kept": "cells/rotator/gate/controls/fail_voice.txt"},
  {"name": "failing stub: the code not registered (runts)", "command": ["cells/rotator/gate/check.py", "--work", "cells/rotator/gate/stubs/fail_runt.py", "--ideal-standin", "--seed", "1", "--only", "0,2b"], "must": "fail", "kept": "cells/rotator/gate/controls/fail_runt.txt"},
  {"name": "failing stub: the o4 flops released a period late", "command": ["cells/rotator/gate/check.py", "--work", "cells/rotator/gate/stubs/fail_late_divider.py", "--ideal-standin", "--seed", "1", "--only", "0,4a"], "must": "fail", "kept": "cells/rotator/gate/controls/fail_late_divider.txt"}],
 "verdicts": {"passed": "GATE F4: PASSED", "not_passed": "GATE F4: NOT PASSED"}}
```

There is no "must pass" control. The gate hash was computed with gates/run's own `gate_hash` algorithm, copied into a scratch script, not with `gates/run --hash`.

## Where the brief did not fit

- **No pass control.** The plan asks for a hand-made circuit that passes; none passes 3b at the line.
- **The 30-minute aim** is met only at about 30 minutes, and only for an 852-transistor stand-in. A real rotator of 1,400 to 1,800 transistors would take about an hour.
- **targets.json vs. the verdict rate.** `phase_spacing_ps_pp_at_fastest_rate` and the upper end of `band_ghz` (1.62 GHz) are lines the 5 Gb/s verdict run does not judge. Only `--long` looks at them.
- **The start-gate command** is `python -I env/run`, without `-B` on the desktop side. The child in the image has `-I -B`.

## Incidents

- **A test of mine killed its own run in the image.** A fake process with pid 0 made the gate call `killpg(0)` on itself. It cost two short runs (exit 137) and is fixed in f69b494.
- **A first fix for that deadlocked.** I first took the kill for a closed input and tried to hold env/run's input open; that deadlocked one step. Stopped.
- **Two of my runs overlapped on aibox for about six minutes (14:35–14:40).** A chain I had stopped kept running and launched fail_runt behind the start gate at 14:30 while my new chain ran. I killed the leftover shells before they started anything more. That run used the final code and matched its pair.
- **Bookings.** B1059, B1067, B1080 and B1094 are released. All of this is in the ledger, `.ledger/round-1/GF4.md`.

## Unverified

- **At-the-line run not repeated on the final code.** It ran on 8750e3d. That on d674f5c the stand-in fails only 3b at the line is inferred from the LOWER run's figures, which are the same.
- **Divider and reset causes come from reading the netlist.** I never inspected the waveforms.
- **Not run:** `--long`; anything at 1.62 GHz on the revised gate; the transistor rotator.

## Every figure

All are aibox, env/run, one process, seed 1, unless noted.

| Run | Gate | Results | Last lines |
|---|---|---|---|
| Divider part run, 1.62 GHz | old gate | 3a D=1 q 0.071 ps, D=2 5.582; 4 PASS | "6 PASS, 1 FAIL, 1 report in 1335 s", "GATE F4: NOT PASSED" |
| Trial 1 | before the reset mend | 4a and 3b failed | "13 PASS, 5 FAIL, 4 report in 2697 s", "GATE F4: NOT PASSED" |
| Trial 2 | 16× widths | | "11 PASS, 7 FAIL, 4 report in 2094 s", "GATE F4: NOT PASSED" |
| At the line | 8750e3d | 1c 0.768 ps; 3a 0.055 / 6.540 / 10.351 ps; 3b 17.858 / 31.603 / 27.002 ps; 4b gate fault | "14 PASS, 4 FAIL, 4 report in 2063 s", "GATE F4: NOT PASSED" |
| LOWER | f69b494 | 4b gate fault | "LOWER 17 PASS, 1 FAIL, 4 report in 1823 s" |
| LOWER | d674f5c | every check passed | "LOWER 18 PASS, 0 FAIL, 4 report in 1772 s", "LOWER (at LOWER lines, not the pass lines: phase_spacing_ui_pp_at_each_divider=0.1 (the line is 0.02); every check judged passed at them; no verdict)" |
| fail_voice | d674f5c | 0a | "0 PASS, 1 FAIL, 0 report in 0 s", "GATE F4: NOT PASSED" |
| fail_late_divider | d674f5c | 4a | "2 PASS, 1 FAIL, 3 report in 288 s", "GATE F4: NOT PASSED" |
| fail_runt | d674f5c | 2b, 146 faults | "2 PASS, 1 FAIL, 3 report in 640 s", "GATE F4: NOT PASSED" |

Second runs:
- fail_voice: 0 s.
- fail_late_divider: 299 s.
- fail_runt: 618 s, plus the overlapping 639 s run.

Each matched its pair under steady().

Desktop runs, all before 14:30:
- unit tests: 65 tests, OK, 1 skipped (rule c, which runs only on Linux);
- breaks.py at 8750e3d: "24 of 25 breaks caught (25 applied)". The one missed was rule c.

Kept runs are in `C:\Users\logan\source\repos\OpenPHY-parcels\gate-F4\cells\rotator\gate\controls\`. Run outputs are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\GF4R\runs\`.
