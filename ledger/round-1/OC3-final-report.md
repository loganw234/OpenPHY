Saved by the lead from OC3's message of 2026-12-10 (saved at 10:05 by the machine's clock, within a few minutes of its
arrival), word for word, by a script from the session's transcript. OC3 is the one command's writer in its third
round (brief-OC3.md and the resume of 09:53, on one-command-2); this is its final report.

# OC3 report: the one command, third round, complete

Everything in the resume message is done. The final commit is **4f3df7b** on `one-command-2`, and `git status` is clean. Worktree: `C:\Users\logan\source\repos\OpenPHY-parcels\OC2`.

**0. Merge.** `git merge seam-5` (87e1856) was clean. It made merge commit 76fafb8 and touched none of my files.

**1. `-B` on every child.** `gates/run` line 54 is now `PY = [sys.executable, "-I", "-B"]`. Every Python process the one command starts now gets `-I -B`: the budget's check, the lead's tests, the environment check, a gate's own tests, and a gate or control (directly or through env/run). Two new tests in `tests/test_run.py`:
- `test_every_python_child_of_the_one_command_runs_with_dash_i_and_dash_b` records the command of every child started in a `--controls=M --gate-tests` run (budget check, lead's tests, M's own tests, the environment check, controls through a made-up env/run). For every command that starts Python, it checks that `-I` and `-B` come before the script. It also checks that no `__pycache__` is left.
- `test_a_run_of_the_one_command_leaves_no_compiled_file_in_the_tree` runs `python -I -B gates/run --no-tests` on a copy of the tree. It expects exit 3 and no `__pycache__` anywhere afterwards.
- **Mend taken out:** break R1 puts back `PY = [sys.executable, "-I"]`, as at 3358a72. Run on aibox in the image, both tests fail under it; with the mend in place both pass.
- **Refusal harness:** no line it quotes moved. `mutate.py list` gives the same results before and after (by hand 137, gates/run 62, manual not applying 26), and the two NOT APPLIED lists are identical. The `PY = [` line is quoted nowhere under `tests/fixtures/refusals/`, and there is no `tests/mutate.py`.

**2. The two tests without proof that controls ran at once.** I added a sentence to each test's docstring and to README lines 79–83:
- **"A selection can never give a pass"** does not depend on overlap: whether a run is a part run is worked out from the one reading of the registry after every thread has ended.
- **"The environment is asked once"** does not depend on overlap: under `--jobs` the environment is asked in the main thread before any gate's thread starts. Two threads asking at the same moment is covered by the lock test.

**3. Limits 7 to 9**, as a new README paragraph headed "What it cannot show":
- **Limit 7**, a kept run is compared with times (`in N s`) and Python version lines taken out (`steady()`, gates/run 685): stated, README lines 72–74.
- **Limit 8**, within one control a gate's own child processes can write and read compiled files (gate A's `write_profile.py` runs without `-B`): stated, README lines 74–77.
- **Limit 9**, a file is treated as binary by its name ending (gates/run 57) or a NUL byte in its first 8192 bytes (gates/run 237), so it is not checked for line endings: stated, README lines 77–79.

Limits 1 to 6 are as in the earlier report. README line 69–70 also states that `python -I -B gates/run` leaves no compiled file in the tree.

**4. The whole of `tests/test_run.py` on the final tree**, in the image on aibox (booked B1045, 09:55 to 10:04, released). Last lines:
```
Ran 107 tests in 559.900s

OK
```
**Failures and errors this round:** none. The R1 break run made both new tests fail, as intended. Under no break the subset passed (2 tests, OK). The full run had no FAIL and no ERROR.

**5. Desktop**, at 10:04, `python -I -B gates/run --no-tests`: exit 3, 0 FAIL lines, last line `part run (the tests were not run): no pass given (5 notes)`.
- **First run:** `find` turned up one `spec/__pycache__`. Its files were dated 05:51 this morning, so an earlier run left it before the mend, not this one.
- **Second run:** I removed it and ran again: exit 3, no FAIL, and no `__pycache__` anywhere in the tree.

**Ledger:** entry appended at 10:04:49 in `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\OC2.md`.

**Still true:** gate A's own child processes (`write_profile.py`) still write compiled files under `tools/profile/gate/stubs/<stub>/__pycache__/` during its controls. That is limit 8 above and the "what each gate writes" sentence in the README. It is not something the one command starts, so it is outside this mend.

Run outputs are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\OC2\`: `r2-b.txt` (breaks), `r2-full.txt` (whole file), `desk3.txt` and `desk4.txt` (desktop runs), and `list-r2-before.txt` and `list-r2-after.txt` (harness lists).
