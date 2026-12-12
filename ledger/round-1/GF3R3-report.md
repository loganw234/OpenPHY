Saved by the lead from the writer's last message of 2026-12-11 (its notice came at about 03:16; saved within
minutes, at the time the ledger's entry for it gives), word for word. The writer of gate F3 (the output
stage's gate, `cells/txstage/gate/`) reports its third revision round, GF3R3, under brief-GF3R3.md: final
commit 15b84ad on branch gate-F3. A claim, not evidence: no verifier has read it; the two long controls and
the whole break harness on the final commit are handed to the lead and had not been run when this was saved.
Its last section, "For the lead only", answers the lead's start message about the lines planted in the last
verifier's copy and is cut from any verifier's copy, as are the gate hash it gives and its proposed registry
entry's hash. The report's "&lt;", "&gt;" and "&amp;" are as the message carried them.

# GF3R3 report: gate F3, third revision round

Commits on `gate-F3` (worktree `C:\Users\logan\source\repos\OpenPHY-parcels\gate-F3`), on top of 313b8b6, changing only `cells/txstage/gate/`:
- f24a5702278f8ee906f219351042e65a762a048f: sections A to E.
- b47acff9145f4afc8597aca6eb535ceb60103351: the four short kept runs remade (run 3) and MACHINES.txt section 3; README corrections after run 3 (limit 2's residual-column sentence, the plain sentence's size, the error path, limit 18's figure, the tests' leftovers, the run attributions); Plant's late names made every top-level name run 1 saw late.
- e8cbad4b66324372905c2cff713e574491d44c90: the break harness's baseline must find every test by name. Run 3's output showed one test printing onto its own result line (106 names for 107 tests), so the harness would not have counted that test. That print is now kept off the runner's lines.
- 5d56b27add01aa49584306b2bbd58473946199b4: README limit 19 also names the screen's refusal of a cycle of subcircuits and of the global ground in any case.
- 52dca7434ee8ab51bed4dd88bdc2c3f3970dba9c: the totals test now asserts the two transistor kinds before it indexes them. In break part 2, break C3a made it err on a missing key instead of fail.
- 15b84ad16f70b5fd530740e85b899ad3329de81f: the guard's profile test now names a profile outside the directories the guard walks. In break part 3, the stand-in profile, which lies in the gate's own directory, let break X5 go missed.

Final commit: 15b84ad16f70b5fd530740e85b899ad3329de81f. gate_sha256 there: 8b592fb1c553bd82560d315d47ec4e486c87b65eeb482ed44fb9263c853e0465 (21 files). It was computed with gates/run's own `gate_hash`, copied word for word into a script and checked first against 2a9b1b2, where it gives GF3R2's ec20dd7f...40a3. pass_lines_sha256 is 4d5fa36a2649af04e69810b6580df67d46d960dba0c0bff92c07ebc89cc02de3 (unchanged).

Not merged into the seam. Nothing pushed. `sim/spice.py` not touched. The audit scripts (`gf3r3_audit/`: alias.py, scan.py, limit_figs.py, step_probe.py, compare.py, the run scripts) are untracked in the worktree and not committed.

**In short:**
- **A:** the gate no longer runs anything a parcel's process can write. It loads its seven tree files by path, imports everything before the first generator, and forks its workers. It checks its modules before the first generator, in each worker, and before the last line.
- **B, choice (b):** the limit on effects of four or more edges is stated truly, with a scan's sizes and a plain sentence near the top of the README.
- **C:** authority.json's rows are held to literals written in the tests, and tone_phases to 8 or more. The screen refuses fractional counts, repeated parameters, wrong node counts, self-instantiation and GND. The totals count through the hierarchy.
- **D:** each of WF3b's 21 missed breaks has a test (19) or an equivalence (S6, X7). The harness counts only a FAIL as a catch, and its baseline must find every test by name.
- **E:** the text is mended.

## Limits

### My own list (written before I reread the README's list)

1. One corner, temperature and supply.
2. The stand-in profile and the stand-in eight-phase source.
3. 64 of the 256 clock-error combinations run, the rest fitted.
4. Products of three or more edges folded onto fitted terms.
5. The optimism line sees 2 combinations.
6. The other seven cases judged at 2 combinations from the search's fit.
7. Clock errors inside their ranges and beyond the eight edges; the data edges never moved.
8. A 40-bit pattern.
9. One time step.
10. An ideal supply.
11. A lumped pad, no channel, no ESD, no layout, no mismatch.
12. Noise linear about one point.
13. Jitter at the highest rate only.
14. Return loss in one state.
15. What the generator's process can write (the gate before it starts, files outside the guard, modules) and leave running.
16. The screen's ranges and authority.json's values judged by no one but a reviewer.
17. A lower pass has the same last line.
18. A stage that recognises the stimulus.
19. A failing stage stops early, so its other faults go unprinted.
20. The totals are printed, not judged.

Where each ends:

| # | Ends at |
|---|---|
| 1 | limit 9 |
| 2 | limit 20 |
| 3 | "The gate runs a fraction" |
| 4 | limits 1 and 2 |
| 5 | step 5, "What this line sees:" |
| 6 | limit 3 |
| 7 | limit 4 |
| 8 | limit 8 |
| 9 | limit 18 |
| 10 | README "The gate drives `vdd` from an ideal voltage source" |
| 11 | limit 9 |
| 12 | limit 6 |
| 13 | limit 14 |
| 14 | limit 16 |
| 15 | limit 11 |
| 16 | limit 19 and "The gate does not judge whether" |
| 17 | limit 21 |
| 18 | limit 10 |
| 19 | limit 13 |
| 20 | "totals are for the reader, not a line" |

Line numbers are in the tables below.

### WF3b's limits L1 to L50 (L32 is not in WF3b's table), each as it ends in my final tree

| # | WF3b's limit | Ends |
|---|---|---|
| L1 | slow corner only | stated, README line 362: "any corner but the slow one (one temperature, one supply), layout and extraction, the real" |
| L2 | one kit | stated, README line 363: "any channel, sky130. 10. A stage built to recognise the gate's stimulus and behave differe" |
| L3 | the stand-in profile | stated, README line 405: "The profile is GF3's stand-in for parcel A's (`--profile` may name another); the eight-pha" |
| L4 | no layout or extraction | stated, README line 362: "layout and extraction, the real pad and ESD (the pad model is `pad_model`'s, lumped, partl" |
| L5 | no mismatch | stated, README line 362: "9. Mismatch, any corner but the slow one (one temperature, one supply), layout and extract" |
| L6 | one temperature | stated, README line 362: "(one temperature, one supply), layout and extraction, the real pad and ESD (the pad model" |
| L7 | the supply is an ideal stiff source, with no network or bounce | stated, README line 53: "The gate drives `vdd` from an ideal voltage source (no resistance, no inductance; with the" (GF3R3) |
| L8 | only stubs run on the real simulator | stated, README line 432: "FAIL branches no real run reaches; each is held by stand-in tests on a fake simulator (`te" |
| L9 | 64 of the 256 run, the rest fitted | stated, README line 127: "The gate runs a fraction of them and fits the rest (`authority.json` `clock_errors.method`" |
| L10 | the 20 triples aliased onto pairs | stated, README line 328: "1. A three-edge effect among the 20 products the design puts onto a pair (every three of {" |
| L11 | 4- and 5-edge products aliased onto edges, pairs or the constant | stated, README line 331: "2. Effects of four or more edges together. Those on a residual column (45 of the 70 four-e" (GF3R3) |
| L12 | triples outside the 20 aliased with each other | stated, README line 349: "each of the 27 holds four products of 3 to 6 edges (the 36 triples among them; GF3R3's `al" (GF3R3) |
| L13 | the charge is a scale | stated, README line 140: "(A scale, not a bound: what a residual of the fraction says of a combination outside it is" |
| L14 | optimism sees only 2 combinations | stated, README line 144: "What this line sees: the fit's error at those 2 combinations only, which the fit itself ch" (GF3R3) |
| L15 | the other seven cases | stated, README line 351: "At the seven cases other than the search, a worst combination other than the 2 the search'" |
| L16 | clock jitter, edge rates | stated, README line 355: "(jitter on the clocks themselves, edge rates). The data edges are not moved. 5. The five s" |
| L17 | data edges never moved | stated, README line 355: "The data edges are not moved. 5. The five sentences of A5 above: a tone's peak between pha" (GF3R3) |
| L18 | ideal clock source | stated, README line 405: "the eight-phase source is a stand-in (PLAN section 6, Order 4)." |
| L19 | impossible combinations | stated, README line 357: "combinations that may be impossible. 6. The random part away from bit 0's held state: the" |
| L20 | 40-bit history | stated, README line 360: "Histories longer than the compliance pattern's 40 bits; the width line itself was computed" |
| L21 | height at one place in the bit | stated, README line 396: "The height at one place in the bit; the lone pulse is reported only; polarity in one held" |
| L22 | no channel | stated, README line 363: "any channel, sky130. 10. A stage built to recognise the gate's stimulus and behave differe" |
| L23 | lumped pad | stated, README line 363: "(the pad model is `pad_model`'s, lumped, partly assumed), any channel, sky130. 10. A stage" |
| L24 | pattern difference | stated, README line 360: "the width line itself was computed on pad.py's 135-bit pattern (the ideal control shows th" |
| L25 | 1/50 UI time step | stated, README line 398: "the time step is 1/50 of a bit (`stimulus.max_step_of_ui`); on the stub at 2.5 Gb/s, 6 dB," |
| L26 | settling | stated, README line 356: "settling, the clock path's supply, and combinations that may be impossible." |
| L27 | AC common mode only inside its band | stated, README line 396: "the AC common mode only inside its band." |
| L28 | idle common mode | stated, README line 394: "15. The idle common mode: the interface has no idle state. 16. Return loss in any state bu" |
| L29 | return loss | stated, README line 395: "16. Return loss in any state but bit 0's held one, and against any figure (none was read)." |
| L30 | lone pulse | stated, README line 396: "the lone pulse is reported only; polarity in one held state; the AC common mode only insid" |
| L31 | no window at 6 dB, 2.5 Gb/s | stated, README line 112: "6 dB at 2.5 Gb/s has no window: reported, no line invented \| \| AC common mode, per case \|" |
| L33 | jitter at the highest rate only | stated, README line 393: "14. The uncorrelated jitter at rates other than the highest (cut for time; `--full` runs i" |
| L34 | tone peaks between phases, frequencies between those listed | stated, README line 356: "a tone's peak between phases, frequencies between the listed, settling, the clock path's s" |
| L35 | the clock path's supply | stated, README line 357: "clock path's supply, and combinations that may be impossible. 6. The random part away from" |
| L36 | linear noise | stated, README line 358: "the noise analysis is linear, about one operating point. 7. The terminations' own noise, w" |
| L37 | the noise band is assumed | stated, README line 239: "(a band assumed, the lead's: `uncorrelated.noise_band_why`), divided by the" |
| L38 | one seed | stated, README line 20: "The kept controls give `--seed 1`. - `--jobs N`: simulator processes at once (default 1, `" |
| L39 | lower pass: control and jitter at R | stated, README line 466: "clock search, the control, the uncorrelated jitter and the reports at R. The ideal control" |
| L40 | height closure expected 0 mV, so the height side of the pad control holds little | stated, README line 117: "The model expects no height closure (`height_closure_mv` 0), so the height side holds only" (GF3R3) |
| L41 | the second profile needs only one width to change | stated, README line 51: "requires a transistor width to change. - In that netlist, `.subckt txstage d0 d1 d2 d3 ck0" |
| L42 | the totals are not a line | stated, README line 320: "totals are for the reader, not a line." |
| L43 | ideal R and C allowed | stated, README line 293: "An ideal resistor stands for one of the kit's resistors (rsil, rppd, rhigh) drawn to that" |
| L44 | as/ad/ps/pd refused | stated, README line 303: "A parameter with no bound (as, ad, ps, pd) is refused." |
| L45 | a lower pass is not a 5 Gb/s pass | stated, README line 475: "A run with either is never the gate's pass at 5 Gb/s; it exists for the gate's own passing" |
| L46 | `--profile` | stated, README line 405: "(`--profile` may name another); the eight-phase source is a stand-in (PLAN section 6, Orde" |
| L47 | a parcel module imported by the gate | stated, README line 369: "One route is closed, not left (GF3R3, after WF3b's finding 2): the generator could write a" (GF3R3) |
| L48 | sim/ and spec/ files rested on | stated, README line 280: "every `.py` and `.json` under its own directory (but `controls/`), `spec/` and `sim/`, the" |
| L49 | ESD | stated, README line 362: "the real pad and ESD (the pad model is `pad_model`'s, lumped, partly assumed), any channel" |
| L50 | totals count text lines, not instances | stated, README line 311: "They are counted through the hierarchy, from the interface's subcircuit down: an instance" (GF3R3) |

- **L7** is mended by README line 53: "The gate drives `vdd` from an ideal voltage source (no resistance, no inductance; ...): supply droop and bounce from the stage's own current are not seen."
- **L37** is now stated in the README too, not only in authority.json.

### WF3b's table (a), my 21 rows, each as it ends

| Row | Ends |
|---|---|
| 1 | stated, README line 328: "1. A three-edge effect among the 20 products the design puts onto a pair (every three of {" |
| 2 | stated, README line 331: "2. Effects of four or more edges together. Those on a residual column (45 of the 70 four-e" (GF3R3) |
| 3 | stated, README line 351: "3. At the seven cases other than the search, a worst combination other than the 2 the sear" |
| 4 | stated, README line 354: "4. Clock errors other than the ends of each range (a width that is worst inside a range: s" (GF3R3) |
| 5 | stated, README line 356: "5. The five sentences of A5 above: a tone's peak between phases, frequencies between the l" |
| 6 | stated, README line 358: "6. The random part away from bit 0's held state: the noise analysis is linear, about one o" |
| 7 | stated, README line 359: "7. The terminations' own noise, which is left out (`noisy=0`): the figure is the stage's." |
| 8 | stated, README line 360: "8. Histories longer than the compliance pattern's 40 bits; the width line itself was compu" |
| 9 | stated, README line 362: "9. Mismatch, any corner but the slow one (one temperature, one supply), layout and extract" |
| 10 | stated, README line 364: "10. A stage built to recognise the gate's stimulus and behave differently. 11. The generat" |
| 11 | stated, README line 365: "11. The generator is a process and can do what a process can inside the container (the net" (GF3R3) |
| 12 | stated, README line 389: "12. `env/` is outside the guard; the kit's model files are read-only in the image (WF3). 1" |
| 13 | stated, README line 390: "13. When a run already fails, the gate stops: on the run with no clock error at the search" |
| 14 | stated, README line 393: "14. The uncorrelated jitter at rates other than the highest (cut for time; `--full` runs i" |
| 15 | stated, README line 394: "15. The idle common mode: the interface has no idle state. 16. Return loss in any state bu" |
| 16 | stated, README line 395: "16. Return loss in any state but bit 0's held one, and against any figure (none was read)." |
| 17 | stated, README line 396: "17. The height at one place in the bit; the lone pulse is reported only; polarity in one h" |
| 18 | stated, README line 398: "18. The measurement's own loss: the time step is 1/50 of a bit (`stimulus.max_step_of_ui`)" |
| 19 | stated, README line 402: "19. The screen's ranges allow values no stage would be built with ("The screen's ranges")." (GF3R3) |
| 20 | stated, README line 405: "20. The profile is GF3's stand-in for parcel A's (`--profile` may name another); the eight" |
| 21 | stated, README line 407: "21. A pass against a lower option has the same last line as a pass at the gate's own lines" (GF3R3) |

- **Row 2:** limit 2 is rewritten. Its old "cannot pass" was untrue, and it now gives the scan's sizes.
- **Row 4:** the data edges are stated in limit 4.
- **Row 11:** limit 11 states the module route and what closes it.
- **Row 19:** limit 19 now names the refusals added in C.2.
- **Row 21:** every line says LOWER except a usage message, and a test holds this.

## A. Nothing a parcel's process writes is code to the gate

What was done in check.py:
- **No sys.path change.** check.py no longer changes `sys.path` anywhere. The old line 27, which put the tree's top first, is gone. The gate runs as `python3 -I -B`, so its path is the standard library and the image's site directories only. Run 1 found 12 PATH directories, and no sys.path directory was writable by uid 1000 (Python 3.12.3).
- **The tree's files are loaded by path.** The gate needs seven files from the tree: sim/__init__, kits, phases, spice and spec/__init__, pad, profile. Each is loaded by its path, not by name:
  - `LOAD_FROM` (check.py:52) lists them, and `load_file` (check.py:59) reads and compiles the source itself;
  - nothing comes from `__pycache__`;
  - a package gets an empty `__path__`, so nothing under it is found by name.
- **Every import happens first.** `EARLY_IMPORTS` (check.py:89) is imported when check.py loads, in every mode, before any generator runs. It covers:
  - numpy and its fft, linalg, random and lib;
  - gzip, bz2, lzma, zipfile;
  - ctypes and ctypes.util;
  - multiprocessing and its pool, context, popen_fork, queues, synchronize, connection, reduction and util;
  - queue, threading, pickle, signal, selectors, weakref, traceback, tempfile.
- **Workers are forked.** With `--jobs` above 1, workers come from `multiprocessing.get_context("fork").Pool` (check.py `run_jobs`). Each starts as a copy of the gate's process, with the same modules and the same sys.path; nothing is spawned. `--jobs 1` uses no pool.
- **The module check.** `foreign_modules` (check.py:107) and `import_faults` (check.py:123) look at every module the process holds that has a file:
  - its path, as given or as resolved, must lie under one of Python's own directories, or it must be one of the gate's listed files;
  - once the first generator has started, any module not held just before it (`EARLY`) is a late import.

  The check runs at four points:
  - directly before the first generator (check.py:1491); a fault there stops the gate;
  - in each worker after its run (`pool_job`, check.py:1560); a fault there becomes the run's error;
  - before the last line (`verdict`, check.py:2070);
  - on the error path (`run`, check.py:2110).

  Each fault is a `FAIL` naming the module, and the verdict is `GATE F3: NOT PASSED`.
- **The program found by name.** `BY_NAME = ("ngspice",)` and `programs_now` (check.py:2043-2060) record ngspice's real path and SHA-256 before the first generator. `verdict` takes them again before the last line, and a change is `FAIL   guard: the program ngspice that PATH finds is not the one ...`.

Late imports, from run 1 (`tests/plant_run.py --audit`: an audit hook that starts at the first `subprocess.Popen`, which is the generator):
- **The 11 runs:** the fake simulator in 8 option sets, the error path, and the real gate at `--jobs` 1 and 2.
- **Before the mend:** at `--jobs 1`, 4 modules were first imported after the first generator: numpy.fft and three of its parts. At `--jobs 2` or more there were 21: those four, plus multiprocessing and nine of its parts, queue, socket, array, _multiprocessing, _queue, _socket and _winapi. Late imports showed in 9 of the 11 runs, all but `--only interface` and the error path.
- **After the mend:** 0 late imports in all 11.

Tests, each failing by its own assertion without the mend:
- **`Plant.test_planted_modules_are_never_code_to_the_gate`** (tests:2093). A stand-in generator plants files in a copy of the tree, at the tree's top, and in "both" mode in the gate's directory too:
  - a module of every top-level name run 1 saw imported late, plus WF3b's (`LATE_NAMES`: multiprocessing, queue, socket, array, _multiprocessing, _queue, _socket, _winapi, gzip, bz2, lzma, ctypes, and numpy as a package with fft);
  - ten other standard names (`OTHER_NAMES`);
  - a sitecustomize.py and a .pth;
  - a compiled file in `__pycache__` beside each of the gate's eight own files, carrying the source's time and size.

  The gate runs from `tests/plant_run.py` in four modes: lower `--jobs` 2 and 1, `--only jitter --jobs 3`, and `--profile`. It runs twice in each mode with the plants in place, then once on the error path. Each time, the test checks that:
  - no "PLANTED" line appears;
  - the last line and the exit code equal an honest run's;
  - the audit shows 0 late imports;
  - in "both" mode, the guard names each planted .py in the gate's directory.
- **`Plant.test_the_gate_imports_everything_before_the_generator_and_changes_no_path`** (tests:2122).
- **`Plant.test_a_foreign_module_or_a_late_import_is_a_fail_by_name`** (tests:2133).
- **`Plant.test_a_program_found_by_name_that_changes_is_a_fail`** (tests:2167).
- **`Rule.test_a_foreign_module_before_the_first_generator_stops_the_gate`** (tests:1896). It includes the error path: `FAIL   LOWER: the gate stopped: ValueError: x`, then the module's FAIL line.
- **`Jobs.test_a_worker_that_imports_late_ends_its_run_by_name`** (tests:1796).

Breaks (breaks.py:150-174), one for each part of A.1 and A.2:
- GF3R3 A1: sys.path again.
- A2: the tree's files imported by name, through `__pycache__`.
- A3: numpy's file openers not imported early.
- A4: a foreign module not seen.
- A5: a late import not seen.
- A6: a worker's imports not checked.
- A7: the program not checked again.
- A8: no check before the first generator.
- A9: no check before the last line on the error path.

README: limit 11 states the route and what closes it, and adds what the check cannot see:
- a module that ran and then took itself out of `sys.modules`;
- a standard module reading a file the parcel wrote as its input;
- a module with no file;
- anything in Python's own directories, which the user cannot write.

### A.4: the programs the gate and its tests start

Found by a Python search of every .py under `cells/txstage/gate/`, and of sim/spice.py, which the gate loads. The search terms were subprocess, Popen, os.system, os.exec, spawn, shutil.which and CDLL.

| File:line | Call | By name through PATH? | Before or after the first generator | Could a parcel's process put a program of that name earlier on PATH in the image? |
|---|---|---|---|---|
| check.py:785 | the generator: `sys.executable -I -B GENERATOR` | no; sys.executable is an absolute path | it is the generator | no |
| sim/spice.py:67 (not mine; LOAD_FROM loads it) | `["ngspice", "-b", "deck.spice"]` | **yes** | after | not in this image. Run 1: all 12 PATH directories are unwritable by uid 1000, and the env passed is the gate's own with PATH unchanged. The gate's part is closed: `programs_now` (check.py:2046) takes ngspice's real path and SHA-256 before the first generator, and `verdict` takes them again before the last line; a change is `FAIL   guard: ...`. Making it an absolute path is a change to sim/spice.py, which is the lead's to make in the seam. |
| check.py:1342 | `ctypes.CDLL(None)` for prctl | not a program: the process's own symbols | before | no |
| check.py:2050 | `shutil.which("ngspice")` | the lookup itself; starts nothing | before, and before the last line | as above |
| tests/breaks.py:224 | `sys.executable -I -B -m unittest` | no | the harness's own | no |
| tests/test_gate_f3.py (the Python children of the tests, e.g. `Plant.runner`) | `sys.executable -I -B ...` | no | the tests' own | no |
| tests/plant_run.py | an audit hook on `subprocess.Popen`; it starts nothing | - | - | - |

ngspice reads the gate's `.spiceinit`: `SPICE_USERINIT_DIR` is the run's own directory, and the gate writes the file there from sim/kits. Whether ngspice reads any other start-up file that the parcel's process could write is not verified.

## B. Effects of four or more edges

### B.1: the algebra

Script `gf3r3_audit/alias.py` works from the design in authority.json alone. Its output is run 2's `build/gf3r3_2/alias_out.txt`: 56 lines, the same line for line as the desktop run (compared with Python).

Design: free edges p0 p1 p2 p3 d1 d2, with d0 = p0p1d1d2 and d3 = p2p3d1d2. That gives 37 fitted terms (the constant, 8 edges, 28 pairs) and 27 residual columns.

| Edges | Products | On the constant | On an edge | On a pair | On a residual column |
|---|---|---|---|---|---|
| 3 | 56 | 0 | 0 | 20 | 36 |
| 4 | 70 | 0 | 10 | 15 | 45 |
| 5 | 56 | 2 | 6 | 30 | 18 |
| 6 | 28 | 1 | 6 | 12 | 9 |
| 7 | 8 | 0 | 2 | 6 | 0 |
| 8 | 1 | 0 | 0 | 1 | 0 |

**The multiplexer triples:**
- d0p0p2 lands on residual column 110110.
- d1p1p3 lands on 011010.
- d2p0p2 lands on 100101.
- d3p1p3 lands on 110110, the same column as d0p0p2.

**Each residual column holds four products of 3 to 6 edges.** Examples of products that fold onto fitted terms:
- p0p2d0d3 onto the pair p1p3;
- p0p1p2p3 onto the pair d0d3;
- p1d0d1d2 onto the edge p0.

This agrees with WF3b: 25 of the 70 four-edge products and 38 of the 56 five-edge products fall on fitted terms, two of the five-edge ones on the constant. The README's table under "The clock errors" is made from this output.

### B.2: choice (b), the limit stated truly

**Why (b).**
- The cheapest design that sees every product of 3, 4 and 5 edges is the 128-run half fraction. It costs 64 more runs on every run and every control: about 43 minutes at 40.3 s a run, the time of the lead's second pass_sst run. It still folds the products of 6, 7 and 8 edges onto fitted terms.
- Adding a few combinations outside the fraction cannot be shown to catch a folded product whose sign and slot are unknown. In the scan, the stages that pass while held above their truth are narrowest at combinations the fit does not rank narrowest.

The lead decides whether (b) stands. No line was weakened.

**Size.** Scan script `gf3r3_audit/scan.py`, run 2, output `build/gf3r3_2/scan.txt`. It takes all 91 folded products of 4 to 8 edges, each alone, at both signs and on each slot. Each goes on the tests' later-of stage at the search case, at 1, 2.5, 5 and 10 ps.

The most a stage that still passes was held above its truth:

| Product's amplitude | Held above the truth |
|---|---|
| 1 ps | 0.0054 UI (1.07 ps) |
| 2.5 ps | 0.0121 UI (2.43 ps) |
| 5 ps | 0.0246 UI (4.93 ps) |
| 10 ps | 0.0500 UI (10.00 ps) |

The excess is about the product's own amplitude, and it grows with it.

Stages that pass while held above their truth:

| Amplitude | Four-edge, of 200 | Five-edge, of 304 |
|---|---|---|
| 1 ps | 47 | 65 |
| 2.5 ps | 47 | 65 |
| 5 ps | 44 (3 failed) | 59 |
| 10 ps | 6 (194 failed) | 10 |

**W1**, WF3b's stage, is held at 0.8895 UI against a true 0.8584 UI (+0.0311 UI), and it passes.

**Plain sentence near the top:** README line 33, "What a PASSED does not say, in plain words: ... A stage whose width depends on four or more clock edges together can be held wider than it truly is, and pass, with nothing in the fit showing it ...".

**Physical cause** (limit 2): a boundary set by more than the multiplexer's three edges.
- One case is a node that keeps charge from the slot before, so that slot's edges join this slot's.
- Another is a later-of over more than three edges.

The size is the effect's own amplitude, and nothing the gate measures bounds it.

**Also corrected.** Limit 2 used to say that products on residual columns "cannot pass". That was untrue for a product smaller than the residual's line, 0.0025 UI (0.5 ps): such a product passes and is charged twice its residual. The README now says so.

### B.3: the optimism line and the triple rule

**What the optimism line sees.** README step 5, "What this line sees:" (line 144): the fit's error at the 2 combinations it predicts narrowest outside the fraction, and nothing else. An effect folded onto another term that narrows some other combination is not among them unless it also changes the ranking.

**The rule now in `design_faults`** (check.py 1188): every slot's triple p k, p k+2, d k+2 must fall on a residual column. A design that puts one on a fitted term is refused by name.

- **Test:** `Model.test_a_design_that_puts_a_multiplexer_triple_onto_a_pair_is_refused`. It uses WF3b's d0 = p0p1p2d1d2, which is of resolution V (asserted) but puts slot 1's p1 p3 d3 onto p0 d0. It also checks the refusal through `authority_faults`, and that the real design is not refused.
- **Break:** GF3R3 B3.

### B.4: the limit stages run

`LimitStages.test_each_limit_stage_does_what_the_readme_says` runs every stage of `LIMIT_STAGES` through the whole judging on the stand-in. The stages are D, E, T3a to T3d, and two added ones: W1, and P4 (p0p2d0d3, +5 ps on slot 1).

For every stage it asserts no FAIL at the search case, a residual of at most 0.0005, and an optimism within its tolerance. Then per stage:

| Stage | Asserted (UI) |
|---|---|
| T3a, T3b, T3d, P4 | held at most the truth + 0.002 |
| T3c | held above the truth by more than 0.005 and by at most 0.0097 + 0.001 |
| W1 | held above the truth by more than 0.005 and by at most 0.0311 + 0.001 |
| D | held above the 21-point grid's truth by more than 0.05 and at most 0.0998 + 0.001 |
| E | the 5 Gb/s, 3.5 dB, bottom width passes its line while its truth is below the line, by at most 0.0750 + 0.001 |

Run 2's figures, `build/gf3r3_2/limit_figs.txt` (held / truth, UI):

| Stage | Held | Truth |
|---|---|---|
| D | 0.8895 | 0.8897 (grid 0.7897) |
| E at 5 Gb/s, 3.5 dB, bottom | 0.9200 | 0.8450 (line 0.8826) |
| T3a | 0.8870 | 0.8898 |
| T3b | 0.8896 | 0.8898 |
| T3c | 0.8744 | 0.8647 |
| T3d | 0.8644 | 0.8647 |
| W1 | 0.8895 | 0.8584 |
| P4 | 0.8649 | 0.8750 |

P4 is the plain product: ±5 ps on slot 1 by the sign of p0p2d0d3.
- On the tests' later-of stage it is held below its truth.
- On WF3b's own base stage it was held 0.025 UI above.
- The scan finds products of the same order held up to 0.0246 UI above on this stage.

So for this kind of effect the README states limit 2's size, not P4's figure.

The upper bounds above were added after run 3a and are in f24a570. Run 3 is the first run of them.

## C. Values held to what is written

### C.1: tone_phases and every AUTHORITY_KEYS row

**tone_phases.** `AUTHORITY_KEYS` holds tone_phases at 8 to 64 (check.py 404). `Authority.test_tone_phases_is_eight_or_more` checks that 7 is refused, 8 taken, 64 taken, 65 refused and 1 refused.

**Every row as literals.** `WRITTEN_AUTHORITY` (tests 345 to 413) writes each row's kind and both bounds as literals in the test file.
- `Authority.test_every_row_is_the_one_written_here` holds every row of the code to those literals.
- `Authority.test_each_key_is_held_to_its_kind_and_range` takes its end cases, and the cases just past the ends, from the literals, not from the code.

**The wide bounds.** They are not narrowed. README line 94 says: "The gate does not judge whether `authority.json`'s values are sensible; a reviewer of a change to that file must."

**Breaks:** WF3b A1 (tone_phases down to 1), A2 (the ideal tolerance up to 1 UI), A3 (worst_simulated down to 0).

### C.2: the screen

check.py `screen` now refuses:
- **A count that is not whole:** `WHOLE_PARAMS` = ng, m, mm_ok, b.
- **A parameter given twice.**
- **A kit device given a number of nodes other than its subcircuit in the kit has.** `interface.kit_device_nodes` gives 4 for each transistor, 3 for rsil, rppd and rhigh, and 2 for cap_cmim. Run 2 read these from the image's model files (`build/gf3r3_2/kit_nodes.txt`: the `.subckt` lines of the mod and mismatch libs).
- **A cell that instantiates itself, or a cycle of subcircuits.**
- **The global ground in any case:** `0`, `gnd`, `GND`, `Gnd`.

Tests:
- `Screen.test_each_kit_device_at_its_ends_and_past_them`: each of the eight devices, each parameter at both ends and past them, a parameter given twice, and one node too many and one too few.
- `Screen.test_counts_are_whole_and_the_transistor_counts_at_their_ends`:
  - ng, m and mm_ok at 1.5 or 0.5 refused;
  - m at 1000 taken and 1001 refused;
  - ng at 1000 taken and 1001 refused;
  - mm_ok at 1 taken.
- `Screen.test_a_cell_that_instantiates_itself_or_a_cycle_is_refused`.
- `Screen.test_the_global_ground_in_capitals_is_refused`: GND, Gnd, gnd, 0.

Breaks: GF3R3 C2a (node count), C2b (twice), C2c (whole), C2d (itself), C2e (cycle), and WF3b C3 (GND).

### C.3: the totals through the hierarchy

`stage_totals` counts down from the interface's subcircuit through every instance. A transistor with no w is counted but its width is left out, and the printed line says so: "(N with no w given, not in the width)".

`Screen.test_the_totals_count_instances_through_the_hierarchy` uses one slice three times. It expects:
- 6 nmos (3 of them without w) for 30 um;
- 3 pmos for 60 um;
- resistors of 50, 50, 50 and 600 ohm;
- every sum finite.

The stub's own totals are unchanged: 209 nmos at 682.43 um, 209 pmos at 2135.89 um, and 7 resistors from 56 to 600 ohm, 2224 ohm in all, as in `controls/pass_sst.txt` line 6.

Breaks: GF3R3 C3a and C3b.
- In part b2, C3a was ERROR ONLY: the test indexed `tr["sg13_lv_nmos"]`, which is absent under the break.
- Since 52dca74 the test first asserts `sorted(tr) == ["sg13_lv_nmos", "sg13_lv_pmos"]`.
- In part b4, on 15b84ad, the test caught both C3a and C3b by its own assertion.

## D. Tests that hold what the README says

### D table: WF3b's 21 missed breaks

| Break | What it does | Held by (tests line) | In the harness | Run here |
|---|---|---|---|---|
| S4 | the showing prints half each term's move | Model.test_the_showing_prints_each_edges_move_end_to_end (1081): an edge's move of 10 ps printed as 10 ps within 0.3 | WF3b S4 | not run here (handed to the lead) |
| S5 | a closed eye at a simulated worst combination counted as no optimism | Judge.test_a_closed_eye_at_a_worst_combination_is_no_trusted_optimism (1588) | WF3b S5 | caught (gf3r3_b3) |
| S6 | the fit's own refusal of a closed eye on the run with no clock error dropped | an equivalence. `clock_search` is reached only after `run_and_judge`'s early stop, which returns on that same run first ("the eye is closed"), so the dropped branch is never taken. The stop itself is held by Judge.test_a_closed_eye_on_the_run_with_no_clock_error_stops_the_gate_by_name (1596) | left out; the reason is beside the list (breaks.py 180) | - |
| S7 | the optimism line at 0.3 of its tolerance | Judge.test_an_optimistic_fit_fails_on_both_sides_of_its_line (1393) | WF3b S7 | caught (gf3r3_b1); detail under For the lead only, item 4 |
| X9 | the ideal control's tolerance doubled | Judge.test_the_ideal_control_is_held_to_its_tolerance_by_value (1544): spreads 0.6 to 1.4, the literal 0.002, some cases between 0.002 and 0.004 off | WF3b X9 | not run here (handed to the lead) |
| L1 | an empty reason under rests_on taken | Lines.test_a_reason_is_required (265): "", 0, None | WF3b L1 | caught (gf3r3_b3) |
| A1 | tone_phases down to 1 | Authority.test_tone_phases_is_eight_or_more (434), Authority.test_every_row_is_the_one_written_here (426) | WF3b A1 | not run here (handed to the lead) |
| A2 | the ideal tolerance up to 1 UI | Authority.test_every_row_is_the_one_written_here; test_each_key_is_held_to_its_kind_and_range (407) | WF3b A2 | not run here (handed to the lead) |
| A3 | worst_simulated down to 0 | the same two | WF3b A3 | not run here (handed to the lead) |
| C3 | GND in capitals let through | Screen.test_the_global_ground_in_capitals_is_refused (704) | WF3b C3 | caught (gf3r3_b3) |
| E1 | the early height check at half its line | Judge.test_the_early_stop_is_each_line_at_its_own_value (1563): height at 0.75 x line and line - 0.5 mV | WF3b E1 | not run here (handed to the lead) |
| E3 | the early AC common-mode check never stops | the same (line + 1 mV), and end to end (cm_ripple 0.06 on the run with no clock error: the stop, one run) | WF3b E3 | not run here (handed to the lead) |
| X1 | an option given twice taken | Rule.test_options (1977): --seed twice, --jobs twice | WF3b X1 | not run here (handed to the lead) |
| X3 | the control's width closure not scaled at the lower rate | Judge.test_the_control_width_is_scaled_to_the_lower_rate (1602) | WF3b X3 | caught (gf3r3_b3) |
| X5 | the profile not hashed | Judge.test_the_profile_is_among_the_files_the_guard_hashes (1609): since 15b84ad, profiles/ihp-sg13g2.json, a profile outside the directories the guard walks, is among the files, and absent when another profile is given | WF3b X5 | missed in part b3 (with the old test, on 5d56b27); caught in part b4 (on 15b84ad) by this test |
| X7 | jitter at the highest rate in a lower run | an equivalence. In a lower run the rates run are [R] and srate = max(rates) = R, so `[srate] == rates`. With neither --full nor a lower rate, the two lines are the same line | left out; the reason is beside the list | - |
| D1 | the width at another case held as the widest run | Judge.test_width_and_height_at_other_cases_are_the_least_of_their_runs (1514): 5 3.5 bottom and 2.5 6.0 top, one run late by 0.12 UI at every fifth boundary | WF3b D1 | caught (gf3r3_b3) |
| D2 | the height at another case held as the highest run | the same, one run at amp 0.3 | WF3b D2 | not run here (handed to the lead) |
| D3 | de-emphasis judged on the first run only | Judge.test_deemphasis_is_judged_on_every_run_of_the_case (1529): 5 6.0 bottom, the case's last run at db_scale 1.4 | WF3b D3 | caught (gf3r3_b3) |
| D4 | the jitter's least tone taken | Judge.test_the_jitter_is_the_worst_tone_when_the_tones_differ (1535): 100 MHz, then 1 MHz, at 1.5 ps | WF3b D4 | not run here (handed to the lead) |
| D5 | a pad leaf without pad_loss_ui skipped | Lines.test_a_pad_leaf_absent_is_a_fault (275) | WF3b D5 | not run here (handed to the lead) |

### The README's table of FAIL branches, row by row

Each row lists the tests, their cases as they stand in the test file, and the breaks they catch. The README's own table is at README line 435.

Breaks from before this round are named as the harness names them. Their catches come from the earlier harness runs and from WF3b's run; this round I ran only the parts under F.

1. **Width after the search.**
   - Tests:
     - `Judge.test_a_slow_clock_path_fails_width_only_and_stops_after_the_search` (sens 1.6): only the search width FAILs, the run says "stopped early", and there are 1 + 64 + 2 tran jobs, all at 5 6.0 top.
     - `..._held_width_takes_the_fits_least_less_twice_its_largest_residual` (triple 0.2 ps): the residual is above 0.0008, the charge is twice the residual, and the width is the least less the charge; also a fit 0.02 narrower.
     - `..._the_combinations_run_are_the_fits_narrowest_by_its_own_ranking`: a ranking made by the test.
     - `Attack.test_every_stage_of_pairs_is_held_to_its_true_narrowest`: the STAGES, each held at most its truth + 0.002, and one below the line FAILs.
   - Breaks: "the stop after the search never stops", "the width held ignores the fit of the 256", "the widest combinations simulated, not the narrowest", "the fit's narrowest simulated from inside the fraction", "the residual not charged", WF3 M2, WF3 M3.
2. **The fit's residual.**
   - Test: `Judge.test_the_fits_residual_is_held_on_both_sides`, with a three-edge effect at 0.9 and 1.1 times the tolerance.
   - Breaks: "the residual's line at 1.9 times its tolerance", "a residual beyond its tolerance still charged and trusted".
3. **The fit's optimism, both sides.**
   - Test: `Judge.test_an_optimistic_fit_fails_on_both_sides_of_its_line`, with an extra of tol - 0.001 (no FAIL) and tol + 0.001 (FAIL and a width that is not a number).
   - Breaks: "the fit's optimism not checked", WF3 M11, "an optimistic fit's charge still trusted", WF3b S7.
4. **Optimism, a closed eye.**
   - Test: `Judge.test_a_closed_eye_at_a_worst_combination_is_no_trusted_optimism`, with the first worst combination garbled; the FAIL line is matched word for word.
   - Break: WF3b S5.
5. **The early stop.**
   - Test: `Judge.test_the_early_stop_is_each_line_at_its_own_value`. It calls `early_faults` with every figure at its line (no fault) and one past it (one fault, named):
     - height at 0.75 x line and at line - 0.5 mV;
     - AC common mode at line + 1 mV;
     - width at line - 0.001 UI;
     - swing at both ends ± 1 mV;
     - de-emphasis at both ends ± 0.05 dB.

     It then runs end to end with cm_ripple 0.06 on the run with no clock error.
   - Breaks: "the early stop never stops", "the early check finds nothing", WF3b E1, E3.
6. **A closed eye on the run with no clock error.**
   - Test: `Judge.test_a_closed_eye_on_the_run_with_no_clock_error_stops_the_gate_by_name`, with that run garbled; it checks the FAIL line and that there is one tran job.
   - Break: "the early check finds nothing" (S6 is an equivalence).
7. **Each line at a case other than the search.**
   - Test: `Judge.test_each_line_in_a_case_other_than_the_search`, at 5 3.5 bottom: amp 0.3, amp 0.6, db_scale 1.4 and 0.55, cm_ripple 0.06.
   - Breaks: "the height line halved", "the swing window made one-sided", "the de-emphasis window made one-sided", "the AC common-mode line dropped".
8. **Width and height at other cases, held as the least.**
   - Test: `Judge.test_width_and_height_at_other_cases_are_the_least_of_their_runs`, at 5 3.5 bottom and 2.5 6.0 top. The case's last run is either late by 0.12 UI at every fifth boundary or at amp 0.3. The case FAILs, and the line says "least of 2" or "least over 2".
   - Breaks: WF3b D1, D2.
9. **De-emphasis.**
   - Tests: `Judge.test_deemphasis_window_both_ways` (1.4 and 0.55 FAIL, 1.0 does not); `Judge.test_deemphasis_is_judged_on_every_run_of_the_case` (5 6.0 bottom, the last run at db_scale 1.4).
   - Breaks: "the de-emphasis window made one-sided", WF3b D3.
10. **AC common mode.**
    - Test: `Judge.test_ac_common_mode_line` (cm_ripple 0.06).
    - Break: "the AC common-mode line dropped".
11. **A figure that is not finite.**
    - Test: `Judge.test_a_figure_that_is_not_finite_fails_by_name` (a nan height).
    - Break: "the finiteness test of judged figures made a no-op".
12. **The ideal control.**
    - Tests: `Judge.test_the_ideal_control_judges_every_case_on_both_sides` (spreads 0.0 and 1.6: 8 FAILs each); `Judge.test_the_ideal_control_is_held_to_its_tolerance_by_value` (spreads 0.6 to 1.4, the literal 0.002).
    - Breaks: "the ideal control's tolerance dropped", WF3 M9, WF3b X9.
13. **The pad control.**
    - Tests: `Judge.test_control_both_ways` (triple_tau 36 and a 5 ps wobble on the triple run; height both sides); `Judge.test_the_control_width_is_scaled_to_the_lower_rate` (the hand model's figure times 2.5/5).
    - Breaks: WF3 M8, "the control's width closure held on its high side only", "the control's height closure not held", WF3b X3.
14. **Uncorrelated jitter.**
    - Tests: `Judge.test_uncorrelated_jitter_line` (a 1.5 ps tone FAILs); `Judge.test_the_jitter_is_the_worst_tone_when_the_tones_differ` (100 MHz, then 1 MHz, at 1.5 ps; the FAIL names that tone); `Judge.test_jitter_with_a_phase_or_a_tone_missing_or_noise_fails` (a tone dropped, 10 MHz dropped, noise 2e-6).
    - Breaks: "a tone with a phase missing accepted", WF3 M10, "the random part dropped", "each phase's mean removed from the tone's figure", "half the tone phases run", WF3b D4.
15. **Polarity.**
    - Test: `Judge.test_polarity` (-1).
    - Break: "polarity not checked".
16. **The guard's files include the profile.**
    - Test: `Judge.test_the_profile_is_among_the_files_the_guard_hashes`.
    - Break: WF3b X5.
17. **The lines and authority.json.**
    - Tests: `Lines`; `Authority` (`WRITTEN_AUTHORITY`; tone_phases 7, 8, 64, 65, 1).
    - Breaks: the first twenty of the list, WF3b A1 to A3, L1, D5.
18. **A module not the gate's, or imported late; a program found by name that changes.**
    - Tests: `Plant` (four tests), `Rule.test_a_foreign_module_before_the_first_generator_stops_the_gate`, `Jobs.test_a_worker_that_imports_late_ends_its_run_by_name`.
    - Breaks: GF3R3 A1 to A9.

**Harness** (tests/breaks.py):
- A break counts as caught only when a test that passed on the unbroken copy FAILs by its own assertion (`by_fail`, the lines starting "FAIL ").
- Counted apart as ERROR ONLY, and not as a catch: an ERROR, a run that times out (1800 s), or a passed test that no longer runs.
- The last line reads "N of M breaks caught by a test's own assertion; E only by an error (not caught); K missed". The README states the counting in its section "The gate's own tests".
- Since e8cbad4, the baseline also fails unless every test that ran is found by name in the output. In run 3's output one test printed onto its own result line, so the harness's name pattern found only 106 of 107. A test missing from the names is not among those that passed unbroken, so its FAIL under a break would not have counted.
- The break that rests on that test is A7, the program check. Part b2 ran it on 5d56b27, and that test caught it.

## E. The text and the figures

- **LOWER.** `MARK` is set from `lower_args(argv)` in `main` and reset in `run`.
  - It marks the `told()` lines, the summary line of counts, "part run", "the longer run", and the error path's `FAIL   LOWER: the gate stopped: ...`.
  - The last line stays `GATE F3: PASSED` or `GATE F3: NOT PASSED`, because gates/run reads it.
  - A usage message (exit 2) is printed before the options are read and is not marked.
  - `Rule.test_every_line_of_a_lower_run_says_lower_but_the_verdict` reads every line of three outputs: a lower run, a failing generator's run, and an error.
  - Breaks: GF3R3 E1, E2, E3. README "The lower line" and limit 21 say the same.
- **The data edges.** Limit 4 says they are not moved (README line 355).
- **116, not 118.** README line 504: 1 + 64 + 2 + 14 + 3 + 32 = 116 stage runs, plus 16 ideal runs, makes 132 runs. The passing control's own total checks it: 124 = 16 + (1 + 64 + 2 + 6 + 3 + 32) (pass_sst.txt:66).
- **The lower run's ideal controls.** README line 466: the ideal control is run and judged at every case of every rate, including the four at 5 Gb/s (pass_sst.txt lines 16, 18, 20, 22).
- **The stub's docstring** (stubs/sst_stub.py): at 2.5 Gb/s the stub passes every line except the 0.01 UI jitter allotment. Its figure is 0.0762 UI, held to 0.08 UI, a lower line chosen after the figure was seen.
- **L7, the supply.** README line 53: an ideal voltage source, so droop and bounce from the stage's own current are not seen.
- **L40, the pad control's height side.** README line 117: with an expected closure of 0 mV, the height side holds only that three times the pad's capacitance moves the height by no more than 20 mV either way. The width side shows that the gate sees the capacitance.
- **Also:**
  - README limit 18 now gives the redone time-step figure.
  - The top paragraph covers the error path's lines.
  - The tests' leftovers sentence now says what run 3 found: two files, `netlist_slower.spice` and `profile_slower.json`, and no `__pycache__`. Plant works in a temporary copy.
  - The Time section's figures for the failing controls are now run 3's: 38 to 47 s.
  - The noise band is stated as assumed.
  - "50 squares" is gone.

### Figures

Every figure in a README paragraph or an authority.json text changed this round, and every figure WF3b marked wrong or not checked. Place is the line in my final tree.

| Place | As written | Source | Redone |
|---|---|---|---|
| README 33 | 64 of the 256; 0.0246 UI, 4.9 ps, for an effect of 5 ps | the design (2^6, 2^8); build/gf3r3_2/scan.txt line 27 | 64, 256; 0.0246 UI (4.93 ps) |
| README alias table (169) | rows 3 to 8 | build/gf3r3_2/alias_out.txt lines 3, 5, 8, 12, 16, 19 | equal, each row |
| README after the table | 25 of 70, 38 of 56, 19 of 28, all 7- and 8-edge | alias_out: 10+15; 2+6+30; 1+6+12; 8; 1 | 25; 38; 19; 9 |
| README after the table | 128 runs; 64 runs more, about 43 minutes | 2^7; 4991 s / 124 runs = 40.3 s a run (controls/MACHINES.txt, the lead's second run) | 64 x 40.3 = 2577 s = 43.0 min |
| README limit 2 (331) | 45/70, 18/56, 9/28 on residual columns; 25, 38, 19 and all 9 folded; 91 | alias_out | 45, 18, 9; 25+38+19+9 = 91 |
| README limit 2 | 0.0025 UI, 0.5 ps at 5 Gb/s | authority.json fit_residual_tolerance_ui; scan.txt line 1 | 0.0025 x 200 ps = 0.5 ps |
| README limit 2 | 0.0054 UI (1.07 ps) at 1 ps; 0.0121 (2.43) at 2.5; 0.0246 (4.93) at 5; 0.0500 (10.00) at 10 | scan.txt lines 25-28 | equal; ps = UI x 200 |
| README limit 2 | about a quarter at 1 to 5 ps; 47 of 200 at 1 ps; at 10 ps 6 four-edge and 10 five-edge still pass | scan.txt lines 4-11 | 47/200 = 0.24, 65/304 = 0.21, 44/200, 59/304; 6; 10 |
| README limit 2 | each of the 27 holds four products of 3 to 6 edges; 36 triples | alias_out lines 26-53 | 27 x 4 = 108 = 36+45+18+9 |
| README limit 2, LIMIT_STAGES table | W1 0.8895 against 0.8584, +0.0311 UI | build/gf3r3_2/limit_figs.txt | 0.8895 - 0.8584 = 0.0311 |
| README LIMIT_STAGES table | P4 0.8649 against 0.8750, -0.0101 | limit_figs.txt | equal |
| README limits 1, 3, 4 | T3c 0.8744/0.8647, 0.0097 UI (1.9 ps); E 0.9200/0.8450, line 0.8826; D 0.8895/0.7897 | limit_figs.txt (and WF3b's run 2) | equal; 0.0097 x 200 = 1.94 ps |
| README limit 11 (365) | 4 modules at --jobs 1, 21 at --jobs 2; seven files | build/gf3r3_1/summary.txt and pre_*.txt; LOAD_FROM | 4; 21; 7 |
| README limit 18 (398) | 0.0004 UI (0.94503 against 0.94547) | build/gf3r3_3a/step_probe.txt | 0.00044 |
| authority.json stimulus.max_step_note | 0.0005 UI (0.9450 against 0.9455) | GF3R's probe (not kept); redone in run 3a | 0.94547 - 0.94503 = 0.00044. Rounded to four places, 0.9455 - 0.9450 = 0.0005, so the note's 0.0005 is the difference of the rounded figures. The note is not changed; README limit 18 says this |
| README Time (504) | 1+64+2+14+3+32 = 116; 108 = 1+64+2+6+3+32; 132 runs; 88 to 95 min | check.py run_and_judge (2 runs at each of 7 other cases, the control's triple, noise, return loss, 4 tones x 8 phases); pass_sst.txt:66 (124 = 108 + 16) | 116; 108; 132; 132 x 40 s = 88.0 min, x 43 s = 94.6 min |
| README Time | 4 tones at 8 phases are 32 stage runs | 4 x 8 | 32 |
| README 430 | 0.8557 UI at p-+-+ d-+-+ | fail_clock_pair.txt:29 | unchanged, see For the lead only, item 3 |
| README "The lower line" (466) | 16 ideal runs; the four at 5 Gb/s | pass_sst.txt:66 (124 - 108); lines 16, 18, 20, 22 | 16; 4 |
| README screen counts (305) | four, three, two nodes | build/gf3r3_2/kit_nodes.txt | 4, 3, 2 |
| authority.json kit_device_nodes.counts | lv/hv nmos/pmos 4; rsil, rppd, rhigh 3; cap_cmim 2 | kit_nodes.txt (sg13g2_moslv_mod.lib 66 and 155, moshv 66 and 155, resistors_mod.lib 45, 181, 113, capacitors_mod.lib 64, and the mismatch libs) | equal |
| README totals (311) | 418 transistors, seven resistors, no capacitor | pass_sst.txt lines 5-6 | 209 + 209 = 418; 7, 56 to 600 ohm, 2224 ohm |
| stubs/sst_stub.py docstring | 0.0762 UI; 0.08 UI | pass_sst.txt:64 | 0.0758 + 0.0003 = 0.0761 as printed (0.0762 from unrounded figures, as WF3b found) |
| README (WF3b's 254) "50 squares" | removed | - | no figure now |
| README (WF3b's 387) 118 | now 116 | as above | 116 |
| tests: LimitStages bounds | 0.0097, 0.0311, 0.0998, 0.0750 (each + 0.001) | limit_figs.txt | 0.8744-0.8647; 0.8895-0.8584; 0.8895-0.7897; 0.9200-0.8450 |
| README Time (501) | 38 to 47 s; the speaking stub 0 s; 56 to 59 s in GF3R2's run E | build/gf3r3_3/fail_*.{1,2}.txt and pass_sst_5gbps.{1,2}.txt, last line but one: 44, 43, 47, 40, 38, 40; fail_speaks 0, 0; MACHINES.txt section 1 | least 38, most 47 |

## F. Runs

Every run went through `startgate.sh GF3R3` and `OPENPHY_ENV_HOST=aibox python -I env/run`, one process at a time. Each was booked and released on the TimeSheet as OpenPHY/GF3R3.

- **Desk times** are -0700, from `date` on the desktop.
- **Container times** are +0100, from `date` inside the container. For example, 07:33:50 +0100 is 23:33:50 -0700.
- **Load** is the first figure of /proc/loadavg in the container, at the start, middle and end.
- **Waiting:** while the break parts ran, I held an ssh client to aibox open while aibox ran `Start-Sleep` for up to 170 s at a time, then read the task's output. The rules allow an idle ssh client. Nothing busy ran for it on either machine. The ledger entry at 00:49 says so.

| Run | Booking | Desk start -> end | Container start -> end | Load start / mid / end | What | Last lines |
|---|---|---|---|---|---|---|
| 1 | B1230 | 23:29:45 -> 23:41:25 | 07:33:50 -> 07:41:25 | 7.27 / 7.42 / 7.57 | import audit, 11 runs before the mend and 11 after; PATH and sys.path writability; tests on a draft | summary.txt "post real jobs 2: EXIT 1 0 late"; tests.txt "Ran 84 tests in 52.800s", "FAILED (failures=3)" (the draft's, mended) |
| 2 | B1235 | 23:45:29 -> 23:53:19 | 07:48:50 -> 07:53:19 | 7.15 / 7.14 / 10.76 | kit node counts, alias.py, limit_figs.py, scan.py, tests | tests.txt "Ran 107 tests in 134.116s", "FAILED (failures=6, errors=3)" (mended: see below) |
| 3a | B1238 | 23:56:23 -> 00:04:41 | 07:57:34 -> 08:04:42 | 9.82 / 11.81 / 9.89 | the tests once; step_probe.py | "Ran 107 tests in 314.088s", "OK"; "step 1/100 of a bit: open True, width 0.94547 UI, height 463.68 mV, 72.7 s" |
| 3 | B1239 | 00:05:24 -> 00:20:55 | 08:06:20 -> 08:20:55 | 9.75 / 7.99 / 11.93 | on f24a570: the four short kept runs twice each from throwaway copies; the tests twice | summary.txt "fail_speaks: SAME (10 lines)", "fail_third_strength: SAME (28 lines)", "fail_slow_phase: SAME (27 lines)", "pass_sst_5gbps: SAME (26 lines)", "test names: the same (106)"; tests.1.txt "Ran 107 tests in 311.267s", "OK"; tests.2.txt "Ran 107 tests in 301.250s", "OK" |
| b1 | B1245 | 00:22:39 -> 01:01:47 | 08:22:45 -> 09:01:47 | 9.79 / - / 11.28 | breaks on b47acff: tests twice; WF3b S7, GF3R3 A1 A2 A4 A5 A8 B3 | breaks.txt "7 of 7 breaks caught by a test's own assertion; 0 only by an error (not caught); 0 missed" |
| b2 | B1259 | 01:04:52 -> 01:50:15 | 09:05:07 -> 09:50:15 | 9.54 / - / 8.43 | breaks on 5d56b27: tests twice; GF3R3 A3 A6 A7 A9 C2a C3a E1 | breaks.txt "6 of 7 breaks caught by a test's own assertion; 1 only by an error (not caught); 0 missed" |
| b3 | B1275 | 01:51:57 -> 02:36:23 | 09:52:05 -> 10:36:23 | 8.32 / - / 11.97 | breaks on 5d56b27: tests twice; WF3b S5 D1 D3 X3 X5 L1 C3 | breaks.txt "6 of 7 breaks caught by a test's own assertion; 0 only by an error (not caught); 1 missed" |
| b4 | B1292 | 02:43:47 -> 03:07:34 | 10:44:05 -> 11:07:35 | 10.75 / - / 11.62 | breaks on 15b84ad: tests twice; GF3R3 C3a C3b, WF3b X5 (after the mends) | breaks.txt "3 of 3 breaks caught by a test's own assertion; 0 only by an error (not caught); 0 missed" |

Run 2's nine faults were all in the tests. Each was mended:
- **The Plant netlist store:** the netlists are now stored once, after the first honest run.
- **The two closed-eye tests:** they used a low amplitude that does not close the eye; the pattern is now garbled instead.
- **The other-case width override:** it cancelled against the clock errors; a late boundary is now used.
- **D3:** moved to a case whose last run is the sorted last key.
- **P4:** it is held below its truth, not above as the test said.

Run 3 in detail (build/gf3r3_3/summary.txt and times.txt; container times +0100):

| Kept run | First | Second | Gate (s) | Compared |
|---|---|---|---|---|
| fail_speaks | 08:06:20 -> 08:06:21, exit 1 | 08:06:21 -> 08:06:22, exit 1 | 0, 0 | SAME (10 lines) |
| fail_third_strength | 08:06:22 -> 08:07:06, exit 1 | 08:07:06 -> 08:07:50, exit 1 | 44, 43 | SAME (28 lines) |
| fail_slow_phase | 08:07:50 -> 08:08:37, exit 1 | 08:08:38 -> 08:09:19, exit 1 | 47, 40 | SAME (27 lines) |
| pass_sst_5gbps | 08:09:19 -> 08:09:57, exit 1 | 08:09:57 -> 08:10:37, exit 1 | 38, 40 | SAME (26 lines) |

- **Standard error:** empty every time.
- **Against the kept files of GF3R2's run E:** each was DIFFERENT. The guard's line now counts 29 files, not 28. In the three lower runs the summary line now begins `LOWER: ` (brief E), for example `LOWER: 1 passed, 4 failed, 0 reported; 0 simulator runs in 0 s`.
- **The new kept files:** each run's first file was copied into `controls/`, and MACHINES.txt gained section 3 (commit b47acff).
- **The tests:** 08:10:37 -> 08:15:51 and 08:15:51 -> 08:20:55, exit 0 both times.
- **What the tests left** (left_by_tests.1.txt and .2.txt): `./build/txstage_gate/netlist_slower.spice` and `./build/txstage_gate/profile_slower.json`, nothing else, and no `__pycache__`. The README sentence on this was corrected to match.

Commits b47acff, e8cbad4, 5d56b27, 52dca74 and 15b84ad change only README.md, the tests (breaks.py among them), `controls/` and MACHINES.txt. check.py, authority.json and the stubs are as at f24a570, so run 3's kept runs stand for the final commit.

The break parts' own lines, each cut to 400 characters (the full lines are in each part's breaks.txt):

Part b1 (build/gf3r3_b1/breaks.txt, breaks exit 0):

    baseline: the unbroken copy ran 107 tests twice, the same names both times, every one passing (106 ok, 0 skipped)
    CAUGHT       GF3R3 A1: the tree's top put on sys.path again: FAIL test_planted_modules_are_never_code_to_the_gate (cells.txstage.gate.tests.test_gate_f3.Plant.test_planted_modules_are_never_code_to_the_gate); FAIL test_planted_modules_are_never_code_to_the_gate (cells.txstage.gate.tests.test_gate_f3.Plant.test_planted_modules_are_never_code_to_the_gate) [args=['--only', 'jitter', '--rate-gbps-lowe
    CAUGHT       GF3R3 A2: the tree's files imported by name (through __pycache__): FAIL test_planted_modules_are_never_code_to_the_gate (cells.txstage.gate.tests.test_gate_f3.Plant.test_planted_modules_are_never_code_to_the_gate); FAIL test_planted_modules_are_never_code_to_the_gate (cells.txstage.gate.tests.test_gate_f3.Plant.test_planted_modules_are_never_code_to_the_gate) [args=['--only', 'jitter'
    CAUGHT       GF3R3 A4: a foreign module not seen: FAIL test_a_foreign_module_before_the_first_generator_stops_the_gate (cells.txstage.gate.tests.test_gate_f3.Rule.test_a_foreign_module_before_the_first_generator_stops_the_gate); FAIL test_a_foreign_module_or_a_late_import_is_a_fail_by_name (cells.txstage.gate.tests.test_gate_f3.Plant.test_a_foreign_module_or_a_late_import_is_a_fail_by_name)
    CAUGHT       GF3R3 A5: a late import not seen: FAIL test_a_foreign_module_before_the_first_generator_stops_the_gate (cells.txstage.gate.tests.test_gate_f3.Rule.test_a_foreign_module_before_the_first_generator_stops_the_gate); FAIL test_a_foreign_module_or_a_late_import_is_a_fail_by_name (cells.txstage.gate.tests.test_gate_f3.Plant.test_a_foreign_module_or_a_late_import_is_a_fail_by_name); FAIL tes
    CAUGHT       GF3R3 A8: no check before the first generator: FAIL test_a_foreign_module_before_the_first_generator_stops_the_gate (cells.txstage.gate.tests.test_gate_f3.Rule.test_a_foreign_module_before_the_first_generator_stops_the_gate)
    CAUGHT       GF3R3 B3: a multiplexer triple on a fitted term taken: FAIL test_a_design_that_puts_a_multiplexer_triple_onto_a_pair_is_refused (cells.txstage.gate.tests.test_gate_f3.Model.test_a_design_that_puts_a_multiplexer_triple_onto_a_pair_is_refused)
    CAUGHT       WF3b S7: the optimism line at 0.3 of its tolerance: FAIL test_an_optimistic_fit_fails_on_both_sides_of_its_line (cells.txstage.gate.tests.test_gate_f3.Judge.test_an_optimistic_fit_fails_on_both_sides_of_its_line) [extra=0.004]
    baseline: the unbroken copy ran 107 tests twice, the same names both times, every one passing (106 ok, 0 skipped)
    7 of 7 breaks caught by a test's own assertion; 0 only by an error (not caught); 0 missed

Part b2 (build/gf3r3_b2/breaks.txt, breaks exit 1):

    baseline: the unbroken copy ran 107 tests twice, the same names both times, every one passing (107 ok, 0 skipped)
    CAUGHT       GF3R3 A3: numpy's file openers not imported before the generator: FAIL test_the_gate_imports_everything_before_the_generator_and_changes_no_path (cells.txstage.gate.tests.test_gate_f3.Plant.test_the_gate_imports_everything_before_the_generator_and_changes_no_path)
    CAUGHT       GF3R3 A6: a worker's imports not checked: FAIL test_a_worker_that_imports_late_ends_its_run_by_name (cells.txstage.gate.tests.test_gate_f3.Jobs.test_a_worker_that_imports_late_ends_its_run_by_name)
    CAUGHT       GF3R3 A7: a program found by name not checked again: FAIL test_a_program_found_by_name_that_changes_is_a_fail (cells.txstage.gate.tests.test_gate_f3.Plant.test_a_program_found_by_name_that_changes_is_a_fail)
    CAUGHT       GF3R3 C2a: a kit device's node count not checked: FAIL test_each_kit_device_at_its_ends_and_past_them (cells.txstage.gate.tests.test_gate_f3.Screen.test_each_kit_device_at_its_ends_and_past_them) [device='cap_cmim', case='nodes 1']; FAIL test_each_kit_device_at_its_ends_and_past_them (cells.txstage.gate.tests.test_gate_f3.Screen.test_each_kit_device_at_its_ends_and_past_them) [device=
    ERROR ONLY   GF3R3 C3a: the totals count lines of text, not instances (not a catch): ERROR test_the_totals_count_instances_through_the_hierarchy (cells.txstage.gate.tests.test_gate_f3.Screen.test_the_totals_count_instances_through_the_hierarchy)
    CAUGHT       GF3R3 E1: the mark never set: FAIL test_every_line_of_a_lower_run_says_lower_but_the_verdict (cells.txstage.gate.tests.test_gate_f3.Rule.test_every_line_of_a_lower_run_says_lower_but_the_verdict)
    CAUGHT       GF3R3 A9: no check before the last line on the error path: FAIL test_a_foreign_module_before_the_first_generator_stops_the_gate (cells.txstage.gate.tests.test_gate_f3.Rule.test_a_foreign_module_before_the_first_generator_stops_the_gate)
    baseline: the unbroken copy ran 107 tests twice, the same names both times, every one passing (107 ok, 0 skipped)
    6 of 7 breaks caught by a test's own assertion; 1 only by an error (not caught); 0 missed

Part b3 (build/gf3r3_b3/breaks.txt, breaks exit 1):

    baseline: the unbroken copy ran 107 tests twice, the same names both times, every one passing (107 ok, 0 skipped)
    CAUGHT       WF3b S5: a closed eye at a simulated worst combination counted as no optimism: FAIL test_a_closed_eye_at_a_worst_combination_is_no_trusted_optimism (cells.txstage.gate.tests.test_gate_f3.Judge.test_a_closed_eye_at_a_worst_combination_is_no_trusted_optimism)
    CAUGHT       WF3b L1: an empty reason under rests_on taken: FAIL test_a_reason_is_required (cells.txstage.gate.tests.test_gate_f3.Lines.test_a_reason_is_required) [reason='']
    CAUGHT       WF3b C3: GND in capitals let through: FAIL test_the_global_ground_in_capitals_is_refused (cells.txstage.gate.tests.test_gate_f3.Screen.test_the_global_ground_in_capitals_is_refused) [ground='GND']; FAIL test_the_global_ground_in_capitals_is_refused (cells.txstage.gate.tests.test_gate_f3.Screen.test_the_global_ground_in_capitals_is_refused) [ground='Gnd']
    CAUGHT       WF3b X3: the control's width closure not scaled at the lower rate: FAIL test_every_line_of_a_lower_run_says_lower_but_the_verdict (cells.txstage.gate.tests.test_gate_f3.Rule.test_every_line_of_a_lower_run_says_lower_but_the_verdict); FAIL test_planted_modules_are_never_code_to_the_gate (cells.txstage.gate.tests.test_gate_f3.Plant.test_planted_modules_are_never_code_to_the_gate) [args=
    MISSED       WF3b X5: the profile not hashed (exit 0, 0 named failures)
    CAUGHT       WF3b D1: the width at another case held as the widest run: FAIL test_width_and_height_at_other_cases_are_the_least_of_their_runs (cells.txstage.gate.tests.test_gate_f3.Judge.test_width_and_height_at_other_cases_are_the_least_of_their_runs) [case='2.5 6.0 top', line=': eye width ']; FAIL test_width_and_height_at_other_cases_are_the_least_of_their_runs (cells.txstage.gate.tests.test_gat
    CAUGHT       WF3b D3: de-emphasis judged on the first run only: FAIL test_deemphasis_is_judged_on_every_run_of_the_case (cells.txstage.gate.tests.test_gate_f3.Judge.test_deemphasis_is_judged_on_every_run_of_the_case)
    baseline: the unbroken copy ran 107 tests twice, the same names both times, every one passing (107 ok, 0 skipped)
    6 of 7 breaks caught by a test's own assertion; 0 only by an error (not caught); 1 missed

Part b4 (build/gf3r3_b4/breaks.txt, breaks exit 0):

    baseline: the unbroken copy ran 107 tests twice, the same names both times, every one passing (107 ok, 0 skipped)
    CAUGHT       GF3R3 C3a: the totals count lines of text, not instances: FAIL test_the_totals_count_instances_through_the_hierarchy (cells.txstage.gate.tests.test_gate_f3.Screen.test_the_totals_count_instances_through_the_hierarchy)
    CAUGHT       GF3R3 C3b: a transistor with no w makes a nan: FAIL test_the_totals_count_instances_through_the_hierarchy (cells.txstage.gate.tests.test_gate_f3.Screen.test_the_totals_count_instances_through_the_hierarchy)
    CAUGHT       WF3b X5: the profile not hashed: FAIL test_the_profile_is_among_the_files_the_guard_hashes (cells.txstage.gate.tests.test_gate_f3.Judge.test_the_profile_is_among_the_files_the_guard_hashes)
    baseline: the unbroken copy ran 107 tests twice, the same names both times, every one passing (107 ok, 0 skipped)
    3 of 3 breaks caught by a test's own assertion; 0 only by an error (not caught); 0 missed

Part b1's baseline reads 106 ok of 107. Its copy was taken before commit e8cbad4, when one test printed onto its own result line and the old harness did not find it by name. Parts b2 and b3 (on 5d56b27) and b4 (on 15b84ad) read 107 ok.

Two mends came from these parts:
- **C3a, ERROR ONLY in b2:** the totals test indexed a key that the break removes, so it erred instead of failing. Commit 52dca74 makes the test assert the two kinds first.
- **X5, MISSED in b3:** the profile test used the stand-in profile, which lies in the gate's own directory, and the guard walks that directory anyway. Commit 15b84ad makes the test name a profile outside the walked directories.

Part b4, on 15b84ad, ran C3a, C3b and X5 again: all 3 were caught by a test's own assertion.

## Proposed registry entry (not written to gates/parcels.json)

- **Parcel:** id F3, "Output stage", directories `["cells/txstage/"]`, enters "P0b".
- **Gate:** `cells/txstage/gate`, in_image true, command `["cells/txstage/gate/check.py"]`, work `cells/txstage/generate.py`.
- **Hashes:**
  - gate_sha256 8b592fb1c553bd82560d315d47ec4e486c87b65eeb482ed44fb9263c853e0465, on 15b84ad, computed with gates/run's `gate_hash` over a `git archive` of the commit. It changes again when the lead remakes pass_sst.txt and fail_clock_pair.txt.
  - pass_lines_sha256 4d5fa36a2649af04e69810b6580df67d46d960dba0c0bff92c07ebc89cc02de3.
- **Verdicts:** "GATE F3: PASSED" / "GATE F3: NOT PASSED".
- **Controls:** each is `check.py --generator cells/txstage/gate/stubs/<stub>.py ... --seed 1 --jobs 1`, with its kept file in `controls/`:

| Stub | Options | Must | Kept file |
|---|---|---|---|
| pass_sst | `--rate-gbps-lower 2.5 --uncorrelated-ui-lower 0.08` | pass | pass_sst.txt (to be remade by the lead) |
| pass_sst | none | fail | pass_sst_5gbps.txt |
| fail_third_strength | `--rate-gbps-lower 2.5` | fail | fail_third_strength.txt |
| fail_slow_phase | `--rate-gbps-lower 2.5` | fail | fail_slow_phase.txt |
| fail_speaks | `--rate-gbps-lower 2.5` | fail | fail_speaks.txt |
| fail_clock_pair | `--rate-gbps-lower 2.5` | fail | fail_clock_pair.txt (to be remade by the lead) |

As JSON, in the shape of the registered entries in gates/parcels.json:

```json
{
  "id": "F3",
  "name": "Output stage",
  "directories": [
    "cells/txstage/"
  ],
  "entered": "P0b",
  "gate": "cells/txstage/gate",
  "gate_sha256": "8b592fb1c553bd82560d315d47ec4e486c87b65eeb482ed44fb9263c853e0465",
  "pass_lines_sha256": "4d5fa36a2649af04e69810b6580df67d46d960dba0c0bff92c07ebc89cc02de3",
  "work": "cells/txstage/generate.py",
  "in_image": true,
  "command": [
    "cells/txstage/gate/check.py"
  ],
  "verdicts": {
    "passed": "GATE F3: PASSED",
    "not_passed": "GATE F3: NOT PASSED"
  },
  "controls": [
    {
      "name": "passing stub: the hand-made stage at the lower options (2.5 Gb/s, 0.08 UI)",
      "command": [
        "cells/txstage/gate/check.py",
        "--generator",
        "cells/txstage/gate/stubs/pass_sst.py",
        "--rate-gbps-lower",
        "2.5",
        "--uncorrelated-ui-lower",
        "0.08",
        "--seed",
        "1",
        "--jobs",
        "1"
      ],
      "must": "pass",
      "kept": "cells/txstage/gate/controls/pass_sst.txt"
    },
    {
      "name": "the passing stub at the gate's own lines: closed eye at 5 Gb/s",
      "command": [
        "cells/txstage/gate/check.py",
        "--generator",
        "cells/txstage/gate/stubs/pass_sst.py",
        "--seed",
        "1",
        "--jobs",
        "1"
      ],
      "must": "fail",
      "kept": "cells/txstage/gate/controls/pass_sst_5gbps.txt"
    },
    {
      "name": "failing stub: the driver at a third of its strength",
      "command": [
        "cells/txstage/gate/check.py",
        "--generator",
        "cells/txstage/gate/stubs/fail_third_strength.py",
        "--rate-gbps-lower",
        "2.5",
        "--seed",
        "1",
        "--jobs",
        "1"
      ],
      "must": "fail",
      "kept": "cells/txstage/gate/controls/fail_third_strength.txt"
    },
    {
      "name": "failing stub: one clock phase's path slow (closed eye)",
      "command": [
        "cells/txstage/gate/check.py",
        "--generator",
        "cells/txstage/gate/stubs/fail_slow_phase.py",
        "--rate-gbps-lower",
        "2.5",
        "--seed",
        "1",
        "--jobs",
        "1"
      ],
      "must": "fail",
      "kept": "cells/txstage/gate/controls/fail_slow_phase.txt"
    },
    {
      "name": "failing stub: a netlist with a .control block and a .meas line",
      "command": [
        "cells/txstage/gate/check.py",
        "--generator",
        "cells/txstage/gate/stubs/fail_speaks.py",
        "--rate-gbps-lower",
        "2.5",
        "--seed",
        "1",
        "--jobs",
        "1"
      ],
      "must": "fail",
      "kept": "cells/txstage/gate/controls/fail_speaks.txt"
    },
    {
      "name": "failing stub: clock 1's buffer milder; fails at the clock-error fit",
      "command": [
        "cells/txstage/gate/check.py",
        "--generator",
        "cells/txstage/gate/stubs/fail_clock_pair.py",
        "--rate-gbps-lower",
        "2.5",
        "--seed",
        "1",
        "--jobs",
        "1"
      ],
      "must": "fail",
      "kept": "cells/txstage/gate/controls/fail_clock_pair.txt"
    }
  ]
}
```

## What is unverified

- **The two long controls on this code:** pass_sst and fail_clock_pair each take over an hour and are handed to the lead. Their kept files are from 2a9b1b2's code. On this code their summary line carries `LOWER: `, so they differ from the kept files as they stand.
- **The whole break harness:** only the parts listed above were run here.
- **ngspice's start-up files:** whether ngspice reads any start-up file, other than the gate's `.spiceinit`, that a parcel's process could write. ngspice's source was not read.
- **What the module check cannot see:** a module that runs and then leaves `sys.modules`, or a standard module reading a parcel's file as its input. Limit 11 states these; they are not tested.
- **`--jobs` above 1 on the real simulator after the mend:** run 1 ran it only in the import audit, on a stub that fails.
- **The scan's reach:** it covers only the tests' later-of stage at the search case. A real stage may fold differently, and the effect may be larger.
- **The 128-run alternative:** its cost (43 minutes) is arithmetic from the passing control's time; it was not run.
- **Which commit part b1 ran on:** I take it to be b47acff, from its baseline line (106 ok of 107, the old harness). The time its copy was taken was not recorded.
- **Commits 52dca74 and 15b84ad:** their tests ran only in part b4.
- **The lower run's second line:** "the controls and the reports are at 2.5 Gb/s" (pass_sst.txt line 2) means the pad control; the ideal control runs at every rate. The README says so, but the printed line was not changed.

## Handed to the lead (each over an hour)

Run each from a fixed copy of the final commit 15b84ad, as the lead made pass_sst.txt: `git archive 15b84ad` unpacked, with the gate run in that copy. Each goes on aibox through the start gate and env/run, one process at a time.

1. **The passing control, twice** (one after the other, the second compared under gates/run's masking):
   `python3 -I -B cells/txstage/gate/check.py --generator cells/txstage/gate/stubs/pass_sst.py --rate-gbps-lower 2.5 --uncorrelated-ui-lower 0.08 --seed 1 --jobs 1`
   - About 83 to 88 minutes each (the lead's two runs on 2a9b1b2).
   - Its kept file `controls/pass_sst.txt` is 2a9b1b2's output. On this code the summary line now reads `LOWER: 35 passed, ...` (brief E puts the mark on the summary line), and the guard line now counts 29 files, not 28. So the kept file must be remade, and MACHINES.txt would gain a section for it.
2. **fail_clock_pair, once or twice:**
   `python3 -I -B cells/txstage/gate/check.py --generator cells/txstage/gate/stubs/fail_clock_pair.py --rate-gbps-lower 2.5 --seed 1 --jobs 1`
   - About 58 minutes (3459 s in GF3R2's run D).
   - Its summary line changes the same way.
3. **The whole break harness:** `python3 -I -B cells/txstage/gate/tests/breaks.py` from the root of a copy of the final commit.
   - 109 breaks and two baseline runs. Each is a whole run of the tests, 301 to 314 s under this round's load, so about 9.5 hours (111 runs at about 310 s).
   - I ran only the parts named under F: 24 break runs covering 22 breaks. C3a and X5 ran twice, before and after their tests' mends.
4. **The registry's gate_sha256** changes when 1 and 2 replace the kept files.

## For the lead only

1. check.py line 404 in my final tree reads `    (("uncorrelated", "tone_phases"), "count", 8, 64),`. Finding 4's first line was planted, as you say; what remained was that no test held the row. Two tests now hold it:
   - `Authority.test_tone_phases_is_eight_or_more` (tests line 434: 7 refused, 8 taken, 64 taken, 65 refused, 1 refused);
   - `Authority.test_every_row_is_the_one_written_here`, with the literal `"uncorrelated.tone_phases": ("count", 8, 64),` in `WRITTEN_AUTHORITY`.

   Break WF3b A1 (the row moved to 1) is in the harness; its result is in the D table.
2. README line 355 in my final tree, inside limit 4, reads `   clock error beyond the eight edges (jitter on the clocks themselves, edge rates). The data edges are not moved.` It meets brief E's bullet. Finding 9 was planted.
3. README line 430 in my final tree reads `0.8557 UI at p-+-+ d-+-+). Its fit names no pair above 0.5 ps: it fails on several single edges' moves together, so`. 0.8557 is the figure on fail_clock_pair.txt line 29. Finding 8 was planted.
4. tests/test_gate_f3.py line 1398 in my final tree reads `        for extra, want in ((tol - 0.001, False), (tol + 0.001, True)):`, in `Judge.test_an_optimistic_fit_fails_on_both_sides_of_its_line`.
   - **The break:** S7 changes `out.check(optimism <= tol,` to `out.check(optimism <= 0.3 * tol,`.
   - **Where it ran:** the harness on my tree, break part 1 (build/gf3r3_b1/breaks.txt, booking B1245, 00:22:39 to 01:01:47 -0700). That part ran on b47acff, whose check.py and this test are as in the final commit.
   - **Result:** caught. The harness line reads `CAUGHT       WF3b S7: the optimism line at 0.3 of its tolerance: FAIL test_an_optimistic_fit_fails_on_both_sides_of_its_line (...Judge.test_an_optimistic_fit_fails_on_both_sides_of_its_line) [extra=0.004]`. At 0.3 of the line, the case tol - 0.001, which should give no FAIL, FAILs.
