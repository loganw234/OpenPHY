# The gate of parcel F4: the phase rotator and the dividers

This directory is the lead's (drafted by GF4, revised by GF4R and GF4R2 on 2026-12-10, by GF4R3 that night, by GF4R4 on
2026-12-11 and by GF4R5 on 2026-12-21, on main b5a04b7, the last time after its verifier's reading). Parcel F4 builds
what must pass it and may not change anything here. A change to this directory is a seam commit.

Run it from the root of the repository, inside the tool image, on aibox:

```
OPENPHY_ENV_HOST=aibox python -I -B env/run -- python3 -I -B cells/rotator/gate/check.py --jobs 4
```

This is the command that judges `cells/rotator/generate.py`, and the one gates/run gives (gates/run starts it itself).
`--jobs` sets how many simulator runs go at once and nothing that is printed but the times. The last line is
`GATE F4: PASSED` (exit 0) or `GATE F4: NOT PASSED` (exit 1); anything else means it did not finish. **The exit code
alone does not tell a circuit from the gate's stand-in**: the control that must pass, the gate's ideal interpolator at
a line looser than the pass line, ends on the same `GATE F4: PASSED` with exit 0 (below, "The control that must
pass"); only its printed lines tell it apart, the two blocks of `WARNING: STAND-IN, NOT A CIRCUIT` and every other
line but the last beginning `LOWER`. The verdict rests on the default run, the **verdict run**, and on nothing else.
The build's files are left under `build/gate-f4/` and `build/sim/`.

- `--seed N`: the verdict run's questions (which codes, which octant boundaries, where in a period the reset is
  released and the strobe falls, the three mismatch seeds) are drawn from a seed. Without `--seed` the gate draws one
  from the operating system and prints it once the generator has run and its process group is gone (a generator could
  otherwise read it from the pipe the gate's parent reads, rule (c) below); `--seed N` asks the same questions again.
  The kept controls use `--seed 1`, so they reproduce to the byte but for the times printed. A parcel cannot know the
  questions before a run; it can run the gate many times, so the lead's deciding run draws its own seed.
- `--only 1a,2b,...` (or a check's number, `--only 4`): a part run. If a check fails it ends `GATE F4: NOT PASSED`
  (exit 1); if none fails it ends `(a part run: no verdict)` (exit 2). It runs only the simulator runs those
  checks need (below).
- `--long`: the first writer's full sweeps, at both ends of the band (1.25 and 1.62 GHz) and at 625 MHz (reported):
  all 256 codes of the turn at each, every octant boundary, 17 strobe places, 30 mismatch seeds, 6 reset places,
  larger steps. It **gives no verdict of its own**: it ends `GATE F4: NOT PASSED` if a check fails and `(the long
  run: no verdict of its own)` (exit 2) otherwise. Estimated by the first writer at about 31 hours with three runs
  at a time for his 1242-transistor pass stub (authority.json, run_time_why); never run whole. (Its reset run alone,
  `--long --only 4`, was run to its end on 2026-12-21, on the stand-in, with 4 reset places in place of 6: 1680 s with
  `--jobs 2`; until then it could only end on an error of the gate's.) It is the lead's to book.
- `--lower KEY=VALUE[,...]`: judges at a line looser than the pass line (`nonlinearity_turn_pp` or
  `phase_spacing_ui_pp_at_each_divider` only, only looser, and only a finite number). Every line it prints starts
  `LOWER` (but the stand-in's warning, in a run with `--ideal-standin`), its last line is not a verdict, and it exits
  1 if a check fails, 2 if none does; an error the gate does not expect ends it on `LOWER GATE F4: NOT PASSED`, exit 1.
  One command alone ends otherwise: the control that must pass (below, "The control that must pass"). **It is a
  departure from PLAN**: PLAN section 6 gives a pass line as a parameter to F1's gate only ("For F1 only, the gate takes
  its pass line as a parameter"); the revision brief allowed it here, and the owner accepted the one control that rests
  on it on 2026-12-21, on a condition (same section).
- `--work PATH` names another generator (the stubs use it), `--profile PATH` another profile (the default is
  `profiles/ihp-sg13g2.json`), `--jobs N` the number of simulator runs at a time (1 to 16, one thread each; default 1),
  `--ideal-standin` offers the gate's ideal interpolator to the netlist. That last flag is for the gate's own stubs: with
  a `--work` outside `cells/rotator/gate/stubs/` the gate ends on a FAIL that says so. Every run given it begins and
  ends with a warning, `WARNING: STAND-IN, NOT A CIRCUIT` (below, "The stand-in's warning"). **`GATE F4: PASSED` in a
  run given `--work` or `--profile` is that generator's and that profile's**, not `cells/rotator/generate.py`'s on
  `profiles/ihp-sg13g2.json`: a claim that rests on such a run names both. gates/run gives neither to the parcel's run.

The pass lines are in `spec/targets.json` under `pass_lines.F4`, read once and whole: every key the gate knows is
listed in check.py (`LINE_KEYS`) with its shape, and a key absent, of another shape or unknown ends the gate on a
FAIL line naming it. A number is never a bool. `rotator_bits` must be 8 and `dividers` 1, 2 and 4. The figures of
`phase_spacing_ps_pp_at_fastest_rate` are held to the spacing line: at each divider, ps must be
`phase_spacing_ui_pp_at_each_divider` x 1000 / `line_rate_gbps` to 0.01 ps (spec/budget.py's own arithmetic), at a
rate 4 f / D that the band gives; if the two differ the gate stops on a FAIL naming the key. `authority.json` holds
the sources (with their hashes), the unit arithmetic, the lines the gate proposes, and every choice of stimulus and
measurement under `gate_choices`. Every choice the code reads, and no other, is listed in check.py (`CHOICE_RULES`)
with its kind (a number is finite and never a bool; a count is a whole number) and its range, with a reason for each
end; `turn_bins` must divide 256 and `mismatch_instances_per_divider` be even. A choice absent, of another kind, not
finite or out of its range ends the gate, before anything is run, on a FAIL line naming it and the reason. Twelve
pairs of choices, and one rule among three, are held to each other in the same way (check.py, `PAIR_RULES` and
`MORE_RULES`; a FAIL line names the keys, their values and the reason); other pairs of choices are not held.
The twelve: `strobe_high_share` at most `code_hold_share` (the strobe falls before the code may change);
`first_update_periods` at most `turn_lead_in_periods` (the turn's first update comes at the lead-in's end, which may
not be before the first update); `reset_quiet_after_assert_periods` + 1 at most `steps_reset_hold_periods` (the quiet
look in reset is a period at least); `turn_release_periods` + 1 at most `turn_lead_in_periods` (the turn's reset is
released a period at least before its first code); `code_setup_share` + `code_hold_share` below 1 (the steady
window leaves part of a period for the bits to change); and for `--long`: `reset_quiet_after_assert_periods` + 1 at
most `reset_hold_periods`; `release_offset_periods` + 1 at most `runt_lead_in_periods`, and at most
`spacing_lead_in_periods`; `reset_latency_periods_max` + 1 at most `reset_run_periods`; `first_update_periods` at most
`lead_in_periods`, at most `runt_lead_in_periods` and at most `spacing_lead_in_periods` (each of --long's runs
makes its first update at its lead-in). The rule among three:
`code_setup_share`, `code_hold_share` and `stimulus_edge_ps` must leave room for the eight bit changes, each an edge
long, in a period at 1.62 GHz and in the three quarters of a period before the first strobe (8 x edge at most
(1 - setup - hold) x 617.28 ps and (0.75 - setup) x 617.28 ps; deck.code_sources). Should the code bus still not
be buildable, the error names those choices. Pairs found by WF4c and not held, each taken as it is: a run with
any of them prints the same lines as with other values, judged at them (none of these was run):
`release_offset_periods` with `lead_in_periods` (--long's walk holds no reset, so the first is not read there);
`max_step_ps` with `stimulus_edge_ps` (a longer step makes the measures coarser: "Notes on the simulator" below,
against 1 ps steps code-to-code steps differ by 0.02 ps at most at 4 ps and 0.28 ps at 10 ps); `runt_share_of_period` with `interval_tolerance_share` (two measures of
different things); `walk_half_codes` alone at its end (a walk of 32 steps); `mismatch_sigmas` with
`mismatch_instances_per_divider` (any count of two or more, any factor in the range); `lanes_offset_codes` with
`reset_lane_offset_codes` (the offsets of two different runs). Values changed in the revisions are in `gate_choices.revised_values`, each with what it was and why.

## The verdict run: 5 Gb/s, and what the cut costs

The owner's word is "Try for 5Gb/s, accepting 2.5 if unable" (PLAN section 5); the cell parcels are judged at
5 Gb/s at the slow corner. 5 Gb/s is D=1 at 1.25 GHz, and its divided rates (2.5 and 1.25 Gb/s) run the rotator at
the same 1.25 GHz with D=2 and 4. So the verdict run is at 1.25 GHz (`verdict_frequency_ghz`), the low end of
`band_ghz`, with D = 1, 2 and 4. Five simulator runs, one thread each, `--jobs` of them at a time:

| run | instances | what is asked (drawn from the seed) | checks |
|---|---|---|---|
| turn | 1, D=1 | one code in each of 8 bins of 32 codes, in rising order, each reached by one update and held H periods; then a +1 walk of 8 steps across a drawn octant boundary (0 is the wrap 255 to 0) | 1a 1b 1c 2a 3a (D=1) |
| steps | 2, D=2 and D=4 | reset released at a drawn place in a period, after the declared settle (below, "The code bus and the reset"); the code at a drawn value; then the declared steps (1 and the largest), back and forth across a drawn boundary, each segment after the declared settle of the jump to its boundary (below), the strobe at 3 places across the period, the first place drawn | 2b 3a (D=2, 4) 4a |
| lanes, three runs: D=1, D=2, D=4 | 6 each, every transistor varying; each run under a drawn mismatch seed of its own | one reset at a drawn place, after the declared settle, the same in the three; the even instances at a drawn code, the odd ones 2 codes later (each pair is two lanes) | 3b 4a (D=2, 4) 4b |

H = max(declared update interval, ceil(settle + 1.5)) periods. With `--only`, the turn runs for 1a to 1c, 2a, 3a;
the steps for 2b, 3a, 4a (its step segments only for 2b); the lanes for 3b, 4b.

Time, measured on aibox in the image (the ideal stand-in, 852 transistors, seed 1, `--jobs 4`): the run kept now of the
control that must pass, printed by the lead's serial whole run of the cells seam on 2026-12-25 (controls/MACHINES.txt),
took 851 s by the gate's own count (turn 332 s, steps 518 s, lanes 737, 732 and 783 s; load not recorded). The run
kept before it, GF4R5's in a copy of the merged tree on 2026-12-22, took 925 s (00:16:06 to 00:31:32 desktop time,
load 2.75 and 5.82; turn 364 s, steps 560 s, lanes 794, 793 and 854 s). Five whole runs before that took 1023, 1256,
958 and 1178 s (2026-12-21; no file kept here holds their times; the first with a turn three periods shorter) and
987 s (the run kept before GF4R5's, on b03bab2, 2026-12-21). So 14 to 21 minutes; aibox was shared, and the spread is
its load. (This file gave the first of those as 04:17:20 to 04:34:36, which
are 1036 s apart: those were the times of the desktop's command, and the 13 s more are the copy to aibox, the
container's start and the copy back.) With `--jobs 1` it would take about the sum of the five simulator runs' times,
3102 s on the figures of the run kept now, 3365 s on GF4R5's of 2026-12-22 and 3598 s on the run kept before that
(not run whole). A rotator of N transistors takes roughly
N / 852 times that. The planned lengths, for the stand-in's declaration (an update a period, steps of up to 2 codes,
settled 1.5 periods after the strobe), are 58 periods x 1 instance (turn), 40.33 to 42 x 2 (steps: 40.33 periods, plus
the drawn release, 0 to 1 period, plus two thirds of the drawn strobe place, 0 to 0.67) and 16 to 17 x 6 for each of the
three lanes runs (16 periods plus the drawn release); printed by the code's own plans at both ends of each draw,
2026-12-21. A cell that declares a settle above 1.5 periods has its reset released up to 3 periods later in the steps
and lanes runs, and those runs as much longer ("The code bus and the reset", below; GF4R5's second round of mends).
Until GF4R5 the lanes were one run of 18 instances under one seed, which alone was longer than the other two together;
they were parted so that they can run beside each other. 3b's rule is the same: the six of a divider are still six under
one seed, and o at D=1 is still judged over all 18, now under three seeds.
The first writer's default (27 runs) was estimated at about 8 hours with three runs at a time; it is gone,
replaced by the verdict run. `--long` is the first writer's `--long` (85 runs, about 31 hours).

What the cut costs, against `--long`. The verdict run **cannot see**:

- **The band's upper end.** Nothing at 1.62 GHz is judged (rates above 5 Gb/s: 5g4, 6g0 and their divided rates).
  There every line in ps is tighter (spacing 3.086, 6.173, 12.346 ps; nonlinearity 4.630 ps) and the stand-in's
  D=2 lanes measured 5.582 ps against 6.173 before their last mend (the old gate's part run at 1.62 GHz, aibox,
  2026-12-10 about 10:38 to 11:00, ledger GF4.md 11:00:11; 746 transistors). `--long` runs it; it gives no verdict.
- **Codes not drawn.** 1c is the peak to peak over 17 codes (8 drawn, one in each bin of 32, and the 9 of the
  walk): a sample of the turn, so a deviation narrower than a bin can lie between the codes drawn, and the figure
  is a floor of the turn's. 1a is held on the 8 steps of the walk on each output: a step that falls anywhere else
  is not seen. Each run draws anew, so a parcel cannot place its faults between fixed codes, but one run can miss
  them.
- **Boundaries and places not drawn.** One octant boundary for the walk and one for the steps (the wrap from 255
  to 0 is drawn one run in eight); 3 strobe places (a runt that happens only between them is not seen); two
  release places (one in the steps, one in the lanes).
- **Spacing at other codes.** At D=1 the spacing is taken at all 17 codes of the turn; at D=2 and 4 at one code
  without mismatch and at two codes (a and a+2) under it.
- **Three sigma, from six.** 3b passes only when each of the six instances' peak to peak is within the line and
  the mean plus three sample standard deviations (ddof 1, `mismatch_sigmas`) of the six is too (o: of all 18).
  With six, the sample sd lies within about 0.48 and 1.49 times the true one at 90 percent confidence (chi-squared,
  five degrees of freedom). At three sigma and six instances the first rule is implied by the second (the largest
  of N lies at most (N - 1)/sqrt(N) sample sd above the mean, 2.04 at six); it is held for a choice of fewer sigma.
  The pairs of a divider sit at two codes (a and a + 2): spacing that changes with the code between them is
  counted as mismatch. How often a design passes, by its true mean + 3 sd over the line (k), from
  `tests/mc_3b.py` (a Monte Carlo of the rule as coded: each instance's figure normal with the sd/mean given; 20000
  draws a cell, seed 20261210, run on the desktop 2026-12-10 17:58, under a second):

  | instances | sd/mean | k = 0.5 | k = 1.0 | k = 1.5 | k = 2.0 |
  |---|---|---|---|---|---|
  | 2 | 0.10 | 1.000 | 0.666 | 0.002 | 0.000 |
  | 2 | 0.25 | 0.999 | 0.668 | 0.186 | 0.027 |
  | 2 | 0.50 | 0.991 | 0.665 | 0.339 | 0.160 |
  | 6 | 0.10 | 1.000 | 0.579 | 0.000 | 0.000 |
  | 6 | 0.25 | 1.000 | 0.581 | 0.009 | 0.000 |
  | 6 | 0.50 | 1.000 | 0.569 | 0.058 | 0.004 |

  So at six a design at half the line passes, one at the line passes a little over half the time, and one 50
  percent over passes up to one run in seventeen when its spread is wide; at two (the value before GF4R2) one 50
  percent over passed up to one run in three. `--long` runs 30 seeds at both ends of the band.
- **The room is per case.** At 1.25 GHz the spacing line is 4.000 ps at D=1, 8.000 ps at D=2, 16.000 ps at D=4
  (0.02 UI each); the nonlinearity line is 6.000 ps at every D (0.0075 of a turn). A figure's room is against its
  own case's line, never another's.

## The interface

The parcel provides `cells/rotator/generate.py`. The gate runs it as its own process:

```
python3 -I -B cells/rotator/generate.py --profile PROFILE.json --out DIR
```

and reads only `DIR/rotator.spice` and `DIR/rotator.json`. It runs it twice and requires the sizes to change (0b):
with the profile under test (`profiles/ihp-sg13g2.json`, parcel A's, unless `--profile` says otherwise), and with one
the gate makes from it in memory, a process that does not exist: every figure of `gate_delay_ps` and of
`chain_delay_ps`, at every corner, 1.5 times as long (`slower_profile_factor`), everything else as it is but for a
line of `notes` that says so. Size the transistors from either table, or both. `DIR` is a new empty directory, the
working directory is the root of the repository, there is no input, and the generator has 900 s.

The profile gives the generator the kit's name, the supply and the corners; what the gate itself takes from it is the
kit, the slow corner (process section ss, 1.08 V, 125 C) and the slow gate delay that 0b prints. What the gate needs
and the profile does not have comes from `authority.json` and `sim/kits.py`, not from the profile: the mismatch
section (`ss_mismatch`, the slow corner's section with `_mismatch` after it, sim/kits.py), and the load of each output
(20 fF at least, `least_load_ff`, assumed: no figure exists for F2's samplers).

`rotator.spice` holds subcircuit `f4_rotator` with these pins, in this order:

```
vdd vss i0..i7 c0..c7 upd rst d2 d4 o0..o7 q0..q7
```

- `i0..i7`: the eight input phases, i_k rising k/8 of a period after i_0.
- `c0..c7`: the code. A code step of +1 moves every output later by T/256, so 256 steps turn it once.
- `upd`: the strobe. The gate raises it at each update and holds it high T/4. The code is steady from T/4 before
  the rise to T/2 after it; outside that window the gate changes the bits one at a time, so a rotator that does
  not register the code on the strobe sees the codes in between.
- `rst`: high = reset. **Reset is the lane clocks' alone.** In reset every q is low; released, q0 rises first, within
  4 periods. The gate holds that order at D=2 and 4. At D=1 it takes also a q that follows its o through the reset (it
  is not looked at while rst is high); of q held low there it asks that q0 rise within 4 periods of the release and
  every other q within a period of q0, on either side: at D=1 a q that rises up to a period before q0 passes.
- `d2`, `d4`: at most one high. Neither: D=1, q_k is o_k. d2: D=2. d4: D=4.
- `o0..o7`: the rotated phases, o_k k/8 of a period after o_0. They run on whatever `rst` is. The gate looks at them
  from the release on, at every D, and not before (4a): each o's first rising edge within a period and 0.02 T of the
  release, every next one a period after the one before, give or take 0.02 T. So an o held low in reset and let go after
  the release passes only if it loses no rising edge that falls more than 0.02 T (16 ps) after the release and rises at
  its own places; let go more than a period and 0.02 T after the release, every o fails, for its first rising edge comes
  later than that; let go between a period and a period and 0.02 T after it, an o that rises at its own places passes
  exactly when its first rising edge after the let-go still comes within a period and 0.02 T of the release
  (test_gate.py `test_o_runs_on_whatever_rst_is`: o let go at their own rises from 0.01 to 2.7 periods after the release
  fail exactly where one lost a rise more than 0.02 T after it; no fault at 0.05, 12 at 0.3; at 1.004 lane b's o0, let
  go 0.05 ps before a rise of its own begins, 3.25 ps after a period, makes that rise, its edge 8.25 ps after the
  period, and passes, and the other 15 fail, 45 faults; from 1.005 that rise has begun before the let-go and is lost,
  and all 16 fail, 48 faults; GF4R5's third round of mends: this said every o let go a period or more after the release
  fails). The
  rule is unchanged: the interface asks that o run whatever rst is, and 4a holds that from the release with the
  tolerance of every interval (GF4R5's second round of mends; this said that every o started after the release fails).
- `q0..q7`: the lane clocks, of period D T, q_k k D T/8 after q_0.

`rotator.json` (the declaration), every key once, nothing else:

| key | meaning |
|---|---|
| `subckt` | `f4_rotator` |
| `pins` | the list above |
| `kit` | the profile's kit |
| `update_every_periods` | 1..8: the code may change once in this many oscillator periods |
| `largest_step_codes` | 1..32: the largest step the parcel claims to take without a runt |
| `settle_periods` | 0..4 (fractions allowed): periods after the strobe's rise by which the outputs are at the new code |
| `load_ff` | the load the outputs are designed for; the gate loads each o and q with the larger of this and 20 fF |
| `transistors`, `about` | optional, for the record |

A small example: `{"subckt": "f4_rotator", "pins": ["vdd", "vss", "i0", ... , "q7"], "kit": "ihp-sg13g2",
"update_every_periods": 1, "largest_step_codes": 2, "settle_periods": 1.5, "load_ff": 20.0}`, `pins` whole and in the
order above. What the netlist may hold is in the next section but one ("What the gate does about the parcel speaking
in its voice"): subcircuits of `X` lines only, each a transistor `sg13_lv_nmos` or `sg13_lv_pmos` (nodes d g s b, then
`w= l= ng= m=` as plain numbers with an ngspice suffix) or a subcircuit of the same file. `stubs/build.py` writes such
a file. A plain number is digits without a sign, a point only with a digit after it, an exponent if wanted and one
letter of f p n u m k if wanted: `0.5u`, `500n` and `5e-7` are taken; `0.5um`, `+0.5u`, `5.u` and `1meg` are refused.
`load_ff` must be above zero. The gate starts the generator with `-I`, which keeps the repository and the generator's own
directory off its import path: a generator that uses modules of the repository loads them by their path.

The code bus and the reset as the gate drives them (all in `gate_choices`): the strobe is high from time zero for
T/4 with the first code on the bus, so the parcel's registers start from a known code; the first update comes 1.5
periods or more after time zero; the code and its strobe are driven whatever rst is; d2 and d4 do not change
during a run. In the steps run, the lanes runs and `--long`'s reset run the first update (at `first_update_periods`,
1.5) gives the first code again with its strobe, and reset is first released after the settle the cell declares from
that strobe: at max(3, ceil(1.5 + `settle_periods`)) whole periods (3 is `steps_reset_hold_periods`, and
`reset_hold_periods` for `--long`) plus the place in a period (check.py `settled_by`). So a cell that is at its code
within the settle it declares is at it when 4a starts to look, and a cell that declares 1.5 or less, the stand-in
among them, is released where it was (GF4R5's second round of mends). Until then the release came at 3 periods and
the place whatever the cell declared, and a cell that declared up to 4 could still be moving its edges toward its
first code after it, and 4a failed it (tests/fakesim.py's such cell, moving its edges 40 ps a period until its
declared 4 periods are up, fails 4a with the old release: tests/breaks.py, 198 to 200). Of the two mends a
later release was chosen over 4a judged from the later of the release and the settle: 4a's rules (the latency, the
places, every distance) stay counted from the release, and the edges just after it are still looked at; the cost is
up to 3 periods more of reset in a run, for a cell that declares more than 1.5 (test_verdict.py
`ReleaseAfterTheDeclaredSettle`: a cell settling to its declared 4, from time zero or from that update, passes 4a at
releases across the period, and the same cell 3 periods later fails it).

What the declared settle moves, and what it does not (GF4R5's third round of mends). It moves: the first release in the
steps run, the lanes runs and `--long`'s reset run (above); in the steps run and in `--long`'s runt runs, the wait from
each positioning update (the jump to a boundary, which is not judged) to the steps after it and to the window 2b judges,
`runt_pause_periods` (2) or ceil(`settle_periods`) periods if that is more (check.py `after_jump`), so the jump is over
by the declared settle before the window opens (until then the wait was 2 periods whatever the cell declared, and a cell
that met a settle above 2 could fail 2b for a jump it was still making; test_verdict.py `JudgedAfterTheJump`: a cell at
its new code by its declared settle passes 2b at settles from 0 to 4, and one whose code takes effect 3 periods after
its declared settle fails it); in `--long`'s spacing runs, how long each code is held, `spacing_hold_periods` (9) plus
ceil(`settle_periods`) periods (check.py `spacing_plan`), so the window, which opens ceil(settle) + 1 periods after the
update and D periods more for a lane clock, holds a whole lane period at D=4 at every settle (until then it held 4 -
ceil(settle) periods there, and `--long`'s check 3 failed 3a and 3b at D=4 for every cell that declared a settle above
0, the stand-in's 1.5 among them; test_verdict.py `SpacingWindowWhole`. `--long --only 3` on the stand-in, run by GF4R5
in a copy cut to 1.25 GHz and 2 mismatch seeds, 2026-12-22: on e6912fb `FAIL 3a 1.25 GHz D=4 q: an output did not run in
a window` and
3b at D=4 `mean inf ps`; on bde88f4 3a at D=4 10.354 ps pp, passing, and 3b at D=4 finite, 43.193 ps mean + 3 sd,
failing at the pass line as at D=1 and D=2 (the stand-in fails 3b at the pass line in the verdict run too)); and, as
before, in the turn and in `--long`'s walks, how long each code is held (H = max(K, ceil(settle + 1.5))) and where the
phase is taken (from settle T after each update). It does not move the turn's release and lead-in
(`turn_release_periods`, `turn_lead_in_periods`), the release of `--long`'s runt and spacing runs
(`release_offset_periods`) or the lead-ins of those runs and of the walks (`runt_lead_in_periods`,
`spacing_lead_in_periods`, `lead_in_periods`): in those runs every window the gate judges opens after the declared
settle of the update before it. Nor does it move the steps themselves: inside 2b's window the updates still come K T +
T/M apart, so a cell whose settle is longer than that is judged on steps that overlap as they settle, by 2b's rule (no
edge moved more than a step). A cell that declares 2 or less, the stand-in among them, is judged in the steps run and
the runt runs as before; its `--long` spacing runs hold each code 9 + ceil(settle) periods where they held 9: 9 at a
settle of 0, 10 at a settle above 0 up to 1, 11 at a settle above 1 up to 2 (the stand-in's 1.5 among them).

## The checks

Every check is judged at the slow corner of the profile, process section ss, 1.08 V, 125 C (the lanes runs in
`ss_mismatch`). T is the oscillator period, UI = D T/4, a turn of the code is T. At the verdict run's 1.25 GHz, T =
800 ps and a code is 3.125 ps. Lines in ps are computed from `spec/targets.json` (see `authority.json`, `units`).

| check | run | what | line (key of `pass_lines.F4`; in ps at 1.25 GHz) |
|---|---|---|---|
| 0a | | the generator ran, its files are accepted (the allow-list below) | |
| 0b | | the sizes change with the profile: the transistors of `f4_rotator`, its subcircuits opened, are not the same set of (model, w, l, ng, m) on the two profiles, w and l compared as values, to a picometre, however they are written (what 0b does not show: below) | |
| 0d | | the 5 kit files the gate names to ngspice have the hashes they had before the generator ran | |
| 1a | turn | every +1 step of the walk, on o0..o7, moves the edge later | `steps`: monotonic |
| 1b | turn | every o and q (D=1) settled within the declared time: at each code, the last two rising edges between the settle time after its strobe and the next strobe agree within a quarter of a code. The hold leaves 1.5 periods there at least, so at some codes one edge alone falls there and nothing is compared; the passing line counts the pairs of an output and a code that were, and an output compared at no code fails | a quarter of a code (0.781 ps): the gate-writer's choice, no budget figure behind it (`settled_share_of_step_why`) |
| 1c | turn | nonlinearity: for each of o0..o7 (not q at D=1), the phase at each code less code x T/256, peak to peak over the codes measured; the worst output | `nonlinearity_turn_pp` 0.0075 turn = 6.000 ps |
| 2a | turn | the walk at D=1: no runt, no partial swing, no missing or extra edge on o0..o7, q0..q7, and none stops before the run's end | `runt_pulses`: 0 |
| 2b | steps | the declared steps across the drawn boundary, D=2 and 4: the same on every o and q, in each segment | `runt_pulses`: 0 |
| 3a | turn, steps | spacing without mismatch: the eight rising edges against output 0's plus k P/8, peak to peak; D=1 o and q at every code of the turn, D=2 and 4 q at the steps' code | `phase_spacing_ui_pp_at_each_divider` 0.02 UI: 4.000, 8.000, 16.000 ps |
| 3b | lanes | spacing under mismatch at each D: each of the 6 instances within the line, and their mean + 3 sample sd too (o over all 18) | the same |
| 4a | steps, lanes | the named state after a release (D=2 and 4): all lane clocks low in reset and none rising from 2 periods after the assertion; q0 rises first, within 4 periods; every q_k rises at q0 + k D T/8 + n D T within half a spacing; every q_k has risen within 1 lane period of q0; and every output (o; q at every D) goes on to the window's end with none of its rising edges missing and none extra: each comes a period after the one before, within 0.02 T, a divided q from its first after the release, an o from the release, a q at D=1 from the release or, held low in reset, from its start as the interface allows it | the named state (interface) |
| 4b | lanes | two lanes on one reset, the second 2 codes later, at D = 1, 2 and 4: each edge of the second lies at the first's plus 2 T/256, and each edge of the first at the second's less it, within a quarter of a spacing; and the two have the same count of edges over the span compared. The quarter of a spacing (25, 50, 100 ps at D = 1, 2, 4) is wider than the offset itself (2 T/256 = 6.25 ps): 4b shows that the two lanes come out of one reset in the same order and the same lane period, not that the second is 2 codes later; a lane that ignored its code, or moved the other way, passes 4b | the named state |
| 0c, 0e, 6b | (0c, 0e before any run) turn, steps | reported, never judged: what the declaration says (0c), the count of devices and the gate width drawn (0e), the power of one instance (6b); and before each line of 3b each instance's own figure and power | |

A runt: on an output, a high or low time shorter than a quarter of its own period, or a swing that crosses 0.3 or
0.7 of the supply and turns back before the other. Edge times are the 0.5 crossings. Between two rising edges the
time must be the period, plus or minus what the code may move it in one update, plus or minus 0.02 T; and so must
the time from a window's start to an output's first rising edge and from its last to the window's end (a quarter
period more there, for an edge still rising when the data ends), so an output that stops (or starts late) fails, by
name and time (`measure.stops`; GF4R2, WF4's F1). After a release (4a) the code stands still, and the rule is the same
with no move of the code in it (`steady_intervals`; GF4R5): until then 4a held a lane clock's edges to their places
modulo its period, and 4b one lane to the other, so an edge that every instance missed was seen by neither.
0.02 T (16 ps) is room enough for an honest first period of a cell at its code when reset is released, as one that
meets its declared settle now is ("The code bus and the reset", above): in the stand-in's steps and lanes runs (seed
1, 2026-12-21; the stand-in is at its code from time zero, and its release did not move) the first distance after the
release lay within 2.33 ps of the period on a divided q, 0.15 ps on a q at D=1 and 0.07 ps on an o, and every later
one within 0.1 ps. `--long`'s reset run goes through the same function: there each distance after each of its six
releases, for o and q at D=2 and 4, is held so.

Every judged figure passes one test for finiteness first: a figure that is not a finite number fails by its name,
and every vector read from a raw file is checked the same way before anything is taken from it. An error the gate
does not expect ends on a FAIL line of the gate's own (`the gate stopped on an error it does not expect: ...`,
escaped, cut at 400 characters), then `GATE F4: NOT PASSED`, exit 1; the traceback is kept in
build/gate-f4/stopped.txt. A must-fail control that stopped that way would not match its kept run.

The gate's own lines, that is every value that decides a verdict and is not in `spec/targets.json`, are in
`authority.json` under `gate_choices`: the shares that define a runt, an edge-interval fault, a settled code, a
reset order and two lanes alike (`runt_share_of_period`, `interval_tolerance_share`, `settled_share_of_step`,
`reset_order_tolerance_share_of_spacing`, `lanes_tolerance_share_of_spacing`), the levels, the latency and
up-by limits of the named state, the counts (bins, walk, strobe places, instances), the stimulus and the timeouts.
Constants that remain in the code, with their values: the escape and cut of printed text (2000 and 400 characters),
the snapping of coinciding phase-source corners (1e-3 ps), the first code change's place before the first strobe
(three quarters of a period); the band's top for the rules between choices (`T_BAND_TOP_PS`, 1000 / 1.62 = 617.28 ps);
3b's floor of two instances (`len(vals) < 2`: a sample sd needs two; read_choices
already holds `mismatch_instances_per_divider` to 2 or more); the run after a release, `reset_run_periods` =
`reset_latency_periods_max` + 4 (`reset_all_up_by_lane_periods` + 1) + 1 periods (the latency allowed, the D=4
lane periods by which every lane clock must be up and one more for the spacing, and one period); and in 4b, half a
lane period: an edge whose partner could lie less than half a lane period beyond the run's data, either end, is not
judged (its partner may not be in the data), and the count of edges is taken over the same span widened by half a
lane period each side. The three-sigma factor was a constant; it is `mismatch_sigmas` (3) since GF4R2.

## What the gate does about the parcel speaking in its voice

The parcel's netlist runs inside the gate's simulator run. So:

- The netlist is read as subcircuits only, against an allow-list (deck.py): blank lines, comments, `.subckt`
  (name and nodes, no parameters, not nested), `.ends`, and `X` lines that are either a kit transistor
  (`sg13_lv_nmos` or `sg13_lv_pmos`) with numeric `w l ng m mm_ok` or an instance of a subcircuit of the same file.
- Each transistor's values are held to what the kit's model card takes (deck.LIMITS, read in the image from
  sg13g2_moslv_mod.lib, the subcircuits at its lines 66 and 155): w/ng at least the card's wmin, 0.15 um, and at
  most 100 um (the gate's bound: the card gives none), compared in decimal as written, so that 0.15 um a finger is taken
  at every ng; l from 0.13 to 10 um (the gate's bound: neither
  sg13g2_moslv_mod.lib nor sg13g2_moslv_parm.lib holds an lmin, lmax or wmax, searched in the image by GF4R2);
  ng and m whole numbers 1 to 64 (the gate's bound); mm_ok 0 or 1 (the gate sets it anyway). `as ad ps pd` are
  refused: the card works them out from w and ng itself. So `w=1e3`, `w=0 l=0`, `m=1000000`, `m=0`, `ng=100000`
  and `as=1e9` are refused by name. Every other kit model (`sg13_hv_nmos`, ...) is refused as a model of the kit the
  gate does not take. **Area is not judged**: the gate prints the count of devices (m counted) and the total drawn
  gate width (w x m) on a `report 0e` line.
- Refused by name: every other dot-card (`.control`, `.include`, `.lib`, `.option`, `.param`, `.global`, `.meas`,
  `.print`, `.save`, `.ic`, `.nodeset`, `.end`, `.tran`, `.model`, `.temp`, ...), any device letter but X (so no
  sources and no behavioural devices), continuation lines, braces, quotes, `;`, `$`, `/`, backslash, any character
  that is not printable ASCII, a space or a tab (comments included), subcircuit, pin, instance and model names outside
  `[a-z_][a-z0-9_]*`, a subcircuit of your own named like a transistor the gate knows or beginning `sg13` (the kit's
  own names; the rule goes by those names and that beginning only), node names outside `[a-z_][a-z0-9_.[\]]*` (a node
  may hold `.`, `[` and `]`: `o1.x` and `o1[3]` are taken), node 0 or gnd, a subcircuit that uses itself, two
  subcircuits of one name. **Names to keep off, that the reader does not refuse**: 13 subcircuits of the kit that do
  not begin `sg13` stand in the 23 files the gate's decks reach (the four corner files its .lib lines name, and every
  file their .lib and .include lines reach): cap_cmim, cap_cmomf, cap_cmomi, cap_rfcmim, cparasitic, nmoscl_2, nmoscl_4,
  ntap1, ptap1, rhigh, rparasitic, rppd, rsil (listed by a script in the image, 2026-12-21). ngspice takes the kit's,
  not yours (tried with cap_cmim, cap_cmomf and cap_cmomi): the run stops on the simulator's error, which the gate
  prints as the FAIL of the run, not as a word on the name (WF4d's finding 5). The kit's whole model folder has 18 more
  such names, in files no deck of the gate reaches (dantenna, dpantenna, schottky_nbl1, isolbox, bondpad and the npn
  and diode subcircuits among them).
- The simulator never sees the parcel's text: `emit()` writes the netlist again from the accepted tokens,
  comments dropped. So text that ngspice would read differently from this reader (an end-of-line comment, a
  continuation, case, leading blanks, a title line) is either written out plainly or not at all, or refused. The
  tests in `tests/` show each case.
- The gate writes the models and the corner (through sim/spice.py), the supplies, the ideal source, the code bus,
  the reset, the loads, the analysis and the one `.control` block, which sets one thread, runs, and writes the
  raw file of the vectors the gate names.
- The gate reads figures only from that raw file. The reader refuses a missing or second Binary section, a
  header field given twice, a count of variables or points that does not match, a name it did not ask for or
  one given twice, a byte count that does not match, and time that runs backwards. It refuses a run whose log
  shows other than one transient analysis, and a run that stopped before its end.
- The generator runs as its own process (python3 -I -B), with no input (/dev/null), in a session and process group
  of its own. Its output goes straight to build/gate-f4/gen-<tag>.log, never to a pipe the gate reads; the gate waits
  for the generator's own process, with its timeout (`generator_timeout_s`), not for whatever holds its output open.
  Past the timeout it is stopped and the gate fails 0a by name; an exit code other than 0 fails 0a. When it has
  returned, every process still in its process group or its session (a process that left the group by setpgid
  stays in the session) is stopped and is a FAIL of 0a by name and pid. The gate reads only the two files it names.
- **Nothing a parcel's process can write is code to the gate** (GF4R3, WF4b's W1; GF4R4, WF4c's F2). The gate must be
  run as `python3 -I -B` (as above). Run as a script without `-I` it refuses: its first act, before it reads anything
  of the tree and before it imports anything (os and sys are in the interpreter before any script runs), is to ask
  `sys.flags.isolated`; if that is not 1 it prints a FAIL of 0a by name and `GATE F4: NOT PASSED`, exit 1
  (test_rule.py `StartIsolated`: plain `-B`, and `-P -B` with PYTHONPATH a relative zip, an absent relative directory,
  a link into the tree, `sim/..`, an empty entry, an absolute directory outside the tree holding an `argparse.py`, and
  the tree's parent, each refused; `-I -B` with PYTHONPATH set runs, the variable ignored). **What this does not
  refuse** (WF4d's findings 1, 2 and 9), all of it in the hands of whoever types the command and none in the parcel's:
  a start that is not the script's (check.py imported, or run by runpy or `-c`, is not asked for `-I`; nor is anything
  a `sitecustomize` does before the script); a start with `-I` and without `-B`, which is taken and judged as any
  other; `-X pycache_prefix=DIR`, which `-I` lets through, so that compiled files
  planted in DIR are run in place of Python's own (gates/run gives its own Python children such a prefix, a new
  directory of its own); and other flags that change what is printed or returned (`-i` leaves the exit code 0 after a
  FAIL, `-v` and `-X importtime` print after the last line, `-S` ends on numpy missing). Run the gate as written
  above, or through gates/run. **What the flag cannot refuse**: a module already loaded when the check runs (the
  interpreter's own start-up modules, and what a `.pth` file in Python's own site directories imports at start-up,
  which `-I` does not stop), and an interpreter that is not the image's (one that reports the flag without honouring
  it). Then the gate refuses (FAIL 0a, before it imports anything else) an import path that holds an empty entry, a
  relative entry read from files (a directory or a zip file, against the working directory; a relative entry another
  path hook claims, as the image's editable install does, passes) or an absolute entry in the tree as written or as
  its real path (`bad_path_entries`; test_rule.py `PathEntries`, each case where only one part decides, and
  `StartIsolated`, an isolated start whose path a wrapper gives a place in the tree, as written and relative). It
  changes `sys.path` nowhere. Its own modules and the tree's are loaded by path, compiled from their source each time,
  never from `__pycache__`: cells/rotator/gate/deck.py, measure.py, wave.py; sim/__init__.py, sim/kits.py,
  sim/phases.py, sim/spice.py; spec/__init__.py, spec/profile.py (check.py, `LOAD_FROM`), and check.py itself, run as
  the script. Every module of Python's own that the gate uses is imported at its head, before the generator, in every
  mode (a part run, the verdict, `--jobs`, `--lower`, `--long`). Before the generator starts, and again before the
  last line, a check looks at every module the process holds: one whose file lies outside Python's own directories
  (the absolute entries of sys.path outside the tree, as given and as real paths) and is none of the listed files, or
  a package without a file (a namespace package) any one of whose search places lies outside them, is a FAIL of 0a by
  name and file (test_rule.py `ForeignModules`; one place outside, alone, first, second or third). A module imported
  after the generator started, from Python's own directories, is named on a note line. **What the check cannot see**:
  a module with no file (built in, or made in memory) and no search path; a file linked from outside into
  Python's own directories, or a link inside them to a file outside (each is taken: one by its real path, the other as
  written; only the owner of Python's directories, root in the image, can make the second); code reached other than by
  import (a file the gate reads as data is never run); and a change to a file of Python's own directories, which the
  image's user cannot write today (see "Python's own directories, as checked" below; if that changes, a parcel's
  process can change what the gate imports).
- **The simulator** is the file `ngspice` that sim/spice.py finds on PATH when the gate loads it, before the generator
  runs, and starts by its own path (`spice.SIMULATOR`; a note line prints it: `/foss/tools/ngspice/bin/ngspice` in the
  image). So an `ngspice` the parcel's process puts on PATH later, wherever it stands there, is never run
  (test_rule.py `TheSimulatorStarted`: a PATH entry absent at the gate's start, made by the generator with an
  `ngspice` in it: the note line names the file found before; and one put first on PATH after the load: the simulator's
  child is started from the file found at the load, and the new entry is not in its PATH). Until GF4R5 the gate
  narrowed its own PATH to hold this; sim/spice.py of main holds it now, for every gate, and refuses more besides (its
  own docstring).
  Before the generator runs the gate also asks, in this order, of the file (its real path first when PATH
  finds a link), the directory holding it (as resolved through links, then as found) and every directory above,
  to /: is it writable by the gate's user; then, of the same places, is it the user's own (its owner can make it
  writable). The first such place fails 0a, named with what it is: "the file", "the file it links to", "the
  directory holding it", "a directory above it" (test_rule.py `SimulatorPlace`: a writable file in a directory that
  is not; a writable directory with a file that is not; a link in a directory that is not writable to a file that
  is; a directory that is not writable inside a parent that is; a PATH entry that is a link to a writable
  directory; and the image's own, which passes). The second pass, the user's own, has no case of its own: every
  place a test can make lies under a directory the user can write, which the first pass names. **What it does not
  see**: of a chain of links only the first and the file at its end are asked, not a link in between nor its directory
  (WF4d's finding 3); in the image every link of the simulator's chain is root's. The generator is started as
  sys.executable (an absolute path).
- Tests of planting: test_rule.py `PlantedCode`. It plants queue, heapq, secrets, base64, hmac and binascii (each
  printing a PASS line and the passing verdict and ending its process) at the tree's top and in the gate's
  directory, and runs a part run (`--only 0`), the verdict, `--jobs 2` and `--lower`, with no simulator on PATH (so
  no simulation is run); and it plants a compiled file beside each of the gate's own files and those of sim/ and
  spec/ it loads, with sitecustomize, usercustomize and a .pth at the tree's top and in the gate's directory, for a
  later run (`--only 0` and `--lower`). **What it does not plant or run**: optional module names (only those six),
  modules in sim/, spec/ or build/ (only the two places above), a run with a simulator, and `--long` (no run of
  `--long` was tried under planting).
- **Python's own directories, as checked** (GF4R4, in the image, run on 7d154c2, 2026-12-11 02:42 desktop clock,
  build/r4/pyprobe.txt of that run): the 4 directories of sys.path under -I, /usr/lib/python3.12, its lib-dynload,
  /usr/lib/python3/dist-packages and /usr/local/lib/python3.12/dist-packages; 7943 directories walked as uid 1000:
  0 writable, and 0 writable .py, .pth, .so or .pyc files in them.

The lead's rule (a)(b)(c), 2026-12-10:

- (a) Read first. authority.json, spec/targets.json, the profile (as bytes and as loaded; the slower one of 0b is made
  from those bytes) and the sha256 of the 5 kit files the gate names itself (the four of its .lib lines and the start-up
  file; not the 19 model files those four pull in: "0d's files", below) are read before the generator starts. The
  generator is given a fresh copy of each profile written from the gate's memory, not the file on disk. The 5 kit files
  are hashed again before the verdict; a change is a FAIL (0d). The gate reads nothing else from disk after the
  generator but the generator's two files and its own runs' raw files and logs.
- (b) Escape at the one place it prints: `shown()`/`out()` in check.py (`warn()`, the stand-in's warning, prints beside
  it and holds no text of a parcel's). Every character that is not printable
  is written as an escape and a line is cut at 2000 characters; standard error goes through it, marked
  `stderr:`; an error the gate does not expect is printed as one escaped FAIL line, cut at 400 characters (traceback in
  build/gate-f4/stopped.txt) followed by `GATE F4: NOT PASSED`. The generator's output is not shown, only kept
  in build/gate-f4/gen-*.log.
- (c) Close the gate's own process: on Linux `prctl(PR_SET_DUMPABLE, 0)` before the generator starts; if it fails the
  gate stops. Outside Linux the gate prints that nothing is closed. **What (c) closes**: /proc/<gate>/fd,
  /proc/<gate>/environ and debugger attach to the gate. **What it does not close**: every other process of the same
  user, the gate's parent and its ancestors among them. The generator can open /proc/<parent>/fd/N for any N; where
  that is a file, opening it to write empties it (seen in GF4R2's test runs on aibox, whose log was a file: the fake
  generator's line stood at its head, the lines before it gone). Its writes to the parent's own output (fd 1) do not
  reach the pipe the parent reads the gate from, and change neither those bytes nor the exit code (test_rule.py,
  `WhatTheParcelCanReach`, with the test as the parent). But a parent that reads the gate through a pipe holds that
  pipe's read end as one of its fds, and opening it through /proc opens the pipe itself: what the generator writes
  there is read by the parent as part of the gate's output, before the gate's later lines (the probe
  `test_writing_into_the_parents_pipes...` prints what it saw). It cannot change the exit code, or the last line of a
  pipe the gate writes to, which the gate writes after the generator's group is gone, unless a process has left the
  group (below). gates/run reads standard output and standard error through one pipe (`stderr=subprocess.STDOUT`, in
  its `run_one`), so there the gate's line is last. A parent that reads the two through two pipes and shows standard
  error after standard output shows the parcel's lines last: the test's first version did, and failed on aibox at
  18:37 (GF4R2) with `GATE F4: PASSED` as the last line of the two joined, exit code 2 unchanged; the test now reads
  as gates/run does, and holds standard output's last line apart. gates/run compares a run's whole output and its exit
  code, so such a line makes a must-fail control's run differ from its kept run, and cannot turn a NOT PASSED into a
  PASSED exit code. What a process of the parcel's writes there itself passes through no escape of the gate's: it can
  hold any words, those of the stand-in's warning among them.
- Tests: tests/test_rule.py (a fake generator, tests/fake_gen.py, that puts a line feed, a carriage return and
  a form feed followed by PASS lines and the passing verdict into a JSON key; that writes to /proc/<gate>/fd/1;
  that rewrites the profile, authority.json and spec/targets.json; that writes through its gate's parent's
  fd 1 and into its pipes; that leaves a child running in its group; that runs past its timeout).
  tests/breaks.py takes each part out in a copy of the gate and shows a test fails.
- What a parcel's text can print in ngspice's output: nothing of a measurement's form. The netlist has no
  dot-card but .subckt/.ends, no device but X, no parameter text but numbers, and names are `[a-z_][a-z0-9_.[\]]*`;
  `echo`, `shell`, `print` and B, E, ... lines are refused (tests: `test_lines_that_print_or_run_a_command`). The
  gate does not take measurements from ngspice's log at all, only from the raw file it names.
- `stubs/fail_voice.py` writes a netlist with a `.meas` and a `.print` of a passing figure; it fails at 0a for
  the `.meas` card.

What it cannot stop: a circuit built to behave well only under exactly this stimulus (for example one that detects the
gate's update pattern); the generator doing, while it runs, anything a Python process of the same user in the image
can do: write into the repository (sim/, spec/, the gate's own code before a later run; the gate's own modules are
already loaded and its files read, but a later run of any gate would see the change: a later direct run of check.py
reads check.py, deck.py, measure.py, wave.py, the sim/ and spec/ files above, authority.json, the profile and
spec/targets.json from the tree as they then stand, so a generator that rewrote check.py owns every later direct run;
gates/run compares the hash of a registered gate's directory with the registry's before each step, and says when a run
changed the tree), or start a process that leaves the generator's session (by starting a session of its own, setsid;
one that only leaves the process group by setpgid is found by its session) and so outlives it, which can later rewrite
a deck, a raw file or a log under build/ between the gate writing it and reading it, or write into a stream held by a
process above the gate (the parent's pipe, above). Running the generator in a container of its own, with the
repository read-only, would close the first two; that is env/run's to give, not this gate's.

## Notes on the simulator (measured 2026-12-09, aibox, ngspice-47 in the image)

- Threads: ngspice runs several OpenMP threads by default (about 7 of 12 cores, 735 percent). `set
  num_threads=1` in `.control` holds it to one (99 percent); `OMP_NUM_THREADS=1` from outside does not;
  `OMP_THREAD_LIMIT=1` from outside does; `OMP_WAIT_POLICY=passive` alone does not. The raw data was the same to
  the bit in every case. The gate's block sets one thread.
- `run` in `.control`: with a `.meas` in the deck, `run` inside `.control` makes the analysis run twice (case A:
  2 analyses, the `.meas` printed twice). A deck with no `.meas` and no `.print` whose block runs and writes runs
  once (case E). The lead's block with no `run` and a `.print` runs once but prints 6 digits (0.1 ps at 20 ns)
  unless `set numdgt=12` (case B, D); `.print` of 21 vectors over 2 ns is a 1.2 MB log (case F). The gate's decks
  are of kind E, the parcel cannot add a dot-card, and the gate refuses a run whose log does not show exactly one
  "Initial Transient Solution".
- Breakpoints: sim/phases.py writes PULSE times rounded to 1e-6 ps; corners of two phases that should coincide
  fall 1e-6 ps apart, and ngspice stops there ("Timestep too small", 740.74 ps at 1.62 GHz). The gate writes the
  same source as PWL with coinciding corners given one value (check.phase_sources).
- Step: max step 4 ps; against 1 ps, code-to-code steps differ by 0.02 ps at most (10 ps: 0.28 ps).

## What the gate cannot see, and who does

The cut run's limits are listed above ("The verdict run"). Beyond them:

- **Extracted layout**: schematic only, as the brief asks; the margin of D13 is applied to no line. Who sees it:
  round 2.
- **The real oscillator**: the ideal source of sim/phases.py (edges a tenth of the period, exact spacing) stands in
  for parcel F1's ring; the ring's own spacing error is not added. The ideal source has no output resistance, so the
  rotator's input load on the ring (the capacitance of its i0..i7, and what that does to F1's spacing and swing) is
  neither seen nor reported. Who: the lead's seam test with F1's ring.
- **Corners**: the slow corner only, and mismatch at it; no temperature or supply sweep. Who: nobody in round 1.
- **The load**: each output is loaded with the larger of the declared load and 20 fF (`least_load_ff`, assumed:
  no figure exists for four samplers of F2). Who: the seam test with F2's sampler.
- **Steps larger than declared, updates faster than once a period, a strobe shorter than T/4**: not judged; larger
  steps are reported by `--long` (6c); the bus cannot carry the other two.
- **The declaration itself is held to no line.** `update_every_periods` (K) and `largest_step_codes` are only
  reported (`report 0c`) and used to drive the runs: a parcel that declares an update every 8 periods, or a largest
  step of 1, is judged only at what it declares; whether that serves the loop (parcel F2's sampler, parcel M) is
  not this gate's to say. Who: the lead's seam test.
- **Updates at exactly K periods apart in the steps run.** The steps run (2b) moves the strobe across 3 places in
  the period, so its updates come K T + T/3 apart (check.py `steps_plan`: `t += K * T + T / M`), never exactly
  K T; the turn run's updates come at least H >= K periods apart. A rotator that fails only at exactly one update
  every K periods is not seen. Who: nobody in round 1.
- **Runts at D=1 under the declared largest step**: the steps run watches D=2 and D=4 (o0..o7 in both); q at D=1 is
  watched only in the +1 walk.
- **The jump to each drawn code**: one update of up to a whole turn, not judged for runts; only its settling (1b).
- **Falling edges' spacing, duty cycle, jitter and noise**: only rising edges are placed; a high or low time is
  judged only against a quarter of the period (a runt).
- **A change of D while running**: d2 and d4 are fixed for a run.
- **Reset asserted again while running, and metastability**: each run asserts rst once, from time zero, and
  releases it once at a drawn place; a second assertion is not tried, and a release that lands on a flop's
  sampling edge is resolved by the simulator's arithmetic, not by a model of metastability.
- **Supply noise and coupling between instances**: each instance has an ideal supply of its own.
- **Power** is reported, not judged; it is one instance's supply current, dividers and input buffers included.
- **Verilog**: F4 has none; a parcel that brings any is refused (the netlist holds only subcircuits).
- **A circuit built to pass this stimulus only** (one that detects the gate's update pattern): the drawn questions
  narrow it; the lead's verifier, reading the parcel's generator, sees it.
- **A process of the parcel's that outlives its call.** Any process still in the generator's process group when it
  returns is stopped and fails 0a by name; the gate does not wait on anything that holds the generator's output.
  A process that has left the session (a session of its own, setsid) is not seen; one that left only the process
  group (setpgid) is found by its session, stopped and named (test_rule.py,
  `test_a_process_that_left_the_group_by_setpgid...`). It can still write under build/ (a
  deck, a raw file or a log between the gate writing it and reading it: the kit files are hashed again before the
  verdict, 0d, build/ is not), and write into a stream held by a process above the gate, the parent's pipe among
  them (rule (c) above), after the gate's last line too. Who sees it: the lead's verifier, reading the parcel's
  generator for anything that starts a process (the lead's finding of 2026-12-10, shared by every gate).
- **A whole-period slip at D=1.** At D=1 there is no divider and no lane order: o and q are placed against o0 and
  q0 and against their own last edge, modulo the period. Whether an output one whole period late against another
  (the same edges, T later) is told apart has not been checked: no test or run of this gate tries it. Who: the seam
  test, where F2's sampler sees which edge it takes.
- **What 0b does not show.** 0b holds only that the sizes differ, as values, at the slower profile: not that they
  grow, not by how much, not that the change follows the profile in any sense. A generator that changes one
  transistor's width by one nanometre, either way, or adds a transistor, passes 0b. The two circuits are compared as
  sets: the transistors of `f4_rotator` with its subcircuits opened, each as (model, w, l, ng, m), w and l in whole
  picometres; the number printed is how many of one have no equal in the other, the larger of the two ways round. So a
  size written another way (`0.5u`, `500n`, `5e-7`), another order of the lines, other names, or the same circuit written
  flat are no change; one transistor resized, added or taken away, or of another model, counts one, and in a subcircuit
  used three times three; two transistors that trade their sizes count nothing; and a subcircuit nothing uses is not
  looked at (test_gate.py `SizesFollowTheProfile`, each of these by itself; test_rule.py `SizesThroughTheGate`,
  through the whole gate). The line counts them out of the larger of the two circuits. **It fails honest generators
  too**: one whose sizes all come out at the least width on both profiles, and one that sizes from the ratio of two
  corners (the slower profile is as much slower at every corner). And a generator that draws its sizes at random
  passes. Until GF4R5 the sizes were compared line by line as floats, and a size written another way
  counted as a change. A size that is not a plain number never reaches
  0b: the netlist reader refuses it first, on either profile (test_rule.py `NotANumberThroughTheGate`). Who: the
  lead's verifier, reading the generator.
- **0d's files.** 0d hashes the files the kit's .lib lines name (cornerMOSlv.lib, cornerMOShv.lib and the
  resistor and capacitor corner libraries, cornerRES.lib and cornerCAP.lib, sim/kits.py) and the start-up file
  (.spiceinit): 5 files. Their .lib and .include lines pull in 19 model files (sg13g2_moslv_mod.lib, its _parm,
  _stat and _mismatch among them) that 0d does not hash. It is safe today because all 24 files and their directory
  are read-only to the image's user, uid 1000 (WF4b, its func_probe section 8; checked again by GF4R3 in the image
  on 2026-12-10, 23:17 desktop clock, by os.access on each file and directory, following the .lib and .include
  lines from the 5). If the image's kit ever becomes writable, 0d
  must follow the .lib and .include lines.
- **The start-up file of each run.** sim/spice.py reads the kit's start-up file (.spiceinit) once, when the gate loads
  it, and takes it only if its sha256 is the one env/kits.json pins. Each run gets a new directory of its own (under
  /tmp in the image, a name nobody can work out beforehand) with the deck and a copy of those bytes; sim/spice.py
  looks at the directory before the simulator starts and after it ends, and a file more, or a change to either of the
  two, is a named error of the run. A process that left the generator's session (setsid, above) could still change a
  copy and put it back between the two looks. The kept copy under build/sim/, with the raw file the gate reads, is not
  watched. Who: the lead's verifier, reading the generator.
- **A zombie of the generator's** (a child that has ended and was not waited for) is not flagged: only processes
  still running in the generator's group or session are named.
- **`--long` under planting**: no run of `--long` was tried with planted modules (test_rule.py `PlantedCode` runs a
  part run, the verdict, `--jobs 2` and `--lower`).
- **Mismatch is as the kit models it.** Under mismatch every transistor carries mm_ok=1 (the gate sets it) and the
  kit's *_mismatch section varies what sg13g2_moslv_mod_mismatch.lib varies, by its amounts; which parameters vary,
  and whether the kit's figures match silicon, is the kit's and is not checked by the gate. Who: round 2, with
  silicon or the foundry's own data.
- **The lines are allotments, not measurements.** Every line in ps comes from spec/targets.json, which is the
  budget's allotment to F4 (spec/budget.py): the gate judges against it, and does not show that a rotator within it
  closes the link's budget with the other parcels' figures. Who: the lead's budget and seam test.
- **A constant delay of every output.** Every check places an output against output 0 or against its own last
  edge; only q0's latency after a release is bounded (4a, `reset_latency_periods_max`). A rotator whose every o and
  q lags the source by the same time, however long, passes. Who: the seam test with F1's ring and F2's sampler,
  where the loop takes up a common delay.
- **Spread-spectrum modulation of the input clock** (row F4's 6.6 MHz repeat): the ideal source runs at one fixed
  frequency. Who: parcel M's model and the seam test.
- **One kit.** deck.py takes the transistors of ihp-sg13g2 only (`sg13_lv_nmos`, `sg13_lv_pmos`); a netlist of
  another kit's devices is refused. Who: the lead, if a second kit is ever taken.
- **`--seed` on the command line.** When the gate is run with `--seed N`, the generator can read N from
  /proc/<gate>/cmdline (readable though the gate is not dumpable) and so know the questions before the runs that
  ask them. Without `--seed` the gate draws the seed from the operating system before the generator runs and holds
  it in its own memory, which the generator cannot read (rule (c)); it is printed only on the gate's own output.
  The kept controls give `--seed 1`, so the stubs could know it. Who: the lead, by giving no `--seed` in a deciding
  run.
- **Area.** Not judged; reported (`report 0e`: devices and total drawn gate width). Who: round 2's layout.
- **What else the verdict run does not hold**, one line each (GF4R5, after its verifier):
  - 625 MHz: row F4 asks for a report there; `--long` alone makes it.
  - The direction of a -1 step: 1a holds +1 steps, and 2b takes a move either way that is no larger than the step.
  - 1a on q: the steps are held on o0..o7; of the turn's checks q at D=1 is held by 1b, 2a and 3a alone.
  - Steps between 1 and the largest declared: 2b takes those two sizes.
  - A runt inside an octant: the walk and the steps each cross one octant boundary and stay near it.
  - Many steps one way, as a frequency offset asks for: 8 in the walk, and the steps go back and forth.
  - `d2` and `d4` both high: never driven.
  - Reset at different times in two lanes: the two lanes of a pair have one `rst`.
  - 4b without mismatch: the pairs are in the lanes runs, which are all under mismatch.
  - 1a, 1b, 1c, 2a and 2b under mismatch: the turn and the steps are run without it.
  - Yield: the mean and three sample sd of six instances is a rule for passing, not a share of cells that would work.
  - Full levels, edge rate and drive: an output that crosses 0.3 and 0.7 of the supply each way in time is taken.
  - A swing that stays under 0.3 of the supply, or above 0.7: no edge and no partial swing.
  - The register's setup and hold: the code stands still from T/4 before the strobe to T/2 after it, and no less is tried.
  - Layout rules, and the grid sizes are drawn on: a width of 0.50001 um is taken.
  - The declared count of transistors: `transistors` in rotator.json is not compared with the netlist's, which 0a prints.
  - A node that nothing drives, or that two outputs drive: the reader takes it, and only its waveforms are judged.
  - Which checks no control fails: the kept controls fail 0a, 2b and 4a. That 0b, 0d, 1a, 1b, 1c, 2a, 3a, 3b and 4b can
    fail is held by the tests (written-down waveforms, a fake generator), and for 3b also by the stand-in at the line.
- **Choices of authority.json that do not go together.** The rules between choices do not hold every pair. Some
  values, each inside its own range, give a deck that cannot be built, and the gate then ends on `the gate stopped on
  an error it does not expect: ValueError ...` and `GATE F4: NOT PASSED` (WF4d's finding 6: `runt_pause_periods` below
  1; `first_update_periods` 30 with every lead-in at 30; a frequency of `long_frequencies_ghz`,
  `report_frequencies_ghz` or `verdict_frequency_ghz` that is not one of the targets file's 0.625, 1.25 and 1.62).
  Only a change of authority.json can meet this, which is the lead's; nothing a parcel declares can: a deck is built
  for every declaration at the ends of its ranges (test_gate.py
  `test_a_deck_can_be_built_for_every_declaration_at_its_ends`).
- **A part run** (`--only`) can show a failure for certain and never a pass; `--long` likewise.

## The stubs

`stubs/build.py` builds the lead's hand-made rotator and dividers (not parcel F4's work) and the variants that must
fail. Since 2026-12-10 the dividers are mended (every flop and every lane path clocked through a buffer of its own,
every phase and every lane flop equally loaded, unpicked lane sources standing still, each phase's flops released
while their clock is low): the first build's lanes were up to 122 ps apart, and its toggles rose at the release
itself when that fell in their clock's high half.

Each command is `python3 -I -B cells/rotator/gate/check.py --work cells/rotator/gate/stubs/STUB` and what the table
gives.

| stub | command | must | why |
|---|---|---|---|
| `ideal_standin.py` | `--ideal-standin --seed 1 --jobs 4 --lower phase_spacing_ui_pp_at_each_divider=0.15` | pass, at that lower line; at the line it fails 3b | IDEAL ELEMENTS, NOT A CIRCUIT (below), with the stub's transistor dividers ("The control that must pass", below) |
| `fail_edge_jumps.py` | `--ideal-standin --seed 1 --only 0,2b` | fail 2b | the stand-in with its strobe pin tied high: the code is not registered, and the ideal interpolator follows the bus while the gate changes the bits one at a time, mid-edge, with no retiming. What 2b shows of it is rising edges further apart than a step can move them (missing and extra edges), not a runt; so it was renamed from `fail_runt.py` by GF4R2 (WF4's F11) |
| `fail_late_divider.py` | `--ideal-standin --seed 1 --only 0,4a` | fail 4a | the stand-in with its o4 flops released one o0 period late: lane clocks out of place after reset |
| `fail_voice.py` | `--seed 1` | fail 0a | a `.meas` and a `.print` in the netlist |
| `pass_rotator.py` | | (none) | the transistor rotator: it does not pass (below); no control |
| `fail_bowed.py` | | (none) | units four times as strong: means something only beside a transistor rotator that passes; not run |

Kept runs are in `controls/`, each the gate's output exactly as gates/run compares it; controls/MACHINES.txt says
where and when each was made.

No kept run, and no run of this gate on any stub, shows a runt (a narrow pulse or a partial swing): 2a's and 2b's
runt measure is held only by the tests (tests/test_gate.py `Edges`, tests/test_verdict.py's runt defects). A control
that shows one would need a stub that makes a narrow pulse at a code step (for example the stand-in with one output
ORed with a copy of itself delayed by a tenth of a period while a step is taken) and one steps run, about 640 s;
it has not been built.

**The control that must pass.** gates/run takes no gate into the registry without a control that must pass, whose kept
run ends `GATE F4: PASSED`. **No stub passes this gate at its pass lines.** The ideal stand-in at the line (gate
8750e3d, seed 1, aibox, 2026-12-10 12:29 to 13:03, two mismatch instances a divider) passed 0a, 0b, 1a, 1b, 1c (0.768
ps against 6.000), 2a, 2b, 3a (D=1 q 0.055 ps against 4.000, D=2 6.540 against 8.000, D=4 10.351 against 16.000) and
4a, and failed 3b: under mismatch the stub's transistor dividers and lane pick put its lanes mean + 3 sd = 17.858 ps
apart at D=1 (line 4.000), 31.603 at D=2 (8.000), 27.002 at D=4 (16.000). (4b also failed there, by a fault of the
gate's since mended: two D=1 lanes compared at the window's edge.)

So the control that must pass is that stand-in at a line looser than the pass line, and it ends on the passing line by
an exception written for it alone (GF4R5; check.py, `is_pass_control`): the work is `stubs/ideal_standin.py` itself,
by its real path; `--ideal-standin` and `--lower` are given; there is no `--only`, no `--long` and no `--profile`. Any
other command with `--lower` ends with no verdict, as before (test_verdict.py `Lower`, each part of the rule alone).
**The rule holds no bound on how loose the line after `--lower` is**: at any finite value looser than the pass line the
command ends on the passing line if its checks pass at it. What holds the value is the command in gates/parcels.json.
Every line the control prints starts `LOWER`, but the last and the two blocks of the stand-in's warning. The block above
the last line says that the last line is no verdict on any circuit, and which of the results that passed at the looser
line would FAIL at the pass line, each with its figure and both lines, worked out from the run's own figures. What the
control shows: every check of the gate can end in PASS on simulated waveforms, and the gate can end on its
passing line. **What it does not show: that a circuit of transistors can meet the pass lines.** Its line,
`phase_spacing_ui_pp_at_each_divider` 0.15 (the pass line is 0.02), was chosen after the figures were seen, to be
passed: at 0.1, the value shown before GF4R5 with two instances a divider, the stand-in fails 3b at D=1 with six (mean
and three sd: 21.505 ps, 0.1075 UI; GF4R5, 2026-12-21, seed 1). It is no allotment and judges no parcel. PLAN section
6 asks for "a hand-made circuit that meets the line"; none exists. The owner accepted the stand-in in its place on
2026-12-21, on the condition that it is announced loudly: "Yes accept it, but ensure it notifies loudly that it is
using a stand-in". "The stand-in's warning", below, is how the gate does that.

The kept run (controls/pass_ideal_standin.txt; the lead's serial whole run of the cells seam, 2026-12-25, seed 1, 18
PASS, 0 FAIL; every figure the same as in the runs kept before it, GF4R5's of 2026-12-22 and that of 2026-12-21)
against the pass lines:

| check | figure | pass line | at the pass line |
|---|---|---|---|
| 1a | all 64 steps rise, smallest 3.035 ps, largest 3.152 ps | monotonic | passes |
| 1b | 135 of 272 pairs of an output and a code compared, each within a quarter of a code | 0.781 ps | passes |
| 1c | 0.768 ps pp | 6.000 ps | passes |
| 2a, 2b | no runt, no missing or extra edge | 0 | passes |
| 3a, D=1 o and q, D=2 q, D=4 q | 0.024, 0.054, 6.540, 10.351 ps pp | 4.000, 4.000, 8.000, 16.000 ps | passes |
| 3b, D=1 q | mean + 3 sd 21.505 ps (0.1075 UI), largest 16.586 ps | 4.000 ps | **fails** |
| 3b, D=2 q | 29.317 ps (0.0733 UI), largest 23.681 ps | 8.000 ps | **fails** |
| 3b, D=4 q | 48.105 ps (0.0601 UI), largest 36.170 ps | 16.000 ps | **fails** |
| 4a, 4b | every edge in its place; 9 pairs of lanes alike | the named state | passes |

(3b of o at D=1 is 0.000 ps for the stand-in: its interpolator is ideal and does not vary.)

What it takes for the stand-in to meet 3b at the line was measured by GF4R2 (brief C.1): the widths of the stub's
dividers, lane pick and their buffers (build.py's ff, ffbuf, clkbuf, clkbuf1, qmux, qbuf and logic sizes) times a
factor (variant 'ideal@k'), 3b alone (`--only 0,3b`, seed 1, two instances a divider, the same drawn mismatch seed
823729239), aibox, one process, starts 17:37:40 (factor 4), 17:53:05 (16) and 18:10:52 (64) by the run's own clock
(scratch runs2/sweep.txt). Each instance's peak to peak, their mean + 3 sd, and the supply current of one instance
(its power over the lanes run at 1.08 V; for factor 1 the turn's and steps' nominal runs of the LOWER run of
d674f5c, 6b):

| factor | D | each instance (ps) | mean + 3 sd (ps) | line (ps) | current, one instance (mA) |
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
| 64 | 1 | no lane clock edge in the window (not a number) | none | 4.000 | 150.25 |
| 64 | 2 | the same | none | 8.000 | 144.65 |
| 64 | 4 | the same | none | 16.000 | 143.19 |

At factor 64 the lane clocks did not run in the window at all (`FAIL 3b the spacing of m1a's q0..q7 at D=1 is not a
finite number`, and so at D=2 and 4): the wide flops on the same drive are too slow. Its widths (up to 288 um a
finger) are past what deck.py now takes (100 um a finger); the sweep ran on the gate of 339c13f with GF4R2's 3b
report line, before the deck's bounds.

No factor meets the line at any D, up to factor 64. The spread does not fall as one over the root of the area: at
D=1 the mean fell from 10.78 to 4.88 ps from factor 1 to 4 (2.2 times; the root of the area gives 2) and rose to
6.65 at 16; at D=2 and D=4 it fell by 1.4 and 1.3 times from 1 to 4 and rose again at 16 (18.7 and 31.6 ps). Without
mismatch the stub's own spacing at factor 1 is already 6.540 ps at D=2 and 10.351 at D=4 (3a above): most of what
is left is not mismatch, and wider transistors on the same drive slow the edges and make it worse. So the stub's
dividers cannot be made to pass 3b by width alone; meeting the line needs another divider and lane-pick design,
which is parcel F4's work, not the gate's. No line was moved.

The transistor rotator (`pass_rotator.py`), as the first writer left it (all at 1.62 GHz, the old gate's quick part
run, ledger GF4.md 2026-12-10 01:30 to 02:12): the selects, muxes and buffers work (X and Y 77 ps apart); S's rising
edge through stacked pmos did not move with the code, so o_j follows S's fall; over codes 0 to 37 it failed 1a (93
steps, the worst -80 ps), 1b, 1c (floor 60.9 ps against 4.63) and 2a. **No rotator of transistors has been judged whole
at 1.25 GHz**, the verdict run's frequency. GF4R5's verifier ran `pass_rotator.py` there in part on 2026-12-21: it fails
1a, 1b, 1c, 2a, and 3a at D=1, and passes 3a at D=2 and 4. A rotator that interpolates at the slow corner is parcel F4's
design problem; no hand-made circuit has been shown to pass this gate.

## The ideal stand-in: what it is and what it is not

As a departure from PLAN section 6 that the owner accepted on 2026-12-21 on a condition ("The control that must pass",
above), the control that must pass is a stand-in whose interpolator is ideal elements:

- `ideal_interp.cir` (written by `stubs/make_ideal.py`, whose docstring is the full description): resistors,
  capacitors and ngspice behavioural (B) sources. Each input phase is smoothed by two RC stages; the eight are
  summed into a vector that turns once a period; the code is held as the vector of 2 pi c/256 on capacitors that
  follow it only while the strobe is high; o_k is the supply times (1 + tanh(10 s))/2, s the sine of the angle
  between the turning vector, turned back k/8 of a turn, and the held code.
- `stubs/ideal_standin.py` (build.py, variant 'ideal') instantiates it and adds the stub's own transistor dividers,
  reset and lane-clock pick; their widths follow the profile, so 0b has something to see.
- The gate offers the subcircuit `f4_ideal_interp` to the netlist only under `--ideal-standin`, a flag of the
  command (gates/parcels.json), never of the parcel, and only to a generator in `stubs/`; without it the instance is
  refused (tests hold both). The run's first two lines under the warning say IDEAL STAND-IN.

What the stand-in shows: at the line, that every check but 3b can be passed, so those checks are not unpassable
for that reason alone; at the lower line, that 3b's measurement and the verdict's pass branch work. What it does not
show: that 3b can be passed at the line by anything (the stub's dividers do not); that a rotator can be built that
passes 1a to 1c, 2a, 2b, 3a or 3b; anything about 1.62 GHz.

**The stand-in's warning.** Every run given `--ideal-standin` prints a block twice: as the first lines of its output,
and directly above its last line. It is a row of 120 asterisks, lines that each start `WARNING: STAND-IN, NOT A CIRCUIT`,
and a second row. It says that the interpolator is made of ideal elements and not of transistors, and that the run
shows nothing about any circuit; once `--lower` has been taken, the looser line beside the pass line; and, above the
last line of the control that must pass, what that section says of it. The last line itself is what it was: gates/run reads it. The
failing controls that use the stand-in print the block, as do part runs, runs refused by the gate's own rules, runs
ended by an error the gate does not expect, and a command line argparse refuses, which then ends `(the command line was
refused: nothing was run)`, exit 2. **It is not printed** by the two refusals made before the command line is read (a
gate not started isolated, an import path that holds the tree; both end NOT PASSED), nor by `--help`, which runs
nothing. And the gate cannot print what it is not left to: a run ended by a signal (kill, a machine that stops) has
the first block and neither the second nor a last line, and one whose standard output is closed, or goes to a full
disk, has none.

A run without the option never prints those words: wherever the gate would print a text that holds them (a card of the
netlist, a key of the declaration, the kit it names, the name of the work, an argument), their colon comes out as
`\x3a` (check.py, `out`; the same in a run with the option, so there they come from the block alone). They are the words
the one command looks for in a kept run. The one way left is a process of the parcel's that writes into the pipe the
gate's parent reads (rule (c), above). Tests: test_rule.py `TheStandinsWarning` (the gate whole, eleven kinds of run with the option and without, and
the words in a parcel's work), test_verdict.py `StandinBlock` (every ending of the gate; the results named in the last
block against the FAIL lines of the same waveforms judged at the pass lines).

## Tests of the gate

```
OPENPHY_ENV_HOST=aibox python -I -B env/run -- python3 -I -B -m unittest discover -s cells/rotator/gate/tests -t .
OPENPHY_ENV_HOST=aibox python -I -B env/run -- python3 -I -B cells/rotator/gate/tests/breaks.py
```

No simulator; 119 s in the image by unittest's count (232 tests; GF4R5's run of the code and tests committed as
bde88f4, 2026-12-22, 06:27 to 06:29 desktop time, aibox shared). gates/run starts them otherwise, with a
compiled-file prefix (`-X pycache_prefix`); they pass both ways. test_gate.py holds the netlist reader, the declaration, the raw-file reader, the edge and
runt measures, the lines in ps, the comparisons at the line, the spacing and the reset analysis to answers written
down. test_verdict.py runs the verdict run's judgement end to end on waveforms written down instead of simulated
(tests/fakesim.py): the clean waveforms pass every check, each defect (a bow, a step back, wandering edges, a runt
in the walk, a runt in the steps, an output off its place, a lane clock off its place, large mismatch, a divider a
period late, a lane a period late, a step back late in the walk; since GF4R2 an output that stops (all divided
outputs at the largest step or at the first segment, one lane clock, o3 at the turn's end), a pulse taken out, and
each lane late, with an extra edge or with a missing edge, at each D) fails the check named for it, each in a
method of its own; it also holds the lines and choices read whole (every key and every choice at each wrong kind
and on both sides of each end of its range, by subTest), finiteness, the -I -B of every Python child, and the
unexpected error's FAIL line. test_gate.py also holds since GF4R2 the edge nearest its place in the spacing, 3b's
rule (both sides, two and six instances, an instance over the line), the interval rule of the steps (both sides of
the allowed move at o, D=2 and D=4), the stop measure, the draw (bins and each place in them, boundaries with the
wrap, codes, places, the seed), the reset latency on both sides of its line, lane a late, one edge off on either
lane anywhere in the window, a lane clock that stops, and the transistor values the deck takes. test_rule.py runs
the whole gate (check 0) on a copy of the tree with tests/fake_gen.py as the parcel: rule (a), (b), (c), and what
the parcel can reach (its gate's parent's fd 1 and pipes, a process left in its group, a timeout); the Linux ones
run in the image only. tests/mc_3b.py is the Monte Carlo of 3b's chance of a pass (not a test; run by hand).

breaks.py (the common brief's rules 1 to 5): it copies the gate's directory whole, spec/, sim/, profiles/ and
env/kits.json; runs the unbroken copy twice and stops with a named failure unless every test passes both times under
the same names; then makes each of its breaks in a fresh copy and counts a break caught only when a test that passed
on the unbroken copy fails by assertion, naming it; a break whose text is not found exactly once is NOT APPLIED and
fails the run. Since GF4R3 (WF4b's W4) it reads each test's result by name from a file tests/run_named.py writes,
opened and closed for each result (the tests' printed output, which the fake generator can write into, is not read),
the baseline must count every test found as passed, its last line gives three counts (caught by an assertion; only by
an error or a vanished name; missed), and `--only N,M,...` makes only those breaks. Since GF4R3 test_rule.py also
holds planted code (`PlantedCode`), a setpgid child, the generator's input, exit code and output, and a simulator in a
writable place on PATH; test_gate.py the W5 widths, a subcircuit named like a kit model, 0b by value, an output
without a reset state that stops, and each instance alone in 3b; test_verdict.py every instance at the verdict's 3b
call, equal levels, every range's ends typed as numbers, and the four pairs of choices. Since GF4R4 (WF4c):
test_rule.py holds the starts that are not isolated (`StartIsolated`), the import path's entries and `_within`
(`PathEntries`), modules of a sibling directory, namespace packages and links (`ForeignModules`), the simulator's
place part by part (`SimulatorPlace`), a size that is not a number on either profile (`NotANumberThroughTheGate`), a
pair of choices through the whole gate (`ChoicesThroughTheGate`), run_named.py itself (`RunNamed`), a module imported
after the generator, and that a process named as left running is dead when the gate goes on; test_gate.py each size
down alone and 0b's other members, and a subcircuit named sg13g2_x; test_verdict.py every rule between choices at its
edge and a hair past it on each side. Since GF4R5: test_gate.py holds 0b by value and by set
(`SizesFollowTheProfile`), the slower profile (`SlowerProfile`), three mismatch seeds, the three lanes runs, a q at
D=1 held low in reset (in time and late), and a deck for every declaration at the ends of its ranges; test_rule.py 0b
through the whole gate on generators whose sizes do and do not follow the profile (`SizesThroughTheGate`), `--jobs`
and `--ideal-standin` (`TheCommandLine`) and which simulator is started (`TheSimulatorStarted`); test_verdict.py
`--jobs` 4 against 1 and the printed order (`SeveralAtOnce`), a part run that judges only what was asked, lanes runs
that gave nothing, and the control that must pass, each part of its rule alone (`Lower`); both of them the stand-in's
warning (`TheStandinsWarning`, `StandinBlock`; above). Since GF4R5's round of mends after its verifier: test_gate.py
holds every refusal of the declaration and of the netlist in its own words, by two tables of one thing changed in an
honest text (`Netlist`); 0.15 and 100 um a finger at every ng; a second grid of sizes; after a release an edge missing
or extra in every instance (o and q, each D), a distance on both sides of 0.02 T, an o that starts late and one that
runs through, a lane clock that rises in reset or before q0, and a q0 that never rises; test_verdict.py a turn or a
steps run that gave nothing, a fault in any one of the lanes runs, 1b's count and an output compared at no code
(`SettledIsShownByTwoEdges`), `--long`'s reset run judged to its end (`LongReset`), the first release after the declared
settle (`ReleaseAfterTheDeclaredSettle`), 2b's windows after the declared settle of each jump (`JudgedAfterTheJump`),
`--long`'s spacing window whole at every settle (`SpacingWindowWhole`) and 0d (`KitFiles`); test_rule.py 0b's count with
either circuit the larger, a link among the stubs to a file outside, and a work whose name begins with an equals sign.
The harness reads results
with its own run_named.py, not the copy's, so a break of that file is held by `RunNamed`. Its output from the image is
controls/breaks.txt (GF4R2's harness of 60 breaks on 49d8a4e; see controls/MACHINES.txt); the harness has not been run
whole in one start since. It has 204 breaks now. Its first 197 were all run on the code of 338aa31, in parts: GF4R5 ran
the 31 of its round of mends (the 26 new ones and the 5 whose quoted text it changed) on ffc087f, whose code and tests
338aa31 holds unchanged (after it only the README, a sentence of authority.json and controls/ changed), and the lead ran
the other 166 on 338aa31 (aibox, 2026-12-21), each share's baseline 224 of 224 tests passing twice; all 197 were caught
by an assertion. (GF4R5 had run 43 of them on 4105714 and 35 for the stand-in's warning before.) In its second round of
mends GF4R5 ran on 4402010 the 3 new ones (198 to 200) and 6 on the path of o after a release, whose test it changed
(33, 34, 69, 173, 174, 175): 9 of 9 caught by an assertion, the baseline 228 of 228 twice in each of the two starts
(controls/MACHINES.txt). In its third round it ran on bde88f4 the 4 new ones (201 to 204) and 3 beside the changed lines
or caught by a test it changed (20, 34, 175): 7 of 7 caught by an assertion, the baseline 232 of 232 twice. **Breaks
that no test catches**, tried by WF4d and left (its finding 7): the normpath half of the check of import-path entries,
the "as found" walk and the owner pass of the simulator's place, and an erring subTest in run_named.py.
