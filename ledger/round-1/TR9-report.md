Saved by the lead from TR9's last message of 2026-12-11 (its final notice; saved at the time the ledger's
entry for it gives), word for word. TR9 is the writer of the refusal tests in their round against the one
command's eighth round and the simulator path's mend round (branch tests-refusals-4, final commit f90ca20,
on the seam at 99b3106). A claim, not evidence: none of its runs has been redone by the lead. The report's
"&lt;", "&gt;" and "&amp;" are as the message carried them.

# TR9 report: the refusal tests against the one command's eighth round

The list now matches the final seam 99b3106 and every run's last word is clean. The whole of `tests/` passed on bf7661a: "Ran 909 tests in 2030.599s", "OK (skipped=2)". The test that failed in my TR8 run F passed in both whole runs of this round. One removal of each part survived its run and is now marked "none found", and `breaks.py` leaves temporary directories behind.

## Commits and the seam commits

Branch `tests-refusals-4`, worktree `C:\Users\logan\source\repos\OpenPHY-parcels\TR3`. No push. The final commit is **f90ca20**.

| Commit | Seam under it | What |
|---|---|---|
| (merge of 4c643c0) | 4c643c0 | OC8, fast-forward from 56194cb |
| 87bdbdf | 4c643c0 | `read_json`'s regular-file read quoted again; 11 entries by hand; the `.gitignore` test given 3 rules with white space, a NUL and a byte that is not UTF-8 |
| 52b6051 | 4c643c0 | Entry for the guard on the rules (L1889); H388 marked "none found"; F13 quoted again inside `read_rule`; README items 21, 22, 30, 33–36 |
| cc57752 | 4c643c0 | Maps made by run F (120 and 176 removals); the two tr8 maps removed |
| 336a9df | 99b3106 | Merge of SP1e |
| e3aeedd | 99b3106 | 16 entries quoted again, 65 new; 334 `# L<n>` brought up to date; TR8's 13 "none found" given SP1e's tests in the map; maps for 99b3106; README 27, 37–39 |
| cddd61b | 99b3106 | The eight-files harness test takes env/inside.py's automatic removals by kind, not by line |
| bf7661a | 99b3106 | probe_faults' SyntaxError entry marked "none found" and taken out of the maps; README 37, 40 |
| f90ca20 | 99b3106 | README items 31–40 put in order (moved whole; a script checked that no word changed) |

## Runs

Desktop times from `date`, 2026-12-11, -0700. Each booking was released at its end.

| Run | Booking | Start | End | Commit (seam) |
|---|---|---|---|---|
| A | B1377 | 07:02:30 | 07:13:31 | 4c643c0 untouched |
| B | B1380 | 07:17:30 | 07:36:35 | 87bdbdf (4c643c0) |
| F | B1385 | 07:38:45 | 08:25:53 | 52b6051 (4c643c0) |
| G | B1402 | 08:40:00 | 08:52:53 | e3aeedd (99b3106) |
| G2 | B1407 | 08:53:41 | 09:16:34 | cddd61b (99b3106) |
| W | B1411 | 09:17:20 | 09:51:17 | bf7661a (99b3106) |

**Run A** (on 4c643c0 untouched):
- List: "760 removals, 759 distinct texts … none refused", "manual not applying: 1". The one is `read_json: a JSON file is read only as a regular file` (H317), whose line now carries `object_pairs_hook=once`.
- Harness: "Ran 61 tests", "FAILED (failures=1)". The failure is `TheList.test_the_list_as_it_stands_…`, for that one entry.
- Refusal modules: "Ran 313 tests in 628.560s", the same one failure.
- No test of mine rested on anything else OC8 changed.

**Run B:**
- List: "771 removals, 771 distinct texts", 0 not applying.
- Harness: 61 OK. Refusal modules: 313 OK.
- Breaks: "74 of 75". F13 was NOT APPLIED because OC8 moved the shape's raise into `read_rule`.
- `--names-for`: "119 of 120 caught". H388 SURVIVED.

**Run F:**
- List: 772. Figures: 85. Maps: 120 and 176, checked. Harness: 61 OK.
- Breaks: "75 of 75". `--names-for`: "120 of 120 caught".
- Whole `tests/`: "Ran 888 tests in 2283.349s", "OK (skipped=2)", at load 7.48.
- These results stand for 4c643c0. Its figure count (85) and its maps are replaced by the later ones below.

**Run G:**
- My eight-files test failed: env/inside.py's automatic ids AI193, AI221 and AI277 had moved with SP1e.
- Breaks and `--names-for` therefore stopped at "NOT CLEAN". Mended in cddd61b.

**Run G2:**
- List: "840 removals, 840 distinct texts, 56 central, 0 not refusals; none refused", 0 not applying.
- Harness: "Ran 61 tests in 29.288s", OK.
- Refusal modules: "Ran 313 tests in 612.667s", OK. Temporary directory 1 → 1.
- Breaks: "75 of 75 breaks caught by the tests named for them". Temporary directory 1 → 23 (README item 40).
- `--names-for`: "187 of 188 caught". "SURVIVED H544 probe_faults: a line that is not a literal is a fault by name (SyntaxError)".

**Run W:**
- List: 840.
- Whole `tests/`: "Ran 909 tests in 2030.599s", "OK (skipped=2)". The skips are the real-container test and parcel A's profile.
- Load 3.32 at the start. Temporary directory 1 → 22.
- f90ca20 differs from bf7661a only in the order of the refusals README's items.

## Point 2: OC8's refusals in my list

**My survey.** A script ran in run A over the new side of `git diff 56194cb 4c643c0 -- gates/run`. It found 58 lines that print, refuse, raise, exit, return or decide (`build/tr9/printed-a.txt`). I also read the diff whole. Result:

- **Automatic:**
  - AR175: a key given twice.
  - AR217: not UTF-8.
  - AR224: a NUL.
  - AR236: the rule's shape, moved from AR199.
  - AR1315: a name that changes kind three times.
  - AR1661: the top `.git`'s kind changed.
  - AR1897: the guard's `return 1`, moved from AR1809.
- **Re-quoted:** H317.
- **By hand (12):**
  - start without `-I`;
  - start with a prefix;
  - start's `sys.exit(2)`;
  - `read_json`'s hook;
  - `read_rule`'s printable or white-space name;
  - `tree_files`' use of `RULES_AT_START`;
  - main's keeping of `RULES_AT_START`;
  - main's guard on the rules (L1889);
  - R1's top `.git` kind;
  - `note_the_tree`'s top `.git` kind;
  - `remove_quietly`'s two `except … continue`.
- **The start's exit** is a `sys.exit`, which my exit-code rule does not take, so it is written by hand. A removal there can be shown: `T.test_the_command_refuses_a_start_from_which_a_planted_module_could_be_imported` starts the copy's `gates/run` as a process of its own, and run F caught all three entries. A test that loads `gates/run` as a module never reaches the look (README item 21).
- **`RULES_AT_START`:** removing main's keeping of it is caught by `T.test_a_gitignore_made_unreadable_during_the_run_is_named_as_changed_and_hides_nothing` alone. The piece test sets `RULES_AT_START` itself (README item 35).
- **H388 ("main: the tree's list is taken under a guard…") SURVIVED in run B.** The rules are now read first, under their own guard, and the listing is taken only when they were read. The old guard now holds only a walk that fails after R1's clearing passed, which no test makes (README item 34). It is out of the map.

**The report's list beside mine:**
- Every refusal in OC8's A.1–A.8 and C.4 is in my list.
- **What OC8's list lacks:** main's own guard on the rules as a separate refusal (OC8's A.1 table names the guard, not as a refusal), and the fact that H388 is now held by no test.
- **What mine lacks:** nothing.

**Point 3: my own starts of the command.** The `starts` mode of `tr9-tools.py` searched my files: 33 lines in run A, 34 in run F. Every start of `gates/run` in my files is `-I -B` with no prefix:
- `tests/test_refusals_run.py:86` (`register_hashes`) and `:108` (`run`).
- The env/run stand-ins at `:560`, `:576` and `:930` start it through `[sys.executable, '-I', '-B'] + cmd[3:]`.

Other starts:
- `breaks.py`'s F4 (`:309` → `:310`) drops only `-B`; `-I` stays, so the command is not refused, and F4 is still caught.
- `mutate.py` and `breaks.py` start the test runner with `-I -B`; the tests then start `gates/run` themselves.

No start of mine is refused, and none needed a change (README item 36).

**Point 4: the clearing-race test, read assertion by assertion.** `ThePieces.test_a_name_that_changes_kind_between_the_clearings_look_and_its_remove_is_removed_as_what_it_is_now` (test_run.py:3581):
1. `os.path.isdir` is faked. The first look at `tests/__pycache__` says "no directory", then makes one with a `.pyc` inside. This is exactly what I saw in TR8: the look found nothing, then `os.remove` met a directory.
   - It asserts `remove_quietly` raises no OSError (a `self.fail` naming it).
   - It asserts `(got, made, lexists) == (1, [1], False)`: removed, the forge happened, nothing left.
2. The reverse: a directory turned into a file at its listing. It asserts no OSError and `(1, False)`.
3. A name that changes kind at every try. It asserts an OSError whose text holds "changed between a file and a directory each of 3 times it was to be removed".

It holds what I saw, deterministically. The test that failed in my TR8 run F (`SomeGatesAndManyAtOnce.test_a_compiled_file_written_again_and_again_during_a_run_is_never_read`) passed in run F at load 7.48 and in run W at load 3.32. My two removals of the `except` lines are caught by test 3581 (README item 33).

## SP1e's refusals in my list

A survey subagent wrote `tr9e-survey.py`; its checker `tr9e-chk.py` reports "problems: 0".
- **REQUOTED 16** (names kept). TIED's 125 is now quoted with the end of its line, since `sys.exit(125)` stands twice.
- **GONE 0.**
- **NEW 65:**

| File | New entries |
|---|---|
| env/run | 33 |
| env/inside.py | 22 |
| sim/spice.py | 10 |

- **New automatic removals:** `env/run:332 exit code return 3`, `env/inside.py:122 raise ValueError("its search path is not a list of names…`, and `sim/spice.py:347 raise SpiceError("… start-up file … is not the one env/kits.json pins…`.
- **"None found": 11**, named in README item 37. Run G2 showed a twelfth: H544, probe_faults' SyntaxError. That test's `'not python'` parses, and is refused as a ValueError.
- **TR8's thirteen "none found":** each now carries SP1e's test in the map. All thirteen were caught in run G2's 188.
- **The report's table set beside mine:**
  - Its 13 rows all agree with my run.
  - It has no entry for a line that does not parse.
  - Mine adds 11 "none found" entries it does not list: the `site_faults` flags, not-absolute and site-directory checks, the two `.pth` reads, TIED's `writable` (×2), `pinned_site`'s masked name, and probe_faults' search path that is not a list and its MemoryError/RecursionError.

## Point 5: maps, text, case lists, figures

**Maps:**
- `tr9-names-for.json`: 187 removals, checked by `names_for_map` (None).
- `tr9-plan-names-for.json`: 243 removals, checked (None). By file at e3aeedd: spec/profile.py 7, gates/run 74, spec/budget.py 9, env/run 40, sim/spice.py 52, env/inside.py 49; less H544 since.
- The 4c643c0 map is refused by name on 99b3106: "the entry for 'can_write: …' was made for another text of it".
- **Command for the lead's run:**
  `python3 -I -B tests/fixtures/refusals/mutate.py run --workers 1 --with-gates-run --names-for tests/fixtures/refusals/tr9-plan-names-for.json --out build/tr9/plan-names-for.txt`
  (in the image, from the tree's root).
- **Estimate: about 20 minutes.** It rests on 187 removals taking 5 min 51 s in G2, and TR7's 57 CENTRAL removals taking 732 s.
- **What it shows:** whether each named test fails under its removal.
- **What it does not show:** whether other tests would catch it, and anything about the "none found" entries.

**Limits, written first** (`scratchpad\TR3\tr9-limits-first.md`), and where each ended:

| # | Limit | Ended |
|---|---|---|
| M1 | The start's look ends in `sys.exit(2)`, held by hand; a module load never runs it | Added, README 98: "gates/run's own look at its start (OC8: no `-I`, or a compiled-file prefix, ends in `sys.exit(2)`" |
| M2a | A `.gitignore` below the top, or `.git/info/exclude` | Stated, README 145: "and the command reads none there" |
| M2b | Rules with non-printable names have no case of mine | Added, README 150: "and a name with a character that is not printable" |
| M3 | `RULES_AT_START` removal caught only by a whole run | Added, README 167: "The rules a run keeps from its first listing (RULES_AT_START) are shown only by a whole run" |
| M4 | The two `except … continue` entries put back a false failure | Added, README 160: "Two removals of the one command's eighth round (TR9, seam 4c643c0) put back a false failure" |
| M5 | Unit: a start line in my files | Added, README 170: "The starts of the command in the refusal tests" |
| M5a | Same harm: another writer's helper | Added, README 172: "a start through another writer's helper (tests/test_run.py's Copy) is that writer's" |
| M5b | Same harm: a stand-in's flags | Added, README 173: "and a stand-in's flags are those of the line it is given" |
| M6 | Automatic names hold their line | Added, README 107: "an automatic removal's name holds its line" |

Further limits added this round:
- Item 38 (183): "A member of a tuple of named things".
- Item 39 (186): "A '# L<n>' at the head of a MANUAL entry's comment".
- Item 40 (189): "A run of `breaks.py` leaves a directory `openphy-mut-*`".
- Item 34 (163): H388.
- Item 37 (174): SP1e's twelve.

TR8's N1–N8 stand at their items:
- N1 → 20 "Only the eight files".
- N2b → 66 "A refusal loosened".
- N3a/N3b → 153 "A test that a map names".
- N4a/N4c → 95 "A `sys.exit(N)` is no `return`".
- N5 → 157 "The temporary directory's check".
- N7 → 146 "The test of a .gitignore rule".
- N8 → 141 "The copies the refusal tests".
- N1a → 137 "Nothing in the list removes a value of data".

**Case lists:**

| Test | Loop | Each member | Code's rule | No case |
|---|---|---|---|---|
| `Refusals.test_a_gitignore_rule_of_a_shape_the_command_does_not_read_fails_the_tree_list_by_name` (test_refusals_run.py:775) | `for rule in (...)` | `"!zz.txt"` ('!'), `"docs/zz/"` ('/' inside), `"zz*.txt"` ('*' not leading), `"**/zz/"` ('**'), `"z?/"` ('?'), `" *.py"` (space before), `"*.p y"` (space in an ending), `"zz /"` (space before '/') | `IGNORE_DIRECTORY`, `IGNORE_ENDING`, `read_rule`'s printable/no-space name, '.'/'..' | '[', ']', backslash, `./`, `../`, a non-printable name (`\xa0`, `\x0c`, `\u2028`): README 150; test_run's listing test has them |
| same test | `for extra, words in (...)` | `b"zz\0/\n"` (NUL), `b"# \xff\n"` (not UTF-8) | `read_rule`'s NUL; `ignore_rules`' UnicodeDecodeError | none |
| `TheList.test_the_files_searched_are_the_eight_…` (test_refusals_harness.py:594) | the automatic removals of env/inside.py, by kind | exit code, exit code (main's two `return 1`), raise (`manifest_of`), raise (probe_faults' ValueError) | the syntax tree's forms in EXIT_CODE_FUNCTIONS and raise | none |

**Figures.** Script `scratchpad\TR3\tr9-figures2.py` covers every run of digits in the prose this round added (56194cb..bf7661a): **745 figures**.
- **588** are `# L<n>` line references. `tr9-relines.py` redid them: 413 entries right, 0 left to change, 153 entries with no `# L`.
- **The table below has 14 rows** (the rest are labels: round names, commit hashes, item numbers, test names).
- It replaces run F's 85, which was over 52b6051's ranges only.

| Place | Figure | Source | Redone |
|---|---|---|---|
| README 92–93 | two `return 1` and one | gates/run:1308, 1318; 1328 | 2 and 1 |
| README 99 | `sys.exit(2)` | gates/run:53 | 2 |
| README 107–108 | 1897; line 43 | AR1897; OC8's diff `@@ -43` | yes |
| README 147 | eight rules | the loop | 8 |
| README 135 (27) | Thirteen | tr9-thirteen.py's T | 13 |
| README 176–181 (37) | Eleven; a twelfth | survey "none found" 11; G2's H544 | 11; 1 |
| README 175 | `sys.exit(125)` twice | `mutate.py list` "occurs 2 times" | 2 |
| README 186 (39) | 334 | tr9-relines.py | 334 |
| README 189–190 (40) | 22, 1, 23 | run G2 | 1 → 23 |
| README 160 (33) | Two removals | the two `except` entries | 2 |
| README 100 | two conditions | the two start entries | 2 |
| harness :612–613 | AI193, AI221, AI277 | TR8's ids | as at a0c5959 |
| mutate comments | 13, 3, 127, 126, 128, 111, 000, 64, 5, 1, 2 | the survey's test names and cases | read in the survey's checker |
| test docstring | three (white space) | the loop's last three | 3 |

**`breaks.py` whole:** "75 of 75" in runs F and G2, with F13 quoted again into `read_rule`.

## C. For the other writers

**For the one command's writer:**
1. **gates/run:1893:** the guard on `tree_files` is now held by no test. A listing is taken only after `ignore_rules` passed under its own guard (L1889), so the guard only catches a walk that fails after R1's clearing passed. My removal H388 SURVIVED (run B). A test that closes a directory between the clearing and the listing would hold it.
2. **The shebang:** `gates/run` started by its shebang (`#!/usr/bin/env python3`, no `-I`) now refuses itself with exit 2. SP1e's report also notes this. It is yours to decide.

**For the simulator path's writer:**
1. **env/inside.py L138, probe_faults:** `writer_of(entry)` runs outside the try. A probe line whose search path holds an absolute entry with a NUL (`(['/usr/lib\x00x'], False, None, True, True)`) makes `realpath` raise ValueError. `env/inside.py check` then ends in a traceback rather than a FAIL by name. The subagent reproduced this with a stand-in probe; I did not run it.
2. **sim/spice.py L152–159, init_pins:** the pin is read at every load from the tree's `env/kits.json`. A process that can write the tree can change the pin and `/headless/.spiceinit` together. The README does not say so. This is from reading, not run.
3. **The SyntaxError branch:** `IP.test_what_a_probe_says_is_taken_only_from_one_line_and_an_exit_code_of_0` has no case of a line that does not parse. My H544 survived.
4. **The 11 "none found" entries of README item 37** are held by no test.

## Lines my tests and list quote word for word

- **Counts:** MANUAL's `old` texts are checked by every `list` (840 removals, 0 not applying).
- **gates/run, by my tests:**
  - "FAIL  the tree's list: .gitignore has the rule '%s', which is not one this command reads ('name/', '/name/' or '*.ending'), so the tree is not listed"
  - ".gitignore holds a NUL byte, so the tree is not listed"
  - ".gitignore is not UTF-8 ("
  - "1 FAILED"
  - "ok    line endings", "ok    spec/rates.json"
  - "part run (the tests were not run): no pass given"
  - the three usage forms
  - "rate test vectors not yet due"
  - "is not the file that was fetched"
  - "FAIL  registry: zzz/a.txt is under no parcel's directories and not the lead's"
- **gates/run, by my list:** the start's `(not sys.flags.isolated or sys.pycache_prefix is not None)` and its `sys.exit(2)`.
- **env/run:**
  - "Run a command inside the pinned tool image"
  - "env/run: Docker does not have "
  - "env/run: refused '%s' from the other machine: not a plain file inside the tree"
- **env/inside.py and sim/spice.py:** through MANUAL only.

## Unverified

- The lead's plan-map run.
- Which breaks leave the 22 temporary directories.
- The 21 temporary entries run W left, which I believe are other modules'.
- Section C's simulator items 1 and 2, which were read (item 1 also by the subagent's stand-in), not run by me.
- f90ca20's reorder, which ran in no run; no test reads the README.
- The "none found" entries.

The ledger is appended to `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\TR3.md` (09:52:00). Scratch files are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\TR3\` (tr9-*, tr9e-*); run outputs are in `C:\Users\logan\source\repos\OpenPHY-parcels\TR3\build\tr9\`.
