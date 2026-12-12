Saved by the lead from TR6's last message of 2026-12-10 (saved within minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the agent's own transcript. TR6 is the sixth
round of the refusal tests (tests/ and tests/fixtures/refusals/), against the one command's fifth round, on the
branch tests-refusals-4. Its claims are claims until a verifier has read them. The report's "&gt;", "&lt;" and
"&amp;" are as the message carried them.
# TR6 report: the refusal tests against the one command's fifth round

The whole of `tests/` is green on my branch with the seam merged in: run D gave "Ran 765 tests in 2298.373s" and "OK (skipped=2)". `list` ends "none refused" with "manual not applying: 0". All 59 breaks are caught.

The seam merged is **seam-5 at c3bd7db**. My branch is `tests-refusals-4` in `C:\Users\logan\source\repos\OpenPHY-parcels\TR3`. Nothing was pushed. The commits are:

| Commit | What |
|---|---|
| bfbc3b8 | Merge of c3bd7db; no conflict |
| 0fdb7b6 | The fixture under the gates, the env test, the list against the fifth round, harness map test, new breaks |
| 851f436 | The README's limits; `tests/fixtures/refusals/tr6-names-for.json` |
| 4543a83 | The pycache with no source planted outside the gate (run B had failed it) |
| b8c6161 | The pycache test asserts what it planted; breaks F8 and F9. **Final commit.** |

All runs were on aibox, in the pinned image, through the start gate under TR6, one at a time. They were booked as B1159 (OpenPHY/TR6, 18:30 to 21:15) and it is released. Run A started at 18:17:30, 13 minutes before the booking began: the chain started it as soon as the count of live bookings fell under 12. Ledger entries are in `TR3.md`.

## Limits first (my list, then where each ended)
README means `tests/fixtures/refusals/README.md` at b8c6161; "mutate.py" means its head.

1. Only seven files are searched, and only the forms the syntax tree finds plus MANUAL. Stated, README line 19: "Only the seven files of FILES are searched."
2. A removal that changes nothing reads SURVIVED. NOT_REFUSALS is now empty. Stated, README line 22: "A removal that cannot change what the code does is SURVIVED". The example there is mended (see section C).
3. Only the removal's own file's test modules run. A CENTRAL test outside them is named "CENTRAL not in this run". Stated, README line 28: "Under a removal only the test modules of its file". H75 in run C is an instance.
4. LIMITED and part runs show only the tests they name. Stated, README line 32: "A removal in LIMITED runs only the tests named for it".
5. Any failing test counts as the catch. Stated, README line 34: "Outside CENTRAL, any test that passed on the unbroken tree and now fails is taken as the catch".
6. A hang is TIMEOUT, and a test that kills the runner ends the run. Stated, README line 36: "A removal that only makes the tests slow beyond `--timeout` is TIMEOUT". H267, the FIFO entry, is an instance: 1799 s.
7. A flaky result is seen only if it fails. Stated, README line 39: "The unbroken run is made twice for every group".
8. A skip is no catch. Stated, README line 42: "A test that passed on the unbroken tree and skips under a removal is not a catch".
9. The tree hash leaves the data files out. Stated, README line 44: "The tree hash covers the files removals are made in".
10. The image line rests on an environment variable. Stated, README line 47: "The machine line names the image env/kits.json pins".
11. A by-hand entry is tied to the text it quotes. Stated, README line 49: "A by-hand removal is tied to the words of the code it quotes".
12. The worker's copy is reused, and some files are left out of it. Stated, README line 51: "Each worker makes one copy of the tree and reuses it".
13. Which children carry `-I -B`. Stated, README line 55: "The runner is started with `-I -B`, and so are the Python children of the refusal tests". This line now says test_refusals_run starts gates/run itself.
14. A check held twice is shown by neither removal alone. Stated, README line 61: "Each removal takes out one statement or one text".
15. breaks.py does not test the tests' assertions, and nothing tests breaks.py. Stated, README line 63: "`breaks.py` breaks `mutate.py` and (OTHER) a few helpers of the refusal tests".
16. **New.** A gate_copy test never sees its gate's hash change. Stated, README line 65: "In tests/test_refusals_run.py the copy's registry is given the made-up gates' hashes again".
17. **New.** The env tests never see a warning raised during a call. Stated, README line 69: "In tests/test_refusals_env.py a warning raised while env/run's code runs is printed on stderr".
18. **New.** A `--names-for` map shows only what the tests its writer named can catch. Stated, README line 72: "The tests named for a by-hand removal in a `--names-for` file are those its writer read as catching it".

Last round's fourteen items are items 1–15 above. WTR4's table, item by item:
- L1, L2: item 1.
- L3 (match): mutate.py line 1086, "for case in getattr(st, \"cases\", [])".
- L4: item 14.
- L5, L18: item 5.
- L6: item 3.
- L7: item 4; and mutate.py line 47, "the tests LIMITED names for a removal of the run are run there in every mode".
- L8: item 8.
- L9: mutate.py line 43, "What a run does. The unbroken tree is run first, twice".
- L10, L12: item 12.
- L11: item 7.
- L13: items 9 and 10.
- L14, L17: item 6.
- L15: item 2.
- L16: item 13.
- L19: mutate.py line 14, "--names T,T,...  run only these tests".

## A. Merge
`git merge seam-5` gave merge commit bfbc3b8 with no conflict.

## B. The fixture (`tests/test_refusals_run.py`)
- **gate_copy** (:125) now writes every made-up script and kept run under its own gate's directory, for M and for every other gate. `self.fake` and `self.kept(i)` give the paths.
- **Hashes:** `Tree.hashes_follow_the_gates` (:60) and `register_hashes` (:74) re-register the gates' hashes with `--hash` before each run, as test_run.py's Copy does. I wrote my own copy and import nothing more from test_run.py.
- **Tree.run** (:89) now starts gates/run itself with `python -I -B`, no longer through Copy.run, whose child had no `-B`.
- **The 29 tests** all passed in run D. I read each against its name:
  - Four tests needed their expected words changed: the command-not-a-list test (:905) now expects the R3 "before anything was run" message and that nothing ran; the kept-run tests use the paths under the gate.
  - The control with no kept run (:254) would now be refused before anything runs, which would make it pass for the wrong reason. I rewrote it so the control removes its own kept run while it runs. That reaches the real comparison, at gates/run:1248.
  - The early refusal has its own test (:268).
- **WOC4's finding 15** (:917) is renamed to what it plants: `test_a_pycache_beside_a_source_and_one_beside_none_are_gone_after_a_gate_has_been_run`. It now asserts both plants exist before the run, and there is no FAIL.
- **New tests:** argv and environment of the copy's command (:164); every made-up file under its gate, with hashes equal to `--hash` (:172).
- **Breaks** (breaks.py OTHER), each caught by an assertion:
  - F1: files back under tests/
  - F2: hashes not followed
  - F3: hashes taken once only
  - F4: no `-B`
  - F5: the control does not remove its kept run
  - F8: the pycache planted under the gate again
  - F9: the pycache beside its source not planted

## C. The list
`list` on the merged tree first gave "484 removals … refused: 4" with manual not applying 22. It now gives "536 removals, 536 distinct texts, 56 central, 0 not refusals; none refused" with manual not applying 0 (runs A and D).

- **20 entries re-quoted.**
- **2 entries removed, each with a comment saying where the refusal went:**
  - "path_in_tree: a path whose real place is outside the tree is refused": the realpath test is gone, and R1 names every link at the first clearing.
  - "control_set: a control whose script is not a file inside the tree is not run": now done by R3 (`command_faults`) before anything runs, and by R2 in `run_one`.
- **The stale NOT_REFUSALS entry is dropped.** Its words are now `registry_faults`' append, which can be reached. It is a new by-hand entry.
- **54 new entries for R1–R6:**

| Form | Count |
|---|---|
| condition | 12 |
| filter | 4 |
| regex | 9 |
| figure | 1 |
| clearing | 1 |
| other | 27 |

  45 have a test found; 9 have none found.
- **The three CENTRAL substrings** are carried by new entries whose names hold them.
- **Why TheList and the four Guards tests failed:** the list was refused (stale CENTRAL and NOT_REFUSALS entries), and every Guards test stops on "the list of removals is refused". Both pass now (56 harness tests OK twice in run A, with the same names).
- **The map:** the seven comments naming renamed or removed tests are mended. A new harness test (`test_refusals_harness.py`:566) holds that every CENTRAL and LIMITED test exists. Break B37 holds that test, and B38 holds the no-stale-entry test.
- **Run C** (19:07:30 to 19:57:47) ran 79 entries with `--names-for`: the 20 re-quoted, the new ones with a test, and section D's 17. "TOTAL {'CAUGHT': 68, 'SURVIVED': 10, 'TIMEOUT': 1} of 79".
  - H75 survived only because its CENTRAL catcher is a test_refusals_run test that was not in its map.
  - H274 survived: the clearing before hashes_at_the_end's last look has no test.
  - H267 (FIFO) hit the timeout.

## D. What I handed the one command last round
- **H228** (control_set's `continue`): gone with its code, now R3 and R2.
- **Last round's 18 entries with no test:**
  - One is gone (the realpath entry, above).
  - **Now caught (9), shown in run C:**

| Entry | Caught by |
|---|---|
| H152, H153 | P.test_names_a_file_takes_each_form |
| H155, H158, H160, H161 | P.test_path_in_tree_names_each_reason |
| H166 | T.test_a_controls_name_is_not_blank_and_not_another_controls |
| H173 | T.test_a_controls_kept_run_is_judged_by_its_last_line_and_must_be_a_file_under_its_gate |
| H186 | T.test_the_last_count_unittest_prints_is_the_one_read |

  - **Still open (8):** H142, H148, H163, H174, H189, H194, H216, H222. Each survived on the tests most likely to catch it; they are listed for the sixth round below.
- **The unreachable message is still unreachable.** "must is %r" cannot be reached while another control has a string must: `sorted(c.get("must") ...)` at gates/run:652 raises first.
- **The two notes for other writers still stand:**
  - env/run:231 `proc.stdout` is never closed.
  - tests/test_gate_m.py:2248 (`main_with`) leaves `warnings.showwarning` replaced for the rest of the process.

## E. The env test that failed under load
The cause was not load; it depends on what ran before it in the same process.

1. tests/test_gate_m.py:2248 runs gate M's `check.main` in-process. That calls `hear_warnings()` (model/gate/check.py:59), which sets a warning printer that writes to stdout and is never put back.
2. An object left open earlier is collected at whatever moment the collector happens to run. Until TR5 that was env/run's ssh pipe from earlier `on_host` tests.
3. If that moment falls inside `called()`, its ResourceWarning is printed into the captured text, and the test fails. Alone, gate M's printer is not in place, so it passes.

The fix: `called()` (test_refusals_env.py:57) now uses `warnings.catch_warnings()` and, for the call only, sends warnings to stderr as Python does. They are still printed, not silenced. The new test (:145) puts a printer like gate M's in place, warns during the call, and asserts three things: the text is exactly "before\nafter\n", the warning appears on stderr, and the printer is put back. Breaks F6 (no switch to stderr) and F7 (printer not put back) are caught by assertion. The whole of tests/ passed in run D.

## Table of case lists
| Test | Rule in the code | Cases |
|---|---|---|
| command not a list of words (:905) | `command_faults`: not a list / empty / a word that is not text | "x passed" (not a list), [] (empty), [fake, 3] (a word not text): one case per disjunct |
| made-up files under their gates (:172) | R3: the gate's own command, each control's script, each kept run under its gate | every registered gate's command, every control's script and kept run |
| kept run missing (:268) | `under_gate`: path_in_tree reason / outside the gate | does not exist. The other members are held by tests/test_run.py (T kept-run test cases 1–4 and R3, S outside-gate test). |
| pycache (:917) | the clearing removes `__pycache__` with or without a source beside it | with a source (model/loop.py), without (model/no_source) |
| env warning (:145) | any printer in place leads to stderr during the call, and the printer is put back | gate M's printer in place. The default printer already writes to stderr. |
| copy's command (:164) | argv = python -I -B gates/run + args; env sets NO_DOCKER and drops ENV_HOST | one call |

## F. Runs (times -0700)
| Run | Start to end | What and last lines |
|---|---|---|
| A (851f436) | 18:17:30 to 18:23:07 | `list` none refused. Harness "Ran 56 tests in 21.470s OK" and "21.049s OK", 56 names, the same. breaks "57 of 57". test_env "Ran 19 tests in 6.981s OK (skipped=1)". My refusal-tests step failed on bad argv; those tests ran inside B and D. |
| B (851f436) | 18:23:45 to 19:05:52 | Whole tests/: "Ran 765 tests in 2519.707s", "FAILED (failures=1, skipped=2)". The one failure was my pycache test: a compiled file under the gate entered the gate's hash. Mended in 4543a83 and b8c6161. |
| C (851f436) | 19:07:30 to 19:57:47 | `--names-for` on 79 entries: 68 caught, 10 survived, 1 timeout |
| D (b8c6161) | 19:58:45 to 20:41:31 | `list` none refused. breaks "59 of 59". **Whole tests/: "Ran 765 tests in 2298.373s", "OK (skipped=2)"**: test_env OneCall (starts a real container) and test_p0a Seams (parcel A's profile not written yet). |

## For the one command's next round
- **Survivors (gates/run):**
  - H142, divider: alternative's divider membership. Its only test also fails the arithmetic.
  - H148, standings: no test changes a standing in spec/targets.json.
  - H163, path_in_tree's link `lstat`: P.test_path_in_tree_names_each_reason has no link case.
  - H174, check_controls: an empty kept run ends with no verdict.
  - H189, behind_a_mark: no test's output holds a character `shown()` rewrites.
  - H194, run_gate_tests' `continue` for a gate not as registered.
  - H216, control_set's first stop check: it only shows with more gates than jobs.
  - H222, still_registered when the pass lines cannot be read (gates/run:1198).
  - H274, the clearing before hashes_at_the_end's last look.
- **Entries no test was found for** (not run): H254, H256, H257, H282, H283, H287, H288, H295, H296, H298 (names in mutate.py's MANUAL).
- **H267 (not_plain: FIFO):** removing it makes the run hang at the line-ending check (TIMEOUT 1799 s).
- **gates/run:1474–1479:** `--hash` clears nothing, so it puts a compiled file under a gate into that gate's hash, and the run's first clearing then reports the gate as changed.
- **gates/run:1494–1495:** a registry that is JSON but not an object crashes `main` with a traceback.
- **gates/run:652:** "must is %r" is unreachable (see D).
- **env/run:231:** `proc.stdout` is never closed.
- **tests/test_gate_m.py:2248:** the warning printer is left in place.
- **tests/test_run.py:**
  - The three compiled-file tests plant their file in a `__pycache__`, which a child run under `-X pycache_prefix` never reads, so they cannot fail for the clearing their docstrings name.
  - Children without `-B` at lines 109, 560, 715, 804, 1521 and 1683.
- **tests/breaks_gate_m.py:** children without `-B` at lines 638 and 641.

## The lead's two long runs (on b8c6161)
- **Whole removal run:**
  `export OPENPHY_NO_DOCKER=1; cd C:/Users/logan/source/repos/OpenPHY-parcels/TR3 && sh /c/Users/logan/AppData/Local/Temp/claude/s/454168899592/scratchpad/startgate/startgate.sh <NAME> && OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B tests/fixtures/refusals/mutate.py run --tests all --with-gates-run --workers 1 --out build/removal-run-b8c6161.txt`

  It is now far longer than last round's 30 h estimate. It has 536 removals, 347 of them in gates/run. Each gates/run removal runs test_run.py (1100.6 s in OC5's run) plus test_refusals_run.py (about 600 s), so about 1700 × 347 ≈ 164 h with one worker. I have not re-measured that per-removal figure. H267 alone takes the 1800 s timeout.
- **Last round's run 2e** (its 17 ids that remain; about 19 × 600 s ≈ 3.2 h):
  `… && OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B tests/fixtures/refusals/mutate.py run --with-gates-run --workers 1 --file gates/run --ids H142,H148,H152,H153,H155,H158,H160,H161,H163,H166,H173,H174,H186,H189,H194,H216,H222 --names tests.test_refusals_run --out build/tr6-run2e.txt`

## Unverified
- The 9 new entries with no test found, and the 10 not run, are judged by reading only.
- H75's catch by its CENTRAL test was not shown this round.
- The 164 h estimate rests on figures I did not re-measure.
- The new map was built from a survey written by a subagent. Its test names were checked to exist, but each "caught by" only counts as shown where run C caught it.
- The whole of tests/ ran with `-v`, not `-q`, so the skips could be named.
