# Parcel R: the generator of the reference circuits

`reference/generator.py` takes the request of gate R and writes the circuits it asks for: the members of
`spec/reference.json` that the file gives to R, and devices of any size of the three kits. The contract is the gate's
README, `reference/gate/README.md`; this file says how the generator works, what it makes for each member and what
the gate measured on it, what its tests hold, and what nothing holds.

Everything runs in the tool image:

    python -I env/run -- python3 -I -B reference/generator.py <request.json> <answer.json>
    python -I env/run -- python3 -I -B reference/gate/check.py                 the gate, on this generator
    python -I env/run -- python3 -I -B reference/tests/run.py                  the tests (61 s)
    python -I env/run -- python3 -I -B reference/tests/run.py --no-simulator   the same, less the one that simulates (28 s)
    python -I env/run -- python3 -I -B reference/tests/breaks.py --jobs 3      breaks the generator on purpose (29 minutes for 125)
    python -I env/run -- python3 -I -B reference/variations.py devices|ring    the tables of "Three figures" (86 s and 11 minutes)

The times are of single runs on aibox on 2026-12-21. For the tests and the breaks, the load average over one minute, read at
the start and at the end of each run, was between 12.65 and 18.50; for `variations.py` it was not read.

The one command, `gates/run`, runs the gate and the gate's own tests. It does not run the tests of this directory.

## The files

| file | what it holds |
|---|---|
| `generator.py` | the program: the request and the answer, and the steps from a circuit to its netlist |
| `rows.py` | the reader of a row's words: what is to be made |
| `kitbook.py` | what is particular to a kit, one entry of `BOOK` a kit, and the readers of the kits' own files |
| `choices.json` | the two figures the rows leave to the gate's writer |
| `variations.py` | the runs behind "Three figures far from the measured ones"; it judges nothing |
| `tests/` | the tests, and the harness that breaks the generator |

## The steps

The same functions run for a named member, for a device the gate draws and for a size nobody listed. Only step 1
differs: a member's figures are read out of its row, a drawn device's out of the request.

1. **What is to be made** (`rows.py`, `Rows.circuit`; `generator.py`, `drawn_circuit`). One `Circuit`: its shape (one
   device, a resistor, pairs, a ring), the kind, W and L, the fingers, the bias from the source, the temperature.
2. **The kit** (`kitbook.py`, `Kit`): its entry of `BOOK` and its profile, found through `env/kits.json`.
3. **The corner** (`corner_of`): the process section that the kit's profile gives the corner; the supply; the
   circuit's own temperature. A profile's corner also has a supply and a temperature, those of the standard cells'
   timing files (1.6 V and 100 C at sky130A's slow corner). They are not used: the rows' figures are at the nominal
   supply and at 25 or 27 C.
4. **The sizing** (`sized`): the kit's device; one finger's width and the length held to the kit's limits; the
   whole width and the length written in the kit's unit; the fingers written always, also when there is one.
5. **The bias** (`biased`): the drain, the gate, the source and the body, each a voltage of its own.
6. **The netlist** (`device_netlist`, `resistor_netlist`, `pairs_netlist`, `ring_netlist`): each transistor's nodes go
   by the names of its terminals, in the order of the kit's own `.subckt` line. A resistor's go by their order and
   count: the current goes into the first terminal of that line, and the one or two others are at 0 V.

**What it reads, and where each figure comes from.**

| figure | file |
|---|---|
| a member's W, L, kind, bias, current, temperature, stages, fingers | `spec/reference.json`, the row's `made`, `conditions_words` and the first clause of `figure_words` |
| the process section of a corner | the kit's profile, `profiles/<kit>.json`; `sim/kits.py` must know it too |
| the supply | sky130A 1.8 V and ihp-sg13g2 1.2 V: the profile's `core_v`. gf180mcuD 3.3 V: the devices' own name, `nfet_03v3`, since the profile's `core_v` is the 5 V cells' |
| the unit of a size | micrometres where the kit's `all.spice` sets `.option scale=1.0u` (sky130A); else metres, written with `u` |
| a device's terminals and parameters | the `.subckt` line of the kit's model file |
| the least W and L | the kit's layout generator, `<device>_defaults` in its Magic file (`wmin`, `lmin`) |
| the greatest W and L of a device | the kit's model file: the bins' `wmax` and `lmax` (sky130A, gf180mcuD), or the note "Valid range for model" (ihp-sg13g2) |
| a resistor's width where the row gives none (10 um), and its length (10 squares) | `choices.json`, from the table "The writer's choices, entry by entry" of `reference/gate/README.md` |

**The limits**, as the image's files give them, for one finger: sky130A W 0.42 um up to but not including 100, L 0.15
up to but not including 100; gf180mcuD W 0.22 to 100, L 0.28 to 50 (the bins end 0.001 um above); ihp-sg13g2 W 0.15 to
10, L 0.13 to 10, both ends inside. A resistor has a least size and no greatest: the kits' files give none.

**How a row's words are read** (`rows.py`). The reader knows forms of words, and one rule holds them: a figure with its
unit that stands where the reader looks for a thing, and that no form takes, is refused by name and never passed over.
The words of the forms read from `conditions_words` and `figure_words` are read in either case ("Gate and drain at 1.8 V",
"As for the n-device", "About 25 mV"); those of `made`, and units, are not: "One nfet_01v8, ..." is no form, and its row
is refused.

| thing | the forms, with other figures in them | not taken, so refused |
|---|---|---|
| what is made, in `made` | "one low-voltage n-device, W 10 um and L 0.13 um"; "the n-device of the row above"; "a pair of 3.3 V n-devices and a pair of p-devices, each device W 0.44 um and L 0.28 um"; "a ring of 13 inverting stages of low-voltage devices at L 0.45 um, ..."; the resistors' own sentence | anything but the kit's own words for its devices, below, where they stand; another size, or a count of fingers, later in the clause |
| a device's or a pair's bias | "gate and drain at 1.8 V", for any of gate, drain, source and body joined by "and" or by "," with a space after it or none ("gate,drain at 0.9 V"); "1.8 V above the source", or below; "the body at the source"; "at Vdd" with "Vdd taken as 3.3 V" | "Vdd/2", "50 mV", "1.2 to 1.8 V", "bulk at -0.3 V", "gate/drain at 1.8 V", "gate to drain at 1.2 V", "drain/body the source", "gate;drain at 0.9 V", "gate drain at 1.8 V", "gates and the drain at 1.8 V", "drains at 1.8 V", "sources and the body at 0 V"; a gate or a body named where the row states no voltage of it ("gate; drain at 0.9 V", "the body tied to the drain"); anything after the figure that is not the end of its phrase |
| the temperature | "27 C" | "400 K", "85 degrees C", "-40 to 125 C", "at 85", "at about 85", "at ~85", "at (about) 85", "at approx. 85", "at 85 or more", "a temperature of 85", "27 -C", "85- C", "85 --C" |
| a resistor's current and width | "measured at 100 uA"; "5 um wide", which must then be the width that `made` gives | "1 mA", "at a current of 50 uA"; a length in other words ("W = 2 um", "2 um by 20 um", "200 um long", "a 2-um-wide strip", "5-um wide"); a voltage |
| a ring's supply | "from a 1.2 V regulator" | "at 1.5 V", "from a 1.2 V or 1.5 V regulator" |

- The kit's own words for its devices. One device: "nfet_01v8" or "pfet_01v8" on sky130A, "3.3 V n-device" on gf180mcuD,
  "low-voltage n-device" on ihp-sg13g2 (and "p-device"). A pair's devices of one kind: "nfet_01v8 devices", "3.3 V
  n-devices", "low-voltage n-devices"; the second pair may also say "p-devices" alone. A ring's devices of both kinds:
  "nfet_01v8 and pfet_01v8 devices", "3.3 V devices", "low-voltage devices". A refusal names the words wanted.
- The last four are looked for in `conditions_words` and in the first clause of `figure_words`. Two different values for one
  thing, in one text or in the two, are refused. The later clauses of `figure_words` are read by nothing.
- A figure without its unit is refused where it is the first number after the word "at", "temperature" or
  "temperatures", or after "@", in its clause, and where it stands alone in its clause ("stated: 85;"). For this rule a
  clause ends only at a "," or ";". Whatever stands between the word and the number is run over, any words, brackets, a
  full stop and any other mark ("at 85", "at about 85", "at ~85", "at T=85", "at (about) 85", "at about (85)", "at
  approx. 85", "at85", "@ 85", "a temperature of 85"), and so is whatever follows the number ("at 85 or more", "at 25 to
  85 to 125"), unless a unit the reader knows follows it ("at 85 C or more" is read as 85 C). A number without its unit
  that none of those stands before in its clause is passed over ("T=85", "held to 85"). After the word, a unit the
  reader does not know counts as none, and a full stop ends nothing, so honest words are refused there too: "measured at
  1 MHz", "measured at the typical corner on 3 dies", "temperature held for 3 runs", and "27 C, measured at the probe. 3
  runs each", at 'at the probe. 3'.
- A unit of temperature that no form has taken, "C", "K", "F", "degrees", "deg", "Celsius", "centigrade" or "kelvin" in
  either case, or a degree sign, is refused wherever it stands, with a number or without: so are "85 --C", "85 – C" (an
  en dash), "85 celsius" and "85deg", and so are honest words, "a few degrees above room temperature" and "table C of
  the report".
- A unit after a hyphen, with a space or none on either side of it, is seen as one after a space, whatever the unit ("a
  2-um-wide strip", "for the kit's 1.8-V devices", "27-C", "27 -C", "85- C"), and no form takes it, so such a figure is
  refused by name.
- An n-device's voltage may have a sign. A p-device's row and a pair's give magnitudes, turned the way their kind turns
  on, so there a sign is refused, and so is a body that is not said to be above or below the source. A gate or a drain on
  the side that turns the device off is refused for both kinds, unless an n-device's sign says it.
- Three forms of words are excepted, since their figures are of something else. A voltage that opens `figure_words` is
  the row's own result, a threshold or a spread, and no condition ("0.50 V, 0.43 to 0.55" of sg-k-vtn, "0.47 V in
  magnitude" of sg-k-vtp, "about 25 mV for the n pair" of gf-s-match). For a resistor's width (`ASIDE`), "the electrical
  width of poly drawn 0.15 um as 0.094 um" of sky-k-rpoly is the kit's table on the process, and "advise 2 um or wider"
  of sg-k-rppd is advice; neither is a width of the device that is made.
- "As for the n-device" is the nearest n-device row above of the same kit, whatever rows lie between, and "the n-device
  of the row above" the nearest row above, of the same kit, that makes one n-device in its own words ("one ..., W ... and
  L ..."); a row of pairs or a ring is passed over. Either may end its clause with ";" or ".", and "as for the n-device"
  with "," too. Any other "as for" in `conditions_words` ("as for sky-s-idn") refuses the row. A row put in between
  changes what they mean.

**What a row leaves unstated.** Each has one rule. The program prints a `note` line each time it uses one, except for
the fingers:

- the gate: at the supply, the way its kind turns on (sg-k-vtn, sg-k-vtp, gf-s-match; the gate sweeps these itself);
- the body: at the source;
- the temperature: the one temperature the kit's other rows state (gf-s-match 25 C, sg-s-ring 27 C); if they state
  two, the member is refused;
- a resistor's current: the one the set states, gf-k-rpoly's 100 uA;
- a resistor's width and length: `choices.json`;
- a ring's supply: the kit's (no member needs it: sg-s-ring's row states 1.2 V);
- the fingers of a device, and of each device of a pair: one. This has no note.

The drain has no such rule: a row that states none is refused.

**What it refuses**, by name, with every refusal of the request printed, no answer written and exit code 1: a kit,
kind, corner or member it does not know; a member built by X; a size outside the limits, or of no fingers; a figure
missing, unknown, or no number; pairs with no count, with anything beside the count, or counted for a member that is no
pair; a ring of an even count; a row whose figures it cannot read, by the rule above; a source that is not at 0 V; a kit
file that does not hold what it needs; a `choices.json` whose two figures are not numbers; a place where the answer
cannot be written. An answer file that is already there is left as it was, so the caller goes by the exit code. A row of
`spec/reference.json` that lacks one of its six words refuses every request that asks for a member, whichever; a request
of drawn devices alone reads no row.

## The members

Each figure of the last column is the gate's own measurement of this generator's netlist, on aibox on 2026-12-21 with
`--seed 20261213`, on the generator as commit 55647be has it.

The gate holds the figures of the kit tier (`-k-`) to the source's own span, and gf-s-match to a line of its own (20 to
30 mV). Of the other devices of the silicon tier (`-s-`) it asks that the measured figure lies between the slow and
the fast corner's. The ring, and every figure at a second drain voltage, it only reports.

W and L are in um and p-devices' figures are magnitudes. Three figures are the slow, typical and fast corners.
*Assumed* marks a bias or a temperature that the row says is assumed and not the source's; *by the rule*, a temperature
or a current that the row leaves unstated.

| member | circuit | the source's figure | the gate's measurement of it |
|---|---|---|---|
| sky-k-idn | nfet_01v8, W 7 L 0.15; gate and drain 1.8 V, 27 C, both *assumed* | 3.512 mA (3.039 to 3.981) | 3.67621 mA |
| sky-k-idp | pfet_01v8, W 7 L 0.15; gate and drain -1.8 V, 27 C, both *assumed* | 1.347 mA (0.917 to 1.777) | 1.45105 mA |
| sky-k-rpoly | res_generic_po, W 10 L 100; 100 uA *by the rule*; 27 C *assumed* | 48.2 ohm a square (42.2 to 55.8) | 48.3422 ohm a square |
| sky-s-idn | nfet_01v8, W 1.68 L 0.15; gate and drain 1.8 V; 27 C *assumed* | 818.07 uA; at 0.1 V 212.12 uA | 736.95 / 870.535 / 1004.05 uA; at 0.1 V 198.626 / 238.089 / 279.172 uA |
| sky-s-idp | pfet_01v8, W 1.68 L 0.15; gate and drain -1.8 V; 27 C *assumed* | 291.96 uA; at 0.1 V 30.155 uA | 226.642 / 334.519 / 443.611 uA; at 0.1 V 39.6926 / 51.7292 / 64.3087 uA |
| gf-k-idn | nfet_03v3, W 10 L 0.28; gate and drain 3.3 V; 25 C *assumed* | 510 uA/um (430 to 590) | 509.962 uA/um |
| gf-k-idp | pfet_03v3, W 10 L 0.28; gate and drain -3.3 V; 25 C *assumed* | 250 uA/um (210 to 290) | 250.345 uA/um |
| gf-k-rpoly | ppolyf_u, W 5 L 50; 100 uA; 25 C *assumed* | 350 ohm a square (280 to 420) | 356.031 ohm a square |
| gf-s-idn | as gf-k-idn, and 25 C is the source's; its "Vdd" is 3.3 V *assumed* | 508 uA/um | 430.297 / 509.962 / 590.504 uA/um |
| gf-s-idp | as gf-k-idp, and 25 C is the source's; its "Vdd" is 3.3 V *assumed* | 254.1 uA/um | 210.55 / 250.345 / 290.465 uA/um |
| gf-s-match | pairs of nfet_03v3 and of pfet_03v3, W 0.44 L 0.28; drain 0.1 V; 25 C *by the rule* | about 25 mV for each | 27.18 mV (n), 25.66 mV (p) |
| sg-k-idn | sg13_lv_nmos, W 10 L 0.13; gate and drain 1.2 V; 27 C | 480 uA/um (380 to 600) | 479.153 uA/um |
| sg-k-idp | sg13_lv_pmos, W 10 L 0.13; gate and drain -1.2 V; 27 C | 215 uA/um (170 to 270) | 203.086 uA/um |
| sg-k-vtn | the device of sg-k-idn, drain 0.05 V | 0.50 V (0.43 to 0.55) | 0.499721 V |
| sg-k-vtp | the device of sg-k-idp, drain -0.05 V | 0.47 V (0.41 to 0.53) | 0.460688 V |
| sg-k-rppd | rppd, W 10 L 100; 100 uA *by the rule*; 27 C | 260 ohm a square (235 to 285) | 260.544 ohm a square |
| sg-s-idn | as sg-k-idn | 4.427 mA | 3.8227 / 4.79153 / 5.80603 mA |
| sg-s-idp | as sg-k-idp | 1.932 mA | 1.614 / 2.03086 / 2.61244 mA |
| sg-s-ring | 13 stages in a loop, each sg13_lv_pmos 4 x 3.4 and sg13_lv_nmos 4 x 1.3, L 0.45; supply 1.2 V; 27 C *by the rule*; no wiring | 130.8 MHz | 274.293 / 298.054 / 323.031 MHz |

The sources, as `spec/reference.json` names them:

- sky-k-idn: google/skywater-pdk, docs/rules/device-details/nfet_01v8/nfet_01v8-table0.rst
- sky-k-idp: google/skywater-pdk, docs/rules/device-details/pfet_01v8/pfet_01v8-table0.rst
- sky-k-rpoly: google/skywater-pdk, docs/rules/device-details/res_generic/res_generic-table0.rst
- sky-s-idn: google/skywater-pdk-sky130-raw-data,
  sky130_fd_pr/cells/nfet_01v8/sky130_fd_pr__nfet_01v8_w1p68u_l0p15u_m1(8392_3_4_IDVG).mdm
- sky-s-idp: google/skywater-pdk-sky130-raw-data,
  sky130_fd_pr/cells/pfet_01v8/sky130_fd_pr__pfet_01v8_w1p68u_l0p15u_m1(8397_4_3_IDVG).mdm
- gf-k-idn, gf-k-idp: google/gf180mcu-pdk, docs/analog/spice/elec_specs/tables_clear/1_Low_Voltage_Devices.csv, section
  2
- gf-k-rpoly: google/gf180mcu-pdk, docs/analog/spice/elec_specs/tables_clear/5_General_Specification1.csv
- gf-s-idn, gf-s-idp: google/gf180mcu-pdk documentation, analog/model_parameters/LV/LV_2_5, section 2.5.1, its columns
  EP Specification and Measurement; and LV_2_1, section 2.1, on how the models were made
- gf-s-match: google/gf180mcu-pdk documentation, analog/model_parameters/LV/LV_9_4, image 5_Mismatch1.png
- sg-k-idn, sg-k-idp, sg-k-vtn, sg-k-vtp, sg-k-rppd: IHP-Open-PDK documentation, Process Specifications, page
  02_process_control_params.html, Revision 48638e0d
- sg-s-idn: IHP-GmbH/IHP-Open-PDK,
  ihp-sg13g2/libs.doc/meas/MOS/SG13_nmosXm1Y3/SG13_nmos~W10u0_L0u13_S540_2~dc_idvg~300K.mdm
- sg-s-idp: IHP-GmbH/IHP-Open-PDK,
  ihp-sg13g2/libs.doc/meas/MOS/SG13_pmosXm1Y3/SG13_pmos~W10u0_L0u13_S548_2~dc_idvg~300K.mdm
- sg-s-ring: github.com/ckdur/asicone_sg13g2 and github.com/ckdur/RISCVConsole, as the row's `source` tells at length

## Three figures far from the measured ones

They are `sky-s-idp` and `sky-s-idn` at a 0.1 V drain, and `sg-s-ring`. The gate gives them no line. The tables of
changes below are what `reference/variations.py` printed on aibox on 2026-12-21: this generator's netlist, with one
thing changed at a time.

| | the source | slow | typical | fast |
|---|---|---|---|---|
| sky-s-idp, drain at 0.1 V | 30.155 uA | 39.6926 | 51.7292 | 64.3087 |
| sky-s-idp, drain at 1.8 V | 291.96 uA | 226.642 | 334.519 | 443.611 |
| sky-s-idn, drain at 0.1 V | 212.12 uA | 198.626 | 238.089 | 279.172 |
| sky-s-idn, drain at 1.8 V | 818.07 uA | 736.95 | 870.535 | 1004.05 |
| sg-s-ring | 130.8 MHz | 274.293 | 298.054 | 323.031 |

They are the gate's own figures on this generator, and the same digits as on the gate's stub, which was written by
another hand. The two share the kits' models and the simulator, so this holds the netlists and not the models.

**The sky130 devices at 0.1 V.** The p-device at the typical corner, each row one change:

| change | 0.1 V, uA | 1.8 V, uA |
|---|---|---|
| none | 51.729 | 334.519 |
| W 1.6 | 50.049 | 331.389 |
| W 1.75 | 54.052 | 349.101 |
| L 0.18 | 44.818 | 266.492 |
| drain and source areas and perimeters given | 51.729 | 334.519 |
| 0.158 squares of drain and of source given | 51.721 | 334.487 |
| the gate 0.265 um from each edge of its active area | 58.132 | 393.010 |
| gate at 1.4 V | 32.814 | 174.447 |
| 1500 ohm in series with the source | 28.919 | 189.753 |
| 1500 ohm in series with the drain | 29.614 | 301.217 |
| 125 C | 51.406 | 351.711 |
| the measured device | 30.155 | 291.96 |

Of these only a resistance in the drain's path brings both currents within 4 % of the measured ones. For the n-device 50
ohm there gives 214.831 and 866.631 uA (without it 238.089 and 870.535; measured 212.12 and 818.07). So:

- *the generator* is ruled out as the cause, as far as W, L, bias, temperature and the optional layout parameters go:
  the simulator reads back the W and L asked for (`tests/test_simulator.py`), and no change of them tried gives the
  measured pair;
- *an error of an extraction* is ruled out: the circuit is one device from the kit's models, and nothing is extracted.
  That it lacks what an extraction would add is not ruled out: the resistance of the measured structure's own wiring and
  contacts lies in the drain's path, and is one of the causes left open next;
- *the model and the source* both stay open. A drop between the point where the drain's voltage was set and the device
  itself would look like this, and so would a resistance the model leaves out. Nothing read here tells them apart, and
  no source says that there was such a resistance.

**The ring.** At the typical corner, 1.2 V and 27 C unless said:

| change | MHz |
|---|---|
| none | 298.05 |
| one finger of the whole width | 275.29 |
| four devices of one finger each | 274.10 |
| supply 1.1 V | 263.28 |
| supply 1 V | 226.76 |
| supply 0.97 V | 215.50 |
| supply 0.9 V | 188.79 |
| 125 C | 241.70 |
| 20 fF from each stage's output to ground | 253.86 |
| 40 fF from each stage's output to ground | 221.36 |
| 60 fF from each stage's output to ground | 196.38 |
| 80 fF from each stage's output to ground | 176.55 |
| series devices in three stages: one below, one on both sides, one above | 262.83 |
| series devices on both sides in three stages | 247.49 |

- *The generator* is ruled out as the main cause. This rests on two things. The netlist is what the row says: thirteen
  stages in one loop, each kind's width, fingers and length, and the supply (`Members.test_ring`, against a table read
  out of the row by hand). And what the row leaves open, whether "4 x 3.4 um" is one device or four, moves the frequency
  by 8 %, where the gap is a factor of 2.28. The row "one finger of the whole width" puts 13.6 um on one finger, outside
  the model's stated range of 10 um, so its figure is a guide and no more. The ring slows by 11.7 % for the first 100 mV
  taken off the supply, and the fuller report gives its ring "about 12 percent per 100 mV", without saying whether
  simulated or measured.
- *The model* is not shown to be at fault: this kit's two devices of the silicon tier lie 5 to 8 % under their typical
  simulation, and the slow corner is 8 % under the typical one.
- What is left is *what is not made here* (the wiring's load, the three special stages, the pad) and *the source's
  unstated conditions* (the supply at the chip). By the table above the wiring's load and a lower supply are each large
  enough to matter: about 67 fF a stage, read between the rows of 60 and 80 fF, would bring 298 to the report's
  extracted 188.8 MHz. That report's extracted figure is itself 1.44 times its measured one, and nothing here explains
  that part. The last two rows are a guess at the special stages, from the words of PLAN.md's A19, and not the measured
  ring's.

## The tests

`tests/run.py` runs 71 tests. They read each netlist with a parser of their own (`tests/common.py`), and hold it to a
table written by hand from the rows' words. So a change of a row on purpose also needs a change of that table. Two tests
set the generator beside itself instead: `Program.test_an_answer`, the program against its functions, and
`Members.test_a_member_and_a_drawn_device_of_its_figures_are_made_alike`.

| test | cases | what it holds |
|---|---|---|
| Members.test_every_member_built_by_r_is_here | 1 | the table and the file name the same nineteen members |
| Members.test_devices | 14 members at 3 corners | model, W, L, one finger, four nodes, each terminal's voltage |
| Members.test_resistors | 3 | model, W, L, the current into the first terminal, the other terminals at 0 V |
| Members.test_pairs | 1 and 7 pairs, both kinds | the count, W, L, one shared gate, a drain for each device |
| Members.test_ring | 1 | thirteen stages in one loop, each kind's width, fingers and body, one supply |
| Members.test_corner_of_every_member | 19 at 3 corners | section, supply and temperature |
| Members.test_corner_of_drawn_devices_of_both_kinds | 3 kits, 2 kinds, 3 corners | the same for a device of the request, at 61.5 C |
| Members.test_a_member_and_a_drawn_device_of_its_figures_are_made_alike | 14 at 3 corners | the same lines and corner by either way in |
| Members.test_numbers_are_plain | 19 | every parameter is a number with at most one scale |
| Sizes.test_ten_sizes_or_more_a_kit, Sizes.test_sizes_and_bias_of_both_kinds | 12, 11 and 11 sizes, both kinds | W and L in metres, at the kit's limits and between; four different voltages, so that a swap shows |
| Sizes.test_the_unit_as_it_is_written | 3 kits | `w=5.37` on sky130A, `w=5.37u` on the others |
| Sizes.test_outside_the_limits | 5 sizes a kit, both kinds | refused, naming the figure, the kit and the device |
| Sizes.test_a_width_nobody_would_write | 3 kits | W, L and a voltage to a part in 1e9, no exponent |
| DeviceRows.test_the_netlist_follows_the_row | 28 changes of a row | the row's netlist and those of the rows that lean on it follow; every other member stays as it was |
| DeviceRows.test_every_size_is_read | the 12 rows that give a W and an L | half the width and three times the length are followed, one row at a time |
| DeviceRows.test_the_kind_follows_the_row | 1 | a p-device's row made an n-device's; refused while its words still say "below the source" |
| DeviceRows.test_a_new_row | 1 | a row nobody listed, with its gate stated on its own |
| DeviceRows.test_a_side_in_either_case | 4 changes of a row, each with "above" and with "Above" | the side read alike: a body's voltage on both kinds, an n-device's gate made, a p-device's gate refused |
| DeviceRows, the other two | 3 and 3 rows | the rows above that a row leans on are of its own kit, whatever lies between; refused where there is none |
| OtherRows (10 tests) | 15 changed rows; a new row of pairs and one of a ring on each kit; 23 changes of a row, each in lower case and in capitals | a resistor's width, current and least width; the pairs' size, gate and drain; the ring's stages (15, 5; 14 and 1 refused), fingers (0 refused), widths, L and supply; each kit's words for its devices in a pair and a ring; the words of every form of `conditions_words` and `figure_words` in capitals: the row made, with the same notes, or refused, as in lower case |
| WordsNotUnderstood (9 tests) | 58 changes of a bias, 8 of a sign, 41 of a temperature, 19 of a resistor's words, 4 of a ring's, 18 of what is made, 4 others | figures in no known form, another device, two values, or a figure that nothing states: refused, naming the member once |
| Notes (4 tests) | 19 members, and 4 changed sets of rows | each note stands where its rule is used, with the figure taken, and nowhere else |
| WritersChoices.test_choices_are_the_gate_readmes | 5 cells | `choices.json` against the gate README's table |
| Requests (10 tests) | members, corners, kits, kinds, every figure of a drawn device missing or no number, pairs and what stands beside their count; a row without one of its words | each refused by name, and all of a request's refusals together; drawn devices alone made beside such a row |
| KitFiles (5 tests) | a kit's file changed in memory | the scale, a parameter's name and the terminals' order; each kit's least and greatest W and L, for both kinds: read from the kit's file |
| Program (10 tests) | the program run in a copy of the tree | the answer and the notes; exit 1 and no answer on a refusal, an old answer left as it was; a request that is no JSON, a number of 400 digits, a row without its kit, an answer that cannot be written, a figure of `choices.json` that is text or missing; `spec/reference.json`, each profile's sections, the supplies and `choices.json` read at run time |
| Simulated.test_the_size_the_model_was_given | 34 sizes, both kinds | ngspice's own W and L of each device, to 1 part in 1e5, and the sign of its drain current |

`tests/breaks.py` holds 188 breaks of `generator.py`, `kitbook.py`, `rows.py` and `choices.json`, and two crashes that it
must not count as caught. A break is caught only if a test aimed at it fails by an assertion in the tests' own files.
Its list, `BREAKS`, says what each does, and it prints the tests that no break aims at. PR1 ran the whole list on
aibox, through the start gate, on commit e3db49a on 2026-12-22: all 188 were caught, and neither crash was counted as
caught.

## What nothing holds

- **Words without a figure, and figures without a unit.** The reader sees figures with their units, and of words only
  "Vdd" and "Vcc", a unit of temperature alone, a terminal's name before "at" ("bulk at", "gates at"), a terminal named
  before those a bias form takes, in their clause and after the figure taken before them, unless "and" or "," joins it
  to them ("gate/drain 1.8 V", "gate to drain at 1.2 V", "drain/body the source", "gate drain at 1.8 V"), a plural there
  however it is joined to them, since no form takes a plural ("gates and the drain at 1.8 V", "sources and the body at 0
  V", "gate and drains at 1.8 V" at 'drains at'), and, where it reads a resistor's width, "width" or "length" with "of"
  or "is" before a number and "squares" after one ("width of 2", "10 squares"). Where a row states no gate voltage, or
  no body, it also sees that terminal named anywhere in the words its bias is read from, alone or in the plural, and
  "bulk" for the body ("gate; drain at 0.9 V", "the body tied to the drain", "the Gates tied to it"), and refuses the
  row by name, so that the note is never written there; "the threshold is the gate voltage" (THRESHOLD in `rows.py`)
  names the row's own result and is the one exception. Those words are seen in either case. For the terminals before a
  form, a clause ends at a "," or ";" with a space after it; one with none ends nothing ("gate;drain at 0.9 V" is
  refused). These rules have a cost: a terminal's name used otherwise is refused with them, though the words are honest.
  "The drain current with the gate at 1.8 V, drain at 1.8 V, source and body at 0 V" is refused at 'drain current with
  the gate', and so are "the gate voltage at the threshold with the drain at 0.05 V" and "the drain current with the
  body at 0 V", and gf-s-match's row with the "," before "with the drain at 0.1 V" taken out; and, where the row states
  no gate voltage or no body, "the threshold is the voltage of the gate" and "no body voltage is stated". The kits' own
  texts hold no such clause. Terminals with nothing a bias form takes after them ("the drain-source path") are seen only
  where they name a gate or a body that the row states no voltage of. "No run was made with gate and drain at 1.8 V" is
  read as 1.8 V, and "the body tied to the drain" is passed over where the row states the body. A number without its
  unit that no "at", "temperature" or "@" stands before ("T=85") is passed over, and so is "four fingers" after a size.
  What `made` says after its first clause, and "the device of gf-k-idn" in gf-s-idn's row, are read by nothing.
- **A wording misread twice.** The table that the tests hold the rows to was written by the reader's own writer. A
  sentence of a row that both take wrongly would pass.
- **A row put in between.** An n-device's row put between two others changes what "as for the n-device" and "the row
  above" mean below it, and nothing says so.
- **The bias and the temperature against what a device can stand.** A drawn device at 10 V, or at 500 C, is made, and so
  is a resistor at any current. Nor is there a greatest count of stages, fingers or pairs, or a greatest whole width.
- **A resistor's greatest size**, and the kits' manufacturing grid.
- **Whether the least and greatest sizes are the kit's rules.** They are what its layout generator and model files say;
  no rule deck is read.
- **The layout parameters** are left at the kit's own defaults. On sky130A and gf180mcuD the areas, the perimeters and
  the distance to the active area's edge are 0. On ihp-sg13g2 the kit's subcircuit works the areas and perimeters out from
  W and the fingers; it has no parameter for the distance, and hands the model none.
- **gf180mcuD's 3.3 V.** It is read from the device's name. The kit's profile has no 3.3 V supply to hold it to.
- **The resistor's two figures** stand in the gate's README and not in the request or the rows. If the gate's writer
  changes them there, `choices.json` must follow; the test of the table then fails.
- **`variations.py`**, and the figures in this file's tables. No test runs it, and nothing compares the tables with a
  run. Its unchanged cases print the gate's own figures.
- **What the request has no word for:** more than one finger on a drawn device (only the ring has fingers), a drawn
  resistor, pair or ring, and any device of a kit but its one n-device, one p-device and one resistor of `BOOK`.
- **The notes** are printed, and stand in no answer. A caller who keeps the answer alone does not have them.
- **That the simulator loads the kit files read here.** The limits come from the files that `BOOK` names, and nothing
  holds those to the files the runner puts into its deck.
- **The simulator's test** covers the transistors, at the typical corner and with one finger. No test asks the simulator
  for a resistor's size, or for the fingers.
- **Changes that no test here notices.** Each of these was tried as a break of the generator, and every test passed: a
  resistor held to the transistor's least size, or to no least length; a named member's transistor, or one of several
  fingers, held to no limit; sky130A's greatest sizes taken from the typical section's file at every corner; the order of
  sky130A's and gf180mcuD's terminals typed in; ten digits kept for twelve; the netlist's first line without the member,
  the kit and the corner. There may be others.
- **Refusals that no test meets:** a request whose members, pairs or drawn devices have the wrong shape; a
  `spec/reference.json` with no list of members, or with one id twice; a kit that `env/kits.json` does not list once,
  another kit's profile, a section that `sim/kits.py` does not have; a kit's file that cannot be read, or that does not
  hold the section, subcircuit, bin, range or least size wanted, or holds two values of one; devices' names that carry no
  voltage, or two; a resistor of other than two or three terminals.
- **A pass of gate R does not stand for the tests here.** Many of the breaks leave the answer to a request like the gate's
  as it was, and the one command does not run this directory's tests.
