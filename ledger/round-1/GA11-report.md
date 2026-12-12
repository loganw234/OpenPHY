Saved by the lead from GA11's last message of 2026-12-11 (its final notice; saved at the time the ledger's
entry for it gives), word for word. GA11 is the writer of gate A's eleventh round (tools/profile/gate/,
branch gate-A5, final commit c01920b, standing on the seam at 97a6c3e). A claim, not evidence: nothing in
it has been run or read against the tree by the lead yet. Its last section, "For the lead only", answers
the lead's question about the four planted places of the verifier before it and is cut from any copy a
verifier is given; so is the gate hash it gives. The report's "&lt;", "&gt;" and "&amp;" are as the message
carried them.

# GA11 report: gate A, eleventh round

Everything is committed on branch gate-A5. The tree is clean and nothing is pushed. **The final commit is c01920b.** Its gate hash is `A c7e76505e38159f087f78ce769562b6feb479f1305450efbc88305eff3c3249d` (pass_lines `399cdafe12aef4089ffedfdedfe40dddf60e976f8574cf44b9ce69b8d3db9fe6`, unchanged).

On c01920b all 80 scenarios hold on the gate as it is, twice. Every break run was caught. One fault turned up late in the toolworker's fork handling. It was mended at 05:09 and the scenarios it touches were rerun twice; the 11 scenarios it does not touch were last run with their breaks on 087f93a.

## Commits

- **71960dc**: the seam merged. The seam commit is 97a6c3e1e0b3c46b20b488fc68b2e5d3b8aed236.
- **3ab3fb5**: the first part (sections A to D).
- **2169730**: mends after run A.
- **087f93a**: README, what is kept of a started command and what is printed.
- **eda9664**: README, the load-axis edges of check 2's cases.
- **c01920b**: the fork-and-exec code objects are taken at the worker's start (late fault, below).

All 14 changed files are under `tools/profile/gate/`. `gates/parcels.json`, `sim/`, `env/`, `spec/` and `PLAN.md` are untouched.

## Limits: what gate A cannot show, written from the code

The list was written from the code first. `scratchpad/ga11/limits.py` then found each item's words in the final README.
- 29 items; all 29 are stated in the README and none is missing.
- WA10's list and its findings 7, 9, 10 and 11 are all among the 29 below.
- Each line gives the limit, then the README line and its words.

| # | Limit (from the code) | Stated at |
|---|---|---|
| L1 | A process started from C below the interpreter raises no audit event. | 724: "a process started from C below the interpreter" |
| L2 | A child's own doings are not watched. | 741: "a child's own doings (the watch is in the tool's process only, not in its children)" |
| L3 | A gate path that a shell builds (a variable, a glob) is not seen. | 734: "the gate's directory named by what a shell makes of a command" |
| L4 | A gate path glued to anything but a single `-` and one letter, or joined by `,`, is not seen (finding 9). | 737: "a relative gate path glued to anything but a single `-`" |
| L5 | A hard link to a gate file is not seen. | 735: "a hard link to a file of the gate's" |
| L6 | A file opened with `os.open` and a `dir_fd` is not seen. | 735: "a file opened through `os.open` with a `dir_fd`" |
| L7 | A renamed interpreter, also in a `#!` line, is not seen. | 735: "a renamed interpreter (a link to `python3` under another name" |
| L8 | A `#!` script that is not the program or the first piece after `-c` is not read; nor one found on a PATH the worker lacks (finding 7). | 738: "a script run by its `#!` line that is not" |
| L9 | A fork other than `os.spawn*` or `pty.spawn` fails `run` whatever it runs. | 644: "whatever program the fork then runs, `true` included" |
| L10 | The real `fork_exec` reached through the wrapper, a replaced `_execute_child`, a replaced wrapper or hook: not seen. | 727: "the real function reached through the wrapper" |
| L11 | What a daemon thread, or a thread an exit function started, starts after the record is written is not seen. | 732: "what a daemon thread of the tool's, or a thread an exit function started, starts after the record is written" |
| L12 | After a threading callback raises, the threads are not waited for. | 700: "a threading callback that raises: printed on standard error, and the rest of `_shutdown` is not done" |
| L13 | A whole record the tool writes itself is taken. | 746: "a tool that writes a whole record itself" |
| L14 | A record rewritten between the worker's end and the gate's read is taken (finding 10). | 748: "a record that a process the tool left behind rewrites between the worker's end and the" |
| L15 | Reads of the gate's data files are not noted. | 752: "reads of the gate's data (only code files are noted)" |
| L16 | `__pycache__` is not hashed. | 756: "a compiled file the tool or its child writes into the gate's directory (`__pycache__`)" |
| L17 | At most 8 names and 8 starts are kept. | 712: "at most 8 names" (and 634: "at most 8 starts") |
| L18 | A tool that runs the reader's text, or carries a copy, is not seen. | 743: "a tool that reads the reader's text and runs it, or carries a copy of it" |
| L19 | A failed flush is passed over (Python would exit 120). | 707: "a flush that fails is passed over and the exit code is the command's" |
| L20 | Objects freed at the end do not run. | 673: "an object freed at exit does not run" |
| L21 | A directory under the gate's own put on `sys.path` is not named. | 744: "a directory under the gate's directory put on `sys.path`" |
| L22 | A call has 300 s and a profile command 900 s. | 770: "a call is given 300 s and a profile command 900 s" |
| L23 | A signal's own action, or a fault of stdout or of the interpreter, leaves no verdict. | 521: "a signal whose own action ends the process" |
| L24 | A stop before the header leaves no verdict. | 518: "A stop before the header (an unknown check" |
| L25 | What a leftover writes into the output file before it is read is read with the command's own (finding 11). | 689: "what a leftover writes into it before that is read with the command's own" |
| L26 | A lookup's leftover process is not waited for. | 741 (a child's own doings) |
| L27 | A record whose value is no number is no answer, but is not named as unwatched. | 683: "but is not kept as unwatched: `run` does not name it" |
| L28 | The hand scripts read the tree as it stands. | 1056: "so run them only in a tree no parcel's process has written" |
| L29 | That `LIMITS` is read from the file and not written again is held by no case. | 999: "…is held by no case" |

## A. The worker's end, forks, and stops

### A.1 Python's end order (findings 4 and 13)

`last_of_the_tool` (toolworker.py 349 onward) now ends the tool's code in Python's order:
1. It sets `_SHUTTING_DOWN`.
2. It runs the threading exit callbacks the tool registered, last first. If one raises, it prints "Exception ignored in threading._shutdown …" and stops joining.
3. It joins non-daemon threads until none is left.
4. It runs the atexit functions last first. One unregistered by an earlier one is skipped. One that raises is printed and the rest go on.

**Table 1, Python's end beside the worker's.** This is README lines 696 to 708. Python's side was measured on the image's Python 3.12.3 (run 1).

| Python 3.12 | The worker |
|---|---|
| `_shutdown` sets `_SHUTTING_DOWN`; a later `_register_atexit` raises RuntimeError | The same; it is restored after |
| Threading callbacks run last first (a pool's workers stop; the program ends in 0.04 s) | The same |
| A raising threading callback is printed and the rest of `_shutdown` is skipped; threads are cut off | The same; threads are cut off by `os._exit` |
| Non-daemon threads are joined until none is left | The same |
| atexit functions run last first; one unregistered is not run; one registered during atexit is not run | The same |
| A raising atexit function (SystemExit included) is printed and the next runs; the exit code is unchanged | The same |
| A thread started in atexit is not waited for | The same; a start before the record is seen |
| A fork or subprocess in atexit is done | Done and judged |
| Daemon threads are stopped | Cut off by `os._exit` |
| A failed flush gives exit code 120 | Passed over (stated) |
| `__del__` runs | Does not run (stated) |

The scenarios are in `worker_ends_as_python_does` (more_scenarios_g.py:106):
- **Order:** the log reads "crTA".
- **Exit functions:** the log reads "YCBA", with two "Exception ignored" lines and the Python child named.
- **A thread's thread** starts a Python child, which is seen.
- **A raising threading callback:** the log reads "A".
- **A thread started in atexit** never writes "L".
- **A lookup** with a thread and an atexit function: both starts are named.
- **A module-level pool** in a profile command, a lookup and the probe: each ends in under 50 s.

It has 10 breaks (g:182–198), all caught.

### A.2 Forks (finding 8)

The program a fork will run is now read from the frame of the standard library function that made it: `os._spawnvef`'s `file` and `args`, or `pty.spawn`'s `argv`. Other forks keep the refusal, worded truthfully: "…not through os.spawn* or pty.spawn, which fails whatever the fork then runs".
- Code: `fork_runs` at toolworker 159; `FORK_CODE` at 71–73, which was a late fix (see "Where the brief did not fit").
- Scenario `forks_are_judged_by_their_program` (g:202) has five cases:
  - `spawnlp true`;
  - `pty true`;
  - `spawnlp cat <gate>/README.md`, which is named;
  - `spawnv` of this interpreter, which is a Python process;
  - `replaced`: a tool function in `os._spawnvef`'s place forks and is named as a fork.
- It has 4 breaks, all caught.

### A.3 A stop after the header (finding 5)

- **The code.** `guarded` (check.py 1438) checks `STATE["header"]`:
  - A `SystemExit`, `KeyboardInterrupt` or `GeneratorExit` after the header gives "FAIL run the gate stopped…", then each started tool's run lines, then `GATE A: NOT PASSED`.
  - Before the header, a `SystemExit` is raised again, as before.
- **The scenario.** `a_stop_ends_on_the_verdict` (g:233) covers:
  - the probe ending by `os._exit`, a SIGKILL or a cut record, with `--only 1d`;
  - `os._exit` again without `--only`;
  - a `liberty.py` with none of the names;
  - a lookup ending by exit, kill or cut;
  - a KeyboardInterrupt after the header.
- It has 5 breaks, all caught.

**Table 2, every place the gate's process can end** (made by `scratchpad/ga11/exits.py`):

| Place | Function | What |
|---|---|---|
| check.py:102 | `stop` | `raise SystemExit` |
| check.py:118 | `close_to_others` | `stop()` |
| check.py:224 | `Tool.__init__` | `stop()`: no liberty.py (after the header, so the verdict is given) |
| check.py:238 | `Tool.__init__` | `stop()`: the probe refused (after the header, verdict given) |
| check.py:1314 | `main` | `stop()`: unknown check, before the header |
| check.py:1468 | module | `sys.exit(guarded(...))` |

- `libref`, `gridpoint`, `sim/chain`, `sim/kits`, `sim/spice` and `spec/profile` have no exit places.
- argparse and the `LIMITS` read at import also end the gate before the header (stated, README 518).
- A signal's own action is stated at README 521.

## B. The word, the pieces, the record and the output

- **B.1 (finding 7).**
  - `PYTHON_WORD` (toolworker 65) now ends at `<` or `>`.
  - The whole command is judged; the `cmd[:2000]` cut is gone.
  - The `#!` line is mended: the first 256 bytes are read for the program, and for the first piece after a shell's `-c`. A bare name is looked up on PATH, a relative one against the cwd. This is `first_lines` at 235.
  - The word's whole rule is in the README at 621–634.
- **B.2 (finding 9).**
  - A piece is now also read without its first two characters when it starts with a single `-`, and from its first `/` after the start (so `-Igate` and `see/abs/gate/...` are seen).
  - `:` and `=` were added to the split.
  - What a gate path glued another way, or joined by `,`, would still escape is stated in L4.
  - The honest commands that now fail are stated at README 652: any command whose piece, after these cuts, falls under the gate's directory (for example `-I<gate>` or `PYTHONPATH=...:<gate>`).
- **B.3 (finding 10).** The record is read as soon as `subprocess.run` returns at the worker's exit. A record rewritten two seconds after that is not taken. What is left is the window between the worker's end and the read, stated in L14.
- **B.4 (finding 11).** The output now goes to `output_<kit>.txt`, not a pipe (check.py 882), so a leftover `sleep 20` no longer holds the gate.
  - Scenario `output_and_record_are_the_workers` (g:443): the profile command returns in under 15 s, and the rewritten record stands only on "opened libref.py".
  - It has 1 break, caught.
- **B.5 (finding 6).** `by_popen` (toolworker 127) recognises Popen's own call by its code object. A `fork_exec` call from code whose globals are named `subprocess` is now seen, with a case and a break. README 724–729 is now true.

## C. Rows of cases beside the code's own lists

`the_word_and_the_pieces` (g:321). Each member of the code's class has its own case and its own break, generated per member by the loops at g:401–419. The members, written out:

- **The word's left side.** Code: `^|[\s/'";&|(`]`. Cases (BEFORE, g:309):
  - `^` → `python3 -c pass`
  - blank → `true python3 -c pass`
  - tab → `true\tpython3 …`
  - line feed → `true\npython3 …` (W3)
  - `/` → `/opt/x/bin/python3 …` (W2)
  - `'` → `sh -c 'python3 -c pass'`
  - `"` → `sh -c "python3 -c pass"`
  - `;` → `true;python3 …`
  - `&` → `true&python3 …`
  - `|` → `true|python3 …`
  - `(` → `(python3 …`
  - `` ` `` → `` x `python3 … ``
  - Breaks: one for each of the 9 one-character members (^ / ' " ; & | ( `), plus "tab or line feed" (W3) and "blank": 11.
- **The word's right side.** Code: `$|[\s'";&|)`<>]`. Cases (AFTER, g:313):
  - `$` → `true; python3`
  - blank → `python3 -c pass`
  - tab → `python3\t-c pass`
  - `'` → `sh -c 'python3'`
  - `"` → `sh -c "python3"`
  - `;` → `python3;true`
  - `&` → `python3&true`
  - `|` → `python3|true`
  - `)` → `(python3)`
  - `` ` `` → `` x `python3` ``
  - `<` → `python3<s.py`
  - `>` → `python3>/dev/null -c pass`
  - Breaks: end, the 9 one-character members, tab and blank: 12.
- **The split.** Code: `[\s'";&|()`<>=:]`. Cases (SPLITS, g:316): blank, tab, `'`, `"`, `;`, `&`, `|`, `(`, `)`, `` ` ``, `<`, `>`, `=`, `:`, each as `x<member>gate/libref.py` read from the gate's parent. The negative form `x<member>gatekeeper/x` is not taken.
  - Breaks: 12 one-character members, tab and blank: 14.
  - `$(` has no case of its own; `(` splits it (stated at README 660).
- **K6.** A command of 2100 characters ending in `; python3 -c pass` is seen. Breaks: cut to 2000, cut to 60.
- **M19.** `fork_exec`'s cwd: `cat libref.py` given the gate as cwd is named. Break: the cwd dropped.
- **S5.** `os.exec` and `os.posix_spawn` argv `sh -c python3` is seen. Break: the argv dropped.
- **`#!` cases.** Positive: by path; by `os.system` with an argument; `sh -c`; a relative path against the given cwd; a bare name on PATH. Negative: a `#!/bin/sh` script, and a file with no `#!` line.
- **Glued cases.** `-Igate` (from the parent), `see<abs gate>/libref.py`, `a:gate/libref.py`.

The other rows:
- **K1 and K2.** Exits case, log "YCBA" (`worker_ends_as_python_does`). Breaks: a raise ends the rest; first-registered first.
- **K3.** The thread's-thread case. Break: threads looked at once only.
- **M12.** The lookup thread and atexit case. Break: `last_of_the_tool` not run for a lookup.
- **K4.** The quote cases from the parent, `cat 'gate/libref.py'` and `cat "gate/libref.py"`, plus `cat 'gatekeeper/x'` as a negative (more_scenarios_f).
- **W5.** `for sep in SEPARATORS` (f:266) walks all 8 of `[";", "&&", "||", "|", "&", "(", "$(", "`"]`, plus `;` in BEFORE.
- **R1, R4 and finding 16** (more_scenarios_b, `tool_answers_are_distrusted`):
  - `{"ok": true}` with no value → no answer;
  - `"ok": "no"` with a value → not taken, and `lookup` raises;
  - `complete: 1` → "not one it finished".
  - These cases now come after the two cases the "a result that cannot be read" mark names.

## D. Smaller fixes

- **D.14.** `authority.json` now holds `time_limits` with `call_s` 300 and `profile_command_s` 900, standing assumed. `check.time_limits` takes each as a number from 1 to 3600, and `LIMITS` is read at import (check.py 127). It is in the README table at 382–384 and 768–770. Scenario `time_limits_from_authority` has 3 breaks.
- **D.15.** `diagnose.py`, `loads.py`, `pex.py` and `gridpoint.py` now put the tree's directory last on `sys.path` (`sys.path.append`). README 1051–1056.
- **D.16.** check.py:264 now reads `if got["ok"] is True`.

## E. Runs, figures and hash

Times on the left are from `date` on the desktop (-0700). Times from the image's clock are UTC. All runs used the start gate and a fixed copy made by `git archive`. Each booking was released at the end of its run.

| Run | Commit | Window | Last lines |
|---|---|---|---|
| **A** (B1306) | 3ab3fb5 | started about 03:21; read 03:52:11; released 03:53:06 | Anchors 567 / 80 / 0 faults. Harness "Ran 7 tests in 0.499s OK". The 18 changed scenarios: "baseline: 18 of 18", "breaks: 187 judged: 185 caught, 1 missed, … 1 other exception than the marked". Both were mended in 2169730 (see "Where the brief did not fit"). |
| **B** (B1315) | 2169730 | 10:54:28 to 11:35:37 UTC | Anchors "568 … 0 faults". Harness "Ran 7 tests in 0.750s OK". The 18 changed scenarios: "baseline: 18 of 18 …", "breaks: 188 judged: 188 caught, 0 missed … every break caught" (4 by their mark, 184 by expectation). Base "80 of 80 … (0 skipped)" twice: "Ran 2 tests in 234.914s OK", "Ran 2 tests in 235.729s OK". Hash A 8e383d56…. Kept runs: "same" four times (105 and 103 lines). |
| **C** (B1325) | 087f93a | 11:36:31 to 12:06:41 UTC | Anchors 568 / 0 faults. Harness "Ran 7 tests in 0.483s OK". The 18 changed scenarios a second time: "breaks: 188 judged: 188 caught … every break caught". Hash A dd2dad26…. |
| **D** (no booking, 10 s) | eda9664 | 12:07:30 to 12:07:40 UTC | Anchors 568 / 0 faults. Hash A 9fc8682f…. |
| **E** (B1337) | c01920b | 12:09:29 to 12:32:46 UTC; released 05:32:53 | Anchors "569 breaks, 80 scenarios; 569 anchors found exactly once; 0 faults". Harness "Ran 7 tests in 0.686s OK". |

Run E in detail:
- **Seven scenarios with breaks, twice:**
  - The seven: `forks_are_judged_by_their_program`, `watch_sees_every_start`, `worker_ends_as_python_does`, `the_word_and_the_pieces`, `python_and_the_gate_by_word`, `worker_record_is_whole`, `watch_sees_what_it_must`.
  - Both times: "baseline: 7 of 7", "breaks: 119 judged: 119 caught, 0 missed, 0 anchor, 0 typing, 0 raised, 0 no baseline, 0 other exception than the marked; 0 caught only by an exception: every break caught".
- **Base, twice:** "baseline: 80 of 80 scenarios hold on the gate as it is (0 skipped for want of the image)", "Ran 2 tests in 265.331s OK", then "Ran 2 tests in 279.129s OK".
- **Hash:** `A c7e76505e38159f087f78ce769562b6feb479f1305450efbc88305eff3c3249d`.
- **Kept runs:** "same" four times.

**Kept runs.** No changed line of text appears in any kept run (`kept_scan.py`), so none needed remaking. The two that print the watch's lines were confirmed fresh in runs B and E.

**Figure table.** `scratchpad/ga11/figures.py` against bfd0567 finds 154 changed lines with 140 figures. Most are labels: GA10, GA11, finding and round numbers, `python3`, `3.12`. The ones that carry a value, redone from their source by `figsrc.py`:

| Figure | README line | Source | Redone |
|---|---|---|---|
| 0.6, 1.4 | 382 | check.py `case_faults` | `<= 0.6`, `1.4` |
| 300, 900 | 383, 770, 998 | authority.json `time_limits` | 300, 900 |
| 1 to 3600 | 384, 771 | check.py `time_limits` | `1 <= v <= 3600` |
| 200, 100 | 633 | toolworker.py:275 | `cmd[:200]`, `cwd[:100]` |
| 120 | 633 | check.py:279 and 293, `parcel_text(x, 120)` | 120 |
| 8 | 634, 712 | check.py `note_started` and `note_stands` (`len < 8`) | 8 |
| 2000 | 634 | bfd0567 toolworker.py | `cmd[:2000]` (none now) |
| 256 | 635, 1022 | toolworker.py `FIRST_LINE` | 256 |
| 20 | 686 | WA10's leftover case | `sleep 20` |
| 0.04, 120 | 699, 707 | probe run 1 on 3.12.3 | 0.04 s, rc 120 |
| 80, 569 | 861 | anchors, run E | 80, 569 |
| 74, 498 | 863 | GA10 run 3 (ledger) | 74, 498 |
| 71, 449 | 863 | GA9 (ledger) | 71, 449 |
| 29 of 74, 30 of 80 | 902–905 | the README's list of wrappers, plus `a_stop_ends_on_the_verdict` | not recounted by script |

## Where the brief did not fit the code

- **Run A's miss.** The "an option's value is not split off" break was missed in `python_and_the_gate_by_word`, because the path is now also read from its first `/`.
  - I moved it to `the_word_and_the_pieces`.
  - It now duplicates that scenario's own per-member `=` break (same anchor, same edit). Both are caught; one of them is redundant.
- **Run A's other exception.** The mark on "a result that cannot be read falls over the gate" names a ValueError. The new R1 case came first, so the break fell on a KeyError instead. The R1, R4 and finding 16 cases now come after the two cases the mark names.
- **Late fault in `fork_runs` (found reading it for this report).** It took `os._spawnvef`'s and `pty.spawn`'s code objects from the modules at the moment of the fork.
  - A tool that put its own `_spawnvef`, with locals `file` and `args`, in `os._spawnvef`'s place could fork anything and have it judged as `true`.
  - Mended in c01920b: the code objects are taken at the worker's import, and the worker now imports `pty` itself.
  - Added the case "replaced" and a break for it.
- **Where scenarios were last run.** The 11 changed scenarios outside run E's seven were last run with their breaks on 087f93a (twice, runs B and C). Between 087f93a and c01920b only `toolworker.py`'s fork code, its tests and the README changed. Base ran on c01920b, twice.
- **My own slip.** I used one here-document by mistake, for a two-line edit of the scratchpad's `steps.sh`. It held no backslash.

## Not verified

- The window in L14 is not measured.
- Python's side of Table 1 was measured only on 3.12.3.
- The wrapper figure "30 of 80" was not counted by a script.
- The scenarios in `more_scenarios_d.py` and `_e.py` and the older ones were not run with their breaks this round. That is the lead's whole-suite run.

## The lead's whole-suite run

On commit **c01920b**, from a fixed copy:

```
export OPENPHY_NO_DOCKER=1; cd <fixed copy of c01920b> && sh /c/Users/logan/AppData/Local/Temp/claude/s/454168899592/scratchpad/startgate/startgate.sh <ID> && OPENPHY_ENV_HOST=aibox python -I -B env/run -- sh -c 'mkdir -p build; python3 -I -B tools/profile/gate/tests/one.py ALL > build/one_all.txt 2>&1'
```

It covers 569 breaks. GA10's run of 498 took about 48 minutes, so expect about an hour.

Ledger entries were appended to `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\GA9.md`. The worktree is `C:\Users\logan\source\repos\OpenPHY-parcels\gate-A5`.

## For the lead only

- **toolworker.py 61, `PIECES` holds `"`.** In the final code (line 68) the split is `[\s'";&|()`<>=:]`, which includes `"`. It is held by the SPLITS case `x"gate/libref.py` (from the parent), by more_scenarios_f's case `cat "gate/libref.py"`, and by the break "the command is not split at \"", caught in runs B, C and E.
- **README 606, "cut to 120 characters".**
  - This sentence was rewritten (README 632–634). It now reads: the worker keeps 200 characters of the command and 100 of its directory; the gate prints at most 120 characters of each start, and at most 8 starts.
  - Redone from toolworker.py:275 (`cmd[:200]`, `cwd[:100]`) and check.py:279/293 (`parcel_text(x, 120)`, `len < 8`).
- **README 908, "every edge on the load axis"** (now 1008).
  - This overclaimed: the load axis's two ends are held as the other coordinate of a slew-axis case (more_scenarios_e.py:611–614, with the caught break "the other coordinate may be a little outside its axis").
  - Rewritten in eda9664 to name what no case holds: the edges of the four load-axis cases, each in its own coordinate.
- **more_scenarios_f.py 260, `for sep in SEPARATORS:`** (now line 266). It walks all 8 members of `SEPARATORS`; no slice. It is the W5 row in section C.
