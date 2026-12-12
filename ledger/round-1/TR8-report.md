Saved by the lead from TR8's last message of 2026-12-11 (its final notice; saved at the time the ledger's
entry for it gives), word for word. TR8 is the eighth round of the refusal tests (tests/test_refusals_*.py,
tests/fixtures/refusals/; worktree TR3, branch tests-refusals-4, final commit 56194cb on the seam's
a0c5959): the list of removals re-quoted against the one command's seventh round and the simulator
path's merge. A claim, not evidence: nothing in it has been run or read against the tree by the lead yet.
The report's "&lt;", "&gt;" and "&amp;" are as the message carried them.

# TR8 report: the refusal tests against the one command's seventh round and the simulator path

The list now matches the merged code, and every test of mine passes on it. One test of another writer's failed in the run of the whole `tests/`: `tests.test_run.SomeGatesAndManyAtOnce.test_a_compiled_file_written_again_and_again_during_a_run_is_never_read`. It is listed in section C, first list, item 1.

## Commits and the seam

Worktree `C:\Users\logan\source\repos\OpenPHY-parcels\TR3`, branch `tests-refusals-4`. `git merge seam-5` gave a fast-forward to **a0c5959**, and all my runs stand on a0c5959 or on my commits after it. No push.

- **a0ad9be:** the list re-quoted.
  - env/inside.py is the eighth file.
  - The maps `tr8-names-for.json` and `tr8-plan-names-for.json`.
  - The `.gitignore` test, the eight-files harness test, breaks B47–B50, F13 and F14.
  - tr7-names-for.json removed.
- **f5e0f52:** the refusals README (eight files; items 27–32; items 1, 15, 21 and 26 changed) and mutate.py's head.
  - The maps now also name the `.gitignore` test, which raised them to 103 and 159 entries.
  - tr7-plan-names-for.json removed.
- **56194cb (final):** README item 14, one sentence. It differs from run F's f5e0f52 in the refusals README only.

**The untracked file:** I moved `tests/tr7_run.sh` to my scratch directory before any run. The run script now lives there too, as `tr8_run.sh`, given as `sh -c "$(cat …)"`. No untracked file stood in the tree, so I did not see what the one command says of one.

## Limits, written first (`scratchpad\TR3\tr8-limits-first.md`), and where each ended

README line numbers are of 56194cb.

| # | Limit | Ended |
|---|---|---|
| N1 | Unit: a file of FILES. | Stated, 20: "Only the eight files of FILES are searched" |
| N1a | Same harm: a refusal in data the code reads. | Stated, 128: "Nothing in the list removes a value of data the code reads" |
| N1b | Same harm: a refusal in a file the eight start or import. | Stated, 20 (same words) |
| N1c | Same harm: a refusal in a test helper. | Stated, 20 (same words) |
| N2 | Unit: one text change. | Stated, 65: "Each removal takes out one statement or one text" |
| N2a | Same harm: two refusals each holding the other. | Stated, 65: "a refusal held twice (a second guard) is shown by neither" |
| N2b | Same harm: a refusal loosened, not taken out. | Added, 66: "A refusal loosened and not taken out (a bound moved by one" |
| N3 | Unit: a dotted test name. | Stated, 79: "The tests named for a by-hand removal in a `--names-for` file" |
| N3a | Same harm: a named test that is skipped where the run is. | Added, 142: "A test that a map names, or that a removal's module holds, and that is skipped" |
| N3b | Same harm: one subTest member hiding another. | Added, 143: "one member of a loop of subtests that fails is reported as the test's failure" |
| N4 | Unit: a `return N` in EXIT_CODE_FUNCTIONS. | Stated, 91: "The exit-code rule (EXIT_CODE_FUNCTIONS) takes `return N`" |
| N4a | Same harm: `sys.exit(N)`. | Added, 94: "A `sys.exit(N)` is no `return` and is not taken by the rule" |
| N4b | Same harm: a name that holds a code. | Stated, 93: "env/run's `return NOT_HERE` in docker (a name, not a number" |
| N4c | Same harm: an exception out of main. | Added, 96: "a code that leaves main by an exception (a traceback, exit 1)" |
| N5 | Unit: a top-level entry of the temporary directory. | Added, 146: "The temporary directory's check of a refusal run lists the directory's top entries" |
| N5a | Same harm: a file inside an entry already there. | Added, 147: "a file left inside an entry that was there before" |
| N5b | Same harm: a file outside the temporary directory. | Added, 148: "or left outside it (under the copy's build/, in the home directory)" |
| N6 | 13 removals with no test found. | Added, 121: "The removals of the one command's seventh round and the simulator path (TR8" |
| N7 | The `.gitignore` test's five cases. | Added, 137: "The test of a .gitignore rule the command does not read" |
| N8 | Copies leave out `.git` at every depth. | Added, 132: "The copies the refusal tests and `mutate.py` make leave out .git at every depth" |

**TR7's 26 items, checked again at their new lines** (each still says what it said, except where noted):
- 1 → 20 "Only the eight files" (changed from seven).
- 2 → 24 "A removal that cannot change".
- 3 → 30 "Under a removal only the test modules".
- 4 → 34 "A removal in LIMITED runs only".
- 5 → 36 "Outside CENTRAL, any test".
- 6 → 38 "A removal that only makes the tests slow".
- 7 → 41 "The unbroken run is made twice".
- 8 → 44 "A test that passed on the unbroken tree and skips".
- 9 → 46 "The tree hash covers".
- 10 → 49 "The machine line names".
- 11 → 51 "A by-hand removal is tied to the words".
- 12 → 53 "Each worker makes one copy".
- 13 → 57 "The runner is started with `-I -B`".
- 14 → 65 "Each removal takes out one statement".
- 15 → 68 "`breaks.py` breaks `mutate.py`" (now also "three lines of env/run and gates/run").
- 16 → 70 "In tests/test_refusals_run.py the copy's registry".
- 17 → 77 "In tests/test_refusals_env.py a warning".
- 18 → 80 "The tests named for a by-hand removal".
- 19 → 82 "The fixture of tests/test_refusals_run.py runs".
- 20 → 85 "Compiled files are cleared twice".
- 21 → 91 "The exit-code rule".
- 22 → 98 "A `--names-for` map is keyed".
- 23 → 102 "A by-hand removal's name says".
- 24 → 105 "The counts of a run are of the machine".
- 25 → 108 "`list` prints, beside each file's removals".
- 26 → 110 "The removals of the one command's sixth round" (rev-parse marked gone).

## A

**A.1 (merge, then list, harness, refusal modules, whole).** I named the causes before changing anything.
- **Run A on a0c5959, untouched:** list "645 removals, 638 distinct texts … none refused", with 7 MANUAL entries NOT APPLIED. In each, a quote had moved or its refusal was gone:
  - Quotes that moved: main's closing (`note_the_git()` gone), path_in_tree's missing path (the new `except` follows it) and clear_bytecode's top `.git` (now `if at_top:`).
  - Refusals gone with git: four tree_files entries.
  - The harness had 1 failure: `TheList.test_the_list_as_it_stands_has_no_text_twice_no_entry_that_does_not_apply_and_each_central_entry_once`, for those 7. The refusal modules had the same single failure.
  - No other test of mine rested on git listing the tree, on `.git` or `.gitignore` in a copy, on the image's shell, on where Python is found, or on the start-up file.
- **Runs C and F:** list "755 removals, 755 distinct texts, 56 central, 0 not refusals; none refused", manual not applying 0. Harness 61 OK. Refusal modules 313 OK.

**A.2 (my own script over the diff).** `scratchpad\TR3\tr8-printed.py` over `git diff 97a6c3e a0c5959` found every added line that prints, refuses, raises or returns:

| File | Added lines |
|---|---|
| gates/run | 7 |
| sim/spice.py | 25 |
| env/run | 6 |
| env/inside.py | 27 |

A survey subagent (`tr8-survey.py`, checker `tr8-chk.py`: "problems: 0") read the diff itself for conditions, assignments and members that the pattern misses. Result:
- **3 re-quoted** (names kept).
- **4 gone**, each with what does its work now:
  - "tree_files: git is not asked inside the image", "…where there was no .git when the run began", "…git ls-files … core.fsmonitor off", "…git rev-parse … core.fsmonitor off".
  - git is never run now. `walked_files` (L283–297) lists the tree everywhere, with the top `.gitignore` read in three shapes (`ignore_rules`, L179–201). The top `.git` is passed over by name (L291, L293); a `.git` below the top is named by R1 (H384).
  - Held by `P.test_every_listing_is_the_walk_and_hides_only_what_the_top_gitignore_says`.
- **111 new:**

| File | New entries | Test found | None found |
|---|---|---|---|
| gates/run | 12 | 12 | 0 |
| env/run | 15 | 15 | 0 |
| sim/spice.py | 47 | 42 | 5 |
| env/inside.py | 37 | 29 | 8 |

- **Plus automatic ones:** AR199 (the `.gitignore` raise), AR1809, and AI193/AI221/AI277.
- **Removal runs:** run C's `--names-for tr8-names-for.json` gave "101 of 101 caught". Run F's map of 103 (with the `.gitignore` test added to AR199, AR1809 and the ignore_rules directory entry) gave "103 of 103 caught".

The reports beside my list (`tr8-reports.txt`):
- **OC7's list:** 2 gone and 7 new lines. Every one is in my list:
  - AR199
  - H385, H386, H387 (the path_in_tree words)
  - H384 (the `.git` below the top)
  - H388 (the guard)
  - H389 (`tree_unchanged("after the start's checks …")`)
- **What OC7's list lacks that mine has:** the walk's conditions (the top `.git` directory and file, the directory-rule shape), the `print("")` and `"%d FAILED"` lines after the guard as separate lines, and its `return 1` (AR1809).
- **What mine lacks that OC7's has:** nothing.
- **SP1cd's report** has no list of refusals; its quotes found in the code are 15 texts. Of these, `--entrypoint` (H404), the write-line pattern (H426–H428) and `if script is None` (H273) are in the list. The rest are not refusals: paths, `OMP_THREAD_LIMIT`, `import shutil`.
  - Its "env-run: no command was given; nothing was run" (env/run:106) is words, held by the test. The exit beside it is H "TIED: an empty command is refused with 127 before anything is started".
- **What my list has that SP1cd's report does not:** 64 added lines it quotes nowhere, among them all of env/inside.py's faults and sim/spice.py's directory checks.

**A.3 (env/inside.py).**
- **Count of its refusals:** 21 lines by my script's narrow pattern (raise, append, exit, return N > 0) and 45 by the wide one. The subagent's reading of each fault, raise and code gives 32.
- All three counts are under fifty, so the file is added to FILES with:
  - prefix "I";
  - `EXIT_CODE_FUNCTIONS["env/inside.py"] = ("main",)`;
  - tests `tests.test_env` and `tests.test_refusals_env`;
  - 37 MANUAL entries plus 3 automatic.
- The 8 with no test found are named in README item 27.
- Held by `TheList.test_the_files_searched_are_the_eight_each_with_its_letter_its_tests_and_a_removal` (test_refusals_harness.py:594) and by breaks B47–B50.

**A.4 (copies, with git gone).**
- **How copies are made:** both the tests' copies and `mutate.py`'s workers use `shutil.copytree` with SKIP. That leaves out `.git` at every depth, `.ledger`, `build`, compiled files, `*.raw` and `*.log`, and keeps the top `.gitignore`.
- **What the one command reads of it:** the copy's `.gitignore` has 5 rules (`.ledger/`, `__pycache__/`, `*.pyc`, `*.raw`, `*.log`), all of shapes the command reads.
- **No copy of mine holds a `.git` below its top** (README item 29).
- **Did any test pass only because git listed or hid something?** None: copies had no `.git` before OC7, so the walk was already in use. The one test that made an outer repository (`test_a_file_in_a_tree_that_sits_inside_another_repository_is_found_by_walking_not_by_git`) still passes.
- **New test:** `Refusals.test_a_gitignore_rule_of_a_shape_the_command_does_not_read_fails_the_tree_list_by_name` (test_refusals_run.py:775). It expects the FAIL by name, no `ok    line endings`, and an ending of "\n\n1 FAILED".
  - Breaks F13 (the rule passed over) and F14 (the failed list not ending the run) are caught by it.
  - It is also on AR199 and AR1809, both caught in run F.

**A.5 (my last round's section D, in the merged code):**
1. **The tree's list unguarded:** mended. gates/run:1805 `files = guard("the tree's list", tree_files)`, then 1806–1809 print "", "%d FAILED" and return 1.
   - Held by `tests.test_run.TheOneCommand.test_a_listing_that_fails_after_the_first_clearing_is_a_fail_line_not_a_traceback` and by my `.gitignore` test.
   - Removals H388 and AR1809, both caught; break F14 caught.
2. **The bytes taken before the start checks' children run:** mended. gates/run:1820 `tree_unchanged("after the start's checks (the frame's and the budget's children)")`.
   - Held by `TheOneCommand.test_a_file_the_start_checks_children_write_is_named_after_them`; H389 caught.
3. **`reader.join(None)` where GROUPS is false:** stated, not changed. gates/run:1074 `reader.join(HELD_OPEN_SECONDS if GROUPS else None)`.
   - Stated in the top README at 219–222 ("Where process groups hold (Linux, Python 3.11 or later)"). No test holds it.
4. **"must is %r":** OC7 calls my claim false. gates/run:691 is reachable and held by `test_a_control_whose_must_is_no_word_is_named` (test_run.py:3102).
5. **env/run TIED `Popen([])`:** mended. env/run:105–107 (`if not argv:` … `sys.exit(127)`) now comes before `Popen` (line 109).
   - Held by `tests.test_env.Tied.test_no_command_at_all_gives_127_and_says_so` (Linux); its removal was caught in run C.

**A.6 (what was unverified last round).**
- a7dc045 and 15757c6 are covered by run F's whole `tests/` on f5e0f52.
- **README item 26's 31 removals with no test:** 30 still stand by name. "tree_files: git rev-parse is asked with core.fsmonitor off" is gone.
- **The 39 outside TR7's plan map:** my rebuilt count by name is 40, and 39 still stand (the same rev-parse entry is gone). Of the 39:
  - 30 are item 26's.
  - 9 are TR7's renamed entries, each with a test by its comment: python_child, stop_the_walk, five command_faults, under_gate, run_one.
  - None is in tr8's plan map.
- The full lists by name are in `scratchpad\TR3\tr8-left.txt`.

## B. The plan map

- **The old map:** `mutate.py run --workers 1 --names-for tests/fixtures/refusals/tr7-plan-names-for.json` on the merged tree (run C) gave exit 2: "… names 'gates/run:1020 fail  fail("environment: not as pinned, …', which is no removal's name; nothing was started". No record was written. The file is now removed.
- **Its successor:** `tests/fixtures/refusals/tr8-plan-names-for.json`, checked by `names_for_map` (None, no refusal). Not run.
  - **159 removals:** this round's 103 with a test, plus every CENTRAL removal on CENTRAL's own tests.
  - **By file:** spec/profile.py 7, gates/run 57, spec/budget.py 9, env/run 15, sim/spice.py 42, env/inside.py 29.
  - **97 distinct tests.**
- **The command:**
  `python3 -I -B tests/fixtures/refusals/mutate.py run --workers 1 --with-gates-run --names-for tests/fixtures/refusals/tr8-plan-names-for.json --out build/tr8/plan-names-for.txt`
  (in the image, from the tree's root).
- **Estimate:** 10–20 minutes. Its 103 non-central entries took 2 min 19 s in run F. The 56 CENTRAL removals add test_run's slower tests, which took 732 s for 57 in TR7.
- **What it shows:** whether each named test fails under its removal.
- **What it does not show:** whether another test would catch it (README item 18), and anything about the 13 removals with no test.

## Table of case lists

| Test | Loop | Members, each named | Code's rule | Members with no case |
|---|---|---|---|---|
| `test_a_gitignore_rule_of_a_shape_the_command_does_not_read_fails_the_tree_list_by_name` | `for rule in (...)` | `"!zz.txt"` (a '!'), `"docs/zz/"` (a '/' inside), `"zz*.txt"` ('*' not at the front of an ending), `"**/zz/"` ('**' path), `"z?/"` (a '?') | `IGNORE_DIRECTORY` `\A/?([^/*?\[\]!\\]+)/\Z`, `IGNORE_ENDING` `\A\*(\.[^/*?\[\]!\\]+)\Z`, and '.'/'..' as a name refused | '[', ']', backslash, `./`, `../` (README item 30; tests.test_run's listing test has `./`, `../`, `zz\x/`, `*.py[co]`) |
| `test_the_files_searched_are_the_eight_each_with_its_letter_its_tests_and_a_removal` | `eight`, one equality each | spec/profile.py, spec/extractors.py, gates/run, sim/spice.py, env/run, spec/budget.py, spec/pad.py, env/inside.py, against FILES, PREFIX, TEST_FILES, NEW_FILES and by_file | FILES | none |
| `test_every_return_of_an_exit_code_…` (changed) | `expected.items()` | gates/run main; env/run main, on_host, docker; spec/budget.py main; env/inside.py main | EXIT_CODE_FUNCTIONS | none |

## Figures

Script `scratchpad\TR3\tr8-figures.py` (every run of digits in the prose this round added): **211 figures**. Of these, 128 are the `# L<n>` line numbers of the new entries' comments. `tr8-figcheck.py` redid them: **111 entries, all agree**; the 128 count the TR8 header's and the gone comments' figures too. The table below has **38 rows**. The rest are labels (TR7, TR8, F12, F13, F14, OC7, R1, R2, SP1c, a0c5959's digits, item numbers 1 and 27–32), which are names, not values.

| Place | Figure | Source | Redone |
|---|---|---|---|
| README 20; mutate.py:1 | eight | FILES | 8 (harness test asserts) |
| README 68 | three lines | F12, F13, F14 | 3 |
| README 91–96 | 125, 127, 126, exit 1 | env/run:102, 107; TIED's 127-or-126 | as in the code |
| README 93 | `return 1` ×3 | remove_quietly | unchanged text |
| README 121–126 | six faults; Thirteen | MANUAL none-found comments | 6; 13 |
| README 133 | three shapes | ignore_rules' regexes | 3 |
| README 137 | five rules | the test's loop | 5 |
| mutate.py:36 | returns 1 | env/inside.py:221, 277 | 1 |
| mutate.py:1207 | L280 | `return walked_files()` | 280 |
| mutate.py:1208 | L283–297, L179–201 | walked_files, ignore_rules | 283–297, 179–201 |
| mutate.py:1215 | L291, L293 | the walk's two conditions | 291, 293 |
| mutate.py:1494 | 5000 | test_run `'a' * 5000` | found once |
| mutate.py:1510 | 127 | test name | yes |
| mutate.py:1745 | 700 | test_sim test name | found |
| mutate.py:1876 | (1) / (3) | test_env "NOT AS PINNED (3)" | (3) found |
| mutate.py:1694 | 8/… | test_sim's extra.lib | found |
| mutate.py:1862 | ro2 | IC test | name |
| test_refusals_harness:594 | eight, A.3 | as above | 8 |
| test_refusals_run:776 | five, three shapes | as above | 5, 3 |

## Runs (desktop times from `date`)

| Run | Booking | Start | End | On |
|---|---|---|---|---|
| A | B1326 | 04:41:20 | 04:54:07 | a0c5959 |
| C | B1334 | 05:01:01 | 05:24:31 | a0ad9be |
| F | B1347 | 05:25:00 | 06:09:46 | f5e0f52 |

Each was released at its end. All dates are 2026-12-11, -0700.

**Run A:**
- List: "645 removals, 638 distinct texts … none refused", manual not applying 7.
- Harness: "Ran 60 tests in 19.462s", "FAILED (failures=1)".
- Refusal modules: "Ran 311 tests in 738.697s", "FAILED (failures=1)".
- Temporary directory: 1 to 1.

**Run C:**
- List: "755 removals, 755 distinct texts, 56 central, 0 not refusals; none refused", 0.
- Harness: "Ran 61 tests in 34.731s", "OK".
- Old plan map: exit 2, as in B.
- Refusal modules: "Ran 313 tests in 825.675s", "OK"; temporary directory 1 to 1.
- Breaks: "75 of 75 breaks caught by the tests named for them".
- `--names-for`: "101 of 101 caught".

**Run F:**
- List: as C.
- Harness: "Ran 61 tests in 29.832s" and "Ran 61 tests in 32.018s", both OK, names the same.
- `--names-for`: "103 of 103 caught".
- Whole of `tests/`:
  - "Ran 880 tests in 2477.960s", "FAILED (failures=1, skipped=2)". The failing test is section C, first list, item 1.
  - The two skips: the real-container test, and parcel A's profile not written.
  - Temporary directory: 2 to 23 entries (3 `sb-check-*`, the rest `tmp*`). The refusal modules left none in run C, so these are other modules'.

The final commit 56194cb differs from f5e0f52 by one README sentence only.

## C. For the other writers

**For the one command's writer (gates/run):**
1. **A test of yours failed in run F.** `tests.test_run.SomeGatesAndManyAtOnce.test_a_compiled_file_written_again_and_again_during_a_run_is_never_read` (test_run.py:2250, via `judged_from_source` at :2226). The command printed "FAIL  gates: compiled files could not be cleared: /tmp/openphy-run-…/tree/tests/__pycache__: Is a directory" (raised at gates/run:1245) in place of "ok    gate M, control 'fail 0': not passed, as it must".
   - The input: the whole of `tests/` in the image on aibox at load 31.
   - It looks like `clear_bytecode` racing the test's forger, which re-creates `tests/__pycache__` while the clearing removes it, so an unlink meets a directory.
   - Either the clearing takes a name that turned into a directory between its look and its remove as a failure, or the test's expectation does not allow for that. I did not reproduce it alone.
2. **Nothing else found** in gates/run.

**For the simulator path's writer (env/inside.py, sim/spice.py):**
1. **env/inside.py:114–120, `python_faults`:** the probe's last line is unpacked into four, and only OSError, TimeoutExpired, ValueError, SyntaxError and IndexError are caught. If the last line is a literal that is not iterable (`None` or `5`, printed at exit by a `.pth` or a sitecustomize of the image), the unpacking raises TypeError. `env/inside.py check` then ends in a traceback (exit 1) instead of "could not say its search path". Found by reading; not run.
2. **env/inside.py:49 and sim/spice.py:95, `can_write`:** when `os.access` says no, it calls `os.geteuid()`, which does not exist off POSIX. `writer_of` then raises AttributeError on Windows for any path the user cannot write. The image is Linux, and the tests skip off it.
3. **Tests with none found** (for the writer, not faults): 13 removals no test holds (README item 27). Among them are sim/spice.py's O_EXCL/O_NOFOLLOW in write_new and copy_new, strays' "missing", and env/inside.py main's six older faults.

## Lines my tests and my list quote word for word

- **Exact quotes by MANUAL:** 299 in gates/run, 37 in env/run, 37 in env/inside.py and 51 in sim/spice.py. Each is checked at every `list` (NOT APPLIED when a quote moves).
- **gates/run, in my tests' strings:**
  - "part run (the tests were not run): no pass given"
  - "python -I gates/run [--no-tests] [--gate-tests]"
  - "python -I gates/run --controls[=ID[,ID...]] [--jobs N] [--no-tests] [--gate-tests]"
  - "python -I gates/run --hash"
  - "rate test vectors not yet due"
  - "is not the file that was fetched"
  - The new test's ".gitignore has the rule '%s', which is not one this command reads ('name/', '/name/' or '*.ending'), so the tree is not listed", with "FAIL  the tree's list: " before it and "1 FAILED" after.
  - "ok    line endings", "ok    spec/rates.json"
  - "FAIL  registry: zzz/a.txt is under no parcel's directories and not the lead's"
- **env/run:**
  - "Run a command inside the pinned tool image"
  - "env/run: Docker does not have "
  - "env/run: refused '%s' from the other machine: not a plain file inside the tree"
- **env/inside.py and sim/spice.py:** through MANUAL only.

## Unverified

- The lead's plan map run (B).
- The one failure above, which I did not run alone.
- Section C's two env/inside.py items, which were read and not run.
- The 13 none-found removals.
- 56194cb's one README sentence, which no run covers; no test reads that README.
- One slip: an empty Python here-document was started by mistake while I looked for a script; it read nothing and ended.

The ledger entry is appended to `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\TR3.md` (06:10:30). Scratch work is in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\TR3\` (tr8-*.py, tr8-*.txt, tr8-A/C/F.console.txt).
