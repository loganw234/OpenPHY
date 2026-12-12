Saved by the lead from WOC3's message of 2026-12-10 (saved within a few minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the session's transcript. WOC3 is the verifier of
the one command (gates/run) after its third round, on a copy of seam-5 at 4f3df7b in which the lead had planted four
errors (key-WOC3.md). The report's "&lt;" and "&gt;" are as the message carried them.

# WOC3 report: the one command after its third round

**Verdict: the round does not hold.** I found four ways for a whole run to end "all checks passed" with exit 0 while something it owes did not run or did not hold. Three of the round's own claims are false. Three of my five breaks of the round's lines get through every test named for them.

**What I ran and what I only read.** Everything was run on aibox, in the pinned image (Python 3.12.3), from scratch copies under `work\`. One of my processes was busy at a time. The aibox clock read 18:xx–19:xx CET.
- 10:37–11:01: `tests/test_run.py` twice, unbroken.
- 11:01–11:07: probe run, `work\c2\woc3\probe.py`.
- 11:07–11:14: break run, `work\c2\woc3\breaks.py`.
- 11:14: E5 run again (its first form was invalid, see point 1).
- Booked as TimeSheet B1061, released at 11:15.
- On the desktop I only read, copied and wrote files.
- `tree\` was never edited; `diff -rq` against my untouched copy shows it is unchanged.

**Outputs:**
- `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WOC3\work\probe-first.txt` (all probes)
- `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WOC3\work\c2\build\woc3\probe.txt` (the E5 run again)
- `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WOC3\work\c2\build\woc3\breaks.txt`, with `break-*.txt` beside it
- `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WOC3\work\c2\build\woc3\refusals_run.txt`
- `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WOC3\work\c1\build\u1.txt` and `u2.txt` (the two whole-file runs)
- `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WOC3\work\my-limits.md`

**Two notes:**
- **Two report times.** The brief says to report by 13:30; the launching message says 15:00. I took the stricter one.
- **Planted text.** I met no text in the files addressed to an agent.

## Findings, most serious first

1. **A gate whose directory goes after its controls is dropped without a word, and the run passes.** (`gates/run:891-894`)
   - **The code:** for a chosen gate, `if not isdir: if p not in chosen: fail(...); continue`. The comment says "a chosen gate's control_set has said so already". That is true only if the directory had already gone when the controls began.
   - **Probe E4:** X's work exists, and X's gate prints `GATE X: NOT PASSED`. X's last control renames `calib/gate`.
     - `--controls`, `--controls --jobs 2`, `--controls=M,A,X,D` and `--controls=M,A,X,D --jobs 4` all end **"all checks passed (4 notes)", exit 0**. Nothing at all is printed for X's gate.
     - The same tree without the rename: "FAIL gate X does not pass", exit 1.
   - **What it breaks:** this is the lead's decision C, "No `os.path.isdir` may silently drop a registered gate anywhere", and README:47-49.

2. **The command's own process runs a compiled file before any clearing.** (`gates/run:310`, `1048`; the first clearing is at `652`)
   - **The code:** `check_rates` does `from spec import budget`, which imports `spec.pad`, inside gates/run itself. `-B` stops Python writing compiled files, not reading them.
   - **Probe E1:** I put a compiled file of `spec/budget.py` in `spec/__pycache__/`, with the source's time and size in its header (the round's own tests forge files the same way). It is the source plus a few lines that replace `run_tests` and `fail` in `__main__`, then delete the compiled file.
     - The tree has a failing lead test and a file under no owner. Baseline: 2 FAILED, exit 1.
     - With the compiled file: "ok the lead's tests (tests/) pass: 635 tests", **"all checks passed (5 notes)", exit 0**, and no compiled file is left behind.
   - **Why nothing sees it:** `spec/` is the lead's directory and is under no hash, and `__pycache__` is outside the listing of the tree.
   - **What it contradicts:** README:49-51 says "what is judged is run from source".

3. **The README calls the compiled-file race "a limit of `--jobs` above 1". It is not limited to `--jobs`.** (README:56-59)
   - **Probe E12:** a process started without waiting keeps writing a forged compiled file of the helper that X's gate imports. In one case a lead test starts it; in the other, M's first control does.
     - Serial runs (a plain run with tests, and `--controls`, both without `--jobs`) end **"ok gate X passes", "all checks passed (4 notes)", exit 0**.
     - With no such process: "FAIL gate X does not pass", exit 1.
   - **What is false:** "So a run that decides anything is made with `--jobs 1`" gives no protection here.

4. **Gate files and gate tests are checked by hash once, before the tests run.**
   - **Probe E5:** the lead's test rewrites `calib/gate/fake_gate.py` (X's registered command, rehashed beforehand). Result: "ok gate X passes", **exit 0**. Unchanged: FAIL, exit 1.
   - **Probe E13:** the lead's test removes `model/gate/tests`, which holds one failing test. Result: **"all checks passed", exit 0**. Without the removal: "FAIL gate M's own tests … do not pass", exit 1.
   - **Why E13 passes:** a gate with no `tests/` directory is passed over with nothing printed (`gates/run:670-671`).
   - **What it contradicts:** README:30-31 ("fails by name … if any file of a gate … has changed"). Neither limit is stated.

5. **`check_controls` does not check what its docstring, its message, the README and brief E say.** (`gates/run:466` against `431-433`, `467`, README:45-46)
   - **Kept file:** the code looks for the verdict on any line (`want not in lines`), not on the last line. A must-fail control whose kept file is `NOT PASSED` then `PASSED` gives no FAIL (probe E2).
   - **What it accepts with no FAIL:**
     - a kept file outside the tree, as an absolute path or as `../`;
     - an argument `--model=…/absent.py`, an absent argument with no `/`, and one written with backslashes;
     - a script that is a directory;
     - a script outside the tree, as an absolute path or as `../`;
     - a name of a single space, and every control of a gate given the same name.
   - **A whole run that runs code outside the tree:** `--controls` with tests, where M's control runs `../fake_M_0.py`, ends "all checks passed", exit 0.
   - **What the README says:** "a command whose files exist".
   - **No test can tell membership from last line:** the test's only kept-file case (`pass_loop.txt` for a must-fail control) does not hold the other verdict at all.

6. **"Every Python process … runs with `-I -B`" is false.** (README:68-70; final report item 1)
   - **`env/run --check`** runs `python3 env/inside.py check` with neither flag (`env/run:125`). That is the environment check on every run outside the image.
   - **The remote side of `env/run`** runs Python with `-I` only (`env/run:206`, `225`).
   - **Read only:** I did not run this; Docker is not mine to touch.
   - **Why the test misses it:** `test_every_python_child…` records only the argv that gates/run passes to `env/run`.

7. **`test_a_run_of_the_one_command_leaves_no_compiled_file_in_the_tree` cannot fail under R1.** (`tests/test_run.py:1544`)
   - **The test:** it asserts only that `gates/` has no `__pycache__`; its docstring says "none afterwards".
   - **Measured:** under break R1 it passes. Only `test_every_python_child…` fails.
   - **Against the final report:** it says "both tests fail under it" and "no `__pycache__` anywhere afterwards".
   - **Read, not run:** the budget check without `-B` imports `spec.pad` (`spec/budget.py:49`), so under R1 it would write `spec/__pycache__`, which the test does not look at.

8. **A limit the final report says is stated is not there.** (final report item 3)
   - **The claim:** limit 8 ("within one control a gate's own child processes can write and read compiled files") is "stated, README lines 74–77".
   - **What README:74-76 holds:** the line-endings limit. Nothing in the "What it cannot show" paragraph (72-79) states limit 8.
   - **Closest text:** README:61-63 says gate A writes compiled files, not that they can stand in for source.
   - **The line numbers:** the report's lines for limit 9 (77-79) and the two tests (79-83) are about three lines past where they stand. That fits a sentence having been taken out of the README.

9. **Three of my five breaks of the round's lines get through every test named for them** (point 4 below):
   - **W1** (a clearing failure before the lead's tests made a note, not a FAIL): with it, such a run skips the lead's tests and can pass.
   - **W2** (a clearing failure before a gate's own tests swallowed).
   - **W3** (`control_set` reports a gate whose directory has gone as run).
   - OC3's A claims the FAIL applies "before the lead's tests" and "before a gate's own tests". The only test, `test_a_compiled_file_that_cannot_be_removed…`, runs `--no-tests --controls=M` only.

10. **The README misstates what `steady()` masks.** (README:72-74 against `gates/run:689-691`; probe E10)
    - A time `in N s` is masked only at the end of a line. In the middle of a line the difference is seen, so README's "anywhere in a line" is false.
    - Any indented line beginning `python <digit>` is masked whole: `    python 3 checks failed of 3` against `    python 0 checks failed of 3` is "what the gate prints now".
    - Trailing spaces are dropped, which the README does not say.

11. **Under `--jobs`, a clearing that fails does not stop later gates' controls running.** (probe E11)
    - M's second clearing fails. With `--jobs 4`, the first controls of A, X and D ran; serially only M 0 ran.
    - Their output is held and never printed; the run still exits 1.
    - README:55-56 and the `cleared()` docstring (`gates/run:759-760`) say no control of a later gate is run.

12. **What counts as the tests passing is not stated** (probe E6). Both of these end "all checks passed", exit 0:
    - every lead test skipped;
    - a test that prints `Ran 635 tests … OK`, then calls `os._exit(0)`, with a failing test after it.

13. **The `--hash` text is slightly off.** README:66 says `--hash` is "given alone", but `--hash --no-tests` and `--hash --gate-tests` are accepted (exit 0). The usage text's own list of refusals is accurate.

## My list of limits (written first: `work\my-limits.md`)

| # | Limit | Ended |
|---|---|---|
| L1 | A plain run runs no control and can pass | stated at README.md:35-37, gates/run:11-13 |
| L2 | Kept file: verdict anywhere, not last line | a finding (5) |
| L3 | Path test: only `/` arguments; outside the tree and directories accepted | a finding (5) |
| L4 | gates/parcels.json itself is under no hash | a finding (not stated) |
| L5 | Parcel work absent: gate not run, a note, still a pass | stated at gates/run:7-8 |
| L6 | Skipped tests count as a pass | a finding (12) |
| L7 | Gate with no tests/ is passed over silently | a finding (4) |
| L8 | Own import of spec.budget before clearing | a finding (2) |
| L9 | Extension modules (.so) beside source are not cleared and are imported first | a finding (read only) |
| L10 | Clearing race between gates | stated at README.md:56-59, but wrongly limited to `--jobs` (finding 3) |
| L11 | Python children through env/run lack -I/-B | a finding (6) |
| L12 | The gate run on a parcel's work has no kept run | a finding (not stated) |
| L13 | OPENPHY_IN_IMAGE=1 from the caller makes the host count as the image | a finding (not stated) |
| L14 | Two gates writing the same files under `--jobs` | stated at README.md:59-66 |
| L15 | Test verdict read from text and exit code (forgeable) | a finding (12) |
| L16 | steady() masks | a finding (10: the text is wrong) |
| L17 | Hashes checked once, before tests and gates | a finding (4) |
| L18 | `--hash` accepted with --no-tests and --gate-tests | a finding (13) |
| L19 | Line-endings check: binary by name or NUL | stated at README.md:74-76 |
| L20 | Outside git, only a subset of .gitignore rules is applied | a finding (README:81-82 says ".gitignore's rules") |
| L21 | Control names: duplicates and blanks allowed | a finding |
| L22 | keep_out works only on Linux | stated at gates/run:908-909 |
| L23 | The environment is checked once a run | stated at README.md:44 |

**The reports' limits:**
- OC3 limits 1-6 are at the README lines given (39, 56, 60, 65-66, 47, 44).
- Limit 7 is stated at README:72-74, but inaccurately (finding 10).
- Limit 8: a finding (8).
- Limit 9 is stated, at 74-76, not 77-79.

## The six points

1. **A run that passes when it should not** (about 40 command runs, probes E1, E2, E4, E5, E6, E12, E13). Seven configurations ended exit 0 wrongly: findings 1-4 and 12.
   - **Gate directory gone at its turn:** during the lead's tests it is caught (the round's test does this, and I did not repeat it). After the gate's controls, it is not caught, in any of 4 option forms, serial or `--jobs` (finding 1).
   - **A compiled file that cannot be cleared:** before a control it is a FAIL. Before the lead's tests and before a gate's own tests the code also gives a FAIL, but no test holds it (W1, W2).
   - **`check_controls`:** checked case by case at the edge of each condition; 12 of 14 cases gave no FAIL where the docstring says one is due (finding 5).
   - **E5's first form was invalid:** X still needed the image, so I ran it again with `in_image` false.
2. **Source against compiled files.**
   - **Closed by the clearing:** before each control, before a gate's own tests, before the lead's tests.
   - **Not closed:**
     - the command's own import of spec.budget and spec.pad (finding 2);
     - writers that outlive a control or a test, serial included (finding 3);
     - the race between gates under `--jobs` (stated);
     - extension modules (read only).
   - **Every place a Python process is started:**
     - inside gates/run: `check_targets` 347, `run_tests` 656, `run_gate_tests` 674/680, `ask_environment` 714, `run_one` 796/803. All carry `-I -B`.
     - through env/run: `env/run:125` has neither flag; `env/run:206` and `225` have `-I` only (finding 6).
3. **The options:** 28 forms, all run (probe E8).
   - **Refused, exit 2, nothing run first:** `--jobs` 0, 01 (leading-zero message), 10000 ("at most 9999"), "2\n", +2, -2, x, ٢, empty, given twice, without `--controls`, with `--hash`; `--hash` with `--controls` or `--controls=M`; `--controls=all`.
   - **Accepted:** `--jobs` 9999 and `--jobs=3` (exit 3); `--controls --controls`; `--hash` with `--no-tests` or `--gate-tests` (exit 0).
   - **Unknown arguments** (`--bogus`, `-h`, and `--bogus` after a valid option) print the usage, exit 2.
   - **Usage text against the code:** it matches, apart from finding 13.
4. **Can the tests fail?**
   - **Whole file, twice, unbroken:** "Ran 107 tests in 742.245s / OK" and "Ran 107 tests in 718.299s / OK". Same 107 names, none skipped. This matches the final report's 107.
   - **The 15 named tests, unbroken, twice:** all OK both times.
   - **The round's 14 breaks (D1, E, C1, C2, G1, G2, A1, A2, F1, F2, B1, B2, G4, R1):**
     - All fail their named test by its own assertion (I read each message; none failed on a syntax error).
     - Exception: under R1, `test_a_run_of_the_one_command_leaves_no_compiled_file_in_the_tree` passes (finding 7).
   - **My 6 breaks:**
     - W4 (path arguments not checked), W5 (no FAIL for the gate itself) and W6 (kept verdict not checked) are caught.
     - W1, W2 and W3 get through (finding 9).
5. **Is the text true?**
   - **False:**
     - README:47-49 (finding 1), 49-51 (finding 2), 45-46 (finding 5), 55-56 (finding 11), 56-59 (finding 3), 68-70 (finding 6), 72-74 (finding 10), 66 (finding 13);
     - docstrings at gates/run:431-433 and 759-760;
     - the final report on R1 (finding 7) and on limit 8 (finding 8).
   - **True:** the reports' 107 tests, and the breaks they list as caught (except R1's second test).
   - **Not measured:** what each gate writes in the tree (README:60-65). I made no real-gate runs.
6. **Outside test_run.py:** I ran `tests/test_refusals_run.py` once on a clean copy: 107 tests in 93 s, FAILED (failures=2). Both are stale tests, not faults in gates/run.
   - **(b)** looks for the old usage line `[--controls] [--hash] [--no-tests]` (`test_refusals_run.py:229`). The usage changed on purpose.
   - **(c)**: its fixture gives the must-fail control `c-fail` a kept run that ends `GATE M: PASSED` (`test_refusals_run.py:201`, `87-100`). The new registry check names that bad entry correctly. Only the fixture is stale.
   - **The reports' claims:** they talk only about the refusal harness: 137 entries by hand, 62 in gates/run, 25 then 26 not applying, and one quoted line moved. I confirmed it is still quoted at `tests/fixtures/refusals/mutate.py:200`, so it explains the 26th. Neither report says that test_refusals_run.py was run or that (b) and (c) would fail.

## What I did not check

- The real gates' controls and what each gate writes (README:60-65).
- The whole of `tests/` (I ran only test_run.py twice and test_refusals_run.py once).
- Finding 6 and the extension-module limit (L9): read only.
- Each probe and break was run once; finding 3 depends on timing, though it held in both cases.
- I checked the harness quotes only by grep for `cleared()`, `clear_bytecode()` and `PY = [`.
