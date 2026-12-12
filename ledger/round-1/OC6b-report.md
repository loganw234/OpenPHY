Saved by the lead from the one command's writer's last message of 2026-12-11 (saved within minutes of its
arrival, at the time the ledger's entry for it gives), word for word. OC6b is the mend of the one command's
sixth round (gates/run, env/run and their tests, branch one-command-2), asked by the lead's message of
23:19 on 2026-12-10 after the lead's run 1 had three failing tests and a stall. These are the writer's
claims; what the lead measured of them, and what a verifier found, is in lead.md. The report's "&lt;",
"&gt;" and "&amp;" are as the message carried them.

# OC6b report: the one command's sixth round, the mend

The stall and the three failures are mended. On 72f8f8b, `tests/test_env.py` and `tests/test_run.py` were each run whole twice on aibox, and every test passed both times. A fourth failing test turned up in the first whole run and is mended too. One thing is still open: the in-image hashes still differ from `gates/parcels.json`, which is yours.

## The stall's cause
- 391223b added a comparison of the tree's bytes after every step that runs a process: `run_one` line 1309, `tree_unchanged("after " + label)`.
- That comparison reads every listed file (line 1522, `bytes_of_the_tree`) through `read_bytes`, which was a plain `open(path, "rb")` (line 211).
- The test's second case has M's first control make a FIFO at `tests/zz_late`. The comparison right after that control opened the FIFO and waited for a writer that never comes. The clearing that would have refused it (R1) only comes before the next control, so it was never reached.
- The diagnostic run reproduced the wait: the test by name hit `timeout 120` with exit 124. That run is saved at `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\oc6b\diag-output.txt`.
- My own 3 h 17 min run that printed nothing was on f615b9c, before 391223b, so this is not its cause. That stall is still not located.

## A. Every place gates/run and env/run read a file under the tree (final tree)

There is now one reader: `read_bytes` (gates/run line 227). It:
1. looks at the name with `lstat`;
2. refuses anything that is not a regular file;
3. opens with `O_RDONLY|O_NOFOLLOW|O_NONBLOCK`, so a link is never followed and a FIFO never waited on;
4. checks with `fstat` that what it opened is still a regular file;
5. raises a failure by name ("… is a FIFO, not a regular file, so it is not read") for a link, FIFO, socket, device or directory.

`read_text` (line 254) decodes `read_bytes` output.

| Line | What is opened | The guard |
|---|---|---|
| 159 `read_json` | `gates/parcels.json`, `spec/*.json`, `env/kits.json`, each `MANIFEST.json`, the profiles | `read_text`, so `read_bytes` |
| 179 `ignore_rules` | `.gitignore` | `read_text` |
| 335 `gate_hash` | every file under a gate | `read_bytes` |
| 352 line endings | every listed file | `read_bytes` |
| 383 `manifest_hash` and 411 fetched files | fetched files | `read_bytes` |
| 524 `check_interface` | `docs/interface.md` | `read_text` |
| 702 `check_controls` | a kept run | `read_text` |
| 1293 `not_source_text` (R2) | the script to be run | `lstat`, then `read_bytes` |
| 1451 `controls_of` | a kept run | `read_text` |
| 1565 `bytes_of_the_tree` | every listed file outside `build/` | `read_bytes` |
| 279 git `ls-files` | nothing is opened by gates/run | — |
| env/run 166 | `env/kits.json` | `read_plain` (line 138): `O_NOFOLLOW|O_NONBLOCK`, then `fstat` |
| env/run 253 | the argv file it carries | `read_plain` |
| env/run 216 and 234, `tar.add` | the tree copied to aibox | `tar` uses `lstat` and stores a FIFO or link without opening it. Far side: the `data` filter refuses a FIFO or a device; a link inside the tree arrives as a link and R1 names it there |

What stays open (stated in the README, from line 152): `tar` looks at a file and then opens it. A FIFO that takes a regular file's place in between makes env/run's copy wait.

The tests:
- `ThePieces.test_no_file_but_a_regular_one_is_ever_opened`:
  - four kinds: FIFO, socket, link to a FIFO, link to a regular file;
  - five readers: `read_json`, `read_bytes`, `bytes_of_the_tree` (the comparison), `gate_hash`, `not_source_text`;
  - the race, made without a race: `lstat` faked to say "regular", and a FIFO is what gets opened.
- `SomeGatesAndManyAtOnce.test_a_fifo_a_socket_or_a_link_a_control_makes_ends_the_run_by_name_within_seconds`: a FIFO, a socket or a link to a FIFO made by a control. Each must give, within 120 s:
  - the comparison's FAIL by name;
  - R1 naming it at the next clearing;
  - exit 1.
- The start-of-run case is held by the existing `test_a_hard_link_a_fifo_or_a_socket_is_refused_by_name`.
- Breaks (run D1), each caught by the test's own assertion:
  - F1, a plain open as before: caught by both tests. The run test failed its "had not ended after 120 s" assertion and took 243 s, not a hang.
  - F2, `lstat` only, no `fstat`: caught by the race case.

## B. A limit on every child the tests start
- Every `subprocess.run` and `check_call` the test process itself makes now goes through `bounded()`: 13 calls in `tests/test_run.py` and 3 in `tests/test_env.py`.
- `run_with_limit`'s second wait now has a 10 s limit.
- What `bounded()` does:
  - the child starts in a session of its own;
  - if it has not ended after **300 s**, its group is killed;
  - the test then FAILS (an AssertionError) naming the limit and the end of what the child printed.
- The other `Popen` waits in the tests were already limited (20 s or 10 s, then a kill).
- Why 300 s is long enough:
  - the whole of `test_run.py` (172 tests) took 1483–1591 s at a load of about 8 to 11, under 10 s a test on average;
  - the slowest single test timed in a passing run was the signal test, 38 s.
- Test: `test_a_child_of_a_test_that_does_not_end_is_ended_and_the_test_fails_by_name`. Break B9 (no limit) is caught: "AssertionError not raised".

## C. The tests that failed: four in all, and in each the test was wrong
1. **`test_a_file_of_the_lead_changed_added_or_removed_by_a_gate_is_named_after_that_gate`** (your I case).
   - The code was right. In all three subtests the run printed, for example, `FAIL  after gate M, control 'fail 0': sim/chain.py was changed; …`.
   - The test then wrongly forbade the end's `ok    at the end of the run:` line. That line only covers owners, line endings, manifests and registry checks, and those find nothing more here.
   - Old: `self.assertNotIn("ok    at the end of the run: ", out)`. New: `self.assertNotIn("all checks passed", out)`.
   - Still held: the FAIL line for each of changed, added and removed; it is said exactly once; `build/` is not named; exit 1.
   - Breaks I2–I5 are caught.
2. **`test_a_gates_hash_covers_every_file_under_it_whatever_its_name`**.
   - My earlier M change made `--hash` clear the tree and run R1 first. So `--hash` removed the `__pycache__` file and refused `zz.pyc` before hashing.
   - The test now asks `gate_hash` directly through a driver, with nothing cleared.
   - The same four files and the same two assertions are kept: M's hash differs, A's is equal.
3. **`test_a_directory_that_never_empties_is_left_and_the_run_goes_on`**.
   - Cause: the same M change. The test helper `driven()` re-registered the hashes with `--hash`, whose clearing removed the directory before the run, so the test held nothing.
   - The test now sets `self.c.keep = False` after `fake_controls()` (the hashes are already registered). Every assertion is unchanged.
4. **`test_a_registry_with_an_entry_missing_is_named`** (found by run D1).
   - My J1 change now names a missing gate before anything runs.
   - Old expected text: "registry could not be checked: an entry is missing".
   - New: "FAIL  before anything was run: registry: a registered parcel (M) has no gate written as a path", plus that no `ok    registry` line is printed. Exit 1 and no traceback are still held.
   - There is no break for this one.

Also fixed: the ResourceWarnings from two unclosed pid files.

## D. The runs (start and end from `date`, -0700)

| Run | Tree | Start / end | Load | Result |
|---|---|---|---|---|
| diagnosis | 391223b | 23:20:56 / 23:31:18 | 5.21 | the four tracebacks above; the stall test `exit 124` at 120 s |
| D1 | d52ed74 | 23:31:27 / 00:11:25 | 7.46–11.55 | 7 named mended or new tests: `Ran 7 tests in 57.154s OK`. test_env: `Ran 25 … OK (skipped=1)`. test_run: `Ran 172 tests in 1483.488s FAILED (failures=1)` (item 4 of C). Breaks: none, E1, E3, I2–I5, F1, F2, B9, each caught by the named test's assertion |
| D2 | 72f8f8b | 00:11:56 / 01:06:57 | 9.51–11.22 | pass A: test_env `Ran 25 … OK (skipped=1)`, test_run `Ran 172 tests in 1590.725s OK`. Pass B: test_env same, test_run `Ran 172 tests in 1567.862s OK` |

- A script compared the two D2 passes test by test. test_env: 25 ids each, 24 ok and 1 skipped, the same ids with the same results. test_run: 172 ids each, all ok, the same. (The comparer also counted the harness's trailing "[exited with code 0]" line as a 173rd id in pass B; it is not a test.)
- All three outputs are saved in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\oc6b\` (`diag-output.txt`, `D1-output.txt`, `D2-output.txt`).
- The booking (B1229) is released.

## E. README
- From line 152: no file of the tree is opened unless it is a regular file, how that is checked, and env/run's `tar` gap.
- Line 211: the tests' 300 s limit on their children.

Figures in the changed sentences:

| Figure | Where | Source |
|---|---|---|
| 300 s | README 212, tests' `CHILD_LIMIT` | chosen value |
| 1483 s, 172 tests, load 7.70 / 11.55 | `test_run.py` comment | D1 output |
| 38 s at load about 12 | `test_env.py` comment | run 3 (`oc6-run3.txt`: the signal test 38 s; load 12.72 when its breaks began) |

## Commits (on 391223b; nothing merged, nothing pushed)
- d52ed74: A, B, and C items 1–3.
- 72f8f8b: C item 4. Both D2 passes ran on this commit.
- 7fb7839: the limit's comment now quotes D1's figures. Comment only; no run after it.

`git status --short` shows nothing.

## Gate hashes on the final tree
`python3 -I -B gates/run --hash`, in the image at the end of D2, and the same on the desktop:
- M `4361fabd336463f3b251c75bd79190bb5582af52d01af2167ea8d7a44a2522ff`
- A `90bc0e51c55a86349f97f8fbcb9cea1659f662c3c73521fb4948f0cf4e538ff6`
- X `65bbb3bd2465811cebb11b0951ae2f3638ba91abe380d2f0f7408e896a666969`
- D `162bb87fc2890e2afeb2ea95e6ac4f97a87d0be691611a82cac7bb5fce0d7358`

`gates/parcels.json` still holds the old, pre-framing hashes. Registering these is yours.

## Not verified
- 7fb7839 was not run; it changes a comment only.
- Where my own run on f615b9c sat for 3 h 17 min.
- A real race between a listing and an open: only the faked one was tested.
- env/run's `tar` gap: stated, not tested.
- The cost of the bytes comparison on the real tree: not measured.
