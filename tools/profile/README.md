# tools/profile: the process profile tool (parcel A)

Two things, held by gate A (`tools/profile/gate/README.md`, the contract):

- `liberty.py`, a reader of Liberty timing files: `lookup(path, cell, output_pin, related_pin, table,
  input_transition_ps, load_ff)` gives one delay or slew table's value in ps by bilinear interpolation;
  `pin_capacitance_ff(path, cell, pin)` gives a pin's `capacitance` in fF; `OutsideTableError` is raised for a point
  beyond either axis of the table. Every other refusal is a `LibertyError` (of which `OutsideTableError` is one), with
  its reason named, but three: a `time_unit` whose number is no decimal (`.ns`, `1.2.3ns`) raises
  `decimal.InvalidOperation`, and a slew or load that is no number raises Python's `TypeError` (`None`) or
  `ValueError` (`"abc"`) (the verifier WPA2's files F15, F16, F28 and F29).
- `write_profile.py KIT OUT.json`, the command that writes a kit's profile (`spec/profile.py` loads it) from the kit's
  own files: the corners, the files read with their hashes, the reference inverter and its input capacitance, the
  contract's Liberty delay `gate_delay_ps` and the SPICE chain's `chain_delay_ps` at each corner, the routing metals of
  the technology LEF, and the models of the inverter's two transistors. `profiles/<kit>.json` at the root of the tree
  is what it wrote, byte for byte.

Nothing here imports, opens or copies anything of `tools/profile/gate/`; no figure is typed in. By its first writer's
(PA's) account, the reader was first written from the Liberty format as the kits' files show it before the gate's own
reader (`libref.py`) was read, and edited many times after, with `libref.py` read, so its later lines are not a blind
second reading. PA's two records give two different times for that first reading of `libref.py` (10:5x in PA's
ledger, 10:47 in PA's report, both 2026-12-14 -0700), and no file of the tree or of the ledger holds the transcript
either rests on: the order is PA's word, checked by no one. The second round (writer PA2, 2026-12-14) changed the
reader with `libref.py`'s controls read (`exchange_axes`, to see how gate check 3b writes a table's rows). Where the
two readers would differ on a file is listed below.

## The reader

**How a file is read.** The bytes are read whole and gunzipped when they begin with gzip's two bytes (`1f 8b`), whatever
the file's name; the text is decoded as UTF-8 (a byte that is not UTF-8 becomes U+FFFD; names and numbers are ASCII). One
pass over the text finds every brace's partner, braces inside quoted strings and `/* */` comments left out. The library
group is then read statement by statement: a group `name (args) { ... }`, a simple attribute `name : value ;` or a
complex attribute `name (args) ;`. Each `cell` group is passed over by its closing brace and read only when asked for, so
a lookup reads the library's own statements and one cell. A lookup reads the file afresh each call (the gate starts a
process for each); the time it takes is below.

The grammar as read: `/* */` comments anywhere between tokens (not nested: `/* a /* b */` is one comment); a backslash
ending a line joins it to the next, blanks between the backslash and the line's end allowed, outside a string and inside
one (a row of values may be split anywhere); quoted strings with `\"` inside; names quoted or not (`cell ("x")`,
`cell (x)`); a group's arguments separated by commas (`pin (A, B)` is a group for both pins); a simple attribute's value
of several words (`related_pin : "A B"`, or unquoted and continued on the next line); a simple attribute whose `;` is
left out, ended by its line's end or by the group's `}`; LF or CRLF line ends.

**Units.** The call is in ps and fF. `time_unit` (`"1ns"`, `1ns`, `"10ps"`, `1us`: a number, which may be left out, and
one of s, ms, us, ns, ps, fs) and `capacitive_load_unit (n, pf|ff)` (the unit quoted or not) say what the file's numbers
are. Every number of the table asked for is converted from its own decimal text with Python's `decimal` module, so an end
of an axis given in the call's units is that end exactly (the float nearest it). A library with no `time_unit` is read as
`1ns`; one with no `capacitive_load_unit` is refused when a table with a load axis or a pin's capacitance is asked for.
A unit's number of 0 or below is not refused: an axis is checked to rise on the file's decimals, before the unit is
applied, so at 0 every entry becomes 0 and below 0 the axis falls, and a point is then refused as outside (WPA2's F14,
F17, F18); a number beyond a float's range is read as infinity (its F12, F13).
Each of the six time units, `10ms`, and no `time_unit` at all is read by `test_units_other_than_1ns_and_1pf` at the
hand points (s, ms, fs and no `time_unit` since the second round; until then no case held them), and the reader's
tables of units are set beside the second reader's and beside the factors above, unit by unit
(`test_the_unit_tables_are_the_readmes_and_the_second_readers`). The kits' files are all `1ns` and `1 pf`, so no gate
check reaches another unit.

**Which arc and which table.** The output pin's group is the one whose names include `output_pin` (one only, or
refused). Its `timing` groups whose `related_pin` names `related_pin` among its words and that hold the table asked for
are the candidates: one is read; of several, the one with no `when` condition is read if there is exactly one; else
refused, naming each `when`. The arc's group may hold one table of that name (two are refused). Only the four tables
of the contract are read: `cell_rise`, `cell_fall`, `rise_transition`, `fall_transition`; any other name (`retaining_rise`,
a power table) is refused by name before the file's arcs are looked at, even when the arc holds a table of that name
(`test_a_table_outside_the_four_is_refused_by_name`; until the second round any name was read). Of the three names
that test asks, only `retaining_rise` stands in its file's arc: `rise_power` and `Cell_Rise` would be refused as no
such table without the rule (WPA2's break WB1, the rule widened to them, was caught by no test).

**Axes.** The table names its template (`cell_rise (TEMPLATE)`); the library's `lu_table_template` of that name (one
only: a name defined twice is refused when it is used) gives `variable_1` and `variable_2`, each `input_net_transition`
or `total_output_net_capacitance`, in either order; any other variable, a third variable, or one variable twice is
refused. The table's own `index_1` and `index_2` are its axes; a template's index line is used only where the table has
none, line by line (a table may give `index_1` and take the template's `index_2`), so sky130's templates' placeholders
`"1, 2, ..., 7"` are never read as axes. Where a template's index line equals the table's own, which of the two was
read cannot be seen, and no case tells (the verifier WPA's T6 row 3); the cases with placeholders are where it can. `values` holds one quoted string (a
row) per entry of `index_1`, each with one value per entry of `index_2`; a table of one axis is one string of a value
per entry, a `scalar` table one string of one value. Anything else is refused, even when the total is right: too few
or too many values, rows of unequal length, all the values in one string, more strings than rows (the second round's
rule; until then only the total was checked and the values were cut by `index_2`'s length, so rows of unequal length
were taken: WPA's finding 5). An axis that does not strictly rise is refused. A table of one axis (a template with
`variable_1` only) is read along that axis, and the other
coordinate of the call is not read at all (any number passes, even one no table could hold). A `scalar` table is its one
value at every point.

**Between entries and at the ends.** On each axis the point lies in the interval `[a_i, a_(i+1)]` found by bisection;
the value is the bilinear sum of the interval's four corners, with an entry's own value returned exactly at an entry. A
point exactly at the first or the last entry is inside (as a float: the float nearest the end in the call's units). A
point beyond either axis by any amount, one float step included, raises `OutsideTableError`; nothing is clamped or
extrapolated. A point that is not a number (NaN) on an axis of the table asked is refused as a `LibertyError`, not as
outside; a coordinate the table does not read (the other of a one-axis table, both of a `scalar` table) is not looked
at, NaN included (WPA2's F04 to F06 and F40).

**The outside message.** For each axis passed: its variable's name, the value asked for and the end it passed (the
first entry for a value below, the last for one above), in ps or fF, each written as the shortest decimal that reads back
as the same float (`repr`), so a value one float step beyond an end does not print as the end. The cell's and the table's
names lead the message. When one axis is passed, the other's variable is not named; when both are, both are, each with
its value and its end. Two messages as the reader gave them (ihp-sg13g2's slow file, `sg13g2_inv_1` A to Y, in the
image, PA's run r07, 2026-12-14), at 2532.474 ps and 10 fF:
`sg13g2_inv_1 cell_rise: input_net_transition 2532.474 ps is above the table's axis, whose last entry is 2507.4 ps; the
reader does not extrapolate or clamp`; and at 2532.474 ps and 600 fF: `sg13g2_inv_1 cell_rise: input_net_transition
2532.474 ps is above the table's axis, whose last entry is 2507.4 ps; total_output_net_capacitance 600.0 fF is above the
table's axis, whose last entry is 300.0 fF; the reader does not extrapolate or clamp`.

**What each kit's files hold, as read** (PA's first look at them, r01, 2026-12-14; the forms are what the reader meets,
not a promise about other releases; PA's counts of backslash-ended lines, comments and scalar tables were made by a
script PA did not commit and are left out here since the second round):

- `ihp-sg13g2`, `libs.ref/sg13g2_stdcell/lib/`: `sg13g2_stdcell_slow_1p08V_125C`, `_typ_1p20V_25C`, `_fast_1p32V_m40C`
  (`.lib.gz`). `time_unit : "1ns"`, `capacitive_load_unit (1,pf)`. The delay template `TIMING_DELAY_7x7ds1` names
  `input_net_transition` then `total_output_net_capacitance` and holds real index lines; each table carries its own.
  `values ( \` stands on its own line, the rows on the lines after, each ended by a backslash; `related_pin` comes
  before the tables; groups' names unquoted. The NAND is `sg13g2_nand2_1` (pins A, B, Y).
- `sky130A`, `libs.ref/sky130_fd_sc_hd/lib/`: `sky130_fd_sc_hd__ss_100C_1v60`, `__tt_025C_1v80`, `__ff_n40C_1v95`.
  `capacitive_load_unit(1.0000000000, "pf")`; groups' names quoted (`cell ("sky130_fd_sc_hd__inv_1")`); numbers of ten
  digits; the templates' index lines are placeholders (`"del_1_7_7"`: `"1, 2, 3, 4, 5, 6, 7"`) and each table's own are
  read; `values("...", \` begins on its line; `related_pin` comes after the tables; cells have `pg_pin` groups (VGND,
  VNB, VPB, VPWR), which the command reads for the chain's supply pins. The NAND is `sky130_fd_sc_hd__nand2_1`.
- `gf180mcuD`, `libs.ref/gf180mcu_fd_sc_mcu7t5v0/lib/`: `gf180mcu_fd_sc_mcu7t5v0__ss_125C_4v50`, `__tt_025C_5v00`,
  `__ff_n40C_5v50`. `time_unit : 1ns ;` unquoted; `/* */` comments; `scalar` tables (none in the arcs the kit tests
  read: each of their 108 tables is asserted to have the two axes); the delay template `tmg_ntin_oload_10x10`; one-axis
  templates (`tmg_ntin_10`) in constraint
  tables; `values("..",\` with no blank before the backslash; negative delays in the slow tables at large slews (read
  as they are); slew thresholds 30/70 with `slew_derate_from_library : 0.5` (not read: the contract's delay uses the
  tables as the file gives them). The inverter's pins are I and ZN; the NAND is `gf180mcu_fd_sc_mcu7t5v0__nand2_1`
  (A1, A2, ZN).

**Legal Liberty the pinned files do not hold.** Each with what the reader does, the test that holds it
(`tests/test_forms.py`), and what the gate's reader `libref.py` would do (read 2026-12-14, after this reader was written;
not run on these files, read from its code):

| form | this reader | test | `libref.py` |
|---|---|---|---|
| a table's axes in the other order (`variable_1` the load) | read by the template's variables | `test_axes_in_the_other_order`, three layouts | read the same way (`lookup_ns` swaps by the variables) |
| a template's index lines placeholders, of the table's length or longer (sky130's) | the table's own index lines are the axes | `test_placeholder_template_indices` | the same (it reads only the table's own) |
| a table with no index lines of its own | the template's | `test_template_indices_where_the_table_has_none` | fails: its `index_1` search finds nothing (`AttributeError`) |
| a table with one index line of its own, the template giving the other (since the second round) | the table's line, and the template's other | `test_one_index_line_of_the_tables_own_and_the_other_the_templates` (the template's line for the axis the table gives is a placeholder, so taking it would be seen), both lines each way, both axis orders | not looked at by PA2 |
| a table of one axis | read along that axis; the other coordinate not read | `OneAxisAndScalar.test_one_axis_of_slew`, `..._of_load` | fails: no `index_2` |
| a `scalar` table | its value everywhere | `OneAxisAndScalar.test_scalar` | fails: no index lines |
| arcs with `when` conditions | the one with no condition, if one; else refused | `WhenArcs`, four cases | refuses any related pin with more than one table ("N tables") |
| units other than `1ns` and `1 pf` (1ps, 10ps, 100ps, 1us, and since the second round 1s, 1ms, 10ms, 1fs and no `time_unit`; 1 ff, 10 ff, 100 ff, `"ff"` quoted, `1.0000000000, "pf"`) | converted to ps and fF | `test_units_other_than_1ns_and_1pf`, twelve pairs, both axis orders | not read: it takes ns and pF |
| a table that is not square (2 slews by 3 loads, 3 by 2), either axis order (since the second round) | read | `NotSquare.test_two_slews_by_three_loads_and_three_by_two` | not looked at by PA2 |
| `/* */` comments (holding braces, a lone brace, quotes, `;`, a newline, a second `/*`) anywhere between tokens | skipped; a comment inside a string is text | `test_comments`, `test_a_comment_inside_a_string_is_text` | a brace in a comment is counted (it counts braces by line); a comment between rows breaks its `values` match |
| line continuations: in a values list, inside a row's string, after an attribute's colon, blanks before the newline, CRLF | joined | `test_line_continuations` | a continuation inside a row's string fails its number parse |
| gzip known by its bytes (`.lib` gzipped, `.lib.gz` plain) | read | `test_gzip_known_by_its_bytes_not_its_name` | knows gzip by the name `.gz` |
| `pin (A, B)`; `related_pin : "C B"` | both names; either pin | `test_a_pin_group_of_two_names_and_a_related_pin_of_two` | `pin (A, B)` not found; the list read |
| a simple attribute without its `;` | ended by the line's end | `test_semicolons_left_out` | its line-anchored patterns want the `;` |
| quoted group names | read | `test_quoted_names` | read |
| the three kits' layouts and all on one line | read | `test_layouts_of_the_three_kits_and_one_line` | the kits' read (line-based) |

Refused by name, each a `LibertyError` and not an `OutsideTableError` (`Refusals`: 27 cases, 6 of text that is no
Liberty, and a table name outside the four; `NotSquare`: 2 more): an axis that does not rise or holds an entry twice;
too few or too many values; rows of unequal length with the total right, all the values in one string, three strings
for two rows (the second round's three); a 2 by 3 table's values written as three strings of two, or as one string; a
value that is no number; a template not defined, of another variable, of three variables, naming one variable twice,
or defined twice; a cell defined twice; an index line the template has no variable for; a time unit or capacitance
unit not known; no `capacitive_load_unit`; no such cell, output pin, arc or table; a table name not one of the four
(`retaining_rise`, `rise_power`, `Cell_Rise`); a slew or load that is NaN on an axis of the table; a pin with no
`capacitance` (only `rise_capacitance`, say), no such pin, a pin given twice; a brace never closed or one too many; a
file that is no library group; a `//` comment (not Liberty); a comment or a string never closed. Refused as well, each
a `LibertyError`, and held by no case (WPA2's files F19 to F24, and its reading of `Refusals`): `values` given twice;
an index line given twice, or empty; `variable_2` without `variable_1`; `time_unit` or `capacitive_load_unit` given
twice; text after the library group. A table of one axis whose string holds too few or too many values is refused,
and no case gives one (WPA2's break WB4, which took a row of any length there, and its WB5 and WB6, which read
`values` given twice and text after the group, were caught by no test).

## The profile command

    python3 -I -B tools/profile/write_profile.py KIT OUT.json

Run in the image (PDK_ROOT set; ngspice found by `sim/spice.py`). It loads `liberty.py` by its path (not `import
liberty`: under `python3 -I` the script's directory is not on the path, and the image holds a module of its own named
`liberty`, `/usr/local/lib/python3.12/dist-packages/liberty/`, which a plain import would take; measured on aibox
2026-12-14), and `sim/spice.py` with the tree's root first on the path, refusing a runner that is not the tree's file.
PA2's probe of the second round, `tests/probe_import_path.sh` (it prints, judges nothing, and no test runs it), printed
it again on aibox, 2026-12-14 (PA2's r03 and r04, the probe then a file of PA2's scratch with these steps and a last `git rev-parse`, which
found no repository in the copy): under
`python3 -I -B` a script beside a copy of `liberty.py` has `/usr/lib/python312.zip` first on `sys.path` and its own
directory not on it, and its `import liberty` loads `/usr/local/lib/python3.12/dist-packages/liberty/__init__.py`;
`write_profile.py`, run by `runpy.run_path` under `python3 -I -B`, loads the tree's `tools/profile/liberty.py` and
imports no module named `liberty`. The image also sets `PYTHONSAFEPATH=1` (r04), so even without `-I` the script's
directory is not on the path there. The command loads by path, so it does not depend on either.

It writes OUT.json and exits 0, or exits non-zero (2 for wrong arguments or no PDK_ROOT, 1 for a kit it cannot read) with
its reason on standard error, and writes nothing. A fault that is neither of its own refusals (`ProfileFault`) nor the
reader's (`LibertyError`) is not caught: Python prints the traceback and exits 1, and nothing is written
(`CommandRefusals.test_the_command_refuses_and_writes_nothing`). Its refusals of a kit's files, each held by a test on a
stand-in kit of three small timing files written by the test (`CommandRefusals`, since the second round; until then
no test made any of them): a header whose `nom_voltage` or `nom_temperature` is not the contract's corner; a delay
threshold (`input_threshold_pct_rise`, `..._fall`, `output_threshold_pct_rise`, `..._fall`) not 50; an inverter whose
pins differ between the kit's files, or that is not one input and one output; a chain without all three corners
(`whole_chain`, tested directly: the command's loop always gives the three); the LEF's units (below). It starts no
Python process and no fork: the only processes are ngspice's, started by `sim/spice.py`, one at a time (the three
corners one after another). The output is JSON with an indent of 2, ASCII, LF, keys in a fixed order: no time, no
path of the machine, nothing that depends on the order of a directory.

What it writes, and from what:

| field | from | standing | held by |
|---|---|---|---|
| `corners.<c>` | its own table of the contract's corners (gate A's README, "The corners, fixed here"): which Liberty file, which process section; the supply and temperature read from the file's header (`nom_voltage`, `nom_temperature`), refused unless they are the contract's; the file's four delay thresholds must be 50 | (no quantity) | check 4b; `test_corners_are_the_contract_and_each_file_says_so` (the second reader reads each header); the refusals by `CommandRefusals.test_each_refusal_of_the_kits_files` (a stand-in kit) |
| `files` | the three timing files, the technology LEF and the cells' SPICE netlist, each by its path under the kit's root, with the sha256 of its bytes as read now | (no quantity) | check 4b (the three timing files, and every file listed in the manifest); `test_files_are_the_kits_with_their_manifest_hashes` (all five against the file and against `env/manifests/<kit>.txt`) |
| `supplies.core_v` | the typical file's `nom_voltage` | read once | check 4b; the corners test |
| `reference_inverter` | the kit's `inv_1` (the cell `sim/kits.py` names), its library's directory name, its input pin's `capacitance` in the slow file | confirmed (in `spec/standings.json`'s second sense: check 1d holds this reader's pin capacitances to the lead's hand reading of that file; the note says the word stands only where that check passed) | check 4b (0.1 percent), check 1d; `test_reference_inverter` (exactly the second reader's) |
| `gate_delay_ps.<c>` | the contract's fixed point ("The profile's delay, defined") on corner c's own file: L = 4 x the input pin's capacitance in that file; from the middle slew entry, each turn s_f = fall_transition(s_r, L), then s_r = rise_transition(s_f, L), until the larger of the two slews' moves in a turn is at most 1e-12 times the larger of the two slews (refused after 10000 turns); the mean of cell_rise(s_f, L) and cell_fall(s_r, L). The note gives the two delays and the two slews. Straight-line reading only, as the contract says; not corrected toward SPICE | computed | check 5 (0.1 percent, the worksheet and the gate's reader); `test_gate_delay_is_the_fixed_point_worked_again` (the second reader's own iteration, from the smallest slew entry, within 1e-9); the stop rule at its bound and the 10000 turns by `FixedPointBounds` (stand-in tables) |
| `chain_delay_ps.<c>` | the chain of gate A's README ("The chain, defined"), a deck this command writes from the README's words (not `sim/chain.py`), run by `sim/spice.py` at the corner's section, supply and temperature, the edge scaled by this profile's `gate_delay_ps` at the corner; the mean of stages 5 and 6. The note gives both stages, how far stages 3, 4 and 7 are from them, and how far the figure is from `gate_delay_ps` | simulated | check 6 (within 1.0 percent of the gate's own chain, `sim/chain.py`, every kit); check 4c (the committed file is what the command writes now); `Chain` (the deck's text against the README's definition, each instance line as `sim/kits.py` writes it; the figure's arithmetic and the note's settledness with `sim/spice.py` standing in). The simulated numbers themselves are held by no test of this tool |
| `metals[]` | each `TYPE ROUTING` layer of the technology LEF, in the LEF's order: `WIDTH`, a plain `SPACING` (one number, no more words), `THICKNESS`, `RESISTANCE RPERSQ`, `CAPACITANCE CPERSQDIST` (pF/um2 x 1e6 = aF/um2), `EDGECAPACITANCE` (pF/um x 1e6 = aF/um), each only where the LEF states it, with the LEF line it stands on. The LEF's `UNITS` block, where it gives `CAPACITANCE` or `RESISTANCE`, must give `PICOFARADS 1` and `OHMS 1` (another unit or factor is refused); a block without those lines, or no `UNITS` block, is taken as picofarads and ohms with no unit stated: so it is for IHP, whose `UNITS` holds only `DATABASE MICRONS` (`test_metals_are_the_lefs` prints each kit's `UNITS` lines) | read once | check 7 prints the first metal's width, thickness and sheet resistance (no line); `test_metals_are_the_lefs` (every figure of every routing layer against a line-by-line reading of the LEF, and the cited line) and `LefForms` (with the units taken and refused) |
| `devices.inverter_nmos`, `.inverter_pmos` | the model of each transistor of the inverter's `.subckt`: the n-channel one has its bulk on the ground side, whatever its name | (a model name, no quantity) | `test_devices_are_the_netlists` (by the model's name, nfet/nmos, pfet/pmos: on the kits the two agree); `CommandRefusals.test_devices_by_their_bulk_not_their_names` (names and bulks that disagree; a bulk on neither side refused) |
| `notes`, `written_by`, `source` and `note` strings | written here | | nothing: they are text for a reader |

Not carried: pads, supplies other than the core, devices' widths and lengths, any LEF statement but the six above. A
layer whose `SPACING` statements all carry more words (ranges, tables, `ENDOFLINE`) has no `min_space_um`: so it is for
IHP's Metal1 to Metal5 and every layer of sky130A, as written on 2026-12-14. `metals` is in the LEF's order, so
sky130A's first entry is `li1`, the local interconnect (the LEF's first routing layer), and `met1` is its second; a
reader wanting "the first metal" should ask `spec/profile.py`'s `metal(name)` by name. The figures of the LEF are what
its authors wrote: gf180mcuD's `CPERSQDIST 0.0004` for Metal1 gives 400 aF/um2 (IHP's Metal1 34.9, sky130A's met1
25.7784), copied as the file gives it; nothing checks that a LEF figure is physically right.

**gf180mcuD's `chain_delay_ps` is the schematic's figure and is optimistic.** The kit's SPICE view of the cell has no
parasitics, and its Liberty tables were characterised with them: the chain reads 42.4, 41.6 and 40.2 percent under
`gate_delay_ps` at the slow, typical and fast corners (r05, 2026-12-14; each profile note prints its figure; the
gate's README: 40 to 42; "40.3" stood here until the second round, WPA's finding 3). It is what a generator sizing
from this kit's SPICE gets; it is **not this
kit's speed and may not be quoted as it**. The profile's note on each of the three figures says so.

**The chain is a deck of this command's own**, written from the README's words; check 6 compares it with the gate's
`sim/chain.py`, a deck that shares no code with it. It is not a blind second reading: PA read `sim/chain.py` and the
part of the gate's `check.py` that runs it before writing the deck, as parcel A's brief asked, so a misreading of the
README that `sim/chain.py` makes could have been taken over; the two agree to the printed digit at all nine corners
(check 6, "+0.000 percent"). The two share `sim/spice.py` (the runner, the kit's model lines and
cells, `.temp`, `.param vdd`) and `sim/kits.py`'s pin order, which the test checks the deck against; a mistake in either
is shared and check 6 cannot see it. Figures, as `profiles/` holds them (written in the image on aibox, PA's run r05,
2026-12-14), in ps, with `gate_delay_ps` beside:

| kit | corner | `gate_delay_ps` | `chain_delay_ps` | chain from gate | stage 5 (rising) | stage 6 (falling) |
|---|---|---|---|---|---|---|
| ihp-sg13g2 | slow | 96.681702 | 111.6315 | +15.46 % | 111.375 | 111.888 |
| ihp-sg13g2 | typical | 61.388491 | 71.5017 | +16.47 % | 71.3234 | 71.68 |
| ihp-sg13g2 | fast | 40.810349 | 47.71175 | +16.91 % | 47.4453 | 47.9782 |
| sky130A | slow | 137.505841 | 142.5395 | +3.66 % | 160.953 | 124.126 |
| sky130A | typical | 80.292901 | 73.21615 | -8.81 % | 88.9216 | 57.5107 |
| sky130A | fast | 54.347910 | 47.0551 | -13.42 % | 62.278 | 31.8322 |
| gf180mcuD | slow | 436.535845 | 251.4355 | -42.40 % | 292.913 | 209.958 |
| gf180mcuD | typical | 248.039413 | 144.7805 | -41.63 % | 169.13 | 120.431 |
| gf180mcuD | fast | 162.346916 | 97.00865 | -40.25 % | 114.06 | 79.9573 |

The chain's figure is the mean of a rising and a falling stage. The two differ by 0.5 to 1.1 percent of their mean in
ihp-sg13g2, 33.0 to 35.2 percent in gf180mcuD and 25.8, 42.9 and 64.7 percent in sky130A (slow, typical, fast): there
the figure is a delay that neither edge has.

## Running the tests

In the image, from the tree's root (on aibox, through the start gate):

    OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B -m unittest discover -s tools/profile/tests -v
    OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B tools/profile/tests/breaks.py --jobs 2

The first runs every test (those that read a kit need PDK_ROOT and fail, never skip, without it; the rest need no
kit). The second is the break harness; what it counts:
- **The baseline first.** The tests the chosen breaks are aimed at are run once on an unbroken copy of the tool, each
  selection (a test file, or the tests of it whose names hold a word) through `tests/pa_run.py`, which records what
  became of each test: passed, failed (an assertion of the test, unittest's failure), raised (anything else, unittest's
  error, a class's set-up included), skipped. Unless every selection holds at least one test and every test passed, no
  break is judged and the exit is 1.
- **Each break** changes one text of a copy of `liberty.py` or `write_profile.py` (the text must stand there once, or the
  break is void) and runs its aimed selections on that copy, in order. A selection stopped at its time limit (five
  times its baseline's time, at least 120 s) is a **time-out**. Otherwise its outcome, against its baseline: an
  **assertion** when a test that passed on the baseline now fails by its own assertion; else an **error** when a test
  raised (or the runner left no whole record); else **tests gone** when a test of the baseline did not run or was
  skipped; else **missed**. The break is **caught** only by an assertion: the selections are run until one gives it
  (with `--every`, all of them); a break that no selection catches by an assertion is counted by the first, in the
  order error, time-out, tests gone, missed, that any of its selections gave.
- **The count and the exit.** A line per break (each selection's outcome and the first tests that gave it), then
  "breaks: N tried: A caught by an assertion; not caught: E by an error only, T time-out, G tests gone, M missed, V
  void". Exit 0 only when every break is caught by an assertion; 1 otherwise. `--keep DIR` keeps each break's records.
  (Until the second round the harness counted any exit but 0 as a catch, an error alike: the verifier WPA's finding 7.)

Times on aibox (load is `/proc/loadavg`'s 1, 5 and 15 minute averages, printed beside each time):

| what | time | load at its end | run |
|---|---|---|---|
| the profile command, ihp-sg13g2 (three chains included) | 12.7 s | 1.35 1.94 2.15 | PA's r05 |
| the profile command, sky130A | 75.2 s | 2.80 2.22 2.23 | PA's r05 |
| the profile command, gf180mcuD | 10.1 s | 2.98 2.28 2.25 | PA's r05 |
| every test of the first round (38) | 256.9 s | 3.19 2.98 2.57 | PA's r05 |
| of which `test_every_table_at_every_kind_of_point` | 157.1 s | | PA's r05 |
| of which `test_input_capacitances` | 59.6 s | | PA's r05 |
| of which every other test | under 6.0 s each | | PA's r05 |
| one reading of a timing file (`Library(path)`): ihp-sg13g2, sky130A, gf180mcuD | 0.17 s; 1.25 to 1.28 s; 2.06 to 2.23 s | | PA's r03 |
| gate A's `check.py`, whole | 665 s | 4.40 4.25 3.50 | PA's r06 |
| every test of the second round (52) | 259.6 s ("Ran 52 tests in 259.632s") | 3.34 3.26 3.42 | PA2's r05 |
| `tests/breaks.py --jobs 2` (82 breaks, the baseline included), the baseline's selections: forms 21.0 s, kit tables 145.8 s and 59.2 s, `Chain` 9.3 s, `CommandRefusals` 0.3 s, `FixedPointBounds` 0.2 s, `LefForms` 0.2 s, `ProfileFigures` 20.8 s | 677 s (the clock printed before and after: 00:08:27 to 00:19:44 CET, 2026-12-15 there) | 3.16 3.29 3.37 | PA2's r05 |

## What each test holds

`tests/pa_second_reader.py` is the second reading the kit tests use: a reader of Liberty written another way from
`liberty.py` and sharing no code with it (it takes comments and continuations out of the text first, finds groups by
regular expressions and brace counting, and keeps every number as an exact `fractions.Fraction` from its decimal text,
so its units, axes and interpolation are exact). `tests/pa_common.py` holds the tests' own list of each kit's files
(written from the kits' directories, not taken from the tool) and the contract's corners.

`tests/test_kit_tables.py` (in the image):
- `test_every_table_at_every_kind_of_point`: in each kit's slow, typical and fast file (9 files), every one of the four
  tables (`cell_rise`, `cell_fall`, `rise_transition`, `fall_transition`) of the inverter's arc and of both arcs of the
  two-input NAND: 108 tables. At each table, these points, each set against the second reader: every grid point; the
  centre of every grid cell; every point halfway between two entries of one axis and on an entry of the other (both
  ways); each end of each axis exactly, the other coordinate inside; one float step inside each end; 30 points at
  random inside (a seed per table); and outside: one float step, 1 percent and far (twice the last, half the first)
  beyond each end of each axis, the other coordinate inside, and two points beyond both. Inside: the answer within
  1e-12 of the table's largest magnitude. Outside: `OutsideTableError`, whose message holds the cell, the table, each
  passed axis's variable, the value and the end within 1e-4, and, when one axis is passed, not the other's variable.
  At one point of each arc, the public `lookup()` gives what `Library.lookup` gives. Counts asserted: 108 tables.
- `test_input_capacitances`: the inverter's input and both NAND inputs in all 9 files (27), by `Library` and by
  `pin_capacitance_ff()`, each exactly the second reader's; the NAND's two inputs differ in every file.

`tests/test_forms.py` (needs no kit): the cases of the table "Legal Liberty the pinned files do not hold" above, on
small files written by the test. Most stand on one 3 by 3 table whose values at seven points are worked by hand in the
module's docstring (two on the grid's corners, one on an entry of one axis, four inside cells, two of them at
weights other than a half; "one on the grid's corners" stood here until the second round, WPA's finding 8), and at two
more points added in the second round (on a load entry between two slews, where the reader's shortcut for that case is
taken, and on an entry of both axes inside the grid), read in all four tables (each a multiple of the first) and three
arcs (the NAND's arc from B is A's plus 100 ps), and each also read by the second reader; and the outside cases: each
end of each axis passed by one float step, by 1 percent and far, and both at once, with the message checked as above;
the eight points at the ends answered with their hand values (asserted since the second round; until then only
answered), and one float step inside each end answered with the end's value, in all four tables of the NAND's arc from
B. `NotSquare` reads a 2 by 3 and a 3 by 2 table, both axis orders, at six hand points each. `OneAxisAndScalar` reads a
one-axis table at each end, one float step inside and beyond. `Refusals` holds the 27 refusals, the 6 texts that are
no Liberty and the table names outside the four, each a `LibertyError` and not an `OutsideTableError`, beside the
unchanged file read.

Who worked the hand values: the seven of `HAND` (the forms test's hand table) by PA, in the first round; those of
`HAND_PA2`, `ENDS`, `RECT_2x3` and `RECT_3x2` (test_forms.py) and of `SETTLED` and the stand-in kit's tables
(test_profile.py) by PA2, in the second; each working stands beside its values. No one else has worked them again.
The expected values of the other cases (`OneAxisAndScalar`'s, `MINI`'s, the two-name pin file's, `LefForms`'s
figures) have no working beside them: they were written by PA in the first round (commit 62c44a9) and, some of
`OneAxisAndScalar`'s, by PA2 in the second (7919516); which is whose the history shows, not this README.

Every call of the tool that must answer is made in the tests through `pa_common.must`, but two in `Chain` (its
reading of the inverter's pins, `tests/test_profile.py:332`, and its call of `chain_body`, :389, made directly), and
every refusal through `pa_common.must_refuse`: an exception where an answer is due, or an exception of the wrong class,
fails an assertion of the test, not an error (so a break that makes the tool raise is caught by an assertion; see the
breaks).

`tests/test_profile.py` (in the image):
- `ProfileFigures`, on `build(kit, chain=False)` for each kit: the corners are the contract's and each file's header
  says them (second reader); the five files are the tests' own list, each with its hash recomputed and the manifest's;
  the reference inverter is `sim/kits.py`'s cell and its input capacitance is the second reader's, exactly;
  `gate_delay_ps` at each corner is the second reader's own fixed point (from the smallest slew entry) within 1e-9;
  every routing layer of each LEF, every figure, against a line-by-line reading of the LEF and the line the source
  cites; the first metal has the three figures check 7 reads; the devices' models are the netlist's; the JSON loads with
  `spec/profile.py` and names no path of the machine; the committed `profiles/<kit>.json` is build()'s in every key
  but `chain_delay_ps`, in the command's order and format, with `chain_delay_ps` at the three corners.
- `Chain`: the deck at three scales (T 50, 61.388..., 436.53... ps) against the README's chain, its 117 instance lines
  each as `sim/kits.py`'s `inverter()` writes it for the nodes the README names, the supplies, the edge, the time step
  and stop, the eight measurements with their edges and half the supply, the control block with no `run`; the figure
  from the measurements with `sim/spice.py` standing in (mean of stages 5 and 6 in ps, every stage needed, the corner
  passed, the cells included, a name per run); the settledness of the note (`settled_pct`) from three sets of stand-in
  measurements, each making another of stages 3, 7 and 4 the farthest (`SETTLED`; until the second round it was not
  asserted, and only gate check 4c saw WPA's break WPA-B3); `main()` with the runner standing in: the same bytes twice,
  a file the loader takes, `chain_delay_ps` at the three corners, and exit 1 or 2 with no file for an unknown kit,
  missing arguments and no PDK_ROOT.
- `LefForms`: a small LEF with a PROPERTYDEFINITIONS block, a commented SPACING, a SPACING with more words, a quoted
  property holding `;` over two lines, a statement over two lines, a cut layer, a VIA and a NONDEFAULTRULE naming
  layers; the units taken (`RESISTANCE OHMS 1`, a `UNITS` block with neither line, no `UNITS` block); and nine
  refusals (a quote never closed, a figure twice with two values, no END, capacitance at a factor not 1, a routing
  layer twice, no routing layer, and since the second round resistance at a factor not 1, capacitance not in
  picofarads, resistance not in ohms).
- `FixedPointBounds` (no kit): the fixed point on stand-in tables, at the stop rule's bound (a move of exactly 1e-12
  of the larger slew stops; the next float above it takes another turn) and at the limit (10000 turns answer, 10001
  are refused).
- `CommandRefusals` (no kit): a stand-in kit of three small timing files, the LEF above and a netlist of one inverter,
  built whole (gate delay 37.0 ps at each corner, worked in the class's docstring); then each of eleven changes to its
  timing files refused (supply and temperature not the contract's, each threshold not 50, pins that differ, two
  inputs); `main()` exits 1 and writes nothing on a refusal, and lets another exception out, writing nothing; a chain
  without all three corners refused (`whole_chain`); the devices chosen by bulk when the models' names say otherwise.

`tests/breaks.py` holds the breaks: each a change to a copy of the tool, the tests aimed at it, and its verdict, judged
as "Running the tests" says (a catch is a failed assertion only). Counts: 82 breaks, 47 of `liberty.py` (L01 to L45,
WPA-B1, WPA-B2) and 35 of `write_profile.py` (W01 to W34, WPA-B3). The first round's 61 (L01 to L38, W01 to W23) are
PA's; L39 to L45 and W24 to W34 are PA2's, each at a rule the second round gave a test (the rows of `values`, the
table name, the units s, ms, fs and none, an index line taken from the template alone, the command's refusals, the
fixed point's bound and limit, the devices' bulk, the LEF's resistance unit); WPA-B1, WPA-B2 and WPA-B3 are the
verifier WPA's three, made again here. Two of PA's were re-aimed in the second round because the code under them
changed: L37 (too many values) now breaks the rows check that replaced the count check, and W23 (the chain not
written) the line that now calls `whole_chain`.

What changed in what the breaks show. Run on the first round's tests with the second round's harness (PA2's r01, the
tool of b37a622), 42 of the 61 were caught by an assertion and 19 only by an error (L01, L09 to L12, L18 to L23, L29,
L33, L34, W16, W19 to W21, W23: a call that should have answered raised, or in L29 a refusal was raised as another
class, and no assertion judged it); the verifier
WPA's own count, by the first failing test alone, was 21, these and L05 and L06, which the kit-table test catches by
an assertion when it is run after the forms test. Since the second round every call of the tool that must answer goes
through `pa_common.must` and every refusal through `pa_common.must_refuse`, so such a raise fails an assertion. WPA's
three breaks passed the first round's tests, but for the kit-table test's catch of WPA-B1, and only gate check 4c saw
WPA-B3 (WPA's report, its finding 6 and its table of breaks; not run again by PA2 on the first round's tests); each
now has a case: WPA-B1 the hand point (35, 3) on a load entry between two slews, WPA-B2 the tables that are not
square, WPA-B3 the settledness asserted. In the table, a selection "not run" is one the harness did not reach because
an earlier selection had caught the break by an assertion. The table is PA2's r05 (aibox, 2026-12-14, `breaks.py
--jobs 2`, on this round's tree as committed but for this README's breaks part and times, which r05's output gave):
"breaks: 82 tried: 82 caught by an assertion; not caught: 0 by an error only, 0 time-out, 0 tests gone, 0 missed, 0
void". The table's rows were written from r05's output by a script of PA2's (`breaks_table.py`) that is not in the
tree; the verifier WPA2 set them against r05's own table and its own run r02 (all 82 agree where r05 ran).

Of the 82, 22 are caught only because `pa_common.must` or `must_refuse`, or the kit-table test's own list, turns an
exception of the tool into a failed assertion: L01, L05, L06, L09 to L12, L18 to L23, L33, L34, L44, L45, W16, W19 to
W21 and WPA-B2. In 21 of them the tool raises its own refusal where an answer is due (`OutsideTableError` 8,
`LibertyError` 9, `ProfileFault` 4), in WPA-B2 an `IndexError`; no assertion on a value judges them (the verifier
WPA2's reading of the records of PA2's r06 and of its own run r02, with `--every`). The kit-table test misses L01 (the
axes taken in the file's order): in every table it reads, the template names the slew first, so the file's order is
the template's; only `tests/test_forms.py` (and the gate's check 3b, which exchanges one table's axes) can see that
break (the first round's r08; again WPA2's r02, "test_every_table missed").

| break | file | what it breaks | aimed at | r05: the kind each aimed selection gave, in order | verdict |
|---|---|---|---|---|---|
| L01 | liberty.py | the axes taken in the file's order, whatever the template says | forms, kit tables | forms: assertion; not run: kit tables | CAUGHT by an assertion |
| L02 | liberty.py | the template's index lines before the table's own | forms, kit tables | forms: assertion; not run: kit tables | CAUGHT by an assertion |
| L03 | liberty.py | a point below the first entry clamped to it | forms, kit tables | forms: assertion; not run: kit tables | CAUGHT by an assertion |
| L04 | liberty.py | a point above the last entry clamped to it | forms, kit tables | forms: assertion; not run: kit tables | CAUGHT by an assertion |
| L05 | liberty.py | the first entry itself refused | forms, kit tables | forms: assertion; not run: kit tables | CAUGHT by an assertion |
| L06 | liberty.py | the last entry itself refused | forms, kit tables | forms: assertion; not run: kit tables | CAUGHT by an assertion |
| L07 | liberty.py | a point a hair above the last entry extrapolated | forms, kit tables | forms: assertion; not run: kit tables | CAUGHT by an assertion |
| L08 | liberty.py | a point a hair below the first entry extrapolated | forms, kit tables | forms: assertion; not run: kit tables | CAUGHT by an assertion |
| L09 | liberty.py | the time unit taken as 1ns whatever the file says | forms | forms: assertion | CAUGHT by an assertion |
| L10 | liberty.py | the time unit's number ignored (10ps read as 1ps) | forms | forms: assertion | CAUGHT by an assertion |
| L11 | liberty.py | the capacitance unit taken as 1 pF whatever the file says | forms | forms: assertion | CAUGHT by an assertion |
| L12 | liberty.py | the capacitance unit's number ignored | forms | forms: assertion | CAUGHT by an assertion |
| L13 | liberty.py | the cell's first pin group, whatever pin is asked | forms, kit capacitances | forms: assertion; not run: kit capacitances | CAUGHT by an assertion |
| L14 | liberty.py | the arc's related pin not read | forms, kit tables | forms: assertion; not run: kit tables | CAUGHT by an assertion |
| L15 | liberty.py | the first of several arcs, conditions not read | forms | forms: assertion | CAUGHT by an assertion |
| L16 | liberty.py | a wrong weight in the bilinear sum | forms, kit tables | forms: assertion; not run: kit tables | CAUGHT by an assertion |
| L17 | liberty.py | the grid cell one below the right one | forms, kit tables | forms: assertion; not run: kit tables | CAUGHT by an assertion |
| L18 | liberty.py | a backslash ending a line not read as a continuation | forms, kit tables | forms: assertion; not run: kit tables | CAUGHT by an assertion |
| L19 | liberty.py | a backslash-newline inside a quoted string kept | forms | forms: assertion | CAUGHT by an assertion |
| L20 | liberty.py | a continued line counted as a new line, ending a value | forms | forms: assertion | CAUGHT by an assertion |
| L21 | liberty.py | comments other than /**/ not skipped | forms | forms: assertion | CAUGHT by an assertion |
| L22 | liberty.py | braces inside comments counted | forms | forms: assertion | CAUGHT by an assertion |
| L23 | liberty.py | gzip known by the file's name, not its bytes | forms | forms: assertion | CAUGHT by an assertion |
| L24 | liberty.py | the outside message names both axes | forms, kit tables | forms: assertion; not run: kit tables | CAUGHT by an assertion |
| L25 | liberty.py | the outside message gives the end in ns or pF | forms, kit tables | forms: assertion; not run: kit tables | CAUGHT by an assertion |
| L26 | liberty.py | the outside message gives the value rounded to a whole number | forms, kit tables | forms: assertion; not run: kit tables | CAUGHT by an assertion |
| L27 | liberty.py | the outside message without the cell's name | forms, kit tables | forms: assertion; not run: kit tables | CAUGHT by an assertion |
| L28 | liberty.py | the outside message without the table's name | forms, kit tables | forms: assertion; not run: kit tables | CAUGHT by an assertion |
| L29 | liberty.py | a point outside raised as another error | forms, kit tables | forms: assertion; not run: kit tables | CAUGHT by an assertion |
| L30 | liberty.py | a one-axis table read at the entry below the point | forms | forms: assertion | CAUGHT by an assertion |
| L31 | liberty.py | a scalar table answered with zero | forms | forms: assertion | CAUGHT by an assertion |
| L32 | liberty.py | a point that is not a number let through | forms | forms: assertion | CAUGHT by an assertion |
| L33 | liberty.py | a related_pin of two names read as one | forms | forms: assertion | CAUGHT by an assertion |
| L34 | liberty.py | a pin group's names after the first not read | forms | forms: assertion | CAUGHT by an assertion |
| L35 | liberty.py | a template defined twice taken | forms | forms: assertion | CAUGHT by an assertion |
| L36 | liberty.py | an axis with an entry twice taken | forms | forms: assertion | CAUGHT by an assertion |
| L37 | liberty.py | a table with too many values taken | forms | forms: assertion | CAUGHT by an assertion |
| L38 | liberty.py | a pin's capacitance taken as pF whatever the file says | forms | forms: assertion | CAUGHT by an assertion |
| L39 | liberty.py | rows of unequal length taken when the total is right (round 1's rule; WPA's finding 5) | forms | forms: assertion | CAUGHT by an assertion |
| L40 | liberty.py | a table name outside the four read (WPA's finding 12) | forms | forms: assertion | CAUGHT by an assertion |
| L41 | liberty.py | 1 ms taken as 1e8 ps (the planted fault of WPA's finding 1) | forms | forms: assertion | CAUGHT by an assertion |
| L42 | liberty.py | 1 s taken as 1e9 ps | forms | forms: assertion | CAUGHT by an assertion |
| L43 | liberty.py | 1 fs taken as 1e3 ps | forms | forms: assertion | CAUGHT by an assertion |
| L44 | liberty.py | a library with no time_unit read in ps, not ns | forms | forms: assertion | CAUGHT by an assertion |
| L45 | liberty.py | the template's index lines taken only for a table with no index line of its own (WPA's T6 row 4) | forms | forms: assertion | CAUGHT by an assertion |
| WPA-B1 | liberty.py | the two weights of the shortcut for a point on a load entry exchanged (WPA's break, finding 6) | forms, kit tables | forms: assertion; not run: kit tables | CAUGHT by an assertion |
| WPA-B2 | liberty.py | the rows cut by the first axis's length (WPA's break, finding 6) | forms, kit tables | forms: assertion; not run: kit tables | CAUGHT by an assertion |
| W01 | write_profile.py | the delay's rising arc read at the rising slew | profile figures | profile figures: assertion | CAUGHT by an assertion |
| W02 | write_profile.py | a fanout of three | profile figures | profile figures: assertion | CAUGHT by an assertion |
| W03 | write_profile.py | the slews iterated once only | profile figures | profile figures: assertion | CAUGHT by an assertion |
| W04 | write_profile.py | the input capacitance from the typical file | profile figures | profile figures: assertion | CAUGHT by an assertion |
| W05 | write_profile.py | IHP's fast corner at the typical process section | profile figures | profile figures: assertion | CAUGHT by an assertion |
| W06 | write_profile.py | the core supply from the slow corner | profile figures | profile figures: assertion | CAUGHT by an assertion |
| W07 | write_profile.py | the area capacitance scaled by 1e3, not 1e6 | LEF forms, profile figures | LEF forms: assertion; not run: profile figures | CAUGHT by an assertion |
| W08 | write_profile.py | the thickness read from WIDTH | LEF forms, profile figures | LEF forms: assertion; not run: profile figures | CAUGHT by an assertion |
| W09 | write_profile.py | the LEF listed with the netlist's hash | profile figures | profile figures: assertion | CAUGHT by an assertion |
| W10 | write_profile.py | two copies on each node, not three | chain | chain: assertion | CAUGHT by an assertion |
| W11 | write_profile.py | the edge from 4T to 6T | chain | chain: assertion | CAUGHT by an assertion |
| W12 | write_profile.py | a time step of T/20 | chain | chain: assertion | CAUGHT by an assertion |
| W13 | write_profile.py | each stage's edges the other way round | chain | chain: assertion | CAUGHT by an assertion |
| W14 | write_profile.py | stages 4 and 6 read for the figure | chain | chain: assertion | CAUGHT by an assertion |
| W15 | write_profile.py | the measurements read as ns | chain | chain: assertion | CAUGHT by an assertion |
| W16 | write_profile.py | a p-well pin taken as the supply | chain | chain: assertion | CAUGHT by an assertion |
| W17 | write_profile.py | the n- and p-channel models exchanged | profile figures | profile figures: assertion | CAUGHT by an assertion |
| W18 | write_profile.py | the working directory written into the profile | profile figures | profile figures: assertion | CAUGHT by an assertion |
| W19 | write_profile.py | the LEF's PROPERTYDEFINITIONS read as layers | LEF forms | LEF forms: assertion | CAUGHT by an assertion |
| W20 | write_profile.py | a quoted string in the LEF not kept whole | LEF forms | LEF forms: assertion | CAUGHT by an assertion |
| W21 | write_profile.py | a SPACING with more words read as the spacing | LEF forms | LEF forms: assertion | CAUGHT by an assertion |
| W22 | write_profile.py | the LEF's '#' comments read | LEF forms | LEF forms: assertion | CAUGHT by an assertion |
| W23 | write_profile.py | the chain simulated and not written (the fault PA's r04 found, made again) | chain | chain: assertion | CAUGHT by an assertion |
| W24 | write_profile.py | a header whose supply or temperature is not the contract's taken | command refusals | command refusals: assertion | CAUGHT by an assertion |
| W25 | write_profile.py | a delay threshold not 50 taken | command refusals | command refusals: assertion | CAUGHT by an assertion |
| W26 | write_profile.py | pins that differ between a kit's files taken | command refusals | command refusals: assertion | CAUGHT by an assertion |
| W27 | write_profile.py | a cell of more than one input taken | command refusals | command refusals: assertion | CAUGHT by an assertion |
| W28 | write_profile.py | a chain missing a corner written | command refusals | command refusals: assertion | CAUGHT by an assertion |
| W29 | write_profile.py | the stop rule's bound itself not taken as still (< for <=) | fixed point bounds, profile figures | fixed point bounds: assertion; not run: profile figures | CAUGHT by an assertion |
| W30 | write_profile.py | a turn more than the limit allowed | fixed point bounds | fixed point bounds: assertion | CAUGHT by an assertion |
| W31 | write_profile.py | every exception caught by the command and told as a refusal | command refusals | command refusals: assertion | CAUGHT by an assertion |
| W32 | write_profile.py | a device's side read from its source, not its bulk | command refusals, profile figures | command refusals: assertion; not run: profile figures | CAUGHT by an assertion |
| W33 | write_profile.py | the LEF's resistance unit not read | LEF forms | LEF forms: assertion | CAUGHT by an assertion |
| W34 | write_profile.py | the stop rule against the smaller slew | fixed point bounds, profile figures | fixed point bounds: assertion; not run: profile figures | CAUGHT by an assertion |
| WPA-B3 | write_profile.py | the settledness from stage 8, not 7 (WPA's break; round 1: only gate A's check 4c saw it) | chain | chain: assertion | CAUGHT by an assertion |

## What nothing holds

- **The simulated chain figures.** No test of this tool runs ngspice: `Chain` holds the deck's text and the arithmetic
  on measurements that a stand-in gives. The numbers in `chain_delay_ps` are held only by the gate's check 6 (the gate's
  own chain within 1.0 percent) and check 4c (the committed file is what the command writes). A fault in `sim/spice.py`,
  in the kit's model lines or in `sim/kits.py`'s pin order is shared by both chains and seen by neither. The note's
  "within N percent" of stages 3, 4 and 7 is printed, not judged against any bound; its arithmetic is held by `Chain`
  on stand-in measurements, its simulated figures only by check 4c.
- **gf180mcuD's chain figure is not the kit's speed** (above): nothing in the profile's numbers marks it, only its
  notes.
- **The second reader is the same writer's.** `tests/pa_second_reader.py` was written by PA the same day as `liberty.py`,
  from the same reading of the format; it shares no code, but a misreading of Liberty that both make (which index the
  rows run over, what a unit means, which arc is the contract's) agrees with itself and no kit test sees it. PA2
  changed both in the second round to take each quoted string of `values` as a row (the same rule, written in each).
  The gate's `libref.py` reads the rows the same way (each quoted string a row, `gate/libref.py:103`), so on that rule
  its checks are no outside reading either.
  What sets this reader against an outside reading is the gate: check 1d (the lead's hand lookups at seven points of
  each kit's slow file) and checks 1c, 3a, 3b and 5 (the gate's own reader, `libref.py`); check 2 holds the refusals to
  the gate's quoted ends and uses no reader ("check 2 (the gate's own reader)" stood here until the second round,
  WPA's finding 4). Each kit's typical and fast files meet an outside reading only through check 5, by way of the fixed
  point (the verifier WPA's reading of the gate, its limit b1; PA2 read checks 3a and 3b, not the others, for this).
  The seven values of `tests/test_forms.py`'s hand table were worked by PA.
- **Cells other than the inverter and the two-input NAND.** The reader reads any cell's tables, and the kit tests read
  only these two (as the gate's own README says of its checks: its "cells other than the reference inverter and the
  two-input NAND"). Tables other than the four delay and slew tables (constraint, power, `ccs`) are refused by name
  (since the second round; before it they were read, and never tested).
- **A one-axis table's other coordinate** is not read: a load no table could hold passes, NaN included. A scalar table
  answers any point, NaN included. Both are what the reader does by design; a caller that wants the other coordinate
  checked has nothing here.
- **What gate A does not ask** (PA2's report and the verifier WPA2's reading of `gate/check.py`): check 2 asks each end
  at 1.01 and 0.99 times it and far beyond, never one float step beyond an end, nor the end itself; no check reads a
  table that is not square, or a point on a load entry between two slews; the gate runs no test and no break of this
  tool.
- **Cases the tests lack** (the verifier WPA2's reading, and its breaks WB1, WB2 and WB4 to WB6, each caught by no
  test; the errors the lead planted in its copy touch none of the lines those breaks change): a timing file whose
  header gives a temperature below its corner's (`CommandRefusals`'s two temperature cases, -39.0 and 125.5, are above
  their corners; with `t > temp` for `t != temp` in `write_profile.py`'s header check every test passed, the lead's
  planter's trial of 2026-12-14); three corners with one name wrong for `whole_chain` (its cases all differ from three
  in number: WB2); the table-name refusal by a name that stands in the arc (WB1, above); a one-axis row of the wrong
  length, `values` given twice, text after the library group (WB4 to WB6, above). Each is owed.
- **The LEF figures.** Each is copied as the LEF states it; `test_metals_are_the_lefs` reads the LEF again line by line,
  a reading by the same writer, so a misreading of what a statement means (that a `SPACING` of one number is the layer's
  minimum spacing, that `RPERSQ` is the sheet resistance) is shared. Whether a figure is physically right is checked by
  nothing (gf180mcuD's first metal capacitance above). Statements other than the six read (`PITCH`, `OFFSET`,
  `SPACINGTABLE`, `ANTENNA...`, `MINWIDTH`, `AREA`, cut layers) are not carried and their absence is checked by nothing.
- **The strings.** `notes`, each quantity's `source` and `note`, and `written_by` are checked by nothing but the metals'
  source line (`test_metals_are_the_lefs`) and the absence of a machine path; a note that misstates its figure would
  pass.
- **The standing `confirmed`** of the input capacitance rests on check 1d passing for this reader; the profile cannot
  know whether it did, and says so in its note.
- **Other releases of the kits.** Everything above was run on the pinned files of `env/manifests/`. The forms of
  "What each kit's files hold" are those files' forms; a later release in another form is held only by
  `tests/test_forms.py`'s cases and by the refusals.
- **The breaks** (above) show that each listed change is caught by an assertion of the tests aimed at it; they are
  PA's list of faults, PA2's and the verifier WPA's three, and a fault not on it (one of the kind no test looks for) is
  shown by nothing. The harness changes only `liberty.py` and `write_profile.py`; a fault of the tests' own helpers
  (`pa_common.py`, `pa_second_reader.py`, `pa_run.py`) or of `breaks.py` is not broken by anything.
- **The tests need the image** for the kit tables, `ProfileFigures` and `Chain` (PDK_ROOT and the kits; they fail
  without them); `tests/test_forms.py`, `LefForms`, `FixedPointBounds` and `CommandRefusals` need no kit. All of them
  have been run only in the image.
- **What has been run on this tree, and read.** PA ran the tests, the breaks and gate A in the image on the first
  round's tree (PA's report and ledger tell those runs). PA2 ran the tests and the breaks on the second round's tree
  before it was committed (r02, then r05 on the tree as committed but for the README's breaks table and times) and
  the probe of how the command loads `liberty.py` (r03, r04); the runs on the commit that holds this README are told
  in PA2's report and ledger entries, not here, because they come after it. Neither writer ran the whole one command
  (`gates/run` with its tests), which is the lead's at the seam. The verifier WPA read the first round's tree
  (b37a622, as a copy with the lead's planted errors), and the verifier WPA2 the second round's (7919516, the same
  way). The lead's seam, the commit after it (0923370), mends this README and two docstrings of the tests from
  WPA2's findings; no verifier has read the seam (the verifiers' briefs, in the lead's working ledger, not in the
  tree). The parcel was merged into `main`, with parcels M and D, by e5b0dc6 (2026-12-16), with `tools/profile/`
  and `profiles/` as the seam left them; its message says that the serial whole run of its tree (`gates/run
  --controls --jobs 1`, in the image on aibox) passed.
- **Time.** A lookup reads its file afresh: the gate's checks start one process for each, and gf180mcuD's files take
  about two seconds a reading on aibox (above); a caller making many lookups should keep a `Library`. Why the command
  takes about 75 s on sky130A against about 10 to 13 s on the others (PA's r05, above) has not been measured, and nothing
  checks a reason for it (PA's report listed it as checked by nothing; this README did not say so until the second
  round).
