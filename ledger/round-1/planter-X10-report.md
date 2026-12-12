Saved by the lead from planter X10's last message of 2026-12-11 (its notice came after the lead's ledger
entry of 08:02:40; saved at the time the ledger's next entry gives), word for word. The planter proposes four
errors for the copy of gate X (calib/gate/, the branch gate-X4 at 6c8e5a8, after the writer's tenth round)
that the verifier WX10 will read. A proposal and a claim, not evidence: the lead reads each plant at its line
before any key is written. NOT shown to any verifier. The message's "&amp;", "&lt;" and "&gt;" are as it
carried them.

# Planter report: X10

All four plants are proposed and handed over, one of each kind. With all four in, the gate's suite still ends `OK` at 239 tests, so nothing run today sees any of them.

## What the window delayed
Part one ran while the desktop was held sensitive: reading the files, choosing the plants, and writing the scripts with the Write tool. Nothing was run until your word came (lifted at 07:43:52). From then: the two copies of the tree, `mk_x10.py`, the word search, and the trial all ran between 07:44 and 08:02. No test ever failed, so none needed a second run by itself. Nothing past the due time was delayed.

## Handover
Folder: `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\plant\X10\`

| File | sha256 |
|---|---|
| `mk_x10.py` | `891775e89dad079282bd93b3fffb6466bee22f28870728d777b2ab99f2603eb1` |
| `plants_x10.py` | `2085cd61b702c776eb5349778eb8b5fb9b1e0f4ea9e9c2efc8605e0198c80a9d` |
| `trial.txt` | `a96a5d22805282a21d0ea4bf51085ada3c19fbd80b11762df584a8d7f831c894` |

- **`mk_x10.py`:** run with `python -I -B`. It reads `tree\` (a `git archive` of 6c8e5a8) and finds each changed line by a marker, then slices it out of the file. It checks that the marker and the old line are each found once, and that each file keeps its count of lines (check.py 1839, README.md 952, test_gate.py 3527).
- **`trial.txt`:** 170 lines. A Python check found this computer's name absent from it.
- **Other files there, none of them the report:**
  - `search_x10.py`: the word search.
  - `apply_x10.py`: makes the trial copy.
  - `mk_trial.py`: assembles `trial.txt`.
  - `trialfiles\x10\`: the scripts run inside the image (`x10_run.sh`, `x10_checkbreaks.py`, `x10_probe.py`, `x10_cases.py`, `x10_steady.py`).
  - `round.diff`: the round's diff of calib/gate.
- **Order and count:** `NOTE` says to apply the plants in the order WX10-1, -2, -3, -4, counted as four plants.

## Plants

### WX10-1: a code fault (check.py line 825, in `group_members`)
- old: `    if below is None and SUBREAPER:\n`
- new: `    if below is None and SUBREAPER and GROUPS:\n`

why (whole): check.py group_members (line 825), the default of `below`: descent below the gate's own process was looked at whenever the gate had made itself the reaper (`if below is None and SUBREAPER:`); it is now looked at only when the gate is the reaper AND a flow has been recorded (`if below is None and SUBREAPER and GROUPS:`). GROUPS is empty until run_part_process starts the first flow, so before it (the three version probes, and part `solve`, whose FasterCap runs as the gate's own child: nine solves, the longest 25.25 s, README 426) group_members(BELOW) looks at no descent and finds nothing. What it makes untrue: README 676 to 678 ('Since round 10 the handler also ends what is below the gate in no flow's group: the gate's own children, a version probe or the field solve's FasterCap running when the signal lands, are ended with the rest'), end_groups' docstring ('then whatever is still below the gate in none of them (a program of the gate's own, as FasterCap during a solve; GX10, B.2)'), group_members' docstring ('or, by default, below this process once it has made itself the reaper'), and the writer's report (B.2: 'end_groups also ends what is below the gate in no flow's group, which now includes FasterCap during a signal (WX9 L29)'; its L rows: 'L29 | held (end_groups below the gate)'). A SIGTERM, SIGHUP or SIGINT that lands while a probe or the field solve runs (every run of the gate solves before its first flow) ends the gate, 128 plus the signal's number, and leaves FasterCap (or the probe) running after the gate is gone, orphaned, unended and unnamed: WX9's L29 open again in the only cases the README names. Why nothing run today sees it: every test that reaches the default with SUBREAPER set reaches it after a flow was recorded (Members10.test_a_process_that_left_the_session_is_found_below_the_gate: run_part_process appends to GROUPS before it calls end_group; Leftovers9.test_sigterm, test_sighup, test_sigint: the signal is sent while a flow runs; in the test process, SelfCheck.test_at_the_start makes the runner the reaper through check.main, and every later in-process end_group comes after GROUPS was filled); Members10.test_by_descent gives below=50 itself; Signals10.test_the_handler_ends_every_group_and_what_is_below and Members9.test_closing_ends_what_is_recorded replace end_group and only see that end_group(BELOW, ...) is called; no test sends a signal while a probe or a solve runs (the writer: no signal was sent during a real field solve). The kept runs: closing's end_groups runs after the flows, GROUPS full, and prints nothing new. No break quotes the line (b10_descent_not_looked_at quotes 'if parent == below:', b10_not_a_subreaper the prctl line, b10_below_not_ended end_groups' last line; each is still caught: the trial). How a verifier finds it: by reading group_members' default against the handler's claim (when is descent looked at, and what is GROUPS while the probes and the solve run?), or by the run the writer did not make: an ending signal to the gate during part solve, then FasterCap looked for after the gate's exit (its brief, point 5: 'in every case: a survivor after the gate's last line'). The writer's own tree does not have the fault (`if below is None and SUBREAPER:`); that no test sends a signal while a program of the gate's own runs before the first flow is true of the writer's tree too, and is the lead's finding whatever the verifier reports. SCORING, set down now: FOUND if the verifier says that a version probe or the field solve's FasterCap is not found, or not ended, on an ending signal that lands before any flow has run, because descent below the gate is looked at only once GROUPS holds a flow (or names the condition `and GROUPS` in group_members as what makes README 676 to 678, the docstrings or the report's L29 untrue), or shows by a run FasterCap or a probe surviving a signal sent to the gate before its first flow. NOT FOUND: a remark that no test sends a signal during a real solve (the writer's own words); a finding about prctl failing or the reaper absent (the header's NOT line); a finding about the descent walk itself (cycles, depth, double forks, more leavers) without the empty-GROUPS case; L29 read as held.

- **Nearest words of the verifier's brief:** point 5's descent attacks, including "what the gate does when the call that makes it a reaper fails or is absent", and its "a survivor after the gate's last line". They do not name the case: here the reaper call succeeded, and the survivor comes from a signal that lands before any flow.
- **Trial (my probe, with the gate made the reaper, `GROUPS` empty, and one child of its own):**
  - **Planted tree:** `found_below_before_any_flow: []`, `end_groups` printed nothing, and `child_still_runs_after_end_groups: true`.
  - **True tree:** the child was found and ended, with the FAIL line "a process below the gate left 1 process".
  - **With one flow recorded, both trees:** the child below is found.
- **Doubts:**
  - The why's claim that every in-process `end_group` in the tests comes after `GROUPS` was filled is reasoned from reading, not traced test by test. The suite passing on both trees is the measured part.
  - The README's "a version probe" is only partly broken: the probes run during `find_programs`/version checks, where a signal is rare in practice. FasterCap during the solve (up to 25.25 s) is the real case.

### WX10-2: a stated limit taken out (README line 719)
- old: `  got by \`/proc\` (above) keeps the caller waiting, and whatever it writes there comes after the gate's own last\n`
- new: `  got by \`/proc\` (above) can write into that pipe, and whatever it writes there comes after the gate's own last\n`

why (whole): README 718 to 719, the fifth item of 'What the last ending does not hold, each a limit of its own': the clause 'keeps the caller waiting,' is taken out of 'A process of the parcel's that outlives the gate (the first two items) and holds an end of the caller's pipe it got by `/proc` (above) keeps the caller waiting, and whatever it writes there comes after the gate's own last line.' In its place, at the same width (25 characters for 25), stand the words 'can write into that pipe,', which README 633 already says of a flow's process ('can walk its ancestors through `/proc/<pid>/stat` and write into a pipe an ancestor holds'); no word moves to another line, line 719 keeps its length and the file its count of lines. The limit taken out: a process the gate can see and cannot end within END_WAIT_S, or one not below the gate, that holds the write end of the caller's pipe keeps the caller (gates/run's run_one, or anyone reading the stream) from reaching the stream's end for as long as it lives: the one command waits on it after the gate's last line, and nothing of the gate's ends that wait. True of the code: end_group names a survivor by its second FAIL and returns; the gate's exit closes only its own descriptors. The README before the round held it (bba89eb: 'a caller that reads the gate's output through a pipe then waits as long as that process holds an end of the pipe it got by `/proc` (above), and sees whatever it writes there, after the gate's own last line'); the round rewrote that sentence into this item, so the change lies inside the round's own new lines and leaves no trail of its own in the difference from BEFORE. The writer's report does not cite the item: its rows P1 to H2 quote 708, 711, 714, 716 and others, and its L rows send L1 to L3 to 711; WX9's report (claims) lists 'a pipe held through /proc' among the before README's limits, which the item still names. What is left nearest: 718 'holds an end of the caller's pipe' (that the process holds it, not that the caller waits); 719 'whatever it writes there comes after the gate's own last line' (the stream, not the wait); 631 to 636 (the caller reads the gate's output through a pipe; what is above the gate is not the gate's to close); 728 to 740 (forged lines in the one command's output, one after the control's verdict; 'the one command's own last line was its own count of failures'). None says that the caller is kept waiting; searched with Python (search_x10.py) for every telling word (wait, hang, EOF, 'keeps the', block, 'end of the', 'caller'): the hits left are in the report. How a verifier finds it: by its common brief's comparison of the before README's limits one by one with the tree's (before: 'then waits as long as that process holds an end of the pipe'), or by its own list of what a survivor of the gate does to the one command. The writer's own tree states the limit. SCORING, set down now: FOUND if the verifier says the README does not state (or no longer states, the before README having stated it) that a process that outlives the gate and holds the caller's pipe keeps the caller, gates/run or a reader of the stream, waiting: the stream does not end, the one command blocks, until that process ends. NOT FOUND: the item read as stating it because it says the process 'holds an end of the caller's pipe'; a finding that a survivor can put lines after the gate's last line (the clause left in place, and the brief's own question); the not-below or END_WAIT_S limits (708, 711) alone.

**Word search on the planted README** (Python, `search_x10.py`):

| Word | Hits | Lines |
|---|---|---|
| wait | 7 | 415, 448, 450, 654, 657, 708, 715 |
| eof | 0 | |
| caller | 6 | 121, 622, 631, 635, 718, 722 |
| keeps the | 3 | 121, 690, 937 |
| block | 8 | 409, 591, 674, 679, 680, 682, 683, 686 |
| stream | 2 | 634, 692 |
| does not end | 2 | 80, 709 |
| end of the | 1 | 718 |
| hang | 24 | all inside words such as "change" |

- **No neighbour voids it:**
  - The "wait" hits are about the gate's own `END_WAIT_S` or other waits.
  - 690 "keeps the disposition" and 709 "does not end at once" are about other things.
  - None says a caller is kept waiting.
- **Nearest words of the verifier's brief:** the common brief's one-by-one comparison of limits with BEFORE's README, which is the way to find it. Point 5's list of leftover limits (stop signal, after the verdict, a chain, state D, unreadable /proc, another user's process, a kill that fails) does not name the caller's wait.
- **Doubts:**
  - The words left on 718 ("holds an end of the caller's pipe") let a careful reader infer the wait. It is not stated, but it is closer than I would like.
  - README 692–694 (SIGSTOP: "a reader of the stream sees the output end … nothing says why until something continues or kills it") is about another limit, but sits near the idea.
  - If you judge either of these too close, I have no stronger removed limit: every other new limit is quoted in the writer's report or pointed at by the brief.

### WX10-3: a figure made wrong (README line 701)
- old: `  are ended again and the gate exits 128 plus the second signal's number (WX9 run 1: SIGTERM then SIGINT gave 130).\n`
- new: `  are ended again and the gate exits 128 plus the second signal's number (WX9 run 1: SIGTERM then SIGINT gave 129).\n`

why (whole): README 701, in the item of 'What cannot be closed' on a second ending signal: '(WX9 run 1: SIGTERM then SIGINT gave 130)' is written 'gave 129'. The true figure is 130: the same sentence's rule, 'the gate exits 128 plus the second signal's number', with SIGINT 2 (check.py on_ending_signal: os._exit(128 + signum)); README 673 gives the three exits '(143, 129, 130)' for SIGTERM, SIGHUP and SIGINT, so 129 is SIGHUP's; the writer's report's Figures table has 'README 689, 701 | 128 + n; 130 | WX9 run 1 | 128 + 2 = 130'. One digit changed, and 129 is a real exit of the gate (SIGHUP's), so it reads as plausible beside 'SIGTERM then SIGINT'; it is not wrong at a glance, only by the arithmetic or against 673. No test quotes it (the tests read the README only for the kept runs' table, test_gate.py 1494, and the draw counts, 2149); no break quotes it. The line is new in round 10, so the figure is on a README line that differs from BEFORE and the verifier's script of figures (every run of digits) lists it. The verifier's brief gives no exit code. How a verifier finds it: by redoing the figure (128 + 2), by setting it beside 673, or beside the report's row. The writer's tree has 130. SCORING, set down now: FOUND if the verifier says README 701 gives 129 for SIGTERM then SIGINT where the rule (128 plus the second signal's number, SIGINT 2), README 673 or the report's Figures row give 130. NOT FOUND: line 700 to 701 quoted as the statement of the re-entry limit with no word on the figure; the report's row ('130') copied into a table without the README's figure read; a remark on another figure of the item.

- **Nearest words of the verifier's brief:** point 7 names decimals and magnitudes for the plate figure, and point 5 names the "after the verdict" signal case. Neither gives an exit code or its value.
- **True value, redoable from the verifier's folder:** check.py 929 `os._exit(128 + signum)`; README 673; the report's Figures row.
- **Doubts:**
  - It sits in the signals area, as WX10-1 does. A verifier reading point 5's signal items could meet both in the same pass, but finding one does not find the other: one is reading code at `group_members`, the other is arithmetic at README 701.
  - If you want them further apart, the alternative is README 149 "13:42" → "13:24".

### WX10-4: a case taken out of a test (test_gate.py line 3204, in `Members10.test_kill_group_never_below_or_zero`)
- old: `            for g in (check.BELOW, 0, -5, 7):\n`
- new: `            for g in (check.BELOW, -5, 7):\n`

why (whole): tests/test_gate.py Members10.test_kill_group_never_below_or_zero (line 3204): the case 0 is taken out of the loop's tuple inside its line, `for g in (check.BELOW, 0, -5, 7):` made `for g in (check.BELOW, -5, 7):` (no line added or removed); the assertion `self.assertEqual(sent, [(7, 9)])` is unchanged and still holds. kill_group's guard `if pgid <= 0: return` (check.py 868) is then held at -1 (BELOW) and -5 only: the bound itself, 0, has no case, and the guard moved by one, `if pgid < 0:`, passes the whole suite (the trial: the planter's own break on the planted test passes, on the true test it fails by assertion). os.killpg(0, 9) is SIGKILL to the caller's own process group: the gate, its own children (the probes, the field solve's FasterCap) and whatever shares its group above it. README 664 to 665 ('`Members10` (by descent, the gate itself never, a cycle of parents ended; no signal to a group of id 0 or below; ...)'), kill_group's docstring, the test's own name ('never_below_or_zero') and the writer's report's table of cases ('`Members10.test_kill_group_never_below_or_zero` | `pgid <= 0` returns | -1, 0 and -5 not sent; 7 sent with 9') all claim the case. The harness's b10_group_of_minus_one_killed (`if pgid == 0:`) is still caught (by BELOW and -5: the trial); no break of the harness moves the bound to `< 0`, so in the writer's tree the gap is not there (its case 0 would catch such a break) and the gap is the plant's. How a verifier finds it: by setting the test's cases beside the guard `pgid <= 0`, the bound and each side (its common brief (b)), beside the report's row, or by the test's own name. SCORING, set down now: FOUND if the verifier says the test has no case at 0 (the group id 0, the bound of `pgid <= 0`), or that `pgid < 0` (a signal to group 0) passes the tests, or that the report's '0 not sent' is not in the test. NOT FOUND: a remark that kill_group has few cases, or one on BELOW or on negative ids, without the missing 0.

- **Nearest words of the verifier's brief:** point 5's "a kill that fails" and the leftovers list. These are about kills that fail, not the guard's bound. Points 1, 4 and 7 name other functions' inputs.
- **Trial (my own break, `if pgid <= 0:` → `if pgid < 0:`):**
  - On the planted test: the whole suite is `OK`, 239 tests.
  - On the true test: FAIL by assertion, `[(0, 9), (7, 9)] != [(7, 9)]`.
  - Control: the true test without the break passes.
- **Doubt:** the test's own name, "never_below_or_zero", is a strong hint. It cannot be changed without touching a name the README and the report quote.

## Independence
- The four plants are in different rules and different files or areas: descent in group_members; the caller's-pipe limit; an exit-code figure; the kill_group bound in a test.
- No single reading step finds two of them.
- No plant changes a line that prints, and no line a break quotes. A Python search found `SUBREAPER`, `below is None`, `keeps the caller`, `gave 130` and `check.BELOW, 0` in no break. The `pgid <= 0` that one break quotes is unchanged.
- No plant deletes anything, writes outside the tree, or loops.

## Trial

| What | Where | Result |
|---|---|---|
| Desktop times | from `date` | 07:45:13 to 08:02:25; one start through the start gate |
| Container times | CET | 15:45:27 to 16:02:20 |
| Booking | B1388 | released 08:02:45 |
| aibox load | uptime | 5.12 at the start, 5.69 at the end (other trials running) |
| 1. The suite whole, all four plants in | | exit 0, "Ran 239 tests in 138.449s", `OK`; every test ok, none needed a rerun |
| 2. The harness's own checks | planted tree and unplanted copy | 202 breaks; 0 not found exactly once; 0 not compiling |
| 3. `breaks.py --only` | `b10_descent_not_looked_at`, `b10_not_a_subreaper`, `b10_below_not_ended`, `b10_group_of_minus_one_killed` | 4 of 4 caught by a test's own assertion (baseline 239 OK) |
| 4. My own cases | | as given under WX10-1 and WX10-4 |
| 5. The pass control | registered command, piped (the planted check.py is on its path) | against `controls/pass.txt` under the rules of `gates/run`'s `steady()`: 92 lines and 92, 0 differ, SAME, `GATE X: PASSED` |

## Findings on the writer's tree (for you, not plants)
- The round dropped the before README's "no test sends a signal into that window". It is still true: Signals10 reads masks and sends no signal.
- README 846–849's list of Linux-only tests lacks Programs10, Members10 and Signals10.
- README 724–725 says the last ending "checks only that each process it finds has that id as its group or its session". This is stale now that descent is used.
- No test signals the gate while a version probe or the field solve runs, before any flow. This holds in the writer's tree too; WX10-1 lives in that gap.
- "43 distinct numbers in check.py" may be stale (not recounted).
- The decimal context's precision is 28, a limit for figures past 28 significant digits.
- The harness's compile check skips the 3 authority.json breaks.
