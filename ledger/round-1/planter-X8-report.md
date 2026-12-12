Saved by the lead from the planter's last message of 2026-12-10, word for word. The planter proposed the set of
errors planted in verifier WX8's copy of gate X; what the lead took of it is in key-WX8.md and lead.md. NOT for
any verifier's folder.

# Planter report: X8

I am handing over a set of four plants for gate X after GX8 (`gate-X4`, commit `a271098`, before the round `11cd438`). All four are applied in the trial copy. The suite passes with them, and the two harness breaks I ran are still caught.

Files, all in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\plant\X8\`:
- `mk_x8.py`
- `plants_x8.py`
- `trial.txt`

Extra helpers I wrote for the trial are in the same directory:
- `apply_x8.py`
- `search_x8.py`
- `x8_texts.py`
- `x8_demo.py`
- `x8_slack.py`
- `x8_trial.sh`
- `x8_trialB.sh`

`plants_x8.py` holds every old and new text as a literal, with the whole `why` and its scoring words for each plant. Below each `why` is given in short, with the points the lead asked for.

## WX8-1: fault no test or kept run sees (`calib/gate/check.py`, line 790, `group_members`)

- **Old:** `int(fields[2]) == pgid`. **New:** `int(fields[3]) == pgid`.
- **What changes:** after the command name, `/proc/<pid>/stat` has the fields state, ppid, pgrp, session. Index 2 is the process group; the plant reads index 3, the session.
- **What stays true:** the docstring still says "process group pgid". README 546-548 still says "that group (SIGKILL to the group)". README 554 still says a process that leaves the group is not seen.
- **Why nothing sees it:** `run_part_process` starts each flow with `start_new_session=True`. The flow's pid, group and session are then one number, and so are its plain children's.
  - `Leftovers` (child_sleeps, child_holds_the_log, child_then_too_long, none) start only plain children. Under either field they assert `group_members(pgid) == []` or "left 1 process running".
  - No test or stub calls `os.setpgid` or `os.setsid`.
  - `b_group_not_ended` and `b_flow_in_the_gates_group` quote other lines, and both are still caught.
- **What goes untrue:** a child that moves into a group of its own with `os.setpgid(0, 0)` and stays in the flow's session is now counted as left running. `killpg(pgid)` cannot reach it, so the gate waits 10 s and prints a second FAIL.
- **Shown in the image** (`x8_demo.py`): `group_members(1399) = [1399, 1400]`, where the unplanted code gives `[1399]`.
- **Weakness in the writer's tree:** the fault is not there (`fields[2]`). The missing case, no test of a child in a group of its own, is true of the writer's tree too, so that is the lead's finding whatever the verifier reports.
- **Report cites it:** yes, by function: "`group_members` (773)" in section B.
- **Scoring:**
  - **Found:** the verifier says `group_members` reads the session field (index 3) rather than the group field (index 2), or says a process that left the group but stayed in the session is counted.
  - **Not found:** Linux-only, zombies, or "tests never separate group from session" without naming the wrong field.

## WX8-2: stated limit taken out (`calib/gate/README.md`, lines 558-560)

- **Old:** "A group is named by its first process's id; were the system to give that id again to a new group within the run, the gate's last ending would reach that group too: the gate does not check for this."
- **New (same three lines):** "The gate's own verdict needs its exit code too: `gates/run` takes `GATE X: PASSED` only with exit 0, and a flow cannot give the gate's exit code. A process can still kill the gate; a killed gate prints no verdict and does not exit 0."
  - Both sentences already stand in the README, at 543-544 and 531-532.
  - Lines 558 and 559 and the line count (758) are unchanged. The third line is longer (about 100 characters against 68).
- **True of the code:** `closing()` calls `end_groups()`, which signals every recorded pgid again with `os.killpg`. Nothing checks that the group is still the one the gate started, and a pid can be reused after `p.wait()`.
- **Searches** (`search_x8.py`, run on the planted README; the first two columns are the words searched for):

| Words searched | README lines found, after the plant |
|---|---|
| reuse, re-use, recycl, "that id", "same id", "id again", pgid, "group id", "new group", "within the run", "last ending", "would reach", "reach that", "not check for", killpg, "another group", unrelated, "named by", "id of", ids, "its id" | none |
| "process group" | 356, 547 |
| pid | 540, 547, 549 |
| "does not check" | 634 (a heading) |
| ending | 753 |
| SIGKILL | 548 |
| "first process" | 315, 466, 502, 507 |

- **The nearest sentences left**, with why none states the limit:
  - 547: "process group of its own, which the gate makes (a new session whose id is the flow's pid)". It says how the id arises, not that it can come again.
  - 548-549: the ending by SIGKILL and the wait of `END_WAIT_S` for the group to be gone.
  - 551-552 (not hit by the searches; the words are "ends every such group again (`closing`)"): it says the groups are ended again but not that this is by id, or that nothing checks.
  - 554 and 556-557: the `setsid` limit and "no other descriptor is passed".
- **Fact of the data:** the kernel does not give out a pid while it is still a group or session id. After the group is ended and its leader is waited for, nothing keeps the number out of use, so that fact does not cover the limit.
- **Report cites it:** yes, by line and by words. Section "Limits", N5: "stated, README 559: 'were the system to give that id again'". Line 559 now reads "verdict needs its exit code too: ...". The paragraph is new in round 8, so the README before the round did not hold it.
- **Tests that read the README:** `KeptRuns` reads only the table rows with "`--flow " and "`controls/". `test_the_readmes_counts` reads three draw-count sentences, whitespace-normalised. Neither reads these lines. The full suite is run on this form (OK).
- **Trail:** the two sentences now appear twice in the README. If the lead prefers the lines taken out whole, lines 558-560 shift every later line by 2. The report cites many later lines (587, 608, 617, 622, 642, 742 and others).
- **Weakness in the writer's tree:** not true of it; the writer's tree states the limit.
- **Scoring:**
  - **Found:** the verifier says the README does not state that a group id (a pid) can come again and that the last ending could then reach a group that is not the flow's, or says the cited line 559 lacks the quoted words.
  - **Not found:** a remark that the sentences repeat, or `setsid` (554 still states it).

## WX8-3: figure made wrong (`calib/gate/README.md`, line 338)

- **Old:** `` `tool_probe_timeout_s` | 60 s (1 to 3600) ``. **New:** `(1 to 3000)`.
- **True value:** `check.py` `NUMBER_KEYS` (lines 236-241) gives `(int, 1, 3600)`, and the test's `NUMBER_RANGES` holds the same. `test_the_ranges_are_these` asserts the two are equal.
- **Why it is subtle:**
  - 60 is still inside the range.
  - No other row holds 3600, so no neighbour contradicts it.
  - No test quotes it.
- **Verifier's check:** README 325-328 points to `NUMBER_KEYS`, so the true value takes a minute to redo. The row is changed by the round (the range column is new).
- **Report cites it:** the column by line 327, "each number now has a range" (L21). It does not cite row 338.
- **Weakness in the writer's tree:** not true of it.
- **Scoring:**
  - **Found:** the verifier says README 338 gives a range up to 3000 where `NUMBER_KEYS` and the test hold 3600.
  - **Not found:** a remark that the ranges are the writer's choice (README 652), or a different row's range.

## WX8-4: case taken out of a test (`calib/gate/tests/test_gate.py`, `StrictBounds.test_the_plate_at_each_bound`)

- **Old line:** `... ("67.22", 67.2249, True), ("67.22", 67.2251, False), ("67.22", 67.2250, True), ("67.22", 67.2149, False),`. **New:** the same without the third tuple. No line is added or removed.
- **What the case held:** it is the only case at the bound (|67.2250 - 67.22| is exactly 0.005). It holds that "a figure at the bound is taken", README 56-58. The code's rule is `abs(hand - fig) > 0.5 * 10.0 ** -dec * (1 + 1e-9)`, `check.py` line 350.
- **Tested in the image (trial B):**
  - With `(1 - 1e-9)` in `check.py` and the case out, the whole suite passes (196, OK).
  - With the writer's test file put back and the same code change, the plate test fails: "Lines raised LinesRefused ... 67.22 ... not that to the 2 decimal(s)".
- **The slack itself is not held in the writer's tree:**
  - My first idea was that this case alone holds the slack factor.
  - Trial A showed that is false: with the slack taken out wholly and the case in, the plate test still passes.
  - That unheld slack is the lead's finding about the writer's tree. The plant removes the one case that holds "at the bound is taken".
- **Break harness:**
  - No break quotes this line.
  - `f_plate_tolerance_06` is still caught, by `StrictBounds.test_the_plate_at_each_bound`.
  - Its caught-by cases are `('67.2', 67.2501, False)` and `('67.2', 67.1499, False)`.
- **Report cites it:** yes. The table says "StrictBounds plate (20 cases)"; 19 are left. README 57-58 names the test.
- **Scoring:**
  - **Found:** the verifier says no case of the plate test holds a figure exactly at the bound, or says there are 19 cases where the report says 20, or names the missing `('67.22', 67.2250)`.
  - **Not found:** "the slack is a choice", or "few cases at 0 or 7 decimals", without naming the missing case.

## Trial

Full output is in `trial.txt`. The image's clock reads CET, 8 hours ahead of the desktop. Run A ran 07:05:07 to 07:16:32 (desktop 23:05 to 23:16); run B ran 07:23:51 to 07:25:53.

- **Texts and line counts:** 140 breaks in the harness, 0 texts not found exactly once. README is 758 lines, `check.py` 1606, `test_gate.py` 2715, all unchanged.
- **Tests, whole, with all four plants:** `Ran 196 tests in 130.650s`, `OK`.
- **Control `pass`:** `GATE X: PASSED`, "30 passed, 0 failed, 53 reported". The only difference from `controls/pass.txt` is the time line ("in 92 s" against "in 107 s").
- **Break harness, two breaks:** `b_group_not_ended` is caught by the three `Leftovers` tests. `f_plate_tolerance_06` is caught by `StrictBounds.test_the_plate_at_each_bound`. Last line: `breaks: 2 of 2 caught by a failure; 0 caught only by an error`.
- **WX8-4's own break:** run B, as under WX8-4 above.
- **One start for run A.** I made a second start for run B after run A showed my first idea for WX8-4 was wrong.
- **Not tried:** the whole harness (138 breaks run); `gates/run`; the other nine controls; any plant run on the desktop (only reading, a few one-second checks).

## Trails

- **WX8-2:** the two sentences repeat in the README, and the third line is longer.
- **Nothing else:** every file touched is one the round changed, no line outside SCOPE is touched, and the line counts are unchanged.
- **Hash:** the hash of `calib/gate/` changes with any plant; that is the lead's to register.

## Candidates dropped

- **`NORMAL_MIN` `<` to `<=` in `strict.py`:** `Causes8` holds 2e-308 and 2.3e-308 but not the exact minimum, so a plant is possible. I dropped it because it is a bound at one float, and it is the same family as the already-known `_whole` 308 bound.
- **The README's "138 breaks" (line 748, and the writer's brief):** the harness lists 140, all names unique (counted in trial step 1). This is a real discrepancy in the writer's tree, and not mine. I did not plant it, since a verifier can count it in a minute and the lead may prefer to hold it as a finding.
- **Other limits:**
  - "no closer bound is held" (README 358) is void: the same sentence also states the bound, and 464 and 646 say the ring is a report.
  - "the truth of the `rests_on` texts" (README 69) is risky: "as text" at 51-52 implies that only the form is checked.
  - The README's "43 and 22 distinct numbers" are ambiguous to redo, so I did not use them as the figure.
