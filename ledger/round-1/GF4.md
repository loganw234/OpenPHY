# GF4: gate-writer for parcel F4 (rotator and dividers), round 1

## 2026-12-09 22:17:32 -0700 | GF4 starts: briefs read, worktree checked, lead's rule on the parcel's voice read

Read brief-GF4, brief-gates-common, brief-gates-cells, brief-machines; the prompt's four corrections; PLAN D4 to D7
and section 6 (P0, F4's row); spec/targets.json (pass_lines.F4, stand_ins, allotments, rates); sim/phases.py,
sim/spice.py, sim/kits.py, sim/smoke.py; model/gate/README.md; gates/run; gates/parcels.json; spec/profile.py and
its schema; research/plan_numbers.txt blocks 1, 3, 14, 15; lead.md's last entries, including 22:15:48 (the parcel
must not speak in the gate's voice: netlist as subcircuits only with an allow-list, the gate writes models,
options, stimulus and measurements, generator run as its own process, a must-fail stub that tries to print a
passing figure).

Worktree C:\Users\logan\source\repos\OpenPHY-parcels\gate-F4, branch gate-F4, git log -1: b95e4db. Clean.

Unit arithmetic, first pass (to be put in authority.json): one turn of the code = one oscillator period T = 4/D
bit times. 0.0075 turn = 6.00 ps at 1.25 GHz, 4.63 ps at 1.62 GHz. Phase spacing 0.02 UI at D: UI = D/(4 f).
D=1 at 1.5 GHz: UI 166.67 ps, 3.33 ps (targets prints 3.33); D=2 at 1.5625 GHz: UI 320 ps, 6.40 ps (prints 6.4);
D=4 at 1.62 GHz: UI 617.28 ps, 12.35 ps (prints 12.35). As shares of T: 0.005, 0.01, 0.02. All agree with the
printed figures. sim/phases.py accepts only 0.625, 1.25 and 1.62 GHz, so the gate runs the band's two ends.

Measured: git log; nothing simulated yet.
Believed: that the line in UI applied at 1.62 GHz with D=1 (3.09 ps) is tighter than the printed 3.33 ps (a
6 Gb/s figure); to be stated in the report.
For: myself and the lead.

## 2026-12-09 22:48:37 -0700 | First runs: slow-corner FO4, simulator speed; a stub drafted; a convergence fault met

Experiments live in xp/ at the root of my worktree (not committed; deleted before the end). I briefly added
"/xp/" to the shared .git/info/exclude and took it out again within a minute, by the byte, because that file is
the main checkout's; nothing else outside my worktree was touched.

Measured (aibox, env/run, image as pinned): a five-inverter fan-out-of-four chain written as transistors
(sg13_lv nmos 0.74/0.13, pmos 1.12/0.13) gives 121.3 ps at ss 1.08 V 125 C and 78.2 ps at tt 1.2 V 25 C. These
agree with GA's 121.4 and 78.3 (its ledger). Speed: 400 transistors, 20 ns, max step 1 ps: 63 s. At a 10 ps
max step a delay through 100 stages moved by 11 ps against 1 ps (the .meas printout rounds to 0.1 ps; the
accuracy test is redone on raw files).
A first stub (1090 transistors: eight inverter-based interpolators with even/odd muxes and latched decoded
selects, TSPC dividers for D=2 and D=4, a lane-clock pick) failed in its first transient on aibox: "Timestep
too small ... vc5#branch" at 740.7 ps. Its operating point had the code latches in random states, one at
0.547 V (metastable), and every mux off. Fix in the gate's stimulus: the strobe is high for the first quarter
period with the first code on the bus. A second try on the desktop ran 13 min for 3.7 ns and was killed by me
(container d810ae0c8fdf, my own). docker stats showed every ngspice container on the desktop at 108 to 303
percent CPU: ngspice runs several OpenMP threads by default, and the machines are shared. Testing
`set num_threads` in the .control block now.
Believed: that the slowness is oversubscription of OpenMP threads, not the circuit; not yet shown.
For: myself.

## 2026-12-09 23:03:15 -0700 | ngspice threads: only "set num_threads=1" in .control holds it to one core; sent to the lead

The lead asked (message, about 22:57) for two ways to be tested. xp/threads.py ran on aibox through env/run at about 23:00.
The machine was shared: load average 38 before and 20 after. Deck: 100 transistor inverters, ss, 5 ns, max step 1 ps.
Each way was run twice.
- Default: wall 8.5 and 8.3 s, CPU 62 s, about 735 percent.
- "set num_threads=1" in .control before run: wall 14.1 and 14.6 s, CPU 14 s, 99 percent.
- OMP_NUM_THREADS=1 in the environment: wall 8.6 s and then 73.6 s, CPU 62 and 287 s, 730 and 389 percent. Not obeyed.
The raw data was the same to the bit in all six runs. Neither ngspice's spinit nor the kit's .spiceinit sets num_threads.
Result sent to the lead by message. The gate writes "set num_threads=1" in its own .control block (gate_choices.threads_per_run).
Two remote runs of mine that I stopped with TaskStop (bench5 about 22:58; a first par.sh about 23:04) may have run on in
containers on aibox until their own timeouts. I cannot reach them; noted for the lead.
Single-threaded cost: 200 transistors x 5 ns = 14 s, that is 0.014 s per transistor-ns. For the 1090-transistor stub that
is about 15 s for each simulated ns.

Measured: as above.
Believed: that the gate's first plan (about 4000 instance-periods) would take hours. It is being cut, and the max step is
being tested on the stub itself.
For: the lead (thread rule); myself.

## 2026-12-09 23:14:49 -0700 | ngspice threads, second test: OMP_THREAD_LIMIT=1 from outside holds; OMP_WAIT_POLICY=passive does not

The lead asked for this. Same deck, run through env/run on aibox once each. Load was 25 before and 19 after.
- default: 232.6 s wall, 197%. A contended outlier.
- set num_threads=1: 17.9 s, 99%.
- env OMP_THREAD_LIMIT=1: 17.3 s, 99%.
- env OMP_WAIT_POLICY=passive: 21.6 s, 218%.
The raw data was the same to the bit in all runs. Sent to the lead. The gate keeps "set num_threads=1" in its own .control.
First stub runs on aibox: xp/try1.py, a +1 walk of 8 codes at 1.62 GHz, 14.81 ns.
- Max step 1 ps: 558 s.
- Max step 4 ps: 255 s.
- Max step 10 ps: 201 s.
All three were run three at once. In every case the analysis found "no edge for code 0" on all outputs. Being looked into:
the stub, or the analysis. np.trapz is missing in the image's numpy 2, so the gate now has its own trapezoid().

Measured: as above.
Believed: nothing yet about the cause.
For: the lead; myself.

## 2026-12-09 23:33:06 -0700 | stub fixed (mux buffer too weak); "run in .control" measured; the gate guards against a doubled analysis

Debug deck (xp/dbg.py, 5 ns, internal nodes saved) on aibox:
- The mux output buffer of the pass stub (1.5 um) drove all six units' gates. bx0 swung only 0.13 to 0.70 V and
  drifted, S sat near the middle, and every output stuck high from about 3 ns.
- Fix in stubs/build.py: mux 2.0 -> 4.0, bufx 1.5 -> 8.0.
- After the fix: o0 rises every 617.3 ps at 1.62 GHz, 312 ps after ph0.
- Every stub run before this fix was of a broken stub. None is kept.
The lead's correction: no run in the harness .control, after GF2's finding. Measured with xp/noruns.py on aibox, 20 inverters, 2 ns:
- .meas in the deck plus run in .control: 2 transient analyses, 4.4 s.
- No .meas plus run/write in .control: 1 analysis, 2.4 s, raw written.
- .print with the lead's exact block: 1 analysis, but 6 digits only (0.1 ps at 20 ns). "set numdgt=12" fixes the digits;
  ".options numdgt=12" does not. 21 vectors over 2 ns make a 1.2 MB log.
Kept run/write. run_plan now refuses a run whose log does not show exactly one "Initial Transient Solution".
Sent to the lead, with .print plus numdgt as the fallback if he rules otherwise.

Measured: as above.
Believed: gate F4's decks run once, because they hold no .meas or .print and the parcel cannot add them.
For: the lead; myself.

## 2026-12-10 00:05:17 -0700 | three faults found by simulation: the phase source's breakpoints, a strobe shorter than an FO4, the stub's interpolator

Phase source (finding for the lead; sim/phases.py is his file):
- phases.netlist() writes PULSE times rounded to 1e-6 ps. At 1.62 GHz ph4's fall starts at 740.740740 ps and ph0's
  second rise at 740.740741 ps (ph6/ph2 again at 895.06 ps).
- ngspice stopped on those corners with "Timestep too small ... 5e-24", whatever the option:
  gear, maxord=1, gmin, abstol/chgtol, itl4, klu, rshunt, reltol=1e-4, and a 1 ps step all failed the same way.
- Which circuit failed depended on chance (a weak strobe buffer got through).
- The gate now writes the same source as PWL (check.phase_sources): figures from phases.netlist(), corners within
  1e-3 ps given one value, crossings checked against phases.crossing_ps(). The closest distinct corners are 15.4 ps apart.
- Since then no run has stopped.
Strobe:
- T/8 is 77 ps at 1.62 GHz, under the slow FO4 of 121 ps. The stub's latch opened for about 100 ps and fell back.
- The gate's strobe is now T/4, and the code is held from T/4 before the rise to T/2 after (deck.STROBE_HIGH, SETUP, HOLD).
Stub:
- The latch outputs (0.5 um) drove the select gates directly. Select drivers were added, sized as a share of their load.
- The units' interpolating node S swung in 41 to 47 ps (20 to 80%), faster than the input spacing, so it did not interpolate.
  Sweeping the unit length over 0.35, 0.5 and 0.7 um gave 52, 64 and 86 ps.
- X and Y were 55 ps apart, not 77, because the buffer feeding most units is slower. That is a code-dependent load.
- The units are now two three-state inverters each (X and Y, one enabled), so X and Y carry a constant load.
- The declared settle time is now 1.5 periods. The first edge after an update moved 4 to 12 ps.
Netlist reader (the lead's list from gate D):
- emit() writes the deck from tokens, so the parcel's raw text never reaches ngspice.
- Now also refused: any character that is not printable ASCII, space or tab (comments included); '/' and backslash;
  instance, subcircuit, pin and model names outside [a-z_][a-z0-9_]*.
- Each case has a test: continuation, $ ; //, case, leading blanks, comment content, title line, control characters, names.
  34 tests, all pass.

Measured: as above (aibox, one thread each, at most three at once).
Believed: that the three-state units will give X and Y a load that does not depend on the code. Not yet run.
For: the lead (phase source, strobe); myself.

## 2026-12-10 00:26:50 -0700 | the lead's rule (a)(b)(c) in gate F4; tests; 10 deliberate breaks all caught in the image

- (a) Read first: authority, targets, both profiles (bytes and loaded) and the kit files' sha256 are all read before
  the generator starts. The generator gets fresh copies of the profiles from memory, and the kit hashes are checked
  again before the verdict (0d). The generator runs in its own session, killed when it returns.
- (b) Every printed line goes through shown()/out(): non-printables are escaped and lines are cut at 2000 characters.
  stderr goes through it too, and a stopping exception is printed as one escaped line plus "GATE F4: NOT PASSED".
- (c) prctl(PR_SET_DUMPABLE, 0) before the generator. Outside Linux the gate says nothing is closed.
- Tests: tests/test_rule.py with tests/fake_gen.py (modes lines, proc, rewrite), and
  test_lines_that_print_or_run_a_command (echo, shell, print, B, E, .param, .include, .lib, .control).
- tests/breaks.py takes each part out in a copy of the gate. In the image on aibox: 38 tests OK, and all 10 breaks
  are caught. The breaks: 2 one-sided comparisons, 2 widened lines, 3 skipped checks, rule (b), rule (a), rule (c).
  On the desktop (Windows) the (c) test is skipped, so break 10 is not caught there, as expected.
- In the image the gate runs as root. The /proc write was still refused with PermissionError once the gate was
  not dumpable, and was not refused without prctl (break 10).
Stub: the latch outputs drove the select drivers directly, and the heavy bits (weights 4 and 16) did not flip within
the strobe, so the binary weights came out wrong. A tapered stage has been added. Test running.
Earlier stub figures (unit pmos ratio 3; 0.5/0.7 um): S fall 115/130 ps, but the steps between codes were
-0.07 +0.45 +1.44 -2.81 ps, against 2.41 ideal.

Measured: as above.
Believed: the taper fixes the weights. Not yet shown.
For: the lead (rule); myself.

## 2026-12-10 00:29:19 -0700 | correction to the entry before: the image runs as uid 1000, not root

The entry before says "In the image the gate runs as root". I had not checked that, and it is wrong:
"id -u; id -un" in the image on aibox gives 1000 and 1000. The /proc result stands as measured: with the gate not
dumpable the write is refused (PermissionError); without prctl it is not (break 10 caught).
Also: aibox did not answer ssh for a few minutes at about 00:25 (env/run: ssh exit 255); it answered at 00:29.

Measured: uid 1000.
Believed: nothing new.
For: the record.

## 2026-12-10 00:42:39 -0700 | the taper did not fix the stub; the stub's rising S edge does not interpolate; part runs now fail

Taper test (aibox, 12 ns, codes 0 to 4 at 1.62 GHz; ideal step 2.41 ps): unit_l 0.5, steps -0.42 +0.24 +1.62
+0.10 ps; unit_l 0.7, steps -3.35 -2.40 +1.46 -0.20 ps. Not working.
Read from the saved nodes of the 0.5 run: the selects are right (sely0..5 are the code in binary, sx0 and sy0
on); the muxes give X and Y 77 ps apart; the buffered phases bx0/by0 fall 70 ps apart and rise 55 ps apart.
S's falling edge (units' nmos) moves 127.9 129.9 131.0 130.5 133.6 ps over codes 0 to 4 (about 1.4 ps a code,
one step backwards); S's rising edge (two pmos stacked) moves 471.4 471.1 471.4 473.4 472.1, about nothing, and
crosses 120 ps after the later input has fallen. o0 rose with S's rising edge. Cause not found.
Change: a third inverter after S, so o_j rises with S's falling edge. Test to run when a thread is free.
Gate: a part run (--only, --quick) now ends NOT PASSED (exit 1) when a check fails; otherwise no verdict
(exit 2). In a part run 1a (a falling step), 1b (unsettled) and 2a (a runt in the walk) fail outright, and 1c
fails when half the part's deviation from the chord is over the line (the chord's ends lie in the turn's band,
so the part's deviation is at most twice the turn's). fail_bowed changed: units four times as wide (the length
from the profile), since the old one fixed unit_l and failed 0b, which is the wrong reason. The bowed control
started at 00:37 was of the old stub and is not kept. Booking B0961 extended to 03:00.
aibox is loaded (lead: 15 containers, 1190 percent of 1200); the runs are slower than measured alone.

Measured: the steps and edges above.
Believed: that S's falling edge interpolates well enough for a pass stub. Not yet shown.
For: the lead; myself.

## 2026-12-10 01:06:57 -0700 | the runs of 00:37 were lost (killed on the desktop by another agent at 00:52); the stub steps now

The lead's message: every env/run process on the desktop was killed at about 00:52 by another agent; the lead
stopped the orphaned containers on aibox. My three part runs of 00:37 (fail_runt, fail_late_divider, fail_bowed)
are among them; their output is lost. Started again at 00:54, two at a time as the lead asks (fail_runt with
--quick --only 0,2; the debug run of the stub).
Stub, codes 0 to 6 at 1.62 GHz, 15 ns, aibox (ideal step 2.41 ps):
- three inverters after S (o rises with S's fall): steps +1.90 +1.00 -0.40 +2.70 -1.39 +1.04; the edge drifts
  by 2 to 4 ps over the three periods of each code.
- then the unit's enable pair moved next to S (an off unit holds no floating node on S): steps +6.79 (from the
  start) +3.39 +2.25 +3.72 +2.05 +2.68 ps; S swings 0.01 to 0.84 V only. The second and third edge of a code
  agree within 0.6 ps; the first, about 2 periods after the strobe, is 3 to 4 ps early.
The quick part run of the stub (--only 0,1) is started on this version (01:06:45).

Measured: the steps above.
Believed: nothing yet about the whole turn.
For: the lead; the report.

## 2026-12-10 01:30:31 -0700 | the stub's quick part run: it fails 1a, 1b, 1c, 2a; fail_runt fails 2b; the lead's bound (case 3)

The lead's bound (00:5x): report by 01:50 as one of (1) a stub that passes, (2) lower lines, (3) no passing stub.
It is (3).
pass_rotator, `--quick --only 0,1 --jobs 1`, aibox, 1372 s (1.62 GHz, codes 0 to 31 walked, 1314 transistors):
FAIL 1a, 49 steps not monotonic (o0: code 15 to 16 moves -54.684 ps; 8 to 9 -6.228; 24 to 25 -7.022). FAIL 1b,
177 codes not settled (two edges 0.63 to 0.68 ps apart against a quarter step, 0.60 ps). FAIL 1c, the deviation
from the chord over codes 0 to 32 is 85.524 ps pp, so the turn's is at least 42.762 ps against 4.630 ps.
FAIL 2a, 1 runt and 90 edge-interval faults (o0 edges 639.6 ps apart). The binary weights do not add: the
weight-16 unit against weights 1+2+4+8+1 is the -54.7 ps carry.
fail_runt, `--quick --only 0,2 --jobs 1`, aibox, 1281 s: FAIL 2b, 292 faults (d2_o0 rising edges 521.1 ps
apart, period 617.3 ps); NOT PASSED, exit 1. That run is of the build before the unit's enable pair moved
(started 00:54:26, the move 01:00), so it is remade (started 01:30:08). fail_late_divider started 01:16:11.
fail_bowed is not run: a bowed variant shows something only beside a stub that passes.

Measured: the figures above.
Believed: that the circuit, not the gate, fails 1a, 1c and 2a (my own reading of the saved nodes gives the same
step sizes for codes 1 to 6); 1b is closer and rests on the gate's choice of a quarter step.
For: the lead; the report.

## 2026-12-10 01:55:25 -0700 | the -54.7 ps carry found: the weight-16 select's latch never turned; merged main; the ideal stand-in

Debug run, codes 14 to 18 at 1.62 GHz (aibox, 244 s), with the select chain of bit 4 saved: at code 16 the bus
bit c4 rises (5262 ps, before the strobe at 5560) but l_sely4, the latch's output, stays at 0 V through the
run; every other select is right. So at code 16 the units of weights 1 to 8 turn off and weight 16 never turns
on: the stub sits at code 0 of the octant, a step of -16 codes (o0 448.7 ps at code 15, 376.3 then 394.7 ps at
16; the gate's -54.7 ps took its second edge). Cause: the latch (1.0 um) drove the first taper stage directly,
5.8 um for the weight-16 driver (23 um, driving 154 um of unit enables), and could not turn over. It is the
stub's fault, not the weights' adding up. Fix: a taper of three stages, each a third of the next (the latch
drives a 27th of the driver). Every variant has it (the select chain is shared): pass 1426, runt 1370, late
1439, bowed 1426 transistors. A quick part run of the pass stub (--only 0,1) started 01:55:08.
A segmented variant (bits 3 and 4 as three units of 8; 'seg', +96 transistors) is written in build.py and not
run: the fault was the latch, not the weights.
Merged main e04c5e0 (merge 0bc1471): the header's hash of targets.json changes, so every kept run is remade.
The lead's 1b instruction: settled_share_of_step 0.25 marked in authority.json and the README as my choice with
no budget figure behind it; not moved.
Ideal stand-in (`--ideal-standin`, ideal_interp.cir by stubs/make_ideal.py; stubs/ideal_standin.py): quick part
run started 01:43:28. Header lines changed since (IDEAL STAND-IN in the first line), so it is remade for keeping.

Measured: the debug run.
Believed: that the taper fixes code 16. Not yet shown.
For: the lead; the report.

## 2026-12-10 02:12:44 -0700 | the ideal stand-in's quick part run: the interpolator branch passes; the stub's transistor dividers do not

ideal_standin.py with --ideal-standin --quick --jobs 1 (aibox, started 01:43:28, 1494 s; four runs of 430, 394,
268 and 401 s; 426 transistors plus the ideal elements). NOT PASSED. By check:
- 1 (part, codes 0 to 40 at 1.62 GHz): steps 2.337 to 2.492 ps (a code is 2.411); the chord deviation 0.661 ps,
  so the turn's floor is 0.330 ps against 4.630. No 1a, 1b or 2a fault. So the gate's 1 can be passed, and 1b's
  quarter step (0.60 ps) is met by an interpolator that settles.
- 3a on o0..o7 at D=1: 0.001 ps pp against 3.086: PASS.
- 3a on q0..q7: 121.9 ps pp (D=1), 126.6 ps (D=2), D=4 an output did not run: FAIL. 4: q3, q5, q7 83.6 to
  122.9 ps early: FAIL. 2b: d4_q1 low pulses of 575 to 582 ps against a quarter of 2469: FAIL.
The q faults are the stub's transistor dividers and lane pick, not the gate: o0..o7 are spaced to 0.001 ps and
q at D=1 is o through two buffers and a pass gate. Cause believed (not run): the clock buffers k_k drive unequal
loads (k0 clocks about eight flops, k4 several, the odd ones none, against the comment's "equal load"), so the
lane paths differ by about 120 ps at the slow corner. The fix would be a buffer per flop and dummy loads to make
every o_k's load equal. Not made: there is no slot for it before 03:00, and the kept runs come first.
The run's header is from before the IDEAL STAND-IN first line; kept as xp copy only, a diagnostic, not a control.
Pass stub with the three-stage taper: quick part run (--only 0,1) since 01:55:08. Kept runs on the final gate:
fail_runt since 02:10:28; fail_late_divider and fail_voice next.

Measured: the figures above.
Believed: the cause of the q faults.
For: the lead; the report.

## 2026-12-10 02:45:51 -0700 | REPORT, gate F4: committed 9289478 on gate-F4; no stub passes (case 3)

1. Blocking question: none blocks the commit. Questions for the lead: 1b's line, 0.25 or 0.5 of a code (my
   choice, no budget figure); whether the stand-in should get ideal dividers too (its interpolator passes, the
   stub's transistor dividers do not).
2. Interface: generate.py --profile P --out DIR writes rotator.spice (subckt f4_rotator: vdd vss i0..7 c0..7
   upd rst d2 d4 o0..7 q0..7, X transistors and own subckts only) and rotator.json (update_every_periods,
   largest_step_codes, settle_periods, load_ff). Code +1 = T/256 later; strobe high T/4, code steady T/4 before
   to T/2 after, bits changed one at a time outside; rst high = all q low, q0 first after release.
3. Checks: README table. 1c 0.0075 turn (6.000 ps at 1.25, 4.630 at 1.62 GHz, targets F4); 3a/3b 0.02 UI
   (3.086/6.173/12.346 ps at 1.62 for D=1/2/4); 2 runt_pulses 0; 4 the named state; 1b a quarter code (mine).
4. Outputs: fail_voice 0a, 0 s; fail_runt 2b (206+ faults), 1055 s; fail_late_divider 4 (28 faults), 1776 s;
   pass_rotator quick --only 0,1: FAIL 1a/1b/1c/2a, 1191 s; ideal stand-in quick: 1 part passes (steps 2.337 to
   2.492 ps, floor 0.330 ps), 3a on o 0.001 ps, FAIL 2b/3a(q)/4 in the stub's dividers, 1494 s. Default run of
   a 1400-transistor stub about 8 h at three at a time (estimate); gates/run --controls on F4 about 50 min.
5. Tests: 39, OK in the image; 10 breaks, all caught in the image (controls/breaks.txt).
6. Missing: no pass control (no stub passes); pass_ideal_standin.txt not made.
7. Not checked / not done / wrong: see README "does not check" (stray processes, extracted layout, other
   corners). Not done: a passing stub; fail_bowed not run; segmented variant written, not run; divider skew not
   mended. Brief/plan: T/8 strobe under a slow FO4; sim/phases.py PULSE corners 1e-6 ps apart.
8. Entry: scratchpad GF4/entry.json, gate_sha256 de53aedf..., pass_lines_sha256 6330a2f0...; commit 9287478
   is 9289478 (typo guard: 9289478). Booking B0961 released 02:45.

Measured: as above and in the entries before.
Believed: the q-skew cause.
For: the lead.

## 2026-12-10 02:45:54 -0700 | correction to the report's part 8

Part 8 says "commit 9287478 is 9289478 (typo guard...)": a slip of mine. The commit is 9289478, and only that.

Measured: git log. Believed: nothing. For: the record.

## 2026-12-10 10:41:00 -0700 | GF4R takes over gate F4 for its revision round: briefs read, seam merged, the plan

GF4R (a new session; the first writer is not available). Read whole, in order: brief-gates-common (and its "Added
2026-12-10"), brief-gates-cells, brief-GF4, this ledger, audit-break-harnesses, brief-GF-rev. Then the gate.
Worktree gate-F4 at 9289478; `git merge seam-5` (b62ef5d) was clean: merge commit 321a300. pass_lines.F4 at the
merge is as brief-GF-rev says ("its lines are unchanged"): band 1.25..1.62, D 1 2 4, 8 bits, monotonic, 0 runts,
0.0075 turn, 0.02 UI. The tree env/run sends (no .git, no build/, no __pycache__) is 9,870,501 bytes in 395 files
(find -printf %s): under the 10 MB of the 14:30 rule, but only just; it is the merged tree (third_party is 4 MB).
aibox at 10:32: load 7.8; a container started by env/run sees nproc 1, uid 1000.
Plan, in order: mend the stub's dividers (the ideal stand-in failed only there); cut the default run to the 5 Gb/s
case at 1.25 GHz with drawn (seeded) codes, the 1.62 GHz end and the full sweeps going to --long with no verdict;
lines read whole; finiteness; every verdict-deciding value in authority.json; the break harness to rules 1-5;
-I -B on every child; kept runs remade last and compared twice.

Measured: the merge, the byte count, aibox's load.
Believed: that the first writer's cost figure (about 0.0125 s per transistor-ns, one thread; the kept fail_runt run
gives 1055 s for 2 x 1370 transistors x 30.6 ns) holds today; to be measured.
For: the lead; myself.

## 2026-12-10 10:34:13 -0700 | correction: the entry before is headed 10:41:00, a time I typed; date gave 10:34:08 when it was written

Measured: date. Believed: nothing. For: the record.

## 2026-12-10 10:54:52 -0700 | the gate restructured: the verdict run at 5 Gb/s on drawn codes; lines read whole; tests on written waveforms; the break harness to rules 1-5

- Stub dividers mended (stubs/build.py): every flop has its own two-inverter clock buffer from its phase, the D=1 lane
  path one too, every o_k drives the same number of first stages (dummies loaded as real ones), every lane flop's Q
  drives its lane buffer and three logic loads (dummies where it lacks them). Stand-in 746 transistors (was 426),
  pass 1658, late 1673, runt 1602. A part run of the stand-in (old gate, 1.62 GHz, --quick --only 0,3,4) is on aibox
  since about 10:36 (booking B1059).
- check.py: --quick removed; the default run is the verdict run at 1.25 GHz (verdict_frequency_ghz, with why), three
  simulator runs on questions drawn from a printed seed (--seed): turn (16 drawn codes + a 9-code walk across a drawn
  boundary, D=1), steps (D=2, D=4: reset at a drawn place, spacing at a drawn code, declared steps across a drawn
  boundary at 3 strobe places), lanes (3 instances at each D under one drawn mismatch seed; pairs two codes apart).
  --long keeps the first writer's full sweeps at 1.25 and 1.62 GHz and gives no verdict of its own.
  Planned lengths (xp/plans.py, seed 1, the stub's declaration): turn 79 periods x 1, steps 41.3 x 2, lanes 16.6 x 9:
  63 + 66 + 120 = 249 instance-ns. At the first writer's 0.0125 s per transistor-ns that is about 39 min for the
  746-transistor stand-in: over the 30-minute aim; to be measured.
- Lines read whole (LINE_KEYS), choices read whole (CHOICES); finite() on every judged figure and finite_vectors() on
  every vector read; an unexpected error ends on a FAIL line (cut at 400 characters), exit 1; the generator gets -I -B.
- Code bus timing moved from deck.py constants to authority.json (configure()); generator timeout to authority.json;
  release offset 2.37 to authority.json. Changed values listed in gate_choices.revised_values with what they were.
- Fail stubs moved onto the stand-in (cheaper): fail_runt = stand-in with its strobe pin tied high; fail_late_divider =
  stand-in with relB one o4 period late.
- tests/fakesim.py + tests/test_verdict.py: verdict_run judged end to end on waveforms written down, each defect
  failing its own check. tests/breaks.py rewritten to rules 1-5.

Measured (desktop, Windows, before 14:30): unittest discover: 61 tests, OK (skipped 1: rule c, Linux only).
breaks.py: "baseline (the unbroken copy, run twice): 60 tests passed, 0 failed, 0 erred"; "22 of 23 breaks caught (23
applied)"; the one not caught is rule (c), Linux only, as expected on Windows. 3 min 55 s.
Believed: the stand-in's cost per transistor-ns; to be measured on aibox.
For: the lead; the report.

## 2026-12-10 11:00:11 -0700 | the mended dividers on aibox: D=1 lanes 0.071 ps, D=2 5.58 ps, reset passes at 1.62 GHz; the unpicked sources now stand still

Run (aibox, env/run, one process; the old gate's --quick --only 0,3,4 at 1.62 GHz, stand-in 746 transistors, the
divider mend of 10:4x): space_1.62_nom 490 s, reset_1.62 844 s; whole 1335 s. Last lines: "6 PASS, 1 FAIL, 1 report
in 1335 s", "GATE F4: NOT PASSED". 3a D=1 q 0.071 ps pp, o 0.001 ps; D=2 q 5.582 ps pp (line 6.173); D=4 "an output did
not run in a window" (the old gate's window after a code is 2 periods, under the D=4 lane period of 4: the old gate's
fault, not the circuit's; the first writer's run showed the same); 4 PASS at 2 release places, q0 2.60 to 3.11 periods
after the release, lanes alike. Against the first writer's 121.9 ps (D=1) and 126.6 ps (D=2) the mend works.
Cost: 0.0137 s per transistor-ns (spacing: 48 instance-ns x 746) and 0.0148 (reset: 76.5 x 746), at 1.62 GHz.
Believed (not run): the 5.6 ps at D=2 against 0.07 at D=1 is the unpicked lane sources toggling behind their open
pass gates at a phase that differs with k. Mended: each source enters the pick through a NAND with its select, so an
unpicked one stands still. Stand-in now 794 transistors. The trial of the revised verdict run (seed 1) started on
aibox at about 11:00 (booking B1067, B1059 released).

Measured: as above. Believed: the coupling cause. For: the report.

## 2026-12-10 11:52:40 -0700 | first trial of the verdict run: 2697 s, 13 PASS 5 FAIL; the stand-in's reset and mismatch mended; two values cut after it was seen

Run (aibox, env/run, one process, --ideal-standin --seed 1 --jobs 1, stand-in 794 transistors), started 11:00.
Last lines: "13 PASS, 5 FAIL, 4 report in 2697 s", "GATE F4: NOT PASSED". Runs: turn_1.25 576 s, steps_1.25 642 s,
lanes_1.25_mm 1478 s. Cost per instance-period: turn 7.3 s, steps 7.8 s, lanes (mismatch) 9.9 s.
PASS 1a (64 steps, 3.031 to 3.152 ps), 1b, 1c (0.848 ps pp at o2, line 6.000), 2a, 3a D=1 (o 0.022 ps, q 0.081 ps; line
4.000), 2b, 3a D=2 6.713 ps (line 8.000), 3a D=4 10.062 ps (line 16.000), 4b. Power 3.38 / 2.93 / 2.72 mW.
FAIL 4a nominal (17 faults) and under mismatch (50): q0's first rise 1.2 to 1.35 places before its rhythm. Cause
(believed, from the TSPC netlist): a flop whose D is 1 in reset lets Q rise at once if its reset is released while its
clock is high; relA, caught on o0, released o0's toggle during o0's high half (at 1.62 GHz the half period, 308 ps,
was shorter than clock to Q, so it passed there). Mended: each phase's flops take a release caught on the opposite
phase (rel0 relA on o4, rel2 relA on o6, rel4 relA on o0, rel6 rel2 on o2). fail_late moved with it (rel4 a period late).
FAIL 3b D=1 q 22.079 ps (mean 11.759, sd 3.440; line 4.000), D=2 36.490 (line 8.000), D=4 34.242 (line 16.000); o 0.000
(ideal). Mended: the stand-in's divider and pick widths sixteen times wider (mismatch as one over root area).
Stand-in now 852 transistors.
Cut after this run was seen, for time (recorded in revised_values): turn_bins 16 to 8 (turn 79 to 55 periods),
mismatch_instances_per_divider 3 to 2 (lanes 9 to 6 instances). Planned: 55 + 81.8 + 99.6 instance-periods,
estimated about 2030 s at the costs above for 794 transistors: still over 30 minutes. Second trial started about 12:10.
Unit tests on the desktop: 61, OK (skipped 1).

Measured: as quoted. Believed: the TSPC cause; the estimate. For: the report.

## 2026-12-10 12:29:22 -0700 | second trial: 2094 s, 11 PASS 7 FAIL; sixteen-fold widths taken back; --lower added; gate committed 8750e3d

Correction to the entry before: the second trial started at 11:52:30 (date), not about 12:10.
Run (aibox, env/run, one process, --ideal-standin --seed 1 --jobs 1, stand-in 852 transistors, reset mended, divider
and pick widths x16). Last lines "11 PASS, 7 FAIL, 4 report in 2094 s", "GATE F4: NOT PASSED". Runs: turn 410 s, steps
720 s, lanes_mm 964 s. PASS 1a 1b 1c (0.768 ps) 2a 3a D=1 (o 0.024, q 0.398 ps) 2b 4b. FAIL 3a D=2 8.326 ps (line
8.000), D=4 17.792 (16.000); 4a: no out-of-place edge now (the reset mend holds), but q0 first rose 5.65 to 5.75
periods after the release (limit 4); 3b D=1 q 7.016 ps (mean 6.548), D=2 28.235, D=4 47.384. Power 50 mW.
Believed: the reset inverter (logic width, not scaled) now drives six sixteen-fold flops' reset gates, a slow edge;
mismatch fell for D=1 only. Taken back to the first widths; the reset mend kept. Stand-in 852 transistors.
--lower KEY=VALUE added (nonlinearity or spacing line only, only looser; every line says LOWER; no verdict line;
two tests, two breaks). Desktop: unittest 63 OK (skipped 1); breaks.py "24 of 25 breaks caught (25 applied), on the
baseline of 62 tests passing twice" (rule c, Linux only, not caught on Windows). Committed 8750e3d (xp/ deleted).
Started at about 12:33: the stand-in's verdict run at the line on the committed gate (runs/pass1.txt). Booked B1094
to 16:30. From 14:30 every start goes through the lead's start gate.

Measured: as quoted. Believed: the slow reset edge. For: the report.

## 2026-12-10 13:05:32 -0700 | the stand-in at the line: 14 PASS 4 FAIL in 2063 s (3b, and 4b by a fault of the gate's, mended); the chain of kept runs started

Run (aibox, env/run, one process, gate 8750e3d, --ideal-standin --seed 1 --jobs 1, 852 transistors, first widths, reset
mended), 12:29:13 to 13:03:43. Last lines "14 PASS, 4 FAIL, 4 report in 2063 s", "GATE F4: NOT PASSED". Runs: turn 427 s,
steps 677 s, lanes_mm 959 s. PASS 0a 0b 1a 1b 1c (0.768 ps, line 6.000) 2a 3a D=1 (o 0.024, q 0.055; line 4.000) 2b
3a D=2 6.540 (line 8.000) 3a D=4 10.351 (line 16.000) 4a nominal (q0 2.57 periods after release, every edge in place)
and under mismatch (2.66 to 2.68), 3b o. FAIL 3b q: D=1 mean 10.783 sd 2.358, mean + 3 sd 17.858 ps (line 4.000);
D=2 31.603 (8.000); D=4 27.002 (16.000). FAIL 4b: "lane m1b's q5 (D=1) is -799.7 ps from lane m1a's plus the code
offset": the gate's fault. D=1 lanes run from time 0; an edge of a just after the release had its partner in b just
before it, outside the window, so it was matched to b's next edge. Mended (b's edges looked for a lane period either
side), with a test that reproduced it first (788.0 ps) and a break; committed c0ece38.
So the stand-in passes every check at the line but 3b (mismatch in its transistor dividers and pick). The pass branch
is to be shown at a LOWER line: phase_spacing_ui_pp_at_each_divider 0.1 (the line is 0.02), chosen after this run
was seen, from its worst, 0.0893 UI.
Chain started 13:07 (scratch GF4R/chain.sh; every step behind the start gate): unit tests and breaks.py in the image,
the LOWER run, fail_voice x2, fail_late_divider x2, fail_runt x2.

Measured: as quoted. For: the report.

## 2026-12-10 13:16:05 -0700 | the tests killed their own run in the image (a test of mine); mended f69b494; chain restarted

The chain's first two steps (unit tests, breaks.py, in the image, 13:05 and 13:06) ended with exit 137 and
"env-run: line 1: ... Killed" after 41 tests; a second try at 13:12 the same. Cause: my test of the generator's -I -B
replaced Popen with a fake whose pid was 0; generate() then ran os.killpg(0, SIGKILL) on Linux, which killed the test
runner's own process group, env/run's command with it (on Windows the call is skipped, so it passed here). Nothing
else was affected as far as I can see: the kill was inside my own container. Mended: the fake's pid is not 0 and
killpg is stubbed in the test; generate() kills a group only for a pid above 0. Committed f69b494. A first attempt
to hold env/run's input open (I took the kill for an input that had ended) deadlocked its step and was stopped; the
chain is back to the lead's exact command behind the start gate. Restarted at about 13:21.

Measured: the exit codes and messages quoted. Believed: the cause (killpg(0) is the only group kill in the code). For: the lead.

## 2026-12-10 14:29:36 -0700 | the chain on f69b494: tests and breaks clean in the image, controls made, the LOWER run; 4b still failed by the gate's fault, mended d674f5c; the chain run again on it

All on aibox through env/run, each start behind the lead's start gate, one process.
- unit tests in the image: "Ran 64 tests in 6.722s", "OK" (nothing skipped: rule c runs on Linux).
- breaks.py in the image: "baseline (the unbroken copy, run twice): 64 tests passed, 0 failed, 0 erred"; "26 of 26
  breaks caught (26 applied), on the baseline of 64 tests passing twice".
- fail_voice twice: "0 PASS, 1 FAIL, 0 report in 0 s", "GATE F4: NOT PASSED" (0a, the .meas); same under steady().
- fail_late_divider twice (--only 0,4a): steps run 205 s; FAIL 4a, "q2 rose -799.4 ps from its place ... it sits 6.00
  places after q0" (D=2); "2 PASS, 1 FAIL, 3 report in 205 s", "GATE F4: NOT PASSED"; same under steady().
- LOWER run (--lower phase_spacing_ui_pp_at_each_divider=0.1): 13:46 to 14:27, "LOWER 17 PASS, 1 FAIL, 4 report in
  1823 s"; turn 268 s, steps 562 s, lanes 993 s. Every check passed at the lower line but 4b, the same -799.7 ps
  fault: my mend of 13:04 covered an edge at the window's start; this one is at its end (a's last edge 2 ps or so
  before the run's end, b's partner after it). Mended: an edge of a whose partner could lie after the run's end is not
  compared; a test for it, a break of it. Desktop unit tests 65 OK at 14:29:19 (the last desktop test of the day).
  Committed d674f5c. The controls made on f69b494 are made again on d674f5c, as the kept runs must come from the final
  code. Chain restarted about 14:30: tests, breaks, LOWER, voice x2, late x2, runt x2; expected to end about 16:05.

Measured: as quoted. For: the report.

## 2026-12-10 14:42:16 -0700 | a breach of one-process: my stopped chain's last step ran beside the new chain for about six minutes

The chain I stopped at about 14:28 (TaskStop) did not end: its shell lived on and, behind the start gate (slot
start 14:30:00), started its next step, fail_runt (runt1), at 14:30. My new chain started its unit tests at 14:35:00
and breaks.py at 14:38:45 while that run went on until 14:40:45: two of my processes on aibox at once, about 14:35 to
14:40. Found at 14:41 when the old chain's runt2 claimed a slot; I killed the old shells (and those of the chain
stopped at 13:16, which had started nothing since) before runt2's slot began; nothing of theirs is running now.
The overlapping run was sent at 14:30, after d674f5c was committed, so it ran the final code: steps 639 s, FAIL 2b
("146 faults"), "GATE F4: NOT PASSED", as it must. Kept as a run of fail_runt (scratch runs/old/runt_overlap.txt).
Lesson: TaskStop ends the task's foreground, not a shell script's children; I now look for my shells by start time.

Measured: the gate log's starts and the chain log. For: the lead.

## 2026-12-10 15:54:52 -0700 | the chain on d674f5c done: tests, breaks, the LOWER run passes every check, the controls twice each; committed 339c13f; bookings released

All on aibox, env/run, behind the start gate (starts 14:35:00 to 15:43:45 in its log).
- unit tests: "Ran 65 tests in 6.939s", "OK".
- breaks.py: "baseline (the unbroken copy, run twice): 65 tests passed, 0 failed, 0 erred"; "27 of 27 breaks caught
  (27 applied), on the baseline of 65 tests passing twice" (the two lane-window breaks caught by their own tests).
- LOWER run (--lower phase_spacing_ui_pp_at_each_divider=0.1, seed 1), start 14:46:15: turn 389 s, steps 529 s,
  lanes 853 s; "LOWER 18 PASS, 0 FAIL, 4 report in 1772 s"; "LOWER (at LOWER lines, not the pass lines:
  phase_spacing_ui_pp_at_each_divider=0.1 (the line is 0.02); every check judged passed at them; no verdict)", exit 2.
- fail_voice 15:16 and 15:17: "0 PASS, 1 FAIL, 0 report in 0 s", "GATE F4: NOT PASSED"; same under steady().
- fail_late_divider 15:20 (288 s) and 15:26 (299 s): FAIL 4a; "GATE F4: NOT PASSED"; same.
- fail_runt 15:32 (640 s) and 15:43 (618 s), and the 14:30 run (639 s): FAIL 2b, 146 faults; "GATE F4: NOT PASSED"; same.
Kept: the first of each pair, and breaks.txt; MACHINES.txt says where. Committed 339c13f. gate_sha256 (gates/run's
algorithm, copied) 053684a51b080cc279c6d638713cc47d8f2026dfb6b3f4e67fa8a91543977620; pass_lines_sha256
6330a2f05100ff320fa9ec0ea7a054dce417620cbf31d38d68120c83ba0dd021. Tree about 10.0 MB. B1067, B1080, B1094 released.

Measured: as quoted. Not run: --long; the transistor rotator; any run at 1.62 GHz on the revised gate. For: the report.

## 2026-12-10 18:01:05 -0700 | GF4R2 begins (brief-GF4R2.md): the width sweep for C.1 on aibox; the mends of A, B, D, E, F, G written

GF4R2 is this session, the second revision round. Booked B1152 (aibox, shared, 17:35 to 19:00, OpenPHY/GF4R2).
A first start of the sweep was stopped at 17:35 before its slot (its start-gate shell killed by pid 42071; it sent
nothing). The sweep started 17:37:30 by the start-gate log: 3b alone (--only 0,3b) on the stand-in with its divider,
lane pick and buffer widths times 4, 16 and 64 (stubs/build.py 'ideal@k'; scratch stubs xp/x4.py ...), seed 1.
Factor 4 read: D=1 3.588 and 6.175 ps, D=2 14.331 and 17.873, D=4 19.704 and 15.328 (lanes run 925 s).
Written, not yet run in the image: the stop check (measure.stops) in 2a, 2b, 4a and the turn; 4b both ways with a
count; read_choices with kinds and ranges (CHOICE_RULES); the fastest-rate figures held to the spacing line; the
generator's output to its log, its group looked at, its timeout a FAIL of 0a; the seed printed after the generator;
deck bounds; 3b each instance and mean + 3 sd, N = 6; fail_runt renamed fail_edge_jumps; text of authority.json and
README. The desktop ran only single quick tests (each under 2 s) and one test file of 14 s (too long for the
desktop's rule; not repeated).

Measured: the sweep's factor-4 lines as quoted. For: the report.

## 2026-12-10 18:53:55 -0700 | GF4R2: the width sweep ends (no factor meets 3b); the tests in the image; the parent's-pipe test mended

The sweep (start 17:37:30, task end 18:28:26 by `date`): factor 16, lanes 1065 s: D=1 6.785 and 6.518 ps (mean + 3 sd
7.218, line 4.000), D=2 21.064 and 16.391 (28.642, line 8.000), D=4 34.824 and 28.309 (45.387, line 16.000); supply
power each 50.9, 46.4, 44.4 mW. Factor 64, lanes 1052 s: "FAIL 3b the spacing of m1a's q0..q7 at D=1 is not a finite
number (nan)", the same at D=2 and 4 (no lane clock edge in the window); power 162.4, 156.2, 154.6 mW. Last line of
each factor "3 PASS, 3 FAIL, ... report in ... s", exit 1. No factor meets the line; the gate stays unregistered.
B1152 released 18:35:01. Booked B1164 (18:36 to 19:00) and B1160 (19:00 to 21:15), aibox, shared, OpenPHY/GF4R2.

The card (in the image, 18:36): no lmin, lmax or wmax in sg13g2_moslv_parm.lib or sg13g2_moslv_mod.lib (grep -i,
nothing printed; in the mod lib only the instance lines 244 and 256 with l=0.36u). The l bounds are the gate's.

Tests on 9fc71b8 (throwaway copy, start 18:35:36, end 18:39:18): both runs exit 1; the harness: "baseline (the
unbroken copy, run twice): 110 tests passed, 1 failed, 0 erred: Ran 112 tests in 38.768s FAILED (failures=1)",
"BASELINE NOT CLEAN ... test_writing_into_the_parents_pipes_does_not_change_the_exit_code_or_the_last_...". Run alone
(18:41:25 to 18:42:51): the gate's exit code 2 held; the last line of standard output and standard error joined was
the parcel's "GATE F4: PASSED", because the test read the two through two pipes and joined error after output.
gates/run reads the gate through one pipe (stderr=STDOUT, gates/run line 804). Mended in 2cbe03c: the test reads
through one pipe as gates/run does and holds standard output's last line apart; README says what a two-pipe parent sees.
Tests on 2cbe03c (start 18:44:13): twice "Ran 112 tests", "OK" (47.8 s, 52.3 s), same names; the probe printed
"(pipe probe: fd 3: wrote; one pipe: the parcel's lines at [7, 12] of 21; two pipes: standard error holds them)".
The harness was still running at this entry.

Measured: as quoted. For: the report.

## 2026-12-10 20:03:21 -0700 | GF4R2: the harness on 2cbe03c (52 of 55); three tests added; the kept runs remade on 49d8a4e

Harness on 2cbe03c (start 18:44:13, end 19:23:30): "baseline (the unbroken copy, run twice): 110 tests passed, 0
failed, 0 erred: Ran 112 tests in 41.648s OK"; "52 of 55 breaks caught (55 applied)". Not caught: WF4-1 (the lane
window a lane period early: no test failed), "D: read_lines hands back the targets themselves" and "choices read whole
taken out" (only by tests that erred). Mended in 49d8a4e: LaneWindow.test_the_window_is_the_last_whole_lane_period;
Lower.test_lower_never_changes_the_targets_read reads its own copy of the targets and fails, not errs; each choice
absent fails by assertion on any exception. Five breaks of the deck's bounds added (60 in all).

Kept runs on 49d8a4e (throwaway copy, one start, 19:26:14 to 19:58:42): fail_voice 19:28:53 and 19:44:17, "0 PASS, 1
FAIL, 0 report in 0 s", "GATE F4: NOT PASSED"; fail_late_divider 19:28:54 (274 s) and 19:44:18 (259 s), FAIL 4a,
"2 PASS, 1 FAIL, 4 report in N s"; fail_edge_jumps 19:33:29 (648 s) and 19:48:38 (603 s), FAIL 2b 146 faults, the same
last lines. Each pair the same under steady() (10, 24, 24 lines). aibox's clock reads eight hours ahead of the desktop.
Tests on 49d8a4e (start 19:59): twice "Ran 113 tests", "OK" (39.5 s, 44.3 s). The test log on aibox was a file, and
the fake generator's ancestor/pipe modes opened the runner's fd 1 through /proc and emptied it: the log holds the
fake's line then NUL bytes, so the "same names" count (46 lines) is of what was left, not of every test. README states it.
The live count of the project's aibox bookings was 12 with mine (B1160) at 19:26; 11 without; started.

Measured: as quoted. For: the report.

## 2026-12-10 20:43:07 -0700 | GF4R2 ends: 60 of 60 breaks caught on 49d8a4e; kept runs committed in 47b4a6d

Tests and harness on 49d8a4e (one start, 19:59 to 20:42:15): twice "Ran 113 tests", "OK"; "baseline (the unbroken copy,
run twice): 111 tests passed, 0 failed, 0 erred: Ran 113 tests in 38.042s OK"; "60 of 60 breaks caught (60 applied),
on the baseline of 111 tests passing twice", exit 0. Kept: controls/fail_voice.txt, fail_late_divider.txt,
fail_edge_jumps.txt (first of each pair), breaks.txt, MACHINES.txt; committed 47b4a6d (no file the gate runs changed
after 49d8a4e: README and controls/ only). B1160 released 20:42:49. No registry entry: no control passes at the line.

Measured: as quoted. Not run: the whole verdict run at N = 6 (estimated about 65 minutes; no passing control to run
it on); --long. For: the report.

## 2026-12-10 23:16:53 -0700 | GF4R3: first two commits; tests on aibox

74eba82 (A, B, C, D mends and tests; breaks.py reads results by name) and 6c19ee4 (the import-path refusal passes
entries a path hook claims; README and authority.json text). First aibox test run on 74eba82 (23:11:58 to 23:13:07):
"Ran 130 tests", "FAILED (failures=13, errors=5)": every one from the refusal of the image's own sys.path entry
'__editable__.kqcircuits-4.9.14.finder.__path_hook__' (a relative entry a path hook claims), and two matches of the
Children scan on the one child started without -I. Mended in 6c19ee4; its run started 23:15.

Measured: as quoted from runs3/t1.txt. For: the report.

## 2026-12-10 23:48:13 -0700 | GF4R3: tests and 30 breaks on 4c337d7; 5535f4e started

One start 23:17:52 to 23:46:27 (B1226): tests twice, "Ran 132 tests", "OK" each; ngspice at /foss/tools/bin/ngspice,
its directory root's (drwxr-xr-x root root); breaks.py --only 48,49,55,57,60-85: "28 of 30 breaks caught by an assertion,
1 only by an error or a vanished name, 1 missed (30 applied); baseline 132 of 132 tests passing twice". Missed: 63
(numpy.random, imported at the head, imports secrets, base64, binascii and hmac itself: a void break, replaced). Erred:
80 (W5's bad cases stood after the loop and the good ones erred on refusal: mended). The kit probe (23:15 to 23:17):
kit_files hashes 5 files; 19 pulled in by .lib lines are not; all 24 and their directory read-only to uid 1000.
5535f4e: the mends; one start begun 23:48 (B1236 booked 00:30 to 01:15): tests twice, breaks 60-66 and 80, controls.

Measured: as quoted from runs3/b1.txt and t2.txt. For: the report.

## 2026-12-11 00:34:13 -0700 | GF4R3: tests, 8 breaks and controls on 5535f4e; kept runs committed in c3d78cf

One start 23:48:07 to 00:33:03 (B1236; B1226 and B1236 released 00:33:18): tests twice, "Ran 132 tests", "OK" each;
breaks.py --only 60-66,80: "8 of 8 breaks caught by an assertion, 0 only by an error or a vanished name, 0 missed (8
applied); baseline 132 of 132 tests passing twice", exit 0. Controls twice each, SAME under steady() each pair:
fail_voice byte for byte the kept run; fail_late_divider (278 s) and fail_edge_jumps (682 s) differ from the kept
runs only in 0b's line (885 of 897 and 840 of 852 differ as numbers, against 887 and 842 that changed as text) and the
times; kept as the new controls. Probe of Python's directories (00:33:21 to 00:33:51): 4 sys.path directories, 7943
walked, none writable by uid 1000. Not run: the whole harness (85 breaks) and the verdict run: the lead's.

Measured: as quoted from runs3/c1.txt and p1.txt. For: the report.

## GF4R4 (2026-12-11 02:42)

Started 02:26 on the lead's message; brief-GF4R4.md and WF4c-report.md read. Commits 913f3b2 (refusal of a start not isolated, the simulator's place part by part, PATH narrowed with a note, relative zips, namespace packages, five pair rules and one among three, tests and breaks for WF4c) and 7d154c2 (three rules of first_update_periods against --long's lead-ins; the kit-name case and break D.3 fixed). Booked aibox B1288 02:36 to 03:30 as OpenPHY/GF4R4.

Run 1 on 913f3b2 (desktop 02:37:02 to 02:41:30; aibox load 9.97 at start, 11.07 at end): tests twice, 153 of 154 passed each time; the failure was the new sg13g2_x case asserting the instance message where the subcircuit is refused at its definition. The harness stopped: BASELINE NOT CLEAN.

Measured: as quoted from r4_913f3b2/build/r4/all.txt. For: the fix in 7d154c2.

Run 2 on 7d154c2 (desktop 02:42 to 03:12:31; aibox load 10.82 at start, 8.06 at end): probe of Python's directories: 7943 walked, 0 writable directories, 0 writable .py/.pth/.so/.pyc files; tests twice, 154 of 154 OK each time; breaks 62 and 81-114: 34 of 35 caught by an assertion, 1 missed (62, the import-path refusal, now shadowed by the flag check), baseline 154 of 154 twice. Commit 52a071c adds a case where that refusal alone decides. Booked aibox B1303 03:13 to 04:40; B1288 released at 03:13.

Measured: as quoted from r4_7d154c2/build/r4/all.txt. For: the report.

Run 3 on 52a071c (desktop 03:13:35 to 03:51:49; aibox load 6.23 at start, 13.04 at end): tests twice, 155 of 155 OK each time; break 62 caught by an assertion (StartIsolated.test_an_isolated_start_whose_import_path_holds_the_tree_is_refused), baseline 155 of 155 twice; controls twice each, the same under steady(): fail_voice 0 s (byte for byte the kept run), fail_late_divider 256 s, fail_edge_jumps 678 s, both differing from the kept runs by the new simulator note line and times. B1303 released 03:52. Commit a8aeb19: controls, MACHINES.txt, README only. Report written at 03:52:53. Handed to the lead: the whole harness (115 breaks) and the verdict run on a8aeb19.

Measured: as quoted from r4_52a071c/build/r4c/all.txt and the steady_cmp output. For: the report.
