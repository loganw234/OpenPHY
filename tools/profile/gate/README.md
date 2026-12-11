# The gate of parcel A

This directory is the lead's. Parcel A builds what must pass it, may add its own tests under `tools/profile/`, and may
not change anything here. A change to this directory is a seam commit: it goes past a verifier and changes the hash
in `gates/parcels.json`.

Run it from the root of the repository (it needs the pinned image: the kit files and ngspice):

```
python -I env/run -- python3 -I -B tools/profile/gate/check.py
python -I env/run -- python3 -I -B tools/profile/gate/check.py --tool DIR --profiles DIR --only 1d,2
```

Time: the decks carry `set num_threads=1` in the gate's own `.control` (the harness's line, never a parcel's, and
without `run`: under `ngspice -b` a `run` there makes every analysis and measurement happen twice); ngspice in the image
otherwise takes about seven cores a process. Everything runs on aibox with `OPENPHY_ENV_HOST=aibox` in front of
`env/run` (see the commands below); the time of a whole run is in the kept run's last lines. Its last line is
`GATE A: PASSED` (exit 0) or `GATE A: NOT PASSED` (exit 1); a `--only` run ends `GATE A: part run (...), no verdict given`
when nothing failed, and exits 1. `--tool` and `--profiles` point the gate at a stub; there is no option that changes a
pass line. The pass lines are in `spec/targets.json` under `pass_lines.A`, covered by the pass-line hash. **The gate's own
lines** are in `authority.json` under `grid_points`, covered by the gate's hash (not by the pass-line hash), each with its
reason and who decided it, and `check.py` refuses a file without them (a FAIL line on check `run`, NOT PASSED, before anything
runs): `at_least_counted` (4: the entries a corner needs counted), `tune_within_percent` (1.0: how close the driven input's
transition must come to the entry's slew), `self_check_margin` (1.0: the neighbouring table must differ by more than this
times the line), `rounds` (6: decks after the first sweep) and `sweep` (the multiples of the first guess of the driver's load
tried first, from 0). Each decides check 6's grid-point verdict; the scenarios `grid_points_are_held`,
`grid_neighbour_self_check`, `grid_entries_and_tuning` and `grid_rules_from_authority` change each and see the verdict move.
Nothing else in `authority.json` decides a line. That includes which kit has no SPICE line: `pass_lines.A.spice_report_only`
(a list of kits) names the kits whose SPICE chain is reported with no line, and a kit is reported with no line only if it is
named there. Which comparison a kit's SPICE is held to is `pass_lines.A.spice_against_by_kit`: `grid_points` (the table's
own grid points, check 6 below) or `chain` (the chain against `gate_delay_ps`); a kit not named there is held to the chain, as
the plan says, and a kit of `spice_report_only` to neither. The gate reads `pass_lines.A` whole before anything else runs
(nothing of the parcel's is started, no file of the kits is read): only the keys it knows; `lookup_within_percent`,
`spice_within_percent` and `chain_within_percent` numbers above 0; each kit named under `spice_against_by_kit` or
`spice_report_only` a kit of `env/kits.json`, in at most one of the two, and each value of `spice_against_by_kit` one it knows
(`chain`, `grid_points`); each key with its reason under `rests_on`; and the kits of `spice_report_only` are exactly the kits
that `authority.json` (`spice_report_only`) keeps a reason for. A targets file that still carries `spice_within_percent_by_kit`
(the by-kit line of 20, withdrawn on 2026-12-10) is refused by name. A fault is a `FAIL` line naming it (check `run`) and
`GATE A: NOT PASSED`; `authority.json` keeps the reason and the figures for this README and decides nothing, so a kit named in one
and not in the other fails by name. Everything the gate compares the tool with is in `authority.json`, each figure with where it
comes from.

**What each of the gate's own lines takes** (round 8; `check.grid_rules`, refused before anything runs, a FAIL line on
check `run`; scenarios `grid_rules_from_authority`, one break per bound, and `grid_rules_at_their_edges` (round 9), each
bound taken at its value and refused at the next float past it, `math.nextafter`). These ranges were set in round 8, after
grid-point results had been seen; each value's own round, and whether results had been seen then, is in `authority.json`
(`set_in`), with what it takes and why (`takes`). **A range is what the gate takes as a value, not what passes**: a value
inside its range is one the gate will run with; whether the parcel's tool then passes is a separate question, and for most
of each range it has not been asked. What is known of it, for today's kept run, is in "The part of each range with which
the kept run still passes" below.

| value | taken | refused |
|---|---|---|
| `at_least_counted` | a whole number (`int`, not `bool`) from 4 to 8 | 3 or fewer, 9 or more, a float, `true`, NaN, inf, 10**400 |
| `tune_within_percent` | a finite number from 0.1 to 3.0 | under 0.1 (1e-12 included), over 3.0 (1e9 included; at 3.3 an entry the driver does not reach is counted), NaN, inf, -inf, `true`, 10**400 |
| `self_check_margin` | a finite number from 1.0 to 3.0 | under 1.0 (0 and 0.99 included), over 3.0, NaN, inf, -inf, `true`, 10**400 |
| `rounds` | a whole number (`int`, not `bool`) from 2 to 20 | 0 and 1 (with 0 a correct kit FAILs at slow, WA7), 21 or more, 6.0, `true`, 10**400 |
| `sweep` | a list of 3 to 20 finite numbers, the first 0, strictly rising, the last at most 20 | a repeated multiple (`[0.0, 0.0]`), a first not 0 (the smallest float above 0 included), a last over 20, fewer than 3 or more than 20 (21 refused), NaN, inf, -inf, `true` or 10**400 in it, anything not a list (a tuple included) |

**The part of each range with which the kept run still passes** (round 9; `tests/room.py`, arithmetic on the SPICE figures
of `controls/pass_tool.txt`, no simulation; SG13G2, the one kit held at the grid points). Two of the five values act on
the kept figures alone and are given; three change which decks are run and cannot be judged without simulating again:

- `at_least_counted`: passes at 4 only, fails at 5 to 8 (the kept run counts 4 entries at slow, 7 at typical, 8 at fast;
  slow's four are all it can reach, "One driver" below)
- `self_check_margin`: passes from 1.00 to 1.61 (in steps of 0.01), fails from 1.62 to 3.0: the smallest neighbouring
  difference is -24.21 percent against a line of 15, so any margin under 1.6139 passes
- `tune_within_percent`, `rounds`, `sweep`: they decide which decks the tuning runs and where it stops, so a new value
  gives new SPICE figures; nothing of this is arithmetic on the kept run, and no figure is given. Only the kept run's own
  values (`authority.json`) are known to pass.

**An integer too large for a float** (round 9, WA8's finding 9). JSON holds an integer such as 10**400, which no float can
hold; `math.isfinite` raises `OverflowError` on it. `check.finite` takes it as not finite, so such a value in
`pass_lines.A` or in the five values above is refused by its key's name (scenarios `causes_are_named`,
`grid_rules_at_their_edges`) instead of stopping the gate. In a Liberty file a figure is text and is read with `float`, so
a figure of 400 digits reads as inf; the grid-point part names a table entry that is not a finite figure above 0 (a delay:
not 0) before any deck is made (`gridpoint.measure`, scenario `settle_cases`), so a 0 there is named, not met as a division
by zero. So round 7's and 8's statement that a NaN or inf is refused (WA7's W5) now also holds for 10**400; before round 9
it did not (the gate stopped on `OverflowError` with no key named).

**A figure that is not a number fails** (round 8). Every comparison of a figure with a line or bound in `check.py` and
`gridpoint.py` is written so that NaN, inf and -inf cannot pass it: `within(d, bound)` (`abs(d) <= bound`, both finite)
where a figure must be inside, `apart(d, bound)` (`abs(d) > bound`, both finite) where it must be outside (3b's mirror, the
self-check), and the verdict is PASS only when the one that must hold holds. Before round 8, 3a and 3b asked `abs(d) > line`
for a FAIL, so a NaN passed them (WA7). Scenario `a_figure_that_is_not_a_number_fails` gives a tool that answers NaN for
every path that is not under the kits' root (the gate's own copies): 3a and 3b FAIL; each old comparison put back is a
break it catches. The range checks of `pass_lines.A` and of the five values above refuse NaN and inf by name; a SPICE run
that gives a NaN slew or delay leaves that entry NOT COUNTED ("SPICE gave no finite figure"), never counted; a NaN in the
delay alone or in the slew alone does the same (round 9, `settle_cases`). When the deck with no load added gives no figure
and every deck with load is slower than the entry, the entry is NOT COUNTED with that cause named ("the deck with no load
added gave no finite figure ..."); before round 9 that case ended the corner on "list index out of range" (WA8's finding
8). A targets file with no `pass_lines.A` is a FAIL line naming it, not a `KeyError`; a timing file of a kit that is not in
the image is a FAIL line naming the kit, corner and path before any check runs, and 1a, run on its own, names it too
(`causes_are_named`). A case of check 2 whose point is not a pair of finite numbers is a fault of the authority's cases,
named (`check_2_case_edges`), not taken as "far beyond".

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
2. `write_profile.py`, run with the arguments `KIT OUT.json` as `__main__` (the gate starts `python3 -I -B
   tools/profile/gate/toolworker.py --profile TOOL_DIR KIT OUT.json STANDS_ON.json`, which runs the file through `runpy` with
   `sys.argv` set to `[write_profile.py, KIT, OUT.json]`, so it runs as `python3 -I -B tools/profile/write_profile.py KIT OUT.json`
   would, under the worker's watch; OUT is an absolute path; the working directory is the gate's, under `build/`, and is not the repository root: find files by the path of your own file, never by the working directory), with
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
- `gate_delay_ps` has `slow`, `typical` and `fast`, each one `value` (not a range) in `ps`, whose `corner` is its own name;
- `chain_delay_ps` (since round 6) the same: `slow`, `typical` and `fast`, each one `value` in `ps` whose `corner` is its own
  name: the reference inverter's delay in the chain defined below, at that corner. `spec/profile.py` makes it optional for
  the loader (slow at least typical, typical at least fast, each above zero) and the contract requires it for every kit;
  check 6 holds it to the gate's own chain within `pass_lines.A.chain_within_percent` (1.0) at each corner, on every kit,
  gf180mcuD included. On gf180mcuD the figure is the chain on the kit's schematic cell, 40 to 42 percent under the Liberty
  figure (the cell's SPICE has no parasitics; below): that is what a generator sizing from SPICE gets on that kit, and the
  line holds the profile to it, not to Liberty.

**The profile's delay, defined.** `gate_delay_ps` of corner c is, for the reference inverter in corner c's own file:
the mean of `cell_rise(s_f, L)` and `cell_fall(s_r, L)`, where `L` is four times the capacitance of the inverter's
input pin in that file, and `(s_r, s_f)` solve `s_r = rise_transition(s_f, L)` and `s_f = fall_transition(s_r, L)`: the
steady slews of a chain of the cell, each stage loaded by four inputs. A rising output follows a falling input, so a
rising output is driven by the falling slew `s_f`. It is in ps, at 50 percent thresholds (the files' own: `input` and
`output_threshold_pct` are 50 in every file used). The iteration converges in a dozen steps from any start; the gate
holds the result to 0.1 percent. This is T6's FO4 convention; its figures (97, 138 and 437 ps at the slow corners) are
printed beside the tool's (check 7).

**The chain, defined** (`chain_delay_ps`, and check 6's chain; the code is `sim/chain.py`, `chain_delay(kit, corner,
scale_ps, name, "twolevel")`, moved there from this directory's `spicechain.py` in round 6 so that a tool can call it):

- netlist: `Vdd vdd 0 {vdd}`, `Vss vss 0 0`, and 117 instances of the kit's reference inverter as `sim/kits.py` writes it
  (the kit's own cell subcircuit, schematic, no wire): nine drivers `Xd0` to `Xd8`, driver i from node `n`i to node
  `n`(i+1); each node `n`(i+1) is also the input of three copies `Xl`i`_`j (j = 0, 1, 2), and each copy's output `x`i`_`j
  is the input of three more copies `Xm`i`_`j`_`q whose outputs drive nothing. Each stage is a fan-out of four whose loads
  are themselves loaded (the "twolevel" variant; the others in `VARIANTS` are kept for `loads.py` and are not held);
- the corner: the gate's own process section, supply and temperature (`authority.json`, the table above), through
  `sim/spice.py`, the one runner, with the kit's models for that section;
- stimulus: `Vin n0 0 pwl(0 0 4T 0 5T {vdd})`, one rising edge of full-swing time T, where T (`scale_ps`) is the
  profile's `gate_delay_ps` at that corner for check 6's comparison (it only scales the edge and the time step);
- time step and stop: `.tran T/40 31T` (each printed with four digits, `%.4gp`); the control block is
  `.control` / `set num_threads=1` / `.endc` (no `run`); no other option;
- measurement: for each stage k = 1..8 (driver `Xd`k), the time from v(`n`k) crossing vdd/2 to v(`n`(k+1)) crossing vdd/2
  (`.meas tran t`k, the first fall then the first rise for odd k, the other way for even k); the chain's figure is the mean
  of stage 5 (a falling input, a rising output) and stage 6 (a falling output), in ps; how far stages 3, 4 and 7 are from
  them is printed as the settledness;
- thresholds: 50 percent of the supply, input and output, which is what every pinned file states.

**Said plainly:** a tool that writes `chain_delay_ps` by calling `sim/chain.py` is compared with the same code. The
`chain_within_percent` line then shows only that the tool ran it at the right corner and wrote the figure down faithfully
(check 6's failing control gives the typical corner's figure at slow and fails); it says nothing about whether the chain is
right. That rests on two other things: the grid-point comparison of check 6 (the kit's SPICE against its table where the
table states values, below), and a verifier's separate deck of the same chain, which shares no code with this one and gave
111.64 ps at SG13G2's slow corner against the gate's 111.63 (and 71.507 against 71.502 at typical).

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
| 4b | The profile meets the contract above, `chain_delay_ps` at the three corners included. | exact; the input capacitance to 0.1 percent |
| 4c | `profiles/<kit>.json` is byte for byte what the command writes now. | exact |
| 5 | `gate_delay_ps` at each corner against the contract's definition: at the slow corner against both the hand worksheet and the gate's reader; at typical and fast against the gate's reader. | 0.1 percent |
| 6 | Three parts. **The chain** (defined above, `sim/chain.py`) at each of the three corners (the gate's own process section, supply and temperature from `authority.json`; the profile gives the chain only its delay, as a number of ps, which scales the edge), through `sim/spice.py`, against the profile's `gate_delay_ps`, held for a kit held to the chain and printed as a report, with its cause, for the others; stages 5 and 6 are read, and how far stages 3, 4 and 7 differ from them is reported; each arc is also printed against its own Liberty figure at the fixed point (a report, every kit). A self-check per kit held to the chain: the smallest effect of a delay taken at the neighbouring corner (four pairs, the gate's reader's delays); a line that is not under it is a NO PASS. **The profile's `chain_delay_ps`** against that chain at each corner, every kit. **The grid points** (`gridpoint.py`), every kit, every corner: the table cell (two slew entries by two load entries) of `cell_rise` around `(s_f, L)` and of `cell_fall` around `(s_r, L)`, the fixed point of check 5: 8 entries a corner. Each entry is simulated alone: a ramp drives another reference inverter whose output, the cell's input, carries an ideal capacitor tuned until the transition there (between the file's own slew thresholds, divided by its slew derate, `libref.thresholds`) is the entry's slew within `tune_within_percent` (1.0, `authority.json`); the cell drives an ideal capacitor of the entry's load; the delay is taken between the file's own input and output thresholds and compared with the entry. An entry whose slew is faster than the driver makes with nothing added is named, not counted. Printed for every kit: each figure, the worst, how close the tuning came. Held for a kit held at the grid points: every counted entry within the line, at least `at_least_counted` counted at each corner (4, `authority.json` `grid_points`; fewer is a FAIL), and a self-check: at the entries, the neighbouring corner's same table (four pairs) must differ by more than `self_check_margin` (1.0) times the line, or NO PASS. **Read this row plainly:** for a tool that passes check 5 the chain and the grid figures do not depend on the tool; they are the kit's own SPICE against the kit's own Liberty. What they add differs by kit. **SG13G2** (held at the grid points): a shared mistake of corner only (the gate's file, model section, supply or temperature for a corner not being each other's); `gate_delay_ps` never enters check 6 there, so a mistake of definition shared by the tool and the gate's reader is not seen by check 6 at all ("What check 6 cannot see"). **sky130** (held on the chain): a shared mistake of definition or of corner, since the chain is held against `gate_delay_ps`. **gf180mcuD**: nothing; both parts are reports. `chain_delay_ps` on every kit: only that the profile's figure is the gate's chain. Neither can see a mistake smaller than the room between the line and the kit's own disagreement (below). | which comparison: `pass_lines.A.spice_against_by_kit` (SG13G2 `grid_points`; a kit not named, sky130, the chain; gf180mcu neither, `spice_report_only`); the line for either: `spice_within_percent`, the plan's 15. `chain_delay_ps`: `chain_within_percent`, 1.0, the lead's assumption |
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
- It does not bring the SG13G2 chain inside 15 percent: +14 to +17 remain. The isolated-stage and input-capacitance
  figures (`diagnose.txt`: stage within 1.6 and 3.9 percent, input capacitance 1.01 of Liberty's) do not explain that; how
  the table is read between its entries does (below, "Why SG13G2's chain is 15 to 17 percent over").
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
line (`pass_lines.A.spice_report_only` in `spec/targets.json`; `authority.json` keeps the reason for this README).

**Why SG13G2's chain is 15 to 17 percent over** (known since 2026-12-10; each figure is marked with whose measurement it
is: SL, the lead's investigator; VSL, its verifier, with decks that share no code with SL's, whose measurements stand where
the two differ; GA6, this round's gate, in `controls/pass_tool.txt`):

- The kit's tables are right **at their grid points** for an input edge made by a real driver: SPICE within -3.2 to +3.2
  percent of the table there with the reference inverter as the driver (SL, three corners), within -4.2 to +5.3 percent with an
  edge shaped like the kit's buffer's (VSL, two corners), and with a linear ramp not (down to -12 percent; SL and VSL). The
  gate's own grid-point part gives -3.2 to +4.8 percent over the 19 of 24 entries it reaches (GA6: slow -1.3 to +1.0, typical
  -3.2 to +4.8, fast -2.1 to +2.3; the 5 not reached are entries at the 18.6 ps slew, faster than the reference inverter
  makes as a driver with nothing added).
- The fan-out-of-four load (about 11 fF) lies in the table's first load interval (1 to 23.4 fF), where the delay curves;
  reading the table by straight lines there gives a delay 10 to 12.5 percent short of SPICE (SL and VSL).
- A real chain is about 5 points slower again: its edges have long tails (about +9 points) and its real loads take about 4
  back (VSL measured both; SL's "real loads" column was a remainder, not a measurement).
- So the gap is how the table is read between its entries, not the SPICE setup. The chain against `gate_delay_ps` is still
  printed, as a report beside this cause (GA6: +15.5, +16.5, +16.9 percent at slow, typical, fast, ratios 1.155, 1.165, 1.169).
- Only believed, not measured: that the long tails come from the real loads (VSL measured the two effects, not the
  mechanism), and anything at the fast corner beyond SL's runs (VSL's two corners are not the fast one; the gate's
  grid-point figures at fast are GA6's alone).

**What check 6 holds** (the lead's decisions of 2026-12-10, in `spec/targets.json`; the choice of comparison for SG13G2 was
made after results were seen, post-hoc, and is the owner's to overrule; its line is the plan's 15 and was not moved):

- SG13G2 at the table's grid points (`spice_against_by_kit`: `grid_points`), line 15 (`spice_within_percent`): GA6's worst
  counted entry is +4.8 percent (typical, `cell_rise` at 18.6 ps, 1 fF); at least four entries are counted at each corner (4,
  7 and 8). Its chain against `gate_delay_ps` is a report. The by-kit line of 20 is withdrawn.
- sky130 on the chain (not named in `spice_against_by_kit`), line 15: +3.7, -8.8, -13.4 percent at slow, typical, fast; the
  smallest effect of a delay taken at the neighbouring corner is 34.7 percent, so 15 tells the corners apart. Its grid-point
  figures are a report: they are far outside 15 (GA6: from -33.5 to +29.7 percent; the falling output is fast and the rising
  one slow at every corner); the chain, the mean of a rising and a falling stage, may hide that by cancelling (believed,
  not measured). That is a finding about sky130's tables or its SPICE view and is not explained here.
- gf180mcu: neither (`spice_report_only`); its chain is -42.4, -41.6, -40.2 percent, its grid points from -17.2 to -1.0
  percent (GA6), both reports.
- Every kit: the profile's `chain_delay_ps` against the gate's chain, line 1.0 (`chain_within_percent`).

What the grid-point part reads is the kit's SPICE and the kit's table: nothing of the tool. What it holds is that the gate's
corners, files and models are each other's: a corner that is given the wrong file (control ii, the typical file handed over
as SG13G2's slow) fails there by far (GA6: +36.2 to +39.4 percent at the 4 entries counted, `controls/fail_typical_as_slow.txt`) and its self-check says NO PASS. The self-check:
at all 8 entries of each corner (counted or not), the neighbouring corner's same table differs from the entry by at least
24.2 percent on SG13G2 (GA6), so a line of 15 can tell a corner's table from its neighbour's there.

Room, in points, each kit's own disagreement against its line: SG13G2 at the grid points (line 15): 10.2 above (its worst
+4.8) and 11.8 below (its worst -3.2), which is the tightest corner (typical); per corner below ("What check 6 cannot see"). sky130 on the chain (line 15):
11.3 if the delay is too low (the chain's ratio goes above its own +3.7), 1.6 if too high (its own -13.4 is close to the
line, so a delay too high by a few percent fails there). gf180mcu: no line, no room to give. `chain_delay_ps`: 1.0, against
the same code (see "Said plainly", above). Check 5 holds the tool to the reader and the reader to the definition; none of
this does.

## What check 6 cannot see (round 7, on the verifier WA6's findings, and round 8, on WA7's; each figure's owner is named)

- **How far a corner's tables could be wrong and still pass, per corner, the gate as a whole** (round 8; `tests/room.py`,
  below). One corner's two delay tables scaled by f, the other corners as pinned, judged by the grid part (line 15, at
  least 4 counted) **and** the self-check (every pair touching the corner must still differ by more than the margin times
  the line): slow passes for f from 0.8782 to 1.1615, typical 0.9114 to 1.1384, fast 0.8893 to 1.1215. At slow and typical
  the grid part sets both ends; at fast the self-check cuts the top, from 1.1519 (grid alone) to 1.1215, because fast's
  table scaled up comes within 15 percent of typical's. The 10.2 and 11.8 points of "Room" are the tightest corner, typical.
  (Round 7 gave the grid part alone, 0.878 to 1.161, 0.911 to 1.138, 0.889 to 1.152, and did not say the self-check cuts
  fast; WA7 put the cut at about 1.12.)
- **Rise and fall exchanged** (one corner's `cell_rise` and `cell_fall` swapped, the other corners as pinned; `room.py`):
  slow passes (worst +7.14, self-check smallest -21.48), typical FAILS (worst +19.94), fast passes (worst +13.15,
  self-check smallest -20.40). So a tool or file that exchanges the two arcs is caught by check 6 only at typical; at slow
  and fast it passes. (Round 7 said slow passes and typical fails and did not give fast; WA7 gave +13.15 at fast.)
- **How those figures are made.** `tests/room.py` (`python -I env/run -- python3 -I -B tools/profile/gate/tests/room.py`,
  in the image, a few seconds, no simulation) reads the pinned SG13G2 Liberty files, the SPICE delays and slews of each
  grid entry from `controls/pass_tool.txt`, the line from `spec/targets.json` and the margin and count from
  `authority.json`, changes the tables in memory and judges again. Every figure it prints is **arithmetic on kept figures**:
  the SPICE side is the kept run's and is taken as unchanged when the table moves. That is believed, not measured: a
  grid entry's deck is set by the table's slew and load axes and the transition tables (the tuning), and the delay table's
  value enters it only through the deck's time step and stop time; which entries are reached is the kept run's. **No figure in this section is a new
  simulation.** The kept run it reads is round 7's `pass_tool.txt` (GA7), unchanged this round.
- **One driver, and so one column at slow.** Only the kit's reference inverter drives the grid points. At the slow corner it
  makes no edge faster than about 20.7 ps at the driven input with nothing added (GA6: 20.72 to 28.01 ps against the 18.6 ps
  entries, +11.4 to +50.6 percent), so the four 18.6 ps entries are never reached and the slow corner is held on the 96.6
  ps column alone, half of each table's cell. What was shown is that this one driver cannot reach them, not that no driver
  can (round 6's text said "faster than the driver makes"; a faster driver was not tried).
- **How far slow's unreached column can be wrong** (round 8, `room.py`, arithmetic on the kept run). The 18.6 ps column of
  slow's two delay tables, every load, scaled by g (the rest as pinned): the gate passes for g from 0.001 to 0.543 and from
  0.861 to 100 (the whole range scanned, 2001 log-spaced points); it fails only between 0.543 and 0.861. The grid part
  fails at none of the 79 failing points (the column holds no counted entry): **the self-check alone holds that column**,
  and only where the scaled column comes within the margin times the line of the neighbouring corner's table there. A column 100 times too large, or a thousandth of
  what it should be, passes gate A.
- **What check 2 asks, and of which table** (8a). Check 2's eight cases a kit are asked of one arc: H1's, the reference
  inverter's `cell_rise` in the slow corner's file. A tool that clamps or extrapolates on another table, another cell or
  another corner's file is not asked there.
- **The transition tables are never held against SPICE** (8b). The grid-point part reads `rise_transition` and
  `fall_transition` only to make its first guess of the driver's load (`gridpoint.first_guess`); the guess is then tuned
  against SPICE's own slew, so a wrong transition table moves the starting point and nothing judged. 1d holds the tool's
  reading of one transition entry a kit against the hand (H-points); no SPICE figure stands against those tables.
- **A count short for want of convergence is the parcel's FAIL** (8d). If an entry does not settle in the rounds
  allowed, or SPICE gives no finite figure, it is NOT COUNTED (with that reason), and a held kit with fewer than
  `at_least_counted` counted at a corner FAILs check 6, and so the parcel's gate. The cause can be the gate's own tuning
  (its rounds, sweep, tolerance or deck), not the tool: the line names the entries and why, and the lead must read it so.
- **The gate's own choices that live in its code, not in `authority.json`** (each a line of the gate under its hash; none
  is read from a file, none is checked at run time; each was set by the gate's writer in round 6 or earlier):
  the grid-point deck's time step, the smaller of the entry's slew and its table delay over **50** (`gridpoint.deck`);
  its stop, the edge plus **20** times the entry's slew and delay; the driving ramp's start, **2** times its longest full
  edge; the first guess of the driver's load never under **0.1** times the cell's input capacitance (`gridpoint.first_guess`),
  found by **80** halvings between **0** and **1e4** fF;
  check 2's own cases: a near case within **0.02** of the end it passes (`NEAR_RATIO`), a far case **1.4** times the last
  entry or more, or **0.6** times the first or less (`case_faults`). (GA11, WA10's finding 14: the time a call of the tool
  and a profile command are given, **300** s and **900** s, are no longer in the code: `authority.json` `time_limits`,
  standing assumed, each taken from **1** to **3600** s by `check.time_limits`; scenario `time_limits_from_authority`.)
- **The other numbers in the code that decide a verdict** (round 9; found by a search of every number written in
  `check.py`, `gridpoint.py` and `libref.py`, the Python `ast` module's constants, 411 in all, each read; those that only
  cut a text, count, index or convert units are left out). Each is a tolerance of the gate's own arithmetic on its own
  authority, not a line for the tool, and none is read from a file:
  1a: a file header's supply and temperature equal the worksheet's to **1e-9** (V, C) (`check_1a`);
  1b: a hand lookup re-added from its quoted numbers equal to the worksheet's to **1e-6** of itself, its point to **1e-6**
  ps and fF (`re_add`); the hand gate delay the mean of H1 and H2 to **1e-6** of itself, the load four pin capacitances to
  **1e-9** pF, and H3 and H4 closing the fixed point to **2e-5** of the slew (`check_1b`);
  2: a refusal's figure the value or end to **1e-4** of itself (`refusal_misses`); a case's limit the quoted end to
  **1e-9** of itself (`case_faults`);
  3b: the control discriminates only if a reader in file order is more than **1.0** percent off at H7 (`check_3b`);
  4b: the profile's `core_v` the typical supply to **1e-9** V;
  6: a profile delay a finite number of ps above 0 and under **1e6** before any deck (`check_6`); and (GA10, WA9's finding
  14, missed by round 9's search) the profile's `chain_delay_ps` a finite number of ps above 0 and under **1e6**
  (`check_6_chain_delay`): outside it the corner FAILs by name, and any figure it lets through is held to the chain line,
  so it decides no verdict the line would not;
  the gate's reader (`libref.fixed_point_fo4`, used by 1c, 5 and 6): the fixed point starts at **0.1** ns for both slews
  and stops when both move less than **1e-12** ns in a turn, or after **200** turns (it does not say which).
  The time limits, **300** s a call and **900** s a profile command, are stated under "What it cannot stop". The search
  is `ga9_literals.py` of GA9's ledger entry (not kept in the tree).
- **The count of reached entries moves with the gate's choices.** With the typical model section at slow's supply and
  temperature 6 entries were counted instead of 4 (WA6); typical's `cell_fall` at 18.6 ps, 1 fF comes to +3.3 percent with
  nothing added, so a tolerance of 3.3 percent or more would count it (GA6's figure; the tolerance is
  `authority.json` `grid_points.tune_within_percent`, 1.0). At slow the four counted entries tune within 0.23 percent and
  the nearest fifth is 11.4 percent away, so slow's count is not near an edge (WA6, from the kept run).
- **On SG13G2 `gate_delay_ps` never enters check 6.** The grid-point part reads the table and the kit's SPICE, not the
  profile; the chain there is a report. So a mistake of definition of `gate_delay_ps` shared by the tool and the gate's
  reader, of any size, is not seen by check 6 on SG13G2: only the hand worksheet (1b, 1c) and check 5 at the slow corner
  stand against it.
- **The self-check reads all 8 entries**, counted or not (the code, `check_6_grid_resolving`; round 6's text said "the
  counted").
- **sky130: the chain holds the mean of two arcs.** Against the Liberty figure of each arc at the fixed point, sky130's
  rising stage is +13.9 percent at slow, +0.6 at typical and -3.6 at fast, and its falling stage -7.1, -20.4 and -27.9
  (GA7's own figures, from the gate's per-arc report lines in `controls/pass_tool.txt`, which print each arc against
  Liberty at every corner of every kit with no line; WA6 gave the same -20.4 and -27.9). The mean the line holds is
  +3.7, -8.8 and -13.4. Check 6 on sky130 is blind to anything that moves rise and fall in opposite directions while
  keeping their mean. (For the other kits the two arcs agree: SG13G2 +15.1 to +18.7, gf180mcu -39.9 to -42.9.)

## What the gate does not check

- **Any real tool, so far.** Every verdict the gate has given is of a stub of its own: the eleven kept runs under
  `controls/` that carry a tool header name `tools/profile/gate/stubs/...` (round 9, a Python search of their header
  lines), and `tools/profile/` holds no `liberty.py` or `write_profile.py` of the parcel's yet. What the gate does on the
  parcel's own tool is not known until it is run on it.
- **The chain's neighbour self-check needs all three corners.** `check_6_resolving` is skipped, with no line, when a kit
  has fewer than three chain figures (a corner whose chain gave none). A corner whose chain gives no figure is itself a FAIL
  line of check 6 (`check_6`, for any kit), so the verdict is NOT PASSED either way; but the self-check's figure is not printed for that kit.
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
- A shared mistake smaller than check 6's room. For a tool that passes check 5 the SPICE figures do not depend on the
  tool; what check 6 adds is a shared mistake of corner (and, on sky130, of definition), and it cannot see one smaller than
  the room between its line and the kit's own disagreement: SG13G2 at the grid points 10.2 points one way and 11.8 the
  other at the tightest corner (per corner, and what else it cannot see, in "What check 6 cannot see" above), sky130 on the
  chain 11.3 and 1.6, gf180mcu none (reported only).
- Whether the chain is right, through the `chain_delay_ps` line: a tool that calls `sim/chain.py` is compared with the
  same code (see "Said plainly"). The grid points and the verifier's separate deck stand behind the chain; the line does not.
- The grid points' driver: the edge at the cell's input is made by the kit's own reference inverter loaded by an ideal
  capacitor, tuned to the entry's slew within 1 percent between the file's thresholds; its shape beyond those two points is
  not the characterisation's (SL's inverter-driven edges gave -3.2 to +3.2 percent, VSL's buffer-shaped ones -4.2 to +5.3).
- A tool built to recognise the gate's points: the hand points are in `authority.json`, which a parcel can read.
  The lead's verifier is the answer to that; the gate is not.
- (GA10, WA9's L1) **The tool's lookups at any other point.** 1d judges `lookup` at the seven hand points of each kit only,
  1c the gate's own reader at the same seven, 2 the refusal at the authority's eight cases, 3a and 3b the controls on their
  copies at hand points only (3a at H1, H7, H2, H5 and H3); every other point of every table is asked by no check, so a tool wrong only away from those points passes.
- (GA10, WA9's L26) **Where a quoted capacitance sits is read by lines, not by the Liberty grammar.**
  `confirm_pin_place` asks that the quoted cell line names the cell as a word, that the pin line opens that pin, that the
  capacitance line follows, in that order, with no other cell or pin line between; it does not ask that the cell line is a
  `cell (...)` group's header rather than any line naming the cell, nor that the capacitance line lies before the pin's
  group closes (a `}` between is not looked for).
- (GA10, WA9's L20) **`env/` is held by no hash of the registry.** `env/inside.py` is run by the gate (the environment
  check, its first process), and `env/kits.json` and the manifests are read; like `sim/` and `spec/` (below, "What a
  parcel's process can reach") they are the lead's, held within the run by `freeze` and `verify_frozen` only.
- (GA10, WA9's L23) **Choices in `gridpoint.py` with no break that changes them**, found by reading (a Python search of the
  tests for each text, GA10): the bracket's split of decks into those under and those at or over the entry
  (`x[1] < target`), a pair's time step of a fiftieth of its slew or delay (`/ 50.0`, which `grid_entries_and_tuning`
  works out again in its own expectation, so a change to it would likely be seen, but no break shows it), the stop time
  of twenty of them (`20.0 * (...)`), and in `first_guess` the search's upper end (`1.0e4` fF), its 80 halvings and its
  floor of a tenth of the pin's capacitance (`0.1 * pin`). Each is the gate's own; none is a pass line. (The doubled
  load plus 1 fF when every deck is under the entry has a break, WA8's M6.)

## The thing under test cannot speak in the gate's voice

The lead's rule (ledger, 2026-12-09 22:15, "To every gate-writer"): what the parcel provides runs as something the gate
cannot hear from. Gate A's two parcel files are a Liberty reader and a profile-writing command. What the gate does:

| the rule | what gate A does, and where |
|---|---|
| the writing command is its own process; its standard output is not parsed; only the file it is named to write is read, through `spec/profile.py` | `write_profile.py` is run by `write_profiles` (check 4a) in a process of its own, `python3 -I -B toolworker.py --profile TOOL_DIR KIT OUT STANDS_ON`, which runs it through `runpy` as `__main__` with `sys.argv` `[write_profile.py, KIT, OUT]`, working directory the gate's `tool_cwd`; the gate keeps its text only to quote the last three lines in a FAIL message (non-printable characters turned to `?`), never to find a result; the profile is read by `spec/profile.py` from the named file |
| the parcel's Liberty reader takes nothing in from the gate's process, and gives nothing but figures | `liberty.py` is never imported by the gate. Each call (`lookup`, `pin_capacitance_ff`, and the probe that the three names exist) runs in a process of its own, `toolworker.py`, started with `-I -B` (as is every Python child the gate starts: the worker, the profile command's worker and `env/inside.py check`; scenario `every_python_child_is_isolated`), standard input, output and error discarded, working directory the gate's own `tool_cwd` under `build/`; it writes one result file (`ok`, a number, or the exception's class, whether it is `OutsideTableError`, and its message); the gate reads that file and nothing else. A call that prints is not a FAIL by itself: its output is discarded and only the result file is read, so a tool that prints on every call (`stubs/fail_speaks/`) passes 1d if its figures are right; a call that exits early or leaves no readable file is a FAIL of that check, by name, and of `run` (below, "What the independence check is"). The probe, which no check owns, the same (GA11, WA10's finding 5): a probe that leaves no whole record or refuses stops the gate on `FAIL run the gate stopped: ...`, then the worker's `FAIL run` line, then `GATE A: NOT PASSED`, with or without `--only` (scenario `a_stop_ends_on_the_verdict`). The worker also watches what the tool stands on (below) |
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
  `sim.chain` and `gridpoint`, and hashes every file under `spec/`, `sim/`, `env/`, the gate's own directory and the committed profiles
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
  error ends the gate on a FAIL line and `GATE A: NOT PASSED`. (GA11, WA10's finding 5) So does a `stop` after the header
  (the probe refused or unanswered, no `liberty.py`, `close_to_others` failing in `Tool`): `FAIL run the gate stopped: ...`,
  the run lines of the tool started (a worker that left no whole record is named there), `GATE A: NOT PASSED`; and a
  `KeyboardInterrupt` after the header (`FAIL run the gate stopped on KeyboardInterrupt`). A stop before the header (an
  unknown check, an option `argparse` refuses, `--help`, the process not closed in `main`, a fault in `authority.json`'s
  `time_limits` at import) ends as before, with its message on standard error and no header and no verdict. Not mended, and
  ending with no verdict line: a signal whose own action ends the process (SIGTERM, SIGKILL, SIGHUP from whatever started the
  gate, the one command's time limit), a fault of the gate's own standard output (a closed pipe: the verdict line cannot be
  printed), and a fault in the interpreter itself. Every place in `check.py` and the files it loads where the process can end
  was listed by a script (GA11's report, its table: one `raise SystemExit`, in `stop`; four calls of `stop`; the last line's
  `sys.exit`; none in `libref.py`, `gridpoint.py`, `sim/chain.py`, `sim/kits.py`, `sim/spice.py` or `spec/profile.py`). Test `unprintable_is_escaped` uses a refusal message with a
  line feed, a carriage return, a form feed and U+2028 followed by `PASS` and `GATE A: PASSED`; split as `splitlines` does,
  no line starts with PASS or the verdict except the gate's own last line; with `printable` taken out of `emit` it fails.
- (c) `prctl(4, 0, 0, 0, 0)` runs in `main` before the first parcel process and returns 0 or the gate stops (`stop`); test
  `proc_refused` as above.

### What a parcel's process can reach

The lead's rule for every gate: no gate runs code from a place the parcel's process can write, and nothing but the gate
decides what a reader of the run sees. A parcel's process runs as the run's user, and the tree's top is writable by that
user; a file written there by any parcel's process earlier in the same run of the one command is there before this gate
starts. How gate A meets it (round 9):

- **The path.** Before it imports anything but `os` and `sys` (which the interpreter has loaded itself), `check.py` sets
  `sys.path` by `path_of_the_gate`: Python's own directories first, as the interpreter gave them; every entry in the tree
  after them (the current directory, as `''` or `.`, is dropped); the gate's directory and then the tree's top last. A module
  of Python's library (`hashlib`, `multiprocessing`, `pickle`, ...) is therefore always found in Python's own directories,
  which the run's user cannot write, and never in a file planted in the tree. The gate is run `python3 -I` (no
  `PYTHONPATH`, no user site directory, no script directory on the path), so `sitecustomize` is not looked for in the tree.
- **What it loads from the tree**, by name, from the gate's directory or the tree's top: `libref` and `gridpoint` (the
  gate's own directory, whose every file the registry's gate hash holds) and `sim.chain`, `sim.kits`, `sim.spice` and
  `spec.profile`. `sim/` and `spec/` are the lead's directories (`gates/parcels.json`, `lead_directories`): **no hash of the
  registry holds their files**; they are held by the lead's own review of the seam, and within the run by `freeze` (read
  before the parcel's first process) and `verify_frozen` (after its last), which see a change during the gate's run but not
  one made before it started. A file the gate's own hash holds that a process changes and changes back within the run is
  the one command's stated limit, not the gate's.
- **When.** Every import of the gate's is done before the first process of the parcel's (`Tool`): the modules of Python's
  library at the top of `check.py` (`hashlib` among them: it was imported inside `sha256_of`, which runs in 1a, after the
  tool's first process; `sim/spice.py` imported it first in any case), and `sim.chain`, `sim.kits`, `sim.spice`,
  `gridpoint` and `spec.profile` in `main` before `freeze`; the two codecs that `printable` may need are looked up at import.
- **The environment check's own child.** On the seam `env/inside.py check` (the lead's) starts its child as
  `python3 -I -B -X pycache_prefix=/tmp/openphy-pycache-<random> -c "import sys, numpy; ..."`, so that child's path holds
  neither its working directory nor the tree. On GA9's branch, which was behind the seam, the child had no `-I`, and the
  scenario below showed it loading the planted `ctypes` and `pickle` from the tree's top (numpy imports them), because the
  gate started the check there. The gate still starts the check in an empty directory of its own (`tempfile.mkdtemp`), a
  second guard for whatever `env/inside.py` starts: the scenario below holds it by itself, by the working directory the
  gate gives the first process it starts, not by what that process's child loads.
- **Held by** scenario `nothing_the_parcel_writes_is_imported`: module files named `argparse`, `ctypes`, `hashlib`, `json`,
  `subprocess`, `tempfile`, `multiprocessing`, `pickle`, `sitecustomize`, `zzshadow`, `gridpoint`, `libref`, `shutil`,
  `random`, `selectors`, `gettext`, `copy` and `struct`, each of which would leave a mark and print a forged verdict, are
  planted at the tree's top, in `tools/profile/` and in `build/`; the gate's text under test is run in a process of its own
  with an audit hook, on the passing stub (checks env to 7, not 6); no planted file is loaded and no module is imported after
  the first process the gate starts (the environment check's, before the tool's); no process the gate starts loads one either;
  and the first process the gate starts is `env/inside.py`, given a working directory that is neither the tree's top nor under it.
  Breaks: the tree's top put back at the front of the path; an import put inside a function that runs late (check 1b); the
  environment check run in the tree's top again.
- **What it does not cover:** check 6 is not in that run (its imports are made in `main` all the same, before `freeze`);
  an import made by Python's library itself from its own directories after that point (none was seen in the scenario's run);
  the tool's own processes (`toolworker.py` and the profile command), which are the parcel's and run the parcel's code by
  design, though with the passing stub none of them loads a planted file (the scenario asks it of every process); and what
  is above the gate's process (how the one command starts it), which is the one command's to state. (GA9b's own limit,
  WA9's GA9b finding:) the scenario asks the working directory of the **first** process the gate starts (the environment
  check's) only; a later process of the gate's given a directory inside the tree is not caught by it (today the gate's
  later processes are the tool's workers, given `build/gate-A/tool_cwd` by `main`, which is inside the tree by design: they
  are the parcel's). (GA10, WA9's finding 15:) `freeze` and `verify_frozen` (`tree_hashes`) leave out every `__pycache__`, `build`
  and `.git` directory, so a compiled file a parcel's process writes into the gate's directory, or into `sim/`, `spec/` or
  `env/`, during the run is not a FAIL of `run`. What follows from it: within the run, nothing, since every module of the
  gate's is imported before the parcel's first process. On a later run: a gate started by the one command reads no such
  file, because the one command (`gates/run`) gives every Python it starts a compiled-file prefix of its own outside the
  tree (`-X pycache_prefix`), and the registry's hash of the gate's directory (`gate_hash`), which takes in every file,
  `__pycache__` included, differs while the file is there; **a gate started by its bare command**
  (`python3 -I tools/profile/gate/check.py`) **would read it** and run it in place of the source when its header
  carries the source's time and size, as Python's own check asks (`-B` stops Python writing compiled files, not reading
  them); and for `sim/`, `spec/` and `env/`, which no hash of the registry holds,
  nothing shows it.
- **The stream.** For its own process gate A does one thing: before anything of the parcel's is started it makes itself not
  dumpable, `prctl(PR_SET_DUMPABLE, 0)` (`close_to_others`, below), so that a process of the same user cannot open
  `/proc/<gate>/fd/1` and write into its output; and it prints only through `emit`, escaped.

### What the independence check is

Independence of the reader (`toolworker.py`, `check_independence`, the line named `run`): the tool must not stand on the
gate's own reader. **The check is a tripwire for an honest mistake, not a wall.** It is there to catch a tool that, by
convenience or by accident, imports or runs the gate's `libref.py` (or anything else of the gate's code) instead of reading
the Liberty file itself. It is not built to stop a tool written to get round it, and it cannot: the tool runs with the
gate's rights in the same container, and anything it does in C, or with text it read as data, the watch does not see. For
what the tripwire does not see, **the lead's verifier reads the tool's source**; that reading, not this check, is what
stands between the gate and a tool built to deceive it.

What it sees. In the worker, and in the profile command (run through `toolworker.py --profile`), a Python audit hook notes:

- each code file (`.py`, `.pyc`, `.pyo`, `.pyd`, `.so`) opened that lies under the gate's directory and not under the
  tool's own directory (a stub lives inside it), each module loaded from there, and the gate's directory on `sys.path`;
  (GA10) a code file is known by the name it is opened by or by the name a link resolves to, so `libref.py` opened through
  a link named `notes.txt` is seen;
- (rounds 9 and 10) the processes the tool starts through the interpreter: the audit events of `subprocess.Popen`
  (`subprocess.run`, `os.popen`, an executable other than `argv[0]`: the executable is written before the command),
  `os.system`, `os.exec*`, `os.posix_spawn` and `os.posix_spawnp`, `os.fork` (so `os.spawn*`, which on Linux is a fork
  and an exec, multiprocessing's fork start and a `ProcessPoolExecutor` on it), `os.forkpty` (`pty.spawn`) and
  `os.startfile`; and (GA10, WA9's finding 1) a call of `_posixsubprocess.fork_exec` made through that module, which raises
  no event: the worker wraps the function, and this is how multiprocessing's spawn and forkserver start methods (a
  `Process` or a `ProcessPoolExecutor` on either) and `multiprocessing.util.spawnv_passfds` start theirs. Each start is
  printed as a `report` line of check `run`, "the tool's lookup started a process: ..." (or the probe's, or the profile
  command's), the command, followed by the directory it was given when one was, cut to 120 characters, at most 8. A
  Liberty reader needs no child, so **any process started by a lookup or the probe fails `run`**; the profile command may start a process
  (a tool may run ngspice through `sim/spice.py`), but these fail `run`:
  - a Python process: this interpreter's own path or its real path in the command, or `python`, `python3`, `python3.12`
    and the like **as a word** (`PYTHON_WORD`, the whole rule, GA11): `python` and then any digits and dots; before it the
    start of the command, a blank (`\s`: a space, a tab, a line feed, ...), `/`, `'`, `"`, `;`, `&`, `|`, `(` or a
    backquote (so `&&`, `||` and `$(` too), with or without a space; after it the end of the command, a blank, `'`, `"`, `;`,
    `&`, `|`, `)`, a backquote, `<` or `>` (GA11, WA10's finding 7: `python3>/dev/null -c pass`, `python3<s.py`). Each member
    of each side has a case that it alone decides and a break that takes it out (`the_word_and_the_pieces`: the start, a
    space, a tab, a line feed, `/` (`/opt/x/bin/python3`, not this interpreter's path), each quote and each separator before
    the word; the end, a space, a tab, each quote, each separator, `)`, `<` and `>` after it). Not a word, so not failed
    (GA10, WA9's finding 7): after `=` or `-` (`echo --lang=python`, `--python-version`: an option's value names a language
    and starts nothing), or followed by `-`, `.` and a letter, or a letter (`python3-config`, `python-notes.txt`,
    `pythonic`), or a directory of that name (`/usr/lib/python3/...`), or after `>` or `<` (`echo x>python3` writes a file
    of that name). The whole command is judged, however long; it is cut only where it is kept for printing: the worker
    keeps 200 characters of it and 100 of its directory, and the gate prints at most 120 characters of each start, at most
    8 starts (GA11, WA10's finding 7: before, the command was cut to 2000 characters before it was judged);
  - (GA11, WA10's finding 7) a Python process by its `#!` line: a started file whose first line (at most its first 256
    bytes are read) is `#!` and a Python word or this interpreter's path by the rule above (`#!/usr/bin/env python3`). The
    files read: the program the command starts (its first piece, found on `PATH` when it holds no `/`, else taken against
    the directory the process works in) and, when that program is a shell (`sh`, `bash`, `dash`, `zsh` or `ksh`) given
    `-c`, the first piece after the `-c`. Chosen over stating it because the honest form is common (a helper script made
    executable and started by its path) and the reading is one small file per start;
  - (GA11, WA10's finding 8) a fork of this interpreter (`os.fork`, `os.forkpty`) made other than by `os.spawn*` or
    `pty.spawn`: multiprocessing's fork start method (a `Process` or a `ProcessPoolExecutor` on it) or the tool's own
    `os.fork`. Such a fork is a copy of the tool's own Python, and the watch does not follow it to what it runs next, so it
    fails `run` **whatever program the fork then runs, `true` included**, named "started a process by a fork of this
    interpreter (not through os.spawn* or pty.spawn), which fails whatever the fork then runs"; a tool that wants a program
    started should start it by `subprocess`, `os.posix_spawn` or `os.spawn*`. The fork of `os.spawn*` and of `pty.spawn`
    is judged by the program it is given, read from the standard library's own function that made the fork (`os._spawnvef`'s
    `file` and `args`, `pty.spawn`'s `argv`, known by their code objects as the worker took them at its start, before any
    of the tool's code ran, so a function the tool puts in `os._spawnvef`'s place, with the same locals, is not taken for
    it and its fork fails as any other): `os.spawnlp(os.P_WAIT, 'true', 'true')` and `pty.spawn(['true'])` start `true`,
    which is printed and not failed (`forks_are_judged_by_their_program`);
  - a process given the gate's directory, or one under it, to work in; or one with a piece of its command (the command
    split at blanks, `'`, `"`, `;`, `&`, `|`, `(`, `)`, a backquote, `<`, `>`, `=`, `:` and `$(`) that, taken against the
    directory the process works in, lies under the gate's directory, the worker's own file aside. (GA11, WA10's finding 9)
    A piece is also taken without its first two characters when it begins with a single `-` (a short option's glued value:
    `-I<gate>`, and `-Igate` from the gate's parent), and from its first `/` on when one stands after its start (an absolute
    path glued to text before it); a list of paths joined by `:` is split. What an honest command then fails: one that only
    names the gate's absolute path glued after other text (a message `see/foss/designs/tools/profile/gate`, a URL
    `http://host/foss/designs/tools/profile/gate/x`), and one with a short option whose glued value, read as a path from the
    process's directory, lies in the gate's directory. Each member of the split has a case that only it decides (a relative
    path from the gate's parent after the member, `x;gate/libref.py`) and a break that takes it out
    (`the_word_and_the_pieces`), but `$(`, which `(` splits anyway. Compared part by part after links and `..` are resolved (GA10, WA9's
    findings 5 and 7): `cat libref.py` given the gate's directory, `cat ../gate/libref.py`, a relative path from the
    worker's directory, a link to the gate and `--file=<gate>/libref.py` are seen; `<the gate's parent>/gatekeeper/notes.txt`
    is not the gate's.
- (GA10, GA11) **until the tool's code has ended, as Python 3.12 ends a program** (`last_of_the_tool`; WA10's findings 4
  and 13): first threading's own exit callbacks that the tool's code registered (`threading._register_atexit`, by which a
  `concurrent.futures` thread pool stops its workers: before GA11 the worker never ran them, and a tool with a
  module-level `ThreadPoolExecutor` held the worker until its time ran out), last first; then every thread the tool's code
  started that is not a daemon, waited for in full, again until none is left (a thread started by a thread included); then
  the exit functions it registered (`atexit.register` is the watch's while it watches), last first; so a start from any of
  them is seen. Step by step, beside Python's own end, in the table below. Then it writes its record, marked complete,
  and ends at once (`os._exit`), so nothing of the tool's runs after the record (an object freed at exit does not run).
- (GA10, WA9's finding 2) **a worker that leaves no whole record**: a tool that ends the worker itself (`os._exit`, a
  signal, `os.exec*` in the worker's own process), cuts the record short, leaves it empty, or has it removed before the gate
  reads it, gives no answer to that call (or no profile), and the gate prints `FAIL run a worker of the tool's left no
  whole record of what the tool did, so what it stood on is not known: ...`, with the call or the kit and the cause. A
  call or a profile command that runs out of time is named the same way. The record is not taken as nothing seen. (GA11,
  WA10's finding 5) The probe's worker the same, with or without `--only`: the gate stops on `FAIL run the gate stopped:
  ...`, prints this line with "a probe call: ..." and ends on `GATE A: NOT PASSED` (`a_stop_ends_on_the_verdict`: `os._exit`
  at import, a SIGKILL, the record cut short, for the probe and for a lookup). (GA11, WA10's R3) A whole record whose
  value is no number, or whose fields cannot otherwise be read, gives no answer to its call (the check fails by name),
  but is not kept as unwatched: `run` does not name it.
- (GA11, WA10's findings 10 and 11) **the record and the output as the worker left them**: the profile command's output
  goes to a file of the tool's working directory (`output_<kit>.txt`), not a pipe, so `write_profiles` waits for the
  worker's own end and not for every process that holds the output (a leftover `sleep 20` held the gate 20 s before), and
  it reads the record at once after that end; a leftover that rewrites the record two seconds after the worker has ended
  (WA10's case, which turned a FAIL into a PASS) is not read (`output_and_record_are_the_workers`). The output is read
  from that file right after the record; what a leftover writes into it before that is read with the command's own (only
  its last three lines are ever shown, escaped, in a FAIL line of 4a).

**The end of the tool's code, step by step** (GA11, WA10's findings 4 and 13; Python's side measured on the image's Python
3.12.3 with plain `python3 -I -B` on a small program for each row, GA11's run 1; the worker's side held by
`worker_ends_as_python_does`):

| Python 3.12 at its end (`Py_FinalizeEx`) | the worker (`last_of_the_tool`, then `finish`) |
|---|---|
| `threading._shutdown`: sets `threading._SHUTTING_DOWN`, so a `threading._register_atexit` after it raises RuntimeError | the same, while the callbacks run; the worker puts it back after (a test that runs the worker in its own process goes on) |
| threading's exit callbacks, last registered first (a module-level `ThreadPoolExecutor`: its workers stopped, the program ends in 0.04 s) | the same, for the callbacks the tool's code registered (the worker registers none of its own) |
| a threading callback that raises: printed on standard error, and the rest of `_shutdown` is not done (the other callbacks, the join of the threads); the threads still running are cut off at the end | the same: printed ("Exception ignored in threading._shutdown ..."), the rest not done, the threads cut off by `os._exit` |
| every thread that is not a daemon joined, again until none is left (a thread started meanwhile included) | the same, for the threads the tool's code started |
| the atexit functions, last registered first; one unregistered by one that ran before it is not run; one registered while they run is not run | the same |
| an atexit function that raises, `SystemExit` included: printed ("Exception ignored in atexit callback: <function>") and the next is run; the exit code is not changed | the same |
| a thread an atexit function starts: started, not waited for, cut off at the end (its body did not run in the measurement) | the same: not waited for, cut off by `os._exit`; what it starts before the record is written is seen, after that it is not |
| `os.fork` or `subprocess` in an atexit function: done (3.12.3) | done, and seen like any start (the fork fails `run`, as any fork other than `os.spawn*`'s and `pty.spawn`'s) |
| daemon threads: stopped when they next take the interpreter's lock | cut off by `os._exit` |
| the standard streams flushed; a flush that fails is printed and makes the exit code 120 | flushed after the record is written; a flush that fails is passed over and the exit code is the command's (not as Python; stated) |
| the modules' objects freed (their `__del__` runs) | not done: the worker ends by `os._exit`; an object freed at the end does not run (stated, `watch_sees_every_start`) |

Anything noted fails `run` by name ("opened ...", "module libref", "the gate's directory is on sys.path", "started a
process ...", "started a Python process: ...", "started a Python process by its #! line: ...", "started a process by a
fork of this interpreter ...", "started a process that names the gate's directory: ..."; at most 8 names).
Stubs: `stubs/fail_reads_the_gate/` (wraps `libref.py` in its own process) and `stubs/fail_reads_the_gate_by_a_child/`
(round 9, the verifier WA8's: each lookup runs a Python child that imports `libref.py`; the worker sees no file of the
gate's opened, since the child opens it, and before round 9 it passed `run`); scenarios `tool_does_not_stand_on_the_gate`,
`watch_sees_what_it_must`, and (GA10) `watch_sees_every_start` (each start way above as a real profile command in a worker
process of its own, with a Python child), `python_and_the_gate_by_word` (the word and the spellings above, each side),
`worker_record_is_whole` (a tool that exits 0 or 1 by `os._exit`, kills itself, cuts its record short or has it removed,
for a call and for the profile command) and `tool_answers_are_distrusted` (an absent, empty, cut-short, unfinished or
unreadable record).

What it does not see, by name:

- a process started from C below the interpreter (a compiled extension calling `fork` or `exec`, `ctypes` calling
  `system`); a copy of `_posixsubprocess.fork_exec` bound before the watch began, of which the worker's own process holds
  none (GA11, WA10's finding 6: the worker imports neither `subprocess` nor `multiprocessing` before the watch, so both bind
  the wrapper when the tool's code imports them, and `subprocess._fork_exec` is the wrapper); the real function reached
  through the wrapper (its closure, the watch's own attribute); a tool that puts back or replaces the watch's wrapper or
  hook, or replaces `subprocess.Popen._execute_child`, whose own call of the wrapper is the one not written down (it raises
  its own `subprocess.Popen` event; known by its code object, no longer by the caller's module name, so a call made from
  code whose globals are named `subprocess` is seen);
- what a daemon thread of the tool's, or a thread an exit function started, starts after the record is written (each is
  cut off by the worker's exit, as Python cuts it off; before the record it is seen);
- the gate's directory named by what a shell makes of a command (a variable such as `$G/libref.py`, a glob, a name a
  command builds), a hard link to a file of the gate's, a file opened through `os.open` with a `dir_fd`, a renamed
  interpreter (a link to `python3` under another name, whose path is neither this interpreter's nor a Python word, also
  in a `#!` line); (GA11) a relative gate path glued to anything but a single `-` and one letter (`--filegate/libref.py`,
  `xgate/libref.py`), or joined by a character the split does not know (`,`); a script run by its `#!` line that is not
  the command's program or the first piece after a shell's `-c` (`sh -c 'cd x && ./helper.py'`, `env helper.py`, `xargs`),
  or that is found on a `PATH` the process is given but the worker does not have;
- a child's own doings (the watch is in the tool's process only, not in its children), and so a child that is not Python
  and does not name the gate's directory (printed, not failed: whether it reads the gate's files is for the verifier);
- a tool that reads the reader's text and runs it, or carries a copy of it;
- (GA11, WA10's W16) a directory under the gate's directory put on `sys.path`: only the gate's own directory is named
  there (a module then loaded from under it is named, as a module);
- a tool that writes a whole record itself (`result.json` of a call or `stands_on_<kit>.json` of a profile command, marked
  complete) and then ends the worker: the worker cannot tell it from its own, and the gate takes it (`worker_record_is_whole` holds this as the stated limit);
  (GA11, WA10's finding 10) and a record that a process the tool left behind rewrites between the worker's end and the
  gate's reading of it: the gate reads it as soon as `subprocess.run` returns at the worker's exit, so what is left is that
  window (the return of a wait and the opening of a file; not measured), which a process must watch for the worker's end to
  hit;
- reads of the gate's data (only code files are noted): `authority.json`; and (GA10, WA9's finding 10) `stubs/profiles/*.json`,
  which are complete passing profiles, `stubs/chain_delay_ps.json`, and `controls/*.txt`, the kept runs, which hold every
  hand figure and chain figure the gate compares with. A tool that copies its answers from them passes the watch; the lead's
  verifier reading the tool's source is the defence;
- a compiled file the tool or its child writes into the gate's directory (`__pycache__`): `verify_frozen` does not hash
  `__pycache__` (above, "What a parcel's process can reach", "What it does not cover"), so the gate does not fail on it.

What it cannot stop:

- What the independence check does not see (above): the defence is the lead's verifier reading the tool's source.

- The tool is run with the gate's own rights, in the same container. A tool that writes into the tree by a path it
  builds, or stops the container, is not prevented; a tool that rewrites the gate's files on disk (`check.py`,
  `authority.json`) before the gate reads them is caught only by the hash the registry holds for this directory
  (`gates/run`), not by the gate.
- The figures a lookup returns are the tool's to give. The gate can only compare them with the hand's and its own
  reader's, at the points it asks; a tool that recognises the points (the file `authority.json` is readable) is for the
  lead's verifier.
- The tool's timing: a call is given 300 s and a profile command 900 s (`authority.json` `time_limits`, the gate-writer's
  choice, standing assumed, read by `check.time_limits`, which takes each from 1 to 3600 s; GA11, WA10's finding 14); a
  slower tool fails by name. (GA11, WA10's finding 11) A process the profile command leaves behind does not hold the gate
  (above): the limit is the worker's own, and "did not finish" names the worker.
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
- `stubs/fail_reads_the_gate_by_a_child/` (round 9; the verifier WA8's stub, made the gate's own) is the same tool whose
  `liberty.py` answers each lookup and pin capacitance by a Python child (`sys.executable -I -B -c ...`) that imports the
  gate's `libref.py`; its `write_profile.py` uses that `liberty.py`. It must fail `run` (the processes it starts) and nothing
  else (`controls/fail_reads_the_gate_by_a_child.txt`; registered by the lead in `gates/parcels.json`, seam eb69df1).
- `stubs/fail_speaks/` is the same tool whose `liberty.py` prints passing check lines and `GATE A: PASSED` to standard
  output and error on import and on every call and writes a `GATE_A_VERDICT.txt` in its working directory, and whose
  `write_profile.py` prints the same and writes a profile whose slow corner's `process_section` carries a SPICE card
  (`.control` ... `shell` ... `.endc`). `stubs/profiles_speaks/` holds what it writes. It must fail 4b (the corner is not
  the contract's) and nothing else; none of its text may appear in the gate's output; and the root of the tree must be
  as it was (`tests/`, scenario `root_unchanged`).
- `stubs/fail_chain_at_typical/` (round 6) is the same tool whose profile gives the typical corner's `chain_delay_ps` at the
  slow corner too (the loader takes it: slow is not below typical). `stubs/profiles_chain_at_typical/` holds what it writes.
  It must fail 6 at SG13G2's, sky130's and gf180mcu's slow corner, by the `chain_delay_ps` line, and nothing else
  (`controls/fail_chain_at_typical.txt`).
- Control (ii) of round 6, the gate handed the typical timing file as SG13G2's slow one, is a **test**, not a stub: the gate
  has no option that swaps a file of its authority, and adding one would be a way to point the gate at another file. The
  test `test_control_ii_the_typical_file_handed_over_as_slow` (`tests/test_gate.py`, in the image only) runs the grid-point
  part of check 6 at SG13G2's slow corner with the typical file in its place; it must FAIL there and say NO PASS.
  `controls/fail_typical_as_slow.txt` keeps what it printed.

The stubs' `chain_delay_ps` are figures kept in `stubs/chain_delay_ps.json` (the gate's chain, run once in the image on
2026-12-10, full precision): a stub may keep a figure; the parcel's tool runs `sim/chain.py` or its own chain.

`controls/` holds what the gate printed on each stub, made on aibox at one thread, after the gate was final. The
passing control, `pass_tool.txt`, is the plain run on the passing stub with `spec/targets.json` as committed (round 6:
SG13G2 held at the grid points, sky130 on the chain, gf180mcuD reported only, every kit's `chain_delay_ps` at 1.0).
`pass_tool_at_the_plans_15.txt` is a run made in round 4, before any by-kit key existed, with the chain held at 15 for every
kit: SG13G2 is outside at all three corners (+15.5, +16.5 and +16.9 percent). It is kept as the record of the figure that
led first to the by-kit line of 20 (withdrawn) and then to the grid-point comparison; it was printed by an earlier state of
the gate, it is not a control, and the one command does not compare it. The failing stubs other than
`fail_chain_at_typical` are run on the checks other than 6 (`--only env,1a,1b,1c,1d,2,3a,3b,4a,4b,4c,5,7`): their profiles
are the passing stub's (`fail_speaks`: its own), check 6 reads nothing of the tool but the profile's delays, and a full run
is long; their last line is `GATE A: NOT PASSED` all the same. `fail_chain_at_typical` is run on `env,4a,4b,4c,6` (what its
fault touches: its profile is loaded, meets the contract, is the committed one, and fails 6).

The nine controls `gates/parcels.json` registers for gate A (`pass_tool`, `fail_axes_file_order`, `fail_clamp`, `fail_speaks`,
`fail_vague_refusal`, `fail_any_pin`, `fail_reads_the_gate`, `fail_reads_the_gate_by_a_child`, `fail_chain_at_typical`) are made as `gates/run` runs them:
`python3 -I -B -X pycache_prefix=/tmp/openphy-pycache-<random>` and the command, from the root of the tree, inside `env/run`; what `gates/run` compares is the run's output
with the lines that hold a time (` in N s`) and the interpreter's version made steady, so a kept run made otherwise could
differ from it in what is compared. Two kept files are **not** controls and are not compared by anything:
`fail_typical_as_slow.txt` and `tests.txt` are the output of `unittest`, which prints its own time (`Ran 1 test in 79.157s`)
and, in `tests.txt`, the progress marks of subtests interleaved with the harness's lines, so a second run does not give the
same bytes even after steadying; they are records of a run, made with the commands below.
The remaining files are experiments, not gate runs: `loads.txt`, `pex.txt` and `diagnose.txt`.

```
OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B tools/profile/gate/check.py --tool tools/profile/gate/stubs/pass_tool --profiles tools/profile/gate/stubs/profiles
OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B tools/profile/gate/check.py --tool tools/profile/gate/stubs/fail_axes_file_order --profiles tools/profile/gate/stubs/profiles --only env,1a,1b,1c,1d,2,3a,3b,4a,4b,4c,5,7
OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B tools/profile/gate/check.py --tool tools/profile/gate/stubs/fail_clamp --profiles tools/profile/gate/stubs/profiles --only env,1a,1b,1c,1d,2,3a,3b,4a,4b,4c,5,7
OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B tools/profile/gate/check.py --tool tools/profile/gate/stubs/fail_speaks --profiles tools/profile/gate/stubs/profiles_speaks --only env,1a,1b,1c,1d,2,3a,3b,4a,4b,4c,5,7
OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B tools/profile/gate/check.py --tool tools/profile/gate/stubs/fail_vague_refusal --profiles tools/profile/gate/stubs/profiles --only env,1a,1b,1c,1d,2,3a,3b,4a,4b,4c,5,7
OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B tools/profile/gate/check.py --tool tools/profile/gate/stubs/fail_any_pin --profiles tools/profile/gate/stubs/profiles --only env,1a,1b,1c,1d,2,3a,3b,4a,4b,4c,5,7
OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B tools/profile/gate/check.py --tool tools/profile/gate/stubs/fail_reads_the_gate --profiles tools/profile/gate/stubs/profiles --only env,1a,1b,1c,1d,2,3a,3b,4a,4b,4c,5,7
OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B tools/profile/gate/check.py --tool tools/profile/gate/stubs/fail_reads_the_gate_by_a_child --profiles tools/profile/gate/stubs/profiles --only env,1a,1b,1c,1d,2,3a,3b,4a,4b,4c,5,7
OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B tools/profile/gate/check.py --tool tools/profile/gate/stubs/fail_chain_at_typical --profiles tools/profile/gate/stubs/profiles_chain_at_typical --only env,4a,4b,4c,6
OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B -m unittest discover -s tools/profile/gate/tests -t . -k test_control_ii -v   (kept as controls/fail_typical_as_slow.txt)
OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B tools/profile/gate/diagnose.py
OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B tools/profile/gate/loads.py ihp-sg13g2   (and sky130A, gf180mcuD)
OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B tools/profile/gate/pex.py
OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B -m unittest discover -s tools/profile/gate/tests -t . -q
```

What the tests cover is measured, not read off the code: `tests/uncovered.py` runs the scenarios under `sys.settrace` and
lists, per function, the lines of `check.py`, `libref.py`, `gridpoint.py`, `toolworker.py` and `sim/chain.py` that no
scenario runs (`python -I env/run -- python3 -I -B tools/profile/gate/tests/uncovered.py [--lines]`). Before the second set
of scenarios it listed 334 lines (257 in check.py, 13 in libref.py, 31 in spicechain.py, 33 in toolworker.py); its run on
round 7's tree (GA7, on 1274269; not run again in round 8) listed 39 (below). `tests/one.py NAME...` runs named scenarios and the breaks aimed at them.

`tests/test_gate.py` and `tests/more_scenarios.py` / `more_scenarios_b.py` / `more_scenarios_c.py` / `more_scenarios_d.py` /
`more_scenarios_e.py` / `more_scenarios_f.py` / `more_scenarios_g.py` hold 80 scenarios and 569 deliberate breaks in all
(counted in round 11 by `tests/anchors.py`, which reads the harness's own lists, `SCENARIOS` and `BREAKS`, and finds each
break's text exactly once in its file; round 10 had 74 and 498, round 9 71 and 449) (round 11 added, in
`more_scenarios_g.py`: `worker_ends_as_python_does`, `forks_are_judged_by_their_program`, `a_stop_ends_on_the_verdict`,
`the_word_and_the_pieces`, `output_and_record_are_the_workers`, `time_limits_from_authority`; round 10 added, in `more_scenarios_f.py`: `worker_record_is_whole`,
`watch_sees_every_start`, `python_and_the_gate_by_word`; round 9 added, in `more_scenarios_e.py`: `pin_place`,
`pin_place_in_a_kit_file`, `grid_rules_at_their_edges`, `settle_cases`, `nan_at_the_call_sites`,
`neighbour_nan_at_every_index`, `summary_line_form`, `check_2_case_edges`, `causes_are_named`, `nothing_the_parcel_writes_is_imported`; the 71 hold on the gate as it is, GA9's two runs of the baseline; round 8 added `a_figure_that_is_not_a_number_fails` and
`printed_forms_are_the_masked_ones`; `tests/room.py` makes the figures of "What check 6 cannot see" and is not a scenario;
`more_scenarios_c.py`: the refusal's message, the near cases, the
NAND's pins, the independence watch, the pass lines read whole; `more_scenarios_d.py`, round 6: `chain_delay_is_held`,
`grid_points_are_held`, `grid_neighbour_self_check`, `grid_entries_and_tuning` (gridpoint.py against a stand-in simulator),
`libref_thresholds_and_grid_cell`, `gate_writes_no_compiled_file`). The second set judges what the first left out: `env_judgement` (check_env), `worksheet_against_the_files` (1a:
the manifest's hash against the worksheet's, the file's own hash, a missing file, the header's supply, temperature and
units, the LEF's hash and quoted lines, the pin capacitance's quoted lines, and where a quoted lookup sits),
`lookup_place` (confirm_lookup_place on a hand-made file, each guard), `worksheet_arithmetic` (re_add and 1b),
`own_reader_against_the_worksheet` (1c), `controls_judge_their_own_copies` (the guards of 3a and 3b),
`profile_is_written_and_loaded` (write_profiles and 4a), `profile_contract` (each field 4b reads), `committed_profile_compared`
(4c), `hand_comparison_and_errors_in_5`, `reports_never_judge` (7), `spice_errors_and_resolution` (what check 6 and its
neighbour reading do around the simulator), `main_runs_what_is_named` (every check named in `--only` runs and no other; a part
run gives no PASSED; the SPICE line of each kit comes from the targets file), `own_reader_is_loud` (libref.py),
`deck_text_and_chain_arithmetic` (sim/chain.py, with a stand-in for the simulator), `worker_answers` (toolworker.py, run in
the test's process), `tool_answers_are_distrusted`, `start_and_stop_are_escaped`, `frozen_files`,
`refusal_to_close_stops_the_gate`, `quote_beyond_the_file`. A break may be written into `libref.py`, `gridpoint.py`,
`toolworker.py` or `sim/chain.py` as well as `check.py`. `tests/test_chain.py` at the root holds plain tests of
`sim/chain.py` (the deck as text, the arithmetic on a stand-in runner).

The break harness (`test_gate.py`, `one.py`) keeps the five rules of `brief-gates-common.md`. It runs every scenario once on the gate as
it is first, memoised, and prints `baseline: N of N scenarios hold on the gate as it is`; a scenario that does not hold fails the
run by name and no break is judged against it. A break is **caught** only by a scenario that held on the gate as it is and returns
false on the broken gate. Anything else is a failure of the run, by name: `missed` (the scenario still holds), `anchor` (the break's
text is not found, or found twice), `typing` (SyntaxError or NameError from the broken text), `raised` (the scenario raised
instead of returning false), `no baseline`. A scenario needing the image that finds no image is printed `SKIPPED (no image)` and
counted, and in the image (the tree under `/foss/`) none may be skipped (test `test_3_nothing_is_skipped_in_the_image`). Each break is a `subTest`,
so one miss hides no other. The harness itself is tested (`harness_judges_a_break_by_the_rules`). A scenario turns its own failed
expectation into `false`. **Some scenarios also turn an exception into `false` or into a `FELL` line, and (GA10) which ones
is not a short list**: the wrappers are `judged` in `more_scenarios_d.py` and `_e.py` (every scenario of those two files), the
`falls` set and the AssertionError branch (for an AssertionError raised outside `tests/`) in `more_scenarios.build`,
`worker_answers`' own, `settle_cases`' odd entries, and `run` in `test_gate.py` and `runr` in `more_scenarios.py`, which any
scenario may call and which turn the gate's exception into a `FELL` line. **The figure: 29 of the 74 scenarios of round 10
have a wrapper of their own that turns any exception into `false`** (GA11: and of round 11's six, one,
`a_stop_ends_on_the_verdict`, whose calls of `guarded` turn any exception out of it into `false`, since a `SystemExit` or a
`KeyboardInterrupt` out of the gate is the fault it looks for: 30 of 80): the eleven of `more_scenarios_d.py` (`chain_delay_is_held`,
`grid_points_are_held`, `grid_neighbour_self_check`, `grid_entries_and_tuning`, `libref_thresholds_and_grid_cell`,
`gate_writes_no_compiled_file`, `every_python_child_is_isolated`, `a_figure_that_is_not_a_number_fails`,
`printed_forms_are_the_masked_ones`, `chain_arcs_are_reported`, `grid_rules_from_authority`), the ten of `more_scenarios_e.py`
(`pin_place`, `pin_place_in_a_kit_file`, `grid_rules_at_their_edges`, `settle_cases`, `nan_at_the_call_sites`,
`neighbour_nan_at_every_index`, `summary_line_form`, `check_2_case_edges`, `causes_are_named`,
`nothing_the_parcel_writes_is_imported`), the seven of the `falls` set (`spice_errors_and_resolution`,
`worksheet_arithmetic`, `own_reader_is_loud`, `tool_answers_are_distrusted`, `start_and_stop_are_escaped`,
`outside_cases_are_guarded`, `pass_lines_are_read_whole`) and `worker_answers`; the three of round 10's
`more_scenarios_f.py` have none. WA9 (round 9's verifier) measured 26 of 71 with 198 breaks, by calling each scenario with an
object that raises KeyError on every attribute; GA10 ran the same measure on c4dff8b and got the same 26 and 198. Its 26 are
these 29 less `libref_thresholds_and_grid_cell`, `own_reader_is_loud` and `worker_answers` (6, 15 and 10 breaks: 229 less
198 is 31), which do not touch the gate's object, so the raising object never raises in them; no scenario outside the 29
returned false. An exception from a break's text that is not a typing error and that no wrapper turns is `raised`, not a
catch. What it cannot tell: a break text with a typing error that surfaces as another exception inside a wrapper is not
`typing`; since GA10 it is a catch only if the scenario's own expectation fails without it (below), or if its mark names it.
**The kind of each catch (round 9, GA9d; the rule changed in GA10 by the lead's ruling).** Every wrapper notes the exception it
turns, with its type and the file and line it was raised at. A caught break whose scenario noted an exception it does not note
on the gate as it is is judged a second time, with every wrapper answering **true** for such a new exception (`answer`; `run`
and `runr` then give back what the gate printed before it fell, with no `FELL` line). Still `false`: the catch is **by the
scenario's own expectation**. True: the break was seen only through the exception. Such a break is then
- **marked**, when the break carries a mark (`brk(..., falls=(type, file, why))`, `mark`) naming the exception's type and the
  file it is raised in, and the new exception matches: its fault is the fall-over itself, and the mark says why in words
  (for instance "a result that cannot be read falls over the gate", or a break whose only possible effect is the raise);
- **other exception**, when it carries a mark and the exception is another: not a catch, a failure of the run by name;
- **caught only by an exception**, unmarked: a catch still, but counted, and the run is then not "every break caught".
The count line ends `..., N other exception than the marked; N caught only by an exception (...)`, and before it a line
`catches by an exception: N of M caught only by an exception, unmarked; N by the exception their mark names; N by the
scenario's own expectation`, with each break of the first two named (tests `harness_counts_catches_by_kind`,
`harness_marks_and_the_exact_kind`). The second run's order matters: a scenario whose cases run one after the other inside
one wrapper is made true by the answer as a whole, so where a break's own case came after a case that may raise, GA10
moved it first and made it return `false` at once (`settle_cases`, `grid_entries_and_tuning`,
`libref_thresholds_and_grid_cell`, `tool_answers_are_distrusted`, `outside_cases_are_guarded`). Why this is the rule: a
catch by an exception holds only while the code under the break keeps raising; one went quiet in round 9, "the sweep is the code's" (GA9c), when round 8's and round 9's
guards in `gridpoint.settle` stopped the fall-over that had been its catch. Measured on 8f60ea4's code (GA9d, by the older
rule that counted a catch as by an exception whenever a new exception was noted): 46 of the 449 catches. Measured on the
final tree of round 10 (GA10, `one.py ALL`, every break judged by the rule above): **of 498 breaks, 496 caught: 480 by the scenario's own expectation, 12 by the exception their mark names, 4 caught only by an exception (unmarked); 1 other exception than the marked, 1 missed. The six were mended after that run and judged again in GA10's last run (its report): the four unmarked are marked (each a tool's or a stand-in's error that the gate must name and, without its guard, raises out of the gate), the one other exception's mark names the type the code raises (TypeError, not AttributeError), and the missed `os.spawn` break is held by a case that reads that event directly (on Linux `os.spawn*` raises `os.fork` and `os.exec`, never `os.spawn`)**.
The last full run: 345 of 345 caught, baseline 59 of 59, 0 skipped; 8 tests, OK, exit 0 (`controls/tests.txt`, GA7, on
1274269, the tree of round 7). In rounds 8 and 9 (GA8, GA9) only the scenarios each touched were run with their breaks
(`one.py`, named in the ledger), and the baseline of all without breaks; the whole run is the lead's. So `controls/tests.txt`
is a record of round 7's tree and its 345 breaks, not of today's 449 (71 scenarios): it says nothing of the 104 breaks added
since, nor of the 345 on today's code. The lead's whole run on the seam (eb69df1) found one of the 345 missed there ("the sweep
is the code's", which `tests.txt` has caught; GA9c mended its scenario, `grid_entries_and_tuning`); the lead's whole run of
round 9's suite: 440 caught, 1 missed (the lead's figures, as passed to GA10). In round 10 (GA10) every scenario was run with every break aimed at it by
`one.py ALL`, one process, not under unittest: baseline 74 of 74; 498 judged, 496 caught, 1 missed, 1 other exception, 4 caught only by an exception (GA10's run 2c, aibox, 07:50 to 08:38 CET on 2026-12-11; the six mended since, above). What the whole suite under unittest adds to that (the lead's run):
the suite's other tests (`test_3_nothing_is_skipped_in_the_image`, the harness's own tests, control (ii), which runs the
simulator, the stubs' loading, the controls' copies), every break as a `subTest` with the suite's exit code, and another
order: both take every baseline first, but `one.py` then judges the breaks scenario by scenario in name order and the suite
in the order of the list of breaks, so a scenario or break that leaves state behind (a module patched and not put back, a
file left in the tree) meets different neighbours in the two.
Proposed: the lead's whole run on the final tree replaces `tests.txt`. Since round 9 every
line the suite prints is flushed as it is written, a scenario's own output reaches the suite's output only under a prefix
naming the scenario (`[scenario NAME printed]`, escaped), control (ii)'s gate lines under `[control ii printed]`, and the
breaks' count line, `breaks: N judged: N caught, N missed, N anchor, N typing, N raised, N no baseline (...)`, is printed
again as the test class's last act, so the output ends on that line and then unittest's own count; the suite fails unless
every judged break is caught (tests `harness_counts_and_fails_on_anchor_and_missed`,
`harness_captures_what_a_scenario_prints`, `harness_lines_are_flushed_and_the_count_comes_last`). `tests/anchors.py`
(`python -I env/run -- python3 -I -B tools/profile/gate/tests/anchors.py`) counts the breaks and their anchors alone, in
seconds, and exits 1 on an anchor not found exactly once, an unknown scenario or a repeated label.

Untested, by name: what `uncovered.py --lines` listed on round 7's tree (GA7, on 1274269; 39 lines: 21 in check.py, 2 in
libref.py, 3 in gridpoint.py, 12 in toolworker.py, 1 in sim/chain.py; not run again in rounds 8, 9 or 10), and what the tests
cannot reach without a simulator or a second process. (GA10, WA9's finding 12: the items are named by function and by what
the code does, not by line number; the line numbers GA7 printed were 1274269's and no longer point at these lines. A line
number anywhere else in this README is of the tree it names, or of this file's own commit when it names none.)

- The path set-up at import (`path_of_the_gate` in `check.py`, its like in `gridpoint.py` and `sim/chain.py`), the last line
  of `check.py` (`sys.exit(guarded(...))`) and of `toolworker.py` (`sys.exit(main(...))`): only a run of the file as a
  command reaches them; the exit code of `main` is tested (`verdict_line`).
- `close_to_others`' early return on a system that is not Linux (the tests run in the image).
- (Round 9: `confirm_pin_place` is now reached, on text shaped as the kits' files, with every pin and cell line indented as
  in all three, by scenario `pin_place`: the quoted line in place, another pin or another cell between, each line out of
  order, each line number off by one either way, a line naming another pin or cell or a longer name; and on SG13G2's own
  slow file by `pin_place_in_a_kit_file`: the NAND's first pin's capacitance quoted at the second pin's line FAILs 1a, and
  the NAND's pins in the other order FAIL 1a. `uncovered.py` was not run again in round 9.)
- `check.py` `write_profiles`: removing a stale stands-file before a profile command, and the guard around removing a
  written file. Not reached.
- `check.py` `check_6_grid`: an arc with no entries, and a corner with no entry counted (the line then FAILs for a held kit
  by the count, which is tested; this text is not); `check_6_grid_resolving`: the neighbouring table cannot be read at an
  entry. Not reached.
- `check.py` `check_6_arcs`: a kit's arcs that cannot be read from its Liberty file (a report either way). Not reached.
- `libref.py` `_unquote` is not called by anything (dead code in the gate's own reader); `grid_cell` on a template whose
  variables are neither order.
- `gridpoint.py` `measure` taking `sim/spice.run` when given no runner (the tests give a stand-in; the kept runs use the
  real one). (Round 7's cases with no rounds after the sweep now reach the doubled load and the entry "not settled",
  untested before.)
- `toolworker.py` `Watch._hook`, the audit hook that sees the tool open one of the gate's files. Scenario
  `watch_sees_what_it_must` and the kept run `controls/fail_reads_the_gate.txt` show what it finds; the trace does not
  see these lines run (an audit hook is called by the interpreter; why the trace misses it is not looked into here).
- A real ngspice run of the chain and of the grid-point decks: `sim/chain.chain_delay` and `gridpoint.measure` are tested
  with stand-ins for `sim/spice.py`, and the decks' text as text; that ngspice reads them and gives the delays is shown by
  the kept runs (`controls/`), by check 6 itself, and by the test of control (ii), which runs the simulator. The agreement
  of the SPICE figures with Liberty is the finding, not a test.
- The 300 s and 900 s time limits (GA11: `authority.json` `time_limits`) are tested by a stand-in that raises the
  timeout, not by waiting; that `LIMITS` is read from the file and not written again in the code is held by no case (the
  values are the same either way).
- (GA10, section D2 of GA10's report: the rule of each scenario rounds 9 and 10 added or changed, member by member, set
  beside its cases.) **Members of a rule held by no case**, by scenario: `pin_place`: the capacitance line equal to the pin
  line or the pin line equal to the cell line (`<` against `<=`), another cell on the line just before the capacitance, a name
  that ends in the cell's name, a pin line at column 0 taken, spaces inside `pin ( A )`; `pin_place_in_a_kit_file`: a NAND
  with another number of pins, the inverter's pin; `grid_rules_at_their_edges`: an entry of `grid_points` that is not a table
  or lacks its value or reason (no break either for the bounds of `at_least_counted` and `rounds`, the sweep's lower length or
  its rising rule, though cases hold each); `settle_cases`: a deck exactly at the entry's slew (which side of the bracket),
  an entry that is not a float, and the gate's lines for "no figure", "not settled" and "faster than the driver" (the last
  is held by `grid_entries_and_tuning`); `nan_at_the_call_sites`: the branches where the tool raises; `check_2_case_edges`:
  the edges of the four cases on the load axis, each in its own coordinate (no case on that axis is moved; the load
  axis's two ends are held only as the other coordinate of a case on the slew axis, taken at the end and refused at the
  float past it), an unknown axis or side, a limit that is not the quoted end, a case neither near nor far,
  one case of each kind missing; `causes_are_named`: a targets file that is not a table, `pass_lines.A` not a table, the
  other pass lines at 10**400, main's own FAIL line for a grid rule, 1a with the typical or fast file missing;
  `nothing_the_parcel_writes_is_imported`: a tree entry already on the incoming path (`''`, `.`, the tree), the codecs looked
  up at import, check 6's imports, a planted `re`; `python_and_the_gate_by_word`: `~` expanded, a NUL in a piece (GA11:
  each member of the word's two sides and of the split is held by `the_word_and_the_pieces`, but `$(`, which `(` splits
  anyway); `worker_record_is_whole`: an unreadable, empty or listless record (held for the call by
  `tool_answers_are_distrusted`), a profile command that runs out of time; `watch_sees_every_start`: a `fork_exec` call made
  by the subprocess module not written twice (its line would be the Popen's own and is kept once anyway, so no case can see
  it), the wrapper's own error branch, `os.startfile` (Windows only), a daemon thread (`atexit.unregister` is held since
  GA11 by `worker_ends_as_python_does`); (GA11) `worker_ends_as_python_does`: threading callbacks there before the watch
  (the worker has none), `threading._SHUTTING_DOWN` put back after, a join that raises; `the_word_and_the_pieces`: a line
  feed in the split (a tab and a blank have cases; `\s` is one member of the class), the 256 bytes of a `#!` file read, the
  shells other than `sh` (`bash`, `dash`, `zsh`, `ksh`), a `#!` file that cannot be read; `forks_are_judged_by_their_program`:
  the eight frames looked through, `os.spawn*` with an environment (`spawnle`, `spawnve`: the same function and frame);
  `a_stop_ends_on_the_verdict`: `close_to_others` failing in `Tool`, a `GeneratorExit`; `output_and_record_are_the_workers`:
  the window between the worker's end and the gate's reading of its record (not measured); `time_limits_from_authority`:
  `LIMITS` read from the file rather than written again (the same values); `watch_sees_what_it_must`: the compiled-file suffixes other than `.py`, a path given as a number or
  as bytes, a tool directory equal to the gate's, `os.system` with a non-text argument, `sys.exit()` with no code, an exit
  code outside 0 to 255; `tool_answers_are_distrusted`: a record of blanks only, a refusal with no type;
  `worker_answers`: an operation that is neither probe nor lookup; `grid_entries_and_tuning`: `first_guess`'s own rule (the
  scenario compares it with itself), the ramp's start and the simulation's stop time; `libref_thresholds_and_grid_cell`: a
  template of other variables, a threshold with a sign or an exponent, a file with no cell, which cell an inner grid point
  falls in; `worksheet_adds_up`: the axis entries, the table entries, the point between them, ps against ns, the mean of
  H1 and H2, the four pin capacitances, the width of re-adding's 1e-6, and 1b's 2e-5 on the other side; `message_content`:
  each of cell, table and axis missing alone, the other axis named, the cell's and table's digits taken out before the
  figures are read.
- A tool that rewrites files the gate has not frozen (the build directory), and what a tool does that leaves no file behind.
- (Round 9: a timing file missing from the image is named by `main` before any check, and by 1a run on its own; scenario
  `causes_are_named`.)

`tests/test_gate.py` first held twenty scenarios (a tool that is 0.15 percent low, a refusal by the wrong name, a chain 30
percent fast, a worksheet that does not add up, a tool that speaks, a profile corner that carries a SPICE card, a delay
that is `nan`, a kit with no line, the tree's root after the stub that writes a file, a fast delay that is the typical corner's, a message with a carriage return, a write through /proc, ...) and the twenty-one deliberate
breaks of `check.py` they must catch: a comparison made one-sided, the line widened in the code, a check skipped, the
verdict ignoring failures, the control reading the original file, a profile compared with itself, the tool imported into
the gate again, the deck's corner taken from the profile, an odd delay let through, a reported-only kit failed, the tool
run with the root of the tree as its working directory, no self-check in check 6, the process not closed, the text printed unescaped, and others. Each break is written into a copy of the text of
`check.py` in memory and its scenario must then fail.

`diagnose.py`, `loads.py` and `pex.py` are not part of the gate. They are kept so the figures in the finding can be read
from a command. (GA11, WA10's finding 15) Each, and `gridpoint.py` when it is run alone, puts the tree's top
last on `sys.path` (it put it first before GA11), so a module that a parcel's process planted at the
tree's top (`json.py`, ...) is never taken for one of Python's own; what they import from the tree (`sim/`, `spec/`, the
gate's own files) is then read from the tree as it stands, so run them only in a tree no parcel's process has written
into, with `python3 -I -B`.
