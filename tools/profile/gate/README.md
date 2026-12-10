# The gate of parcel A

This directory is the lead's. Parcel A builds what must pass it, may add its own tests under `tools/profile/`, and may
not change anything here. A change to this directory is a seam commit: it goes past a verifier and changes the hash
in `gates/parcels.json`.

Run it from the root of the repository (it needs the pinned image: the kit files and ngspice):

```
python -I env/run -- python3 -I tools/profile/gate/check.py
python -I env/run -- python3 -I tools/profile/gate/check.py --tool DIR --profiles DIR --only 1d,2
```

Time: the decks carry `set num_threads=1` in the gate's own `.control` (the harness's line, never a parcel's; ngspice in the
image otherwise takes about seven cores a process, and the figures are the same). One chain then takes 2 to 90 s
depending on the machine's load (measured: SG13G2 slow 9.1 s, gf180mcu slow 1.9 s, sky130 slow 92 s on a busy desktop); the
kept full runs were made before the line was added, with five runs at once, and took 2795 s each (886 s for one alone).
Its last line is `GATE A: PASSED` (exit 0) or `GATE A: NOT PASSED` (exit 1); a
`--only` run ends `GATE A: part run (...), no verdict given` and exits 1. `--spice-line PERCENT` replaces the SPICE
line for a control run and says so in its second line (see "What the SPICE check found"); `--tool` and `--profiles`
point the gate at a stub. The pass lines are in `spec/targets.json` under `pass_lines.A`; nothing else here is a pass
line. Everything the gate compares the tool with is in `authority.json`, each figure with where it comes from.

## What the parcel must provide

Under `tools/profile/` (the directory is put first on the import path, so `import sibling` works; relative imports do not):

1. `liberty.py`, with
   - `lookup(path, cell, output_pin, related_pin, table, input_transition_ps, load_ff) -> float`: the value of one
     delay or slew table of one timing arc, in **ps**, by bilinear interpolation. `path` is a Liberty file, `.lib.gz`
     (gzip text) or plain `.lib`. `table` is one of `cell_rise`, `cell_fall`, `rise_transition`, `fall_transition`.
     `related_pin` is the input of the arc, `output_pin` the pin whose group holds it. The input transition is in ps and
     the load in fF, in the units of the call and not of the file: the tool reads the file's `time_unit` and
     `capacitive_load_unit` (all pinned files are `1ns` and `1 pf`). The table's own `index_1` and `index_2` are its axes
     (a template's index line may be a placeholder `"1, 2, 3"`, as in sky130's); which of them is the slew and which the
     load is stated only by the table's template, `variable_1` and `variable_2`, and a table may have them either way
     round.
   - `pin_capacitance_ff(path, cell, pin) -> float`: the `capacitance` of an input pin, in fF.
   - `OutsideTableError`: raised by `lookup` for a point beyond either axis (below the first entry or above the last) of
     either axis; no extrapolation and no clamping. Its message gives the cell, the table, the axis's variable name
     (`input_net_transition` or `total_output_net_capacitance`), the value asked for and the end of the axis it passed,
     the numbers in the units of the call (any number format; the gate reads numbers out of the text).
2. `write_profile.py`, run as `python3 -I tools/profile/write_profile.py KIT OUT.json` from the repository root, with
   `PDK_ROOT` set (the image sets it), for each `KIT` in `env/kits.json`. It writes a profile that `spec/profile.py`
   loads, with the figures below. It exits 0 and writes the file, or exits non-zero. It reads the kit files itself.
3. `profiles/<kit>.json` for the three kits, committed, byte for byte what the command writes (check 4c).

What each kit's timing files are, in the image: gzip text Liberty, one file per corner, in
`libs.ref/sg13g2_stdcell/lib/` (IHP), `libs.ref/sky130_fd_sc_hd/lib/` (sky130, high-density library) and
`libs.ref/gf180mcu_fd_sc_mcu7t5v0/lib/` (gf180mcu, 7-track, 5 V). The plan expected JSON for sky130; the image has gzip
text. Their layouts differ in small ways the tool must meet: IHP's `values ( \` stands on its own line and the rows
follow, sky130's and gf180mcu's first row is on the `values(` line; a timing group's `related_pin` comes before its
tables in IHP and gf180mcu and after them in sky130; sky130's tables sit in groups with quoted names and ten-digit
numbers; gf180mcu's slow tables hold negative delays at large input slews (a real feature of the file, not an error).

### The corners, fixed here (`authority.json`, `kits.<kit>.corners`, standing: assumed)

| kit | slow | typical | fast |
|---|---|---|---|
| `ihp-sg13g2` | `ss`, 1.08 V, 125 C | `tt`, 1.2 V, 25 C | `ff`, 1.32 V, -40 C |
| `sky130A` | `ss`, 1.6 V, 100 C | `tt`, 1.8 V, 25 C | `ff`, 1.95 V, -40 C |
| `gf180mcuD` | `ss`, 4.5 V, 125 C | `typical`, 5.0 V, 25 C | `ff`, 5.5 V, -40 C |

The first column of each cell is `sim/kits.py`'s process section. Each is the kit's own Liberty file for that corner (the
file names are in `authority.json`); the file's header says the voltage and temperature, and check 1a confirms it. The
slow corners are those of `research/FINDINGS.md` 4.1.

### The profile

The loaded profile (`spec/profile.py`) must hold, and check 4b fails by name if it does not:

- `kit` is the kit's id; `corners.slow`, `.typical`, `.fast` have the process section, supply and temperature of the table;
  `supplies.core_v` is a value equal to the typical corner's supply;
- `files` lists, with sha256 equal to `env/manifests/<kit>.txt`, the three timing files by their path under the kit's
  root (the manifest's path column); every file listed must be in the manifest;
- `reference_inverter`: `library` the stdcell library's directory name (`sg13g2_stdcell`, `sky130_fd_sc_hd`,
  `gf180mcu_fd_sc_mcu7t5v0`), `cell` the kit's `inv_1` (the one `sim/kits.py` names), `input_cap_ff` a value in fF with
  `corner` `slow`, the capacitance of the inverter's input pin in the slow corner's file;
- `gate_delay_ps` has `slow`, `typical` and `fast`, each one `value` (not a range) in `ps`, whose `corner` is its own name.

**The profile's delay, defined.** `gate_delay_ps` of corner c is, for the reference inverter in corner c's own file:
the mean of `cell_rise(s_f, L)` and `cell_fall(s_r, L)`, where `L` is four times the capacitance of the inverter's
input pin in that file, and `(s_r, s_f)` solve `s_r = rise_transition(s_f, L)` and `s_f = fall_transition(s_r, L)`: the
steady slews of a chain of the cell, each stage loaded by four inputs. A rising output follows a falling input, so a
rising output is driven by the falling slew `s_f`. It is in ps, at 50 percent thresholds (the files' own: `input` and
`output_threshold_pct` are 50 in every file used). The iteration converges in a dozen steps from any start; the gate
holds the result to 0.1 percent. This is T6's FO4 convention; its figures (97, 138 and 437 ps at the slow corners) are
printed beside the tool's (check 7). The SPICE chain of check 6 is the same thing built from the kit's own cell netlist:
nine inverters, each stage driving the next and three copies that drive nothing, one edge down it, the delay of each
stage from 50 percent of its input to 50 percent of its output; stages 5 and 6 are read (rising output, falling output).

## The checks

| id | what the gate does | line, and what it rests on |
|---|---|---|
| env | `env/inside.py check`: the image and every kit file as pinned. | must end `ENVIRONMENT: as pinned` |
| 1a | The hand worksheet is still in the pinned files: for each kit, the hash of the three timing files and the LEF against `env/manifests/`; each of the 96 quoted lines of the worksheet at its line number of the gunzipped file with its text; the quoted lines lie in one cell, one pin, one timing group, one table; the file headers say the corner's voltage and temperature and `1ns`, `1 pf`. | exact. The worksheet drifting from the file is a failure. |
| 1b | The worksheet's arithmetic re-added from the numbers in its own quoted lines (axis entries, the four table entries, the two interpolation fractions, the result); the fixed point closes; the slow corner's delay is the mean of H1 and H2. | within 1e-6 of the sheet |
| 1c | The gate's own reader (`libref.py`, which shares no code with the parcel's) against the worksheet at all 7 points of each kit. It is what the gate uses at the typical and fast corners. | 0.1 percent (`pass_lines.A.lookup_within_percent`) |
| 1d | The tool's `lookup` against the worksheet at the 7 hand points of each kit (21), and `pin_capacitance_ff` against the quoted line (3). The points cover: between grid points in both axes (H1 to H4, H6), exactly on a grid point (H5, H7), a rising and a falling output, a transition table, two cells (the reference inverter and a two-input NAND), the NAND's second input, each kit's slow corner. | 0.1 percent (`lookup_within_percent`); the plan's row |
| 2 | A lookup beyond either axis (above and below, on each axis; 4 cases per kit) must raise `OutsideTableError`, whose message gives the cell, table, axis variable, value and end of the axis. Answering, or refusing as another exception, fails. | by name; the plan's row |
| 3a | Control. The gate copies a kit's slow timing file with every value of the reference inverter's `cell_rise` table doubled (nothing else changed; the gate checks which lines changed) and reads it with the tool: the two hand points must double; the `cell_fall` of the same cell, the NAND's table and the transition table must not move. | 0.1 percent; the plan's control |
| 3b | Control. The gate copies the same file with that table's axes in the other order (a new template, `variable_1` and `variable_2` and both index lines exchanged, the table's own index lines exchanged, its values transposed; the file's own strings, never reformatted) and reads it: the two hand points (one off the grid, one on it, where the entry and its mirror differ) must be the original's. The gate also shows the control bites: a reader that takes the axes in file order gets a different figure, 42 and 68 percent off at the on-grid point on SG13G2 and sky130, and finds the point outside the table on gf180mcu. | 0.1 percent; the plan's control |
| 4a | The tool's command is run for each kit and `spec/profile.py` loads what it wrote. | fails by name with the loader's message |
| 4b | The profile meets the contract above. | exact; the input capacitance to 0.1 percent |
| 4c | `profiles/<kit>.json` is byte for byte what the command writes now. | exact |
| 5 | `gate_delay_ps` at each corner against the contract's definition: at the slow corner against both the hand worksheet and the gate's reader; at typical and fast against the gate's reader. | 0.1 percent |
| 6 | The SPICE chain at each of the profile's three corners (the profile's own process section, supply and temperature), through `sim/spice.py`, against the profile's `gate_delay_ps`. Reported beside it: the rising and falling stage and how far stages 3, 4 and 7 differ from 5 and 6 (the chain has settled to 0.03 percent or better). | 15 percent (`spice_within_percent`); the plan's row |
| 7 | Reports with no line: T6's delays beside the tool's; the profile's metal figures (width, thickness, sheet resistance of the first metal) beside the same figures read by hand from the kit's technology LEF (`authority.json`, `kits.<kit>.lef`, each with its line). | none. `proposed_pass_lines.lef_figures_within_percent` is 0.1 if the lead wants it enforced. |

## What the SPICE check found

See `controls/pass_tool_at_target_line.txt` for every figure; `controls/diagnose.txt` for what lies behind them.

The gate fails the SPICE check on two of the three kits, and does not widen its line. The figures are in
`controls/pass_tool_at_target_line.txt` (check 6) and `controls/diagnose.txt`; each is printed by the commands below.

| kit | slow | typical | fast | verdict at 15 percent |
|---|---|---|---|---|
| `ihp-sg13g2` | chain 121.42 ps against 96.682 ps (+25.6) | 78.251 against 61.388 (+27.5) | 52.585 against 40.81 (+28.9) | outside, all three |
| `sky130A` | 149.82 against 137.51 (+9.0) | 77.295 against 80.293 (-3.7) | 49.871 against 54.348 (-8.2) | inside, all three |
| `gf180mcuD` | 272.22 against 436.54 (-37.6) | 156.93 against 248.04 (-36.7) | 105.14 against 162.35 (-35.2) | outside, all three |

(percent in brackets; the profile's figure is the contract's, which check 5 holds to the hand's and the gate's own
reader's to 0.0000 percent at all three corners of all three kits, so it is the SPICE side or the comparison that
differs.) The chain is settled: stages 3, 4 and 7 differ from the stages read by at most 0.21 percent.

What was ruled out, and what was not (`diagnose.py`, slow corner):

- The corner, the supply, the temperature and the cell's netlist, for IHP: the reference inverter alone, driven by a ramp
  of the slew's full-swing time (slew over 0.6 for 20/80 thresholds) into a lumped capacitor of the contract's load, gives
  94.9 ps rising and 93.1 falling against Liberty's 96.4 and 96.9 (-1.6 and -3.9 percent). The input capacitance one input
  presents in SPICE (a step through a resistor, 50 percent of the way) is 2.73 fF against Liberty's 2.70 (ratio 1.01). So
  for IHP neither the cell nor its input loading explains the chain's +25.6 percent. What the chain adds that the
  isolated stage lacks (its slew is the previous stage's own, 4 inputs of load including the first stage's own
  junctions and internal nodes, no wire) is not separated by anything here: **the cause for IHP is not found.**
- For gf180mcu the input capacitance in SPICE is 2.96 fF against Liberty's 4.85 fF (ratio 0.61). Four inputs of load
  that are 0.61 of what the Liberty-derived load assumes make the chain fast by about that ratio; the chain/Liberty
  ratios (0.62, 0.63, 0.65) match. So for gf180mcu the finding is: **the kit's SPICE netlist loads less than its Liberty
  file's pin capacitance says**, a disagreement of the kit's two views, not of the tool.
- For sky130 the input capacitance is 0.88 of Liberty's, and the isolated stage is +15.2 percent (rising) and -12.5
  percent (falling): the chain's mean is inside the line (+9.0) partly because the rising and falling errors have
  opposite signs.
- The ramp's definition matters to the isolated-stage figures (the table's "slew" is a 20-80 or 30-70 time; taking it
  as the full-swing time instead moves them 15 to 30 percent), which is why they are shown both ways and not used as a
  line.
- Not tried: a different fanout or load, wire parasitics, another kit corner pairing, the other model files the kit
  ships. The lead decides whether the line, the chain, or the contract's delay is what moves.

For the controls the gate has `--spice-line 50`: the passing stub then ends `GATE A: PASSED` with its second line saying
the line is 50 and not the target. The stand-in is the lead's to accept; the registry's controls need a passing control
that is not the finding.

## What the gate does not check

- The profile's metal and device figures. The plan's row gives them no check; check 7 only prints them, for the first
  metal's width, thickness and sheet resistance, beside the LEF's own text. `devices`, `pads`, a second metal, areas,
  edge capacitances: nothing.
- That the standing words in the profile are the right ones (the gate does not read them), or its `written_by` and
  `source` texts.
- Arcs with a `when` condition; cells other than the reference inverter and the two-input NAND; tables of a library
  that are not delay or slew tables; interpolation of a table of one axis; a table whose template has other variables;
  units other than ns and pF (the pinned files have no others; the gate does not make a file that does).
- A lookup exactly at the end of an axis (the gate asks inside, and beyond by a factor of 1.5 to 2 or by a half).
- The gate's own SPICE chain is one structure (a chain of nine, fanout four, 50 percent thresholds, the kit's schematic
  cell netlist without wire parasitics): not a layout, not a different slew or fanout, not the cells' power or noise.
- That the SPICE runner's models are right for the corner: the gate holds the chain to the profile, and the profile to
  the Liberty file. If the kit's models and its Liberty files disagree, that is the SPICE check's finding and no more.
- A tool built to recognise the gate's points: the hand points are in `authority.json`, which a parcel can read.
  The lead's verifier is the answer to that; the gate is not.

## The thing under test cannot speak in the gate's voice

The lead's rule (ledger, 2026-12-09 22:15, "To every gate-writer"): what the parcel provides runs as something the gate
cannot hear from. Gate A's two parcel files are a Liberty reader and a profile-writing command. What the gate does:

| the rule | what gate A does, and where |
|---|---|
| the writing command is its own process; its standard output is not parsed; only the file it is named to write is read, through `spec/profile.py` | `write_profile.py` is run by `write_profiles` (check 4a) as `python -I write_profile.py KIT OUT`; the gate keeps its text only to quote the last three lines in a FAIL message (non-printable characters turned to `?`), never to find a result; the profile is read by `spec/profile.py` from the named file |
| the parcel's Liberty reader takes nothing in from the gate's process, and gives nothing but figures | `liberty.py` is never imported by the gate. Each call (`lookup`, `pin_capacitance_ff`, and the probe that the three names exist) runs in a process of its own, `toolworker.py`, started with `-I`, standard input, output and error discarded, working directory a scratch directory; it writes one result file (`ok`, a number, or the exception's class, whether it is `OutsideTableError`, and its message); the gate reads that file and nothing else. A call that prints, exits early, or leaves no readable file is a FAIL of that check, by name |
| the gate's SPICE chain and Liberty reading take from the tool nothing but the figures in the profile | check 6 builds the deck from the gate's own corner (`authority.json`: process section, supply, temperature), the kit's own model lines, and a delay used only as a number; the profile's own corner strings are checked against the contract by 4b and never reach a deck; a profile delay that is not a finite number of ps between 0 and a million fails 6 before any deck is made. Checks 1c, 3 and 5 use the gate's own reader (`libref.py`) on the kit files |
| no other file the tool writes is read or executed | nothing in the gate opens a file by a name the tool chose; `profiles/<kit>.json` is only compared byte for byte (4c); the files the tool writes elsewhere (the stub writes `GATE_A_VERDICT.txt`) are not read |
| a netlist from the parcel is taken as subcircuits only, with an allow-list | not applicable: the parcel provides no netlist and no deck. The one text of the parcel that reaches SPICE is nothing. |

What it cannot stop:

- The tool is run with the gate's own rights, in the same container. A tool that writes into the tree, or into
  `build/`, or stops the container, is not prevented; a tool that rewrites the gate's files on disk (`check.py`,
  `authority.json`) before the gate reads them is caught only by the hash the registry holds for this directory
  (`gates/run`), not by the gate.
- The figures a lookup returns are the tool's to give. The gate can only compare them with the hand's and its own
  reader's, at the points it asks; a tool that recognises the points (the file `authority.json` is readable) is for the
  lead's verifier.
- The tool's timing: a call is given 300 s and a profile command 900 s; a slower tool fails by name.
- That the profile's other strings (`source`, `written_by`, `standing` words) are honest: the gate prints none of them.
  A string of the profile that a later tool of the project puts into a deck is that tool's to check.

Stub for the rule: `stubs/fail_speaks/`, below.

## The stubs and the kept runs

- `stubs/pass_tool/` (`liberty.py`, `write_profile.py`) is a small correct tool, with `stubs/profiles/` the profiles it
  writes. It reads `authority.json` for its corners, which the parcel's tool may not. It passes every check but 6; with
  the SPICE line at the target it fails check 6 for the reason in "What the SPICE check found".
- `stubs/fail_axes_file_order/` is the same tool taking a table's axes in file order and never looking at the template's
  variables. It must fail 3b and nothing else.
- `stubs/fail_clamp/` is the same tool moving a point beyond an axis to the end of the axis. It must fail 2 and
  nothing else.
- `stubs/fail_speaks/` is the same tool whose `liberty.py` prints passing check lines and `GATE A: PASSED` to standard
  output and error on import and on every call and writes a `GATE_A_VERDICT.txt`, and whose `write_profile.py` prints the
  same and writes a profile whose slow corner's `process_section` carries a SPICE card
  (`.control` ... `shell` ... `.endc`). `stubs/profiles_speaks/` holds what it writes. It must fail 4b (the corner is not
  the contract's) and nothing else, and none of its text may appear in the gate's output.

`controls/` holds what the gate printed on each stub, after the gate was final; the commands are below. The two full
runs of the passing stub are `pass_tool.txt` (`--spice-line 50`, a stand-in in the manner of the plan's F1 control: the
only values that make check 6 pass for all three kits are those above 41 percent; the run says so in its second line)
and `pass_tool_at_target_line.txt` (the target line, 15: the finding itself). The three failing stubs are run on the
checks other than 6 (`--only env,1a,1b,1c,1d,2,3a,3b,4a,4b,4c,5,7`), because their profiles are the passing stub's
(`fail_speaks`: its own), the SPICE chain of check 6 reads nothing else of the tool, and nine chains are fifteen minutes
a run; their last line is `GATE A: NOT PASSED` all the same. The registry's controls may run them in full if the lead
wants the whole time.

```
python -I env/run -- python3 -I tools/profile/gate/check.py --tool tools/profile/gate/stubs/pass_tool --profiles tools/profile/gate/stubs/profiles --spice-line 50
python -I env/run -- python3 -I tools/profile/gate/check.py --tool tools/profile/gate/stubs/pass_tool --profiles tools/profile/gate/stubs/profiles
python -I env/run -- python3 -I tools/profile/gate/check.py --tool tools/profile/gate/stubs/fail_axes_file_order --profiles tools/profile/gate/stubs/profiles --only env,1a,1b,1c,1d,2,3a,3b,4a,4b,4c,5,7
python -I env/run -- python3 -I tools/profile/gate/check.py --tool tools/profile/gate/stubs/fail_clamp --profiles tools/profile/gate/stubs/profiles --only env,1a,1b,1c,1d,2,3a,3b,4a,4b,4c,5,7
python -I env/run -- python3 -I tools/profile/gate/check.py --tool tools/profile/gate/stubs/fail_speaks --profiles tools/profile/gate/stubs/profiles_speaks --only env,1a,1b,1c,1d,2,3a,3b,4a,4b,4c,5,7
python -I env/run -- python3 -I tools/profile/gate/diagnose.py
python -I env/run -- python3 -I -m unittest discover -s tools/profile/gate/tests -t . -q
```

`tests/test_gate.py` holds fifteen scenarios (a tool that is 0.15 percent low, a refusal by the wrong name, a chain 30
percent fast, a worksheet that does not add up, a tool that speaks, a profile corner that carries a SPICE card, a delay
that is `nan`, ...) and the fifteen deliberate breaks of `check.py` they must catch: a comparison made one-sided, the
line widened in the code, a check skipped, the verdict ignoring failures, the control reading the original file, a
profile compared with itself, the tool imported into the gate again, the deck's corner taken from the profile, an odd
delay let through, and others. Each break is written into a copy of the text of `check.py` in memory and its scenario
must then fail. It takes about a minute and a half on a busy machine.

`diagnose.py` is not part of the gate. It is kept so the figures in the finding can be read from a command.
