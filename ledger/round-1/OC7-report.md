Saved by the lead from the one command's writer's last message of 2026-12-11 (saved within minutes of its
arrival, at the time the ledger's entry for it gives), word for word. OC7 is the seventh round of the one
command (gates/run, tests/test_run.py and the top README outside the simulator path's section), on the branch
one-command-2 at 5777a1c, which stands on the seam's 97a6c3e. Read by no verifier when saved. The report's
"&lt;", "&gt;" and "&amp;" are as the message carried them.

# OC7 report: the one command, seventh round

All five items, A to E, are done, and so are TR7's four claims: 1 and 2 mended, 3 stated, 4 checked and found false. On the final commit, `tests/test_run.py` ran whole on aibox: **Ran 177 tests in 1667.410s, OK**. Every break of this round was caught by a FAIL from its test's own assertion.

## Commits

Worktree `OPENPHY-parcels\OC2`, branch `one-command-2`. I merged the seam's tip, **97a6c3e**, first, and every run stands on it. TR7's seam move to 15757c6 was not merged, as you asked. Nothing was pushed.

- **f8e2d1b**: the code for A, B and C, and the tests for A to D.
- **a9b07fb**: the README for A, C and E, and one test moved to its proper class.
- **164a66d**: README lines rewrapped; the text is unchanged.
- **e260b4e**: TR7's claims 1 and 2, with a test and a break for each, and the README sentence.
- **5777a1c**: one test mended (`test_a_gates_hash_covers_every_file_under_it_whatever_its_name` now takes away the `.git` it made before calling `--hash`).

`env/run`, `env/inside.py`, `env/kits.json`, `sim/spice.py`, `tests/test_env.py`, `tests/test_sim.py` and the simulator path's README section were not touched. The ledger entry is appended to `.ledger/round-1/OC2.md` at 04:23:37.

## Limits

I wrote them from the code first, in `scratchpad\oc7\limits.py` (items K1 to K41). The same script finds each quote in the README; line numbers are of the README at 5777a1c.

| # | Limit | Where it ended |
|---|---|---|
| K1 | no `--controls` | stated, 197: "A run without `--controls` runs no control, and can pass." |
| K2 | work not there yet | stated, 198: "work is not there yet is not run: a note says so, and the run can still pass." |
| K3 | the registry and `gates/run` | stated, 199: "(`gates/parcels.json`) and `gates/run` itself are under no hash" |
| K4 | a gate run on a parcel's work | stated, 200–201: "only its verdict and exit / code are read." |
| K5 | R6's masks | stated, 201: "A difference in a kept run that R6 masks" |
| K6a | changed and changed back | stated, 203: "file changed and changed back between two of those is not seen" |
| K6b | changed within a step | stated, 204: "is taken and before the gate's process reads it, and put back after" |
| K7 | processes without the prefix | stated, 204: "What a Python process the command" |
| K8 | an R1 kind written after a clearing | stated, 209: "R1 or the third way refuses that is written after a clearing" |
| K9 | leftovers of those processes | stated, 210: "nor is a process that one of those starts and leaves running" |
| K10 | R2 judges the script only | stated, 213: "loads code by other means (`exec`, `marshal`) is run" |
| K11 | mode and empty directories | stated, 213: "A file's mode and an empty directory are in no hash" |
| K12 | no time limit | stated, 217: "No step of a run has a time limit" |
| K13 | the 10 s limit only where groups hold (WOC6 L6) | added, 219: "Where process groups hold (Linux, Python 3.11 or later)"; and 221–222: "elsewhere the gate's output is read to its end with no limit, so such a process holds the run" |
| K14 | the tests' own leftovers | stated, 227: "waited for, with no limit, so a process they leave that holds it holds the run" |
| K15 | 40 lines shown (WOC6 L8) | added, 228: "only its last 40 lines are shown" |
| K16 | hidden names: not listed, owned, line-checked or compared (WOC6 L9) | added, 241–262, each name one by one at 247–254; 256: "A file so hidden is not listed: it has no owner" |
| K17 | `build/` left out of the comparison (WOC6 L18) | added, 252: "`build/` at the top too, and only it" |
| K18 | other ignore files not obeyed; a tracked but ignored file | added, 231–234: "nor `.git/info/exclude`"; "a file git tracks that the top `.gitignore`'s rules leave out is not listed" |
| K19a | change and change back within a step | stated, 179 |
| K19b | the step named under `--jobs` | stated, 182: "which is the one after which the change was seen, not always the" |
| K20 | gate lines look like the command's (WOC6 L7) | added, 284: "So any line before the last may be a gate's, whatever it says." |
| K21 | signals and SIGSTOP | stated, 278: "or stop it (SIGSTOP), which holds the run" |
| K22 | the command closes itself on Linux only | stated, 273 |
| K23 | not the one command | stated, 288 |
| K24a–c | a terminal; a saved file a parcel can write; a tracer | stated, 285, 286, 287 |
| K25 | the children's plain opens | added, 161: "and the manifests) open files of the tree with plain opens" |
| K26 | a forged unittest summary | stated, 264: "is believed" |
| K27 | names that differ only in case | stated, 268 |
| K28 | environment checked once a run | stated, 269 |
| K29 | binary names, or a NUL near the start | stated, 271 |
| K30 | fetched directories not searched or cleared | stated, 133 |
| K31 | arguments taken for no file | stated, 266 |
| K32 | `--hash` clears the tree | stated, 215 |
| K33 | `OPENPHY_IN_IMAGE=1` | stated, 235 |
| K34 | `tar`'s look-then-open gap | stated, 167–168 |
| K35 | a `setsid` leftover | stated, 291 |
| K36 | R5's lock | stated, 228 |
| K37 | no test makes a device | stated, 230 |
| K38 | a module written under `build/` | stated, 261 |
| K39 | a FIFO put in after the clearing makes a child wait | added, 163 |
| K40 | arguments that name files outside the gate | stated, 95 |
| K41 | a gate that puts the tree's top on `sys.path` | stated, 186 |

**WOC6's items that ended "a finding" or "partly":**
- L6 is K13, L7 is K20, L8 is K15, and L18 is K17 and K38.
- L9 is closed: R1 now refuses a deeper `.git`; what still hides is K16.
- L15 is closed for `git`: it is never run. `python3` found by name in the image is not mine.
- L21 (`env/run` does not bring deletions back) and L29 (the writable HOME) belong to the simulator path's writer.

**Sentences in my OC6 and OC6b reports that say what the command cannot see, hold or close, found in the README by their words:**

| Report sentence | README line |
|---|---|
| OC6 C: a signal can end the run with a code that is not 0 | 278 |
| OC6 C: …or hold it with SIGSTOP | 278 |
| OC6 C: what stays open: a terminal | 285 |
| OC6 C: an output file a parcel can name | 286 |
| OC6 C: `CAP_SYS_PTRACE` | 288 |
| OC6 C: a command that is not the one command | 288 |
| OC6 D: its shell and test runner hold the output | 289 |
| OC6 E.1: the tests are read to the end with no limit | 227 |
| OC6 E.1: a leftover holding the output is a FAIL after 10 s | 221, now with its condition at 219 |
| OC6 E.2: process 1's exit ends the rest | 293 |
| OC6 M3: a leftover outside the group | 291 |
| OC6 I: a change made and undone within one step | 179 |
| OC6 I: files `.gitignore` ignores | 181 |
| OC6 I: the step named under `--jobs` | 182 |
| OC6 I: `spec/budget.py` line 48 | 184 |
| OC6 L: modes and empty directories | 213 |
| OC6 M: no time limit | 217 |
| OC6 N: ignored files are neither listed nor owned | 256 |
| OC6b A: `tar` looks at a file and then opens it | 167 |
| OC6b A: …makes the copy wait | 168 |

The OC6 F sentence ("relied on … for each line of the one command's own") is now replaced by the lead's decision at 280–284.

## A. Files that are listed nowhere

**Decision:** a `.git` below the top is a failure by name. In R1 (`clear_bytecode`), a `.git` below the top, directory or file, is named as one of the things R1 refuses, so a run or `--hash` stops before anything runs.

The listing (`walked_files`):
- passes over the top `.git`, directory or file, and nothing else of that name;
- leaves out a directory the top `.gitignore` names (`name/` or `/name/`) **at the top only**, so `.ledger/` and `build/` are listed below the top;
- leaves out `*.ending` files anywhere, and `__pycache__` anywhere;
- treats a rule of any other shape as a failure by name.

So a `.git` or a `.ledger` below the top is listed, owned, line-checked and compared, and the `.git` is also refused. The README names each hidden name one by one and says what a hidden file can and cannot become (241–262).

**Tests:**
- `SomeGatesAndManyAtOnce.test_a_git_below_the_top_is_a_failure_by_name_and_the_top_one_is_passed_over`: five places, `calib/gate/.git/zz.pyc`, `tests/.git/zz…so`, `tests/.git/__pycache__/zz…pyc`, `sim/.git/zz.py`, and `sim/.git` as a file. The other side is the top `.git/zz.pyc` (no FAIL, exit 3).
- `ThePieces.test_every_listing_is_the_walk_and_hides_only_what_the_top_gitignore_says`:
  - listed: `sim/.git/zz.py`, `zz_unowned/.ledger/zz.py`, `sim/build/zz.txt`, `sim/zz_hidden.py` (named in `sim/.gitignore` and `.git/info/exclude`), `sim/.gitignore`, and `sim/.git` as a file;
  - hidden: `.git/zz_top.py`, `.git/info/exclude`, `.ledger/zz.py`, `build/zz.txt`, `tests/zz.raw`, `sim/zz.log`, `sim/__pycache__/zz.py`, `zz_unowned/__pycache__/zz.cpython-312.pyc`, `sim/zz.pyc`;
  - the comparison names `sim/.git/zz_two.py` as added and `zz_unowned/.ledger/zz.py` as changed;
  - the gate's hash changes with `model/gate/.git/zz.py`;
  - `files_on_disk` lists `third_party/.git/zz.py`;
  - R1 names all three `.git` directories;
  - ten refused rules: `!keep.log`, `/zz_file`, `zz_file`, `a/b/`, `*.py[co]`, `zz*/`, `**/zz/`, `./`, `../`, `zz\x/`;
  - the other side: a comment, a blank, `zz_dir/`, `/zz_top/`, `*.zz`. `zz_dir/a.txt`, `zz_top/a.txt` and `sim/a.zz` are left out; `sim/zz_dir/a.txt` and `sim/zz_top/a.txt` are listed.
- The walk test (`test_every_walk_fails_by_name_on_a_directory_it_cannot_list`) now covers a deeper `.git` in every walk. Its loop over `walks` yields seven pairs: (`model/gate/zz_hid`, gate hash), (`model/gate/.git/zz_hid`, gate hash), (`zz_hid`, list), (`tests/zz_hid`, list), (`sim/.git/zz_hid`, list), (`third_party/zz_hid`, fetched), (`third_party/.git/zz_hid`, fetched). R1's loop yields five places: `zz_hid`, `model/gate/zz_hid`, `tests/zz_hid`, `third_party/zz_hid`, `sim/.git/zz_hid`. Each runs for both modes, 311 and 000. WOC6's W12 (the `[:3]` slice) is gone: every member runs.

**Breaks, all caught:**
- A1 (R1 not refusing a deeper `.git`), by three tests;
- A2 (`.git` passed over at any depth), by two;
- A3 (directory rules applied at every depth, as on the seam), by one;
- A4 (a rule of another shape passed over), by one;
- H1–H5 again, H3 being WOC6's W12.

## B. A registry that crashes the command

Every call in `registry_faults` and `path_in_tree` that can raise on a string the registry gives:

| Call | Input that raised | Now |
|---|---|---|
| `os.lstat(full)` in `path_in_tree` | a NUL (ValueError: embedded null byte) | looked for first: "it holds a NUL, which no file's name can" |
| `os.lstat` | a lone surrogate such as `\ud800` (UnicodeEncodeError) | `os.fsencode` first: "it holds a character that no file's name here can (a lone surrogate)" |
| `os.lstat` | a name of 5000 characters (OSError ENAMETOOLONG); an unsearchable directory (EACCES) | "it cannot be looked at (File name too long)" (any OSError or ValueError) |
| `os.path.isdir`, `os.path.isabs`, `os.path.join`, `re`, `str` methods, `names_a_file` | none raise on any `str` (`isdir` swallows OSError and ValueError) | — |
| `int` | not called in either function | — |

Test: `ThePieces.test_a_registry_string_no_file_can_have_is_a_fault_by_name_never_a_crash`. It runs 3 strings (NUL, 5000 a's, `\ud800`) in 4 fields (the gate, the gate's own script, an argument `--setting=…`, a `kept`): 12 cases. Each must give one fault starting `registry: parcel M`; a crash is a `self.fail`. A whole run with a NUL in a `kept` ends in a FAIL line, exit 1, with no traceback.

Breaks, all caught by the test: B1 (`path_in_tree` as on the seam), B2 (no NUL look), B3 (no surrogate look), B4 (only ValueError caught), and J1 again.

## C. The listing under git

I made the two listings one. `tree_files` is the walk everywhere, and **git is never run**. So no ignore rule but the top `.gitignore`'s is obeyed, and there is no `git` on `PATH` to state as part of the caller's machine. `GIT_AT_START`, `note_the_git` and the old git test are removed. One cost, stated at 233–234: a file git tracks that the top `.gitignore` leaves out is not listed. Today there is none (`git ls-files -ci --exclude-standard` printed nothing).

Test: the listing test above. `subprocess.check_output` is faked to record calls; it must never be asked. Break C1 (git asked when a `.git` is at the top, outside the image) is caught: the listing came back empty and the test named a missing file.

## D. Tests that hold their code

| WOC6 break | Test | Caught by |
|---|---|---|
| W3, the verdict stripped of all white space | `test_the_verdict_and_a_kept_runs_last_line_are_cut_at_a_line_feed_only`, with 7 characters at the end and at the start: `\x0c`, `\xa0`, `\x0b`, `\x85`, `\u2028`, `\u3000`, `\x1c` | `'GATE M: PASSED' != 'GATE M: PASSED\x0c'` |
| W2, the fetched-files check out of `checked_again` | `test_the_end_checks_the_fetched_files_again_by_itself`: no comparison is taken, a fetched file is appended to, `checked_again` is called | the as-fetched FAIL is missing |
| W5, `O_NOFOLLOW` taken out | `test_no_file_but_a_regular_one_is_ever_opened`: `lstat` faked to say "regular", and the name is a link to a regular file, so only the flag can refuse | "it read b'{}\n' through a link" |
| W7, no comparison after a gate's own tests | `TheOneCommand.test_a_file_a_gates_own_tests_write_is_named_after_those_tests` | the FAIL naming the step "after gate M's own tests" is missing |

Root guards: the `skipUnless(not root, Linux)` moved from the helper `within` onto `test_no_file_but_a_regular_one_is_ever_opened`. `test_r1_names_a_file_it_cannot_read_and_a_name_that_is_not_utf8` has its own not-root guard. Earlier breaks re-run on the changed lines and tests: F1, F2, K1, O2, I, J1, O3, all caught.

## E. Text made true

- **Trust:** only the last line and the exit code are the command's beyond doubt, and any line before the last may be a gate's, whatever it says (280–284).
- **The 10 s limit** holds only where process groups hold (Linux, Python 3.11 or later); elsewhere a leftover holds the run (219–222). This is also TR7's claim 3.
- **40 lines:** only the last 40 lines of a failing test run are shown (227–228).
- **The children's plain opens** (tests, gates, the frame's and budget's children, `env/inside.py`) are guarded only by the clearing (158–163).

## TR7's claims

1. **True on 97a6c3e:** `main` called `tree_files()` unguarded. Now `guard("the tree's list", tree_files)` is used, and on failure the run prints `N FAILED` and returns 1. Test `TheOneCommand.test_a_listing_that_fails_after_the_first_clearing_is_a_fail_line_not_a_traceback`. Break T1 is caught; the output showed a traceback.
2. **True.** I mended it rather than only stating it: `tree_unchanged("after the start's checks (the frame's and the budget's children)")` now runs after `check_registry`, and the README says so at 174–176. Test `TheOneCommand.test_a_file_the_start_checks_children_write_is_named_after_them`: an appended `spec/budget.py` writes a file. Break T2 is caught.
3. **True.** It was not stated before; it is stated now (E above).
4. **False.** `"must is %r"` is reached and held by `test_a_control_whose_must_is_no_word_is_named` (`must: None`), which passed in run 4. It stays.

**Lines of `gates/run` that print, refuse or return, changed this round** (old, then new):
- Removed: `"the tree's .git is not the one that was there when the run began, so git is not asked to list the tree"`.
- Removed: `OSError("the tree is inside another repository")`.
- New: `".gitignore has the rule '%s', which is not one this command reads ('name/', '/name/' or '*.ending'), so the tree is not listed"`.
- New in `path_in_tree`: `"it holds a NUL, which no file's name can"`, `"it holds a character that no file's name here can (a lone surrogate)"`, `"it cannot be looked at (%s)"`.
- New in R1: `"a .git below the tree's top; only the tree's own .git, at its top, is passed over, and nothing in this tree has another"`.
- New in `main`: the listing's failure is printed as `FAIL  the tree's list: …`, then `""`, `"%d FAILED"` and return 1. Before, it was a traceback.
- New step name in the comparison's FAIL: `after the start's checks (the frame's and the budget's children): …`.

## Figures in changed README lines (made by `figures.py` from the lines that differ from 97a6c3e)

| Figure | Line | Source | Redone |
|---|---|---|---|
| 3.11 | 219 | `GROUPS = … sys.version_info >= (3, 11)` | 3.11 |
| 10 s | 221 | `HELD_OPEN_SECONDS = 10` | 10 |
| 40 | 228 | `behind_a_mark(text, last=40)` | 40 |
| "1" in R1, "5" in R5, "0" in `(0 notes)` | 162, 247, 228, 284 | names, and an example line | — |
| 3, 3.12 | 301 | unchanged words on a changed line | as before |

## Runs

All runs were on aibox through the start gate. Times are desktop `date` (-0700); the container prints CET.

| Run | Start / end | Booking | Commit and contents | Load | Last lines |
|---|---|---|---|---|---|
| 1 | 03:13:20 / 03:17:00 | B1302, released 03:17:08 | f8e2d1b: `--hash`, breaks | 6.43 at start, 9.30 at end | Every break caught by a FAIL; 3 aimed tests errored because I gave the wrong class (fixed in a9b07fb) |
| 2 | 03:17:41 / stopped 03:21:17 | B1304 | a9b07fb | — | I stopped it by its task id when TR7's claims came. Its output did not come back. |
| 3 | after 03:21:17 / 03:54:10 | B1304 | e260b4e: `--hash`, all breaks, `test_run` whole | 8.41 at start, 11.52 at end | Every break caught by its test's FAIL. `test_run`: `Ran 177 tests in 1688.910s`, `FAILED (failures=37, errors=1)`. 35 failures and both `--jobs` count failures came from my run script left at the copy's top, unowned (`FAIL  registry: run3.sh is under no parcel`). The 1 error was my fault in the hash-coverage test, mended in 5777a1c. |
| 4 | 03:54:59 / 04:23:22 | B1317, released 04:23:26 | 5777a1c (the run script given a `.log` name) | 11.72 at start, 7.52 at end | `--hash` exit 0; `tests/test_run.py` `Ran 177 tests in 1667.410s`, `OK` |

Run 4's `--hash` printed:
- M `4361fabd…22ff`
- A `01f98f9b…e063`
- X `65bbb3bd…6969`
- D `5a52644b…25a0`
- as_fetched `c20015a2…3a3b`

## Where the brief did not fit the code

- C asks me to state that `git` is found by name on `PATH`. There is nothing to state: git is no longer run.
- A's "listed and compared as any directory" and "a failure by name" are both true of a deeper `.git` now: it is listed and compared between steps, and R1 refuses it at the next clearing.
- A leftover `until`/`sleep` shell of mine from OC6b was still running on the desktop when this round began. I stopped it by its id at the start.

## Not verified

- Whether run 2's remote process was ended. I stopped the local client; `env/run`'s watcher should end the command, but I did not look.
- `tests/test_env.py`: not run (not mine this round).
- A whole run of the one command with controls (yours).
- A real race between a listing and an open.
- WOC6's findings 1 and 6's signal break: with the simulator path's writer.

## For the lead only

The four places read in my tree at 97a6c3e (after the merge, before my changes):
- `gates/run` 1563 is `if rel.split("/")[0] == "build":`.
- `README.md` 178 is "`spec/budget.py` (its line 48)".
- `README.md` 252 holds ", or stop it (SIGSTOP), which holds the run" after "(137 for SIGKILL), whatever it printed last".
- `tests/test_run.py` 3245 is `for rel, what, call in walks:`, with no slice.

All four read as I wrote them, and still do at 5777a1c: the `build` line now stands at 1557, the README's at 184 and 278.
