# cells/ring: the ring (parcel F1)

- **Gate F1 passes with check 4 on devices split six ways (each transistor six instances, each resistor two).**
- **With every device one instance, check 4 is not decided at 1.62 GHz (run a01, a one-instance copy of commit
  bc31132: upper bound 0.00781 against 0.0075, at 50 seeds).**
- **The owner accepted the pass on the split on 2026-12-24: asked "Accept the ring's spacing pass on devices split six
  ways, stated loudly?", the owner answered "Accept, loudly". So it is stated loudly, here and in every sentence of
  this README that counts gate F1 or check 4 as passing.**

`generate.py` writes the stage of a four-stage differential ring with eight phases, and a prediction of its
frequency. Gate F1 (`gate/`, not this parcel's) judges it. The claimed option is `core_regulated`: the ring runs
from 0.9 V at the slow corner and 1.0 V at the fast one.

What the generator sizes from, exactly:

- **Only measured kits and supplies.** It sizes a stage only for a kit and a ring supply whose figures `figures.json`
  holds: SG13G2 at 0.9 and 1.2 V, sky130A at 1.6 V. It refuses any other kit, any supply more than 1 mV from a
  measured one, and a profile whose inverter models are not the ones the figures were measured on. A new kit needs
  its figures measured first (`measure.py`, `fixpoint.py`).
- **From the profile, the resistor's length.** It reads the slow corner's gate delay and supply, and the inverter's
  two models. Of the sizes only the resistor's length moves with them. Every other size is a fixed share of W_pair
  or a figure of `figures.json`.
- **At the stock profile, the measured stage restated.** kappa was measured against a rho built from that same gate
  delay, so the prediction is the measured stage's figures put through the method. It is not a forecast from the
  gate delay alone ("The method" below).

**Status.** Gate F1 passed at `core_regulated` on commit bc31132 on devices split six ways (each transistor six
instances, each resistor two), and check 4 (the phases' spacing under mismatch) passed on that split at 1.25, 1.5 and
1.62 GHz, with upper bounds 0.00494, 0.00564 and 0.00609 against 0.0075.

**Check 4's pass rests on the split of each device into instances: each transistor six, each resistor two.** Each
transistor is six instances of four fingers, and each resistor two instances a side. A copy of bc31132 changed
`figures.json` and nothing else:

- every SG13G2 device one instance, of the same total width and fingers;
- for example the pair w=144u ng=24, and each resistor w=18u.

On that copy, `check.py --only spacing --jobs 3` in the image (output kept by the writer) found that check 4 did not
pass at 1.62 GHz: upper bound 0.00781 against 0.0075, not decided at 50 seeds. At 1.25 and 1.5 GHz check 4 passed on
that one-instance copy at look 2, with upper bounds 0.00685 and 0.00743. The split is believed honest (the reason is in
"What the gate cannot see" below, the row "Mismatch beyond the model, and the split into instances"). That belief is
not measured on silicon. The owner ruled on it on 2026-12-24: asked "Accept the ring's spacing pass on devices split
six ways, stated loudly?", the owner answered "Accept, loudly".

Everything below is on schematic, with the gate's linear stand-in for the interpolator's load.

## Running it

From the root of the tree:

    python3 -I -B cells/ring/generate.py --profile profiles/ihp-sg13g2.json --supplies S.json --out DIR
    python3 -I -B cells/ring/steps.py --profile profiles/ihp-sg13g2.json --supply 0.9     # the method's steps
    python3 -I -B cells/ring/tests/test_ring.py                                          # the tests, no simulator
    python3 -I -B cells/ring/tests/breaks.py                                             # each property broken
    python3 -I -B gates/run --part=gate:F1                                               # gate F1, in the image

`S.json` has the gate's form, for example
`{"kit": "ihp-sg13g2", "options": {"core_regulated": {"slow_v": 0.9, "fast_v": 1.0}, "io_regulated": {"slow_v": 1.2, "fast_v": 1.2}}}`.

`generate.py`, `steps.py` and the tests need no simulator, no kit file and no `PDK_ROOT`. They read the profile
through `spec/profile.py`, plus `figures.json`. `generate.py` writes `ring_stage.<option>.spice` for each option and
`prediction.json`. When it cannot do something it refuses by name (exit 2) and writes nothing, but for the last row
below. The refusals, the whole list, each with the test that drives it (in `tests/test_ring.py`):

| Refusal | Test |
|---|---|
| A kit with no figures | `Refusals.test_an_unknown_kit` |
| A ring supply with no figures (more than 1 mV from a measured one) | `Refusals.test_an_option_it_cannot_size`, `Bounds.test_the_supply_within_1_mv` |
| A profile that does not load (the loader's own checks, for example a gate delay not above zero) | `Refusals.test_a_missing_gate_delay` |
| A profile that lacks a device the method needs | `Refusals.test_a_missing_device` |
| A profile whose inverter models are not those `figures.json` was measured on (for example `sg13_hv_nmos`, or `SG13_LV_NMOS`) | `Refusals.test_models_other_than_the_measured_ones` |
| A slow gate delay or slow supply that is not a positive number | none: the profile's loader refuses such a profile first, so this check is a second guard that no loadable profile reaches |
| The resistor below its shortest length | `Bounds.test_the_resistor_at_its_shortest` |
| A device below the kit's narrowest finger (the narrowest device named) | `Bounds.test_the_narrowest_finger_of_every_device`, `Order.test_the_narrowest_device_named_first` |
| A count (instances, fingers, resistor_instances) not a whole number of at least 1 | `Refusals.test_a_count_that_is_not_whole` |
| A figures.json figure missing or not a positive number; phi not below 1; no `measured_on` | `Refusals.test_figures_it_cannot_use` (kappa missing, kappa a string, phi 1, no `measured_on`; the other figures go through the same two functions, `need` and `number`) |
| A supplies file that cannot be read or is not JSON; a key twice in it; supplies for another kit; no options; an option name it does not write a file for; two or more options, none claimed; a slow supply missing or not a positive number | `Refusals.test_the_supplies_file`, `Refusals.test_no_options` |
| Characters outside the gate's screen in the stage's text | `Screen.test_a_character_the_screen_refuses` |
| `--out` naming a file | `Refusals.test_out_naming_a_file` |
| `--out` a directory it cannot make (for example under a regular file) | `Refusals.test_out_that_cannot_be_made` |
| `--out` already holding something not a file (a directory, a dangling link) where an output goes; refused before anything is written | `Refusals.test_out_holding_a_directory_named_like_an_output` (a directory) |
| A file that cannot be written after those checks pass (exit 2, but the files written before it are left) | none |

What it takes without refusing:

- Old files already in an existing `--out` directory are left there.
- `fast_v` is never read: a supplies file whose `fast_v` is `"x"` is taken, exit 0, though the gate's form above
  shows `fast_v`.
- A supplies file with no `kit` key is taken, exit 0.
- sky130A's `resistor_instances` is never read: its resistor count comes from its one width.
- No least width of the resistor is checked.

The rest runs ngspice inside the image (`env/run`):

- `measure.py` and `fixpoint.py` measure the figures in `figures.json`.
- `cannot_see.py` makes the runs gate F1 does not make.
- `runs/` holds the design search.

## The stage

There is one subcircuit, `ring_stage inp inn outp outn vdd vss vctl`, used for all four stages:

| Devices | What they are |
|---|---|
| M1, M2 | The NMOS pair, `inp` and `inn` driving `outn` and `outp` |
| M3 | The tail, an NMOS with its gate on `vdd` |
| R1, R2 | `rppd` resistors from `vdd` to each output |
| P1, P2 | PMOS beside each resistor, gate on `vctl`, source on `vdd` |
| L1, L2 | A cross-coupled NMOS pair across the outputs |
| L3 | The latch's tail, an NMOS with its gate on `vctl` |

The frequency falls as `vctl` rises, and the control works in two parts:

- **The low part, PMOS on.** At `vctl` = 0 the PMOS are fully on, the load is lowest and the ring is fastest. As
  `vctl` rises the PMOS turn off and the load rises to the resistor's.
- **The high part, latch on.** From about the NMOS threshold up, the latch's current takes the place of a share of
  the load's conductance, and the ring slows further.

Each transistor is six instances of four fingers. Each resistor is two instances (sky130A: 30, of its one width).
Every transistor's length is the kit's shortest: 0.13 um on SG13G2, 0.15 um on sky130A.

Why a resistor load and not the stub's PMOS load: the frequency is set mostly by R C, and the resistor's mismatch
is small and falls with area. The spacing under mismatch therefore falls with the stage's width, about as
1/sqrt(W_pair) (see "The stub and this ring" below). A PMOS load's conductance carries the transistor's length
error directly.

## The method: from the gate delay to the stage delay

The method takes the profile's slow gate delay and supply, and the figures `figures.json` measured on this stage
for this kit at this supply. Without those figures it refuses.

- **At the stock profile it restates the measured stage.** kappa was measured against a rho built from the same
  gate delay, so the prediction is the measured stage's figures put through the steps below. It is not an
  independent forecast.
- **From another profile only two things move:** the resistor's length and the prediction. Every other size is a
  fixed share of W_pair or a figure of `figures.json`.

Each step is a line of `ring.py`'s `size()`. `python3 -I -B cells/ring/steps.py --profile P --supply V` prints each
one with its value and its line, which it finds in `ring.py` by the line's text.

| Step | `ring.py` line | Why |
|---|---|---|
| tau_g = `gate_delay_ps` at the slow corner | 93 | The profile's fan-out-of-four delay of the reference inverter |
| V_g = the slow corner's supply | 94 | The supply at which tau_g was measured |
| rho = 2 V_g / tau_g | 117 | The reference inverter's current per farad of its own input: in one tau_g it moves its four loads (4 C_inv) through half its supply, so I tau_g = 4 C_inv V_g / 2 |
| C_in = c_in W_pair | 108 | One stage input, measured as the gate measures it on a stage's p input only: the charge through a zero-volt source in series with stages 1 to 3's p inputs (`ringsim.charge_cin`; the gate's `check.py` line 1064 reads `i(vamp%d)` alone) |
| I_t = kappa rho C_in | 118 | A figure of the method, not a current that any size or node is set to. kappa is the tail's current at the stage's balance point over rho C_in, measured on this stage at the stock profile, so at that profile I_t is the measured stage's current. In the circuit the tail M3 is a fixed share (1.5) of W_pair with its gate on `vdd` (`ring.py`'s widths, and M3's line in `netlist()`): it carries what the kit's devices carry at that supply, whatever the profile says. The method takes the kit's strengths to follow its gate delay; the circuit follows the kit (below) |
| R_top = 2 A / (gm_over_i I_t) | 119 | The load at the top of the control (vctl = 0), for a gain A = gm R_top with gm = gm_over_i I_t / 2 |
| t_s = (pi/4) (4 + gamma) C_in R_top | 120 | Four single-pole stages oscillate where each turns the phase 45 degrees: omega R C = 1, so the period is 2 pi R C, eight stage delays. The node holds the gate's four loads and the stage's own gamma C_in |
| f = 1000 / (8 t_s) | 121 | The prediction (GHz from ps) |
| R = R_top / (1 - phi) | 122 | The resistor: the PMOS carries the share phi of the load's conductance at the top |
| W_p = phi / (R_top g_p rho) | 123 | The PMOS width that carries it. g_p, its conductance per um, is held against rho like kappa |
| l_R = (R w_R - r_end) / r_sq | 136 | The resistor's length at width w_R = rw_per_um W_pair (sky130A: a whole number of 0.35 um resistors, line 132) |

Every other width is a fixed share of W_pair. Put together, the stage delay is the gate delay times a figure that
holds no size:

    t_s / tau_g = (pi/4) (4 + gamma) A / (gm_over_i kappa V_g)

On SG13G2 this is 0.586580 at 0.9 V and 0.344106 at 1.2 V (`steps.py`).

**When the profile's gate delay moves by k**, rho moves by 1/k, and the method takes I_t and g_p to move with it at
the same sizes. In its arithmetic the gain at the top (gm R_top) and the swing (I_t R_top) stay as they were:

- R_top and R move by k;
- t_s and the prediction's period move by k;
- W_p stays the same;
- l_R becomes (k R w_R - r_end) / r_sq.

So check 5c's profile (every delay times 1.5) gets a longer resistor and a slower prediction. The chain delay
moves nothing (test `Method`).

**What the circuit does instead.** In the netlist only the resistor's length moves, and the tail, its gate on `vdd`,
carries what the kit's devices carry. The table is for every gate delay times 1.5, at the slow corner on 0.9 V,
loaded with four stage inputs a phase, at vctl 0. It comes from `cannot_see.py scaled`, from a copy of commit
25ab47c:

| | Stock profile | Gate delays times 1.5 |
|---|---|---|
| The method's I_t, four stages | 31.93 mA | 21.29 mA (times 1/1.5) |
| Simulated supply current | 38.33 mA | 34.55 mA (9.9 % less) |
| Resistor | l 3.94 um, 68.17 ohm | l 6.015 um, 102.26 ohm |
| Differential swing | 0.776 V | 1.136 V |
| Predicted | 2.2041 GHz | 1.4694 GHz |
| Simulated | 2.1043 GHz | 1.5335 GHz, 4.4 % above the prediction |

The resistor, half as long again, carries nearly the same current, so the swing rose by 46 %. The gain was not
measured. At the stock profile I_t and the supply current differ as well: I_t is the tail's current at the DC
balance point, and `measure.py` (from the same copy) saw 8.007 mA a stage there against 9.583 mA a stage in the
running ring.

**The figures the steps use.** c_in, gamma, kappa, gm_over_i and g_p are measured on the stage that the method
sizes (`measure.py`, "The data file" below). A and phi are design figures. The method is therefore honest only
while the kit's devices scale the way its gate delay does. A profile whose delay changes alone gets sizes that
follow the method, and a ring that does not follow the prediction. In the same run (`cannot_see.py scaled`):

- **Gate delays times 1.5:** predicted 1.4694 GHz, simulated 1.5335 GHz (+4.4 %).
- **Gate delays times 0.67:** the generator wrote, with exit 0, a stage whose resistor is l 2.57 um, predicted
  3.2898 GHz. Loaded, at vctl 0, it does not oscillate: from the run's kick, its differential swing falls to
  0.003 V. Its control oscillates (a swing of at least 0.36 V, 0.4 of the supply) only from vctl 0.225 V up, at
  2.556 GHz there, falling to 1.463 GHz at vctl 0.9 V.

**A limit:** the generator can write, with exit 0, a ring that does not run.

### How far the measured frequency fell from the prediction

The prediction is the frequency at the top of the control, with four loads a phase, at the slow corner. Gate F1
measured the SG13G2 rows on commits cc7e9bf and 9a1bb6e, which write the same stage, and the sky130A row on 9a1bb6e.

| Option | Predicted | Measured (gate F1, check 1) | Difference |
|---|---|---|---|
| core_regulated, 0.9 V | 2.204 GHz (56.71 ps) | 2.104 GHz | measured 4.5 % below |
| io_regulated, 1.2 V | 3.757 GHz (33.27 ps) | 3.653 GHz | measured 2.8 % below |
| sky130A kit_corners, 1.6 V | 3.596 GHz (34.76 ps) | 3.445 GHz (report 7, on commit 9a1bb6e) | measured 4.2 % below |

The cause, as I read it (believed, not measured apart), is the step from the small-signal model to the ring as it
runs:

- At the top of the control the stage's gain is 1.55, above the sqrt(2) that four stages need. The ring therefore
  limits: its swing is 0.78 V differential at 0.9 V, against the 0.36 V the gate counts as oscillating.
- Each stage switches its tail current rather than turning the phase by 45 degrees in the linear region, and a
  limiting stage is slower than the linear estimate.
- What the runs do show: the gate's C_in and `measure.py`'s agree (223.05 fF and 223.03 fF), so the input does not
  cause the difference.
  `measure.py` saw the same gap on the ring alone at pass 3: 2.198 GHz predicted against 2.098 GHz.

No factor is fitted to close the gap.

## The data file: `figures.json`

It holds every figure the generator needs that the profile does not give, each with its source.

- **"Measured"** means `fixpoint.py`. It runs `measure.py` on the stage the figures size and puts the figures it
  measured in. It does that `--passes` times (default 2) and stops: it does not test whether the figures have
  stopped moving. They still move a little at every pass (below).
- **"Kit"** means a file of the kit, read as text in the image (`runs/kit_grep.py`, `runs/kit_wmin.py`).

### SG13G2 (`ihp-sg13g2`)

| Figure | Value | Source |
|---|---|---|
| netlist unit, fingers, resistor | `u`, `ng`, `rppd` | gate F1's README, "What a stage netlist may hold" |
| measured_on | `sg13_lv_nmos`, `sg13_lv_pmos` | the models every measured and design figure was measured on (the profile's `inverter_nmos` and `inverter_pmos`); a profile naming others is refused |
| mos.l_min_um | 0.13 | kit: `libs.tech/klayout/tech/drc/rule_decks/sg13g2_tech_default.json` line 68, `"Gat_a": 0.13` (rule Gat.a) |
| mos.w_min_um | 0.15 | kit: `libs.tech/ngspice/models/sg13g2_moslv_mod.lib` line 67, `wmin=0.15e-6` |
| resistor.r_sq_ohm | 295.408 | measured: `measure.py` DC at w 2 um, l 2 and 6 um (327.151 and 917.967 ohm), slow corner |
| resistor.r_end_ohm_um | 63.485 | measured, the same two runs |
| resistor.l_min_um | 0.5 | kit: `libs.tech/ngspice/models/resistors_mod.lib` line 182, rppd's default `l=0.5e-6` |
| design.w_pair_um | 144 | design, for the spacing under mismatch (below) |
| design.tail_per_pair | 1.5 | design (`runs/v1.json` to `v4.json`) |
| design.latch_per_pair | 0.75 | design (`runs/v3s.json`, `v3f.json`, `v4.json`) |
| design.latch_tail_per_pair | 0.5 | design, as above |
| design.rw_per_um | 0.125 | design: twice the resistor's area moved the pooled sd only from 0.00077 to 0.00072 turn (`runs/v6.json`) |
| design.gain_top (A) | 1.546631 | design: measured on the stage found by hand, set by `fixpoint.py --set-design 0.9`; above sqrt(2) |
| design.pmos_share_top (phi) | 0.326195 | design: the same way |
| design.instances, fingers, resistor_instances | 6, 4, 2 | design: the kit draws each instance's w and l errors on its own (`sg13g2_moslv_mod_mismatch.lib` lines 78-79 and 91-92). Check 4's pass is a pass on devices split six ways (each transistor six instances, each resistor two), which the owner accepted on 2026-12-24 in the words "Accept, loudly" (the head of this README, and the row "Mismatch beyond the model" below) |
| at_supply 0.9: c_in_ff_per_um | 1.548932 | measured, `fixpoint.py` pass 3 |
| at_supply 0.9: gamma | 3.047891 | measured |
| at_supply 0.9: kappa | 1.602010 | measured |
| at_supply 0.9: gm_over_i_per_v | 8.435667 | measured |
| at_supply 0.9: g_p_over_rho_ff_per_v_um | 8.774362 | measured |
| at_supply 1.2: c_in_ff_per_um | 1.643278 | measured, pass 6 |
| at_supply 1.2: gamma | 3.005553 | measured |
| at_supply 1.2: kappa | 4.361639 | measured |
| at_supply 1.2: gm_over_i_per_v | 5.249928 | measured |
| at_supply 1.2: g_p_over_rho_ff_per_v_um | 13.811381 | measured |

**How each figure is measured** (`measure.py`, whose docstring holds the same):

- **c_in** is measured as the gate measures it, on the p inputs only: charge in the unloaded ring, at the highest
  control point that oscillates.
- **gamma** = 4 T0 / (T4 - T0), from the periods unloaded (T0) and with four loads (T4) at vctl 0.
- **kappa** is the tail current at the stage's balance point, against rho C_in.
- **gm_over_i** = A / (V - V_out,cm), from a DC copy of the stage at its balance point, its inputs 0.5 mV either
  side.
- **g_p** is the PMOS's conductance at vctl 0 with its drain at the output's common mode.

**How many passes, and how far the last one moved the figures.** The figures depend a little on the sizes they
set, and `fixpoint.py` stops after its passes, not at a fixed point. The figures in `figures.json` come from these
passes:

- 0.9 V: pass 3, one run of three passes.
- 1.2 V: pass 6, two runs of three, the second started from the first's figures. Over the six passes the
  resistor's length went 2.93, 2.44, 2.25, 2.16, 2.12 and 2.10 um.
- sky130A at 1.6 V: pass 5, runs of three and two.

The last pass moved them as in the table. Each figure is that pass's value against the pass before. The two
frequencies are those of the stage each of the two passes measured.

| Figure | 0.9 V, pass 3 | 1.2 V, pass 6 | sky130A, pass 5 |
|---|---|---|---|
| c_in | -0.005 % | -0.018 % | -0.025 % |
| gamma | +0.054 % | +0.096 % | +0.021 % |
| kappa | +0.499 % | +0.638 % | +0.295 % |
| gm_over_i | -0.174 % | -0.309 % | -0.229 % |
| g_p | -0.024 % | -0.006 % | +0.020 % |
| predicted | 2.1894 to 2.1975 GHz | 3.7209 to 3.7466 GHz | 3.5863 to 3.5945 GHz |
| measured | 2.0886 to 2.0984 GHz | 3.6155 to 3.6391 GHz | 3.4331 to 3.4453 GHz |

These figures are from the writer's kept outputs of `fixpoint.py --passes 3` (and `--passes 2`). They are not in
the tree, and the runs started from figures that the tree no longer holds.

A further pass would still move them. One more run of `measure.py --kit ihp-sg13g2 --supply 0.9` (and `1.2`), from
a copy of commit 25ab47c, on the stage the tree's figures size, moved:

- kappa by +0.31 % at 0.9 V and +0.35 % at 1.2 V;
- gm_over_i by -0.09 % and -0.19 %;
- the other figures by less than 0.05 %.

That stage measured 2.1043 and 3.6529 GHz, against the predictions 2.2041 and 3.7573.

### sky130A

| Figure | Value | Source |
|---|---|---|
| netlist unit, fingers, resistor | none (sizes in um), `nf`, `sky130_fd_pr__res_high_po_0p35` | gate F1's README |
| measured_on | `sky130_fd_pr__nfet_01v8`, `sky130_fd_pr__pfet_01v8_hvt` | as SG13G2's |
| mos.l_min_um | 0.15 | kit: `libs.ref/sky130_fd_pr/spice/sky130_fd_pr__nfet_01v8.pm3.spice` line 43, `lmin = 1.45e-07 lmax = 1.55e-07` |
| mos.w_min_um | 0.359 | kit: the same file, line 14493, the narrowest bin `wmin = 3.59e-07` (`pfet_01v8_hvt`'s, line 15575, the same) |
| resistor.w_fixed_um | 0.35 | kit: `sky130_fd_pr__res_high_po_0p35.model.spice` line 26, `w = 0.350` |
| resistor.r_sq_ohm, r_end_ohm_um | 404.283, 227.875 | measured: DC at w 0.35 um, l 2 and 6 um |
| resistor.l_min_um | 0.5 | this generator's own bound |
| design.rw_per_um | 0.0729 | design: 30 resistors of 0.35 um a side at 144 um |
| the other design figures | as SG13G2's | not searched on sky130A, which gate F1 only reports |
| at_supply 1.6: c_in, gamma, kappa, gm_over_i, g_p | 1.497122 fF/um, 2.852190, 4.815457, 4.274072 /V, 5.723142 fF/(V um) | measured, `fixpoint.py` pass 5 |

`runs/sky_bins.py` ran sky130A's nfet and pfet at widths of 5 to 40 um and nf 1 to 8, and none fell between bins.

## The tests (`tests/test_ring.py`)

They need no simulator. They do not hold `steps.py`, `cannot_see.py` or `ringsim.py`: no test reads them, and a
break of any of them passes the tests. `gates/run` does not run `cells/ring/tests` (a follow-up of the lead's).

| Test | What it holds |
|---|---|
| `Method.test_a_slower_gate_scales_the_load_and_the_prediction` | Gate delays times k in a copy of the profile, at 0.9 and 1.2 V, for k = 1.5 and 0.8. It checks that I_t moves by 1/k, R_top, R and t_s by k, and W_p by 1; that l_R = (R w_R - r_end)/r_sq; and that w_R, W_pair, the tail and latch widths, l, the instances, the fingers and the resistor's instances do not move |
| `Method.test_the_steps_by_hand` | The steps redone in the test from the profile and the data file, at 0.9 and 1.2 V: t_s, R and W_p |
| `Method.test_the_netlist_moves_with_the_gate_delay_and_not_with_the_chain_delay` | Gate delays times 1.5 change the resistors' lines and not the PMOS's; chain delays times 1.5 change no line |
| `Units.test_sg13g2_in_metres` | Every SG13G2 width and length lies between 1e-7 and 1e-4 m. A size written in um without its `u` reads 1e6 too big. The pair's width is W_pair / 6 um, its length 0.13e-6 m |
| `Units.test_sky130a_in_micrometres` | Every sky130A size is a plain number between 0.1 and 100. A size in metres reads 1e6 too small. The pair's width is W_pair / 6, its length 0.15 |
| `Refusals.test_an_unknown_kit` | A profile and supplies for `gf180mcuD`: exit 2, the kit named, nothing written |
| `Refusals.test_a_missing_gate_delay` | `gate_delay_ps.slow` deleted: exit 2, `gate_delay_ps` and `slow` named |
| `Refusals.test_a_missing_device` | `devices.inverter_pmos` deleted: exit 2, named |
| `Refusals.test_an_option_it_cannot_size` | An option at 1.05 V, which has no figures: exit 2, `1.05 V` and "cannot be sized" |
| `Refusals.test_no_options` | An empty options object: exit 2, "names no options" |
| `Refusals.test_out_naming_a_file` | `--out` naming an existing file: exit 2, "names a file", no traceback, the file unchanged |
| `Refusals.test_out_that_cannot_be_made` | `--out` under a regular file: exit 2, "cannot be made", no traceback, nothing written, the file unchanged |
| `Refusals.test_out_holding_a_directory_named_like_an_output` | `--out` holding a directory `ring_stage.io_regulated.spice`: exit 2, "which is not a file", no traceback, nothing else written |
| `Refusals.test_the_supplies_file` | Eight supplies files, each refused with exit 2, nothing written, and its words named: a key twice; no such file; not JSON; another kit; the option name `Core-Reg`; two options, neither claimed; `slow_v` a string; no `slow_v` |
| `Refusals.test_figures_it_cannot_use` | Copies of the figures with kappa missing, kappa a string, phi 1 and no `measured_on`: each refused, its figure named |
| `Refusals.test_models_other_than_the_measured_ones` | The profile's `inverter_nmos` as `sg13_hv_nmos`, `SG13_LV_NMOS` and `sg13_lv_nmos_x`, its `inverter_pmos` as `sg13_hv_pmos`, and sky130A's `inverter_nmos` as `sky130_fd_pr__nfet_g5v0d10v5`: exit 2, the role, the model and "measured on" named, nothing written |
| `Refusals.test_a_count_that_is_not_whole` | instances, fingers or resistor_instances 2.5 or 0.5 ("not a whole number"), or 0, -1, `"6"` or `true` ("not a positive number"): refused, the figure named |
| `Refusals.test_the_bare_run_writes_both_options` | Run as the gate runs it (bare environment, no `PDK_ROOT`, a copy of the profile under another name): exit 0 and exactly the three files |
| `Bounds.test_the_supply_within_1_mv` | The cases in the next table; each refusal names the supply asked for and the supplies measured |
| `Bounds.test_the_resistor_at_its_shortest` | The cases in the next table, on both kits; each refusal names the supply and the bound |
| `Bounds.test_the_narrowest_finger_of_every_device` | The cases in the next table, for each of the five transistor widths on both kits; each refusal names the device, the supply and the kit's narrowest finger |
| `Connections.test_nodes_models_counts_and_widths` | Each device line of both kits' stages against a table written in the test as numbers, none read from `ring.py` or `figures.json`: its nodes in order, its model, its instances (six a transistor; two a resistor on SG13G2, 30 on sky130A), its fingers, its width an instance (pair 24, tail 36, latch 18, latch tail 12 um; resistor 9 um on SG13G2, 0.35 on sky130A; the PMOS 6.04 um on SG13G2, 13.625 on sky130A) and its length (0.13 um, sky130A 0.15; the resistor 3.94 um on SG13G2, 0.59 on sky130A). The PMOS's width and the resistor's length are the method's at the stock profile, written in as numbers, so a change of the method or of the figures that moves them fails this test |
| `Order.test_the_narrowest_device_named_first` | Every device below the narrowest finger, on both kits: the refusal names the narrowest device (the PMOS on SG13G2, the latch's tail on sky130A), not the first in name order |
| `Prediction.test_form_and_arithmetic` | Exactly the two keys and three per option, f = 1000/(8 t) within 1e-4, t the method's stage delay, `from` naming `gate_delay_ps`, `core_regulated` claimed |
| `Prediction.test_one_option_is_claimed` | sky130A's one option, `kit_corners`, claimed |
| `Screen.test_a_character_the_screen_refuses` | A resistor model named `rp(pd)`: `ring.netlist` refuses, "characters the gate's screen refuses" |
| `Screen.test_lines_devices_and_parameters` | In every stage written for both kits: only the characters gate F1's README allows (the test's own set), no `mm_ok`, first line the `.subckt` with the seven ports, last line `.ends`, every other line a device whose model is one of a fixed list of names held in the test (each kit's two transistors and its resistor), with only `w l ng` (SG13G2) or `w l nf` (sky130A) |

The cases of the tests that walk a list, one per row, on SG13G2 at 0.9 V unless named:

| Test | Case | Expected |
|---|---|---|
| supply within 1 mV | 0.9 V | sized |
| | 0.8995 V | sized |
| | 0.9005 V | sized |
| | 0.8985 V | refused, "0.8985 V" and "0.9, 1.2 V" named |
| | 0.9015 V | refused, as above |
| | 0.898 V | refused |
| | 0.902 V | refused |
| | 1.2 V | sized |
| | 1.1995 V | sized |
| | 1.2005 V | sized |
| | 1.1985 V | refused |
| | 1.2015 V | refused |
| | 1.198 V | refused |
| | 1.202 V | refused |
| resistor at its shortest, SG13G2 at 0.9 V and sky130A at 1.6 V: gate delays times k0 (where l_R reaches 0.5 um) times | 1.05 | sized, l_R at least 0.5 um |
| | 1.001 | sized, l_R at least 0.5 um |
| | 0.999 | refused, "resistor comes out", the supply and "below the 0.5 um" named |
| | 0.95 | refused |
| narrowest finger, SG13G2 at 0.9 V and sky130A at 1.6 V, for each of W_pair, the tail, the latch, the latch's tail and the PMOS: a copy of the figures that puts that device alone at f times the kit's narrowest finger (0.15 um; sky130A 0.359 um) and every other at three times it or more, f = | 1.05 | sized, the device at f times the bound, every other at least 2.9 times |
| | 1.001 | sized |
| | 0.999 | refused, the device, the supply and the bound named |
| | 0.95 | refused |
| units: each device line of the core stage | M1, M2 (pair, 24 um), M3 (tail, 36 um), P1, P2 (6.04 um), L1, L2 (18 um), L3 (12 um), each with l 0.13 um; R1, R2 (w 9 um, l 3.94 um) | each between 1e-7 and 1e-4 m |
| units: each device line of the sky130A stage | M1, M2 (24), M3 (36), P1, P2 (13.625), L1, L2 (18), L3 (12), each with l 0.15; R1, R2 (w 0.35, l 0.59), 30 instances a side | each between 0.1 and 100 |
| method: scales | k = 1.5 and 0.8, each at 0.9 and 1.2 V | as above |

### The breaks (`tests/breaks.py`)

Each break is applied to a fresh copy of `spec/`, `profiles/` and `cells/ring/`, the last without `gate/` and `runs/`
(as `breaks.py` says), and the tests are run on the copy. The copy with no break passes. How a break is counted:

- **Caught:** a named test fails (a FAIL or ERROR line). Any test counts. The test the break was meant for need not
  be the one that fails: it is only noted, in the table's third column, and the last column lists every test that
  failed. In the run below each break's meant test is among its failures.
- **Missed:** a non-zero exit with no FAIL or ERROR line, for example a break that stops the module importing.

| Break | What it changes | Meant for | Caught | Failing tests |
|---|---|---|---|---|
| 1 | the method: rho no longer from the profile's gate delay | `Method` | yes | `Bounds.test_the_narrowest_finger_of_every_device`, `Bounds.test_the_resistor_at_its_shortest`, `Connections.test_nodes_models_counts_and_widths`, `Method.test_a_slower_gate_scales_the_load_and_the_prediction`, `Method.test_the_netlist_moves_with_the_gate_delay_and_not_with_the_chain_delay`, `Method.test_the_steps_by_hand`, `Order.test_the_narrowest_device_named_first`, `Prediction.test_one_option_is_claimed`, `Screen.test_lines_devices_and_parameters`, `Units.test_sky130a_in_micrometres` |
| 2 | the method: the node's four stage inputs counted as three | `Method.test_the_steps_by_hand` | yes | `Method.test_the_steps_by_hand` |
| 3 | the method: the resistor's length from R_top in place of R | `Method.test_a_slower_gate_scales_the_load_and_the_prediction` | yes | `Bounds.test_the_narrowest_finger_of_every_device`, `Bounds.test_the_resistor_at_its_shortest`, `Connections.test_nodes_models_counts_and_widths`, `Method.test_a_slower_gate_scales_the_load_and_the_prediction`, `Order.test_the_narrowest_device_named_first`, `Prediction.test_one_option_is_claimed`, `Screen.test_lines_devices_and_parameters`, `Units.test_sky130a_in_micrometres` |
| 4 | the method: the chain delay in place of the gate delay | `Method.test_the_netlist_moves_with_the_gate_delay_and_not_with_the_chain_delay` | yes | `Bounds.test_the_resistor_at_its_shortest`, `Connections.test_nodes_models_counts_and_widths`, `Method.test_a_slower_gate_scales_the_load_and_the_prediction`, `Method.test_the_netlist_moves_with_the_gate_delay_and_not_with_the_chain_delay`, `Method.test_the_steps_by_hand` |
| 5 | units: SG13G2 written without the u (metres read as micrometres) | `Units.test_sg13g2_in_metres` | yes | `Connections.test_nodes_models_counts_and_widths`, `Units.test_sg13g2_in_metres` |
| 6 | units: sky130A written with a u | `Units.test_sky130a_in_micrometres` | yes | `Connections.test_nodes_models_counts_and_widths`, `Units.test_sky130a_in_micrometres` |
| 7 | units: sky130A written in metres (a slip of 1e6) | `Units.test_sky130a_in_micrometres` | yes | `Connections.test_nodes_models_counts_and_widths`, `Units.test_sky130a_in_micrometres` |
| 8 | refusal: an unknown kit sized as SG13G2 | `Refusals.test_an_unknown_kit` | yes | `Refusals.test_an_unknown_kit` |
| 9 | refusal: a profile that does not load replaced by the stock SG13G2 profile | `Refusals.test_a_missing_gate_delay` | yes | `Refusals.test_a_missing_gate_delay` |
| 10 | refusal: a missing PMOS given a default model | `Refusals.test_a_missing_device` | yes | `Refusals.test_a_missing_device` |
| 11 | refusal: a supply with no figures sized from the nearest one | `Refusals.test_an_option_it_cannot_size` | yes | `Bounds.test_the_supply_within_1_mv`, `Refusals.test_an_option_it_cannot_size` |
| 12 | refusal: no options read as core_regulated at 0.9 V | `Refusals.test_no_options` | yes | `Refusals.test_no_options` |
| 13 | a bare environment: the generator reads PDK_ROOT | `Refusals.test_the_bare_run_writes_both_options` | yes | `Refusals.test_a_missing_device`, `Refusals.test_an_option_it_cannot_size`, `Refusals.test_an_unknown_kit`, `Refusals.test_models_other_than_the_measured_ones`, `Refusals.test_no_options`, `Refusals.test_out_holding_a_directory_named_like_an_output`, `Refusals.test_out_naming_a_file`, `Refusals.test_out_that_cannot_be_made`, `Refusals.test_the_bare_run_writes_both_options`, `Refusals.test_the_supplies_file` |
| 14 | bound: a supply 2 mV from the figures' taken as theirs | `Bounds.test_the_supply_within_1_mv` | yes | `Bounds.test_the_supply_within_1_mv` |
| 15 | bound: the resistor's shortest length not checked | `Bounds.test_the_resistor_at_its_shortest` | yes | `Bounds.test_the_resistor_at_its_shortest` |
| 16 | bound: the narrowest finger not checked | `Bounds.test_the_narrowest_finger_of_every_device` | yes | `Bounds.test_the_narrowest_finger_of_every_device` |
| 17 | the prediction: f = 1000 / (7 t) | `Prediction.test_form_and_arithmetic` | yes | `Prediction.test_form_and_arithmetic` |
| 18 | the prediction: io_regulated claimed first | `Prediction.test_form_and_arithmetic` | yes | `Prediction.test_form_and_arithmetic` |
| 19 | the screen: mm_ok=1 on every transistor | `Screen` | yes | `Screen.test_lines_devices_and_parameters` |
| 20 | the screen: a .param line in the subcircuit | `Screen` | yes | `Screen.test_lines_devices_and_parameters` |
| 21 | the screen: parentheses in a comment, and ring.py's own set widened to let them by | `Screen` | yes | `Screen.test_a_character_the_screen_refuses`, `Screen.test_lines_devices_and_parameters` |
| 22 | the netlist: the tail at the pair's width | `Connections` | yes | `Connections.test_nodes_models_counts_and_widths` |
| 23 | the netlist: P1's gate on vss | `Connections` | yes | `Connections.test_nodes_models_counts_and_widths` |
| 24 | the netlist: L1 not cross-coupled (its gate on its own drain) | `Connections` | yes | `Connections.test_nodes_models_counts_and_widths` |
| 25 | the netlist: each resistor instance at the whole width | `Connections` | yes | `Connections.test_nodes_models_counts_and_widths` |
| 26 | the netlist: L3's gate on vdd | `Connections` | yes | `Connections.test_nodes_models_counts_and_widths` |
| 27 | bound: a supply 1.9 mV from the figures' taken as theirs | `Bounds.test_the_supply_within_1_mv` | yes | `Bounds.test_the_supply_within_1_mv` |
| 28 | bound: sky130A's resistor length not checked | `Bounds.test_the_resistor_at_its_shortest` | yes | `Bounds.test_the_resistor_at_its_shortest` |
| 29 | bound: the pair's fingers not checked (never the narrowest device) | `Bounds.test_the_narrowest_finger_of_every_device` | yes | `Bounds.test_the_narrowest_finger_of_every_device` |
| 30 | bound: sky130A's latch tail's fingers not checked | `Bounds.test_the_narrowest_finger_of_every_device` | yes | `Bounds.test_the_narrowest_finger_of_every_device`, `Order.test_the_narrowest_device_named_first` |
| 31 | the method: the resistor's instances moved with the gate delay | `Method.test_a_slower_gate_scales_the_load_and_the_prediction` | yes | `Method.test_a_slower_gate_scales_the_load_and_the_prediction`, `Method.test_the_netlist_moves_with_the_gate_delay_and_not_with_the_chain_delay` |
| 32 | refusal message: the supply asked for, rounded to 10 mV | `Bounds.test_the_supply_within_1_mv` | yes | `Bounds.test_the_supply_within_1_mv` |
| 33 | refusal message: the supplies measured not named | `Bounds.test_the_supply_within_1_mv` | yes | `Bounds.test_the_supply_within_1_mv` |
| 34 | refusal message: the resistor's at the profile's slow supply, not the ring's | `Bounds.test_the_resistor_at_its_shortest` | yes | `Bounds.test_the_resistor_at_its_shortest` |
| 35 | refusal message: the finger's bound given as the finger's width | `Bounds.test_the_narrowest_finger_of_every_device` | yes | `Bounds.test_the_narrowest_finger_of_every_device` |
| 36 | refusal: --out naming a file left to os.makedirs (a traceback, exit 1) | `Refusals.test_out_naming_a_file` | yes | `Refusals.test_out_naming_a_file`, `Refusals.test_out_that_cannot_be_made` |
| 37 | refusal: a profile of other models sized with the measured figures | `Refusals.test_models_other_than_the_measured_ones` | yes | `Refusals.test_models_other_than_the_measured_ones` |
| 38 | refusal: a count of 2.5 cut to 2 | `Refusals.test_a_count_that_is_not_whole` | yes | `Refusals.test_a_count_that_is_not_whole` |
| 39 | refusal: an --out it cannot make left to os.makedirs (a traceback, exit 1) | `Refusals.test_out_that_cannot_be_made` | yes | `Refusals.test_out_that_cannot_be_made` |
| 40 | refusal: a directory named like an output not checked before writing | `Refusals.test_out_holding_a_directory_named_like_an_output` | yes | `Refusals.test_out_holding_a_directory_named_like_an_output` |
| 41 | refusal: a key twice in the supplies file taken (the last one wins) | `Refusals.test_the_supplies_file` | yes | `Refusals.test_the_supplies_file` |
| 42 | refusal: supplies for another kit taken | `Refusals.test_the_supplies_file` | yes | `Refusals.test_the_supplies_file` |
| 43 | refusal: any option name written as a file name | `Refusals.test_the_supplies_file` | yes | `Refusals.test_the_supplies_file` |
| 44 | refusal: two options neither claimed, the first by name claimed | `Refusals.test_the_supplies_file` | yes | `Refusals.test_the_supplies_file` |
| 45 | refusal: phi of 1 let through | `Refusals.test_figures_it_cannot_use` | yes | `Refusals.test_figures_it_cannot_use` |
| 46 | refusal: a count of 0 or less let through | `Refusals.test_a_count_that_is_not_whole` | yes | `Refusals.test_a_count_that_is_not_whole` |
| 47 | refusal: the models compared without case | `Refusals.test_models_other_than_the_measured_ones` | yes | `Refusals.test_models_other_than_the_measured_ones` |
| 48 | refusal: the models compared by prefix | `Refusals.test_models_other_than_the_measured_ones` | yes | `Refusals.test_models_other_than_the_measured_ones` |
| 49 | the screen: ring.py's own check of the characters removed | `Screen.test_a_character_the_screen_refuses` | yes | `Screen.test_a_character_the_screen_refuses` |
| 50 | bound: the finger check in name order, not the narrowest first | `Order.test_the_narrowest_device_named_first` | yes | `Order.test_the_narrowest_device_named_first` |

Caught 50 of 50 (`breaks.py` in the image, from a copy of commit 2c191a8, 99 s). Breaks 22 to 38 are round 2's,
39 to 50 round 4's.

## What the gate cannot see, and what holds it here

From gate F1's README, "What the gate cannot see". Each run below is `cannot_see.py` in the image, output kept by the
writer (not in the tree). The copies they ran from:

- `supply`, `startup` (20 ns), `typical`, `fine` and `spacing`: commit e1ddfd0;
- `duty` and the long start-up: commit 9a1bb6e;
- `scaled` and `window`: commit 25ab47c.

On SG13G2 every commit from cc7e9bf on writes the same stage, byte for byte (`ring_stage.core_regulated.spice`
SHA-256 d2a81fe4...).

| Item | Held by | What it showed |
|---|---|---|
| Start-up from rest | `cannot_see.py startup` | Supply ramped from 0 in 2 ns, no initial condition, control following, at the slow and fast corners, at vctl 0, V/2 and V, with no noise and with small noise currents. Every case oscillates in the eight phases' order (positions within 0.0005 turn of k/8, but for the late case below, which is up to 0.0011 off: 0.0000 0.1245 0.2492 0.3740 0.4989 0.6240 0.7492 0.8745), differential, with the common-mode swing at most 0.127 V against at least 0.776 V differential, and no latched state. One case settles late: at the slow corner, vctl 0, with no noise, the ring starts from rounding alone and its period still spread more than 2 % in the second half of 20 ns. Run for 40 and 80 ns at vctl 0 (`startup --vctl-shares 0 --ns 40`, and `--ns 80`), that case is settled in the second half: 2.104 GHz, period spread 0.0000 over 41 and 83 cycles, positions k/8, as with noise. |
| The typical corner | `cannot_see.py typical` | tt, 27 C: 2.279 to 1.047 GHz at 0.9 V, 2.374 to 1.068 GHz at 1.0 V, from vctl 0 to vctl = V |
| Duty cycle beyond the crossings | `cannot_see.py duty` | At 1.25, 1.5 and 1.62 GHz, slow corner: 0.5000 at every phase without mismatch; 0.4971 to 0.5042 over 12 mismatch seeds |
| The curve between the 13 points | `cannot_see.py fine` | 49 points at each corner: all 49 oscillate, one run, strictly falling, no turn and no hole. Slow 2.104 to 0.9996 GHz; fast 2.647 to 1.135 GHz |
| Spacing between the three frequencies, and at the fast corner | `cannot_see.py spacing` | On devices split six ways (each transistor six instances, each resistor two), nominal spread + 6 sd (12 seeds): slow 1.4 GHz 0.00410 turn, 1.56 GHz 0.00445; fast 1.25 GHz 0.00292, 1.62 GHz 0.00326; against the line's 0.0075. The gate's own figures, on the same split, at 1.25, 1.5 and 1.62 GHz: 0.00364, 0.00416, 0.00448 |
| Supply and substrate noise in time | not held. Only the static sensitivity: `cannot_see.py supply` | vctl held at 1.25 GHz, slow corner: +9.1 % per 100 mV, from 1.134 GHz at 0.8 V to 1.361 GHz at 1.0 V. The tail's gate is on vdd, so the ring needs a quiet regulated supply. The gate's report 7 on this item said the ring does not oscillate at one of its two supplies (4 rising crossings after settling, 5 needed); these runs, 40 ns each, show it oscillating at every step from 0.8 to 1.0 V. `cannot_see.py window --supply-v 0.85 --vctl 0.6863` ran the ring at 0.85 V, vctl held at 0.6863 V, for 8, 16 and 40 ns. It ran at 1.1909 GHz in each. The 8 ns run's last 4 ns held 4 rising crossings of phase 0. In the 40 ns run, a 4 ns window held 4 rising crossings at 380 of its 1601 starting points (every 10 ps from 20 to 36 ns), and 5 at the rest. So a 4 ns window at this frequency can hold 4 crossings while the ring runs. The gate's code shows that report 7's line comes from such a window. It runs the supply sensitivity as two `spacing` jobs (`cells/ring/gate/check.py` lines 2156-2158). A spacing job runs for `spacing.run_ns`, 8.0 ns, and reads after `settle_fraction`, 0.5 (`check.py` lines 1029-1031; `authority.json` lines 50-51), so its last 4 ns (`bench.py` lines 359-360). There it needs `min_cycles` + 1 = 5 rising crossings of phase 0, or the run is taken as not oscillating (`check.py` line 1049; `bench.py` lines 375-377; `authority.json` line 37, `min_cycles` 4). The gate's window is not this parcel's to mend |
| The ring's own noise as it is; flicker; jitter with mismatch, at other frequencies, corners or phases | not held | Check 8 gives 0.0609 ps rms against 0.569 ps, nine times under the line. Nothing here measures the rest |
| The controls at the parcel's density | not held | The gate's 8a ratio on this ring is 1.404, against the limit of 2 (the stub's 1.259) |
| The exact frequencies of the lines | the gate's tuning within 2 % | The ring's control is shallow (-1.7 GHz/V at 1.25 GHz); the gate's tuning landed at 1.247, 1.506 and 1.623 GHz, within 0.4 % |
| The regulator; layout; the interpolator | not held | Schematic only. The stage is large (144 um pair), so wiring will add capacitance and lower the reach: 2.104 GHz is 9.6 % above the line |
| Mismatch beyond the model, and the split into instances | not held: check 4 passes on devices split six ways (each transistor six instances, each resistor two), a pass the owner accepted on 2026-12-24, stated loudly | Each transistor is six instances of four fingers, and each resistor two instances a side. **The stage without the split:** a copy of commit bc31132 with every SG13G2 device one instance of the same total width and fingers (the pair w=144u ng=24, the tail w=216u ng=24, each resistor w=18u), nothing else changed, run through `check.py --only spacing --jobs 3` in the image. It is not the same circuit: at the slow corner its top frequency is 2.278 GHz against 2.104, and its C_in 205.9 fF against 223.1 (the gate's 223.054 fF on the split stage). On that one-instance copy, check 4 passed at 1.25 GHz at look 2 (upper bound 0.00685) and at 1.5 GHz at look 2 (0.00743). It did not pass at 1.62 GHz: 0.00781 against 0.0075, not decided at 50 seeds. On the split stage the gate's upper bounds were 0.00494, 0.00564 and 0.00609. **Why the split is believed honest:** the kit's `libs.tech/ngspice/models/sg13g2_moslv_mod_mismatch.lib` draws w and l once per instance, with a fixed sigma not scaled by size (`dw_mm` and `dl_mm`, lines 78-79 and 91-92 for `sg13_lv_nmos`). It draws delvto and factuo with a sigma over sqrt(m*l*w*1e12) (lines 87-88 and 100-101), and the split does not change those. Six instances make six draws of w and l. The length errors average; each width error, of a fixed size, weighs more on an instance a sixth as wide. On silicon each of a device's 24 gate fingers has its own edges, so six draws are taken to be nearer silicon than one. The PMOS's lines were read too: `sg13_lv_pmos` (from line 155) draws w and l the same way (lines 164-165 and 177-178) and delvto and factuo over the same sqrt (lines 173-174 and 186-187). **This reason covers the transistors only.** The resistors are split too, two instances a side, and each `rppd` instance draws its own three standard normals (`resistors_mod.lib` lines 207-209: `nsmm_rsh`, `nsmm_w`, `nsmm_l`, each `agauss(0, 1, ...)`). The sigmas are `rsh_rppd_mm`, `dw_rppd_mm` and `dl_rppd_mm` (lines 240-242). The `r3_cmc` model scales them by each instance's own size (`libs.tech/verilog-a/r3_cmc/r3_cmc-patched.va` lines 408-410): the width error over sqrt(m*len), the length error over sqrt(m*wid), the sheet resistance over sqrt(m*len*wid). By those lines, two instances in parallel give the same modelled sheet and length mismatch as one of the whole width, and sqrt(2) times its width term. So the resistors' split does not lower their modelled mismatch. Which of that file and `r3_cmc.va` ngspice's model was built from was not read. This is a belief, not measured on silicon. The owner ruled on it on 2026-12-24: asked "Accept the ring's spacing pass on devices split six ways, stated loudly?", the owner answered "Accept, loudly" |
| Checks after the first fail | `--all` was not needed | No check failed, with check 4 passing on devices split six ways (each transistor six instances, each resistor two) |
| FAILs near a line | the figures above | Reach 9.6 % above the line. The band covers 1.25 to 1.62 GHz with margin at both corners. Swing at least 0.776 V against 0.36 V. Spacing at most 0.81 of the line at the upper bound, on devices split six ways (each transistor six instances, each resistor two). That pass rests on the six-way split, which the owner accepted on 2026-12-24 ("Accept, loudly"): on the stage without the split, the upper bound at 1.62 GHz was 0.00781, 1.04 of the line, not decided at 50 seeds (the row "Mismatch beyond the model" above, a copy of commit bc31132). Jitter 0.11 of the line |
| A generator honest only when the profile looks scaled | not held | "The method" above: the strengths are held against rho, so a profile whose delays move without its devices moving gets sizes by the method but not a ring that meets the prediction. Gate delays times 1.5: predicted 1.4694 GHz, simulated 1.5335. Gate delays times 0.67: the generator writes, with exit 0, a stage that does not oscillate at vctl 0 (resistor l 2.57 um): a limit (`cannot_see.py scaled`) |
| The generator's processes | the tests' bare run | `generate.py` and `ring.py` start no process and read no environment variable (neither names `os.environ` or `subprocess`) |

## What nothing holds

- **Layout and its parasitics.** The stage's widths, in all (an instance is a sixth of a transistor's, a half of a
  resistor's) are:
  - the pair, 144 um;
  - the tail, 216 um (36 um an instance);
  - the latch, 108 um;
  - the latch's tail, 72 um;
  - the PMOS, 36.2 um;
  - each resistor, 18 um wide (9 um an instance).

  They will add wiring capacitance. Gate L binds there.
- **Power.** The gate reports 35.2 mW at 1.247 GHz, about 10 mA a stage (tail and latch) at 0.9 V. No line holds it.
- **The other options.**
  - io_regulated: reach 3.653 GHz, but its slow sweep runs only from 3.653 down to 1.768 GHz, so it does not
    cover the band's 1.25 GHz end. It was not designed for.
  - sky130A: reported only, with SG13G2's design shares. Its slow sweep runs from 3.445 down to 1.683 GHz, so it
    does not cover the band's low end either. The gate's sky130A report took most of a full run's 1512 s, against
    453 s without it.
- **A new kit.** The generator sizes only the kits and supplies `figures.json` measures. A new kit needs its
  figures measured first: `measure.py` and `fixpoint.py` in the image, its rows added to `figures.json` by hand, and
  its design figures searched as SG13G2's were (sky130A's were not).
- **The design figures** (A, phi, the width shares, W_pair). They were chosen by the search in `runs/`, whose
  outputs are not in the tree. What holds them now is the gate's run and `cannot_see.py`.

## The stub and this ring

The stub (`gate/stubs/ringstub.py`) is a current-mode stage with symmetric PMOS loads, tuned by its tail. This
ring is a resistor-loaded stage tuned by a PMOS and a latch.

| Point | The stub | This ring | Which is right, and how I know |
|---|---|---|---|
| Spacing against width | Widening the stage 4 and 8 times took the spacing figure only from 0.0131 to 0.0122 and 0.0106 | The pooled sd fell about as 1/sqrt(W_pair): 0.00203, 0.00108, 0.00083 and 0.00077 turn at 16, 48, 80 and 96 um | Both, each for its own stage. The kit draws a length error of fixed size per instance whatever the width, and a PMOS load's conductance carries it directly. This ring's delay is set by a resistor, whose width error falls with width, and by the pair's gm, which enters only through the gain. The mechanism is my reading of the models; the measurements are `runs/spacing.py` on `runs/v5.json` and `v6.json` |
| Reach on 0.9 V | 1.206 GHz (the brief's figure; not rerun here) | 2.104 GHz, check 1 | The stub's figure says nothing of 0.9 V in general: a stage of 0.61 FO4 reaches the line on 0.9 V |
| Direction of tuning | Up with vctl | Down with vctl | The gate allows either |
| Prediction | 0.5 x the slow FO4 (a fitted share) | 0.5866 x tau_g, from measured figures | The measured frequency falls 4.5 % short of mine. The stub's share would predict 2.586 GHz for itself |

## What the ring offers gate F4's seam test

The phase nodes are the stages' `outp` and `outn` (the gate's p_i and n_i). Each node has resistor and PMOS loads
to `vdd`, the pair's drain, and the latch.

At the slow corner on 0.9 V:

| Frequency | Differential swing (peak to peak) | Common mode |
|---|---|---|
| 1.25 GHz | 1.27 V | 0.57 V |
| 1.5 GHz | 1.10 V | 0.60 V |
| 1.62 GHz | 1.01 V | 0.61 V |
| At the top of the control | 0.78 V | 0.67 V |

At the fast corner on 1.0 V, at 1.25 to 1.62 GHz, the swing is 1.67 to 1.54 V and the common mode 0.54 to 0.57 V.

- **Duty.** 0.500 without mismatch.
- **Edge.** The slew at 1.25 GHz is 5.2 mV/ps, single-ended about 0.65 V (check 8's hand-model inputs).
- **Load.** It was designed for 4 stage inputs a phase (892 fF at the slow corner). The load linearity of check 6a
  holds from 4 to 8.

The interpolator's input should take a common mode near 0.55 to 0.65 V and a swing of 1 V or more.

## Files

| File | What it is |
|---|---|
| `generate.py` | The generator |
| `ring.py` | The method and the netlist |
| `figures.json` | The data file |
| `steps.py` | Prints the method's steps |
| `measure.py`, `fixpoint.py` | Measure the data file's figures (in the image) |
| `ringsim.py` | The ngspice harness the runs share (deck, analysis, charge-based C_in) |
| `cannot_see.py` | The runs gate F1 does not make |
| `tests/test_ring.py`, `tests/breaks.py` | The tests and their breaks |
| `runs/` | The design search: `stagex.py` (stage variants), `explore.py` (sweeps), `spacing.py` (mismatch), `kit_grep.py` and `kit_wmin.py` (kit reads), `sky_bins.py`, and the variant files `v1.json` to `v6.json` and `smoke.json` |
