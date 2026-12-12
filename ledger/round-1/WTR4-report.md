Saved by the lead from WTR4's last message of 2026-12-10 (saved within minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the agent's own transcript. WTR4 is the verifier of
the refusal harness after its fourth round (brief-WTR4.md), on a copy of the branch tests-refusals-4 at 8e9e7ba in
which the lead had planted errors (key-WTR4.md, hashed in the ledger before the copy was planted; not shown to the
verifier). The report's "&lt;" and "&gt;" are as the message carried them.

# WTR4 report: the refusal harness after its fourth round

I ran three gated runs on aibox in the pinned image. They were booked as B1114 (13:52 to 15:45) and released at 14:33:48.
- **Run A** (copy c1, unchanged): 21:02 to 21:20 UTC.
- **Run B** (copy c3, the same tree plus my own removals added to MANUAL): 21:22 to 21:28 UTC.
- **Run C**: run B's four groups again, 21:31 to 21:33 UTC.

Before 14:30 I made some short local runs on the desktop: the harness tests twice, `list`, my 12 breaks of `mutate.py`, my 3 extra harness tests, and the four budget removals against `test_refusals_budget.py`. `tree\` was left as received.

## Findings, most serious first

1. **H118 SURVIVED. The report's "spec/budget.py: 56 of 56 caught" (run E) is not reproduced.**
   - Run A, `--tests new --file spec/budget.py` on the unchanged tree, ended "55 of 56 caught: NOT ALL". It recorded: `SURVIVED H118 spec/budget.py, by hand: the smallest pulse is allowed no more than the tolerance  failing 0 [Ran 70 tests; OK]`.
   - The cause is in `tests/test_refusals_budget.py:52-54`. The test for "more than the tolerance is refused" sets the shortest pulse at `check_at(50.0 * TOL)` under its line.
   - H118 widens the allowance to `10 * PULSE_TOLERANCE_UI`. An offset of 50 tolerances is still refused under that removal, so the test passes with the removal in place.
   - The test cannot fail for the reason its name gives unless its offset lies between 1 and 10 tolerances.
   - The same reading, run locally, also passed all four tests under H118.
   - So the claim "each new part shown caught by a named test" fails for one of the four new budget tests.

2. **The unbroken run's two sets of names are compared for the first file group only.**
   - In `mutate.py:1005-1021`, `names_seen` is made once, outside the loop over groups. It is appended to on every run but always compared as `names_seen[0] != names_seen[1]`.
   - For the second group onward, including the harness's own tests in every run, names that change between the two runs are never compared.
   - My test `Twice.test_names_that_change_in_the_second_group_only_stop_the_run` (stand-ins as in the harness tests; only the harness group's names change) failed: exit 0, the run went on and ended "1 of 1 caught". It should have exited 4.
   - The head (`mutate.py:37-39`) and README item 6 (`README.md:25`) both say the two runs must name the same tests.
   - The harness test for this (`test_refusals_harness.py:187`) changes names in every group, so it cannot see the fault.

3. **Three listed "refusals" are not refusals, and one more removes nothing that matters. A whole run can never reach N of N.**
   - AR777, AR783 and AR789 are `return 1` in `remove_quietly` (`gates/run:777,783,789`). That is a count of removed files, which nothing reads; the auto-lister takes any `return <int>` in `gates/run` as an exit code.
   - Run C: all three SURVIVED (5 clearing tests by name).
   - H68 ("a gate is run without writing compiled files") removes the `-B` in `gates/run:796`. Since OC3 put `-B` in `PY` (line 54), that `-B` is a second copy. Run C: H68 SURVIVED.
   - Neither `list` nor the README says any of this. AR439 (unreachable) adds a fifth certain non-catch in a whole run.

4. **OC3 refusals that the list never removes, or removes with no test that holds them.** Run B/C, by name:

   | Refusal | Listed? | Result |
   |---|---|---|
   | `gates/run:654`, fail "the lead's tests (tests/) were not run" (OC3's A) | listed (AR654) | SURVIVED in run C; no test asserts its words (grep), and with it gone a failed clearing silently skips the lead's tests |
   | `gates/run:672`, clearing before a gate's own tests | not listed | my H149: SURVIVED |
   | `gates/run:889`, `if done:` (a gate whose directory went is not counted as run) | not listed | my H138: SURVIVED |
   | `gates/run:54`, `PY`'s `-B` | not listed | my H139: CAUGHT by two tests |
   | `gates/run:652`, clearing before the lead's tests | not listed | my H140: CAUGHT |
   | `gates/run:775`, the `islink` guard | not listed | my H148: CAUGHT |

   - The report's "OC3's refusals: 15 of 15" counts only the ones the brief listed.

5. **The head of `mutate.py` gives a false exit code.** `mutate.py:60` says "3 when the unbroken tree does not pass". The code returns `finish(4)` (lines 1016, 1021, 1028), and the harness tests assert 4. The text in `before\` said 4; the round changed it to a wrong value.

6. **A limit was removed from the README.**
   - The report's limits list (`TR4-report.md:118`) gives "3. Only the file's own test modules are run: stated, README line 21".
   - The README has no such item: line 21 is the LIMITED item. The report's later line numbers are all two higher than the README's, which fits a two-line item taken out.
   - That limit is stated nowhere a reader would look. The head only says "the tests that bear on its file are run there".
   - Run A shows a consequence: AP116 under `--tests new` was MISSED although both of its new tests failed, because its CENTRAL test in `test_p0a` was not run. No text says so.

7. **`list` refuses a LIMITED name that matches no removal; `run` does not.**
   - The check exists only in `cmd_list` (`mutate.py:667-668`), not in `list_refusals`.
   - My test `test_run_refuses_a_limited_name_of_no_removal`: `cmd_run` went on and exited 0.
   - Also, nothing checks that LIMITED's tests passed on the unbroken tree, though the comment at `mutate.py:409` says they are among those it must pass. Under `--tests existing` they are never run there, so H15 could only be UNNAMED. My test showed the verdict is not CAUGHT, so it is conservative, but the comment is false.

8. **The round's new harness code is mostly unheld by its own tests.** I made 12 breaks of the round's new code in `mutate.py`, one at a time, each run against `test_refusals_harness`.

   | Result | Breaks |
   |---|---|
   | Caught by name and assertion | K2 (twice-run compares a run with itself), K11 (LIMITED runs the file's tests too), K12 (machine line without the digest) |
   | Errors only (11 tests ERROR, none fails an assertion) | K1 (unbroken run made once) |
   | Nothing fails | K3 (LIMITED duplicate-name refusal gone), K4 (`list`'s LIMITED no-removal refusal gone), K5 (LIMITED mark written in a `--names` run), K6 (LIMITED takes precedence over `--names`), K7 (any value of OPENPHY_IN_IMAGE reads as "in the image"), K8 (local time labelled "Z (UTC)"), K9 (runner without `-I`), K10 (clean set keeps only the first group's names) |

   - K8 matters because the date test (`test_refusals_harness.py:179`) checks only the format, so a local time labelled UTC passes.

9. **"`-I -B` on every Python child" is not true of the tests' children.**
   - Without `-B`: `tests/test_run.py:79, 518, 671, 760, 1169, 1327`; `tests/test_env.py:247, 311`; `tests/test_gate_m.py:1411, 1612`; `tests/breaks_gate_m.py:520`.
   - Without `-I` as well: `tests/test_env.py:293, 334, 381, 387`.
   - TR4's own brief (`brief-TR4.md:64`) sets this as a rule for every process a test starts.
   - These children write into the tests' own temporary copies. In runs A, B and C, `find` found no `__pycache__` or `.pyc` in the sent copy, but my direct run of six modules errored on import (see "not checked"), so that check is weak.

10. **Smaller text faults.**
    - The CENTRAL comment (`mutate.py:397-400`) says printing, compiled files and `spec/budget.py` are "not on the list". They now are (H60–H62, AR764, H117–H121).
    - The head's usage line (`mutate.py:5`) omits `--names`, and line 9 shows the run without `-B`.
    - The head says each removal gets "a private copy of the tree" (line 40). Each worker reuses one copy for all its removals.
    - Report point 4 says LIMITED "saves about 90 s / 360 s". By the file's own comment (lines 406-408) H15 otherwise ran past the 1800 s timeout, so it saves about 1800 s.
    - The estimate: 166 × 365 s is 16.8 h, not 16.7 h. The sum is about 18.8 h, not 18.5 h.
    - The budget's 18 s per removal was measured under `--tests new`. The whole-run command uses `--tests all`, which adds `test_p0a`.
    - `spec/budget.py:20-30`'s docstring still describes pulse_capture_sigmas, the eye and the deterministic-jitter limit, which round 4 says are gone.

11. **Equivalent and unlisted figures in `spec/budget.py`.**
    - My M7 (floor allowance ×2) and M10 (ceiling allowance ×10) SURVIVED `test_budget` plus `test_refusals_budget` (run B).
    - Parts of refusals that are conditions within a raise are not listed, though the same kind is listed for `profile.py` ("a bool is not a number"): `budget.py:461` (bool, NaN, inf in `_positive`) and `:472` (the key set's lower bound against its upper bound).
    - My M8 (`nothing_to_spare` without `abs`) turned out equivalent: a negative room beyond the tolerance has already been refused. It is not a finding.

## Limits (my list, written to `work\my-limits.md` before reading the README and the report)

| # | Limit | Ended |
|---|---|---|
| L1 | Only the seven files are searched | stated at `mutate.py:1-2` |
| L2 | Found by syntax only; anything else only if in MANUAL | stated at `README.md:16-17`, `mutate.py:22-28` |
| L3 | A raise inside a `match` case is never found (the walk skips cases) | a finding |
| L4 | One statement replaced by `pass`, one at a time; a second guard cannot be shown | stated at `mutate.py:31-33` and `:382-384` |
| L5 | Outside CENTRAL any failing or erroring test is the catch | stated at `README.md:22-23`, `mutate.py:45` |
| L6 | Only the mapped modules run under a removal; a CENTRAL test outside them gives MISSED | a finding (finding 6) |
| L7 | LIMITED runs three tests; its tests are not checked to pass on the unbroken tree | first half stated at `README.md:21`; second half a finding (finding 7) |
| L8 | A test that skips is neither a pass nor a catch | a finding |
| L9 | The harness's own tests run on the unbroken tree only | stated at `mutate.py:695` |
| L10 | A worker's copy is reused across removals | a finding (the head says otherwise) |
| L11 | A flaky test can be a catch | stated at `README.md:25-26` |
| L12 | The copy leaves out .git, build, *.log, *.raw | a finding |
| L13 | The header's image line comes from the environment variable; the tree hash leaves out data files | stated at `README.md:27-31` |
| L14 | A hang is TIMEOUT | stated at `README.md:24` |
| L15 | SAME TEXT sees only identical texts, not a removal that changes nothing observable (AR777/783/789, H68) | a finding |
| L16 | Children of tests are not run with `-I -B` | a finding (the head, lines 41-42, says otherwise) |
| L17 | A test that kills the runner leaves the rest unrun | a finding |
| L18 | A catch can be for a reason other than the refusal | stated at `README.md:22-23` |
| L19 | `--names` runs only those tests, on the unbroken tree and under each removal | stated at `mutate.py:14-16` |

`before\` had no README and no limits in the head that the new text dropped.

## The eight points

1. **The by-hand list.**
   - I compared every MANUAL entry with `before\`: 138 entries now against 137 before. That is 6 new non-budget entries, 8 renamed budget entries, 12 quoted again, 13 gone by name, and 5 removed with a comment.
   - I read all 20 budget entries against `spec/budget.py`, and all of them match their names.
   - The five removed entries are gone from the code; only the stale docstring at `budget.py:27` remains.
   - H68 removes nothing that matters (finding 3). H78 and H79 change only the message; the test asserts the message, and both were CAUGHT.

2. **Is the list whole?**
   - In OC3's code I count 11 refusals that are not a `fail` or a `raise`: the newline, the cap, the leading zero, `check_controls` in every run, the selection, `PY`'s `-B`, two clearings, `if done`, `islink`, and the walk not dropping a gate. The list holds 5 of them (H77–H81).
   - In `spec/budget.py` the conditions within a raise are not listed (finding 11).
   - AR439 cannot be reached: the only call of `check_controls` is at `gates/run:527`, after the musts line at 523 (`c.get` on a control that is not an object raises, and the guard turns it into "registry could not be checked").

3. **Do the round's tests fail for the reasons their names give?**
   - I read 9 new or mended tests. H118's test cannot fail (finding 1).
   - H117's tests catch only by ERROR: the SystemExit is not an assertion.
   - `test_the_transmit_figure_counts_the_pad_s_loss` catches through its sum assertion. Its second assertion, "more than 0.110 by the pad's loss", checks only > 0.111.
   - The two "stale" tests were not loosened. The controls test now asserts no "gate M, control", no FAIL, and exit 3. The usage test asserts all three forms.

4. **Removals run.**
   - The tree's own removals, 76 in all:
     - `spec/profile.py`, `--tests all`: 61 of 61 caught.
     - `spec/budget.py`, `--tests new`: 55 of 56 (finding 1).
     - AP116 under `--tests new`: MISSED.
     - OC3's 15: all caught.
     - H60, H61, H62, AR447: all caught.
     - H80 and H15 (by name): caught.
     - AR1021, H12, H13: caught.
     - AR654, AR777, AR783, AR789 and H68 SURVIVED; AR786 was caught.
   - My own removals: 12 (M1–M12). Caught: M2, M3, M4, M5, M6, M9, M11. SURVIVED: M1, M7, M10, M12, and M8 (an equivalent removal).

5. **Can the harness count wrongly?**
   - I read `cmd_run`, `verdict`, `tally`, `machine`, `list_refusals` and `cmd_list` whole.
   - The faults are findings 2 and 7, AP116's MISSED, and finding 9.
   - `tally` and `verdict` are sound for what they are given.

6. **Can the harness's own tests fail?**
   - The harness tests ran twice on aibox: 39 and 39, with the same names (and twice locally, also the same).
   - `breaks.py` ended "29 of 29 breaks caught by the tests named for them", the same as the report.
   - Of my 12 breaks, 3 were caught by an assertion, 1 by errors only, and 8 were missed (finding 8).

7. **The change to `spec/profile.py`.**
   - Callers: `profile.py:188-308`. Because the loader refuses NaN and Infinity, and the schema pass refuses inf, only direct construction of `Quantity` sees a difference.
   - What changed:
     - A range with NaN in it is now refused as "not finite"; before, it was refused as "high to low".
     - A range [inf, x] or [x, -inf] is now refused as "not finite"; before, as "high to low".
     - String ends such as ["10", "9"] were let through by the old string comparison and are now refused.
   - No range that was refused before is now let through.
   - H45 was CAUGHT; my M6 was CAUGHT by 2 tests.

8. **Is the text true?**
   - `list`'s counts match the report: 347, 347 distinct, 51 central, none refused.
   - The text faults are findings 5, 6 and 10.
   - The estimate's arithmetic is redone in finding 10. It rests on one measured removal (AR902), a budget figure from another test set, and an unmeasured 60 s for 64 removals. It also does not know that AR777, AR783, AR789, AR654, H68, AR439 and H118 will each fail to be caught.

## What I did not check

- No whole removal run, and no `--tests all` run of a `gates/run` removal.
- The `env/run`, `sim/spice.py`, `spec/pad.py` and `spec/extractors.py` removals were not run.
- My direct run of six test modules followed by a search for compiled files errored on import (`-I` with `-m unittest` and module names). Its "0 compiled files" shows nothing about those modules.
- Run B's four groups 7, 8, 9 and 2 were NOT CLEAN because my own `wtr4/runB.sh` was a file under no parcel. I re-ran them in run C with the script moved out of the copy first; only run C's results are used.
- I did not trace whether `git` is in the image, so I do not know whether `test_refusals_run.py:642`'s git test is skipped there.
- I met no text in any file that was addressed to an agent.

## Ran and read

- **Ran:** everything listed above, all on aibox through the start gate, except the local runs before 14:30 named at the top.
- **Only read:** every claims file, and the README.

The outputs are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WTR4\work\`: `c1\build\A-*`, `out-B\B-*`, `c3\build\C-*`, `mybreaks-local.txt`, `extra-local.txt` and `my-limits.md`.
