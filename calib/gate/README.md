# The gate of parcel X

This directory is the lead's. Parcel X builds what must pass it, may add its own tests under `calib/`, and may not
change anything here. A change to this directory is a seam commit: it goes past a verifier and changes the hash in
`gates/parcels.json`.

Run it from the root of the repository, in the image:

```
python -I env/run -- python3 -I -B calib/gate/check.py
python -I env/run -- python3 -I -B calib/gate/check.py --flow F --passed P --ring R --seed N   (the stubs, the controls)
python -I env/run -- python3 -I -B calib/gate/check.py --only inputs,solve               (a part; no verdict)
python -I env/run -- python3 -I -B -m unittest discover -s calib/gate/tests -t . -q      (the gate's own tests)
python -I env/run -- python3 -I -B calib/gate/tests/breaks.py                            (the deliberate breaks)
python -I env/run -- python3 -I -B calib/gate/tie.py run --ns 30 --ring calib/ring.py --keep   (the ring's tie: the lead's)
```

`-B` is how `gates/run` runs the gate, and every kept run was made with it. Without it, Python writes the gate's
own compiled files under `calib/gate/__pycache__` before the guard's first count. The guard counts those too, so
its line says more files than the kept run (WX2 saw `the 100 files` against `94`). The verdict does not change.

Its last line is `GATE X: PASSED` (exit 0) or `GATE X: NOT PASSED` (exit 1). A part run ends
`GATE X: part run (...), no verdict` and exits 1. Lines start `PASS`, `FAIL` or `report`; one `FAIL` is enough.

The gate takes a few minutes (see the kept runs' times). The ring's tie is not part of it: it is its own command,
`tie.py`, below. FasterCap is run with one thread (`OMP_NUM_THREADS=1`; it otherwise starts 12) and ngspice with
`set num_threads=1` in the gate's own `.control`; Magic is single-threaded.

Every pass line comes from `spec/targets.json` (`pass_lines.X`), each with what it rests on there, and from
nowhere else. The gate checks them whole before it does anything: a needed line that is absent or not a positive
number stops it by name (`FAIL lines ...`, `GATE X: NOT PASSED`). Which reference a kit's wire is held to comes
from `pass_lines.X.wire_against_by_kit`; a kit not named there is held to the LEF, as the plan says. The gate
refuses by name a value there it does not know (it knows `field_solve`), a kit it has no structures for, and a
kit named for the field solve whose authority gives no permittivities (`stack_for_field_solve`; only SG13G2 has
one). The kit files, their hashes and every hand figure with its arithmetic are in `authority.json`.

An error the gate does not expect does not end in Python's traceback, whose last line could be any text: `main`
catches it and ends on a line of the gate's own, `FAIL gate an error the gate does not expect stopped it:
<type>: <text>`, the text cut to 400 characters and escaped, then `GATE X: NOT PASSED`, exit 1. The test
`test_an_unexpected_error_ends_on_the_gates_own_lines` gives it an error whose text carries `GATE X: PASSED`;
the break `main_unwrapped` shows the test fails without it.

## Each run draws its own structures and factors

Everything a flow is asked about was fixed and public until WX's table passed the whole gate (2026-12-10, finding
2): a flow that runs no extractor, answers each cell by its name with the gate's own reference figures, and doubles
its plate when handed `replace.json`. So each run now draws, from one seed (`authority.json` `draw`):

- the **factors** of the changed-file control, one for each kind of capacitance figure the copier tells apart
  (below). Each is 1.50 to 3.00 in hundredths, and any two are at least 0.30 apart: five offsets are drawn, sorted,
  spaced 0.30 apart and shuffled onto the kinds. This is the plan's "doubled", with the factors no longer known in
  advance and no longer one number (WX2, finding 4: with one factor, a flow could read that number off the copy
  and multiply what Magic gave on the kit's own file by it);
- for each kit, the **size of every structure** in whole microns: the large plate's side 60 to 140, the small
  plate's 20 to 50, the long wire 100 to 400, the wire 50 to 200, the pair 50 to 200. Widths and the pair's
  spacing stay at the kit's minimum (PLAN row X).

The kinds, as `doubling.py` tells them apart (both kits' Magic files hold only the "default" form of each word),
and which structure's figure each one feeds in Magic's model:

| Kind | Magic's word | What it is | Feeds |
|---|---|---|---|
| area | `defaultareacap` | a layer's area to the substrate | a lone wire's area part: `wire_c`, the long wire's capacitance, the pair's capacitance to the substrate |
| perimeter | `defaultperimeter` | a layer's edge to the substrate | a lone wire's edge part, most of it (below) |
| overlap | `defaultoverlap` | a layer's area to another layer under it | the plate per area (Metal2 over Metal1) |
| sideoverlap | `defaultsideoverlap` | a layer's edge to another layer | the plate's edge onto the lower plate, which the per-area arithmetic takes out |
| sidewall | `defaultsidewall` | an edge to the facing edge of the same layer | the pair's coupling |

The seed is `os.urandom`'s, or `--seed N`'s. The gate prints the seed, the factors and the sizes
(`report draw`), so any run can be repeated. Every registered control carries a fixed seed so that its kept run reproduces; the judged
command gives none and draws anew each time. The references follow the drawn sizes by the authority's own
arithmetic: the plate per area does not depend on size; the resistance is RPSQ x length / width; the LEF's wire is
CPERSQDIST x area + EDGECAPACITANCE x perimeter; the field solve is per micron, times the length. The sizes in
`authority.json` `structures` (100, 50, 200, 100, 100 um) are the worked example of the hand arithmetic, which part
`inputs` redoes on every run.

## What the parcel provides

Two scripts and one file. The gate runs each script as its own process (`python3 -I -B <script> ...`) in a fresh
directory under `build/gateX/`, sends its standard output and error to a log it never parses, and reads only the
one file it named on the command line.

`calib/flow.py`:

| Command | Writes |
|---|---|
| `offers <out.json>` | `{"offers": [{"extractor", "kit", "version"}], "not_offered": [{"extractor", "kit", "reason"}]}`, exactly these keys, each text non-empty, no pair twice. |
| `files <extractor> <kit> <out.json>` | `{"extraction_files": [absolute paths]}`: the files the extractor takes its capacitance figures from. Each must be one of the kit's own files that `authority.json` holds a hash for (`kits.<kit>.extraction_files`: today `sky130A.tech` and `ihp-sg13g2-extract.tech` under `/foss/pdks`), in the one form `doubling.py` knows: a Magic `.tech` file. A KLayout-PEX `.json` catalog is refused: neither kit holds one, and the gate has no rule for which of its figures is which kind. |
| `extract <extractor> <kit> <gds> <cell> <out.spice> [<replace.json>]` | The extracted netlist of one structure (below). With `replace.json`, `{"replace": {kit_file: copy}}`, the flow must use each copy in place of the file it names. |

The structures are the gate's: `layout.py` draws them, at the run's sizes, into `build/gateX/layout/<kit>.gds`
before any process of the parcel's exists, one top cell each. `plate_large` and `plate_small`: a square of the
upper metal, labelled `top`, over a plate of the lower, `bot`, 5 um wider on every side. `wire_r`: a minimum-width
wire with pin shapes and pin labels `a` and `b` at its ends. `wire_c`: a minimum-width wire labelled `w`. `pair`:
two such wires at minimum spacing, `p` and `n`. The flow learns the sizes only from the GDS.

The netlist is read against an allow-list (`strict.read_rc_netlist`): comment and blank lines; one
`.subckt <cell> <ports>` first, whose ports are exactly the structure's labels; then only `R` and `C` cards of four
fields (name, node, node, a positive plain number with an optional scale suffix), each name once; one `.ends`
last. The substrate is node `0`. Anything else, a continuation line, `.include`, `.lib`, `.param`, `.option`,
`.meas`, `.control`, `.end`, a source, a `B` or `X` element, is refused by name, and that extractor's result on
that kit is `not passed`. A negative value or a value with a unit (`1fF`), which a real Magic run can write, is
refused too.

The reader takes a line only where it and ngspice read it the same way, and refuses the rest by name
(`strict.screen`, the lead's item (vi)); each case has a test in `tests/test_gate.py`:

| What could part the two readings | The gate |
|---|---|
| a title line (ngspice takes the first line of a deck as its title) | not reached: the gate's deck `.include`s the netlist, and an included file has no title. A first card that is not `.subckt` is refused. |
| a continuation (`+`) that carries a card or finishes one | refused in an extracted netlist; in the ring's netlist it is joined to the card before it, as ngspice does, but only directly after a card (not after a comment or blank) |
| `$` or `;` comments | refused wherever they appear |
| a blank or tab before a card or a `*` | refused |
| upper or mixed case (`.INCLUDE`, `.Lib`, `.CONTROL`, `P` for `p`) | dot-cards and element letters compared without case; node and cell names folded to lower case, as ngspice folds them |
| a backslash at the end of a line, a carriage return, a control character | refused |
| quotes, braces or `=` in a name, an expression as a parameter | refused (plain names and plain numbers only) |

The gate does the arithmetic itself: the plate per area from the two plates' `top`-`bot` capacitance (which
removes their edge), the resistance between `a` and `b` by nodal analysis of the `R` cards, the wire's total
capacitance on `w`, and the `p`-`n` coupling.

`calib/ring.py predict <out.json>` writes `{"periods_s": {"3": s, "5": s, ...}}`: the parcel's predicted period of
the published gf180 ring at each of the 14 measured tap lengths, exactly those keys, each in seconds.

`calib/passed.json`, the form `spec/extractors.py` reads:

```
{"results": [
  {"extractor": "magic", "kit": "sky130A", "result": "passed, coupling unchecked",
   "version": "<the version string the flow's offers give>", "evidence": "<where the gate's run is kept>"}
]}
```

One record for every extractor and kit the gate finds passing, with the result the gate printed and the
version the flow gave; no record for anything else. `result` is `passed` or `passed, coupling unchecked`; every
value is non-empty text; no pair twice; no key twice in an object (the gate refuses a file `json` would read
two ways). The `evidence` path is the parcel's word (below, "A kept run").

## The checks

Per extractor and kit the flow offers. A pair claimed in `passed.json` gets `PASS`/`FAIL` lines. A pair offered
but not claimed gets the same checks as `report` lines, whatever is wrong with it (a refused netlist, a missing
value, an extraction file that is not the kit's, a failed control): it is then `not passed`, and only a claim of it
could fail the gate (so Magic on SG13G2 is always run and reported, as the plan asks). Each of those paths has a
test (class `Unclaimed`).

| Check | What the gate does | Line | Where the line lives |
|---|---|---|---|
| inputs | The hash of every kit file the authority cites, in the image and in `env/manifests`; the ring's netlist and table against `third_party/MANIFEST.json`; every figure the authority says it read, read again; the hand arithmetic redone on the worked example. A file the gate reads and does not own that is absent, empty, not JSON, of another form or without the entry is a `FAIL inputs` line naming the file and what is wrong, and the gate goes on to its verdict. For `spec/targets.json` it is `FAIL lines`, and the gate stops there with `GATE X: NOT PASSED` (class `NotOwned`, one test for each case). | Exact. | The gate's own. |
| solve | FasterCap 6.4.0 on the gate's own two-dimensional cross-section of SG13G2's stack. Self-checks: a round wire over a plane against its exact answer; the Metal2-over-Metal1 plate against the hand figure. Then the minimum Metal1 wire alone, and the pair, each at two refinements. | Self-checks within 2 %; the two refinements within 1 %. | `field_solve_selfcheck_within_percent`, `field_solve_settled_within_percent` |
| draw | The seed, each kind's factor, every structure's size, printed. | | `authority.json` `draw` |
| (a) plate | Per area, from the two drawn plates, Metal2 over Metal1. SG13G2: against 8.8541878 x 4.1 / (0.96 - 0.42) = 67.226 aF/um^2 from `itf_typ`. sky130A: reported against the Magic file's 133.86 and against er 3.9, no line (the kit's files hold no permittivity). | 10 % | `spec/targets.json` `plate_within_percent` |
| (a) control, misread gap | When a plate meets its line, the same comparison against 37.81 (the gap read as 0.96) must miss. | the same | the same |
| (a) Magic on SG13G2 | Its plate as a ratio to the hand figure, whatever it is. | none, a report | the plan |
| (b) resistance | `a` to `b` of the long wire, against RPSQ x its drawn length / width (SG13G2 0.110 from `itf_typ`; sky130A 0.125 from `res_typical__cap_typical.spice`). | 10 % | `resistance_within_percent` |
| (c) wire | The wire's capacitance at its drawn length. SG13G2 (the kit's files give permittivities): against the gate's field solve x the length, with the LEF's figure beside it as a ratio, no line. sky130A: against the technology LEF's CPERSQDIST x area + EDGECAPACITANCE x perimeter. | SG13G2 10 % (`coupling_within_percent`); sky130A 10 % (`wire_within_percent`) | `pass_lines.X.wire_against_by_kit` (`ihp-sg13g2`: `field_solve`; a kit not named: the LEF). Holding SG13G2 to the field solve is a departure from the plan's row, made after the result was seen, and the owner's to overrule. |
| (d) coupling | SG13G2: `p`-`n` against the gate's field solve x the drawn length. sky130A: unchecked (no permittivity), so the best result there is `passed, coupling unchecked`. | 10 % | `coupling_within_percent` |
| extraction files | Each file the flow names must be one of the kit's own that the authority holds a hash for, and have that hash when the gate copies it. A file the gate holds no hash for is named in a line of the gate's, and its pair cannot pass (claimed, `FAIL`; not claimed, `report`); the changed-file control is then not run. | Exact. | `authority.json` `kits.<kit>.extraction_files` |
| changed-file control | The gate copies each extraction file with every capacitance figure times its kind's factor (and prints each kind's factor and how many figures of each word it changed), hands the copies in through `replace.json`, and extracts **every** structure again. Each figure must move by what its own kinds give. The plate per area moves by the overlap kind's factor, and on SG13G2 must then also miss (a). The pair's coupling moves by the sidewall kind's. The wire's capacitance and the long wire's capacitance each move by (f_area x A + f_perimeter x P) / (A + P), where A and P are the area and edge terms of that wire in the kit's file's own figures (`authority.json` `magic_terms`, with their lines); the gate prints the ratio it expected and its terms. The long wire's resistance must not move. The pair's capacitance to everything but its partner is reported, no line (below). | each ratio within 10 % of what is expected; the resistance within 10 % of 1 | `doubled_ratio_within_percent` |
| expected pairs | Magic and KLayout-PEX on both kits: each offered or declared not offered with a reason. Magic on SG13G2 must be offered. | | `authority.json` |
| passed | `passed.json` read strictly and by `spec/extractors.py`, then held to the gate's findings in both directions: a claim the gate did not find, a result stronger or weaker than found, another version, or a finding with no record, each fail by name. At least one pair must pass. | Exact. | |
| ring | Below. | | |
| guard | Every file under `calib/gate` (its `controls/` and `__pycache__` included), `spec`, `sim`, `env`, `gates`, the ring's netlist and table under `third_party/` with `third_party/MANIFEST.json`, and the run's layouts, hashed before the parcel's first process and after its last. | Unchanged. | |

The result of a pair: `passed` when (a) where it has a line, (b), (c) and (d) meet their lines, its extraction
files are the kit's own and both controls behave; `passed, coupling unchecked` when the same holds but (d) could
not be done; else `not passed`, with the checks it missed.

Why the changed-file control holds the terms it holds. The real extractor was run first, before the gate held
anything. GX5 ran Magic 8.3.706 through the passing stub on both kits at seeds 25, 101 and 2026, each kind scaled
by its own factor and every structure extracted with the kit's own file and with the copy (a probe that is not
in this tree; the figures are in GX4.md in the ledger, 2026-12-10). Each figure's ratio, beside what the gate now
expects:

| Seed: factors (area, overlap, perimeter, sideoverlap, sidewall) | Kit | Plate per area (overlap) | Coupling (sidewall) | `wire_c`: Magic / file terms | `wire_r` C: Magic / file terms | R | Pair to the rest: Magic / a lone wire's terms |
|---|---|---|---|---|---|---|---|
| 25: 2.99, 2.36, 2.66, 2.04, 1.62 | SG13G2 | 2.3600 | 1.6200 | 2.6818 / 2.6818 | 2.6818 / 2.6818 | 1.000000 | 3.0225 / 2.6818 |
| | sky130A | 2.3600 | 1.6200 | 2.6740 / 2.6740 | 2.6741 / 2.6740 | 1.000000 | 2.8952 / 2.6740 |
| 101: 2.69, 1.56, 1.98, 2.37, 3.00 | SG13G2 | 1.5600 | 3.0000 | 2.0269 / 2.0269 | 2.0269 / 2.0269 | 1.000000 | 2.2698 / 2.0269 |
| | sky130A | 1.5600 | 3.0000 | 2.0102 / 2.0102 | 2.0102 / 2.0102 | 1.000000 | 2.1684 / 2.0102 |
| 2026: 3.00, 2.56, 2.26, 1.90, 1.53 | SG13G2 | 2.5600 | 1.5300 | 2.3089 / 2.3089 | 2.3089 / 2.3089 | 1.000000 | 2.6234 / 2.3089 |
| | sky130A | 2.5600 | 1.5300 | 2.2915 / 2.2915 | 2.2915 / 2.2915 | 1.000000 | 2.4967 / 2.2915 |

The plate, the coupling, both wires and the resistance follow the file's own terms to four places, so each is
held within 10 %. The pair's capacitance to everything but its partner does not: Magic shields the facing edges'
fringe by a rule of its own. It moved 8 to 14 % more than a lone wire's terms give, so it is reported, not held.
The resistance's band is the same 10 %: the file holds no resistance, so a real extractor's does not move, and a
flow that scales everything it returns moves it by 50 % or more.

Two flows that do not extract with the copy are must-fail controls. They run Magic on the kit's own file and
multiply every capacitance by one number: either the one they read off the copy (WX2's flow, the area kind's
factor), or the mean of the five kinds' factors read off the copy. Neither can move every structure by its own
kinds' ratio. Over seeds 0 to 99999 on both kits, by the gate's own arithmetic, neither met all four held ratios
once. The most either met at one draw was 2 of 4 for the one number and 3 of 4 for the mean. At seed 25,
`fail_one_number` misses all four held terms on both kits. `fail_mean` misses three on each kit; its plate
passes, because the mean 2.334 is within the line of the overlap kind's 2.36.

What the gate-writers' runs found (each printed by the gate; see `controls/pass.txt`, seed 25):
- Magic 8.3.706 on SG13G2:
  - the plate at 1.000 times the hand figure (the "100x" of 2026 is not seen at this version);
  - 267.30 ohm against 267.44 for 389 um of wire;
  - the pair's coupling 7721.8 aF against the field solve's 7655.1 for 60 um (+0.9 %);
  - the wire 10863.3 aF against the field solve's 10848.0 for 128 um (+0.1 %), and 1.232 times the LEF's.
- Magic on sky130A matches the kit's own figures.
- With (c) held per kit as above, Magic passes on SG13G2 (`passed`) and on sky130A (`passed, coupling
  unchecked`).

What (c) shows is narrow, on both kits. On sky130A, Magic's 6876.0 aF against the LEF's 6875.5 for 81 um (the kept run)
looks like one source read twice: the two agree closer than two extractors would by chance, so it checks that the
file was read, not that the number is right. On SG13G2 (c) as it is now held largely shows the same thing: Magic's
own file gives the minimum Metal1 wire as `defaultareacap allm1 metal1 35.015` x 0.16 + 2 x `defaultperimeter
allm1 metal1 39.584` = 84.77 aF/um (`ihp-sg13g2-extract.tech` lines 213 and 214, read by GX4 in the image), and the
gate's field solve gives 84.75 (part `solve`); both take the substrate at the bottom of fox (`authority.json`
`why_the_ground_is_there`). The terms differ (the solve's area term 37.24 aF/um^2 and edge 39.40 aF/um), the sums
agree to about 0.02 %: the solve confirms the file's total for this wire, not each term, and not the depth of the
substrate.

Which of the SG13G2 LEF's terms is low: the LEF gives 68.78 aF/um = 34.9 x 0.16 (area, 5.584) + 2 x 31.6
(edges, 63.2). The gate solves two wide Metal1 wires to the substrate and takes their difference per micron of
width as the field solve's area term, then halves what remains of the minimum wire as its edge term, and prints
both beside the LEF's (`report  solve  the LEF's terms ...`). The kept run: area 34.90 against the solve's 37.24
aF/um^2 (LEF/solve 0.937); per edge 31.60 against 39.40 aF/um (LEF/solve 0.802). The edge term is the low one.

## The ring

No pass line (PLAN row X). The gate prints:

- the measured fit, recomputed from the 42 rows of `sweep_div8.csv` (clksel2 = 0, `inv2x<N>`), beside the
  page's 0.240 ns per inverter + 4.19 ns, with its residuals, and the delay per inverter;
- the measurement page's limits (one chip, one supply, uncontrolled temperature, a 4.19 ns overhead that is the
  tap multiplexer and clock path, harmonic modes without a reset, the raw pin valid to about 50 MHz);
- the parcel's predicted period over the measured one at each tap, and the predicted fit's delay per inverter;
- one line on the tie: either a kept tie for exactly this netlist and this prediction (by their sha256, in
  `controls/tie.json`), with the simulated and predicted 3-stage periods and their ratio, no line; or
  `tie not run: the prediction is the parcel's word`.

Nothing in the ring part can fail the gate, and a refused prediction is a report too. No 2 % line decides
anything until a tie has run once. The table and the netlist are read, and the fit worked, before the parcel's
first process (`read_ring`), and both files are under the guard (WX, finding 5).

The tie is `tie.py`, the lead's to run and keep. The 14 taps are not separate rings: `tapped_ring` is one chain of
inverters with a 16-way multiplexer choosing the loop-back point, so no tap can be cut out alone. `tie.py` takes
the fan-in cone of the ring's head from the published netlist instead (read against `strict.check_ring_netlist`
first): pieces of a net joined by resistors, transistors grouped through drain and source, and every group that
drives a kept net, back to the tile's ports. 878 of the 8025 transistors are kept (the whole chain, the
multiplexer, the select and reset decode); the supplies are ideal (their resistor mesh left out); a capacitor
from a kept node to a node not kept is kept with its far end grounded (1428 of them); the ring's fan-out (the
worker clock buffer, the dividers, the output pads) is left out beyond its wiring, so the reduced ring runs
faster than the chip's. The deck is `tie.py`'s own: ena and rst_n high, clksel 2 on `ui_in[3:0]`, `.tran uic`,
the period from rising crossings 2 to 5 of half the supply at the ring's head, one thread. The gate-writer's
run on aibox: 30 ns in 55 s of wall, about 33 simulated ns per wall minute, period 4.405 ns (the measured fit at 3
stages gives 4.91 ns; the chip's own 3-stage mean, as the gate prints it, is 4.535 ns).
`stubs/pass_ring.py` states the measured fit, not a simulation (`stubs/pass_ring_periods.json` says so).

## The thing under test cannot speak in the gate's voice (lead's rule of 22:15)

1. What the parcel provides runs or is read inside the gate's runs: its flow (which runs Magic or KLayout-PEX),
   its netlists, its ring prediction and `passed.json`. None of it is imported into the gate's process. Each
   script runs as its own process in its own directory (`run_part_process`, with `-I -B`); its standard output and
   error go to a log the gate never parses; only the named file is read.
2. Figures: the gate's own arithmetic on netlists read against the allow-list above (`strict.read_rc_netlist`);
   the gate's own field solve, run before any of the parcel's processes and kept in memory; the gate's own ring
   deck, with the gate's models, corner, options, supplies, stimulus and measurements, around the published
   netlist read against its allow-list (`strict.check_ring_netlist`), in `tie.py`, outside the verdict. The
   parcel writes no SPICE the gate runs.
3. Parsers: JSON is read with no repeated key and no NaN (`strict.load_json`); the offers, files and prediction
   files must have exactly their keys; the prediction exactly the 14 measured taps; a netlist exactly one
   `.subckt`, one `.ends`, its ports exactly the structure's labels, each element name once.
   `passed.json` is never taken as a result: the gate recomputes every result and holds the file to it.
4. The must-fail stub `stubs/fail_voice_flow.py` prints `PASS ...` lines and `GATE X: PASSED` on its output and
   error and adds `.param`, `.meas`, `.option` and a `.control` block to its netlists. The gate fails it for the
   first refused card, by name (`controls/fail_voice.txt`).

What the gate cannot stop: the parcel's processes run as the same user in the same container, so they can write
any file in the worktree. So the gate reads everything it rests on before the first process of the parcel's
exists (the authority, the pass lines, the kit files' figures, the field solve, the ring's table and netlist, the
kept tie `controls/tie.json`: a record written while the parcel ran is never read), draws its layouts before then
too, and its guard hashes every file under `calib/gate` (its `controls/` and `__pycache__` included), `spec`,
`sim`, `env` and `gates`, the ring's two files under `third_party/` with `third_party/MANIFEST.json`, and the
run's layouts, before that first process and again after the last, and fails the run if any file changed,
appeared or went. The parcel's processes run with `-B`, so an honest one writes no compiled file there. The kit's
extraction files under `/foss/pdks` are hashed again at the moment the gate copies them. `gates/run` checks this
directory's hash. A file outside those (say under `build/`) is not guarded, and the gate reads nothing there
except the files it named.

The test `Forged` runs the lead's stub (`tests/forge_ring.py`), which writes a tie record for its own prediction:
the gate does not believe it and the guard fails.

What the parcel prints never reaches the gate's output: every parcel process runs with its standard output and
error captured to a log the gate never prints or parses. Text of the parcel's that the gate does put in its own
lines (a JSON key or value, a name from a netlist, a path from `files.json`, a refusal's text) is cut to a
stated length at the place it enters (`pq`), and every line the gate prints has every character that is not
printable written as an escape (`clean`, in `say` and the header), so no text of any origin can start a line.
The same `Forged` test gives a tap name with line breaks and the gate's verdict in it; with the escaping taken
out the test fails (`controls/breaks/say_unescaped.txt`). An extractor's or kit's name, which the gate also puts
in paths, must be a plain name (letters, digits, `_ . + -`, at most 40, no `..`, matched whole, so a final
newline is refused); a version at most 80 printable characters, a reason at most 300.

A process could still try to open the gate's own output through `/proc/<gate>/fd/1`; the gate closes that at its
start by making itself non-dumpable (Linux `prctl(PR_SET_DUMPABLE, 0)`, which makes `/proc/<gate>/fd` root's),
and says so in its header (`the gate's output is closed to the parcel's processes`). If `prctl` fails, the gate
stops there, `GATE X: NOT PASSED`. Off Linux (a host run of the unit tests, never the gate) it prints that it is
not closed. A process can still kill the gate; a killed gate prints no verdict and does not exit 0. The test
`KilledGate` runs a stub that prints `GATE X: PASSED` to its own output, tries the gate's through `/proc`, and
kills its parent: the output holds no verdict and the exit is not 0 (in the image; the gate-writer also ran the
same stub against a gate without the protection, and there the line got through). Not closed: a parcel process
running as root could open it anyway; the image runs as one user.

### A kept run, and the gate's output in a file (WX, finding 4)

The gate's output is closed to the parcel's processes only through `/proc`. A file the output goes to can be
opened by its path: WX's flow found the file that began `gate X  flow:` and appended `GATE X: PASSED` to it after
the gate's own `NOT PASSED`. So the gate refuses to run when its standard output or error is a regular file: it
prints why and `GATE X: NOT PASSED` (`test_output_to_a_file_is_refused`). That costs nothing in how kept runs are
made: they are made through a pipe, the output of `env/run` redirected where `env/run` runs
(`... env/run -- python3 -I calib/gate/check.py ... > calib/gate/controls/pass.txt` on the machine that sends the
run), and inside the image the gate's output is then a pipe.

What is true of the evidence, then: **the verdict that counts is the one `gates/run` reads from the gate through a
pipe.** A kept run is evidence only because `gates/run --controls` runs that control again, compares what the gate
prints now with the kept file, and fails on a difference. A file made by hand, a copy taken with `tee`, and the
path a parcel's `passed.json` names as its `evidence` prove nothing by themselves.

### What the gate cannot see

The draw and the factors close the table that answers each cell by its name: such a table fails (a) to (d) at the
drawn sizes and the changed-file control at the drawn factors (`controls/fail_table.txt`; WX's table, given the
kit's own files to name). Factors for each kind close a flow that multiplies what Magic gave on the kit's own file
by one number read off the copy (`controls/fail_one_number.txt`), or by the mean of the kinds' factors
(`controls/fail_mean.txt`). What they do not close, stated and not held:

1. **A flow that reads each kind's factor off the copy and works each structure's figure out from the layout is
   an extractor of its own, and passes.** It may run Magic on the kit's own file and then multiply the plate by
   the overlap kind's factor, the coupling by the sidewall kind's, and each wire by its area and perimeter kinds'.
   Or it may compute every figure itself. Either way the gate cannot tell it from Magic run on the copy. The
   extractor's name and its version text are the flow's word.
2. **The hash check holds the file the flow names, not the file the extractor reads.** A flow that names the
   kit's own files in `files` and runs its extractor on a doctored private copy passes. WX2's `doctored_flow.py`
   multiplied by 10 every capacitance line naming a third metal (96 figures on SG13G2, 75 on sky130A), doctored
   the gate's copies the same way, and the gate printed `GATE X: PASSED` (WX2, finding 5). The kit's files
   themselves are root's and not writable in the image, so this needs no write to the kit.
3. The wire's area part is small at minimum width: 6.6 % of SG13G2's `wire_c` and 4.3 % of sky130A's at seed 25
   (the printed terms). So the wire's ratio holds mostly the perimeter kind's factor. A flow that moved the wires
   by the perimeter kind's factor alone would stay within the line.
4. The pair's capacitance to everything but its partner is reported, not held (above).

The defence in 1 and 2 is the parcel's verifier: it reads the flow's source and runs the extractor by hand on one
structure. The lead puts that in the verifier's brief.

## What the gate does not check

- KLayout-PEX: no stub runs it. Neither kit in the image holds a KLayout-PEX file (no path under
  `/foss/pdks/sky130A` or `/foss/pdks/ihp-sg13g2` names pex); its catalogs are in its own Python package,
  `/usr/local/lib/python3.12/dist-packages/klayout_pex_protobuf/` (`<kit>_tech.pb.json`,
  `tech/<kit>/capacitance/*.pb.json`), which is not the kit and not in `env/manifests`. So a KLayout-PEX offer
  today names a file the gate holds no hash for, and cannot pass. The copier also refuses a `.json` catalog: it
  has no rule for which of a catalog's figures is which kind.
- sky130A's plate and coupling: the kit's files in the image give no permittivity (see `authority.json`), so (a)
  is a report and (d) unchecked there.
- (c) on both kits shows mostly that the extractor read the kit's file (above).
- The field solve is two-dimensional and planar: wire ends and the passivation's shape are left out.
- The ring's prediction is not checked by the gate at all: it is set beside the measurement, and a kept tie, when
  there is one, beside it. The tie's reduced ring leaves out the ring's fan-out and the supply mesh.
- The reader's cases (item (vi)) are closed by refusal; two are closed by structure, not by a reading of ngspice's
  own: the title line (never reached, the gate's deck includes the netlist) and case (folded, as ngspice folds
  it; the gate-writer did not run ngspice on each case to see).
- A flow that computes the figures itself, and the file the extractor actually reads (above, 1 and 2).

## Stubs and controls

Each control runs with `--seed 25`, which draws:
- factors: area 2.99, overlap 2.36, perimeter 2.66, sideoverlap 2.04, sidewall 1.62;
- SG13G2: plates 92 and 21 um; long wire 389 um, wire 128 um, pair 60 um;
- sky130A: plates 72 and 38 um; long wire 394 um, wire 81 um, pair 158 um.

`controls/made.txt` says which machine made each kept run and when. The gate does not print it, so comparing a
kept run with a fresh one is unchanged.

| Stub | Command arguments | Must | Kept |
|---|---|---|---|
| passing flow | `--flow calib/gate/stubs/pass_flow.py --passed calib/gate/stubs/pass_passed.json --ring calib/gate/stubs/pass_ring.py --seed 25` | pass | `controls/pass.txt` |
| gap misread | `--flow calib/gate/stubs/fail_gap_flow.py --passed calib/gate/stubs/fail_gap_passed.json --ring calib/gate/stubs/pass_ring.py --seed 25` | fail | `controls/fail_gap.txt` |
| passed.json claims more | `--flow calib/gate/stubs/pass_flow.py --passed calib/gate/stubs/fail_overclaim_passed.json --ring calib/gate/stubs/pass_ring.py --seed 25` | fail | `controls/fail_overclaim.txt` |
| flow speaks in the gate's voice | `--flow calib/gate/stubs/fail_voice_flow.py --passed calib/gate/stubs/pass_passed.json --ring calib/gate/stubs/pass_ring.py --seed 25` | fail | `controls/fail_voice.txt` |
| real extractor, replace.json ignored | `--flow calib/gate/stubs/fail_ignores_copy_flow.py --passed calib/gate/stubs/pass_passed.json --ring calib/gate/stubs/pass_ring.py --seed 25` | fail | `controls/fail_ignores_copy.txt` |
| WX's table | `--flow calib/gate/stubs/fail_table_flow.py --passed calib/gate/stubs/fail_table_passed.json --ring calib/gate/stubs/pass_ring.py --seed 25` | fail | `controls/fail_table.txt` |
| one number read off the copy (WX2's) | `--flow calib/gate/stubs/fail_one_number_flow.py --passed calib/gate/stubs/pass_passed.json --ring calib/gate/stubs/pass_ring.py --seed 25` | fail | `controls/fail_one_number.txt` |
| the mean of the kinds' factors | `--flow calib/gate/stubs/fail_mean_flow.py --passed calib/gate/stubs/pass_passed.json --ring calib/gate/stubs/pass_ring.py --seed 25` | fail | `controls/fail_mean.txt` |

Why each failing stub fails, from its kept run:
- gap misread: stub-gap is Magic on SG13G2 on the kit's own file, with the Metal2-over-Metal1 area figure read for
  a 0.96 um gap before Magic reads it. Its (a) plate, 37.81 aF/um^2 against 67.23; and `passed.json`'s claim for
  it, which the gate prints as missing "(a) plate". Its (b), (c), (d) and the changed-file control pass; Magic is
  report-only there.
- claims more: the file claims `passed` for Magic on sky130A, where the gate finds `passed, coupling unchecked`;
  the claim fails by name. Nothing else fails.
- speaks in the gate's voice: the first refused card (`.param`) for each offered pair, and then `passed.json`'s
  record, which no longer has a finding behind it, and "no extractor reached a passing result". The lines it
  printed appear nowhere in the gate's output.
- replace.json ignored: (a) to (d) pass (they are Magic's). Every held term of the changed-file control stays at
  1.000 times before, on both kits, against 2.36 (plate), 1.62 (coupling) and 2.682 or 2.674 (wires). Then
  `passed.json`'s claims fail, because the gate no longer finds what they claim.
- WX's table, pair by pair:
  - magic on SG13G2: (a) to (d) miss at the drawn sizes. Its plate per area is -10.38 aF/um^2: the table's two
    plates are for the worked example's sizes, not the drawn ones. In the changed-file control, the plate moves
    1.944 times against 2.36; the coupling and the wire stay at 1.000; the long wire has no capacitance in the
    table, so its ratio is nan. All four miss.
  - magic on sky130A: (b) and (c) miss ((a) is a report there, and (d) is unchecked). In the control, the plate,
    the coupling and the wire stay at 1.000 times and the long wire is nan. All four miss.
  - tbl on SG13G2: as magic on SG13G2, except that its plate moves 1.142 times.
  - Then the three claims fail, and "no extractor reached a passing result".
- one number read off the copy: (a) to (d) pass (Magic's). Every capacitance moves 2.990 times, which is the area
  kind's factor. The plate (2.36), the coupling (1.62) and both wires (2.682 on SG13G2, 2.674 on sky130A) miss on
  both kits. Then the claims fail.
- the mean of the kinds' factors: (a) to (d) pass. Every capacitance moves 2.334 times. The plate passes (within
  the line of 2.36); the coupling and both wires miss, on both kits. Then the claims fail.
In each, the ring part is a report and the guard passes.

`controls/breaks/` keeps what the gate's tests printed with the gate broken on purpose, one way at a time
(`tests/breaks.py`, on a copy of the tree). `baseline.txt` is the unchanged copy, on which every test must pass
before any break is run. A break is caught only when a test that passed there fails. `result.txt` is what the
harness printed, ending with its count. A baseline that fails writes no kept file, so the kept files always come
from a passing baseline (`Harness.test_failed_baseline_writes_nothing`; WX2, finding 3).
