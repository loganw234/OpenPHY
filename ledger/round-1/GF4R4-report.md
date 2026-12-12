Saved by the lead from the writer's last message of 2026-12-11 (a `date` reading straight after its notice
gave 03:54:50; saved within minutes, at the time the ledger's entry for it gives), word for word. The writer
of gate F4 (the gate of the phase rotator with its dividers, `cells/rotator/gate/`) reports its fourth revision
round, GF4R4, under brief-GF4R4.md: final commit a8aeb19 on branch gate-F4. A claim, not evidence: no verifier
has read it; the whole break harness (115 breaks) and the verdict run on the final commit are handed to the
lead and had not been run when this was saved. Its last section, "For the lead only", answers the lead's start
message about the lines planted in the last verifier's copy and is cut from any verifier's copy. The report's
"&lt;", "&gt;" and "&amp;" are as the message carried them.

# GF4R4 report: gate F4, fourth revision round

Every section of the brief is done. My runs: the tests passed twice (155 of 155 each time), and every break I added or touched was caught by an assertion (35 of 35). The whole harness of 115 breaks and the verdict run are yours (commands under section G).

**Commit:** a8aeb19 on branch `gate-F4`, worktree `C:\Users\logan\source\repos\OpenPHY-parcels\gate-F4`. The round's commits on c3d78cf are 913f3b2, 7d154c2, 52a071c and a8aeb19. Only `cells/rotator/gate/` changed; `xp/` is untracked. Nothing merged or pushed.

## Limits

My own list, from the code (one way to an item), with where each ended:

| # | limit (code) | ended |
|---|---|---|
| L1 | a start not isolated: refused by `sys.flags.isolated` (check.py 24) | stated at README 283-284: "is to ask `sys.flags.isolated`; if that is not 1 it prints a FAIL of 0a by name" |
| L2 | cannot refuse a module already loaded at the check | stated at 288: "**What the flag cannot refuse**: a module already loaded when the check runs" |
| L3 | cannot refuse an interpreter that is not the image's | stated at 290: "an interpreter that is not the image's (one that reports the flag without honouring it)" |
| L4 | import path: empty, relative read from files (directory or zip), absolute in tree as written or real (check.py 60) | stated at 291-292: "an import path that holds an empty entry, a relative entry read from files (a directory or a zip file" |
| L5 | a relative entry another path hook claims passes | stated at 292: "a relative entry another path hook claims, as the image's editable install does, passes" |
| L6 | a namespace package is judged by its search path (check.py 160) | stated at 303: "a package without a file (a namespace package) that searches a place outside them" |
| L7 | a module with no file and no search path is not seen | stated at 305: "a module with no file (built in, or made in memory) and no search path" |
| L8 | a link from outside into Python's dirs, or inside them to outside, is taken | stated at 306: "a file linked from outside into Python's own directories, or a link inside them to a file outside" |
| L9 | code reached other than by import | stated at 305-308: "code reached other than by import (a file the gate reads as data is never run)" |
| L10 | a change inside Python's own directories | stated at 308-309, with 335-338: "7943 directories walked as uid 1000: 0 writable" |
| L11 | simulator place, pass 1: writable, file (real path first) then directories resolved then as found, every directory up to / (check.py 675, 696) | stated at 314: "is it writable by the gate's user" |
| L12 | pass 2: owned by the user | stated at 314; its missing case is stated at 319: "The second pass, the user's own, has no case of its own" |
| L13 | PATH narrowed after the generator (check.py 720, 1615) | stated at 321: "the gate sets its PATH to that one directory (`narrow_path`, and a note line that says so)" |
| L14 | an absent PATH entry that could be made is not refused | stated at 325: "PATH entry that does not exist at the start and could be made is not refused" |
| L15 | what PlantedCode does not plant or run | stated at 332: "**What it does not plant or run**: optional module names (only those six)" |
| L16 | `--long` not tried under planting | stated at 486: "no run of `--long` was tried with planted modules" |
| L17 | zombie not flagged | stated at 484: "is not flagged: only processes still running in the generator's group or session are named" |
| L18 | `.spiceinit` copy per run is not hashed | stated at 480-483: "0d hashes the kit's file, not these copies: a process that left the generator's session (setsid, above) can rewrite a copy" |
| L19 | mismatch as the kit models it | stated at 488: "**Mismatch is as the kit models it.**" |
| L20 | 0b's members (model, count, order; NaN refused first) | stated at 467-470: "a changed model counts as a change, a transistor added or removed counts one, and two transistors swapped count two" |
| L21 | 12 pairs plus one rule of three; others not held | stated at 51-53: "Twelve pairs of choices, and one rule among three ... other pairs of choices are not held" |
| L22 | the six open pairs, each named | stated at 67-74: "Pairs found by WF4c and not held, each taken as it is ... (none of these was run)" |
| L23 | lanes length is drawn | stated at 100-101: "16 to 17 x 18 (lanes: 16 periods plus the drawn release, in [0, 1) of a period)" |

WF4c's items, found again in the final README by its own quoted words (script `r4_items.py`):

| WF4c item | ended |
|---|---|
| 1, 2 | stated at 424: "the slow corner only, and mismatch at it; no temperature or supply sweep" |
| 3 | stated at 418: "schematic only" |
| 4 | stated at 501: "deck.py takes the transistors of ihp-sg13g2 only" |
| 5 | stated at 421: "The ideal source has no output resistance, so the rotator's input load on the ring" |
| 6 | stated at 420: "edges a tenth of the period" |
| 7 | stated at 446: "each instance has an ideal supply of its own" |
| 8 | stated at 440: "jitter and noise", and 445: "not by a model of metastability" |
| 9 | stated at 107: "Nothing at 1.62 GHz is judged" |
| 10 | stated at 25: "and at 625 MHz (reported)" |
| 11 | stated at 111: "1c is the peak to peak over 17 codes" |
| 12 | stated at 113: "1a is held on the 8 steps of the walk" |
| 13, 14 | stated at 116-117: "One octant boundary ... 3 strobe places" |
| 15 | stated at 433: "Updates at exactly K periods apart in the steps run" |
| 16 | stated at 206: "the walk at D=1" |
| 17 | stated at 214: "shorter than a quarter of its own period" |
| 18 | stated at 440: "Falling edges' spacing, duty cycle" |
| 19 | stated at 119: "at D=2 and 4 at one code" |
| 20 | stated at 121: "Three sigma, from six" |
| 21 | stated at 127: "counted as mismatch" |
| 22 | mended: L19 at 488 (until now only 253: "mm_ok 0 or 1 (the gate sets it anyway)") |
| 23 | stated at 117: "two release places (one in the steps, one in the lanes)" |
| 24 | stated at 211: "not that the second is 2 codes later" |
| 25 | stated at 463: "has not been checked: no test or run of this gate tries it" |
| 26 | stated at 429: "The declaration itself is held to no line." |
| 27 | stated at 427: "Steps larger than declared, updates faster than once a period" |
| 28 | stated at 499: "row F4's 6.6 MHz repeat" |
| 29 | stated at 447: "**Power** is reported, not judged", and 509: "**Area.** Not judged" |
| 30 | stated at 492: "The lines are allotments, not measurements." |
| 31 | stated at 465: "What 0b does not show.", now with L20 |
| 32 | stated at 472-475: "0d hashes the files the kit's .lib lines name ... 19 model files" |
| 33 | stated at 449: "A circuit built to pass this stimulus only" |
| 34 | stated at 390 and 454: "A process that has left the session (a session of its own, setsid) is not seen" |
| 35 | stated at 388: "so a generator that rewrote check.py owns every later direct run" |
| 36 | mended: L1 to L3, test `StartIsolated` |
| 37 | mended: test `Narrowing`, stated at 323: "test_rule.py `Narrowing`" |
| 38 | mended: L18 at 480 |
| 39 | stated at 539: "without a control that must pass" |
| 40 | stated at 99: "not measured whole" |
| 41 | mended: L16 at 486 |
| 42 | mended: L21 and L22 at 51-74 |
| 43 | stated at 21: "so the lead's deciding run draws its own seed" |

WF4c's F7 is answered by items 37 and 41 above.

## A (F2): refuse a start that is not isolated

**A.1, the check.** check.py 24 is the first act after `import os, sys`: `if __name__ == "__main__" and sys.flags.isolated != 1:`. It prints `FAIL   0a  the gate was not started isolated (sys.flags.isolated is N, not 1)...`, then `GATE F4: NOT PASSED`, and exits through `os._exit(1)`. What the flag cannot refuse is stated (L2, L3).

**A.2, every Python child started** (script `r4_children.py` on a8aeb19; the argument list as written):

| file:line | flags | argument list |
|---|---|---|
| check.py:747 | -I -B | `[sys.executable, "-I", "-B", gen, "--profile", prof_path, "--out", outdir]` |
| tests/breaks.py:328 | -I -B | `[sys.executable, "-I", "-B", os.path.join(HERE, "run_named.py"), res, ...]` |
| tests/test_gate.py:116 | -I -B | `[sys.executable, "-I", "-B", os.path.join(GATE, "stubs", "fail_voice.py"), ...]` |
| tests/test_rule.py:43 | -I -B | `[sys.executable, "-I", "-B", .../check.py, "--work", FAKE] + args` |
| tests/test_rule.py:74 | -I -B | the same, `split=True` form |
| tests/test_rule.py:292 | **NOT -I -B** | `tuple((sys.executable,) + tuple(flags) + (.../check.py, "--work", FAKE) + tuple(args))`: `start_gate`, deliberate (the F2 rows) |
| tests/test_rule.py:353 | -I -B | `[sys.executable, "-I", "-B", "-c", run, entry, .../check.py, ...]` |
| tests/test_rule.py:690 | -I -B | `[sys.executable, "-I", "-B", os.path.join(HERE, "run_named.py"), res, d, d]` |
| tests/test_rule.py:741 | **NOT -I -B** | `(sys.executable, "-B", .../check.py, "--work", FAKE, "--only", "0")`: deliberate (a start without -I) |
| tests/test_rule.py:784 | -I -B | `[sys.executable, "-I", "-B", "-c", self.WRAP, .../check.py, when, ...]` |
| tests/test_rule.py:801 | -I -B | `[..., "-c", self.WRAP, .../check.py, "late", ...]` |

breaks.py:151 is the text of a break, not a start.

**A.3, tests and breaks.**
- `StartIsolated.test_each_start_that_is_not_isolated_is_refused` (test_rule.py 309) has one subTest per row of WF4c's F2 table:
  - `-P -B` with PYTHONPATH set to each of: a relative zip, an absent relative directory, a link into the tree, `sim/..`, an empty entry (`os.pathsep`), an absolute directory outside the tree holding a forged `argparse.py`, and the tree's parent;
  - plain `-B`.

  Each asserts the FAIL line, the last line `GATE F4: NOT PASSED`, rc 1, and no `9z` line from the forged modules. The row `-I -B` with PYTHONPATH set asserts no refusal, no `9z`, rc 2 and `(a part run: no verdict)`.
- `test_an_isolated_start_whose_import_path_holds_the_tree_is_refused` (341) is the case where the older import-path refusal alone decides. It was added because break 62 went through once the flag check came first.
- Breaks: 85 "A.1: a start that is not isolated goes on" (caught); 62 (caught on 52a071c).

## B: the simulator's place

**B.1, each case alone** (`SimulatorPlace`, test_rule.py 485). Each asserts the place named:

| case | test (line) | name asserted |
|---|---|---|
| writable file, directory not | 520 | "the file, %s, is writable" |
| writable directory, file not | 527 | "the directory holding it (as resolved), %s, is writable" |
| link in a non-writable directory to a writable file | 533 | "the file it links to, %s, is writable" |
| non-writable directory in a writable parent | 543 | "a directory above it (as resolved), %s, is writable" |
| PATH entry a link to a writable directory | 551 | "the directory holding it (as resolved), %s, is writable" (the resolved directory is named) |
| an entry that does not exist and could be made | stated, not refused | README 325 (see "Where the brief did not fit the code") |
| the image's own | 559 | passes; every place neither writable nor owned by the user |

Breaks: 84 (the writability pass), 86 (the file), 87 (the holding directory), 88 (the directories above), 89 (links not resolved). All caught.

**B.2, the narrowing** (`Narrowing`, test_rule.py 573).
- 577: the whole gate, `--only 0`, with fake mode `plantpath`. The generator makes `F4_NEWBIN/ngspice` on a PATH entry that was absent at the start. The test asserts:
  - the note line names the real directory and not newbin;
  - the planted probe was never written.
- 597: in-process `simulator_dir` with newbin absent, then newbin made, then `narrow_path` and `spice.run` with `subprocess.run` spied. It asserts the child's `env["PATH"]` equals `[simulator directory]`.

Breaks: 90 (WF4c's B7, the rest of PATH kept) and 91 (WF4c's B6) are each caught by both tests' own assertions; 92 (narrowing call removed) is caught.

## C: WF4c's breaks that went through

| WF4c break | case (test_rule.py line) | harness break | result |
|---|---|---|---|
| B1 `_read_as_a_directory` False | `PathEntries` 387: "rel", "rel.zip", "absent", "sim/..", "./sim" each refused and `_read_as_a_directory` true; empty entry (406) | 93 | caught |
| B2 real-path test | 409: a link entry whose real path is in the tree; asserts the as-written test alone says no | 95 | caught |
| B4 `_within` bare prefix | 416: `/a/python3.12-extra/m.py` and `/a/python3.12-extra` against `/a/python3.12`, `/a/python3.1`; `ForeignModules` 453 | 96 | caught |
| B5 `late_modules` empty | 797: WRAP mode `late` imports colorsys after the generator; the note names it | 97 | caught |
| B7 | see B.2 | 90 | caught |
| B10 named, not killed | 183/193 and 204/216: each pid on the FAIL line is dead or a zombie (`is_gone`, test_rule.py 92, up to 5 s) | 98 | caught |
| B18 run_named writes a failure as ok | `RunNamed` 672: pass, failure, error and failing subTest written as `ok`, `FAIL`, `ERROR`, `FAIL ... i=2` | 99, 100 | caught |
| relative zip claimed by zipimporter | mended: `_read_as_a_directory` refuses `zipimporter` too; case "rel.zip" | 94 | caught |
| namespace package | `ForeignModules` 461: searching outside is refused, inside taken, no file and no path taken | 101 | caught |
| links out of and into Python's dirs | probed at 469: both taken; stated (L8) | none (the gate must not refuse them) | n/a |

The harness now runs its own `run_named.py`, not the broken copy's (breaks.py 328). A break of the copy's file therefore cannot change what the harness reads.

## D (F5)

- **D.1:** break 102, "only a larger size counts" (`x[1:] < y[1:]`), is caught by the four down cases (test_gate.py 238-240).
- **D.2:** cases in test_gate.py 223ff, each set beside the code's member:
  - model changed, sizes the same: 1;
  - a transistor removed (two to one): 1;
  - one added and one removed, the same count: 1;
  - two swapped: 2.

  The README sentence is at 467-470. NaN on either side: deck's `NUMBER` refuses it first ("the value of w is not a plain number"). `NotANumberThroughTheGate` holds this through the gate:
  - mode `nan` gives FAIL 0a, with no PASS 0b;
  - mode `nan_other` gives "FAIL   0b  on the second profile the parcel's files are refused".

  Breaks 103 (model ignored) and 104 (count ignored) are caught.
- **D.3:** `sg13g2_x` is refused at its definition: "a subcircuit may not be named like a kit model (sg13g2_x)" (test_gate.py 214). Break 105 (`startswith("sg13_")` at deck.py 181) is caught.

## E (F6)

**WF4c's eleven pairs:**

| pair | held? | cases (edge / hair past each key) | break |
|---|---|---|---|
| code_setup_share + code_hold_share < 1 | rule, plus the rule of three with stimulus_edge_ps | .25/.7499 T; .25/.75 F; .2502/.7499 F; .9/.9 F; three: .25/.5/19.29 T, 19.30 F, .5005 F; .7/.01/3.85 T, 3.86 F, .7002 F | 106, 114 |
| reset_quiet_after_assert + 1 ≤ reset_hold | rule | 2/3 T; 2.01/3 F; 2/2.99 F; 150/1 F | 107 |
| release_offset + 1 ≤ runt_lead_in | rule | 7/8 T; 7.01/8 F; 7/7.99 F; 200/1 F | 108 |
| release_offset + 1 ≤ spacing_lead_in | rule | 7/8 T; 7.01/8 F; 7/7.99 F | 109 |
| reset_latency_max + 1 ≤ reset_run | rule | 4/5 T; 4.01/5 F; 4/4 F; 8/1 F | 110 |
| release_offset with lead_in | open (`lin_plans` holds no reset) | README 70 | n/a |
| max_step_ps with stimulus_edge_ps | open | README 70-72 | n/a |
| runt_share with interval_tolerance | open | README 72-73 | n/a |
| walk_half_codes at its end | open | README 73 | n/a |
| mismatch_sigmas with instances | open | README 73-74 | n/a |
| lanes_offset with reset_lane_offset | open | README 74 | n/a |

Found while doing E.2, and held: `first_update_periods` at most `lead_in_periods`, at most `runt_lead_in_periods` and at most `spacing_lead_in_periods`. Cases: 6/6 T, 6.01/6 F, 6/5.99 F; 8/8 T, 8.01 F, 7.99 F on each. Breaks 111, 112, 113 are caught.

The four older pairs keep their cases, with pair 2's hair-over 4.01/4 and 4/3.99. All cases are in test_verdict.py 479 and were listed by script. The test asserts each refusal starts "Stop: " and names every expected key.

**E.2.** Script `r4_raises.py` lists every raise in deck.py, measure.py, wave.py and check.py.
- The raises that are not a Refused or Stop are the ones below; none of them can be reached from a choice except as covered:
  - `deck.code_sources` (361, 367): reachable from choices only through `deck_body`, which now re-raises naming `code_setup_share`, `code_hold_share`, `stimulus_edge_ps` and `first_update_periods`. The rule of three and the first-update rules refuse these inputs first.
  - `deck.configure` (335): names `bit_change_order`.
  - `phase_sources`, wave.py and `run_plan`: not fed by a choice, or they name what they read.
- `ChoicesThroughTheGate` (test_rule.py 657) runs the gate with 0.9/0.9. It asserts that:
  - the last two lines are `(a part run: a check failed)` and `GATE F4: NOT PASSED`;
  - exactly one FAIL line, naming both keys and their values;
  - no "does not expect".

**E.3.** README 51-53: "Twelve pairs of choices, and one rule among three ... other pairs of choices are not held."

## F

- **Sentences of their own:**
  - `--long` under planting at 486;
  - the zombie at 484;
  - `.spiceinit` at 480;
  - lanes length at 100-101, given as a range;
  - PlantedCode's scope at 326-334, including what it does not plant or run.
- **Figures** (each in a file of the run named):

| figure | README line | source |
|---|---|---|
| 4 directories, 7943 walked, 0 writable dirs, 0 writable files, uid 1000 | 335-338 | `r4_7d154c2/build/r4/pyprobe.txt` (run 2) |
| 617.28 ps (1000/1.62) | 64-65 | `T_BAND_TOP_PS = 1000.0/1.62` (check.py) |
| 0.02 ps at 4 ps, 0.28 ps at 10 ps | 71 | quoted from "Notes on the simulator" (2026-12-09), not remade |
| 16 + [0, 1) periods × 18 | 100-101 | check.py 1050 `rng.random()`, 1129 |
| 6.25 ps | 211 | 2 × (1000/1.25)/256 = 6.25, redone |
| 115 breaks | 668 | breaks.py, counted by script |
| 256 s, 678 s | MACHINES.txt | `r4_52a071c/build/r4c/late1.txt`, `jumps1.txt` |

## G: runs (desktop clock; aibox reads 8 h ahead)

| run | commit | start to end | load start/end | last lines |
|---|---|---|---|---|
| 1 | 913f3b2 | 02:37:02 to 02:41:30 | 9.97 / 11.07 | tests 153/154 twice (the new sg13g2_x case asserted the wrong message); harness: "BASELINE NOT CLEAN" |
| 2 | 7d154c2 | 02:42 to 03:12:31 | 10.82 / 8.06 | probe as above; "Ran 154 tests ... OK" twice; "34 of 35 breaks caught by an assertion, 0 only by an error or a vanished name, 1 missed (35 applied); baseline 154 of 154 tests passing twice" (62 missed) |
| 3 | 52a071c | 03:13:35 to 03:51:49 | 6.23 / 13.04 | "Ran 155 tests ... OK" twice; "1 of 1 breaks caught by an assertion ... baseline 155 of 155 tests passing twice"; controls each "GATE F4: NOT PASSED", runs 1 and 2 the same under steady() (10, 25, 25 lines) |

- **Bookings:** B1288 (02:36, released 03:13), B1303 (03:13, released 03:52).
- **Kept runs:** `fail_late_divider.txt` and `fail_edge_jumps.txt` were remade; each differs from the old one only by the line "the simulator: ngspice in /foss/tools/bin; the gate's PATH is that directory alone from here on" and the times. `fail_voice.txt` came out byte for byte the kept run. MACHINES.txt is updated.
- **For you, on a8aeb19, from a `git archive` copy:**
  - the whole harness: `OPENPHY_ENV_HOST=aibox python -I -B env/run -- python3 -I -B cells/rotator/gate/tests/breaks.py` (115 breaks; about an hour or more);
  - the verdict run: `OPENPHY_ENV_HOST=aibox python -I -B env/run -- python3 -I -B cells/rotator/gate/check.py --work cells/rotator/gate/stubs/ideal_standin.py --ideal-standin --seed 1`.

## Where the brief did not fit the code

- **A.1:** `os` and `sys` are imported before the check. Both are already in `sys.modules` before any script runs, so nothing is read from a file. The README says so.
- **A.2:** there are two deliberate starts without `-I`, not one: `start_gate` (the F2 rows the brief itself asks for) and the old without-`-I` test.
- **B.1:** "an entry that does not exist and can be made" is stated, not refused. Narrowing after the generator makes it harmless (B.2's tests), and refusing could refuse the image if its PATH holds such entries.
- **C:** links into and out of Python's directories are taken and stated, not refused.
- **E:** three more pairs (first_update against --long's lead-ins) were found and held. The code_setup pair is held both as a pair and as a rule of three with `stimulus_edge_ps`.
- **G:** the controls were made on 52a071c. The final commit a8aeb19 changes only README.md and controls/ after it, and nothing the gate runs.

## Unverified

- The whole harness of 115 breaks, and the verdict run.
- The simulator's ownership pass (pass 2) has no case of its own.
- `--long` was not run under planting or with the new rules.
- None of the six open pairs was run.
- The README's older items (1-35) were found again by their words; I did not check them again against the code this round.
- r4b.sh's "names same: 51" compared lines with " ... " in the verbose output, not all 154 names. The harness's own baseline compares names by file.

## For the lead only

Found by script (`r4_four.py`) on a8aeb19:
- **check.py:** the two-element loop `for p in (exe, d):` no longer exists. `simulator_dir` now reads `for what, p in places:` / `if os.access(p, os.W_OK):` at 708-709, with the ownership pass at 713. breaks.py 223 quotes that new text (break 84, caught).
- **README 305:** "**What the check cannot see**: a module with no file (built in, or made in memory) and no search path".
- **README 211:** "(2 T/256 = 6.25 ps)". "6.52" is found nowhere in the README.
- **tests/test_gate.py 232:** the case `"w=1.999u l=0.13u"` is in the list. The four new down cases follow at 238-240.
