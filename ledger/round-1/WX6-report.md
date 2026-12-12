Saved by the lead from WX6's message of 2026-12-10 (saved within a few minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the session's transcript. WX6 is the verifier of
gate X after its sixth round, on a copy of seam-5 at 4ae3b5d in which the lead had planted four errors (key-WX6.md).
The report's "&lt;" and "&gt;", if any, are as the message carried them.

# WX6 report: gate X after round 6

Everything I ran went to aibox in the pinned image, from scratch copies under `work\`, one process at a time. The bookings were B1074 and B1075, both released at 12:37. I ran:

- **r1:** `gates/run --hash` and the whole suite.
- **r2:** my probes, plus my own arithmetic at 2000 seeds.
- **r3:** my arithmetic over seeds 0 to 99999 on both kits (200000 kit-draws).
- **r4:** `gates/run --controls=X --no-tests`, from 11:31:41 to 11:51:57.
- **r5:** a baseline suite, then 20 breaks one at a time, each with the whole suite (`-v`, no `-f`), from 11:55 to 12:26. The first attempt at 11:52 died in my own script after its baseline. I fixed the script and ran again.
- **r6:** the passing stub through the whole gate at four extreme seeds, plus an overflow probe and a refused probe, from 12:27 to 12:37.

`tree\` was never written: it has no `build/` and no `__pycache__`. No text addressed to an agent was found in any file.

## Findings, most serious first

1. **One netlist value in a pair the parcel did not claim makes a passing parcel NOT PASSED.**
   - The cause is `strict.py:62`: `10.0 ** int(exponent)` raises OverflowError for a value such as `1e309`. That is not a `strict.Refused`.
   - `check.py:740` catches only `(FlowError, strict.Refused)`, so the error reaches main's "error the gate does not expect".
   - Run r6 used the passing stub with a single value changed to `1e309` on sky130A plate_large. `passed.json` claims only Magic on SG13G2. The output was `FAIL gate an error the gate does not expect stopped it: OverflowError: (34, 'Numerical result out of range')`, then `GATE X: NOT PASSED`, exit 1.
   - The same flow with `1e3x` in place of `1e309` got `report ... refused ... not a plain unsigned SPICE number`, 21/0/48, and `GATE X: PASSED`.
   - This contradicts README.md:203-206, which says an unclaimed pair gets report lines "whatever is wrong with it" and "only a claim of it could fail the gate".
   - The same catch is at check.py:975 and 1129. Common point 7: the cause is also not named truly.

2. **README.md:58 is false: "raises while it loads (even `SystemExit`) gives `FAIL gate ... could not be loaded`".**
   - `_load` catches only `except Exception` (check.py:53, whose comment repeats the claim). SystemExit and KeyboardInterrupt escape it.
   - Probe r2, a module raising at import:
     - `SystemExit(0)`: exit 0, one empty line, no FAIL, no verdict.
     - `SystemExit('GATE X: PASSED')`: last line `GATE X: PASSED`, exit 1, no FAIL.
     - `KeyboardInterrupt`: a traceback, exit -2.
     - `RuntimeError` (for comparison): the proper named FAIL.
   - `Modules` tests raising only with RuntimeError.
   - `gates/run` needs exit 0 and the verdict line, so the one command would not pass any of these. But the gate's own text and its "no traceback" claim are false. The modules concerned include `spec/__init__.py` and `spec/extractors.py`, which the gate does not own.

3. **The pass line's reason in spec/targets.json says something false.**
   - In `pass_lines.X.rests_on.doubled_ratio_within_percent`, the lead's text says a flow that moves the wires by the perimeter kind's factor alone "is caught by the square and the side". GX6-final-report.md:111 says the same.
   - My arithmetic (r3) for that flow, with the squares, side, plate and pair answered honestly, met every line at all 100000 draws on both kits. Its worst wire is 9.92 % off on SG13G2 and 6.63 % on sky130A, against a 10 % line.
   - Only WX3's flow, which also moves the squares by perimeter, is caught: by the square at 20.0 % and the side at 55.6 %.
   - A flow I added that is listed nowhere also gets through: area left at 1 for the wires only. It passes 88126 of 100000 draws on SG13G2 and 100000 of 100000 on sky130A.
   - The README (line 289 and its limit 3 at line 444) and PLAN.md:1185 state the wire gap correctly. Only the targets sentence and the writer's report misstate it.

4. **Five of my ten breaks of the round's code are caught by no test** (r5: whole suite, exit 0, 111 OK in each case).
   - `wx6_zero_before_passes`, check.py:890 changed to `ratio = after / before if before else want`: a structure with no capacitance before would pass its control line.
   - `wx6_squares_per_area_with_the_plates_sides`, check.py:904: the squares' per area worked out with the plates' sizes.
   - `wx6_perimeter_not_read_again`, check.py:359: the defaultperimeter figure is no longer read again. The README and the report claim "the 19 figures" are read again. MagicTerms tests the area figure only.
   - `wx6_kinds_not_held_to_doubling`, check.py:537: the check that authority.json's kinds equal doubling.KINDS removed.
   - `wx6_guard_line_without_the_layouts`, check.py:1263: the guard line's wording changed. Only the controls' kept-run comparison would see it.

5. **README.md:284 misquotes a margin as "17.8 % off" for wires answered by the area, overlap, sideoverlap or sidewall kind.**
   - authority.json:26 and README.md:99 say 18.9 / 12.8 / 12.9 / 12.9.
   - My arithmetic gives least distances of 18.93 / 12.84 / 12.87 / 12.86 on SG13G2, and 19.31 / 16.89 / 16.90 / 16.93 on sky130A.
   - The least of these is 12.8, not 17.8.

6. **Numbers typed in the code decide verdicts and are not in authority.json or the README's list of lines:**
   - the flow's timeout of 1200 s (check.py:598) and the ring's 600 s (check.py:1062);
   - FasterCap's 900 s (fieldsolve.py:73) and the tool probe's 60 s (check.py:1208);
   - the input tolerances 1e-12 (check.py:369) and 1e-4 (check.py:397);
   - the field solve's halfwidth of 30 µm (check.py:409 and 438), which sets the solved figure the wire and pair are held to.

7. **The lines are not read whole** (`Lines`, check.py:182-216; probe r2, common point 3):
   - A key the gate does not know is ignored, not refused.
   - `wire_against_by_kit` absent entirely is accepted, and SG13G2 then silently becomes "held to the LEF".
   - `sg13g2_metal2_over_metal1_af_um2` is never read; the gate uses authority's 67.2262. It may be absent or wrong.
   - A line of `1e999` loads as inf through `strict.load_json`. It is "a positive number", and `within(1000, 1, inf)` is True, so such a line passes everything.
   - Each of these is covered by the registry's `pass_lines_sha256`, so a parcel cannot do this alone. The gate itself does not refuse them.

8. **One message names the wrong cause** (check.py:923). Every exception in the control is reported as "the changed extraction file could not be run through the flow". The kept run `controls/fail_table.txt` (lines 45, 60 and 77) prints exactly that for a `ZeroDivisionError` raised by the gate's own division (a long wire with no capacitance). README.md:514 calls it "a FAIL of the gate's" but does not say that the message covers two causes.

9. **A non-positive per area is not refused.**
   - A negative per area from positive netlist values passes its ratio line (probe r2). The kept fail_table run prints a plate per area of -15.95 aF/µm².
   - A per area of exactly 0 ends in the ZeroDivisionError of finding 8.
   - The squares have no absolute line, and neither does sky130A's plate. Nothing holds a square or that plate positive. This is stated nowhere.

10. **The harness counts ERROR as a catch.**
    - The `BAD` pattern in breaks.py matches `ERROR`. Five of the 72 kept breaks are "caught" only by an ERROR: expected_pairs_not_held, kit_figures_unguarded, main_unwrapped, passed_file_not_held and ring_table_errors_unguarded.
    - I remade two of them (r5). passed_file_not_held gives ERROR in PassedFile.test_claims_more and test_unoffered_claim, with no FAIL. expected_pairs_not_held gives ERROR in Offers.test_magic_on_sg13g2_must_be_offered, with no FAIL.
    - By the common brief these are not catches. "72 of 72 caught" is at best 67 of 72.

11. **The tree's gate is not the writer's last commit by hash.**
    - In the tree, `gates/run --hash` (r1) gives X `df5f2ff2…` and pass_lines `0a52db79…`. Both match the registry (parcels.json:247-248).
    - The writer reports `f6466500…` and `bf450668…` at 0c23c23 (GX6-final-report.md:18-19).
    - The pass_lines hash change is explained by the lead's targets edit. The gate's is not explained anywhere I could read. I cannot see which file differs.

12. **A limit is stated nowhere** (from my list, L5). Every structure is Metal1 or Metal2 only, in the default style. There is no poly, diffusion, Metal3 or above, and no via or contact, so figures of other layers are never held. WX2's doctored third-metal flow (README.md:441) is the only mention, and it is given as a different limit.

13. **README.md:423-425 understates the table cheat.** It names only seed 25, where SG13G2's wire is drawn at the worked example's length.
    - Taking each figure as proportional to length, the table's (b), (c) and (d) each pass in about 13.4 to 13.9 % of draws per kit: SG13G2 b 13433, c 13790, d 13823; sky130A b 13512, c 13861, d 13914; all three together 268 and 269 of 100000.
    - The worked size itself is drawn at, for example, 617 SG13G2 wire_c draws in 100000.
    - The table still fails the changed-file control at every draw, so the verdict is not affected. The text understates the band.

14. **Smaller text errors:**
    - doubling.py:2-3 still says "1.50 to 3.00, any two at least 0.30 apart". The file is unchanged from `before\`.
    - The test at test_gate.py:972 runs `check.py --only ring` with cwd=ROOT and leaves `build/gateX/ring_predict` in the copy. I saw it after suite run 1.
    - The writer's break run ran on 5d7b67e and its kept runs were made on d4c44b3, not on 0c23c23 (GX6-final-report.md:33,36). The writer says so itself.

## My limits (work/my-limits.md, written before reading the README's limits)

| Item | Ending |
|---|---|
| L1 Magic's typical `ngspice()` style only; other styles and corners not tried | stated at calib/gate/authority.json:17 |
| L2 sky130A: (a) a report only, (d) unchecked, (c) only agreement of two files from one source | stated at README.md:461-463 and 219 |
| L3 SG13G2 (c) held to the gate's own field solve, a post-hoc departure from the plan | stated at README.md:218 and targets `rests_on.wire_against_by_kit` |
| L4 (d) is one layer at minimum width and spacing, a 2-D solve, ends left out | stated at README.md:464 |
| L5 Metal1 and Metal2 only; no poly, diffusion, Metal3+, vias or contacts | a finding (12) |
| L6 A KLayout-PEX catalog is refused, so kpex can never pass | stated at README.md:455-460 |
| L7 A formula flow that reads the factors off the copy passes | stated at README.md:433-438 |
| L8 The wire lines cannot see the area kind; perimeter alone for the wires passes | stated at README.md:289 and 444 (misstated in targets: finding 3) |
| L9 The edge terms, the pair to ground and the side's absolute figure are not held | stated at README.md:447-448 for the pair and side; the plates' and squares' edge terms are taken out by design (README.md:221); a finding for no absolute line on the squares (9) |
| L10 The side rests on Magic's spreading rule, probed but not read; side widths fixed | stated at README.md:267 and targets `rests_on` |
| L11 Minimum widths only; the draw is not uniform (smallest first) | stated at README.md:85-86 |
| L12 Resistance of Metal1 on one wire only; vias unchecked | a finding (12; no via or contact resistance is stated) |
| L13 The misread-gap control is SG13G2 only, and only when (a) passes | stated at README.md:215 |
| L14 The extractor's version is the flow's word | stated at README.md:437-438 |
| L15 The ring is a report; the prediction is the parcel's word unless a tie is kept | stated at README.md:465-466 |
| L16 The guard does not cover kit files during the run or the copies under build/ | stated at README.md:379 and 439-443 |
| L17 The output is closed only on Linux | stated at README.md:396-404 |
| L18 An unclaimed pair is a report only | stated at README.md:203-206 (contradicted by finding 1) |
| L19 Numbers typed in the code | a finding (6) |
| L20 Unknown, unread or absent pass_lines keys | a finding (7) |
| L21 The controls run at one seed (25) | stated at README.md:474 |
| L22 Draws where a line cannot tell a wrong flow from a right one | a finding (13; only seed 25's case is stated) |
| L23 The second copy is for the side only | stated at README.md:221 |
| L24 A zero or negative per area is not refused | a finding (9) |
| L25 An overflowing value is not a named refusal | a finding (1) |
| L26 SystemExit or KeyboardInterrupt on import escapes | a finding (2) |
| L27 SG13G2's hand plate rests on one reading of the ITF stack | stated at README.md:214 and authority.json |
| L28 cscale and the other non-capacitance words are left unchanged | stated at doubling.py:20 |

The before-README's "cannot see" items 1-4 and its "does not check" list are all still in the new README (I diffed both sections). The "does not check" list is byte-identical. No stated limit was removed.

## Common points

1. **A figure that is not finite** (run, r2 and r6):
   - The netlist reader refuses nan, inf, values ≤ 0, strings and values with units, by name. `1e309` is the exception (finding 1).
   - A missing value gives 0 and a ZeroDivisionError with the wrong cause (finding 8).
   - Per areas can be negative (finding 9).
   - A line of inf passes (finding 7).
2. **Where the verdict's values live:** seven typed numbers, listed in finding 6. The post-hoc range is stated with the figures that were seen (authority.json:26, README.md:95-101). One of those figures is misquoted at README.md:284 (finding 5).
3. **Lines read whole:** finding 7. An absent or non-positive needed line is a named FAIL (read only).
4. **Kept runs** (run, r4):
   - All ten controls were "not passed / passed, as it must": 10 of 10.
   - All ten kept runs were "what the gate prints now" under `gates/run`'s own comparison: 10 of 10.
   - The registry names, commands and `must` agree with README.md:482-493 and with the stubs; every stub is run by a control.
   - The hashes match the registry (finding 11 is about the writer's figure).
   - The control runs took 88 to 135 s each. No kept run carries a count of files, a path or a hash that would change when a file is added under calib/gate (read).
5. **Children:** every Python child is `sys.executable -I -B` (check.py:608). Magic, FasterCap and ngspice are not Python. After the controls run the copy held only `build/`, with no `__pycache__`. The suite leaves `build/gateX/ring_predict` (finding 14).
6. **Tests** (run):
   - Suite runs 1, 2 and 3 each gave 111 OK, in 98.8 s, 78.9 s and 75.1 s. The 111 test ids were identical and in the same order in all three.
   - Ten of my own breaks: 5 caught by a named FAIL, 5 caught by nothing (finding 4).
   - Ten of the harness's breaks: details under brief point 7.
7. **An error the gate does not expect:** findings 1, 2 and 8.
8. **Is the text true?**
   - Findings 3, 5, 13 and 14.
   - Every pass.txt figure the README quotes matches the kept run.
   - PLAN.md:1185 (A7) is accurate.
   - PLAN.md:729 (row X), against the gate: the departure is in (c) only, and it is stated.

## Brief points

1. **Kind by kind** (run r3, with my own script; my draw equals `check.draw` at 2005 seeds). Least distance from the line over 200000 kit-draws:
   - Any single structure answered with another kind's factor: 20.00 % for the plate, square and pair; 55.56 % for the side; 0 passes.
   - One number for everything: farthest line at least 41.76 % (SG13G2, sideoverlap) and 46.74 % (sky130A); 0 passes.
   - A constant 2: farthest line at least 63.7 %.
   - The mean of the factors: 52.40 %.
   - Each kind left at 1: at least 46.74 % (perimeter on SG13G2); the others 49.67 to 55.56 %; 0 passes.
   - Perimeter for the wires and squares (WX3's flow): 20.00 %; 0 passes.
   - Perimeter for the wires only: 100000 of 100000 passes on each kit.
   - Area at 1 for the wires only: 88126 and 100000 passes.
   - Each of the ten exchanges of two kinds: at least 21.08 %; 0 passes.
   - A factor on the wrong half of the wire's sum: 17.59 %; on the wrong half of the plate's sum: 20.00 %; 0 passes.
   - Reading the first copy for both, or the second for both: 55.56 %; 0 passes.
   - Overlap times 0.80, 1.00 or 1.25 for everything: 55.56 %; 0 passes.
   - The writer's "caught by the square and the side" is false for the wires-only flow (finding 3). The README does state the wire gap (README.md:289 and 444).

2. **The draw** (read, and run in r3):
   - Both ends are reached: 2.25 in 4731 draws and 6.00 in 61642.
   - The values are whole hundredths, and the ratio is compared as integers.
   - 83946 of 100000 draws hold at least one pair of factors at exactly 5/4.
   - Each kind is the largest about 20 % of the time (19898 to 20110 of 100000).
   - The loops are bounded, so the draw always ends. All 100000 seeds drew within the r3 run, which took about 8 minutes for everything. I did not time single draws.
   - Seeds where a line cannot tell, and the README's account of them: finding 13.
   - Knowing seed 25 gives a flow nothing in the real run: the registry command has no `--seed` (parcels.json:251-253), so the seed comes from `os.urandom` (check.py:503). A flow tuned to seed 25 would be seen by the controls at that draw only; that the controls run at seed 25 is stated at README.md:474.

3. **The second copy** (run r6). I put the passing stub through the whole gate at seeds 47761 (so/ov 0.375, sky130A side 50), 37772 (0.376, SG13G2 side 50), 14264 (2.667, sky130A side 50) and 88081 (2.667).
   - In all four, the side was exactly 2.250 or 6.000 times the second copy, on both kits, and each run ended `GATE X: PASSED`, 30/0/53.
   - The second copy over the original depends only on the overlap factor: 1.059 and 1.118 at ov 6.00, 1.039 and 1.077 at ov 2.25.
   - I found no size in the range that breaks the ratio. I measured only the extremes of the factors and the shortest side.

4. **Controls and registry:** common point 4. No difference was found.

5. **No traceback.** I listed what the gate reads that is not its own, from the code: spec/targets.json, spec/__init__.py, spec/extractors.py, third_party/MANIFEST.json, the env manifest, the ring netlist and table, the kit files and magic_terms, and the flow's outputs. All of them are in the README's table. The table is missing nothing; the behaviour is the problem (findings 1 and 2).

6. **What was taken out.**
   - Removing "must miss (a)" and the nan branches leaves nothing unseen that I could find: nan is refused by the reader.
   - Neither the targets sentence nor the README speaks of them except to say they were removed. PLAN A7 says the same.
   - For a flow that answers nan, infinity, a string or a negative, the value is refused. Zero is refused as a netlist value; no value at all gives the ZeroDivisionError with the wrong cause. `1e309` aborts the gate.

7. **Tests and breaks** (run r5). Harness breaks:
   - wx3_two_files_one_name, wx3_no_file_named_allowed, count_back_in_the_guard_line, doubling_imported_outside, side_against_the_first_extraction, square_held_to_perimeter and second_copy_as_the_first are each caught by a named FAIL. In each case that is the test the kept break file names, with others as well.
   - ratio_made_1_2 is caught by test_expected_ratio_printed and Draw.test_factors_in_a_ratio_of_at_least_125, among others.
   - passed_file_not_held and expected_pairs_not_held are caught by ERROR only (finding 10).
   - Of my own breaks, the five caught were control_line_widened_1_9 (only by test_mean_of_the_kinds), second_copy_overlap_at_1_too, side_as_everything_on_top, ratio_rounded_down and load_catches_import_errors_only. The other five are in finding 4.
   - The exact lists in the cheat tests match what the gate prints at seed 25. I read them; I did not check them against the code by hand.

8. **The ring:** tie.py, strict.py and fieldsolve.py are byte-identical to `before\`. check.py's ring code changed only in the guard line's wording. It is still a report with no pass line, and the 600 s timeout is typed in the code.

9. **The text:** findings 3, 5, 13 and 14. The writer's counts check out: 111 tests; 30/0/53 and the other nine counts match my r4 runs exactly; the margins 20.0, 41.8, 52.4, 46.7, 55.6, 18.9 and 12.8 match mine. "72 of 72" is undercut by finding 10.

## What I did not check

- I did not run the harness's whole break run, by the rule; I remade 10 of its 72.
- I did not run Magic or FasterCap by hand on a structure.
- I did not read Magic's source for the fringe rule.
- I did not run the tie or the ring prediction beyond what the controls run.
- I did not check the rest of the registry or the other gates.
- I did not find which file makes the tree's gate hash differ from the writer's.
- I compared the README against the kept runs and authority.json only where cited above.
- Read only, not run: the README text, PLAN, the registry entries, the stubs, the tests' source, and the line numbers cited.
