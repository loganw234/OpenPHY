Saved by the lead from GA8's last message of 2026-12-10 (saved within minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the agent's own transcript. GA8 is the writer of
gate A's eighth round, on branch gate-A5. Unverified: no verifier has read it. Its last section, "For the lead only",
answers the lead's start message about the errors the lead had planted in the seventh round's verifier's copy: that
section is cut from any copy shown to a verifier.

# GA8 report: gate A, eighth round

**Commit:** `22daaba` on branch gate-A5 (worktree `C:\Users\logan\source\repos\OpenPHY-parcels\gate-A5`), on top of 1274269. Nothing was pushed and the seam was not merged. Only `tools/profile/gate/` changed. spec/budget.py and PLAN.md were not touched.

## Limits: what gate A cannot show
Each line number is in `tools/profile/gate/README.md` at 22daaba.

1. One corner's SG13G2 delay tables can be scaled by these factors and the gate still passes: slow 0.8782–1.1615, typical 0.9114–1.1384, fast 0.8893–1.1215. Stated, README line 301.
2. A file with rise and fall exchanged passes at slow and at fast; it fails only at typical. Stated, README line 309.
3. Every figure under limits 1–3 is arithmetic on the kept SPICE figures. That the SPICE side does not move when a table changes is believed, not measured. Stated, README line 313.
4. There is one driver, so slow is held on one column only. Stated, README line 321.
5. Slow's unreached 18.6 ps column passes when scaled by g from 0.001 to 0.543 or from 0.861 to 100. Only the self-check holds that column. Stated, README line 326.
6. Check 2 asks only one arc: H1's `cell_rise`, in the slow file. Stated, README line 332.
7. The transition tables are never held against SPICE. Stated, README line 335.
8. A count that falls short because an entry did not converge is the parcel's FAIL, though the cause can be the gate's own tuning. Stated, README line 339.
9. Several of the gate's own choices live in its code, are not checked at run time, and the README now gives each with its value: the step divisor 50, the stop at 20×, the start at 2×, the floor at 0.1× the pin, `NEAR_RATIO` 0.02, and far at 1.4 / 0.6. Stated, README line 343.
10. The number of entries reached moves with the gate's choices. Stated, README line 350.
11. On SG13G2, `gate_delay_ps` never enters check 6. Stated, README line 355. Row 6 now also says what check 6 adds for each kit (README line 196).
12. On sky130 the chain holds the mean of two arcs, so it is blind to changes in opposite directions. Stated, README line 361.
13. gf180mcuD is reported only. Stated, README line 196.
14. The profile's metal and device figures are not checked, nor its standing words. Stated, README lines 370 and 373.
15. Arcs with a `when`, other cells, and other units are not checked. Stated, README line 375.
16. A lookup exactly at the end of an axis is not asked. Stated, README line 378.
17. Check 6 uses one chain structure, and the gate does not check that the runner's models are right. Stated, README lines 379 and 381.
18. A shared mistake smaller than the room is not seen. Stated, README line 383.
19. The `chain_delay_ps` line compares the tool with the same code. Stated, README line 388.
20. The grid driver's edge shape is not the characterisation's. Stated, README line 390.
21. A tool built to recognise the gate's points is not caught. Stated, README line 393.
22. A tool that runs the reader's text as code is not stopped by the watch. Stated, README line 451.
23. The tool runs with the gate's rights. Stated, README line 457.
24. The time limits are 300 s and 900 s. Stated, README line 464.
25. `tests.txt` and `fail_typical_as_slow.txt` are not controls and do not reproduce. Stated, README line 520.
26. A break whose typing error surfaces as another exception inside a listed scenario counts as caught. Stated, README line 580.
27. The untested list comes from round 7's uncovered.py run, with 1274269's line numbers. Stated, README line 586.
28. The five values' ranges were set after results had been seen. Stated, README line 44.

## A: non-finite figures
- **New helpers in check.py.** `within(d, bound)` and `apart(d, bound)` (around lines 97–106) both require `finite()` of both arguments. Every comparison with a line or bound uses one of them. The verdict is PASS only when the one that must hold holds.
- **3a and 3b:** `if not within(d, line)` at check.py:708, 715 and 748. The mirror check uses `if not apart(dn, 1.0)` at check.py:741.

How NaN, inf and -inf end at each comparison:

| Where | Comparison | What happens to NaN, inf, -inf |
|---|---|---|
| check.py:425, 427 | re_add | FAIL |
| check.py:467 | 1a header | FAIL |
| check.py:517, 519, 523 | 1b | FAIL |
| check.py:541, 545 | 1c (the worst-of treats NaN as worst) | FAIL |
| check.py:560, 570, 582 | 1d | FAIL |
| check.py:600 | refusal numbers | FAIL (the number is "missing") |
| check.py:625, 636 | case guards | refusal of the case (a fault) |
| check.py:630, 633, 638 | case guards | `not(False)` gives a fault, a refusal |
| check.py:825, 845 | 4b | FAIL |
| check.py:900, 905 | 5 | FAIL |
| check.py:931, 980 | 6, `isfinite` guard | FAIL before any deck |
| check.py:947, 986 | 6 chain | FAIL |
| check.py:1071 | grid | FAIL |
| check.py:1098, 1107 | self-check | NaN becomes the smallest difference, so NO PASS |
| check.py:1122, 1135 | neighbour effect | same as the self-check |
| check.py:125 | `pass_lines` `number()` | refusal |
| check.py:1008–1018 | grid_rules | refusal |
| check.py:222, 302, 327, 340, 376, 1130 | counts and indices | cannot reach: integers from the code |
| check.py:414 | lookup place | refusal |
| gridpoint.py:148 | settle | only finite figures are taken; an entry with none is NOT COUNTED as "SPICE gave no finite figure" |
| gridpoint.py:154, 157, 161, 162 | settle | cannot reach: they see finite values only |
| gridpoint.py:65, 70 | first guess (start point only) | a NaN goes to the upper bound; it cannot change a verdict |
| gridpoint.py:104 | `cd > 0` | cannot reach: `cd` is made from finite values |
| libref.py:114, 193 | inside the table | NaN is outside, so ValueError, which is caught and FAILs |
| libref.py:206 | fixed point | NaN never converges, gives a NaN delay, and FAILs downstream |

- **Scenario `a_figure_that_is_not_a_number_fails`** (more_scenarios_d.py) uses WA7's tool, which gives NaN for any path not under the kits' root. Under it, 3a and 3b FAIL. Its breaks put back the three old comparisons and the negated `within`/`apart`; all are caught.

## B: room per corner (`tests/room.py`, kept beside the tests)
- **Scale range for the whole gate:** slow 0.8782–1.1615, typical 0.9114–1.1384, fast 0.8893–1.1215. With the grid part alone, fast reaches 1.1519; the self-check cuts it to 1.1215.
- **Rise and fall exchanged:**

| Corner | Verdict | Worst | Self-check smallest |
|---|---|---|---|
| slow | passes | +7.14 | -21.48 |
| typical | FAILS | +19.94 | — |
| fast | passes | +13.15 | -20.40 |

- **As pinned:** the smallest self-check difference is -24.21.
- **How to remake them:** `python -I env/run -- python3 -I -B tools/profile/gate/tests/room.py`. All of these figures are arithmetic on `controls/pass_tool.txt` (GA7's kept run); none is a new simulation. The README says so at line 313.

## C: tests that hold their names
- **`every_python_child_is_isolated`** now runs the env check, the worker and the profile command. It needs `-I -B` on each start, and exactly 3 starts. Six breaks: `-I` or `-B` removed from each of the three.
- **Time step:** three entries with distinct own steps, finest first, in the middle and last. A first try picked two entries whose steps were equal (0.372 both), so the scenario failed on the unbroken gate; I fixed that.
- **`grid_rules`:** NaN and inf refused, 3 refused, every bound checked with a break, and the self-check boundary (exactly margin × line is NO PASS) with a NaN neighbour.
  - That NaN was first placed first in the list, where it could not show the break. Moved to second place, it now catches it.
- **Per-arc report** is checked at all three corners.
- **`printed_forms_are_the_masked_ones`** checks the masked time and the bare `python` version line.
- **WA7's twelve breaks:**
  - Caught: W1, W2, W3, W4, W6, W7, W9, W10, W11, W12.
  - W5 (`isfinite` removed from grid_rules) and W8 (`max(4, …)`) can no longer change a verdict. The ranges refuse NaN and inf on their own (a NaN or inf fails every bound and the strict rise), and the floor is already 4. They are equivalent mutants, so no test can catch them.

## D: the five values
| Value | Taken | Refused |
|---|---|---|
| `at_least_counted` | a whole number from 4 to 8 | anything else, including floats, `true`, NaN, inf |
| `tune_within_percent` | a finite number from 0.1 to 3 | outside that, NaN, inf |
| `self_check_margin` | a finite number from 1 to 3 | outside that, including 0 and 0.99 |
| `rounds` | a whole number from 2 to 20 | 0, 1, 21 or more, 6.0, `true` |
| `sweep` | 3 to 20 finite numbers, starting at 0, strictly rising, at most 20 | a repeated multiple such as `[0.0, 0.0]`, anything else |

- The table is in the README at line 44 and held by `grid_rules_from_authority`, with one break per bound.
- `authority.json` now records, for each value, `set_in` and `takes`:
  - `at_least_counted`, tune and margin were set in round 6 by the lead's brief, before any grid result.
  - rounds and sweep were set by GA6 at 04:57, before the first result at 05:20.
  - All the ranges were set in round 8, after results had been seen.

## E: README text
- Row 6 now says what check 6 adds for each kit (README line 196).
- 8a, 8b, 8c and 8d, and the code's literals, are covered in the limits list (items 6, 7, 5, 8 and 9).

## F: text fixes
- `-B` added to every documented command: README lines 10–11 and the tests command; the docstrings of check.py, diagnose.py, loads.py, pex.py, the stubs, one.py, uncovered.py, test_gate.py and child_proc.py; and test_gate.py:581, where the child is now actually started with `-B`.
- README lines 74 and 340 now give the real profile command: toolworker `--profile`, run through runpy with `-I -B`.
- README line 341 now says `-I -B`, and that every child is started that way.
- The kept-runs sentence now names the eight registered controls and says that `tests.txt` and `fail_typical_as_slow.txt` are not controls and do not reproduce.
- Counts: 61 scenarios and 376 breaks, counted from the harness's own lists on aibox in this round. The README says the last full run, 345 of 345, is GA7's on 1274269.

## G: runs
All on aibox through the start gate. Times are from `date` on the desktop (-0700).

1. **14:36–14:59** (`ga8_run1.txt`):
   - room.py: exit 0.
   - one.py: exit 1. `grid_entries_and_tuning` failed on the unbroken gate, and the NaN self-check break was missed.
   - unittest: 60 of 61, FAILED.
2. **14:59:39–15:00:25** (`ga8_run2.txt`):
   - A diagnostic printed the steps.
   - After the fix, both scenarios hold: 27 caught, 0 missed, exit 0.
3. **15:01:23–15:21:48** (`ga8_run3.txt`):
   - COUNT: 61 scenarios, 376 breaks.
   - room.py: exit 0, same figures.
   - one.py on 20 scenarios: all True, 179 caught, 0 missed, `ONE-EXIT 0`.
   - unittest: `Ran 5 tests … OK`, baseline 61 of 61, 0 skipped, `UNIT-EXIT 0`.
   - fail_clamp run fresh: `68 passed, 24 failed, 6 reports … GATE A: NOT PASSED`. It is the same as `controls/fail_clamp.txt` after steady (103 lines).
4. **15:22:07–15:25:09:** `gates/run --hash` on the commit, needed because the README counts were edited after run 3's tree was sent.

**Kept runs:** none remade. No printed line changed for a finite figure; I checked the diff of every `say`/`emit` line. The only new text, "SPICE gave no finite figure", appears only for NaN. fail_clamp confirms the printing is unchanged; the other seven controls were not run.

**New hashes:**
- A `d2edeeef2b189ee3617084e8cf3f08b530f78134b2fb94de04c0fe3910fa9e6b`
- A pass_lines `779bc2a8bd01b244e5c9ede4a1f7ff57760bdb30724ad5c9f0490ee410dac1c4` (unchanged; spec/budget.py was not touched)

The ledger entries are in `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\GA6.md`. Booking B1118 is released.

## Unverified
- The whole suite of 376 breaks has not been run; only the 179 aimed at the 20 named scenarios were. That run is the lead's.
- `uncovered.py` was not run this round.
- Seven of the eight controls were not run again.
- That SPICE figures stay the same when a table is scaled, which room.py's arithmetic rests on.

## For the lead only
- **Finding 2, first part:** my tree has the sentence. It is at README line 292 at 1274269 ("On SG13G2 `gate_delay_ps` never enters check 6"), and at line 355 now. The second part of finding 2 is real and is fixed in row 6 (README line 196).
- **Finding 5:** my tree is not the source of "-22.9" in PLAN.md. PLAN.md is yours and I did not touch it.
- **Finding 6:** my tree did not take a margin of 0. check.py:993 at 1274269 reads `out["self_check_margin"] > 0`; the margin now takes 1.0–3.0. The rest of finding 6 was real and is fixed: the sweep `[0.0, 0.0]`, the tune values 1e-12 and 1e9, and rounds 0.
- **Finding 4, W1/W2:** my tree did not use `any(`. more_scenarios_d.py:480 at 1274269 reads `all(x == '"-I", "-B", ' for x in starts)`. The real part, that the scenario ran only the environment check, is fixed: it now runs all three children.
