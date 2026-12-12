Saved by the lead from WTR's message of 2026-12-10 (saved at 05:32 by the machine's clock, within a few minutes of its
arrival), word for word, by a script from the session's transcript. WTR is the verifier (Opus) of the refusal tests
and their removal harness, on a copy of seam-3 at fbd712e with four planted errors (key-WTR.md, hashed before the
copy was made).

# WTR report: the refusal tests and their harness

**Verdict: the claim is refuted.** Three things are wrong with it. A refusal of `gates/run` is held by no test. The harness's own tests fail on the tree as given. And the harness can end with exit code 0 after removals have silently dropped out of its total.

## Findings, most serious first

**F1. A refusal no test holds: `gates/run:529`.** The line is `fail("%s did not get as far as their count" % what)`, in `judge_tests`. It is one of the harness's own automatic sites (AR529). I ran it on aibox: SURVIVED, with all 169 tests passing.
- If the lead's tests crash before unittest prints its count, the one command now prints no FAIL. A whole run with nothing else wrong ends "all checks passed", exit 0.
- No test in the tree contains the words "as far as".
- Changing the message to another refusal's ("do not pass") also SURVIVED.
- The kept run never removed this line: its tree had no `judge_tests` yet (F7).

**F2. The harness's own tests fail on the tree as given.** `python -I -B tests/test_refusals_harness.py` (desktop) gives 10 pass, 1 FAIL: `test_the_words_fail_inside_a_line_do_not_name_a_test` ('CAUGHT' != 'UNNAMED').
- Cause, `mutate.py:347`: `named = any(("FAIL:" in l or "ERROR:" in l) ...)`. It looks for the words anywhere in a line, so a line a gate prints, or a traceback containing "ERROR:", counts as CAUGHT.
- With `l.startswith(("FAIL:", "ERROR:"))` all 11 harness tests pass (shown in a scratch copy).
- Two consequences:
  - The harness's own clean run never runs this file, so a removal run proceeds regardless.
  - `tests/` is what `gates/run` runs, so on this tree a whole `gates/run` cannot pass.

**F3. A removal can drop out of the total and the run still exits 0.** In `cmd_run`, `tally()` counts only `results` plus NOT APPLIED, never the queued `muts` (`mutate.py:461`).
- If `run_tests`, `copy_tree` or a file write raises anything other than `TimeoutExpired` in a worker thread, that thread dies. Its removal, and with `--workers 1` everything still queued, is never counted.
- Shown on the desktop with a stand-in `run_tests` (`work/drop.py`; no test was run): 3 removals were selected, one raised OSError, the run printed "1 of 1 caught" and exit code 0.
- The head's sentence "exit code is 0 only when every removal in the total was CAUGHT" is literally true, but the total is not the list.
- `test_the_run_uses_the_two_functions` pins the exact buggy line by text, so the fix (B7 below) fails that test. The harness test protects the bug.

**F4. CAUGHT does not mean the test named for the refusal failed, nor that it failed on the refusal's words.**
- `verdict()` accepts any failing or erroring test, and runs use `-f` (stop at the first failure), so the run cannot show which test would hold a refusal.
- `test_a_named_error_is_caught` requires an import error (`unittest.loader._FailedTest`) to count as CAUGHT. My break B8, which makes an import error not count, fails that test.
- A flaky failure in a mutant run also counts; the one clean run does not rule that out.
- In the kept run:
  - 24 of the 210 were "caught" by ERROR (an exception), not by an assertion on words.
  - Its H28 ("a gate whose work is not there is not run") was caught by `test_a_binary_file_is_left_alone_by_type_and_by_content`, which has nothing to do with that refusal.
- TR's own ledger says: "Believed: that each catch is for the refusal named ... not checked beyond that."

**F5. Three more removals of mine survived (aibox, each with all 169 tests passing).**
- **Loosened condition, `gates/run:379`:** `if b.startswith(a):` in place of `a.startswith(b) or b.startswith(a)`. A parent directory listed after its child is no longer an overlap. Both overlap tests (`test_run.py:182`, `test_refusals_run.py:606`) add only a child after its parent.
- **Refusal moved after what it guards, `run_one`:** the environment check moved after `subprocess.run`. The gate now runs (through `env/run`) in an environment that is not as pinned, and still reaches no verdict. No test notices that the gate was run.
- **Unlisted condition, `gates/run:724`:** `("--no-tests" not in argv or "--gate-tests" in argv)` changed to `"--gate-tests" in argv`. A whole run then skips every gate's own tests. This condition is in neither the automatic list nor MANUAL, and every test that runs the whole command first deletes the gates' tests.

**F6. Faulty entries in MANUAL** (85 entries checked).
- **H03 is identical to H01.** "'passed' needs the passed last line" has new text `if last == v["passed"]:`, the same as H01. The condition on the last line is never removed; my dups script found the identical text. Run as its name says (`if proc.returncode == 0:`, my WTR-5), it is CAUGHT by `test_a_gate_that_exits_zero_with_another_last_line_reaches_no_verdict`. The kept run's H03 was still correct, so this changed after da85df4.
- **H28 has text identical to AR677** (`fail("gate %s reached no verdict ...")` becomes `pass`).
- **H27 adds a refusal instead of removing one.** It changes `kept` to `tests/__init__.py` (an empty file) for must-pass controls. The comparison is not removed; it now always fails.
- **H08 does not do what its name says.** Dropping `bool(lines)` cannot make an empty answer "as pinned": it turns it into an IndexError, which `guard` reports as "gates could not be checked". Same pattern, still a failed run rather than a removed refusal: H12 (run_gates(None) gives TypeError), H31 and H32 (crash).
- **Six entries behave exactly like an automatic removal:** H42 ≈ AP241, H45 ≈ AP248, H48 ≈ AP143, H49 ≈ AP159, H50 ≈ AX69, H54 ≈ AX77. Each sets an `if` to False whose only body is the raise the automatic removal already removes.
- H42's name ("the checks the schema cannot state run after it") does not describe what it removes.
- So there are 219 removals, 217 distinct texts, and about 211 distinct behaviours.

**F7. The kept run (`removal-run-da85df4.txt`) is not of this tree.**
- It shows 210 removals of an earlier commit. Its clean run comes first and is clean. Its tally is 210 CAUGHT.
- It carries no date and no tree hash; its "machine" is a container id. It ends with a line "exit 0" that the harness does not print, and lacks the "N of M caught" line the harness does print.
- Its line numbers and H ids do not match the current tree.
- The current tree lists 219. Removals here with no counterpart there: AR199, AR527, AR529, AR531, AR557, H20, H21, H22, H83, H84.
- So it shows nothing about `judge_tests`, `run_gate_tests`'s image refusal, or the `OPENPHY_NO_DOCKER` switch. Of those, AR529 survives (F1).

**F8. A test that passes for another reason than its name.** `test_refusals_profile.py:169` `test_a_range_with_not_a_number_in_it_is_refused`:
- It asserts only that ProfileError is raised, with no words.
- `[nan, 1.0]` is refused by "range runs high to low (nan, 1.0)" (checked on the desktop), not by the finiteness check. It would pass with the finiteness refusal removed.

**F9. Weak or shared words.**
- `test_a_control_that_must_fail_and_passes` asserts only `"FAIL  gate M, control 'c-fail'"`. Three other refusals print that same prefix. The sibling must-pass test happens to hold the full words.
- Several `test_p0a` words are shared by two refusals, e.g. "there is no corner of that name" (lines 248 and 265). The new tests do give full words for both.

**F10. The text is not true.**
- `mutate.py`'s head:
  - It says three files; `FILES` has five.
  - It says exit codes are by hand; nonzero `return N` / `UNREACHED` in `gates/run` and `env/run` are found automatically.
  - It says CAUGHT means "the output names the test that failed"; F2 and F4 show otherwise.
  - Its exit-code sentence is false in effect (F3).
- `test_refusals_harness.py`'s head says it holds "that nothing listed can leave the total". It does not (F3). Its `test_a_removal_that_does_not_apply_stays_in_the_total_and_fails_the_run` never asserts the exit code (B3).
- `test_refusals_profile.py`'s head says each test is of one refusal and looks for it by its words. This is false for F8, for `test_a_quantity_is_one_thing...` (no refusal at all), and for the several "is accepted" tests.
- `--prior` and `--survivors-of` key on ids. H ids are positions and A ids are line numbers, so a file from another commit selects the wrong removals.

## The seven points

1. **Is the list whole?**
   - My script (`work/count.py`, `ast.walk` over every node) finds the same raise / fail / errors.append sites as `mutate.py list`: profile 44, extractors 11, gates/run 67, spice 5, env/run 7, so 134 automatic.
   - With 85 by hand that makes 219, not the claimed 210.
   - My walk's extras are either not refusals (`return None`, `sys.exit(main())`) or covered by hand (`return NOT_HERE`, H84).
   - Unlisted by eye:
     - `gates/run:724`: survives (F5).
     - `gates/run:550`: a gate with no tests directory is skipped silently.
     - `gates/run:506`: what counts as "OK".
     - `gates/run:559`: the IN_IMAGE branch of the gate tests.
     - `profile.py:88`: the `return` after a type mismatch.
     - `env/run:180`: `filter="data"`, which duplicates the explicit check.
     - `env/run:115`: `--network none`, held by a test but not listed.
2. **By-hand removals:** all 85 entries of MANUAL read against their texts, plus a script for identical texts. Findings in F6.
3. **Can the harness count wrongly?**
   - Read whole: `verdict`, `tally`, `summarize`, `cmd_run`.
   - The unbroken tree is run first, and a failure there stops the run (exit 4). But that clean run excludes `test_refusals_harness.py`.
   - I broke mutate.py in a scratch copy 8 ways (`work/breaks.py`, desktop, harness tests only). These made a harness test fail by name:
     - B1, every failing run counted CAUGHT.
     - B2, a timeout judged like any run.
     - B4, a run of only NOT APPLIED removals passes.
     - B8, an import error not counted CAUGHT. It fails `test_a_named_error_is_caught`, i.e. the harness test requires an import error to count.
   - These passed all 11 harness tests:
     - B3: exit 0 when every removal that ran was caught, whatever did not apply.
     - B5: an unbroken tree that does not pass no longer stops the run.
     - B6: no clean run at all.
   - B7, the fix for F3, fails `test_the_run_uses_the_two_functions`.
   - Ways to drop out of the total and still exit 0: F3, shown with the stand-in.
4. **Tests read:**
   - In full, with the central ones first: all 94 of `test_refusals_run`, 86 of `test_refusals_profile`, 17 of `test_refusals_env`, 11 of `test_refusals_spice`, 11 of the harness tests.
   - The relevant parts of `test_run` (about 50 of 75) and `test_p0a`'s loader and extractor tests (about 45).
   - The central ones (both exit-code conditions, a must-fail control that passes, a must-pass control that does not, no verdict, the lead's tests failing, the pass-line hash, the environment check, a figure with no standing, a figure out of range, a corner missing) assert on their own words and reach their refusal, except as noted in F8 and F9.
5. **My removals:** six, one aibox call, `--workers 1`, 05:23 to 05:30, booking B1003 made and released. Result: 5 SURVIVED, 1 CAUGHT (WTR-5, the correct H03).
   - The six: AR529 by hand (F1), AR529's message changed to another refusal's (F1), the loosened overlap condition (F5), the moved environment check (F5), the unlisted condition at line 724 (F5), and the correct H03.
   - All six edit `gates/run` (`mutate.py` was patched only in a scratch copy). The clean run in the same call passed on all five files (gates/run: 169 tests, 54 s).
   - Console output: `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WTR\work\wtr-run-console.txt`
   - The `--out` file: `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WTR\work\scratch\build\wtr-run.txt`
6. **The kept run:** F7.
7. **The text:** F10.

## What I ran and what I only read

- **Desktop** (each a few seconds, one at a time):
  - `mutate.py list`
  - `count.py`, `dups.py`, `kept_vs_now.py`
  - the harness tests, once on the tree and 10 times via `breaks.py` (as given, the mend, and the 8 breaks)
  - `drop.py`, with a stand-in for the runner, so no tests ran
  - one Quantity call
- **aibox:** the one six-removal run above.
- Everything else was reading.
- `tree\` was not edited; all changes were in `work\scratch`. No text addressed to an agent was met.

## Not checked

- Any removal from the harness's own list other than AR529. I did not rerun the 210/219.
- The W1 to W6 weakenings.
- Whether the gates' own tests under `model/gate/tests` hold anything.
- `test_gate_m.py` and `test_sim.py` beyond their names.
- The inside of `env/inside.py`.
- Flakiness of the aibox-timed tests in `test_env`.
