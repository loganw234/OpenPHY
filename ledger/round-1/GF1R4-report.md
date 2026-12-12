Saved by the lead from gate F1's writer's last message of 2026-12-11 (its final notice; saved at the time
the ledger's entry for it gives), word for word. GF1R4 is the fourth revision round of gate F1 (the ring's
gate, cells/ring/gate/, branch gate-F1, final commit b87be2a on the seam as it was at a0c5959), answering
verifier WF1c's findings. A claim, not evidence: nothing in it has been run or read against the files by
the lead yet. Gate F1 does not hold the seam. Its last section, "For the lead only", answers the lead's
question about four places of the last verifier's copy and is cut from any copy a verifier is given. The
report's "&lt;", "&gt;" and "&amp;" are as the message carried them.

# GF1R4 report: gate F1, fourth revision round

## Commits and the seam

- **Seam merged first:** `git merge seam-5`, with seam-5 at **a0c5959** (a0c59599a7b31b969374f7ae21233c023a07a942). That made merge commit **a57f687** on b253255, with no conflict. Every run below stands on a0c5959.
- **The round's commits on `gate-F1`:**
  - 4c64d44: code, tests, breaks.
  - 285a729: the README for sections A to F.
  - 1ddae70: README sentences for the remaining limits.
  - 315d88e: run B's mends.
  - b87be2a: run C's mends and the harness paragraph. **This is the final commit.**
- Only `cells/ring/gate/` was changed.
- New test file: `cells/ring/gate/tests/test_round4.py`.
- Ledger: `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\GF1R4.md`.

**The window.** The desktop hold from 06:25 slowed starts to one slot in 75 s.
- Runs C and D waited for their slots.
- The figures script and the limits finder were moved into run D, not run on the desktop.
- Each run's `git archive` copy, and run D's `git diff` to a file for its figures script, were made on the desktop as part of starting the run.
- The new registry hashes (gate_sha256 and pass_lines_sha256) are not computed. That needs `gates/run --hash` (or my entry script), which is left for after 09:00 or for the lead.
- Nothing else waits for after 09:00.

## Limits list

The list was written from the code at 05:09:41 (by `date`), before the README was opened this round. The README's headings were listed at 05:10:03. The list is in the ledger as K1 to K42.

Each item below ends with where it is stated. The line numbers come from run D's finder over b87be2a; it found 55 of 55 items. A sentence stating two limits is counted as two items.

| Item | Ending |
|---|---|
| K1 a process that is not a descendant (unit: a process whose line of parents leads to the gate) | stated, README 396: "A process that is not the gate's descendant is not looked at" |
| K2 forks faster than the look | stated, 393: "A process that forks faster than the gate can read `/proc` and kill can outlive the look" |
| K3 alive at the (B) FAIL, writes after the last line | stated, 395: "A process still alive when that FAIL is printed may outlive the gate" |
| K4 outside Linux | stated, 409: "Outside Linux there is no `/proc` and no subreaper: no look is made" |
| K5 the generator while it runs | stated, 403: "While a generator runs, it is alive by design" |
| K6 lines before a (B) FAIL | stated, 402: "Lines printed before a (B) FAIL stay in the stream; they are not judged" |
| K7 zombies | stated, 368: "sends each that is not a zombie SIGKILL" |
| K8 the note's count | stated, 379: "processes the gate killed" (the sentence begins on 378 with the note's text) |
| K9 same harm, not a process: a file left | stated, 405: "A file the generator left that something reads later is not a process" |
| K10 same harm, not a process: a pipe or socket | stated, 407: "Data the generator wrote into a pipe or a socket" |
| K11 another container writing the mount | stated, 396: "one in another container on the same machine (which can write the mounted tree" |
| K12 same harm, not a process: threads | stated, 408: "A thread is part of its process and ends with it" |
| K13 SIGSTOP | stated, 413: "A SIGSTOP leaves the gate stopped, with no time limit and no" |
| K14 SIGKILL | stated, 414: "A SIGKILL ends" (with 415: "an exit status that is the signal's (137 from a shell)") |
| K15a the registered run's budget | stated, 419: "The registered run's budget of time is" (with 420: "`gates/run`'s, not the gate's") |
| K15b a part run's budget | stated, 422: "(`--only`), or a run by hand, has no budget of time." |
| K16 flags read after the start's code ran (unit: a member of sys.flags, -X, -W, pycache_prefix) | stated, 38: "The check is made after Python's start-up and the gate's own loading have run" |
| K17 a flag Python lacks | stated, 41: "A flag the running Python does not have is not read" |
| K18 / L7 imported | stated, 42: "Imported, as the tests import it, the gate does not check its start." |
| K19 / L5 a module dropped | stated, 297: "A module taken out of `sys.modules` between the two looks is not seen" |
| K20 same harm, not a flag: another interpreter | stated, 43: "A different interpreter given as `python3`" |
| K21 same harm, not a flag: the gate's own loader variables | stated, 43: "the loader's variables of the gate's own process (`LD_PRELOAD`," |
| K22 / L12 a change put back (unit: a file named on .lib, .include or .inc) | stated, 343: "A change put back between the two looks is not seen." |
| K23 / L11 a file reached otherwise (OSDI) | stated, 344: "A file the kit reaches otherwise than by such a line" |
| K24 a path built from a parameter or holding a space | stated, 345: "nor is a line whose path is built from a parameter or holds a space" |
| K25 the simulator's own files | stated, 346: "The simulator's own start-up file and code models, under `/foss/tools`, are not hashed." |
| K26 / L14 the sky130A start-up file | stated, 347: "sky130A's start-up file is `/headless/.spiceinit`" |
| K27 / L34 far sides nothing holds (unit: a value of AUTHORITY_NUMBERS) | stated, 183: "the others are named here as values whose far side nothing" (one table row each, 192 to 231) |
| K28 / L33 lower and upper bounds in check.py | stated, 239: "The lower and upper bounds of `AUTHORITY_NUMBERS` stay in `check.py` because" |
| L31 NOISE_STEP_MAX_PS in check.py | stated, 235: "`NOISE_STEP_MAX_PS` stays in `check.py` because" |
| L32 SUPPLY_MAX_V in check.py | stated, 237: "`SUPPLY_MAX_V` stays in `check.py` because" |
| K29 / L36 three pairs | stated, 172: "Three pairs must be in order," |
| K30 / L39 core_regulated | stated, 143: "one of them `core_regulated`" |
| K31 / L41 refused parameters | stated, 147: "parameter lists without `as ad ps pd nrd nrs mm_ok rfmode pre_layout trise z1 z2`" |
| K32 / L44 the 1e-9 match | stated, 64: "A `--line-ghz` less than 1e-9 GHz from the row's line is taken as the" |
| K33 same harm, not a listed value: texts and lists of names | stated, 152: "nothing else in the code decides a verdict but the structure of the" |
| K34 same harm: targets.json's lines | stated, 128: "`pass_lines.F1` is read whole" |
| K35 / L26 / L27 links and writable parents on PATH (unit: a PATH entry) | stated, 303: "that are no link and lie below no" |
| K36 a directory made writable later | stated, 313: "A directory made writable to the parcel's user later" |
| K37 / L29 same harm, not PATH: the simulator's environment | stated, 310: "The gate narrows only PATH" |
| K38 same harm, not PATH: the generator by full path | stated, 301: "the gate starts its generator by its full path (`sys.executable`)" |
| K39 / L28 run as root | stated, 312: "Run as root, every directory is writable to the access check" (read from the code, not run) |
| K40 `--only` naming no part | stated, 21: "an `--only` that names no part," |
| K41 / L46 interrupt | stated, 25: "An interrupt (Ctrl-C) stops what" (with 26: "without comparing the hashes") |
| K42 a pass share not above 0 | stated, 252: "a `pass_share` not above 0" |

## A. Nothing the generator started is alive when the gate goes on (F1, F2)

**How the gate finds the processes.** All in check.py:
- `proc_table` reads every `/proc/<pid>/stat`.
- `descendants` takes every pid whose line of parents leads to the gate. It handles a tree, has no depth bound, and leaves out the root.
- `stop_descendants(bound_s)`:
  - sends SIGKILL to each process that is not a zombie;
  - reaps the gate's own zombie children;
  - reads the whole table again, until a reading shows none alive.
- It counts no rounds. Its bound in time is `generator.leftover_s` (30 s, new in authority.json and guarded). Past the bound it returns the pids still alive.
- `look_for_leftovers(where)` raises `Survivors`. That gives `FAIL   (B)  <where>, N process(es) … still alive after 30 s …`, nothing after it is judged, and the last line is `NOT PASSED` with exit 1.
  - In `verdict()` this is a `say("fail", …)`.
  - From main it reaches the `__main__` handler, which kills once more and prints FAIL and `GATE F1: NOT PASSED`.

**The cases the brief asked about.**
- A process that made itself a subreaper is still a descendant.
- A tree is followed whole.
- A process that stops is still killed: SIGKILL ends a stopped process.
- A process that re-parents is found by the next reading.
- Nothing stops a birth during the killing. Each new process is found by the next reading; one that forks faster than this is K2 and ends in the (B) FAIL.

**Where the looks stand.**
- In the `finally` of `run_generator`, `look_for_leftovers("after the generator")`. This runs after the first generator, 5c's and sky130A's.
- In main, `look_for_leftovers("before the first simulation")`, directly before `sim = Sim(`.
- In main, `look_for_leftovers("after the last simulation")`, before the last `return verdict()` and after `sky_report(`.
- In `verdict()`, `look_for_leftovers("before the last line")`, before the counts and `verdict_line`.

**Work files.** prediction.json, the stage files and each run's wave.txt are read only after a look found nothing alive, and a dead process starts nothing.

**README.** The new paragraph "What the generator leaves" (README 361 to 409). The over-claims GF1R3 made at old lines 258–259 and 269–270 are rewritten:
- 258–259 now reads "On Linux nothing the generator started is alive once the gate has gone on past a look (above), so nothing of the parcel's can write after the gate's last line unless the run ended on the (B) FAIL or the process is not the gate's descendant".
- 269–270 now says "while that generator runs, until the look after it".

**Tests** (test_round4.py):
- `Reaping.test_chains_of_every_depth`: chains of 1, 199, 200, 201, 300 and 1000. The test makes its own `/proc` reading, at once and again 0.3 s later, and checks that the count equals the number started.
- `Reaping.test_a_tree_of_3_by_3_by_3`: 39 processes.
- `Reaping.test_processes_that_ignore_sigterm`.
- `Reaping.test_a_leftover_rewriting_a_work_file_is_stopped_before_the_gate_reads`.
- `Reaping.test_the_look_is_made_again_after_killing`: faked tables with a birth during the kill.
- `Reaping.test_the_bound_in_time_is_not_passed_in_silence`.
- `Reaping.test_descendants_finds_a_tree_through_its_parents`.
- `LastLine.test_a_chain_of_300_cannot_write_after_the_last_line`: the stream ends on the gate's lines, and the note's count is 300.
- `LookOrder.test_the_gate_looks_after_each_generator_around_the_simulations_and_before_its_last_line`.
- `test_isolation.Leftovers`: its note text was updated.

**Breaks** (every one caught by assertion, in run B or C):

| Break | Caught by |
|---|---|
| R4 A (W8) one look only | Reaping.test_the_look_is_made_again_after_killing |
| R4 A (W9) no look after the generator | Reaping chains, tree, writer; LookOrder |
| R4 A (W10) SIGTERM in place of SIGKILL | Reaping sigterm; look-again |
| the bound passed in silence | Reaping bound |
| survivors not raised | Reaping bound |
| the look counts nothing | chains, tree, LastLine |
| only the gate's own children looked at | descendants test (run C) |
| zombies counted alive | look-again |
| no look before the first simulation; after the last; before the last line | LookOrder (run C) |
| B: leftovers not stopped; B: the gate not made the subreaper (texts updated) | LastLine, Leftovers, Reaping |

**Not done.** WF1c's full tamper (a SIGSTOP and rescale of each wave.txt during a full run) was not re-run. The test shows the writer dead before `run_generator` returns, which is before any simulation.

## B. What the generator can do to the gate (F3)

- Stated at README 411 to 422: SIGSTOP leaves the gate stopped with no last line; SIGKILL gives no last line and an exit status of 137.
- The registered run's budget is `gates/run`'s. A part run has none.
- **Neither can be closed inside the gate.** No process can refuse SIGSTOP or SIGKILL from its own user, and `timeout_s` is measured by the stopped gate. There is no test, because nothing changed.
- **A gap in `gates/run` itself** (see "Faults in files not mine").

## C. The start (F10)

- `check.start_faults(flags, xoptions, pycache_prefix, warnoptions)` checks these members:
  - set: isolated, dont_write_bytecode, ignore_environment, no_user_site, safe_path;
  - not set: optimize, inspect, interactive;
  - none given: -X, -W, pycache_prefix.
- It is called first in main when SELF_CHECK, before LOAD_FAILS and before anything of the parcel's is read.
- Each fault prints `FAIL   (C)  …`, then `GATE F1: NOT PASSED`, exit 1.
- Run A's probe: the image's Python 3.12.3 under `-I -B` gives no fault.
- **Tests:**
  - `Start.test_start_faults_name_each_member`: 8 flags plus 3 others.
  - `Start.test_each_other_start_is_refused_by_name`: `-B`, `-E -s -B`, `-P -B` with PYTHONPATH (WF1c's unflagged start), `-I`, `-I -B -O`, `-I -B -X dev`, `-I -B -W error`. The README's own start gives no (C).
- **Breaks:** 13 R4 C breaks, all caught in run B (one for each flag, plus -X, pycache, -W, the call in main, and the inverted test).
- **L5 to L9:** L5 and L6 are stated (297, 298). L7 is stated (42). L8 and L9 are mended (C).

## D. What is hashed (F5)

- I read the merged `sim/spice.py`. It reads each kit's start-up file at load and writes that copy beside every deck.
- **Run B showed it:**
  - `/headless/.spiceinit` has mode 666 and is held at load.
  - A marker appended after the load did not reach the run's start-up file, which equals the copy taken at load.
  - The file was put back.
- **The merge closes** WF1c's L14: the start-up file in the home is no longer what the simulator reads at run time.
- **Mended in the gate:** `kit_files` now adds the cell library and follows every `.lib`, `.include` and `.inc` line to the end (`check.included`). Run A found 25 files for ihp-sg13g2 and 321 for sky130A, none missing. They are hashed before the first generator and before the verdict.
- **Stated:** change-and-restore (343), OSDI and other routes (344), built or spaced paths (345), the simulator's own files (346), and line 438's replacement for "trusted as pinned".
- **Tests:** `KitFiles` and `KitClosure`.
- **Breaks:** 4 R4 D breaks, caught in run C.

## E. Tests

**E.1, WF1c's ten missed breaks, re-aimed:**

| WF1c break | Test now |
|---|---|
| W1 | `Loader.test_a_package_is_given_no_search_path` |
| W2 | `Loader.test_inside_a_python_directory_is_not_a_prefix_of_its_name` |
| W4 | `Loader.test_pythons_directories_by_given_and_real_path` and `…linked_python_directory_is_its_own` (`check.python_dirs` made a function) |
| W5 | `Loader.test_a_files_own_system_exit_is_a_fail_line` (`_load_all` takes its list) |
| W7 | `PathMore.test_a_relative_directory_is_not_kept` |
| W8, W9, W10 | A above |
| W15 | `JitterRefusal` |
| W16 | `Harness.test_the_three_kinds_are_kept_apart` |

All are caught in runs B and C.

**E.2:**
- `raised(kind, fn, …)` and `outcome(kind, fn, …)` now hold only the named exception. Their 6 uses were changed.
- `Analyse.test_too_few_cycles` now uses a 0.8 GHz table: 3 crossings against 5 needed.
- `breaks.judge` keeps the kinds apart.
- Run B ran WF1c's W17 and W18 through the harness: both are `ERRED ONLY`.
- The harness's time-out clause held nothing (run C's miss). A time-out's result names no test, so its aimed tests are "gone". The clause was taken out, with a comment; the time-out case stays in the test.

**E.3:** `fast_v` beside `from_profile_supply` is now a case. The break `R4 E.3` is caught.

## F. Values

- **F.1:** 22 values got a far-side bound. The table is below and in README 183 to 231. A script check (before the hold) found all 51 code bounds matching the README table, with none missing.
- **F.2:** The bounds stay in check.py. The README says why for each: 235, 237, 239.
- **F.3:**
  - core_regulated is required.
  - `rfmode pre_layout trise z1 z2` were added to PARAMS_NEVER.
  - `--only ','` and `--only ''` are refused with exit 2 (`OnlyNothing`).
  - A pass share at or below 0 is refused by name.
- **F.4:** PATH drops links and entries below a writable directory (`check.fixed_above`). In the image this drops /sbin and /bin (links) and keeps /usr/bin and /foss/tools/bin.
- **F.5:** L28, L29, L38, L44 and L46 are stated (312, 310, 149, 64, 25).

**Values and bounds.** Every bound is written in `check.AUTHORITY_NUMBERS`, except noise step (`NOISE_STEP_MAX_PS`) and supplies (`SUPPLY_MAX_V`). One step past any written bound gives `FAIL (lines)` and NOT PASSED before the generator runs.

| Value | Lower | Upper | Past an unheld side |
|---|---|---|---|
| control.sweep_points | int 3 | none | time |
| oscillation.run_ns | >0 | none | time |
| oscillation and spacing settle_fraction | >0 | <1 | – |
| oscillation.min_cycles | int 2 | none | fail side |
| oscillation.max_period_spread | >0 | 0.2 | – |
| oscillation.max_swing_growth | >0 | 0.5 | – |
| oscillation, spacing, jitter time_step_ps | >0 | 2 | – |
| oscillation, spacing, jitter max_step_factor | 1 | 10 | – |
| oscillation.spice_timeout_s | >0 | none | time |
| spacing.first_seed, jitter.seed | int 1 | none | a choice of draw |
| spacing.seeds_first_look, seeds_second_look | int 3 | none | time |
| spacing.run_ns | >0 | none | time |
| spacing.tune_tolerance | >0 | 0.1 | – |
| spacing.tune_corrections | int 0 | none | time |
| spacing and jitter confidence | 0.9 | <1 | – |
| spacing.mismatch_acting_min_sd_turn | >0 | none | **small side not held** |
| jitter.periods / quiet_periods | int 10 / int 3 | none | time |
| jitter.settle_ns | >0 | none | **small side not held** |
| jitter.noise_step_ps | >0 | 10 | – |
| jitter.floor_share_max | >0 | 0.25 | – |
| jitter.pass_share | >0 | 0.5 | – |
| jitter.fail_multiple | 1, and above pass_share | none | fail side |
| jitter.stage_noise f_lo / f_hi; white_from / white_to | >0, in order | none | **band not held** |
| jitter.stage_noise.points_per_decade | int 1 | none | time |
| jitter.control.move_in_lines | 0.5 | none | easier |
| jitter.control.model_factor | >1 | 4 | – |
| jitter.control.scale | 2 | none | easier |
| jitter.control.scale_tolerance | >0 | 0.3 | – |
| jitter.noise_control.r_ohm | >0 | none | nothing switches off |
| jitter.noise_control.factor | >1 | 1.5 | – |
| controls.doubling.tolerance | >0 | 0.5 | – |
| controls.process_swap.min_rise | 0.01 | none | fail side |
| generator.profile_scale | >1 | none | fail side |
| generator.timeout_s, leftover_s | >0 | none | time / fail side |
| generator.prediction_tolerance | >0 | 0.1 | – |
| proposed_pass_lines.min_swing_of_supply.value | 0.2 | <1 | – |
| supply_options volts | >0, slow ≤ fast | 3.6 | – |
| supply_sensitivity.step_v, phase_noise.offset_hz | >0 | none | reports only |

**Breaks:**
- Every generated lower side of a changed value was caught (run C, 7 breaks).
- Every upper side was caught (run D, 25 breaks, which include the link break, the noise step's and two older check-8 ones).
- R4 F9 (5) and F11 (3) were caught in runs C and D.

## WF1c's table of 52, where each row stands

- **Mended or now stated** (each with its line above or in A to F):
  - L5 (297), L6 (298), L7 (42), L8 and L9 (C, line 34).
  - L11 and L12 (D: 344, 343), L14 (merge plus 347).
  - L16, L18, L20, L23, L24 (A).
  - L21 (B), L26 and L27 (F11, 303), L28 (312), L29 (310).
  - L31 to L33 (235 to 239), L34 (table), L35 (bound 0.5).
  - L37 (148), L38 (149), L39 (143), L44 (64), L46 (25).
- **L13 PDK_ROOT:** stated at 74, "no `PDK_ROOT`".
- **L17:** behaviour unchanged by design; the hopper is K2.
- **L1 to L4, L10, L15, L19, L22, L25, L30, L36, L40 to L43, L45, L47 to L52:** WF1c found each stated. Nothing in them changed except:
  - L19 now reads 409;
  - L36 reads 172;
  - L41 is extended at 147;
  - L42/L45 endings are now joined by K40.

## Table of case lists

| Test list | The code's own list | Cases |
|---|---|---|
| chains | the old 200-round edge | 1; 199, 200, 201 (each side); 300; 1000 |
| tree | — | [3,3,3], which is 3 + 9 + 27 = 39 |
| start_faults members | 8 flags in the code's tuple | the test's dict is asserted equal to the same 8; each is flipped alone, one fault each |
| start_faults others | xoptions, pycache_prefix, warnoptions | {"dev": True}, "/tmp/x", ["error"] |
| other starts | — | 7 starts, plus the README's own start (no (C)) |
| the flag break loop | `_FLAGS` (8) | each member's text replaced by the next member, wrapping (interactive to isolated): 8 breaks |
| `--only` | names after strip | ",", "", " , ", ",," |
| jitter_refusal | figure, lower, upper, line; pass_share ≤ 0; pass_share ≥ fail_multiple | none; figure 0; lower 0 and −0.5; upper 0 and −2; line 0; share 0 and −0.5; 2.0 with 2.0. Figure and line have no negative case. |
| judge | caught / erred / missed | FAIL; ERROR; gone; timeout; ok; another test's FAIL |
| PARAMS_NEVER | 12 names | all 12, plus "AS" and "Rfmode" |
| supply beside a profile supply | the loop `("slow_v", "fast_v")` | slow_v (old), fast_v (new) |
| supply order | — | order without core_regulated (new) |
| AUTH_EDGES, the 22 changed values | each bound | each bound value is in the ok list and the value just past it is in the bad list (for example pass_share: ok 0.01 and 0.5; bad 0, −0.5, 0.51, 1, 1.01) |
| Loader packages | LOAD_FROM's `__init__` files: spec, sim | spec, sim |
| PathMore | link, writable parent, relative | read-only directory in a writable parent; a link to /usr/bin; /sbin, /bin and /lib where they are links; /usr/bin kept |
| KitFiles | .lib, .include, .inc | `.lib tt` (section, skipped); `.include 'a.lib'`; `.LIB "sub/b.lib" ss`; `.inc c.lib`; `.endl`; a missing file; b to `../../d.lib`; an absent file gives [] |
| look-again | — | 4 tables: alive; zombie plus a newborn; a zombie; none. Expected kills 50001 then 50002 |

## Figures

- Run D's script over the round's added lines found **128 figures**.
- 14 of them are in code lines that its docstring test misread (check.py 1155, 1156, 1421 ×2, 1423, 1432, 1434, 1514, 1566, 2048, 2057, 2058, 2060, 2063). They are left out because they are code, not sentences.
- **The table therefore holds 114 figures.** Rows are grouped by line, with each figure checked.

| Where | Figures | Source | Redone |
|---|---|---|---|
| README 21–26 | 0, 1, 2, 4, 0, 1, 130 | exit codes in main and `__main__` | match the code |
| README 36, 41 | 1; 3.11, 3.12 | exit; the Python version | run A: 3.12.3 |
| README 64 | 1e-9 | `verdict_line`, main | matches |
| README 192–231 | 63 figures | the AUTHORITY_NUMBERS bounds; SUPPLY_MAX_V 3.6; NOISE_STEP_MAX_PS 10 | all 51 values checked by script against the code |
| README 217, 222 | 8 | names (check 8, 8n) | names, not figures |
| README 252, 254 | 0 ×4 | jitter_refusal | matches |
| README 313 | 1000 | uid | run A probe: uid 1000 |
| README 341, 342 | 25, 321 | kit_files | run A: 25 and 321 |
| README 347 | 666 | mode | run B probe: 666 |
| README 348, 363 | 5 | names (seam-5, 5c) | names |
| README 374, 375 | 30 | leftover_s | authority.json 30 |
| README 376 | 1 | exit | matches |
| README 382 | 1, 199, 200, 201, 300, 1000 | the test's depths | matches |
| README 384–387 | 0.3, 39, 250, 5 | the test | 3 + 9 + 27 = 39; the others match |
| README 415 | 137, 0 | 128 + SIGKILL (9) | 137 |
| README 821–825 | 145, 67, 11, 144, 145 | run D (145 tests; 64.5 s and 65.8 s); load; run B baseline | "about 67 s" against a measured 64.5 to 67.3 s; 144 of 145 is run B's |
| check.py 142, 306, 1151 | 3.11; 0; 0 | the comment and docstrings | match |
| breaks.py 1001 | 8 | a name (check 8) | name |
| test_round4 33, 34, 194, 195 | 3, 3, 3; 5; 0.3, 0.3 | GEN; the writer's 5 ms; the 0.3 s look | match |

## Runs

All runs were on aibox, through the start gate GF1R4, one process at a time.

| Run | Booking | Commit | Times | What it ran | Last lines |
|---|---|---|---|---|---|
| A | none, under 10 min | 4c64d44 | 05:09:41 to 05:11:04 | probe; tests; breaks list | probe as above; "Ran 145 tests … FAILED (failures=1)" (README list, not yet edited); "315 breaks listed, 2 not applied" |
| B | B1341, released 06:05:32 | 285a729 | 05:14:00 to 05:58:17; controls to 06:05:10 | tests twice; start-up probe; crash demos; part run; controls | tests OK twice (145); W17 and W18 ERRED ONLY; part run "breaks: 24 caught by an assertion, 3 made an aimed test only err…, 1 missed (a part run)"; fail_speaks 17/17 in 10 s and fail_slow 25/25 in 389 s, both "the same under gates/run's steady()" |
| C | B1360, released 06:45:08 | 315d88e | 06:06:20 to 06:44:56 | part run | "breaks: 30 caught by an assertion, 0 made an aimed test only err…, 2 missed (a part run)" |
| D | B1375, released 07:14:06 | b87be2a | 06:46:16 to 07:14:00 | tests twice; break list; part run; figures and limits scripts | tests OK twice (145); "314 listed, 0 not applied, 43 named R4"; "breaks: 25 caught by an assertion, 0 made an aimed test only err…, 0 missed (a part run)" |

**On the final commit:**
- Every R4 break was run on a commit where its test stood as it does now.
- B's erring and missed ones were re-run in C.
- C's link miss was re-run in D.

## Commands for the lead's runs

From the root of a copy of b87be2a:

- **The whole harness.** Expect about 314 breaks × about 70 s, roughly 6 hours at a load near 11. The tests now take about 65 s against GF1R3's quicker suite.

  `OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B cells/ring/gate/tests/breaks.py`
- **The controls fail_unequal and pass_ring, fresh,** compared with `controls/<stub>.txt` under steady():

  `OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B cells/ring/gate/check.py --profile cells/ring/gate/profiles/ihp-sg13g2.standin.json --sky130-profile cells/ring/gate/profiles/sky130A.standin.json --generator cells/ring/gate/stubs/<stub>.py --more-reports`
- **The registry hashes:** `gates/run --hash` on b87be2a.

## Faults in files not mine

- **`gates/run` sets no time limit on a gate.** A Python search for "timeout" in it found none. So a generator that sends SIGSTOP to the gate stops the registered run with no end. This is for `gates/run`'s writer.
- **`sim/spice.py`:** I found no fault.

## What is unverified

- A full gate run that ends on the (B) FAIL. The (B) path in `verdict()` and in `__main__` is not driven end to end by any test; only the function-level bound is tested.
- WF1c's tamper reproduced on the new code.
- Fresh fail_unequal and pass_ring, the whole harness, and the new registry hashes.
- K39 (run as root): read from the code, not run.
- That an OSDI module is in fact loaded by ihp's start-up file.
- That another container can write `build/`: not tried.

## For the lead only

The four planted lines, where each stands in my final tree (b87be2a):
- `cells/ring/gate/check.py` **607**: `            for k in ("slow_v", "fast_v"):` (the from_profile_supply branch; line 611 holds the other branch's same loop).
- `cells/ring/gate/README.md` **295**: "the verifier's to read in the diff, and `(a)` hashes `authority.json`); a C extension's own loads; and anything"
- `cells/ring/gate/README.md` **779**: "  0.453 of the line (0.5 / 1.103, `check.rms_bounds` at 157 degrees of freedom and 0.95) is NOT DECIDED, which is"
- `cells/ring/gate/tests/test_gate_f1.py` **353**: `        for k in range(4):` (in `test_distinct_stages_are_not_pooled`).
