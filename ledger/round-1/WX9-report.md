Saved by the lead from WX9's last message of 2026-12-11 (its final notice; saved at the time the ledger's
entry for it gives), word for word. WX9 is the verifier of gate X (calib/gate/) after its ninth round (GX9,
52a5948), on a copy of the seam the lead had planted errors in. The key to the plants is key-WX9.md (its hash
stood in lead.md before the planting); the score is in lead.md. A claim, not evidence: none of its runs has
been redone by the lead. The report's "&lt;", "&gt;" and "&amp;" are as the message carried them.

# WX9 report: gate X after round 9

Times are from `date` on the desktop. The container's clock is UTC (CET in `date`); its times are given as the container wrote them.
- `work\my-limits.md` written: 03:48:05. README first opened: 03:53:21.
- Run 1: 03:53 to 03:57:26. Run 2: 03:59:40 to 04:32:46. Run 3: 04:33 to 05:10:35.
- Bookings B1314, B1319 and B1323 were each released when their run ended. Load on aibox was 3.5 to 12.8 over the three runs; each figure below gives its own.
- Outputs are under `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WX9\work\a\build\wx9\run1\`, `...\work\b\build\wx9\run2\` and `...\work\a\build\wx9\run3\`.
- `tree\` is unchanged, and `work\a\calib` and `work\b\calib` still equal `tree\calib`.

## Findings, most serious first

**0. The lead's question.** Can a flow, after this round, leave a process running when the gate has printed its last line, or have a program of its own started by the gate? **Yes to both.**
- **A program of its own (finding 1):** a flow plants `bash` on the first PATH entry. In the next run in the same container, the gate's own `magic --version` probe runs it, before `protect()`. Shown in run 3, `plant.txt`.
- **Processes left running:**
  - A `setsid` child is not seen at all. Run 1, `flows.txt`, modes `setsid`, `pgid_then_sid` and `orphan_setsid`: the process ran on after the gate's last line, with no `FAIL flow` line. This one is stated.
  - The planted `bash` leaves a `setsid` daemon that held the gate's standard output and wrote `GATE X: PASSED` after the gate's own `GATE X: NOT PASSED` (run 3).
  - A flow that sends SIGKILL, SIGUSR1 or SIGALRM to its parent (the gate) ends the gate with no verdict line, with the flow and its child still running. Run 1: modes `kill_gate` (exit -9), `usr1_gate` (-10), `alrm_gate` (-14). This is stated at README 567 and 608–609.

**1. The gate starts a parcel's program by name: `magic` is a bash script that finds `bash` on PATH.**
- `/foss/tools/magic/bin/magic` begins `#!/usr/bin/env bash` (run 1, `env.txt`).
- PATH's first entry is `/headless/.local/bin`. `/headless` and `/headless/.local` are mode 777, owned by root, so the gate's user can make that directory.
- `find_programs` checks only magic's own path and the directories above it, never what magic's script starts. Run 3, `plant.txt`, step by step:
  - A flow of run 1, through the gate, wrote `/headless/.local/bin/bash`.
  - Run 2, `check.py --only passed`, then printed no FAIL from `find_programs`.
  - The planted program ran: marks file line "planted bash ran: pid 43 parent 42 args: /foss/tools/magic/bin/magic --version".
  - It wrote into the gate's own standard output, because the probe runs before `protect()`: "planted bash wrote into /proc/42/fd/1". The gate's output began `FORGED: a line the parcel's planted bash wrote into the gate's own output`.
  - Its `setsid` daemon held that pipe and wrote after the gate had ended: the output read through the pipe ends with `GATE X: NOT PASSED` and then `GATE X: PASSED`. Exit 1.
- The README says the opposite. README 134–136: "a program planted there by a flow of one run is found first by the next run in the same container, and is then refused by name". README 562–565 also says the gate closes its own `/proc` entry "at its start"; a program the probe starts runs before that.

**2. A link planted on PATH to any root-owned program is taken.** The README's "as found" check is never reached.
- `find_programs` (check.py 1569) applies `os.path.realpath` before calling `writable_above`. The link's own place is therefore never checked.
- README 129–130 claims "The file and the directories above it are checked both as found on `PATH` and as resolved through links." The writer's report (C) says the same.
- Run 1, `programs.txt`, with `fails=[]` in each case:
  - a link `FasterCap` → `/bin/sh` in a writable directory was taken as `/usr/bin/dash`;
  - a link to a link, ending at `/usr/bin/env`, was taken;
  - a directory that is a link to `/usr/bin` was taken.
- Run 3, `plant.txt`: a flow planted `/headless/.local/bin/FasterCap -> /bin/true`. The next run printed `FasterCap: ?` and started `/bin/true` as the field solver: `FAIL gate an error the gate does not expect stopped it: RuntimeError: FasterCap did not finish (exit 0)`.
- The test `Programs9.test_writable_above_as_found_and_as_resolved` calls `writable_above(link)` directly, so it holds a half that `find_programs` never reaches. My break `wx9_found_not_resolved` (deleting the realpath line) was missed by the whole suite.

**3. A case taken out of a test: the pivot's 5e11 case.**
- The writer's table says `Bounds9.test_the_pivot_on_both_sides` holds "1e6 solved; 5e11 solved; 2e12 refused", and README 389–390 cites the test for the 5e11 case.
- The test (test_gate.py 3027) holds only `((1e6, True), (2e12, False))`. Its `1e-4 if r > 1e9` branch is now dead.
- My break `wx9_pivot_1e7` (`PIVOT_RELATIVE = 1e-7`, five orders wider) passed the whole suite: run 2, "NOT CAUGHT".
- My own probe (run 1, `strict.txt`) gives 1+5e11 solved, relative error 2.21e-5; 1+1e12 solved, 8.89e-5; 1+1.01e12 refused.

**4. A wrong figure in a changed README line.**
- README 362 says "10 to 10^6 lines". `NUMBER_KEYS` (check.py 241) gives `"netlist_max_lines": (int, 10, 10 ** 7)`, and the same README's table at 375 says "(10 to 10^7)".

**5. The writer's report claims a stated limit the README does not hold.**
- Report A.2: "README 608 states what cannot be closed: SIGKILL, any other signal that ends the gate, and the gate's own children."
- README 608–611 says nothing of the gate's own children. A script search for "children" finds only line 100, which lists them and says nothing of their ending.
- In the code, the probes and FasterCap (`subprocess.run`, the gate's own group) are not in `GROUPS`. On SIGTERM, `os._exit` leaves a running FasterCap solve going until it ends or meets its timeout. This is from reading only; I did not send a signal during a solve.

**6. "A figure exactly at the bound is taken" (README 57) is false for figures written with many decimals.**
- The slack, (1 + 1e-9) of half a unit, is smaller than a float's error at about 60 once there are about 7 or more decimals.
- Run 1, `strict.txt`: figure `60.1000000000` against hand 60.10000000005 gives |diff| 5.000089e-11 against a bound of 5.0000000050e-11: refused. The same figure against hand 60.100000000051 is also refused.
- At one decimal the slack does what the README says (`60.1`/60.05 is taken; `60.1`/60.0499999999 is refused).

**7. A break the round made unrunnable.**
- `f_numbers_whole_taken` (breaks.py 236) replaces `ok = isinstance(v, int)         # written whole` with `ok = True`. The rest of the line, `: 2.0 is refused ... (GX9, B)`, stays after `True`, so check.py no longer parses.
- Run 3, `breaks_only.txt`: "NOT CAUGHT: caught only by an error or a vanished test", with all 217 tests vanished.
- This is one of the eight older breaks the writer did not rerun. The harness counted it correctly, but the break no longer tests what it names.

**8. Eleven of my fifteen breaks passed the whole suite** (run 2, baseline 217 tests OK, 134 s, load 11.7):
- `wx9_kill_pid_by_sigterm`: `kill_pid` sends SIGTERM instead of 9, so a `setpgid` child that ignores SIGTERM survives.
- `wx9_flow_keeps_the_mask`: the flow starts with the three ending signals blocked.
- `wx9_window_open`: the SIG_BLOCK removed.
- `wx9_signal_ends_last_group_only`: the handler ends only the last group.
- `wx9_found_not_resolved`: the realpath line deleted.
- `wx9_versions_fall_back_to_name`: a probe falls back to starting the program by name.
- `wx9_only_own_files_count`: a writable place counts only if the user owns it.
- `wx9_first_digit_only`: the underflow test looks at the first digit only, so `0.1e-400` is taken as 0.
- `wx9_exponent_whole_taken`: `1e3` is taken for a whole-number key.
- `wx9_harness_new_failure_counts`: a failing test that was not in the baseline counts as a catch.
- `wx9_pivot_1e7`: see finding 3.

Four were caught: `wx9_one_round_only`, `wx9_first_paren`, `wx9_one_left_ignored`, `wx9_unsigned_zero_taken`.

**9. Smaller points.**
- The harness counts any `FAIL:` as "caught by a test's own assertion", including a test unrelated to the broken code, and an AssertionError raised by the code under test. README 812 does not say so.
- `README 601` "prints no verdict line" is not true for a signal that lands after `print("GATE X: PASSED")`: the line is already printed, and the exit is then 143. This is from reading.
- SIGSTOP sent by a flow to the gate is not stated: the gate hangs with no FAIL. This is from reading.
- Under `env/run`, the gate and its flows inherit SIGQUIT as ignored, from bash's `&`. Run 1: SIGQUIT to the gate did nothing; the flow's status shows `SigIgn 0x1001004`, meaning SIGQUIT is passed on ignored. Not stated.
- `/headless/.spiceinit` and `/headless/.magicrc` are mode 666. The tie's ngspice (and the flow's magic) read these by HOME. The README says only that the tie's ngspice rests on PATH. This is from reading.

## Limits, three comparisons

**(own list, from `work\my-limits.md`)**

| # | Limit (from code) | Ended |
|---|---|---|
| L1–L3 | a process that leaves the session by setsid (alone, double-fork, or after setpgid) is not seen | stated at 613–614: "A process that leaves the session (`setsid`, a session of its own) is in neither the flow's group nor its session: it is not seen and not ended" |
| L5 | zombies not counted | stated at 585: "and that is not a zombie" |
| L6 | off Linux only the group is tried | stated at 566: "Off Linux (a host run of the unit tests, never the gate)" |
| L7 | a fork chain can outlast END_WAIT_S and run on after the last line | partly stated at 590–591 ("if any still run after the wait, a second FAIL"); that they then run on after the gate is not said, and 582's "Nothing of the parcel's outlives the gate where the gate can see it" is false in that case. **A finding** (minor; my chain in run 1 was killed in the first rounds) |
| L8 | END_WAIT_S typed in the code | stated at 392: "`END_WAIT_S`, 10 s, the time the gate waits" |
| L9 | the 0.05 s round interval typed in the code | **a finding** (not in the "numbers typed" list) |
| L10 | a process in state D can outlast SIGKILL | **a finding** (not stated) |
| L11 | a group or session id given again is ended as the flow's | stated at 619–622: "a group or session given the same id again would be ended as the flow's: the gate does not check for this" |
| L13 | an unreadable `/proc` entry is skipped silently | **a finding** (minor) |
| L14–15 | a process of another user, or a failed kill, is swallowed | **a finding** (not stated) |
| L17 | a flow can SIGKILL or SIGSTOP the gate | SIGKILL stated at 567: "A process can still kill the gate; a killed gate prints no verdict"; SIGSTOP **a finding** |
| L19–20 | other signals and SIGKILL leave groups running | stated at 608–609: "SIGKILL, which no process can catch, leaves every group running; so does a signal of any other kind that ends the gate" |
| L21 | SIGPIPE ignored | **a finding** (minor, not reachable by a flow) |
| L22–23 | signals caught only in the gate's own process, after the loads | **a finding** (minor) |
| L24–25 | handler re-entry; a signal after the verdict line | **a finding** (finding 9) |
| L27 | ignored dispositions passed on to the flow | **a finding** (SIGQUIT, finding 9) |
| L29 | probes and FasterCap not ended on a signal | **a finding** (finding 5) |
| L30 | `sys.executable` not checked by `writable_above` | **a finding** (not stated; run 1 shows `/usr/bin` not writable, so it is harmless in the image) |
| L31–32 | "as found" half never reached; links taken | **a finding** (finding 2) |
| L33 | under root every program FAILs | **a finding** (minor) |
| L34 | a directory the user owns, made unwritable | not open in the image: `/headless` is root's, mode 777 (run 1). No finding |
| L35 | interpreter, libraries and PATH of the started program | **a finding** (finding 1; LD_LIBRARY_PATH entries are all root's and not writable, run 1) |
| L36 | a program not found is no FAIL | partly stated at 371 ("prints the tool 'not found'"); **a finding** for the solve's OSError path |
| L38, L40 | no recheck of the found file; no hash of it | **a finding** (minor) |
| L39 | the tie's ngspice found by name | stated at 136–138: "`tie.py` starts `ngspice` through `sim/spice.py`, by its name, on the caller's `PATH`" |
| L41–43 | zeros in every spelling are 0 when signed; unsigned 0 refused | stated at 167: "one written as 0 (`0`, `0.0`, `-0`) is 0" |
| L44 | whole keys written whole; ranges typed in the code | stated at 349–357 |
| L45 | plate slack | stated at 56–61, but the text is false at many decimals (finding 6) |
| L46 | `PIVOT_RELATIVE` typed in the code | stated at 386–387 |
| L47 | any line in (0, 100) is taken | stated at 71: "any line above 0 and below 100 % is taken" |
| L48 | any FAIL counts as a catch | **a finding** (finding 9) |

**(i) The writer's table "Limits", lines cited:**

| Row | Cited line | What I found |
|---|---|---|
| WX8 3 | 608: "What cannot be closed: SIGKILL, which no process can catch" | present; the report's "and the gate's own children" is not there (finding 5) |
| WX8 4 | 138: "rests on the caller's `PATH`" | present (137–138) |
| N5 | 619–622: "it does not check that the process descends from the flow" | present (621) |
| WX8 7 pivot | 388–389: "a series of 1 and 2e12 ohm is refused" | present; the test lacks the 5e11 case the text cites (finding 3) |
| WX8 7 ranges | 355–356: "rest on nothing measured" | present |
| setsid | 613–614: "is in neither the flow's group nor its session" | present |
| signal window | 604–607: "no test sends a signal into that window" | present (607). My run 1 `window.txt` sent each of SIGTERM, SIGHUP and SIGINT into it: each was taken after the unblock, the flow was ended and named, and the exit was 143, 129 and 130 |
| planted programs | 125–143 | false at 129–130 and 134–136 (findings 1 and 2) |

**(ii) Report prose:**
- "setsid stays a stated limit": stated, 613.
- "the gate's own children": **not found** (finding 5).
- "it does not check that the process descends from the flow": stated, 621.
- "The 340 s worst case ... extrapolated": 376 says "(so about 340 s at 1000, at worst)", which states it as arithmetic; stated weakly.

**(iii) The before README's limit sentences against the tree's:**
- Before 556–560 (setsid not seen; a pipe held through `/proc`; a group id given again) → tree 613–622, kept clause by clause.
- Before 57 → tree 57–61, kept.
- Before 742–743 → tree 819–824, kept and widened.
- No limit was dropped.

## Points

1. **Leftovers.** Run 1, `flows.txt`, 17 flows through the gate (`--only extract`, seed 25, about 0.6–1.9 s each, load about 12.2):
   - In the group, by setpgid, an orphan in the group, a child ignoring SIGTERM, a zombie-holder, a name `s) Z 7 7 7` (read correctly by `rindex`), and a fork chain: each was ended and named by `FAIL flow ... left 1 process running in its group or session`, and nothing ran after the gate.
   - setsid, setpgid-then-setsid and orphan+setsid: the escaped process ran on after the gate; no FAIL; it was ended by me by pid.
   - A real zombie is not named.
   - `group_members` reads state (0), group (2) and session (3) after the last ")".
2. **Signals.** Run 1, `signals.txt`, with the flow blocked in a sleep:
   - TERM gave 143, HUP 129, INT 130: no verdict line, both processes ended.
   - QUIT was ignored (inherited) and PIPE was ignored; the gate ran on until my SIGTERM.
   - USR1 gave -10 and ALRM -14, with the flow and child left running.
   - TERM then INT gave 130; TERM twice gave 143.
   - At the very start (during module load) the exit was -15. After the header it was 143, with no groups.
   - "During the ending": my chain was already ended, so this case was not reached.
   - `gates/run` `run_one`: any exit other than 0 with a last line other than `NOT PASSED` gives None ("no verdict").
3. **Programs.** Run 1, `programs.txt`:
   - Today's image: no fails; the three programs are found at `/foss/tools/{magic,rftoolkit,ngspice}/bin`.
   - A 555 file in a writable directory: FAIL, naming the directory. A 755 file in a 555 directory: FAIL, naming the file. Two directories above that are 555 with the third writable: FAIL, naming the third.
   - `/`: None.
   - An empty entry, `.` or a relative entry (cwd holding FasterCap): FAIL, by the write check.
   - An absent entry, the same entry twice, or a non-executable file first: no effect.
   - Empty PATH, and PATH unset (falls to `/bin:/usr/bin`): nothing found, no fail.
   - Links: taken (finding 2).

   Starts of programs by the gate and the tree files it loads (from reading check.py, fieldsolve.py, tie.py):

   | File:line | Program | How found |
   |---|---|---|
   | check.py 904 | flow, ring (`sys.executable`) | the interpreter's path, not checked |
   | check.py 1594–1595 | magic, FasterCap, ngspice `-v` probes | `PROGRAM_PATHS`; magic's script then finds `bash`, `uname` and `cut` by PATH (finding 1) |
   | fieldsolve.py 84–88 | FasterCap | absolute path, refused otherwise; environment inherited, plus OMP_NUM_THREADS |
   | tie.py via sim/spice.py | ngspice | by name (stated) |

4. **Strict readers.** Run 1, `strict.txt`, 58 tokens, each signed and unsigned:
   - Every zero spelling (`0`, `-0`, `+0`, `00`, `0.`, `.0`, `0e5`, `0e-400`, `0f`, `0meg`) is 0 when signed and refused unsigned. `0x0` is refused.
   - `1e-400`, `1e-330`, `1e-324`, `1e-307a` are refused as "below a float's range".
   - `2.2250738585072014e-308` is taken; `...201e-308` and `...2011e-308` are refused; `...2012e-308` is taken (it rounds up).
   - Numbers: `2.0`, `2e0`, `1200.0`, `1e3`, `"2"`, `true` are refused for whole-number keys. `30`, `1e3` and `3e1` are taken for the halfwidth.
   - Plate slack and pivot: findings 3 and 6.
5. **Tests and harness.**
   - Suite: run 1 "Ran 217 tests in 136.285s OK", and run 2's baseline "Ran 217 tests in 133.813s OK". The names are equal (217 = 217, a script compare). Run 3's baseline gives 217 as well.
   - Loops are listed by script in `work\loops.txt` (155 rows).
   - `--only` breaks (run 3): 12 of 13 caught by a test's own assertion, 1 only by an error or a vanished test (finding 7), 0 missed.
   - My breaks: 4 caught, 11 missed (finding 8).
6. **Controls and hash** (run 3, `controls.txt`, under `steady()`, load 4.7–5.7):
   - pass: exit 0, 91 lines, 0 lines differ.
   - fail_table: exit 1, 110 lines, 0 differ.
   - fail_sideoverlap: exit 1, 93 lines, 0 differ.
   - `gates/run --hash`: X `66bf989f…f9f7e4`, the same as the registry; pass lines `0cdc07c7…cbc2`, the same.
   - Lines printed before the first flow: header, python (masked), versions, the protect line, and the inputs and solve parts. `find_programs` prints nothing when it passes, so the writer's claim holds in the image.
7. **Limits:** see above.
8. **Figures:** the table below.
9. **The one command and forged lines.** Run 3, `forge_*.txt`: a gap stub that forges into its ancestors, registered as X's only control, run through `gates/run --controls=X --no-tests`.
   - `/proc/<gates/run>/fd` gave EACCES: `gates/run`'s process is closed.
   - The forged lines reached fd 1 and 2 of a process above it (pid 19 in the container) and appeared in env/run's outer output: 3 `GATE X: PASSED` lines in the task output file.
   - `gates/run` printed "ok gate X, control 'WX9 forge now': not passed, as it must" for both modes.
   - So the README's verdict statement holds. "The forged lines appeared in the one command's own output" held in my run only for the stream above `gates/run`, not its captured output.
   - The registry also failed for my `wx9/` files and for having no passing control; that was expected in the copy.
10. **Leftovers in the tree:** the suite left 504 files before and after, no differences, no `__pycache__`, only `build/gateX`. Every run's sent copy had no differences outside `build/`. The final `ps` showed only the run itself.

## Tables

**Functions probed:**

| Function | Inputs |
|---|---|
| `group_members` | real processes: group, setpgid, setsid, setpgid then setsid, orphan, orphan+setsid, zombie, a ")" in the name, a fork chain |
| `end_group` / `end_groups` | each of those flows; SIGTERM during the ending (not reached) |
| `on_ending_signal` | TERM, HUP, INT, QUIT, USR1, ALRM, PIPE, two in a row, at the start, after the header, inside the blocked window |
| `find_programs` / `writable_above` | 15 cases in point 3, plus a planted bash and a planted link in the real image |
| `spice_value` | 58 tokens × signed/unsigned |
| `numbers_of` | 42 values over 5 keys |
| `Lines` plate | 19 (figure, hand) pairs |
| `effective_r` | 9 resistances × both directions |

**Tests read, each list of cases beside its rule:**

| Test (line) | Cases | Rule | Missing |
|---|---|---|---|
| Members9 2752 | (101 g100 s100 counted), (102 g102 s100 counted), (105 g100 s7 counted), (103 Z), (104 own), (106 7/7) | not Z, and group or session matches | none of the rule's members missing |
| Members9.ending | `[[100,102],[102],[]]`; `[[102]]`; closing with 2 groups | kill_group, then kill_pid each; the second FAIL | the signal sent (9 vs 15) is never held: break `wx9_kill_pid_by_sigterm` missed |
| Leftovers9 | setpgid; TERM, HUP, INT | ENDING | other signals; the flow's mask; the blocked window (3 breaks missed) |
| Programs9 writable 2930 | link, found/, target, real/, none | both chains | `find_programs` with a link (finding 2) |
| Programs9 planted 2960 | magic file, FasterCap dir, ngspice file | stop before starting | a link; a program the started script finds by name |
| Programs9 solve 2977 | absolute, "FasterCap", None | isabs | — |
| AuthorityNumbers probes 2033 | all three in `PROGRAM_PATHS` | start by path | a program absent from `PROGRAM_PATHS` (`wx9_versions_fall_back_to_name` missed) |
| Bounds9 normal 3001 | min taken, ±just below refused, −min taken | `abs < NORMAL_MIN` | — |
| Bounds9 underflow 3010/3016 | 1e-400 ±, 1e-330, 1e-324a, unsigned 1e-400; 0, 0.0, -0, 0e5, .0 | v == 0 and a digit 1–9 | a non-zero digit after the first (`0.1e-400`; break missed) |
| Bounds9 pivot 3027 | 1e6 True, 2e12 False | pivot ≥ 1e-12 | 5e11 (finding 3) |
| Bounds9 whole key 3041 | 60.0, 1000.0, 2.0 refused; 30 taken | isinstance int | `2e0`/`1e3` with text (break missed) |
| StrictBounds plate 2429 | 23 cases incl. 60.1/60.05, 60.1/60.0499999999 | 0.5e-d(1+1e-9) | many decimals (finding 6) |
| Harness9 | vanished; missed | three counts | a new-test failure counted as a catch (break missed) |

**Figures** (the list made by script: `work\figures-list.txt`, 160 runs of digits; the rest are round, finding or break numbers, names and dates):

| Where | Figure | Source | Redone |
|---|---|---|---|
| 57 | 1 + 1e-9 | check.py 352 | same |
| 58 | 60.1 − 60.05 = 0.05 + 4.3e-15 | arithmetic | 4.26e-15 ✓ |
| 59 | 60.0499999999 is 1e-10 beyond | arithmetic | 0.0500000001; slack 5e-11 ✓ |
| 60 | 67.2/67.25 and 67.22/67.2250 taken | arithmetic | 0.04999999999999716 and 0.0049999999999954525, both taken ✓ |
| 133–134 | /foss/tools/bin; resolve to /foss/tools/*/bin; root's | run 1 `env.txt` | ✓ |
| 134 | /headless/.local/bin first, absent | run 1 `env.txt` | ✓ |
| 167 | 1e309, 1e-400, -1e-330, 2.2250738585072014e-308, 4.9e-324, 2.225073858507201e-308 | run 1 `strict.txt` | ✓ |
| 349–351 | 2.0 refused, 30 → 30.0 | run 1 | ✓ |
| 358 | 1–86400, 1–3600 | NUMBER_KEYS | ✓ |
| 359 | 1e-15–1e-6 | NUMBER_KEYS | ✓ |
| 360 | 1e-9–1e-2 | NUMBER_KEYS | ✓ |
| 361 | 5–1000 | NUMBER_KEYS | ✓ |
| 362 | 1000–10^9 bytes | NUMBER_KEYS | ✓ |
| 362 | **10–10^6 lines** | NUMBER_KEYS 10**7 | **✗ (finding 4)** |
| 362 | 3–5000 nodes | NUMBER_KEYS | ✓ |
| 389–390 | 2e12 refused; 5e11 within 1e-4; 1e6 within 1e-9 | run 1 | refused; 2.21e-5; 8.23e-11 ✓ (but the test lacks 5e11) |
| 392, 588, 591 | 10 s | check.py 773 | ✓ |
| 602 | 143, 129, 130 | 128 + 15, 1, 2; run 1 | ✓ |
| 631 | exit 1 | run 3 (gate NOT PASSED, exit 1) | ✓ |

## Ran, and only read

**Ran:**
- the suite three times (as baselines);
- 17 flows and 12 signal cases through the gate;
- 3 window probes;
- the program and strict probes;
- 15 own breaks;
- 13 breaks by `--only`;
- 3 controls;
- `--hash`;
- 2 forging flows through `gates/run`;
- 2 planting experiments.

**Only read:**
- the reasons in L10, L14, L24–L25 and L28–L29;
- `.spiceinit` and `.magicrc`;
- `tie.py` and `sim/spice.py`.

**Not checked:**
- the whole harness of 170 breaks: hours, the lead's;
- the other seven controls;
- a signal during a FasterCap solve;
- a fork chain that outruns `end_group`: my chain was ended at once, so L7 is unshown;
- the 30 round breaks again on the final commit, beyond my five.
