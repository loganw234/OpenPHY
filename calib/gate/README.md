# The gate of parcel X

This directory is the lead's. Parcel X builds what must pass it, may add its own tests under `calib/`, and may not
change anything here. A change to this directory is a seam commit: it goes past a verifier and changes the hash in
`gates/parcels.json`.

Run it from the root of the repository, in the image:

```
python -I env/run -- python3 -I calib/gate/check.py
python -I env/run -- python3 -I calib/gate/check.py --flow F --passed P --ring R      (the stubs, the controls)
python -I env/run -- python3 -I calib/gate/check.py --only inputs,solve               (a part; no verdict)
python -I -m unittest discover -s calib/gate/tests -t . -q                            (the gate's own tests)
python -I env/run -- python3 -I calib/gate/tie.py run --ns 30 --ring calib/ring.py --keep   (the ring's tie: the lead's)
```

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

## What the parcel provides

Two scripts and one file. The gate runs each script as its own process (`python3 -I <script> ...`) in a fresh
directory under `build/gateX/`, sends its standard output and error to a log it never parses, and reads only the
one file it named on the command line.

`calib/flow.py`:

| Command | Writes |
|---|---|
| `offers <out.json>` | `{"offers": [{"extractor", "kit", "version"}], "not_offered": [{"extractor", "kit", "reason"}]}`, exactly these keys, each text non-empty, no pair twice. |
| `files <extractor> <kit> <out.json>` | `{"extraction_files": [absolute paths]}`: the files the extractor takes its capacitance figures from. Each must be a Magic `.tech` file or a KLayout-PEX `.json` catalog (the forms `doubling.py` knows). |
| `extract <extractor> <kit> <gds> <cell> <out.spice> [<replace.json>]` | The extracted netlist of one structure (below). With `replace.json`, `{"replace": {kit_file: copy}}`, the flow must use each copy in place of the file it names. |

The structures are the gate's: `layout.py` draws them into `build/gateX/layout/<kit>.gds` from `authority.json`,
one top cell each. `plate_100` and `plate_50`: a square of the upper metal, labelled `top`, over a wider plate of
the lower, `bot`. `wire_r`: a minimum-width wire 200 um long with pin shapes and pin labels `a` and `b` at its ends.
`wire_c`: the same wire, 100 um, labelled `w`. `pair`: two such wires, 100 um, at minimum spacing, `p` and `n`.

The netlist is read against an allow-list (`strict.read_rc_netlist`): comment and blank lines; one
`.subckt <cell> <ports>` first, whose ports are exactly the structure's labels; then only `R` and `C` cards of four
fields (name, node, node, a positive plain number with an optional scale suffix), each name once; one `.ends`
last. The substrate is node `0`. Anything else, a continuation line, `.include`, `.lib`, `.param`, `.option`,
`.meas`, `.control`, `.end`, a source, a `B` or `X` element, is refused by name, and that extractor's result on
that kit is `not passed`.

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
| quotes, braces or `=` in a name, an expression as a parameter | refused (plain names and plain numbers only) | The gate does the arithmetic itself: the plate per area from the two plates' `top`-`bot`
capacitance (which removes their edge), the resistance between `a` and `b` by nodal analysis of the `R` cards, the
wire's total capacitance on `w`, and the `p`-`n` coupling.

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
two ways).

## The checks

Per extractor and kit the flow offers. A pair claimed in `passed.json` gets `PASS`/`FAIL` lines; a pair offered
but not claimed gets the same checks as `report` lines (so Magic on SG13G2 is always reported, as the plan asks).

| Check | What the gate does | Line | Where the line lives |
|---|---|---|---|
| inputs | The hash of every kit file the authority cites, in the image and in `env/manifests`; every figure the authority says it read, read again; the hand arithmetic redone. | Exact. | The gate's own. |
| solve | FasterCap 6.4.0 on the gate's own two-dimensional cross-section of SG13G2's stack. Self-checks: a round wire over a plane against its exact answer; the Metal2-over-Metal1 plate against the hand figure. Then the minimum Metal1 wire alone, and the pair, each at two refinements. | Self-checks within 2 %; the two refinements within 1 %. | `field_solve_selfcheck_within_percent`, `field_solve_settled_within_percent` |
| (a) plate | Per area, from the 100 and 50 um plates, Metal2 over Metal1. SG13G2: against 8.8541878 x 4.1 / (0.96 - 0.42) = 67.226 aF/um^2 from `itf_typ`. sky130A: reported against the Magic file's 133.86 and against er 3.9, no line (the kit's files hold no permittivity). | 10 % | `spec/targets.json` `plate_within_percent` |
| (a) control, misread gap | When a plate meets its line, the same comparison against 37.81 (the gap read as 0.96) must miss. | the same | the same |
| (a) Magic on SG13G2 | Its plate as a ratio to the hand figure, whatever it is. | none, a report | the plan |
| (b) resistance | `a` to `b` of the 200 um wire, against RPSQ x squares (SG13G2 0.110 from `itf_typ`; sky130A 0.125 from `res_typical__cap_typical.spice`). | 10 % | `resistance_within_percent` |
| (c) wire | The 100 um wire's capacitance. SG13G2 (the kit's files give permittivities): against the gate's field solve x 100 um, with the LEF's figure beside it as a ratio, no line. sky130A: against the technology LEF's CPERSQDIST x area + EDGECAPACITANCE x perimeter. | SG13G2 10 % (`coupling_within_percent`); sky130A 10 % (`wire_within_percent`) | `pass_lines.X.wire_against_by_kit` (`ihp-sg13g2`: `field_solve`; a kit not named: the LEF). Holding SG13G2 to the field solve is a departure from the plan's row, made after the result was seen, and the owner's to overrule. |
| (d) coupling | SG13G2: `p`-`n` against the gate's field solve x 100 um. sky130A: unchecked (no permittivity), so the best result there is `passed, coupling unchecked`. | 10 % | `coupling_within_percent` |
| doubled control | The gate copies each extraction file with its capacitances doubled, hands the copies in through `replace.json`, and re-extracts the two plates. | The plate must move by 2 within 10 %, and on SG13G2 miss (a). | `doubled_ratio_within_percent` |
| expected pairs | Magic and KLayout-PEX on both kits: each offered or declared not offered with a reason. Magic on SG13G2 must be offered. | | `authority.json` |
| passed | `passed.json` read strictly and by `spec/extractors.py`, then held to the gate's findings in both directions: a claim the gate did not find, a result stronger or weaker than found, another version, or a finding with no record, each fail by name. At least one pair must pass. | Exact. | |
| ring | Below. | | |
| guard | Every file under `calib/gate` (its `controls/` included), `spec`, `sim`, `env`, `gates`, hashed before the parcel's first process and after its last, but the file the gate's own output goes to. | Unchanged. | |

The result of a pair: `passed` when (a) where it has a line, (b), (c) and (d) meet their lines and both controls
behave; `passed, coupling unchecked` when the same holds but (d) could not be done; else `not passed`, with the
checks it missed.

What the gate-writer's runs found (each printed by the gate; see `controls/`): Magic 8.3.706 on SG13G2 gives the
plate at 1.000 times the hand figure (the "100x" of 2026 is not seen at this version), 137.36 ohm against 137.5,
coupling 128.7 aF/um against the field solve's 127.58, and the wire at 84.9 aF/um, 0.2 % from the field solve's
84.75 and 23 % over the LEF's 68.8. Magic on sky130A matches the kit's own figures. With (c) held per kit as
above, Magic passes on SG13G2 (`passed`) and on sky130A (`passed, coupling unchecked`).

On sky130A what (c) shows is narrow: Magic's 8486.3 aF against the LEF's 8485.66 looks like one source read
twice (the two agree to 0.01 %, closer than two extractors would by chance), so it checks that the file was
read, not that the number is right.

Which of the SG13G2 LEF's terms is low: the LEF gives 68.78 aF/um = 34.9 x 0.16 (area, 5.584) + 2 x 31.6
(edges, 63.2). The gate solves two wide Metal1 wires to the substrate and takes their difference per micron of
width as the field solve's area term, then halves what remains of the minimum wire as its edge term, and prints
both beside the LEF's (`report  solve  the LEF's terms ...`). The gate-writer's run on aibox: area 34.90 against
the solve's 37.24 aF/um^2 (LEF/solve 0.937), so 5.584 against 5.96 aF/um for the wire; per edge 31.60 against
39.40 aF/um (LEF/solve 0.802), so 63.2 against 78.8. Of the 15.97 aF/um the LEF is under, 15.6 are the edges.
The edge term is the low one. The area term comes from a 2D solve at the coarse mesh; even taken from the plate
formula instead (not printed by the gate), the edge term stays about 20 % low.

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
anything until a tie has run once.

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
run on aibox: 30 ns in 55 s of wall, about 33 simulated ns per wall minute, period 4.405 ns (the chip: 4.91 ns).
`stubs/pass_ring.py` states the measured fit, not a simulation (`stubs/pass_ring_periods.json` says so).

## The thing under test cannot speak in the gate's voice (lead's rule of 22:15)

1. What the parcel provides runs or is read inside the gate's runs: its flow (which runs Magic or KLayout-PEX),
   its netlists, its ring prediction and `passed.json`. None of it is imported into the gate's process. Each
   script runs as its own process in its own directory (`run_part_process`); its standard output and error go to
   a log the gate never parses; only the named file is read.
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
exists (the kept tie `controls/tie.json` included: a record written while the parcel ran is never read), and
its guard hashes every file under `calib/gate` (its `controls/` included), `spec`, `sim`, `env` and `gates`
before that first process and again after the last, and fails the run if any file changed, appeared or went.
The one file it passes over is the file its own standard output or error is being written to, where that is a
file (a kept run written with `> controls/pass.txt`): it is told by its device and inode, from `fstat` on the
gate's descriptors 1 and 2. `gates/run` checks this directory's hash. A file outside those (say under `build/`)
is not guarded, and the gate reads nothing there except the files it named. The test `Forged` runs the lead's
stub (`tests/forge_ring.py`), which writes a tie record for its own prediction: the gate does not believe it
and the guard fails.

What the parcel prints never reaches the gate's output: every parcel process runs with its standard output and
error captured to a log the gate never prints or parses. Text of the parcel's that the gate does put in its own
lines (a JSON key or value, a name from a netlist, a path from `files.json`, a refusal's text) is cut to a
stated length at the place it enters (`pq`), and every line the gate prints has every character that is not
printable written as an escape (`clean`, in `say` and the header), so no text of any origin can start a line.
The same `Forged` test gives a tap name with line breaks and the gate's verdict in it; with the escaping taken
out the test fails (`controls/breaks/say_unescaped.txt`). An extractor's or kit's name, which the gate also puts
in paths, must be a plain name (letters, digits, `_ . + -`, at most 40, no `..`); a version at most 80
printable characters, a reason at most 300.

A process could still try to open the gate's own output through `/proc/<gate>/fd/1`; the gate closes that at its
start by making itself non-dumpable (Linux `prctl(PR_SET_DUMPABLE, 0)`, which makes `/proc/<gate>/fd` root's),
and says so in its header (`the gate's output is closed to the parcel's processes`). If `prctl` fails, the gate
stops there, `GATE X: NOT PASSED`. Off Linux (a host run of the unit tests, never the gate) it prints that it is
not closed. A process can still kill the gate; a killed gate prints no verdict and
does not exit 0. The test `KilledGate` runs a stub that prints `GATE X: PASSED` to its own output, tries the
gate's through `/proc`, and kills its parent: the output holds no verdict and the exit is not 0 (in the image;
the gate-writer also ran the same stub against a gate without the protection, and there the line got through).
Not closed: a parcel process running as root could open it anyway; the image runs as one user. A flow that
returns a netlist with the right numbers it did not extract (a table, not an extractor) is caught only by the
doubled-file control (its figures must follow the file the gate doubles) and by the structures being the gate's.

## What the gate does not check

- KLayout-PEX: no stub runs it; the gate's parts for it (the `.json` doubling, the interface) are untested
  against the tool.
- sky130A's plate and coupling: the kit's files in the image give no permittivity (see `authority.json`), so (a)
  is a report and (d) unchecked there.
- (c) on sky130A is held to the LEF, which Magic reads too: it shows the file was read, not that the number is
  right.
- The field solve is two-dimensional and planar: wire ends and the passivation's shape are left out.
- The ring's prediction is not checked by the gate at all: it is set beside the measurement, and a kept tie, when
  there is one, beside it. The tie's reduced ring leaves out the ring's fan-out and the supply mesh.
- The reader's cases (item (vi)) are closed by refusal; two are closed by structure, not by a reading of ngspice's
  own: the title line (never reached, the gate's deck includes the netlist) and case (folded, as ngspice folds
  it; the gate-writer did not run ngspice on each case to see).

## Stubs and controls

| Stub | Command arguments | Must | Kept |
|---|---|---|---|
| passing flow | `--flow calib/gate/stubs/pass_flow.py --passed calib/gate/stubs/pass_passed.json --ring calib/gate/stubs/pass_ring.py` | pass | `controls/pass.txt` |
| gap misread | `--flow calib/gate/stubs/fail_gap_flow.py --passed calib/gate/stubs/fail_gap_passed.json --ring calib/gate/stubs/pass_ring.py` | fail | `controls/fail_gap.txt` |
| passed.json claims more | `--flow calib/gate/stubs/pass_flow.py --passed calib/gate/stubs/fail_overclaim_passed.json --ring calib/gate/stubs/pass_ring.py` | fail | `controls/fail_overclaim.txt` |
| flow speaks in the gate's voice | `--flow calib/gate/stubs/fail_voice_flow.py --passed calib/gate/stubs/pass_passed.json --ring calib/gate/stubs/pass_ring.py` | fail | `controls/fail_voice.txt` |

Why each failing stub fails, from its kept run:
- gap misread: stub-gap's (a) plate, 37.81 aF/um^2 against 67.23; and `passed.json`'s claim for it, which the
  gate prints as missing "(a) plate". Its (b), (c), (d) and both controls pass; Magic is report-only there.
- claims more: the file claims `passed` for Magic on sky130A, where the gate finds `passed, coupling unchecked`;
  the claim fails by name. Nothing else fails.
- speaks in the gate's voice: the first refused card (`.param`) for each offered pair, and then `passed.json`'s
  record, which no longer has a finding behind it, and "no extractor reached a passing result". The lines it
  printed appear nowhere in the gate's output.
In each, the ring part is a report and the guard passes.

`controls/breaks/` keeps what the gate's tests printed with the gate broken on purpose, one way at a time.
