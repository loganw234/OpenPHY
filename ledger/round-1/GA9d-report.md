Saved by the lead from the gate A writer's last message of 2026-12-10 (saved within minutes of its
arrival, at the time the ledger's entry for it gives), word for word. GA9d is the count, asked by the
lead at 21:56, of how many of the break harness's catches in gate A's tests are made only by an
exception. The report's "&lt;", "&gt;" and "&amp;" are as the message carried them.

# GA9d report: gate A, catches by an exception counted

The count is done and printed: **46 of the 449 catches are made by an exception**, and the other 403 by the scenario's own expectation. Every scenario was run with all its breaks: 449 of 449 were caught, none missed. The work is commit **c4dff8b** on gate-A5, on top of 8f60ea4 and so on the seam's tip 11cd438. I did no new merge, pushed nothing, and left `gates/parcels.json` untouched; status is clean. It was finished by 22:37, so it can ride in one merge with GA9c.

## 1. How the count is made

**What each catch now records.** When a wrapper turns an exception into false, or into a FELL line, it calls `turned(exc, by)` (`test_gate.py` 719). That notes the exception's type and the file and line it was raised at.
- `take_baseline` and `judge` clear the record before each scenario runs (`test_gate.py` 785, 829).
- A caught break counts as **by an exception** if, during its run, some exception was noted that the same scenario did not also note on the gate as it is. Otherwise it counts as **by its own expectation**.

**What is printed.**
- Each break's line keeps `caught` first and adds the kind in brackets, for example `caught      … [by an exception: IndexError at gridpoint.py:178 by judged (more_scenarios_d)]`. This applies to both `test_2` and `one.py`.
- A new line after the count line reads `catches by an exception: N of M caught (K by the scenario's own expectation); <label> (<scenario>): <exception> …` (`kinds_line`, line 730).
- The count line `breaks: N judged: …` and the pass and fail rule are unchanged, byte for byte.
- Only the harness itself reads that count line: `tally` makes it, `tearDownClass` prints it again, and two tests look at its form (`test_gate.py` 884, 932–936). Nothing in `gates/run` or anywhere else in the tree reads it; I checked with a Python search.
- In the whole suite the order at the end is: count line, then the new line, then the count line again from `tearDownClass`, then unittest's own count.

**Every `except` under `tests/`**, found by a Python search and sorted by kind:

| Kind | Where |
|---|---|
| **Wrappers that turn an exception into false or into a FELL line** (now recording) | `more_scenarios_d.py` 31 (`judged`); `more_scenarios_e.py` 51 (`judged`); `more_scenarios.py` 558 (the `falls` list); `more_scenarios.py` 554 (an AssertionError, recorded only when it was raised outside `tests/`, because an assert in a scenario is its own expectation); `more_scenarios_b.py` 613 (`worker_answers`, `except BaseException`); `more_scenarios_e.py` 350 (`settle_cases`' odd entries, `except Exception`); `test_gate.py` 129 (`run`, FELL line); `more_scenarios.py` 68 (`runr`, FELL line) |
| **A named refusal the scenario expects** (counted as expectation) | `more_scenarios.py` 495; `more_scenarios_b.py` 410 (`raises`, exact type), 672, 698, 716, 799; `more_scenarios_c.py` 274, 385; `more_scenarios_d.py` 392, 463, 477, 537, 696; `more_scenarios_e.py` 189, 345, 610; `test_gate.py` 239, 266 (SystemExit from `main`); `test_gate.py` 566 (`read_first`, a ValueError from `str.index` when an expected text is absent) |
| **Housekeeping** | `test_gate.py` 465, 587 (OSError on stray files) |
| **The harness's own verdicts** | `test_gate.py` (take_baseline: "raised"; judge: "anchor", "typing", "raised") |
| **Inside break texts** (strings, not code of the tests) | `more_scenarios.py` 360–363; `more_scenarios_b.py` 358–362, 386–388, 618–620, 682–685, 741; `more_scenarios_c.py` 214, 499; `more_scenarios_e.py` 220 |

## 2. The test of the harness
`test_harness_counts_catches_by_kind` (`test_gate.py` 936) has three made-up scenarios:
- one caught by its own returned false, counted as expectation;
- one caught because a wrapper turned a KeyError into false, counted as an exception and named `KeyError at test_gate.py:N by test wrapper`;
- one that turns the same exception on the gate as it is too, counted as expectation.

It also checks `kinds_line` (`1 of 3 caught (2 …)`) and that the count line's form is unchanged.

To show the test catches breaks of the new counting code, I wrote four such breaks into the text of `test_gate.py` and ran the test against each (scratchpad `ga9d_tmp\break_counting.py`, run on aibox, not part of the gate). The test failed on all four:
- "the turned exceptions are never looked at";
- "what the scenario also turns as it is is counted against the break";
- "a wrapper's turned exception is not noted";
- "the kinds line counts every catch as an exception".

With the code as it is, the test passes.

## 3. README
New paragraph at README 719–737, after the existing note at 715–718. It says:
- what the count is and which wrappers feed it;
- that such a catch holds only while the code under the break keeps raising;
- that one went quiet in round 9 ("the sweep is the code's", GA9c);
- that some are sound all the same: breaks whose fault is the fall-over itself, and a stand-in's own `RuntimeError("the gate went on")`;
- the measured figure of 46 of 449, which covers all 71 scenarios.

## 4. Runs and the table
All runs went through the start gate as GA9, one process at a time, under booking B1206 (released 22:37:45).

- **GA9d-1**, aibox 06:01:20 to 06:10:10 CET, load 11.79 → 10.18:
  - harness tests: "Ran 6 tests in 0.296s", OK;
  - `break_counting`: "every break of the counting code fails the test, and the code as it is passes", exit 0;
  - `one.py` on the 29 scenarios with wrappers of their own: "baseline: 29 of 29 named scenarios hold on the gate as it is"; "breaks: 229 judged: 229 caught, 0 missed, 0 anchor, 0 typing, 0 raised, 0 no baseline (0 skipped for want of the image): every break caught"; "catches by an exception: 28 of 229 caught (201 by the scenario's own expectation)"; exit 0.
- **GA9d-2**, 06:11:20 to 06:36:47 CET, load 13.27 → 10.34: `one.py` on the other 42 scenarios, whose only wrappers are `run`, `runr` and the AssertionError branch.
  - "baseline: 42 of 42"; "breaks: 220 judged: 220 caught, 0 missed, 0 anchor, 0 typing, 0 raised, 0 no baseline (0 skipped …): every break caught"; "catches by an exception: 18 of 220 caught (202 …)"; exit 0.
  - No scenario needed to be left to you as over an hour.
- **GA9d-3**, 06:37:35 CET, load 9.81: `gates/run --hash` on c4dff8b:
  - **A `a0516c9bc948aee7e475a152bb3237ed5e72a52790b9bae5dbf5be6874e6612e`**
  - A pass_lines `399cdafe12aef4089ffedfdedfe40dddf60e976f8574cf44b9ce69b8d3db9fe6`

**Scenarios with catches by an exception.** The other 54 scenarios, 289 breaks, are all caught by their own expectation.

| Scenario | Judged | By its expectation | By an exception |
|---|---|---|---|
| grid_entries_and_tuning | 18 | 16 | 2 |
| libref_thresholds_and_grid_cell | 6 | 3 | 3 |
| grid_rules_from_authority | 18 | 16 | 2 |
| pin_place | 11 | 10 | 1 |
| grid_rules_at_their_edges | 12 | 11 | 1 |
| settle_cases | 9 | 5 | 4 |
| causes_are_named | 4 | 1 | 3 |
| spice_errors_and_resolution | 5 | 2 | 3 |
| worksheet_arithmetic | 9 | 8 | 1 |
| own_reader_is_loud | 15 | 14 | 1 |
| tool_answers_are_distrusted | 8 | 5 | 3 |
| start_and_stop_are_escaped | 7 | 6 | 1 |
| outside_cases_are_guarded | 9 | 8 | 1 |
| pass_lines_are_read_whole | 20 | 18 | 2 |
| committed_profile_compared | 4 | 2 | 2 |
| controls_judge_their_own_copies | 8 | 5 | 3 |
| pin_capacitance_tells_pins | 9 | 8 | 1 |
| profile_contract | 29 | 22 | 7 |
| reports_never_judge | 5 | 3 | 2 |
| tool_cannot_speak | 3 | 1 | 2 |
| worksheet_against_the_files | 13 | 12 | 1 |
| **all 71 scenarios** | **449** | **403** | **46** |

**The 46, with the exception and where it was raised.** I sorted them by reading; the harness does not sort them.

**(a) Incidental crashes.** The catch rests on code that happens to raise, the way GA9c's did. These are the next round's work:
- grid_entries_and_tuning: "a deck figure that is not a number is taken" (IndexError at gridpoint.py:178); "an entry the driver cannot reach is said to be reached" (IndexError at gridpoint.py:179).
- libref_thresholds_and_grid_cell: "a threshold inside a cell is read as the library's" and "a quoted threshold is not read" (LookupError at libref.py:137); "the last entry of an axis falls off the table" (IndexError at libref.py:197).
- pin_place: "a capacitance line beyond the file is taken" (IndexError at check.py:424).
- settle_cases: "a deck with a NaN slew and a finite delay is taken" (IndexError at gridpoint.py:178).
- spice_errors_and_resolution: "the neighbour reading is made for a kit with a chain missing" (TypeError at check.py:1183); "… with no line" (TypeError at check.py:1184).
- worksheet_arithmetic: "re_add has no on-grid case" (ZeroDivisionError at check.py:458).
- own_reader_is_loud: "a file is not read as gzip by its name" (UnicodeDecodeError at libref.py:30).
- tool_answers_are_distrusted: "a refusal is returned as a value" (KeyError at check.py:267).
- outside_cases_are_guarded: "a case on no axis is not looked for" (KeyError at check.py:667).
- controls_judge_their_own_copies: "3b cannot say that a reader in file order finds the point outside the table" (TypeError at check.py:785).

**(b) The break's fault is the fall-over itself.** The exception is the very thing the break introduces, so these are sound:
- settle_cases: "no figure at no load ends on a list index" (IndexError at gridpoint.py:179); "a table entry of 0, inf or NaN is not named" (ZeroDivisionError at gridpoint.py:204 and :162, plus AttributeError at more_scenarios_e.py:238 and :243 from the stand-in); "a delay of 0 is taken" (ZeroDivisionError at gridpoint.py:204).
- grid_rules_at_their_edges: "an integer too large for a float stops the gate" (OverflowError at check.py:118).
- causes_are_named:
  - "… stops the gate on KeyError" (KeyError at check.py:1250);
  - "… on OverflowError" (OverflowError at check.py:152);
  - "1a falls over on a missing slow file" (FileNotFoundError at gzip.py:192).
- spice_errors_and_resolution: "the neighbour reading falls over on a missing chain" (KeyError at check.py:1172).
- tool_answers_are_distrusted: "a call that times out falls over the gate" (TimeoutExpired, more_scenarios_b.py:665); "a result that cannot be read falls over the gate" (FileNotFoundError at check.py:232).
- pass_lines_are_read_whole: "the kit lines need not be a table" (TypeError at check.py:168); "the lines need not be a table" (AttributeError at check.py:159).
- committed_profile_compared: "4c does not look for a missing committed profile" (FileNotFoundError at check.py:925); "… a profile the tool did not write" (TypeError at check.py:925).
- controls_judge_their_own_copies: "3a / 3b lets a tool that stops fall over the gate" (RuntimeError at check.py:266, twice).
- pin_capacitance_tells_pins and tool_cannot_speak: "1d lets a tool that stops … fall over the gate", three breaks (RuntimeError at check.py:266).
- profile_contract, all seven "4b does not look for / does not name a missing …" breaks:
  - TypeError at check.py:870, 894, 900, 907;
  - AttributeError at check.py:889, 860;
  - KeyError at check.py:894.
- reports_never_judge: "7 falls over on a profile with no metal" (AttributeError at check.py:1212).
- worksheet_against_the_files: "1a does not look for a missing file" (FileNotFoundError at check.py:339).

**(c) The scenario's own signal.**
- grid_rules_from_authority: "a file without grid_points is taken" and "main goes on without the rules" (RuntimeError at more_scenarios_d.py:731, "the gate went on").
- start_and_stop_are_escaped: "an error that is no SystemExit falls over the gate" (RuntimeError at more_scenarios_b.py:726).
- reports_never_judge: "7 falls over on a profile with no delay" (RuntimeError at more_scenarios.py:309).

I mended none of these. None is as plain and certain as GA9c's case.

## Not verified
- **The kind is a conservative over-count.** A break is counted "by an exception" whenever a new exception was turned during its run, even if the scenario's own assertion would have failed anyway. The harness cannot tell the two apart, and I did not try each case.
- **The (a)/(b)/(c) sorting is by reading only**, not by a run.
- **An AssertionError is classed by the file it was raised in.** An assert in a helper outside `tests/` would be counted as an exception.
- **The whole suite in one process (`test_2`) has not been run with this code.** My runs were two `one.py` processes. The new line after the count line, and its place before `tearDownClass`'s repeat, are seen only in `one.py` and in the harness test.
- **`gates/parcels.json` on this branch still holds A `2627313f…`** (GA9b's). Registering `a0516c9b…` is yours.
