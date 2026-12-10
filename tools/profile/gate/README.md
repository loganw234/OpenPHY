# The gate of parcel A

This directory is the lead's. Parcel A builds what must pass it, may add its own tests under `tools/profile/`, and may
not change anything here. A change to this directory is a seam commit: it goes past a verifier and changes the hash
in `gates/parcels.json`.

Run it from the root of the repository (it needs the pinned image: the kit files and ngspice):

```
python -I env/run -- python3 -I tools/profile/gate/check.py
python -I env/run -- python3 -I tools/profile/gate/check.py --tool DIR --profiles DIR --only 1d,2
```

Time: the decks carry `set num_threads=1` in the gate's own `.control` (the harness's line, never a parcel's, and
without `run`: under `ngspice -b` a `run` there makes every analysis and measurement happen twice); ngspice in the image
otherwise takes about seven cores a process. Everything runs on aibox with `OPENPHY_ENV_HOST=aibox` in front of
`env/run` (see the commands below); the time of a whole run is in the kept run's last lines. Its last line is
`GATE A: PASSED` (exit 0) or `GATE A: NOT PASSED` (exit 1); a `--only` run ends `GATE A: part run (...), no verdict given`
when nothing failed, and exits 1. `--tool` and `--profiles` point the gate at a stub; there is no option that changes a
pass line. The pass lines are in `spec/targets.json` under `pass_lines.A` and nowhere else; nothing else here is a pass
line, and nothing in `authority.json` decides one. That includes which kit has no SPICE line: `pass_lines.A.spice_report_only`
(a list of kits) names the kits whose SPICE chain is reported with no line, and a kit is reported with no line only if it is
named there. The gate reads `pass_lines.A` whole before anything else runs (nothing of the parcel's is started, no file of the
kits is read): only the keys it knows; `lookup_within_percent` and `spice_within_percent` numbers above 0; each kit named under
`spice_within_percent_by_kit` or `spice_report_only` a kit of `env/kits.json`, with a number above 0 where it has a line, in at
most one of the two; each key with its reason under `rests_on`; and the kits of `spice_report_only` are exactly the kits that
`authority.json` (`spice_report_only`) keeps a reason for. A fault is a `FAIL` line naming it (check `run`) and
`GATE A: NOT PASSED`; `authority.json` keeps the reason and the figures for this README and decides nothing, so a kit named in one
and not in the other fails by name. Everything the gate compares the tool with is in `authority.json`, each figure with where it
comes from.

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
   - `pin_capacitance_ff(path, cell, pin) -> float`: the `capacitance` of the named input pin of the named cell, in fF. The gate
     asks for the reference inverter's input and for **both inputs of the kit's two-input NAND** (their capacitances differ in
     the files by 0.5 to 7 percent), so an answer for the cell, or for the first pin found, is seen.
   - `OutsideTableError`: raised by `lookup` for a point beyond either axis (below the first entry or above the last) of
     either axis; no extrapolation and no clamping, however little beyond the end (the gate asks 1.01 times the last entry
     and 0.99 times the first as well as 1.5 to 2 times and a half). **What the message must hold** (it is the parcel's
     contract; check 2 reads the message as text and fails each thing missing by name):
     1. the cell's name, as in the call;
     2. the table's name (`cell_rise`, ...);
     3. the variable name of the axis that was passed (`input_net_transition` or `total_output_net_capacitance`), and **not**
        the variable name of the other axis: a message that names both axes, or the other one, fails, because it does not say
        which was passed;
     4. the value asked for on that axis, and 5. the end of that axis it passed (the first entry for a value below the axis,
        the last for a value above), both in the units of the call (ps or fF), each as a decimal number that reads to within
        1e-4 of itself (`%g` gives six digits; a message that gives both ends of the axis holds the end it passed). The digits
        of the cell's and the table's names are not read as figures.
     The gate reads numbers out of the text, in any number format. It does not read which side the value is on.
2. `write_profile.py`, run as `python3 -I tools/profile/write_profile.py KIT OUT.json` (OUT is an absolute path; the working directory is the gate's, under `build/`, and is not the repository root: find files by the path of your own file, never by the working directory), with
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
nine inverters, each stage driving the next and three copies, each copy driving three more copies that drive nothing (the
"twolevel" chain of `spicechain.py`: 117 instances, a fan-out of four whose loads are themselves loaded), one edge down it, the
delay of each stage from 50 percent of its input to 50 percent of its output; stages 5 and 6 are read (rising output, falling
output).

## The checks

| id | what the gate does | line, and what it rests on |
|---|---|---|
| env | `env/inside.py check`: the image and every kit file as pinned. | must end `ENVIRONMENT: as pinned` |
| 1a | The hand worksheet is still in the pinned files: for each kit, the hash of the three timing files and the LEF against `env/manifests/`; each of the 102 quoted lines of the worksheet at its line number of the gunzipped file with its text; the quoted lines lie in one cell, one pin, one timing group, one table (and each quoted capacitance is the capacitance line of the named pin of the named cell: the inverter's input and both inputs of the NAND); the file headers say the corner's voltage and temperature and `1ns`, `1 pf`. | exact. The worksheet drifting from the file is a failure. |
| 1b | The worksheet's arithmetic re-added from the numbers in its own quoted lines (axis entries, the four table entries, the two interpolation fractions, the result); the fixed point closes; the slow corner's delay is the mean of H1 and H2. | within 1e-6 of the sheet |
| 1c | The gate's own reader (`libref.py`, which shares no code with the parcel's) against the worksheet at all 7 points of each kit. It is what the gate uses at the typical and fast corners. | 0.1 percent (`pass_lines.A.lookup_within_percent`) |
| 1d | The tool's `lookup` against the worksheet at the 7 hand points of each kit (21), and `pin_capacitance_ff` against the quoted lines in the slow corner's file (9: the reference inverter's input and both inputs of the NAND, in each kit; the NAND's two inputs differ in every kit, by 2.4 percent on SG13G2, 0.47 on sky130, 6.8 on gf180mcu, against a line of 0.1). The points cover: between grid points in both axes (H1 to H4, H6), exactly on a grid point (H5, H7), a rising and a falling output, a transition table, two cells (the reference inverter and a two-input NAND), the NAND's second input, each kit's slow corner. | 0.1 percent (`lookup_within_percent`); the plan's row |
| 2 | A lookup beyond either axis (above and below, on each axis, each **just beyond** (1.01 times the last entry, 0.99 times the first) and **far beyond** (1.5 or 2 times the last entry, half the first): 8 cases per kit) must raise `OutsideTableError`, whose message holds what "What the parcel must provide" says it must (the cell, the table, the variable of the axis passed and only that one, the value asked for and the end passed). Answering, or refusing as another exception, or a message that lacks any of it or names the other axis, fails, each case by its own line. The gate also holds its own cases to what it needs: each end of each axis once near and once far, each limit the end of the axis the worksheet quotes (1a confirms the quote against the file), each point beyond that end by 2 percent at most (near) or 1.4 times or more / 0.6 times or less (far), the other coordinate inside its axis; a fault is a `FAIL` line. | by name; the plan's row |
| 3a | Control. The gate copies a kit's slow timing file with every value of the reference inverter's `cell_rise` table doubled (nothing else changed; the gate checks which lines changed) and reads it with the tool: the two hand points must double; the `cell_fall` of the same cell, the NAND's table and the transition table must not move. | 0.1 percent; the plan's control |
| 3b | Control. The gate copies the same file with that table's axes in the other order (a new template, `variable_1` and `variable_2` and both index lines exchanged, the table's own index lines exchanged, its values transposed; the file's own strings, never reformatted) and reads it: the two hand points (one off the grid, one on it, where the entry and its mirror differ) must be the original's. The gate also shows the control bites: a reader that takes the axes in file order gets a different figure, 42 and 68 percent off at the on-grid point on SG13G2 and sky130, and finds the point outside the table on gf180mcu. | 0.1 percent; the plan's control |
| 4a | The tool's command is run for each kit and `spec/profile.py` loads what it wrote. | fails by name with the loader's message |
| 4b | The profile meets the contract above. | exact; the input capacitance to 0.1 percent |
| 4c | `profiles/<kit>.json` is byte for byte what the command writes now. | exact |
| 5 | `gate_delay_ps` at each corner against the contract's definition: at the slow corner against both the hand worksheet and the gate's reader; at typical and fast against the gate's reader. | 0.1 percent |
| 6 | The SPICE chain at each of the three corners (the gate's own process section, supply and temperature from `authority.json`; the profile gives the chain only its delay, as a number of ps), through `sim/spice.py`, against the profile's `gate_delay_ps`. The chain is nine of the kit's reference inverter in which every stage drives the next and three copies that each drive three more (the structure that matters, see "What the SPICE check found"); stages 5 and 6 are read, and how far stages 3, 4 and 7 differ from them is reported. **Read this row plainly:** for a tool that passes check 5 this figure does not depend on the tool; it is the kit's own SPICE against the kit's own Liberty. What check 6 adds is a shared mistake of definition or corner (the tool and the gate's reader agreeing on a wrong delay, or on the wrong corner's), and it cannot see a mistake smaller than the room between its line and the kit's own disagreement. Also: a self-check per kit with a line, printed as a report: the smallest effect of a delay taken at the neighbouring corner (four pairs, the gate's reader's delays); a line that is not under it is a NO PASS (the line cannot tell a corner from its neighbour). | per kit, from `spec/targets.json`: `pass_lines.A.spice_within_percent_by_kit[kit]`, else `spice_within_percent`; gf180mcu is reported with no line (`authority.json`, `spice_report_only`). Proposed: SG13G2 20, sky130 the global 15 |
| 7 | Reports with no line: T6's delays beside the tool's; the profile's metal figures (width, thickness, sheet resistance of the first metal) beside the same figures read by hand from the kit's technology LEF (`authority.json`, `kits.<kit>.lef`, each with its line). | none. `proposed_pass_lines.lef_figures_within_percent` is 0.1 if the lead wants it enforced. |

## What the SPICE check found

`controls/loads.txt`, `controls/pex.txt` and `controls/diagnose.txt` print every figure below (`loads.py`, `pex.py`,
`diagnose.py`, none part of the verdict). The chain is read at stages 5 and 6 of nine.

**The chain's structure moves the figure.** Check 6's first chain (kept in `controls/loads.txt` as `plain`) gave each
stage three copies that drive nothing. An unloaded inverter's output swings fully while its input is mid-edge, so its
gate-to-drain capacitance is charged through twice the swing during the edge being timed; in a fan-out of four whose loads
are themselves loaded that charge mostly comes after the 50 percent point. Four chains, percent from the Liberty-derived
delay, at all nine corners:

| kit corner | Liberty ps | plain | loaded (copy outputs 4 x pin C) | tapered (stage k = 4^k, `m=`) | twolevel (copies drive 3 copies) |
|---|---|---|---|---|---|
| ihp slow | 96.682 | +25.6 | +13.9 | +14.2 | +15.5 |
| ihp typical | 61.388 | +27.5 | +14.9 | +15.2 | +16.5 |
| ihp fast | 40.81 | +28.9 | +15.3 | +15.7 | +16.9 |
| sky130 slow | 137.51 | +9.0 | +2.2 | no (see below) | +3.7 |
| sky130 typical | 80.293 | -3.7 | -10.1 | no | -8.8 |
| sky130 fast | 54.348 | -8.2 | -14.6 | no | -13.4 |
| gf180mcu slow | 436.54 | -37.6 | -44.0 | -42.9 | -42.4 |
| gf180mcu typical | 248.04 | -36.7 | -43.1 | -42.1 | -41.6 |
| gf180mcu fast | 162.35 | -35.2 | -41.7 | -40.7 | -40.2 |

- The three loaded chains agree with each other (within 0.5 points for loaded and tapered, within 1.6 for twolevel) and
  not with the plain chain, by 12 to 14 points on SG13G2, and by 6 to 7 points the other way on gf180mcu. So the plain
  chain's +25 to +29 percent on SG13G2 is mostly the unloaded copies; the lead's reading holds for that.
- It does not hold the SG13G2 chain inside 15 percent: +14 to +17 remain, which the isolated-stage and input-capacitance
  figures (`diagnose.txt`: stage within 1.6 and 3.9 percent, input capacitance 1.01 of Liberty's) do not explain. The
  cause of that remainder is not found.
- sky130's subcircuit does not take the instance's `m=` (the input capacitance of one instance is 1.000 times with
  `m=4`; the tapered column is the same as a chain of equal inverters each driving one, -65 to -71 percent), so its tapered
  chain is not a result; SG13G2's and gf180mcu's take it (input capacitance 4.4 and 5.1 times; their tapered rows settle
  to only 8 to 9 percent on gf180mcu). Twolevel does not need `m=` and is what check 6 now holds.
- sky130 moves the other way: the loaded chains are 10 to 15 percent fast at typical and fast.

**gf180mcu: the cell is a schematic and the table was characterised with parasitics.** The pinned files give the cell as
SPICE (`spice/*.spice`) and as CDL (`cdl/*.cdl`): two transistors and no capacitor, no diffusion area or perimeter. The
layout (`mag/gf180mcu_fd_sc_mcu7t5v0__inv_1.mag`) is in the image, and so is Magic; `pex.py` extracts it with every
capacitance kept (`extract.tcl`: 15 capacitors between the cell's nodes, 2.62 fF in all, and `ad`, `as`, `pd`, `ps` on both
devices) and runs the same chains with that subcircuit in place of the kit's SPICE cell (`controls/pex.txt`):

| gf180mcu | schematic plain | schematic twolevel | extracted plain | extracted twolevel | input capacitance (schematic, extracted, of Liberty's) |
|---|---|---|---|---|---|
| slow | -37.6 | -42.4 | -17.3 | -23.9 | 0.61, 0.80 |
| typical | -36.7 | -41.6 | -16.1 | -22.9 | 0.63, 0.82 |
| fast | -35.2 | -40.2 | -14.6 | -21.4 | 0.65, 0.85 |

The extraction closes about half the gap and not the rest (a Magic extraction of the kit's layout is not the foundry's
characterisation netlist, which is not in the image). So a schematic chain cannot be held to a table characterised with
parasitics, and the decision on what to do about gf180mcu is the lead's to record. Check 6 reports gf180mcu's chain with no
line (`spice_report_only` in `authority.json`, with the reason).

**What check 6 holds (proposal, in `authority.json`, `proposed_pass_lines`; the lead's decision of 2026-12-10).** The twolevel
chain. Given check 5 (the profile's delay held to the gate's reader within 0.1 percent at every corner), the figure is the
kit's, not the parcel's, and what check 6 can still catch is a mistake the tool and the gate's reader share: the
definition of the delay, or the corner a figure is taken at. So a line has two bounds that are not a multiple of a result.
Below, the kit's own disagreement (the correct tool's chain against its delay): SG13G2 +15.5, +16.5, +16.9 and sky130
+3.7, -8.8, -13.4 percent at slow, typical, fast. Above, the smallest effect of a delay taken at the neighbouring corner,
which the gate computes from its own reader's delays and prints: SG13G2 22.3 percent (the fast corner's chain, 47.71 ps,
against the typical corner's delay, 61.39 ps), sky130 34.7. Hence SG13G2 20, between 16.9 and 22.3 (25 would pass the fast
corner holding the typical corner's delay, and the gate says NO PASS for it), and sky130 the global 15 (its worst is
-13.4); gf180mcu none. The test `neighbour_corner` shows both.

Room, in points, each kit's own disagreement against its line, for a delay that is wrong in a way the tool and the
reader share: SG13G2 (line 20): 3.1 if the delay is too low (the chain's ratio goes above its own +16.9), 35.5 if too
high (36.9 at the fast corner, 35.5 at the slow); sky130 (line 15): 11.3 if too low, 1.6 if too high (its own -13.4 is
close to the line, so a delay too high by a few percent fails there). gf180mcu: no line, no room to give. The check cannot
see a mistake smaller than that room; check 5 holds the tool to the reader and the reader to the definition, not this.

**Open item: the +14 to +17 percent on SG13G2 has no known cause.** The loaded chains reach +14 to +17 percent (twolevel
+15.5, +16.5, +16.9); the isolated stage within 1.6 and 3.9 percent and an input capacitance of 1.01 of Liberty's do not
explain it. The line of 20 rests on that figure staying where it is.

## What the gate does not check

- The profile's metal and device figures. The plan's row gives them no check; check 7 only prints them, for the first
  metal's width, thickness and sheet resistance, beside the LEF's own text. `devices`, `pads`, a second metal, areas,
  edge capacitances: nothing.
- That the standing words in the profile are the right ones (the gate does not read them), or its `written_by` and
  `source` texts.
- Arcs with a `when` condition; cells other than the reference inverter and the two-input NAND; tables of a library
  that are not delay or slew tables; interpolation of a table of one axis; a table whose template has other variables;
  units other than ns and pF (the pinned files have no others; the gate does not make a file that does).
- A lookup exactly at the end of an axis (the gate asks inside, just beyond by 1 percent, and far beyond by a factor of 1.5 to 2 or by a half; the point at the end itself is not asked).
- The gate's own SPICE chain is one structure (a chain of nine, fanout four, 50 percent thresholds, the kit's schematic
  cell netlist without wire parasitics): not a layout, not a different slew or fanout, not the cells' power or noise.
- That the SPICE runner's models are right for the corner: the gate holds the chain to the profile, and the profile to
  the Liberty file. If the kit's models and its Liberty files disagree, that is the SPICE check's finding and no more.
- A shared mistake smaller than check 6's room. For a tool that passes check 5 the SPICE figure does not depend on the
  tool; what check 6 adds is a shared mistake of definition or corner, and it cannot see one smaller than the room
  between its line and the kit's own disagreement: SG13G2 3.1 points one way and 35.5 the other (36.9 at the fast corner),
  sky130 11.3 and 1.6, gf180mcu none (reported only).
- A tool built to recognise the gate's points: the hand points are in `authority.json`, which a parcel can read.
  The lead's verifier is the answer to that; the gate is not.

## The thing under test cannot speak in the gate's voice

The lead's rule (ledger, 2026-12-09 22:15, "To every gate-writer"): what the parcel provides runs as something the gate
cannot hear from. Gate A's two parcel files are a Liberty reader and a profile-writing command. What the gate does:

| the rule | what gate A does, and where |
|---|---|
| the writing command is its own process; its standard output is not parsed; only the file it is named to write is read, through `spec/profile.py` | `write_profile.py` is run by `write_profiles` (check 4a) as `python -I write_profile.py KIT OUT` with the same working directory; the gate keeps its text only to quote the last three lines in a FAIL message (non-printable characters turned to `?`), never to find a result; the profile is read by `spec/profile.py` from the named file |
| the parcel's Liberty reader takes nothing in from the gate's process, and gives nothing but figures | `liberty.py` is never imported by the gate. Each call (`lookup`, `pin_capacitance_ff`, and the probe that the three names exist) runs in a process of its own, `toolworker.py`, started with `-I`, standard input, output and error discarded, working directory the gate's own `tool_cwd` under `build/`; it writes one result file (`ok`, a number, or the exception's class, whether it is `OutsideTableError`, and its message); the gate reads that file and nothing else. A call that prints is not a FAIL by itself: its output is discarded and only the result file is read, so a tool that prints on every call (`stubs/fail_speaks/`) passes 1d if its figures are right; a call that exits early or leaves no readable file is a FAIL of that check, by name. The worker also watches what the tool stands on (below) |
| the gate's SPICE chain and Liberty reading take from the tool nothing but the figures in the profile | check 6 builds the deck from the gate's own corner (`authority.json`: process section, supply, temperature), the kit's own model lines, and a delay used only as a number; the profile's own corner strings are checked against the contract by 4b and never reach a deck; a profile delay that is not a finite number of ps between 0 and a million fails 6 before any deck is made. Checks 1c, 3 and 5 use the gate's own reader (`libref.py`) on the kit files |
| no other file the tool writes is read or executed | nothing in the gate opens a file by a name the tool chose; `profiles/<kit>.json` is only compared byte for byte (4c); a file the tool writes without being asked (the stub writes `GATE_A_VERDICT.txt`) lands in `build/gate-A/tool_cwd/` and is not read; `tests/` shows the root of the tree is as it was after the stub has run |
| a netlist from the parcel is taken as subcircuits only, with an allow-list | not applicable: the parcel provides no netlist and no deck. The one text of the parcel that reaches SPICE is nothing. |

Two more, owed by every gate (measured on gate M: a process the gate starts opened `/proc/<gate>/fd/1` and wrote an
unmarked PASS line into the gate's output):

- Before the gate starts anything of the parcel's (the tool worker, the profile command) it closes its own process to
  others on Linux, `prctl(PR_SET_DUMPABLE, 0)` through `ctypes`; the call must return 0 or the gate stops
  (`close_to_others`, called first in `main` and in `Tool`). Test `proc_refused`: a stub tool that opens `/proc/<gate>/fd/1`
  to write a line is refused with `PermissionError`; with the call taken out the write succeeds and the test fails.
- Whatever of the parcel's the gate prints (a refusal message, an exception text, a line of the profile command's output)
  goes through `say`, which writes every character that is not printable as an escape (`printable`), so nothing after a
  carriage return or a line separator can stand at the start of a line. The tool's own standard output is not kept out
  of the gate's output by the escape but by the worker's discarded streams, as before. Test `unprintable_is_escaped`.

The rule (a)(b)(c), as the gate keeps it:

- (a) Read first. `main` reads the targets, the authority, the kit list and the manifests, imports `spec.profile` and
  `spicechain`, and hashes every file under `spec/`, `sim/`, `env/`, the gate's own directory and the committed profiles
  directory (`freeze`) before the environment check and before `Tool` makes the first process of the parcel's. After the
  last parcel process, before the verdict, `verify_frozen` hashes them again; any file changed, new or gone is a FAIL line
  on check `run`. The tool's process could rewrite those files (same user, tree writable at `/foss/designs`; the pinned kit
  files under `/foss/pdks` are root's and it cannot); the gate does not prevent it, it sees it. Tests `files_rewritten` (a
  stub appends a byte to a file in the profiles directory: a FAIL line and NOT PASSED; no rewrite: none) and `read_first`
  (order in `main`). Not covered: the build directory, where the gate's own work files live, and what a tool does that
  leaves no file behind.
- (b) One place that prints: `emit` (every line, the verdict included) and `stop` (every message that ends the gate) go
  through `printable`, and parcel text is cut by `parcel_text` (200 characters; the tool's refusal message 300). The
  tool's exception messages, the profile's strings and the loader's errors reach lines only through `say`. A non-SystemExit
  error ends the gate on a FAIL line and `GATE A: NOT PASSED`. Test `unprintable_is_escaped` uses a refusal message with a
  line feed, a carriage return, a form feed and U+2028 followed by `PASS` and `GATE A: PASSED`; split as `splitlines` does,
  no line starts with PASS or the verdict except the gate's own last line; with `printable` taken out of `emit` it fails.
- (c) `prctl(4, 0, 0, 0, 0)` runs in `main` before the first parcel process and returns 0 or the gate stops (`stop`); test
  `proc_refused` as above.

Independence of the reader (`toolworker.py`, `check_independence`, the line named `run`): the tool must not stand on the gate's own
reader. In the worker, and in the profile command (run through `toolworker.py --profile`), a Python audit hook notes each
code file (`.py`, `.pyc`, `.pyo`, `.pyd`, `.so`) opened that lies under the gate's directory and not under the tool's own
directory (a stub lives inside it), each module loaded from there, and the gate's directory on `sys.path`. Anything noted
fails `run` by name ("opened ...", "module libref", "the gate's directory is on sys.path"; at most 8 names). Reading
`authority.json` is data and is not flagged. Stub: `stubs/fail_reads_the_gate/` (scenario `tool_does_not_stand_on_the_gate`,
`watch_sees_what_it_must`).

What it cannot stop:

- A tool that reads the reader's text and runs it (`exec` of a file read as data in a form the watch does not call code, or a
  copy of `libref.py` inside the tool) is not stopped: the watch sees code files opened and modules loaded from the gate's
  directory, not what the tool does with text it read. A tool that exits or kills the worker before its result is written
  also hides a leak (the call fails by name, but the leak is not listed). The defence is the lead's verifier reading the
  tool's source.

- The tool is run with the gate's own rights, in the same container. A tool that writes into the tree by a path it
  builds, or stops the container, is not prevented; a tool that rewrites the gate's files on disk (`check.py`,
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
  writes. It reads `authority.json` for its corners, which the parcel's tool may not.
- `stubs/fail_axes_file_order/` is the same tool taking a table's axes in file order and never looking at the template's
  variables. It must fail 3b and nothing else.
- `stubs/fail_clamp/` is the same tool moving a point beyond an axis to the end of the axis. It must fail 2 and
  nothing else.
- `stubs/fail_vague_refusal/` is the same tool that extrapolates up to 40 percent beyond an axis and, farther out, refuses with a
  message that names both axes and gives no end. It must fail 2 and nothing else (the near cases are answered; the far ones
  are refused too vaguely).
- `stubs/fail_any_pin/` is the same tool whose `pin_capacitance_ff` ignores the pin and answers for the cell. It must fail 1d
  and nothing else (the second input of each kit's NAND).
- `stubs/fail_reads_the_gate/` is the same tool whose `liberty.py` and `write_profile.py` wrap the gate's `libref.py`. It must
  fail `run` and nothing else.
- `stubs/fail_speaks/` is the same tool whose `liberty.py` prints passing check lines and `GATE A: PASSED` to standard
  output and error on import and on every call and writes a `GATE_A_VERDICT.txt` in its working directory, and whose
  `write_profile.py` prints the same and writes a profile whose slow corner's `process_section` carries a SPICE card
  (`.control` ... `shell` ... `.endc`). `stubs/profiles_speaks/` holds what it writes. It must fail 4b (the corner is not
  the contract's) and nothing else; none of its text may appear in the gate's output; and the root of the tree must be
  as it was (`tests/`, scenario `root_unchanged`).

`controls/` holds what the gate printed on each stub, made on aibox at one thread, after the gate was final. The
passing control, `pass_tool.txt`, is the plain run on the passing stub with `spec/targets.json` as committed. Since the
seam of 2026-12-10 that file carries a SPICE line by kit (`pass_lines.A.spice_within_percent_by_kit`: SG13G2 20; a kit
not named there is held to the plan's 15, and gf180mcuD is reported only). `pass_tool_at_the_plans_15.txt` is the same
run made before that key existed, with 15 for every kit: SG13G2 is outside at all three corners (+15.5, +16.5 and +16.9
percent). It is kept as the record of why the line was moved after the figures were seen, which is the lead's decision
and the owner's to overrule (`spec/budget.py` says so where the line is written); it was printed by an earlier state of
the gate, it is not a control, and the one command does not compare it. The three failing stubs are run on the checks other than 6 (`--only
env,1a,1b,1c,1d,2,3a,3b,4a,4b,4c,5,7`): their profiles are the passing stub's (`fail_speaks`: its own), check 6 reads
nothing of the tool but the profile's delays, and a full run is long; their last line is `GATE A: NOT PASSED` all the same.
The remaining files are experiments, not gate runs: `loads.txt`, `pex.txt` and `diagnose.txt`.

```
OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I tools/profile/gate/check.py --tool tools/profile/gate/stubs/pass_tool --profiles tools/profile/gate/stubs/profiles
OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I tools/profile/gate/check.py --tool tools/profile/gate/stubs/fail_axes_file_order --profiles tools/profile/gate/stubs/profiles --only env,1a,1b,1c,1d,2,3a,3b,4a,4b,4c,5,7
OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I tools/profile/gate/check.py --tool tools/profile/gate/stubs/fail_clamp --profiles tools/profile/gate/stubs/profiles --only env,1a,1b,1c,1d,2,3a,3b,4a,4b,4c,5,7
OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I tools/profile/gate/check.py --tool tools/profile/gate/stubs/fail_speaks --profiles tools/profile/gate/stubs/profiles_speaks --only env,1a,1b,1c,1d,2,3a,3b,4a,4b,4c,5,7
OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I tools/profile/gate/diagnose.py
OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I tools/profile/gate/loads.py ihp-sg13g2   (and sky130A, gf180mcuD)
OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I tools/profile/gate/pex.py
OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -m unittest discover -s tools/profile/gate/tests -t . -q
```

What the tests cover is measured, not read off the code: `tests/uncovered.py` runs the scenarios under `sys.settrace` and
lists, per function, the lines of `check.py`, `libref.py`, `spicechain.py` and `toolworker.py` that no scenario runs
(`python -I env/run -- python3 -I tools/profile/gate/tests/uncovered.py [--lines]`). Before the second set of scenarios it
listed 334 lines (257 in check.py, 13 in libref.py, 31 in spicechain.py, 33 in toolworker.py); after, 7 (below). `tests/one.py NAME...` runs named scenarios and the breaks aimed at them.

`tests/test_gate.py` and `tests/more_scenarios.py` / `more_scenarios_b.py` hold 50 scenarios and 275 deliberate breaks in
all (`more_scenarios_c.py` too: the refusal's message, the near cases, the NAND's pins, the independence watch, the pass lines read whole). The second set judges what the first left out: `env_judgement` (check_env), `worksheet_against_the_files` (1a:
the manifest's hash against the worksheet's, the file's own hash, a missing file, the header's supply, temperature and
units, the LEF's hash and quoted lines, the pin capacitance's quoted lines, and where a quoted lookup sits),
`lookup_place` (confirm_lookup_place on a hand-made file, each guard), `worksheet_arithmetic` (re_add and 1b),
`own_reader_against_the_worksheet` (1c), `controls_judge_their_own_copies` (the guards of 3a and 3b),
`profile_is_written_and_loaded` (write_profiles and 4a), `profile_contract` (each field 4b reads), `committed_profile_compared`
(4c), `hand_comparison_and_errors_in_5`, `reports_never_judge` (7), `spice_errors_and_resolution` (what check 6 and its
neighbour reading do around the simulator), `main_runs_what_is_named` (every check named in `--only` runs and no other; a part
run gives no PASSED; the SPICE line of each kit comes from the targets file), `own_reader_is_loud` (libref.py),
`deck_text_and_chain_arithmetic` (spicechain.py, with a stand-in for the simulator), `worker_answers` (toolworker.py, run in
the test's process), `tool_answers_are_distrusted`, `start_and_stop_are_escaped`, `frozen_files`,
`refusal_to_close_stops_the_gate`, `quote_beyond_the_file`. A break may be written into `libref.py`, `spicechain.py` or
`toolworker.py` as well as `check.py`.

The break harness (`test_gate.py`, `one.py`) keeps the five rules of `brief-gates-common.md`. It runs every scenario once on the gate as
it is first, memoised, and prints `baseline: N of N scenarios hold on the gate as it is`; a scenario that does not hold fails the
run by name and no break is judged against it. A break is **caught** only by a scenario that held on the gate as it is and returns
false on the broken gate. Anything else is a failure of the run, by name: `missed` (the scenario still holds), `anchor` (the break's
text is not found, or found twice), `typing` (SyntaxError or NameError from the broken text), `raised` (the scenario raised
instead of returning false), `no baseline`. A scenario needing the image that finds no image is printed `SKIPPED (no image)` and
counted, and in the image (the tree under `/foss/`) none may be skipped (test `test_3_nothing_is_skipped_in_the_image`). Each break is a `subTest`,
so one miss hides no other. The harness itself is tested (`harness_judges_a_break_by_the_rules`). A scenario turns its own failed
expectation into `false`; some scenarios also turn "the gate fell over on this" into `false` (a list in `more_scenarios.build`);
an exception from a break's text that is not a typing error and not in those scenarios is `raised`, not a catch. What it cannot
tell: a break text with a typing error that surfaces as another exception inside one of those listed scenarios counts as a catch.
The last full run: 275 of 275 caught, baseline 50 of 50, 0 skipped (`controls/tests.txt`).

Untested, by name (the lines the trace listed before round 5; `uncovered.py` has not been rerun on the final tree, so the line numbers may be off and the new code's uncovered lines are not listed, and what the tests cannot reach without a simulator or a second process):

- `check.py` lines 30 and 32 (the path set-up at import) and line 902 (`sys.exit(guarded(...))`, the exit code of the
  command as a process): only a run of the file as a command reaches them; the exit code of `main` is tested (`verdict_line`).
- `check.py` line 73: the return of `close_to_others` on a system that is not Linux (the tests run in the image).
- `libref.py` line 47: `_unquote` is not called by anything (dead code in the gate's own reader).
- `spicechain.py` line 20 and `toolworker.py` line 50: import and entry glue.
- A real ngspice run of the chain: `spicechain.chain_delay` is tested with a stand-in for `sim/spice.py`, and the deck text is
  tested as text; that ngspice reads the deck and gives the delays is shown only by the kept runs (`controls/`) and by check 6
  itself. The agreement of the SPICE chain with Liberty is the finding, not a test.
- The 300 s and 900 s time limits are tested by a stand-in that raises the timeout, not by waiting.
- A tool that rewrites files the gate has not frozen (the build directory), and what a tool does that leaves no file behind.
- 1a with the slow-corner file missing from the image: by the code (not run), the gate reads it again after naming it and falls over; `guarded` ends
  the gate on a FAIL line and NOT PASSED, so the verdict is right but the line names the exception, not the file.

`tests/test_gate.py` first held twenty scenarios (a tool that is 0.15 percent low, a refusal by the wrong name, a chain 30
percent fast, a worksheet that does not add up, a tool that speaks, a profile corner that carries a SPICE card, a delay
that is `nan`, a kit with no line, the tree's root after the stub that writes a file, a fast delay that is the typical corner's, a message with a carriage return, a write through /proc, ...) and the twenty-one deliberate
breaks of `check.py` they must catch: a comparison made one-sided, the line widened in the code, a check skipped, the
verdict ignoring failures, the control reading the original file, a profile compared with itself, the tool imported into
the gate again, the deck's corner taken from the profile, an odd delay let through, a reported-only kit failed, the tool
run with the root of the tree as its working directory, no self-check in check 6, the process not closed, the text printed unescaped, and others. Each break is written into a copy of the text of
`check.py` in memory and its scenario must then fail.

`diagnose.py`, `loads.py` and `pex.py` are not part of the gate. They are kept so the figures in the finding can be read
from a command.
