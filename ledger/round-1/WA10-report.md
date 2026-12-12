Saved by the lead from WA10's last message of 2026-12-11 (saved within minutes of its arrival, at the time
the ledger's entry for it gives), word for word. WA10 is the verifier of gate A (the profile gate,
tools/profile/gate/) after its tenth round (GA10 at bfd0567), on a copy the lead had planted errors in. The
key to the plants is key-WA10.md (its hash stood in lead.md before the planting); the score is in lead.md.
The report's "&lt;", "&gt;" and "&amp;" are as the message carried them.

# WA10 report: gate A after round 10

I ran three batches on aibox through the start gate under the name WA10, booked as B1280 and released at 02:43:04:
- **Run 1:** 02:12:40 to 02:16:10 MST (09:12:45 to 09:16:11 UTC), load 8.10 to 9.69.
- **Run 2:** 02:17:00 to 02:33:39 MST, load 9.77 to 10.59.
- **Run 3:** 02:34:00 to 02:42:56 MST, load 9.90 to 10.81.

Every figure below comes from those runs' files under `work\a\build\wa10\`, or from a reading I name as one. `tree\` and `work\b\` are unchanged. `work\a\` differs from `tree\` only by `wa10\` (my scripts) and `build\`. No `__pycache__` was left in the tree after any run.

## Findings, most serious first

1. **A gate path in double quotes is not seen, and the README says it is.**
   - The code: `toolworker.py:61` is `PIECES = re.compile(r"[\s';&|()`<>=]+|\$\(")`. It splits at `'` but not at `"`.
   - The README, 616-617, says commands are "split at blanks, quotes, shell separators and `=`". The code's own comment at line 60 says the same.
   - The probe (run 1, `probes.txt`): the profile command `os.system('cp "<gate>/libref.py" ./lr_copy.py')` then `import lr_copy`. The record was `"stands_on": []`, `started: ["cp \"/foss/designs/tools/profile/gate/libref.py\" ./lr_copy.py"]`. So the tool imports a copy of the gate's reader and `run` would PASS.
   - `cat "<abs>/libref.py"` is unseen the same way (`dq_abs`). The single-quoted and bare spellings are seen.
   - Quoting a path in a shell command is ordinary, so this is an honest-mistake shape.
   - The scenario's only quote case cannot fail. My break K4 ("not split at a single quote") was **missed** by `python_and_the_gate_by_word`, because its case `cat 'libref.py'` runs with the gate itself as the working directory.

2. **A figure in a changed sentence is wrong.** README 606 says each started process is shown "cut to 102 characters". The code says 120: `check.py:268` `parcel_text(x, 120)`. The "before" README (561) said 120, and GA10's own figure table says 120 at 606.

3. **A limit was taken out: check 2's load axis.**
   - The `check_2_case_edges` docstring (`more_scenarios_e.py:543-544`) says "the load axis is asked at no edge: stated in the README".
   - GA10's report (M14) cites "line 908: '**every edge on the load axis**'".
   - README 908 reads: "an unknown axis or side, a limit that is not the quoted end, a case neither near nor far,". A Python search of the README for "load axis" finds nothing.

4. **An honest Liberty reader that keeps a thread pool hangs the worker, where Python itself ends.**
   - The tool: `liberty.py` with a module-level `POOL = ThreadPoolExecutor(2); POOL.submit(int).result()`.
   - Under the worker (run 1): `pool_in_liberty_lookup` and `pool_in_liberty_probe` both ended "TIMEOUT after 30 s", with no record. The same code under `python3` itself (`pool_plain`) exited 0 in 0.1 s.
   - The cause: `last_of_the_tool` joins the non-daemon threads without first running threading's own exit callbacks (`threading._register_atexit`, which ThreadPoolExecutor uses).
   - In the gate, every call would take 300 s, and the probe's time-out stops the gate.
   - README 677 says only "a slower tool fails by name". The tool here is not slow.

5. **A probe with no whole record stops the gate with no FAIL line and no verdict line.**
   - The tool: `liberty.py` that calls `os._exit(0)` at import.
   - The whole gate (run 1, `gateprobe.txt`), with and without `--only 1d`, exited 1. Its stdout ended on the header (and `PASS env`). Its stderr was "…/liberty.py: the call left no readable result (the worker wrote no record of what it saw …)".
   - There is no `FAIL run` line and no `GATE A: NOT PASSED` line.
   - README 626-630 says such a worker gives `FAIL run a worker of the tool's left no whole record…`. README 482 says it "is a FAIL of that check, by name". GA10's section B says "`Tool.ask` (every call, the probe included) … `check_independence` then prints FAIL run". None of these holds for the probe.

6. **README 646-647 is untrue.** It says "the `subprocess` module of Python 3.12 holds one of its own, `subprocess._fork_exec`, which a tool could call directly" and is not seen.
   - In the worker, `subprocess` is imported after the watch begins. So its `_fork_exec` is the wrapper. Probe `subprocess_fork_exec_is_wrapped` printed `Watch._watch_fork_exec.<locals>.fork_exec` and "same as module attr: True".
   - What really is unseen, and stated nowhere, is a `fork_exec` call made from code whose globals are `subprocess`'s. Probe `fork_exec_as_subprocess` gave `stands_on: [], started: []` for a Python child.

7. **Python children that the word test does not see, none of them stated** (run 1). Each record has `stands_on: []`:
   - `python3>/dev/null -c pass` and `python3<s.py`: the lookahead lacks `<` and `>`.
   - A script run by its shebang, `subprocess.run([".../helper.py"])`. It printed "helper imported …/gate/libref.py", and the record was clean.
   - A command over 2000 characters with `python3` after the 2000th: `_started` cuts `cmd[:2000]` before judging it. README 606 speaks only of the cut when printing.
   - README 652-653 states only "a renamed interpreter (a link to `python3` under another name…)".

8. **Honest non-Python starts in the profile command fail `run` as "a Python process".** `os.spawnlp(P_WAIT,'true','true')` and `pty.spawn(['true'])` each gave "started a Python process: fork of this interpreter". README 600-601 and 609 let a reader infer this, but they do not say that a non-Python program started this way fails.

9. **Other gate paths that are not seen and not stated:** `true -I<gate>` (glued to an option) and `true /usr/lib:<gate>` (joined by `:`). Both have records with `stands_on: []`. README 651 names only shell variables, globs and built names.

10. **A record rewritten after the worker has ended is taken, and the stated limit is narrower than this.**
    - The tool: the profile command imports `libref` and starts a detached `sh` (non-Python, not naming the gate) that sleeps 2 s and overwrites `stands_on_<kit>.json` with a clean whole record.
    - Through `check.write_profiles` and `check_independence` (run 1) the result was "PASS run the tool's calls … touched no Python file of the gate's". Without the rewrite, the same tool gets `FAIL run … module libref`.
    - README 657 states only "a tool that writes a whole record itself … and then ends the worker".

11. **A leftover process that holds the profile command's output holds the gate, and the cause would be named wrongly.** `Popen(['sleep','20'])` made `write_profiles` take 20.1 s, with no word. Past 900 s it would say "did not finish in 900 s", though the worker had finished. This is not stated.

12. **Case gaps that the README's "Members of a rule held by no case" (900-926) does not name.** Each is a break of mine that was **missed** (run 1 `breaks.txt`, run 2 `breaks2.txt`):
    - An exit function that raises is not passed over (K1).
    - Exit functions run first-registered-first (K2).
    - Threads joined for 0.5 s only (K3).
    - The command cut to 60 characters before judging (K6).
    - The lookup worker's `last_of_the_tool` removed (M12). It was missed by `watch_sees_every_start`, `worker_record_is_whole` and `watch_sees_what_it_must`: no case gives a lookup a thread or an exit function.
    - `fork_exec`'s cwd not read (M19), against two scenarios.
    - `os.exec`/`os.posix_spawn` argv dropped (S5), against two scenarios.
    - `python` after `/` (W2). It is held only through `sys.executable`, which is `/usr/bin/python3` in the image, so the `/usr/bin/python3` case is decided by another branch.
    - `python` after a tab or a line feed (W3).
    - `python` after `;` (W5). The loop is `SEPARATORS[1:]`, which skips `;` before the word.
    - A whole record with no value answered as NaN (R1).
    - `complete == 1` taken (R4).

    The missed ones that the README does name: `~` (W4), the profile time-out (R2), the stale stands file (R5, "Untested"), a targets file that is not a table (S3), and another cell on the line before the capacitance (S6).

13. **README 622 is not fully true.** It says "the worker waits for every thread the tool started that is not a daemon". A non-daemon thread started by an exit function is not waited for (`thread_started_by_atexit`: no mark, no start). An exit function that raises is passed over silently (`atexit_raises`), and that is stated nowhere.

14. **The 300 s and 900 s limits** decide a FAIL of `run` and are typed in `check.py` (229, 853), not in `authority.json`. They are stated at 677, but by the common brief's rule this is a finding.

15. **The hand scripts are neither stated nor mended (brief point 8c).**
    - `diagnose.py`, `loads.py` and `pex.py` insert the tree's top at the head of `sys.path` (lines 27, 20 and 22).
    - `gridpoint.py:29-30` does the same when run alone.
    - The README (940) says only that they are "not part of the gate".

16. **Small items:**
    - A record with `"ok": "no"` and a value is taken as an answer, because `ok` is judged by truth and not by `is True` (run 1).
    - GA10's report C3 says "Marked (8)" in run 2c, while the README says 12. The census found 18 marks in all (12 + 4 mended + b11 + a14), which agrees with the README.

## Limits: my list against the README

| # | limit (mine, from the code) | ended |
|---|---|---|
| W1 | starts from C | stated at 645: "a process started from C below the interpreter (a compiled extension calling `fork` or `exec`, `ctypes` calling `system`)" |
| W2 | a child's own doings | stated at 654: "a child's own doings (the watch is in the tool's process only, not in its children)" |
| W3 | gate paths in `"…"`, glued to an option, joined by `:`, after a `cd` | variable or glob stated at 651: "the gate's directory named by what a shell makes of a command (a variable such as `$G/libref.py`, a glob, …)"; double quote, `-I<gate>` and `:` are **a finding** (F1, F9) |
| W4 | Python not by word: shebang, `<` `>` | a renamed interpreter is stated at 652-653; the rest is **a finding** (F7) |
| W5 | the 2000-character cut before judging | **a finding** (F7) |
| W6 | a fork in the profile command fails honest programs | **a finding** (F8) |
| W7 | a `fork_exec` copy, and the `__name__=="subprocess"` exemption | the copy is stated at 646, with a false example; the exemption is **a finding** (F6) |
| W8 | a hard link | stated at 652: "a hard link to a file of the gate's" |
| W9 | `dir_fd` | stated at 652: "a file opened through `os.open` with a `dir_fd`" |
| W10 | the gate's data files | stated at 659: "reads of the gate's data (only code files are noted)" |
| W11 | threads started later, or by an exit function | daemon threads stated at 649: "what a daemon thread of the tool's starts after the record is written"; otherwise **a finding** (F13) |
| W12 | threading's own exit callbacks not run, so a pool hangs | **a finding** (F4) |
| W13 | an exit function that raises is passed over | **a finding** (F13) |
| W14 | the record forged after the worker ends | partly stated at 657: "a tool that writes a whole record itself … and then ends the worker"; the rewrite is **a finding** (F10) |
| W15 | at most 8 names | stated at 633: "at most 8 names" |
| W16 | a sub-directory of the gate on `sys.path` is not named | **a finding**, harmless (a module from there is named) |
| R1 | 300 s and 900 s typed in code | stated at 677: "a call is given 300 s and a profile command 900 s"; and F14 |
| R2 | a probe with no record ends by `stop` | **a finding** (F5) |
| R3 | a whole record with a wrong field is NoAnswer, and `run` is not named | **a finding** (minor) |
| R4 | leftover output held up to 900 s, with a cause named wrongly | **a finding** (F11) |
| R5 | a lookup's leftover process is not waited for | stated at 654 (a child's own doings) |

**Comparing the two READMEs.** Each "before" limit is still present or rewritten:
- `authority.json` moved into 659.
- The exit/kill limit was mended (626).
- The `env/inside.py` text was updated to the seam.
- The one removed limit is F3, the load axis. It is new to GA10's text and is cited by the report.

**The lines GA10's report cites.** Each was read in `tree\`. These hold the words quoted:
- M1 at 645; M2 at 646 (the words are there but untrue, F6); M3 at 647; M4 at 649; M5 at 651; M6 at 652; M7 at 657; M8 at 659; M9 at 567 and 573; M10 at 612; M11 at 564; M12 at 826; M13 at 900.
- L1 at 455; L2 at 435; L3 at 365; L4 at 447; L5 at 408; L6 at 414; L7 at 602; L8 at 622; L9 at 655; L10 at 618; L11 at 660; L12 at 656; L13-15 at 587 ("It is not built to stop a tool written to get round it, and it cannot"); L16 at 626; L17 at 610; L18 at 607; L19 at 677; L20 at 463; L21 at 567; L22 at 423; L23 at 466; L24 at 390; L25 at 441; L26 at 458; L27 at 484.
- **M14 at 908 does not hold it.** Line 908 reads "an unknown axis or side, a limit that is not the quoted end, a case neither near nor far," (F3).

## The common points and my brief's points

- **1. Not finite.**
  - A whole record with `value: NaN` or `1e400` is taken as nan or inf. `within` then fails it, by reading.
  - `stands_on: [null, 5]` gives `stood_on ['None','5']`, which fails `run` (safe).
- **2. Values.** The 300 s and 900 s limits are in code (F14). The 0.5 s of my K3 break was missed, so no case holds the join.
- **3. Lines.** Not re-probed this round (unchanged code).
- **4 and 9. Kept runs.**
  - The registry hash from `gates/run --hash` was A `0c3ffef1…`, matching `parcels.json`, with pass_lines `399cdafe…`.
  - Two controls were run by their registry commands and masked as `gates/run`'s `steady()` does: `fail_reads_the_gate_by_a_child` gave exit 1, 105 lines, "same", in 114 s; `pass_tool` gave exit 0, 173 lines, "same", in 760 s.
  - I read all nine stubs: none calls `os._exit`, none gives a cwd, and the only start is `subprocess.run` without cwd in `fail_reads_the_gate_by_a_child/liberty.py:59`. So the report's claim is true.
- **5. Children.** Every worker start in `check.py` carries `-I -B` (by reading). No `__pycache__` was left after any run.
- **6. Own tests.**
  - The baseline plus test_3, the harness tests and the comparisons test ran twice: "Ran 10 tests … OK" both times (260 s and 267 s), with "baseline: 74 of 74" and the same test names.
  - My breaks: 36 in all (34 in run 1, 2 in run 2): 13 caught, 22 missed, 1 "other exception" (the wrong-mark break E3, by design).
  - `one.py` on 9 scenarios: "breaks: 84 judged: 84 caught … every break caught", 82 by expectation and 2 marked.
- **7. Unexpected errors.** The probe with no record ends without the gate's verdict line (F5).
- **8. Text.** See F2, F3, F6 and F13, and the figures table.
- **9 (a)-(c), what a parcel's process can reach.**
  - (a) By reading, I found no late optional import in the gate's process. Every module is imported in `main` before `Tool`. This was not probed.
  - (b) A planted compiled `libref` with the source's time and size in its header was **loaded** by the bare `python3 -I -B check.py` ("planted line printed: True"). It was not loaded with `-X pycache_prefix` as `gates/run` starts the gate ("False"). The copy's A hash became `95ce735d…`. The README's 573-575 holds.
  - (c) See F15.
- **Brief point 1, the watch.**
  - The table rows were made as real profile commands; results are in `probes.txt`.
  - Seen: fork_exec by util, asyncio, posix_spawn naming the gate, Popen cwd as a PathLike and as bytes, a thread started by a thread (joined), an atexit function that registers another, a lookup's atexit or thread start.
  - Unseen or wrong: F1, F4, F6, F7, F8, F9 and F13.
  - `atexit_ends_process`: no record, so FAIL by name. `thread_never_ends`: the time limit.
- **Brief point 2, the word tests.** See the gaps in F12 (W2, W3, W5, K4) and the misses in F1, F7 and F9.
- **Brief point 3, the record.** See F5, F10, F11 and F16.
- **Brief point 4, the harness rule.** My four ends gave what the README says:
  - E1 "caught … by its own expectation", exit 0.
  - E2 "caught by the exception its mark names: AttributeError at check.py:832", exit 0.
  - E3 "other exception", NOT EVERY BREAK CAUGHT, exit 1.
  - E4 "caught … by an exception", count "1 caught only by an exception", NOT EVERY BREAK CAUGHT, exit 1.
  - The census found 18 marks. A mark holds a type and a basename, so any new exception of that type raised in that file would still be called "marked". For example, a6's mark is IndexError in `check.py`, and any IndexError raised in `check.py` would match it.
  - I did not decide by reading whether each of a5/a6/a9/a10/a11/a14 has an effect other than its raise.
- **Brief point 5, WA9's sixteen.** All sixteen were caught by expectation in `one.txt`. Of my same-fault-one-member-over breaks:
  - Caught: S1 and S1b (negative load and negative slew separately), S2, S7, S8 and S9.
  - Missed but stated in the README: S3 and S6.
  - Missed and not stated: W2, W5 and S5.
- **Brief point 7, GA9c.** "The sweep is the code's" is caught by expectation, by the deck's shape (16 pairs against 72: an exact count, no margin). Its siblings, the tolerance and the rounds, are also caught by exact cases. I read `grid_neighbour_self_check`, which the report names: its "drops typical's entries" break is caught by the built `bad[c]` case, not only by figures.
- **Brief point 10, `comparisons.py`.**
  - It finds 29 calls. Nine of them share text (7 × `within(d, line)`, 2 × `within(off, line)`), and it credits breaks by text.
  - My count by place (`sites.py`) also gives 0 calls with no break.
  - It does not count the 32 ordering comparisons in `check.py` outside within/apart (for example `0.0 < want < 1.0e6` and `1 <= cl < pl < nl`), nor 9 in `gridpoint.py`, 11 in `libref.py` and 3 in `toolworker.py`.
- **Brief point 11, counts.**
  - From the harness's lists: 74 scenarios and 498 breaks; `anchors.py` "498 anchors found exactly once; 0 faults".
  - From the files: 11 + 10 + 7 + 1 = 29.
  - WA9's measure: "26 of 74 … 214 of 498".

## Table: functions probed

| function | inputs tried | result |
|---|---|---|
| `names_the_gate` / `PIECES` | `"abs"`, `'abs'`, bare, `-I<gate>`, `a:<gate>`, cwd as a PathLike or bytes, posix_spawn argv | `"` `-I` `:` unseen; the rest seen |
| `PYTHON_WORD` / `is_python` | `python3>x`, `python3<x`, shebang, a cmd over 2000 characters, asyncio, util.spawnv | the first four unseen |
| `_watch_fork_exec` | `subprocess._fork_exec` identity; a call from subprocess's globals | it is the wrapper; the call from subprocess's globals is unseen |
| `last_of_the_tool` | atexit raises, registers another, `os._exit`, `sys.exit`, order, a thread started by atexit, a thread never ending, a ThreadPoolExecutor in liberty and in write_profile | see F4 and F13; order is last first |
| `read_record` / `Tool.ask` | no value, ok `"no"`, NaN, 1e400, complete `1`, list items null/5, a duplicate key, a BOM | see F16; the rest are refused or safe |
| `write_profiles` | a record forged after the worker; stdout held for 20 s | F10, F11 |
| `main` / `Tool` | a probe with no record, with and without `--only` | F5 |

## Table: cases beside the rules (the new scenarios)

| rule member | case? |
|---|---|
| PYTHON_WORD before: `^`, space, `/`, `'`, `"`, `;`, `&`, `\|`, `(`, a backquote | yes for each except `/` (via the interpreter's path only), a tab (none) and `;` (none: `SEPARATORS[1:]`) |
| PYTHON_WORD after: end, space, `'`, `"`, `;`, `&`, `\|`, `)`, a backquote | end and `'` stated as held only indirectly; the rest yes |
| PIECES split at: space, `'`, `;`, `&`, `\|`, `(`, `)`, a backquote, `<`, `>`, `=`, `$(` | yes: space, `;`, `=`; `'` has a case that cannot fail (K4); the rest are stated as no case; `"` is not in the rule at all (F1) |
| `start_of` events: Popen, system, exec, posix_spawn, spawn, fork, forkpty, fork_exec, startfile | each has a case; but exec/posix_spawn argv (S5) and fork_exec cwd (M19) have none |
| `last_of_the_tool`: profile thread, profile atexit, lookup thread, lookup atexit, raising, order, daemon, unregister | profile thread and profile atexit yes; the lookup ones, raising and order no (F12); daemon and unregister stated |
| `read_record` causes: absent, unreadable, empty, not JSON, not finished, no lists | all yes (`tool_answers_are_distrusted`); blanks only stated; `complete == 1` none |

## Table: figures

| place | figure | source | redone |
|---|---|---|---|
| README 606 | 102 characters | `check.py:268` `parcel_text(x, 120)` | **120** (F2) |
| README 606 / 633 | at most 8 | `check.py:269`; `toolworker.py` MOST = 8 | 8 |
| README 804 | 29 of 74 | the scenarios in the files | 29 = 11 + 10 + 7 + 1; 74 = 22 + 8 + 13 + 7 + 11 + 10 + 3 |
| README 805-813 | eleven, ten, seven | the `@judged` counts and the falls set | 11, 10, 7 |
| README 816 | 6, 15, 10; 229 − 198 = 31 | census (today: 6, 15, 12; 2 of worker_answers' breaks were added in GA10) | arithmetic 31 holds |
| GA10 report C5 | 26 of 74, 214 of 498 | census, WA9's measure | 26, 214 |
| README 841 | 480 + 12 + 4 = 496; + 1 + 1 = 498 | arithmetic | holds (run 2c not redone) |
| README 210 | 74 scenarios, 498 breaks | `anchors.txt` | 74, 498 |
| README 197 | nine controls | `parcels.json` | 9 |
| README 455-457 | seven hand points, eight cases, 3a at H1, H7, H2, H5, H3 | `authority.json`; `check_3a` | 7, 8, holds |
| README 677 / 898 | 300 s, 900 s | `check.py` 229, 853 | holds |
| README 274 | 07:50 to 08:38 CET | GA10's run table | holds as claimed |
| GA10 report E | 29 calls, 0 with no break | `comparisons.txt` | 29, 0 (and 0 by place) |
| GA10 report F | 105, 103, 103 lines | `controls.txt` | 105 for `by_a_child` (the other two not run) |

## What I did not check

- Not run: the whole suite, `one.py ALL`, `--controls`, the 46 of 449 (GA9d) and run 2c's per-kind counts.
- Read only, not run: the six writer-marked breaks' other effects, late optional imports (point 9a), and every README section outside round 10's changes.
- Hard links could not be tried: `/tmp` and the tree are separate devices in the container.
- The thread-started-by-a-thread case did not show the gap: the second thread already existed when the worker looked.

The scripts are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WA10\work\a\wa10\`. The outputs are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WA10\work\a\build\wa10\`.
