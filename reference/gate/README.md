# Gate R: the reference circuits of the three kits

Parcel R makes the reference circuits of PLAN amendments A17 to A21 with the generator's own steps. This gate was
written before the work. It judges the nineteen members of `spec/reference.json` that the file gives to R
(`built_by: "R"`). The three members built by X (gf-k-wire, gf-k-plate, gf-s-ring) are named in one report line, and
nothing here judges them.

    python -I env/run -- python3 -I -B reference/gate/check.py                      the work, reference/generator.py
    python -I env/run -- python3 -I -B reference/gate/check.py --work <program>     another generator (the stubs)
        --seed N      the seed of the drawn devices (printed on every run; the kept controls use 20261213)
        --jobs N      simulations run at once (default 4)
        --only a,b    those members only; a part run gives no verdict
    python -I env/run -- python3 -I -B -m unittest discover -s reference/gate/tests -t . -q

The gate prints `PASS`, `FAIL` or `report` lines. Each line names its part:

- `file`: spec/reference.json, authority.json and the kit files held;
- `kit` and `silicon`: the two tiers of the file;
- `drawn`: the devices the gate draws.

After them come the counts for each part, which are never added together, then the whole run's time, and last
exactly `GATE R: PASSED` (exit 0) or `GATE R: NOT PASSED` (exit 1). One FAIL in any part means NOT PASSED. A part run
prints `part run (--only ...): no verdict` and exits 1 if anything failed, else 0.

## The interface

The work is a program, by default `reference/generator.py`. The gate runs it as
`python3 -I -B <work> <request.json> <answer.json>`, with the tree's root as its working directory and a time limit
of 300 s. Both files are under `build/reference-gate/`.

**The request** (JSON):

- `members`: each member id, with the corner names asked for it (`typical`, or `slow`, `typical` and `fast`);
- `drawn`: three devices the gate drew, one for each kit, each with:
  - `name`, `kit`, `kind` (nmos or pmos);
  - `w_um`, `l_um`;
  - `vgs_v`, `vds_v`, `vbs_v`;
  - `temperature_c`, and `corner` (`typical`);
- `pairs`: `{"gf-s-match": {"copies": 100}}`.

**The answer** (JSON): `members.<id>.<corner>` and `drawn.<name>`. Each holds:

- `corner`, which is exactly `{process_section, supply_v, temperature_c}`;
- `netlist`, which is text. For gf-s-match it is `netlists: {"nmos": ..., "pmos": ...}` instead.

**The netlist.** One element a line. Blank lines and lines starting with `*` are allowed. Nothing else is accepted, and
anything else is a FAIL by its line number. This includes:

- a dot line of any kind (model, include, library, parameter, option, analysis);
- a continuation line;
- an element other than X, V or I;
- a comment, quote or brace inside a line;
- a value that is not a plain number with at most one scale. `3.3V` is refused.

The accepted lines are these.

- **X, an instance of the kit's subcircuit.** Its nodes, then the model, then `name=value` parameters. The size
  parameters are required and must equal the row's.
  - On sky130A the sizes are plain micrometres (`w=7 l=0.15`): its model files set `.option scale=1.0u`
    (`libs.tech/ngspice/all.spice` line 2). Written `w=7u`, the size is 7e-12 m, and it fails.
  - On the other two kits the sizes are in metres with a scale (`w=10u`).
  - The other parameters accepted, each only at the value given:

    | kit | device | accepted |
    |---|---|---|
    | sky130A | devices | `nf=1`, `mult=1` |
    | gf180mcuD | devices | `nf=1`, `m=1`, `par=1` |
    | ihp-sg13g2 | devices | `ng=1` (the ring: `ng=4`), `m=1`, `mm_ok=0` |
    | sky130A | resistor | `w`, `l` |
    | gf180mcuD | resistor | `r_width`, `r_length`, and `par=1`, `s=1` |
    | ihp-sg13g2 | resistor | `w`, `l`, and `b=0`, `m=1` |

    Any other parameter is a FAIL. `delvto` is one example.
- **V `name n+ n- [DC] value`.** Written from the node it drives to node 0.
- **I `name n+ n- [DC] value`.** Accepted only as a resistor's measuring current.

The circuits:

- **A device.** One instance with four nodes (drain, gate, source, body), each its own node.
  - The drain and the gate each have one voltage source to node 0.
  - The source and the body have the same, or are node 0.
  - Gate-to-source, drain-to-source and body-to-source equal the row's bias.
  - No current source, and no source that drives no terminal.
- **A resistor.** One instance.
  - One current source between its first terminal and node 0, driving the row's current into that terminal.
  - Its other terminals at 0 V, by a source or as node 0.
- **gf-s-match.** In each of the two netlists, 2 x copies instances of one kind.
  - They share one gate node, which has its own source.
  - Each drain has its own node and source, at 0.1 V from the source. For p devices it is 0.1 V below.
  - The pairs are the instances in the netlist's order, taken two at a time.
- **sg-s-ring.** Thirteen stages, each a p and an n instance sharing one input and one output. The stage outputs form
  one loop.
  - The p devices have source and body on the supply node.
  - The n devices have source and body on node 0.
  - There is one voltage source, the supply.

The corner's process section must be the kit's section for the corner asked:

| kit | slow | typical | fast |
|---|---|---|---|
| sky130A | ss | tt | ff |
| gf180mcuD | ss | typical | ff |
| ihp-sg13g2 | ss | tt | ff |

The supply must be the kit's low-voltage supply: 1.8, 3.3 or 1.2 V. The temperature must be the member's: 27, 25 or
27 C.

## What the gate does with the answer

It never uses a number the work prints. For each answer that is held, the gate writes the analysis and the
measurement itself and runs the deck through `sim/spice.py`.

- **A drain current.** The gate adds a dummy source on a node of its own, sweeps it over -1, 0 and 1 V, and reads
  `i(<drain source>)` at 0. The current comes from the work's own bias.
  - The sign must be that of the kind's current.
  - The magnitude is the result.
  - For each micron, it is divided by the row's drawn width.
- **A figure at a second bias.** The drain's source is swept 0.01 V either side of the value asked, and read there.
- **A threshold.** The gate's source is swept from 0 to 1.2 V in 1 mV steps, one step past the last point read, and
  the current is read at each of the 1201 points.
  - The slope at each inner point is the central difference.
  - The greatest slope is the first largest.
  - The threshold is Vg - I / slope - Vds / 2 (`threshold_max_slope`).
  - For sg-s-idn and sg-s-idp the drain is held at 0.05 V by a second sweep of one point in the same `.dc` line.
- **A resistance for each square.** (V(t1) - V(t2)) divided by the netlist's current, then by length over width as
  drawn.
- **The ring.** `.ic` starts the stage outputs at 0 and 1.2 V alternately around the loop, and the run is
  `.tran 5p 250n 0 5p uic`. The frequency is 10 divided by the time between the 11th and the 21st rise through half
  the supply at the first stage's output.
- **gf-s-match.**
  - Four decks of each kind (seeds 1 to 4), with the gate's line `.param sw_stat_mismatch=1`. Each threshold is the
    gate voltage at which the drain current is 0.1 uA x W / L.
  - The spread is the sample standard deviation (n-1) of the 400 pair differences of each kind.
  - The gate also requires each device's threshold to vary, with no pair equal.
  - It also runs one deck of each kind without the line, which must give every threshold the same value.

Two gaps of `sim/kits.py` for gf180mcuD are filled by the gate (`authority.json` `runner_additions`). Each line is
added only while `sim/kits.py` does not give it, and is proposed to the lead as a change there:

- the poly resistor's section `.lib .../sm141064.ngspice res_typical` (or `res_ss`, `res_ff`);
- the mismatch switch `.param sw_stat_mismatch=1`.

## Lines

| kind | PASS when | reported beside it |
|---|---|---|
| inside | `min <= result <= max` at the typical corner, both ends inside | the ratio to the row's figure; the band's percent below and above its reference; the result's percent from it |
| between_corners | `line.measured` between the slow and the fast results, either order, ends inside | the ratio of measured to typical; each further figure the row asks for, at each corner, with its ratio; a slow result above the fast one, printed as a FINDING |
| no line (sg-s-ring) | nothing | the result at each corner; the ratio to 130.8 MHz; the report's 223.9 and 188.8 MHz beside it |

## The file held (property 11) and the numbers in words (property 1)

Each check of the file, and what it fails:

- **Members against entries.** A member built by R with no authority entry fails by name, and so does an entry for
  anything else.
- **Line kind.** A line kind that is not `inside` or `between_corners` (both listed in the file's `line_kinds`) fails.
- **Line fields.**
  - A missing field fails, and so does a number that is not finite.
  - A `min` not below its `max` fails.
  - A unit `authority.json` does not convert fails.
  - So does a tier other than `kit` or `silicon`.
- **Numbers in words.** Every number `authority.json` takes from words sits beside those words. On every run the gate
  finds the words again in the member's field (`made`, `figure_words`, `conditions_words`, `line_words`), and finds
  the number written in them. A value of 0 is taken as written when the words hold `0` or say "at the source" (for
  instance, "body at the source").
- **The writer's choices.** Each choice carries `choice` (the ledger entry where it was written before any simulation)
  and `why`.

The fields the file could carry so that no number is taken from words are in `authority.json`'s `proposed_fields`.

The proposal for holding `spec/reference.json`, in the way the registry holds pass lines, is a `reference_sha256` in
R's registry entry. It is a hash of the canonical JSON (`sort_keys`, `separators=(",", ":")`) of the members whose
`built_by` is `R`, together with the file's `line_kinds` and `tiers`. `gates/run` would take it again on every run,
as it does `pass_lines_sha256`, so that a changed member cannot pass under an unchanged gate.

## Revisions (property 12)

**Model files.** For each kit, the gate follows the files its decks read:

- starting from `sim/kits.py`'s model lines for the three sections, plus the runner additions;
- through `.lib` (file and section) and `.include`, the way ngspice reads them.

It hashes each file and sets the list against `authority.json`'s `model_files`. A file read and not listed, or listed
and not read, fails. So does a changed hash. A file in no manifest under `env/manifests/` is reported by name. On the
kept run: sky130A 238 files, gf180mcuD 3 and ihp-sg13g2 13, each in its kit's manifest with that hash.

Three things this does not cover:

- The device lines the gate holds a netlist to (the `.subckt` lines `authority.json` quotes) are found again in the
  kit's files on every run.
- The walk does not evaluate ngspice's conditions or parameters. A file named in a way it does not follow would not
  be listed.
- The start-up files are held by `sim/spice.py`, not here.

**Sources.** Each member's `source_read` gives the repository, branch head, path commit and date, or the page's
revision, as `GR-sources.md` records them. That file is the lead's table: no reader recorded a commit. The rows of
gf-s-idn, gf-s-idp, gf-s-match, the five IHP page members and sg-s-ring carry notes saying what is not known.
**Nothing compares a source today with what was read: a source that has changed since would pass unseen.**

## What a pass exercises, and what it does not

A pass exercises the generator's steps:

- naming the kit's device for the row's kind;
- writing its size in the kit's units;
- writing its count and its terminals' bias as the row's conditions say;
- giving the corner's process section, supply and temperature;
- writing nothing else into the netlist;
- for the ring, connecting thirteen inverters into one loop with the row's fingers and widths;
- for the matching pairs, writing many like devices;
- for any device size the gate draws, doing the same.

It does not exercise any of these:

- the generator's own way of measuring, since the gate measures;
- a generator's analyses, sweeps or model lines, which the contract forbids it to write;
- its reading of `spec/reference.json`, since the gate gives it the member ids and corners only;
- layout, extraction or parasitics. The ring is a schematic; the report's 188.8 MHz is extracted.

A generator with a table typed for the nineteen members would pass the members. It fails only on the drawn devices,
whose sizes change from run to run, and the drawn devices carry no line.

### What A17 says a pass will not show

- **A cell of a lane.** The reference circuits are simple.
- **Fast circuits.** No surveyor reported a measured circuit at 1 GHz or above on any kit. The one figure at that
  speed was simulated, and no second reader checked it.
- **The models away from the measured point.**
- **Silicon, where only the kit's own numbers were met.**
- **Whose fault a miss is.** A miss against measured silicon does not say whose it is. The sources leave open what was
  simulated, what supply the chip had and whether the result is understood. So the source, the model, the extraction
  and the generator are each a candidate.
- **A wide band.** A pass by a wide band is weak, and the band's width is printed beside each result.

### What A18 adds

- **The lead's conditions.** It does not show that the lead's assumed conditions are the source's where the source
  states none. Among them are sky130's bias and temperature, gf180mcu's temperature, and each size the lead or this
  gate's writer chose.
- **Two words of sky130's tables.** Nothing read says what the heading EDR or the word NGNIT stands for.
- **A kit's spread.** There is one measured device of each kind.
- **Circuits with no member.** Jitter, noise, a comparator's offset, a driver, a pad, and any circuit at 1 GHz or
  above.
- **Rows read twice that got no line.** A threshold on any kit, a capacitance or a wire's resistance on sky130 and
  SG13G2, and a ring's stage. A21 later gave SG13G2's two thresholds lines, which this gate holds.
- **Between-corners lines show little.** A pass of one shows little more than that the simulation gives back the
  published model's corners. For each of the four, the lead knew before the line was written that the measured
  figure lies between the published corners.
- **A figure against its source.** Nothing on the way out holds a figure to its source:
  - the one command runs only the checks it names;
  - the history tools look for names;
  - the host only renders.
- **Sources' revisions and licences.** The file gives sources by place. Only SG13G2's page has a revision, and no
  source has a licence. This gate records the revisions as `GR-sources.md` gives them; see above for what that
  record is.

### What A19 adds (SG13G2's ring)

- Anything of the ring: it has no line, and the set passes without it.
- That the ring made here is the one measured.
- The supply at the chip, the temperature, or the count of chips.
- Whose the gap is. On the kept run the schematic ring simulated here is 2.28 times the measured frequency at the
  typical corner.

### What A21 adds

- **The page's method for the reports' threshold.** It does not show that the low-voltage reports' threshold is taken
  by the page's method, at its drain voltage and temperature: the rows state none of these for the report.
- **The two reports' simulated columns.** It does not show why the RF and the low-voltage reports' columns differ, or
  which, if either, is the kit's present model.
- **gf180mcuD's measured column.** It does not show how many devices and dice are behind it, what instrument was used,
  what Vdd (taken as 3.3 V), or that its typical row is one device.
- **The two gf180mcuD between-corners lines show little.** The models were moved to the specification's typical
  figure, and the measured figure lies within 0.4 and 1.6 percent of it. The lead knew this before the lines were
  written.
- **A kit's spread.** sky130A's three like devices of one module lie from 6.6 percent under to 5.8 percent over their
  mean, so one device's figure carries at least that much.
- **That a figure is its source's.**

### What this gate adds to those lists

- **The gate's own choices are its writer's.** These are:
  - the resistors' widths, squares and 100 uA;
  - the fingers of the ring;
  - the threshold's step;
  - the seed count;
  - the pairs as consecutive devices.

  They were written in GR's ledger before any simulation and are in `authority.json`.
- **The 0.1 V drain of gf-s-match's p devices** is taken from the row's n-device words with the sign turned.
- **400 pairs.** 400 pairs resolve a one-sigma spread to about +-6.9 percent at 95 percent. A true spread within that
  distance of 20 or 30 mV can read on either side of the line.
- **The mismatch is the kit's.** It comes from per-instance `agauss` in its subcircuits, switched on by the gate's
  line. The line's effect is shown by the run without it, but the gate reads nothing of the kit's own figures for
  the spread.
- **The drawn devices are held and simulated, never judged by a number.**

## Loops over members and field names, written out

**The members built by R.** `file_faults` loops over them for an entry, and `main` loops over them to plan and judge.
For every member, the entry is held by `file_faults`, the quotes by `quote_faults`, the netlist by `plan_member`, and
the result by `judge_member`. The nineteen, one a row:

| member | kit | circuit | corners | line |
|---|---|---|---|---|
| sky-k-idn | sky130A | device | typical | inside |
| sky-k-idp | sky130A | device | typical | inside |
| sky-k-rpoly | sky130A | resistor | typical | inside |
| sky-s-idn | sky130A | device | slow, typical, fast | between_corners, plus a second bias |
| sky-s-idp | sky130A | device | slow, typical, fast | between_corners, plus a second bias |
| gf-k-idn | gf180mcuD | device | typical | inside, per micron |
| gf-k-idp | gf180mcuD | device | typical | inside, per micron |
| gf-k-rpoly | gf180mcuD | resistor | typical | inside |
| gf-s-idn | gf180mcuD | device | slow, typical, fast | between_corners, per micron |
| gf-s-idp | gf180mcuD | device | slow, typical, fast | between_corners, per micron |
| gf-s-match | gf180mcuD | pairs | typical | inside (each kind) |
| sg-k-idn | ihp-sg13g2 | device | typical | inside, per micron |
| sg-k-idp | ihp-sg13g2 | device | typical | inside, per micron |
| sg-k-vtn | ihp-sg13g2 | device (threshold) | typical | inside |
| sg-k-vtp | ihp-sg13g2 | device (threshold) | typical | inside |
| sg-k-rppd | ihp-sg13g2 | resistor | typical | inside |
| sg-s-idn | ihp-sg13g2 | device | slow, typical, fast | between_corners, plus two second biases and a threshold |
| sg-s-idp | ihp-sg13g2 | device | slow, typical, fast | between_corners, plus two second biases and a threshold |
| sg-s-ring | ihp-sg13g2 | ring | slow, typical, fast | none |

**The fields of a member's authority entry.** `resolve` loops over them, and `quote_faults` walks every one of them
but `source_read`. Each field, with what holds it:

| field | held by |
|---|---|
| circuit | which holding and measuring code runs; an unknown one fails by name in `plan_member` |
| kind | chooses the kit's device spec (`kits.<kit>.devices.<kind>`); held by the instance's model check |
| model, models | `file_faults`: each must be the kit's device (or resistor) spec for its kind; the netlist is held to that spec |
| model_words, choice_words, width_words, method_words | `quote_faults` finds the words. For method_words, its presence switches the threshold on |
| count | **held by nothing as a field**. The code requires exactly one instance (a device or resistor) |
| terminals | **held by nothing as a field**. The kit's resistor spec's `terminals` is what is held |
| w_um, l_um | `instance_faults`, against the instance's size parameters with the kit's scale |
| vgs_v, vds_v, vbs_v | `hold_device` (the gate's sweep replaces vgs_v for the thresholds); `hold_pairs` (vds_v, vbs_v) |
| current_a | `hold_resistor`, against the current source's value and direction |
| temperature_c | `corner_faults` |
| supply_v (ring) | `hold_ring`, against the supply source |
| corners | the request, `plan_member` (a corner missing or extra fails), and the judging |
| divide_by_width | its presence switches the division by w_um on; its own value is **held by nothing** (w_um is used) |
| ratio_to, band_reference, specification, beside | the report lines' arithmetic |
| second_bias (vds_v, measured, unit) | the second-bias deck and its report |
| threshold (vds_v, against, sweep_v), sweep_v | the threshold deck and its report |
| copies, seeds, current_per_square_a | gf-s-match's request, decks and target |
| stages, p_fingers, p_finger_w_um, n_fingers, n_finger_w_um, l_um, tran | `hold_ring` and `deck_ring` |
| fingers_choice | **held by nothing**; it records the choice of `ng` |
| result | **held by nothing**; it is text |
| source_read | **held by nothing**; it is the record of property 12 |

**The fields of a line.** `file_faults` checks these, by kind:

| kind | field | held by |
|---|---|---|
| inside | min | present and finite; below max |
| inside | max | present and finite |
| inside | unit | present; converted by `authority.json` `units` |
| between_corners | measured | present and finite |
| between_corners | unit | present; converted |

**The corner's keys.** `corner_faults` checks all three:

| key | held by |
|---|---|
| process_section | equal to the kit's section for the corner asked |
| supply_v | equal to the kit's supply |
| temperature_c | equal to the member's temperature |

Any other key fails.

**The device's bias.** `hold_device` holds each of these to the row's bias:

| quantity | held by |
|---|---|
| gate to source | vgs_v |
| drain to source | vds_v |
| body to source | vbs_v |

In `hold_pairs`, drain to source and body to source are held. The pairs' gate voltage is swept, so it is **held by
nothing** in the netlist.

**The kits.** `model_files_check` and `draw_devices` loop over sky130A, gf180mcuD and ihp-sg13g2. Each of the three is
held by its model files and its quoted device lines. The sections looped are slow, typical and fast.

**A kit's device specs.** `model_files_check` loops over nmos, pmos and resistor, each held by its quoted `.subckt`
line.

**An instance's parameters.** `instance_faults` loops over them:

- each size parameter must be present and equal;
- each other parameter must be in `fixed` at its value;
- any parameter not listed fails.

**The parts.** `finish` loops over file, kit, silicon and drawn, each counted on its own.

**gf-s-match.**

- The kinds nmos and pmos are each held and judged.
- The seeds 1, 2, 3 and 4 each run one deck of each kind.
- The run without the mismatch line uses seed 1.

## Tests and breaks

The tests (`tests/test_gate.py`) are 32 in all:

- 19 scenarios on the gate as it is;
- 12 breaks;
- 1 test that there is one break for each property.

No test simulates. The band comparisons are given their results directly.

| property | scenario | what the scenario checks | the break (one text change in check.py) |
|---|---|---|---|
| 1 | s1_quotes | the authority has no quote fault; words not in the field are refused; a value not in its words is refused | the words' check made `False` |
| 2 | s2_other_kind | the high-voltage device is refused by its model's name, and only sg-k-idn faults | the model comparison made `False` |
| 3 | s3_draw | the draw repeats for a seed and differs for another; sizes are in range; a netlist for one draw is refused for another | the generator seeded with 0 |
| 4 | s4_inside | both ends inside; 1e-9 past either end outside; 1e-9 inside either end inside | `<=` made `<` |
| 5 | s5_between | between in either order, ends inside, 0.001 past each end outside; slow above fast found | the order fixed as slow then fast |
| 6 | s6_ring | the stub's ring held; 12 stages refused; one finger count off refused; 10 periods over 10/130.8 MHz give 130.8 MHz | the periods counted one more |
| 7 | s7_pairs | the spread of 1, 2, 3, 4 is 1.2909944 (n-1); the mismatch line only when given; six reads for three pairs; the target is 1.5714286e-7 A | `stdev` made `pstdev` |
| 8 | s8_threshold | a curve with greatest slope at 0.600 V gives index 600, slope 0.39925, threshold 0.474812 | Vds instead of Vds / 2 |
| 9 | s9_per_micron | 5.1 mA over 10 um is 510 uA/um | no division |
| 10 | s10_tiers | a FAIL in silicon alone makes NOT PASSED; kit 2 PASS 0 FAIL, silicon 0 PASS 1 FAIL | the verdict reading the kit tier only |
| 11 | s11_file | a missing entry, an extra entry and an unknown kind each fail by name | the missing entry's check made `False` |
| 12 | s12_closure | `.lib` sections and `.include` followed, and an included file's own sections not read | `.include` not followed |

The scenarios with no break:

| scenario | what it checks |
|---|---|
| s2_other_size | fail_other_size faults on sky-k-idn only, by `w=1.68` |
| s2_source_sets_figure | fail_source_sets_figure faults on gf-k-idn only, by its current source |
| s2_typical_for_slow | fail_typical_for_slow faults on sky-s-idn only, with exactly the section message |
| s2_pass_stub_holds | every netlist of the passing stub held, and 71 simulations queued |
| s2_scale_trap | sky130A's `w=7u` refused and `w=7` held |
| s2_nothing_else | eleven kinds of extra line or value refused |
| s4_band_percent | 3.039 to 3.981 is 13.4188 % either side of 3.510 |

What the tests do not show:

- That the decks measure what they say. Only the kept controls show this, by running them.
- That the threshold's failure gives no result. Run1 found that fault, and it was mended; no test holds it.
- That `model_files_check` fails on a changed hash. It runs only in the image, on the real files.

## Stubs and kept controls (seed 20261213)

| control | must | why it fails | kept |
|---|---|---|---|
| stubs/pass_generator.py | pass | (it passes) | controls/pass_generator.txt |
| stubs/fail_other_size.py | fail | sky-k-idn at sky-s-idn's W 1.68 um: one FAIL, kit tier | controls/fail_other_size.txt |
| stubs/fail_source_sets_figure.py | fail | a 5.1 mA current source beside gf-k-idn's device: one FAIL, kit tier | controls/fail_source_sets_figure.txt |
| stubs/fail_typical_for_slow.py | fail | sky-s-idn's slow corner answered with tt: one FAIL, silicon tier | controls/fail_typical_for_slow.txt |
| stubs/fail_other_kind.py | fail | sg-k-idn made with sg13_hv_nmos: one FAIL, kit tier | controls/fail_other_kind.txt |

Each control runs every simulation of the members it does not break: 69 to 71 simulations, two minutes or a little
more on aibox with four at once. A member whose netlist is not held is not simulated at all, at any of its corners.

## The kept passing run (controls/pass_generator.txt)

These figures are the gate's own, printed by `check.py` with the passing stub. They are not the work's.

| member | tier | slow | typical | fast | line | verdict | ratio |
|---|---|---|---|---|---|---|---|
| sky-k-idn | kit | | 3.67621 mA | | 3.039 to 3.981 | PASS | 1.0468 to 3.512 |
| sky-k-idp | kit | | 1.45105 mA | | 0.917 to 1.777 | PASS | 1.0772 to 1.347 |
| sky-k-rpoly | kit | | 48.3422 | | 42.2 to 55.8 | PASS | 1.0030 to 48.2 |
| sky-s-idn | silicon | 736.95 uA | 870.535 | 1004.05 | measured 818.07 | PASS | 0.9397 measured/typical |
| sky-s-idp | silicon | 226.642 uA | 334.519 | 443.611 | measured 291.96 | PASS | 0.8728 |
| gf-k-idn | kit | | 509.962 uA/um | | 430 to 590 | PASS | 0.9999 to 510 |
| gf-k-idp | kit | | 250.345 uA/um | | 210 to 290 | PASS | 1.0014 to 250 |
| gf-k-rpoly | kit | | 356.031 | | 280 to 420 | PASS | 1.0172 to 350 |
| gf-s-idn | silicon | 430.297 uA/um | 509.962 | 590.504 | measured 508 | PASS | 0.9962 |
| gf-s-idp | silicon | 210.55 uA/um | 250.345 | 290.465 | measured 254.1 | PASS | 1.0150 |
| gf-s-match | silicon | | n 27.18 mV, p 25.66 mV | | 20 to 30 | PASS (each) | 1.0870, 1.0265 to 25 |
| sg-k-idn | kit | | 479.153 uA/um | | 380 to 600 | PASS | 0.9982 to 480 |
| sg-k-idp | kit | | 203.086 uA/um | | 170 to 270 | PASS | 0.9446 to 215 |
| sg-k-vtn | kit | | 0.499721 V | | 0.43 to 0.55 | PASS | 0.9994 to 0.50 |
| sg-k-vtp | kit | | 0.460688 V | | 0.41 to 0.53 | PASS | 0.9802 to 0.47 |
| sg-k-rppd | kit | | 260.544 | | 235 to 285 | PASS | 1.0021 to 260 |
| sg-s-idn | silicon | 3.8227 mA | 4.79153 | 5.80603 | measured 4.427 | PASS | 0.9239 |
| sg-s-idp | silicon | 1.614 mA | 2.03086 | 2.61244 | measured 1.932 | PASS | 0.9513 |
| sg-s-ring | silicon | 274.293 MHz | 298.054 | 323.031 | none | report | 2.2787 to 130.8 MHz |

The further figures the between-corners rows ask for (second biases, and SG13G2's thresholds by the page's method) are
in the kept run, each at each corner with its ratio. No line hangs on them. Among them, sky-s-idp at a 0.1 V drain
gives 51.7292 uA at the typical corner against the measured 30.155 uA (ratio 0.5829), and even the slow corner gives
39.6926 uA. The schematic ring is 2.28 times the measured frequency.

## Time

Measured on aibox by `date` around each command, `env/run` included; seed 20261213; four simulations at once.

| unit | seconds |
|---|---|
| the gate's own tests | 25 (the tests themselves: 0.654 s) |
| control pass_generator | 142 |
| control fail_other_size | 144 |
| control fail_source_sets_figure | 159 |
| control fail_typical_for_slow | 140 |
| control fail_other_kind | 133 |
| the gate's command on a work like the stub | about 120 to 140 (the kept runs' own "whole run" lines say 117 to 142) |

With `--jobs 1` a run would take about four times as long. That figure is a belief, not measured.
