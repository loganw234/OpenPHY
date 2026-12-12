Saved by the lead from WA9's last message of 2026-12-10 (saved within minutes of its arrival, at the time
the ledger's entry for it gives), word for word. WA9 is the verifier of gate A (the PDK profile's gate,
tools/profile/gate/) after its ninth round and the mend GA9b, on a copy of the seam the lead had planted
errors in. The key to the plants is key-WA9.md; the score is in lead.md. The report's "&lt;", "&gt;" and
"&amp;" are as the message carried them.

# WA9 report: gate A after round 9

From 20:23 to 22:12 on 2026-12-10 (times from `date`). I did two batched runs on aibox in the pinned image, from work\a and work\b, each through the start gate and each booked. Run 1 started 20:33:45 and ended 22:04:52, booked as B1187. That booking ran out at 21:50 while the run was still going, which is my fault; I released it at 22:05. Run 2 went from 22:06 to 22:11:38, booked as B1208 and released at 22:11. The load on aibox was 12.2 to 13.2 during run 1 and 9.8 to 12.8 during run 2, and the container saw 1 processor. Everything I report as run comes from these two runs; everything else I only read.

## Findings, most serious first

1. **The watch misses Python children started through the standard library's own launchers, and the README says it sees every process.** I gave each probe tool a profile command that starts a Python child; the child imports the gate's `libref.py` and leaves a mark. Three were not seen at all (stands_on [] and started [] in each, with the mark made):
   - `multiprocessing.get_context("spawn")`
   - `multiprocessing.get_context("forkserver")`
   - `_posixsubprocess.fork_exec`, the call multiprocessing makes through `util.spawnv_passfds`

   A Python child started from a `threading.Thread` that outlives `Watch.stop()`, or from an `atexit` function, is also unseen, in a lookup and in the profile command alike. The README states the opposite:
   - README 558: "(round 9) **every process the tool starts**, through the interpreter's own calls".
   - README 573 names only "a process started from C (a compiled extension calling `fork` or `exec` itself …)".

   None of these is a compiled extension of the tool, and a ProcessPool with a spawn or forkserver context is just the kind of honest convenience the tripwire is said to be for (README 547). I did not get a whole-gate verdict for this: my stub built on `spawnv_passfds` failed on my own mistake (it passed str where the call wants bytes, "TypeError: expected bytes, str found"), so the gate failed it on 1d to 5 for that reason. The worker-level probes (`probe_watch.py`, run 1) stand.

2. **A profile command that leaves by `os._exit` hides everything the watch saw, and the gate prints nothing about it.** This was stated in the README before the round and the round removed it.
   - Worker probe: STANDS_ON file absent, and `write_profiles` takes that as nothing seen (`check.py` 823-829, `except Exception: pass`).
   - Whole gate, my stub `wa9_exit`: the profile command starts a Python child that imports `libref`, runs the passing stub's `write_profile.py` from inside the gate's directory, then calls `os._exit(0)`. Result: "PASS run the tool's calls and profile commands touched no Python file of the gate's", 50 passed, 0 failed, no `report run` lines (run 2, `gate_exit.txt`, part run env,1d,4a,4b,4c,5,7).
   - The "before" README said: "A tool that exits or kills the worker before its result is written also hides a leak (the call fails by name, but the leak is not listed)." The new README has no such sentence; a Python search for kill / exits / leak finds none.
   - It is still true, and for the profile command it is worse than the old sentence: the command does not fail at all.

3. **The harness counts a break that makes a scenario raise as caught, in far more scenarios than the README says.** README 713 says some scenarios turn "the gate fell over on this" into false, "(a list in `more_scenarios.build`)"; that list holds 7. I called each registered scenario with an object that raises KeyError on any attribute (run 2, `breaks2.txt`): **26 of 71 scenarios turn any non-typing exception into False, and 198 of the 449 breaks are aimed at them.** That includes all 10 of round 9's scenarios and 11 of `more_scenarios_d`, through their `judged` wrappers.
   - In those scenarios a break that only crashes is counted "caught", never "raised", so the harness's rule ("raised … not a sight") does not hold for 44 percent of the breaks.
   - My run-1 measure of which breaks are caught only by such an exception did not unwrap the double wrapper (my mistake), so I have no per-break count. Three of the writer's breaks in `causes_are_named` were caught with a FELL line; those three are the cause the scenario asks about.

4. **Gaps in the round's case lists: 16 of my 17 breaks were missed** (run 1, `breaks.txt`; the writer's 84 breaks for the same 12 scenarios were all caught). Each one below lets a change through that no case holds:
   - `pin_place`, all 5 missed:
     - the cell line need not name the cell as a word (`\b` dropped);
     - another cell is looked for only from the second line after the cell line;
     - another pin is not looked for on the line just before the capacitance (`nl - 2`);
     - a `rise_capacitance` line is taken as the capacitance;
     - the pin line may carry an unmatched quote.
   - `watch_sees_what_it_must`, all 5 missed:
     - `python` after `=` or a quote is no longer a Python word;
     - the branch "this interpreter's own path" is removed;
     - the gate's directory is matched only as `GATE_DIR`, not as its realpath;
     - `os.spawn`'s argv is dropped;
     - an executable that differs from argv[0] is dropped.
   - `causes_are_named`, both missed:
     - a missing timing file looked for at the slow corner only (the scenario tries only slow);
     - `pass_lines` that is not a table (no case, so the break lets it stop the gate).
   - `settle_cases`, 2 missed:
     - a negative slew or load entry is taken;
     - a negative delay entry is refused.

     The scenario's own docstring says "a delay of -1 ps is taken … a slew or load of -1 is not", but its list of values is (0.0, inf, nan) only. That is a claimed case the test does not have.
   - `worksheet_adds_up`, missed: 1b's 2e-5 widened to 2e-3. This confirms the writer's named gap.
   - `message_content`, missed: check 2's 1e-4 widened to 1e-2.
   - Caught: only "the no-load deck slower than the entry is not named unreachable".

5. **The watch misses the gate's directory spelled any way but absolute.** README 564 says a command "whose command names a path under the gate's directory fails `run`". In the profile command, each of these read `libref.py` and was printed as a report only, never failed:
   - `cat libref.py` with `cwd=` the gate;
   - `cat ../../wa9t/tools/profile/gate/libref.py`;
   - `sh -c 'cat "$GG/libref.py"'`;
   - `cat` through a symlink to the gate.

   Only `cat <absolute path>` was named. In a lookup, a hard link, a symlink named `.txt`, an `os.open` relative to a `dir_fd`, and a read of `controls/pass_tool.txt` were all unseen. Those fall under the stated "a tool written to get round it" (README 549-550), but the relative and cwd spellings are honest-mistake shapes that the README's sentence at 564 covers and the code does not.

6. **A Python child is not known "as a word" after a shell separator.** `true;python3 …`, `true&&python3 …` and `$(python3 …)` were not classed as Python. They failed only because my child's argv happened to name the gate's directory; a child that finds the gate itself would pass. `true; python3` (with a space) was classed as Python. README 563 says "as a word".

7. **Honest commands are failed by `run`.**
   - `echo --lang=python` gives "started a Python process", from the `=` in the regex.
   - `true …/tools/profile/gatekeeper/notes.txt` gives "names the gate's directory": a plain substring test (`names_the_gate`, toolworker.py 110-111) matches any path that merely begins with the gate's path.
   - Neither is stated in the README.

8. **The README misstates which round-9 scenarios swallow exceptions.** README 713 quoted above; see finding 3.

9. **`path_of_the_gate` is wrong for one input it is said to handle.** `in_tree(ROOT)` is False, because `ROOT.startswith(ROOT + os.sep)` is False. So an incoming `sys.path` entry that is the tree's top exactly stays in Python's own list, at the front. The docstring says the tree's top goes last. Under `-I` the gate's start path has no tree entry (run 1, `modules.txt`), so today this is harmless. Read only, not run.

10. **The gate's directory holds complete passing answers that the watch does not see read.**
    - `stubs/profiles/*.json` are full passing profiles.
    - `controls/pass_tool.txt` holds every hand and chain figure.

    A lookup reading `controls/pass_tool.txt` was unseen. README 567 states only that "Reading `authority.json` is data and is not flagged"; the kept runs and the stub profiles are named nowhere as readable answers.

11. **`comparisons.py` counts a docstring line as a comparison.** It prints "check.py:126 apart() NO BREAK", but line 126 is inside `within()`'s docstring. Its "28 calls … 2 with no break" therefore holds one false entry; the only real gap is 567 (2e-5).

12. **A cited README line does not hold what the report says.** The report gives "L17 … added, README line 735". Line 735 reads "- `check.py` line 76: the return of `close_to_others` on a system that is not Linux (the tests run in the image)." The `confirm_pin_place` sentence is at 736.

13. **Line numbers of another tree.** The report's "check.py:544" for 1b's 2e-5 is 567 on this tree. Its 973, 1012, 1099, 1135 and 1163 are also from the writer's tree. The README's own list at 728-753 says it gives 1274269's line numbers.

14. **A number in the code is missing from the README's list.** `check.py` 1029, `0.0 < got < 1.0e6` on `chain_delay_ps`, is not listed (README 395 lists only the gate delay's 1e6 at 980). It is verdict-neutral, since any such figure fails the 1 percent line anyway.

15. **The registry hash disagreed in my copy after my own probes.** After run 1's probes, `gates/run --hash` in my /tmp copy gave A `4e673bdf…` against the registry's `77e6cf0a…`, while pass_lines agreed (`399cdafe…`). A `tools/profile/gate/__pycache__/` was present by then. My own probe children (run with `-I` but without `-B`) imported `libref` and most likely wrote it, so I take this as my doing, not the gate's.

    It does show a limit (my L21): `verify_frozen` skips `__pycache__` (check.py 310), so a parcel child that writes a compiled file into the gate's directory is not a `run` FAIL. Only the registry hash on a later run would show it, if that hash covers `__pycache__`, which I did not check.

## My list of limits (work\my-limits.md, written before reading the README's limits)

| # | limit | how it ended |
|---|---|---|
| L1 | lookups judged only at the hand points | a finding: README 220 describes the 7 points, not that every other point is unjudged |
| L2 | only the inverter and the NAND | stated at 432: "cells other than the reference inverter and the two-input NAND" |
| L3 | check 2 only on H1's table at slow | stated at 364-366: "A tool that clamps or extrapolates on another table, another cell or another corner's file is not asked there." |
| L4 | gf180 reported only | stated at 444: "gf180mcu none (reported only)" |
| L5 | SG13G2 held at its grid points | stated at 405-407: "On SG13G2 `gate_delay_ps` never enters check 6 …" |
| L6 | sky130 held on the chain (mean of two arcs) | stated at 411: "sky130: the chain holds the mean of two arcs." |
| L7 | multiprocessing, `_posixsubprocess` and ctypes starts unseen | ctypes: stated at 573 ("a process started from C"); multiprocessing and `_posixsubprocess`: a finding (F1) |
| L8 | a process started after `stop()` (thread, atexit) unseen | a finding (F1) |
| L9 | what a non-Python child does | stated at 574-575: "a child that is not Python and does not name the gate's directory … printed, not failed" |
| L10 | the gate's directory spelled another way | a finding (F5); 564 says the opposite |
| L11 | reads of non-code files (kept runs, stub profiles) | partly stated at 567 (authority.json only); otherwise a finding (F10) |
| L12 | a copy of `libref` carried by the tool | stated at 576: "or carries a copy of it" |
| L13-L15 | `dir_fd`, hard link, tampering with the watch | stated at 549-550: "It is not built to stop a tool written to get round it, and it cannot" |
| L16 | absent STANDS_ON file taken as nothing seen | a finding (F2; a removed limit) |
| L17 | Python told by name only; false hits | renamed interpreter: stated at 549; the separator and `=python` sides: findings (F6, F7) |
| L18 | any process in a lookup fails, even zcat | stated at 561: "any process started by a lookup or the probe fails `run`" |
| L19 | time limits typed in the code | stated at 591: "a call is given 300 s and a profile command 900 s" |
| L20 | sim/, spec/ (and env/) held by no registry hash | sim and spec stated at 513-514: "no hash of the registry holds their files"; env/ (inside.py is run by the gate): a finding, minor |
| L21 | `verify_frozen` skips `__pycache__` | a finding, minor (F15); 487-488 states only "the build directory" |
| L22 | kept runs are of stubs | stated at 420: "Every verdict the gate has given is of a stub of its own" |
| L23 | comparisons outside within()/apart() | a finding: `comparisons.py` reads only check.py's within/apart; gridpoint's `x[1] < target` split and the deck choices (/50, 20×, 2×, 0.1, 80 halvings, 1e4) have no break text (Python search of tests/) |
| L24 | 1b's 2e-5 has no break | stated by the writer; README 390 lists the number, not the gap; I confirmed it with a missed break |
| L25 | the kit's models taken as truth | stated at 438: "That the SPICE runner's models are right for the corner" |
| L26 | `confirm_pin_place`'s cell line need not be a header; a capacitance after the pin group closes | a finding (F4) |
| L27 | committed profiles | stated at 463: "`profiles/<kit>.json` is only compared byte for byte (4c)" |

Writer's cited lines, with what I found there:

| report row | line | text found |
|---|---|---|
| L1 | 420 | "- **Any real tool, so far.** Every verdict the gate has given is of a stub of its own …" (holds it) |
| L2-L3 | 220 | "| 1d | The tool's `lookup` against the worksheet at the 7 hand points of each kit (21), and `pin_capacitance_ff` against the quoted lines in the slow corner's file …" (holds it; all H points are slow in authority.json) |
| L4 | 364 | "- **What check 2 asks, and of which table** (8a)." (holds it) |
| L8 | 411 | "- **sky130: the chain holds the mean of two arcs.**" (holds it) |
| L10 | 353 | "- **One driver, and so one column at slow.**" (holds it) |
| L12 | 345 | "- **How those figures are made.** `tests/room.py` …" (holds it) |
| L15 | 45 | "bound taken at its value and refused at the next float past it … These ranges were set in round 8, after" (holds it) |
| L15b | 47 | "**A range is what the gate takes as a value, not what passes**" (holds it) |
| L15c | 60 | "**The part of each range with which the kept run still passes**" (holds it) |
| L17 | 735 | "- `check.py` line 76: the return of `close_to_others` on a system that is not Linux" (**does not hold it**; F12) |
| L18/L24 | 544, 547, 573 | "### What the independence check is"; "**The check is a tripwire for an honest mistake, not a wall.**"; "What it does not see: a process started from C …" (hold it, but see F1) |
| L19 | 591 | "a call is given 300 s and a profile command 900 s" (holds it) |
| L20 | 375, 383 | "The gate's own choices that live in its code"; "The other numbers in the code that decide a verdict" (holds it) |
| L21 | 436 | "The gate's own SPICE chain is one structure …" (holds it) |
| L23 | 371 | "**A count short for want of convergence is the parcel's FAIL**" (holds it) |
| L26 | 432 | "cells other than the reference inverter and the two-input NAND" (holds it) |
| L28 | 424 | "**The chain's neighbour self-check needs all three corners.**" (holds it) |
| L29 | 435 | "A lookup exactly at the end of an axis …" (holds it) |
| W5 | 72 | "**An integer too large for a float** (round 9, WA8's finding 9)." (holds it) |
| added point | 498, 513, 535 | "### What a parcel's process can reach"; "no hash of the registry holds their files"; "**What it does not cover:** …" (holds it) |

## The nine common points and my brief's points

1. **Not-finite figures.** Read: `within`/`apart` and `finite`, which takes 10**400 (check.py 113-133). `case_faults`' new finite guard is held. No new path where NaN passes. Not run beyond the writer's scenarios (84 of its breaks were caught).
2. **Values in authority.json and numbers in the code.** `grid_rules` re-read; the bounds match README 52-58. My `ast` scan of four files (work\numbers.py) matches README 375-398 except check.py 1029 (F14). toolworker's only constant is MOST=8, which only cuts.
3. **Lines read whole.** New in round 9: `pass_lines.A` absent or `pass_lines` not a dict gives "has no pass_lines.A". No case holds the not-a-dict side (F4).
4. **Kept runs.**
   - `fail_reads_the_gate_by_a_child` by its registry command: 105 lines, same as kept, exit 1.
   - `fail_clamp`: 103 lines, same, exit 1.
   - `gates/run --hash` in my copy: see F15.
   - Of the nine stubs, only `fail_reads_the_gate_by_a_child` starts a process; the others read `stubs/chain_delay_ps.json` and start nothing (Python search), so the writer's "a new line is printed only when the tool starts a process" holds.
5. **Children.** The tool's processes run with cwd `build/gate-A/tool_cwd`, inside the tree; these are the parcel's. I found a `__pycache__` in the gate's directory, which I believe my own probes made (F15).
6. **Tests.**
   - I did not run the suite whole (the lead's run).
   - 17 breaks of my own: 16 missed, 1 caught (F4).
   - I re-ran the writer's 84 breaks of 12 scenarios: 84 caught, which reproduces the report's claims for those scenarios.
   - anchors.py: "449 breaks, 71 scenarios; 449 anchors found exactly once; 0 faults". This confirms the 71 and 449.
7. **Unexpected errors.** A slow file missing is named. The same at typical or fast is named by `main` as well, but no case holds it (F4).
8. **Text.** F2, F3/F8, F5, F6, F12, F13 and F14.
9. **What the parcel's process can reach.**
   - The gate's process path is the stdlib first, then site-packages, then the gate, then the tree's top. No entry is writable by uid 1000 except the two tree entries. No `.pth` is writable.
   - `sim`, `spec`, `libref` and `gridpoint` all load from the tree, and no site-packages module shadows them.
   - No import happens after the first process (run 1, `modules.txt`).
   - Stream and process left behind: read only. The profile command's stdout is a pipe, so a grandchild can hold the gate up to 900 s per kit. There is no total time limit (only per call).

Brief points 1-2 (the watch): F1, F2, F5, F6, F7; `ngspice -v` from the profile command is printed as a report and passes `run`. Point 3: F3. Point 4: F4. Point 5: F4 (causes). Point 6: F14. Point 7: above. Point 8: comparisons.py gives 2 NO BREAK (F11) plus the gridpoint comparisons and choices with no break (L23). Point 9: the controls above. Point 10: the counts 71 and 449 confirmed; F12, F13.

## The mend GA9b

1. **Reading the patch against my tree.**
   - The new condition records the first `subprocess.Popen`'s argv and cwd. It asks that some argv word ends `env/inside.py` and that `realpath(cwd)` is neither the tree's top nor under it.
   - A relative cwd is resolved against the WRAP process's cwd, which is the tree's top, so a relative cwd such as `build` is judged inside the tree, which is right. A link into the tree is resolved by `realpath`, and `None` is refused.
   - It lets through:
     - a first process that merely names `env/inside.py` in any argument;
     - the environment check started second, after another first process (the condition would then fail, which is safe);
     - any later process of the gate's given a directory inside the tree.

     The writer names that last one (GA9b report: "A later process given a directory inside the tree would not be caught by this condition"), but the patched README does not state it where the limits are: "What it does not cover" (535-539) is unchanged. That is a finding.
2. **Run** (run 2, on a patched copy). `patch -p1` applied cleanly to all three files; anchors.py gave "449 breaks, 71 scenarios; 449 anchors found exactly once; 0 faults".
   - Baseline True (45 s).
   - The three breaks were all caught: "tree's top at the front", "environment check in the tree's top again" (printed "in /tmp/wa9t3, outside the tree False"), and "late import" (colorsys).
   - My break, the environment check run in `mkdtemp(dir=ROOT/build)`, was caught ("in /tmp/wa9t3/build/gateA_env_…, outside the tree False").
3. **README sentences the patch changes, checked against my tree:**
   - `env/inside.py` line 26 does start `python3 -I -B -X pycache_prefix=/tmp/openphy-pycache-<random> -c "import sys, numpy; …"`, as the patched README says.
   - `gates/parcels.json` registers nine controls including `fail_reads_the_gate_by_a_child`, so README 618 and 650 are true.
   - `gates/run`'s `image_python` uses `-X pycache_prefix=/tmp/openphy-pycache-<random>`, as stated.
4. **Anything else.** The check.py change is a comment only, as the report says. The patch does not touch any of my findings above.

## Table: functions probed, with inputs

| function | inputs tried | result |
|---|---|---|
| `toolworker.Watch` (profile command) | Popen, system, posix_spawn, spawnv, fork, ProcessPool (fork), pty.spawn, Popen with exe ≠ argv0 | seen |
| same | `_posixsubprocess.fork_exec`, mp spawn, mp forkserver, ctypes `system`, thread after stop, atexit, Watch switched off, `os._exit` | unseen |
| same | `cat` by cwd, relative path, env var, symlink | unseen (printed only); absolute path seen |
| same | `;python3`, `&&python3`, `$(python3`, renamed interpreter, name built in sh, `$X` | not classed as Python |
| same | `echo --lang=python`, gate path as a prefix | an honest command failed |
| `toolworker.Watch` (lookup) | popen true; read text; SourceFileLoader; `import gate.libref` | seen |
| same | thread, atexit, hard link, `dir_fd`, symlink `.txt`, kept run | unseen |
| `check.write_profiles` | STANDS_ON file absent | silent; `run` PASS |
| `path_of_the_gate` | ROOT exactly on the path (read) | ROOT not moved last |
| `confirm_pin_place` | 5 breaks | 5 missed |
| `gridpoint.measure` entry check | negative slew, load or delay (breaks) | no case holds either side |
| `check.main` | timing file missing at typical or fast; pass_lines not a dict (breaks) | no case |

## Table: scenarios read, each list of cases beside the code's rule

| scenario | code's rule | members with no case |
|---|---|---|
| pin_place | cell line `\bcell\b`; no cell header in (cl, nl); no pin header in (pl, nl); pin header regex; `^\s*capacitance\s*:` | cell name as a non-word substring; a cell header at cl+1; a pin header at nl-1; `rise_capacitance`; unbalanced quote |
| watch_sees_what_it_must | PYTHON_WORD with left `\s / ' " =` and right end/`\s ' "`; `sys.executable` branch; `GATE_DIR` or realpath; command_of per event | the `=` and quote sides; the executable branch; the realpath spelling; os.spawn argv; exe ≠ argv0; startfile; the real os.system/exec/spawn/posix_spawn shapes (only handed to `_hook`) |
| causes_are_named | absent file at any corner; `pass_lines` a dict | typical and fast; `pass_lines` not a dict |
| settle_cases | slew > 0, load > 0, delay ≠ 0 | negative slew, load or delay (the docstring claims -1; the list has 0, inf, nan) |
| check_2_case_edges | near/far ratios on both axes; other coordinate in range | every edge only on the slew axis; none on the load axis |
| grid_rules_at_their_edges | five ranges | none missing |
| nan_at_the_call_sites / neighbour_nan_at_every_index | 1d, 5; 8 indices | hand typical and fast NaN (none exist) |
| worksheet_adds_up / message_content | 2e-5; 1e-4 | the width of either (missed breaks) |
| nothing_the_parcel_writes_is_imported (mended) | first process is env/inside.py, cwd outside the tree | later processes' cwd |

## What I did not check

- The whole suite, run twice with test names compared.
- The other seven controls, `uncovered.py`, and a full PASSED verdict for any of my stubs; a full run takes 852 s and has check 6.
- A whole-gate verdict for the multiprocessing hole, because my stub failed on my own bug.
- Whether the registry hash covers `__pycache__`.
- I re-ran no breaks of scenarios outside the twelve named above.

My scripts and run outputs are under work\a\wa9, work\a\build\wa9, work\b\wa9 and work\b\build\wa9.
