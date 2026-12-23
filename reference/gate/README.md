# Gate R: the reference circuits of the three kits

Parcel R makes the reference circuits of PLAN amendments A17 to A21. A pass of this gate exercises the netlists the
work gives, which the gate holds by name, simulates and measures itself; it does not show that they were made by the
generator's own steps (see "What a pass exercises, and what it does not"). This gate was written before the work. It
judges the nineteen members of `spec/reference.json` that the file gives to R (`built_by: "R"`). The three members
built by X (gf-k-wire, gf-k-plate, gf-s-ring) are named in one report line, and nothing here judges them.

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
  - For each micron (the entry's `divide_by_width` is `true`), it is divided by the row's drawn width `w_um`.
- **A figure at a second bias.** The drain's source is swept 0.01 V either side of the value asked, and read there.
- **A threshold.** The gate's source is swept from 0 to 1.2 V in 1 mV steps, one step past the last point read, and
  the current is read at each of the 1201 points.
  - The slope at each inner point is the central difference.
  - The greatest slope is the first largest: of two slopes exactly equal the first is taken (the comparison is
    `slope > best`; the test's curve with equal greatest slopes at points 2 and 6 gives point 2), but two slopes
    equal on paper can differ in their last bit, and then the one larger by that bit is taken, which may be the
    later (the verifier's segments 0.3 to 0.5 and 0.8 to 1.2 gave point 91, in the second).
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

Two gaps of `sim/kits.py` for gf180mcuD are filled by the gate (`authority.json` `runner_additions`). By the lead's
decision of 2026-12-13 they stay the gate's own, and `sim/kits.py` is not changed for them:

- the poly resistor's section `.lib .../sm141064.ngspice res_typical` (or `res_ss`, `res_ff`), in the resistor's
  decks;
- the mismatch switch `.param sw_stat_mismatch=1`, in gf-s-match's decks.

If `sim/kits.py`'s model lines for a section ever give what one of these lines gives, the file part fails by name for
that kit, section and addition (`runner_overlap_faults`), and the gate does not add that line a second time. "What it
gives" is the same file and section of a `.lib`, or the same file of an `.include`, whatever the spacing, the quotes
or the section's case; or the same parameter of a `.param`, whatever its value. The runner and the gate must then
change together. Such a change of the runner is not harmless: the runner's lines go into every deck of the kit, so
with the mismatch line there every gf180mcuD device would vary, gf-k-idn among them, and the gate's run without the
line would vary too.

## Lines

| kind | PASS when | reported beside it |
|---|---|---|
| inside | `min <= result <= max` at the typical corner, both ends inside | the ratio to the row's figure; the band's percent below and above its reference; the result's percent from it |
| between_corners | `line.measured` between the slow and the fast results, either order, ends inside | the ratio of measured to typical; each further figure the row asks for, at each corner, with its ratio; a slow result above the fast one, printed as a FINDING |
| no line (sg-s-ring, the one member `authority.json` names `without_line`) | nothing | the result at each corner; the ratio to 130.8 MHz; the report's 223.9 and 188.8 MHz beside it |
| any other (a null line not so named, or a kind this gate does not know) | never: a FAIL by name | nothing |

## The file held (property 11) and the numbers in words (property 1)

Each check of the file, and what it fails:

- **Members against entries.** A member built by R with no authority entry fails by name, and so does an entry for
  anything else.
- **A member with no line.** A member built by R whose `line` is null fails by name unless `authority.json` names it
  as a member without a line (its entry's `without_line`, whose words "no line" are found again in the member's
  `line_words`). A member so named that has a line fails too. Only sg-s-ring is so named. When the results are
  judged, only a member so named gets the report lines of a member with no line; any other member whose line is not
  one this gate judges is a FAIL by name there as well.
- **Line kind.** A line kind that is not `inside` or `between_corners` (both listed in the file's `line_kinds`) fails.
- **Line fields.**
  - A missing field fails, and so does a number that is not finite.
  - A `min` not below its `max` fails; a `min` equal to its `max` is among them.
  - A unit `authority.json` does not convert fails.
  - So does a tier other than `kit` or `silicon`.
- **divide_by_width.** Where an entry gives it, its value must be `true`, or the file part fails by name; a member
  that is not divided does not give it. The result is divided by `w_um` exactly when it is `true`.
- **Numbers in words.** Every number `authority.json` takes from words sits beside those words. On every run the gate
  finds the words again in the member's field (`made`, `figure_words`, `conditions_words`, `line_words`), and finds
  the number written in them as a whole number: its magnitude, as itself or times 1e6, with no digit or point just
  before it and no digit, nor a point and a digit, just after it (trailing zeros after its point are the same
  number, so 0.5 is found in "0.50"). So 8 is not found in "1.8 V", nor 3.51 in "3.512", and 1.8 is found in "1.8V".
  A value of 0 is taken as written when the words hold `0` whole or say "at the source" (for instance, "body at the
  source").
- **Which of the words' numbers a value is, is not held.** Where the words give two numbers, either is found for the
  one field. And because the magnitude is also sought times 1e6, a value a million times too small is found too
  (1.8e-06 in "1.8 V"). Where a field is used only by the report lines (`ratio_to`, `band_reference`), nothing
  else holds its value. On this tree the check finds no fault in sky-k-idn's `band_reference` set to 13 (its words
  give 13 and 3.510), nor in its `ratio_to` set to 3.512e-06. The second verifier (WGR2) ran the gate on that member
  alone with each on its copy of the tree: two part runs with no FAIL line, which give no verdict. The seam's
  verifier (WSR) ran the whole gate with each on its copy, on the passing stub: both runs passed, and each differed
  from its unchanged run in one report line.
- **The sign is not held by the words.** A row's words give magnitudes and say "with the signs turned", so a value
  of -1.8 is found in "1.8 V". The sign of a bias is held where the netlist is held: its bias against the
  authority's signed value (`hold_device`).
- **The writer's choices.** Each choice carries `choice` (the ledger entry where it was written before any simulation)
  and `why`. The gate reads neither.

The fields the file could carry so that no number is taken from words are in `authority.json`'s `proposed_fields`.

**What a misshapen file ends in.** The thirty kinds the verifier WGR tried, made again on this tree one at a time
(`probes/misshapen.py`, kept output `probes/misshapen.txt`; each a part run with `--only`, which ends where a whole
run prints its verdict with `part run (--only ...): no verdict`, by `finish`):

| what ends the run | kinds (the verifier's numbers) |
|---|---|
| a FAIL by name, then the run's end (a whole run: `GATE R: NOT PASSED`) | f01 an entry taken out; f02 an entry added; f03 an unknown line kind; f04 min above max; f06 min not a number; f08 an unknown tier; f09 an unknown builder; f10 words not in their field; f11 a value's sign turned (by the netlist's bias); f12 a value that stands only inside a longer number; f14 a model file's hash; f15 a model file not listed; f16 divide_by_width false; f19 the file's line kinds empty; f20 a fixed parameter changed (by the netlist); f22 a device's line null; f28 a quoted model line moved; f29 a measured figure negative (by the line); f30 a member taken out of the file |
| a FAIL by name, then a traceback and no verdict | f05 a unit the authority does not convert (KeyError); f07 a max written as text (TypeError); f13 a unit taken out of the authority (KeyError) |
| a traceback alone, no FAIL and no verdict | f17 a between-corners member given one corner (KeyError 'slow'); f18 authority.json not JSON; f24 spec/reference.json missing; f25 a manifest missing (each FileNotFoundError or JSONDecodeError) |
| no FAIL: the run's end (a whole run would pass) | f21 after_a_result true; f23 gf-s-match's unit V; f26 a choice entry blank; f27 the ring given the typical corner only |

A traceback exits with a code that is not 0, but it is not a verdict, and the one command treats a crash as showing
nothing. The four kinds that end in no FAIL are limits, stated below.

**What holds `spec/reference.json` as a whole.** The registry holds no hash of that file, by the lead's decision of
2026-12-13. Two things hold it: the lead's test class `ReferenceSet` in `tests/test_plan_amendments.py`, which runs
in the one command, and this gate's file part. Field by field, as their code reads:

| field | `ReferenceSet` holds | this gate holds |
|---|---|---|
| (each member) | it has exactly the fourteen fields below | nothing of the set of fields |
| id | unique; of the form `sky`, `gf` or `sg`, `-k-` or `-s-`, a name; the ids are those of the rows of A18's, A19's and A21's tables, one row each | that each member built by R has an entry and no entry is for another |
| kit | one of `env/kits.json`'s kits | which kit's devices and sections the entry uses |
| tier | one of the file's tiers, and the one the id's letter names | `kit` or `silicon`; it names the part a line is printed in |
| quantity | words, not empty; not held to the plan | read by nothing |
| made, figure_words, conditions_words, line_words | words, not empty, each the cell of the member's row in the plan's tables word for word | the words each authority entry quotes are found in them |
| line | null only where `line_words` begin "no line"; else a kind the file names with exactly its fields, its numbers above 0, an inside `min` below its `max`, each number standing whole in `line_words`, and `line_words` holding the kind's word ("inside", "between") | its kind one this gate knows; its fields present; its numbers finite; an inside `min` below its `max`; null only for a member named without a line |
| line.unit | present, and nothing more: not held to the words | converted by `authority.json`'s `units`, or a FAIL |
| source | words, not empty; not held to the plan | read by nothing |
| read | two rows, the first a surveyor's (`RS` and a digit), the second a second reader's (`RR` and a digit) | read by nothing |
| built_by | one of the file's builders; not held to the plan | which members are this gate's; an unlisted builder fails |
| known_before | words (may be empty) | read by nothing |
| after_a_result | true or false; a member not false must be named beside "after" in the plan | read by nothing |
| decided, about, the words of tiers, line_kinds and built_by | nothing but the line kinds' names | `decided` is printed; the line kinds' names are read; nothing else |

So a change of a member's `source`, `quantity` or `known_before`, of its `read` within the two rows' form, or of a
line's unit to another unit the authority converts, passes both. A member moved from R to X or from X to R passes
`ReferenceSet` and fails this gate's file part (an entry for a member not built by R, or a member built by R with no
entry).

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

A pass exercises the netlists the work gives: the gate holds each by name, then simulates it and measures it itself.
Holding them asks these of the work's netlists, and a pass shows that they have them:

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
whose sizes change from run to run, and the drawn devices carry no line. So a pass does not show that the netlists
were made by the generator's own steps (A17's kit profile, sizing, netlist and setup): it shows that the netlists the
work gave are the members' circuits as held here.

### What A17 says a pass will not show

- **A cell of a lane.** The reference circuits are simple.
- **Fast circuits.** No surveyor reported a measured circuit at 1 GHz or above on any kit. The one figure at that
  speed was simulated, and no second reader checked it.
- **The models away from the measured point.**
- **Silicon, where only the kit's own numbers were met.**
- **Whose fault a miss is.** A miss against measured silicon does not say whose it is. The sources leave open what was
  simulated, what supply the chip had and whether the result is understood. So the source, the model, the extraction
  and the generator are each a candidate.
- **A wide band.** A pass by a wide band is weak. The band's width is printed beside each result that is judged
  against a band (an `inside` line: twelve members). For eleven of them it is worked from the line and the entry's
  `band_reference`; for gf-s-match it is words typed in `check.py` ("+-20 % of 25 mV"), worked from neither. A
  between-corners line has no band: its result is printed with the two corners it must lie between, and no width.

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

### What A20 adds (SG13G2's ring, the fuller report)

A20 says it does not show these, which hold for this gate as for the plan:

- That the fuller report, if it were built, would say no more than its text and its results folder do: nobody here
  has seen it built.
- That the tables and logs in that results folder are the same files as those in the first report's data folder:
  nobody has compared them.
- That the source is right where three readers agree about what it says.
- Which revision of the text was read: only the branch's name and the time of each reading are known; the results
  folder's list of commits shows a single commit, c32ae7a.
- What the report's pictures and plots show.
- Everything A17, A18 and A19 list.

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

  They were written in GR's ledger before any simulation and are in `authority.json`. Every entry that carries
  `choice` is in the table below ("The writer's choices, entry by entry").
- **The 0.1 V drain of gf-s-match's p devices** is taken from the row's n-device words with the sign turned.
- **400 pairs.** 400 pairs resolve a one-sigma spread to about +-6.9 percent at 95 percent. A true spread within that
  distance of 20 or 30 mV can read on either side of the line.
- **The mismatch is the kit's.** It comes from per-instance `agauss` in its subcircuits, switched on by the gate's
  line. The line's effect is shown by the run without it, but the gate reads nothing of the kit's own figures for
  the spread.
- **The drawn devices are held and simulated, never judged by a number.**
- **No published netlist is simulated as it stands.** A17 asks for that check beside the generator's; this gate does
  it for no member.
- **The drawn devices are few.** One a kit, each a device (no resistor, pair or ring), at the typical corner only,
  with the kit's supply on gate and drain and the body at the source.
- **The work can read the answers.** It runs with the tree's root as its working directory, so `authority.json` and
  `check.py`, with every size, bias, section and temperature the gate holds, are there for it to copy.
- **The gate's parse is its own.** A form that ngspice reads otherwise than the gate (a node named `gnd`, a comment
  form the gate does not list such as `//`, a line separator other than a new line, a backslash continuation) is
  covered only as far as somebody has tried it.
- **Parameters and sizes.** A parameter the authority's `fixed` list admits is held to one value, but nothing shows
  that the kit's subcircuit takes it under that name. A size equal within 1e-9 relative, written in another form of
  the same number, passes; nothing shows that ngspice reads the same number.
- **The corners are a choice.** slow is `ss`, typical `tt` (gf180mcuD: `typical`) and fast `ff` on every kit; `sf`
  and `fs` are not run, and for ihp-sg13g2 the runner pairs the resistor and capacitor corners with the transistors'.
- **The kit tier is simulated at the typical corner only.**
- **The threshold's rule has limits of its own.** Noise in the current, a plateau, or a greatest slope at either end
  of the sweep is judged by the rule above; whether the rule is the page's own way is not shown, since the page gives
  no grid.
- **The threshold sweep ends at 1.2 V.** A greatest slope beyond it is not seen.
- **gf-s-match runs the same four seeds every time,** so a pass shows one draw of the mismatch.
- **No member measures matching on sky130A or ihp-sg13g2.**
- **A resistor's result is ohms over drawn squares.** End and contact resistance and the gap between drawn and
  electrical width are inside it, and the published sheet figure's own test structure is not known.
- **A line's unit is not held to its result's kind.** A unit `authority.json` converts passes whatever it measures:
  gf-s-match given the unit `V` is still judged in mV and passes (kind f23 above). `judge_pairs` does not read the
  line's unit.
- **The sign of a value is not held by the words** (see "The file held" above); the netlist's bias holds it.
- **A choice entry is held to nothing in the file.** An entry that carries `choice` names a ledger entry the gate
  does not read, and an entry with its `choice` made blank passes (kind f26 above).
- **Numbers in lists** (`seeds`, `sweep_v`, `tran`) and the numbers under `source_read` are held to no words.
- **The quotes are walked under the members only.** No words hold a kit's own numbers in `authority.json`
  (`supply_v`, `temperature_c`, `least_length_um`, `scale`) or the factors of the file's `units`. A kit's `scale_quote`
  (only sky130A gives one) is read by nothing, and so is every `standing` (`confirmed` or `assumed`, beside 194
  values of the file).
- **The three scripts under `probes/` are run by nothing:** not by the gate, its tests or its controls, and no file
  outside this directory names them. Their kept outputs are the second round's own runs and are made again by no
  check.
- **`after_a_result` is read by nothing in the gate:** a member set to `true` passes (kind f21 above).
- **Other fields of `spec/reference.json` are read by nothing in the gate:** `quantity`, `source`, `read`,
  `known_before`, and the words of `tiers`; `decided` is printed only, and `line_words` is read only through the
  quotes (the table "What holds `spec/reference.json` as a whole" above).
- **A member's corners come from `authority.json` alone.** The row's words ("at the slow, typical and fast
  corners") are not held to them, and a between-corners member given only the typical corner ends in a traceback
  (KeyError 'slow'), not a FAIL by name (kind f17 above).
- **The members built by X are not checked by `file_faults`,** their lines among them.
- **The model files are hashed before the work runs, and nothing hashes them after.** If the work could write the
  kit's files, the simulations would read what it wrote. Not exploitable on the image as it is: the verifier found
  none of the 254 model files writable by uid 1000; nothing here holds that.
- **Files the simulator reads that no `.lib` or `.include` names are outside the closure of property 12:** among them
  the six OSDI models that ihp-sg13g2's start-up file loads (psp103, psp103_nqs, r3_cmc, mosvar, cap_cmomi,
  cap_cmomf), and any file found by a relative name.
- **A process the work leaves behind is neither waited for nor ended.** During the simulations it could rewrite a
  deck between its listing and its start (the gap `sim/spice.py` states), write to the gate's output, or change files
  a later run rests on. Not probed.
- **The tree's top is first on the gate's `sys.path`** (`check.py`'s `__main__`). A module the gate first imports
  after the work ran would be taken from the tree's top if the work wrote one there; `sim` is imported before the
  work runs. Not probed.
- **The work's output is shown only when it fails,** and then only its last 600 characters. The work has 300 s, each
  simulation 600 s (`sim/spice.py`'s default), and the whole run no limit.
- **Some functions are held by no test at a known input.** Since the second round tests hold `current_of`'s sign,
  the threshold deck's last point, the threshold's failure and the division by width in `judge_member`, the
  resistor's current direction, `model_files_check`'s hash comparison (on a made-up kit), `judge_pairs`' checks that
  both devices vary and that the run without the line is flat, and the corner's temperature. Still held by no test
  at a known input: the current, second-bias, resistor and ring decks (`deck_current`, `deck_second_bias`,
  `deck_resistor`, `deck_ring`), the reading of the simulator's output (`simulate` and `sim/spice.py`),
  `threshold_of` (but for a failed sweep), `judge_drawn` and the running of the work (`run_work`). The kept
  controls exercise them only as a whole.
  This list is not whole, and nobody has listed every rule that no test holds. Ten breaks of rules outside it,
  made one at a time by the second verifier (WGR2) and again by the lead on this `check.py`, each left all 69
  tests passing: the corner's tolerance made 1e-4 absolute (`corner_faults`: no test puts a supply or a
  temperature just past the tolerance); a `.param` name's case and a `.lib` path taken as written
  (`line_gives`); the pairs' body-to-source bias, and their one shared gate node (`hold_pairs`); the pairs'
  sweep begun at 0 and not at the source (`deck_pairs`); the pairs' spread made 1.1 times itself
  (`judge_pairs`); the body of the ring's p devices (`hold_ring`); the drawn length's upper end
  (`draw_devices`); and the tier check (`file_faults`). An eleventh, the threshold's gate voltage not taken from
  the source, is in `threshold_of`, named above. The tolerance of the resistor's current is probed by no test.
- **The kept controls run one seed of the drawn devices,** 20261213.
- **The number of simulations at once is shown not to matter only for the runs made.** The passing stub at seed
  20261213 printed the same lines with one at a time as with four (the second round's run), and the verifier WGR
  found the same for one, four and eight; nothing holds it for another work, seed or host.

## The writer's choices, entry by entry

Every entry of `authority.json` that carries `choice`, listed by a script over the file (23 entries). Each names
the same ledger entry, GR's of 2026-12-13 00:59:35 -0700, written before any simulation. The gate reads neither
`choice` nor `why`.

| member | field | value | why (the entry's words) |
|---|---|---|---|
| sky-k-rpoly | current_a | 0.0001 | no current is stated for this row; 100 uA is the one measurement current stated in the set (gf-k-rpoly) |
| sky-k-rpoly | l_um | 100 | the row leaves the count of squares to the gate's writer: 10 drawn squares |
| sky-k-rpoly | w_um | 10 | the row leaves the width to the gate's writer: a wide resistor, nearest the sheet itself |
| gf-k-idn | vbs_v | 0 | the row states no source or body: source and body at 0 V, as gf-s-idn's row states for the same device |
| gf-k-idp | vbs_v | 0 | as for gf-k-idn: the body at the source |
| gf-k-rpoly | l_um | 50 | the row gives the width only: 10 drawn squares, as for the other two resistors |
| gf-s-match | copies | 100 | pairs of each kind in one deck |
| gf-s-match | seeds | [1, 2, 3, 4] | four decks of each kind, 400 pairs of each kind |
| gf-s-match | sweep_v | [0.2, 1.3, 0.002] | \|Vgs\| from 0.2 to 1.3 V in 2 mV steps |
| gf-s-match | temperature_c | 25 | no temperature is stated; the gf rows' 25 C |
| gf-s-match | vbs_v | 0 | the row states no body: the body at the source |
| sg-k-vtn | sweep_v | [0.0, 1.2, 0.001] | Vgs from 0 to the kit's 1.2 V in 1 mV steps; slope by central difference; greatest slope the first largest |
| sg-k-vtn | vgs_v | 1.2 | the netlist's gate bias, which the gate's sweep replaces: the kit's 1.2 V |
| sg-k-vtp | sweep_v | [0.0, -1.2, -0.001] | Vgs from 0 to the kit's 1.2 V in 1 mV steps; slope by central difference; greatest slope the first largest |
| sg-k-vtp | vgs_v | -1.2 | the netlist's gate bias, which the gate's sweep replaces: the kit's 1.2 V |
| sg-k-rppd | current_a | 0.0001 | no current is stated; 100 uA, as for sky-k-rpoly |
| sg-k-rppd | l_um | 100 | 10 drawn squares, as for the other two resistors |
| sg-k-rppd | w_um | 10 | the row: '2 um wide or wider'; 10 um, the width of the sky130 resistor |
| sg-s-idn | threshold.sweep_v | [0.0, 1.2, 0.001] | as for sg-k-vtn |
| sg-s-idp | threshold.sweep_v | [0.0, -1.2, -0.001] | as for sg-k-vtp |
| sg-s-ring | fingers_choice | "ng" | the widths as fingers of one device: w the total, ng the count; the rows read do not say whether as fingers |
| sg-s-ring | temperature_c | 27 | 'room temperature with no number': the page's general 27 C and the models' measurement temperature |
| sg-s-ring | tran | {"step_s": 5e-12, "stop_s": 2.5e-07, "first_rise": 11, "last_rise": 21} | frequency = 10 / (t21 - t11) at half the supply at the first stage's output |

gf-s-match's sizes (W 0.44 um, L 0.28 um) are the row's, not a choice.

## What was expected before the sizes were fixed, and a sweep of the resistors' sizes

**What GR's ledger shows.** The entry of 2026-12-13 00:59:35 -0700, which fixes the choices above, says "Measured:
nothing simulated" and writes figures expected from the kit files, not from a simulation, beside the choices:

- sky-k-rpoly: from the kit's `rp1=48.2`, `tol_poly = 0.0`, `poly_dw = -0.056u` and the model's width offset, about
  48.2 to 48.5 ohm a square at 10 um, with a much narrower resistor giving more;
- gf-k-rpoly: the body's 350 a square at typical (`rsh_ppolyf_u=350`), and about 356 expected;
- sg-k-rppd: `rsh_rppd = 260.0` in the kit file, against the row's 260;
- gf-s-match: about 27 mV for an n pair's difference and about 25 mV for a p pair's, from the kit's mismatch
  parameters and the row's size.

So the writer knew, before any simulation and from the files alone, roughly what the chosen sizes would give. The
ledger gives no expected figure for any other size, beyond its words that a much narrower sky130A resistor would
give more.

**A sweep of width and squares** (`probes/resistor_sweep.py`, kept output `probes/resistor_sweep.txt`, run on aibox
on 2026-12-13). Each resistor at several widths and at 2, 10 and 50 squares, held and simulated as the gate does
(`hold_resistor`, the runner additions, `deck_resistor`, `sim/spice.py`), the result ohms between the terminals over
drawn squares, at 100 uA and the typical corner:

| member (line) | width um | 2 squares | 10 squares | 50 squares |
|---|---|---|---|---|
| sky-k-rpoly (42.2 to 55.8) | 0.35 | 57.228 FAIL | 57.2279 FAIL | 57.228 FAIL |
| | 0.4 | 55.897 FAIL | 55.897 FAIL | 55.897 FAIL |
| | 0.5 | 54.1345 | 54.1345 | 54.1346 |
| | 1 | 50.923 | 50.9231 | 50.9232 |
| | 10 (the gate's, 10 squares) | 48.3421 | 48.3422 | 48.3422 |
| | 20 | 48.2064 | 48.2064 | 48.2064 |
| gf-k-rpoly (280 to 420) | 1 | 432.026 FAIL | 381.453 | 371.338 |
| | 5 (the gate's, 10 squares) | 365.729 | 356.031 | 354.092 |
| | 20 | 353.902 | 351.496 | 351.016 |
| sg-k-rppd (235 to 285) | 0.5 | 326.918 FAIL | 270.918 | 259.718 |
| | 1 | 293.45 FAIL | 265.45 | 259.85 |
| | 10 (the gate's, 10 squares) | 263.344 | 260.544 | 259.984 |
| | 20 | 261.672 | 260.272 | 259.992 |

The table above is a selection; the kept output has all 60 sizes (sky130A also at 0.7, 2 and 5 um; gf180mcuD at 2
and 10 um; ihp-sg13g2 at 2 and 5 um), and every size not shown passes. sky130A's figure hardly moves with squares
and falls with width, failing below 0.5 um; the other two fall with squares (their end resistance is inside the
figure) and fail only at 2 squares and narrow widths. Every size of 10 squares or more and 0.5 um or wider passes on
all three kits. So the gate's sizes are not the only ones that pass, and they are not near a line's end; a sky130A
resistor narrower than 0.5 um, or one of 2 squares at 1 um or less on the other two kits, would fail. The sweep
changes no choice.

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
| divide_by_width | `file_faults`: where given it must be `true`; the result is divided by w_um exactly when it is `true` |
| without_line | `file_faults`: given only for a member whose line is null (sg-s-ring), its words found in `line_words`; it alone lets a member reach the report lines of no line |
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

The tests (`tests/test_gate.py`) are 69 in all:

- the first round's 32: 19 scenarios on the gate as it is, 12 breaks, and 1 test that there is one break for each
  property;
- the second round's 37: 17 scenarios, 18 breaks, and 2 tests of the second table: the scenarios its breaks name
  are exactly that table's scenarios, and its breaks whose ids begin with `w` are the verifier WGR's eleven.
  Neither test looks at a break's text. That a break's old text stands exactly once in `check.py` is checked
  where each break's own test makes the broken text (`load_check`).

No test simulates. The band comparisons are given their results directly, and where a test needs a simulator's
result it is given one made up (a `results` table, or a made-up kit for `model_files_check`).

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

The second round's table. Each break is one text change in `check.py`, made in a copy; the w-breaks are the
verifier WGR's own. Each was run with the whole suite (`probes/breaks_harness.py`, kept output
`probes/breaks_harness.txt`): against a baseline of 69 tests all passing, each break made its own scenario fail.

| break | scenario | what the scenario checks | the break |
|---|---|---|---|
| c1a | r2_c1_no_line | the tree's files have no fault; sky-k-idn's line made null fails the file part by name; sg-s-ring with its `without_line` taken out fails; sky-k-idn named without a line while its line is given fails; sky-k-idn judged with its line null is a FAIL by name with nothing reported; sg-s-ring is reported in MHz with no FAIL | the file part's check made `False` |
| c1b | r2_c1_no_line | (the same) | the report branch taken for any null line |
| c2 | r2_c2_whole_number | seventeen cases: the number whole; inside a longer number after and before its point; a digit just before, just after; beside a unit with no space; a point ending the sentence; a trailing zero; a trailing digit not a zero; ".0" after a whole number; "0" after a whole number with no point; times 1e6, whole and inside a longer number; the sign turned (not held); 0 as "at the source", 0 whole, 0 inside "0.05" | the search made a substring test |
| c3 | r2_c3_runner_overlap | eight cases: nothing given (both lines added); the resistor's line with two spaces; quoted with its section in capitals; the parameter at another value, spaced; the parameter in section ss only (a fault for ss, added at typical); another section of the same file, the same section of another file, another parameter (no fault, added) | nothing counted as given |
| c4 | r2_c4_divide_by_width | true passes; false, null, 10, 1 and the word "true" in an entry, and bare false and bare null, each fail by name; bare true passes; a member not divided gives none; 5.1 mA with true gives 510 uA/um and passes, with none 5100 uA/um and fails | the value's check made `False` |
| w04 | r2_w04_first_of_equal_slopes | equal greatest slopes at points 2 and 6 give point 2, threshold 0.75 and slope 1.0; the later greater gives 6; the earlier greater gives 2 | `>` made `>=` |
| w07 | r2_w07_current_sign | n: -1e-3 and -1e-15 A pass; 0, 1e-15 and 1e-3 A fail; p: the same with the signs turned; the magnitude always the current's | the sign check made `True` |
| w08 | r2_w08_per_micron_by_width | gf-k-idn at 5.1 mA gives 510 uA/um, sg-k-idn at 4.79153 mA gives 479.153 uA/um, both divided by W 10 um, not L | divided by `l_um` |
| w11 | r2_w11_source_to_node0 | each source to node 0 held; the drain's source written to the source node, or to the body node, and the gate's to the drain node, refused | node 0 not checked |
| w12 | r2_w12_resistor_current_direction | 100 uA from node 0 into the first terminal held, and -100 uA written the other way held; 100 uA out of it refused, and -100 uA written into it refused | the direction taken as its magnitude |
| w13 | r2_w13_hash_compared | on a made-up kit: the hashes agree (PASS); authority.json's hash differs, the manifest's hash differs, a file read and not listed (each a FAIL by name) | the hash check made `False` |
| w15 | r2_w15_threshold_sweep_end | the `.dc` line runs one step past the last point (`.dc vg 0 1.201 0.001`), with 1201 points and the last measurement at the last point: n, p, with the drain held, with the source at 0.3 V | the sweep stops at the last point |
| r1 | r2_r1_threshold_failure | a failed threshold sweep fails by name and nothing is judged against the line (run1's fault) | the drain current taken as the threshold |
| w16 | r2_w16_flatness | the run without the line: a range of 0 and of 0.9e-9 V passes; 1e-9 V (the bound), 1.1e-9 V and 0.109 V fail; each kind | the bound made 1e9 |
| w17 | r2_w17_draw_varies | over seeds 1 to 40, on every kit, W and L each take more than one value, both kinds are drawn, W lies from 1 to 10 um and L from the kit's least length to 1 um | W fixed at 7.0 |
| w20 | r2_w20_pairs_vary | every device varied passes; one pair's two thresholds equal, the second devices all one value, the first devices all one value, each fail by name; each kind | only the first devices' spread checked |
| w21 | r2_w21_corner_temperature | as asked passes, and 27 x (1 + 5e-10) C passes; 25 C where 27 C is asked, 27.001 C, the temperature as `true`, 1.21 V and section ss each fail | the temperature not checked |
| m1 | r2_file_min_max | the file's 3.039 to 3.981 passes; min equal to max fails by name; min 1e-9 below max passes; min 1e-9 above max fails, and so does min above max | `not min < max` made `min > max` |

Where a simulator would be needed: none of these breaks needs one to be caught. What the made-up results stand in
for (that ngspice gives those measurements for those decks) is shown only by the kept controls.

What the tests do not show:

- That the decks measure what they say. Only the kept controls show this, by running them.
- That `model_files_check` holds the real kits' files: the test runs it on a made-up kit; on the real files it runs
  only in the image.
- That the functions listed in "Some functions are held by no test at a known input" above are right.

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

The first round, measured on aibox by `date` around each command, `env/run` included; seed 20261213; four
simulations at once.

| unit | seconds |
|---|---|
| the gate's own tests | 25 (the tests themselves: 0.654 s) |
| control pass_generator | 142 |
| control fail_other_size | 144 |
| control fail_source_sets_figure | 159 |
| control fail_typical_for_slow | 140 |
| control fail_other_kind | 133 |
| the gate's command on a work like the stub | about 120 to 140 (the kept runs' own "whole run" lines say 117 to 142) |

The second round, measured on aibox on 2026-12-13 by `date +%s` inside the container around each command
(`env/run` not included); seed 20261213:

| unit | seconds | the run's own "whole run" line |
|---|---|---|
| control pass_generator, four at once | 120 | 120 s |
| control fail_other_size | 119 | 119 s |
| control fail_source_sets_figure | 120 | 121 s |
| control fail_typical_for_slow | 117 | 117 s |
| control fail_other_kind | 122 | 121 s |
| pass_generator with `--jobs 1` | 370 | 370 s |

With `--jobs 1` the passing run took 370 s against 120 s with four at once, about three times as long. Its printed
lines were the same as the four-at-once run's and the kept control's, but for the line that says how many
simulations ran at once ("1 at once" for "4 at once"), the seconds masked as `gates/run`'s steady comparison masks
them.

## Who has read this gate

Two verifiers told to refute have read it, and a third its seam, each on a copy with five planted errors. Their
reports are in the lead's working ledger, which is not in this tree (the copy under `ledger/` ends on 2026-12-11).

- **WGR** read the first round (commit c23761f) on 2026-12-13 and found two of the five planted errors. What it
  found of the gate itself is the second round's work: C1 to C4, the tests owed and the sentences S1 to S8.
- **WGR2** read the second round (e531959) the same day and found all five. It found no wrong verdict, crash or
  hang on what an honest work and an unchanged `authority.json` give. Six places of this file that it found untrue
  or short were mended by the lead at the gate's seam; no verifier had read those mends when they were made. The
  cases it found that no test holds are not mended and are owed to a later round: eleven breaks of its making are
  named under "Some functions are held by no test at a known input", and the other cases stand only in its report.
- **WSR** read the seam the same day (the gate's registration and the lead's mends, up to commit 6f6f0d5) and found
  all five. Six places that it found untrue or short, three of them in this file, were mended by the lead; no
  verifier has read those mends.

With the seam of the cell gates parcel R's work, `reference/generator.py`, is in the tree. Its own README,
`reference/README.md`, names no verifier's reading of it, and none is named here. The gate has been run on its stubs,
and by the verifiers on stubs and files of their copies that they changed. It has been run on the work. Parcel R's
README gives the gate's measurement of each member on the generator as commit 55647be has it, on aibox on 2026-12-21,
and does not say who made that run ("The members"). The files of `reference/` are in this tree as commit ae5fe5e has
them, but for this file, by `git diff` of ae5fe5e and this tree. Of those files, `reference/README.md`,
`reference/rows.py`, `reference/tests/breaks.py` and `reference/tests/test_rows.py` differ between 55647be and
ae5fe5e, by `git diff` of the two; the generator, `reference/kitbook.py`, `reference/choices.json`, the gate's code
and `authority.json` do not. A writer under the lead's brief (SH1) ran the generator on aibox on 2026-12-22 on two
requests, twice on each, on a copy of 55647be and on a copy of this seam's tree as it stood just before this paragraph
was mended a fourth time (commit a94bd8f). The first request held the nineteen members alone, with the corners the
gate asks of each and gf-s-match's copies, and no drawn device (901 bytes, SHA-256
3328d6a1552a05fa64ad0bf00f98c4563bab02c784090c25614f786610755d12): its four answers were byte for byte the same,
42,223 bytes of SHA-256 b9ded36c99199e2bcff5375ebfacbfb659fd1fa61f12779c2742f345ef5f2006. The second was the request
the gate makes at its kept seed, 20261213, the seed "The members" names: the same members, corners and copies, and the
three devices the gate draws at that seed (1,543 bytes, SHA-256
feabb617e1c51cd37d08a3891be9118c85016a1395ecbab8a531deb277e74494): its four answers were byte for byte the same,
43,196 bytes of SHA-256 bdf095928e9aad1622c2dd2bea75a1bbaaa5dc7e6f1fdbcb9cd3310e814ea8ac, and in each the members were
as in the first request's answer. So on both requests this tree's work gives the answer of 55647be's generator, whose
measurements "The members" gives. The same writer ran the gate on the work through the one command (`gates/run
--part=gate:R`) on aibox the same day, on that copy of commit a94bd8f, whose gate code and work are this tree's (by
`git diff` of a94bd8f and this tree, which differ under `reference/` in this file alone): the gate printed `GATE R:
PASSED`, with no FAIL in any part, its devices drawn at seed 2025400079 and each member's figure as "The members"
gives it, and the one command printed "gate R passes". That writer's earlier runs were each on a commit whose gate
code is this tree's, by `git diff`. On 2026-12-21, on commit 6de829a, whose files of `reference/` were 8d91b7a's but
for this file (and 8d91b7a's differ from 55647be's in `reference/README.md` alone), the gate printed `GATE R: PASSED`,
with no FAIL in any part and its devices drawn at seed 3134579793, and the one command printed "gate R passes". On
2026-12-22, on commit 4b02f8f, whose files of `reference/` were 7aa5ca1's but for this file (and 7aa5ca1's differ from
this tree's in `reference/README.md`, `reference/rows.py`, `reference/tests/breaks.py` and
`reference/tests/test_rows.py`), the generator gave the first request above the same answer,
b9ded36c99199e2bcff5375ebfacbfb659fd1fa61f12779c2742f345ef5f2006, twice there and twice on 55647be, and the gate
printed `GATE R: PASSED`, with no FAIL in any part and its devices drawn at seed 4048725449, and the one command
printed "gate R passes". This paragraph was mended at the seam of the cell gates by that writer, and mended again by
that writer after the seam merged parcel R at 8d91b7a, at 7aa5ca1 and at ae5fe5e; no verifier had read any of the
first three mends when it was made, and none has read the fourth.
