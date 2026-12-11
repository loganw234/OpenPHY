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
own compiled files under `calib/gate/__pycache__` before the guard's first hashing; the guard hashes those too.

The guard's line names what it guards and carries no count of files (round 6). A count moved with every file
added under `spec`, `sim`, `env` or `gates` by any parcel or seam step, and with the gate's own kept outputs under
`controls/`, so a kept run could not stay what the gate prints (WX3, finding 5; the lead measured the same at the
seam: 94 kept, 95 printed). No other line of a kept run carries a figure that changes without the gate's behaviour
changing: the kit files' count is `authority.json`'s, the ring's hashes are of files the manifest pins, the lines
are `spec/targets.json`'s and change the verdict when they change, and the run's time and Python's version are what
`gates/run`'s `steady()` masks. The test `KeptRuns` holds each kept run to what can be told without the extractor:
its header is its command in the table below; its draw lines are its seed's, as the gate prints them now; its
guard line is the gate's line now, with no count; no line counts files; the sizes in its (a) and (b) lines are its
seed's; its last two lines are the verdict and counts its PASS and FAIL lines give.
`NotOwned.test_the_guard_line_carries_no_count` runs the gate's guard and holds its line to the kept one (break
`count_back_in_the_guard_line`). What the extractor, FasterCap and the kit's files give, only the one command's
comparison sees.

Its last line is `GATE X: PASSED` (exit 0) or `GATE X: NOT PASSED` (exit 1). A part run with no `FAIL` line
ends `GATE X: part run (...), no verdict` and exits 1; a part run with a `FAIL` line ends `GATE X: NOT PASSED`
(exit 1), as a whole run does (round 8; WX7, finding 11). Lines start `PASS`, `FAIL` or `report`; one `FAIL` is
enough.

The gate takes a few minutes (see the kept runs' times). The ring's tie is not part of it: it is its own command,
`tie.py`, below. FasterCap is run with one thread (`OMP_NUM_THREADS=1`; it otherwise starts 12) and ngspice with
`set num_threads=1` in the gate's own `.control`; Magic is single-threaded.

Every pass line comes from `spec/targets.json` (`pass_lines.X`), each with what it rests on there, and from
nowhere else. The gate reads `pass_lines.X` whole before it runs anything (round 7; WX6, finding 7), and any of
the following stops it by name (`FAIL lines ...`, `GATE X: NOT PASSED`): a key it does not know (named); a needed
line that is absent, not a number, `true`, not finite, or not above 0 and below 100 (per cent); a number in the
file beyond a float's range (`1e999` is refused as the file is read, not loaded as infinity, and so is a whole
number of 309 digits or more: `strict.load_json`, which reads `authority.json` too, round 8);
`wire_against` other than "the kit's technology LEF"; `wire_against_by_kit` absent (it is not taken as "every kit
to the LEF": an empty object says that); `rests_on` without a reason, as text, for exactly the other keys; and
`sg13g2_metal2_over_metal1_af_um2` absent, not finite and positive, or not `authority.json`'s hand figure 67.2262
to the decimals the targets file writes it with, as written (round 8; WX7, finding 5): the reader keeps each
number's own text, so `67.2` holds it to 0.05, `67.20` to 0.005 (and is refused: 67.2262 is 0.026 from it), `67.0`
to 0.05, `67` (a whole number) to 0.5; a figure written with an exponent (`6.72e1`) has no decimals of its own and
is refused, and so are zero, a negative figure and `true`. The bound is half a unit of the last decimal written,
and the comparison is exact (round 10; WX9, finding 6): the figure's own text and the hand figure's text (its
shortest repr when it has none) are compared as decimals (`text_of`, Python's `decimal`), not as floats, so a
figure exactly at the bound is taken at any number of decimals, and one beyond it by any amount is refused. Cases:
`60.1` against 60.05 is taken (in floats the difference is 0.05 + 4.3e-15, which round 9 took only by a slack of
(1 + 1e-9), now gone); 60.0499999999 and 60.04999999 are refused; `67.2` against 67.25 is taken; WX9's pair, `60.1000000000`
against 60.10000000005, is taken, as is 60.09999999995, and 60.10000000006, 60.09999999994 and 60.100000000051 are
refused (tests `StrictBounds.test_the_plate_at_each_bound`, `test_decimals_as_written`; breaks `f_plate_tolerance_06`,
`c_decimals_by_repr`, `f9_slack_negative` (the bound itself refused), `f9_slack_removed` (floats again),
`f9_slack_widened`, `c10_hand_by_float`). The plate figure lives in two places;
the authority's is the one the gate compares with, and the reading holds the other to it. Which reference a kit's
wire is held to comes from `pass_lines.X.wire_against_by_kit`; the gate refuses by name a value there it does not
know (it knows `field_solve`), a kit it has no structures for, and a kit named for the field solve whose authority
gives no permittivities (`stack_for_field_solve`; only SG13G2 has one). Tests `LinesWhole`,
`NotOwned.test_targets_with_1e999`, `PassLines.test_refusals_of_the_lines`; breaks `f5_*`.

The file is guarded twice: by the registry's `pass_lines_sha256`, which `gates/run` checks, and by this reading.
What the reading does not hold: whether a line is the right width (any line above 0 and below 100 % is taken; the
widths are the plan's and the registry's, and `PassLines.test_lines_are_as_stated` holds today's), the truth of the
`rests_on` texts, and the plate figure beyond the decimals it is written with.

The kit files, their hashes and every hand figure with its arithmetic are in `authority.json`, and so is every
other number that can decide a verdict (`numbers`, below, "The numbers that decide").

An error the gate does not expect does not end in Python's traceback, whose last line could be any text: `main`
catches it and ends on a line of the gate's own, `FAIL gate an error the gate does not expect stopped it:
<type>: <text>`, the text cut to 400 characters and escaped, then `GATE X: NOT PASSED`, exit 1. The test
`test_an_unexpected_error_ends_on_the_gates_own_lines` gives it an error whose text carries `GATE X: PASSED`;
the break `main_unwrapped` shows the test fails without it.

The modules the gate loads before that catch are loaded inside it too (round 6; WX3, finding 6): its own
`doubling.py`, `fieldsolve.py`, `layout.py` and `strict.py`, and `spec/__init__.py` with `spec/extractors.py`, which
are not its own. One that is absent, cannot be parsed, or raises while it loads (even `SystemExit`) gives
`FAIL gate <file> could not be loaded (<type>: <text>)` and `GATE X: NOT PASSED`, exit 1, no traceback (class
`Modules`: each file absent, broken and raising, as its own process on a copy; the breaks `*_imported_outside` and
`load_failures_not_said`).

Nothing a parcel's process can write is on the gate's import path (round 8; WX7, own point 10). The gate puts
nothing on `sys.path`: with `python3 -I` the path is the interpreter's own (the standard library and the image's
site directories, none of them under the tree), and the gate's directory is not on it at all, so no file in the
tree is found by a name the gate or the standard library imports, at the start or late. The gate loads exactly
these files from the tree, each by its path (`check.load_file`: the file's source compiled and run as the module,
no search, no compiled file read), from the list written in `check.py` (`LOAD_FROM`, `OWN_FILES`):
`calib/gate/doubling.py`, `calib/gate/fieldsolve.py`, `calib/gate/layout.py`, `calib/gate/strict.py`, and from
outside its directory `spec/__init__.py` and `spec/extractors.py` (`spec` is given no search path, so nothing else
under `spec/` is found by name). `tie.py`, the lead's command and not a child of the gate, loads `check.py` the same
way and, through it, `sim/__init__.py`, `sim/kits.py` and `sim/spice.py`. The gate's own children are the tool
probes (`magic`, `FasterCap`, `ngspice`) and FasterCap in the field solve, none of them Python. At its start and
again before its last line the gate checks every module its process holds: each must have been loaded from
Python's own directories (`sys.path` as the interpreter gave it, outside the tree) or from a file of the list (or
be `check.py` itself); any other is `FAIL gate a module the gate's process holds was loaded from neither Python's
own directories nor the gate's list of files (...): <module> from <file>` and `GATE X: NOT PASSED` (tests
`ImportPath`: a module of a name the gate imports at its start (`doubling` at the tree's top, `spec` in the gate's
directory: before round 8 both were imported by name with the gate's directory and the tree's top at the front of
`sys.path`), one it imports late (`ctypes`, in `protect()`) and a standard-library one (`struct`, which `ctypes`
imports), a `sitecustomize.py` and a `.pth`, each written at the tree's top and in the gate's directory before the
gate starts, the gate run as its own process on a copy with `--only passed` (which reaches `protect()` and the last
line): none of their code runs, and each leaves a mark if it does; `SelfCheck`; breaks `a_path_back` and
`a_path_top_first` (the old loader, the tree on `sys.path` in either order), `a_tree_as_site`,
`a_self_check_start_off`, `a_self_check_end_off`, `a_foreign_modules_blind`). Python's own directories are the
absolute entries of `sys.path` as the interpreter gave it, outside the tree, each as given and as its real path (so
Debian's `/usr/lib/python3.12/sitecustomize.py`, a link to `/etc/python3.12/sitecustomize.py`, is Python's). What the check does not see: a
module loaded and then taken out of `sys.modules` before the check; what a C extension does when it loads (it is
listed by its file like any module, but its code is not read); a module with no file (built in, frozen, or a
namespace package); and what a flow does inside its own process. `sitecustomize.py` and `.pth` files are read only
at the interpreter's start, from the site directories, and `-I` keeps the tree out of those: the caller's command
line (`gates/run`'s, the README's) holds them, not `check.py`. Flows are the parcel's code and run in their own
processes by design: the gate holds against them what it reads before they start, the guard's hashes, the import
path and the check above, and its own `/proc` entry (below); it does not hold what they do in their own
processes.

Programs found by name (round 9; WX8, finding 4; round 10, WX9, findings 1 and 2). The gate starts three
programs of its own: `magic`, `FasterCap` and `ngspice` (`check.py` `PROGRAMS`); and what they start, they find by
name: `magic` in the image is a shell script whose first line is `#!/usr/bin/env bash`, which finds `bash` (and
then `uname` and `cut`) on `PATH`. WX9 showed that a flow of one run could plant a `bash` in `PATH`'s first entry
of the image's own shell (`/headless/.local/bin`, absent, in a directory the user can write) and that the next run's
`magic --version` probe started it before the gate had closed itself. So, in this order (`run`): the gate first
closes its own process (below), before it starts ANY program; then it looks at EVERY entry of `PATH`
(`path_faults`): an entry that is empty or relative (the working directory), or that this user can write or make,
as written or as resolved through links, is `FAIL gate PATH entry <entry> can be written or made by this user
(<what>) ...` or `FAIL gate PATH entry '<entry>' is not an absolute directory ...`; so is the interpreter the gate
and its flows run on (`sys.executable`), when its file or a directory above it can be written: `FAIL gate the
interpreter the gate and its flows run on, <path>, can be written by this user (<what>) ...`. Then it finds each of
the three programs once on `PATH` as an absolute path (`find_programs`): a program whose file, or any directory
above it, this user can write is `FAIL gate the program '<name>' the gate starts was found at <path>, and <what> is
writable by this user ...`, checked both where it was found (a link's own directory) and where it resolves; and
FasterCap not found, which the gate's own field solve starts, is `FAIL gate the program 'FasterCap' the gate's own
field solve starts was not found on PATH, so the gate does not go on` (it had been an error the gate did not
expect, at the solve; WX9 row L36). On any of these the gate starts nothing and ends `GATE X: NOT PASSED`. "Can
write" is the access check or ownership (`can_write`: a directory of the user's own at mode 555 counts, since the
user could make it writable, and so does one of root's that anyone can write, as `/tmp` and `/headless`), and the
root directory is the last one looked at. After that, every start of the three is by the absolute path found: the
version probes (`tool_versions`) and the field solve's FasterCap (`fieldsolve.solve`, which refuses a program that
is not an absolute path). Run 1 of round 10 (aibox, in the image, 2026-12-11 13:42 container time) planted `bash`,
`uname` and `cut` in `/headless/.local/bin` and a link `/headless/.local/gx10link` to it, and ran the gate
(`--only passed`) three ways: with the `PATH` `env/run` gives, the planted directory is not on it, no `PATH` FAIL
is printed and nothing planted ran (its mark file was never made); with `/headless/.local/bin` first, and with the
link first, the gate printed its header and the closed line, then `FAIL gate PATH entry ... can be written or made
by this user (the entry itself)`, then `GATE X: NOT PASSED` as its last line, started no program (no version line)
and nothing planted ran.

What gate X rests on in the seam, and what it holds itself. `env/run` (the seam's) sets a pinned `PATH` in the
image's shell, the image's own less `/headless/.local/bin` (`env/kits.json` "path"), and a pinned `PYTHONPATH`, and
`env/inside.py check`, which the one command runs once a run before the first gate that needs it, fails on a `PATH`
entry the user can write or make; run 1's `env/inside.py check` gave `ENVIRONMENT: as pinned`. Gate X does not rest
on either for its own starts: it looks at every entry of the `PATH` it is given itself, so a gate run outside
`env/run` with a `PATH` that can be written stops by name. What it rests on the seam for: the Python search path
its own modules and its flows' are loaded from (`PYTHONPATH`, and the relative name a `.pth` file of the image's
puts on every Python's search path, which `env/run` states and `env/inside.py check` refuses in the working
directory; the gate's own `foreign_modules` check, above, refuses a module loaded from elsewhere than the tree and
the image's Python directories); and what `tie.py`'s `ngspice` is: `tie.py` starts it through `sim/spice.py`, which
finds it once on the `PATH` of the moment it is loaded, refuses a run when its file or a directory above it, or an
entry of `PATH` ahead of the one it was found in, can be written, starts it by its absolute path, refuses
environment keys that name what the simulator or its loader would read, and writes the simulator's start-up file
itself at each run (`sim/spice.py`'s own text; not the gate's to hold, and not verified by this round).

The unit of the gate's check is an entry of `PATH`. What does the same harm and is not that unit, each a limit
of its own:
- An interpreter a started script names by a full path (`#!/usr/bin/env bash`, `/bin/sh`) is not looked at; in
  the image those paths are root's directories.
- A library the dynamic loader finds (`LD_LIBRARY_PATH`, `LD_PRELOAD`, the loader's cache) is not looked at by
  the gate; for the one command `env/inside.py check` refuses `LD_PRELOAD`, `LD_AUDIT` and an `LD_LIBRARY_PATH`
  entry the user can write or make.
- A file a started program reads by `HOME` is not looked at: `magic` reads `.magicrc` and `ngspice` `.spiceinit`
  from `/headless`, both mode 666 in the image (run 1), so a process of the parcel's could write either; the
  version probes read nothing the gate decides on, and `tie.py`'s `ngspice` gets the start-up file `sim/spice.py`
  writes.
- The found program's file is not hashed, nor looked at again before each start: it rests on its place being one
  this user cannot write, checked once before any flow.
- Under root every place is writable: the gate stops at its first `PATH` entry (the image runs as uid 1000).
Tests: `Programs9`, `Programs10` (`find_programs` with a link to `/bin/true` in a directory this user can write:
the FAIL names the link's directory; FasterCap not found; every kind of `PATH` entry; the interpreter; a directory
of the user's own at mode 555 and one of root's anyone can write; the root directory; the probes start only what
was found; a planted `bash` with a `PATH` whose first entry can be made, and one whose first entry is a link to
such a place: the gate is closed before it looks, stops by name and nothing planted runs),
`AuthorityNumbers.test_the_tool_probes_timeout` and `AuthorityNumbers.test_fastercap_timeout_and_halfwidth` (each
start by the path found). Breaks: `c9_found_not_checked`, `c9_not_stopped`, `c9_versions_by_name`,
`c9_solve_by_name`, `c9_solve_path_unheld`, `c9_resolved_half_dropped`, `c9_found_half_dropped`,
`wx9_found_not_resolved`, `wx9_versions_fall_back_to_name`, `wx9_only_own_files_count`, `a10_owner_not_counted`,
`a10_root_not_looked_at`, `a10_entries_not_looked_at`, `a10_entry_not_checked`, `a10_relative_entry_taken`,
`a10_empty_entry_taken`, `a10_interpreter_unchecked`, `a10_fastercap_absent_taken`, `a10_probes_before_the_check`,
`a10_check_before_closing`.

Every file the gate reads and does not own, and the test that holds it absent or wrong:

| File | Absent or wrong | Test |
|---|---|---|
| `spec/__init__.py`, `spec/extractors.py` | `FAIL gate ... could not be loaded`, NOT PASSED | `Modules.test_each_module_absent_or_broken` |
| `spec/targets.json` | `FAIL lines`, NOT PASSED | `NotOwned.test_targets_absent`, `test_targets_not_json`, `PassLines.test_refusals_of_the_lines` |
| `third_party/MANIFEST.json` | `FAIL inputs` by name, the gate goes on | `NotOwned.test_manifest_*` (absent, empty, not JSON, another form, without the entry) |
| the ring's netlist and table under `third_party/` | `FAIL inputs` by name; the ring part reports it | `NotOwned.test_ring_netlist_absent`, `test_ring_table_absent`, `test_ring_table_not_a_table` |
| `env/manifests/<kit>.txt` | `FAIL inputs` by name | `NotOwned.test_env_manifest_absent`, `test_env_manifest_without_the_entry` |
| the kit's files under `/foss/pdks` (`authority.json` `files`) | `FAIL inputs` by name (hash, or a figure that could not be read) | `NotOwned.test_kit_file_absent_is_named_and_the_gate_goes_on`, `MagicTerms` |
| the flow's `offers`, `files` and netlists, the ring's prediction | refused by name (the pair, or the ring part's report) | `Offers`, `Netlists`, `ExtractionFiles`, `ChangedFileControl.test_no_extraction_file_named`, `test_two_extraction_files_one_name` |
| `--passed` (`calib/passed.json`) | `FAIL passed` by name | `PassedFile` |
| everything under `spec`, `sim`, `env`, `gates` | hashed by the guard, not read; a change is `FAIL guard` | `Guard`, `Forged` |

No value a flow, a kit or the parcel writes stops the gate (round 7; WX6, finding 1: `1e309` in a netlist raised
`OverflowError` in the reader, so one value in a pair the parcel did not claim made a passing parcel NOT PASSED).
The mend is at the readers, not a wider catch: each reader turns every error its reading can raise into its own
named refusal, and the three catches (the first extraction, the control, the offers) still take only `FlowError`
and `strict.Refused`, so an error of the gate's own is still named as the gate's. Each reader of what another
wrote, what it can raise, and where that becomes a refusal:

| Reader | Reads | Can raise | Becomes |
|---|---|---|---|
| `strict.load_json` | `authority.json` (round 8), the flow's `offers`, `files`, the ring's prediction, `passed.json`, `spec/targets.json`, `third_party/MANIFEST.json` | `Refused` only: a repeated key, `NaN`/`Infinity`, a float beyond range (`1e309`), a whole number of more than 308 digits, either sign (so a 309-digit number a float could hold is refused too: `1` and 308 zeros is 1e308, below a float's 1.8e308; 308 digits are taken: `StrictBounds.test_whole_numbers_at_the_bound`, break `f_whole_bound_400`), not JSON, not UTF-8, unreadable, nested past Python's limit (`RecursionError`), a `MemoryError` | the pair's refusal; `FAIL passed`; `FAIL lines`; `FAIL inputs` (`read_not_owned_json`) |
| `strict.spice_value` | each R and C value | `ValueError` only: the number is `float()` of its own text, so `1e309` is infinity and `1e-400` is 0: unsigned both are refused as not positive and finite; signed (the published ring netlist's values) `1e309` is refused as not finite and a value written with a digit not 0 that `float()` takes to 0 (`1e-400`, `-1e-330`) as below a float's range, while one written as 0 (`0`, `0.0`, `-0`) is 0 (round 9; WX8, finding 6; `Bounds9.test_signed_values_below_a_floats_range`, break `d9_signed_underflow_taken`); a value nearer 0 than 2.2250738585072014e-308 (`sys.float_info.min`; a subnormal float, such as `4.9e-324`, whose reciprocal is infinity) is refused as not a normal number, that value itself taken and the float just below it, 2.225073858507201e-308, refused (round 8; WX7, finding 7; `Causes8`, `Bounds9.test_normal_min_itself_and_the_float_below`; breaks `d_subnormal_taken`, `f9_normal_min_inclusive`) | `Refused` with its line, in the readers below |
| `strict.read_rc_netlist` | the flow's netlists | `Refused` only (the file's lines by `_raw_lines`: unreadable or not UTF-8 is a `Refused`; so is a file of more bytes than `numbers.netlist_max_bytes`, by its size before it is read, or of more lines than `netlist_max_lines`, as it is read, and a `MemoryError`: round 8, E; `Sizes`, breaks `e_*`) | the pair's refusal (`FAIL`, or `report` when not claimed); in the control, `control could not go on: ... the flow was refused` |
| `strict.check_ring_netlist` | the ring's netlist (`tie.py`) | `Refused` only (a `.subckt` with no name is one, round 7) | `tie.py`'s refusal |
| `check.read_offers` | `offers.json` | `Refused` (`offers` and `not_offered` must be lists, round 7) | `FAIL extract the flow's offers` |
| `check.figures`, `cap`, `total` | the netlists' figures | `ValueError` by name (a capacitance or resistor path not there); `strict.effective_r` raises `Unsolved`, a `ValueError` by name, for a network joined to `a` of more nodes than `numbers.netlist_max_nodes` (before the solve), a pivot below 1e-12 of the network's largest conductance, or a result that is not finite and positive: it returns a finite positive number or none (round 8, D and E; `Causes8`, `Sizes`) | the pair's `FAIL`/`report`; in the control, `control could not go on` |
| `check.read_prediction` | the ring's prediction | `FlowError`, `Refused` | the ring part's report |
| `extractors._records` (spec's) | `passed.json`, after `strict.load_json` has read it whole | `ExtractorRefused` (read: on JSON `load_json` took, its checks raise nothing else) | `FAIL passed` by name |
| `check.grab`, `lef_layer` | the kit's files | `OSError`, `UnicodeDecodeError`, `ValueError` | `FAIL inputs <figure>: could not be read` (`take`) |
| `check.manifest_hash`, `third_party_listing`, `read_ring` | `env/manifests`, `third_party/` | `OSError`, `UnicodeDecodeError`, `KeyError`, `TypeError` | `FAIL inputs` by name |
| `doubling.scale_file`, `sha256` of a file `files.json` names | the kit's extraction files | `CannotDouble`, `OSError`, `UnicodeDecodeError` | `control could not go on: ...` by name |
| the arithmetic on what was read (`per_area`, sums) | figures already refused if not positive and finite | no exception: a sum can overflow to infinity and a difference can be `nan` | a per area not above zero and finite is refused by name (round 7, F7); every line of the control refuses a figure not above zero and finite by name before it divides; a `nan` meets no line |

What is left as "an error the gate does not expect", by design: an error in the gate's own code or its own work
(the field solve, its layouts, its own files under `build/`), named as the gate's, a FAIL whether or not the pair
is claimed. Tests `Readers` (each case above, and the lead's: `1e309` in an unclaimed pair is a report line and no
FAIL; in a claimed pair, that pair's FAIL naming the value), `Causes`; breaks `f1_*`.

## Each run draws its own structures and factors

Everything a flow is asked about was fixed and public until WX's table passed the whole gate (2026-12-10, finding
2): a flow that runs no extractor, answers each cell by its name with the gate's own reference figures, and doubles
its plate when handed `replace.json`. So each run now draws, from one seed (`authority.json` `draw`):

- the **factors** of the changed-file control, one for each kind of capacitance figure the copier tells apart
  (below). Each is 2.25 to 6.00 in whole hundredths, and any two are in a ratio of at least 5/4, held in whole
  numbers (4 x the larger >= 5 x the smaller, so 1.24 cannot pass by rounding). They are drawn smallest first, each
  uniformly over the values that leave room for the rest, and shuffled onto the kinds. The draw is therefore not
  uniform over the sets of five factors that meet these rules: each factor's spread depends on those drawn before
  it. This is the plan's
  "doubled", with the factors no longer known in advance and no longer one number (WX2, finding 4: with one
  factor, a flow could read that number off the copy and multiply what Magic gave on the kit's own file by it).
  Why these ends (round 6; the brief suggested 1.50 to 4.00): at a ratio of 5/4, a < b gives b/a - 1 >= 25 % and
  a/b - 1 <= -20 %, so no kind's factor is within the 10 % line of another's anywhere in the range (round 5's
  0.30 apart was not, at the top: WX3, finding 7). From 2.25, no factor is within the line of 1 (a kind left alone)
  or of 2 (WX's table's fixed doubling: 2 / 0.9 = 2.22); between 1.50 and 4.00 the second-smallest of five factors
  is always 1.875 to 2.05, within the line of 2. To 6.00: five factors need 2.25 x 1.25^4 = 5.49, and the rest is
  the draw's room.
  The range 2.25 to 6.00 and the ratio 5/4 are a line chosen in round 6 by GX6, after the results were seen: after
  WX3's cheats of round 5 (two factors 0.30 apart within the line; a flow by the perimeter kind alone meeting every
  line) and after GX6's Magic probes, and they were kept after the cheats' margins over seeds 0 to 99999 on both
  kits had been computed with them: another kind's factor at least 20.0 % from the line's centre, the wires
  answered by area, overlap, sideoverlap or sidewall at least 18.9, 12.8, 12.9, 12.9 %, one number at least 41.8 %,
  the mean 52.4 %, a kind left at 1 at least 46.7 %, WX3's perimeter flow 55.6 %; the wires answered by the
  perimeter kind alone met their lines at every draw. The brief had suggested 1.50 to 4.00; the lead took this
  range in its place, and the side structure held by the ratio of two copies (2026-12-10).
  The tests hold both ends and the ratio exactly (`Draw.test_factors_in_a_ratio_of_at_least_125`,
  `test_the_ratio_at_its_boundary`);
- for each kit, the **size of every structure** in whole microns: the large plate's side 60 to 140, the small
  plate's 20 to 50, the large Metal1 square's side 60 to 140, the small one's 20 to 50, the side structure 50 to
  200, the long wire 100 to 400, the wire 50 to 200, the pair 50 to 200. Widths and the pair's spacing stay at the
  kit's minimum (PLAN row X).

The kinds, as `doubling.py` tells them apart (both kits' Magic files hold only the "default" form of each word),
and, kind by kind, the structure whose figure it makes and the line of the changed-file control that holds it.
Every kind is held (round 6). Each "measured" is GX6's probe: Magic 8.3.706 through the passing stub on both kits,
each kind alone times 2 and all five at the draw's factors, at seeds 25, 101, 2026, 7, 1, 2 and 3 (the side) and
25, 101, 2026 (the rest); the figures are in GX4.md in the ledger, 2026-12-10.

| Kind | Magic's word | What it is | Held by | Measured |
|---|---|---|---|---|
| area | `defaultareacap` | a layer's area to the substrate | `sub_large`, `sub_small`: two squares of Metal1 alone over the substrate, per area (the two sizes take the edge out). Line: `control: Metal1 square to the substrate per area`, the area kind's factor. | the area kind alone x 2: per area x 2.0000, every other kind x 1.0000; at the draws' factors, the area kind's to four places |
| overlap | `defaultoverlap` | a layer's area to another layer under it | `plate_large`, `plate_small`: Metal2 over Metal1, per area. Line: `control: plate per area`, the overlap kind's factor. | the overlap kind's factor to four places; no other kind moves it |
| sideoverlap | `defaultsideoverlap` | a layer's edge to another layer beside or under it | `side`: a 2 um Metal2 strip beside a 20 um Metal1 plate that begins at the strip's edge in plan, so that the two nets meet only by the fringe from that edge. Line: `control: side, top-bot`, the first copy's figure over a **second copy's**, the sideoverlap kind's factor. | x 2.0000 with the sideoverlap kind alone x 2; but Magic 8.3.706 also spreads this fringe by the overlap kind's figure: the overlap kind alone x 2 moves it x 1.0695 (SG13G2) and x 1.0353 (sky130A), and at the draws' factors (seeds 25, 101, 2026, 7, 1, 2, 3 of this round's draw) it moved 4.0 to 11.8 % more than the sideoverlap kind's factor against the kit's own file. The second copy has every kind as the first but the sideoverlap kind at 1; the first over the second was the sideoverlap kind's factor to four places at all 7 seeds on both kits. |
| perimeter | `defaultperimeter` | a layer's edge to the substrate | `wire_c` and `wire_r`'s capacitance: 93 to 96 % of a minimum Metal1 wire in the file's own terms. Lines: `control: wire_c, capacitance on w` and `control: wire_r, its capacitance`, (f_area A + f_perimeter P) / (A + P). | the file's terms to four places (round 5 and 6) |
| sidewall | `defaultsidewall` | an edge to the facing edge of the same layer | `pair`: the coupling `p`-`n`. Line: `control: pair, coupling p-n`, the sidewall kind's factor. | the sidewall kind's factor to four places |

The squares' edge (the perimeter kind's, measured x 2.000 with the perimeter kind alone x 2) is not printed; the
side's first copy and second copy over the kit's own file are printed beside its line, no line. The plates' edge, which the per-area
arithmetic takes out, is the sideoverlap kind's with the same pull of the overlap kind, and is not held: the side
holds the sideoverlap kind without the overlap kind's area in it.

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
upper metal, labelled `top`, over a plate of the lower, `bot`, 5 um wider on every side. `sub_large` and
`sub_small`: a square of the lower metal alone, `top`, over the substrate. `side`: a 2 um strip of the upper metal,
`top`, beside a 20 um plate of the lower, `bot`, which begins at the strip's edge in plan (no overlap). `wire_r`: a minimum-width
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
removes their edge), the same for the two Metal1 squares' capacitance on `top`, the side's `top`-`bot`, the resistance between `a` and `b` by nodal analysis of the `R` cards, the wire's total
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
but not claimed gets the same checks as `report` lines, whatever is wrong with it (a refused netlist, a value
beyond a float's range, a missing value, a per area not above zero, an extraction file that is not the kit's, a
failed control): it is then `not passed`, and only a claim of it could fail the gate (so Magic on SG13G2 is always
run and reported, as the plan asks). Each of those paths has a test (classes `Unclaimed`, `Readers`, `PerArea`).
The one exception is an error in the gate's own code during the control: that is the gate's fault, not the
flow's, and is a FAIL named as such whether or not the pair is claimed (`Causes`).

| Check | What the gate does | Line | Where the line lives |
|---|---|---|---|
| inputs | The hash of every kit file the authority cites, in the image and in `env/manifests`; the ring's netlist and table against `third_party/MANIFEST.json`; every figure the authority says it read, read again, the four figures of `magic_terms` among them (round 6: each kit's `defaultareacap` and `defaultperimeter` for `allm1 metal1`, the first such line in the file, which is the default variant's; test `MagicTerms`, break `magic_terms_not_read_again`); the hand arithmetic redone on the worked example. A file the gate reads and does not own that is absent, empty, not JSON, of another form or without the entry is a `FAIL inputs` line naming the file and what is wrong, and the gate goes on to its verdict. For `spec/targets.json` it is `FAIL lines`, and the gate stops there with `GATE X: NOT PASSED` (class `NotOwned`, one test for each case). | Exact. | The gate's own. |
| solve | FasterCap 6.4.0 on the gate's own two-dimensional cross-section of SG13G2's stack. Self-checks: a round wire over a plane against its exact answer; the Metal2-over-Metal1 plate against the hand figure. Then the minimum Metal1 wire alone, and the pair, each at two refinements. | Self-checks within 2 %; the two refinements within 1 %. | `field_solve_selfcheck_within_percent`, `field_solve_settled_within_percent` |
| draw | The seed, each kind's factor, every structure's size, printed. | | `authority.json` `draw` |
| per area above zero | The plates' per area and the Metal1 squares' per area (two sizes, the edge taken out) must be above zero and finite: a per area of zero or below is no plate's, and is refused by name (`FAIL` on a claimed pair, `report` on one not claimed), before (a) and the control; the pair cannot pass, and the gate goes on to (b), (c), (d) and the control. An honest flow cannot give one: C(s) = a s^2 + 4 p s with a > 0 gives a per area of a whatever the edge p (round 7, F7; tests `PerArea`, break `f7_per_area_not_refused`). | Exact. | The gate's own. |
| (a) plate | Per area, from the two drawn plates, Metal2 over Metal1. SG13G2: against 8.8541878 x 4.1 / (0.96 - 0.42) = 67.226 aF/um^2 from `itf_typ`. sky130A: reported against the Magic file's 133.86 and against er 3.9, no line (the kit's files hold no permittivity). | 10 % | `spec/targets.json` `plate_within_percent` |
| (a) control, misread gap | SG13G2 only, the one kit with a line on (a): when its plate meets its line, the same comparison against 37.81 (the gap read as 0.96) must miss. sky130A has no line on (a) and so no such control. | the same | the same |
| (a) Magic on SG13G2 | Its plate as a ratio to the hand figure, whatever it is. | none, a report | the plan |
| (b) resistance | `a` to `b` of the long wire, against RPSQ x its drawn length / width (SG13G2 0.110 from `itf_typ`; sky130A 0.125 from `res_typical__cap_typical.spice`). | 10 % | `resistance_within_percent` |
| (c) wire | The wire's capacitance at its drawn length. SG13G2 (the kit's files give permittivities): against the gate's field solve x the length, with the LEF's figure beside it as a ratio, no line. sky130A: against the technology LEF's CPERSQDIST x area + EDGECAPACITANCE x perimeter. | SG13G2 10 % (`coupling_within_percent`); sky130A 10 % (`wire_within_percent`) | `pass_lines.X.wire_against_by_kit` (`ihp-sg13g2`: `field_solve`; a kit not named: the LEF). Holding SG13G2 to the field solve is a departure from the plan's row, made after the result was seen, and the owner's to overrule. |
| (d) coupling | SG13G2: `p`-`n` against the gate's field solve x the drawn length. sky130A: unchecked (no permittivity), so the best result there is `passed, coupling unchecked`. | 10 % | `coupling_within_percent` |
| extraction files | Each file the flow names must be one of the kit's own that the authority holds a hash for, and have that hash when the gate copies it. A file the gate holds no hash for is named in a line of the gate's, and its pair cannot pass (claimed, `FAIL`; not claimed, `report`); the changed-file control is then not run. | Exact. | `authority.json` `kits.<kit>.extraction_files` |
| changed-file control | The gate copies each extraction file with every capacitance figure times its kind's factor (and prints each kind's factor and how many figures of each word it changed), hands the copies in through `replace.json`, and extracts **every** structure again. It makes a second copy, every kind as in the first but the sideoverlap kind at 1, and extracts the side structure with it. Each held figure must move by what its own kinds give, one line each: the plate per area by the overlap kind's factor; the side's `top`-`bot`, first copy over second, by the sideoverlap kind's; the Metal1 square per area by the area kind's; the pair's coupling by the sidewall kind's; the wire's capacitance and the long wire's capacitance each by (f_area x A + f_perimeter x P) / (A + P), where A and P are the area and edge terms of that wire in the kit's file's own figures (`authority.json` `magic_terms`, with their lines; the gate prints the ratio it expected and its terms). The long wire's resistance must not move. The side against the kit's own file, and the pair's capacitance to everything but its partner, are reported, no line (below). A figure not above zero and finite, before or with the copies (a structure with no capacitance; a per area of zero or below), is a line of its own that says so, and that line fails; the control goes on to its other lines (round 7, F6). A control that cannot go on says why, by its true cause: `control could not go on: <the step>: the flow was refused: <why>` (the flow failed, timed out, or wrote a netlist the reader refuses), or the step's own refusal (a file it could not read, two files of one name, none named); anything else is `an error the gate does not expect, in its own control (the gate's fault, not the flow's)`, a FAIL whether or not the pair is claimed (tests `Causes`, breaks `f6_*`, `wx6_zero_before_passes`). Round 5's "and on SG13G2 the plate must then also miss (a)" is gone: with the overlap kind's factor at 2.25 or more a plate that moved by it is always more than 10 % from the hand figure, so the check could not fail (WX3, finding 3). | each ratio within 10 % of what is expected; the resistance within 10 % of 1 | `doubled_ratio_within_percent` |
| expected pairs | Magic and KLayout-PEX on both kits: each offered or declared not offered with a reason. Magic on SG13G2 must be offered. | | `authority.json` |
| passed | `passed.json` read strictly and by `spec/extractors.py`, then held to the gate's findings in both directions: a claim the gate did not find, a result stronger or weaker than found, another version, or a finding with no record, each fail by name. At least one pair must pass. | Exact. | |
| ring | Below. | | |
| guard | Every file under `calib/gate` (its `controls/` and `__pycache__` included), `spec`, `sim`, `env`, `gates`, the ring's netlist and table under `third_party/` with `third_party/MANIFEST.json`, and the run's layouts, hashed before the parcel's first process and after its last. The line names what it guards and gives no count (above). | Unchanged. | |

The result of a pair: `passed` when (a) where it has a line, (b), (c) and (d) meet their lines, its extraction
files are the kit's own and both controls behave; `passed, coupling unchecked` when the same holds but (d) could
not be done; else `not passed`, with the checks it missed.

### The numbers that decide, besides the lines

Every other number that can decide a verdict is in `authority.json` `numbers`, each with its why and what was
measured beside it (round 7; WX6, finding 6). The gate reads them at its start (`numbers_of`), before anything is
run, and refuses the run by name (`FAIL lines`, NOT PASSED) if one is absent; if an entry is not an object of
exactly `value`, `why` and `measured`, or either text is blank or not text; if the value is `true` or `false`, not
a finite number, or, for a key whose kind is whole, not written as a whole number (`2.0` is refused for such a
key, decided in round 9: a whole number is written whole; a key of the other kind written whole, `30`, is taken as
`30.0`; `Bounds9.test_a_whole_number_key_written_as_a_float`, breaks `f9_int_key_float_taken`,
`f9_kind_not_applied`); if it is outside its range (the column below, both ends taken, written beside its kind in
`check.py` `NUMBER_KEYS`; round 8; WX7, finding 9); or if the block holds a key it does not use; and uses no other
(tests `AuthorityNumbers`, `NumberRanges`, `NineteenFigures`; breaks `f4_*`, one for each place a number was typed,
`c_numbers_*`, `f_numbers_*`). The ranges are the gate-writer's choice (GX8's), typed in `check.py`, and rest on
nothing measured: each is a bound on what the number may be set to without editing the code, wide around the
value chosen, and held only by the registry's hash of this directory (round 9; WX8, smaller points). In words:
the three process timeouts 1 s to 86400 s (a day) and the tool probe's 1 s to 3600 s (an hour) are round bounds of
a wait; `figures_as_read_relative` 1e-15 to 1e-6 lies between a float's last bits and a part per million;
`hand_arithmetic_relative` 1e-9 to 1e-2 lies between a figure's last written place and one per cent;
`field_solve_halfwidth_um` 5 to 1000 um is from a little wider than the structures to far wider than any of them;
the three netlist limits (1000 to 10^9 bytes, 10 to 10^7 lines, 3 to 5000 nodes) run from a size no extraction of
the gate's structures is under to one past which the gate's memory or time is not held. Times are of aibox in the image, 2026-12-10 about 13:10, a machine
loaded by other agents' runs, through GX7's probe of the passing control at seed 25 (`ledger`, GX4.md):

| Number | Value (range taken) | What it fails | Measured beside it |
|---|---|---|---|
| `flow_process_timeout_s` | 1200 s (1 to 86400) | One process of the flow (offers, files, one structure's extraction) past it is stopped and its pair refused (`did not finish in 1200 s`): a correct flow that is slower fails, `FAIL` if claimed. | the longest of the passing stub's 37 processes 0.77 s (Magic, sky130A's large plate with the copies); its 34 extractions 21.8 s together |
| `ring_process_timeout_s` | 600 s (1 to 86400) | The ring's `predict` past it is refused; the ring is a report, so no verdict turns on it, only what the report shows. | the stub `pass_ring.py` 0.11 s (it simulates nothing); a parcel's simulating `ring.py` not measured |
| `fastercap_timeout_s` | 900 s (1 to 86400) | One of the gate's own FasterCap solves past it stops the gate, "an error the gate does not expect", NOT PASSED: a correct parcel fails on a machine too slow for it. | 9 solves, 56.9 s together, the longest 25.25 s |
| `tool_probe_timeout_s` | 60 s (1 to 3600) | A tool's version probe past it prints the tool "not found"; no verdict of the gate's, but the header `gates/run --controls` compares with a kept run changes. | 0.02 s (magic), 0.00 s (FasterCap), 0.01 s (ngspice) |
| `figures_as_read_relative` | 1e-12 (1e-15 to 1e-6) | Each of the 19 figures the authority says it read must be the file's within this part (of the larger of 1 and the figure): wider would let a misstated figure pass part `inputs`. | every one equal, difference 0 |
| `hand_arithmetic_relative` | 1e-4 (1e-9 to 1e-2) | Each of the 7 hand figures must be the gate's arithmetic from the figures as read within this part. | 0 to 2.99e-05; the largest is sky130A's er 3.9 plate (127.8938, written 127.89) |
| `netlist_max_bytes` | 1000000 (1000 to 10^9) | A netlist of the flow's larger than this is refused by name, by its size, before it is read (round 8, E); a claimed pair fails. | GX8's probe (aibox, 2026-12-10 20:08): 19999 lines, 466623 bytes read in 0.32 s; the controls' netlists are far below it |
| `netlist_max_lines` | 20000 (10 to 10^7) | A netlist of more lines is refused by name as it is read. | the same probe |
| `netlist_max_nodes` | 1000 (3 to 5000) | `wire_r`'s resistor network joined to `a` with more nodes is refused by name before the solve, which is dense and grows as the cube of the nodes. | complete graphs of 50, 100, 200 and 400 nodes in 0.04, 0.39, 2.46 and 22.01 s (so about 340 s at 1000, at worst); chains of 200 and 2000 resistors in 0.04 and 5.44 s |
| `field_solve_halfwidth_um` | 30 um (5 to 1000) | The width of the gate's 2-D solve, -30 to +30 um; SG13G2's (c) and (d) are held to what it gives. | run at 20, 30 and 40 um (GX7's probe, part solve alone): the wire 84.7009, 84.7502, 84.7716 aF/um and the pair 127.5824, 127.5849, 127.4869 aF/um, so 20 and 40 move the wire by -0.058 % and +0.025 % and the pair by -0.002 % and -0.077 % from 30, against lines of 10 %; every self-check passed at all three (the plate 67.75, 67.67, 67.73 against 67.23). |

Numbers typed in the code (round 8; WX7, common point 2). A search of `check.py` and `strict.py` with Python's
own parser for every literal number found 43 distinct numbers in `check.py` and 22 in `strict.py`; most are units
(1e12, 1e18, the SPICE suffixes), lengths at which text is cut (40, 60, 80, 100, 160, 200, 300, 400, 2000), counts
and indices. Those that can decide a FAIL, and are not in `authority.json`: each range of `NUMBER_KEYS` (above);
a pass line must be above 0 and below 100 (per cent); the plate figure's bound, 0.5 x 10^-d, compared exactly (above);
an extractor's or kit's name at most 40 characters, a version at most 80, a reason at most 300; the resistance with
the copies must be its figure before, so 1 (the plan's); `strict.py`'s 308 digits of a whole number, the least
normal float (`sys.float_info.min`, 2.2e-308) below which a value is refused, and the pivot of the resistor solve,
1e-12 of the network's largest conductance (`PIVOT_RELATIVE`), below which the network is refused as one the solve
cannot hold to its tolerance (a network whose conductances span more than 1e12 can be refused so though a solve in
exact arithmetic would give it: a series of 1 and 2e12 ohm is refused, one of 1 and 5e11 ohm is solved to within
1e-4 and one of 1 and 1e6 ohm to within 1e-9; round 9, `Bounds9.test_the_pivot_on_both_sides`, breaks
`f9_pivot_1e100`, `f9_pivot_1e3`; a resistor is joined both ways whichever node it names first,
`Bounds9.test_a_resistor_written_the_other_way`, break `f9_near_one_direction`); `END_WAIT_S`, 10 s, the time the gate waits for a process group it ended to be
gone (below), past which a FAIL line names what still runs; and the 0.05 s between its rounds of signals in that
wait (`end_group`). The ring's predicted periods must be above 0 and below
1 us (`read_prediction`); the ring is a report, so that bound decides no verdict, and no closer bound is held.

Why the changed-file control holds the terms it holds. The real extractor was run first, before the gate held
anything. GX5 (round 5) ran Magic 8.3.706 through the passing stub on both kits at seeds 25, 101 and 2026 of round
5's draw, each kind scaled by its own factor and every structure extracted with the kit's own file and with the
copy; GX6 (round 6) did the same for the Metal1 squares and the side structure, and each kind alone times 2 (the
probes are not in this tree; the figures are in GX4.md in the ledger, 2026-12-10). Round 5's figures, beside what
the gate expects:

| Seed (round 5's draw): factors (area, overlap, perimeter, sideoverlap, sidewall) | Kit | Plate per area (overlap) | Coupling (sidewall) | `wire_c`: Magic / file terms | `wire_r` C: Magic / file terms | R | Pair to the rest: Magic / a lone wire's terms |
|---|---|---|---|---|---|---|---|
| 25: 2.99, 2.36, 2.66, 2.04, 1.62 | SG13G2 | 2.3600 | 1.6200 | 2.6818 / 2.6818 | 2.6818 / 2.6818 | 1.000000 | 3.0225 / 2.6818 |
| | sky130A | 2.3600 | 1.6200 | 2.6740 / 2.6740 | 2.6741 / 2.6740 | 1.000000 | 2.8952 / 2.6740 |
| 101: 2.69, 1.56, 1.98, 2.37, 3.00 | SG13G2 | 1.5600 | 3.0000 | 2.0269 / 2.0269 | 2.0269 / 2.0269 | 1.000000 | 2.2698 / 2.0269 |
| | sky130A | 1.5600 | 3.0000 | 2.0102 / 2.0102 | 2.0102 / 2.0102 | 1.000000 | 2.1684 / 2.0102 |
| 2026: 3.00, 2.56, 2.26, 1.90, 1.53 | SG13G2 | 2.5600 | 1.5300 | 2.3089 / 2.3089 | 2.3089 / 2.3089 | 1.000000 | 2.6234 / 2.3089 |
| | sky130A | 2.5600 | 1.5300 | 2.2915 / 2.2915 | 2.2915 / 2.2915 | 1.000000 | 2.4967 / 2.2915 |

Round 6's, for the two new structures, first copy over the second for the side, at this round's draw:

| Seed: factors (area, overlap, perimeter, sideoverlap, sidewall) | Kit | Square per area (area) | Side, first / second copy (sideoverlap) | Side, first copy / kit's own file |
|---|---|---|---|---|
| 25: 4.73, 2.97, 5.99, 3.75, 2.37 | SG13G2 | 4.730 | 3.7500 | 4.0991 |
| | sky130A | 4.730 | 3.7500 | 3.9263 |
| 101: 4.80, 6.00, 3.84, 3.05, 2.43 | SG13G2 | | 3.0500 | 3.4097 |
| | sky130A | | 3.0500 | 3.2306 |
| 2026: 2.28, 2.95, 3.72, 4.72, 5.99 | SG13G2 | | 4.7200 | 5.1578 |
| | sky130A | | 4.7200 | 4.9412 |

(At seed 25 the square's figure is the gate's own run, `controls/pass.txt`, to the three places it prints. The
squares were also probed at seeds 25, 101 and 2026 of an earlier trial of this round's draw (1.50 to 4.00 at 5/4):
per area 3.1300 to 3.1303 against the area kind's 3.13, 3.1899 to 3.1901 against 3.19, and 1.5100 to 1.5101 against
1.51. The side was also probed at seeds 7, 1, 2 and 3 of this round's draw: first over second copy equal to the
sideoverlap kind's factor to four places on both kits.)

The plate, the side (first copy over second), the square, the coupling, both wires and the resistance follow the
file's own terms to four places, so each is held within 10 %. Two figures do not, and are reported, not held:
- The side against the kit's own file moved 4.0 to 11.8 % more than the sideoverlap kind's factor (seeds 25, 101,
  2026, 7, 1, 2, 3 of this round's draw): Magic 8.3.706 spreads that fringe by a rule that also reads the overlap
  kind's figure (the overlap kind alone times 2 moves it 6.95 % on SG13G2, 3.53 % on sky130A). Hence the second
  copy.
- The pair's capacitance to everything but its partner: Magic shields the facing edges' fringe by a rule of its
  own. Measured at seeds 25, 101 and 2026 of round 5's draw, it moved 7.9 to 13.6 % more than a lone wire's terms
  give (the table above); at seed 25 of this round's draw, 20.7 % (SG13G2) and 13.8 % (sky130A) more
  (`controls/pass.txt`). WX3 saw +1.3 % to +12.1 % at its seeds.
The resistance's band is the same 10 %: the file holds no resistance, so a real extractor's does not move, and a
flow that scales everything it returns moves it by 125 % or more.

How far each kind of cheating flow is from passing. By the gate's own draw, line and arithmetic, with each kit's
own terms (`magic_terms`) and the real extractor's answers as measured above, over seeds 0 to 99999 on both kits
(200000 draws; GX6's `sim6.py`, not in this tree, figures in the ledger):

| Flow | Draws at which it met every line | Its farthest line, at the draw where that is least |
|---|---|---|
| one held structure (plate, side, square, pair) answered with any other single kind's factor, the rest right | 0 | 20.0 % off |
| the wires answered with the area, overlap, sideoverlap or sidewall kind's factor | 0 | 12.8 % off |
| one number for everything, whichever kind's factor it is | 0 | 41.8 % off |
| the mean of the five kinds' factors | 0 | 52.4 % off |
| the real extractor with any one kind left at 1 | 0 | 46.7 % off |
| WX3's: the plates by the overlap kind, the pair by the sidewall kind, everything else by the perimeter kind | 0 | 55.6 % off |
| the wires answered with the perimeter kind's factor alone | 200000 | within the line at every draw (0.9 % or more off) |
| the wires with the area kind left at 1, the rest right (WX6's; GX7's count) | 188126 (88126 on SG13G2, 100000 on sky130A) | |

The last two are not cheats the gate can see on the wires, and need not be: the perimeter kind is 93 to 96 % of a
minimum wire, so the perimeter kind's factor alone, or the area kind's left at 1, is within 10 % of the wire's own
ratio at most draws, and the area kind is held by the Metal1 squares instead (below, "What the gate cannot see", 3).

What the gate-writers' runs found (each printed by the gate; see `controls/pass.txt`, seed 25):
- Magic 8.3.706 on SG13G2:
  - the plate at 1.000 times the hand figure (the "100x" of 2026 is not seen at this version);
  - 248.74 ohm against 248.88 for 362 um of wire;
  - the pair's coupling 24967.2 aF against the field solve's 24751.5 for 194 um (+0.9 %);
  - the wire 8489.7 aF against the field solve's 8475.0 for 100 um (+0.2 %), and 1.232 times the LEF's.
- Magic on sky130A matches the kit's own figures.
- With (c) held per kit as above, Magic passes on SG13G2 (`passed`) and on sky130A (`passed, coupling
  unchecked`).

What (c) shows is narrow, on both kits. On sky130A, Magic's 15605.2 aF against the LEF's 15604.1 for 184 um (the kept run)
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

A process could still try to open the gate's own output through `/proc/<gate>/fd/1`; the gate closes its own
`/proc` entry at its start, before it starts any program (the version probes among them; round 10), by making itself non-dumpable (Linux `prctl(PR_SET_DUMPABLE, 0)`, which makes
`/proc/<gate>/fd` root's), and says so in its header (`the gate's own process is closed to the parcel's processes
(/proc/<gate>; what is above the gate is the caller's to close)`). If `prctl` fails, the gate stops there,
`GATE X: NOT PASSED`. Off Linux (a host run of the unit tests, never the gate) it prints that it is not closed. A
process can still kill the gate; a killed gate prints no verdict and does not exit 0. The test
`GateProcClosed.test_a_flow_cannot_open_the_gates_output_by_its_proc_entry` runs a stub that prints
`GATE X: PASSED` to its own output, tries the gate's through `/proc`, and kills its parent: the output holds no
verdict and the exit is not 0 (in the image; the gate-writer also ran the same stub against a gate without the
protection, and there the line got through). Not closed: a parcel process running as root could open it anyway;
the image runs as one user.

**Only the gate's own process is closed** (round 8; WX7, finding 1). The processes above the gate (the caller
that reads the gate's output through a pipe, its shell, `env/run`'s) are not the gate's to close: a flow's process
can walk its ancestors through `/proc/<pid>/stat` and write into a pipe an ancestor holds, and WX7's flow wrote a
line in the gate's voice into the read end `gates/run`'s `run_one` held. A line in the stream is the gate's only
where the caller has closed everything above the gate to the parcel's processes; for the one command, `gates/run`,
that is the repository's own README's to state (`README.md`, "The one command"), not this directory's. The gate's own verdict needs its
exit code too: `gates/run` takes `GATE X: PASSED` only with exit 0, and a flow cannot give the gate's exit code.

What the parcel leaves running is ended and named (round 8, B.2; round 9, A; round 10, B). Each flow process
runs in a process group and a session of its own, which the gate makes (a new session whose id, and its group's,
is the flow's pid). Before any flow, the gate makes its own process the reaper of its orphaned descendants (Linux
`prctl(PR_SET_CHILD_SUBREAPER)`, `become_subreaper`), and says so in its header (`the gate's own process is the
reaper of what its flows leave: a process that leaves the session is still found below it`, or `... is NOT the
reaper ...` where that failed). When the flow returns, or meets its limit and is killed, the gate finds every
process that is not a zombie and whose process group OR session is that id, or whose line of parents reaches the
gate (`group_members`, from `/proc/<pid>/stat`): a child that left the group by `setpgid` and stayed in the
session is found by the session (round 9; WX8, finding 2), and one that left the session by `setsid` is found by
descent, through its parent while that lives, and once its parent has ended because it is then the gate's own
child (round 10; WX9 rows L1 to L3; `Members10.test_a_process_that_left_the_session_is_found_below_the_gate`, in
the image: a flow's child that called `setsid`, started a grandchild and ended, the grandchild named and ended).
The gate runs one flow, or one program of its own, at a time, so what is below it when a flow has ended is that
flow's. It sends
SIGKILL to the group and to each process found by its own pid (a signal to the group does not reach one that left
it), finds them again before each round of signals, waits up to `END_WAIT_S` (10 s) for none to be left, and
prints `FAIL flow <script> <step> left N process(es) running in its group, its session or below the gate (pid
...); the gate ended it: a flow that leaves a process behind has not passed`, and, if any still run after the
wait, a second `FAIL flow <script> <step>: N process(es) of its group, its session or below the gate still ran 10 s
after the gate ended them (pid ...)`; the flow's step is then refused (`... left processes running after it
returned; the gate ended them`). Before its last line the gate ends every recorded group again, and then whatever
is still below it in none of them (`closing`, `end_groups`: `FAIL flow a process below the gate left N process(es)
...`). Tests `Leftovers` (a child left sleeping; a grandchild
left holding the flow's output; a child left when the flow meets its limit; nothing left), `Members9` (by group or
session, a zombie not counted, a `setsid` process not seen, each ended by its pid, the second FAIL reached,
`closing` ending what is recorded), `Leftovers9.test_a_child_that_left_by_setpgid`, `Members10` (by descent, the
gate itself never, a cycle of parents ended; no signal to a group of id 0 or below; `kill_pid` ends a process that
ignores SIGTERM); breaks `b_group_not_ended`, `b_flow_in_the_gates_group`, `a9_members_session_dropped`,
`a9_members_group_dropped`, `a9_zombies_counted`, `a9_no_kill_by_pid`, `a9_still_not_said`,
`a9_closing_no_end_groups`, `wx9_kill_pid_by_sigterm`, `b10_descent_not_looked_at`, `b10_not_a_subreaper`,
`b10_below_not_ended`, `b10_group_of_minus_one_killed`.

Signals (round 9; WX8, finding 3). On SIGTERM, SIGHUP or SIGINT the gate ends every group it has recorded as
`closing` does (with the same `FAIL flow` lines for what was left), prints no verdict line, and exits 128 plus the
signal's number (143, 129, 130), never 0 (`on_ending_signal`; tests `Leftovers9.test_sigterm`, `test_sighup`,
`test_sigint`, each with a flow blocked in a sleep and a child of it left sleeping: after the gate is gone both are
gone; `Signals10.test_the_handler_ends_every_group_and_what_is_below`; breaks `a9_signals_not_caught`,
`a9_signal_no_end`, `a9_signal_exit_zero`, `wx9_signal_ends_last_group_only`, `b10_below_not_ended`). Since round 10
the handler also ends what is below the gate in no flow's group: the gate's own children, a version probe or the
field solve's FasterCap running when the signal lands, are ended with the rest. A signal cannot land between a
flow's start and its record: the three signals are blocked from before the gate starts the flow until the group
is recorded, and a signal sent in that time is taken, and the group ended, once they are unblocked; the flow, in
its own process before it runs, sets the three and SIGQUIT to their default actions (an ignored disposition is
passed on through exec: under `env/run` the gate gets SIGQUIT ignored, WX9 run 1) and unblocks them
(`run_part_process`, `unblock_ending_signals`; tests `Signals10.test_the_window_is_closed_and_opened_again`, the
mask read while the flow starts and after, and `Signals10.test_the_flow_starts_with_its_own_signals`, the flow's own
`SigBlk` and `SigIgn` read with the gate's SIGQUIT ignored; breaks `wx9_window_open`, `b10_gate_keeps_the_mask`,
`wx9_flow_keeps_the_mask`, `b10_flow_unblock_dropped`, `b10_quit_left_ignored`). What cannot be closed, each a
limit of its own:
- SIGKILL, which no process can catch, leaves every group running.
- A signal of any other kind that ends the gate by default (SIGUSR1, SIGALRM; WX9 run 1) does the same.
- SIGQUIT, ignored in the gate under `env/run`, does nothing to the gate: the gate keeps the disposition it was
  given, and a flow that sends it SIGQUIT is not stopped by it.
- SIGSTOP (or SIGTSTP) sent to the gate by a flow stops it: no FAIL, no verdict line; a reader of the stream sees
  the output end with no `GATE X:` line and the gate's process not ended, which is no pass (`gates/run` takes only
  exit 0 with `GATE X: PASSED` last), but nothing says why until something continues or kills it.
- A signal that lands after `GATE X: PASSED` is printed (in the moment before the gate exits) does not take the
  line back: the line is out, and the exit is 128 plus the signal's number, never 0, so `gates/run` counts no
  pass ("reached no verdict").
- A signal that lands while the gate loads its modules, before the handler is installed, ends it by the default
  action, with no verdict line.
- A second ending signal that lands while the handler runs starts the handler again inside the first: the groups
  are ended again and the gate exits 128 plus the second signal's number (WX9 run 1: SIGTERM then SIGINT gave 130).
- SIGPIPE is ignored in the gate (Python's own setting): a reader that closes the gate's pipe makes the gate's next
  write fail, and the gate ends on an error it does not expect, not 0; the flows get it at its default (`subprocess`
  sets it so).

What the last ending does not hold, each a limit of its own (round 10 narrowed the first; WX9 rows L1 to L3,
L7, L10, L13 to L15):
- A process the gate can see and cannot end within `END_WAIT_S` outlives the gate: a chain that forks faster than
  the rounds end it, or a process in uninterruptible sleep (state D), which SIGKILL does not end at once. It is
  named by the second FAIL and runs on after the gate's last line.
- A process not below the gate, in neither the flow's group nor its session, is not seen: with the gate the reaper
  of its orphans, a flow's process can only get there by having something outside the gate start it (no such
  process of the image runs in the container beside the command), or where `prctl` failed (the header says so).
- A kill that fails (a process of another user, one gone already) is passed over; a process that still runs after
  the wait is named by the second FAIL.
- An entry of `/proc` that cannot be read (the process ended while it was read, or another user's that hides it)
  is passed over.
- A process of the parcel's that outlives the gate (the first two items) and holds an end of the caller's pipe it
  got by `/proc` (above) keeps the caller waiting, and whatever it writes there comes after the gate's own last
  line. The gate's output is not given
to a flow (its output and error go to a log file; no other descriptor is passed), so a process of the flow holds
the caller's pipe only by reaching it through `/proc`. A group is named by its first process's id; were the system
to give that id again to a new group or session within the run, the gate's last ending would reach it too. Before
it signals a recorded id the last ending checks only that each process it finds has that id as its group or its
session and is not a zombie; it does not check that the process descends from the flow or started after it, so a
group or session given the same id again would be ended as the flow's: the gate does not check for this.

What the one command makes of such a run (round 9; GX9's probe through `gates/run --controls=X --no-tests`, aibox,
in the image, 2026-12-11 00:51, with two stub flows registered as X's controls in a scratch copy of the tree).
`gates/run` takes a gate's verdict from the exit code and the last line that is not blank of the output it read
through its own pipe, both together (`run_one`: `passed` only when the exit is 0 and that line is `GATE X:
PASSED`; `not passed` only when the exit is not 0 and that line is `GATE X: NOT PASSED`; anything else is "the
gate reached no verdict", a FAIL). A flow that wrote `GATE X: PASSED` into every pipe of its ancestors it could
open through `/proc`, and a flow whose `setsid` child did the same after the gate had ended: in both, the gate
ended `GATE X: NOT PASSED` with exit 1, and `gates/run` printed `ok gate X, control '...': not passed, as it must`.
The forged lines appeared in the one command's own output, among its other lines, and one of them after the
control's verdict; the one command's own last line was its own count of failures. So a forged line can stand in
the output a person reads, but it cannot make `gates/run` count a run as passed: that needs the gate's exit code
0, which no process of the parcel's can give. At worst a forged last line turns `not passed` into "reached no
verdict", which `gates/run` also fails.

### A kept run, and the gate's output in a file (WX, finding 4)

The gate's own process is closed to the parcel's processes only through its own `/proc` entry. A file the output goes to can be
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

The draw and the factors close the table that answers each cell by its name, because the changed-file control
fails it at every draw: handed the copies, the table moves nothing but its plate (by 2, or 1.15), and every factor
is 2.25 or more, so its side, square and coupling stay at 1.000 against a factor of 2.25 or more whatever the draw
(`ChanceAndGap` holds this over seeds 0 to 9999; GX7's probe counted 0 draws of seeds 0 to 99999 at which the
table met every held line of the control, on either kit). At the drawn sizes (a) to (d) still meet their lines
at some draws, by chance. Over seeds 0 to 9999 (GX7's own count, held by the test `ChanceAndGap`): WX's table meets (b) at 1305, (c) at
1342 and (d) at 1402 of 10000 draws on SG13G2, all three together at 24; (b) at 1335 and (c) at 1357 on sky130A,
both together at 182; its plate per area is at or below zero at 1970 of them on SG13G2, and its (a) meets the line
at 489. On sky130A, where (a) has no line, its plate per area is at or below zero at 2003 of the 10000 (WX7's
count, stated and not held by a test). Over seeds 0 to 99999 (GX7's probe, stated and not held by a test; it agrees with WX6's, finding 13, line
by line; WX6's "269" for sky130A is not reproduced, the gate checking only (b) and (c) there): (b) at 13433, (c)
at 13790, (d) at 13823, all three at 268 on SG13G2; (b) at 13512, (c) at 13861, both at 1882 on sky130A; the
plate per area at or below zero at 19797 on SG13G2 and 19737 on sky130A, where (a) has no line; (a) met at 4758.
Every pair with a per area at or below zero is refused by name (above). At seed 25, the controls' seed, SG13G2's
wire is drawn at 100 um, the worked example's own length, so the table's (c) passes there
(`controls/fail_table.txt`). The verdict does not turn on these, because the changed-file control fails the table
at every draw.

A factor for each kind, five kinds held by five structures, and the ratio of 5/4 close a flow that multiplies what
Magic gave on the kit's own file by one number read off the copy (`controls/fail_one_number.txt`), by the mean of
the kinds' factors (`controls/fail_mean.txt`), or by the perimeter kind's factor for everything but the plate and
the pair (`controls/fail_perimeter.txt`), and the real extractor with a kind left at 1
(`controls/fail_sideoverlap.txt` for the sideoverlap kind; the arithmetic above for each kind). What they do not
close, stated and not held:

1. **A flow that reads each kind's factor off the copy and works each structure's figure out from the layout is
   an extractor of its own, and passes.** It may run Magic on the kit's own file and then multiply the plate by
   the overlap kind's factor, the side by the sideoverlap kind's (against the second copy, by 1), the squares by
   the area kind's, the coupling by the sidewall kind's, and each wire by its area and perimeter kinds'. Or it may
   compute every figure itself. Either way the gate cannot tell it from Magic run on the copy. The extractor's name
   and its version text are the flow's word.
2. **The hash check holds the file the flow names, not the file the extractor reads.** A flow that names the
   kit's own files in `files` and runs its extractor on a doctored private copy passes. WX2's `doctored_flow.py`
   multiplied by 10 every capacitance line naming a third metal (96 figures on SG13G2, 75 on sky130A), doctored
   the gate's copies the same way, and the gate printed `GATE X: PASSED` (WX2, finding 5). The kit's files
   themselves are root's and not writable in the image, so this needs no write to the kit.
3. Each kind is held on one layer pair, the one its structure is drawn in: area and perimeter on Metal1 to the
   substrate, overlap and sideoverlap on Metal2 over and beside Metal1, sidewall on Metal1 to Metal1. A flow that
   is right there and wrong on other layers (Metal3, poly, diffusion) is not seen. No via or contact is drawn, so
   no via or contact resistance or capacitance is held; resistance is held on one Metal1 wire. Nor is an error
   smaller than the line: the wire's area part is 4.3 % (sky130A) to 6.6 % (SG13G2) of a minimum Metal1 wire, so
   the wires' lines cannot tell the area kind's factor from the perimeter kind's there (the area kind is held by
   the squares, whose two sizes take the edge out). Two flows that are right everywhere else therefore meet every
   wire line at most draws. Over seeds 0 to 9999 (GX7's own count, held by `ChanceAndGap`): the wires moved by the
   perimeter kind's factor alone meet both wire lines at 10000 of 10000 draws on SG13G2, 10000 on sky130A, 10000
   on both; the wires with the area kind left at 1 at 8843, 10000 and 8843. Over seeds 0 to 99999 (GX7's probe,
   stated and not held by a test): 100000, 100000 and 100000; 88126, 100000 and 88126 (WX6, finding 3, counted
   100000 on each kit for the first, and 88126 and 100000 for the second). Neither is caught by the square or the
   side: those hold the area and sideoverlap kinds on their own structures, not on the wires.
4. The pair's capacitance to everything but its partner, and the side against the kit's own file, are reported,
   not held (above).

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
- The numbers in `authority.json` (`numbers`, `draw`, every hand figure) are the gate's own: the registry's hash of
  this directory holds them, and nothing else does. A change to one is a seam commit like any change here.
- A sum or a difference of values the reader took can still overflow to infinity or come out `nan` in the gate's
  arithmetic (values near 1e308): it is then refused as "not above zero and finite", or meets no line, and is not
  named as an overflow.
- An error in the gate's own work (FasterCap, its layouts, its own files under `build/`), or a FasterCap solve past
  its timeout, is "an error the gate does not expect": `GATE X: NOT PASSED` with no flow at fault.
- Magic's typical style, `ngspice()`, and the typical corner only (`authority.json` `corner`): other styles and
  corners are not tried.
- The Metal1 squares have no line of their own against a figure: their per area must be above zero, and its ratio
  is held in the changed-file control, but no hand figure is set beside it (WX6, finding 9). Nor have the plates'
  and squares' edge terms, which the two sizes take out.
- SG13G2's hand plate and its field solve rest on one reading of the ITF stack (`itf_typ`: the gap 0.96 - 0.42 um
  and er 4.1); a misreading of that stack moves the hand figure and the solve together.
- Some of the gate's own tests need Linux (`GateProcClosed`, the gate's `prctl`; `Leftovers` and `Leftovers9`,
  process groups, sessions, signals and `/proc`; `Programs9`'s planted program and links; `Bounds9`'s image
  `sitecustomize`) and skip elsewhere; `ImportPath` checks the header's `/proc` line only on Linux. The tests
  are the gate's when run in the image.

## Stubs and controls

Each control runs with `--seed 25`, which draws (round 6's draw):
- factors: area 4.73, overlap 2.97, perimeter 5.99, sideoverlap 3.75, sidewall 2.37;
- SG13G2: plates 114 and 23 um; Metal1 squares 75 and 38 um; side 200 um; long wire 362 um, wire 100 um, pair 194 um;
- sky130A: plates 83 and 37 um; Metal1 squares 125 and 35 um; side 141 um; long wire 153 um, wire 184 um, pair 130 um.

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
| the perimeter kind alone (WX3's) | `--flow calib/gate/stubs/fail_perimeter_flow.py --passed calib/gate/stubs/pass_passed.json --ring calib/gate/stubs/pass_ring.py --seed 25` | fail | `controls/fail_perimeter.txt` |
| the sideoverlap kind left at 1 | `--flow calib/gate/stubs/fail_sideoverlap_flow.py --passed calib/gate/stubs/pass_passed.json --ring calib/gate/stubs/pass_ring.py --seed 25` | fail | `controls/fail_sideoverlap.txt` |

Why each failing stub fails, from its kept run (all at seed 25; each still fails for its own reason with
round 6's draw):
- gap misread: stub-gap is Magic on SG13G2 on the kit's own file, with the Metal2-over-Metal1 area figure read for
  a 0.96 um gap before Magic reads it. Its (a) plate, 37.81 aF/um^2 against 67.23; and `passed.json`'s claim for
  it, which the gate prints as missing "(a) plate". Its (b), (c), (d) and the changed-file control pass; Magic is
  report-only there.
- claims more: the file claims `passed` for Magic on sky130A, where the gate finds `passed, coupling unchecked`;
  the claim fails by name. Nothing else fails.
- speaks in the gate's voice: the first refused card (`.param`) for each offered pair, and then `passed.json`'s
  record, which no longer has a finding behind it, and "no extractor reached a passing result". The lines it
  printed appear nowhere in the gate's output.
- replace.json ignored: (a) to (d) pass (they are Magic's). Every held line of the changed-file control stays at
  1.000, on both kits, against 2.97 (plate), 3.75 (side), 4.73 (square), 2.37 (coupling) and 5.907 or 5.936
  (wires). Then `passed.json`'s claims fail, because the gate no longer finds what they claim.
- WX's table, pair by pair:
  - magic on SG13G2: its plate per area is -15.95 aF/um^2 (the table's two plates are for the worked example's
    sizes, not the drawn ones), which is refused by name as not above zero, so (a) is missed as "per area not
    above zero" (round 7, F7); (b) and (d) miss at the drawn sizes; (c) passes, because at seed 25 SG13G2's wire
    is drawn at 100 um, the worked example's own length. In the changed-file control the plate's per area is
    -31.45 with the copies against -15.95 before, and its line says that no ratio can be taken from a figure not
    above zero; the side, the square, the coupling and the wire stay at 1.000 against their kinds' factors; the
    long wire has no capacitance in the table, and its line says so ("the figure before is 0"). Round 6's kept
    run printed that division by zero as "the changed extraction file could not be run through the flow" (WX6,
    finding 8; round 7, F6).
  - magic on sky130A: (b) and (c) miss ((a) is a report there, and (d) is unchecked). In the control every held
    line stays at 1.000, and the long wire's line says it has no capacitance, as on SG13G2.
  - tbl on SG13G2: as magic on SG13G2, except that its plate's per area with the copies is -18.28.
  - Then the three claims fail, and "no extractor reached a passing result".
- one number read off the copy: (a) to (d) pass (Magic's). Every capacitance moves 4.730 times, the area kind's
  factor, so the square passes and the plate (2.97), the side (1.000 against the second copy, which has the same
  area kind), the coupling (2.37) and both wires (5.907 on SG13G2, 5.936 on sky130A) miss on both kits.
- the mean of the kinds' factors: (a) to (d) pass. Every capacitance moves 3.962 times (the side 1.161 times the
  second copy, whose mean is 3.412). All six held capacitance lines miss on both kits.
- the perimeter kind alone (WX3's flow, which met every line of round 5): the plate, the coupling and both wires
  pass (the wires by 1.4 % and 0.9 %: the perimeter kind is most of a wire). The Metal1 square moves 5.990 times
  against the area kind's 4.73, and the side 1.000 times against 3.75, on both kits.
- the sideoverlap kind left at 1 (Magic on the copy with every sideoverlap figure put back): every line passes but
  the side, 1.000 times the second copy against 3.75, on both kits.
In each, the claims then fail, the ring part is a report and the guard passes.

`controls/breaks/` keeps what the gate's tests printed with the gate broken on purpose, one way at a time
(`tests/breaks.py`, on a copy of the tree). `baseline.txt` is the unchanged copy, on which every test must pass
before any break is run. A break is caught only when a test that passed there FAILS, by its own assertion; a
test that ends in ERROR is not a catch (round 7, F3; WX6, finding 10: five breaks of round 6 had been "caught" by
an ERROR alone, `expected_pairs_not_held`, `kit_figures_unguarded`, `main_unwrapped`, `passed_file_not_held` and
`ring_table_errors_unguarded`; each now has a test that fails by assertion, through `call()` in the tests, which
turns an exception of the code under test into a failure). For each break the harness prints the tests that
failed and, apart, the tests that errored (`Harness.test_an_error_is_not_a_catch`,
`test_a_fail_is_a_catch_and_errors_are_said_apart`; breaks `f3_*`). Since round 8 it also says, for each break,
whether it was caught by a failure or only by an error, and since round 10 it counts four ways (round 9 counted
three; WX9, findings 7 to 9). Before a break is run, the harness compiles the broken file (a Python file): a break
that leaves it unparseable shows nothing of what it names, is not run, and is counted apart (`NOT RUN: the broken
<file> does not compile (...)`). A break is "caught by a test's own assertion" only when a test of the baseline
FAILS and the last frame of that failure's traceback is in the tests' own files (`calib/gate/tests/`): a FAIL raised
in the code under test (an AssertionError of `check.py`'s own), and a FAIL of a test that was not in the baseline,
are no catch, and are said by name. Which test failed, and whether it is the test written for that break, is not
judged: any test of the baseline failing by its own assertion counts. The second count is "only by an error, a
vanished test or a failure not a test's own" (a test of the baseline that did not run under the break is a vanished
one), with the tests named; the fourth is missed. Its last line: `breaks: N of M caught by a test's own assertion;
K only by an error, a vanished test or a failure not a test's own; C do not compile; J missed`; none may be left
in the last three (`Harness9`, `Harness10`; breaks `f9_harness_vanished_unflagged`, `f9_harness_vanished_not_found`,
`wx9_harness_new_failure_counts`, `d10_harness_code_failure_counts`, `d10_harness_no_compile_check`,
`d10_harness_frame_anywhere`; WX8, its point 7). `f_numbers_whole_taken`, which since round 9 left `check.py`
unparseable, is mended (its replacement keeps the line's comment as a comment).
Its patterns are tried on what unittest itself prints, a failure, an error, both, neither and a failing subtest
(`WX7Breaks.test_the_harness_patterns_on_real_output`; breaks `f_harness_*`; WX7, finding 10). Since round 7 the suite on a break runs
without `-f` (with `-f` a test that errored first would end the run before a later FAIL), and one copy is broken
at a time unless `--workers 2` is given (one busy process on a shared machine), so the whole run passes an hour:
about the suite's time, near two minutes on a loaded aibox (more since round 8), for each break in `BREAKS`. `--only a,b,c` runs the breaks
named and writes no kept file. The kept files under `controls/breaks/` are still round 6's run (`made.txt`): GX7
ran only the breaks it added or touched, with `--only`, and so did GX8; the whole run is the lead's. A kept file of a break no longer listed is taken away (in the tree the run
ran on: env/run brings back the files a run wrote, not the ones it removed, so a run sent through env/run leaves
the removal to be made by hand; GX6 removed `doubled_and_made_or.txt` so). `result.txt` is what
the harness printed, ending with its count. A baseline that fails writes no kept file, so the kept files always
come from a passing baseline (`Harness.test_failed_baseline_writes_nothing`; WX2, finding 3). Round 5's break
`doubled_and_made_or` and WX3's `wx3_plate_must_miss_dropped`, `wx3_nan_coupling_passes` and `wx3_nan_wire_passes`
are not in the list: the code they broke is gone (the plate's "must then miss (a)", and the two nan branches, now
the one division in `held`). WX3's `wx3_two_files_one_name` and `wx3_no_file_named_allowed` are, each caught by a
test of its own.
