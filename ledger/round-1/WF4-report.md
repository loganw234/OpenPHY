Saved by the lead from WF4's last message of 2026-12-10 (saved within minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the agent's own transcript. WF4 is the
verifier of the rotator gate (gate F4) after its revision round, reading a copy the lead had planted errors in.
The key to the plants is key-WF4.md; the score is in lead.md.
# WF4 report: gate F4 after its revision round

## Findings, most serious first

**F1. The divided outputs can stop toggling after their first large update, and the gate still prints `GATE F4: PASSED`.**
- Where: the steps run's check 2b, built on `measure.interval_faults` (measure.py line 65) and called from `analyse_runt` (check.py line 808). It only measures the gap between two edges that both fall inside the window. An output that never makes another edge produces no fault.
- What I ran: written-down waveforms through `verdict_run`, and the whole `main()` with my simulator stand-in (`work/b/wf4/mysim.py`, `probe_verdict.py`, `probe_gen.py`).
  - `stuck_steps_all`: every o and q of d2 and d4 stops after the largest step's first update. All 9 checks PASS, and `main()` ends `18 PASS, 0 FAIL ... GATE F4: PASSED`, rc 0.
  - `stuck_steps_first_seg` and `stuck_steps_one` (d2_q5 stops in the last segment): all PASS.
  - `stuck_turn_end_o3` (o3 and q3 stop after the last code's first measured edge in the turn run): all PASS.
- Nothing else judges the steps run after the reset window, so dividers that die at their first real code update pass the verdict.
- The README does not state this. Its limits at lines 268-279 are about runts and larger steps, not about an output that stops.

**F2. The two-lane comparison (4b) only looks one way.**
- `lane_a_late_P_D2` with latency 0 (lane a a whole lane period late at D=2): every check PASSES.
- `lane_b_extra_D1` (an extra full pulse on lane b's q3 at D=1): every check PASSES, and `main()` prints `GATE F4: PASSED`.
- The mirror cases are caught:
  - `lane_a_extra_D1` fails 4b.
  - `lane_b_missing_D2` fails 4b.
  - fakesim's `lane_late` (b late) fails 4b.
- So the comparison runs from a's edges to b's nearest edge. An extra edge on b, or a whole period of a, goes unseen. At D=1, 4a does not apply, so nothing else catches it.
- The reset tests only ever make lane b late. My breaks WF4-5, WF4-6 and WF4-7 in the comparison (tolerance a whole spacing, only a's first edge, a's last 1.5 P skipped) were all NOT CAUGHT.
- This is the third case point 4 asked for. It is not stated.

**F3. Rule (c) closes `/proc/<gate>/fd`, not the output stream.**
- How I ran it: the gate under a shell that stays its parent, as env/run's bash does. The probing generator is `work/b/wf4/g.py`.
- Mode spy:
  - The generator runs as uid 1000 with no capabilities.
  - The gate's own environ and fd/1 refused it (PermissionError).
  - The parent bash's environ was readable, and the generator wrote to that shell's fd/1. The line `PASS   9z  written by the parcel's generator through /proc/571/fd/1` appears in the gate's captured output.
  - The same goes for each ancestor above it.
- Mode linger:
  - A grandchild that calls setsid again holds the generator's stdout pipe. The gate's `communicate()` (check.py line 283) waited until the grandchild let go, about 300 s per call, so 600 s in all. The gate gave no FAIL for this.
  - The grandchild wrote `build/sim/WF4_written_by_a_lingering_process.txt`.
  - It then wrote `GATE F4: PASSED` into the outer shell's fd/1. Because that output was a file, the line landed at offset 0 of the gate's captured output.
- Mode print: the parcel's own printed verdict and PASS lines stayed in gen-slow.log. Rule (b) holds there.
- What the README says:
  - Lines 218-219 present (c) as closing the process.
  - Lines 285-289 state the escaping process only as one that changes files under build/.
  - Neither says the parcel can write into the stream that gates/run reads.
  - test_rule tries only `/proc/<gate>/fd/1`.
- I did not run this under gates/run itself.

**F4. The proposed registry entry cannot be registered as written.**
- claims/GF4R-report.md lines 116-124 give three controls, all `must: fail`.
- gates/run lines 523-525 refuse an entry without both a must-fail and a must-pass control ("needs a control that must fail and one that must pass").
- README line 354 says "There is no passing control in the registry entry". Neither the README nor the report says that gates/run will refuse the entry.
- The entry's pass_lines_sha256 6330a2… matches my own computation.

**F5. 3b's statistics are wrong in the text, and the check is weaker than the README says.**
- The interval figure:
  - README line 85 and authority.json line 79 (steps_why) say that with two instances the sample sd lies "within about 0.03 and 1.96 times the true one at 90 percent".
  - The 90 percent interval is 0.062 to 1.962. The 95 percent interval is 0.031 to 2.241. The text mixes the two.
  - My figures come from a 200,000-draw Monte Carlo (`work/desk_3b.py`, about 2 s on the desktop) and agree with sqrt of the chi-squared(1) quantiles 0.00393 and 3.841.
  - The six-instance figures (0.48 and 1.49) and "one run in twenty" (P = 0.046) are right.
- How often each design fails. In the model, a design's true mean + 3 sd is k times the line and one instance's pp is normal.

  | instances | sd/mean | k = 0.5 | k = 1.0 | k = 1.5 |
  |---|---|---|---|---|
  | 2 | 0.25 | fails 0.1% | fails 33% | fails 81% |
  | 2 | 0.5 | fails 0.9% | fails 33% | fails 67% |
  | 6 | any tried | 0% | 43% | 94 to 99% |

- So a design 50 percent over the line passes 3b in roughly one run in five to one in three. README lines 86-88 ("can fail a design far outside the line") do not say this.
- The two instances of each pair sit at different codes (a and a+2), so spacing that changes with the code is counted in the "mismatch" sd. This is not stated.

**F6. `read_choices` (check.py lines 216-223) checks only that each choice is present.**
These are the results with a wrong value in authority.json:

| choice and value | result |
|---|---|
| `interval_tolerance_share` = NaN (JSON NaN is read) | a missing edge in the walk passes: `main()` prints `GATE F4: PASSED`, rc 0 |
| `interval_tolerance_share` = 1e9 | the same defect passes |
| `turn_bins` = 0 | ZeroDivisionError, caught only by the unexpected-error line |
| `reset_latency_periods_max` = NaN | ValueError |
| `reset_latency_periods_max` = 1e9 | my probe process was killed (rc 137). The run length `reset_run_periods` (line 597) has no bound, so this is most likely memory, but I did not confirm the cause |
| `runt_share_of_period` as a string, or None | TypeError |
| `lanes_tolerance_share_of_spacing` = 1e9 or 4.0 | the late lane passes |
| `mismatch_instances_per_divider` = 1 | fails 3b by name ("fewer than two instances"), which is good |

- None of these ends on a FAIL that names the choice.
- authority.json belongs to the gate, so the parcel cannot reach this within a run. It is still the class of fault the common point 2 asks about.

**F7. My own breaks: 12 of 16 went through the gate's tests** (65 tests, OK each time). Each one is a missing test case:
- WF4-2: spacing_errors takes each output's first edge.
- WF4-3: the reset latency allowed is doubled.
- WF4-4: analyse_runt's shift is four times larger.
- WF4-5, WF4-6, WF4-7: the two-lane comparison (see F2).
- WF4-8: runt_pulses of any shape is taken.
- WF4-9: dividers other than [1, 2, 4] are taken.
- WF4-10: band_ghz of zero or negative is taken.
- WF4-11: `lower` takes infinity.
- WF4-12: draw picks only from the lower half of each bin.
- WF4-16: 3b takes the mean alone.

Caught: WF4-1 (lane_window), WF4-13 (draw never picks the wrap), WF4-14 (1a judges only half the walk), WF4-15 (settling checked only with three edges).

**F8. `read_lines` takes a boolean as a number.**
- `_num` (check.py lines 158-159) is `isinstance(x, (int, float))`, so `True` passes for `nonlinearity_turn_pp` and `phase_spacing_ui_pp_at_each_divider`. It is then read as a line of 1.0.
- I found this by reading. My probe of it did not run (see "Not checked").
- `rotator_bits`, `runt_pulses` and `dividers` do exclude bool.

**F9. Things the gate does not judge and does not say it does not judge.**
- A constant delay of every output. `late_all` (+150 ps on every output) passes every check. Only q0's reset latency is bounded.
- `pass_lines.F4.phase_spacing_ps_pp_at_fastest_rate` is read for shape only. No code judges it, not even `--long`. The report says "Only --long looks at" it. The README never names the key; only authority.json line 43 does.
- Spread-spectrum modulation (row F4's 6.6 MHz repeat). Not in the README; I searched with Python.
- One kit only. deck.py refuses every other kit's transistors; the README never says so.

**F10. The deck allow-list takes devices no real device has.**
- Accepted: `w=1e3`, `w=0 l=0`, `m=1000000`, `m=0`, `ng=100000`, and `as=ad=ps=pd=1e9`.
- Area is not judged, and that is not stated.
- README lines 190-191 and 225 say names are `[a-z_][a-z0-9_]*`, but deck accepts `o1.x` and `o1[3]` (its own message says ". [ ]").
- `sg13_hv_nmos` is refused, but with the wrong message ("parameters on a subcircuit instance").
- Refused as the README says: every dot-card, B and R devices, continuations, `!`, `&&`, NUL, DEL, negative widths, `.5meg`, `nf`, `temp`, `dtemp`.
- The ideal interpolator is refused without `--ideal-standin`.

**F11. The fail_runt control does not show a runt.**
- Its 2b line reports 146 faults that are all edge intervals ("rising edges 854.3 ps apart …"). No runt is printed.
- The control's name says "(runts)", and PLAN row F4 asks that the stub "show the runt the gate looks for".

**F12. Text that is false or stale.**

README:
- Line 72: the 1.62 GHz nonlinearity is "4.360 ps". It is 4.630, which is 0.0075 × 617.28.
- Line 61 and line 321: "1772 s (14:42 …)" and "14:42 to 15:15". 14:42 plus 1772 s is 15:11. claims/GF4.md gives the start as 14:46:15.
- Line 66-67 says the first writer's default, now `--long`, is about 8 hours. Line 26 says `--long` is about 31 hours.
- "plan line 628" appears at README line 336, in check.py line 990 and so in every kept output. PLAN line 628 is section 6's heading; the passing-stub rule is at lines 690-692.
- README line 176 lists the constants left in the code. The three-sigma factor `3.0` (check.py line 744), `len(vals) < 2` (line 1265), the reset_run_periods formula (line 597) and the P/2 skip are not in it.

authority.json:
- reset_why (line 173) still says "within 8 periods" and "2 lane periods". The values are 4 and 1.
- Line 190 gives the run after a release as "latency + 2 lane periods + 1". The code is `latency + 4(up_by + 1) + 1`.
- mismatch_why (line 162) says "10 seeds". mismatch_seeds_long is 30.
- report_why (line 131) and run_time_why (line 123) describe the old default run.
- bus_why (line 96) says a generator over its timeout is "a FAIL of 0a". A probe with a 3 s timeout and a 20 s generator ended on the unexpected-error line (TimeoutExpired). gen-slow.log was not written, because the exception comes before line 293.
- `revised_values` does not list three changes: the verdict frequency ([1.25, 1.62] to 1.25), mismatch_seeds 8 removed, and the mismatch frequency (1.62 to 1.25).
- CHOICES includes `report_linearity_codes` and `verdict_why`, which the code never reads. Every `ch[...]` it reads is in CHOICES.

check.py:
- "the run X did not finish" (lines 1093 and 1349) is also printed for a NaN vector or a raw-file mismatch, where the run did finish.

**F13. `--lower` departs from PLAN, and the README does not say so.** PLAN lines 692-693 give a pass line as a parameter "for F1 only". The revision brief allows it, but the README does not state it as a departure.

## The whole run at the line (point 8)

- Command: from work\a, `check.py --work cells/rotator/gate/stubs/ideal_standin.py --ideal-standin --seed 1`. This matches the README's table.
- When: 16:08:45 to 16:40:26. aibox load 9.9 at the start, 9.4 to 10.0 at the end.
- Result: `15 PASS, 3 FAIL, 4 report in 1894 s`, `GATE F4: NOT PASSED`, exit 1. The turn run took 406 s, the steps 645 s, the lanes 843 s.
- Only 3b fails: 17.858, 31.603 and 27.002 ps against 4, 8 and 16. 4b passes, so the mend holds here.
- Every figure equals the LOWER run on d674f5c and the 8750e3d run, apart from 8750e3d's 4b fault and the times. The writer's inference is confirmed.
- Each instance alone exceeds its line:
  - D=1: 12.450 and 9.116 ps
  - D=2: 24.971 and 20.881 ps
  - D=4: 23.602 and 21.504 ps
- The ideal o outputs read 0.000 under mismatch. So the 3b failure comes from the stub's transistor dividers and lane pick, not from the measurement. A real circuit would need lane paths whose mismatch-driven skew is about a third of today's at D=1.

## Limits table (mine, written before I read the README's list)

| | limit | ending |
|---|---|---|
| L1 | slow corner only | stated at README line 265 |
| L2 | one kit (ihp-sg13g2) | a finding (F9) |
| L3 | the stand-in profile; 0b only asks that sizes change | stated at README lines 102-103 and 282-284 |
| L4 | schematic, ideal source | stated at README lines 261-264 |
| L5 | 1.25 GHz only | stated at README lines 71-73 |
| L6 | 625 MHz reported only in --long | stated at README line 23 |
| L7 | fastest_rate key never judged | a finding (F9) |
| L8 | update rate and step are the parcel's declaration | stated at README lines 56 and 268-269 |
| L9 | 1a only on the walk | stated at README lines 76-77 |
| L10 | 1c on 17 codes | stated at README lines 74-76 |
| L11 | 1b at 17 codes, last two edges | stated at README line 151 and lines 74-78 |
| L12 | 2a only in the walk; jumps not judged | stated at README lines 270-272 |
| L13 | 2b: steps 1 and largest, one boundary, 3 places | stated at README lines 79-81 |
| L14 | a stuck output is not an interval fault | a finding (F1) |
| L15 | 3a at D=2,4 at one code | stated at README lines 82-83 |
| L16 | 3b on two samples | stated at README lines 84-89 (with the error of F5); code mixing a finding (F5) |
| L17 | mismatch only on the parcel's transistors | stated at README lines 340-346 |
| L18 | one release place a run | stated at README line 81 |
| L19 | 4b one-sided | a finding (F2) |
| L20 | rising edges only | stated at README lines 273-274 |
| L21 | constant delay not judged | a finding (F9) |
| L22 | jitter, noise; power only reported | stated at README lines 273 and 280 |
| L23 | spread spectrum | a finding (F9) |
| L24 | ideal stand-in | stated at README lines 334-354 |
| L25 | --lower against PLAN lines 692-693 | a finding (F13) |
| L26 | no must-pass control | stated at README line 354 (that it cannot register: a finding, F4) |
| L27 | --seed visible in /proc cmdline (seen in the spy probe; the registry command has no --seed) | stated at README lines 282-284 only in general: a finding (low) |
| L28 | a setsid process outlives the session | stated at README lines 285-289 |
| L29 | build/ writable during the run | stated at README lines 236 and 287-288 |
| L30 | gate as root defeats non-dumpable | does not hold (uid 1000, no capabilities); dropped |
| L31 | choices checked for presence only | a finding (F6) |
| L32 | turn_bins must divide 256 | a finding (F6; not run) |

## The common points

1. **A figure that is not finite.** 11 probes ran. NaN in four judged shares behaves as F6 describes. Judged NaN figures fail by name (3a "not a finite number (nan)" in the stuck_turn_o3 probe; --long's 3b "nan"). NaN in a choice: 2 of 5 let a defect through.
2. **Where the verdict's values live.** 5 values typed in the code are not in gate_choices (F12). 2 CHOICES entries are unread.
3. **Lines read whole.** By reading: 9 keys. True is accepted at 2 keys (F8). 3 shape rules are untested (WF4-8, WF4-9, WF4-10).
4. **Kept runs.** All 3 match their kept runs under steady():
   - fail_voice: 11 lines, rc 1, 0 s.
   - fail_late_divider: 23 lines, rc 1, 236 s.
   - fail_runt: 23 lines, rc 1, 603 s. aibox load was 7 to 9.
   - fail_voice fails 0a for its `.meas`, and fail_late_divider fails 4a only; each fails for its reason. fail_runt fails 2b on intervals, not on a runt (F11).
5. **Children.** The generator runs as `python3 -I -B`, both in the spy probe and in the timeout traceback. No `__pycache__` was found after the probes or the breaks. build/sim and build/gate-f4 are left under build/, as the README says.
6. **Can the tests fail?** 65 tests, twice, the same names, OK. The writer's harness caught 27 of 27, as the report says. Mine caught 4 of 16 (F7).
7. **An unexpected error.** 6 kinds were seen (KeyError, ZeroDivisionError, ValueError, TypeError ×2, TimeoutExpired). Each ended on the escaped FAIL line and `GATE F4: NOT PASSED`. The TimeoutExpired one contradicts bus_why (F12).
8. **Is the text true?** 15 items are false or stale (F12, F5). Checked and right:
   - 2063 = 427 + 677 + 959, and 1823.
   - Planned lengths 55, 41 and 16.6 periods.
   - Lines of 4, 8, 16 and 6 ps; 3.086, 6.173, 12.346 ps.
   - The six-instance range and "one in twenty".

## My eleven points

1. **What can print PASSED** (21 option forms run).
   - Only the whole verdict prints PASSED. `--only ''` and `--lower ''` are the whole verdict.
   - `--only` gives exit 2 or NOT PASSED. `--lower` gives LOWER with no verdict. `--lower` with `--only` gives no verdict. `--long --only 1` gives no verdict.
   - The ideal interpolator is refused without the flag.
   - `--long` on my stand-in simulator stopped on KeyError: 0. That is most likely my fake not modelling long plans. Not concluded.
2. **The drawn questions.** `draw` (check.py lines 549-565) draws what the README says. The seed is drawn by SystemRandom (line 984).
   - From inside, the generator could read the gate's cmdline (the seed, when `--seed` is given) and the parent's environ.
   - It could not read the gate's environ or fd.
   - build/gate-f4 holds only profiles and the generator's own folders.
   - The two calls get the same information.
   - My draw-statistics probe did not run (killed).
3. **Measures at unusual inputs.** 22 defects were run:
   - seen: 13
   - unseen and stated: 2 (an undrawn code; the wrap when it is not drawn)
   - findings: 7 (F1, F2, constant delay)
4. **Two-lane comparison.** 7 cases. The third case is found (F2).
5. **3b.** The figures were remade from the run lines. Each instance exceeds its line on its own. The probabilities are in F5.
6. **Lines and choices.** 19 choices were planned, 6 ran (39 values), F6. read_lines probes not run, F8 by reading.
7. **The parcel's voice and rules (a)(b)(c).**
   - 46 deck cards tried (F10).
   - 4 generator modes run. (b) holds. (a): 5 kit files hashed, and they matched; the files the .lib files include are not hashed (read, not tried). (c) is bypassed by the parent (F3).
8. **The whole run:** above.
9. **The three kept runs** match.
10. **Tests and harness:** 65 tests twice; 27 of 27; mine 4 of 16.
11. **Text:** F12 and F13.

## Table 1: functions probed, and inputs tried

| function | inputs tried |
|---|---|
| verdict_run (via fakesim/MySim) | clean; stuck after update (all, first segment, one output); o3 stuck in the turn, and stuck at the turn's end; one pulse removed in the walk; o1 and o2 swapped; an extra pulse on q only; all outputs +150 ps; lane b extra (D1, D2); lane a extra (D1); lane b missing (D2); lane a a period late (latency 0, 2); lane b late; the wrap 5 ps early (seeds 1-4); one code 10 ps late, drawn and not drawn |
| read_choices via verdict_run | runt_share: NaN, 0, -1, 0.25, 1e9, "0.25", None, True. interval_tol: NaN, 1e9, -1, 0, "0.02", None. settled: NaN, 1e9, 0, -1. lanes_tol: NaN, 1e9, 4, 0. reset_order_tol: NaN, 1e9, 4, 0. reset_latency: NaN, 1e9 (killed). Through main() with authority.json edited: runt NaN and 0; interval NaN; lanes 1e9; instances 1; turn_bins 0 |
| main() options | default, no seed, --seed -5 / x, --only all / subset / '' / ' ' / 3b, --lower 0.1 / '' / with --only, --jobs 0 / 3, --profile slower, no --ideal-standin, --work missing / check.py, --bogus, --long, --long --only 1, --long with a bow |
| generate() | sleeps past the timeout; spy; print; linger |
| deck.accept_netlist | 46 cards (F10) |
| draw, lower, measure edges, read_lines, 3b MC in the image | written, not run (killed); 3b statistics done on the desktop instead |

## Table 2: tests read case by case, beside the code's rule

| test | its cases | the code's rule | missing |
|---|---|---|---|
| test_each_key_of_the_wrong_shape_is_named | one wrong shape per key | 9 keys, each with a shape rule, plus rotator_bits == 8 and dividers == [1, 2, 4] | runt_pulses; bool, 0, negative and inf for the numeric keys; dividers ≠ [1,2,4]; rotator_bits ≠ 8; band_ghz order and sign |
| Lower specs | looser and tighter values of spacing; an unknown key | 2 keys, looser only, finite | inf; negative; nonlinearity at equal or tighter; garbage after `=` |
| test_declaration | missing and extra keys | bounds 1..8, 1..32, 0..4, load | no case at or past any bound |
| Reset tests and 4b defect | lane b a period late; lanes apart less than the tolerance; partner past the end | the comparison should work both ways | lane a late; an extra or missing edge on either lane (F2) |
| Defects (test_verdict) | one per check: bow, step back, wander, runt in the walk, runt in the steps, output off its place, lane clock off its place, large mismatch, divider late, lane late | 2a and 2b fault kinds | a stuck output; a missing edge in the steps |
| draw | none | bins, boundary, places, seed | everything (WF4-12) |
| three_sigma | [1, 2, 3] | factor 3, ddof 1, n ≥ 2 | n = 2 (the figure actually used); the mean-alone break went through (WF4-16) |
| RuleC | /proc/<gate>/fd/1 | the output stream | an ancestor's fd |

## What I did not check, and what I ran versus only read

**Not checked:**
- My probes of read_lines, lower, draw statistics, the measures at edge inputs, and the image-side 3b statistics. The process was killed (rc 137) at the `reset_latency_periods_max` = 1e9 case, most likely on memory.
- `--long` on real ngspice.
- The F3 bypass under gates/run itself.
- Whether the files that the kit .lib files include can be changed. I only saw that the model folder is read-only.
- PLAN beyond the lines cited.

**Ran on aibox:** the whole run at the line, all probes listed in Table 1, the tests twice, both break harnesses, and the three controls.
- 16:41 to 17:13, booking B1142, released 17:14:47.
- aibox load 9.18 at the start and 7.01 at the end.

**Ran on the desktop:** the control comparison and a 2 s Monte Carlo.

**Read only:** F8, the CHOICES audit, and the text checks.

tree\ was not changed. Everything I produced is under `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WF4\work\`, and the run outputs are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WF4\work\b\build\wf4\`.
