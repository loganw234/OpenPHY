# GF2 ledger: the gate for parcel F2 (the sampler)

## 2026-12-09 22:17:30 -0700 | Start: briefs read, worktree checked, aibox as pinned

Read whole: brief-GF2.md, brief-gates-common.md, brief-gates-cells.md, brief-machines.md; PLAN section 3.2 (D4)
and section 6 (P0, first wave, F2's row); spec/targets.json pass_lines.F2 and stand_ins; spec/budget.py's
sampler allotments; FINDINGS 5 and 27; model/gate/ whole; gates/run and gates/parcels.json; sim/spice.py,
sim/kits.py, sim/smoke.py, sim/phases.py; spec/profile.py and its schema; lead.md to its last entry (22:15:48,
"the thing under test must not be able to speak in the gate's voice"), which this gate takes up.

Worktree gate-F2 is at b95e4db as the lead's correction says.

First things noticed: sim/phases.py refuses 1.5 GHz (its frequencies are 0.625, 1.25, 1.62 GHz), so the gate's
clock at 1.5 GHz cannot come from it; the gate will write its own clock with the source's edge (a tenth of the
period, read from stand_ins.ideal_phase_source) and say so. sim/spice.py's measurement parser keeps the last of
two lines with one name; the gate will parse the log itself and refuse a repeated name.

Measured: `OPENPHY_ENV_HOST=aibox python -I env/run --check` ends "ENVIRONMENT: as pinned", 15.2 s.
Believed: nothing yet.
For: the gate's design.

## 2026-12-09 22:30:27 -0700 | The error-ratio arithmetic fixed; first exploratory StrongARM: a slow latch

The arithmetic that turns a time constant into an error ratio, fixed now and written into authority.json
before any gate run (two exploratory runs came first, below; the choice is not tuned to them, and it is the
pessimistic one):
- t_d = 333.3 ps after the clock's rising edge crosses half the supply (pass_lines.F2.resolve_within_ps).
- An error is a decision whose two outputs are not both at valid levels (above 0.9 and below 0.1 of the
  supply, at the subcircuit's pins, with the stated load) at t_d.
- Small inputs: t(d) = a - tau ln(d / 1 V), d the input above the balance point; tau and a fitted by the gate.
- The input's distribution: its density near the balance point is no higher than uniform over plus and minus
  A, A = half the smallest input (25 mV). Then ER = d_min / A with d_min = exp((a - t_d)/tau) V. Equivalent
  form: the margin t_d - t(A) must be at least tau ln(1/(ER A/A)) = 29.93 tau at ER = 1e-13.
- Why uniform over A: the only input size the lines give; and for an edge sampler, which sees a zero
  crossing at every transition, a rough density at zero (transition density 0.5, slope 50 mV per half UI at
  6 Gb/s, 1.67 ps rms of edge jitter) is about ten times higher still, so it is not the worst case; that
  factor is printed as a report.

Measured (exploration, xgf2/, not kept): a StrongARM (input 4/0.13, tail 4, latch n 2 and p 2, reset 1) with
an SR latch of NANDs, each output loaded by four sg13g2_inv_1, at ss 1.08 V 125 C, CM 0.75 V: 25 mV after a
full-swing opposite decision resolves (both outputs at 0.9/0.1) 2.49 to 2.59 ns after the edge on a
stretched clock; at the 1.5 GHz clock it would not resolve. The latch nodes sit at 0.5 to 0.6 V for 150 ps
and grow about 2x per 50 ps: tau near 70 ps. One instance, 2 cycles: 9 s on aibox; 7 instances 54 s; a
first desktop run took over 8 minutes with the desktop loaded by other agents' containers and was stopped
(its container, mine, killed by me: docker kill b9103bbde0a8, mounted on gate-F2 only).
Believed: at 1.08 V and 125 C the cross-coupled pair regenerates around mid-rail with little overdrive, so
tau may stay in the tens of ps whatever the sizes; then 29.93 tau will not fit in 333 ps and the
metastability line cannot be met under this arithmetic. To be tested by sizing.
For: check 2 and the passing stub.

## 2026-12-09 22:55:05 -0700 | The regeneration floor at the slow corner: tau near 50 ps; the metastability line is out of reach

The lead's 22:46 instruction received: anything over a minute in the image goes to aibox. Every run of mine
since 22:20 has been on aibox (OPENPHY_ENV_HOST=aibox, OMP_NUM_THREADS=1, at most 3 simulator processes);
the one desktop run (22:18) was stopped and its container killed, as recorded at 22:30.

Measured (aibox, exploration scripts xgf2/, not to be committed):
- A bare cross-coupled inverter pair (L 0.13, n/p widths 1/2, 2/4, 1/3 um, a 2 um equalising switch),
  released from equalisation, the differential's growth over 50 ps steps: tau 56 to 58, 49 to 54 and 59 to 64
  ps at ss 1.08 V 125 C; 30.3, 26.7 to 27.1 and 31.2 to 31.7 ps at tt 1.2 V 25 C (xgf2/floor.py).
- StrongARM variants (reset sizes, latch sizes, input pair 4 to 6 um, CM 0.75 and 0.85 V), with buffered
  output latches driving four reference inverters each: 25 mV after a full-swing opposite decision resolves
  at 446 to 504 ps (both outputs to 0.9/0.1); the slope of resolve time against ln(input) gives 60 to 82 ps.
  Two first designs repeated the previous decision (reset too weak in 333 ps; state-dependent load of a NAND
  latch on the latch nodes): fixed by stronger reset and inverters between the latch nodes and the output latch.
- A run's cost on aibox varies from 2 s to 45 s for the same one-instance deck, with other agents' load.
Believed: the error-ratio line asks for tau ln(1e13) = 29.93 tau inside 333.3 ps less the time to resolve the
smallest input, so tau under about 8 ps; this kit's slow corner gives about 50 ps for a bare latch. No sizing
reaches it, and no input distribution short of one about e^(-(30-4)) times less dense near zero would change
that. The resolve line (25 mV in 333.3 ps to 0.9/0.1 into four inverters) is also not yet met: best 446 ps.
Next: the best stub I can make in reasonable time; then the gate's pass branch against lower lines stated
as lower, as brief-gates-cells.md says.
For: the lead (a line that cannot be met at the slow corner), check 2, the passing stub.

## 2026-12-09 23:15:38 -0700 | Gate drafted; first runs of the passing stub; the lead's two rules taken in

The gate is drafted in the worktree: cells/sampler/gate/{check.py, netlist.py, bench.py, authority.json,
profile_standin_sg13g2.json, stubs/{pass,fail_half_gain,fail_small_pair,fail_speaks}/generate.py,
tests/test_gate_f2.py, tests/break_gate.py}. No subagent has been spawned.

The lead's 22:15 rule (the thing under test must not speak in the gate's voice): netlist.py takes subcircuits
only, X lines to four named kit transistor models or to subcircuits in the file, and C lines; every other card
and device letter is refused by name; parameters are name=number only; the global ground is refused. The
generator runs as its own process; its stdout is kept and never parsed; only sampler.spice and sampler.json
are read, and a third file in its output directory is refused. Every measurement is named g_..., parsed by
the gate's own parser, which refuses a name twice, a name not asked for, a missing one, and a g_ line in any
other form. fail_speaks is the must-fail stub for it.
The lead's 23:05 rule: every deck ends with the gate's own .control (set num_threads=1, run). My runs from 22:20
to 23:13 did not have it, so each ngspice took several threads on aibox (up to 3 processes at once): I loaded
aibox more than the three-thread rule allows for about 50 minutes. Not repeated from now.
Booked aibox B0962 (shared) 23:15 to 02:15 for the stub runs.

Measured (aibox, the passing stub, stand-in profile, before num_threads=1):
- 0a-0d pass (27 transistors; 25 of 27 change size on the slower profile).
- Check 1: slowest 25 mV decision after a full-swing opposite one, both outputs past 0.9/0.1, 421.0 ps at
  CM 0.70 V and 408.9 ps at 0.80 V; line 333.3 ps: FAIL.
- Power 181.1 and 186.8 uW at 1.5 GHz. Kickback: 0.78 mV differential, 6.63 mV common mode through 50 ohm;
  8.28 and 97.80 mV through 1 kohm.
- Balance point after a full-swing opposite decision +/-0.972 mV (memory 1.94 mV).
- Ladder 3.2 to 0.2 mV: 518.6 to 679.6 ps; fit tau 54.38 ps, a 205.6 ps, rms residual 0.07 ps.
- ER: at 333.3 ps the fit's d_min is 96 mV, so ER = 1 (capped); at a stated lower 450 ps, 0.446.
- 5a (at the lower 450 ps): 4.106 mV fails check 1's pattern (8 of 16 cycles); on the stretched clock it
  resolves at 504.8 ps, the fit says 504.4 ps.
- Check 4: a 10 mV sine at 3 GHz moves the balance by 9.826 mV, 0.983 of DC (-0.15 dB); a rectangle of 34.3 ps.
- Quick tests: 23, OK; break_gate.py: 7 of 7 breaks caught.
Believed: the passing stub cannot pass the resolve or the error-ratio line at the slow corner; the pass branch
will be shown against stated lower lines (resolve 450 ps, error ratio 0.5), as brief-gates-cells.md says.
For: the lead; the report.

## 2026-12-09 23:18:18 -0700 | num_threads: the control block must not hold 'run'; one stale run stopped

Measured (aibox, xgf2/thr.py, one deck three ways): no .control: wall 4.2 s, CPU 24.5 s (5.8 threads busy);
.control with set num_threads=1 only: 1.2 s wall, 1.2 s CPU; with set num_threads=1 and run: 1.9 s, 1.8 s, and
every measurement printed twice. sim/spice.py runs ngspice with -b, which runs the analysis itself; a 'run' in
.control runs it a second time. The gate's parser refused the doubled names (fail_small_pair's first run:
"the log gives the measurement g_v0_0_p twice"), as it should. The gate now appends ".control / set
num_threads=1 / .endc" with no run. For the lead: the 23:05 rule as written ("before run") doubles every
measurement under sim/spice.py; a parser that keeps the last of two lines (sim/spice.py's) would not notice.
Stopped my own run (local PIDs 3280 and its ssh 11340: pass stub, check 3) started with the 'run' line; it
could only have ended in that refusal. I cannot see from here whether its container on aibox ended with the ssh.
Kit check: sg13g2_inv_1 in the image's sg13g2_stdcell.spice is n 0.74/0.13 um, p 1.12/0.13 um, as the gate's
reference load writes it.
fail_small_pair at 0.08 of the pair's width (with lower lines 450 ps, 0.5): it fails checks 1 and 2 too
(never valid at 450 ps; tau 28.03 ps, a 1079 ps), so it is not an offset-only failure. Trying 0.25.
Believed: lower lines of 500 ps and 0.5 leave the passing stub room (by its fit, ER 0.18 at 500 ps).
For: the lead.

## 2026-12-09 23:21:44 -0700 | Offset, half gain, small pair; lower lines for the stubs set at 500 ps and 0.3

Measured (aibox, stand-in profile, one thread per ngspice):
- Passing stub, check 3: 40 instances, mean -1.18 mV, sigma 7.52 mV, upper bound 9.26 mV, figure 28.97 mV
  (line 45): PASS; 100 s with 2 simulators.
- Half-gain stub: check 1 at 451.9 / 459.0 ps; tau 88.91 ps, a 105.5 ps; ER at 500 ps 0.473. Power 172.8 /
  178.8 uW. (Passing stub, by its fit: ER at 500 ps 0.18.)
- Small pair at 0.25 of the width: check 1 never valid in 8 of 16 cycles at 500 ps; tau 70.87 ps, a 310.6 ps.
  At 0.2 with the tail doubled or tripled: tau 75.9 / 75.5 ps, a 338.7 / 336.1 ps, check 1 still fails. (Run
  from throwaway stubs in xgf2/, removed.)
Believed: in this StrongARM the input pair is in series with the latch's n pair, so a pair small enough to fail
the offset line (about 0.28 of the width or less, from sigma 7.52 with about 6 of it the pair's) also slows
regeneration; I found no offset-only small-pair stub. fail_small_pair stays at 0.25 and fails 1, 2 and 3; the
report says so.
Chosen for the stubs' controls, stated as lower in authority.json stub_lower_lines and on every LOWER line:
resolve 500 ps, error ratio 0.3 (between the passing stub's 0.18 and the half-gain stub's 0.47). The stretched
clock holds four half-periods (period 1666.7 ps); authority.json's text said 1333.3 ps period and is corrected.
For: the lead; the report.

## 2026-12-09 23:29:22 -0700 | Report (final): gate F2 drafted, committed 35e7c18 on gate-F2

The report below is word for word my final message to the lead.

1. Blocking questions: (a) the passing stub cannot meet resolve 333.3 ps (420.2 ps) or ER 1e-13 (tau 54.38 ps gives ER 1) at the slow corner; 29.93 tau must fit between the smallest input's resolve time and 333.3 ps, so tau < 11.1 ps even for an instant resolve. Lines not moved; stubs run against stated lower lines 500 ps / 0.3 (authority.json stub_lower_lines). The lead decides. (b) The 23:05 rule's "before run" doubles every measurement under sim/spice.py (ngspice -b): measured on aibox. The gate uses ".control / set num_threads=1 / .endc" without run. (c) No offset-only small-pair stub exists in this circuit: at 0.25 width it fails 3 (49.73 mV) and also 1, 2, 4 (tau 54 to 71 ps); wider tail did not help (75.9 / 75.5 ps). (d) Test discovery needs -t cells/sampler/gate, not -t .
2. Interface: python3 -I cells/sampler/generate.py --profile PATH --out DIR [--mismatch], 120 s, own process, stdout unread; exactly sampler.spice + sampler.json; subcircuits only, last is sampler(inp inn clk outp outn vdd vss); X to sg13_lv/hv_nmos/pmos or earlier subckts, C lines, name=number params; all else refused by name; --mismatch same circuit, mm_ok=1 everywhere; declaration keys subckt, pins, supply core_v, input_common_mode_v, clock, output_polarity (+note); rising-edge decision held to next; load 4 x sg13g2_inv_1; sizes change when gate delays double.
3. Checks: 0a-0d allow-list/mismatch/declaration/profile; 1 resolve 16 cycles at both CM ends, both outputs past 0.9/0.1 by 333.3 ps; 2 balance + ladder fit, ER = exp((a-t_d)/tau)/25 mV vs 1e-13; 3 40 instances ss_mismatch, |mean|+3x1.232 s inside 45 mV; 4 3 GHz sine response >= 0.7071; 5a below-smallest control and lateness vs fit within tau/4; 6 power, kickback, noise not run. Arithmetic in authority.json.
4. Kept runs (aibox, controls/): pass PASSED vs LOWER lines, 112 s (check 1 420.2/408.5 ps, tau 54.38 ps, ER 0.178, offset 28.97 mV, 3 GHz 0.983, power 181.5/187.2 uW); fail_half_gain NOT PASSED 111 s (check 2: tau 88.91 ps, ER 0.473; check 1 451.9/459.0 ps passes; offset 33.83 mV); fail_small_pair NOT PASSED 94 s (3: 49.73 mV; also 1, 2 (ER 1), 4 (0.699)); fail_speaks NOT PASSED 0 s (.meas refused at 0a). Before num_threads: 421.0/408.9 ps, 181.1/186.8 uW; after it, runs repeat exactly.
5. Tests: 23 OK; break_gate.py 7 of 7 caught (one-sided check 1, offset line x1.2, check 3 skipped, coverage guard removed, .meas allowed, duplicate measure kept, ER over 50 mV).
6. No new pass lines. Stand-in profile cells/sampler/gate/profile_standin_sg13g2.json (Liberty delays 96.7/61.4 ps). sg13g2_inv_1 verified in the image.
7. Not checked: noise, other corners, layout, supply noise, CM-end offset/bandwidth, memory beyond one cycle, shared-input kickback; a generator rewriting tree files for a later run. Not done: offset-only stub, profile min W/L check, second kit. Wrong in brief/plan: unreachable lines, "before run", -t ., sim/phases.py refuses 1.5 GHz, sim/spice.py keeps the last duplicate measure. My lapse: runs 22:20-23:13 without num_threads loaded aibox; stale run PID 3280 killed, remote end unseen. B0962 booked and released. No subagent.
8. Registry entry: id F2, directories [cells/sampler/], gate cells/sampler/gate, gate_sha256 b3e2a3326b1a2e200a71313988f523f5df5dc6b62ed7cfafe701a8d692dea9f7, pass_lines_sha256 84a6455b1bb0e8fa1a9b219480099d3072b0da4d2ffea3ad45ec45943019b86e, work cells/sampler/generate.py, in_image true, command [check.py --profile profiles/ihp-sg13g2.json], four controls with --work stubs/X --profile the stand-in --lower-resolve-ps 500 --lower-error-ratio 0.3, kept controls/X.txt, verdicts GATE F2: PASSED / NOT PASSED. Commit 35e7c18 on gate-F2.

Measured: everything in items 4 and 5, printed by the commands named there, at commit 35e7c18.
Believed: the two lines are out of reach for a StrongARM in this kit at ss/1.08 V/125 C.
For: the lead.

## 2026-12-09 23:45:51 -0700 | Second round: E and F done (commit 2084808); A to C under way

E: --lower-resolve-ps/--lower-error-ratio removed; --stub-lines reads authority.json stub_lower_lines (refused
unless both lower than the pass lines) and every line of checks 1, 2 and 5 carries "[STUB LINE: ... LOWER than
the pass lines ...]". No kept runs made; controls/ holds the 35e7c18 runs, now stale, as the README says.
F: netlist.py refuses leading blanks, ';' '$' '//' outside whole-line comments (continuations included), a
continuation not directly after its line, backslashes, non-ASCII, '.ends x y', node names outside [A-Za-z0-9_].
check_0 now hands the decks nl.write_netlist(subs), the netlist rebuilt from the parse, not the parcel's text.
Measured: 34 quick tests OK; break_gate.py 11 of 11 caught (desktop, plain Python, no image).
A to C: xgf2/chain.py (exploration, not committed). Chain stages are further copies of the passing stub on
alternate clock phases. Booked aibox B0964 (shared, 23:39 to 03:39). First smoke (aibox): +25 mV after -400 mV,
stage 1 loaded by stage 2's input pair as well as 4 inverters: 0.9/0.1 at 440.0 ps, differential 0.1 V at
360.5 ps (1.5 GHz); tolerance set t3 (reltol 1e-6, vntol 1e-12, abstol 1e-18) makes ngspice fail outright.
Believed: rewriting the netlist closes the reader/simulator gap for what reaches ngspice; the parameter names
on a transistor are still not checked against the model (README says so).
For: the lead.

## 2026-12-10 00:09:01 -0700 | A, first half: balance floor, and chains of sampler copies

Measured (aibox, xgf2/chain.py, passing stub, ss 1.08 V 125 C, CM 0.75 V, .tran tmax 1 ps):
Balance point after -400 mV, by bisection on the sign 3 ns after the test edge (clock held high):
  1.5 GHz: t1 (reltol 1e-3, vntol 1e-6, abstol 1e-12) 1.00951567 mV; t2 (1e-5, 1e-9, 1e-15, chgtol 1e-18)
  1.00960074 mV; t2b (1e-6, 1e-10, 1e-15) 1.00966212 mV. 1.25 GHz, t2: 0.17542865 mV.
  t3 (1e-6, 1e-12, 1e-18, chgtol 1e-20): ngspice fails outright.
  So the balance point moves by 85 nV (t1 to t2) and 61 nV (t2 to t2b): the honest floor on an input is about
  1e-7 V, an error ratio of about 4e-6 over +/-25 mV. Nothing below that is measured; 1e-13 (d = 2.5e-15 V) can
  only be reached by arithmetic from a fitted tau.
Chain of copies of the stub on alternate phases, smallest d above the balance point giving stage N full-rail and
right N half periods after the test edge (bisection on ln d to 0.5 percent; t2):
  1.5 GHz: N=1 276.7 mV, N=2 181.7 mV, N=3 71.7 mV (t1: 71.7 mV, the same), N=4 30.2 mV.
  1.25 GHz: N=1 33.0 mV, N=2 4.37 mV, N=3 2.29 mV, N=4 pending.
  At the boundary, 1.5 GHz N=2: stage 1's differential at stage 2's edge is 0.888 V. At 1.25 GHz N=2 it is
  -0.730 V (stage 1 has not yet flipped at the edge; stage 2 still decides right, so it takes its input after
  its edge).
Believed: copies of this sampler barely help as retiming stages at 1.5 GHz (about 2.4 times per stage, an
effective time constant of 380 ps per stage): each copy's own delay for a full-swing input is about a half
period, so no time is left to regenerate. Trying the kit's flip-flop (sg13g2_dfrbpq_1) as stages 2..4 now.
For: the lead.

## 2026-12-10 00:16:00 -0700 | A, second half: the chains saturate; why; the kit flip-flop cannot retime in half a period

Measured (aibox, xgf2/chain.py, ss 1.08 V 125 C, t2 tolerances, tmax 1 ps):
- Copies at 1.25 GHz, N=4: 2.224 mV (N=3 2.293 mV): no further gain.
- Stage 1 alone, right and full-rail 5 ps before its own next edge ("final", the most any later stage could be
  given): 1.5 GHz 6.657 mV (its differential crosses zero 422.0 ps after the edge); 1.25 GHz 1.921 mV (495.2 ps).
- Boundary probes, copies, N=2: 1.5 GHz, d 181.66 mV passes and 180.85 mV fails with stage 2's outp at the
  deadline 0.97206 against 0.97198 V (line 0.972 V): stage 2's own delay for a full-swing input (0.888 V at its
  edge; crosses 0.8 vdd differential at 646.4 ps, deadline 666.7) is what decides, not regeneration. 1.25 GHz:
  stage 1 crosses zero 450.2 ps after the test edge, 50.2 ps after stage 2's edge, and stage 2 still decides
  right (d 4.369 mV passes, 4.350 mV fails).
- +25 mV after -400 mV, stage 1 loaded by stage 2 and 4 inverters: 1.5 GHz differential 0 at 355.1 ps, 0.888 V at
  423.8 ps, 0.9/0.1 at 440.0 ps; 1.25 GHz 357.0, 408.6, 454.4 ps.
- Kit flip-flop sg13g2_dfrbpq_1 as stages 2-4 on alternate phases: fails even at 400 mV, both rates. Its
  clock-to-output (0.5 GHz clock, 200 ps edges) is 323 ps to the middle and 448 ps to 0.9 vdd at ss 1.08 V 125 C;
  222 and 306 ps at tt 1.2 V 25 C.
- Duty 0.7 balance search: the -3..+5 mV bracket did not hold (assertion); not pursued that way.
Believed: the error ratio of this sampler does not improve with later stages past the "final" figure, because
the StrongARM is reset at the clock's falling edge: a decision not taken by then is lost, and the output latch
keeps the previous bit, which the next stage samples firmly. A late decision becomes a wrong bit, not a
metastable one passed on. So for this kind of sampler the time that counts is the StrongARM's evaluation phase,
whatever follows it.
For: the lead.

## 2026-12-10 00:53:42 -0700 | C, first three conditions; the 00:52 loss; the rule (a)(b)(c) drafted, not committed

The C run (xgf2/jobs_c.txt) lost its local env/run at about 00:52 (the lead: another agent stopped every env/run by
pattern; the lead stopped the orphan containers on aibox). Its results up to then had come back. Restarted once
for what was lost (xgf2/jobs_c2.txt: 27 C, typical, duty 0.7), container created 00:52:24, left alive by the lead.
Measured (aibox, xgf2/chain.py, t2, CM 0.75 V; resolve = +25 mV after -400 mV, stage 1 loaded by a copy and 4
inverters; final = stage 1 right and full-rail 5 ps before its next edge; d above each condition's balance point):
  condition      | tau ps (a ps, rms) | 1.5 GHz: zero / 0.9-0.1 / final d | 1.25 GHz: zero / 0.9-0.1 / final d
  ss 1.08 V 125 C| 55.21 (201.3, 0.19)| 355.1 / 440.0 / 6.657 mV          | 357.0 / 454.4 / 1.921 mV
  ss 1.20 V 125 C| 38.27 (188.2, 0.16)| 287.2 / 346.6 / 0.944 mV          | 289.2 / 345.9 / 0.162 mV
  ss 1.08 V  85 C| 63.36 (177.1, 0.20)| 362.6 / 446.6 / 8.727 mV          | 364.4 / 458.1 / 2.926 mV
  Ladder 3.2 to 0.05 mV, stage 1 alone, clock held high. Balance points (t2): 1.20 V 125 C 0.14891 / 0.02817 mV;
  1.08 V 85 C 0.80500 / 0.13244 mV (1.5 / 1.25 GHz).
  Duty 0.6 at 1.5 GHz: final input 6.355 mV above 1.000 mV (7.355 mV absolute, against 7.667 at duty 0.5).
Believed: supply sets the time (1.08 to 1.20 V: tau 55 to 38 ps, final d 7 times smaller); temperature goes the
other way at 1.08 V (85 C slower than 125 C), so the slow corner's 125 C is not the worst temperature at 1.08 V.
The rule (a)(b)(c): drafted in check.py, netlist.py and tests (39 tests OK on the desktop, one skipped there;
break_gate.py 13 of 13 caught, the Linux-only one not run on the desktop). Not yet run in the image; not committed.
For: the lead.

## 2026-12-10 01:09:22 -0700 | Second-round report (A to F, and the rule): the same text as my message to the lead

Blocking question. Your reading assumes an undecided decision goes on regenerating in the latches after the sampler. It does not do so in this sampler, and I measured why. The StrongARM is reset at the clock's falling edge. A decision not taken by then is lost, and the output latch keeps the previous bit. The next stage then samples that bit firmly: a late decision becomes a wrong bit, not a metastable one handed on. Later stages cannot do better than "final": stage 1 right and full-rail just before its own next edge. Copies at 1.25 GHz stop improving at N=3 to N=4 (2.29, 2.22 mV), against a final of 1.92 mV. The kit flip-flop cannot be used as a half-period stage at either rate. Its clock-to-output at ss 1.08 V 125 C is 323 ps to the middle and 448 ps to 0.9 vdd. Under the plan's arithmetic (input uniform over +/-25 mV), 1e-13 is out of reach at every condition measured, typical included (5.6e-3 at 1.5 GHz). The simulator cannot show anything below about 1e-7 V (ER about 4e-6): the balance point moves 85 nV and 61 nV between tolerance settings. Second: at 1.08 V the circuit is slower cold than hot (temperature inversion), so 125 C is not this circuit's worst temperature. 27 C is worse; -40 C was not run.

Table A. ss 1.08 V 125 C, CM 0.75 V. The input follows a -400 mV decision; d is above the balance point; stages are copies of the passing stub on alternate phases. Pass means stage N is full-rail (0.9/0.1) and right N half periods after the edge. ER = d/25 mV, capped at 1. Tau per stage is (T/2)/ln(d(N-1)/d(N)). Tolerances: reltol 1e-5, vntol 1e-9, abstol 1e-15, chgtol 1e-18, tmax 1 ps.
  1.5 GHz:  N=1 276.7 mV ER 1 | N=2 181.7 mV ER 1, 793 ps | N=3 71.7 mV ER 1, 358 ps | N=4 30.2 mV ER 1, 385 ps | final 6.66 mV ER 0.27
  1.25 GHz: N=1 33.0 mV ER 1 | N=2 4.37 mV ER 0.175, 198 ps | N=3 2.29 mV ER 0.092, 619 ps | N=4 2.22 mV ER 0.089, about 13 ns | final 1.92 mV ER 0.077
  Why the ratio stops improving at 1.25 GHz: the reset and hold described above. At 1.5 GHz the copies are just too slow: a copy needs 0.888 V differential at its edge, and its own delay to 0.9/0.1 fills the half period. At the boundary it is the output's last few mV (0.97206 against 0.97198 V, line 0.972 V) that decide, not regeneration.
Table B. The smallest input, +25 mV after -400 mV (stage 1 loaded by a copy and 4 inverters). Times are from the edge, in ps:
  1.5 GHz: differential 0 at 355.1, 0.888 V at 423.8, 0.9/0.1 at 440.0. What the next copy needs, measured at the N=2 boundary: 0.888 V at its edge (333.3). That is missed by 90.5 ps.
  1.25 GHz: differential 0 at 357.0, 0.888 V at 408.6, 0.9/0.1 at 454.4. The next copy needs nothing at its own edge: stage 1 must cross zero by 50.2 ps after it (450.2 ps). That is met with 93.2 ps to spare.
Table C. One factor at a time from ss 1.08 V 125 C. Tau is fitted from a ladder of 3.2 to 0.05 mV; columns at each rate are differential 0 / 0.9-0.1 times (ps) and the final d.
  ss 1.08 V 125 C: tau 55.21 ps | 1.5 GHz: 355.1 / 440.0, final 6.657 mV | 1.25 GHz: 357.0 / 454.4, final 1.921 mV
  ss 1.20 V 125 C: tau 38.27 ps | 1.5 GHz: 287.2 / 346.6, final 0.944 mV | 1.25 GHz: 289.2 / 345.9, final 0.162 mV
  ss 1.08 V  85 C: tau 63.36 ps | 1.5 GHz: 362.6 / 446.6, final 8.727 mV | 1.25 GHz: 364.4 / 458.1, final 2.926 mV
  ss 1.08 V  27 C: tau 81.43 ps | 1.5 GHz: 374.1 / 456.6, final 12.42 mV | 1.25 GHz: 376.3 / 464.9, final 5.202 mV
  tt 1.20 V  25 C: tau 31.92 ps | 1.5 GHz: 233.7 / 278.5, final 0.140 mV | 1.25 GHz: 235.7 / 280.6, final 0.0175 mV
  Supply costs the time; at 1.08 V, cold costs more than hot. Changing the duty cycle at 1.5 GHz does not help. The final input in absolute terms is 7.67 mV at 0.5, 7.36 mV at 0.6, and 14.29 mV at 0.7 (at 0.7 the reset is too short).
D, proposal (not fitted to the stub):
  (1) Resolve: "the smallest input after a full-swing opposite decision is right and full-rail at the sampler's output by the time the retimer takes it". If the retimer takes it at the next rising edge, that is T minus the retimer's setup (667 ps minus setup at 1.5 GHz).
    Measured worst: 456.6 ps (27 C), leaving about 210 ps less setup; the setup is not measured.
    Cost: half a lane clock period (333 ps) more than a half-period line. The half-period line is met only at typical (278.5 ps); at ss 1.20 V 125 C it is missed by 4 percent (346.6 ps).
  (2) Metastability: replace ER 1e-13 by a line on the final-decision input d_f, which the simulator can show and the link budget can count as an eye-closure term, as offset is. The value is the budget's to set. Measured d_f at 1.5 GHz: 6.7 mV (125 C) to 12.4 mV (27 C) at ss 1.08 V; 0.94 mV at 1.20 V; 0.14 mV at typical.
    Cost: no latency. More stages buy nothing in this sampler, measured.
  (3) The slow corner for this cell should include a cold point at 1.08 V. 27 C is worse than 125 C here.
  On 6 Gb/s (1.5 GHz quarter rate) at ss 1.08 V:
    out of reach for a StrongARM-type sampler on this kit: the plan's lines as written (333.3 ps, 1e-13);
    within reach: a decision by about 460 ps (taken a full period after sampling), and d_f of about 7 to 13 mV. Whether that d_f closes the link is the budget's question.
  At 5 Gb/s (1.25 GHz), d_f is 1.9 to 5.2 mV, but 0.9/0.1 is still 454 to 465 ps against 400 ps.
E: done in 2084808. --stub-lines reads authority.json; every line of checks 1, 2 and 5 is marked; there are no command-line lines. F: done in 2084808. The netlist is refused wherever ngspice could read it otherwise, and the decks get the gate's rewriting of the netlist.
The rule (a)(b)(c): done in 059ad4a. In the image: 39 tests OK and break_gate.py 14 of 14, the (c) /proc test among them. The positive list is .subckt and .ends, X to the four kit transistors or an earlier subcircuit, and C; no parcel name may begin with g_.
Not done:
  no kept runs (as you asked); controls/ holds the 35e7c18 runs, now stale;
  no -40 C run; no flip-flop chain on full periods; no retimer setup time measured;
  no check in the gate yet of d_f, or of a cold slow corner;
  xgf2/ (chain.py, cond.sh, job lists) is not committed.
Also: 00:52 run loss restarted once and its container ended normally; aibox B0962 and B0964 booked and released; no subagent.

## 2026-12-10 10:52:10 -0700 | GF2R starts the revision round: merged seam-5, xgf2 moved out, plan

GF2R (a new writer; the first, GF2, is not available) takes over gate F2 for its revision round.
Read whole: brief-gates-common.md (with "Added 2026-12-10"), brief-gates-cells.md, brief-GF2.md, this ledger,
audit-break-harnesses.md, brief-GF-rev.md; lead.md's last entries (to 10:32:33); PLAN.md section 5 (the owner's
two answers) and section 12's A4 and A7; spec/targets.json pass_lines.F2 whole, stand_ins, rates.
In the worktree: `git merge seam-5` (seam-5 at b62ef5d) was clean: merge commit c7cb2b5. The untracked xgf2/ moved
to the scratch folder ...\scratchpad\GF2R\xgf2. What env/run sends (the tree less .git, .ledger, build/,
__pycache__): 9,853,804 bytes in 385 files (find + awk, desktop), just under the 10 MB limit for after 14:30.
Measured: the quick tests on the desktop, plain Python: "Ran 39 tests ... OK (skipped=1)" with -t . and with
-t cells/sampler/gate alike (the first writer's note that -t . fails no longer holds).
Believed (my reading, to be stated in README and report): the tone condition applies to checks 1, 2 (now the
final-input line) and 3; the gate drives the smallest input with the tone (the line's own stimulus, harder)
and also the stressed eye's height (the file's literal words); the eye entry used is "5" (the first rate);
the settling option (400 ps) is derived from rates.5g0 / 4, the verdict clock from rates.6g0 / 4.
For: the revision.

## 2026-12-10 10:39:48 -0700 | A correction to my first entry's time; the old gate timed; the revised gate drafted

Correction: my entry above headed "2026-12-10 10:52:10 -0700" carries a time I did not take from date. The
date command run just before it printed 10:33:27, and one run after it 10:39:36; that entry was written
between them. The heading stands as written (no earlier entry is rewritten); its true time is 10:33 to 10:39.
Measured (aibox, through env/run, the gate as committed at 059ad4a plus the merge, --jobs 1): the passing stub
with --stub-lines took 200 s in the gate ("11 passed, 0 failed; in 200 s", GATE F2: PASSED), 3 min 25 s in all;
check 1 420.2 / 408.5 ps, tau 54.38 ps, offset 28.97 mV, 3 GHz 0.983: the same figures as the kept run.
Drafted (desktop, not yet run in the image): check.py, bench.py, authority.json revised: lines read whole
(LINE_NUMBERS, LINE_TABLES, LINE_TEXTS, rests_on), authority entries required (AUTH_KEYS), clocks from rates
(6g0/4 for the verdict, 5g0/4 for --settling), the tone on checks 1, 2, 3 and 5a, check 2 now the final-input
line, --tone-off and --settling with no pass, --draw, every child -I -B, unexpected errors on a FAIL line.
Booked aibox B1063 (shared) to 12:30 for stub runs.
Believed: nothing new yet.
For: the revision.

## 2026-12-10 10:51:49 -0700 | Quick tests and break list on the desktop; first run of the revised gate under way on aibox

Measured (desktop, plain Python, no image): the revised quick tests "Ran 69 tests ... OK (skipped=1)" (the
skipped one is the rule (c), Linux only). The break harness's texts: every one of its 40 breaks found exactly
once (break_gate.py --list). The gate's own phase-gap check, in the quick tests, found that four tone offsets
leave a gap of 41.8 deg at 1.25 GHz (--settling); a desktop sum of the gaps for 4, 5, 6 and 8 offsets
(41.8, 54.7, 18.2, 35.3 deg at 1.25 GHz; 6 at 1.5 GHz gives 45.6) chose six offsets for 5g0 and four for 6g0,
recorded as chosen after that was seen (authority.json tone.offsets_deg, offsets_note).
Added chain_delay_ps to the stand-in profile, copied from gate A's stub profile
(tools/profile/gate/stubs/profiles/ihp-sg13g2.json: 111.6315, 71.5017, 47.71175 ps), not rerun; the stubs
still size from gate_delay_ps. My list of what the gate cannot see written first, to the scratch folder
(cannot_see_list.txt, 21 items), before the README's section on it.
Running (aibox, since about 10:40): the passing stub, --stub-lines --draw 1 --jobs 1, revised gate.
Believed: nothing about the circuit yet.
For: the revision.

## 2026-12-10 11:00:29 -0700 | Revised gate's first whole run (old passing stub, stub line 450): NOT PASSED; passing stub resized for 333.3 ps

Measured (aibox, in the image, --stub-lines --draw 1 --jobs 1, the stub as GF2 left it; 15m4s wall, the gate
"in 899 s"; last lines "16 passed, 2 failed; in 899 s" / "GATE F2: NOT PASSED"): check 1 with the tone, CM
0.700 V: 25 mV 462.6 ps (FAIL against 450), 50 mV 421.4 ps; CM 0.800 V: 414.7 and 382.1 ps. Check 2 at
18.71 mV: CM 0.700 582.0 ps (FAIL), CM 0.800 429.5 ps. Tau 54.38 ps (as the old gate). Offset at the four held
phases 27.82 to 36.21 mV (line 45), largest move of one instance across phases 8.17 mV. 3 GHz 0.983. Power 181
and 188 uW. Kickback 0.81/6.38 mV (50 ohm), 8.26/98.61 mV (1 kohm). Phase gap 25.2 deg. The tone's low end
(0.625 V) is what slows the old stub.
Measured (aibox, xgf2r/explore.py, scratch, not committed; check 1's pattern at 25 mV, 1.5 GHz, no tone, one
deck per sweep, about 16 s each): six sweeps of the stub's multiples. Chosen: tail 115, latch_p 6.9,
reset_int 17.2, inv1 8/24, inv2 17.2/5.0, drv 46/17, the pair at twice the offset area: 281.7, 272.2,
279.3, 287.3 ps at CM 0.625, 0.700, 0.800, 0.875 V, against the old 462.9, 420.2, 408.5, 410.4.
Changed: stubs/pass/generate.py MULT and PAIR_AREA. Running: the gate on it at the real line, no --stub-lines.
Fixed: the resolve maximum's NaN handling in one function, worse().
Believed: the resized stub can pass at 333.3 ps; fail_small_pair's scale will need to halve.
For: a passing control against the gate's real line.

## 2026-12-10 11:22:41 -0700 | Resized stub PASSES at 333.3 ps; --stub-lines removed; break harness 40 of 40 in the image

Measured (aibox, in the image, the resized passing stub, --draw 1 --jobs 1, no lower line; 15m24s wall,
"18 passed, 0 failed; in 920 s" / "GATE F2: PASSED"): check 1 with the tone, CM 0.700: 25 mV 281.7 ps, 50 mV
254.3 ps; CM 0.800: 287.3 and 249.2 ps (line 333.3). Check 2 at 18.71 mV: 296.9 and 305.5 ps; final input
9.36 and 12.02 mV (extrapolated). Offset 24.55 to 35.05 mV over the four held phases (line 45). 3 GHz 0.957.
Power 254 and 262 uW. Kickback 2.33/15.85 mV (50 ohm), 11.86/164.94 mV (1 kohm). Memory 0.69 mV.
The regeneration ladder on this stub is not log-linear: 398.2, 437.8, 482.2, 729.4, 839.5 ps for 3.2 to 0.2 mV,
fit tau 123.19 ps with rms residual 45.52 ps. The two smallest steps (0.4 and 0.2 mV) are about the size of the
memory (0.35 mV each way), which is a likely reason; not shown. The fit is a report; 5a still passed both lines.
Removed --stub-lines and stub_lower_lines (no control needs a lower line now); tests and break list follow.
Break harness, first run in the image (1m52 ... 2m6s): 38 of 40, two not caught by name: dropping the eye height
from check 1 still printed PASS lines of "0 of 0 cycles", and check 2 at the smallest input passed its test.
Fixed in the gate (a case with no cycles fails) and in both tests (they read the decks' input levels).
Second run in the image, last lines: "baseline: the unbroken copy, run twice: 68 tests, the same names both
times; 68 passed, 0 skipped" / "40 of 40 breaks caught, each by the test named for it" (1m52s wall).
Running now: the four controls, once to keep (runA), then a second time to compare under the masking.
Believed: the half-gain stub will fail check 1 or 2 at 333.3; the small-pair stub (now 0.125 of the pair) check 3.
For: the kept controls and the registry entry.

## 2026-12-10 12:10:16 -0700 | The four controls made (run A, kept); second run (B) started to compare under the masking

Measured (aibox, in the image, one process, each control as gates/run makes it: env/run -- python3 -I -B
check.py --work stubs/X --profile the stand-in --draw 1 --jobs 1; script controls.sh in the scratch folder):
pass exit 0, 923 s wall, last lines "18 passed, 0 failed; in 918 s" / "GATE F2: PASSED" (figures as at 11:15, the
same lines bar the time). fail_half_gain exit 1, 978 s, "11 passed, 7 failed; in 972 s" / "GATE F2: NOT PASSED":
check 1 at 25 mV 350.6 and 377.8 ps, check 2 377.9 and 404.8 ps, 5a's second line, check 3 at 0 and 90 deg
(45.62, 59.10 mV), tau 386.20 ps. fail_small_pair exit 1, 933 s, "8 passed, 10 failed; in 928 s" / "GATE F2:
NOT PASSED": check 1 (three cases never valid), check 2, check 3 at 0, 90, 180 deg (46.13, 49.48, 45.47 mV),
check 4 0.667. fail_speaks exit 1, 5 s, refused at 0a (".meas is refused"), "0 passed, 2 failed; in 0 s".
The four one after another: 2839 s, 47.3 min, under the 60 asked; not timed under gates/run --controls itself
(F2 is not in gates/parcels.json in this branch, and I may not add it).
Copied run A into controls/. Changed after run A started: the docstrings of fail_half_gain and fail_small_pair
(not printed by any run). Moved xgf2r/ (my exploration) out of the worktree to the scratch folder.
Run B started 12:10; its four steps all begin before 14:30 (expected end about 12:58), so no start gate is needed.
Believed: run B will match under steady().
For: the kept controls; the registry entry.

## 2026-12-10 13:00:49 -0700 | GF2R final: commit 62e8ff7; controls reproduced; break 40 of 40 on the final file; report sent

Measured (aibox, in the image, one process): run B of the four controls (12:10 to 12:56; pass 945 s, half_gain
937, small_pair 884, speaks 18; 2784 s in all) is the same as the kept run A under gates/run's steady(), loaded
from gates/run: "all four the same" (44, 44, 42, 10 lines, each ending on its verdict). Break harness on the
final file (12:56-12:58, 1m50s): "baseline: the unbroken copy, run twice: 68 tests, the same names both times;
68 passed, 0 skipped" / "40 of 40 breaks caught, each by the test named for it". Unit tests in the image:
"Ran 68 tests ... OK". Commit 62e8ff7 on gate-F2 (parent c7cb2b5, the seam-5 merge), Co-Authored-By line, not
pushed. gate_sha256 4b830f5f2b44685450a0066d6c1540cd971ec1523ef301057925176511b5006c, pass_lines_sha256
ea01c0c8245120c576376fc2e73e87ecbaf77dce09f21c604f79d54d22246788 (gates/run's own functions, desktop).
Booking B1071 released 12:59; B1063 ran out 12:30. No aibox start of mine at or after 14:30.
Believed: the regeneration fit on the passing stub (tau 123 ps, rms 46 ps) is poor because the ladder's smallest
steps lie inside the stub's 0.35 mV memory; not shown. 28 of 68 tests have no break of their own.
For: the lead; the full report is GF2R's final message ("# GF2 revision report").

## 2026-12-10 15:02:40 -0700 | GF2R2: sections A, B, C, E, F written; first batch on aibox 67 of 68 breaks

Measured (aibox, in the image, one process, start gate GF2R2, booking B1121 14:56-15:01 released; batch1.txt in
GF2R2's scratch folder; aibox's clock reads +0100): tests run twice, "Ran 95 tests" / "OK" both, 22:57:35 to
22:57:46 aibox time. Break harness (22:57:46 to 23:01:01): "baseline: the unbroken copy, run twice: 95 tests, the
same names both times; 95 passed, 0 skipped" / "67 of 68 breaks caught, each by the test named for it; 1 missed".
The miss: the old break "check 1 looks at the high output only" (Judge.test_low_output_not_valid_is_caught): my
new hold reads in the test helper copied the deadline's bad value, so the hold check failed the case instead.
Mended in the helper (hold reads valid unless falls_back) and the two Judge tests now assert the fault text whole.
Believed: the second batch (started 15:01, tests, harness, the four controls each from a throwaway copy) will
catch 68 of 68.
For: GF2R2's report.

## 2026-12-10 15:50:32 -0700 | GF2R2: batch 2, 68 of 68 breaks caught; the four controls remade from throwaway copies (run A, kept)

A correction first: the heading of my entry above ("15:02:40") was typed, not taken from `date`; `date` read
15:02:02 just after I wrote it.
Measured (aibox, in the image, one process, start gate GF2R2, booking B1122 15:01-15:49 released; batch2.txt in
GF2R2's scratch folder; aibox's clock reads +0100): tests twice, "Ran 95 tests" / "OK" both (23:03:49 to 23:03:58).
Break harness (23:03:58 to 23:07:12, 3m14s): "baseline: the unbroken copy, run twice: 95 tests, the same names both
times; 95 passed, 0 skipped" / "68 of 68 breaks caught, each by the test named for it", exit 0. Then each control
from its own throwaway copy (`cp -a` of the sent tree into mktemp -d), `check.py --work stubs/X --profile the
stand-in --draw 1 --jobs 1`: pass exit 0, 828 s, "18 passed, 0 failed; in 828 s" / "GATE F2: PASSED"; 5a's input is
now 1.584 mV (the fit's e, -0.1395 mV, included), the fit predicts 456.5 ps, measured 438.0 ps (-18.5 against a band
of 30.8); the new report line: at 25 mV the fit predicts 106.0 ps against 273.1 measured. fail_half_gain exit 1,
892 s, "11 passed, 7 failed" / "GATE F2: NOT PASSED" (5a's lateness: 605.6 against 719.5, -113.9 against 96.5).
fail_small_pair exit 1, 791 s, "8 passed, 10 failed" / "GATE F2: NOT PASSED". fail_speaks exit 1, 0 s, refused at 0a,
"0 passed, 2 failed". Every check 1, 2, 3 and 4 figure is the same as GF2R's kept run; the hold read failed nothing
new. Copied run A into controls/ (git diff read: in three files only the 5a lines and the time line changed; fail_speaks unchanged).
Run B started 15:49:39 (booking B1135 to 16:50).
Believed: run B will match run A under steady().
For: the kept controls; the registry entry; GF2R2's report.

## 2026-12-10 16:36:47 -0700 | GF2R2 final: commit 7c52555; run B matches the kept run; 68 of 68 on the committed tree

Measured (aibox, in the image, one process, start gate GF2R2; batch3.txt and batch4.txt in GF2R2's scratch
folder; aibox's clock reads +0100): run B, each control from a fresh throwaway copy (23:50:06 to 00:31:33 aibox
time; booking B1135 15:49-16:31 released): pass exit 0, 790 s, "GATE F2: PASSED"; fail_half_gain exit 1, 871 s;
fail_small_pair exit 1, 809 s; fail_speaks exit 1, 0 s; the three last "GATE F2: NOT PASSED". compare.py
(gates/run's steady(), loaded from gates/run) on run A against run B and on controls/ against run B: "all four
the same" both (45, 45, 43, 10 lines). Committed 7c52555 on gate-F2 (parent 62e8ff7), Co-Authored-By line, not
pushed. On the committed tree (00:32:38 to 00:36:35): tests twice "Ran 95 tests" / "OK"; break harness
"baseline: the unbroken copy, run twice: 95 tests, the same names both times; 95 passed, 0 skipped" / "68 of 68
breaks caught, each by the test named for it", exit 0. Hashes by gates/run's gate_hash and pass_lines_hash on the
desktop worktree (no CR in any gate file, read by Python): gate_sha256
47968d9dfb146fb132dac2beeed65635bec50ebaf5420e3c586b8a19ff040c93, pass_lines_sha256
ea01c0c8245120c576376fc2e73e87ecbaf77dce09f21c604f79d54d22246788.
Believed: the hold read adds no simulation and failed nothing new on the stubs; the 5a figures moved only by the
fit's e. Not every existing test was read assertion by assertion for "asserts the value".
For: the lead; GF2R2's report ("# GF2R2 report: gate F2, second revision round").

## 2026-12-10 18:12:36 -0700 | GF2R3: sections A to E written; check 4 with the tone costs 87 s against 23 s; 97 of 98 breaks on the first harness

Measured (aibox, in the image, one process, start gate GF2R3; r1.txt to r3.txt in GF2R3's scratch folder; aibox's
clock reads +0100): r1 (01:51:20 to 01:53:38 aibox time): the tests, "Ran 124 tests", 2 failures (test_offset_line,
whose figure for k was the old one; TheRule's open() watch, which now sees the gate hashing its own files 'rb');
both tests mended. `--only 4 --jobs 1 --draw 1` on the passing stub with the stand-in profile: "8 passed, 0 failed;
in 87 s", wall 87 s, the four tone phases 0.979, 0.955, 0.954, 0.926; with `--tone-off`: "5 passed, 0 failed; in
23 s", wall 23 s, 0.957 (the kept run's figure). r2 (tests once): "Ran 124 tests" / "OK". r3, the break harness
(01:58:50 to 02:11:00, booking B1157): "baseline: the unbroken copy, run twice: 124 tests, the same names both times;
124 passed, 0 skipped" / "MISSED B: 5a's stretched instance always on the positive side" / "97 of 98 breaks caught".
The test asserted a value that also stands in the check-1 part of the deck; mended to read the stretched instance's
own source. Run r4 (tests twice, the harness) started 18:12 desktop time.
Believed: check 4 with the tone adds about 64 s to a whole run (four decks for one), so a pass control stays near
15 minutes, well under an hour; no offsets need proposing.
For: GF2R3's report, sections C, E and H.

## 2026-12-10 19:22:56 -0700 | GF2R3: run A at fd030bf fails 5a on the passing stub (missing crossings at 1.584 mV); 5a mended

Measured (aibox, in the image, one process, start gate GF2R3; runA.txt and runA/ in GF2R3's scratch folder; aibox's
clock reads +0100): r4 at the tree committed next as fd030bf (02:12:36 to 02:25:04 aibox time): "baseline: the
unbroken copy, run twice: 124 tests, the same names both times; 124 passed, 0 skipped" / "98 of 98 breaks caught,
each by the test named for it" (the separate twice-run of the tests wrote to a build/ that the sent tree lacks and
printed nothing; the harness's own baseline is the twice-run). Committed fd030bf on gate-F2. Run A, each control
from its own throwaway copy of fd030bf (02:26:21 to 03:20:52; booking B1161, released): pass exit 1, wall 1115 s,
"20 passed, 1 failed" / "GATE F2: NOT PASSED"; the one FAIL is 5a: "check 1 does not pass on it, but not by
resolving late: a crossing is missing (it never resolved, or resolved the wrong way)". fail_half_gain exit 1, 1115
s, "13 passed, 8 failed"; fail_small_pair exit 1, 1019 s, "8 passed, 13 failed"; fail_speaks exit 1, 1 s; the
three end "GATE F2: NOT PASSED". The 5a control line of all three simulated stubs is that same FAIL. Check 4 with
the tone, pass: 0.979, 0.955, 0.954, 0.926; fail_half_gain 0.983, 0.971, 0.976, 0.927; fail_small_pair 0.683,
0.839, 0.659, 0.299 (three of four fail; with no tone the kept run had 0.667). Every other figure is the kept
run's. The run takes 1115 s against the kept 828 s (aibox shared with other runs; check 4 alone cost 87 s
against 23 s).
Believed: the brief's rule "a missing crossing is a FAIL of 5a" fails an honest sampler whose control decision is
not made within the period at all; that is the latest decision there is. Mended (`check.missing_crossings`): a
missing crossing is late when the cycle was not valid at the deadline and the other decision is not made at the
deadline or before the next edge; missing with the decision valid at the deadline, or made the wrong way, is a
FAIL by name. The lead's to overrule. r5 (tests twice, the harness, 101 breaks) started 19:22.
For: GF2R3's report, sections B and H.

## 2026-12-10 19:37:50 -0700 | GF2R3: 125 tests twice and 101 of 101 breaks at 693abf9; run A again started

Measured (aibox, in the image, one process, start gate GF2R3; r5.txt in GF2R3's scratch folder; aibox's clock
reads +0100): r5 on the tree committed next as 693abf9 (03:25:04 to 03:36:43 aibox time; booking B1175,
released): the tests twice, "Ran 125 tests" / "OK" each time, "125 results, 125 ok", "the same names and results
both times"; the harness "baseline: the unbroken copy, run twice: 125 tests, the same names both times; 125
passed, 0 skipped" / "101 of 101 breaks caught, each by the test named for it". Committed 693abf9 (parent
fd030bf). Run A again, the four controls from throwaway copies of 693abf9, started 03:37:35 aibox time (booking
B1176 to 20:40; 10 of this project's aibox bookings live when read).
Believed: run B (the second fresh run for the masked comparison) will not finish by 21:30 if started after run A.
For: GF2R3's report, sections E and H.

## 2026-12-10 20:28:13 -0700 | GF2R3 final: commit 522eeb3; run A again passes the pass control; run B handed to the lead

Measured (aibox, in the image, one process, start gate GF2R3; runA2.txt, runA2/ and r6.txt in GF2R3's scratch
folder; aibox's clock reads +0100): run A again, each control from its own throwaway copy of 693abf9 (03:37:35 to
04:24:17 aibox time; booking B1176, released): pass exit 0, 867 s, "21 passed, 0 failed" / "GATE F2: PASSED", 5a
"every decision comes late (slowest not resolved within its period)", 438.0 against 456.5 ps; fail_half_gain exit
1, 908 s, "13 passed, 8 failed"; fail_small_pair exit 1, 1004 s, "8 passed, 13 failed"; fail_speaks exit 1, 0 s,
"0 passed, 2 failed"; the three "GATE F2: NOT PASSED". On fail_half_gain and fail_small_pair 5a's first line is
now a FAIL: "a crossing is missing because the decision was made the wrong way". Copied into controls/ and
committed with the README's figures as 522eeb3 (parent 693abf9; the code is 693abf9's). r6 on 522eeb3 (04:26:20 to
04:27:35): the tests twice, "Ran 125 tests" / "OK", "the same names and results both times". Hashes by gates/run's
gate_hash and pass_lines_hash on the desktop worktree at 522eeb3 (no CR in any gate file but .pyc, which the hash
skips; the .pyc left by py_compile removed after): gate_sha256
7a9e30c202a99e19ecdae6bc04c4fdc12ef2cc59174dcf0ee9e6635e81eec754, pass_lines_sha256
ea01c0c8245120c576376fc2e73e87ecbaf77dce09f21c604f79d54d22246788. At 20:25 twelve other OpenPHY bookings on aibox
were live (count.py), so run B was not started; booking B1183 released.
Believed: run B would end after 21:30 if started when the count falls (20:50 at the earliest); it is the lead's.
The harness was last run at 693abf9 (101 of 101); 522eeb3 changes only README.md and controls/.
For: the lead (run B); GF2R3's report.

## 2026-12-10 21:22:18 -0700 | GF2R3b: the README names run B (the lead's); commit 311e399

Measured (desktop, a second each): compare.py (GF2R) on cells/sampler/gate/controls of 522eeb3 against the lead's
split run B (scratchpad\round1\gf2r3-runB): "all four the same" (49, 49, 47, 11 lines). README lines 418-419 now
name run B, the lead's, 2026-12-10 20:32 to 21:21, from 522eeb3, the same under steady() for all four; 2 lines
changed, 455 lines before and after. Committed 311e399 (parent 522eeb3), README.md only. gates/run's gate_hash at
311e399: f08aa1174519ff150abb6e94d864d944ef8ba43d8571f43771cb7da230351e1e; pass_lines_hash unchanged,
ea01c0c8245120c576376fc2e73e87ecbaf77dce09f21c604f79d54d22246788.
Believed: the Readme test reads only the list of authority entries, so it is unaffected; no run made.
For: the lead; GF2R3b's report.

## 2026-12-10 22:53:09 -0700 | GF2R4: sections A to G written, uncommitted on gate-F2 at 311e399; tests pass twice; the harness started

What was done (brief-GF2R4.md, after WF2c-report.md and the lead's ruling on 5a):
- A: `check.control_cycles` replaces `missing_crossings`. Per control cycle it reads the deadline and hold pair
  whenever it reads them (absent or not finite: a FAIL by name), and the crossings on the small cycles. It counts
  cycles not valid at the deadline, and of those the later and the not-by-the-next-edge ones. A FAIL by name for:
  made in time and not held; valid and not held; a crossing missing though valid or standing; a crossing before
  its edge; a full-swing cycle not valid; fully the wrong way after a cycle that was itself not valid. The PASS
  line prints the counts; "every one of the small-input cycles is late" only when every one is. Helpers
  place_control, under_floor, agrees and meets_3db hold the bounds WF2c's M5, M6, M7 and C1 broke.
- B: the watch marks every entry under the gate's directory, spec/ and sim/ (files hashed whole, .pyc and
  __pycache__ included, directories and links marked, links never opened), the top's files hashed whole, and
  names added or removed at the top. Its FAIL line says a later run started directly is worth nothing.
- C: the generator writes to a file, is waited on alone, and on every ending its session and every process that
  appeared while it ran are killed until none is alive (check.end_processes). The first test run on aibox found
  that communicate() waited on the pipe a grandchild held open; mended by a file in place of the pipe.
- D: no help option (-h and --help refused), no prefixes, ASCII digits only, an option twice refused.
- E: the valid-level relation taken out (its ranges cannot meet); seed_count x instances_per_seed must be 40;
  locked phases at least four, all different.
- F: break_gate.py counts three ways (the named test's own assertion; an error or another test only; missed).
  Eleven breaks moved to the code as it now reads, forty added (WF2c's twenty-one and GF2R4's own): 141 in all.
- README and authority.json's about note for the ruling, the watch, the processes, the command line, the settings
  and the limits WF2c found unstated.

Measured (aibox, in the image, one process, a throwaway copy each; aibox's clock reads +0100):
- t1, 06:47:34 to 06:48:17: 152 tests, 3 failures and 3 errors (the pipe above, and two older tests that faked
  subprocess.run) both times.
- t2, 06:50:05 to 06:50:30: "Ran 152 tests" / "OK" both times, the same names and results.
- h1 (booking B1216) started 06:51:19: the tests twice again "OK" (to 06:51:43); the harness was running when
  this was written.

Believed: the harness will need at least one more pass before 141 of 141 are caught by their named test's own
assertion.

For: the commit and the kept runs.

## 2026-12-10 23:15:33 -0700 | GF2R4: harness h1 caught 138 of 141 by assertion; three mended; commit 50a31ac; the final batch started

Measured (aibox, in the image, one process; aibox's clock reads +0100; booking B1216):
- h1, 06:51:19 to 07:14:34: the tests twice, "Ran 152 tests" / "OK", the same names.
- "baseline: the unbroken copy, run twice: 152 tests, the same names both times; 152 passed, 0 skipped".
- "138 of 141 breaks caught by the named test's own assertion; 2 caught only by an error or by another test;
  1 missed; 0 not applied or not run: the run fails". By the old rule, which counted an error, it would have read
  140 of 141.
- Not by assertion: "D: a hold read not made raises" and "D: too few offsets divide by zero" (each named test
  erred).
- Missed: "C: processes left looked for only after the kill".

What was done after h1:
- The two tests now turn an unexpected exception into self.fail.
- The missed break is taken out. In the image a process the session's kill has just signalled is still seen
  alive by the next scan, so the loop finds it anyway. The line it broke (found before any kill) stays, and no test
  can tell the break from the code.
- Cases added for members with none (made while h1 ran): judge_resolve's absent reads; the low output's crossing
  before its edge; prev_ok; a removal below the top; `--draw=`; offsets exactly same_within_mv apart; two offsets.
  Breaks added for them. 145 breaks.
- README: R 313-314 now says the PATH decides which ngspice runs; programs found by name; the stuck-on-every-cycle
  sentence; the balance point with no tone.
- Commit 50a31ac on gate-F2, with message.
- The final batch (booking B1225) started from it: tests twice, the harness, then the four controls (run A), each
  from a throwaway copy.

Believed: the README's tests section and kept-run figures follow in a README-only commit after the batch.

For: the kept runs, run B, the report.

## 2026-12-11 00:34:14 -0700 | GF2R4: final batch at 50a31ac all good (153 tests twice; 145 of 145 by assertion; run A kept); commit 87a94c2; run B started

Measured (aibox, in the image, one process, throwaway copies; aibox's clock +0100; booking B1225; output
scratchpad GF2R4\f1.txt, split into GF2R4\runA by GF2R2\split.py):
- Tests twice, 07:21:19 to 07:21:44: "Ran 153 tests" / "OK" both, "the same names and results both times".
- Harness to 07:45:39: "baseline: the unbroken copy, run twice: 153 tests, the same names both times; 153 passed,
  0 skipped" / "145 of 145 breaks caught by the named test's own assertion; 0 caught only by an error or by another
  test; 0 missed; 0 not applied or not run", exit 0.
- Run A, 07:45:39 to 08:31:34:
  - pass exit 0, 848 s, "21 passed, 0 failed; in 848 s" / "GATE F2: PASSED". Its 5a line: "of 64 cycles of check 1's
    pattern, 32 are not valid the right way at 333.3 ps ... of those 32, 3 completed both crossings later within the
    period and 29 had not by the next edge; every one of the 32 small-input cycles is late".
  - fail_half_gain exit 1, 918 s, "14 passed, 7 failed" / "GATE F2: NOT PASSED". 5a's first line now PASS (0 later,
    32 not by the next edge); its second line FAIL (605.6 against 719.5 ps).
  - fail_small_pair exit 1, 973 s, "9 passed, 12 failed" / NOT PASSED. 5a passes both lines.
  - fail_speaks exit 1, 1 s, refused at 0a.
- Against GF2R3's kept files, only 5a's first line and the count line changed in each simulated control.

Done: the four kept files copied into controls/; the README's run time, stub rows, kept-run paragraph and tests
section from these runs; commit 87a94c2 (no code or test changed). gate_sha256 at 87a94c2
5e7bd6d3473774d036ce3c42c3b2cfffa248e86314e2f5a9d974f74549ed833b, pass_lines_sha256 unchanged
ea01c0c8245120c576376fc2e73e87ecbaf77dce09f21c604f79d54d22246788 (scratchpad GF2R2\hashes.py). Run B
(booking B1247) started at 00:32 from 87a94c2, aibox 08:32:08.

Believed: run B ends near 01:20 and matches run A under steady(); the gate's code is the same as at 50a31ac.

For: the report and the lead's registry entry.

## 2026-12-11 01:20:30 -0700 | GF2R4 final: run B the same as the kept runs under steady(); commit d2092f9; report delivered

Measured: run B (booking B1247, released 01:20), aibox 08:32:08 to 09:19:50 +0100, from 87a94c2 (the code of
50a31ac), each control from a throwaway copy. pass exit 0, 941 s, PASSED; fail_half_gain exit 1, 877 s;
fail_small_pair exit 1, 1023 s; fail_speaks exit 1, 0 s; the three failing NOT PASSED. Compared with the kept files by
scratchpad GF2R\compare.py (gates/run's steady()): "all four the same". Commit d2092f9 (README only) says so.
gate_sha256 at d2092f9 342b8a545c491846bd5f76ed073e4134b71c7e77e2d72530fbd3b8405f83e930; pass_lines_sha256
ea01c0c8245120c576376fc2e73e87ecbaf77dce09f21c604f79d54d22246788. Nothing pushed, nothing merged.

Believed: nothing is left of the brief's sections. Finding 13 is stated, not probed.

For: the lead's registry entry and the verifier of this round.

## 2026-12-11 05:36:29 -0700 | GF2R5: code and tests committed (a2603c8, 1e5fe9b) on seam a0c5959 (merge dcaa10a); A's stand-ins run

Measured (aibox, in the image, one process each, through the start gate GF2R5):
- tests twice, 13:12:09 to 13:12:52 +0100 (aibox time): 185 tests, 4 failures each time, the same names: chains 49 and
  51 left a process (the look raced a chain forking and ending), a socket subtest saw a stray process, and the
  ThirdRound fallback test now fails 5a's stretched line by the new rule. Mended: the gate is the subreaper of the
  generator's orphans and looks until a look lists no new process in any state; the fallback test now expects FAIL.
- tests twice, 13:17:06 to 13:18:46: 187 tests, 2 failures (a vanished PID not counted new: a real fault, mended;
  a mocked table that kept listing a killed PID: mended to drop it once killed).
- tests twice, 13:19:27 to 13:20:06: 187 tests, 172 results, all ok, the same names both times.
- 14 balance stand-ins (the passing stub, in1 or in2 wider by 1.2, 4, 13, 45, 60, 80, 100 percent), --only 1,5,
  13:22:07 to 13:35:48 +0100, 40 to 70 s each, load 11 to 17: balance points -0.71/-1.41 to -36.67/-37.51 mV (and
  mirrored) ladder fitted and both 5a lines PASS; -44.50/-45.52 and -51.05/-52.38 mV (and mirrored): FAIL 5a by name,
  "lies at or beyond the offset line, 45 mV". Check 1 PASS to 13 percent, FAIL from 45 percent. Desktop times:
  05:21:54 to 05:35:47 -0700. An earlier try (05:19:18 to 05:21:21) ran none: the stand-in's root was one level off.
Believed: the harness (192 breaks) will catch every break by its named test.
For: GF2R5's report, A's table; the harness batch is running (booking B1350).

## 2026-12-11 07:20:00 -0700 | GF2R5: harness 191 of 193 at 284c46b, both mended and caught at 7deb135; the four controls run (run A)

Measured (aibox, in the image, one process each, through the start gate GF2R5):
- 05:36:03 to 05:37:45 -0700 (13:36:26 to 13:37:45 +0100): tests twice OK, 187 tests; the harness stopped at its
  baseline: the signal test's SIGUSR1 case failed once ("the interface was refused"); cause not seen; mended by
  blocking inside the try that unblocks, unblocking at entry, and printing the whole output if it fails again.
- 05:39:31 to 06:40:05 -0700 (13:39:46 to 14:40:02 +0100), at 284c46b: tests twice OK, 187; harness baseline 187
  passed, the same names; "191 of 193 breaks caught by the named test's own assertion; 1 caught only by an error or
  by another test; 1 missed". The error: the PID-taken-again test waited before it asserted. The miss: the start's
  unblocking, covered by run_generator's own unblock. Booking B1352 ran to 06:29; the run went on to 06:40.
- 06:42:08 to 07:18:16 -0700 (14:42:37 to 15:18:17 +0100), at 7deb135: break list 193 ok; tests twice OK, 188
  tests, 172 results, the same; part harness (--only, two breaks) exit 3, both caught by their named tests' own
  assertions. Controls, each from a throwaway copy: pass exit 0, 748 s, "21 passed, 0 failed", "GATE F2: PASSED";
  fail_half_gain exit 1, 636 s, "14 passed, 7 failed", NOT PASSED (5a's stretched line 605.2 against 717.7, 112.6
  against a band of 96.1); fail_small_pair exit 1, 635 s, "9 passed, 12 failed", NOT PASSED; fail_speaks exit 1,
  0 s, refused at 0a. Against the kept controls under steady(): fail_speaks the same; the other three differ only
  in check 2's balance, ladder and tau lines and both 5a lines (the 64 mV search; the new words). gate_sha256 at
  7deb135 37ffbe35...676d (the README changed since), pass_lines_sha256 ea01c0c8...6788.
Believed: the controls/ files and the README's kept-run figures still hold GF2R4's run; replacing them from this
run's output is a split by script, left until after the desktop's sensitive window (09:00).
For: GF2R5's report; the lead's whole harness run and run B.

## 2026-12-11 07:47:40 -0700 | GF2R5 finished: fb5ac77 (controls from run A, README figures); hashes taken; tests and two breaks run on it

Measured: split.py put run A's four outputs into controls/ (pass 49 lines, fail_half_gain 49, fail_small_pair 47,
fail_speaks 11; fail_speaks unchanged); README kept-run figures brought to that run; commit fb5ac77. hashes.py at
fb5ac77: gate_sha256 593cd8ac7ddf60c32e118c8275a92391d9127c4768ae763f835da7ed6d931ba4, pass_lines_sha256
ea01c0c8245120c576376fc2e73e87ecbaf77dce09f21c604f79d54d22246788. figs.py against d2092f9: 59 lines with figures.
aibox, 07:45:26 to 07:47:29 -0700 (15:46:06 to 15:47:30 +0100), at fb5ac77: tests "Ran 188 tests ... OK"; part
harness exit 3, baseline 188 passed the same names twice, both chosen breaks (the README's list; the start's
unblocking) caught by their named tests' own assertions.
Believed: the whole harness and run B at fb5ac77 will match; they are the lead's and held.
For: the GF2R5 addition to the report.
