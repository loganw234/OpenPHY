Saved by the lead from WOC6's last message of 2026-12-11 (saved within minutes of its arrival, at the time
the ledger's entry for it gives), word for word. WOC6 is the verifier of the one command (gates/run,
env/run and their tests) after its sixth round and that round's mend (the seam at 97a6c3e), on a copy the
lead had planted errors in. The key to the plants is key-WOC6.md (its hash stood in lead.md before the
planting); the score is in lead.md. The report's "&lt;", "&gt;" and "&amp;" are as the message carried them.

# WOC6 report: the one command after its sixth round

Times are from `date` on the desktop (-0700). The container clock reads CET, and I give its times only where a run printed them.

## What I ran (all on aibox through the start gate, as `WOC6`)

| Run | Desktop start / end | Load (from the run) | What |
|---|---|---|---|
| 1 | 01:59 / 02:25 (booking B1277, released 02:25:51) | 10.47 at start, 11.18 at end | On `work\a`, unchanged: `gates/run --hash`, then `tests/test_env.py -v` whole (`Ran 25 tests in 48.046s`, `OK (skipped=1)`), then `tests/test_run.py -v` whole (`Ran 172 tests in 1559.429s`, `OK`) |
| 2 | 02:25 / 02:40 (B1283, released 02:40:23) | 11.04 at start, 12.46 at end | On `work\b`: 13 probes (`woc6/probe.py`, on copies in `/tmp` without `woc6/`), then 32 breaks (`woc6/breaks.py`), each alone on a fresh copy |
| 3 | 02:41 / 02:43 | 10.90 | (a) `env/run -- python3 -I -B gates/run --no-tests --controls=M` with gates/run as the container's command, on a tree whose gate M control runs the tests' own WALKER (scope `all`) as a child, a grandchild and a late process in a session of its own. (b) The FIFO probe again, corrected, and the HOME probe |
| 4 | 02:44 / 02:44 | 10.23 | One probe: a module planted under HOME |

Outputs: `work\a\build\{hash,env,run}.txt`, `work\b\build\{probe,breaks}.txt`, `work\b\build\walk_*.txt`, plus the Bash task outputs. `tree\` is untouched. `work\b` now holds my `woc6/` directory and the stream registry that p11 wrote.

## Findings, most serious first

**1. A parcel's process can plant code outside the tree that later gates' processes in the same run then load. Nothing in the command sees it. (Shown, p15 in run 4.)**
- In the image the user is uid 1000, `HOME=/headless`, and `/headless` and `/headless/.local` are writable (p14).
- `/headless/.local/bin` is the first entry on `PATH` (p08, p14).
- `/headless/.local/lib/python3.12/site-packages` is first on `PYTHONPATH` and on the user-site path of every Python started without `-I`/`-E` (p08, p14).
- What I did: gate A's first control wrote `numpy.py` there. Gate D's second control is registered and hashed, and it starts a Python child without `-I`, as a gate's own child may be started (README 198–202). That child ran the planted module: the output shows `PLANTED numpy ran in -c`.
- What the run said: the only failure was my own kept-run mismatch. No hash, comparison, R1 or end check named the file: `ok    at the end of the run: 434 files ...`. The file was still there after the run.
- Every gate of one `env/run` call shares this directory. It is outside the tree, so one parcel's code can run inside another gate's children (or replace a program found by name, `python3` included) and so steer that gate's verdict.
- The README does not state it. Its "Not covered" list names output files under `/tmp` (line 259), not a writable HOME on `PATH` and `PYTHONPATH`.

**2. The byte comparison leaves out every path that starts with `build`, not only `build/` (gates/run line 1563, `if rel.startswith("build"):`). (Shown, p01.)**
- This contradicts the README (168: "every listed file outside `build/`") and the command's own FAIL text ("outside build/, no step of a run changes …").
- `bytes_of_the_tree` leaves out `buildzz.txt` and `builder/x.py`.
- With `builder/` made a lead directory, a control appended to `builder/x.py`. The run named nothing and ended `part run (the tests were not run): no pass given`, exit 3. The README calls a change like that a failure.
- No file of today's tree starts with `build`, which is why it is invisible today.

**3. A cited figure is wrong: README line 178 says `spec/budget.py` "(its line 84)" puts the tree's top on `sys.path`.** The line is 48 (`sys.path.insert(0, os.path.dirname(HERE))`), and the OC6 report itself says 48.

**4. A test was thinned by a slice, and the walk it drops is held by no test.**
- In `tests/test_run.py` 3240–3245, `test_every_walk_fails_by_name_on_a_directory_it_cannot_list` lists four walks but loops over `walks[:3]`. The case its docstring names, "under a fetched directory" (`files_on_disk("third_party/")`), is never run.
- Break W12 (`files_on_disk` on a bare `os.walk`) passed that test: `Ran 1 test … OK`.
- The run-level test does not cover it either: there R1 stops first.
- No test has a `.git` below the top among its places (the brief names it).

**5. A `.git` directory below the top is unlisted, so it has no owner, no line-ending check and no byte comparison. The README does not say so. (Shown, p02.)**
- `ignore_rules` hard-codes `.git` (and `__pycache__`) as ignored anywhere (line 176). `.git` is not in `.gitignore`.
- In one run a control wrote CRLF files into `sim/.git/zz.py`, `zz_unowned/.ledger/zz.py` (a whole top-level directory with no owner), `zz_top.log` and `tests/zz.raw`. The result was exit 3, no FAIL, and every file was still there afterwards.
- The README says R1 walks a deeper `.git` (55–56) and that files `.gitignore` ignores are not listed (175, 223). It never says a deeper `.git` is not listed.

**6. Breaks that the tests named for them did not catch** (each alone, inside the container):
- W3, the verdict stripped of every white space (`l.strip()`): both verdict tests passed. The README says only a space, a tab and a carriage return are dropped. No test puts `\x0c`, NBSP or `\x0b` at the end of a verdict. The code itself is right (p03: `GATE M: PASSED\x0c` and `GATE M: PASSED\xa0` give "reached no verdict").
- W2, the end's fetched-files check dropped from `checked_again`: both I tests passed. No test holds the end's `check_as_fetched`. In practice the byte comparison still catches a changed manifest (p13).
- W5, `O_NOFOLLOW` dropped from `OPEN_PLAIN`: `test_no_file_but_a_regular_one_is_ever_opened` passed. The README's "opens it without following a link" is held by no test (the `lstat` before it hides the break).
- W7, no comparison after a gate's own tests: both tests passed. The README (169–170) says the comparison is made after "a gate's own" tests too; no test holds that.
- The signal break (TIED's `128 - code` flattened to 1): `test_a_signal_from_below_the_command_never_makes_the_exit_code_0` asserts only "not 0, not None", so it passed. README 252's "137 for SIGKILL" is asserted by no test. `test_the_watcher_stops_the_command_when_its_input_ends` asserts 143 and would catch SIGTERM; I did not run it on this break.

**7. `registry_faults` crashes instead of failing by name. (Shown, p06.)**
- A `kept` or an argument holding a NUL gives `ValueError: embedded null byte`. A `kept` of 5000 characters gives `OSError: [Errno 36] File name too long`. Both come from `path_in_tree`'s `os.lstat` (line 598), which catches only `FileNotFoundError` and `NotADirectoryError`.
- A whole run with a NUL in a `kept` ends with a traceback (exit 1). The README (67–68) promises "each fault a FAIL line naming the gate and the entry".

**8. A gate's lines look exactly like the command's own. (Shown, p03 v4 and run 3.)**
- A gate's output is passed on with no mark, so a control printed whole lines `ok    gate M passes` and `all checks passed (0 notes)`, and they appear as lines in the run's output.
- In run 3, `WOC6-MARK-CHILD`/`GRANDCHILD` lines written through the control's own pipe appear unmarked between the command's lines.
- README 254–256 says a reader may rely on "each line of the one command's own" and that a gate's output "is the gate's". It does not say a reader cannot tell which lines are which. The exit code and the last line stay the command's. Partly stated.

**9. Under git (outside the image) more is hidden than the README says.** (Read only, not run.)
- `git ls-files -co --exclude-standard` (line 279) also applies `.git/info/exclude`, `core.excludesFile` and nested `.gitignore` files.
- A process outside the image can therefore hide a file it adds, for example with a `sim/.gitignore` that ignores itself. It is then never listed, owned or compared, in this run or any later one.
- README 223's "as outside git" is not true.
- `git` is also found by name on `PATH` (lines 279/281). That is unstated, and outside the image a parcel's process can put its own `git` earlier on `PATH`.

**10. Smaller items.**
- The 10 s held-open limit exists only where `GROUPS` holds (Linux, Python 3.11 or later; line 1079 `reader.join(... else None)`). README 214–215 states the limit without that condition; elsewhere a leftover holding a gate's output holds the run for ever.
- Only the last 40 lines of a failing test run are shown (line 886, `last=40`). Unstated.
- In `test_run.py`, the `skipUnless(... not root ...)` at 3262 decorates the helper `within`, not a test. `test_r1_names_a_file_it_cannot_read_and_a_name_that_is_not_utf8` (chmod 0) has no root guard. No effect in the image (uid 1000).

**11. The mend's point (a) covers only gates/run's own reads.**
- Its children open files under the tree with plain opens, guarded only by the clearing just before each step: unittest discovering `tests/`, a gate's Python opening its script and modules, `env/inside.py`'s `io.open` of `env/kits.json` and the manifests (lines 70, 106), and the budget's child.
- A process left outside its group could swap in a FIFO between the clearing and the child's open. My probe of exactly that (p04, corrected in run 3) did not stall: the victim control "reached no verdict" within the run's 2.7 s, and the FIFO was named.
- So this is not shown as a wait. It is a gap between the README's "no file of the tree is opened by gates/run unless it is a regular file" and what the run's children open.

## My limits (`work\my-limits.md`, written before reading the README) against the README

| # | Limit (from the code) | How it ended |
|---|---|---|
| L1 | No `--controls`, no control, and a pass | stated at 191: "A run without `--controls` runs no control, and can pass." |
| L2 | Missing work: gate not run, pass possible | stated at 191–192: "is not run: a note says so, and the run can still pass." |
| L3 | No time limit on any child | stated at 211: "No step of a run has a time limit: a gate, a test or a control that never ends holds the run" |
| L4 | Tests, env check and budget not grouped; a holder stalls the run | stated at 219–220: "they run in no process group of their own … so a process they leave that holds it holds the run" (p09: the run had not ended at 45 s) |
| L5 | A `setsid` leftover outlives its step and the run | stated at 263–264: "one that left the group (`setsid`) is not, and can go on while later gates run" (p05: alive at gate A and after the run) |
| L6 | Groups and the 10 s limit only with `GROUPS` | groups stated at 263 "(Linux, Python 3.11 or later)"; for the 10 s limit, **a finding** (10) |
| L7 | Gate output unmarked; a gate can forge the command's lines | partly stated at 255–256: "A gate's output, printed whole between them, is the gate's"; **a finding** (8) |
| L8 | Only the last 40 lines of failing tests are shown | **a finding** (10) |
| L9 | Ignored names are not compared, owned or line-checked | stated at 174–175: "one `.gitignore` ignores (`*.log`, `*.raw`, a `__pycache__`), which is not listed"; a deeper `.git` is **a finding** (5) |
| L10 | Written and removed within a step: not seen | stated at 173: "a file changed and changed back within one step" (p13: unseen) |
| L11 | Mode and empty directories in no hash | stated at 207: "A file's mode and an empty directory are in no hash" |
| L12 | Registry read once; a change seen at the end | stated at 88–89: "the registry is read once a run … a change to it during the run is a failure at its end" (p13: shown) |
| L13 | R6 masks | stated at 195–196: "A difference in a kept run that R6 masks … is not seen" |
| L14 | The top `.git`: hooks and config not looked at | stated at 227–228: "Another setting written into that `.git` during a run … is not looked for" |
| L15 | `git` (and `python3` in the image) found by name on `PATH` | **a finding** (9, 1) |
| L16 | A child's children lack the flags | stated at 198–199: "What a Python process the command does not start itself runs without the prefix" |
| L17 | Under `--jobs` the named step may be another; gates share the tree | stated at 176: "under `--jobs` the step named …"; and 182: "Gates whose controls run at the same time must not write the same files." |
| L18 | `build/` written freely | stated at 223–224: "a module a gate's process writes under `build/` is one"; the `build*` prefix is **a finding** (2) |
| L19 | `keep_out` only on Linux | stated at 247: "closes its own process to other processes on Linux only" |
| L20 | A command that is not the one command is open | stated at 260–262: "a command that is not the one command (`env/run -- sh -c '...'`, a run of the tests)" |
| L21 | `env/run`: deletions do not come back | stated in env/run's docstring at lines 17–18: "a file the command deleted does not come back as a deletion"; not in the README (README 16 does not say it) |
| L22 | Only verdict and exit code read for a gate on its work | stated at 194–195: "only its verdict and exit code are read" |
| L23 | Environment checked once | stated at 243: "The environment is checked once a run" |
| L24 | Test output decoded with U+FFFD | not a limit of judgement (decides nothing) |
| L25 | Fetched directories not cleared | stated at 133: "neither searched nor cleared otherwise" |
| L26 | `--hash` modifies the tree (removes `__pycache__`) | stated at 209: "`--hash` walks the tree for R1 and clears it first" (p07: the `.pyc` was gone after) |
| L27 | Forged unittest summary believed | stated at 237–238: "… is believed" |
| L28 | Names that differ only by case | stated at 242: "two names that differ only in case … are not looked for" |
| L29 | Writable HOME on `PATH`/`PYTHONPATH`, shared by every gate in a container | **a finding** (1) |

**The reports' own lists.** For WOC5's M1–M26 as the OC6 report gives them, I opened the current README with a script:

| Item | Sentence found, and its line |
|---|---|
| M2 | 196–198: "a gate's file changed and changed back between two of those is not seen. Nor is one changed within a step" |
| M3 | 263–264, plus 203–205: "nor is a process that one of those starts and leaves running" |
| M4 | 211: "No step of a run has a time limit" |
| M8 | 198 |
| M9 | 91–93: "With `-I` Python does not put the script's own directory on its path" |
| M11 | 94–95: "need only be inside the tree: one outside the gate's directory is under no hash of that gate" |
| M12 | 239–240 |
| M13 | 182 |
| M14 | 191 |
| M15 | 191–192 |
| M16 | 207 |
| M19 | 237–238 |
| M24 | 133 |
| M25 | 234–236 |
| M26 | 243 |

The OC6 report's own line numbers (192–195, 250–252, 91–93 and so on) are those of an earlier README. The sentences are all there, at the lines above. M18's `core.fsmonitor` is at 226. The mend's E items are at 153 ("No file of the tree is opened by `gates/run` unless it is a regular file") and 211–213 ("end any child they start that has not ended in 300 s and fail by name").

**The old README's limits**: every clause of `before\README.md` is either found again word for word or replaced (script `work\readme_check.py`):
- "An empty directory is in no hash" became line 207, with mode added.
- The `--hash` limit was mended (M).
- The login-shell sentence is extended at 231–233.
- "closes … on Linux only" is at 247.

None was lost.

## The fourteen points

**1. False passes.**
- WOC5's six were all closed by a rule, each held by its test and each caught by the break: H (walk), I and I2 (the end and the byte comparison), J2/J3, K1/K2, L.
- My cases beside the probes: a FIFO at the top, under `tests/`, under a gate and under `build/`, made before the run and by a control; a link; changes to the registry and to a manifest. All were refused by name (p12, p13).
- Ways still open: finding 1 (HOME), finding 2 (`build*`), finding 5 (a deeper `.git`, `.ledger/`), and the stated limits (changed and changed back, ignored names, leftovers).
- I found no way to exit 0 in which the command's own checks are bypassed in-tree. The full-pass condition (`FAILS` empty, tests run, the controls set) holds in code; p10 shows that an empty controls list is a FAIL.

**2. The stream.** Run 3 used a real container with gates/run as the command.
- The walker's child and grandchild reached only the control's own pipe (pid 63 and its child 66). They wrote marks there, and those were printed as gate output.
- `/proc/1/fd`, `/proc/1/task/*/fd` and gates/run's fd: "not listed (Permission denied)", 8 such lines.
- `/dev/console`: absent. `/dev/tty`: ENXIO. `/dev/fd/3`: none. `/dev/pts/ptmx` opened (harmless).
- `/proc/<control>/mem` could be opened for writing by its own descendants; that is the gate's own process.
- The late `setsid` walker reached only `/dev/null`. No mark came after the command's last line.
- Exit codes: gates/run 1, `env/run` 1.
- I did not measure the `sh -c` case against a real container. The README states it (260–262).
- A leftover is alive at the next gate and after the run's end in a copy outside a container (p05); in a container the container's end takes it.
- Ties: the input-end, exit code and byte-order tests passed in run 1. The A break (process 1 not closed) was caught by both Tied tests.

**3. Walks.** Code walks: `walk()` (used by `walked_files`, `gate_hash`, `files_on_disk`), R1's own `os.walk`, `os.listdir` in `in_place_of_source` and in `remove_quietly`, and env/run's `tree_members`. The test against them is in the case table below. Breaks H and W11 were caught; W12 was not (finding 4).

**4. Checked again at the end** (p13):
- Registry, bytes only: named after the step.
- Registry, a value: named after the step and at the end.
- A manifest: named after the step and at the end.
- A link left behind: named.
- A file written and removed, and a CR written and put back: unseen (stated).

**5. Registry edges** (p06): NUL and long names crash (finding 7). A sibling `model/gate_zz/`, a directory given as a script, `~/x.json`, non-string words, `controls` not a list, `model/gate//`, NBSP and U+2028 are all refused by name. An absolute `work` (`/etc/hostname`) is accepted: R3 does not look at `work`. R2's path and the started path are one object (`script`, line 1333); break J2 was caught.

**6. Lines** (p03):
- A lone CR with no LF is counted as the verdict, shown as `GATE M: PASSED\r`. This matches the README's rule.
- A tab before and spaces after: counted.
- Form feed, NBSP, or a `\x0b` line after: no verdict.
- Two verdicts: the last is counted.
- `steady()` matches the README word for word.

**7. Hash** (p07):
- Every pair I tried (empty file against none, a name with LF, one file against two) gives a different input.
- An empty directory is in no hash, as stated.
- `--hash` refuses a hard link, a socket and a `.pyc` outside a `__pycache__`, and removes `__pycache__/x.pyc` before printing.
- `--hash` combined with `--jobs`, `--controls=M`, `--gate-tests` or a second `--hash` is each refused, exit 2.

**8. `.git`**: in the image the tree is listed by the walk (break W8 caught). Outside the image, finding 9.

**9. The mend.**
- (a) My table of opens is below. The FIFO stall is gone wherever gates/run reads: p12 names each FIFO in 0.1–1.6 s; the F1 break makes the FIFO test hang to its 120 s limit. Children's opens: finding 11.
- (b) Children in the tests: `bounded()` guards 13 calls in test_run and 3 in test_env. Every other `Popen` waits with a limit and then kills, except `FAKE_SSH`'s `p.wait()` and `FAKE_DOCKER`'s `child.wait()`, which run inside a bounded child. B9 was caught as a failure by name.
- (c) The four tests:
  - Test 1: `assertNotIn("ok    at the end of the run: ")` became `assertNotIn("all checks passed")`. That is weaker, but what it no longer holds is held by `test_a_file_written_outside_a_gate_during_the_run…`.
  - Test 2: now calls `gate_hash` directly, with the same files and assertions.
  - Test 3: `keep=False`, assertions unchanged.
  - Test 4: the text changed to the J1 refusal.
  - Run 1: 172 passed.
- What can still wait without end: any gate, control, test, frame or budget child that never ends (no time limit); a test's leftover holding its pipe (p09); a gate's leftover off Linux or before Python 3.11.

**10. Tests.** test_env passed whole (25, one skip) and test_run passed whole (172) in run 1. Breaks, 32 in all (20 of the round's, 12 of my own):

| Result | Breaks |
|---|---|
| Caught by the named test's own assertion | E1, E3, M2, H, H5, I, I2, J2, J3, K1, K2, L, M1, N1, F1 (by the "had not ended after 120 s" and "it waited" assertions), F2, B9, P1, A, W1, W4, W6 (3 of 4 tests), W8, W9, W10, W11 |
| Passed (not caught) | B (TIED exit flattened, against the two tests named), W2, W3, W5, W7, W12 |

None only errored or timed out.

**11. Text.** The figures table is below. The README's sentences on R1–R6, `--hash`, exit codes 1, 2 and 3, `PART RUN:`, and the refusals agree with the code and my runs, except findings 2, 3, 7 and 10.

**12. `env/run` and `env/inside.py`.**
- Every changed line in `env/run` is A (ENTRY/TIED), G (`proc.stdout.close()`) or the mend (`read_plain`). `env/inside.py` is unchanged.
- ENTRY quoting is sound: `$1` is TIED, `"${@:2}"` is the command, `$$` is 1 (a fixed name in a new container).
- There is no descriptor 3.
- A command ended by signal N exits 128+N.
- The watcher sends SIGTERM, waits 5 s, then kills; process 1's exit ends the rest.

**13. Reach.**
- gates/run's `sys.path` under `-I`: none of its entries is writable. Modules gates/run first imports after gate M's first control: none (importtime, p08).
- Children of gates/run use `sys.executable` (`/usr/bin/python3`); `git` is at `/usr/bin/git`, used only outside the image.
- Writable on paths: `/headless/.local/bin` (first on `PATH`) and the user site directory. That is finding 1.

**14.** Findings 8 to 11.

## Tables

**Functions probed, with inputs no file of the tree has:**

| Function | Inputs |
|---|---|
| `bytes_of_the_tree` | `buildzz.txt`, `builder/x.py` |
| `registry_faults` / `path_in_tree` | NUL, 5000-character name, `model/gate_zz/`, `model/gate//`, NBSP, U+2028, `~/x.json`, int word, dict controls, absolute `work`, trailing space and LF in paths |
| `names_a_file` | `-`, `--x=`, `~`, `x.py ` (trailing space), `x.PY` (taken), `x._y`, `-o=x.py` (taken), `x.y١`, `a.b.c` |
| `last_line_shown` (through runs) | `\r` with no LF, `\x0c`, NBSP, a `\x0b` line, a leading tab, two verdicts |
| `gate_hash` | the pairs in point 7 |
| `--hash` | `__pycache__`, hard link, socket, `.pyc`, every pairing with another option |
| `tree_unchanged` | a FIFO, socket or link made during a run; registry; manifest; write and remove |

**Each list of cases beside its rule:**

| Rule | Cases in the test | Missing |
|---|---|---|
| splitlines' separators `\x0b \x0c \x1c \x1d \x1e \x85 \u2028 \u2029 \r` | All 8 in `SEPARATORS`, plus `\r` in the pieces' test | — |
| Ends dropped by `last_line_shown` | Space, tab, CR at the end | A leading strip; a character that must not be dropped at the end (W3 shows it) |
| `names_a_file`: `-` with no `=`; after `=`; `/`; `\`; dot-letter-letters/digits | `-v`, `--only`, `-omodel/x.py`, `--setting=…`, `--a=b=c/d`, `--setting=`, `x/y`, `x\y`, `absent.py`, `x.s4p`, `a.h5`, `chan.s2p`, `--net=n.s4p`; negatives `x.7z`, `1.5`, `3c`, `Makefile`, `absent.pý`, `absent.py\n`, `x.4s` | An uppercase ending; a one-letter ending |
| STEADY (30 cases, 6 of them time) | Every member | 9 spaces before `python`; `\x0c`, `\x1d`, `\x1e` mid-line in `steady` |
| Walks × places (modes 311 and 000) | `gate_hash`: under a gate. `walked_files`: top, `tests/`. R1: top, gate, `tests/`, `third_party/` | `files_on_disk` at `third_party/` (dropped by `[:3]`); `walked_files` under a gate or a fetched directory; any walk under a deeper `.git` |
| `not_plain` | Link, hard link, FIFO, socket, chr, blk, dir, regular | — |

**Opens** (mine, from the code; the same rows as the OC6b table, all agree):
- gates/run's own reads, all through `read_bytes` with `lstat`, then `O_NOFOLLOW|O_NONBLOCK`, then `fstat`: lines 159, 179, 335, 352, 383, 411, 524, 702, 1293, 1451, 1565.
- `env/run` 166 and 253: `read_plain`.
- `env/run` 216 and 234: `tar.add`. A FIFO swapped in between the look and the open makes it wait (stated).
- Rows the writer's table lacks: the children's opens (the frame's and budget's imports, unittest discover in the lead's tests and a gate's own tests, a gate's script and modules, `env/inside.py`'s lines 70, 92 and 106). They are guarded only by the clearing before the step (finding 11).

**Figures:**

| Figure | Where | Source | Value redone |
|---|---|---|---|
| line 84 | README 178 | spec/budget.py | **48** (wrong) |
| 300 s | README 212 | `CHILD_LIMIT` in both test files | 300 |
| 10 s | README 215 | `HELD_OPEN_SECONDS` | 10 |
| 137 | README 252 | 128+9 | 137 (asserted by no test) |
| 3.12.15 | README 91 | desktop `python --version` | 3.12.15 |
| 405 files, 0.08 s | README 167 | OC6 run (2026-12-10) | Not redoable exactly; a copy lists 429–434 files today |
| 172 tests, 1483 s, "under 9 s a test" | test_run comment | D1 | 1483/172 = 8.6; my run: 172 tests, 1559 s at load 10.5–11.2 |
| 38 s at load 12 | test_env comment | run 3 of OC6 | My break run of the signal test plus one other: 38 s at load ~11–12 |
| 13 and 3 calls | OC6b B | `bounded(` calls outside its own test | 13, 3 |
| 30 / 6 STEADY | OC6 O | test 1178–1210 | 30, 6 |
| 25 tests | OC6b | run 1 | 25 |
| OC6b line citations | OC6b table | gates/run and env/run | All match the final tree |
| 8 hashes | `gates/parcels.json` | `--hash` in run 1 | All 8 equal (M 4361…, A 01f9…, X 65bb…, D 5a52…, and their pass lines) |

## Not checked

- The `sh -c` command case in a real container.
- A real race between a listing and an open.
- git mode, by a run (read only).
- `--jobs` beyond what the tests do.
- The 405-file and 0.08 s figures.
- The watcher test against the signal break.
- Everything under `rtl/gate/` and the real gates' controls.

Everything above that is marked "shown" was run; the rest was only read.

**Can a process the command starts still put a line into what a reader sees, or make a run pass that should not? Yes, both, by these ways:**
- **Lines a reader sees:** within the gate's own output, which is printed unmarked, it can print lines that read exactly like the command's own (finding 8).
- **Code in other gates:** inside an `env/run` container it can plant code under the writable HOME, which other gates' children then run unseen (finding 1).
- **Unseen changes:** it can change a file whose path begins `build` (finding 2), or write under a deeper `.git` or `.ledger/` (finding 5), and no check names it.
