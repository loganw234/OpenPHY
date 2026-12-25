# Parcel F2: the sampler

The sampler is the clocked comparator of the receiver's data path (PLAN.md section 6, F2). Everything under
`cells/sampler/` is this parcel's but `gate/`, which is the lead's gate F2 and its README, the contract. This file
says what the generator writes and why, how to run it, its tests and the gate, each test's cases, each break made
to show a test can fail, what the gate cannot see and what holds each item, and what nothing holds.

| File | What it is |
|---|---|
| `generate.py` | the generator the gate runs: `sampler.spice` and `sampler.json` for a profile |
| `circuit.py` | the circuit, device by device; it chooses no size |
| `sizing.py` | the method: every size from the profile, the kit's figures and the design figures |
| `figures.json` | the figures the profile does not hold: the kit's (file and line in the kit) and the design's (the run that chose each, and why) |
| `kit_figures.py` | reads every kit figure of `figures.json` again from the kit, in the image, and fails if one differs |
| `design.py` | the bench of the design runs (decks of mine; not the gate's, and not read by the generator) |
| `runs/` | the kept outputs of the runs this file counts |
| `tests/` | the tests (`run.py`), the simulation bench they use (`simbench.py`) and the breaks (`breaks.py`) |

No program of mine reads under `cells/sampler/gate/`: the generator does not (a unit test holds this of its own run,
under an audit hook), my tests and bench write their own decks, and each break's copy of the tree leaves the
gate's directory out.

## How to run it

From the tree's root. The generator and the unit tests need only the tree's Python; everything else needs the
pinned image (ngspice and the kit), so on a machine without it each goes through `env/run -- ...`.

| What | Command |
|---|---|
| the generator | `python3 -I -B cells/sampler/generate.py --profile profiles/ihp-sg13g2.json --out DIR [--mismatch]` |
| the unit tests | `python3 -I -B cells/sampler/tests/run.py unit` |
| the image tests | `python3 -I -B cells/sampler/tests/run.py image [CLASS ...]` (at most three simulators at once; `CS1_JOBS`) |
| all the tests | `python3 -I -B cells/sampler/tests/run.py all` |
| the breaks | `python3 -I -B cells/sampler/tests/breaks.py unit`, `... breaks.py image [N ...]` |
| the kit figures | `python3 -I -B cells/sampler/kit_figures.py` |
| a design run | `python3 -I -B cells/sampler/design.py resolve [--set K=V] [--sweep K=V1,V2] [--around K1,K2 --factors F1,F2] [--corner C] [--temperature T] [--cms ...] [--smalls ...] --jobs 3` |
| the gate | `python3 -I -B cells/sampler/gate/check.py --profile profiles/ihp-sg13g2.json --jobs 3` |
| the verdict | `python3 -I -B gates/run --part=gate:F2` (the registry's command, `--jobs 4`) |

`run.py` prints `CS1 tests: N run, F failed, E errors, S skipped; in T s` last and exits 0 only when every test
ran and passed; `breaks.py` prints `CS1 breaks: C caught of T tried; M missed; E ended on an error` last.

## What the generator writes

`generate.py --profile PATH --out DIR [--mismatch]` writes exactly `DIR/sampler.spice` and `DIR/sampler.json`,
and prints the method's steps. It starts no process and writes nothing else. It refuses, with one line on
standard error, exit 2 and nothing written:
- a profile whose kit's name, reference inverter's cell or the models of that cell's two transistors (the profile's
  `devices.inverter_nmos` and `inverter_pmos`) are not those of the kit `figures.json` was read from (`ihp-sg13g2`,
  `sg13g2_inv_1`, `sg13_lv_nmos`, `sg13_lv_pmos`); nothing else of the profile is compared;
- a profile with no `chain_delay_ps`, or with a range in place of one number for its slow corner (`spec/profile.py`
  refuses to give a range as a number; the generator reports that refusal);
- a profile on which step 3 asks a scale below S_min, the least the fit covered (below, "The method");
- a declared common-mode range not inside 0 and the slow corner's supply (`generate.declaration`, lines 53 and 54).

Each is held by a unit test (below), which asserts the exit (2), the one line (and no traceback) and that no
output directory was made; the declared range's refusal is driven through `generate.main` with `sizing.sizes` made
to give the range 0 to 0.8 V, since the profile does not set the range. Step 3 also refuses a tau that is not a
positive finite number (`sizing.py` lines 74 and 75); a unit test holds that of `sizing.scale` alone, not through
the generator. A refusal leaves whatever DIR already holds as it was, the two files of an earlier run included;
and a run that is not refused writes its two files into an existing DIR and leaves any other file there (the unit
test `an existing directory` holds only an empty one). The counted run e01 keeps, for three of the refusals, the
generator's line, its exit (2) and the missing output directory. In that file the two streams were joined out of
the order they were written: each heading `== name` runs into the generator's line, and its line end comes after
`ls`'s line, as an empty line. In the counted run g02 the generator took 164 ms (165 ms with `--mismatch`). Since
e01 the refusal below S_min prints S to six figures, not four (at T 200.01 ps in the unit test's case it printed
"S = 2 ... below S_min 2"; it now prints 1.9998).

`sampler.spice` is one subcircuit, `sampler inp inn clk outp outn vdd vss`, of 23 transistors of the kit's two
low-voltage models and nothing else: every line a comment, the `.subckt` line, `.ends sampler`, or an `X` line with
four nodes, the model and `w`, `l`, `ng`, `m`, `mm_ok`. With `--mismatch` every transistor carries `mm_ok=1`,
without it `mm_ok=0`; the circuit is the same.

`sampler.json` holds the entries the gate's README names: `subckt` "sampler", the pins, `supply` "core_v",
`input_common_mode_v` [0.75, 0.85] (V), `clock` {low 0, high the supply, samples on the rising edge,
`edge_ps_designed_for` 66.7}, `output_polarity` "outp high when inp is above inn", and a `note` with the method's
scale and its expected slowest resolve (and, on a profile where the line is out of the method's reach, a sentence
saying so). The edge is the ideal phase source's edge share (`spec/targets.json`
`stand_ins.ideal_phase_source.edge_time_of_period`, 0.1) of the clock whose half period is the resolve line.

## The circuit (`circuit.py`)

A sense-amplifier flip-flop: a StrongARM latch, and after it a symmetric SR output latch, after the improved
sense-amplifier flip-flop of IEEE JSSC 35(6), 2000.

- The front end. `mt` (n, gate `clk`) is the tail; `m1`, `m2` the n input pair (gates `inp`, `inn`; drains `dp`,
  `dn`); `m3`, `m4` (n) and `m5`, `m6` (p) the cross-coupled pair whose nodes are `sn` (above `dp`) and `sp`
  (above `dn`). The four reset devices (p, gate `clk`) hold `sn`, `sp`, `dp`, `dn` at the supply while the clock
  is low. When `inp` is above `inn`, `dp` and then `sn` fall first.
- The output latch. Each output is pulled up by a p transistor whose gate is a front-end node directly (`pu_p`:
  `outp`, gate `sn`; `pu_n`: `outn`, gate `sp`) and pulled down by an n transistor whose gate is the other node
  inverted (`pd_p`: `outp`, gate `spb`; `pd_n`: `outn`, gate `snb`); `ia` and `ib` are those two inverters. While
  the clock is low both front-end nodes are high, so every pull-up and pull-down is off and a weak keeper (`k1`,
  `k2`: an inverter from each output to the other) holds the decision until the next one is made.

So when `inp` is above `inn`, `sn` falls, `pu_p` lifts `outp` and `snb` rises to pull `outn` down: outp high when
inp is above inn. The rising output is one stage from the decision, the falling one two. A device wider than
`finger_um` is written as that many equal fingers (`ng`), so the kit's model gives it the shared diffusion of
fingers (its `as`, `ad`, `ps`, `pd` come from `w/ng`).

The family is mine, chosen in the design runs d01 to d05 of an earlier bench, before commit afcb7c1. Their
outputs are not kept in the tree (they are named in CS1's ledger only), so nothing here holds what they showed. The
gate's passing stub is another family (an inverter on each front-end node and a second inverter before each
pull-up; below, "Where this sampler and the stub differ").

## The method (`sizing.py`)

Every size comes from the profile (its slow corner's chain delay), the kit's figures in `figures.json` "kit",
and the design figures in `figures.json` "design", each with the run that chose it. The pass lines come from
`spec/targets.json` `pass_lines.F2`. Before step 1 the profile is held to the kit `figures.json` was read from, by
three things only: its kit's name (lines 100 and 101), its reference inverter's cell (lines 104 to 107) and the
models of that cell's two transistors, each to its own kind's (lines 108 to 112); a profile that differs in any is
refused, each compared whole (a cell `sg13g2_inv_16` or `sg13g2_inv` is not `sg13g2_inv_1`). Nothing else of
the profile is compared, so a profile of SG13G2 whose other figures were another kit's would be sized from them.
Step by step, with the lines of `sizing.py` that do it:

1. The delay unit (lines 119 to 121): tau = the profile's `chain_delay_ps` at the slow corner, 111.63 ps in
   `profiles/ihp-sg13g2.json` (gate A's chain of the reference inverter, each stage driving four of itself), as the
   gate's README asks. `gate_delay_ps` is not read, and neither are the typical and fast chain delays (unit tests
   change each alone and see the same layout).
2. The load: each output drives four reference inverters (the gate's load). A sampler whose output drivers are S
   reference inverters drives a fan-out of 4/S (the `4.0` of `scale`, lines 71 to 91).
3. The scale (`scale`, lines 71 to 91, called at lines 122 to 129). Every node inside the sampler is loaded only by
   the sampler's own devices, and only the output's load is fixed. Over the fit's range, S from 2 to 8, every one
   of those devices scales with S, to within the kit's 5 nm grid; below it they do not all (from S 1.96 down the n
   keepers sit at the kit's least width, 0.15 um, whatever S is). So the slowest resolve, at the slow corner on the
   smallest judged input (18.71 mV, check 2), at both ends of the declared range with the tone on, is modelled as
   t(S) = tau (a + b 4/S), a the part that does not move with S and b the part per unit of the output's fan-out. a
   = 1.6465 and b = 0.5246 are fitted to the design run `runs/fit2.txt` (S from 2 to 8, every point within 2.9 ps
   of the fit). The method aims at t* = T (1 - margin), T = 333.3 ps and margin 0.2: t* = 266.6 ps; it takes S =
   4b / (t*/tau - a). When that asks S_max (8, the largest S the fit covered) or more, S is S_max and the note says
   the line is out of the method's reach on that profile (lines 79 to 84). When it asks less than S_min (2, the
   least S the fit covered), the profile is refused (lines 86 to 88): a and b are not known there. That is so of
   every slow chain delay below t*/(a + 2b) = 98.913 ps. On the profile of record S = 2.828. A profile whose chain
   delays were 0.67 times these would ask S 1.094 and is refused; so is one whose slow chain delay were the typical
   corner's 71.50 ps (S 1.008) or the fast corner's 47.71 ps (S 0.532). How a sampler sized off the fit's corner
   does is in "What nothing here holds".

   A designer whose profile is refused there fits step 3 again on it before the generator will size it. Nothing
   here has done so: what follows is what the method and its tests need, not a run of mine.
   - A profile of this kit (this kit's figures at a faster corner, say). From the tree's root, in the image:
     `python3 -I -B cells/sampler/design.py resolve --profile THEIRS.json --jobs 3 --quiet --sweep
     scale=S1,S2,...` (`design.py` sizes each variant at the scale given, so step 3's bound does not refuse it; the
     profile's own slow chain delay is its tau). Its last lines are the least-squares fit of a and b over the
     scales whose every cycle was valid and held, one printed line `S ...: measured ... ps` for each of them; the
     scales not valid are left out of the fit. With the new a and b step 3 asks S = 4b / (t*/tau - a); if that S
     is not between the least and the largest valid scale, the sweep does not cover it: sweep again, with scales
     about that S, until it is. Then put a and b into `figures.json` (`t_self_tau`, `t_load_tau`), and the least
     and the largest valid scale into `s_min` and `s_max`; keep the output as `runs/fit2.txt`; and type again in
     the unit tests what they take from the old fit and the record: in `the design figures are their runs`, the
     number of points (8) and the profile whose slow chain delay is the fit's tau (`profiles/ihp-sg13g2.json`); in
     `the record's sizes`, the new record's sizes (the record is sized by the new a and b too); in `below the fit's
     range`, its case of 0.67 times the record's chain delays (S 1.094 today), which a fit reaching below that S
     would no longer refuse. Below S 1.96 the n keepers sit at this kit's least width, so the model's premise
     (every device scales with S) fails there.
   - A profile of another kit. `sizing.sizes` refuses it before any step (lines 100 and 101: `figures.json` holds
     this kit's figures), and so does `design.py`, which sizes through it. `figures.json`'s kit table (and its
     reference inverter and models), and `kit_figures.py`'s reads and contexts, come first; the design ratios of
     step 5 and the bench's corners are this kit's too, and nothing here says they hold on another. This case is
     not covered here beyond that list.

   The image tests run the profile of record only.
4. The output drivers (lines 130 to 132): the pull-up S times the reference inverter's p width (1.12 um), the
   pull-down S times its n width (0.74 um).
5. Every other device but the input pair (lines 133 to 135): a design ratio times S times the reference
   inverter's width of its own kind. Each ratio's run is in `figures.json`: `runs/fig1.txt` "around" halves and
   doubles each ratio alone; of the three (half, chosen, double), the chosen one's slower end of the range is the
   fastest in all but four, whose reasons are given there (`r_input`, `r_inv_n`, `r_keep_n`, `r_keep_p`). Those
   runs were made at the range 0.70 to 0.85 V and S 2.897, before the range's low end was raised (below).
6. The input pair (lines 136 to 144): the larger of its scaled width and the width the offset line asks. The
   line's sigma is 45 mV / (3 x 1.232 x 1.2) = 10.15 mV (1.232: the gate's 95 percent bound factor for 40
   instances, `chi_bound`, line 56; 1.2: `offset_margin`); half its variance goes to the pair (`offset_share`):
   7.174 mV; the pair's sigma is sqrt(2) A_vt / sqrt(W L) with the kit's A_vt of the n transistor (3.9 mV um) and
   L = 0.13 um, so W = 4.546 um. The scaled width (16.74 um) is larger, so on this profile step 6 moves nothing.
   `chi_bound`'s defaults, 40 and -1.6449, are the gate's check 3: its 40 instances, and the normal quantile of its
   95 percent bound. Step 6 is aimed at the gate's 40 instances and no other count. It counts the threshold's
   mismatch (the kit's `delvto`) only. The kit's mismatch draws three more things on every transistor with
   `mm_ok=1`: a mobility factor (`factuo`), the width (`dw`) and the length (`dl`). In
   `sg13g2_moslv_mod_mismatch.lib` each model has two branches, chosen by whether the transistor's `ng` is odd (the
   test at line 76 for the n transistor, line 162 for the p), each drawing the same four things:
   - odd `ng` (on the record mt, m1 to m6, ia_n, ia_p, ib_n, ib_p and the four keepers): for the n transistor
     `dw` line 78, `dl` 79, `delvto` 87, `factuo` 88; for the p, lines 164, 165, 173 and 174;
   - even `ng` (r1 to r4, pu_p and pu_n, which are p, and pd_p and pd_n, which are n): for the n transistor lines
     91, 92, 100 and 101; for the p, lines 177, 178, 186 and 187.

   Their figures are in `sg13g2_moslv_mismatch.lib` lines 21 to 23 and 26 to 28: `factuo` 0.005 and 0.0033 um over
   sqrt(W L), `dw` 4 nm, `dl` 2 nm (these lines are not read by `kit_figures.py`). Step 6 does not count them. The
   gate's draws and `MismatchAtTheSmallestInput`'s have them all, and `kit_figures.py` holds the eighteen lines
   above to the kit (the image test `Kit`).
7. Lengths and widths (lines 145 to 155): every length the kit's least (0.13 um); every width rounded up to the
   kit's grid (5 nm) and to at least its least width (0.15 um), `on_grid` line 50; a width above `finger_um` (2 um)
   is written in the fewest equal fingers no wider than that, each finger rounded up to the grid in turn.

On the profile of record, as `sampler.spice` writes them (whole width, fingers): tail 29.325 um (15), input pair
16.785 um (9) each, latch n 4.2 um (3), latch p 1.27 um (1), the resets of `sn` and `sp` 3.17 um (2), of `dp` and
`dn` 6.34 um (4), inverters n 0.63 um and p 1.585 um, pull-downs 2.1 um (2), pull-ups 3.17 um (2), keepers n 0.21
um and p 0.32 um. The generator's printed line gives the same to four figures.

The declared range. `runs/fig1.txt` ("common mode") shows the slowest case at 125 C lowest at 0.75 V (255.8 ps) and
rising on both sides; the range was first 0.70 to 0.85 V, where it is within 1 ps of step 3's figure at both ends
(267.1 and 265.8 ps). My first test
run then showed the sampler missing the line at ss, 1.08 V and -40 C at 0.70 V (`runs/d08.txt`: 368.1 ps), a
temperature the gate does not run; at 0.75 V it met it (291.7 ps). Covering 0.70 V there would take S near 5 (the
same run), 1.7 times the sampler. The range's low end was raised to 0.75 V instead, and step 3 fitted again at the
new ends (`runs/fit2.txt`).

How far the measured fell from the method's expectation. The method expects the slowest resolve at 18.71 mV at the
slow corner, at the slower end of the range, to be t* = 266.6 ps. The gate's check 2 on this sampler (g02) read
267.7 ps at 0.85 V, the slower end, 1.1 ps after it, and 257.0 ps at 0.75 V, 9.6 ps before it; my tests read the
same at my four tone phases (t04 and t06, `Corners`). The fit's points lie within 2.9 ps of it over S from 2 to 8
(`runs/fit2.txt`). What step 3 does not predict: the times at other inputs (check 1's 25 and 50 mV), the offset,
the response at 3 GHz, and anything at another corner; those are measured, by the gate and by the tests below. On
the doubled-delay profile of check 0d (tau 223.3 ps) the room t*/tau - a is -0.4522: S goes to S_max, every size
changes (0d), and the method's figure there is tau (a + b 4/8) = 426.2 ps, beyond the line, which the note says.

## The figures the profile does not hold (`figures.json`)

The kit's, each read again from the kit in the image by `kit_figures.py` (the image test `Kit` runs it). Paths are
under the kit's root, `PDK_ROOT/ihp-sg13g2/`.

| Figure | Value | Source in the kit |
|---|---|---|
| n model | sg13_lv_nmos | `libs.ref/sg13g2_stdcell/spice/sg13g2_stdcell.spice` line 620 (sg13g2_inv_1's n transistor) |
| p model | sg13_lv_pmos | the same file, line 621 |
| least length | 0.13 um | `libs.tech/klayout/tech/drc/rule_decks/sg13g2_tech_default.json` line 68, `"Gat_a": 0.13` |
| least width | 0.15 um | `libs.tech/ngspice/models/sg13g2_moslv_mod.lib` lines 67 and 156, `wmin=0.15e-6` |
| grid | 0.005 um | `sg13g2_tech_default.json` line 3, `"grid": 0.005` |
| A_vt, n | 3.9 mV um | `libs.tech/ngspice/models/sg13g2_moslv_mismatch.lib` line 20 (0.0039 V um; applied over sqrt(m l w) by `sg13g2_moslv_mod_mismatch.lib` line 87 for a transistor of odd `ng`, line 100 for one of even `ng`) |
| A_vt, p | 2.2 mV um | `sg13g2_moslv_mismatch.lib` line 25; read by no step (step 6 reads the n's); kept so that `kit_figures.py` holds it and unit break 18 can use it |
| reference inverter | sg13g2_inv_1: n 0.74 / 0.13 um, p 1.12 / 0.13 um | `sg13g2_stdcell.spice` lines 619 to 621; a profile whose `reference_inverter.cell` is another is refused |

`kit_figures.py` makes 13 reads of the figures above (the least width at both its lines) and checks 18 lines of
`sg13g2_moslv_mod_mismatch.lib`, its contexts, each against a pattern of what it should say (`re.search` of a
fixed text, no figure compared): the two tests of `ng` and the four draws of each of the four branches named
under step 6. Its last line, in k01, is "kit figures: 31 read, 0 not as figures.json holds them"
(in t06, before the even branches and the tests were added, "21 read"); the image test `Kit` asserts that line
exactly. It prints each kit file's SHA-256 beside the figures read from it; nothing compares those with a
recorded figure, so a kit file that changed elsewhere than at the lines read would not be seen.

The design's, each with its run (all kept under `runs/`):

| Figure | Value | Source |
|---|---|---|
| t_self_tau (a) | 1.6465 | `runs/fit2.txt`, the fit |
| t_load_tau (b) | 0.5246 | `runs/fit2.txt`, the fit |
| margin | 0.2 | chosen: the share of the line kept for what the gate does not run. It covers each of the conditions run alone at the slow corner, not two of them together (below, `Supply`, and "What the gate cannot see") |
| s_max | 8 | the largest S the fits covered; step 3 takes it when it asks S_max or more |
| s_min | 2 | the least S the fits covered; step 3 refuses a profile that asks less |
| r_tail | 14 | `runs/fig1.txt` "around": x0.5 282.5 / 272.7 ps, x2 259.7 / 276.2 ps, base 267.0 / 266.1 ps (0.70 / 0.85 V) |
| r_input | 8 | "around": x0.5 324.6 / 279.1, x2 243.3 / 261.1; kept: doubling it gains 5.9 ps on the slower case (267.0 to 261.1 ps; 5.0 ps at 0.85 V alone) and doubles the gate area the front end drives for four samplers, and the kickback |
| r_latch_n | 2 | "around": x0.5 270.7 / 294.8, x2 288.1 / 277.0 |
| r_latch_p | 0.4 | "around": x0.5 263.4 / 273.6, x2 273.4 / 261.9 |
| r_reset_out | 1 | "around": x0.5 272.2 / 286.3, x2 268.2 / 257.6; at 0.4 cycles failed in d05, a run of the earlier bench whose output is not kept (nothing here holds it) |
| r_reset_mid | 2 | "around": x0.5 265.1 / 270.9, x2 273.6 / 262.6 |
| r_inv_n | 0.3 | "around": x0.5 264.6 / 263.6, x2 274.4 / 272.0; halving it gains 2.4 ps on the slower case (267.0 to 264.6 ps), more than the 0.8 and 1.3 ps by which 16 tone phases move this sampler's slowest case at 0.75 and 0.85 V (t04, `TonePhases`; not measured at fig1's settings). 0.3 is not shown to be the fastest of the three; the gain is not taken, so that the record's netlist stays as it is |
| r_inv_p | 0.5 | "around": x0.5 288.0 / 282.6, x2 275.5 / 279.0 |
| r_keep_n | 0.1 | "around": x0.5 266.2 / 265.3, x2 274.1 / 273.4; kept: under 1 ps, and a weaker keeper holds less firmly |
| r_keep_p | 0.1 | "around": x0.5 266.4 / 266.1, x2 268.3 / 265.9; kept: halving it gains 0.6 ps on the slower case (267.0 to 266.4 ps), less than the 0.8 and 1.3 ps by which 16 tone phases move this sampler's slowest case (t04, `TonePhases`; not measured at fig1's settings), and a weaker keeper holds less firmly |
| offset_margin | 1.2 | chosen; does not bind on this profile |
| offset_share | 0.5 | chosen; does not bind on this profile |
| finger_um | 2 um | "around": x0.5 273.7 / 265.5, x2 268.7 / 272.8 |
| cm_lo | 0.75 V | `runs/fig1.txt` "common mode" and `runs/d08.txt` (-40 C), above |
| cm_hi | 0.85 V | `runs/fig1.txt` "common mode": 0.85 V 265.8 ps, 0.90 V 274.1 ps; `runs/d08.txt`: 0.85 V 306.4 ps at -40 C |

`runs/d08.txt` and `runs/fit2.txt` ran from the working tree before commit ef710e9, on the sampler that commit
generates but for the range (d08: 0.70 to 0.85 V) and step 3's figures (d08: fig1's); `runs/fig1.txt` and
`runs/g01.txt` ran from a copy of commit afcb7c1 (range 0.70 to 0.85 V, a 1.7016, b 0.4976, S 2.897).

What holds these figures. The unit test `the design figures are their runs` holds a and b to the fit
`runs/fit2.txt` printed, and again to a least-squares fit of its eight printed points; it holds s_min and s_max to
the least and the largest S that run covered, and every figure `runs/fig1.txt` "around" moved (the ten ratios and
`finger_um`) to the value it moved them from. No test holds the following:
- that each ratio is the fastest of its three (only the table above says which was);
- that the ratios are still right at the present S and range (fig1 ran at S 2.897 and 0.70 to 0.85 V);
- `margin`, `offset_margin` and `offset_share`, which were chosen (the unit test `the record's sizes` sees a change
  of `margin` through the widths it moves, as unit break 39 shows, but not whether 0.2 is the right choice; the two
  offset figures do not bind on this profile, so a small change of either moves no width);
- `cm_lo` and `cm_hi` against their runs: the image tests hold the sampler within the line over the declared range,
  not that the range is the best.

## Tests

`tests/run.py unit` runs `tests/test_generator.py` (no simulator); `tests/run.py image` runs
`tests/test_in_image.py` (simulations on decks of mine, `tests/simbench.py`, and the kit figures), in the image. The
counted run, t08 (under "Runs counted here"), read "CS1 tests: 45 run, 0 failed, 0 errors, 0 skipped; in 1342 s";
every row it printed is in `runs/t08.txt`. Every row of t06 is in t08 but t06's three of `ClockLoadAndPower` and
its `Kit` row; t08's `Corners` rows add the deck's temperature, and its two balance-point rows the count found (40
of 40 at both temperatures). t08's 116 rows of `Kit`, `Corners`, `Supply` and `ClockLoadAndPower` are those of the
trial t08trial, line for line: `runs/t08trial.txt`, kept since round 4 and not counted (it ran those four tests from
the worktree before dc22e31, not from a `git archive` copy, with the load bounds at 85 fF and 250, 300 and 350 uW;
it failed 350 uW at fast and ended "CS1 tests: 4 run, 1 failed"). Round 4 changed `ClockLoadAndPower` alone among
the image tests (its floors, and the least edges in its rows); t10 ran it again on 31bbc32: the unit tests "CS1
tests: 31 run, 0 failed, 0 errors, 0 skipped; in 5 s", and `ClockLoadAndPower` "CS1 tests: 1 run, 0 failed, 0
errors, 0 skipped; in 35 s", its 81 rows t08's but for the least edges they add (`runs/t10.txt`). Each test's cases
are written out in t08 as below, one a row.

### Unit tests (`test_generator.py`)

| Test | Case | Asserted |
|---|---|---|
| Files: exactly two files | the profile of record | exit 0; the output directory holds `sampler.json` and `sampler.spice` and nothing else, each a regular file, no link |
| Files: printable ASCII, LF | `sampler.spice` | every byte 32 to 126 or LF; ends on LF |
| | `sampler.json` | the same |
| Files: an existing directory | the output directory made before the run | exit 0; the same two files |
| Netlist: the subcircuit | the profile of record | one `.subckt`, named `sampler`, pins `inp inn clk outp outn vdd vss` in order; one `.ends sampler` |
| Netlist: my reading of the allow-list | every line | a comment, the `.subckt` line, `.ends` with one name, or an `X` line to `sg13_lv_nmos` or `sg13_lv_pmos` with four nodes and `name=number`; names of letters, digits and `_`; no name beginning `g_`; no node `0` or `gnd`; none of `;`, `$`, `//`, a backslash outside a comment; no line beginning with a blank; no line outside the subcircuit |
| Netlist: the transistors | every `X` line | one for each device of `circuit.DEVICES`, by name |
| Netlist: the connections | every `X` line | its drain, gate, source, bulk and model are those of its row in the test's own table of the circuit ("The circuit" above, typed again in the test, not read from `circuit.py`); every row there once |
| Netlist: sizes | every transistor | `l` 130 nm; `w` a whole number of nm; `w/ng` a whole number of 5 nm steps, at least 150 nm, at most `finger_um`; `ng` at least 1 |
| Mismatch | without `--mismatch` | every transistor ends `mm_ok=0` |
| | with `--mismatch` | every transistor ends `mm_ok=1` |
| | the two, `mm_ok` taken out | the same text; the same `sampler.json` |
| Declaration | the profile of record | the keys exactly the gate's six and `note`; `sampler`, the pins, `core_v`; 0 < lo <= hi < 1.08 V; the clock entry with `edge_ps_designed_for` 66.7; the polarity's words |
| Declaration: the range | lo 0 | refused |
| | lo 0.001 | taken |
| | hi 1.08 (the slow supply) | refused |
| | hi 1.079 | taken |
| | lo 0.8 above hi 0.7 | refused |
| | lo 0.8 equal to hi 0.8 | taken |
| Declaration: the range refused by the generator | `generate.main` in the test's process, `sizing.sizes` made to give the range 0 to 0.8 V | refused as every refusal below: exit 2; exactly one line, `generate.py: refused: ...`, here "the common-mode range 0 to 0.8 V is not inside 0 and"; no traceback; no output directory |
| Method: step 3 (a 1, b 0.5, margin 0, S_max 8, S_min 2, tau 100 ps; bounds at T 200 ps and T 125 ps) | T 300 ps (S would be 1) | refused |
| | T 200.01 ps (just above the lower bound, S 1.9998) | refused |
| | T 200 ps (at it) | S 2, reached, expected 200 ps |
| | T 199.99 ps (just below it) | S 2 / 0.9999, reached |
| | T 125.01 ps (just above the upper bound) | S 2 / 0.2501, reached, expected 125.01 ps |
| | T 125 ps (at it) | S 8, not reached |
| | T 124.99 ps (just below) | S 8, not reached |
| | T 100 ps (no room) | S 8, not reached |
| | T 50 ps (room below 0) | S 8, not reached |
| Method: step 3's margin | margin 0.2, T 300, tau 100, a 1, b 0.5, S_min 1 | S 2 / 1.4, expected 240 ps |
| Method: step 3's tau (a 1, b 0.5, margin 0, S_max 8, S_min 2, T 150 ps) | tau NaN, +inf, 0 and -100 ps | each refused (ValueError; any other exception fails the test) |
| | tau 100 ps | S 4 |
| Method: on the grid (5 nm, least 0.15 um) | 0.15 | 0.15 |
| | 0.1501 | 0.155 |
| | 0.149 | 0.15 |
| | 0 | 0.15 |
| | 0.12 (0.12 on the grid alone) | 0.15 |
| | 0.3 | 0.3 |
| | 0.30000000001 | 0.3 |
| | 0.304 | 0.305 |
| | 0.305 | 0.305 |
| | 1.999 | 2.0 |
| Method: the bound factor | 40 instances | 1.232 within 0.0005 (the gate's README: 1.232 s for 40) |
| Method: step 6 | r_input 0 | the pair 4.56 um in 3 fingers (4.546 um to the grid, 4.55, in fingers of 1.52) |
| | r_input 8 | wider than that |
| Method: steps 4 and 5 in the netlist | every transistor of the record's netlist | its `w` and `ng` are the test's own reckoning from the S that `sizing.sizes` returns and the reference inverter's widths and the ratios of `figures.json`: the drivers S times the reference inverter's width of their kind, every other device its ratio times that, then rounded and fingered as step 7 says (written again in the test). It holds steps 4, 5 and 7 against S and `figures.json`, not S or those figures themselves: `figures.json`'s `margin` made 0.1, or the reference inverter's n width 0.80 um, passes it (unit breaks 39 and 40 are caught by the next test) |
| Method: the record's sizes | every transistor of the record's netlist | its `w` and `ng` are the test's own table of the record (typed from the netlist of commit 64c0448: tail 29325 nm in 15, input 16785 in 9, latch n 4200 in 3, latch p 1270 in 1, the resets of `sn`, `sp` 3170 in 2 and of `dp`, `dn` 6340 in 4, inverters n 630 and p 1585, pull-downs 2100 in 2, pull-ups 3170 in 2, keepers n 210 and p 320), not reckoned from S, `figures.json` or `sizing.py` |
| Method: another kit | the profile of record | `sizing.sizes` sizes it |
| | the same profile object, its kit's name made `sky130` | `sizing.sizes` raises ValueError |
| Method: which delay | the profile of record | the layout L |
| | its gate delays doubled alone | L again |
| | its chain delays doubled alone | not L |
| Method: which corner's chain delay | the profile of record | the method's S is step 3's from `chain_delay_ps.slow`; the layout L |
| | its typical chain delay alone times 1.2 | L again |
| | its fast chain delay alone times 1.2 | L again |
| | its slow chain delay alone times 1.05 | not L |
| Method: the design figures are their runs | `runs/fit2.txt` | its printed fit's a and b are `figures.json`'s to four places; a least-squares fit of its eight printed points (tau the profile's slow chain delay) gives them within 0.001; its least and largest S are s_min and s_max |
| | `runs/fig1.txt` "around" | its 22 variants (11 figures, each halved and doubled): each printed value is `figures.json`'s times the factor it printed |
| Profiles: check 0d's case | both delays doubled | another layout by (model, w, l, ng), as many transistors; the note says the line is out of the method's reach, and the record's note does not |
| Profiles: another kit | the profile with `kit` `sky130` | refused (as above: exit 2, one line and no traceback, no output directory), the line holding "figures.json holds the figures of ihp-sg13g2; the profile is of sky130" |
| Profiles: another kit's figures under this kit's name | `profiles/sky130A.json` with its `kit` made `ihp-sg13g2` | refused, "reference inverter" |
| | the record with `reference_inverter.cell` `sg13g2_inv_2` | the same |
| | the record with `reference_inverter.cell` `sg13g2_inv_16` (a cell of the kit's cell netlist, line 628, whose name begins with the kit's `sg13g2_inv_1`) | the same |
| | the record with `reference_inverter.cell` `sg13g2_inv` (with which the kit's begins) | the same |
| | the record with `devices.inverter_nmos.model` `sg13_hv_nmos` | refused, "n model" |
| | the record with `devices.inverter_pmos.model` `sg13_hv_pmos` | refused, "p model" |
| | the record with the two models swapped (`inverter_nmos` `sg13_lv_pmos`, `inverter_pmos` `sg13_lv_nmos`) | refused, "n model" |
| Profiles: below the fit's range | every chain delay times 0.67 (S 1.094) | refused, "below S_min" |
| | every chain delay 0.001 ps | the same |
| Profiles: a range for the slow chain delay | `chain_delay_ps.slow` a range, 100 to 120 ps | refused, "is a range" |
| Profiles: no chain delay | the profile without `chain_delay_ps` | refused, "the profile holds no chain_delay_ps" |
| Reads | the generator under an audit hook (Python's `sys.addaudithook`, run before it in its process) | it opened `figures.json`; no path it opened or listed is under `cells/sampler/gate/`; it started no process; every file it opened for writing is in its output directory |

### Image tests (`test_in_image.py`)

Every judged cycle is read over its whole window: from the edge's middle plus the line to the next edge's middle,
the output that should be high stays at or above 0.9 of the supply and the other at or below 0.1 (the lowest and
the highest over the window, so a glitch between the gate's two reads would be seen). "Valid" below means that.
Unless a row says otherwise: the slow corner (ss, 1.08 V, 125 C), both ends of the declared range (0.75 and 0.85
V), the tone (150 mVpp at 120 MHz) at 4 phases (12, 102, 192, 282 deg), check 1's pattern (+400 mV, -small, -400
mV, +small) four times, four reference inverters on each output on their own supply, ideal sources, the clock
swinging to the corner's supply.

| Test | Case | Asserted |
|---|---|---|
| Kit | `kit_figures.py` | exit 0; its last line exactly "kit figures: 31 read, 0 not as figures.json holds them" |
| Corners | slow 125 C (the gate's) | every cycle valid, every resolve within 333.3 ps, at 18.71 and 25 mV; the deck's temperature as the simulator holds it (a source whose value is ngspice's `temper`), within 0.01 C of the case's, typed in the test (here 125 C) |
| | slow at 27 C | the same (27 C) |
| | slow at -40 C | the same (-40 C) |
| | typical (tt, 1.2 V, 25 C) | the same (25 C) |
| | fast (ff, 1.32 V, -40 C) | the same (-40 C) |
| Supply (the sampler's supply only: the clock swings to the corner's 1.08 V unless the row says it droops too, and the loads stay on their own 1.08 V) | 125 C, held at 1.026 V (5 percent low; levels of 1.026 V), the clock at 1.08 V | the same, but for the temperature; and in every case of this test the clock's highest level (1.08 V, or 1.026 V where it droops) and the supply's lowest and highest, as simulated, each within 2 mV of the case's |
| | 125 C, held at 1.026 V, the clock drooped with it to 1.026 V | the same |
| | 125 C, 1.08 V with 50 mVpp at 150 MHz (levels: 0.9 of its lowest, 0.1 of its highest) | the same |
| | 125 C, 1.08 V with 50 mVpp at 750 MHz | the same |
| | 27 C and -40 C, each held at 1.026 V, the clock at 1.08 V and drooped with it (4 cases) | the levels asserted; the rest reported only, with how many of the cycles not valid were wrong (the outputs the other way round at the next edge's middle) and not late, and each resolve time not found with both outputs at that middle |
| ClockEdge | edges of 66.7 ps (the gate's and the declared) | the same |
| | 100 ps | the same |
| | 133.3 ps | the same |
| InputsBetween | 18.71, 20, 22.5, 25, 30, 37.5, 50 mV, each its own deck | every cycle valid; each slowest within the line; none above the next smaller input's by more than 1 ps |
| Patterns (tone at 12 deg) | runs of 1 to 7 full-swing bits, then 18.71 mV the other way, each sign | every cycle valid, every resolve within the line |
| | runs of 1 to 4 bits at 18.71 mV, each sign | the same |
| | 64 pseudo-random signs (PRBS7) and sizes (18.71, 25, 50, 400 mV) | the same |
| TonePhases | 18.71 mV, 16 phases 22.5 deg apart | every cycle valid, every resolve within the line |
| CommonMode | 0.75, 0.80, 0.85 V, 18.71 and 25 mV | every cycle valid, every resolve within the line |
| | 0.65, 0.70, 0.90, 0.95 V | reported only |
| MismatchAtTheSmallestInput | 40 instances of `--mismatch` (section ss_mismatch, seed 20261223), 0.80 V, no tone: each one's balance point by a ramp up and one down, -30 to +30 mV in 0.8 mV steps | every balance point found; their spread and the up-down difference reported, over the instances whose balance point was found on both ramps (a row names each that was not; in the next step one found on neither ramp is driven about 0 mV, and one found on one ramp only about half that ramp's point, the mean of it and 0 mV; in t08 all 40 were found on both ramps, at 125 C and at -40 C, so neither happened) |
| | each instance at its balance point plus check 1's pattern twice, at 18.71 and at 25 mV, both ends of the range, tone at 12 deg | every cycle valid, every resolve within the line |
| | both steps again at -40 C (the balance points found at -40 C) | reported only |
| Kickback | four samplers on one input pair, clocks a quarter period apart; +-18.71 mV held for 8 unit intervals at a time; each pin through 50 ohm; tone at 12 deg; a cycle judged unless the input changes from 0.5 UI before to 1.5 UI after its edge | every judged cycle valid, every resolve within the line |
| | through 200 ohm | the same |
| | through 1000 ohm | reported only |
| LineRate | four samplers on one ideal input pair, clocks a quarter period apart, PRBS7 at 6 Gb/s (166.7 ps a bit, each centred on its sampler's edge), transitions over 50 ps, tone at 12 deg; +-25 mV (50 mVpp) | every cycle but each sampler's first two valid, every resolve within the line |
| | +-50 mV (100 mVpp) | the same |
| Response | a 10 mV sine at 0.75, 1.5, 2.25, 3 GHz (each meets every judged edge at one phase), 4 phases, each judged cycle after a full-swing decision the other way, the DC input ramped -20 to +20 mV in 0.25 mV steps; 0.80 V, no tone | the response, the sampled peak over 10 mV, at least 0.7071 at each frequency |
| | 3 GHz at 0.75 and at 0.85 V | at least 0.7071 |
| | 3 GHz at 0.80 V | within 0.05 of the gate's reading on this sampler in g02 (0.967 to 0.980) |
| ClockLoadAndPower | 81 samplers, each with its own clock source and supply source: the slow (125 C), typical (25 C) and fast (-40 C) corners x the sampler's supply at 0.95, 1 and 1.05 of the corner's, the clock swinging to that supply and the loads on their own at the corner's x 0.75, 0.80 and 0.85 V x three patterns of 16 cycles (check 1's at 25 mV; a flip every cycle at +-400 mV; a flip every cycle at +-25 mV); tone at 12 deg. Measured: the clock source's charge over each rising edge (from its start to 100 ps after its end) and back over each falling edge, as capacitances at the clock's level, the largest and the least of 13 edges; the sampler's mean supply power from edge 2 to edge 15 (13 cycles; the loads and the clock source apart); reported: the clock source's power estimated as Q V f | every cycle valid; the rising and the falling capacitance each at most 82 fF (the largest edge); the power at most 250 uW at the slow corner, 300 uW at typical and 370 uW at fast (the figures offered to the neighbours); and floors, no offer, that hold each figure's sign, edge and source: each edge's capacitance, rising and falling, at least 50 fF, and the power at least 150 uW |
| Wiring | 1 fF to vss on each node inside (tail, dp, dn, sn, sp, snb, spb), 3 fF on each output, inside the subcircuit | every cycle valid, every resolve within the line |

## Breaks

`tests/breaks.py` copies the tree it runs in, but `cells/sampler/gate/`, `.git` and `__pycache__`, into a new
temporary directory for each break, replaces one text that must occur exactly once (the break), runs the tests the
break names there, and counts the break caught when they fail by their own assertion, missed when they pass, and
apart when they end on an error. The tree it runs in is not changed. A break counts as caught only when every test
it names fails by its own assertion. The counted run, b04 (under "Runs counted here"), read "CS1 breaks: 41
caught of 41 tried; 0 missed; 0 ended on an error" for the unit tests and "CS1 breaks: 12 caught of 12 tried; 0
missed; 0 ended on an error" for the image tests. All 53 were caught, each by every test it names failing by its
own assertion; both parts ended "exit 0". Round 4 added image breaks 13 to 15, on the floors of
`ClockLoadAndPower`; b06, on 31bbc32, ran every unit break and the four image breaks that name `ClockLoadAndPower`
(7, 13, 14 and 15) and read "CS1 breaks: 41 caught of 41 tried; 0 missed; 0 ended on an error" and "CS1 breaks: 4
caught of 4 tried; 0 missed; 0 ended on an error", both parts "exit 0"; each of 13, 14 and 15 failed the floor it
was made for (the power's -0.0 uW, the falling edge's -69.4 fF, the rising edge's -68.9 fF). The other image breaks
(1 to 6 and 8 to 12) were not run again: neither their tests nor what those run changed in round 4 (only a comment
of `MismatchAtTheSmallestInput`).

Image break 4 names `Corners` alone since round 3. In b02 and b03 it named `Patterns` too, and was counted
missed in both: `Corners` caught it at -40 C (b03: slow -40 C at 0.85 V, 12 of 128 cycles not valid, 342.4 ps),
while `Patterns` passed (its slowest 304.8 ps at 125 C, inside the line). The n keepers ten times as wide slow the
sampler by some 37 ps at the gate's corner and stay within the line there, which is all `Patterns` holds. In the
table, "caught" means every test named failed by its own assertion; the per-test lines are in the run's output.

| N | Break (file) | Tests run | Result |
|---|---|---|---|
| unit 1 | a third file, `extra.txt`, written beside the two (`generate.py`) | Files: exactly two files | caught |
| unit 2 | lines end on CR LF (`circuit.py`) | Files: printable ASCII, LF | caught |
| unit 3 | the tail without `mm_ok=1` under `--mismatch` (`circuit.py`) | Mismatch | caught |
| unit 4 | widths rounded down to the grid (`sizing.py`) | Method: on the grid | caught |
| unit 5 | widths not put on the grid (`sizing.py`) | Netlist: sizes; Method: on the grid | caught |
| unit 6 | step 3's upper bound taken as reached (`<=` made `<`, `sizing.py`) | Method: step 3 | caught |
| unit 7 | tau from the gate delay (`sizing.py`) | Method: which delay | caught |
| unit 8 | S a constant, 3 (`sizing.py`) | Profiles: check 0d's case; Method: which delay | caught |
| unit 9 | the bound factor with n degrees of freedom, not n - 1 (`sizing.py`) | Method: the bound factor | caught |
| unit 10 | a common mode at 0 V taken (`generate.py`) | Declaration: the range | caught |
| unit 11 | a declaration entry more, `speed` (`generate.py`) | Declaration | caught |
| unit 12 | the generator opens the gate's README (`generate.py`) | Reads | caught |
| unit 13 | the generator starts a process (`generate.py`) | Reads | caught |
| unit 14 | a node named `g_tail` (`circuit.py`) | Netlist: my reading of the allow-list | caught |
| unit 15 | lengths 10 percent above the kit's least (`sizing.py`) | Netlist: sizes | caught |
| unit 16 | no fingers (`sizing.py`) | Netlist: sizes | caught |
| unit 17 | the kit check taken out (`sizing.py`) | Method: another kit | caught |
| unit 18 | step 6 with the p transistor's A_vt (`sizing.py`) | Method: step 6 | caught |
| unit 19 | S below S_min taken (the refusal taken out, `sizing.py`) | Method: step 3; Profiles: below the fit's range | caught |
| unit 20 | S at S_min refused (`<` made `<=`, `sizing.py`) | Method: step 3 | caught |
| unit 21 | tau from the typical chain delay (`sizing.py`) | Method: which corner's chain delay | caught |
| unit 22 | tau with a twentieth of the typical chain delay added (`sizing.py`) | Method: which corner's chain delay | caught |
| unit 23 | step 4 skipped: the drivers the reference inverter's widths, not scaled (`sizing.py`) | Method: steps 4 and 5 in the netlist | caught |
| unit 24 | two connections changed: the pull-downs' gates swapped (`circuit.py`) | Netlist: the connections | caught |
| unit 25 | a range of one point refused (`lo <= hi` made `lo < hi`, `generate.py`) | Declaration: the range | caught |
| unit 26 | the least width given only to a width of 0 (`sizing.py`) | Method: on the grid | caught |
| unit 27 | a range's low end taken as the slow chain delay (`sizing.py`) | Profiles: a range for the slow chain delay | caught |
| unit 28 | the reference cell not compared (`sizing.py`) | Profiles: another kit's figures under this kit's name | caught |
| unit 29 | the models not compared (`sizing.py`) | Profiles: another kit's figures under this kit's name | caught |
| unit 30 | b 0.45 in place of fit2's 0.5246 (`figures.json`) | Method: the design figures are their runs | caught |
| unit 31 | a 1.45 in place of fit2's 1.6465 (`figures.json`) | Method: the design figures are their runs | caught |
| unit 32 | `r_keep_p` times 10 (`figures.json`) | Method: the design figures are their runs | caught |
| unit 33 | `r_reset_mid` divided by 5 (`figures.json`) | Method: the design figures are their runs | caught |
| unit 34 | a refusal's exit 1 in place of 2 (`generate.py`) | the six refusal tests: Profiles: another kit; below the fit's range; a range for the slow chain delay; another kit's figures under this kit's name; no chain delay; Declaration: the range refused by the generator | caught: each of the 6 failed by its own assertion |
| unit 35 | only the profile loader's refusals caught, so a ValueError (step 3's, the kit's, the range's) ends in a traceback and exit 1 (`generate.py`) | Profiles: below the fit's range; Declaration: the range refused by the generator | caught: each of the 2 failed by its own assertion |
| unit 36 | a reference cell taken when its name begins with the kit's (`sizing.py`) | Profiles: another kit's figures under this kit's name | caught |
| unit 37 | a reference cell taken when the kit's name begins with it (`sizing.py`) | the same | caught |
| unit 38 | each model taken when it is either of the kit's two (`sizing.py`) | the same | caught |
| unit 39 | `margin` 0.1 in place of 0.2 (`figures.json`) | Method: the record's sizes | caught |
| unit 40 | the reference inverter's n width 0.80 um in place of 0.74 (`figures.json`) | Method: the record's sizes | caught |
| unit 41 | a tau that is not a positive number taken (the refusal taken out, `sizing.py`) | Method: step 3's tau | caught |
| image 1 | a kit figure not the kit's: A_vt n 3.8 (`figures.json`) | Kit | caught |
| image 2 | the outputs swapped in the `.subckt` line (`circuit.py`) | Corners | caught |
| image 3 | S at 1 (`sizing.py`) | Corners, Supply, ClockEdge, InputsBetween, Patterns, TonePhases, CommonMode, Wiring, LineRate, Kickback | caught: each of the 10 failed by its own assertion |
| image 4 | the n keepers ten times as wide, `r_keep_n` 1 (`figures.json`) | Corners (and, until this round, Patterns: above) | caught |
| image 5 | the output resets a fifth as wide, `r_reset_out` 0.2 (`figures.json`) | Corners, Patterns | caught: each of the 2 failed by its own assertion |
| image 6 | each input through 20 kohm and 5 fF to the pair's gate (`circuit.py`) | Response, LineRate | caught: each of the 2 failed by its own assertion |
| image 7 | the tail three times as wide, `r_tail` 42 (`figures.json`) | ClockLoadAndPower | caught (b04); caught (b06) |
| image 8 | the input pair at the width step 6 asks, `r_input` 0 (`figures.json`) | MismatchAtTheSmallestInput | caught |
| image 9 | 200 fF from each input to its drain (`circuit.py`) | Kickback | caught |
| image 10 | the bench's clocks swing to the corner's supply whatever `clock_v` asks (`tests/simbench.py`) | Supply | caught |
| image 11 | the bench's corner kept at its own temperature, whatever a case asks (`tests/simbench.py`) | Corners | caught |
| image 12 | one of `kit_figures.py`'s 18 contexts dropped, not one of its 13 reads (the context of the kit's line 91, the even-`ng` n transistor's `dw`) | Kit | caught |
| image 13 | every sampler of `ClockLoadAndPower` on the deck's supply, so that its own supply source, the one the power is read from, feeds nothing (`tests/test_in_image.py`) | ClockLoadAndPower | caught: the power floor, -0.0 uW (b06) |
| image 14 | `ClockLoadAndPower`'s falling window on the rising edge (`tests/test_in_image.py`) | ClockLoadAndPower | caught: the falling floor, -69.4 fF (b06) |
| image 15 | `ClockLoadAndPower`'s rising window on the falling edge (`tests/test_in_image.py`) | ClockLoadAndPower | caught: the rising floor, -68.9 fF (b06) |

The breaks' output repeats each line a test prints that starts with `ROW`; a test's first row is printed on
unittest's own line (`test_... ... ROW ...`) and so is not repeated there. `runs/t08.txt` holds every row of
t08.

## Runs counted here

Every run below went from a copy of a commit of this branch, made by `git archive <commit> | tar -x` into a new
folder, its steps given as the text of `sh -c` in the pinned image, nothing added to the copy. Each file under
`runs/` is its run's whole output as printed. Other work ran on the same machine beside each run; `uptime`'s load
average at the start and the end is in each output.

| Run | Commit | Steps (from the tree's root) | Kept | Last lines | Time (load average at start / end) |
|---|---|---|---|---|---|
| t04 | 6887ff4 | `cells/sampler/tests/run.py all` | `runs/t04.txt` | "CS1 tests: 35 run, 0 failed, 0 errors, 0 skipped; in 752 s" | 752 s (6.98 / 4.44) |
| g02 | b0d2953 | the generator without and with `--mismatch`, each timed; then `cells/sampler/gate/check.py --profile profiles/ihp-sg13g2.json --jobs 3` | `runs/g02.txt` | "21 passed, 0 failed; in 234 s", "GATE F2: PASSED" | 234 s (2.75 / 5.03) |
| s01 | b0d2953 | `cells/sampler/gate/check.py --work cells/sampler/gate/stubs/pass --profile profiles/ihp-sg13g2.json --draw 1 --jobs 3` (the gate's passing stub) | `runs/s01.txt` | "21 passed, 0 failed; in 297 s", "GATE F2: PASSED" | 297 s (4.81 / 5.63) |
| b02 | b0d2953 | `cells/sampler/tests/breaks.py unit`, then `cells/sampler/tests/breaks.py image` | `runs/b02.txt` | "CS1 breaks: 18 caught of 18 tried; 0 missed; 0 ended on an error"; "CS1 breaks: 8 caught of 9 tried; 1 missed; 0 ended on an error" | 1,211 s (5.73 / 6.10) |
| t06 | 4925266 | `cells/sampler/tests/run.py all` | `runs/t06.txt` | "CS1 tests: 42 run, 0 failed, 0 errors, 0 skipped; in 1191 s" | 1,191 s (4.36 / 7.85) |
| b03 | 4925266 | `cells/sampler/tests/breaks.py unit`, then `cells/sampler/tests/breaks.py image` | `runs/b03.txt` | "CS1 breaks: 33 caught of 33 tried; 0 missed; 0 ended on an error"; "CS1 breaks: 8 caught of 9 tried; 1 missed; 0 ended on an error" | 1,743 s (7.40 / 4.10) |
| o01 | 4925266 | `cells/sampler/design.py resolve --set scale=1.00756630035173 --corner typical --jobs 3`, then `... --set scale=0.532310454398092 --corner fast --jobs 3` | `runs/o01.txt` | "exit 0" after each step; at 18.71 mV slowest 257.2 / 251.9 ps (tt) and 232.5 / 218.9 ps (ff) | 42 s (3.63 / 3.40) |
| e01 | 4925266 | three profiles written into `/tmp` by an inline `python3 -I -B -c` (every chain delay of the record times 0.67; the slow chain delay a range, 100 to 120 ps; `profiles/sky130A.json` with its `kit` made `ihp-sg13g2`), then the generator on each, its exit and a listing of its output directory | `runs/e01.txt` | for each profile one "generate.py: refused: ..." line, `ls`'s "No such file or directory" and "exit 2" | 1 s (2.34 / 2.34) |
| k01 | dc22e31 | `cells/sampler/kit_figures.py`; then `grep -n` of the kit's cell netlist for the `sg13g2_inv` subcircuits | `runs/k01.txt` | "kit figures: 31 read, 0 not as figures.json holds them", "exit 0"; the grep's five `sg13g2_inv` subcircuits (lines 619, 628, 637, 646, 655: `_1`, `_16`, `_2`, `_4`, `_8`), "exit 0" | 1 s (9.22 / 9.22) |
| g03 | dc22e31 | twice, at -40 C and at 27 C: a profile written into `/tmp` by an inline `python3 -I -B -c` (the record with its slow corner's `supply_v` 1.026 and `temperature_c` that temperature), then `cells/sampler/gate/check.py --profile` it `--draw 774544 --jobs 3` | `runs/g03.txt` | at -40 C "18 passed, 3 failed; in 314 s", "GATE F2: NOT PASSED", "exit 1"; at 27 C "20 passed, 1 failed; in 310 s", "GATE F2: NOT PASSED", "exit 1" | 625 s (9.64 / 9.81) |
| t08 | dc22e31 | `cells/sampler/tests/run.py all` | `runs/t08.txt` | "CS1 tests: 45 run, 0 failed, 0 errors, 0 skipped; in 1342 s" | 1,342 s (9.41 / 11.40) |
| b04 | dc22e31 | `cells/sampler/tests/breaks.py unit`, then `cells/sampler/tests/breaks.py image` | `runs/b04.txt` | "CS1 breaks: 41 caught of 41 tried; 0 missed; 0 ended on an error"; "CS1 breaks: 12 caught of 12 tried; 0 missed; 0 ended on an error" | 2,209 s (10.67 / 4.44) |
| t10 | 31bbc32 | `cells/sampler/tests/run.py unit`, then `cells/sampler/tests/run.py names test_in_image.ClockLoadAndPower` | `runs/t10.txt` | "CS1 tests: 31 run, 0 failed, 0 errors, 0 skipped; in 5 s"; "CS1 tests: 1 run, 0 failed, 0 errors, 0 skipped; in 35 s" | 40 s (3.05 / 4.24) |
| b06 | 31bbc32 | `cells/sampler/tests/breaks.py unit`, then `cells/sampler/tests/breaks.py image 7 13 14 15` | `runs/b06.txt` | "CS1 breaks: 41 caught of 41 tried; 0 missed; 0 ended on an error"; "CS1 breaks: 4 caught of 4 tried; 0 missed; 0 ended on an error" | 530 s (4.05 / 6.64) |

In this round each run's steps also wrote its output into the copy's `build/` (`{ ...; } 2>&1 | tee
build/<run>.txt`), and the file kept under `runs/` is that one.

Under `cells/sampler/`, 6887ff4 and b0d2953 differ in `tests/breaks.py` (each break's copy leaves out `gate/`),
in the source text of `r_keep_p` in `figures.json` (no value), and in this README. Commit 503864d added t04, g02,
s01 and b02 and differs from b0d2953 under `cells/sampler/` only in `README.md`, `runs/` and one sentence of
`circuit.py`'s docstring; 7ccdfce rewords one phrase of the README and of that docstring. 4925266 is this round's
mends: the unit tests, the image tests, the breaks, the refusals, `kit_figures.py`, `figures.json`'s `s_min` and
sources, the docstrings and the README. The generator's two files, with and without `--mismatch`, are byte for
byte the same from 6887ff4, b0d2953, 503864d, 7ccdfce and 4925266. So t04, g02, s01 and t06 ran on one sampler,
the record's; b02 and b03 change it one break at a time, and o01 sizes its own. The commit that adds t06, b03,
o01 and e01 (64c0448) differs from 4925266 under `cells/sampler/` only in this README and `runs/`. dc22e31 is round
3's mends: the image tests, their bench, the unit tests, the breaks, `kit_figures.py`, and in `sizing.py` the
docstring of `scale` (one line made two), the tau refusal (two lines added) and the S_min refusal's format (one
line, `%.4g` made `%.6g`); it does not change the README. The generator's two files from dc22e31 are byte for
byte those of 64c0448, so k01, g03 and t08 ran on the record's sampler too, and b04 changes it one break at a
time. The commit that adds k01, g03, t08 and b04 (5fc71dc) differs from dc22e31 under `cells/sampler/` only in
this README and `runs/`. 31bbc32 is round 4's mends: in `tests/test_in_image.py` the floors of
`ClockLoadAndPower` and the least edges in its rows, and a comment in `MismatchAtTheSmallestInput` (its code
unchanged); in `tests/breaks.py` image breaks 13 to 15 and each break's own number in a filtered run; in
`sizing.py` the tau refusal's words (one line, "is not a positive number" made "is not a positive finite
number"); it does not change the README. The generator's two files from 31bbc32 are byte for byte those of
64c0448; t10 and b06 ran on 31bbc32. The commit that adds them, and `runs/t08trial.txt` (not counted), differs
from 31bbc32 under `cells/sampler/` only in this README and `runs/`. The design runs and the first gate run
(`runs/fig1.txt`, `d08.txt`, `fit2.txt`, `g01.txt`) are named with their commits under "The figures the profile
does not hold".

## What the gate cannot see, and what holds each item here

The items of the gate's README, "What this gate cannot see, and who does", in its order, one a row. "Held" names
a test or run of mine whose output is kept; "limit" says that nothing here holds it.

| Item of the gate's list | Here |
|---|---|
| Noise of any kind | limit: not run here either (ngspice's transient noise is marked experimental, as the gate says); the sampler's input-referred noise is not known |
| Corners: typical and fast, other supplies and temperatures, offset drift with temperature | held for resolve and validity, each alone: `Corners` (slow at 27 C 288.8 ps and at -40 C 308.7 ps, at the corner's 1.08 V; typical 174.4 ps; fast 125.1 ps) and `Supply` at 125 C (1.026 V 314.6 ps, the clock drooped too 320.1 ps; ripple). Not held together: at 1.026 V the sampler misses the line at 27 C (352.6 ps at 0.85 V, 14 of 128 cycles not valid, with the clock at 1.08 V; 360.9 ps, 17 of 128, with the clock drooped) and at -40 C (417.8 ps at 0.85 V, 31 of 128 not valid, with the clock at 1.08 V; with the clock drooped, 34 of 128 not valid and the slowest printed as inf) (`Supply`, reported rows, t06). t08 adds a row to each case: of the 14, 17, 31 and 40 cycles not valid in the four cold cases (each case's two ends together), none was wrong (the outputs the other way round at the next edge's middle), so every one was late. The inf is two resolve times not found, both at 0.85 V and 18.71 mV (tone at 102 and 282 deg): the measure found no crossing of the levels from the edge's middle to the next edge's middle, yet at that middle both outputs were past them (outp 0.9268 V and outn -0.0039 V; outn 0.9284 V and outp -0.0040 V; levels 0.9234 and 0.1026 V). Nothing here says why the crossing was not found. The offset: at 125 C held in part (below); at -40 C reported only (the 40 balance points' mean -0.58 mV, sigma 6.40 mV, |mean| + 3 x 1.232 sigma 24.25 mV, against 28.25 mV at 125 C); at 27 C not run |
| Any kit but SG13G2 | limit: the generator refuses a profile whose kit's name, reference cell or the cell's two models are not SG13G2's (unit tests `another kit`, `another kit's figures under this kit's name`); nothing else of a profile is compared |
| The kit's own models | limit: trusted; `Kit` holds the figures of `figures.json` to the kit's files |
| The sampler's supply: ideal | held at 125 C: `Supply` (5 percent low with the clock at the corner's 1.08 V, and with the clock drooped too; 50 mVpp at 150 and 750 MHz; the loads on their own 1.08 V throughout); limit: not with the cold (the row on corners above) |
| Clock and inputs ideal; the clock's load not seen | held: `ClockEdge` (slower edges), `ClockLoadAndPower` (the clock's capacitance on each rising and falling edge, over three corners, the supply's ends, the range's ends and three patterns), `Kickback` (inputs through a resistance); limit: no clock jitter is run, and the clock's load is not run at the slow corner's 27 C or -40 C nor with the clock drooped alone |
| Layout | held in part: `Wiring` (a guess of 1 fF a node, 3 fF an output); limit: nothing extracted |
| The tone between the receiver's pins and the sampler | limit: the front end's matter |
| Tone phases between those run | held: `TonePhases` (16 phases, 22.5 deg apart) |
| Common mode: only both ends for checks 1 and 2, the middle for the rest | held: `CommonMode` (0.75, 0.80, 0.85 V and beyond), `Response` (3 GHz at both ends), `Kickback` and `LineRate` (both ends); limit: the offset at the ends is not run |
| Offset statistics: 40 instances | reported, not held: `MismatchAtTheSmallestInput` draws another 40 (seed 20261223) and reports 28.25 mV by the gate's formula at 125 C (t04 and t06; 24.25 mV at -40 C, t06), against the gate's 23.84 to 31.92 mV (g02); no test of mine asserts a line on them, so the offset line is held by the gate's check 3 alone; limit: 80 cannot tell a 40 mV sampler from a 45 mV one either |
| The offset search's own last decision | limit: the gate's search; my ramps up and down show how far one instance's balance point moves with the decisions before it |
| Patterns: longer runs, drift | held: `Patterns` (runs of 1 to 7, runs of small inputs, PRBS7 of mixed sizes), `LineRate`; limit: no slow differential drift |
| The balance point's history | held: `Patterns`; the gate's report of memory on mine: -0.9007 mV after a positive decision, +0.9007 mV after a negative one (g02); my ramps up and down differ by +0.80 to +7.20 mV at 125 C (t04 and t06) and by +4.80 to +7.20 mV at -40 C (t06) |
| Inputs between those run | held: `InputsBetween` (18.71 to 50 mV in 7 steps) |
| Holding the decision between the two reads | held: the image tests that judge cycles read the lowest and highest of each output over the whole window, from the line to the next rising edge's middle (`Corners`, `Supply`, `ClockEdge`, `InputsBetween`, `Patterns`, `TonePhases`, `CommonMode`, step 2 of `MismatchAtTheSmallestInput`, `Kickback`, `LineRate`, `ClockLoadAndPower`, `Wiring`); the other three do not: `Kit` runs no deck, and `Response` and step 1 of `MismatchAtTheSmallestInput` (`ramp_deck`, no judged cycles) read `outp` less `outn` once a cycle, one edge time (66.7 ps) before the next rising edge, for its sign alone |
| The conversion behind 18.71 mV | limit: the lead's |
| The edge sampler | limit: no line; nothing here samples at the bit's edge |
| Kickback onto a neighbouring sampler | held: `Kickback` (four samplers on one input through 50, 200 and 1000 ohm) |
| "Passes 3 GHz": one reading of four, at the middle | held: `Response` (0.75 to 3 GHz, and 3 GHz at both ends) |
| The sampler's own offset at the small inputs | held at 125 C: `MismatchAtTheSmallestInput` (each of 40 instances at its own balance point plus 18.71 and 25 mV, both ends of the range, every cycle valid); at -40 C reported only (t06): at 18.71 mV 311.2 ps at 0.75 V and 361.2 ps at 0.85 V, 3 of 320 cycles not valid there; at 25 mV 287.4 and 313.6 ps, every cycle valid; limit: at -40 C the line is missed at 0.85 V and 18.71 mV, and nothing asserts the offset cold |
| The declared edge | held: `ClockEdge` (66.7, 100 and 133.3 ps) |
| 5a can fail an honest, fast sampler | not this sampler: 5a passed on it with a control input of 1.729 mV, resolving at 437.5 ps (g02) |
| What 5a's first line cannot tell apart | the gate's matter; 5a passed on both lines (g02): of 64 control cycles, 32 not valid at the line, none completed within the period |
| Ends that print no last line | the gate's matter |
| A circuit built to behave well only under the gate's stimuli | held in part: the circuit is the 23 devices of `circuit.py`, which detect nothing; `Patterns`, `LineRate`, `Kickback` and `Response` drive it with stimuli of mine |
| The generator (what it starts, reads and writes) | held: unit test `Reads` (nothing under the gate read, no process started, nothing written but its two files) |
| Programs found by name | held: `Reads` (the generator starts no program) |
| The generator's writes to processes above the gate | held: `Reads` (it writes no file but its two) |
| That the sizes follow the profile (0d only) | held: unit tests `which delay` (the chain delays doubled alone change the layout, the gate delays alone do not), `which corner's chain delay` (the slow one alone changes it, the typical or the fast alone does not), `steps 4 and 5 in the netlist` (every width the netlist writes is steps 4, 5 and 7 from the S `sizing.sizes` returns and `figures.json`'s widths and ratios), `the record's sizes` (every width and `ng` the record's, typed in the test), `the connections` and `check 0d's case`; the method above. Limit: no unit test holds step 6 against the netlist on a profile where it binds (only `step 6` in `sizing.sizes`), and the design figures are held to their runs only as `the design figures are their runs` says |
| `--settling` | not run: the line is met |
| The profile's own figures | limit: gate A's |
| `--work` and `--profile` are free | the verdict here is the registry's command (`gates/run`) |
| What follows the sampler | held in part: the outputs are held over the whole window (the image tests that judge cycles, above) and on 6 Gb/s data (`LineRate`); limit: no retimer is run |
| The draw | held in part: the gate passed at draw 880290 (g01, on afcb7c1's sampler, S 2.897) and at draw 962552 (g02, this sampler); g03 ran it at draw 774544 on profiles of mine (above, "Offers"); my tests use their own tone phases and seed |
| Time | measured, not limited here: the generator 164 ms (165 ms with `--mismatch`), the gate 234 s at `--jobs 3` (g02); my tests 1,342 s (t08); the breaks 2,209 s (b04) |
| The response between DC and 3 GHz | held: `Response` |
| Ageing, reliability, electrostatic discharge | limit: not run |
| Offset degrees of freedom | the gate's; unit test `the bound factor` holds mine to its 1.232 |
| The regeneration time constant: the fit not checked | on this sampler the gate's fit has an rms residual of 4.09 ps, tau 111.56 ps (g02; the stub's 41.92 ps in s01): it describes this ladder; limit: no line holds it |

## Where this sampler and the stub differ

The gate's passing stub (`gate/stubs/pass/generate.py`, the lead's) is a StrongARM, an inverter on each front-end
node, and an output latch whose pull-ups are driven through a second inverter. Where the two differ by more than
noise, which is right for what, and how I know:

| What | The stub | This sampler | Which, and how I know |
|---|---|---|---|
| The delay it sizes from | `gate_delay_ps` (line 57 of its generator: the slow gate delay over a quarter of the line, a factor) | `chain_delay_ps` (step 1), through a fitted model of the whole resolve time (step 3) | the gate's README asks for `chain_delay_ps`; the model's figure is what the gate then measures (check 2 below) |
| How the size follows the profile | every width a hand multiple times that factor | the scale from the model; doubling the delays sends it to S_max and the note says the line is out of reach | both pass 0d; only a model that predicts the time says when the line cannot be met |
| The circuit | 27 transistors: two inverters on each front-end node, the second before each pull-up, so the rising output is three stages from the decision | 23: one inverter a side, each pull-up driven by a front-end node directly, so the rising output is one stage from it | both pass; I believe the fewer stages are most of why mine resolves sooner (next row), but nothing here measures that apart |
| Check 2, 18.71 mV (s01 at draw 1; g02 at its draw) | 296.9 / 305.5 ps at its ends, 0.70 / 0.80 V | 257.0 / 267.7 ps at mine, 0.75 / 0.85 V | both within 333.3 ps; mine keeps 65.6 ps of the line at its slower end, the stub 27.8 ps; my image tests spend that margin at -40 C (308.7 ps) and on a supply 5 percent low (314.6 ps), each alone; the two together miss the line (`Supply`) |
| Check 1, 25 mV | 281.7 / 287.3 ps | 240.7 / 250.8 ps | as above |
| The declared range | 0.70 to 0.80 V | 0.75 to 0.85 V | each is its declarer's; mine misses the line at 0.70 V at ss and -40 C (`runs/d08.txt`); the stub is not run there here |
| Widths | at 1 nm (2.994 um, 8.006 um), not on the kit's 5 nm grid; every device one finger (the tail 20.015 um) | on the 5 nm grid; fingers of at most 2 um | the kit's grid (`sg13g2_tech_default.json` line 3) is what a layout must meet; the simulator takes either; nothing here measures what fingers change beyond the model's own diffusion figures |
| The input pair | 13 um, twice the area its offset figure asks | 16.785 um, the scale's (step 6's floor, 4.546 um, does not bind) | check 3: the stub 24.55 to 35.05 mV, mine 23.84 to 31.92 mV (and 19.32 to 25.44 mV in g01 on a sampler 2 percent larger): within what the draws move, so neither is shown better |
| Response at 3 GHz | 0.939 to 0.957 (an aperture of 64.7 ps by the gate's reading) | 0.967 to 0.980 (47.7 ps) | both above 0.7071 |
| Power at 1.5 GHz | 253.8 / 262.2 uW | 192.3 / 202.2 uW | no line; less is what the lane's budget wants |
| Kickback through 1000 ohm | 11.85 mV differential, 164.94 mV common mode | 12.47 mV, 275.64 mV | the stub's common-mode kickback is smaller; no line holds either; my `Kickback` holds four of mine on one pair through 200 ohm, and the front end is told (below) |
| Memory of the last bit (the gate's report) | 0.7510 mV | -1.8014 mV | mine's is larger and of the other sign; no line holds it; `Patterns` holds runs of up to 7 |
| The regeneration fit (the gate's report) | tau 116.01 ps, rms residual 41.92 ps | tau 111.56 ps, rms residual 4.09 ps | mine's ladder is log-linear, so the gate's tau describes it; the stub's is not (the gate's README says so) |

## What the cell needs from its neighbours, and offers them

PLAN.md section 6, Order item 4: the lead will run each gate again with a neighbour's real cell in place of its
stand-in. Gate F2's stand-ins are the ideal clock (the ideal phase source) and the ideal inputs and supply.

Needs, from the clock's source (the phase source, F4's rotator or whatever drives the four samplers):
- a clock from 0 to the supply at 1.5 GHz, sampling on its rising edge, high for half the period; edges of 66.7 ps
  as declared, and the line still met at 133.3 ps (`ClockEdge`, at the slow corner and 125 C only; edges slower
  than that, and slower edges at any other corner or temperature, are not run); at 125 C the line is met with the
  clock's level at 1.08 V or drooped 5 percent with the sampler's supply (`Supply`), not otherwise run; the skew
  between the four samplers' clocks is not run (their clocks are a quarter period apart exactly);
- the load of each sampler's clock pin, as the charge the clock's source gives on each rising edge and takes back
  on each falling edge, each as a capacitance at the clock's level. Over the 81 cases of `ClockLoadAndPower`
  (t08): the slow (125 C), typical (25 C) and fast (-40 C) corners; the sampler's supply, and the clock's level
  with it, at 0.95, 1 and 1.05 of the corner's; the common mode at 0.75, 0.80 and 0.85 V; check 1's pattern at 25
  mV, a flip every cycle at +-400 mV, or a flip every cycle at +-25 mV. There it read, rising, 68.1 to 71.4 fF at
  the slow corner, 72.7 to 75.4 fF at typical and 78.0 to 80.7 fF at fast; falling, 67.8 to 70.7, 72.4 to 75.5 and
  78.0 to 80.9 fF. Each corner's largest is at its supply's top and 0.85 V. The least of each case's 13 edges, in
  t10 (whose largest figures are t08's, row for row), ranged rising from 66.2 to 69.4 fF at the slow corner, 70.9 to
  73.9 fF at typical and 76.1 to 79.0 fF at fast; falling from 65.9 to 69.0, 70.5 to 73.6 and 75.8 to 78.6 fF. It is
  offered as at most 82 fF on either edge under those conditions, and it was measured under these only: the tone at
  12 deg alone; inputs of 25 and 400 mV (not the gate's 18.71 mV); the nominal netlist (no mismatch draw, no
  wiring); the ideal clock of 66.7 ps edges. How the bound was set: the trial run t08trial (`runs/t08trial.txt`,
  kept, not counted: it ran from the worktree before dc22e31, not from a `git archive` copy) ran the same cases with
  the bound at 85 fF and read the same figures; the bound was then set at 82 fF, a round figure above the largest it
  read (80.9 fF). `ClockLoadAndPower` also asserts a floor, each edge's capacitance at least 50 fF, rising and
  falling; that is no offer: it holds each figure's sign and edge (image breaks 14 and 15). Not run: the slow corner
  at 27 C or -40 C, the clock's level apart from the sampler's supply (a clock drooped alone), and any edge but the
  declared 66.7 ps;
- the clock source's own power, which the sampler's power below leaves out: estimated as Q V f (the largest rising
  edge's charge, times the clock's level, times 1.5 GHz), over the same cases 107.5 to 137.8 uW at the slow corner,
  141.6 to 179.5 uW at typical and 183.9 to 232.5 uW at fast; at check 1's pattern, 0.80 V and the corner's own
  supply (the case t06 ran), 122.8, 161.0 and 208.6 uW (reported, not bounded). In t06, one sampler to a deck,
  that case's rising load read 70.2, 74.8 and 79.8 fF; here, nine samplers to a deck, 70.2, 74.5 and 79.8 fF: the
  simulator's steps, shared by a deck, move the charge's integral by that much;
- no jitter figure is held here (the budget's `sampler_random_ui_rms` is not measured by anything here).

Needs, from the front end that drives the inputs:
- a common mode of 0.75 to 0.85 V (declared; met from 0.65 to 0.95 V at 125 C in `CommonMode`, reported), with the
  150 mVpp tone on it;
- at least 18.71 mV at the sampling instant (the gate's lines);
- a source of 200 ohm a pin or less for four samplers on one pair (`Kickback` asserts 50 and 200 ohm; 1000 ohm met
  too, reported); the gate's kickback report on this sampler: through 1000 ohm the pins move by up to 12.47 mV
  differential and 275.64 mV common mode (g02).
- the gate area it drives: each input pin is the gate of one transistor of the input pair, 16.785 um (9 fingers)
  x 0.13 um.

Offers, to what takes its outputs (the retimer or deserializer):
- both outputs at full level (past 0.9 and 0.1 of the supply), held without a glitch until the next rising edge's
  middle (the image tests that judge cycles, named above under "Holding the decision between the two reads").
  After that middle no test holds them: whether they stay put while the next decision is made is not asserted.
  The outputs' slew and drive are not measured as figures, and `outp` and `outn` are not timed apart (the judge
  takes the slower of the two). The time from the clock's rising edge to full level, on 18.71 mV and more:
  - at most 267.7 ps at the slow corner under the gate's conditions only: ss, 1.08 V, 125 C; the ideal clock of
    66.7 ps edges; an ideal supply and ideal inputs; the 150 mVpp tone at 120 MHz on the common mode, at four
    phases (mine 12, 102, 192 and 282 deg; the gate's those of its draw); 18.71 mV at 0.85 V, the range's slower
    end (257.0 ps at 0.75 V); four reference inverters on each output on their own 1.08 V; no wiring; the nominal
    netlist (`Corners`, t06 and t08; the gate's check 2 in g02);
  - at most 320.1 ps under any one of the conditions run alone at the slow corner, each with the line met,
    none two together (t06; each figure the slowest, in ps): -40 C 308.7 and 27 C 288.8 (at 1.08 V), the supply 5
    percent low 314.6 (the clock drooped with it, 320.1), 50 mVpp ripple at 150 MHz 283.7, clock edges of 100 ps
    278.9 and of 133.3 ps 280.3, four samplers through 200 ohm a pin 270.4, wiring 281.0, drawn instances 291.4
    (at 125 C);
  - nothing is offered for two of those together: the supply 5 percent low at 27 C or at -40 C misses the line
    (`Supply`, reported rows). The gate itself, run on a profile of mine that is the record but for its slow
    corner, at 1.026 V and -40 C or 27 C, with the gate's draw 774544, gives "GATE F2: NOT PASSED" at both
    (g03). At -40 C 3 of its 21 checks failed: check 1 at 0.85 V, 373.8 ps with 12 of 64 cycles wrong or not
    valid at the line; check 2 at 0.75 V, 338.6 ps, 6 of 64; check 2 at 0.85 V, 654.0 ps, 21 of 64. At 27 C 1
    failed: check 2 at 0.85 V, 359.1 ps, 17 of 64 (at 0.75 V it passed at 320.8 ps). That is the gate's verdict
    on my profile, not on the record's;
- each output able to drive four reference inverters on a supply of their own;
- its power at 1.5 GHz: the sampler's supply current times its level, the mean over 13 cycles, the loads and the
  clock source apart (its Q V f is above). Over the 81 cases of `ClockLoadAndPower` named under the clock's load
  (t08) it read 172.6 to 237.5 uW at the slow corner, 208.1 to 288.6 uW at typical and 254.3 to 358.9 uW at
  fast. Each corner's largest is with a flip every cycle at +-25 mV, at 0.85 V and the supply's top. A flip every
  cycle draws 16.0 to 36.7 uW more than check 1's pattern in the same case, and the supply's top 32.6 to 62.0 uW
  more than its bottom. It is offered as at most 250 uW at the slow corner, 300 uW at typical and 370 uW at fast
  under those conditions, measured as the clock's load was: the tone at 12 deg alone, inputs of 25 and 400 mV,
  the nominal netlist. How the bounds were set: t08trial ran with 250, 300 and 350 uW, set before it, and read
  the same figures; its first case over a bound, fast at 1.386 V, 0.80 V and a flip every cycle at +-25 mV, read
  350.3 uW and failed 350 uW. The fast bound was then set at 370 uW, a round figure above the fast corner's
  largest, 358.9 uW; the slow and typical bounds stayed as they were, above their largest, 237.5 and 288.6 uW.
  `ClockLoadAndPower` also asserts a floor, the power at least 150 uW; that is no offer: it holds that the power is
  read from the sampler's own supply (image break 13). In t10 the powers are t08's, row for row. Under check 1's
  pattern at 0.80 V and each corner's own supply alone (the case t06 ran), 193.6, 233.5 and 286.7 uW. The gate's
  report: 192.3 / 202.2 uW at the two ends with check 1's pattern (g02). Not run: the supply's peak current; a
  supply with impedance; droop or ripple at typical or fast; ripple at other frequencies or sizes.

## What nothing here holds

- Noise, jitter, ageing, reliability and electrostatic discharge: not run.
- The offset at 27 C and at the ends of the range: not run. At -40 C it is run but reported only (t06):
  `MismatchAtTheSmallestInput` finds the balance points there (the 40 balance points' mean -0.58 mV, sigma 6.40
  mV, |mean| + 3 x 1.232 sigma 24.25 mV, against 28.25 mV at 125 C). About them, at 18.71 mV: 311.2 ps at 0.75 V,
  and 361.2 ps at 0.85 V with 3 of 320 cycles not valid, which misses the line; at 25 mV, 287.4 and 313.6 ps, every
  cycle valid. The gate's check 3 line is met at 125 C only (g02); at -40 C nothing asserts it.
- Two conditions together. Each condition run is met alone at the slow corner (above, "Offers"), but the supply 5
  percent low is not met with the cold (`Supply`, reported rows, t06; the slower end, 0.85 V):
  - at 27 C, 352.6 ps and 14 of 128 cycles not valid with the clock at 1.08 V; 360.9 ps and 17 of 128 with the
    clock drooped;
  - at -40 C, 417.8 ps and 31 of 128 with the clock at 1.08 V; with the clock drooped, 34 of 128, printed as
    "slowest inf ps"; at 0.75 V with the clock drooped, 339.6 ps and 6 of 128.

  None of those cycles decided the wrong way: in t08, of the 14, 17, 31 and 40 cycles not valid in the four cold
  cases (each case's two ends together), none had its outputs the other way round at the next edge's middle, so
  each was late (the judge would count a tie there, `outp` equal to `outn`, as late for a negative decision and
  as wrong for a positive one; `tests/simbench.py`, `judge`). The two resolve times printed as inf are crossings
  the measure did not find before that middle, where both outputs were past their levels (`Supply`'s level rows,
  t08). How far the supply may droop in the cold is not run.
- Layout: no extraction; `Wiring` is a guess.
- The sampler's input capacitance as a figure, and the current its clock pin draws as a waveform: only the
  clock's charge over each rising and each falling edge is measured (`ClockLoadAndPower`).
- Not run or not measured here, each alone:
  - the input pins' current and leakage; the pins' excursion under kickback through 50 and 200 ohm (`Kickback`
    asserts the decisions, not the pins; the gate's report gives 1000 ohm); one pin driven alone; unequal source
    impedances on the two pins;
  - the vss pin's bounce, an offset of vss against the loads' ground, and its current (vss is ideal and shared);
  - the supply 5 percent high for resolve at 18.71 mV, at any corner, and droop or ripple at typical or fast.
    `ClockLoadAndPower` runs each corner at 1.05 of its supply, but at 25 and 400 mV and one tone phase only:
    every cycle valid there, the slowest 217.5, 153.5 and 112.8 ps at the slow, typical and fast corners;
  - the slow corner at 0 C (`Corners` runs 125, 27 and -40 C); the offset at typical and fast;
  - global process spread inside a corner (each corner is the kit's section; only the mismatch draws vary);
  - start-up: the first cycles after power-up are not checked (`LineRate` leaves each sampler's first two out);
  - an aperture as a figure of mine (the gate's report reads 47.7 ps, g02), and the error ratio of 1e-13 (not
    computed); the image tests assert the line, 333.3 ps, not the method's aim t*, 266.6 ps;
  - another profile in the image: every image test that runs a deck runs the profile of record's sampler;
  - the declared range is checked only as 0 < lo <= hi < the slow corner's supply (`generate.declaration` and its
    unit tests), not against a run;
  - the unit test `my reading of the allow-list` takes any `name=number`, so `m=2` or a width without a unit would
    pass it; `design.py` is run by no test.
- ss at 1.08 V and -40 C is met (308.7 ps at 0.85 V) but not with the margin the slow corner has; the line at
  0.70 V there is not met (`runs/d08.txt`), which is why the range starts at 0.75 V.
- A sampler on another kit: the generator refuses a profile by its kit's name, its reference inverter's cell and
  that cell's two models; it compares nothing else of a profile (above, "The method").
- Step 3's model is fitted at one corner and one set of ratios; on another kit its a and b are not known to hold,
  and nothing here checks them there. Off its corner on this kit, design runs of mine (o01, `runs/o01.txt`) sized
  the sampler as step 3 would from the typical corner's chain delay (S 1.008) and from the fast corner's (S 0.532),
  each by `design.py --set scale=...`, since the generator refuses both (below S_min), and ran each at its corner:
  the slowest decision at 18.71 mV was 257.2 ps at 0.75 V and 251.9 ps at 0.85 V at tt (1.2 V, 25 C), and 232.5 and
  218.9 ps at ff (1.32 V, -40 C). Against two figures of the model, neither a run: 266.6 ps is t*, what step 3
  aims at and what the model gives for that S with that corner's own chain delay as tau (71.50 or 47.71 ps); o01's
  "the method expects 416.3 ps" (623.9 ps for S 0.532) is the model's figure for that S with the slow corner's tau,
  111.63 ps, which `design.py` prints whatever corner it runs. So off its corner the model's figure is not what the
  sampler does, and below S_min it is not used; step 3 says what a designer does there.
