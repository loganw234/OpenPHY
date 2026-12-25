# cells/txstage: the output stage (parcel F3)

The generator writes the transmitter's last stage: the 4-to-1 multiplexer, its predrivers and the driver into
50 ohm, with the de-emphasis, from a process kit's profile. Gate F3 (`gate/`, the lead's) judges it on SG13G2.

    python3 -I -B cells/txstage/generate.py --profile PATH --out PATH

It writes one netlist, `.subckt txstage d0 d1 d2 d3 ck0 ck1 ck2 ck3 dem0 dem1 outp outn vdd vss`, of kit
transistors (`sg13_lv_nmos`, `sg13_lv_pmos`), ideal resistors and ideal capacitors only, prints one line, and
writes nothing else. On parcel A's profile: 151 transistors, 54 resistors, 22 capacitors, about 100 mA from the
supply at the slow corner.

**Status.** Gate F3 as registered (hash 454e58965594d91b77631a56496649e7410f05796d67a66a3d6d4a29e669f9d6, its
pad-capacitance control revised on the owner's ruling) PASSED this stage, judged at the gate's own lines with no
looser line, while the gate's own control that must pass, a hand-made stage, is judged at a looser line (2.5 Gb/s
only, the uncorrelated jitter held to 0.08 UI where the line is 0.0100 UI), not at the pass line: 56 passed, 0
failed, 32 reported (run r5g1, "Runs": `check.py --jobs 4 --seed 15928344`). The pad-capacitance control on this
stage: three times the pad's capacitance closes the 5 Gb/s 6 dB width by 0.0226 UI, where the gate's model, computed
in the run from the stage's own runs, predicts 0.0241 UI and the line asks 0.0172 to 0.0309 UI (within 0.0068 UI of
it); the height by -0.9 mV against -0.2 mV predicted (line -10.3 to 9.8 mV). Under the gate as first registered (hash
c7e2c94940e08095b05a3450e6be799dcf0f3ed03e359f3a4216778ada716898), which judged the pad-capacitance control against a
hand model's 0.0549 UI within 40 percent, 0.0329 to 0.0769 UI, and which judged its own control that must pass at the
same looser line, not at the pass line, the stage was NOT PASSED on that one line (54 of 55 passed) and passed only
at that gate's looser line (`--rate-gbps-lower 2.5`, 2.5 Gb/s only: 0.0171 UI against 0.0165 to 0.0384 UI). "Runs"
and "Limits" keep those runs as the old gate's. Against the old band, no variant of the kit's devices that CT1 ran
reached it with an eye inside the width line ("Limits").

## Files

| File | What it is |
|---|---|
| `generate.py` | the generator: reads the profile and `data.json`, sizes by `sizing.py`, writes by `txstage.py` |
| `sizing.py` | the method: every size from the profile's figures and `data.json`'s, in seven steps (below) |
| `txstage.py` | the netlist writer: the circuit, from a table of sizes |
| `data.json` | every figure the method needs that the profile does not give, each with its unit, source and use |
| `bench.py` | CT1's own bench (design runs and the held-still test): the stage on the compliance pattern into the pad network, at the profile's slow corner unless a case names another; for design runs also the clocks following the supply, the gate README's ideal source in place of the stage (with drains and slower edges), and admittances held still |
| `design/` | the design runs' tools: `char.py` (the kit's devices), `read_kit.py` (the kit's inverter, read in the image), `run1.py`, `run2.py` (variants of a table, or a netlist as written, on chosen case sets, round 2's among them: follow, corners, adm, ideal; from round 3 the ideal source's edges as an argument and the median slew at a crossing beside the slowest), `fit.py` (writes `data.json`), the tables `sizes_*.json` and the variants `var_*.json` the runs used |
| `tests/` | `test_txstage.py` (the tests), `screen.py` (CT1's reading of the gate README's netlist rules), `breaks.py` (the breaks) |

Nothing here reads anything under `gate/`. For `generate.py` that is held by a test: an audit hook records every
file it opens and every process it would start (`Generator.test_opens_only_its_inputs_and_starts_nothing`). For
`bench.py`, `design/*.py` and the tests it rests on a reading of every open and import in them (CT1, round 2),
not on a run: they open `spec/targets.json`, the profile, the tables and variants named on their command lines,
the simulator's own working files, their output folder and temporary folders, and import from `sim/` and `spec/`
only; the tests' walk of the tree (`Generator.test_runs_in_time_and_writes_only_its_netlist`) takes the size and
time of every file, `gate/`'s among them, and reads none. `screen.py` was written from the gate's README, not its
code.

## What the generator does and why

At the slow corner a CMOS gate takes about 112 ps (the profile's chain delay) and a bit at 5 Gb/s is 200 ps. A
pass-gate multiplexer behind a tapered inverter chain therefore spends about two gate delays of each bit in
series. That is the stub's design, and its 5 Gb/s eye is closed at the slow corner. Here every element whose delay
sets an output edge is a current-mode stage instead: a differential pair of n-channel devices steering a tail
current into resistors. Its edge takes R times C at a swing of a few hundred millivolts, not a gate's delay over
the supply. From the clocks to the pad (`txstage.py`, `build()`):

- **Clocks.** Each clock is divided towards vdd (a_k = 0.6 ck_k + 0.4 vdd) and compared with vref, the same of the
  four clocks' mean. Comparator k's output is high from clock k's rising edge to its falling edge, and a clock
  buffer after it drives cp_k and cn_k. Comparing against the clocks' own mean puts each crossing at the clock's
  middle, whatever the supply.
- **Two 4:1 multiplexers**, one for the bit and one for the bit before (the de-emphasis), each on one tail. Branch
  k has two switches in series, the lower one on cn_(k+1) and the upper on cp_k, then a pair on input k's data. It
  carries the tail's current from clock k's rising edge to clock k+1's rising edge. So each boundary between bits is
  set by one clock's rising edge alone, through the same devices at every boundary. The bit before's branch k takes
  input k-1. A capacitor of 0.4 fF per micrometre of the data pair runs from each data line to the other side's
  output. It cancels the kick a data change gives the output through the pair's gate-drain capacitance in a branch
  that is off (r2h: the 5 Gb/s 6 dB eye 0.9382 to 0.9468 UI).
- **Predrivers.** A chain of four current-mode buffers runs from each multiplexer to the driver (4, 8, 14 and
  20 mA for the bit). The bit before's multiplexer and chain are the bit's scaled by the driver's shares: currents
  and widths times f, resistances over f. Every node of the two paths then has the same time constant, and the two
  paths have the same delay.
- **The driver.** Five segments, each a pair on its own tail at one current density: A, Bm and Cm on the bit, and
  Bq and Cq on the bit before, crossed. Each side has 50 ohm to vdd (the back termination). dem1 and dem0 move
  segments B and C between the bit and the bit before: 00 none, 01 C on the bit before (3.5 dB), 10 B and C on the
  bit before (6 dB). 11 is no level the interface asks; the logic takes it as 10 (`Held`, two rows). A segment's
  tail gate follows the bias when it is enabled and is held at vss when not.
- **The bias.** A resistor from vdd feeds a diode-connected device, then a 200 kohm, 40 pF low-pass to nb, which
  every tail mirrors.
- **The data inputs** pass through CMOS inverters on a supply of their own, through 50 ohm with 20 pF to vss. That
  low-pass keeps the supply's fast tones off the levels at the multiplexers' data gates (r2g: those levels carried
  most of the 2.5 GHz tone's displacement; r2j: 2.325 to 1.138 ps).

A transistor wider than 1 mm is written as equal devices in parallel, each in fingers of at most 5 um
(`Net.fet`): gate F3's screen holds a transistor's whole w to 1 mm, a bound of its own that its README names but
does not give (its first run on this parcel, on commit dc47400, refused the 1148 and 1700 um tails by that bound).

`txstage.py` also holds options for design runs only. `build()` refuses every key of the table that
`sizing.size()` does not write (`TABLE_KEYS`) unless it is called with `design=True` (the design tools do this;
`generate.py` does not), so a design option cannot reach a generated netlist whatever it writes
(`Writer.test_design_only_options_are_refused`, a row for each below and for an unknown key). The options, and
what each writes:

| Key | What it writes |
|---|---|
| `out.ideal_v0` | each driver segment as two behavioural current sinks steered by tanh of its predriver (B lines) |
| `out.ideal_tail` | each driver segment's tail as an ideal current source |
| `out.ideal_cd_f` | a capacitor from each output to vss (drain capacitance for an ideal driver) |
| `_rails`, `_rail_v` | a group of the stage moved to a clean supply of its own (a V line); the two go together (`_rails` alone ends in KeyError '_rail_v') |
| `supply_comp_f_per_um` | a capacitor from vdd to each tail's node, so much a micrometre |
| `out.neut_f_per_um` | a capacitor from each driver pair's input to the other side's output |
| `vref.ref_extra_f` | a capacitor from vref to vss |
| `<stage>.degen_ohm`, `degen_f` | a stage's tail split in two with a resistor (and a capacitor) between; `degen_f` is read only with `degen_ohm` |
| `<stage>.xc_ma`, `xc_um` | a cross-coupled pair on a stage's outputs; the two go together (`xc_ma` alone ends in KeyError 'xc_um') |
| `<stage>.cm_ohm` | a stage's loads to a shared resistor in place of vdd |
| `data_buf.ma`, `ref_ohm`, `ohm`, `pair_um` | the data buffers as current-mode stages in place of inverters, each input against dref (two `ref_ohm` from vdd and vss); the four go together (`ma` alone ends in KeyError 'ref_ohm') |
| `clkbuf` as a list | a chain of clock buffers |

`<stage>` is a current-mode buffer of `buffer()`: `comp`, `clkbuf`, each `chain_main` stage, and `data_buf` with `ma`.
The multiplexer is not one: a `mux.degen_ohm`, like any key of `mux` that `size()` does not write, is refused, and
no code reads it. The test holds a design key's name to the allow-list, never its value: nothing checks what a
design run gives a key, or that the keys that go together are given together. A design run's netlist is not held
to the screen's ranges as it is written (below); the generator's is.

## The sizes, step by step

`sizing.py` works every size out of three figures of the profile and the figures of `data.json`. It runs from the
driver back to the clocks, so each stage's load is known before the stage is sized:

- C_in, the reference inverter's input capacitance: `reference_inverter.input_cap_ff`, 2.7026 fF on parcel A's
  profile;
- t, the chain delay at the slow corner: `chain_delay_ps.slow`, 111.63 ps;
- V, the slow corner's supply: 1.08 V.

1. **The kit's gate capacitance a micrometre** (`kit_figures`, line 78): c_g = C_in / (W_n + W_p). W_n and W_p are
   the kit's `sg13g2_inv_1` widths, 0.74 and 1.12 um, read from the kit's cell netlist in the image. This gives
   1.453 fF/um.
2. **The kit's drive a micrometre** (line 79): j = 4 C_in (V/2) / (t W_n). That is the mean current a micrometre of
   the inverter's n-channel device gives while it takes its fan-out-of-four load through half the supply in one
   chain delay. This gives 70.67 uA/um. A kit whose profile shows slower delays gives a smaller j.
3. **Widths from currents** (`size`, line 152, `um()`): each device's width is its current over its role's density,
   kappa x j. The kappas are the design's densities over this kit's j (`data.json`, read off the design's table by
   `design/fit.py`). A device therefore sits at the same density relative to the kit's measured drive on any profile.
4. **The driver** (`shares`, lines 107 to 114): a current I = swing / (2 x 25 ohm), the 50 ohm back termination
   beside the 50 ohm far end on each side, so 18.0 mA for 900 mV peak to peak. It is shared so that
   20 log10(1 / (1 - 2p)) is each level, with p the post-cursor's share: C = 2.985 mA (3.5 dB), B = 1.504 mA (6 dB
   with C), A = 13.511 mA. The pairs' width a milliampere is 1 / (kappa_out j) (line 159), 15.0 um/mA here.
5. **Every current-mode stage** (`cml_stage`, lines 92 to 104), from the last predriver back to the comparators:
   - its swing dV, and its time constant tau = theta x UI, with UI = 200 ps (5 Gb/s);
   - its load C: the gates it drives at c_g a micrometre (`loads`, line 117);
   - its own drains' time constant, tau_own = gamma c_g dV / (kappa j) (`own_tau`, line 83). Its drains' width is in
     proportion to its current, so R x C_own does not depend on R. For the multiplexer this is its four data pairs'
     drains and their neutralising capacitors. gamma is the drain's capacitance over the gate's, from design run char;
   - then R = (tau - tau_own) / C, I = dV / R and W = I / (kappa j).

   The stages are the predrivers, as many as `data.json`'s `chain_stages` (four; lines 161 to 170), the
   multiplexer (line 173), the clock buffer (line 181) and the comparator (line 182). A stage whose tau is not
   above 1.05 tau_own cannot be sized at any current, and it is refused (`SizingError`, lines 99 and 100).
6. **The tails and the bias** (lines 157, 195 to 199): every tail's width is I / (kappa_tail j). The bias's resistor
   is (V - V_nb) / I_ref, and its diode's width is I_ref / (kappa_tail j rho). rho is the diode's density over the
   tails', which keeps the mirrors' ratio.
7. **The rest** (lines 183 to 194):
   - the clocks' divider: its resistance in parallel, tau_in over one comparator gate, split so that a_k = 0.6 ck_k
     + 0.4 vdd;
   - the data inverters: their width by the fan-out to the multiplexers' data gates, n and p in the ratio 3;
   - the neutralising capacitors: 0.4 fF a micrometre of the data pairs;
   - the static logic at the kit inverter's own widths.

`check()` (line 272) then refuses any table with a resistor outside 1 ohm to 1 Mohm, a transistor width under 0.15
um, a length outside 0.13 to 10 um, a capacitor outside 0.01 fF to 10 pF (a hold is written as parts of at most 10
pF, so a hold has no upper bound), or any of these figures not finite. It goes over four lists of what `build()`
writes: `resistors()` (line 242), `widths()` (217), `lengths()` (257) and `capacitors()` (262), 66 elements on the
method's table (19 resistors, 41 widths, 2 lengths and 4 capacitors). Those lists hold every resistor, width,
length and capacitor of the generator's netlist, the bit before's scaled path, the back termination, the logic's p,
the data buffers' p and half p and the holds included. `check()` holds each figure as the method computes it, not
as the writer writes it, and it holds no finger and no count (`ng`, `m`; "Limits").
`Sizing.test_check_lists_every_element_written` sets the values of each list against the values the netlist writes,
kind by kind, on the method's table and on `moved()` of it. `moved()` moves every float of the table by a factor of
its own but for the keys that begin with `_` and each stage's `tau_ps` and `load_ff`, which `build()` passes
through `scaled()` and writes into no line (a whole number would be left too; the method's table holds none). On
`moved()` no two elements of a list share a value (the test asserts it), so an element left out of its list while
the netlist still writes it leaves a value that is written and not listed. On the method's table alone the
comparison is of sets of values and would not see such a drop where another element has its value: the bias diode
and the bit's data pair, 20 um; the bit's two switches of each branch, 60 um, and the bit before's, 14.96 um; the
back termination and the data supply's low-pass, 50 ohm; the two holds' parts, 1e-11 F. Neither table lets the test
see an element left out of both its list and the netlist. `Sizing.test_check_refuses_every_kind_out_of_range` puts
each element it names, 12 of the 66 (its row under "Tests" lists them), as `check()` computes it, exactly at each
of its bounds and on each side, and holds that each refusal names that element. The other 54 share their kind's one
comparison in `check()` with those 12; that they are in the lists at all is the list test's to hold.

The writer refuses the same ranges again as it writes (`txstage.Net`, `RangeError`,
`Writer.test_the_writer_refuses_every_range`), so no element of a generated netlist leaves them whatever the table
holds. It holds a resistor or a capacitor by its value as written (six figures: the text the screen reads), a
transistor by its width (0.15 um or more, and finite) and its length, and `Net.caps` refuses a hold that is not
finite before it splits it. Holding the value as written lets a split's rounding through: a 70 pF hold is written
as seven parts of 70e-12 / 7 = 1.0000000000000001e-11 F, each written `1e-11`. At commit a67ff42 the writer held
the part unrounded and refused it, and with it the holds of 50, 70, 100, 140, 170 and 200 pF among the whole
picofarads to 200 pF and 58 of the multiples of 10 pF to 2 nF (those six among them), each as `size()` makes a hold
of `data.json`'s picofarads (pf x 1e-12), though `check()` took them and the screen takes their lines.
`Writer.test_large_capacitors_are_split_at_10_pF` now writes each of those holds. Because `check()` holds the
figure as computed and the writer the figure as written, a figure just past a bound that is written at the bound
(1000000.4 ohm, written `1e+06`; 1.0000004e-11 F, written `1e-11`) is refused by `check()`, though the writer would
take it. A refusal of `check()` or of the writer gives the figure in full, as Python writes it (a width of
0.14999999999999997 um, not 0.15).

A refusal is one line on the standard error and exit 1, no file is written, and a file left at `--out` from before
is removed: the method's refusal (`SizingError`), the writer's (`RangeError`) and the profile loader's
(`spec.profile.ProfileError`: no file there, a negative slow supply, no slow chain delay, and two schema faults,
whose message has three lines), each through the generator in `Generator.test_every_refusal_is_one_line` (the
writer's with `check()` switched off, since `check()` refuses first). So, in the same test, is an `--out` that
cannot be written: in a folder that does not exist (`FileNotFoundError`; the folder is not made) or naming a folder
(`IsADirectoryError`; the folder is left as it was). A `data.json` that is not JSON is no refusal: it ends in a
traceback (`JSONDecodeError`) and exit 1, and a file left at `--out` from before stays. An option given twice, or
followed by another argument that begins with `--` in place of its value (`--out --profile ...`, `--out --x`), is
refused by the usage line; `Generator.test_usage` reads each refusal's line.

**What the method expects, against what was measured.** On parcel A's profile `size()` gives back the table the
design runs settled on (`design/sizes_m.json`) to within 0.6 percent, every number of it but the static logic's
width (`logic_um`: the kit inverter's 0.74 um, where the table had 1.0;
`Sizing.test_the_method_gives_the_design_back`). The driver's shares are within it: B 1.50441 mA against the
table's 1.5 (0.29 percent), C 2.9849 against 3.0 (0.50 percent), the exact levels where the table rounded them.

What the figures below are: the swing, de-emphasis and held level expected are the targets restated (900 mV, 3.5
and 6.0 dB) through the shares' arithmetic, not a prediction of the circuit's losses. The supply current expected,
104.0 mA, is the design given back by construction: the thetas, kappas and swings were read off `sizes_m.json` by
`design/fit.py`, so the method returns that table's currents on this profile. Design run r3d (CT1's bench, the
generator's own netlist) set beside them:

| Figure | The method's expectation | Measured (r3d) | Off by |
|---|---|---|---|
| swing, 5 Gb/s 3.5 dB 0.484 pF | 900 mV (18.0 mA x 50 ohm) | 903.4 mV | +0.4 % |
| swing, 5 Gb/s 6 dB 1.016 pF | 900 mV | 886.3 mV | -1.5 % |
| swing, 2.5 Gb/s (four cases) | 900 mV | 886.0 to 886.8 mV | -1.5 % |
| de-emphasis, 3.5 dB, 5 and 2.5 Gb/s | 3.50 dB | 3.43 to 3.62 dB | -0.07 to +0.12 dB |
| de-emphasis, 6 dB, 5 and 2.5 Gb/s | 6.00 dB | 5.86 to 6.10 dB | -0.14 to +0.10 dB |
| held still, every input at 1, 6 dB | +225.6 mV ((13.511 - 4.489) mA x 25 ohm) | +225.2 mV | -0.2 % |
| supply current | 104.0 mA (the tails' sum) | 99.7 mA (5 Gb/s) | -4 % |

Each stage's time constant is not measured directly. At the multiplexer's output the 10 to 90 percent time was
about 110 ps, where its tau of 27.4 ps alone gives 60 ps (r2o, four predrivers): the switches' handover adds to it,
and the method holds no figure for that. A faster clock path did not shorten what matters to the lines (r3b, see
"Limits").

**On a slower kit** (the gate's second profile, every gate and chain delay times 1.5) the method holds each stage's
time constant while its own drains grow by 1.5. The currents then run away towards the edge where no current meets
the time constants:

| Delays times | The tails' sum | Multiplexer | Clock buffer (each of 4) | Predrivers |
|---|---|---|---|---|
| 0.67776 (0.999 of 0.67844) | refused: the data buffers' half n, 0.1489 um, under 0.15 um | | | |
| 0.67844 | sized (its least width 0.150005 um) | | | |
| 0.75 | 50.5 mA | 0.42 mA | 0.46 mA | 0.89, 2.61, 6.60, 13.74 mA |
| 1.0 | 104.0 mA | 3.00 mA | 5.0 mA | 4.0, 8.0, 14.0, 20.0 mA |
| 1.2 | 269 mA | 11.97 mA | 26.77 mA | 11.25, 17.26, 23.51, 25.90 mA |
| 1.5 | 1929 mA | 83.4 mA | 283.5 mA | 45.6, 48.7, 47.4, 36.8 mA |
| 1.59613 and slower | refused: the clock buffer's resistor falls under 1 ohm (0.99996 ohm at 1.59613) | | | |

The widths change, as the gate asks, and the netlist keeps the screen's ranges
(`Generator.test_a_slower_kit_moves_the_widths`). It is not a stage anyone would build. The truth it states is
that this architecture at 5 Gb/s is near its end on a kit 1.5 times slower. On a kit whose delays are under
0.67844 of these, a width falls under the kit's 0.15 um and the method refuses too: a faster kit asks less
current, and the floor is the kit's. Both edges were found by bisection to five decimals; the test holds the
generator at each and 0.1 percent either side.

## data.json

`design/fit.py` writes `data.json`. Every figure in it has a value, a unit, a source and the step that uses it, and
`sizing.load_data()` refuses an entry without one (`Sizing.test_every_figure_has_its_source`). The figures come in
three kinds:

- **The kit's**, read in the image: `inv_wn_um` 0.74, `inv_wp_um` 1.12 and `l_min_um` 0.13. The source is the kit's
  `libs.ref/sg13g2_stdcell/spice/sg13g2_stdcell.spice` (sha256 e9d9d5f5...841ac), lines 619 to 622,
  `sg13g2_inv_1`. Also `gamma` 0.4961, from design run char: drain capacitance 7.60 fF over gate capacitance
  15.32 fF, for 10 um at 0.13 um, Vg 0.9 V, Vd 0.5 V, 1 GHz, slow corner.
- **The targets'**, from `spec/targets.json` (`Sizing.test_the_targets_figures_are_the_targets` holds them to it):
  - `swing_mv_pp` 900, the middle of `pass_lines.F3.swing_full_mv_pp`;
  - `back_ohm` and `far_ohm` 50, `pad_model.termination_ohm`;
  - `level_low_db` 3.5 and `level_high_db` 6.0, `pass_lines.F3.deemphasis_db`;
  - `ui_top_ps` 200, the higher of `pass_lines.F3.rates_gbps`.
- **The design's**:
  - read off `design/sizes_m.json` against this kit's j: each stage's swing (`dv_*`), density (`kappa_*`) and
    time constant over the bit time (`theta_*`); the divider's share and `tau_in_ps`; `data_fanout`; `i_ref_ma` and
    `rho`;
  - the run that chose each of the others: `chain_stages` 4 (r2n, r2o, r3b, r3c), `l_tail_um` 0.4 (r1e),
    `mux_neut_f_per_um` 0.4 fF/um (r2h), `data_rail_ohm` 50 and `data_rail_pf` 20 (r2j), `bias_filter_ohm`
    200 k and `bias_hold_pf` 40 (r2c), `divider_share` 0.6 (r1b, r1c), `v_nb` 0.4897 V (r2r's operating point);
  - `data_p_over_n` 3, the first table's, never weighed by a run.

`data.json` names its kit, and `size()` refuses a profile of another
(`Sizing.test_a_profile_of_another_kit_is_refused`). Its kit figures are SG13G2's; another kit needs its own.

## Where this stage and the stub differ, and which is right

| | The stub (`gate/stubs/sst_stub.py`, as the gate's README describes it) | This stage | Which is right, and why |
|---|---|---|---|
| driver | voltage-mode: 24 slices of 1200 ohm a side, a 600 ohm shunt | current-mode: five segments into 50 ohm to vdd a side | The stub's, for power: by arithmetic on the README's description, 1.08 V across 50 + (100 in parallel with 600) + 50 ohm is 5.8 mA against the 18 mA here. This one's, for the edge at the slow corner: its edge does not wait for an inverter's delay. |
| multiplexer and predriver | pass gates on two clocks in series, behind a tapered inverter chain | current-mode multiplexer on two switches in series under a data pair, then four current-mode predrivers | This one's at 5 Gb/s: the stub's 5 Gb/s eye is closed at the slow corner (the gate's kept run). This stage's is 0.9707 UI wide on CT1's bench. |
| clock edges | the clocks drive the pass gates through CMOS buffers | each clock compared with the clocks' mean, then a current-mode buffer | Neither is shown better on the clock errors: both follow the clocks' rising edges, and the gate's fit judges both. |
| swing against the supply | in proportion to the supply: +22 percent at 1.32 V | the tails mirror a resistor from vdd, so the swing grows faster than the supply: at 1.32 V +36, +40 and +42 percent at ss, tt and ff (r4e, item 9) | Neither holds it, and the stub's moves less. A reference from a bandgap would hold the swing. See "Limits". |
| pad-capacitance control | passed at 2.5 Gb/s, the gate's looser line, under both gates (as the gate's README gives its kept runs: 0.0333 UI against the model's 0.0303, band 0.0223 to 0.0384, under the gate as registered; against the hand model's 0.0165 to 0.0384 under the old gate, c7e2c949...); at 5 Gb/s its eye is closed | PASSED at 5 Gb/s under the gate as registered (r5g1: 0.0226 UI against 0.0172 to 0.0309), this stage judged at the gate's own lines while the gate's own control that must pass, the stub in the column before, is judged at a looser line, not at the pass line; under the old gate, which judged that control at the same looser line, NOT PASSED at 5 Gb/s (against 0.0329 to 0.0769), passed at its 2.5 Gb/s looser line ("Runs") | The stub's at 5 Gb/s is not known (its 5 Gb/s eye is closed). At 1.016 pF this stage's eye is wider than the ideal source's (0.9707 against 0.9552 UI) and three times the pad closes it by less (0.0226 against 0.0412 UI); what makes the difference is not shown to be one thing ("Limits"). |

## Tests

    python3 -I -B -m unittest discover -s cells/txstage/tests -t .

Each test's cases stand one a row in a table at the head of the test. Where a test is named for a range or a bound,
its rows hold, for each bound of each element it names, a case at the bound and one on each side; a row at a bound
of `check()` sets the element, as `check()` computes it, to the bound exactly (`put_exactly`). Left out of
`Sizing.test_check_refuses_every_kind_out_of_range`, and named in it, are the rows an element cannot stand alone.
The bit's third predriver pair at 0.15 and 0.151 um and the bit's neutralising capacitor at 0.01 and 0.011 fF:
`check()` refuses the bit before's, f times them (0.0374 and 0.0377 um; 2.49e-18 and 2.74e-18 F), first. Their rows
below the bound (0.149 um, 0.0099 fF) stand, and are refused naming the bit's own element. And the bit before's
neutralising capacitor at and about its upper bound, 10 pF: the bit's, 1/f times it (40.1 pF), is refused first; it
has no rows there. The writer's rows hold a resistor or capacitor by its value as written, so its rows on each side
are the first values written past the bound (0.999999 and 1.00001e+06 ohm, 1.00001e-11 F) and the values that are
written at it (1000001 ohm as `1e+06`, 10.000001 pF as `1e-11`). The method's two edges on a slower or faster kit
are figures found by bisection (five decimals), and the rows hold each figure and 0.1 percent either side. A row
that should be taken and ends in an error, or a refusal of another kind than the one named, fails the test by its
own assertion. The held-still test needs the simulator and is skipped, with a reason, where there is none. "Runs"
gives the count and time in the image.

| Test | What it holds | Cases |
|---|---|---|
| `Screen.test_resistance_range` | screen.py refuses R outside 1 ohm to 1 Mohm | 0.999, 1, 1.001; 999999, 1e6, 1000001 ohm |
| `Screen.test_capacitance_range` | C outside 0.01 fF to 10 pF | 0.0099, 0.01, 0.011 fF; 9.99, 10, 10.01 pF |
| `Screen.test_low_voltage_finger` | lv finger 0.15 to 10 um | 0.149, 0.15, 0.151; 9.99, 10, 10.01 um |
| `Screen.test_low_voltage_whole_width` | a transistor's whole w at most 1 mm (the gate's own bound, which its README does not state: its FAIL line on dc47400 gave it) | 999.9, 1000, 1000.1 um |
| `Screen.test_low_voltage_length` | lv length 0.13 to 10 um | 0.129, 0.13, 0.131; 9.99, 10, 10.01 um |
| `Screen.test_line_form` | `w=10u` not `10um`; no trailing blank, double space, global ground, B or V line, unknown parameter | one row each |
| `Screen.test_whole_numbers` | ng, m, b and mm_ok whole | ng 2, 2.5, -1; m 1, 1.0; b 1, 0.5; mm_ok 0.5 |
| `Screen.test_mm_ok_is_0_or_1` | mm_ok 0 or 1 | 0, 1, 2 |
| `Screen.test_names_nodes_continuations_and_parameters` | a name written twice (in either case), a continuation line, a transistor's four nodes, a parameter given twice | one row each, and two names that differ |
| `Generator.test_runs_in_time_and_writes_only_its_netlist` | exit 0 under 300 s; its folder holds the netlist alone; no file of the tree outside `build/` changes; one line printed | parcel A's profile |
| `Generator.test_netlist_keeps_the_rules` | screen.py finds nothing; LF only; one `.subckt`; X, R and C lines only; run a second time on the same profile, the netlist the same byte for byte | parcel A's profile, twice |
| `Generator.test_a_slower_kit_moves_the_widths` | some `w=` changes on another kit, and the netlist still keeps the rules; refused past the method's edges, with one line and no traceback, and no file | delays times 0.67844 x 0.999 (refused), 0.67844, 0.67844 x 1.001, 1.0 (none changes), 1.5, 1.59613 x 0.999, 1.59613 and 1.59613 x 1.001 (refused) |
| `Generator.test_opens_only_its_inputs_and_starts_nothing` | by an audit hook: the files of the tree it opens are the profile, `spec/profile.schema.json`, `data.json`, `--out` and the modules it imports; outside the tree Python's own; no process or socket | parcel A's profile |
| `Generator.test_usage` | both options asked; an unknown one refused; an option given twice, or followed by another argument beginning `--` in place of its value, refused; each refusal's line on the standard error read whole; run in an empty folder, nothing but the netlist written, and nothing when refused | nine rows, `--out --profile --profile PATH`, `--profile --out PATH` and `--profile PATH --out --x` among them |
| `Generator.test_every_refusal_is_one_line` | a refusal is exit 1, one line naming its kind and no traceback, and an old netlist at `--out` removed, for the profile loader's, the method's and the writer's refusals and for an `--out` that cannot be written (a folder named by `--out` left as it was, a folder that did not exist not made) | no profile; a negative slow supply; no slow chain delay; two schema faults, a message of three lines (`ProfileError`); delays times 1.59613 x 1.001 (`SizingError`); the same with `check()` switched off (`RangeError`, the writer's); `--out` in a folder that does not exist (`FileNotFoundError`); `--out` naming a folder (`IsADirectoryError`) |
| `Sizing.test_shares_give_the_levels_and_the_swing` | step 4 | 3.5 and 6.0 dB to 1e-9; 900 mV |
| `Sizing.test_a_stage_is_refused_at_its_own_time_constant` | step 5's refusal | theta at 0.999, 1.0 and 1.001 of the bound |
| `Sizing.test_the_resistance_range` | `check()` | 0.999, 1, 1.001; 999999, 1e6, 1000001 ohm |
| `Sizing.test_the_width_floor` | `check()` | 0.149, 0.15, 0.151 um |
| `Sizing.test_check_lists_every_element_written` | the values of `check()`'s four lists are the values of the netlist's widths, lengths, resistors and capacitors, kind by kind; on `moved()` every element of a list has a value of its own (asserted), so an element left out of its list while the netlist still writes it is seen; an element left out of both its list and the netlist is not | the method's table; `moved()`: every float of the table times its own factor (1.0137, 1.0274, ...) but for the keys beginning `_` and the stages' `tau_ps` and `load_ff`, which no line takes |
| `Sizing.test_check_refuses_every_kind_out_of_range` | `check()` on the 12 elements named here (of the 66 of its lists), each exactly at its bounds and on each side; each refusal names its element | the back termination 0.999, 1, 1.001, 999999, 1e6, 1000001 ohm and infinite; the bit before's third predriver pair, the logic's p, the data buffers' half p and the bias diode 0.149, 0.15, 0.151 um, the diode infinite and not a number; the bit's third predriver pair 0.149 um; `l_um` and `l_tail_um` 0.129, 0.13, 0.131, 9.99, 10, 10.01 um; the two holds and the bit before's neutralising capacitor 0.0099, 0.01, 0.011 fF, the holds 2 nF (taken) and infinite; the bit's neutralising capacitor 0.0099 fF and 9.99, 10, 10.01 pF |
| `Sizing.test_every_figure_has_its_source` | `data.json`'s entries; an entry without a source refused | every figure; one broken |
| `Sizing.test_a_profile_of_another_kit_is_refused` | `size()` | ihp-sg13g2, sky130A, empty |
| `Sizing.test_the_targets_figures_are_the_targets` | `data.json` against `spec/targets.json` | six figures |
| `Sizing.test_the_method_gives_the_design_back` | `size()` against `design/sizes_m.json`, within 0.6 percent | every number of the table but the static logic's width |
| `Sizing.test_the_driver_follows_the_kits_drive` | step 3 on the driver | delays times 1.0, 1.25, 1.5: 15.0, 18.75, 22.5 um/mA |
| `Writer.test_the_bit_befores_path_is_the_bits_scaled` | the bit before's load resistors are the bit's over f, and its widths (the tails' among them, so its currents) the bit's times f | the multiplexer's resistors, tail, data pairs and both switches; each predriver's resistors, pair and tail |
| `Writer.test_design_only_options_are_refused` | `build()` refuses every key `size()` does not write; with `design=True` the screen sees those it can | none; every key of the table above, each alone (`_rail_v`, `degen_f`, `xc_um`, `ref_ohm`, `data_buf.ohm` and `data_buf.pair_um` among them); a predriver's degeneration; `mux.degen_ohm`; a key in the multiplexer and one at the table's top that no code reads |
| `Writer.test_the_writer_refuses_every_range` | `Net` refuses (RangeError) and writes nothing out of range, a resistor or capacitor by its value as written, and `Net.caps` a hold that is not finite; through `build()` the generator's netlist is held and a design run's is not | R 0.999, 0.999999 (refused), 1, 1.001, 999999, 1e6, 1000001 (written 1e+06), 1000010, 1001002 (refused) ohm, infinite; C 0.0099, 0.01, 0.011 fF, 9.99, 10 pF, 70 pF / 7, 10.000001 pF (written 1e-11), 10.0001, 10.01 pF (refused), infinite; a hold by `Net.caps` infinite and not a number; w 0.149, 0.15, 0.151 um, infinite; l 0.129, 0.13, 0.131, 9.99, 10, 10.01 um; a back termination of 0.5 ohm with and without `design=True` |
| `Writer.test_the_back_termination_and_the_neutralising_capacitors` | each output has one resistor from vdd, of `pad_model.termination_ohm`; each of the 16 neutralising capacitors runs from a data line to the output its own device does not drive | outp, outn; 16 capacitors |
| `Writer.test_large_capacitors_are_split_at_10_pF` | a hold written as capacitors of at most 10 pF, as many as it needs, each part written the same (as text), their sum the hold to 1e-5, each part taken by the screen | the bias's hold through `build()` at 9.999999, 10, 10.000001, 40, 50, 70, 100, 140, 170, 200 pF; by `Net.caps` every whole picofarad to 200 pF and every multiple of 10 pF to 2 nF, as `size()` makes them (pf x 1e-12), and the multiples again as k x 10e-12 (there the count, the parts' sameness and the screen, not the sum) |
| `Writer.test_fingers` | fingers of at most 5 um | 4.9999, 5, 5.0001, 10, 0.15, 0.151, 0.3 um (0.149 is refused: the range test) |
| `Writer.test_wide_devices_are_split` | a device wider than 1 mm written as equal devices in parallel | 999.9, 1000, 1000.1, 2500 um |
| `Writer.test_the_post_cursor_is_crossed` | Bq and Cq drive the other side | five segments |
| `Held.test_polarity_and_the_held_levels` | the generator's netlist held still in bit 0's window: the sign of v(fp) - v(fn) follows d0, and the held de-emphasis; dem1 dem0 = 11 holds the levels of 10 | ten held states; the ratio of a transition to a run at 6 dB (5.5 to 6.5), 3.5 dB (3.0 to 4.0), none (-0.1 to 0.1), 11 (5.5 to 6.5); 11 against 10 within 0.1 mV |

**Breaks** (`tests/breaks.py`, in a copy of the commit): each claimed property is broken by one text in one file,
the test named beside it is run and must FAIL by its own assertion, and the file is put back and its hash
checked. A break whose text does not stand once in its file is not tried; it is printed and counted, and the run
then ends in exit 1 (from commit 5812474 on; before it, a break not tried left the exit at 0 when every
break tried was caught, as on 86a159d). The list is in `breaks.py`, and the counts are in "Runs".

## What the gate cannot see, and how this parcel stands on each

The 29 items of `gate/README.md`, "What the gate cannot see, and who does". "Held" names a run or test of CT1's.
"Limit" is a limit stated, not held.

| # | Item, shortly | How it stands here |
|---|---|---|
| 1 | three-edge effects among the fit's 20 products | Limit. CT1's bench ran three clock-error combinations (r3d: 0.9330, 0.9493 and 0.9630 UI against the line's 0.8553), not the fit; the gate's fit left 0.0001 UI unexplained on the three-predriver commit bee365a. Each boundary is set by one clock's rising edge (branch k ends when clock k+1 rises), so three-edge products are not built in, but nothing measured shows they are absent. |
| 2 | effects of four or more edges | Limit, as 1. No node of the multiplexer is meant to keep charge from the slot before; not measured. |
| 3 | another worst combination at the seven other cases | Limit: CT1's clock-error runs are at the search case only. |
| 4 | clock errors inside the ranges, and jitter on the clocks | Limit: CT1's bench uses the same ideal eight-phase source. |
| 5 | a tone between phases or listed frequencies, settling, the clock path's supply, impossible combinations | Partly held. r3d ran each of 1, 10 and 100 MHz and 2.5 GHz at eight phases on the supply alone (worst 1.413 ps peak to peak, at 1 MHz). r4d ran them again, and with each clock's high level following v(vdd), tone and all (CT1's bench: a 0 to 1 V pulse times v(vdd)): at 5 Gb/s 1.752, 1.679, 1.395 and 1.308 ps against 1.413, 1.357, 1.097 and 1.089 ps on the supply alone; the worst, 1.752 ps (0.0088 UI), with the random 0.175 ps (0.0009 UI) is 0.0096 UI, 0.0004 UI (0.07 ps) under the 0.0100 line. At 2.5 Gb/s (1, 10, 100 MHz and 1.25 GHz) 1.600, 1.577, 1.534 and 1.706 ps against 1.246, 1.230, 1.188 and 1.172 ps (0.0047 UI with the random part). Only the clocks' high level follows vdd; their edge times do not, and their 80 ps edges stay fixed. A clock path whose delay follows the supply is not run. r2g (on `design/sizes_i.json`, the 2.5 GHz tone at four phases) moved each group of the stage to a clean supply in turn: 2.181 ps with none moved; the bias 2.052, the clock path 2.112, the data buffers 1.177, the multiplexers 1.905, the predrivers 1.827 and the driver 2.197 ps. That takes the clock path off the tone; it is no tone through it. Not run: a tone between the eight phases or between the listed frequencies, settling, impossible clock combinations. |
| 6 | the random part away from bit 0's held state | Limit: CT1's noise run is at the same held state (0.113 mV RMS, 0.175 ps). |
| 7 | the terminations' own noise | Limit: CT1's bench also leaves it out. |
| 8 | histories longer than 40 bits | Limit: CT1's bench runs the compliance pattern. Not run on a longer pattern. |
| 9 | mismatch, other corners, layout, the real pad, channels | Limit, the corners run on CT1's bench (r4e, 5 Gb/s, 6 dB at 1.016 pF and 3.5 dB at 0.484 pF). The swing follows the supply, the tails mirroring (V - V_nb) / 2200 ohm: slow 1.08 V 125 C 886.3 and 903.4 mV; tt 1.2 V 25 C 1085.9 and 1110.0 mV, over the line's 1000 mV already at the typical corner; at 1.32 V, ss 125 C 1201.8 and 1227.8, tt 25 C 1238.3 and 1267.5, ff -40 C 1260.8 and 1291.6 mV (+36, +40 and +42 percent on 886.3; round 1's arithmetic at the slow corner's V_nb gave +41 percent, 1246 mV). The supply current: 128.8 mA at tt 1.2 V, 143.5, 150.5 and 155.7 mA at 1.32 V. Every eye stayed open (0.9617 to 0.9940 UI). Only those two cases ran at the other corners: none at 2.5 Gb/s, and no fs, sf or 1.08 V ff corner. Mismatch, layout, the real pad and channels are not run. |
| 10 | a stage that recognises the stimulus | Held by a test: an audit hook on the generator (`Generator.test_opens_only_its_inputs_and_starts_nothing`) finds it opens the profile, `spec/profile.schema.json` (through `spec/profile.py`), `data.json`, `--out` and the modules it imports, and nothing else of the tree or outside Python's own; it starts no process. (Round 1's run of the same hook was a scratch tool, not in the tree; this test is.) The netlist has no behavioural element (`Generator.test_netlist_keeps_the_rules`). |
| 11 | the generator as a process | Held: it starts no process, writes its netlist alone and changes no file of the tree (`Generator.test_runs_in_time_and_writes_only_its_netlist`). It imports `spec/profile.py` and `sim/kits.py` from the tree, as the gate does. |
| 12 | `env/` outside the guard | Held by the same test: its walk of the tree takes `env/` in. |
| 13 | the gate stops at a failing run | Limit for the gate's runs. CT1's r3d reports every case. |
| 14 | the uncorrelated jitter at the lower rate | Partly held: r4d ran the four tones at 2.5 Gb/s at eight phases (worst 1.246 ps, 1 MHz; 0.0036 UI with the random part; with the clocks following v(vdd) 1.706 ps, 0.0047 UI); the old gate's looser-line run (c7e2c949..., `--rate-gbps-lower 2.5`) ran them too (0.0035 UI, "Runs"). The gate as registered runs them at 5 Gb/s only at its own lines (r5g1). |
| 15 | the idle common mode | Limit: dem 00 is no idle state; there is none. |
| 16 | return loss | Limit: the gate reports it with no line. On fee5f92 (this netlist) its report gave the differential return loss at the far side, held still in bit 0's window: 20.8 dB at 0.5 GHz, 15.4 at 1.0, 12.1 at 1.5, 9.8 at 2.0, 8.0 at 2.5 and 6.6 dB at 3.0 GHz, the least. The back termination is an ideal 50 ohm beside the stage's own capacitance a side. CT1's figure, by one measure: the outputs held at the operating point of bit 0's window by sources carrying 0.5 V of AC a side in opposite phase, no pad network, the capacitance the imaginary part of the current over the voltage and 2 pi f: 0.253 pF at 0.25 GHz and 0.242 to 0.244 pF from 0.5 to 3 GHz, the median 0.242 pF (r4a, and r5b again; the conductance 20.54 to 20.60 mS, the back termination's 20 mS in it). An earlier verifier's 0.330 to 0.255 pF over the same band is not reproduced. A later verifier's reading by three measures (differential; one side driven with the other at AC ground; common mode) gave 0.240 to 0.253 pF; it is that verifier's, relayed to CT1, and no tool of this parcel makes it. |
| 17 | the height at one place, the lone pulse, polarity in one held state, AC common mode in its band | Partly held: `Held.test_polarity_and_the_held_levels` holds the sign in ten held states, with d0 against d3 at three levels and at dem 11. The common mode at r3d's cases, peak to peak on CT1's bench's own band (wider than the gate's 0.03 to 500 MHz): 29.9 to 48.5 mV at the 15 clean cases, 41.7 to 51.5 mV at the 32 tone cases. On fee5f92 the gate read 20.8 to 26.2 mV at its eight cases, 0.48 to 0.59 of CT1's figures for the same cases (on bee365a, 0.53 to 0.62). |
| 18 | the time step's own loss | Limit: CT1's bench takes the same 1/50 of a bit. |
| 19 | values no stage would be built with | Limit. The driver's main tail is 13.511 mA x 85 um/mA = 1148 um at 0.4 um, written as two devices of 574 um in parallel; the last predriver's tail 1700 um, as two of 850 um; the third's 1190 um, as two of 595 um. The bias's hold is 40 pF and the data supply's 20 pF, ideal. The 200 kohm and 2200 ohm are ideal resistors. |
| 20 | another kit's profile | Held: `size()` refuses a profile of another kit than `data.json`'s (`Sizing.test_a_profile_of_another_kit_is_refused`). |
| 21 | a pass at a lower option looks like a pass | Held by this README and CT1's report: the lower run is named as lower wherever it is counted. |
| 22 | tolerance of the ideal elements | Limit. The swing follows the bias resistor, the load resistors and the mirrors (an ideal 2200 ohm 10 percent low makes the swing about 10 percent high). |
| 23 | voltage stress, current density, self-heating | Limit: every device is low-voltage on the 1.08 V supply; not checked further. |
| 24 | the eye with the jitter in it | Held on CT1's bench: r3d's 32 tone cases hold widths of 0.9660 to 0.9712 UI with the tone in. |
| 25 | one weak bit among the transition bits | Limit: each segment is one pair on one tail, shared by every bit; not measured bit by bit. |
| 26 | the output's rise and fall times | Limit: CT1's bench gives the slew at a crossing only, not a rise or fall time: the slowest 9.04 mV/ps at 5 Gb/s 6 dB 1.016 pF (r3d), and the median 12.07 mV/ps (r5c). |
| 27 | a generator whose output differs from run to run | Held by a test and by reading. `Generator.test_netlist_keeps_the_rules` runs it twice on parcel A's profile and finds the two netlists the same byte for byte. By a reading of the code, not a test, it has no randomness, clock or environment input. `Generator.test_a_slower_kit_moves_the_widths`' row at 1.0 (its fourth) runs it a second time on one kit and compares the widths only. |
| 28 | how long a hang lasts | Held: the generator has no loop that waits and ends in under a second; the tests hold it under 300 s. |
| 29 | compliance with a standard | Limit: none is claimed. |

## What the neighbours see

Held still in bit 0's window at the slow corner (r4a, and r5b with data inputs 1 to 3 and vdd; ck0 and ck3 high,
ck1 and ck2 low, every data input at 1). Each pin's admittance is measured with 1 V of AC on its own source, the
rest of the bench as it is (the pad network on the outputs, except for the outputs' own row):

| Pin | DC | Small signal, 0.25 to 3 GHz |
|---|---|---|
| a high clock (ck0, ck3) | 0.3238 mA into the stage: (1.08 - 0.756) V over 1000.48 ohm, vref at 0.756 V | 1.25 to 1.33 mS, 13.7 to 12.2 fF |
| a low clock (ck1, ck2) | 1.1874 mA out of the stage: its divider's two paths, 0.4318 and 0.7556 mA | 1.25 to 1.32 mS, 12.4 to 10.6 fF |
| each data input (d0 to d3) | none (CMOS gates) | 38.47 to 38.37 fF, each of the four measured (r5b; d1 to d3 within 0.0013 fF of d0: at 3 GHz d0 38.3660, d1 38.3672, d2 38.3673, d3 38.3664 fF); by the method's c_g of 1.453 fF/um, its 35.98 um of gate (n 6.0 and 3.0 um, p 18.0 and 9.0 um) give 52.3 fF |
| dem0, dem1 | none | one inverter each, 0.74 and 1.12 um |
| outp, outn | 50 ohm to vdd each | 0.242 to 0.253 pF a side beside the 50 ohm (item 16) |
| vdd | 99.7 mA while sending at 5 Gb/s (r3d; the gate's 99.77 mA) | 128.1 to 155.0 mS and 10.35 to 2.67 pF from 0.25 to 3 GHz (r5b), the pad network's path through the back terminations to the far end in it; the bench's vdd is an ideal source |
| vss | the return of every current above | not measured: vss is the ground of every deck of CT1's bench, and its impedance is not modelled |

Not held: no data timing (set-up or hold against the clocks) is held or measured; CT1's bench changes each data
input 1 UI before its clock's rising crossing. The bias's settling (200 kohm x 40 pF, a time constant of 8 us) is
never simulated: every run starts from the operating point.

## Limits

- **The pad-capacitance control at 5 Gb/s, against the old gate's band.** Gate F3 as registered judges the
  closure against a model computed in each run from the stage's own runs, and this stage's 0.0226 UI is inside
  its line (r5g1: 0.0241 UI predicted, 0.0172 to 0.0309 UI; "Status"). The runs of this item were made against
  the band of the gate as first registered (c7e2c949...): a hand model's 0.0549 UI within 40 percent, 0.0329 to
  0.0769 UI, called "the band" and "the line" in this item. They are kept as that gate's history; that band is no
  longer a line of the gate. Each closure here is the 5 Gb/s 6 dB width at 1.016 pF less the width at a larger
  capacitance, which is named with it: "at the gate's" (three times the pad's 0.766 pF plus 0.25 pF of
  protection, 2.548 pF, the capacitance of the gate's control) or "at 3 x 1.016" (3.048 pF).
  - This stage: 0.0226 UI at the gate's (the old gate's reading, r3d's, and the gate's as registered on r5g1),
    0.0232 at 3 x 1.016 (r3d).
  - The ideal source (the gate README's, as CT1's bench writes it: 50 ohm, 1 ps edges, no drains; r4b): 0.0412
    at the gate's (the gate read 0.0413) and 0.0493 at 3 x 1.016.
  - **At 1.016 pF this stage's eye is wider than the ideal source's**: 0.9707 against 0.9552 UI at 5 Gb/s 6 dB
    (the gate's own readings: its control's width at the top capacitance and its ideal control there, on a67ff42;
    r3d and r4b read the same). Three times the pad closes this stage's eye to 0.9481 UI and the ideal source's to
    0.9140: the stage starts wider and ends wider, and closes by less.
  - **What reached the old band: no variant of the kit's devices with an eye inside the width line.** At the gate's
    capacitance the most were five predrivers, 0.0245 (r3c), and four with 6.5 dB static shares, 0.0243 (r2o
    p4_de65, a setting this parcel does not use; 0.0255 at 3 x 1.016). Multiplexers whose switches were five
    times as wide (300 um against the table's 60 um; r2q on `design/sizes_l.json`, mw3 and mw3c) read 0.0320 and
    0.0377 at the gate's (0.0541 and 0.0626 at 3 x 1.016) only because their eyes were broken: 0.6080 and
    0.5866 UI at 1.016 pF, against the width line's 0.8553. Switches three times as wide (180 um; r5d) close
    -0.0034, -0.0131 and -0.0176 at the gate's on `design/sizes_k.json`, `sizes_l.json` and `sizes_m.json`, far
    from the band; their 6 dB eyes at 1.016 pF are 0.8841, 0.8620 and 0.8496 UI (the last under the 0.8553 line)
    and their 3.5 dB eyes at 0.484 pF 0.8339, 0.8204 and 0.8133 UI, under that case's 0.8826 line on all three.
  - The predriver chain's length, at the gate's capacitance throughout: 0.0104, 0.0190, 0.0228 and 0.0245 UI for
    2, 3, 4 and 5 stages (r2n, r2n p3, r2o p4, r3c p5); at 3 x 1.016, 0.0070, 0.0183 and 0.0234 for 2, 3 and 4
    (5 was not run there).
  - Tried, and short of the old band (r2f to r2r, r3b, r3c; "Runs" names each one's table): the driver's headroom
    (its supply raised to 2.0 V), behavioural tails, the driver's density, wider and faster multiplexers, faster and
    regenerative clock paths, degenerated predrivers. A faster comparator or clock buffer, on `design/sizes_l.json`
    (three predrivers; 0.0190 at the gate's, 0.0184 at 3 x 1.016), moved it by 0.0005 UI at most at the gate's
    capacitance (r3b, and r5e again: 0.0185 to 0.0194) and by 0.0008 at most at 3 x 1.016 (r5e: the clock buffer at
    7.5 mA, 0.0176; the rest 0.0184 to 0.0189).
  - **An ideal driver reached the old band.** r2i, on the table `design/sizes_j.json`: behavioural current sinks
    steered by tanh of the real predriver (`out.ideal_v0` 0.25 V) closed 0.0316 at 3 x 1.016 and 0.0312 at the
    gate's; with a sharper tanh (0.15 V) 0.0375 and 0.0355, inside; with 0.25 pF on each output (`out.ideal_cd_f`)
    0.0233 and 0.0253. r4c_j reran r2i on the same table and read the same widths. On this parcel's table
    (`design/sizes_m.json`, r4c_m) the same three read 0.0382 and 0.0361, 0.0403 and 0.0376, 0.0301 and 0.0304.
  - **The ideal source with this stage's own drains reached the old band.** With CT1's measure of them, 0.242 pF a
    side (r4a's median; item 16), it closes 0.0383 at the gate's and 0.0444 at 3 x 1.016; with an earlier verifier's
    0.2626 pF, 0.0380 and 0.0440.
  - **The ideal source with slower edges** (linear edges, no drains; r4b, r5a), at the gate's and at 3 x 1.016:
    30 ps 0.0396 and 0.0473; 40 ps 0.0381 and 0.0456; 50 ps 0.0358 and 0.0429; 55 ps 0.0340 and 0.0410; 57.5 ps
    0.0331 and 0.0399; 60 ps 0.0322 and 0.0388; 65 ps 0.0300 and 0.0364; 70 ps 0.0280 and 0.0340. With 0.242 pF a
    side as well, at the gate's: 0.0369, 0.0358, 0.0340, 0.0327, 0.0319, 0.0312, 0.0292 and 0.0273. Its slowest
    slew at a crossing at 1.016 pF, alone: 11.70, 11.04, 9.75, 9.37, 9.04, 8.68, 8.46 and 7.86 mV/ps; its median
    15.07, 14.45, 14.05, 13.49, 13.20, 13.05, 12.52 and 11.97 mV/ps.
  - **What held this stage under the old band is not shown to be one thing.** This stage's slew at a crossing at
    1.016 pF is 9.04 mV/ps at the slowest and 12.07 mV/ps at the median (r5c). An ideal source with the same
    slowest slew (57.5 ps) closes 0.0331 alone, inside, and 0.0319 with the stage's 0.242 pF a side, under: by
    that measure of the edge, the edge alone leaves the source inside and the drains take it under. By the median
    (this stage's 12.07 between the 65 ps source's 12.52 and the 70 ps source's 11.97) the edge alone takes it
    under (0.0300, 0.0280). No ideal source with an edge and the drains together came near this stage's 0.0226:
    the nearest was 0.0273 (70 ps with 0.242 pF a side). The stage's own drains move its closure too: with an
    ideal 0.242 pF added a side (about twice its own) it closes 0.0182 at the gate's (0.0171 at 3 x 1.016), and
    with 0.121 pF taken off a side (a negative capacitor; about half its own) 0.0246 (0.0259; r5c, on the method's
    table). The ideal driver steered by this parcel's own predriver chain reads 0.0361 at the gate's without
    drains and 0.0304 with 0.25 pF a side (r4c_m). As far as these runs go, the edge and the drains each move the
    closure, and neither alone, nor the two together in the ideal source, gives this stage's figure; no single
    cause is shown. Round 1's belief, that a current-mode driver's own drains hold the closure under the old band
    whatever drives them, is refuted by r4b (the ideal source with 1 ps edges and the drains closes 0.0383).
- **The control at 2.5 Gb/s, at the old gate's looser line** (c7e2c949..., `--rate-gbps-lower 2.5`, the hand
  model's band at 2.5 Gb/s): 0.0171 UI on CT1's bench against 0.0165 to 0.0384, a margin of 0.0006 UI (0.24 ps).
  Five predrivers would give 0.0179 for 14 mA more (r3c). The ideal source there closes 0.0225 at the gate's
  capacitance and 0.0300 at 3 x 1.016 (r4b). The gate as registered passes this stage (r5g1), judged at the
  gate's own lines while the gate's own control that must pass is judged at a looser line, not at the pass line,
  and CT1 did not run this stage at that looser line.
- **The method on a slower kit** runs its currents away (above). It holds the line rate's time constants, and a
  kit 1.5 times slower takes a stage of about 1.9 A.
- **The swing at other corners** follows the supply and the resistors (items 9 and 22).
- **Power.** About 100 mA at 1.08 V, of which 18 mA is the driver.
- **The uncorrelated jitter's 1 MHz tone** grew with the fourth predriver: 0.943 to 1.413 ps (r3a, r3d). The sum
  is 0.0079 UI on CT1's bench against 0.0100, and 0.0096 UI with the clocks following the supply (r4d, item 5).
- **The neighbours.** No data timing (set-up or hold against the clocks) is held or measured, and the bias's
  settling (200 kohm x 40 pF, 8 us) is never simulated: every run starts from the operating point ("What the
  neighbours see").
- **Not run, or not held:**
  - the inputs' and the outputs' admittance is measured held still in bit 0's window only; a short on the outputs,
    or a drive into them from outside, is not run, and the data inputs' edges and levels are never varied (CT1's
    bench drives each between 0 and vdd with one edge);
  - the charge each clock edge draws from the clock source is not measured;
  - dem0 and dem1 are static in every run: no run changes the de-emphasis while sending;
  - the method's two edges were found along the delay factor alone; no test moves the profile's input
    capacitance or its slow supply;
  - no netlist but the one written on the profile of record (parcel A's) is simulated by this parcel: the
    slower and faster kits' netlists are screened, not run;
  - gamma is measured at its one point only (10 um at 0.13 um, Vg 0.9 V, Vd 0.5 V, 1 GHz, the slow corner);
  - `l_tail_um` 0.4 rests on r1e alone;
  - of a design key only its name is held (the allow-list), not its value;
  - at the other corners only two cases ran (item 9): none at 2.5 Gb/s, and no fs, sf or 1.08 V ff corner;
  - the random part of the jitter at 2.5 Gb/s is the 5 Gb/s held state's noise over this rate's slowest slew:
    the noise is not run at 2.5 Gb/s;
  - the latency from a data input to the output is neither held nor measured;
  - `check()` holds a resistor or a capacitor by its figure as computed, the writer by its figure as written: a
    figure just past a bound that is written at the bound (1000000.4 ohm, written `1e+06`; 1.0000004e-11 F, written
    `1e-11`) is refused by `check()`, though the writer would take it;
  - `check()` holds no finger and no count (`ng`, `m`): a finger is w / ceil(w / 5 um), which is 0.15 um or more
    whenever w is, and the writer's fingers are held by `Writer.test_fingers`, not by `check()`;
  - four keys that `size()` always writes are read by `build()` with `.get()`, and `build()` refuses nothing when
    one is absent: without `data_rail` or `mux.neut_f` it writes the netlist without that element, without
    `logic_p_over_n` it takes the logic's p as 3.0 times its n, and without `mux.tail_um_per_ma` it takes the
    table's `tail_um_per_ma`; `check()` on a table without either of the first two ends in a KeyError, not a
    refusal, and takes a table without either of the other two. Taken out alone, every other key of the method's
    table makes `build()` raise, but for `_method` and its keys and each stage's `tau_ps` and `load_ff`, which leave
    the netlist the same (CT1's run of each key taken out alone, on round 4's tree, kept in CT1's ledger). The
    design-run keys that `build()` reads with `.get()` (`vref.ref_extra_f` among them) are in no table `size()`
    writes;
  - every input of CT1's bench is an ideal source, with no source impedance and no noise: the clocks swing 0 to
    vdd, with no other amplitude or common mode, the data inputs switch between 0 and vdd, and dem0 and dem1 are
    held at 0 or vdd;
  - no test holds the supply current: the 100 mA rests on the bench's runs and the gate's;
  - no test runs a transient: the eyes, the tones and the noise rest on the bench's runs and the gate's (the
    held-still test is an operating point);
  - the bench's eye is one repetition of the pattern, taken 12 UI after the first clock crossing, with no noise in
    the transient;
  - the held-still test's de-emphasis windows (5.5 to 6.5 dB and 3.0 to 4.0 dB) are its own, not the targets'.

## Runs

CT1's design runs are uncounted, and none of their outputs is in the tree: the tree holds the tools
(`bench.py`, `design/*.py`) and the tables and variants (`design/sizes_*.json`, `design/var_*.json`) to run each
again, and CT1's ledger holds each run's rows. Each run's base table, variants and case set (`run2.py`'s; `run1.py`
for r1a to r1e):

| Runs | Base table | Variants | Case set |
|---|---|---|---|
| r1a, r1b, r1c, r1d, r1e | `sizes_a.json` to `sizes_e.json`, one each | none (`run1.py`) | all |
| char | none: `char.py`, the kit's devices alone (gamma) | | |
| r2a, r2b, r2c | `sizes_f.json`, `sizes_g.json`, `sizes_h.json` | `var_r2a.json`, `var_r2b.json`, `var_r2c.json` | tone |
| r2d, r2e | `sizes_i.json` | `var_r2d.json`, `var_r2e.json` | tone |
| r2f; r2g (two parts); r2h | `sizes_i.json` | `var_r2f.json`; `var_r2g_pad.json` and `var_r2g_sup.json`; `var_r2h.json` | pad; pad and sup; padtone |
| r2i; r2j | `sizes_j.json` | `var_r2i.json`; `var_r2j.json` | pad; padtone |
| r2k, r2l, r2m, r2n | `sizes_k.json` | `var_r2k.json` to `var_r2n.json` | pad |
| r2o, r2q, r2r; r2p | `sizes_l.json` | `var_r2o.json`, `var_r2q.json`, `var_r2r.json`; `var_r2p.json` | pad; padtone |
| r3b; r3c | `sizes_l.json`; `sizes_m.json` | `var_r3b.json`; `var_r3c.json` | pad2 |
| r3a, r3d | the generator's netlist | none | final |
| r4a, r4b, r4d, r4e | the generator's netlist | none | adm; ideal (edges 1, 30, 50 and 70 ps, alone and with drains of 0.2626 and 0.242 pF a side, at both rates and three capacitances: 4 x 3 x 2 x 3 = 72); follow; corners |
| r4c_j; r4c_m | `sizes_j.json`; `sizes_m.json` | `var_r2i.json` | pad |
| r5a, r5b | the generator's netlist | none | ideal (edges 1, 30, 40, 50, 55, 57.5, 60, 65 and 70 ps, alone and with 0.242 pF a side, at both rates and three capacitances: 9 x 2 x 2 x 3 = 108); adm |
| r5c | the method's table on parcel A's profile, as `size()` gives it | `var_r5c.json` | pad |
| r5d; r5e | `sizes_k.json`, `sizes_l.json`, `sizes_m.json`; `sizes_l.json` | `var_r5d.json`; `var_r3b.json` | pad |

Round 1's runs (r1a to r3d) went from the worktree. The figures of this README that rest on those runs alone: r1b
and r1c (`divider_share`), r1e (`l_tail_um`), r2c (the bias's low-pass), r2g (the groups on a clean supply), r2h
(the neutralising capacitors), r2j (the data supply), r2n, r2o and r2q (the chain's length, the 6.5 dB shares,
the 110 ps at the multiplexer's output, the wide multiplexers), r2r (`v_nb`'s operating point), r3a, r3b, r3c and
r3d. Round 2's runs, r4a to r4e (run d1, 7 min, from a copy of commit 2a2a07c with nothing added, in the image on
a shared machine at three jobs), keep their outputs outside the tree, in the worktree's ignored `build/ct1r2/d1/`:
r4a the admittances and the inputs' currents (7 runs), r4b the ideal source (72), r4c_j and r4c_m r2i's variants
on two tables (20 each), r4e the corners (10), r4d the tones with and without the clocks following the supply
(131). Round 3's runs, r5a to r5e (run r5, 3.5 min, from a copy of commit ca9de4b with nothing added, the same
way), keep theirs in the ignored `build/ct1r3/r5/`: r5a the ideal source (108), r5b the admittances (11), r5c the
stage's drains doubled and halved (15), r5d the switches three times as wide (30), r5e r3b's variants again
(35). Round 1 had the ideal source's 0.0493 UI at 3 x 1.016 pF from `spec/pad.py`'s ideal source, by a run not
kept; r4b gives it again on CT1's bench (0.0493).

Run again on today's tools, round 1's runs can read one unit off in the last place. r6 (3.6 min, from a copy of
commit 5812474 with nothing added, the same way; kept in the ignored `build/ct1r4/r6/`) ran r2g's groups, r2q and
r2n again on their tables and variants. It read r2g's bias group 2.051 and its data group 1.176 ps (2.052 and 1.177
in item 5), r2q's mw3 0.0319 UI at the gate's capacitance (0.0320) and mw3c's eye 0.5867 UI (0.5866), and r2n's two
stages 0.0071 and three stages (p3) 0.0184 UI at 3 x 1.016 pF (0.0070 and 0.0183); every other figure this README
gives from those three runs read the same. The tables were the same, the netlists not: round 1's writer wrote a
device over 1 mm as one device, and today's writes it as equal devices of at most 1 mm (`Net.fet`). So the driver's
main tail of 1147.5 um, written then as one device of `w=1148u`, is now two of `w=573.8u` (1147.6 um, each half
rounded to four figures), and on `sizes_k` and `sizes_l` the last predriver's tail of 1700 um is two of 850 um.
With the devices' names left out, those are the netlists' only lines that differ (CT1's comparison of round 1's
kept netlists with r6's). Which of the two, the width's rounding or the split, moves the last place is not
separated. The figures of this README are round 1's, as its runs read them.

Design run r3d ran the generator's own netlist on CT1's bench at every judged line's cases (49 simulator runs,
212 s at three jobs):

| Case (5 Gb/s unless named) | Width UI | Height mV | Swing mV | De-emphasis dB | AC common mode mV pp |
|---|---|---|---|---|---|
| 3.5 dB 0.484 pF | 0.9780 | 591.1 | 903.4 | 3.62 | 45.9 |
| 3.5 dB 1.016 pF | 0.9838 | 596.2 | 889.0 | 3.45 | 39.3 |
| 6 dB 0.484 pF | 0.9815 | 444.8 | 903.4 | 6.10 | 48.5 |
| 6 dB 1.016 pF | 0.9707 | 448.5 | 886.3 | 5.86 | 42.1 |
| 2.5 Gb/s 3.5 dB 0.484 pF | 0.9962 | 596.1 | 886.6 | 3.43 | 45.2 |
| 2.5 Gb/s 3.5 dB 1.016 pF | 0.9931 | 596.0 | 886.8 | 3.43 | 37.8 |
| 2.5 Gb/s 6 dB 0.484 pF | 0.9834 | 446.5 | 886.0 | 5.93 | 48.0 |
| 2.5 Gb/s 6 dB 1.016 pF | 0.9784 | 446.7 | 886.3 | 5.93 | 41.0 |
| 6 dB 1.016 pF, rising edges +-0.025 UI (+-+-, ++--, -++- with +-0.01 UI high time) | 0.9330, 0.9493, 0.9630 | | | | |
| 6 dB, three times the pad's plus protection; three times 1.016 pF | 0.9481; 0.9475 | 449.5; 449.9 | | | |
| 2.5 Gb/s 6 dB, the same two | 0.9613; 0.9554 | 448.2; 448.4 | | | |

The uncorrelated jitter on CT1's bench, by the gate's sum: the worst tone is 1.413 ps peak to peak (1 MHz, eight
phases; 10 MHz 1.357, 100 MHz 1.097, 2.5 GHz 1.089). The random part is 2 Q x 0.113 mV RMS / 9.04 mV/ps =
0.175 ps. The total is 0.0079 UI against the 0.0100 line. Held still with every input at 1, v(fp) - v(fn) is
+225.2 mV. The generator ran in 0.20 s in the image.

**Gate F3 as registered** (hash 454e58965594d91b77631a56496649e7410f05796d67a66a3d6d4a29e669f9d6, the pad control
revised): run r5g1, from a copy of this parcel's commit f2e48af with `gate/` taken from the revised gate as
registered (21 files; f2e48af's `cells/txstage/` differs from this commit's in this README and in one source text
of `data.json` and `design/fit.py`, and writes the same netlist, SHA-256
5cbe2356884046e4fd23b39dcb8066d6602934c7cb6418d6068fc0b9d01719f6), in the project's image, on a shared machine
(load average 1.84 at its start and 7.24 at its end), kept in the ignored `build/ct1r5/`:

| Run | Verdict | Lines | Time |
|---|---|---|---|
| r5g1: `check.py --jobs 4 --seed 15928344` (its own lines) | PASSED, this stage judged at the gate's own lines while the gate's own control that must pass is judged at a looser line, not at the pass line | 56 passed, 0 failed, 32 reported; the pad control's width closed by 0.0226 UI against the model's 0.0241 UI (line 0.0172 to 0.0309 UI), its height by -0.9 mV against -0.2 mV (line -10.3 to 9.8 mV); this stage at no looser line | 132 simulator runs in 329 s |

At the same seed, every line of r5g1 outside the pad control read as the old gate's run on f2e48af (CT1's r4h1,
round 4): on this stage the old gate and the revised one differ in the control's lines, the counts, the verdict
and the run's time alone.

**The gate as first registered** (hash c7e2c94940e08095b05a3450e6be799dcf0f3ed03e359f3a4216778ada716898, the pad
control judged against a hand model's 0.0549 UI within 40 percent, 0.0329 to 0.0769 UI at 5 Gb/s; the gate of
every run of rounds 1 to 4), each run from a copy of the commit fee5f92 (nothing added), in the project's image,
at `--jobs 3`, on a shared machine. Rounds 2 to 5 changed no line of the netlist on parcel A's profile: it is the
same file, byte for byte (SHA-256 5cbe2356884046e4fd23b39dcb8066d6602934c7cb6418d6068fc0b9d01719f6), at fee5f92
and at this commit. The old gate's runs on each round's final commit are in CT1's ledger and reports.

| Run (the old gate) | Verdict | Lines | Time |
|---|---|---|---|
| `check.py --jobs 3` (its own lines) | NOT PASSED, this stage judged at the gate's own lines while the gate's own control that must pass was judged at a looser line, not at the pass line | 54 passed, 1 failed (the 5 Gb/s control's width closure, 0.0226 UI against the hand model's 0.0329 to 0.0769), 31 reported | 132 simulator runs in 469 s |
| `check.py --jobs 3 --rate-gbps-lower 2.5` (its looser line) | PASSED, at its looser line only, this stage and the gate's own control that must pass both judged at a looser line, not at the pass line | 35 passed, 0 failed, 26 reported; the control 0.0171 UI against the hand model's 0.0165 to 0.0384 | 124 simulator runs in 381 s |

The old gate read the same controls as CT1's bench to 0.0001 UI: 0.9707 and 0.9481 UI at 5 Gb/s, 0.9784 and 0.9613 UI
at 2.5 Gb/s. Its searched widths at the top capacitance and 6 dB were 0.9218 UI (5 Gb/s, line 0.8553) and 0.9408 UI
(2.5 Gb/s, line 0.8776); its fit left 0.0000 and 0.0001 UI unexplained. The uncorrelated jitter was 0.0079 UI at
5 Gb/s and 0.0035 UI at 2.5 Gb/s, against 0.0100. The supply was 99.77 mA at 5 Gb/s. On the slower profile 487
`w=` values changed. The gate's runs on the earlier commits under `cells/txstage/` (dc47400, bee365a) are in CT1's
ledger.

**Tests and breaks in the image**, from a copy of f76c36b (whose `cells/txstage/` differs from this commit's in this
README alone), 2026-12-24 23:38:55 to 23:40:42 UTC: `unittest discover` ran 35 tests in 15.4 s, none failing and none
skipped; `tests/breaks.py --in-a-copy` caught 79 of 79 breaks tried, each by its test's own assertion, 0 of the 79
listed not tried, and the restored tree ran 35 tests OK (91 s for the breaks). The runs on this round's last commit
are in CT1's ledger and report. On 8b2f6eb (round 4): 35 tests in 13.3 s, 79 of 79 breaks, 0 not tried (82 s). On
round 3's last commit, 5812474: 35 tests, 72 of 72 breaks, 0 not tried. Earlier in round 3 (CT1's ledger): on 959c89d
it caught 65 of 71 tried, six ending in errors where an element was missing from a list or the method's own table was
refused, and one break was not tried, its text gone from the line it broke; on 86a159d, with those tests mended, 71
of 71 tried, the same one not tried, and the run's exit was 0. Round 2's, on efa78c5: 34 tests, 60 of 60 breaks.
Round 1's, on fee5f92: 26 tests, 27 of 27 breaks.
