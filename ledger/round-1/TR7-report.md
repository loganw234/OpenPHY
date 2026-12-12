Saved by the lead from the refusal tests' writer's last message of 2026-12-11 (its notice came at about
03:12; saved within minutes, at the time the ledger's entry for it gives), word for word. The writer reports
its seventh round, TR7: the refusal tests and their harness brought up to the one command's sixth round, on
the branch tests-refusals-4 (worktree TR3), final commit 15757c6, with seam-5's 97a6c3e merged in first. A
claim, not evidence: no verifier has read it, and two of its commits (a7dc045, 15757c6) ran in no run, as it
says itself. Its last section, "For the lead only", answers the lead's start message about the lines planted
in an earlier verifier's copy and is cut from any verifier's copy. The report's "&lt;", "&gt;" and "&amp;"
are as the message carried them.

# TR7 report: the refusal tests against the one command's sixth round

The whole of `tests/` is green on my branch with the seam merged in. Run F gave "Ran 811 tests in 2533.091s" and "OK (skipped=2)". `list` gives "632 removals, 632 distinct texts, 56 central, 0 not refusals; none refused" with manual not applying 0. breaks.py gives "69 of 69 breaks caught". The `--names-for` run on this round's 57 removals with a test gives "57 of 57 caught".

All my runs stand on **seam-5 at 97a6c3e**. `git merge seam-5` fast-forwarded `tests-refusals-4` from b8c6161 to 97a6c3e. The branch is in `C:\Users\logan\source\repos\OpenPHY-parcels\TR3`; nothing was pushed.

| Commit | What |
|---|---|
| 7229e25 | the list, the fixture, the new tests, `--names-for`, the exit-code rule, temporary directories, README items 19–26, breaks |
| b993739 | README items 17 and 18 put back in their order |
| ba7e655 | break F8 taken out (it broke nothing, see B.4) |
| a7dc045 | README item 20 and one comment in test_refusals_run.py name the two clearings by name, not by ids that had moved |
| 15757c6 | `tests/fixtures/refusals/tr7-plan-names-for.json`, the lead's map (section C); not run |

**What each run covered:**
- Run F ran on the content of b993739.
- After run F, a7dc045 changed only a comment and the README, and 15757c6 added a data file.
- ba7e655 is what run N's breaks.py ran on.
- So no run covered a7dc045 or 15757c6 as committed.

All runs were on aibox, in the pinned image, through the start gate under TR7, one at a time, each booked as OpenPHY/TR7. Ledger entries are in `TR3.md`.

## Limits first (my list as it stands after this round; where each ended)
README means `tests/fixtures/refusals/README.md` at a7dc045, and mutate.py means its head.

1. Only seven files are searched, and only the forms the syntax tree finds plus MANUAL. Stated, README line 19: "Only the seven files of FILES are searched."
2. A removal that changes nothing reads SURVIVED. Stated, README line 22: "A removal that cannot change what the code does is SURVIVED".
3. Only the removal's own file's modules run. Stated, README line 28: "Under a removal only the test modules of its file".
4. LIMITED and part runs show only their tests. Stated, README line 32: "A removal in LIMITED runs only the tests named for it".
5. Any failing test counts as the catch. Stated, README line 34: "Outside CENTRAL, any test that passed on the unbroken tree and now fails is taken as the catch".
6. TIMEOUT; a test that kills the runner ends the run. Stated, README line 36: "A removal that only makes the tests slow beyond `--timeout` is TIMEOUT".
7. A race is seen only if it fails. Stated, README line 39: "The unbroken run is made twice for every group".
8. A skip is no catch. Stated, README line 42: "A test that passed on the unbroken tree and skips under a removal is not a catch".
9. The tree hash leaves the data files out. Stated, README line 44: "The tree hash covers the files removals are made in".
10. The image line rests on an environment variable. Stated, README line 47: "The machine line names the image env/kits.json pins".
11. A by-hand entry is tied to the words it quotes. Stated, README line 49: "A by-hand removal is tied to the words of the code it quotes".
12. One reused copy per worker, and what the copy leaves out. Stated, README line 51: "Each worker makes one copy of the tree and reuses it".
13. Children's `-I -B`; the four children of test_env without `-B` are now cited by their words. Stated, README line 55: "The runner is started with `-I -B`".
14. A second guard is shown by neither removal alone. Stated, README line 63: "Each removal takes out one statement or one text".
15. breaks.py does not test the tests' assertions, and nothing tests breaks.py. Stated, README lines 65–66: "`breaks.py` breaks `mutate.py` and (OTHER) a few helpers of the refusal tests", ending "the harness tests that hold `breaks.py` itself are none."
16. A gate_copy test never sees its gate's hash change; `--hash` now clears first; a failing `--hash` fails the test. Stated, README line 67: "In tests/test_refusals_run.py the copy's registry is given the made-up gates' hashes again".
17. The env tests do not see a warning raised during a call. Stated, README line 74: "In tests/test_refusals_env.py a warning raised while env/run's code runs is printed on stderr".
18. A map shows only what its writer named. Stated, README line 77: "The tests named for a by-hand removal in a `--names-for` file are those its writer read as catching it".
19. **New.** The fixture's environment. Sentence added, README line 79: "The fixture of tests/test_refusals_run.py runs the command with OPENPHY_IN_IMAGE and OPENPHY_ENV_HOST taken away".
20. **New.** The two clearings are held only together. Sentence added, README line 82: "Compiled files are cleared twice before a gate runs".
21. **New.** The returns the exit-code rule leaves out. Sentence added, README line 88: "The exit-code rule (EXIT_CODE_FUNCTIONS) takes `return N`".
22. **New.** How the map is keyed, and that it is not in the tree hash. Sentence added, README line 93: "A `--names-for` map is keyed by the removals' names".
23. **New.** Nobody checks an entry's name against its code. Sentence added, README line 97: "A by-hand removal's name says what it removes, and nothing checks the name against the code".
24. **New.** Counts are of one machine. Sentence added, README line 100: "The counts of a run are of the machine it ran on."
25. **New.** The cross-check is printed and never refused. Sentence added, README line 103: "`list` prints, beside each file's removals, a raw count".
26. **New.** This round's refusals with no test found. Sentence added, README line 105: "The removals of the one command's sixth round and its mend (TR7) for which no test was found".

Last round's eighteen items are items 1–18 above, each at the line given.

WTR6's 23 limits (M1–M23):

| WTR6 limits | Where each now stands |
|---|---|
| M1, M4, M5, M7, M9, M11, M12, M15 | README items 1, 14, 3 (M7 at line 29, "A CENTRAL test of a module the run does not run is not asked for"), 5, 6, 4, 9, as above |
| M2 | README 25; mutate.py line 4 now says "the cross-check (printed, never refused: README 25)" |
| M3 | mutate.py line 44, "Removing a refusal: the statement is replaced by `pass`" |
| M6 | mutate.py line 62, "at least one test that passed on the unbroken tree failed or errored" |
| M8 | README 8, and README 24 for the platform half |
| M10 | mutate.py line 67, "UNNAMED   the run failed (an exit code that is not 0, or an error that names no test method)" |
| M13 | mutate.py line 39, "NOT_LISTED says, for each place a reader may take for a refusal and that is not listed, why it is not one" |
| M14 | **mended** (B.2) and stated, README 22 |
| M16 | README line 52, "The copy leaves out" |
| M17 | mutate.py line 56, "runs the tests of the removal's file there" |
| M18 | README 16 and README 19 |
| M19 | **mended** (a failure by name) and stated, README 16: "A `--hash` that fails is a failure of the test by name" |
| M20 | README 17 |
| M21 | "nothing tests breaks.py" is stated, README line 66. On "OTHER counts errors": in this tree OTHER counts an assertion only (breaks.py line 367, see the last section). README line 7 says "an error is no catch there". |
| M22 | README 23 |
| M23 | README 24 |

## A. The list against the one command's sixth round

**1. On the merged tree, before any change:**
- `list` gave "555 removals, 545 distinct texts … none refused", manual not applying 10.
- Run A failed four tests, each named here before anything was changed:
  - TheList: the 10 NOT APPLIED entries (quotes that moved or refusals whose words changed).
  - `test_refusals_env` `test_a_call_that_is_no_command_is_usage…`: env/run's usage text now holds the word "before", my stand-in's marker.
  - `test_a_registry_that_cannot_be_read…`: J1's new words, "FAIL  before anything was run: registry: a registered parcel (M) has no gate written as a path".
  - `test_the_environment_is_asked_once…`: its stand-in wrote `asked.txt` into the tree, and the comparison after every step now fails that ("asked.txt was added").
- Mended:
  - The marker is now `OPENPHY-SENT-MARK`.
  - The registry test expects the new words, with no "ok    registry".
  - The asked-once mark goes to `build/asked.txt`.
  - The list is redone (point 2).

**2. The list now:**
- Re-quoted (8): run_one's no-verdict, the environment's exit code, the environment's last line, as-fetched's `continue`, keep_out, the pass lines in still_registered, run_one's R2 call, and not_source_text's not-regular.
- Gone (2), each replaced by a comment saying where its work went:
  - "environment: an empty answer is not 'as pinned'": now done by `last_line_shown(text) == "ENVIRONMENT: as pinned"`, since `last_line_shown` returns "".
  - "check_controls: an empty kept run ends with no verdict": now done by `if last != want:` with that same "".
- New (77):
  - 75 come from a survey of the diff. It covers the walks' onerror, read_bytes and kind_of, read_plain, tree_files' git, the framed hash, registry_faults' gate checks, the process group and the held output, tree_unchanged, checked_again, and TIED.
  - 2 more came from my own script `tr7-printed.py`, which sets every added line that prints or refuses against the list: TIED's `raise OSError` after prctl, and checked_again's ok withheld beside an end-of-run failure.
  - The script left only two added lines unlisted, neither a refusal: the `found.append` in walked_files (a listing) and the end ok itself.
- I checked the reports' "Printed lines that are new" against gates/run by that script, not by the reports. Every fail/raise/said.append they name is an automatic removal or a by-hand entry.
- **No test found by reading for 31 of them.** They are named in README 26.

**3. The fixture:**
- `register_hashes` uses `--hash` output, so it follows the new framing.
- `--hash` now clears the tree first (OC6 M). So the pycache test takes its hashes before it plants, with the new `hashes_fixed()`. Otherwise the fixture's own `--hash` was what removed the plants.

## B. What WTR6 found

1. **The compiled-files test.** Not split. The test is renamed `test_a_pycache_beside_a_source_and_one_beside_none_are_gone_after_a_run_by_either_clearing_neither_held_alone` (test_refusals_run.py:1002), and README 20 says the two clearings are held only together.
2. **The `--names-for` map** (mutate.py `signature`, `names_for_map`, `defined_tests`):
   - It is keyed by the removal's name. Each entry carries the sha256 of the removal's file, name, old text and new text.
   - Each of these is refused by name, exit 2, before anything starts: a map that is not JSON or cannot be read, a duplicate key, a map that is not an object, a name that is no removal's, a value that is not an object of exactly sha256 and tests, a signature that is not the removal's, an empty or non-text list of tests, a test that is no test of tests/, and `--names` given with it.
   - `list` now refuses two removals of one name.
   - Without `--ids`, `--only` or `--file`, the map's own removals are the ones run.
   - The map's file is not in the tree hash; its sha256 goes on the record's second line (README 22).
   - Tests in test_refusals_harness.py: :450 (TR6's test, rewritten; Ka now fails by assertion), :471 (an entry added at the head moves nothing), :484 (each fault), :593 (one name a removal).
   - Breaks: B39–B43 and B46. The old positional `tr6-names-for.json` is removed; its replacement is `tr7-names-for.json`.
3. **spec/budget.py's exit code.** Its main is now in EXIT_CODE_FUNCTIONS, so `return 1` at 1630 and at 1635 are automatic removals (AB1630, AB1635). The head and README 21 list the returns left out, with the reason for each. Tests: test_refusals_budget `CheckCommand.test_a_missing_targets_file_returns_1_and_says_so` (:277) and `…_a_differing_targets_file…` (:286). Both are caught in run N.
4. **Breaks nothing caught:**
   - Kb is refused (B43).
   - Kf: `TheList.test_every_return_of_an_exit_code_in_the_functions_whose_result_is_the_exit_code_is_listed` (:665) types out the functions and walks each one's returns. Breaks B44 (docker) and B45 (budget).
   - F3 is renamed "the hashes are never taken before a run".
   - F10 is the break its old name meant; it is caught by `test_a_made_up_gate_changed_between_two_runs_is_registered_again_before_the_second` (:207).
   - FB5: F12 breaks env/run's `proc.stdout.close()` and is caught by `tests.test_env.OneCall.test_the_caller_leaves_no_file_of_its_own_unclosed` (OC6's test).
   - F11, the silent `--hash`, is caught by `test_the_fixture_fails_by_name_when_its_hash_cannot_be_taken` (:196).
   - F8 MISSED in run F. Once the hashes are taken before the plants, a plant under the gate changes nothing, so the break broke nothing. It is taken out, with a comment where it stood.
5. **Removals that survived:**

| WTR6 item | Now held by |
|---|---|
| Two faults on one control (M6) | `test_a_control_with_a_faulty_command_and_a_missing_kept_run_is_named_for_both` (:968) |
| A control entry that is a list, a string, a number or null (M9, H257) | :957; mapped and caught in run N |
| A kept run differing after line 1 (M3) | :982 |
| An empty kept-run file | :990. Its check is gone (A.2); the empty file now gives "does not end with 'GATE M: PASSED'". |
| The tolerance widened to 1.4× (M4, M5) | Four tests in test_refusals_budget (:211, :220, :231, :240), at exactly the bound and one float beyond it. The float step is 2**-53 ≈ 1.11e-16 UI on the floor side and 2**-55 ≈ 2.78e-17 UI on the ceiling side. |
| Pass lines unreadable in the middle of a run (H222, re-quoted) | No test; named in README 26 |

6. **Temporary directories.**
   - `test_refusals_env`, `test_refusals_spice` and `test_refusals_profile` (8 calls, through a `scratch()` helper) now remove what they make, with addCleanup.
   - Run A: 1 entry before the refusal modules, 89 after. Run B: 1 before, 1 after.
   - Run F, around the whole of tests/: 24 entries before (22 `openphy-mut-*` left by breaks.py's broken copies, plus pycache and runtime) and 45 after. The new ones are 3 `sb-check-*` and 18 `tmp*`, from other modules of tests/.
7. **Text:**
   - The 9 "none found" comments run C had disproved now name the test that caught each.
   - 6 comments with the old `…_inside_the_tree_only` test name are mended.
   - The CENTRAL "fails on the unbroken tree" comment and the "unreachable" comment are mended.
   - 9 names are renamed for what they remove: WTR6's H68 (now `python_child:`), H215 (`stop_the_walk:`), H168–H172 (`command_faults:`), H173 (`under_gate:`) and H229 (`run_one: a gate or a control not as registered`). The other names were not all read again (README 23).
   - test_refusals_budget's head now has a docstring for every test.
   - The fixture fails by name when `--hash` fails.
   - The environment keys the fixture takes away are stated (README 19).
   - The cross-check (README 25), names (README 23) and platform (README 24) are stated.
   - README 13 cites the stand-ins by their words.
8. The sentence that nothing tests breaks.py stays (README line 66).

## C. The whole removal run, for the lead
- **This round's removals plus CENTRAL's:** 97 + 56, 2 in both, **151**: gates/run 121, env/run 12, spec/budget.py 11, spec/profile.py 7 (scratch `tr7-plan.txt` holds the ids).
- **The full form is not a run anyone will start.** Under `--tests all`, each gates/run removal runs test_run.py plus test_refusals_run.py.
  - My own measures are the refusal modules (707.6 s at load 9.6 and 750.4 s at load 12.35) and the whole of tests/ (2533 s at load 8.9–11.8).
  - test_run alone is 1483–1591 s by OC6b's runs, not mine.
  - So about 2,000+ s per removal, about 67 h for the 121, and above the default 1800 s timeout.
- **What I hand over instead (startable):** `tests/fixtures/refusals/tr7-plan-names-for.json`.
  - 112 removals: this round's 57 with a test, and every CENTRAL removal on CENTRAL's own tests. 81 distinct tests; checked by `names_for_map`, not run.
  - Measured in run N at load about 10 → 7.5: the 57 took 732 s in all (0–263 s each, about 13 s on average), with unbroken runs of 104 s and 108 s for gates/run.
  - Expected: about 112 × 13 s plus the unbroken runs, roughly 40 minutes.
  - It shows whether each named test catches its removal. It does not show whether any other test would. The 39 removals of this round with no test found, and the other 481, are not in it.
  - Command:
    `export OPENPHY_NO_DOCKER=1; cd C:/Users/logan/source/repos/OpenPHY-parcels/TR3 && sh /c/Users/logan/AppData/Local/Temp/claude/s/454168899592/scratchpad/startgate/startgate.sh <NAME> && OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B tests/fixtures/refusals/mutate.py run --workers 1 --with-gates-run --names-for tests/fixtures/refusals/tr7-plan-names-for.json --out build/tr7-plan.txt`
- **Never run under its own removal:** of the 632 removals, 361 (57%) have no line by their present name in any removal record I hold under `build/` (TR5's records and run N). TR6's run C record is not among them, and other writers' records were not looked at. By file: gates/run 227, spec/profile.py 61, env/run 26, spec/pad.py 20, spec/extractors.py 16, sim/spice.py 8, spec/budget.py 3.

## Table of case lists
| Test | The code's rule | Each member, with its case |
|---|---|---|
| control entry not an object (:957) | `not isinstance(c, dict)` | list → `[fake, "passed"]`; string → `"c-pass"`; number → `7`; null → `None`; object → every other test |
| two faults (:968) | command_faults, then under_gate on the kept run | a word that is not text (`[fake, 3]`) plus a missing kept run, both lines asserted |
| command not a list of words (:947) | not a list / empty / a word that is not text | `fake + " passed"`, `[]`, `[fake, 3]` |
| kept run differs (:982, :312) | `old != new`, first difference | at line 1 (:312), at line 2 (:982) |
| empty kept run (:990) | `last_line_shown == ""` ≠ the verdict | `""` |
| names-for faults (harness :484) | names_for_map, in its order | cannot be read (absent file); not JSON; duplicate key; a list; no removal's name; value a list; a key too many; another text's signature; `[]`; a string; `[A, 3]`; a test that is no test; with `--names` |
| exit-code functions (harness :665) | EXIT_CODE_FUNCTIONS | gates/run main (12 returns), env/run main (1), on_host (1), docker (1), spec/budget.py main (2): each return line checked |
| one name a removal (harness :593) | `names.count(n) > 1` | two alike; one apart; `"one"` against `"one "` |
| floor / ceiling (budget :211–:240) | `ours < line - TOL`, `ours > line + TOL` | at the bound (met) and one float beyond (refused), on each side |
| budget `--check` (:277, :286) | missing → 1; differs → 1 | each |
| fixture `--hash` (:196) | `returncode != 0` → raise | a missing gate, by `register_hashes` and by `run` |
| hashes each run (:207) | rehash before every run | the gate changed between two runs |

## Figures
| Where | Figure | Source | Redone |
|---|---|---|---|
| README 13 | "Four children" without `-B` | test_env lines 89, 357, 364, 401 (Python search) | 4 ✓ |
| README 20 | WTR6's H65, H240 now H64, H238 | `all_mutants()` ids | ✓ |
| README 21 | "three `return 1`" in remove_quietly | gates/run 1260, 1266, 1272 (`tr7-exitcheck.py`) | 3 ✓ |
| README 23 | "nine" renamed | the rename table | 9 ✓ |
| mutate.py head | "README 25", "README item 21" | README | ✓ |
| test_refusals_budget docstrings | TOL 1e-9 | budget.py:365 | ✓ |
| test_refusals_budget docstrings | 2**-53, 2**-55, 2**-56 | the ulp of 0.90, 0.22 and 0.08 (each value's binade) | ✓ |
| test_refusals_budget docstrings | 1e7 = 0.01/1e-9; 0.4e-9 | arithmetic | ✓ |
| test_refusals_budget docstrings | 0.90 and 0.22 UI | the subagent's script | **not redone** |
| this report | 632/632/56; 811 run; 69 of 69; 57 of 57; 732 s; 0–263 s; 104/108 s; 707.616 s; 750.376 s; 2533.091 s; 24/45 and 1/89 entries | runs A, B, F, N | from their files |
| this report | 13 s mean | 732 / 57 | 12.8 ✓ |
| this report | 151 = 97 + 56 − 2; 112; 361 (57%) | `tr7-plan.txt`, `make-plan-map.py` | ✓ |

## Runs (times -0700, from `date`)
| Run | Start to end | Last lines |
|---|---|---|
| A (97a6c3e) | 01:15:20 to 01:28:01 | list as above; refusal modules "Ran 295 tests in 750.376s", "FAILED (failures=4)" (named in A.1). The harness step did not run: `-m unittest` under `-I`. Booking B1264 released only at 01:41 (my slip). |
| B (work tree) | 01:41:20 to 01:53:47 | list "630 … none refused"; refusal modules "Ran 311 tests in 707.616s", "FAILED (failures=2)", both my new tests, mended; breaks.py stopped at its unbroken run (exit 4) |
| F (7229e25 + README) | 01:55:01 to 02:44:55 | list "632 removals, 632 distinct texts, 56 central, 0 not refusals; none refused"; harness "Ran 60 tests … OK" twice, names 60 and 60, the same; breaks "69 of 70" (F8); **whole tests/ "Ran 811 tests in 2533.091s", "OK (skipped=2)"** (test_env OneCall's real container, test_p0a Seams) |
| N (ba7e655) | 02:45:40 to 03:09:36 | breaks "69 of 69 breaks caught by the tests named for them"; `--names-for`: "TOTAL {'CAUGHT': 57} of 57 chosen", "57 of 57 caught" |

## D. For the one command's next round
- **gates/run:1808:** main calls `files = tree_files()` outside `guard`, and `tree_files` can now raise `Named`. Example input: a directory made unlistable, or `.git` replaced, between the first clearing and the listing. That gives a traceback instead of a FAIL. checked_again's call at 1613 is guarded. (The survey's finding; read, not run.)
- **gates/run, the tree's bytes are taken before check_as_fetched, check_rates and check_targets.** A file their children change is named after the next step, not after the step that changed it. (Read.)
- **gates/run:1079:** where `GROUPS` is false, `reader.join(None)` waits forever if a leftover holds the output. The code says "Linux only".
- **env/run TIED:** `Popen([])` raises IndexError, not OSError, so an empty command would give a traceback and exit 1, not 127. No caller makes one today.
- **Last round's items:**
  - "must is %r" (gates/run, check_controls) is unreachable, as last round.
  - The `__pycache__` compiled-file tests of test_run and their children without `-B`: not read again this round.
- The 31 refusals in README 26 have no test.

## Unverified
- a7dc045 (a comment and the README) and 15757c6 (the lead's map) ran in no run.
- The 31 "none found" entries are judged by reading only.
- The 39 removals of this round outside the map were not run.
- The 0.90 and 0.22 UI figures were not redone.
- The other names in MANUAL were not all read against their code.
- The 21 temporary entries the whole run left were not attributed to a test.
- The 112-removal plan is not run, and its 40-minute estimate rests on run N's 57.

## For the lead only
- breaks.py line 367 (the OTHER loop): `missing = [t for t in must if t not in asserted]`.
- README lines 65–66, item 15: "`breaks.py` breaks `mutate.py` and (OTHER) a few helpers of the refusal tests, not the tests' assertions themselves; the harness tests that hold `breaks.py` itself are none."
- README, old line 58 ("starts at its lines 219 and 226"): no longer stands. Item 13 (lines 55–62) now cites the stand-ins by their words. Lines 57–58 read "Four children tests/test_env.py starts have `-I` and not `-B` (TR7: named by their words, as its lines move): the stand-in for Docker (`"DOCKER = %r" % [sys.executable, "-I", fake]`), the stand-in for ssh (…)".
- tests/test_refusals_run.py line 950: `for bad in (self.fake + " passed", [], [self.fake, 3]):`.
