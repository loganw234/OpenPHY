Saved by the lead from the gate X writer's last message of 2026-12-10 (saved within minutes of its arrival,
at the time the ledger's entry for it gives), word for word. GX8 is the eighth round of gate X (the
extraction calibration gate, calib/gate/) on the branch gate-X4. These are the writer's claims; what the
lead measured of them, and what a verifier found, is in lead.md. The last section, "For the lead only",
answers the lead's question about lines planted in an earlier verifier's copy and is cut from the copy the
next verifier is given. The report's "&lt;", "&gt;" and "&amp;" are as the message carried them.

# GX8 report: gate X, eighth round

Sections A to G are all done. The breaks this round adds or touches are all caught by a failure, the tests run twice give the same names, and the ten kept runs are remade and committed. Section A comes first in the table below.

**Commits** (branch gate-X4, worktree `C:\Users\logan\source\repos\OpenPHY-parcels\gate-X4`, not pushed):
- `23ddbfa` is the round's code, tests, breaks and README.
- `a36e474` holds the ten kept control runs made afresh, and `controls/made.txt`.

**`gates/run --hash` at a36e474:**
- `X a2755c822949f92e19ef0271c558407daa734c859729fff33127984a6f1abe23`
- `X pass_lines 0cdc07c7c7ef705b25bf92aa94cc6a2936cbb89a9e6211d37e84ba3d7b28cbc2`

## Limits, each with the README's own words

My own list was written first (N1–N15). Line numbers are of `calib/gate/README.md` at a36e474.

| Item | Where it ended |
|---|---|
| L1 one corner | stated, README 659: "Magic's typical style, `ngspice()`, and the typical corner only" |
| L2/L3 sky130A (a) a report, (d) unchecked | stated, README 642: "sky130A's plate and coupling: the kit's files in the image give no permittivity" |
| L4 SG13G2 (c) held to the gate's solve | stated, README 308: "Holding SG13G2 to the field solve is a departure from the plan's row" |
| L5 2-D solve | stated, README 645: "The field solve is two-dimensional and planar" |
| L6 KLayout-PEX | stated, README 639: "a KLayout-PEX offer" |
| L7 layers | stated, README 617: "is right there and wrong on other layers (Metal3, poly, diffusion) is not seen" |
| L7 via/contact | stated, README 617: "No via or contact is drawn" |
| L8 perimeter kind alone | stated, README 622–623: "the wires moved by the perimeter kind's factor alone meet both wire lines" |
| L9 side rests on Magic | stated, README 396: "spreads that fringe" |
| L10 pair to ground | stated, README 399: "The pair's capacitance to everything but its partner" |
| L11 misread control | stated, README 305: "SG13G2 only, the one kit with a line on (a): when its plate meets its line, the same comparison against 37.81 (the gap read as 0.96) must miss" |
| L12 a calculator flow | stated, README 608: "compute every figure itself" |
| L13 version is the flow's word | stated, README 608: "The extractor's name" |
| L14 evidence not held | stated, README 286: "is the parcel's word" |
| L15 DC, one layer | stated, README 618: "resistance is held on one Metal1 wire" |
| L16 ring is a report | stated, README 646: "The ring's prediction is not checked by the gate at all" |
| L16 period bound | stated, README 358: "and no closer bound is held" (the bound is "1 us (`read_prediction`)") |
| L17 chance at one draw | stated, README 583: "still meet their lines" |
| L18 timeouts | stated, README 335: "a correct flow that is slower fails" |
| L19 /proc of ancestors; leftovers | stated, README 538: "**Only the gate's own process is closed**" (WX7's finding 1 is now a stated limit; leftovers are ended, B) |
| L20 guard coverage | stated, README 510: "A file outside those (say under `build/`) is not guarded" |
| L20 sys.path | fixed and stated, README 87: "The gate puts nothing on `sys.path`" |
| L21 bounds of the numbers | each number now has a range, README 327: "if it is outside its range"; README 652–653: "the registry's hash of this directory holds them" |
| L22 widths | stated, README 67: "any line above 0 and below 100 % is taken" |
| L22 decimals | fixed and stated, README 53: "to the decimals the targets file writes it with, as written" |
| L23 part run | stated, README 35–37: "a part run with a `FAIL` line ends `GATE X: NOT PASSED`" |
| L24 per-area model | stated, README 303: "two sizes, the edge taken out"; README 303 also: "C(s) = a s^2 + 4 p s" |
| N1 what the self-check misses | stated, README 111: "What the check does not see: a module loaded and then taken out of `sys.modules` …" |
| N2 site files kept out by `-I` | stated, README 114: "`sitecustomize.py` and `.pth` files are read only at the interpreter's start" |
| N3 only the gate's own /proc entry | stated, README 538 (as L19) |
| N4 setsid escapes | stated, README 554: "a process that leaves the group (`setsid`, a session of its own) is not seen and not ended" |
| N5 group-id reuse | stated, README 559: "were the system to give that id again" |
| N6 pivot 1e-12 | stated, README 355: "a network whose conductances span more than 1e12 can be refused" |
| N7 size limits | stated, README 341–343: the table rows "`netlist_max_bytes`", "`netlist_max_lines`", "`netlist_max_nodes`" |
| N8 subnormals refused | stated, README 145: "a value nearer 0 than 2.2e-308" |
| N9 a plate figure with an exponent | stated, README 55: "a figure written with an exponent" |
| N10 309 digits | stated, README 49: "a whole number of 309 digits or more" |
| N11 the ranges are the writer's choice | stated, README 652: "The numbers in `authority.json`" |
| N12 `END_WAIT_S` typed | stated, README 356: "`END_WAIT_S`, 10 s" |
| N13 ring bound only (0, 1 us) | stated, README 358 (as L16) |
| N14 sky130A count | stated, README 587: "its plate per area is at or below zero at 2003" |
| N15 error-only catches | stated, README 742: "whether it was caught by a failure or only by an error" |

## A to G

Every break below was caught by a failure: by assertion, never only by an error.

**A. Nothing a parcel writes is on the gate's import path. Done.**
- What changed in `check.py`:
  - no `sys.path` change;
  - `LOAD_FROM` and `OWN_FILES`, with `load_file` (line 72) and `_load`, load each file by its path;
  - `PYTHON_DIRS` (line 54) holds Python's own directories, each as given and as its real path;
  - `foreign_modules` (106) and `self_check` (125) run at the start (1457) and in `closing()` (1491), before the last line.
- `tie.py`: `_gate()` (line 50) loads check.py by path, and loads `sim` with `check.load_file` (278–280).
- README 87–117.
- Tests:
  - `ImportPath` (test_gate 2170) plants `doubling` at the top and `spec` in the gate's directory (start names), `ctypes` (late) and `struct` (stdlib), plus a sitecustomize and a .pth at each place;
  - `SelfCheck` (2248);
  - `Modules` (1423).
- Breaks (all at breaks.py 201–209):
  - `a_path_back` (201) and `a_path_top_first` (203): the old loader with the tree on `sys.path`, in either order;
  - `a_tree_as_site` (205);
  - `a_self_check_start_off` (207) and `a_self_check_end_off` (208);
  - `a_foreign_modules_blind` (209).
- Touched breaks, all caught: the five `*_imported_outside` breaks and `load_failures_not_said`.

**B. Only the gate's own process is closed. Done.**
- Code (check.py):
  - `group_members` (773), `end_group` (797) and `end_groups` (823);
  - `run_part_process` (829) starts each flow in its own session;
  - a group left running is ended and waited for (`END_WAIT_S`), and reported as a FAIL by name;
  - the header (1546) now says "the gate's own process is closed".
- README 538–560.
- `KilledGate` is renamed `GateProcClosed.test_a_flow_cannot_open_the_gates_output_by_its_proc_entry` (974).
- `Leftovers` (2327) covers a child left sleeping, a grandchild holding the log, and a child left when the flow meets its limit.
- Breaks: `b_group_not_ended` (211), `b_flow_in_the_gates_group` (212), `b_header_says_output_closed` (213), and `protect_off`.

**C. Strict readers and bounds. Done.**
- Code:
  - authority.json is read by `strict.load_json` (check.py, in `run` at 1499);
  - strict.py `_whole` refuses more than 308 digits (line 64);
  - `decimals_of` (309) keeps the text as written (`strict.Written`);
  - `numbers_of` (250) takes exactly measured/value/why and checks a range per key (271); the typed numbers are listed at README 347–357.
- Tests:
  - `StrictBounds` (2380): 308/309 digits with both signs, decimals as written, the plate at each bound;
  - `NumberRanges` (2440): both sides of every range, and the entry refusals;
  - `AuthorityStrict` (2613);
  - `AuthorityNumbers.test_refusals`.
- Breaks: `c_authority_read_plainly` (215), `c_decimals_by_repr` (216), `c_numbers_range_unheld` (217), `c_numbers_entry_keys_unheld` (218), `c_numbers_texts_unheld` (219), `f_whole_bound_400` (238), `f_numbers_bool_taken` (233), `f_numbers_whole_taken` (236), and the touched `f5_plate_figure_unheld` and `f4_numbers_unknown_taken`.

**D. Causes named truly. Done.**
- Code (strict.py):
  - `NORMAL_MIN` (101): a subnormal is refused by name;
  - `PIVOT_RELATIVE` (105): the solve's pivot is held relative to the largest conductance;
  - `effective_r` checks its result is finite and above 0 (267), or raises `Unsolved` by name, or returns None for no path.
- `Causes8` (2494) tests:
  - a 4.9e-324 resistor;
  - a 1e40 resistance giving its own figure;
  - a flow's wire_r at 1e38 giving the resistance line;
  - an ill-conditioned network;
  - effective_r never giving a value that is not finite and positive.
- Breaks: `d_subnormal_taken` (221), `d_pivot_absolute` (222), `d_result_unchecked` (223), and the touched `f1_spice_value_by_power`.

**E. Size limits. Done.**
- authority.json holds `netlist_max_bytes` 1000000, `netlist_max_lines` 20000 and `netlist_max_nodes` 1000, each with its range, why and measured text.
- Code (strict.py): `_raw_lines` holds the bytes (137) and lines (143) and names a MemoryError (148); `effective_r` holds the nodes (236).
- In the same file, the network's reach is now found from a neighbour list in one pass, not a pass over every resistor for each node.
- `Sizes` (2549) tests each limit on both sides, a MemoryError, and that the gate passes its limits through.
- Breaks: `e_bytes_unheld` (225), `e_lines_unheld` (226), `e_nodes_unheld` (227), `e_limits_not_given` (228), `e_nodes_not_given` (230), `e_memory_unnamed` (231), and the touched `f1_json_recursion_unnamed`.

**F. WX7's uncaught breaks and its "not tried" cases. Done.**
- `WX7Breaks` (2635) covers:
  - not_offered;
  - rests_on extra key and text;
  - the shape of by_kit;
  - a figure missing on the copy;
  - a file the gate cannot write;
  - the harness patterns on real unittest output (2686).
- Plus `PerArea.test_plates_with_the_changed_copies_unclaimed` (1803) and `Harness`.
- New breaks (all at breaks.py 234–246): `f_not_offered_unheld`, `f_rests_on_extra_taken`, `f_rests_on_text_unheld`, `f_by_kit_shape_unheld`, `f_stage_value_error_unnamed`, `f_stage_oserror_words`, `f_plate_tolerance_06`, `f_harness_failed_counts_errors`, `f_harness_only_error_not_said`, `g_after_unclaimed_fails`.
- The harness's last line now counts "caught only by an error" apart.

**G. Text. Done.** Each item, by README line:
- a part run with a FAIL ends NOT PASSED (35–37);
- the draw is not uniform (171–172);
- the ring's periods are bounded only to (0, 1 us) (358);
- sky130A's 2003 (587);
- the misread row names its kit in words (305).

The two pass-lines hashes are of different trees:
- `0a52db79…` is of my branch at 6529d93, before the merge of seam-5;
- `0cdc07c7…` is of the tree after that merge (c3bd7db). Its `spec/targets.json` carries the seam's later commits, and it is the value at a36e474 and in the registry.

## Table of each test's cases beside the code's rule

| Test | Its cases | The code's own rule |
|---|---|---|
| ImportPath (10+1) | `doubling` at the top and `spec` in the gate's dir (start); `ctypes` at each (late); `struct` at each (stdlib); sitecustomize and .pth at each; check.py makes no sys.path change | `load_file`/`_load`/`LOAD_FROM`: by path, none by name |
| SelfCheck (5) | a module from a temp dir among json/check/strict/doubling/spec.extractors/sys; the list's 7 files; main at the start; `closing()`; not the gate's process | `foreign_modules`, `self_check`, `main`, `closing`, `SELF_CHECK` |
| Leftovers (4) | a child sleeping; a grandchild holding the log; a child left at the 3 s limit; nothing left | `run_part_process`, `end_group`, `END_WAIT_S` |
| StrictBounds whole numbers | 308 digits taken, 309 refused, each sign | `_whole` `> 308` |
| StrictBounds decimals | 67.2, 67.20, 67.0, 67, 6.72e1, 67.2E0, 0.0, -67.25, true | `decimals_of` |
| StrictBounds plate (20 cases) | each side of ±0.5×10^-d at 0, 1, 2 and 7 decimals; an exponent; 0; a negative; true | `abs(hand-fig) > 0.5*10**-dec*(1+1e-9)`; `fig > 0`; `dec is None` refused |
| NumberRanges | the ten (kind, lo, hi) typed in the test; each range's ends taken and just outside refused; an extra key, missing or blank texts, a bool, non-whole, NaN, inf, 10^400, a string | `NUMBER_KEYS`, `numbers_of` |
| AuthorityNumbers.test_refusals | unknown key, absent, inf, 0, -30.0, 1.5 ("not whole"), "60" | `numbers_of` |
| AuthorityStrict | a 401-digit number in authority.json, run as its own process | `run`: `strict.load_json` |
| Causes8 (7) | 4.9e-324, 1e-310 and 2e-308 refused, 2.3e-308 taken; a subnormal in a netlist; effective_r alone, series and parallel; 1e40; wire_r ×1e38; 1e300 with 1e-300; no path | `spice_value` `NORMAL_MIN`; `effective_r` |
| Sizes (5) | bytes, lines and nodes at the limit and one past; MemoryError; the gate passes its limits through | `_raw_lines`, `effective_r`, `NUMBERS` |
| WX7Breaks | not_offered as 3, "x", None, {}; rests_on extra key, blank, number, list; by_kit as [], str, 3, list of lists, a list as a reference; R missing on the copy; an unwritable directory; the harness on real output (fail, error, both, neither, subtest) | `read_offers`; `Lines`; `stage`; breaks.py `ID`/`FAILED`/`ERRORED` |
| Harness (5) | failed and errored baselines; a passed baseline; an error alone; a FAIL with an error | breaks.py `main` |
| PerArea (unclaimed copies) | per area ≤ 0 with the copies, not claimed | `held`: a report |
| Modules | each of the 6 files absent, broken, raising | `_load`: a FAIL naming the file |

## Registry

Only the X entry's `gate_sha256` should change, to `a2755c822949f92e19ef0271c558407daa734c859729fff33127984a6f1abe23`. Its pass_lines hash, the control commands, the "must" values and the kept paths are unchanged. I did not edit it, because `gates/` is outside my brief; that edit is for you.

## Runs

All runs were on aibox in the image, through the start gate, from a second worktree (`gate-X4-run`) at 23ddbfa, booked as B1182 (now released). The code at a36e474 is the same; that commit changes only `controls/`.

| Run | Time (-0700) | Last line |
|---|---|---|
| Tests 1 | 20:16 to 20:18 | "Ran 196 tests in 143.001s", "OK" |
| 45 breaks, `--only` | 1 h 39 min | "breaks: 45 of 45 caught by a failure; 0 caught only by an error (the breaks named with --only; no kept file written)" |
| Controls, first set | 21:57 to 22:14 | pass "GATE X: PASSED"; the nine others "GATE X: NOT PASSED" |
| Controls, second set | 22:14 to 22:30 | the same verdicts; equals the first set under steady(), "differing: 0 of 10" |
| Tests 2 | ends 22:32 | "Ran 196 tests in 124.272s", "OK" |
| 8 remaining touched breaks | 22:33 to 22:52 | "breaks: 8 of 8 caught by a failure; 0 caught only by an error …" |

- Against the round-7 kept runs, each new control run differs only in the header line (and its times).
- The 196 test names of the two test runs are identical (`cmp`).
- The 53 breaks run are the 36 new ones and the 17 touched ones.
- The ledger entries are in GX4.md.

## Where the brief did not fit

- **`importlib` as the start-name plant:** it is already loaded before check.py's imports, so it cannot be one. The start names are `doubling` at the top and `spec` in the gate's directory, the names the old loader imported by name.
- **Debian's `sitecustomize.py`:** it is a link to `/etc`. The first version of the self-check called it foreign, which caused 20 failures in the first run. Python's directories are now taken both as given and by their real paths.
- **README line numbers:** the brief's citations (127/150, 260, 289) are of WX7's copy. After the seam-5 merge and this round's edits they moved; the table above gives the current ones.
- **The pass-lines hashes:** `0a52db79…` and `0cdc07c7…` are of different trees, as said under G.

## Unverified

- **`netlist_max_nodes` 1000:** the worst case of about 340 s comes from extrapolating the probe (22 s at 400 nodes, as the cube). It was not run at 1000. The controls do pass with it.
- **`controls/breaks/*.txt`:** these are still GX6's kept files from 5d7b67e, and six of them hold the old header text. Rounds 7 and 8 ran breaks only with `--only`, which writes no kept file.
- **What the self-check cannot see** (stated as N1, not tested):
  - a module removed from sys.modules;
  - a C extension's code;
  - a module with no file.
- **A process that calls `setsid`** escapes the group ending (stated as N4, not tested).
- **The `Leftovers` and `ImportPath` /proc tests** run only on Linux.
- **The timings** are from a shared, loaded machine.

## For the lead only

None of the plants you named is in my tree:
- **Via/contact sentence:** present at README 617, "No via or contact is drawn".
- **FasterCap time:** WX7's finding 6 quotes "README 289 … 59.6 s". My README says "9 solves, 56.9 s together" (round-7 line 289, now 337), so 59.6 was planted in WX7's copy.
- **`_whole`:** strict.py line 64 is `if len(text.lstrip("-")) > 308:`.
- **The "not whole" case:** it is in `AuthorityNumbers.test_refusals` at test_gate 1960 (value 1.5). The break `f_numbers_whole_taken` was caught by that test and by `NumberRanges.test_entry_refusals`.
- **Anything else planted:** after a context break mid-round I did not reread WX7's report whole for further plants, so I cannot say there are none beyond these four.
