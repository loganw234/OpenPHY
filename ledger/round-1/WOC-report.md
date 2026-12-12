Saved by the lead from WOC's message of 2026-12-10 (saved at 05:38 by the machine's clock, within a few minutes of its
arrival), word for word, by a script from the session's transcript. WOC is the verifier (Opus) of the one command's
two new options (--controls=ID,... and --jobs N), on a copy with four planted errors (key-WOC.md, hashed before the
copy was made).

# WOC report: the one command's two new options

**Verdict: do not merge the change as it stands.** `--jobs N` does not limit anything: every named gate's controls run at once whatever N is. A selection can also give a full pass (exit 0) while a registered gate's controls never ran.

All runs were made on aibox in the pinned image (Python 3.12.3) on 2026-12-10 between 04:56 and 05:36, through `OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I ...`. They used scratch copies `work\t1` and `work\t2` with small made-up controls built by the tests' own `fake_controls`. No real gate's controls were run. `tree\` was not changed.

## Findings, most serious first

**1. `--jobs N` does not limit how many gates run at once.**
- **Where:** `gates/run:765`, `ThreadPoolExecutor(max_workers=len(chosen))`. The value of `jobs` is never used past the check `jobs > 1` at line 779.
- **Evidence:** six controls of two seconds each, timed by the stubs themselves:
  ```
  --controls --jobs 2          -> at most 3 at once, 4.3 s
  --controls=M,A,X --jobs 2    -> at most 3 at once
  --controls --jobs 1          -> at most 1 at once, 12.4 s
  ```
- **Consequence:** the help text (line 26), "run the controls of up to N gates at the same time", and the README (line 41), "up to N gates", are false. On the real registry, `--jobs 2` starts A and X together with M, which is more load on aibox than asked for. **Measured.**
- **No test holds it:** changing line 765 to `max_workers=jobs` (the fix) leaves all 16 tests passing, so the bug passes the tests too. No test runs three gates with `--jobs 2`. **Measured.**

**2. A part run can pass when the registry changes between the check of the selection and the walk.**
- **Where:** line 877 stores the registered ids read by `selected_ids` in `REGISTERED`. Line 940 computes `not_run` from those ids, but the walk uses `reg`, which `check_registry` reads again later.
- **Evidence:** a driver that loads `gates/run` and rewrites `gates/parcels.json` just after `selected_ids` returns, adding a valid parcel Y (gate present, hashes right). Y's control that must fail is made to pass, so a run of Y's controls would fail.
  ```
  registry gains Y after the selection is checked: --controls=M,A,X        -> exit 0
     ok    registry: 4 registered, 7 reserved; ...
     all checks passed (6 notes)
  (same with --jobs 3 -> exit 0)
  Y registered from the start: --controls=M,A,X -> exit 3, PART RUN ... gate Y were not run
  Y registered from the start: --controls       -> exit 1, FAIL gate Y, control 'fail 0': it must fail and it did not
  ```
- **Consequence:** a part run passes, and the gate whose controls were skipped would itself have failed. The window is seconds long (line endings, `check_targets`), and the brief names this exact case. **Measured** (through the driver).
- **Fix:** work out "not run" from the registry the walk used (`reg["registered"]`), or read the registry once.

**3. A gate whose controls stopped part-way is named as "run".**
- **Where:** line 782 appends to `CONTROLS_RUN` before `control_set` or `replay` runs.
- **Evidence:** A's first control has no `command`:
  ```
  --controls=M,A,X  -> exit 1
     FAIL  gates could not be checked: ... (KeyError: 'command')
     PART RUN: the controls of gates M, A were run; the controls of gate X were not run
  ```
  The same happens with `--jobs 3`, `--controls=A` and `--controls=A,X`. When the last named gate stops part-way (X's second control given as a string, with `--controls=M,A,X`), no PART RUN line is printed at all, although X's second control never ran.
- **Consequence:** the PART RUN line is false, against the README and the code's own comment at line 936 ("not named, or not reached"). The exit code is 1 every time, so no pass is given. **Measured.**
- **The test cannot fail on this:** `test_a_selected_gate_whose_controls_were_not_reached_is_named_as_not_run` checks only `assertIn("PART RUN: the controls of gate", out)`. Its docstring promises what it does not check, and it passes on the wrong line above. **Measured.**

**4. The README says the wrong printing order.**
- **Where:** `README.md:42` says "in the order the gates were named". The help text (line 29) and the code print in the registry's order.
- **Evidence:** `--controls=X,M --jobs 2` prints gate M's lines first, then X's.
- **Consequence:** the document is false. **Measured.**

**5. Under `--jobs`, compiled files are no longer cleared between controls.**
- **Where:** `control_set(p, False)` at line 766.
- **Behaviour:** a serial run clears compiled files before every control (`run_one` with `clear=True`). Under `--jobs` they are cleared once, in `at_once`, and never between the controls of one gate or across gates.
- **Why it matters:** gate X's stubs `fail_gap_flow.py` and `fail_voice_flow.py` import `pass_flow` in processes started without `-B` (`calib/gate/check.py:422`). So under `--jobs`, a compiled file one control writes is what a later control runs. A stub that wrote a forged one would be run in place of the source.
- **The test cannot fail on this:** making the threads clear (`control_set(p, True)`) fails no test. The writer reported this as not caught. The README does not state the difference. **Believed** (from reading; the no-clear behaviour itself is in the code).

**6. The README's account of what each gate writes is incomplete.**
- **Where:** `README.md:44-46`.
- **Gate A:** its `write_profile.py` is run without `-B` (`tools/profile/gate/check.py:575`) and loads `liberty.py` with `spec_from_file_location`. That writes `tools/profile/gate/stubs/<stub>/__pycache__/`.
- **Gate X:** writes `calib/gate/stubs/__pycache__/pass_flow.*.pyc`, as in finding 5.
- **What still holds:** env/run sets no `PYTHONDONTWRITEBYTECODE`. Gate M writes nothing (its child runs with `-B`). No two gates write the same file, so the README's conclusion holds, but "writes under build/... only" does not.
- **Consequence:** the document is false in its detail. **Believed** (from reading; it needs the image's own Python settings to confirm).

**7. Smaller points.**
- `--jobs N` with no `--controls` (and with `--hash`) is accepted silently and does nothing; the help does not say so. **Measured:** exit 3, with the same lines as a plain run.
- N is capped at 9999 and the help does not say so. **Measured:** `--jobs=10000` is refused.
- The environment-check lock is never tested: removing it fails no test (the writer said the same). **Measured.**

## What the change withstood (all Measured)

- **Selection spellings:**
  - Refused with exit 2 before anything runs: `m`, `all`, `" M"`, `"M ,A"`, a tab, `D` (reserved), `--controls=` alone, an empty id, the option given twice, and `--controls` together with `--controls=ID`.
  - `--controls --controls` is allowed, as before.
  - `M,M` is a part run.
  - Every gate named (`X,M,A`, `A,M,X,A`) gives `all checks passed`, the same as `--controls`.
  - `--hash --controls=Q` is refused; `--hash --controls=M` prints the hashes.
- **Part runs in every other case** end with exit 3, or 1 when something failed, including with `--no-tests`, `--gate-tests`, a missing kept run, a control with no verdict, a control that crashes, and a registered gate whose directory is absent (named "not run", plus the registry failure).
- **Parallel runs are the same run:** `--jobs 1` against 2 and 3 printed byte-identical output, failures, notes and exit code in every case tried:
  - two outputs of 20,000 lines;
  - a wrong kept run, a crash, and a control with no verdict;
  - a non-UTF-8 kept run that stops the walk;
  - a walk that stops before an in-image gate while the environment is not as pinned;
  - env/run absent;
  - selections in any order.
- **Shared state, from reading:** failures, notes and output are held per thread. The working directory and environment are not changed. The environment check is asked once.
- **Nothing else changed:** the old and new commands gave byte-identical output on the same copies for a plain run, `--controls`, `--controls --controls`, `--gate-tests`, `--hash`, failing controls, and a full run with tests (exit 0 both). The only differences are the new help text and the new options, which the old command refused.
- **Item 4 (`third_party/MANIFEST.json`):** absent, empty, not JSON, `null`, a list, or missing a hash: a plain run fails by name with no traceback, exactly as the old command did.
  - `--hash` exits 0 printing the hash of an empty or broken manifest; the old command did the same.
  - From reading: gate X reads the manifest with a bare `json.load` (`calib/gate/check.py:243`), but its `main` turns any error into a `FAIL` line and `GATE X: NOT PASSED`. Gates M and A do not read it.
- **The writer's test claims:** the whole of `tests/test_run.py` passed ("Ran 90 tests", 87 s), and the class `SomeGatesAndManyAtOnce` has 16 tests, all passing.
- **Breaks, one at a time:** of 9, 6 were caught by name:
  - at_once not clearing compiled files;
  - replay dropping the held failures;
  - the pending environment never printed;
  - "not run" taken from the selection;
  - every named gate called "run" before the walk;
  - `--jobs 2` running one at a time.

  Not caught: the threads clearing compiled files, the lock removed, and `max_workers=jobs` (the fix of finding 1).

## Not checked or not run

- The real gates' controls under `--jobs`. To settle findings 5 and 6, the lead would run this on aibox, about an hour: `python3 -I gates/run --controls --jobs 3`, then compare it with `--jobs 1` and list the `__pycache__` folders left in the tree.
- That gate A was never run at the same time as another gate (the writer's claim).
- Runs from the desktop with `OPENPHY_ENV_HOST` set, where each in-image control goes to aibox on its own.
- The other 7 breaks I wrote were not run.
- Booking: my first probe run went past ten minutes without a booking and ended at the 15-minute limit I had set. Its last part was run again, booked as B1000 (05:11 to 06:20), released at 05:36.

## What must change before merging

1. Use N: `max_workers=jobs`. Add a test with three gates and `--jobs 2` that would fail if three ran at once.
2. Work out "not run" from the registry the walk used, not the one read when the selection was checked.
3. Add a gate to "run" only after its whole control set has finished. Make the not-reached test check the exact PART RUN line, and cover the last named gate stopping part-way.
4. Fix README line 42 (the registry's order, not the naming order). State that under `--jobs` compiled files are cleared once, not before each control. Correct lines 44-46 for gates A and X's `__pycache__`. Say that `--jobs` without `--controls` does nothing.

My scripts and outputs are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WOC\work\`: `t1\tests\woc_probe.py`, `t2\tests\woc_mutate.py`, `probe1.txt`, `probe2.txt`, `mut.txt` and `full.txt`.
