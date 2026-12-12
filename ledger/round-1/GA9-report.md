Saved by the lead from GA9's last message of 2026-12-10 (saved within minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the agent's own transcript. GA9 is the writer
of gate A's ninth round, on the branch gate-A5. Its claims are claims until a verifier has read them. Its last
section, "For the lead only", answers the lead's question about the errors planted in the last verifier's copy
and is cut from any copy given to a verifier.
# GA9 report: gate A, ninth round

The round is done: commit **37910aa** on branch gate-A5 (worktree `C:\Users\logan\source\repos\OpenPHY-parcels\gate-A5`), on top of 22daaba. Nothing was pushed or merged.

**It finished at 19:46, not 18:30.** My first aibox run hung, and I did not say early that 18:30 would slip. The cause was my own scenario `check_2_case_edges`: it searched for an edge one float at a time. Under the break `NEAR_RATIO = 0.0201` the edge moves about 4e11 floats away. Run 1 went on 83 minutes, past the one-hour rule, with no output: the copy of `one.py` it ran still used plain `print`, which held its output until exit. I stopped it by its own task id. The search now halves. Every run since has printed as it went.

The lead's added point (19:10) is in this round, in its own section below.

**Final hash** (from `gates/run --hash`, run 10, on the committed tree):
- A: `c2cfd0468763a487fb9867d8910d0494ee000bf4af4af621979191752a58a231`
- A pass_lines: `779bc2a8bd01b244e5c9ede4a1f7ff57760bdb30724ad5c9f0490ee410dac1c4`

This pass-line hash is pasted from that run. It is the hash of this tree's `spec/targets.json`. WA8 gave 399cdafe… for the seam's file, so the two trees' files differ.

**Counts:** 71 scenarios and 449 breaks. `anchors.py` finds every one of the 449 anchors exactly once, with 0 faults.

## Limits first: what gate A cannot show

README line numbers are on the committed tree, found with a Python search. Each limit is either stated in the README or is a sentence added this round.

| # | Limit | Where |
|---|---|---|
| L1 | No real tool has been run; every verdict so far is of a stub. A Python search of the header lines of the 11 kept runs that have one shows each is a stub, and `tools/profile/` holds no parcel files. | added, README line 420 |
| L2–L3 | 1d's lookups and pin capacitances are held only at the slow corner. | stated, README line 220 |
| L4 | Check 2 asks refusals only of H1's table. | stated, README line 364 |
| L8 | sky130's chain holds only the mean of rise and fall. | stated, README line 411 |
| L10 | Entries the driver cannot reach are not counted (slow: 4 of 8). | stated, README line 353 |
| L12 | The "room" figures are arithmetic on kept SPICE figures, not new simulation. | stated, README line 345 |
| L15 | The five ranges were set after results had been seen. | stated, README line 45 |
| L15b | A range is what the gate takes as a value, not what passes. | added, README line 47 |
| L15c | The part of each range with which today's kept run still passes. | added, README line 60 |
| L17 | `confirm_pin_place` is now reached by scenarios. | added, README line 735 |
| L18/L24 | The independence check is a tripwire, not a wall; it now sees the tool's processes. What it still does not see: processes started from C code, and what a child process itself does. | added, README lines 544, 547, 573 |
| L19 | Time limits of 300 s and 900 s. | stated, README line 591 |
| L20 | Numbers written in the code: the round 6 list, and this round's added list. | stated, README line 375; added, README line 383 |
| L21 | One simulator, no parasitics. | stated, README line 436 |
| L23 | An entry with no finite SPICE figure is NOT COUNTED. | stated, README line 371 |
| L26 | Only the reference inverter and the NAND are checked. | stated, README line 432 |
| L28 | The chain's neighbour self-check is skipped with fewer than three corners. | added, README line 424 |
| L29 | A lookup exactly at the end of an axis is not asked. | stated, README line 435 |
| W5 | A value of 10**400 is now refused by name. | added, README line 72 |
| Added point | What a parcel's process can reach, and what that rule does not cover. | added, README lines 498, 513, 535 |

## A. The tool's child processes

- **What the watch now sees.** `toolworker.py` listens for every process the tool starts through Python (`subprocess.Popen`, `os.system`, `os.exec*`, `os.spawn*`, `os.posix_spawn`, `os.fork`, `os.forkpty`, `os.startfile`).
  - Any process started by a lookup or by the probe fails check `run`. A Liberty reader needs no child, so this is the stricter rule.
  - The profile command may start other programs (it may run ngspice). But a Python child, a fork, or a command that names the gate's directory fails `run`.
  - Each start is printed by `check_independence` as a `report run` line naming the command.
- **README.** The new section "What the independence check is" (line 544) says it is a tripwire for an honest mistake, not a wall. It says what the check sees and what it does not, and that the verifier reads the tool's source for the rest.
- **New stub.** `stubs/fail_reads_the_gate_by_a_child/` is WA8's stub, made the gate's own. Its kept run is `controls/fail_reads_the_gate_by_a_child.txt`, made in a throwaway copy and checked "same" against a second fresh run (105 lines). The result is "91 passed, 1 failed, 8 reports", `GATE A: NOT PASSED`, with the FAIL on `run` only.
- **Scenarios and breaks.**
  - `watch_sees_what_it_must` (more_scenarios_c) holds the watch, with 11 new breaks. Examples: "the watch does not see a process the tool starts", "a Python child of the profile command is let pass", "a child whose command names the gate's directory is let pass".
  - `tool_does_not_stand_on_the_gate` holds check.py's side, with breaks "what a lookup started is not kept", "what a profile command started is not kept", "the processes the tool started are not printed".
- **Proposed registry entry** (adding it is yours), after the fail_reads_the_gate entry in `gates/parcels.json`:
  ```
  {"name": "failing stub: a tool that runs the gate's own reader in a Python child",
   "command": ["tools/profile/gate/check.py", "--tool", "tools/profile/gate/stubs/fail_reads_the_gate_by_a_child",
               "--profiles", "tools/profile/gate/stubs/profiles", "--only", "env,1a,1b,1c,1d,2,3a,3b,4a,4b,4c,5,7"],
   "must": "fail", "kept": "tools/profile/gate/controls/fail_reads_the_gate_by_a_child.txt"}
  ```

## B. The harness

- **The four stale breaks, re-anchored and caught by name in run 4:**
  - `neighbour_corner` on `if not apart(eff, line):`
  - `doubling_needs_the_file` on 3a's `within(d, line)`
  - `spice_both_sides` on `ok = within(off, line)`
  - `worksheet_adds_up` on `within(res - r["expected_ps"], …)`

  The three pass-line breaks of `pass_lines_are_read_whole` ("a bool is a number", "inf is a number", "0 is a line") were also re-anchored, onto `return finite(v) and v > 0`.
- **The suite's ending.**
  - `tally()` prints `breaks: N judged: N caught, N missed, N anchor, N typing, N raised, N no baseline (...)`. The suite fails unless every judged break is caught; one anchor or one missed fails it.
  - That line is printed again by `tearDownClass`, so it is the last line before unittest's own count.
  - Every suite line goes through `tell()`, which flushes. This answers the coordinator's 16:4x note: buffered standard output used to reach the pipe after unittest's count.
  - Control (ii)'s gate lines now carry the prefix `[control ii printed]`. Scenario output is captured and printed under `[scenario NAME printed]`, escaped.
  - Tests that hold this: `test_harness_counts_and_fails_on_anchor_and_missed`, `test_harness_captures_what_a_scenario_prints` (six "GATE A: PASSED" mentions, all prefixed, nothing on standard error), `test_harness_lines_are_flushed_and_the_count_comes_last`. All harness tests passed in run 4 ("Ran 5 tests … OK").
  - In run 8's baseline output, no line starts with PASS, FAIL, report or GATE outside a prefix.
- **`tests/anchors.py`, final output:** `anchors: 449 breaks, 71 scenarios; 449 anchors found exactly once; 0 faults`.
- **The comparisons round 8 rewrote.** `tests/comparisons.py` lists each `within`/`apart` call in check.py with the live breaks that take it out (run 5):
  - 3a and 3b: "3a's doubled/untouched figures are compared the old way", "3b's figures are compared the old way" (`a_figure_that_is_not_a_number_fails`).
  - 1d: "1d's lookups compared the old way" (WA8's M10), "…inverter pin…", "…NAND pins…" (`nan_at_the_call_sites`).
  - Check 5: "check 5 against the reader compared the old way" (WA8's M11), "check 5 against the hand…" (`nan_at_the_call_sites`).
  - Chain, line 973: `spice_both_sides`. Line 1012: `chain_delay_is_held`.
  - Grid, line 1099: `grid_points_are_held`. Line 1135: `grid_neighbour_self_check`. Line 1163: `neighbour_corner`.
  - **One gap:** check.py:544, 1b's check that H3 and H4 close the fixed point to 2e-5 (`within(got - want, 2e-5 * want)`), has no break.
- **The raw `GATE A: PASSED` lines:** a scenario's forged tool now reaches the output only under its prefix. Held by `test_harness_captures_what_a_scenario_prints`.

## C. `confirm_pin_place`

Scenario `pin_place` (more_scenarios_e) runs on indented, kit-shaped text:

| The rule | Taken | Refused | Break |
|---|---|---|---|
| Lines in file order, the capacitance line inside the file | (2,4,6) | (4,2,6), (2,6,4), (2,4,19), (0,4,6) | "…in any order"; "a capacitance line beyond the file is taken" |
| No other cell between the cell line and the capacitance | — | inv's lines under nand2's cell line | "does not look for another cell" (M8); "sees only a cell line at column 0" |
| No other pin between the pin line and the capacitance | — | A's pin line with B's capacitance | "does not look for another pin"; "…only a pin line at column 0"; "…only up to the line before" |
| The cell line names the cell | nand2 | line 1, line 3, cell `inv` | "the pin capacitance's cell line is not read" |
| The pin line names the pin exactly | `pin (A)`, `pin ("A")` | line 3 or 5, `B`, `pin (AB)` | "the pin line is not read"; "a pin line whose name begins with the pin's is taken" |
| The line is a capacitance | line 6 | line 5, line 7 | "the capacitance line is not read" |

- **On SG13G2's real slow file**, scenario `pin_place_in_a_kit_file`:
  - the worksheet as it is gives 1a PASS;
  - the NAND's first-pin capacitance quoted at the second pin's line gives 1a FAIL, "another pin starts between the pin line and the capacitance";
  - the NAND's pins in the other order give 1a FAIL.
  - Breaks: M16, "1a does not confirm where the NAND's pin capacitances are", and the column-0 pin pattern.
- The README's sentence now says the function is reached (line 735).

## D. WA8's M2–M7, M9–M11, M13 and the gaps

**`grid_rules_at_their_edges`**: each bound is taken at its value and refused at the next float past it. Refused kinds: `True`, `False`, -inf, 10**400, `"1"`, None; for the sweep, 21 multiples and a tuple.

| Rule | Taken | Refused | Break |
|---|---|---|---|
| at_least_counted (whole number, 4 to 8) | 4, 8 | 3, 9, 4.0, True, 10**400 | (round 8's three) |
| tune_within_percent (finite, 0.1 to 3) | 0.1, 3.0 | next float below 0.1, next above 3.0, -inf, True, 10**400 | M2 "…just over 3"; "…just under 0.1"; "not asked to be finite" |
| self_check_margin (finite, not a bool, 1 to 3) | 1, 2, 3 | next float below 1.0, next above 3.0, True, -inf | M3; "just under 1"; "just over 3" |
| rounds (whole number, 2 to 20) | 2, 20 | 1, 21, 2.0, True | (round 8's) |
| sweep length (3 to 20) | 20 | 21, 2 | **M1 "more than 20 multiples" (new)**; "a sweep of two" |
| sweep members finite | ints | True, 10**400, -inf | "multiples not asked to be finite" |
| sweep starts at 0 | 0, -0.0 | next float above 0 | "starts just above 0" |
| sweep rises strictly | [0, 1, next float above 1] | repeated value, falling | (round 8's) |
| sweep ends at most 20 | 20.0 | next float above 20 | M4 "just over 20" |
| not a list | — | tuple, string | "a sweep that is not a list is taken" |
| `finite()` on 10**400 | — | 10**400 | "an integer too large for a float stops the gate" |

Every bound in `grid_rules` now has its own break.

**`settle_cases`** (gridpoint with a stand-in simulator):
- A NaN in the delay alone, or in the slew alone, means the entry is not reached (M5 and its mirror).
- When the driver's load must grow to about 4 times the sweep's top, the entry is still reached (M6).
- An input exactly at the tolerance is reached; the next float below that tolerance is not (M7, and "a little past").
- A missing no-load figure is now named (break: "ends on a list index").
- A table entry of 0, inf or NaN in the delay, the slew or the load is named before any deck is run (breaks: "is not named", "a delay of 0 is taken").

**Other new scenarios:**
- `nan_at_the_call_sites`: M10 and M11, plus the inverter-pin, NAND-pin and hand sites.
- `neighbour_nan_at_every_index`: a NaN at each of the eight entries. Breaks: NaN-first, first entry only (M12), first seven only.
- `summary_line_form`: M9, plus "another form".
- `check_2_case_edges`:

| Rule | Taken | Refused | Break |
|---|---|---|---|
| far, above (at least 1.4×) | last float at or above 1.4× | the next float below | M13 (1.3); "a part in 1e9 past 1.4" |
| far, below (at most 0.6×) | last float at or below 0.6× | the next float above | "only 0.61 times" |
| near (within 0.02 of 1) | the edge float at 1.02 and at 0.98 | the next float past each | "a little more than 2 percent" |
| beyond the end | 1 + 1e-12 | exactly at the end | "a point at the end is taken as beyond" |
| other coordinate inside its axis | at each end | the next float past each end | "a little outside its axis" |
| the point is finite | — | inf, -inf, NaN, 10**400 in either field | "not asked to be finite" |

## E. Causes named

Scenario `causes_are_named` and `settle_cases`; every case ends on the gate's own FAIL line naming the cause, plus NOT PASSED.

- **No finite no-load figure.** The entry is NOT COUNTED with the cause "the deck with no load added gave no finite figure…" (`gridpoint.py` settle; the check.py why-text).
- **10**400** in a pass line, or in any of the five authority values, is refused by its key's name (`finite()` catches the OverflowError). In a Liberty file it reads as inf and is named by the grid entry check.
- **`pass_lines.A` absent:** "spec/targets.json has no pass_lines.A".
- **A Liberty entry of 0** is named before any division.
- **A non-finite far case** is a named fault of check 2's own cases, not a false FAIL of the stub.
- **The slow file missing**, reached through `main`: "a timing file the gate reads is not in the image: ihp-sg13g2 slow: …", before any check runs. Check 1a run on its own also names it.

## F. Numbers, ranges, W5

- **Numbers written in the code.** I listed every number in check.py, gridpoint.py and libref.py with Python's `ast` module (411 in all; the script is scratchpad `ga9_literals.py`) and read them. The ones that decide a verdict are now listed with their values at README line 383:
  - 1a's 1e-9;
  - 1b's 1e-6, 1e-9 and 2e-5;
  - check 2's 1e-4 and 1e-9;
  - 3b's 1.0 percent;
  - 4b's 1e-9;
  - check 6's 1e6;
  - the fixed point: start at 0.1 ns, tolerance 1e-12, at most 200 turns;
  - first_guess: 80 halvings between 0 and 1e4 fF.
- **Ranges.** README line 47 and authority.json's `grid_points.about` say a range is what the gate takes, not what passes. From `room.py` on the kept run:
  - `at_least_counted` passes at 4 only; it fails at 5 to 8.
  - `self_check_margin` passes from 1.00 to 1.61 (the smallest neighbouring difference is -24.21 percent against a line of 15).
  - tune, rounds and sweep change which decks are run, so this cannot be known without simulating again.
- **W5:** with the change in E, a value of 10**400 is refused by name. Before this round, the gate stopped on OverflowError (README line 72).

## G. Runs

Times are from `date`; load averages are aibox's.

| Run | Time | Load | Result |
|---|---|---|---|
| 1 | 16:51 to about 18:14 MST, stopped | 6.85 at start | Nothing usable (the hang above). |
| 2 | 18:14 to 18:28, stopped | — | Anchors 446/446; `pin_place` and `grid_rules_at_their_edges` held, all their breaks caught; then the hang again. |
| 3 | 02:30:05 to 02:31:28 CET | 11.44 → 13.18 | "baseline: 7 of 7"; "33 judged: 32 caught, 1 missed". The near case took its edge from the gate's own value, which the break moves; mended. |
| 4 | 02:33:50 to 02:58:54 | 11.95 → 12.77 | "Ran 5 tests OK"; "baseline: 13 of 13"; "breaks: 113 judged: 113 caught, 0 missed, 0 anchor, 0 typing, 0 raised, 0 no baseline"; exit 0. |
| 5 | from 03:00:09, stopped before its baseline | 13.17 | room.py; `comparisons.py`; three controls "same"; the child stub twice "same". |
| 6 | stopped at 19:17 MST | — | Showed `env/inside.py`'s child loading planted modules (see the added point). |
| 7 | 03:20:04 to 03:22:00 | 12.32 → 11.38 | Added-point scenario held; 2 of 2 breaks caught. |
| 8 (final code) | 03:26:19 to 03:43:28 | 6.94 → 9.64 | See below. |
| 9 | 03:45:05 | — | Hash check only. |
| 10 | 03:46:19 | — | The hash above. |

Run 8's results:
- anchors: 449 found exactly once, 0 faults;
- `nothing_the_parcel_writes_is_imported`: 3 judged, 3 caught;
- fail_clamp, fail_any_pin, fail_reads_the_gate: each fresh run "same" as its kept file (103 lines);
- the child stub twice "same";
- baseline twice: "baseline: 71 of 71 scenarios hold on the gate as it is (0 skipped for want of the image)", then "Ran 8 tests in 237.459s OK" and "Ran 8 tests in 230.953s OK".

**Kept runs.** No existing kept file was remade. Fresh runs of fail_clamp, fail_any_pin and fail_reads_the_gate came out "same" after every change, including moving the environment check's working directory. A new line is printed only when the tool starts a process, and no older stub does. The only new kept file is the child stub's. All runs were booked as OpenPHY/GA9 (B1144, B1153, B1163, B1173) and released at 19:46.

**Not verified this round:**
- The whole suite with all 449 breaks (yours). About 300 breaks of scenarios I did not touch were not judged this round, though their anchors all resolve.
- pass_tool, fail_speaks, fail_vague_refusal and fail_chain_at_typical were not run again.
- `uncovered.py` was not run.
- No break holds check.py:544 (1b's 2e-5).

## Added point: what a parcel's process can reach

1. **Paths and when imports happen.**
   - check.py now sets `sys.path` before any import except os and sys: Python's own directories first, the tree after them, `''` dropped, the gate's directory and then the tree's top last (`path_of_the_gate`).
   - `hashlib` is imported at the top of check.py. It used to be imported inside `sha256_of`, which runs in 1a, after the tool's first process. `sim/spice.py` had already loaded it, but the late import is now closed anyway.
   - `sim.kits` and `sim.spice` are now imported in `main` beside `sim.chain`, `gridpoint` and `spec.profile`, before `freeze`. The two codecs that `printable` may need are looked up when the module loads.
   - `libref` and `gridpoint` come from the gate's directory, which the gate hash holds.
   - **`sim/` and `spec/` are held by no registry hash.** They are lead directories. Within a run, `freeze` and `verify_frozen` see a change made during the gate's run, but not one made before it starts (README line 513).
2. **The test:** scenario `nothing_the_parcel_writes_is_imported`.
   - It plants 18 telling module names (including multiprocessing, pickle, sitecustomize, hashlib, gridpoint, libref, zzshadow) at the tree's top, in `tools/profile/` and in `build/`.
   - It runs the gate's text under test in its own process with an audit hook, on the passing stub.
   - Final run: nothing planted was loaded by any process, and no import happened after the first process the gate starts.
   - Breaks, all caught: the tree's top put back at the front of the path (the gate then loads planted argparse, ctypes, hashlib, libref, subprocess and tempfile); an import inside check 1b (colorsys loaded late); the environment check run in the tree's top again.
   - **A real hole this found:** `env/inside.py` (your file) starts `python3 -c "import sys, numpy…"` without `-I`. Because the gate started it with the tree's top as its working directory, numpy loaded the planted `ctypes` and `pickle` from there. The gate now starts the environment check in an empty temporary directory. `inside.py` itself still starts that child without `-I`; that file is yours to change.
3. **The stream.** For its own process, gate A calls `prctl(PR_SET_DUMPABLE, 0)` before anything of the parcel's starts, and prints only through `emit`, escaped. What sits above the gate's process is the one command's to state.
4. **README.** The rule, what it rests on, and what it does not cover are at lines 498–540. A file the gate hash holds that a process changes and changes back within a run is named as the one command's limit.

## For the lead only

My own Python search (scratchpad `ga9_four.py`) of my tree at 37910aa:

1. `confirm_pin_place`'s pattern is `^\s*pin\s*\(`. The pin-name pattern also starts `^\s*pin\s*\(\s*…`. There is no `^pin\s*\(` in it.
2. README line 334 says "slow passes for f from 0.8782 to 1.1615". room.py printed 0.8782 again this round.
3. The README holds "A lookup exactly at the end of an axis …", at line 435 (433 before the round's last README edits).
4. `more_scenarios_d.py` line 701 holds the sweep `[0.0] + [0.5 * i for i in range(1, 21)]`, which is 21 multiples, among the refused values. This round adds its own case of 21 and the break M1 for the length's upper bound.
