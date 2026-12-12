Saved by the lead from WOC5's last message of 2026-12-10 (saved within minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the agent's own transcript. WOC5 is the
verifier of the one command after its fifth round, reading a copy of the seam branch (seam-5 at c3bd7db) the
lead had planted errors in. The key to the plants is key-WOC5.md; the score is in lead.md.
# WOC5 report: the one command after its fifth round

All runs were on aibox, in the pinned image, from `work\a` or `work\b`, each through the start gate. The container ran as uid 1000.
- **Run 1** (bookings B1162, then B1166): `tests/test_run.py` whole, once, 18:28:45 to 18:54:37. Result: `Ran 148 tests in 1545.938s` / `OK`, load average 11.87 at the start and 14.09 at the end.
- **Run 2** (booking B1166): my probes, my calls of single functions and 26 breaks, 18:55:01 to 19:02:49, load 12.1 to 13.9.

Both bookings are released and `tree\` was not written. Under the copy's `build\woc5\` (not under `tree\`), saved outputs of Run 2 are in `work\b\build\woc5\` and Run 1's is `work\a\build\woc5-whole.txt`. My scripts are in `work\b\woc5\`.

## Findings, most serious first

**F1. A directory that cannot be listed is passed over in silence by every walk. Behind one, a link, a FIFO, a compiled file, an unowned file or a changed gate file is not seen, and a whole run passes.**
- Where: `os.walk` with no `onerror` in `clear_bytecode` (gates/run:1023), `gate_hash` (223), `tree_files` (205) and `files_on_disk` (267).
- **Probe S1.** I made `zzmod/` at the tree's top and `model/gate/hid/` inside gate M, both mode 311 (the owner can write and pass through, not read the list).
  - `zzmod/` held a compiled `__init__.pyc`, a link to `/etc`, a FIFO and a CRLF file. `hid/` held a link and a `.pyc`.
  - Gate M's own command put the tree's top on `sys.path` and imported `zzmod`.
  - The whole run (tests included) printed `PASS  zzmod says: a compiled file the clearing never saw`, then `ok    gate M passes`, then `all checks passed (4 notes)`, exit 0.
  - M's hash was the same with and without `hid/`. `zzmod/__init__.pyc` was still there after the run.
  - Other side: the same tree with both directories readable gave exit 1, naming both links, the FIFO and both `.pyc` files.
- **Probe S2.** The gate's verdict file sat in `model/gate/hid/` (mode 311). I changed it from NOT PASSED to PASSED with the registry unchanged.
  - The hash was unchanged (`c53a625c…` both times), and the run ended `ok    gate M passes` / `all checks passed (4 notes)`, exit 0.
  - With the directory readable it gave `FAIL  gate M: its files are not the registered ones`.
- **Calls of the functions on their own** (gates/run loaded as a module):
  - `clear_bytecode()` returned 0 with such a directory at mode 311 and at mode 000, and raised naming the link and the `.pyc` once it was readable.
  - `gate_hash` with the directory unreadable equals `gate_hash` with its file removed.
- This contradicts the README:
  - lines 54–58: "the whole tree is walked … A gate's hash covers every file under its directory";
  - lines 30–31: "if any file of a gate (code or data) has changed";
  - lines 109–110: what Python would load in place of a source is refused at every clearing;
  - lines 133–134: the run "leaves no compiled file in the tree".
- No limit states it. Any process the command runs can make such a directory: it runs as uid 1000, the same user that owns the tree, whose top has mode 777.

**F2. A process the command runs can put lines into what a reader sees, and can choose the last line. The README sentence at lines 177–178 is not true as it stands.**
- The README says: "The one command closes its own process to other processes (so that what it runs cannot write into its output)".
- **Probe S5.** Gate M, run as the README says, inside the container that `env/run` starts. Process 1 is env/run's `bash -lc` wrapper (I read `/proc/1/cmdline`), the same user. In the shell I measured, the first two lines below are plain prints of gate M, unmarked (by `pass_on`, gates/run:126–134); the third, "ok    gate M passes   <- written by gate M through /proc/1/fd/1", went through process 1's descriptor. With gate M ending NOT PASSED, the stream held these three lines:
  ```
  ok    gate M passes   <- written by gate M through /proc/1/fd/1
  ok    gate X passes
  all checks passed (0 notes)
  ```
  The real `FAIL  gate M does not pass` / `1 FAILED` followed, and the shell saw exit 1.
- With one more step (write `\nall checks passed (0 notes)\n` to `/proc/1/fd/1`, then `os.kill(os.getppid(), SIGKILL)`), the stream ends `all checks passed (0 notes)` and the shell saw exit 137.
- The tests hold less than their names say:
  - `test_what_runs_under_the_one_command_cannot_write_into_its_output_through_proc` (tests/test_run.py:505) tries only `/proc/<ppid>/fd/1`, never `/proc/1`.
  - `test_a_line_of_a_gates_output_cannot_start_a_line_of_the_one_commands` (481) covers only `\r` and `\x0c`. A plain line of a gate's output always starts a line of its own.
- What a reader may rely on:
  - In every run I made, the exit code was gates/run's own or 137 (killed); no child made it 0.
  - The last line counts only beside exit 0.
  - A line's place, or its look (`ok`, `FAIL`, `all checks passed`), shows nothing about who wrote it.

**F3. Ownership, line endings and the manifests are checked once, at the start. A file written during the run outside a gate's directory is never named, and a module written there by one gate's process runs in a later gate.**
- `hashes_at_the_end` (1333–1341) takes only the gates' hashes and a clearing.
- **Probe S7.** Gate M's process wrote `zzshadow.py` and a CRLF text file at the tree's top. Gate X's command (as `calib/gate/check.py:39` does, and `tools/profile/gate/check.py:29–30`) put the tree's top on `sys.path` and imported it.
  - The output showed `PASS  a module that gate M's process wrote at the top of the tree` / `ok    gate X passes` / `all checks passed (3 notes)`, exit 0.
  - The next run of the same tree: `3 FAILED`.
- This is the lead's `multiprocessing.py` case, made general.
- `in_place_of_source` does not refuse a source file named like a module Python imports. The README (lines 30–34) says a run fails "if a file sits under no owner, if a text file has a carriage return in it". No limit says this holds only at the start.

**F4. R3 is not applied at all to a parcel whose `gate` entry is not written plainly.**
- Where: `registry_faults` (541–544) does `continue` when `path_in_tree(gate)` fails. `check_registry` (628–637) then accepts a `gate` such as `model/judge/.`: the directory exists and its hash is the same.
- **Probe S3.** Gate M's directory was renamed `model/judge`, its `gate` entry written `model/judge/.`, and its `command` set to `["../evil.py"]`, a file outside the tree.
  - The whole run printed `EVIL: a script outside the tree was run as gate M` / `ok    gate M passes` / `all checks passed (4 notes)`, exit 0.
  - Other side, with `gate` written `model/judge`: R3 refuses before anything runs, exit 1.
- Called on its own, `registry_faults` returns `[]` for `gate: "model/gate/."` with command `/etc/passwd`, a control script `../../outside.py` and kept run `/etc/hostname`.
- With a directory named `gate`, an unrelated check happens to catch it ("there is a gate at … and no registered parcel owns it").
- So WOC4's first case is closed by the shape of today's registry, not by the rule. README line 83 says a registry path with a `.` part "is a failure by name"; no such failure exists for `gate`.
- A second fault is reachable only through this skip: R2 reads `os.path.join(ROOT, *rel.split("/"))` (1111), but the process is started on `os.path.join(ROOT, command[0])` (1160). For an absolute `command[0]`, R2 reads one file and Python runs another.

**F5. A limit the report says is stated is not in the README.**
- The report's item 11 says: "stated, README "`--hash` does not walk the tree for R1" (the FIFO part is in 3414d26)". A Python search of `tree\README.md` finds no such sentence: no "does not walk" and no sentence about `--hash` with links or FIFOs.
- The limit is true. In probe S9, `--hash` with a link in gate M gave exit 0 and a changed hash for M (it followed the link). With a FIFO in gate M it hung until my 20 s timeout.
- This is also my own M22: a finding.

**F6. A figure in the README is wrong.**
- README line 176 says "a NUL byte is in its first 4096 bytes". The code reads `data[:8192]` (gates/run:248), and `before\README.md` said 8192.
- So a text file with a NUL between byte 4096 and byte 8191 is said to be checked for line endings, and is not.

**F7. `names_a_file` does not follow its own docstring or the README.**
- The pattern is `FILE_LIKE = re.compile(r"\.[A-Za-z]+\Z")` (gates/run:464). The docstring (469–471) and README line 86 say an ending is "a dot, an ASCII letter and ASCII letters or digits".
- `before\gates\run` had `[A-Za-z][A-Za-z0-9]*`.
- Effect: `x.s4p`, `chan.s2p`, `a.h5`, `f.mp3` and `x.py3` all give None, so a missing `absent.s4p` passes `command_faults` (pieces output, line 35). Touchstone files (`.s2p`/`.s4p`) are likely arguments in a SerDes project.
- `test_names_a_file_takes_each_form` (2695) has no ending with a digit. My break W10 (the README's rule put back) passes both tests named for it, so the tests cannot tell the two rules apart.

**F8. Neither the README nor the tests say that no step has a time limit.**
- **Probe S6.** Gate M left `sleep 20` holding its output; the run waited 23 s, then gave exit 0 (load 13.1). A process that never closes the output holds the run for ever.
- `--hash` on a FIFO hangs (S9). The round's FIFO break (R1c, killed after 300 s) shows the same thing: with R1's walk out, the code has no other guard.
- In my break R1d (a socket not named), gates/run ended with a Traceback, not a FAIL.
- README lines 157–159 state only that a process left running can write into the tree after the last clearing.

**F9. R6's comparison masks a difference the README says is seen.**
- `run_one` decodes the output with `"replace"` (1171). Called on its own, `steady` compares output holding `\xfe`, output holding `\xff`, and a kept run holding U+FFFD as equal.
- README lines 77–81 say "every other difference is seen".

**F10. The verdict and the lines a reader sees are cut at different line ends.**
- The verdict is taken with `splitlines()` and `strip()` (1173–1174); the shown lines are cut at line feeds only.
- For output `GATE M: NOT PASSED\x1cGATE M: PASSED`, the counted verdict is PASSED, while the reader sees one line beginning `GATE M: NOT PASSED`.

**F11. Without `--controls=…`, `gates/parcels.json` is read twice.**
- R3 and the as-fetched checks use the first reading, `reg0` (1494). `check_registry` reads the file again (603), and the gates are walked from that second reading.
- The README (89–90) speaks of "the one reading of the registry". The window between the two readings holds the `spec/budget.py` children. I found this by reading only; I did not show it with a run.

**F12. `gate_hash`'s framing (path, NUL, bytes, NUL; 228–230) is not one-to-one.**
- One file `a` holding `X\0b\0Y` hashes the same as two files `a`=`X` and `b`=`Y` (pieces output: True).
- It is theoretical today, but the docstring promises "every file's path and bytes".

**F13. The report's table claims test cases the tests do not hold, and two of my breaks survive.**
- `summary_counts` "repeat": no repeated key is in the test (2703–2709). Break W2 (the repeat check removed) survived.
- `judge_tests` "stops before the count": no test reaches the "did not get as far as their count" branch (799–800). None reaches the "summary … is not one this command reads" branch (789–790) either.
- `STEADY_*` "30 pairs (time ×6 …)": the test (1098–1129) holds 27 pairs, 4 of them of time.
- Break W7 (`check_controls` switched from `split("\n")` to `splitlines()`) survived its test.
- Break W6 (the gate boundary without its `/`) survived `test_a_script_or_kept_run_outside_its_gate…`. Only the command test caught it.

**F14. Minor findings.**
- Under `--jobs`, a second gate's own stop error is dropped (`ahead[q].error = None`, 1306–1309), so it is never printed. The run still fails.
- README lines 133–134 ("leaves no compiled file in the tree") is false under F1, and for files under `third_party/`.
- The top-level `.git` is passed over by R1, but git is run on it (`tree_files`).
- Under git, files `.gitignore` ignores are neither listed nor owned. This was WOC4's L17; it is stated only for the walk outside git.

## My limits (written first, `work\my-limits.md`)

| # | Limit | Ended |
|---|---|---|
| M1 | Ownership, line endings and manifests checked only at the start | a finding (F3) |
| M2 | A file changed during or between hash takings | stated at README 150–152: "a gate's file changed and changed back between two of those is not seen. Nor is one changed within a step, after its hash is taken and before the gate's process reads it, and put back after." |
| M3 | A process left behind runs on | stated at README 158–159: "nor is a process that one of those starts and leaves running, which can write into the tree after the run's last clearing" |
| M4 | No time limit; a hang | a finding (F8) |
| M5 | `keep_out` closes only gates/run; process 1 is open | a finding (F2) |
| M6 | A child can kill gates/run and choose the last line | a finding (F2) |
| M7 | A gate's lines are passed on unmarked | a finding (F2) |
| M8 | Children's children lack the flags | stated at README 152–153: "What a Python process the command does not start itself runs without the prefix: a gate's own child processes…" |
| M9 | A source file shadowing a module (`multiprocessing.py`) is not refused | a finding (F3; line 159 says only "that is the prefix's and the clearing's") |
| M10 | R2 reads the script, then Python opens it later | stated at README 151–152 (quoted at M2) and 159–160: "R2 judges the script handed to Python and nothing that script then loads" |
| M11 | A control's stub argument may sit outside the gate's hash | a finding (lines 66–67 only describe the rule) |
| M12 | Arguments not seen as files | stated at README 170–172: "A command argument that holds no `/` or `\` and has no ending by the rule above (as `absent`, `Makefile`, `x.7z`) is not taken for a file and is not checked" (the `-x/…` form at line 85: "a `-` argument with no `=` names nothing") |
| M13 | `--jobs` gates share the tree | stated at README 136: "Gates whose controls run at the same time must not write the same files." |
| M14 | No controls without `--controls` | stated at README 145: "A run without `--controls` runs no control, and can pass." |
| M15 | No work, no gate run | stated at README 145–146: "A registered gate whose parcel's work is not there yet is not run: a note says so, and the run can still pass." |
| M16 | The hash leaves out modes, empty directories, and its framing is ambiguous | empty directories stated at README 160: "An empty directory is in no hash."; modes and framing a finding (F12) |
| M17 | Unlistable directories skipped | a finding (F1) |
| M18 | The top `.git` is passed over and git runs on it | a finding (F14) |
| M19 | A forged unittest summary | stated at README 168–170: "a test that prints a summary of its own (`Ran 635 tests ... OK`) after unittest's and ends its process with exit code 0 is believed" (probe S4: exit 0) |
| M20 | Verdict found by `splitlines` | a finding (F10) |
| M21 | Undecodable bytes masked | a finding (F9) |
| M22 | `--hash` takes no clearing and no R1 | a finding (F5) |
| M23 | Registry read twice | a finding (F11) |
| M24 | Fetched directories not cleared or searched | stated at README 121–123: "The directories of fetched files are walked for R1 and neither searched nor cleared otherwise" |
| M25 | `.gitignore` applied only in part | stated at README 165–167: "Outside a git checkout the tree is listed by a walk that applies only some of `.gitignore`'s rules" |
| M26 | Environment checked once a run | stated at README 174–175: "The environment is checked once a run, before the first gate that needs it." |

**The report's 19 items:**
- 1: line 145 (quoted at M14).
- 2: lines 146–148, "The registry (`gates/parcels.json`) and `gates/run` itself are under no hash".
- 3 and 4: lines 150–152 (quoted at M2).
- 5: lines 152–156 (quoted at M8).
- 6: lines 168–170 (quoted at M19).
- 7: lines 159–161, "…UTF-8 text that loads code by other means (`exec`, `marshal`) is run".
- 8: lines 163–164, "Inside the image `env/run` starts the command under a login shell (`bash -lc`)…".
- 9: lines 156–159, "A file of the kinds R1 or the third way refuses that is written after a clearing … is not seen".
- 10: line 160 (quoted at M16).
- **11: not there. A finding (F5).**
- 12: lines 148–150, "A difference in a kept run that R6 masks (a final time, the interpreter's line, a space, tab or carriage return at a line's end) is not seen".
- 13: lines 170–172 (quoted at M12).
- 14: lines 173–174, "two names that differ only in case … are not looked for".
- 15: lines 165–167 (quoted at M25).
- 16: lines 161–163, "A caller who sets `OPENPHY_IN_IMAGE=1` makes the machine it runs on count as the image".
- 17: lines 45–47, "a control of any gate, an earlier gate's too, that had not started is not run, where a serial run would have run it".
- 18 and 19: the report calls them findings; they are indeed not in the README.

**WOC4's L1–L18 as the report gives them:**
- L1: line 145. L3: lines 150–152. L5: lines 152–156. L8: lines 156–159. L10: lines 170–172. L14: lines 168–170. L16: lines 163–164.
- L9: lines 127–129, "a `__pycache__` directory that a file has just been written into is emptied and tried again three times, then left".
- L17: only outside git, at lines 165–167; under git, not stated (F14).
- Mended:
  - L4 (outside-gate scripts and kept runs): reopened by F4 and M11.
  - L6, L12, L15, L18: confirmed mended by my breaks and by reading.
  - L2, L7, L11: mended only for directories that can be listed (F1).
  - L13: masks undecodable bytes (F9).

**Old README against new:** every limit of `before\README.md` is still there. One figure changed: 8192 became 4096 (F6).

## The eleven points

1. **A pass that should not be.** I found 6 ways to "all checks passed", exit 0: S1, S2, S3, S4 (forged summary, a stated limit), S6, S7.
   - Of WOC4's three cases: the link is closed only for directories that can be listed (F1); compiled modules likewise (F1); expected failures are closed (breaks R4a and R4c caught).
   - R3 has the gate-path gap (F4).
2. **Something other than the source.**
   - R1: made a link, a FIFO and a socket in a gate, under `tests/`, under `third_party/` and at the top, through the tests. A kind of place the walk misses: an unlistable directory (F1).
   - R2: I did not repeat the writer's experiment. The tests re-check that Python alone runs a compiled file and a zip given as a script, and they passed in Run 1. The path mismatch (F4) is the one gap I found by reading.
   - What reaches gates/run's own process: it imports nothing after the first child (probe S8, `-X importtime`: 0 imports). Its `sys.path` has no writable entry. The tree's top is mode 777.
3. **R3.** Called the functions on their own at 27 inputs; found F4 and F7.
4. **R5 and the options.** Read the code (`START`, `STOPPED`, `stop_the_walk`) and made break R5a (caught). Besides item 18, the dropped error of F14. Tried 12 forms of the options: all refused or accepted as the usage text says.
5. **R6.** Tried 8 inputs. Found F9; the other masks match the README.
6. **The tests.** 148 of 148 passed (Run 1).
   - Of 16 of the round's breaks made again, all 16 were caught by an assertion of a named test.
   - Of my 10, 7 were caught. W2 and W7 survived, and W10 shows the tests cannot tell the README's pattern from the code's.
   - The FIFO caught by a hang shows that the code has no guard but R1's walk, and no time limit (F8).
7. **Is the text true.** False or wrong in the README: lines 30–34, 54–58, 83, 86, 89–90, 133–134, 176 and 177–178, and the report's item 11 and its table rows (F13).
8. **`env/run` and `env/inside.py`.** `env/run` is the same as before. `env/inside.py` differs in line 26 only, which adds `-I -B -X pycache_prefix=…`. That line is about the flags only.
9. **What a process can reach.** F2, F3 and F8.
10. **Five of the 29 refusal tests.** I ran `test_the_made_up_gates_alone_give_no_failure`, `…ends_not_passed…`, `…work_is_not_there…`, `…must_fail_and_passes` and `test_controls_are_not_run_unless_asked_for`.
    - All 5 fail on "FAIL  before anything was run: … script tests/fake_gate.py is not a regular file under the gate's directory: it is outside…".
    - That is the fixture's fault (it keeps the made-up gate under `tests/`), not a fault of gates/run.
11. **Anything else.** F10, F11, F12 and F14.

## Functions probed (inputs no file of the tree or test has)

| Function | Inputs tried |
|---|---|
| `names_a_file` | `x.s4p`, `chan.s2p`, `a.h5`, `f.mp3`, `x.py3`, `x.PY`, `x.ß`, `x.K` (Kelvin sign), `-x/abs/path.py`, `--m=/abs.py`, `./x`, `x.y `, ` x.py` |
| `path_in_tree` | trailing `/`, `∕` (a lookalike of `/`), a leading space, `~/x`, `./` parts, `C:/x`, `c:x`, `//server/x`, a NUL (it raises ValueError) |
| `under_gate` | `gate2/`, `gatex.py`, a gate written `model/gate//` and `model/gate/.` |
| `command_faults`, `registry_faults` | `absent.s4p`, `-x/etc/passwd.py`; a gate written with `.` beside absolute and `..` paths |
| `summary_counts` | a repeated key, `skipped=0`, `failures=1`, `()`, `01`, spaces inside the brackets |
| `unittest_said` | two counts, an `OK` after other text |
| `steady` | undecodable bytes, `05`, `python 3`, `\r\r\n`, a tab before `python` |
| `gate_hash` | NUL framing; an unreadable directory |
| `clear_bytecode` | directories of mode 311 and 000 |
| `in_place_of_source` | `.so.1`, `__init__.pyw`, `p.pyc.py` |
| `not_source_text` | bytes 2–4 a CR LF in text; a UTF-8 BOM |
| `options`, `selected_ids` | an Arabic-Indic digit, `+3`, `10000`, `1\n`, the option given twice, `--controls=all`, `M,M` |

## The report's code lists beside the tests

| Code list | What the test really holds |
|---|---|
| `not_plain` | As claimed (7 links, a hard link, a FIFO, a socket; the device only through a faked `lstat`). No case of a directory that cannot be listed. |
| `not_source_text` | As claimed. |
| `path_in_tree` | As claimed. |
| `names_a_file` | No ending with a digit (F7). |
| `summary_counts` | **No repeated key** (claimed; W2 survives). |
| `judge_tests` | **No "stops before the count", and no unreadable summary** (claimed). |
| `STEADY_*` | **27 pairs, 4 of them of time** (claimed 30, time ×6). No undecodable bytes. |
| `in_place_of_source` | As claimed. |
| `command_faults` / `registry_faults` | No gate path that is not plain (F4). The boundary of the gate's directory is held only by the command test (W6). |
| R1 walk places | As claimed. No unlistable directory. |

## Not checked

- Gate A's, X's and D's real controls (the lead's to run), and the whole of `tests/`.
- Windows, and a device node.
- The writer's R2 experiment by hand.
- F11 by a run (reading only).
- The README's sentence on what each gate writes (lines 136–143).

**Only read, not run:** F10 in the full command (I called the function on its own), F11, F14, and the code of `env/run` and `env/inside.py`. No text addressed to an agent was met in the files I read.
