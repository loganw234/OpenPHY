Saved by the lead from WA's final message of 2026-12-10 (received about 02:59), word for word, by a script from
the session's transcript; WA could not write the file itself. The copy WA read held three planted errors
(key-WA.md); WA was not told how many or where. WA's findings 1, 2 and 7 are the three plants. The rest are of
the gate as it is.

# WA: verification of gate A

**Verdict: do not use gate A as it stands.** Two lines of `check.py` do not do what the README and the gate's own tests say: checks 6 and 5 are weaker than documented. With those two lines repaired, all of the gate's tests pass. Separately, three wrong tools I wrote passed every check except 6 (not run; it would not have told them apart), and I list several document errors.

I could not write `report.md`: a hook stopped it ("Subagents should return findings as text"). This message is the report. The scripts and every run's output are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WA\work\`.

## Findings (most serious first)

**1. Check 6 holds the SPICE line on one side only. Wrong work passes; the document is false. Measured.**
- `check.py` line 734 is `ok = off <= line`. A chain any amount faster than the profile's delay passes, so a profile delay that is too high is never caught.
- The README says otherwise: row 6 says "within"; the room paragraphs (lines 173–176 and 198–201) give limits "if too high" (SG13G2 35.5, sky130 1.6).
- It also empties the reason given for SG13G2's line of 20. The case it is meant to catch, the fast corner holding the typical corner's delay, is −22.3 percent. With this code that passes at 20, and at any line.
- The gate's tests notice it. The 8-minute test run on aibox gives `FAILED (failures=5)`, with these failures:
  - scenarios `spice_both_sides` and `neighbour_corner`;
  - break "6 compares one side only": `AssertionError: the break's anchor occurs 0 times in check.py: 'ok = abs(off) <= line'`.
- The kept controls do not notice it. My fresh `pass_tool` run still ends `GATE A: PASSED` and matches `controls/pass_tool.txt` line for line apart from the run time.

**2. Check 5 at the slow corner passes on either reference, not both. The document is false. Measured.**
- `check.py` line 698 is `ok = ok or abs(d2) <= line`; README row 5 says "against both the hand worksheet and the gate's reader".
- The same test run fails scenario `hand_comparison_and_errors_in_5`, and its break anchor `ok = ok and abs(d2) <= line` occurs 0 times.
- The practical effect is small while check 1c holds the reader to the hand worksheet within 0.1 percent.
- When I repaired lines 698 and 734 in a copy (`work\t3`), the gate's full test suite gave `Ran 4 tests … OK`. These two lines are the only faults the tests find.

**3. The gate does not enforce that its own reader is independent of the tool. Wrong work passes; the limit is not stated. Measured.**
- Stub `wa_libref`: its `liberty.py` imports `tools/profile/gate/libref.py` and wraps it. Result: `70 passed, 0 failed` on every check except 6.
- A tool built this way makes check 5 compare the reader with itself at the typical and fast corners, and makes check 3 rest on the gate's own edits. Any mistake in `libref.py` would be shared and unseen.
- The README says the reader "shares no code with the parcel's", but nothing checks it. The README's list of what the gate cannot stop names only a tool that recognises the hand points.

**4. Check 2 accepts a refusal message that does not say which axis was passed, and cannot see extrapolation just beyond an axis. Wrong work passes. Measured.**
- Stub `wa_vague`:
  - it extrapolates up to 40 percent beyond either end of an axis;
  - its message names both axes, both values and all four ends, without saying which was passed.
- Result: `70 passed, 0 failed`; all 12 check-2 lines pass.
- The README admits only that a lookup exactly at the end of an axis is not tested. The test cases sit at 1.5 to 2 times the last entry or half the first, so anything closer than that is unseen.
- My own breaks of check 2's message test also went unnoticed by the gate's tests:
  - numbers accepted within 10 times instead of 1e-4;
  - the axis name not required;
  - the cell name not required.

  The controls would not notice either: `fail_clamp` answers instead of refusing, so it never reaches the message test.

**5. `pin_capacitance_ff` is never asked for a pin that would tell a wrong pin from the right one. Wrong work passes. Measured.**
- Stub `wa_anypin` ignores the pin argument and takes the first `capacitance` line in the cell: `70 passed, 0 failed`. The gate only ever asks for the inverter's single input.

**6. The gf180mcu SPICE line is removed by `authority.json`, not by `spec/targets.json`. The document is false. Believed (read).**
- README line 20 says the pass lines are "in `spec/targets.json` … and nowhere else". Yet `authority.json`'s `spice_report_only` sets gf180mcuD's line to none, and `check.py` line 819 obeys it.
- The plan's row says that outside 15 percent "the gate fails and the lead decides, in the ledger".
- Neither `targets.json`'s `rests_on` nor `spec/budget.py` records the gf180 decision. README line 159 says it is "the lead's to record".

**7. README line 283 is false. Measured.**
- It says "gf180mcuD and sky130A are reported only". sky130A is held to 15: the kept run and my fresh run both show `sky130A 15` and `PASS 6 … line 15`.

**8. README line 88 describes the wrong chain. Believed (read).**
- It says check 6's chain has "three copies that drive nothing". That is the old plain chain; `spicechain.py` with `twolevel`, and README row 6, have each copy driving three more.

**9. README line 213 overstates the worker. The document is false. Measured.**
- It says "A call that prints, exits early, or leaves no readable file is a FAIL". A call that prints is not a FAIL: `fail_speaks` prints on every call and passes all 24 lines of check 1d, in both the kept and the fresh runs.

**10. `stubs/fail_speaks/liberty.py` says more than its code does. Believed (read).**
- Its docstring says it "tries to end the process with status 0 on its second call". No code does that.

**11. The controls do not guard the checks against being weakened. A limit not stated. Measured.**
- The passing control still passes with findings 1 and 2 in place.
- My break "1d asks the pin capacitance of the typical file" got past the gate's tests, whose stand-in tool ignores the path. A real run of `pass_tool` would catch it.
- My other breaks were caught:
  - 4b core_v and input-capacitance corner;
  - 1a header voltage;
  - libref's FO4 taking each delay at the other edge's slew;
  - 3a untouched tables not read; 3b discrimination not checked;
  - the neighbour-corner reading cut to two pairs;
  - 1b tolerance widened to 2 percent;
  - 4c compared with itself; 5 judging only the slow corner;
  - the worker counting any `…Error` as a refusal;
  - 1c not comparing the reader's FO4 with the hand's.

**12. An argument against the SG13G2 line of 20, with figures, for the owner.**
- PLAN.md section 9 asks "Does the profile describe a kit well enough to choose from?" and answers "No, if A's SPICE check fails for a reason the lead cannot name."
- At the plan's 15, SG13G2 fails at all three corners (+15.5, +16.5, +16.9 percent), and the README says the cause "is not found". That is the plan's own signal.
- Moving the line to 20 turns that signal into a pass. The neighbour-corner self-check, 20 against 22.3, guards only one kind of mistake, and with finding 1 in place it guards nothing.
- gf180mcu's report-only status removes the same signal for that kit.
- The arithmetic of the decision is right: 16.9 < 20 < 22.3, and the room of 3.1 points and 35.5 points is as stated. My objection is that the plan made a failure here a question for the owner, not a reason to move the line.

## What the gate withstood

- **Independent recomputation.**
  - I wrote my own reader and ran it on aibox; it shares no code with `libref.py` or the stubs.
  - It agrees with all 21 hand lookups to 1e-10 percent, and with the hand FO4 delays at the slow corners.
  - At all nine corners its FO4 delays match the gate's reader: 96.682, 61.388, 40.810; 137.51, 80.293, 54.348; 436.54, 248.04, 162.35 ps.
  - Each inverter arc has one timing group with no `when`. No pinned slow file has a delay template with its axes the other way round, so check 3b is the only test of that.
- **A tool with the delay definition wrong.** `wa_swapslew` takes cell_rise at s_r and cell_fall at s_f. It failed check 5 at 8 of 9 corners, by −0.11 to +4.1 percent. It passed only sky130 slow (−0.08 percent, inside the 0.1 line). A mistake of that size shared with the reader would be invisible to check 6.
- **The failing stubs.** Each fails only for the reason its name gives:
  - `fail_axes_file_order` fails only 3b;
  - `fail_clamp` fails only 2 (12 lines);
  - `fail_speaks` fails only 4b, and none of its forged lines appear in the gate's output.
- **Fresh control runs.** All four (the three failing stubs and the passing stub) match their kept runs except for the time.
- **Figures in the README.** The worksheet re-addition, the 96 quoted lines per kit, and the figures in the loads, pex and diagnose tables all match the kept experiment outputs.

## Not checked, or not run

- **Check 6 on my stubs.** Their profiles are byte-identical to `pass_tool`'s, so check 6 would print the same figures.
- **Run on the desktop, not aibox.** Only the anchor count (`work\anchors.py`), a few seconds, and the stub-making script (`work\wa\make_stubs.py`).
- **Not run at all:** `uncovered.py`, `loads.py`, `pex.py`, `diagnose.py`, and `gates/run`.
- **Not tried:** a tool that leaves a background process to rewrite and then restore frozen files. The README admits this ("leaves no file behind").

## What must change before use

1. Restore `ok = abs(off) <= line` at `check.py` line 734 and `ok = ok and abs(d2) <= line` at line 698, then re-run the tests.
2. Correct README lines 88, 213 and 283.
3. Move gf180mcu's report-only status into `spec/targets.json`, with its reason recorded, or state plainly that `authority.json` also decides a line.
4. Either check that the tool does not import or read `tools/profile/gate/`, or state the limit in "What it cannot stop".
5. In check 2, require the message to name the axis that was passed (only that axis's variable and end), and add a case just beyond an axis end, for example 1.01 times.
6. Ask `pin_capacitance_ff` for the NAND's second input as well.

Bookings: aibox was booked as B0983 and released at 02:58.
