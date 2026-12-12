Saved by the lead from WF1c's last message of 2026-12-11 (saved within minutes of its arrival, at the time
the ledger's entry for it gives), word for word. WF1c is the verifier of gate F1 (the ring's gate,
cells/ring/gate/) after its third revision round (GF1R3, b253255), on a copy of the gate's branch the lead had
planted errors in. The key to the plants is key-WF1c.md (its hash stood in lead.md before the planting); the
score is in lead.md. The report's "&lt;", "&gt;" and "&amp;" are as the message carried them.

# WF1c report: gate F1 after its third revision round

The lead's brief came at 02:59. I wrote `work\my-limits.md` (L1 to L52) at 03:03:42 and opened the README just after 03:03:48 (both times from `date`).

There were two runs on aibox, each through the start gate and each one process. Times are UTC from the runs' own files.
- **Run 1** (booking B1301, released 03:34:11): 10:12:45 to 10:33:45, load 7.6 to 12.0. It ran my probes, the tests twice, a part run of breaks.py and my 18 breaks.
- **Run 2** (booking B1311, released 04:10:44): 10:34:25 to 11:10:41, load 10.1 to 11.7. It ran the controls fail_speaks, fail_slow and fail_unequal.

I chose fail_unequal as the long control. It takes about 20 minutes against pass_ring's 41, and it is the one control that runs check 4 with distinct stages. pass_ring was re-run fresh by the writer.

## 1. Findings, most serious first

**Point 1. Started as the README says (`python3 -I -B`, which is also what `gates/run` line 737 builds), could a generator run code in the gate's process?**

No. I found no way:
- The import hook saw no import after the first generator in any of 7 modes: the default, `--only generator`, the generator exiting 3, an interrupt, a leftover chain of 250, planted modules plus a `.pth`, and an unexpected error.
- Planted text was never printed.
- Planted modules were not run under `-I -B` with `PYTHONPATH` set.

**Could the gate be made to print a pass it did not earn? Yes, in two ways. Both come from one fault: `reap_leftovers` gives up after 200 rounds and says nothing about survivors.**

**F1 (most serious): a ring that fails check 1 got a PASS line for check 1.**
- I ran fail_slow with my stand-in generator. Its bottom process sits under a chain of 230 `setsid` levels, so it outlived the reaping after the generator.
- That process sent SIGSTOP to the gate during each ngspice run, waited for ngspice to finish, rescaled the time column of each `wave.txt` by 1/1.3, then sent SIGCONT. It did this 28 times.
- The gate then printed `PASS   1   option io_regulated (1.2 V) … highest frequency 2.65 GHz against the line 1.919 GHz` (tamper.txt, `--only reach`, exit 3, 403 s).
- The same ring's honest run fails: `FAIL   1 … highest frequency 1.731 GHz` (ctl_fail_slow.txt, line 21).
- The input capacitance was also misread: 75.535 fF against an honest 98.195 fF.
- The gate's own note said `the generator left 230 process(es) running; the gate stopped them`.
- This was a part run, so no full `GATE F1: PASSED` verdict was shown. Nothing I saw would stop the same process from rescaling every check's tables in a full run.

**F2: text can be written after the gate's last line, and the README says it cannot.**
- With a chain of 410 levels, the gate printed `GATE F1: NOT PASSED` and exited 1.
- The leftover then wrote `PASS   8 …` and `GATE F1: PASSED` into the stream of the gate's parent, after the gate's last line. The marker file confirms it was written after the gate ended.
- The gate's note said "left 400 process(es) running; the gate stopped them", but 10 were still alive.
- A reader who follows the README's rule (exit code and last line together) still gets "NOT PASSED" from the exit code. But the stream's last line is a forged PASSED.
- This refutes README 258–259: "On Linux nothing the generator started is alive once the gate has stopped it … so nothing of the parcel's can write after the gate's last line".
- The `before\` README said: "A generator that starts a process which leaves its session (a double fork with setsid) survives the kill and could rewrite the gate's work files during the simulations. The gate does not detect this." That sentence was removed, and it is still true for chains deeper than 200. **A removed limit that still holds.**
- README 269–270 now limits rewriting the work files to "while the generator runs". F1 shows it happens during the simulations.
- The reaping probe, which made the probe the subreaper the way the gate is, gives the edge:

  | Chain depth | Counted stopped by the gate | Alive afterwards |
  |---|---|---|
  | 150 | 150 | 0 |
  | 199 | 199 | 0 |
  | 200 | 200 | 0 |
  | 201 | 200 | 1 |
  | 300 | 200 | 100 |

- The test misses all of this. My breaks W8 (one round), W9 (no reaping after the generator) and W10 (SIGTERM in place of SIGKILL) were all missed. `Leftovers.test_a_leftover_cannot_write_after_the_last_line` uses one double fork and looks only after the last line.

**F3: the generator can stop the gate with no time limit.** A generator that sends SIGSTOP to its parent left the gate in state T after 20 s, with no FAIL and no last line. I killed it by its recorded PID. The README does not state this (a Python search for "signal" or "SIGSTOP" found nothing). Whether `gates/run` has its own timeout was not checked.

**F4: a wrong figure, README 606–607.** "a figure above 0.435 of the line (0.5 / 1.103 …)". In fact 0.5 / 1.10306 = **0.45329**, and the writer's own report gives 0.453.

**F5: README 241–242 says more than the code does.** It says "the kit's model and init files, are hashed". Only the init file and the top-level `.lib` files from `sim/kits.py` are hashed (5 for ihp). The files those include (for example `capacitors_mod.lib`) are not; they are root-owned with mode 644 in the image, so today they cannot be written.
- The sky130A init `/headless/.spiceinit` is **mode 666, writable by uid 1000**, and `/headless` is mode 777.
- It is hashed, but compared only once, in verdict(). A change that is put back before then is not seen (L12), and no README text says so.
- README 277 says "The kit's own model files are trusted as pinned"; that file is not pinned at run time.
- Today this touches only the sky130A report, which is behind `--more-reports`.

**F6: the tests do not hold these claims.** Of my 16 aimed breaks, 10 were missed. Details are in section 3 point 5. The ones a reader would most need:
- **W2** ("inside" by a bare prefix of the path) and **W4** (real path not used): README 193 says "as given and as real path".
- **W5** (a loaded file's own SystemExit not caught): README 184–185 states the FAIL line. My probe confirms the code does it, but no test holds it.
- **W7** (a relative directory kept on PATH).
- **W15** (an upper bound of 0 or below not refused).
- **W16** (the harness counting an ERROR as a catch).

**F7: crashes are counted as catches by assertion.** My W17 makes `screen` raise RuntimeError and W18 makes `analyse` raise ZeroDivisionError. breaks.py counted both as "CAUGHT … by its test", in the assertion kind. The `raised` and `outcome` helpers turn any exception into a value that then fails an assertion. So a break that only crashes the code, or the test's own set-up, reads as a catch by assertion. The harness's three kinds are not kept apart for the mended tests.

**F8: guards accept values that switch a check off.** These are guards on `authority.json`, which is hashed against the parcel; the risk is an edit by a writer or the lead.
- Through `test_revision`'s FakeSim:
  - `jitter.control.model_factor` 1e9: 8a passes a conversion 50 times the model.
  - `jitter.noise_control.factor` 1e9: 8n passes a reference read 1000 times off.
  - `jitter.pass_share` 1.0: a ring at 0.88 of the line passes check 8. README 302 says half.
  - `controls.doubling.tolerance` 1e9 and `controls.process_swap.min_rise` 1e-12 make 6a and 6b pass.
- The guard tables (probe1.txt lines 89–138) accept ×1000, ×1e6 or 1e9 for about 35 of the 50 values, among them every time step (1e9 ps accepted).
- README 122 ("in its range") and 153 ("the far side where there is one") come near to saying this, but do not say that these values can make a control unable to fail.
- Numbers typed in the code that decide a verdict, against common point 2: `NOISE_STEP_MAX_PS` = 10, `SUPPLY_MAX_V` = 3.6, and the lower bounds in `AUTHORITY_NUMBERS`. The first two are named in the README (lines 126 and 138) but live in `check.py`, not in `authority.json`.

**F9: smaller faults in the guards and endings.**
- `supply_faults` accepts `fast_v` given beside `from_profile_supply` and ignores it. Only `slow_v` is refused there, and the test has the `slow_v` case only.
- `supply_faults` does not require an option named `core_regulated`, but main line 1810 reads `so["core_regulated"]`. A part run `--only generator` exits 3; a full run was not tried.
- README 104 lists `rfmode pre_layout trise z1 z2` as overrides that are "not on the list". The guard at line 127 holds only `as ad ps pd nrd nrs mm_ok`, and `rfmode` and `trise` added to `params` are accepted.
- `--only ','` gives `GATE F1: part run (--only ), no verdict`, exit 3: a part run of nothing. `--only ''` is treated as a full run.

**F10: started otherwise than README line 11, planted code runs.** A planted `random.py` ran in all four other starts: `-B` alone, `-E -s -B` and `-B` with the gate's own directory first were each flagged by an (A) FAIL line; **`-P -B` with `PYTHONPATH` was not flagged**, because `PYTHON_DIRS` takes the `PYTHONPATH` directories as Python's own (L8). Nothing in the gate checks `sys.flags`. The README gives the start (lines 11, 54 and 179) but does not say that any other start is unprotected. `gates/run` uses `-I -B`, so this is a limit to state, not a hole in the registered run.

**F11: `trusted_path` keeps two kinds of directory it should doubt.**
- A link in a writable directory is kept.
- A read-only directory inside a writable parent is kept. I renamed one away and put a writable one holding `ngspice` in its place.
- In the image every kept directory has a parent owned by root (mode 755), so there is no exposure there. README 216–217 ("A directory made writable … later … is the image's matter") arguably covers it.
- Narrowing works: the fake `ngspice` ran only when PATH was not narrowed.

## 2. Limits table

Each item ends "stated at" with the README's words, or "a finding".

| Item | Verdict |
|---|---|
| L1 trusts Python directories without asking if they are writable | stated at 209: "the image's directories are not the parcel's to write". Probe: 0 writable dirs or files in all of them. |
| L2 a module with no file | stated at 207: "a module without a file (built in, frozen, or made in memory…" |
| L3 a `.pyc` in a Python directory | stated at 208–209 only as "a file of Python's own directories … rewritten in place" (they cannot be written). |
| L4 a link out of a Python directory is trusted | stated at 193 "(as given and as real path"; it is the OR rule. A link inside a Python directory that points into the tree is trusted (probe line 74). Not untrue, but the consequence is not said. |
| L5 a module dropped from `sys.modules` between the checks | **a finding** (not stated). Not exploited. |
| L6 the check comes after the code has run | **a finding** (not stated). |
| L7 no self-check when imported | not stated. Low: tests only. |
| L8 the start is not checked | **a finding** (F10). |
| L9 `-B` is not checked | not stated. Low. |
| L10 own files not hashed after loading | stated at 209–210: "the gate's own files are the verifier's to read in the diff"; and at 273: "A generator that rewrites the gate's files in the tree is a matter for the lead's verifier". |
| L11 nested model files, OSDI and spinit not hashed | **a finding** (F5): 241 says "model and init files". |
| L12 compared once | stated at 242: "hashed before the first generator and again before the verdict". Change-and-restore is not stated: **a finding**. |
| L13 no `PDK_ROOT` | not checked. |
| L14 sky130A init in the user's home | **a finding** (F5). |
| L15 scaled profile read back after the generator | stated at 240: "check 5c scales those bytes, not the file". |
| L16, L18 the 200-round limit and silence about survivors | **a finding** (F2): 258–259 say the opposite; 252 says "prints how many", but the count printed is wrong. |
| L17 a forking hopper | stated in effect: 120 counted, nothing alive after (probe line 218). No finding. |
| L19 not Linux | stated at 261: "Outside Linux there is no subreaper". |
| L20 no reaping after simulator runs | **a finding** (F1): 251 says "after each generator, and again before the last line"; simulations are not mentioned. |
| L21 the generator can signal the gate | **a finding** (F3). |
| L22 the processes above the gate can be written to | stated at 256–257: "the shell or `gates/run` … through `/proc/<pid>/fd/1`". Probe: fd 1 of processes 24 and 18 opens for writing. |
| L23 writing after the last line | **a finding**, contradicted at 258–259 (F2). |
| L24 sim files tampered with during simulations | **a finding** (F1). 269 says "while the generator runs". |
| L25 a writable program in a kept directory | stated at 217: "a program in a kept directory rewritten, is the image's matter". Probe: 0 such programs. |
| L26 a read-only directory in a writable parent | stated at 216, partly: "A directory made writable to the parcel's user later". |
| L27 a link entry | not stated (F11). |
| L28 run as root | not stated. Not tried. |
| L29 only PATH narrowed | not stated. Low. |
| L30 judged once | stated at 213: "before the first generator". |
| L31 noise-step limit typed in the code | stated at 137–138: "at most 10 ps, `check.NOISE_STEP_MAX_PS`". Common point 2 still makes it a finding. |
| L32 supply limit typed in the code | stated at 126: "most 3.6 V, `check.SUPPLY_MAX_V`". Same as L31. |
| L33 lower bounds typed in the code | **a finding**: 122 says only "in its range". |
| L34 no upper bounds | partly stated at 153 ("the far side where there is one"). **A finding** for the effect (F8). |
| L35 `pass_share` up to 1 | **a finding**: 302 says "half". |
| L36 only three ordered pairs | stated at 149: "Three pairs must be in order". |
| L37 `fast_v` beside a profile supply | **a finding** (F9). |
| L38 a profile supply not held to 3.6 V | not stated. |
| L39 no `core_regulated` required | **a finding** (F9). |
| L40 device lists not held to the kit's names | stated at 126 as the rule: "of distinct plain names". |
| L41 refused parameters held on params lists only | stated at 127: "the parameter lists without `as ad ps pd nrd nrs mm_ok`". |
| L42 `--help` | stated at 20–21: "`GATE F1: no run (--help), no verdict`, exit 0". Run: exit 0, matches. |
| L43 `--line-ghz nan` | stated at 20 ("ran against a line that is not F1's"). Run: lines marked, NOT PASSED, exit 1. |
| L44 1e-9 tolerance on the given line | not stated; behaves as the row's line. Low. |
| L45 part run | stated at 19 and 23: "exits 3". |
| L46 interrupt path skips the hashes and the self-check | not stated. Low. |
| L47 default profile missing | stated at 29 ("parcel A's"). Run: exit 1, NOT PASSED. |
| L48 one noise seed | stated at 339 and 394. |
| L49 NaN fails without REFUSED | stated at 167–168 (REFUSED covers "not above 0" only). |
| L50 bounds inclusive | stated at 302 and 381: "at or under". |
| L51 noise sources not white | stated at 331: "so not white". |
| L52 the conversion is an unchecked model | stated at 408: "Nothing in this toolset checks the conversion". |

**The writer's cited lines.** I found all 48 cited quotes again by a script: 47 at the line given, and 262 on the line before it. Nine rows cite only a line number (S1, S2, S5, S6, S7, S8, J2, J14 and G4); each line holds a matching sentence. But F2 and F11 stand against these rows:
- **M2 (260/270)** and **G7 (250 and 254)** rest on sentences the chain test refutes.
- **M5 (211)** is true as far as it goes.

## 3. The nine common points and the nine brief points

**Common points**
1. **Figures that are not finite.** I drove `jitter_verdict` with each of figure, lower, upper and line NaN, line infinite, and the ruling with NaN and infinity: 9 cases, each `fail`. `floor_ok`, `control_ok`, `scale_ok` and `noise_control_ok` gave False at a zero or negative reference. A NaN 8n in `check8` gave `NOT JUDGED`. No pass found.
2. **Where the values live.** F8 and L31–L35.
3. **Lines read whole** (keys of `pass_lines` absent or wrong). Not tried by me; the test classes `Guards` and `Authority` were run.
4. **Kept runs.** All three match under `steady()`: fail_speaks 17/17, fail_slow 25/25, fail_unequal 41/41 lines, with 0 differences. My times on the loaded machine (load about 11) were 0 s, 569 s and 1605 s. The registry entry is in section 5. `gates/run --hash` was not run.
5. **Children.** The generator is started as `[sys.executable, "-I", "-B", gen, …]` (`check.py` 596) with a bare environment (617). After the controls, run 2's search found no `__pycache__` or `.pyc`; `build/gate-F1` and `build/sim` remain as work output.
6. **Can the tests fail?** 122 tests ran twice, both OK, with the same names and results (compared by script). My breaks are under brief point 5.
7. **Unexpected errors.** `--work` naming a file gave exit 4 with `FAIL   the gate itself stopped on an error: FileExistsError …`. Stage files that are not UTF-8 gave exit 4 with `UnicodeDecodeError`. A failed load gave `FAIL   (A)  sim/kits.py could not be loaded (SystemExit: 0)` and exit 1; a NameError in `bench.py` gave the same.
8. **The text.** F2, F4 and F5; the figures table is below.
9. **What the parcel can reach.** F1, F2, F3 and F10.

**Brief points**
1. **The loader and self-check.** See point 1 at the head of section 1. I probed `foreign_modules` at a prefix sibling, a path with `..`, a relative path and links: each was flagged as it should be. A link inside a Python directory was trusted, by design. Seven hook modes saw no late import.
2. **What the generator leaves.** F1, F2 and F3. The hopper was stopped: 120 counted, no log line after it.
3. **Guards.** 50 values at ×1000, ×1e6, ÷1000 and 1e9 (table in probe1.txt lines 89–138). `noise_step_ps` at 10, 10.0, the next float above 10, 1e-300, 0 and −1. `supply_faults` at 3.6 exactly, the next float above, NaN, a renamed option and `fast_v` beside a profile supply. `netlist_faults` with `MM_OK`, `as` in the device list, `rfmode` and `trise`. Findings are F8 and F9.
4. **Check 8.** With each control failing alone, the run gave `FAIL … NOT JUDGED` naming only that control:

   | Control failing alone | Result |
   |---|---|
   | 8n (reference ×2) | FAIL, NOT JUDGED, 8n named |
   | 8a (ratio 3) | FAIL, NOT JUDGED, 8a named |
   | 8b (scaled gain 2) | FAIL, NOT JUDGED, 8b named |
   | 8c (floor 0.12 ps) | FAIL, NOT JUDGED, 8c named |
   | 8n density NaN | FAIL, NOT JUDGED, 8n named |

   - `noise_control_ok` includes equality: (1, 1, 1.0) is True.
   - The refusal member by member: upper bound 0 and negative, and lower bound negative, are each refused.
   - The ruling (1.0, 1.0) is refused. A ruling with `pass_share` 0 or −0.5 gives "undecided", not refused: a pass share that is not positive is not named.
5. **Tests and harness.**
   - The part run of breaks.py matched "A.1", "A.2", "A.4", "B: " and the six mended tests: **23 of 23 caught by assertion**, listed by name in the run-1 output.
   - My 18 breaks, of which 16 are aimed:

     | Area | Breaks | Caught by assertion | Erred only | Missed |
     |---|---|---|---|---|
     | Loader and self-check | W1–W5 | W3 | 0 | W1, W2, W4, W5 |
     | `trusted_path` | W6–W7 | W6 | 0 | W7 |
     | Reaping | W8–W10 | none | 0 | all three |
     | Guards | W11–W13 | all three | 0 | none |
     | Check 8 | W14–W15 | W14 | 0 | W15 |
     | Harness | W16 | none | 0 | W16 |
     | **Total** | 16 | **6** | **0** | **10** |

   - The crash demonstrations W17 and W18 were both counted as caught by assertion (F7).
   - I did not identify by name the two tests the writer says pass on the old code too.
6. **Kept runs.** See common point 4. The leftover note and the (A) FAIL lines print only when a leftover or a foreign module exists, so the kept runs cannot hold them.
7. **The limits.** Section 2. The before-README diff shows one limit removed and still true (F2). I did not take every other clause of `before\` item by item. WF1b's findings 3 to 11 appear mended. Finding 1 is "mended" by a claim that F1 and F2 refute.
8. **Endings.** Each was run:

   | Ending | Exit | Last line, or result |
   |---|---|---|
   | `--help` | 0 | no run, no verdict |
   | `--only spacing,generator` | 3 | part run |
   | `--only ''` | 1 | `NOT PASSED` (a full run) |
   | `--only ','` | 3 | part run of nothing |
   | `--jobs -1` | 2 | `NOT PASSED` |
   | `--jobs x` | 2 | `NOT PASSED` |
   | `--line-ghz nan` | 1 | lines marked, `NOT PASSED` |
   | `--line-ghz` the row's line + 1e-10 | 1 | `NOT PASSED` |
   | default command | 1 | `NOT PASSED` |
   | `--work` naming a file | 4 | `NOT PASSED` |
   | failed load | 1 | `NOT PASSED` |
   | interrupt | 1 | `NOT PASSED` |
   | generator exits 3 | 1 | `NOT PASSED` |
   | run from another directory | 1 | `NOT PASSED` |

   No ending printed `PASSED`, except the forged line after the end (F2).
9. **The text.** F4 and F5; the figures table is below. The programs-by-name table is not redone, beyond PATH and `ngspice` (`/foss/tools/bin/ngspice`, root-owned, not writable).

## 4. Tables

**Functions probed** (inputs are in probe1.txt lines 73–209)

| Function | Inputs | Result |
|---|---|---|
| `foreign_modules` | prefix sibling, `..`, relative, link in and out | right; a link in a Python dir into the tree is trusted |
| `trusted_path` | link, read-only dir in writable parent, empty, relative, trailing `/`, absent, `/tmp`, `/usr/bin/../../tmp` | link and replaceable parent kept (F11) |
| `reap_leftovers` / `run_generator` | chains 150, 199, 200, 201, 300; hopper | 201 or more survive |
| `authority_faults` | ×4 values on each of 50 | F8 |
| `supply_faults` | 6 cases | F9 |
| `netlist_faults` | 5 cases | F9 |
| `jitter_verdict` | 14 cases | as in brief point 4 |
| `noise_control_ok` | 7 cases | edge inclusive |
| `floor_ok` | 5 cases | as stated |
| `control_ok` | 5 cases | as stated |
| `scale_ok` | 4 cases | as stated |
| `look_seeds` | 2 cases | right |
| `stages_to_analyse` | 3 cases | right |
| `spacing_verdict` | upper equal to the line, lower equal, NaN | right |
| `verdict_line` | row + 1e-10, NaN | right |
| `check8` | 10 cases | F8 |

**Tests read, cases against the code's rule**

| Test | Missing case | Break that shows it |
|---|---|---|
| `AUTH_EDGES` (test_revision 684–735) | no upper or far-side case for the 17 values that use `ABOVE_0` (the code has none either); `pass_share` 1 counted as inside | – |
| `test_supply_options_on_each_side` | `fast_v` beside a profile supply; a missing `core_regulated` | – |
| `test_netlist_lists` | only `AS` in upper case; none of `rfmode`, `trise`, `z1`… | – |
| `test_jitter_verdict` | upper bound ≤ 0 alone | W15 missed |
| `test_foreign_modules` | prefix sibling; real path only | W2, W4 missed |
| `Path` test | relative entry | W7 missed |
| `Leftovers` test | depth over 200; reaping after the generator; a signal ignored | W8, W9, W10 missed |
| Loading tests | a failed load | W5 missed |
| breaks.py | no test of its own counting | W16 missed |

**Figures**

| Where | As written | Source | Redone |
|---|---|---|---|
| README 606 | x0.916 to x1.103 | `rms_bounds(1, 157, 0.95)` | 0.91570, 1.10306 |
| README 607 | 0.435 | 0.5 / 1.103 | **0.45329 (wrong)** |
| README 126 | 3.6 V | `SUPPLY_MAX_V` | 3.6 |
| README 137 | 10 ps | `NOISE_STEP_MAX_PS` | 10 |
| README 331 | 0.164 | sinc⁴ at 50 GHz with a 10 ps step | 0.16426 |
| – | sinc⁴ at 2.5, 32 and 100 GHz | the same model | 0.99590, 0.49756, 0 |
| README 182 | 6 files | `LOAD_FROM` | 6 |
| README 131–148 | 50 lines + 3 pairs | `AUTHORITY_NUMBERS`, `AUTHORITY_ORDERED` | 50, 3 |
| Lines | 0.569 ps; 1.919 GHz; band [1.25, 1.62]; 0.0075 | `spec/targets.json` | matches |
| Kept runs (lines, time) | – | the kept files | fail_speaks 17, 0 s; fail_slow 25, 413 s; fail_unequal 41, 1736 s; pass_ring 65, 2614 s |
| Writer's fresh runs | 6, 508, 1190, 2452 s | writer's own runs | cannot be redone; mine 0, 569, 1605 s at load about 11 |
| README 603–605 | 0.736, 0.834, 498 s | – | **not redone** |
| README 630–641 | harness figures | – | not redone (the whole harness is the lead's) |

## 5. Registry entry, and what was not checked

**The registry entry is right as far as I ran it.**
- `gates/run` line 737 turns the command `["cells/ring/gate/check.py","--more-reports"]` into `python -I env/run -- python3 -I -B cells/ring/gate/check.py --more-reports`.
- Each control's command is `python -I env/run -- python3 -I -B cells/ring/gate/check.py --profile cells/ring/gate/profiles/ihp-sg13g2.standin.json --sky130-profile cells/ring/gate/profiles/sky130A.standin.json --generator cells/ring/gate/stubs/<stub>.py --more-reports`, for stub = fail_speaks, fail_slow, fail_unequal and pass_ring, with must fail, fail, fail and pass, and kept run `controls/<stub>.txt`.
- I ran the three failing controls; each matched its kept run with no line differing.
- pass_ring was not run (the lead's). `pass_lines_sha256` and `gates/run --hash` were not recomputed.

**Not checked:** common point 3; the programs-by-name table as a whole; the `before\` README clause by clause beyond the one removed limit; the two "old-code" tests; `gates/run`'s timeout against a stopped gate; whether the container keeps `/headless` between runs; run as root (L28); a full-verdict run with the tamper (part run only).

**Run versus only read:**
- **Run:** every probe result above, the tests, the breaks, and the controls (files in `work\a\build\wf1c\` and `work\b\build\wf1c\`).
- **Only read:** `PLAN.md`, `rests_on`, and the writer's sections A to F apart from their cited lines.

Files are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WF1c\work\`:
- `my-limits.md`
- `a\wf1c\chaingen.py`, `probe1.py`, `mybreaks.py`, `run1.sh`
- `b\wf1c\run2.sh`
- `a\build\wf1c\probe1.txt`, `tamper.txt`, `tests1.txt`, `tests2.txt`, `breaks_part.txt`, `mybreaks.txt`
- `b\build\wf1c\ctl_*.txt`
