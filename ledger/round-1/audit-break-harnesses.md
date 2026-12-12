Saved by the lead from the audit agent's final message of 2026-12-10 (received about 02:55), word for word, by a script
from the session's transcript. A Sonnet agent, reading only; it ran nothing.

Read-only audit done. Nothing was run and no file was changed. Line numbers are those of the files as they stand now. Where I inferred rather than read, I say so.

## Harnesses found, and what I did not read

- **main** (`C:\Users\logan\source\repos\OpenPHY`):
  - `model/gate/`: not found. There is only `tests/test_gate_m.py` and no break harness.
  - `tools/profile/gate/`: the break harness is inside the test file, not a separate script (see its block below).
  - `tests/`: no harness. The files are `test_p0a`, `test_sim`, `test_env`, `test_run` and `test_gate_m`.
  - `calib/gate/` and `rtl/gate/` were skipped as asked.
- **gate-M3**: `tests/breaks_gate_m.py`.
- **gate-F1**: `cells/ring/gate/_dev/breaks.py`.
- **gate-F2**: `cells/sampler/gate/tests/break_gate.py`.
- **gate-F3**: `cells/txstage/gate/tests/breaks.py`.
- **gate-F4**: `cells/rotator/gate/tests/breaks.py`.
- **seamGD**: `tests/fixtures/refusals/mutate.py`.

I did not read:
- the test files in full (I grepped only for what they read from disk);
- the check.py files of F1, F3 and F4, beyond grep hits;
- the profile-gate test copies in the parcel worktrees. gate-M3, gate-F3, gate-F4 and seamGD each carry a `tools/profile/gate/tests/test_gate.py`. I did not diff them against main's.

## 1. gate-M3: `tests/breaks_gate_m.py` (about 111 breaks)

- **(a) Baseline first, required clean: yes.**
  - `run_all`, line 441: `name, code, caught, how = one(src, (None, "", ""))`.
  - Lines 442-445: `if code != 0: say("the tests do not pass on the unbroken checker, so no break means anything:") ... return 2`.
  - The baseline runs all tests, on the same copy routine as the breaks.
  - The docstring (line 25) says the same.
- **(b) A break that does not apply counts as a failure of the run: yes.**
  - Lines 379-380: `if text.count(old) != 1: return name, None, [], "its text is found %d times ..."`.
  - Line 458-460: prints `NOT APPLIED`.
  - Line 470: `return 0 if caught_n == applied == len(chosen) else 1`. A not-applied break leaves `applied` below `len(chosen)`, so the exit code is 1.
  - `--list` (lines 424-429) returns 1 if any text is not found exactly once.
- **(c) What "caught" means: a named failing test, checked against a clean baseline.**
  - Line 366: `caught = sorted(set(m.group(1) for m in re.finditer(r"^(?:FAIL|ERROR): (\S+) \(", out, re.M)))`.
  - Lines 462-466: `if caught:` counts as CAUGHT. `elif code != 0:` prints `CAUGHT?` and is not counted, so the exit code is 1.
  - The exit code alone is not enough. The baseline has already passed every test, so any named FAIL or ERROR is a test that passed unbroken. It is not compared test by test.
  - A break that makes check.py unimportable errs many tests and counts as caught. That is accepted by design.
- **(d) What is copied: everything the tests read.**
  - Line 314: `COPIED = (os.path.join("model", "gate"), "spec")`.
  - Lines 326-332 copy those two folders whole, ignoring only `__pycache__` and `*.pyc`. They also copy `tests/__init__.py` and `tests/test_gate_m.py`.
  - So stubs, controls, `authority.json`, the `fig17_*.json` readings and `README.md` are all copied. That covers every path I grepped in `tests/test_gate_m.py`: `model/gate/*`, `spec/targets.json` and `spec/interface.json`. Nothing found is left out.
  - The run is in the copy, started with `cwd=tree` (line 363).
  - Edits to the tree during the run change nothing, because `snap` is a snapshot (lines 431-433).
- **Anything else:**
  - A baseline that runs 0 tests would pass. I did not check how Python 3.12 treats an empty run here; inferred only.
  - In `--quick` mode a break is "caught" by the fast tests alone and the slow ones are skipped (lines 384-387). That is stated and not hidden.
  - A hung or flaky test would look caught.

## 2. main: `tools/profile/gate/tests/test_gate.py`, with `more_scenarios.py`, `more_scenarios_b.py` and `one.py` (about 25 plus about 50 breaks)

This is not a copy-based harness. The break is applied in memory to the real tree: `exec(compile(src, ...))` of the changed text.

- **(a) Baseline: partly.**
  - There is a separate test, `test_scenarios_on_the_gate_as_it_is` (line 616-622): `self.assertTrue(fn(g), ...)`. It runs in the same suite, so an unclean baseline fails the run.
  - It is not a gate on the breaks. The break test (lines 624-644) runs regardless, and a scenario that is already False on the unbroken gate makes every break on it look caught.
  - The run fails overall in that case, but the break lines still read as caught.
  - `one.py` (lines 26-27) prints the "as it is" result and counts it as bad. It also does not stop.
- **(b) A break that does not apply counts as a failure: yes.**
  - `test_gate.py` lines 46-47 and 66-67: `raise AssertionError("the break's anchor occurs %d times ...")`.
  - It is raised from `broken_gate(...)` at line 632, inside `with self.subTest(...)`, so the subtest fails.
  - In `one.py` (line 31) the same call is not guarded, so it ends with a traceback and a non-zero exit.
- **(c) What "caught" means: the scenario function returns falsy on the broken gate, or raises.**
  - Lines 634-638: `judged = fn(broken)` / `except Exception: judged = False     # a break that makes the gate fall over is a break the scenario saw` / `self.assertFalse(judged, ...)`.
  - It is not an exit code. But any exception at all counts as caught. That includes a NameError or typo made by the break text, or a missing file.
- **(d) What is copied: nothing.**
  - There is no copy. The scenarios read the real tree (`CHECK`, `AUTH`, `STUBS`, the kit files).
  - So all file types are present. The risk is the opposite: the tree is in use and state can leak, and `GATE_A_VERDICT.txt` is removed by hand at lines 641-644.
- **Anything else (important):**
  - `needs_image` scenarios are skipped silently when `HAVE_IMAGE` is false. Lines 619-620 and 629-630: `continue`.
  - Each break aimed at such a scenario is then neither run nor reported. On the desktop, with no image, the test passes as if they were fine.
  - `HAVE_IMAGE` is read at lines 35-36 from `PDK_ROOT` or `/foss/pdks`.
  - Scenarios flagged `True` in `SCENARIOS` include `doubling_needs_the_file`, `exchanged_axes` and `profile_delay` (lines 546-548).

## 3. gate-F1: `cells/ring/gate/_dev/breaks.py` (19 breaks)

- **(a) Baseline first, required clean: no.**
  - Lines 80-81 run it and print `"unbroken: exit %d, %s"`.
  - Nothing uses the result: no exit, no test. The script has no `sys.exit` at all and ends at line 103.
- **(b) A break that does not apply counts as a failure: no.**
  - Lines 87-89: `print("BREAK NOT APPLIED (%s): the text occurs %d times" ...); continue`.
  - `killed` is not incremented, but the final print at line 103, `"%d of %d breaks caught"`, is the only trace. The exit code is 0 either way.
- **(c) What "caught" means: the exit code alone.**
  - Line 97: `caught = code != 0`.
  - The failing test names (line 99) are printed only.
- **(d) What is copied: nothing.**
  - It writes into the real files in place (lines 91-92) and restores them in `finally` (lines 94-96).
  - No file the tests read is missing.
  - Risks: the tree is changed while it runs, and a stale `.pyc` is possible where size and mtime match. That second point is inferred.

## 4. gate-F2: `cells/sampler/gate/tests/break_gate.py` (14 breaks, one marked LINUX)

- **(a) Baseline first: no.** There is no unbroken run anywhere in `main()` (lines 50-80).
- **(b) A break that does not apply counts as a failure: yes.**
  - Lines 66-68: `print("NOT APPLIED ..."); continue`.
  - Line 78-80: `runnable = ...` counts the break, but `caught` is not incremented, and `return 0 if caught == runnable else 1`. So the exit code is 1.
  - The `LINUX` break is skipped on Windows (lines 53-57) and is removed from `runnable` (line 78). So the exit code can be 0 although that break never ran. This is declared in the printed text, "(%d not run on this platform)".
- **(c) What "caught" means: the exit code alone.**
  - Line 75: `ok = p.returncode != 0`.
  - The failing test names (line 74) are printed only.
- **(d) What is copied: nearly everything, with one exclusion.**
  - Line 60: `shutil.copytree(GATE, gate, ignore=shutil.ignore_patterns("__pycache__", "controls"))`.
  - Lines 61-62 copy `spec` and `sim`.
  - The `controls/` folder (the four `*.txt` files) is not copied. I grepped `tests/test_gate_f2.py` and `check.py` and found no read of `controls` or `.txt` besides the generator's own stdout. So I read it as not needed. A new test that read `controls/` would err in the copy and look caught, and nothing would warn of it.
  - Not copied: `profiles/` at the root. The tests use `GATE/profile_standin_sg13g2.json`, which is in the copy. The default `--profile` path in check.py (line 571) is not used by the tests as far as I could see.

## 5. gate-F3 (uncommitted): `cells/txstage/gate/tests/breaks.py` (25 breaks)

- **(a) Baseline first: no.** The loop at line 59 starts straight away.
- **(b) A break that does not apply counts as a failure: yes.**
  - Lines 60-62: `print("NOT APPLIED ..."); continue`.
  - Line 75: `return 0 if caught == len(BREAKS) else 1`. So the exit code is 1.
- **(c) What "caught" means: the exit code alone.**
  - Line 67: `ok = p.returncode != 0`.
  - No test names are read.
- **(d) What is copied: nothing.**
  - It rewrites the real `check.py` in place (line 63) with a `.orig` backup (lines 55-56) and restores it in `finally` (lines 71-73).
  - All files the tests read are present. check.py also reads `ROOT/build`, `ROOT/profiles` and `ROOT/spec` (check.py lines 34, 504, 496) from the real tree.
  - It breaks only `check.py`, and only one file at a time.
  - Danger: a crash or kill between lines 63 and 72 leaves a broken `check.py` and a `.orig` file.

## 6. gate-F4: `cells/rotator/gate/tests/breaks.py` (9 breaks)

- **(a) Baseline first, required clean: partly.**
  - Lines 70-74 run the copy with no break, print `"no break: ..."` and set `ok = ok and rc == 0`.
  - A failing baseline does not stop the loop. The break lines still print CAUGHT, so an unclean baseline makes them look caught on screen. The last line (92) says "or the unbroken gate fails" and the exit code is 1.
- **(b) A break that does not apply counts as a failure: yes.**
  - Lines 81-84: `... exactly once; the gate changed under the script"); ok = False; continue`.
  - Exit 1.
- **(c) What "caught" means: the exit code alone.**
  - Line 88: `caught = rc != 0`, then `ok = ok and caught` (line 89).
  - The names of the failing tests (line 53-54) are printed only.
- **(d) What is copied: the gate folder, minus `controls`.**
  - Line 61: `shutil.copytree(GATE, dst, ignore=shutil.ignore_patterns("__pycache__", "controls"))`.
  - Lines 62-64: `spec` and `sim` are symlinked on non-Windows and copied on Windows.
  - The `controls/` folder is not copied. In F4's tests and check.py, my grep for `controls` found only `test_rule.py` line 24, which copies the gate folder without `controls` in the same way. So I read it as not needed.

## 7. seamGD: `tests/fixtures/refusals/mutate.py` (about 85 hand-written entries in `MANUAL` plus the automatic ones: one per `fail(...)`, `raise` and `errors.append(...)` found in the syntax tree, count not computed here)

It runs from the root, `ROOT = os.getcwd()`, line 36.

- **(a) Baseline first, required clean: yes.**
  - Lines 396-407. `copy_tree(t)`, then for each file in `FILES`: `code, out, secs = run_tests(t, mods_for(rel), timeout)`.
  - Line 403-406: `if code != 0: emit(out[-3000:]); shutil.rmtree(base, ...); return 4`.
  - The docstring (line 23) says the same.
- **(b) A break that does not apply counts as a failure: no.**
  - Lines 360-363: `print("NOT APPLIED  %s  %s: %s" ...)`, and the mutant is dropped with `muts = [m for m in muts if m["text"] is not None]`.
  - The `TOTAL ... of %d` figure at line 438 uses `len(muts)` after the drop, so it is not counted at all.
  - Line 446: `return 0` always. A SURVIVED mutant also gives exit code 0. The result is read from the printed lines only.
  - Automatic mutants cannot be "not applied", as they are built from the file's own text (lines 231-237).
- **(c) What "caught" means: the exit code alone, against a clean baseline.**
  - Line 423: `word = "TIMEOUT" if code is None else ("SURVIVED" if code == 0 else "CAUGHT")`.
  - The runner uses `-f`, stopping at the first failure (line 284). `summarize` (line 338) prints the first FAIL or ERROR line but does not need one.
  - The baseline has already passed the same modules, so a non-zero code means something failed.
  - A crash of the runner or an import error looks caught.
  - `TIMEOUT` is counted as neither.
- **(d) What is copied: the whole tree.**
  - Line 312: `shutil.copytree(ROOT, dst, ignore=SKIP)`.
  - Line 40: `SKIP = shutil.ignore_patterns(".git", ".ledger", "build", "__pycache__", "*.pyc", "*.raw", "*.log", ".env-run-argv.json")`.
  - The baseline is a copy made the same way. A test that read `build/` or `.git` would therefore fail in the baseline, so a missing file is caught at the start.
  - Each worker copies the tree once and reuses it.
  - Line 427-428 restores the mutated file from the live tree (`read(m["file"])`), not from the copy.
  - Files that a test run leaves in a worker's tree stay for the next mutant; inferred.
  - Which tests run for which file is fixed by `TEST_FILES` and `NEW_FILES` (lines 269-282). A mutated file only has to be caught by its listed modules, which is by design.

## Summary table

| Harness | (a) baseline run first and required | (b) a break that does not apply fails the run | (c) caught = a test that passed unbroken now fails | (d) copies everything the tests read |
|---|---|---|---|---|
| gate-M3 `breaks_gate_m.py` | yes | yes | yes (named failing test, clean baseline) | yes |
| main `tools/profile/gate/tests` (in-test breaks) | partly (separate test, not a gate on the breaks) | yes | partly (scenario falsy or any exception; a skip for image-only scenarios) | not copied; real tree used |
| gate-F1 `_dev/breaks.py` | no (printed only) | no | no (exit code only) | not copied; in place |
| gate-F2 `break_gate.py` | no | yes | no (exit code only) | partly (`controls/` left out; not read by the tests as far as I could tell) |
| gate-F3 `breaks.py` | no | yes | no (exit code only) | not copied; in place |
| gate-F4 `breaks.py` | partly (exit code only; lines still read caught) | yes | no (exit code only) | partly (`controls/` left out; the same reading) |
| seamGD `mutate.py` | yes | no | partly (exit code only, but after a clean baseline) | yes (whole tree except `build/`, `.git` and logs) |
| main `model/gate/` | not found | not found | not found | not found |
| main `tests/` | not found | not found | not found | not found |

On (c), "yes" for M3 rests on the clean all-tests baseline plus the named-test rule. No harness compares test by test against the baseline.

Files referred to:
- `C:\Users\logan\source\repos\OpenPHY-parcels\gate-M3\tests\breaks_gate_m.py`
- `C:\Users\logan\source\repos\OpenPHY\tools\profile\gate\tests\test_gate.py`
- `C:\Users\logan\source\repos\OpenPHY\tools\profile\gate\tests\more_scenarios.py`
- `C:\Users\logan\source\repos\OpenPHY\tools\profile\gate\tests\more_scenarios_b.py`
- `C:\Users\logan\source\repos\OpenPHY\tools\profile\gate\tests\one.py`
- `C:\Users\logan\source\repos\OpenPHY-parcels\gate-F1\cells\ring\gate\_dev\breaks.py`
- `C:\Users\logan\source\repos\OpenPHY-parcels\gate-F2\cells\sampler\gate\tests\break_gate.py`
- `C:\Users\logan\source\repos\OpenPHY-parcels\gate-F3\cells\txstage\gate\tests\breaks.py`
- `C:\Users\logan\source\repos\OpenPHY-parcels\gate-F4\cells\rotator\gate\tests\breaks.py`
- `C:\Users\logan\source\repos\OpenPHY-parcels\seamGD\tests\fixtures\refusals\mutate.py`
