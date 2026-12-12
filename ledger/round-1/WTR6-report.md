Saved by the lead from WTR6's last message of 2026-12-10 (saved within minutes of its arrival, at the time
the ledger's entry for it gives), word for word. WTR6 is the verifier of the refusal tests (tests/refusals
and the tests/test_refusals_*.py modules) after their fifth and sixth rounds, on a copy of the seam the
lead had planted errors in. The key to the plants is key-WTR6.md; the score is in lead.md. The reading was
made with the lead's message of 22:19 asking for a table of figures. The report's "&lt;", "&gt;" and
"&amp;" are as the message carried them.

# WTR6 report: the refusal tests after their fifth and sixth rounds

The claim is refuted in part. Most of it holds:
- `list` gives 536 removals, none refused.
- The harness tests give the same 56 names twice.
- `breaks.py` ends "59 of 59".
- The refusal modules pass (295 tests).
- The whole of `tests/` gives "Ran 765 tests … OK (skipped=2)".

What fails is "every refusal … is held by a test that fails when the refusal is removed, or is named as one no test holds":
- One refusal lost its only case in round 6. No test anywhere holds it, and the reports still say three cases are there.
- The renamed pycache test holds neither of the two clearings alone.
- A limit was dropped from the README while both reports say it is stated.
- The `--names-for` map can silently point at another removal.
- One exit code in `spec/budget.py` is held by nothing, and the head says such a return is "a count or a flag".

All paths below are under `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WTR6\`. `tree\` is unchanged: `work\same.py` finds the copies a and b equal to it, apart from `wtr6\` and `build\`.

## Findings, most serious first

1. **The "a word that is not text" refusal (H170) is held by no test in the tree, and the texts still say three cases.**
   - The rule is `gates/run:520`: `not isinstance(cmd, list) or not cmd or not all(isinstance(a, str) for a in cmd)`.
   - The test `tests/test_refusals_run.py:905` now has two cases: `for bad in (self.fake + " passed", [])` (line 908). The `[fake, 3]` case is gone.
   - `tests/test_run.py:978-979` also has only a string and `[]`.
   - Run 2 (`--names-for` on my map): "SURVIVED H170 … failing 0 [Ran 2 tests …]", against that test and test_run's command test.
   - My M8 (only `cmd[0]` must be text) survived the whole of `tests.test_run` plus `tests.test_refusals_run`: run 4, "Ran 262 tests in 776.283s; OK".
   - The texts still say three:
     - TR6-report.md:143: "[fake, 3] (a word not text): one case per disjunct".
     - `mutate.py:518-520`: "its three cases: a string, [], a list holding 3".

2. **The pycache test holds neither clearing alone.**
   - `test_a_pycache_beside_a_source_and_one_beside_none_are_gone_after_a_gate_has_been_run` (`test_refusals_run.py:917`) plants under `model/`.
   - main's first clearing (`gates/run:1500`) removes the planted files before any gate runs. run_one's clearing (`:1150`) would remove them as well.
   - Run 2: "SURVIVED H65 run_one: compiled files are cleared before a gate is run" and "SURVIVED H240 main: the tree is cleared before anything is run", each "failing 0".
   - H66 (the `__pycache__` branch itself) is CAUGHT.
   - The name says the files "are gone after a gate has been run". Which clearing removed them is not shown. TR6's case table (:146) implies the test holds the clearing.

3. **A limit was taken out of the README, and both reports say it is stated.**
   - before README:36 says: "`breaks.py` breaks `mutate.py` only; the harness tests that hold `breaks.py` itself are none."
   - tree README:63 keeps only "`breaks.py` breaks `mutate.py` and (OTHER) a few helpers of the refusal tests, not the tests' assertions themselves". Nothing says that nothing tests breaks.py.
   - TR6 limit 15 reads "and nothing tests breaks.py. Stated, README line 63". TR5 limit 14 reads "Stated at README:59". Neither holds now.

4. **The `--names-for` map is keyed by positional ids, and its faults are taken silently.** These limits are unstated (README 9 and 18 do not cover them).
   - Ids are `"H%02d" % i`, the entry's place in MANUAL (`mutate.py:1344-1350`).
   - Run 2, probe P4: putting one entry at MANUAL's head turned H246 from "a ceiling is allowed the float's tolerance" into "twice the float's tolerance …". The old map ran it with no warning: "SURVIVED H246 … CENTRAL not in this run".
   - TR5's ids already differ from the tree's (TR5's H247–H254 are the tree's H245–H252).
   - A duplicate key: the last one wins, silently (probe P2/P5 turned a CAUGHT entry into SURVIVED).
   - An id of no removal (H9999) is ignored.
   - A map that is not an object is a traceback with exit 1 (P1: `AttributeError: 'list' object has no attribute 'get'`). The head says exit 2 "when the run was refused before anything ran" (`mutate.py:74`).
   - A map naming a test that does not exist gives exit 4, "NOT CLEAN" (P3).
   - The map is not in the tree hash: `tree_files`, `mutate.py:1509-1513`.

5. **An exit code no removal and no test holds, and the head's words about it are false.**
   - `spec/budget.py:1630` is `return 1` for "spec/targets.json is missing", in `main`, whose result is `sys.exit(main(...))`. No test plants that (searched with Python).
   - The head says at `mutate.py:29-30`: "a `return 1` elsewhere is a count or a flag, not an exit code". That is false for `:1630` and for `:1635`, which is held by hand.
   - `EXIT_CODE_FILES`/`EXIT_CODE_FUNCTIONS` (`mutate.py:95-99`) leave `spec/budget.py` out.
   - The other returns the rule leaves out:
     - `gates/run:1087`, `:1093` and `:1099` (`remove_quietly`, which are counts).
     - `env/run:106` `return NOT_HERE` (held by hand).

6. **breaks.py counts an error as a catch for OTHER, against its own text.**
   - `breaks.py:327` reads `missing = [t for t in must if t not in failed]`, where `failed` includes errors.
   - `breaks.py:227-228` and README:4-7 say "the tests that must fail an assertion". Line 331 prints "named and not failing an assertion" while checking `failed`.
   - Today all nine OTHER breaks fail by assertion: run 3's `otherassert` part gives "FAIL (assertion)" for each named test of F1–F9. So this is a check that does not do what it says, not a miss today.
   - TR6's "each caught by an assertion" (report :74) is true but is not something breaks.py checks.

7. **Breaks of my own that nothing catches** (run 2):
   - **Kb.** `--names` together with `--names-for` is not refused, and no harness test notices.
   - **Kf.** `docker` dropped from `EXIT_CODE_FUNCTIONS`, so env/run's `return 3` leaves the list, and nothing notices.
   - **FB6.** "The hashes are taken once, before the first run only." This is what breaks.py's F3 is named for; F3 actually makes them never taken (`if False:`). All three tests named for it pass.
   - **FB5.** on_host's pipes not closed: the 18 env tests pass.
   - **Ka** (a removal with no map entry is not refused) is caught only by an ERROR (a KeyError in `test_names_for_runs_each_removal…`), not by its assertion at harness:452.

8. **Removals of my own that survive.**
   - **M6.** The kept run is checked only when the command has no fault. It survives 2 refusal tests plus 3 test_run tests: no test gives a control with two faults.
   - **M9.** "Not an object" now means only None. It survives the 2 refusal tests plus 3 test_run tests. This agrees with TR6's "H257 none found".
   - **M4 and M5.** The ceiling and the floor allowed 1.4 tolerances. Both survive test_refusals_budget and the whole of test_budget (66 tests). The tests sit at 0.5 and 1.5 TOL, so any widening below 1.5× is unheld.
   - **M3** (the kept run compared on its first line only) survives the refusal test, whose difference is at line 1. It is caught by `T.test_a_kept_run_with_a_line_more` (run 4).

9. **The refusal tests leave temporary directories behind.**
   - Run 1 listed, after the refusal modules ran in the container:
     - 18 `openphy-env-refusals-*` (`test_refusals_env.py:48`, with no tearDown).
     - 11 `openphy-spice-*` (`test_refusals_spice.py:20`).
     - 59 `tmp*` (`test_refusals_profile.py`, 8 bare `mkdtemp()` calls, none removed).
   - That is 88 directories per run. They go with the container, but a run on a host keeps them.
   - The tree copy itself was left clean (run 3: "left in the copy after: []").

10. **Text that is not true.**
    - README:58 places the ssh stand-in at test_env "line 262". It is at line 226; line 262 is `def have_image`. Lines 219 and 53 are right.
    - TR6-report.md:46 cites "mutate.py line 1086, for case in getattr". The line is now 1311.
    - TR6 run 2e (report :186): "its 17 ids …; about 19 × 600 s ≈ 3.2 h". There are 17 ids, so 17 × 600 = 10,200 s ≈ 2.8 h.
    - MANUAL comments still say "none found" where TR6 found a catch:
      - `mutate.py:512` (H166).
      - `:536` (H173; test_run:940 gives `kept: 7`).
      - The H186 comment.
    - Six comments (`mutate.py:453, 462, 470, 474, 496, 533`) give the old name `T.test_a_controls_command_names_files_inside_the_tree_only`, now `…_and_its_script_under_its_gate`. TR6 report :105 says the renamed names were mended.
    - Stale CENTRAL and NOT_REFUSALS comments:
      - `mutate.py:912-917` says CENTRAL's test fails on the unbroken tree.
      - `mutate.py:1210-1211` calls "the entry is not an object" unreachable.
    - Some names are narrower than the code they remove:
      - H68 "run_one: a gate is run without writing compiled files" removes `-B` in `python_child` (every child).
      - H215 removes `STOPPED.set()` in `stop_the_walk` (every caller).
      - H168–H173 are named `check_controls:` but sit in `command_faults` and `under_gate`.
      - H229 "run_gates: … not run on the work" also affects controls.
    - `test_refusals_budget.py:10-11` says each test's docstring gives "between which two" lines. `test_nothing_to_spare…` has no docstring.

11. **TR6's 164 h estimate.**
    - The arithmetic holds: 347 × 1700 = 589,900 s = 163.9 h. The 347 also holds: 119 automatic plus 228 by hand, from `list`.
    - It leaves out the other 189 removals and the unbroken runs.
    - Its "about 600 s" for test_refusals_run is not stable. All six refusal modules took 557 s in run 1 (load about 8–9) and 167 s in run 3 (load about 10). That makes 600 s for one module high.
    - The 1700 s per removal sits 100 s under the default 1800 s timeout.

12. **Smaller limits of the fixture.**
    - `register_hashes` returns silently when `--hash` fails (`test_refusals_run.py:77-78`).
    - The env pops `OPENPHY_IN_IMAGE` and `OPENPHY_ENV_HOST` and sets `NO_DOCKER` (`:67-72`), so the image and other-machine branches are reached only where a test passes its own env (for example `:448`).
    - The README does not say either of these.
    - `env/inside.py` is outside FILES; it holds a `raise SystemExit` and a `return 1`. README 1 does say that only seven files are searched.

My own fault: in run 1, my `wtr6/run1.sh` sat at the copy's root. The registry check failed on it ("wtr6/run1.sh is under no parcel's directories"). That made 14 test_refusals_run tests fail and made breaks.py stop at its OTHER unbroken check (exit 4). Those results are not counted. Runs 2–4 used clean copies without `wtr6/`. Run 3's local `build/r2/w2.txt` replaced run 2's (the container had started without it). Run 2's text was read in full before that, and its `namesfor.txt` is intact.

## Table 1: my limits (`work\my-limits.md`) against the README and the head of mutate.py in `tree\`

| # | Limit | Answer |
|---|---|---|
| M1 | Only the syntax-tree forms plus MANUAL | stated at README:19, "Only the seven files of FILES are searched. In them, a refusal that is not a `fail()`…" |
| M2 | The raw cross-check count is printed, never refused | a finding (head :4 says "the cross-check, and what is refused", and `cmd_list` does not refuse on it) |
| M3 | An automatic removal takes out only the statement; what follows (a `return False`, `continue`) still declines | stated at mutate.py:38, "Removing a refusal: the statement is replaced by `pass`" |
| M4 | One removal at a time; a second guard is unseen | stated at README:61, "Each removal takes out one statement or one text; a refusal held twice…" |
| M5 | Only the file's modules are run | stated at README:28, "Under a removal only the test modules of its file…" |
| M6 | An error counts as a catch | stated at mutate.py:56, "at least one test that passed on the unbroken tree failed or errored" |
| M7 | CENTRAL is asked for only in modules that are run | stated at README:29-30, "A CENTRAL test of a module the run does not run is not asked for" |
| M8 | A skip is no catch; platform-only tests | first half stated at README:42, "A test that passed on the unbroken tree and skips under a removal is not a catch"; platform half a finding |
| M9 | The unbroken run does not show a test passes for its named reason | stated at README:34-35, "…even one that fails for another reason than the refusal removed" |
| M10 | An error outside a method is UNNAMED or UNLOADED | stated at mutate.py:61, "UNNAMED  the run failed (an exit code that is not 0, or an error that names no test method)" |
| M11 | TIMEOUT; a runner killer | stated at README:36, "A removal that only makes the tests slow beyond `--timeout` is TIMEOUT" |
| M12 | LIMITED shows only its tests | stated at README:32, "A removal in LIMITED runs only the tests named for it" |
| M13 | NOT_LISTED and NOT_REFUSALS rest on argument | stated at mutate.py:32-33, "NOT_LISTED says, for each place a reader may take for a refusal and that is not listed, why it is not one" |
| M14 | `--names-for`: duplicate keys, unknown ids, non-object maps, map not hashed, positional ids | a finding |
| M15 | Tree hash coverage | stated at README:44-46, "The tree hash covers the files removals are made in, the test modules and `mutate.py`, not the other files the tests read" |
| M16 | What the copy leaves out | stated at README:52-54, "The copy leaves out .git, .ledger, build, `__pycache__`…" |
| M17 | Harness tests are run on the unbroken tree only | stated at mutate.py:50, "runs the tests of the removal's file there (TEST_FILES and NEW_FILES: only those modules" |
| M18 | The fixture's re-hash, and its env (IN_IMAGE, ENV_HOST) | re-hash stated at README:65, "In tests/test_refusals_run.py the copy's registry is given the made-up gates' hashes again"; the env part a finding |
| M19 | `register_hashes` ignores a failing `--hash` | a finding |
| M20 | Warnings go to stderr in called() | stated at README:69, "In tests/test_refusals_env.py a warning raised while env/run's code runs is printed on stderr" |
| M21 | breaks.py: nothing tests it; OTHER counts errors | first part a finding (dropped since before:36); "not the tests' assertions" stated at README:63; errors counted a finding (README:4-7 says the opposite) |
| M22 | An entry's name against its code is checked by nobody | a finding |
| M23 | Counts are of one platform | a finding (README:47 covers only the machine line) |

## Table 2: earlier limit lists found again in `tree\`

| Earlier item | Found in tree |
|---|---|
| before README 1 (:16), "A refusal that is not a `fail()`…" | README:19, "Only the seven files of FILES are searched." |
| before 2 (:18), the unreachable example | README:22, "A removal that cannot change what the code does is SURVIVED"; example updated at :24-25 |
| before 3 (:21) | README:28, "Under a removal only the test modules of its file" |
| before 4 (:23) | README:32, "A removal in LIMITED runs only the tests named for it" |
| before 5 (:24) | README:34, "Outside CENTRAL, any test that passed…" |
| before 6 (:26) | README:36, "…is TIMEOUT, not CAUGHT" |
| before 7 (:27) | README:39, "The unbroken run is made twice for every group" |
| before 8 (:29) | README:44, "The tree hash covers the files removals are made in" |
| before 9 (:32) | README:47, "The machine line names the image env/kits.json pins" |
| before 10 (:34) | README:49, "A by-hand removal is tied to the words of the code it quotes" |
| before 11 (:36), "…the harness tests that hold `breaks.py` itself are none" | **not found**: README:63 keeps only the first half (finding 3) |
| before head :4-7 (usage) | head :4-7 (now `-I -B` and `--names-for`) |
| before head :26 (`return N` in gates/run and env/run) | head :28-30 (EXIT_CODE_FUNCTIONS; its new clause is false for spec/budget.py, finding 5) |
| before head :29 (NOT_LISTED) | head :33 |
| before head :39-41 (a private copy) | head :48-52 (one reused copy, as WTR4 asked) |
| before head words :46-52 | head :56-69, widened (skips, killers, CENTRAL not in this run) |
| TR5 1–13 | README items 1, 2, 3, 4, 5, 6, 7, 8, 9 and 10, 11, 12, 13, 14 in that order (lines 19, 22, 28, 32, 34, 36, 39, 42, 44 and 47, 49, 51, 55, 61), each quoted as above |
| TR5 14, "Nothing holds breaks.py itself" | **not found** (finding 3) |
| TR6 1–14, 16–18 | README lines 19, 22, 28, 32, 34, 36, 39, 42, 44, 47, 49, 51, 55, 61, 65, 69, 72, with the words TR6 quotes. Item 13's line "262" is wrong (finding 10). |
| TR6 15 | first half at :63; "nothing tests breaks.py" **not found** |

## Case lists beside each rule

| Test | The code's own list | Cases | Member with no case |
|---|---|---|---|
| not a list of words (`test_refusals_run.py:905`) | `gates/run:520`: not a list / empty / a word that is not text | `"… passed"`, `[]` (and test_run:978-979, the same two) | **a word that is not text: none anywhere** (H170 and M8 survive) |
| kept run missing (:268) | `under_gate` and `path_in_tree`: not a path, empty, backslash, absolute or drive, `.`/`..`/empty part, does not exist, not a regular file, outside the gate | does not exist here; test_run:921-942 covers absolute ×2, `..` ×2, a directory, outside the gate ×2, backslash, empty, `7` | drive letter and `.`/empty part only in P.test_path_in_tree_names_each_reason |
| pycache (:917) | two clearings, `gates/run:1500` and `:1150`; `__pycache__` with and without a source | both plants, one run | **which clearing removed them** (H65 and H240 survive) |
| no kept run (:254) | `controls_of:1247`, `not kept or not isfile` | file removed during the run | `not kept` is unreachable after R3 |
| kept run differs (:277) | `old != new`, first difference index | difference at line 1 | a difference after line 1 (M3 caught only by test_run) |
| floor (budget) | `ours < line - TOL` | 0.5 (met), 1.5, 5 TOL | a widening below 1.5× (M5 survives) |
| ceiling | `ours > line + TOL` | 0.5 (met), 1.5 TOL | a widening below 1.5× (M4 survives) |
| Positive | `_positive`: not int or float, bool, not > 0, NaN, inf | "50", inf range, inf limit; bool and 0 at test_budget:734-735 | NaN (NOT_LISTED as a second copy); a negative number (0 covers `not > 0`) |
| env warning (:145) | `called()` sends warnings to stderr and puts the printer back | gate M's printer | a stand-in `speaks`, not env/run (env/run warns nothing of its own) |
| made-up files (:172) | R3 under each gate; hashes equal `--hash` | every registered gate | hashes taken once only (FB6 missed) |
| copy's command (:164) | argv; env with NO_DOCKER, without ENV_HOST and IN_IMAGE | one call | IN_IMAGE not asserted (FB3 is caught by 3 other tests) |

## Figures

| Where | As written | Source | Redone |
|---|---|---|---|
| README:19 | "seven files" | `mutate.py:92` FILES | 7 ✓ |
| README:57 | "the six of tests/test_env.py" | test_env:247, 293, 311, 334, 381, 387 have `-I -B` | 6 ✓ |
| README:58 | "lines 219 and 262", "line 53" | test_env | 219 ✓, **226 ✗**, 53 ✓ |
| mutate.py:518-520 | "three cases" | test_refusals_run:908 | **2 ✗** |
| TR6-report:8, 156 | "Ran 765 tests", "skipped=2" | run 3 | 765, OK (skipped=2) ✓ (1062.994 s at load about 10; their 2298.373 s not redone) |
| TR6:8, 156 | "59 of 59" | run 3 breaks.py | 59 of 59 ✓ |
| TR6:84 | 536 removals, 536 distinct, 56 central, 0 not refusals, manual not applying 0 | run 1 `list` | same ✓ |
| TR6:153 | harness 56 tests, same names; test_env 19, skipped 1 | run 1 | 56/56 same; 19, skipped=1 ✓ |
| TR6:87, 91 | 2 removed, 54 added | TR5:64 gates/run 176 by hand; `list` 228 | 176 − 2 + 54 = 228 ✓ |
| TR6:93-100 | condition 12, filter 4, regex 9, figure 1, clearing 1, other 27 | MANUAL comments (`work\forms.py`) | 12, 2 + 2 unlabelled, 9, 1, 1, 27 ✓ (sum 54) |
| TR6:102 | 45 with a test, 9 none | MANUAL comments | 9 "none found" ✓ |
| TR6:106 | 79 entries; 68 / 10 / 1 | tr6-names-for.json | 79 keys ✓; 68 + 10 + 1 = 79 ✓; 10 survivors listed ✓ |
| TR6:185 | 347 gates/run removals | `list`: automatic 119 + by hand 228 | 347 ✓ |
| TR6:185 | 1100.6 s | OC5-report:161, "1100.614s" | ✓ |
| TR6:185 | about 600 s for test_refusals_run | runs 1 and 3, all six refusal modules | 557 s and 167 s: not stable, high for one module |
| TR6:185 | 1700 × 347 ≈ 164 h | arithmetic | 163.9 h ✓ |
| TR6:186 | 17 ids, 19 × 600 ≈ 3.2 h | id list | 17 ✓; **17 × 600 = 2.8 h ✗** |
| TR6:46 | mutate.py line 1086 | mutate.py | **1311 ✗** |
| TR6:50, 52, 59 | mutate.py lines 47, 43, 14 | head | ✓ |
| TR6 B and E | test_refusals_run :60, :74, :89, :125, :164, :172, :254, :268, :905, :917; test_refusals_env :57, :145 | tree | ✓ |
| TR6:105 | harness test :566 | tree | ✓ |
| TR6:126, 171-174 | gates/run :652, 1474-1479, 1494-1495, 1248; env/run :231 | tree | ✓ |
| TR6:129, 134 | test_gate_m :2248 (`main_with`) | test_gate_m | inside `main_with` (def at 2210), at the `check.main` call ✓ |
| TR5:121-130 | 287 × 363 = 104,181; 64 × 17.6 = 1,126; 21 × 15.7 = 330; 17 × 6.4 = 109; 78 × 0.47 = 37; total about 107,800 s, about 30 h | arithmetic | ✓ (107,833 s, 29.95 h); 287 + 64 + 21 + 17 + 78 + 9 = 476 = 477 − 1 ✓ |
| test_refusals_budget docstrings | 0.5, 1.5, 5 TOL against 2× and 10× removals | mutate.py:355, 844, 850 | ✓ |

## Per point

1. **The by-hand list.**
   - MANUAL has 307 entries (before: 138). Against before: 169 added, 12 re-quoted, 0 removed. The 2 TR6 removed were TR5's.
   - Both removed refusals are really gone: `path_in_tree` has no realpath branch, and `controls_of` has no script check. Their work is now done by R3 (`command_faults`) and R2 (`not_source_text`).
   - NOT_REFUSALS is empty. The message it held is now `registry_faults:554`, which can be reached; it is H257, which no test holds (my M9 agrees).
   - The exit-code rule leaves out: `gates/run:1087`, `:1093`, `:1099`; `env/run:106`; `spec/budget.py:1630` and `:1635` (finding 5).

2. **Is the list whole for gates/run?**
   - I read 45 random code lines (`work\coverage.txt`) and the functions of R1–R6.
   - Every unlisted refusal I met is in NOT_LISTED or is a second copy of a listed one. `command_faults:525` is held only through H171.

3. **Do the tests fail for the reasons their names give?** See the case table and findings 1 and 2.
   - Several gate_copy tests sit beside the R3 early refusal: the command test, the kept-run test and the registry-cannot-be-read test. I read their assertions; each asserts its own words.
   - The no-kept-run test reaches the comparison: M2 and M7 are caught by assertion.

4. **Removals run.**
   - Run 2, `--names-for` on 16 ids: 13 CAUGHT; SURVIVED H65, H170 and H240.
   - Of TR6's run-C survivors:
     - H75 is CAUGHT by its CENTRAL test `R.test_a_gate_that_needs_the_image_is_not_run_when_the_environment_is_not_as_pinned`, which is already in the tree.
     - H174 (an empty kept-run file): by reading, no test writes one.
     - H222 (pass lines unreadable mid-run): by reading, no test makes them so.
   - My 9 removals:
     - M1, M2, M3 and M7 are caught by assertion (M3 only by test_run).
     - M4, M5, M6, M8 and M9 survive.

5. **Can the harness count wrongly?**
   - `--names-for` input faults: finding 4.
   - A map value given as a string is iterated character by character (by reading).
   - `tally`, `verdict` and `cmd_run`'s NOT RUN and DIED paths read correctly at the inputs I tried: workers 0, everything not applied, a worker raising.

6. **The harness's own tests and breaks.**
   - The harness tests ran twice in run 1: 56 tests each time, names the same.
   - breaks.py gives "59 of 59" (run 3).
   - My 14 breaks:
     - Caught by an assertion: 9 (Kc, Kd, Ke, Kg, Kh, FB1–FB4).
     - Caught only by an error: 1 (Ka).
     - Missed: 4 (Kb, Kf, FB5, FB6).

7. **What the fixture hides.**
   - README 16: hash changes. That limit is stated, and the gate-change test (:752) is built without gate_copy.
   - Further, not stated: the IN_IMAGE and ENV_HOST branches, and the silent `--hash` failure (finding 12).
   - README 17 hides nothing of env/run's own refusals: env/run raises no warnings.

8. **Children's flags and files left behind.**
   - Every child of the refusal tests, mutate.py and breaks.py has `-I -B` (searched with Python, `work\children.txt`).
   - test_env:219, 226 and 53 have no `-B`. That is stated, but with a wrong line number.
   - Files left behind: finding 9. The tree copies were left unchanged (runs 1 and 3).

9. **Is the text true?** Findings 3, 5, 6, 10 and 11, and the Figures table.

10. **The merge.**
    - The refusal modules ran whole: "Ran 295 tests in 166.767s", OK (run 3).
    - The whole of `tests/`: "Ran 765 tests in 1062.994s", "OK (skipped=2)". The skips are test_env OneCall and test_p0a Seams. I ran it once, because the merge brought in other rounds' work.

## Not checked

- The 2298.373 s and 2519.707 s run times. TR6's run C beyond the 16 ids of my own map. The other 63 ids of tr6-names-for.json (10 spot-checked by name only).
- Any whole removal run.
- H174 and H222 were not run (by reading only).
- M6 and M9 against the whole test_run module.
- Every MANUAL entry's name against its code (only the gates/run function prefixes were compared by script).
- TR5's line citations at its own commit.

## Ran versus read

All runs were on aibox in the pinned image, through the start gate, one at a time. Times are UTC; load is the one-minute figure.

| Run | Time | What | Load |
|---|---|---|---|
| 1 (work\a) | 04:40–04:53 | `list`; harness ×2; breaks.py; refusal modules; test_env; listings | 6.6–9.0 |
| 2 (work\b) | 04:56–05:00 | 8 harness breaks, 6 fixture breaks, 9 removals, `--names-for` probes, 16-id `--names-for` run | 8.4–13.8 |
| 3 | 05:02–05:27 | breaks.py; refusal modules; OTHER by assertion; whole `tests/` | about 10 |
| 4 (work\a) | 05:30–05:48 | 6 removals against test_run and test_budget tests; M8 against test_run plus test_refusals_run | 8–10 |

- Run 1's test_refusals_run and breaks-OTHER results are void, by my own `wtr6/` file.
- Bookings B1196 and B1202 were released at 22:50.
- On the desktop I only read files, ran scripts of a second or two (`work\*.py`), and held an idle ssh client while waiting.
- Everything else in this report was read, not run.
