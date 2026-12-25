# The gate of parcel F3: the output stage

This directory is the lead's (drafted by GF3, 2026-12-09; revised by GF3R and GF3R2, 2026-12-10, GF3R3,
2026-12-11, GF3R4 and GF3R5, 2026-12-21, and GF3R6, 2026-12-24: the pad-capacitance control revised on the owner's
word). Parcel F3 builds what must pass it, owns everything else under `cells/txstage/`,
and may not change anything here. A change here is a seam commit.

Run it from the root of the repository, inside the pinned image:

```
python -I env/run -- python3 -I -B cells/txstage/gate/check.py --jobs 4
OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B cells/txstage/gate/check.py --jobs 4      (on aibox)
```

With no `--generator` it judges the parcel's work, `cells/txstage/generate.py`. This is the command proposed for the
registry; once the gate is registered and that file exists, `python -I gates/run` runs it too.

Options:
- `--generator PATH` (default `cells/txstage/generate.py`).
- `--profile PATH` (default `profiles/ihp-sg13g2.json`, parcel A's; the first line names the one used).
- `--seed N`: the tones' phases are offset by a fraction of one step drawn from N; without it a seed is drawn and
  printed, so a run can be made again. The kept controls give `--seed 1`.
- `--jobs N`: simulator processes at once (default 1, `authority.json` `runs.jobs_default`). The printed lines do
  not depend on N, except which run is named when more than one of the runs started together fails: the first in their
  order at 1, the first to end above it (`Jobs` in the tests runs the whole judging through the real pool at 1 and 3;
  one control was run at 1 and at 4, `controls/MACHINES.txt`). A worker process that ends before its run is done
  (killed, out of memory) is a FAIL by name.
- `--only interface|ideal|eye|jitter`: a part run for the parcel's own iterations; it prints its lines and no
  verdict (exit 3).
- `--full`: the uncorrelated jitter at every rate, not only the highest; no verdict (exit 3). See "Time".
- `--rate-gbps-lower R` and `--uncorrelated-ui-lower X`: see "The lower line".
- `--control-bench untripled`: the pad-capacitance control's run at three times the pad's capacitance is made at the
  top capacitance, a bench that does not triple the pad, which the control must FAIL. It says so on a line of its own
  before any judged line, and on the control's report line; it takes no other value, and exists for the gate's own
  failing control ("The pad-capacitance control").

The last line is `GATE F3: PASSED` or `GATE F3: NOT PASSED`; anything else means it did not finish and shows
nothing. An error the gate does not expect ends on its own line `FAIL   the gate stopped: <type>: <text>` (with
`LOWER: ` after `FAIL   ` in a lower run), escaped and cut to 200 characters, then a FAIL line for processes that
could not be stopped, if there are any, then any module check's FAIL lines (limit 11), then `GATE F3: NOT PASSED`.
A run given `--rate-gbps-lower` or `--uncorrelated-ui-lower`, in options the gate reads, prints a block that says it
is judged at a looser line before any other line and again directly above its last line ("The lower line").

What a PASSED does not say, in plain words: the gate runs 64 of the 256 clock-error combinations and predicts the
rest from a fit of single edges and pairs. A stage whose width depends on four or more clock edges together can be
held wider than it truly is, and pass, with nothing in the fit showing it: by about the effect's own size on made-up
stages (for an effect of 5 ps, up to 0.0246 UI, 4.9 ps, in a scan, and 0.0311 UI, 6.2 ps, on stage W1); nothing the
gate measures bounds it ("The clock errors", limit 2). It also does not judge whether `authority.json`'s values are sensible (a reviewer must; "The lines").

A run leaves under `build/`: `build/txstage_gate/netlist.spice`, `netlist_slower.spice` and `profile_slower.json`
(the generator's two netlists and the slower profile, overwritten each run), and `build/sim/`, where each simulator
run's directory is removed when its figures are read (one left behind means a run that stopped). The tests leave
two of them, `build/txstage_gate/netlist_slower.spice` and `profile_slower.json`, and nothing else in the tree, no
`__pycache__` (GF3R3's run 3, twice, from a copy of the tree with no `build/`; every Python child carries `-B`; the
`Plant` tests work in a copy of the tree in a temporary directory, removed after).

## What the parcel must provide

- `cells/txstage/generate.py`, called as `python3 -I -B cells/txstage/generate.py --profile PATH --out PATH`, from the
  tree's root, both paths absolute. It writes one SPICE netlist to `--out` (`build/txstage_gate/netlist.spice`), ends
  with exit code 0 within 300 s (`interface.generator_timeout_s`), and writes nothing else in the tree outside
  `build/` (`gates/run` compares the tree after every step). Its standard output is thrown away. If it exits with
  another code, the end of its error output is shown: the gate keeps the last 4,000 bytes and shows the last lines of
  those, at most 20, each cut to 200 characters; the count of lines it prints is of what it kept.
- `-I` leaves both the script's directory and the tree's root off `sys.path`: a generator that imports
  `spec/profile.py`, `sim/kits.py` or a module of its own puts the directory there itself, as `stubs/sst_stub.py`
  does with the root.
- Its input is the profile (`spec/profile.py` loads it). It holds the slow corner, the inverter's delays
  (`gate_delay_ps`, `chain_delay_ps`) and its input capacitance. It holds no transistor length: the shortest gate is
  0.13 um for the low-voltage transistors, the low end of `l` in `authority.json` `interface.kit_device_limits`
  (from the kit's model file, read once).
- Its sizes come from the profile: the gate also runs it on a copy of the profile with every gate and chain delay
  times 1.5 (`interface.second_profile_factor`; `--out` is then `netlist_slower.spice`, which is not simulated) and
  requires the text of at least one transistor's `w=` to change; another count of transistors with a `w=` is taken as
  a change too.
- When the generator ends, any process it started that still runs is stopped, and only then is `--out` read: what a
  helper writes after the generator's own process has ended is lost. The gate then does not say that a helper was
  stopped: one stopped before it wrote shows as `the generator wrote no file at --out`, one stopped half-way as a
  netlist refused. Wait for every helper before the generator ends.
- In that netlist, `.subckt txstage d0 d1 d2 d3 ck0 ck1 ck2 ck3 dem0 dem1 outp outn vdd vss`, in that order.
- `vdd` is the core supply at the corner (1.08 V at SG13G2's slow corner), `vss` ground. The gate drives `vdd` from
  an ideal voltage source (no resistance, no inductance; with the tone of "The uncorrelated jitter" added on those
  runs): supply droop and bounce from the stage's own current are not seen.
- `ck0..ck3`: phases 0, 2, 4 and 6 of the ideal eight-phase source (`sim/phases.py`, a stand-in), at a quarter of
  the bit rate, edges a tenth of the period, duty one half. Clock k rises k bit times after clock 0.
- `d0..d3`: bit g of the stream is on input d(g mod 4), the bit to send in clock (g mod 4)'s window. Input dk
  changes once per clock period, its edge centred 1 UI before clock k's rising edge and, as the clocks' edges are, a
  tenth of the clock's period long. 1 is vdd.
- The clocks and the data are ideal voltage sources: the load the stage puts on them is neither held nor reported.
- `dem1 dem0`, static: 00 no de-emphasis, 01 3.5 dB, 10 6 dB. The gate never simulates 00 and never uses 11.
- `outp - outn` is positive for a 1, at the receiver's side of the pad network. The latency is the parcel's.
- The netlist holds subcircuits only, by an allow-list (`authority.json`, `interface`): comments, blank lines,
  `.subckt`/`.ends`, and element lines X, R and C inside a subcircuit; an X line names a subcircuit of the netlist
  or one of the kit's devices, with the listed parameters and plain numbers. Everything else is refused by name.
  Each element is one line from its first column, its words parted by single spaces, with no `+` line after it. A blank
  at the end of a line that is not a comment is refused.
  An X line on a subcircuit of the netlist takes no parameter, `m` among them: place it as many times as it is used.
- An R or a C line is `name node node value`: `R1 a b 50`, not `R1 a b r=50`. A value is a plain number with at most
  SPICE's scale letter after it (`10u`, `1.5k`, `2e-6`). An R's or a C's may end in its unit (`50ohm`, `10fF`); a kit
  device's `w` and `l` take no metre: `w=10u` is right and `w=10um` is refused.
- One element name written twice in a subcircuit passes the screen and then stops the simulator: the gate prints
  `FAIL   the gate could not judge: run <its name>: the simulator stopped`, the simulator's words and NOT PASSED.
- The kit's devices: `sg13_lv_nmos`, `sg13_lv_pmos`, `sg13_hv_nmos`, `sg13_hv_pmos` (nodes drain, gate, source, bulk;
  parameters `w l ng m mm_ok`, `w` the whole width of its `ng` fingers), `rsil` (three nodes; `w l m mm_ok`), `rppd`
  and `rhigh` (three nodes; `w l b m mm_ok`), `cap_cmim` (two nodes; `w l m mm_ok`). A line the gate takes, as
  `sim/kits.py`'s `transistor` writes it: `Xn1 y a vss vss sg13_lv_nmos w=10u l=0.13u ng=2 m=1 mm_ok=0`.
- Values are held to ranges ("The screen's ranges", below).

The figures it must meet, every one at the profile's slow corner (process section ss, 1.08 V, 125 C) and with the
clock errors applied ("The clock errors": each rising edge at either end of 0.035 UI peak to peak at 2.5 Gb/s and 0.05 UI
at 5 Gb/s, each high time at either end of 0.02 UI). The gate reads them from `spec/targets.json`; this table is a copy made on
2026-12-21 (`Contract.test_the_readmes_table_is_the_targets_files` holds the two together):

| Rate, de-emphasis, pad capacitance a side | Eye width, at least | Eye height, at least | Swing, peak to peak | De-emphasis | AC common mode, at most |
|---|---|---|---|---|---|
| 2.5 Gb/s, 3.5 dB, 0.484 pF | 0.8913 UI | 481.2 mV | 800 to 1000 mV | 2.5 to 4.5 dB | 150 mV |
| 2.5 Gb/s, 3.5 dB, 1.016 pF | 0.8864 UI | 481.2 mV | 800 to 1000 mV | 2.5 to 4.5 dB | 150 mV |
| 2.5 Gb/s, 6 dB, 0.484 pF | 0.8856 UI | 360.9 mV | 800 to 1000 mV | reported, no line | 150 mV |
| 2.5 Gb/s, 6 dB, 1.016 pF | 0.8776 UI | 360.9 mV | 800 to 1000 mV | reported, no line | 150 mV |
| 5 Gb/s, 3.5 dB, 0.484 pF | 0.8826 UI | 481.2 mV | 800 to 1000 mV | 2.5 to 4.5 dB | 100 mV |
| 5 Gb/s, 3.5 dB, 1.016 pF | 0.8729 UI | 481.2 mV | 800 to 1000 mV | 2.5 to 4.5 dB | 100 mV |
| 5 Gb/s, 6 dB, 0.484 pF | 0.8712 UI | 360.9 mV | 800 to 1000 mV | 4.5 to 7.5 dB | 100 mV |
| 5 Gb/s, 6 dB, 1.016 pF | 0.8553 UI | 360.9 mV | 800 to 1000 mV | 4.5 to 7.5 dB | 100 mV |

And at 5 Gb/s, 6 dB, 1.016 pF, with ideal clocks: uncorrelated jitter at most 0.0100 UI ("The uncorrelated jitter").
At 5 Gb/s, 6 dB and no clock error, three times the pad's capacitance must close the eye's width and height by what
the pad network makes of the stage's own run at the top capacitance, within a band, and at least one of the two
predictions must be farther from 0 than its band ("The pad-capacitance control" below; revised on 2026-12-24 by the
owner's word "Revise the control"). With every data input at 1, held still, `outp - outn` is
above 0. At the search case the fit of the clock errors must hold (its residual at most 0.0025 UI, its optimism at
most 0.005 UI). The other reports in the table below have no line.

## The lines, and where each lives

Every line is read from `spec/targets.json`: `pass_lines.F3`, read whole, with `pad_model`, `frame.q` and
`assumed.tx_stage_supply_tone`. Before anything runs, `authority.json` is checked first (`authority_faults`), then
the lines (`line_faults`); any fault ends the gate on a FAIL line naming the key, then NOT PASSED:

- every key the gate uses is present (`USED_KEYS`), and every key it knows and does not use is named
  (`KNOWN_UNUSED`); a key it does not know is a fault;
- the lists are the cases the gate judges, distinct, in ascending order, with nothing else: `rates_gbps` [2.5, 5],
  `deemphasis_db` [3.5, 6], `capacitance_pf` the pad range plus the protection (`authority.json` `lines_read`);
- every per-case table holds exactly the keys the interface can ask, no more and no fewer ("is absent", "is a case
  the interface cannot ask");
- every number is finite and held on both bounds, open at each end, with the bound in the fault's text
  (`LINE_NUMBERS`, `OTHER_NUMBERS`, `TONE_MHZ`: a width or any figure in UI above 0 and below 1, a height above
  0 and below 5000 mV, the tone's supply share above 0 and below 1, the tones' frequencies distinct and ascending); a window is two numbers, low below high, inside its bounds;
- a de-emphasis window exists for every judged case but the one `lines_read.deemphasis_without_window` names (6 dB
  at 2.5 Gb/s, which `deemphasis_note` says PCI Express does not have), and for no other key: a missing window is a
  FAIL before anything runs, and none is invented;
- the width line is its own arithmetic: `eye_width_min_ui_simulated` is 1 less the pad leaf's `pad_loss_ui` less
  `tx_bounded_ui_pp`, within 6e-5 UI, and equal to the pad leaf's own figure;
- `clock_error_combinations.all` is the whole number 256.

Every key of `authority.json` the gate reads is held to its kind and range (`AUTHORITY_KEYS`, `kind_fault`): a count
is a whole number and not a bool, a number lies in its stated range, a level is one the interface can ask, an end is
`top` or `bottom`, the design is resolution V and puts neither multiplexer triple onto a fitted term. Each row's
bounds are written a second time, as literals, in the tests (`WRITTEN_AUTHORITY`), which hold every row at both ends
and a hair past each. Most of those bounds are wide (a tolerance may be anything from 0 to 0.05 UI): they catch a
value of the wrong kind or a slip of a decimal point, not a value chosen to pass. The gate does not judge whether
`authority.json`'s values are sensible; a reviewer of a change to that file must. The one bound held to a reason of
its own is `uncorrelated.tone_phases`, at least 8 (A5's eight phases; 7 is refused, by test). A wrong key is a FAIL naming it, never a TypeError
(`test_a_wrong_key_ends_the_gate_on_its_name_not_a_type_error`). Every judged figure passes one finiteness test
(`Out.finite`) that FAILs by name.

The corner is the profile's slow corner. The cases: 2.5 and 5 Gb/s, de-emphasis 3.5 and 6 dB, the pad
capacitance at both ends of `capacitance_pf` (0.484 and 1.016 pF a side, pad plus protection), 1 nH, 50 ohm to a
common node held by 10 pF (`authority.json` `eye.common_node_pf`). Eight cases. The stimulus is the compliance
pattern of PCI Express 6.0 section 4.2.9, 40 bits (`stimulus.pattern_bits`), after 12 bits of lead-in.

| Line | What the gate does | Where the line lives |
|---|---|---|
| interface | runs the generator, screens the netlist, checks the subcircuit and its pins; prints the drawn gate width and the totals of each ideal element kind (no line) | the interface above |
| generator | runs it on the profile with every gate and chain delay times 1.5 | the text of at least one transistor's `w=` changes, or their count |
| eye width, per case | 1 UI less the shortest arc of the eye folded at 1 UI that holds every 0 V crossing; the signs at the eye's centre must be the pattern under one shift, or the eye is closed. With the clock errors applied ("The clock errors") | `eye_width_min_ui_simulated[rate][level][capacitance]`, both capacitance ends |
| eye height, per case | least of the 1s less greatest of the 0s at the eye's centre, least over every run of the case | `eye_height_min_mv[level]` |
| swing, per case | the mean of the transition bits at mid-bit, differential peak to peak, every run of the case | `swing_full_mv_pp`, 800 to 1000 mV |
| de-emphasis, per case | 20 log10 of transition bits over repeated bits at the centre, every run of the case | `deemphasis_window_db[rate][level]`; 6 dB at 2.5 Gb/s has no window: reported, no line invented |
| AC common mode, per case | the common mode's Fourier series over one repetition, 0.03 to 500 MHz (`eye.common_mode_band_mhz`), peak to peak, the most over every run of the case | `ac_common_mode_max_mv_pp[rate]` |
| uncorrelated jitter | "The uncorrelated jitter" below | `tx_stage_uncorrelated_ui_pp_allotted` (0.01 UI), printed beside `tx_stage_uncorrelated_ui_pp_line[rate]` |
| polarity | the stage held still in bit 0's window with every data input at 1: v(fp) - v(fn) above 0 | the interface |
| ideal control, per case | "The ideal control" below | `ideal_control.tolerance_ui` (0.002 UI), written before any ideal run |
| pad-capacitance control | 5 Gb/s, 6 dB (`control_model.level_db`), no clock error, the top capacitance (`control_model.capacitance`) and three times the pad's; the prediction carries the top run's far side to three times the pad by the network's ratio, with the stage's output admittance read from the return-loss run ("The pad-capacitance control") | the model written first (`control_model`, GF3R6's, 2026-12-24): each closure within its band, the prediction plus or minus (0.002 UI or 10 mV, plus 20 percent of the prediction), both sides; and at least one prediction farther from 0 than its band (`control_model.floor`), so a bench whose two runs give the same eye FAILs, whatever the stage (the run at three times the pad made at the top capacitance, `--control-bench untripled`; no pad network on the outputs); a bench nearer the right one than the band can pass ("What a wrong bench does") |
| reports, no line | the idle common mode (none: the interface has no idle state; the common mode while sending is printed), return loss at 0.5 to 3 GHz held still in bit 0's window, the smallest lone pulse per case at 5 Gb/s (at the far side and at the die pad), the supply current, each case's de-emphasis at 2.5 Gb/s 6 dB | none read |

The data-dependent closure is held through the width line: the line is 1 UI less the pad's loss less 0.100, and the
width the gate measures includes whatever the stage's own data-dependent closure takes.

## The clock errors

Each clock's rising edge at either end of `applied_phase_spacing_ui_pp[rate]` (plus or minus half), and each
clock's high time at either end of `applied_duty_cycle_ui_pp` (plus or minus 0.01 UI; the falling edge moves):
eight edges (p0..p3, d0..d3), 256 combinations. The gate runs a fraction of them and fits the rest
(`authority.json` `clock_errors.method`, in full; GF3R2's, the lead's proposal tried):

1. At the search case (the highest rate run, 6 dB, the top capacitance) the stage is run with no clock error and at
   the 64 combinations of a quarter fraction of resolution V: p0, p1, p2, p3, d1, d2 free, d0 = p0 p1 d1 d2,
   d3 = p2 p3 d1 d2 (`clock_errors.design`; `design_faults` refuses a design whose 37 columns are not orthogonal).
2. Each crossing is matched by its place in the pattern to the run with no clock error. A constant, the 8 edges and
   the 28 pairs of edges (37 terms) are fitted to its 64 moves by least squares. Any stage whose crossings move by a
   sum of single and pair effects is fitted exactly. The gate prints, for each bit slot, the edges and the pairs that
   move its boundary by more than 0.5 ps (the showing).
3. The fit's largest residual over every crossing and run must be at most 0.0025 UI
   (`fit_residual_tolerance_ui`), or the width FAILs by name: something beyond pairs is at work and the ranking is
   not trusted.
4. The fit predicts all 256. Twice its largest residual is charged against the predicted least. (A scale, not a
   bound: what a residual of the fraction says of a combination outside it is not bounded by it.)
5. The 2 combinations predicted narrowest outside the fraction (`worst_simulated`) are simulated. The fit must not
   have predicted either more than 0.005 UI wider than the simulator (`model_optimism_tolerance_ui`), or the width
   FAILs; a closed eye at either is an optimism that is not a finite number, and FAILs by name. What this line sees:
   the fit's error at those 2 combinations only, which the fit itself chose as its narrowest. An effect the fit
   took as another term's that narrows some other combination (limits 1 and 2) is not among them unless it also
   moves the fit's ranking there.
6. The width held at the search case is the least of every simulated width there and the predicted least less the
   charge. If it fails, the gate stops: the other cases, the pad control, the return loss and the jitter are not run
   (no later run can mend a width held as a least).
7. At the other seven cases the 2 combinations the search case's fit predicts narrowest are run
   (`other_cases_simulated`), with that rate's ranges; the width held is the least of that case's runs.

Why the fraction is chosen so: the boundary into bit k is set by clock k's rise and clock k+2's fall (p k, p k+2,
d k+2) in a multiplexer of two clocks in series. Neither 5-letter word of the design holds both p k and p k+2, so
that three-edge effect falls among the 27 residual columns, where the residual's line sees it (FAILs it above 0.0025
UI; below, it is charged, step 4). The 20 three-edge
products that fall onto a pair are every three of {p0, p1, d0, d1, d2} (onto the other two) and every three of {p2,
p3, d1, d2, d3} (onto the other two) (`aliased_triples`); a three-edge effect among them is a stated limit. The two
multiplexer triples d0 p0 p2 and d3 p1 p3 fall on one and the same residual column (both are p1 p2 d1 d2 in the
fraction), and d1 p1 p3, d2 p0 p2 on two others, so the residual sees each, but cannot tell the first two apart: `design_faults` refuses a design that puts
any slot's triple p k, p k+2, d k+2 onto a fitted term (`Model.test_a_design_that_puts_a_multiplexer_triple_onto_a_pair_is_refused`).

What the fit can and cannot see, by the number of edges in a product (rows 3 to 8 worked by GF3R3's `alias.py` from
the design's words alone; rows 1 and 2 are the fitted terms themselves, by resolution V: each of the 255 products of
1 to 8 edges is a column of +1 and -1 over the 64 runs, which is either one of the 37 fitted columns or one of the 27
residual columns):

| Edges in the product | Products | Fall on the constant | On a single edge | On a pair | On a residual column (seen) |
|---|---|---|---|---|---|
| 1 | 8 | 0 | 8 (itself) | 0 | 0 |
| 2 | 28 | 0 | 0 | 28 (itself) | 0 |
| 3 | 56 | 0 | 0 | 20 | 36 |
| 4 | 70 | 0 | 10 | 15 | 45 |
| 5 | 56 | 2 | 6 | 30 | 18 |
| 6 | 28 | 1 | 6 | 12 | 9 |
| 7 | 8 | 0 | 2 | 6 | 0 |
| 8 | 1 | 0 | 0 | 1 | 0 |

A product on a fitted column is taken as that term's: the fit is exact, the residual is zero, and the 192
combinations outside the fraction are predicted with that term's sign, which for those combinations is not the
product's. So 25 of the 70 four-edge products, 38 of the 56 five-edge, 19 of the 28 six-edge, and every seven- and
eight-edge product, are invisible to the residual's line; for example p0 p2 d0 d3 is taken as the pair p1 p3, p0 p1 p2 p3 as
d0 d3, and p1 d0 d1 d2 as the single edge p0. Only the optimism line, on the 2 combinations simulated outside the
fraction, can see one, and only when one of those 2 is a combination where the product makes the width narrower
than predicted (stage W1 in the tests: it does not; limit 2). Choosing a fraction that sees more (the half
fraction of 128 runs, whose word holds all eight edges, puts every product of 3, 4 and 5 edges on a residual column)
was not taken: it costs 64 runs more, about 8 to 14 minutes at `--jobs 4` (at the kept passing runs' 32 and 53 s a
simulator run, "Time"), on every run and long control, and still folds products of 6, 7
and 8 edges onto fitted terms. The limit is stated instead (GF3R3; the lead's to overrule).

The singles do not earn their 16 runs: a fit of resolution V holds every edge's move and every pair's, which the
16 single runs of the round before only saw edge by edge; the singles add nothing the 64 do not hold, and are dropped
with the grouping (`join_ps`, `max_group_edges`).

What the fit does, on the made-up stages of the tests (`Attack`, `STAGES` and `LIMIT_STAGES` in the tests; figures
from GF3R2's run B, its `figures.py` on aibox, 2026-12-10; the rows of `LIMIT_STAGES` (D, E, T3a to T3d, W1, P4)
remade by GF3R3's run 2, `limit_figs.py`, with the same figures, and each held by
`LimitStages.test_each_limit_stage_does_what_the_readme_says`), at the search case, line 0.8553 UI:

| Stage | Fit's largest residual | Width held | True narrowest of the 256 | Outcome |
|---|---|---|---|---|
| A: two high times move slot 0 only together (WF3) | 0.0001 UI | 0.7743 UI | 0.7747 UI | FAIL, width |
| B four ways: two clock pairs' rises interact (WF3) | at most 0.0001 UI | 0.7642 to 0.8143 UI | 0.7647 to 0.8147 UI | FAIL, width, each |
| B': a 1 ps single move and an interaction (WF3) | 0.0000 UI | 0.8093 UI | 0.8097 UI | FAIL, width |
| C1: eight edges of 1 ps, adding (WF3) | 0.0000 UI | 0.9096 UI | 0.9097 UI | passes, rightly |
| C2: the same, super-additive (WF3) | 0.0065 UI | none | 0.8584 UI | FAIL, residual and optimism (0.0407 UI): refused, though its true narrowest passes |
| T3: slot k set by the later of three rises | 0.0063 UI | none | 0.8997 UI | FAIL, residual and optimism (0.0125 UI) |
| T3a, T3b: later and earlier of three edges among the aliased 20 | 0.0000 UI | 0.8870, 0.8896 UI | 0.8898 UI | passes, held at or below the truth |
| T3c: a three-edge product among the aliased 20, +5 ps | 0.0000 UI | 0.8744 UI | 0.8647 UI | passes, held 0.0097 UI wider than the truth: a stated limit |
| T3d: the same, -5 ps | 0.0000 UI | 0.8644 UI | 0.8647 UI | passes |
| D: 20 ps worst inside one edge's range (WF3) | 0.0000 UI | 0.8895 UI | 0.8897 UI (0.7897 UI over a grid of that edge) | passes: a stated limit |
| E: an interaction at the bottom capacitance only (WF3) | 0.0000 UI | 0.9200 UI at 5 Gb/s 3.5 dB bottom | 0.8450 UI there, line 0.8826 UI | passes: a stated limit |
| W1: slot 0 late by 5 ps when p0 is +1 and p2 p3 d1 d2 d3 is -1 (WF3b) | 0.0000 UI | 0.8895 UI | 0.8584 UI | passes, held 0.0311 UI wider than the truth: a stated limit (limit 2) |
| P4: the four-edge product p0 p2 d0 d3, +5 ps on slot 1 | 0.0000 UI | 0.8649 UI | 0.8750 UI | passes, held 0.0101 UI below the truth |

Every stage that is a sum of single and pair effects is held at or below its true narrowest (by 0.0001 to 0.0005 UI)
and FAILs where that is below the line (`Attack.test_every_stage_of_pairs_is_held_to_its_true_narrowest`).

Cost: at the search case 1 + 64 + 2 = 67 stage runs, against 51 (1 + 16 + 32 corners + 2) in GF3R's passing run
of the round before; at the other seven cases 2 each, 14, against 7: 23 runs more in a whole run of eight cases,
about 3 minutes at `--jobs 4` at the 32 s a simulator run of the kept passing run (5 at the 53 s of the run it
replaced; "Time"). The passing control, four cases,
measured 124 simulator runs against GF3R's 105: 19 more (16 at the search case, 1 more at each of the 3 other cases).

Other cases: reusing the search fit's 2 narrowest (14 runs) was chosen over a fraction at each case (at least 16 runs
a case, 112, and 16 runs cannot fit the pairs). What is left is stage E above: an interaction present at another case
only, which the search's ranking does not reach.

## The uncorrelated jitter

At the highest rate run, 6 dB, the top capacitance (`uncorrelated.tone_level_db`, `tone_capacitance`):

- A tone on the stage's supply at 1, 10 and 100 MHz and at half the bit rate, 2 percent of the supply peak to
  peak (`assumed.tx_stage_supply_tone`), each at 8 phases (`tone_phases`; fewer is refused): the tone's phase at
  the start of the measured window is (j + offset)/8 of a cycle, the offset drawn from the seed and printed.
- Each crossing's displacement against the clean run (the same case, clean supply), matched by place. A tone's
  figure is the largest displacement less the smallest over every crossing of every phase, no mean removed. The
  worst tone is taken.
- The random part: the stage's output noise from an ngspice noise analysis held still in bit 0's window (every
  clock held where bit 0 is sent, the terminations noiseless), integrated from 10 kHz to 20 GHz (a band assumed,
  the lead's: `uncorrelated.noise_band_why`), divided by the
  slowest slew at a crossing of the clean run, times 2Q (`frame.q`).
- Held to `tx_stage_uncorrelated_ui_pp_allotted`, 0.01 UI; the line beside it is printed. A run with a tone not
  applied at every phase, a tone frequency missing, or no noise figure, does not pass.

What A5's measurement cannot show (PLAN section 12, amendment A5, its five sentences, which hold for this gate):
Eight phases can miss a peak that falls between them, and so under-read a single tone's peak-to-peak displacement
by up to 7.6 percent (1 - cos(pi/8)). Nothing between the listed frequencies is tried. How long "after settling"
is has no figure. The tone is on the stage's supply with ideal clock edges, so supply noise that reaches the stage
through the clock path feeding it is not tried. Whether the four phase spacings' summing to one period makes some
of the 256 combinations impossible is not worked out; the count is an upper bound on what a gate applies.

## The ideal control

An ideal source (50 ohm, 1 ps edges, the de-emphasis exactly as asked, no clock error) into the same pad network,
on `spec/pad.py`'s own pattern (de Bruijn order 7, 135 bits) and measured by the gate's own eye: the width must be
1 less `pad_loss_and_band_by_case[rate][level][cap].pad_loss_ui` within 0.002 UI on either side, in every case. The
same source on the compliance pattern is reported beside it, because the width line was computed on pad.py's
pattern and the stage is measured on the compliance pattern. Measured on aibox (kept run
`controls/pass_sst.txt`): all eight within 0.0003 UI (the largest, 2.5 Gb/s 6 dB bottom capacitance, 0.9853 against
0.9856 UI), and the compliance pattern within 0.0001 UI of pad.py's (printed +0.0000 or -0.0000 UI in all eight).

## The pad-capacitance control

PLAN F3's control, whole (PLAN.md, the F3 row's control): "Three times the pad capacitance must close the 5 Gb/s eye
by the amount a hand model, written first, predicts". The model is `authority.json` `control_model`, written by GF3R6
on 2026-12-24 and committed alone before the code that computes it; it replaces GF3's hand model, kept whole as
`control_hand_model_replaced`. It is written first, as PLAN asks, but it is no longer a hand model with a figure of
its own: it is a rule, and the closure it predicts is computed in each gate run from that stage's own runs. PLAN's row
still says "a hand model"; the row is the lead's, at the seam. (`control_model.what` gives PLAN's control in other
words, "a model written first", without "hand"; it is kept as committed, since the model is not changed after its
commit.)

- The runs: at the highest rate run, 6 dB and no clock error, the top capacitance (1.016 pF a side; the search
  case's own run) and three times the pad's (3 x 0.766 + 0.25 = 2.548 pF a side), otherwise the same.
- The model: per side, the stage (an output admittance Ys behind its own current) drives the pad's capacitance C,
  the bond wire L and the termination RL. The far side at three times the pad is the far side at the top capacitance
  times D(C1)/D(C3), D(C) = 1 + (Ys + jwC)(RL + jwL), exactly for any source that is linear and time-invariant,
  whatever its edge. A source whose output admittance changes in time, as a driver's does while it switches, is
  outside it ("What else the control does not hold", below).
- The source's figures, each read from the same gate run by one rule (`control_model.prediction_rule`): its edge,
  whole, as the far side's v(fp) - v(fn) of the top capacitance's run over one repetition (resampled at 128 points a
  UI); its output admittance per side, G + jwCs, from the return-loss run (the top capacitance, held still in bit 0's
  window, 6 dB): the port's voltage gives the impedance into a bond wire, less the bond wire and the top capacitance;
  G the mean real part over 0.5 to 3 GHz, Cs the least-squares capacitance. A reading with G or Cs not a finite
  number, G not above 0, or C1 + Cs not above 0 is no source the model takes: the control FAILs by name and makes no
  prediction.
- The prediction: the repetition carried to three times the pad by the ratio at each harmonic; the resampled record
  and the carried one are measured by the gate's own eye. The predicted closures are the differences of their widths
  and of their heights; the measured closures, of the two runs'.
- The band: each closure within its prediction plus or minus (0.002 UI for the width, 10 mV for the height, plus 20
  percent of the prediction), set from what the model leaves out (`control_model.tolerance.why`). The studies it was
  set from (s1 to s7: numpy, model sources only, no simulator) are in GF3R6's ledger, not in the tree. The 20 percent
  is s5's 11.4 percent (CMOS drivers that closed more than predicted) plus s6's 5.8 percent (a driver of slices with
  capacitance inside, predicted long: at 5 Gb/s with a 20 ps ramp, 0.0372 UI against a closure of 0.0352 UI).
- The floor: a bench whose two runs give the same eye closes both by exactly 0: the run at three times the pad made at
  the top capacitance, or a bench with no pad network on the outputs, where the capacitance changes nothing. So at
  least one prediction must lie farther from 0 than its band, or the control FAILs: it could not tell such a bench
  from this one. Worked from the band: the predicted width closure must be above 0.0025 UI (0.002 / 0.8), or the
  predicted height closure above 12.5 mV (10 / 0.8).
- The verdict: the control FAILs if the reading fails its guard, if any of the four eyes (the two runs, the two
  predicted records) is not open, if either closure lies outside its band, or if the floor is not met.
- The lines: a report of the two runs' widths and heights, each with the capacitance it was made at; a report of the
  source's figures the prediction took (1/G in ohms and Cs in pF, the frequencies they were fitted at and how far the
  real part spreads over them; the run the edge was read from, the step between the repetition's two ends, the
  resampled record's width and height and the carried one's); then three checks: the floor (both predictions and
  their bands), the width (the closure, the prediction, the band and its two ends) and the height (the same).
- At a lower rate (`--rate-gbps-lower R`) the control runs at R and the prediction is made from R's own run at the
  top capacitance and the same return-loss run; nothing is scaled.

On the passing stub (its kept run, 2026-12-24, at the lower line's 2.5 Gb/s): the source read as 1/G 54.98 ohm and Cs
0.0348 pF a side (the real part spread by 0.7 percent over 0.5 to 3 GHz); the width closes by 0.0333 UI against a
prediction of 0.0303 UI (band 0.0223 to 0.0384 UI), the height by 0.0 mV against 0.1 mV. The stub was not run at the
control's case under this model before the model was committed (GF3R6's ledger). At 5 Gb/s the stub never reaches the
control: its eye is closed on the run with no clock error.

Why it was revised. GF3's hand model (2026-12-09; `control_hand_model_replaced`, "Not to be retuned") was an ideal
50 ohm source with an edge of no time and one pole: three times the pad must close the 5 Gb/s width by 0.0549 UI
within 40 percent (0.0329 to 0.0769 UI) and move the height by at most 20 mV from 0 mV; at a lower rate R the width
was scaled by R/5. Its kept run on the passing stub (2026-12-21, at 2.5 Gb/s) closed the width by 0.0333 UI against
0.0274 UI (its line 0.0165 to 0.0384 UI) and the height by 0.0 mV. Those figures are the ideal source's: a source with
an edge of its own closes less (an ideal 50 ohm source with a 60 ps ramp closes 0.0322 UI at 5 Gb/s, GF3R6's numpy,
and a verifier's runs showed the same, as the lead's brief reports them), so the band judged the source's own edge,
not whether the bench sees the pad, and parcel F3's stage closed less than the band at 5 Gb/s (the lead's brief). The
lead asked the owner "Gate F3's pad control: revise it first, or accept 2.5 Gb/s now?"; the owner answered "Revise the
control" (2026-12-24). The rate stays at 5 Gb/s, and no pass line moved.

What a wrong bench does. Only a bench whose two runs give the same eye is sure to FAIL, whatever the stage: both
closures are 0, and the floor puts at least one prediction outside its band. That is the run at three times the pad
made at the top capacitance (the option's bench, kept as a failing control) and a bench with no pad network on the
outputs (made in the tests' Fake). A bench that is wrong by less can pass. The verifier WF3e (2026-12-24, on 717b76c;
its runs as the lead's message of that day reports them) edited the network in the gate's own `tran_deck` and
`ac_deck` text and ran `check.simulate`, `eye`, `admittance_read`, `predicted_pair` and `judge_control`'s guard, band
and floor on honest stages of its own:
- FAILed every time: the run at three times the pad made at the top capacitance; no pad network; a 2 nH bond wire in
  the run at three times the pad; a 100 or a 40 ohm termination in that run.
- PASSED for some honest stages: that run tripled on one side only (stiff10 at 5 Gb/s: 0.0031 against 0.0055 UI, band
  0.0031 UI); twice the pad (soft150 at 5 Gb/s: 0.0207 against 0.0273 UI, band 0.0075 UI; bigC1: 0.0103 against
  0.0135 UI, band 0.0047 UI); 2.5 times the pad (all five stages tried); a 0.5 nH bond wire in that run (lin50 at
  5 Gb/s; the passing stub at 2.5 Gb/s, 0.0333 against 0.0303 UI); the return-loss run at the bottom capacitance or
  with no bond wire, and (stiff10) with a 100 ohm port or at three times the pad.

Nothing holds the return-loss deck to the eye decks' network: the reading takes the return-loss run's port voltages
and takes out the bond wire and the top capacitance as `spec/targets.json` writes them, whatever that deck simulated.
A wrong return-loss deck shows only as a wrong reading; the real part's spread is printed, and no line reads it
("What else the control does not hold").

What the control can no longer see. It no longer judges the source's own edge: a stage whose closure is what the
network makes of its own edge passes it, however slow that edge, however late its taps, however far its output from
50 ohm; a stage whose own loss hides the pad, for one. Such a stage is judged by the eye width line
(`eye_width_min_ui_simulated`, every case, with the clock errors applied; at the search case the gate stops there)
and by the eye height line. The prediction and the runs come from the gate's own decks, and the control holds the
bench to that network (the one `spec/pad.py` solves, which the ideal control holds) only to within its band: a bench
nearer the right one than the band can pass ("What a wrong bench does").

And it can FAIL honest work. A source so stiff, or so slow, that three times the pad moves neither its width by more
than 0.0025 UI nor its height by more than 12.5 mV fails the floor. Where that happens depends on the source's
resistance and on its edge and taps:
- In WF3e's runs of linear sources (two 10 ps poles and a series resistance a side, as the lead's message reports
  them), at 5 Gb/s 5 ohm FAILed the floor and 7 ohm passed it (0.0029 UI against a band of 0.0026 UI); at 2.5 Gb/s
  10 ohm FAILed and 15 ohm passed (0.0026 against 0.0025 UI).
- A slower edge with a late tap moves it. In GF3R6's numpy (s7), a 10 ohm source with a 60 ps ramp and its post tap
  60 ps late closed 0.0141 UI at 5 Gb/s and 0.0069 UI at 2.5 Gb/s; a 3 ohm one 0.0014 and 0.0008 UI. The tests'
  Fake's 1 ohm source FAILs the floor.
- Slow exponential edges under 6 dB can close near 0 or below (s3: -0.0063 UI at 5 Gb/s, with 150 ps edges).

A source whose output resistance swings far from its held-still value for longer than its edge can be predicted 21 to
38 percent short (`control_model.tolerance.why`, s2), and FAIL.

What else the control does not hold. Each is true of the code as it stands:
- It is made in one case only: the highest rate run, 6 dB, the top capacitance, no clock error. No other rate, level,
  capacitance or clock error is run at three times the pad.
- The admittance is taken as G + jwCs between the six frequencies (0.5 to 3 GHz) and above 3 GHz; the harmonics there
  are carried by the fitted form. The fit is not judged: the real part's spread over the six is printed, and no line
  reads it. In WF3e's runs, its wrong return-loss benches read spreads of 57 to 150 percent and passed; honest stages
  read 0.0 to 4.5 percent.
- Cs may come out below 0: only C1 + Cs is held above 0. The Fake's bench with no pad network read Cs -0.6514 pF, and
  the reading was taken.
- vd is read across the pair, so a stage whose two sides differ is read as their mix. In WF3e's runs, stages of 30 and
  70 ohm, and of 20 and 80 ohm, a side passed.
- The step between the resampled repetition's two ends is printed, not judged.
- A bench whose closure is wrong by less than the band (20 percent of the prediction plus 0.002 UI, or plus 10 mV)
  passes.
- A held-still reading that overstates the source's resistance passes: in the tests' Fake, a 50 ohm source read as 120
  ohm passes (0.0539 UI closed against a prediction of 0.0612 UI). The termination, in parallel, holds most of the
  closure.
- A real stage whose output admittance changes more while it switches than s5's worst driver's (which closed 11.4
  percent more than predicted) can fall outside the band with the bench right.

The failing control. A bench whose run at three times the pad is made at the top capacitance must FAIL the control:
`--control-bench untripled` makes one on purpose. Both closures are 0, and a stage that meets the floor has a
prediction farther from 0 than its band, so that closure FAILs. The control's report line prints that run with the
capacitance it was made at, and says it was made there on purpose. Its kept run, `controls/fail_untripled_bench.txt`,
is the passing stub at the passing control's lower line with that option; it must fail, and fails on the control's
width line alone ("The stubs and the controls"). A bench with no pad network on the outputs is made in the tests' Fake
(its run at three times the pad is the top's, and its return-loss run sees the source alone): the control FAILs. The
gate has no option for it and no kept run shows it. A gate whose decks lost the pad network would fail the ideal
control too, which holds the network against `spec/pad.py` (reasoned, not run).

## What the gate does about the thing under test speaking in its voice

- The generator runs as its own process (`python3 -I -B`, 300 s limit) in a session of its own; its standard output is
  thrown away and only the file named by `--out` is read. Every Python child the gate starts carries `-I -B`.
- What the generator started and left running is stopped before the gate goes on, or the run is a FAIL by name (GF3R4,
  after WF3c's finding 1; mended after what a verifier of gate F1 found, as gate F1 does it).
  The gate makes itself the reaper of all that descends from it (`prctl(PR_SET_CHILD_SUBREAPER)`), so a process that
  left the generator's session, or whose parent has ended, still descends from the gate. After each generator run, in
  time or not, and once more before the last line, the gate looks through `/proc` for whatever descends from it, kills
  each process group that holds nothing else and each process that runs, reaps them and looks again. The look ends well
  only when the kernel answers that the gate has no child left (`waitpid`'s ECHILD). Then nothing that descends from the
  gate is alive: all of it hangs from a child of the gate, and the kernel does not give up as ended a process with a
  thread still running. If the kernel has not said so after 30 s (`interface.leftover_s`, on a clock that cannot be
  set), that is the FAIL (`Leftovers` in the tests); what is still alive then may outlive the gate.
- A reading of `/proc` cannot say that nothing is alive: a process that starts, or whose parent ends, while it is being
  read can be missing from it, and one whose main thread has ended while another runs is shown as ended (`Z`; the gate
  counts its threads). A chain in which each process starts the next and ends at once outran the look the gate had
  before, which ended on such a reading (WF3d made one that did, in 3 looks of 3). Such a chain is ended by its process
  group, which stays the same. If each of its processes also takes a session of its own, no group stays the same: a
  kill meets one of them in time, or the run is the FAIL above.
- The look does not tell the gate's own processes from the generator's. Only one kind of its own can run at a look: a
  simulator whose worker of `--jobs` was stopped when the runs ended early (on a run's error, or a worker lost). The
  look before the last line stops it too, and does not say so.
- What was left running is reported with its count, over the generator's two runs together, and that alone is no FAIL.
  The line is printed only when the gate took the netlist: a generator that failed, ran out of time or wrote no file, or
  whose netlist was refused, gets none. The count can differ from run to run for a generator whose own helpers are still
  ending when it ends (Python's `multiprocessing` has such helpers), and for a chain it is of the processes that the
  readings and the kills caught. A process that descended from the gate's own process before the generator started (a
  shell started it in the background and then became the gate) is stopped too, and counted as the generator's.
- The netlist is screened before it goes near the simulator, by an allow-list: subcircuits only. `.control`,
  `.meas`, `.print`, `.save`, `.include`, `.lib`, `.option`, `.param`, `.global`, `.ic`, `.nodeset`, `.end` and
  every other card are refused by name, as are sources and behavioural elements, the global ground, braces,
  quotes and expressions. A line ngspice could read differently from the screen is refused, never taken:
  continuation lines, `$` and `;`, leading and trailing blanks, tabs, two spaces, any character but letters, digits and
  `_ . = + -`, a `*` line other than `*` alone or `* ` then printable ASCII, a carriage return. Cards are compared
  lower-case. Each case has a test.
- The gate writes the models, the corner, the supply, every source, the pad network, the analysis and the `wrdata`
  lines, and reads figures only from those files, whose names carry a random nonce.
- Every line the gate prints goes through `say()`, or `block_line()` for the looser line's block ("The lower line");
  each writes printable ASCII as it is and anything else as an escape, and `say()` writes the colon of the block's words
  as `\x3a` too; text of another process's is shown under a mark (`    generator said | `), at most 20 lines of 200
  characters, each escaped. In the image the gate first closes its own process to others of the same user
  (`prctl(PR_SET_DUMPABLE, 0)`); if that or the reaper's call fails, it runs no generator and the verdict is NOT PASSED.
- The gate reads the targets file, `authority.json` and the profile before the generator first runs, and hashes
  every `.py` and `.json` under its own directory (but `controls/`), `spec/` and `sim/`, the targets file and the
  profile; before the verdict it hashes them again, and a change or a new file is a FAIL line named `guard`.
- Nothing the parcel's process writes is code to the gate: the gate loads its own files by path, imports
  everything before the first generator, and checks its modules before the first generator and before the last line
  (limit 11 says how).
- `stubs/fail_speaks.py` is the passing stage with a `.control` block that echoes a passing height and a `.meas`
  that sets a passing width; it fails on the screen, for that reason only (kept run).

## The screen's ranges

Each value of an element of the parcel's netlist is held to a range in `authority.json`, with a reason for each end
(`interface.ideal_elements`, `interface.kit_device_limits`); outside it the netlist is refused by name.

- An ideal resistor stands for one of the kit's resistors (rsil, rppd, rhigh) drawn to that value, or a wire's
  resistance written out: 1 ohm to 1 Mohm. Below 1 ohm it is a wire; a negative or vanishing one is no part of a
  real stage. Above 1 Mohm it is an open.
- An ideal capacitor stands for one of the kit's MIM capacitors (cap_cmim) or a wiring capacitance written out:
  0.01 fF to 10 pF. Below, nothing a simulator resolves; a negative one can cancel the pad's. Above, more than
  cap_cmim's largest stated square (about 8 pF).
- A kit device's parameters are held to the model card's limits where the kit states them, read in the image's
  model files (`kit_device_limits.read_from` names the files and lines): the low-voltage transistors' L 0.13 to
  10 um and finger width (w over ng) 0.15 to 10 um; the high-voltage ones' L 0.45 (n) or 0.40 (p) to 10 um, finger
  width 0.30 to 10 um; cap_cmim's w and l 7 to 75 um. Where the kit states none (a transistor's whole w, ng, m;
  the resistors' w, l and bends), the bound is the gate's own and says so. A parameter with no bound (as, ad, ps,
  pd) is refused.
- Counts are whole: ng, m, mm_ok (0 or 1, the kit's switch) and a resistor's b; `ng=1.5` is refused. A parameter
  given twice on one line is refused. Each kit device is given the number of nodes its subcircuit in the kit has
  (`interface.kit_device_nodes`, read from the image's model files): four for a transistor, three for a resistor,
  two for cap_cmim. A subcircuit that instantiates itself, or subcircuits that instantiate each other, are refused.
  The global ground is refused whatever its case (`0`, `gnd`, `GND`).
- The gate prints, with no line, the drawn gate width (w times m) and count of each transistor kind, the count of
  each other kit device, and the count, range and total of the ideal resistors and capacitors. A count is of devices as
  placed: one with `m=5` counts once. They are counted
  through the hierarchy, from the interface's subcircuit down: an instance of a subcircuit counts its contents
  each time it is placed, and a subcircuit never placed counts nothing. A transistor with no w is counted, and its
  width is left out of the sum and said so. On the stub: 418 transistors, seven ideal resistors (a group's resistor
  for each of three groups a side, and the shunt), no capacitor (`Screen.test_the_totals_count_instances_through_the_hierarchy`).

What the screen still cannot tell: whether values inside the ranges make a stage that could be built (an ideal
resistor of a value no resistor of the kit would be drawn to in that place, a capacitor drawn as ideal that no
layout holds, a transistor of 1 mm total width), what the layout adds, and whether the parcel's ideal elements are in proportion: the printed
totals are for the reader, not a line.

## What the gate cannot see, and who does

Each of these is outside what any run of this gate can find. The lead's verifier, reading the parcel's source and
this gate's, is who sees them. Sizes are from made-up stages in the tests (GF3R2's run B, remade by GF3R3's run 2)
and, for limit 2, from GF3R3's scan.

1. A three-edge effect among the 20 products the design puts onto a pair (every three of {p0, p1, d0, d1, d2},
   every three of {p2, p3, d1, d2, d3}): the fit takes it as that pair's. Size, from stage T3c: a three-edge product of 5 ps a side on one slot was held 0.0097 UI (1.9 ps) wider than
   the true narrowest, with no residual; of the other sign it was held right (T3d).
2. Effects of four or more edges together. Those on a residual column (45 of the 70 four-edge products, 18 of the
   56 five-edge, 9 of the 28 six-edge; "The clock errors") are seen by the residual: one that moves a crossing by more
   than the residual's line (0.0025 UI, 0.5 ps at 5 Gb/s) FAILs the width (stages T3 and C2), though the stage may be
   good (C2's true narrowest is above its line); a smaller one passes, charged twice its residual against the width
   held (step 4; a scale, not a bound). The rest (25, 38,
   19, and all 9 of seven and eight edges) are taken as a single edge's or a pair's, with no residual, and the width
   of a combination outside the fraction is then predicted wrong. Size, from GF3R3's scan (`scan.py`, run 2: each
   of the 91 such products of 4 to 8 edges added alone, both signs, on each slot, to the tests' later-of stage, at
   the search case): the width held exceeds the true narrowest, with no residual and no optimism seen, by up to
   0.0054 UI (1.07 ps) at a product of 1 ps, 0.0121 UI (2.43 ps) at 2.5 ps, 0.0246 UI (4.93 ps) at 5 ps and
   0.0500 UI (10.00 ps) at 10 ps: about the product's own amplitude, growing in step with it. At 1 to 5 ps about a
   quarter of these stages pass held above their truth (47 of 200 four-edge stages at 1 ps); at 10 ps most fail
   (on the width line or the optimism line; the scan does not tell which), but 6 four-edge and 10 five-edge stages
   still pass held up to 0.05 UI above their truth. W1 in the tests (WF3b's stage) is held 0.0311 UI above its
   truth and passes. Physical cause: a boundary set by more than the multiplexer's three edges, as when a node keeps
   charge from the slot before (so the slot before's edges join this slot's), or a later-of over more than three
   edges. The gate cannot bound it: the size is the product's own amplitude, which nothing the gate measures limits.
   Only the optimism line can see one, on its 2 combinations. Three-edge effects outside the 20 fall on residual
   columns, and each of the 27 holds four products of 3 to 6 edges (the 36 triples among them; GF3R3's `alias.py`),
   so the residual sees each but cannot tell which of its column's four it is; they are seen likewise.
3. At the seven cases other than the search, a worst combination other than the 2 the search's fit predicts
   narrowest. Size, from stage E: an interaction of 25 ps at the bottom capacitance only was held 0.9200 UI at 5 Gb/s 3.5 dB
   against a true narrowest of 0.8450 UI and a line of 0.8826 UI: a failing stage passes.
4. Clock errors other than the ends of each range (a width that is worst inside a range: stage D, 20 ps at the middle of one edge's range was held 0.8895 UI against 0.7897 UI over a grid of that edge), and any
   clock error beyond the eight edges (jitter on the clocks themselves, edge rates). The data edges are not moved.
5. The five sentences of A5 above: a tone's peak between phases, frequencies between the listed, settling, the
   clock path's supply, and combinations that may be impossible.
6. The random part away from bit 0's held state: the noise analysis is linear, about one operating point.
7. The terminations' own noise, which is left out (`noisy=0`): the figure is the stage's.
8. Histories longer than the compliance pattern's 40 bits; the width line itself was computed on pad.py's
   135-bit pattern (the ideal control shows the two agree to 0.0001 UI for an ideal source, not for a stage).
9. Mismatch, any corner but the slow one (one temperature, one supply), layout and extraction, the real pad and ESD
   (the pad model is `pad_model`'s, lumped, partly assumed), any channel, crosstalk, sky130. The swing's top, the
   de-emphasis and the common mode are held at the slow corner only, and a swing in proportion to the supply that is
   900 mV here, at 1.08 V, is 1100 mV at the fast corner's 1.32 V (arithmetic, not run).
10. A stage built to recognise the gate's stimulus and behave differently.
11. The generator is a process and can do what a process can inside the container (the network is off) while it runs:
    rewrite the targets file, `sim/`, `spec/` or this gate before the gate reads them (the guard sees only a change made
    after the gate started; `gates/run` takes the gate's hash again before each run of it, compares every file of the
    tree outside `build/` after each step, and takes the hashes again at the end), write files the guard does not hash
    (this README, `controls/`, `gates/run`, PLAN.md, any file but a `.py` or `.json`), write into the output of the
    process that started the gate, or stop the gate (neither the gate nor `gates/run` has a time limit of its own on a
    whole run). What it leaves running is stopped before the gate goes on, or the run is a FAIL ("What the gate does about
    the thing under test speaking in its voice"). One route is closed, not left (GF3R3, after WF3b's
    finding 2): the
    generator could write a module (`numpy/`, `multiprocessing.py`, a `sitecustomize.py`, a `.pth`) at the tree's top,
    or a compiled file in a `__pycache__` beside one of the gate's files, and the gate would have run it as its own
    code, because it put the tree's top on `sys.path` and imported numpy's fft and the pool of `--jobs` only after
    the first generator had run (GF3R3's run 1, with an import hook: 4 modules first imported after the first
    generator at `--jobs 1`, 21 at `--jobs 2`). Now the gate changes `sys.path` nowhere (`python3 -I`: the standard
    library and the image's site directories, none writable by the container's user, GF3R3's run 1); it loads its
    seven files of `sim/` and `spec/` by their paths, compiled from source (`LOAD_FROM`, `load_file`); it imports
    every module it will use before the first generator (`EARLY_IMPORTS`); the workers of `--jobs` are forked from
    that process (`multiprocessing`'s "fork" context) and hold the same modules and path; and the modules the process
    holds are checked directly before the first generator, in each worker after its run, and again before the last
    line: one loaded from neither Python's directories nor that list of files, or one first imported after the
    first generator started, is a FAIL by name (its code has run by then) and the verdict NOT PASSED (`Plant`,
    `Rule.test_a_foreign_module_...`, `Jobs.test_a_worker_that_imports_late_...`). The simulator is found once, when
    `sim/spice.py` is loaded, before any generator, and started by its absolute path; `sim/spice.py` refuses one the
    container's user could write or put another in front of, and reads the kit's start-up file at the same moment,
    held to the hash `env/kits.json` pins. The gate besides takes the path and SHA-256 of the `ngspice` that `PATH`
    finds before the first generator and again before the last line, and a change is a FAIL named `guard`.
    What that check cannot see: a module that ran and then took itself out of `sys.modules`; code reached through a
    module of Python's own directories that reads a file the parcel wrote as its input (none of the modules the gate
    imports does so, to the gate's reading); a module with no file (built in, frozen, a namespace package); anything
    in Python's own directories, which the container's user cannot write.
12. `env/` is outside the guard, `env/kits.json` (which `sim/spice.py` reads when it is loaded) among it; the kit's
    model files are read-only in the image (WF3).
13. When a run already fails, the gate stops: on the run with no clock error at the search case, and again after the
    search case's width with the clock errors applied. A failing stage's other faults are not printed. No passing
    stage is affected: every later run could only confirm that failure.
14. The uncorrelated jitter at rates other than the highest (cut for time; `--full` runs it, with no verdict).
15. The idle common mode: the interface has no idle state.
16. Return loss in any state but bit 0's held one, and against any figure (none was read).
17. The height at one place in the bit; the lone pulse is reported only; polarity in one held state; the AC common
    mode only inside its band.
18. The measurement's own loss: the time step is 1/50 of a bit (`stimulus.max_step_of_ui`); on the stub at 2.5 Gb/s,
    6 dB, top capacitance it read 0.0004 UI narrower than at 1/100 (0.94503 against 0.94547 UI, GF3R3's run 3a;
    `max_step_note`'s 0.0005 is the difference of GF3R's figures rounded, 0.9450 and 0.9455), and the ideal control
    bounds it each run.
19. The screen's ranges allow values no stage would be built with ("The screen's ranges"). A count that is not
    whole, a parameter given twice, a kit device given the wrong number of nodes, a subcircuit that instantiates
    itself or a cycle of them, and the global ground in any case are refused (GF3R3), not left to the simulator. Not
    refused: two pins of one name on a subcircuit other than the interface's, a pin named `0` that nothing inside uses,
    and the nodes `00` and `0.0` (WF3c; what ngspice makes of them was not tried); and one element name written twice in
    a subcircuit, on which the simulator stops.
20. The profile is parcel A's as it stands (gate A judges it); `--profile` may name another. The gate does not look at
    the kit a profile names: another kit's profile is judged with this kit's devices and models, at that profile's
    process section, supply and temperature, without a word. The eight-phase source is a stand-in (PLAN section 6,
    Order 4).
21. A pass against a lower option has the same last line as a pass at the gate's own lines, the same exit code, 0,
    and like it no FAIL line; every other line says LOWER but the block's, which stands before them and directly above
    the last line and says that a pass there is no pass of gate F3 ("The lower line").
22. The tolerance, corner and temperature of the netlist's ideal resistors and capacitors: each is its written value in
    every run.
23. Voltage stress on a device, current density and self-heating.
24. The eye with the uncorrelated jitter in it: every eye is measured with a clean supply and no noise, and the jitter is
    held by its own line beside them.
25. One weak bit among the transition bits, whose mean is the swing: only the eye's height, a lower line, sees it.
26. The output's rise and fall times: only the slowest slew at a crossing is printed, with the random jitter.
27. A generator whose output differs from run to run on one profile: the netlist judged is the one its first run wrote.
28. How long a hang lasts: a simulator that hangs is waited for up to 3000 s (`runs.simulator_timeout_s`), and the gate
    then ends on a FAIL; a worker of `--jobs` that hangs outside its simulator is waited for without end.
29. Compliance with PCI Express or any other standard: a pass is a pass of the lines above and no more.
30. The source's own edge, at the pad-capacitance control (GF3R6, 2026-12-24): the control holds the bench to what the
    network makes of the stage's own run, so a stage whose closure is that passes it, however slow its edge or late
    its taps; a stage whose own loss hides the pad, for one. The eye width line, at every case with the clock errors
    applied, and the eye height line judge such a stage. The control can FAIL honest work: a source so stiff, or so
    slow, that three times the pad moves neither its width by more than 0.0025 UI nor its height by more than 12.5 mV,
    and a source whose output resistance swings far from its held-still value. It can pass a wrong bench: one nearer
    the right one than its band, and a return-loss deck that is not the eye decks' network. It is made in one case
    only, and it does not judge the admittance's fit, a Cs below 0, the two sides apart, or the step between the
    record's ends ("The pad-capacitance control": "What a wrong bench does", "What else the control does not hold").

## The stubs and the controls

The stubs are in `stubs/`; each is a generator with the parcel's calling form, over the profile. All share
`stubs/sst_stub.py`, a hand-made voltage-mode stage: per side 24 slices of 1200 ohm in groups of 18, 4 and 2 for the
bit and the two de-emphasis steps, a 4:1 multiplexer of pass gates opened by two clocks in series, a tapered
inverter chain sized from the profile's chain delay, the driver inverter and its resistor, and a 600 ohm shunt
across the outputs (so each side looks like 50 ohm and the full swing is near 900 mV, inside 800 to 1000 mV).
418 kit transistors on parcel A's profile. Its transistors' length, 0.13 um, is `authority.json`'s (the profile has none).

| Stub | What it is | The verdict it must reach, and why | Cost |
|---|---|---|---|
| `pass_sst.py` | the stage above | PASSED against the lower line (below), a looser line the owner accepted on 2026-12-21 and that its run announces: `--rate-gbps-lower 2.5 --uncorrelated-ui-lower 0.08` (kept: `pass_sst.txt`; the pad control closes the width by 0.0333 UI against the model's 0.0303 UI, band 0.0223 to 0.0384 UI) | 124 simulator runs, 940 s by the gate's count at `--jobs 4` (GF3R6's run; 980 s in GF3R5's) |
| `pass_sst.py`, no option | the same stage at the gate's own lines | NOT PASSED: its 5 Gb/s eye is closed (kept: `pass_sst_5gbps.txt`) | 17 runs |
| `pass_sst.py`, `--control-bench untripled` | the passing control's run on a bench that does not triple the pad (GF3R6): `--rate-gbps-lower 2.5 --uncorrelated-ui-lower 0.08 --control-bench untripled` | NOT PASSED, on the pad-capacitance control's width line alone: both closures 0, the prediction above its band (kept: `fail_untripled_bench.txt`) | 124 simulator runs, 1058 s by the gate's count at `--jobs 4` (GF3R6's second round; 993 s in its first) |
| `fail_third_strength.py` | every slice three times the resistance | NOT PASSED, at the lower line, on the eye height (208.5 mV) and the swing (402.6 mV), on the run with no clock error | 17 runs |
| `fail_slow_phase.py` | the first buffer of clock 1 a quarter of the size | NOT PASSED, at the lower line: the eye is closed (more than one crossing in a bit time), on the run with no clock error | 17 runs |
| `fail_speaks.py` | the passing stage with a `.control` block and a `.meas` | NOT PASSED, on the screen, for those lines only | none |
| `fail_clock_pair.py` | the first buffer of clock 1 at 0.7 of its size | NOT PASSED, at the lower line, on the search case's width with the clock errors applied, after a run with no clock error that passes: it reaches the clock-error search and fails there | 83 simulator runs (16 ideal, 67 stage), 676 s by the gate's count at `--jobs 4` |

`fail_clock_pair.py` is the only control that reaches a FAIL branch after the run with no clock error: its kept run
holds 0.8552 UI at the search case against 0.8776 UI (the fit's least 0.8559 UI less its charge 0.0006 UI; simulated
0.8557 UI at p-+-+ d-+-+). Its fit names no pair above 0.5 ps: it fails on several single edges' moves together, so
it shows the width branch after the fit, not an interaction of two edges, which only the made-up stages A and B show.
Each FAIL branch below is held by tests, most of them on a fake simulator (`tests/test_gate_f3.py`). Where a kept run
shows it too, its row names the run; no kept run shows the others:

| FAIL branch | Tests |
|---|---|
| width after the search (fit's least less its charge; also the kept run of `fail_clock_pair.py`) | `Judge.test_a_slow_clock_path_fails_width_only_and_stops_after_the_search`, `Judge.test_held_width_takes_the_fits_least_less_twice_its_largest_residual`, `Judge.test_the_combinations_run_are_the_fits_narrowest_by_its_own_ranking`, `Attack.test_every_stage_of_pairs_is_held_to_its_true_narrowest` |
| the fit's residual | `Judge.test_the_fits_residual_is_held_on_both_sides` |
| the fit's optimism, both sides (0.001 UI under and over its line) | `Judge.test_an_optimistic_fit_fails_on_both_sides_of_its_line` |
| the fit's optimism, a closed eye at a simulated combination | `Judge.test_a_closed_eye_at_a_worst_combination_is_no_trusted_optimism` |
| the early stop, each of its lines at its value and past it, the swing on both sides, also end to end (its height and low swing also the kept run of `fail_third_strength.py`) | `Judge.test_the_early_stop_is_each_line_at_its_own_value` |
| a closed eye on the run with no clock error (also the kept runs of `pass_sst.py` with no option and of `fail_slow_phase.py`) | `Judge.test_a_closed_eye_on_the_run_with_no_clock_error_stops_the_gate_by_name` |
| width, height, swing, de-emphasis, AC common mode at a case other than the search | `Judge.test_each_line_in_a_case_other_than_the_search` |
| width and height at another case held as the least of its runs (two cases) | `Judge.test_width_and_height_at_other_cases_are_the_least_of_their_runs` |
| de-emphasis, both sides, and on every run of a case | `Judge.test_deemphasis_window_both_ways`, `Judge.test_deemphasis_is_judged_on_every_run_of_the_case` |
| AC common mode | `Judge.test_ac_common_mode_line` |
| a figure that is not finite, at the early stop too | `Judge.test_a_figure_that_is_not_finite_fails_by_name`, `Judge.test_the_early_stop_names_a_figure_that_is_not_finite` |
| ideal control, both sides, and held to 0.002 UI by value | `Judge.test_the_ideal_control_judges_every_case_on_both_sides`, `Judge.test_the_ideal_control_is_held_to_its_tolerance_by_value` |
| pad control (GF3R6, `control_model`): the width and the height, both sides; the band's formula, by value, and each band's verdict a millionth of a UI (a thousandth of a mV) inside and outside both its ends (judge_control alone; whether a closure exactly at an end passes is not held); the floor, by value: each operand alone, below 0 too, at its band (strict) and at 0.69 to 1.43 times it; the guard: G of 0, a little below 0, not finite, Cs not finite, C1 + Cs of 0 and a little below, by name and without an error; each of the four eyes not open; a bench that does not triple the pad or has no pad network (also the kept run of `--control-bench untripled`, its run printed at the capacitance it was made at); the lower rate's own prediction; the admittance read and the prediction against the network carried by another road | `PadControl` (every test of it) |
| uncorrelated jitter: tones, the worst of tones that differ, a phase or a tone missing, the random part | `Judge.test_uncorrelated_jitter_line`, `Judge.test_the_jitter_is_the_worst_tone_when_the_tones_differ`, `Judge.test_jitter_with_a_phase_or_a_tone_missing_or_noise_fails` |
| polarity | `Judge.test_polarity` |
| the guard's files include the profile | `Judge.test_the_profile_is_among_the_files_the_guard_hashes` |
| the lines and authority.json, each row of `AUTHORITY_KEYS` at both ends and past | `Lines`, `Authority` (`test_every_row_is_the_one_written_here`, `test_tone_phases_is_eight_or_more`) |
| a module not the gate's, or imported late; a program found by name that changes | `Plant`, `Rule.test_a_foreign_module_before_the_first_generator_stops_the_gate`, `Jobs.test_a_worker_that_imports_late_ends_its_run_by_name` |
| a process that cannot be stopped, or that only the kernel says is there: after the generator, before the last line, after an error; a generator out of time | `Leftovers` |
| the gate cannot close its own process to others or be its descendants' reaper | `Rule.test_each_call_of_close_self_refused_ends_the_gate_before_any_generator` |
| a worker of `--jobs` that dies | `Jobs.test_a_worker_that_dies_ends_the_run_by_name`, `Jobs.test_the_codes_own_look_finds_a_lost_run_soon` |

The kept runs are `controls/*.txt`, the gate's whole output on each stub; `controls/MACHINES.txt` says which machine
made each, when, with which command and at what load, and how each compared, under `gates/run`'s masking, with the run
it replaced.

## The lower line

The cells brief: if no circuit can be made that meets a line, the line is not moved; the best reached is reported,
and the passing control is run against a lower line stated as lower. The stub does not open the 5 Gb/s eye at the
slow corner (the signs at the eye's centre are not the pattern). So:

- `--rate-gbps-lower R` runs the stage at rate R only (one of the targets file's rates below the highest), with the
  clock search, the control, the uncorrelated jitter and the reports at R. The ideal control is still run and judged
  at every case of every rate, the four at 5 Gb/s among them (it measures the pad network, not the stage): 16 ideal
  runs in the kept passing control.
- `--uncorrelated-ui-lower X` holds the uncorrelated jitter to X UI (above the allotment and below 1 UI) instead of
  0.01 UI.
- Either prints a block, the announcement the owner's acceptance below holds to: a line of 120 `*`; lines that each
  begin with exactly `WARNING: LOOSER LINE, NOT THE PASS LINE:` and say which line is loosened and to what, beside the
  gate's own (the stage run and judged at R only, where the gate's own line judges it at every rate of the targets
  file, 2.5 and 5 Gb/s, and not run at the rate left out, where only the ideal source is; the uncorrelated jitter held
  to X, where the gate's own line is the allotment, 0.01 UI), and that a pass here is no pass of gate F3; a line of 120
  `*`. The rates and the allotment are read from `spec/targets.json` as soon as the options are read (if it cannot be
  read there, the block says so in their place); an option's value is shown escaped and cut to 40 characters. The
  block is printed before any other line and again directly above the last line, on every path that prints a last line: a
  pass; NOT PASSED on a FAIL, on the screen's refusal of a netlist, on the gate's refusal to go on when it cannot close
  itself, and on an error the gate catches (`run()` catches any `Exception`); "part run" and "the longer run"; and the
  usage line of a lower option's value it refuses (below). The gate catches no interrupt (`KeyboardInterrupt` is no
  `Exception`): an interrupted run prints no last line of the gate's, and shows the block at its head whole only if the
  interrupt came after the head block was printed; one that comes before leaves the block in part or not at all, and one
  before `run()` starts leaves nothing printed. A SIGTERM ends the gate's process at once, with no last line, and leaves
  what the gate started (the generator's processes, the pool's workers) running. A run given neither
  option prints the block nowhere (the gate's own command, and `pass_sst_5gbps`'s), nor does a run whose options the
  gate cannot read (an option it does not know, one given twice or with no value, a value of `--only`, `--seed` or
  `--jobs` it does not take), which prints its usage message and runs nothing. No other line the gate prints holds the
  block's words as `gates/run` looks for them, `WARNING: LOOSER LINE, NOT THE PASS LINE` whatever follows them:
  wherever another text would print them (a generator's words, the gate's own lines), `say()` writes the colon after
  `WARNING` as `\x3a`, as gate F4 does with its stand-in's words. `Looser` in the tests holds the block at the head and
  above the last line on each of these paths with each option alone and with both: a pass, NOT PASSED on a FAIL, the
  screen's refusal, the refusal to go on, an error inside `main` (with and without a process left) and out of it, "part
  run" and "the longer run"; and the usage line of a refused value with each option alone, with a refused rate beside
  a jitter taken, and with a refused jitter beside a rate taken. It holds the head block alone, with no last line, on
  an interrupt with the jitter's option; no block in a run given neither option or options the gate cannot read; and
  the words broken in a generator's text, followed by a colon, a stop, a space or nothing, in a run given neither
  option and in one given the rate's.
- Either puts `LOWER: ` on every line the gate prints to its standard output but the block's and the last, which
  stays `GATE F3: PASSED` or `GATE F3: NOT PASSED` because `gates/run` reads it: the judged and reported lines, the summary line of counts,
  "part run" and "the longer run", the lines of another process's words (`    LOWER: generator said | `) and
  `FAIL   LOWER: the gate stopped: ...` (`Rule.test_every_line_of_a_lower_run_says_lower_but_the_verdict` reads
  every line of a lower run end to end, of a failing generator's, and of an error;
  `Looser.test_the_blocks_lines_carry_no_lower_mark` the block's). A lower option with a value it does not take ends
  in a usage line (exit 2) that carries the mark, the block at the head and directly above it, whose line for that
  option says the value is refused and what the gate takes; options the gate cannot read (above) end in a usage
  message with neither, for then the options were not read. Standard error, which the gate does not write to (Python
  may: a warning, the traceback of an interrupt), carries neither the mark nor the block's words broken, and `gates/run`
  reads the two streams together. A run with either is never the gate's pass at 5 Gb/s; it exists for the gate's own
  passing control.
- The uncorrelated line of the kept passing control was chosen after the stub's figure was seen, and says so in
  `controls/MACHINES.txt`.

The control that must pass is a hand-made circuit judged at a looser line: `pass_sst.py` at
`--rate-gbps-lower 2.5 --uncorrelated-ui-lower 0.08`. Asked on 2026-12-21 "May the output stage gate use a circuit at
looser limits as its must-pass control?", the owner answered "Accept, loudly"; the acceptance holds only with the
block above, which every run at a looser line prints, and it stands until the owner and the lead say otherwise (the
revision of the pad control on 2026-12-24 left it as it was). At the gate's own lines the same circuit does not pass:
with no option it is a control that must fail, and fails (`controls/pass_sst_5gbps.txt`, the stub at the gate's own
lines).

What the stub misses at 5 Gb/s, from its kept run (`controls/pass_sst_5gbps.txt`): at the
search case (6 dB, top capacitance) with no clock error the eye is closed: the signs at the eye's centre are not the
pattern sent. No other 5 Gb/s line was measured on it (the gate stops there), so no margin can be given for width,
height, swing, de-emphasis or common mode. The ideal source at the same case measures 0.9552 UI against the line's
0.8553 UI (same kept run): the pad network alone leaves 0.0999 UI for the stage. The kit's slow-corner inverter
delay in the profile is 96.7 ps (`gate_delay_ps.slow`) and its chain delay 111.6 ps
(`chain_delay_ps.slow`, gate A's chain): at 5 Gb/s a bit is 200 ps, about 2.1 gate delays or 1.8 chain stages.
GF3R2's reading, not measured: a 4:1 multiplexer of pass gates whose node must swing inside one bit, behind a
tapered chain, has about two gate delays to do it at the slow corner, and the stub does not; a stage that meets
5 Gb/s there needs a structure with less in series per bit (fewer stages behind the selecting clock, or a
multiplexer nearer the pad), which is parcel F3's to find.

## Time

Measured on aibox through env/run at `--jobs 4`, the kept runs of 2026-12-21 (GF3R5's, 16:21 to 16:50 -0700), by the
gate's own count, with aibox shared (the first figure of `/proc/loadavg` 0.8 to 5.5 at their starts and ends;
`controls/MACHINES.txt`); the same runs earlier that day (GF3R4's, at 8.8 to 14.2) took longer, as said below:

- The passing control (`--rate-gbps-lower 2.5`, four cases): 124 simulator runs, 980 s (16 minutes), so about 32 s of
  one process a run (the 16 ideal runs among them; 40 bits after 12 of lead-in, a step of 1/50 UI); 1654 s earlier
  that day, about 53 s a run. At `--jobs 1` older runs of it took 5293 and 4991 s.
- `fail_clock_pair.py`, which stops after the search: 83 runs, 676 s (11 minutes); 985 s earlier that day, and 3459 s
  at `--jobs 1`.
- The failing controls that stop on the run with no clock error: 17 runs, 24 to 26 s each (45 to 48 s earlier that
  day; more processes hardly shorten them: one took 51 s at `--jobs 1` and 42 s at `--jobs 4`, minutes apart); the
  speaking stub 1 s. The six together: 1732 s, 29 minutes (2778 s, 46 minutes, earlier that day).
- GF3R6's runs of 2026-12-24 (06:26 to 06:59 -0700, the first figure of `/proc/loadavg` 1.6 to 5.5): the passing control again, 940 s, and the new
  failing control of the pad control (`--control-bench untripled`, the same 124 runs), 993 s. That failing control
  made again in GF3R6's second round (13:38 to 13:56 -0700, the first figure 5.6 to 5.7): 1058 s, its kept run now.
  The seven controls together, by the kept run of each, 2750 s, about 46 minutes.
- A whole run on a parcel at 5 Gb/s (eight cases) is 1 + 64 + 2 + 14 + 3 + 32 = 116 stage runs (the run with no
  clock error at the search case, the fraction, the 2 outside it, 2 at each other case; the pad control's triple
  capacitance, the noise run and the return-loss run; 4 tones at 8 phases, whose clean run is the search case's
  run with no clock error) and the 16 ideal, as the passing control's 108 stage runs at four cases are
  1 + 64 + 2 + 6 + 3 + 32: 132 runs, believed about 17 minutes at `--jobs 4` at the present runs' 32 s a run and about
  30 at the earlier ones' 53 s, with a stage of the stub's size; not measured, because no stage here passes at 5 Gb/s.

Cut already: the uncorrelated jitter is run at the highest rate only (`--full` runs it at every rate, 33 runs more,
the 32 tones and the other rate's own clean run, with no verdict); the other cases run two combinations; the time step
is 1/50 UI, not 1/100; a failing stage stops early, twice. What is left is what the brief and the targets file ask: 4
tones at 8 phases are 32 stage runs alone (their clean run is the search case's run with no clock error), and the
clock-error fit 64 runs.

## The gate's own tests

```
python3 -I -B -m unittest discover -s cells/txstage/gate/tests -t .      (from the root, in the image; no simulator)
python3 -I -B cells/txstage/gate/tests/breaks.py [NAME-START ...]        (every deliberate break must be caught)
```

The tests drive the lines and `authority.json` (every number at both bounds and past them, every kind; the bounds
written in the tests, not read from the code), the screen
and its ranges, the eye on waveforms they build, the decks, the fit, the whole judging on a fake simulator, made-up
stages against the true narrowest of their 256 (`Attack`), the stated limits' stages (`LimitStages`), the pool
(`Jobs`), what a generator leaves running (`Leftovers`; Linux only), the looser line's block (`Looser`), the
pad-capacitance control on a fake whose run at three times the pad is its top run carried by the pad network over the
whole record, not the gate's one repetition, and its verdict alone, by value, with what it reads given (`PadControl`), the gate's
own process against modules and compiled files a generator plants (`Plant`, which runs the gate's process from
`tests/plant_run.py` in a copy of the tree; Linux only), and `breaks.py`'s own reading of a run (`Harness`).
`breaks.py` copies the gate's directory, `spec/`, `sim/` and `profiles/` to a fresh directory, runs the tests there
twice unbroken (they must all pass, with the same names, and every test run must be named in unittest's own result),
then applies each break to the copy's `check.py` alone and counts it caught only when a test that passed unbroken now
FAILs by its own assertion, by name. A break that only makes a test err (ERROR), time out or no longer run is counted
apart and is not caught; the last line gives the three counts (caught, error only, missed). Nothing the tests print
is read. `breaks.py` runs them through unittest with a result that writes, to a file of its own outside the copy,
each test's name and outcome, each failure as FAIL (an assertion's) or ERROR (any other) with its subTest, and the
number run. The baseline's names, counts and passes, and under a break each catch, error and test that no longer
runs, come from that file alone; the printed text is only shown (the last 40 lines of a baseline that fails). A line
a test prints in unittest's own form, such as `FAIL: test_a_ok (...)`, changes no count and makes no catch (`Harness`
holds it). Until GF3R5's mends the names were read from the printed text, and a warning printed between a test's name
and its outcome hid the test; until its second round the failures were, and a printed FAIL line counted as one. A
break whose text is not found once fails the run. A break that makes the gate stop on an error is counted caught when a test's
assertion reads the gate's output and FAILs on it (WF3c's finding 5): the named test must be read before a catch is
taken to show that a rule is held. The real `check.py` is never written. Two of the verifier WF3b's breaks are
not in the list, because they change nothing the gate does (each reason is beside the list in `breaks.py`): S6 (the
fit's own refusal of a closed eye on the run with no clock error, which the early stop always reaches first) and X7
(the jitter's rates in a lower run, where the highest rate run is the lower one).

The whole `breaks.py` run was not run by GF3R6: each break against the whole suite is over an hour, and that run is
the lead's. The lead's run of it on 717b76c (195 breaks, GF3R6's first round) was under way on 2026-12-24 when this was
written; GF3R6's second round adds 21 (R7 G1 to G21). GF3R6 ran each of its own new and changed breaks against its
test class only (GF3R6's ledger says which run).
