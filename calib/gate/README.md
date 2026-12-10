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
```

Its last line is `GATE X: PASSED` (exit 0) or `GATE X: NOT PASSED` (exit 1). A part run ends
`GATE X: part run (...), no verdict` and exits 1. Lines start `PASS`, `FAIL` or `report`; one `FAIL` is enough.

Up to the ring's tie the gate takes about a minute on the desktop (the kept runs: 41 to 52 s). The tie, the gate's
own ngspice run of the whole published tile, is run only when nothing else has failed, and its length is not
known: the gate-writer's runs of the tile did not finish (60 ns in 50 minutes; 2 ns in 8 minutes, three ways).
A run that reaches the tie is a run of more than an hour, for the lead. FasterCap is run with one thread
(`OMP_NUM_THREADS=1`; it otherwise starts 12) and ngspice with `set num_threads=1` in the gate's own `.control`;
Magic is single-threaded.

Pass lines come from `spec/targets.json` (`pass_lines.X`). The lines the gate needs that are not there yet are in
`authority.json` under `proposed_pass_lines`, each with what it rests on; the gate prints a `report` line for each
one it uses. The kit files, their hashes and every hand figure with its arithmetic are in `authority.json`.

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
that kit is `not passed`. The gate does the arithmetic itself: the plate per area from the two plates' `top`-`bot`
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
| solve | FasterCap 6.4.0 on the gate's own two-dimensional cross-section of SG13G2's stack. Self-checks: a round wire over a plane against its exact answer; the Metal2-over-Metal1 plate against the hand figure. Then the minimum Metal1 wire alone, and the pair, each at two refinements. | Self-checks within 2 %; the two refinements within 1 %. | `proposed_pass_lines` |
| (a) plate | Per area, from the 100 and 50 um plates, Metal2 over Metal1. SG13G2: against 8.8541878 x 4.1 / (0.96 - 0.42) = 67.226 aF/um^2 from `itf_typ`. sky130A: reported against the Magic file's 133.86 and against er 3.9, no line (the kit's files hold no permittivity). | 10 % | `spec/targets.json` `plate_within_percent` |
| (a) control, misread gap | When a plate meets its line, the same comparison against 37.81 (the gap read as 0.96) must miss. | the same | the same |
| (a) Magic on SG13G2 | Its plate as a ratio to the hand figure, whatever it is. | none, a report | the plan |
| (b) resistance | `a` to `b` of the 200 um wire, against RPSQ x squares (SG13G2 0.110 from `itf_typ`; sky130A 0.125 from `res_typical__cap_typical.spice`). | 10 % | `resistance_within_percent` |
| (c) wire | The 100 um wire's capacitance against the technology LEF's CPERSQDIST x area + EDGECAPACITANCE x perimeter. The field solve's figure is printed beside it on SG13G2. | 10 % | `wire_against` in targets; the percentage proposed |
| (d) coupling | SG13G2: `p`-`n` against the gate's field solve x 100 um. sky130A: unchecked (no permittivity), so the best result there is `passed, coupling unchecked`. | 10 % | proposed |
| doubled control | The gate copies each extraction file with its capacitances doubled, hands the copies in through `replace.json`, and re-extracts the two plates. | The plate must move by 2 within 10 %, and on SG13G2 miss (a). | proposed |
| expected pairs | Magic and KLayout-PEX on both kits: each offered or declared not offered with a reason. Magic on SG13G2 must be offered. | | `authority.json` |
| passed | `passed.json` read strictly and by `spec/extractors.py`, then held to the gate's findings in both directions: a claim the gate did not find, a result stronger or weaker than found, another version, or a finding with no record, each fail by name. At least one pair must pass. | Exact. | |
| ring | Below. | | |
| guard | Every file under `calib/gate`, `spec`, `sim`, `env`, `gates`, hashed before the parcel's first process and after its last. | Unchanged. | |

The result of a pair: `passed` when (a) where it has a line, (b), (c) and (d) meet their lines and both controls
behave; `passed, coupling unchecked` when the same holds but (d) could not be done; else `not passed`, with the
checks it missed.

What the gate-writer's runs found (each printed by the gate; see `controls/`): Magic 8.3.706 on SG13G2 gives the
plate at 1.000 times the hand figure (the "100x" of 2026 is not seen at this version), 137.36 ohm against 137.5,
coupling 128.7 aF/um against the field solve's 127.58, and the wire at 84.9 aF/um, 0.2 % from the field solve's
84.75 and 23 % over the LEF's 68.8. Magic on sky130A matches the kit's own figures. So, at the lines as they
stand, Magic passes on sky130A (`passed, coupling unchecked`) and not on SG13G2, where (c) is the only miss.

## The ring

No pass line (PLAN row X). The gate prints:

- the measured fit, recomputed from the 42 rows of `sweep_div8.csv` (clksel2 = 0, `inv2x<N>`), beside the
  page's 0.240 ns per inverter + 4.19 ns, with its residuals, and the delay per inverter;
- the measurement page's limits (one chip, one supply, uncontrolled temperature, a 4.19 ns overhead that is the
  tap multiplexer and clock path, harmonic modes without a reset, the raw pin valid to about 50 MHz);
- the parcel's predicted period over the measured one at each tap, and the predicted fit's delay per inverter;
- the tie: the gate writes its own deck around the published netlist (`ring_deck` in `check.py`: supplies,
  reset, clock, tap select 2 = 3 stages, its own two `.meas` lines), runs it with `sim/spice.py` on gf180mcuD,
  typical, 3.3 V, 25 C, and holds the parcel's 3-stage figure to it within 2 % (proposed). The published netlist
  is read against an allow-list first (`strict.check_ring_netlist`: subcircuits of R, C and X only, every X a
  subcircuit of the file or `pfet_06v0`/`nfet_06v0`). The tie runs only when no line above it has failed (it
  says so when it does not), with a timeout of a day (`authority.json` `ring.tie`).

The gate-writer has never seen the tie finish, so the deck's measuring rule (rising crossings 4 to 9 after a
reset released at 23 ns, 60 ns simulated) is untried: whether the ring is running by then, and whether 60 ns
holds nine periods at about 4.9 ns, is not shown. `stubs/pass_ring.py` states the measured fit, not a
simulation (`stubs/pass_ring_periods.json` says so).

## The thing under test cannot speak in the gate's voice (lead's rule of 22:15)

1. What the parcel provides runs or is read inside the gate's runs: its flow (which runs Magic or KLayout-PEX),
   its netlists, its ring prediction and `passed.json`. None of it is imported into the gate's process. Each
   script runs as its own process in its own directory (`run_part_process`); its standard output and error go to
   a log the gate never parses; only the named file is read.
2. Figures: the gate's own arithmetic on netlists read against the allow-list above (`strict.read_rc_netlist`);
   the gate's own field solve, run before any of the parcel's processes and kept in memory; the gate's own ring
   deck, with the gate's models, corner, options, supplies, stimulus and measurements, around the published
   netlist read against its allow-list (`strict.check_ring_netlist`). The parcel writes no SPICE the gate runs.
3. Parsers: JSON is read with no repeated key and no NaN (`strict.load_json`); the offers, files and prediction
   files must have exactly their keys; the prediction exactly the 14 measured taps; a netlist exactly one
   `.subckt`, one `.ends`, its ports exactly the structure's labels, each element name once.
   `passed.json` is never taken as a result: the gate recomputes every result and holds the file to it.
4. The must-fail stub `stubs/fail_voice_flow.py` prints `PASS ...` lines and `GATE X: PASSED` on its output and
   error and adds `.param`, `.meas`, `.option` and a `.control` block to its netlists. The gate fails it for the
   first refused card, by name (`controls/fail_voice.txt`).

What the gate cannot stop: the parcel's processes run as the same user in the same container, so they can write
any file in the worktree. The gate's guard fails a run in which a file under `calib/gate` (but its `controls/`,
where kept runs are written as they happen), `spec`, `sim`, `env` or `gates` changed, and `gates/run` checks this directory's hash; a file outside those (say under `build/`) is not
guarded, and the gate reads nothing there except the files it named. A process could also write to the gate's own
terminal through `/proc` and then kill the gate: the last line it printed would then be the gate's verdict
string, but `gates/run` also requires exit status 0 for a pass, which a killed gate does not give. A flow that
returns a netlist with the right numbers it did not extract (a table, not an extractor) is caught only by the
doubled-file control (its figures must follow the file the gate doubles) and by the structures being the gate's.

## What the gate does not check

- KLayout-PEX: no stub runs it; the gate's parts for it (the `.json` doubling, the interface) are untested
  against the tool.
- sky130A's plate and coupling: the kit's files in the image give no permittivity (see `authority.json`), so (a)
  is a report and (d) unchecked there.
- (c) on SG13G2 rests on the LEF's figures, which are 18.8 % under the gate's field solve for this wire.
- The field solve is two-dimensional and planar: wire ends and the passivation's shape are left out.
- The ring tie uses the published netlist only; a parcel that predicts from its own re-extraction of the ring is
  held to the published one.

## Stubs and controls

| Stub | Command arguments | Must | Kept |
|---|---|---|---|
| passing flow | `--flow calib/gate/stubs/pass_flow.py --passed calib/gate/stubs/pass_passed.json --ring calib/gate/stubs/pass_ring.py` | pass | not kept: it reaches the tie, a run of more than an hour, handed to the lead. `controls/pass_parts.txt` keeps the same with `--only inputs,solve,extract,passed`: no FAIL. |
| gap misread | `--flow calib/gate/stubs/fail_gap_flow.py --passed calib/gate/stubs/fail_gap_passed.json --ring calib/gate/stubs/pass_ring.py` | fail | `controls/fail_gap.txt` |
| passed.json claims more | `--flow calib/gate/stubs/pass_flow.py --passed calib/gate/stubs/fail_overclaim_passed.json --ring calib/gate/stubs/pass_ring.py` | fail | `controls/fail_overclaim.txt` |
| flow speaks in the gate's voice | `--flow calib/gate/stubs/fail_voice_flow.py --passed calib/gate/stubs/pass_passed.json --ring calib/gate/stubs/pass_ring.py` | fail | `controls/fail_voice.txt` |

Why each failing stub fails, from its kept run:
- gap misread: stub-gap's (a) plate, 37.81 aF/um^2 against 67.23; and `passed.json`'s claim for it, which the
  gate prints as missing "(a) plate". Its (b), (c), (d) and both controls pass; Magic is report-only there.
- claims more: Magic on SG13G2's (c), printed as FAIL because the file claims that pair, and the claim itself
  ("missed: (c) wire C"). Nothing else fails.
- speaks in the gate's voice: the first refused card (`.param`) for each offered pair, and then `passed.json`'s
  record, which no longer has a finding behind it, and "no extractor reached a passing result". The lines it
  printed appear nowhere in the gate's output.
In each, the ring's tie is not run (the gate has already failed) and the guard passes.

`controls/breaks/` keeps what the gate's tests printed with the gate broken on purpose, one way at a time.
