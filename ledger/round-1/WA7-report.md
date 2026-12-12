Saved by the lead from WA7's last message of 2026-12-10 (saved within minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the agent's own transcript. WA7 is the verifier of
gate A after its seventh round (brief-WA7.md), on a copy of seam-5 at de97936 in which the lead had planted four
errors (key-WA7.md, hashed in the ledger before the copy was planted; not shown to the verifier). The report's
"&gt;" is as the message carried it.

# WA7 report: gate A after round 7

**What I ran.** I made three runs on aibox in the pinned image, each from my scratch copy `work\run`, one at a time and each through the start gate:
- **Run A:** 13:13–13:38 desktop time, load 9.6 falling to 6.3 on 12 processors.
- **Run B:** 13:47–13:59, load 2.6 to 6.1.
- **Run C:** 14:10–14:24, load 8.5 to 11.3.

The booking was B1102, released at 14:24. `tree\` was not changed. The scratch copy differs from `tree\` only in `build/` and `wa7/`, and there is no `__pycache__` in it. Scripts are `work\run\wa7\runA.py`, `runB.py` and `runC.py`. Outputs are in `work\run\build\wa7\`.

## Findings, most serious first

1. **A tool that answers NaN for any file outside the kits' root passes both of the plan's controls, 3a and 3b.**
   - Where: `check.py:690` and `:697` (3a) and `:730` (3b) test `if abs(d) > line: bad.append(...)`. NaN compares false, so nothing is added and the check prints PASS.
   - Run C, `nan_tool.txt`: the passing stub with a wrapper that returns `nan` for any path not under `PDK_ROOT`. All six 3a and 3b lines are PASS, with "H1 nan ps (twice the hand's 192.893: +nan%)". Overall: "92 passed, 0 failed", with checks env to 5 and 7 all passed. Check 1d passes because the hand points are in the pinned files.
   - So a tool that never reads the control's copy meets the plan's control "doubling the named table must double that figure". No scenario holds this: the tool-distrust scenarios test NaN only against 1d, 5 and 6.

2. **A limit the writer says it added is not in the tree, and row 6 still overstates.**
   - GA7's part-way report (`GA7-report.md:25`) says it added a sentence at README line 292. The sentence: on SG13G2 `gate_delay_ps` never enters check 6, so a mistake of definition of any size is seen only by 1b, 1c and 5. GA7's brief, item C bullet 4, asked for it, and WA6:77 found the limit.
   - The tree's README has no such sentence. "What check 6 cannot see" (lines 274–299) does not have it.
   - README:171 (row 6) still says the grid figures add "a shared mistake of definition or corner". That is false for SG13G2, where the grid part reads only the pinned Liberty file and SPICE. Only README:317 hints at the limit ("and, on sky130, of definition").

3. **The README's scale range for SG13G2's fast corner is wrong above 1.12, and rise/fall exchanged at fast passes without being said.**
   - Run C (`calc`) uses the gate's own reader, the pinned files and the kept run's SPICE figures.
   - The grid alone passes for f from 0.8895 to 1.1515 (README: 0.889 to 1.152). But from about 1.122 the neighbour self-check says NO PASS. So the gate as a whole passes for f from 0.8895 to 1.1215, and README:278 overstates the top.
   - Slow (0.8785 to 1.1610) and typical (0.9115 to 1.1380) are as the README says, and the self-check does not narrow them.
   - Rise and fall exchanged:
     - at slow: PASS, worst +7.14 (the README's 7.2);
     - at typical: FAIL, +19.94;
     - at fast: **PASS, worst +13.15**, self-check smallest -20.4.
   - README:280–281 names only slow and typical.

4. **Six of my twelve breaks of the round's code that the round's tests ought to hold get through; three others were caught** (run B, `mine.txt`, judged by the harness's own `judge` against named scenarios). Those not caught:
   - **W1:** the tool's worker started without `-B` (check.py:182). W2: the profile command started without `-B` (check.py:752). Neither is caught by any of 9 scenarios, including `every_python_child_is_isolated`. That scenario needs only `any(...)` of the `[sys.executable` starts to carry `-I -B` (more_scenarios_d.py:480). It runs only the environment check, so it holds that one child and not the claim in its name.
   - **W3:** the grid deck's time step taken from the first pair only. Not caught. The round's case (more_scenarios_d.py:303–308) puts the finer pair first, so it holds only "not the coarsest", not "the finest".
   - **W5:** `grid_rules` without `math.isfinite`. Not caught. NaN and inf are not among the refused cases the test tries.
   - **W6:** the per-arc report read from the typical file at every corner. Not caught: `chain_arcs_are_reported` tests only the typical corner.
   - **W8:** `least = max(4, rules[...])`. Not caught: the test tries only 5, never a value below 4.

   Caught: W4 (time step from the last pair), W7 (self-check reads only counted entries) and W11 (the floor's bound raised to 9).

   Three more breaks I made were not caught, and they fall outside the round's tests:
   - W9: the grid time printed as `%.1f`. This is the very form that broke the kept runs last round; no test holds the masked form.
   - W10: text put back on the `python` header line.
   - W12: the self-check's `>` turned to `>=`, a boundary.

5. **A7 in PLAN.md misquotes the kept run.** PLAN.md:1231 gives sky130's falling stage as "-7.1, -20.4 and -22.9". The kept `pass_tool.txt` (line 117) prints -27.9 at fast, and so do the README and GA7's report. 31.832 / 44.124 = 0.7214, which is -27.9.

6. **`grid_rules` takes a self-check margin of 0, and its message says "above 0".**
   - `check.py:993–994` accepts 0, 0.0 and -0.0. Run B: `TAKEN as 0`, and `main` with margin 0 went on past its rules.
   - At 0 the self-check fails only for identical tables.
   - It also takes `sweep` `[0.0, 0.0]`, `tune_within_percent` 1e-12 and 1e9, and `rounds` 0.
   - None of this is in the README. The README's account of the refusals reads as if any unusable value is refused.

7. **`authority.json` does not say whether the five values were chosen after results were seen.** `at_least_counted` and `rounds` were set by GA6 in round 6. The reason for `rounds` quotes a round-6 result ("every entry that was reached settled in two decks"). Neither the file nor the README says whether each value was fixed before or after the figures were seen, which common point 2 requires.

8. **Unstated limits:**
   - (a) Check 2 asks refusals only of H1's table, in the slow file. README:164 does not say which table.
   - (b) Check 6 never holds the transition tables against SPICE. They set only the fixed point and the first guess, and the cell's output transition is never compared.
   - (c) Slow's unreached 18.6 ps column can be anything from 0.01 to 0.54 times its value, or from 0.86 to 10 times (run C), and the gate still passes. Only the self-check closes the gap between 0.55 and 0.85. README:284 says slow "is held on the 96.6 ps column alone" but gives no figure, and does not say the self-check is the only constraint there.
   - (d) With `rounds` 0, run C's real SPICE at slow counted no entry at all, a FAIL on a correct kit. A count short for want of convergence is a parcel FAIL, not a NO PASS. "Fewer is a FAIL" is stated; that the cause can be the gate's own tuning is not.

9. **Text:**
   - README:476–477 still says "56 scenarios and 326 deliberate breaks"; line 506 and the runs say 59 and 345.
   - README:467 gives the tests' command without `-B`, while `controls/tests.txt` records `-I -B`.
   - README:336–337 says the profile command runs as `python -I write_profile.py` and the worker "started with `-I`". Both actually run as `-I -B` through toolworker.py, the profile command by runpy.
   - test_gate.py:581 starts `child_proc.py` without `-B`. That is a child of the tests, not of the gate.

## My limits, and how each ended (`work\my-limits.md`)

| # | Limit | Ended |
|---|---|---|
| L1 | 1d asks the tool only at the slow file's 7 hand points; a tool that recognises the points | stated at README.md:163, :326 |
| L2 | The gate's own reader is held to the hand only at slow | stated at README.md:162 |
| L3 | Refusals: the side is not read; only one table (H1's, slow file) is asked | side: stated at README.md:73; one table: **a finding** (8a) |
| L4 | 3a and 3b only on cell_rise at slow | stated at README.md:165–166 |
| L5 | Metal and device figures, standing words, `source` | stated at README.md:303–307 |
| L6 | SG13G2's grid part reads nothing of the tool; its chain is a report | stated at README.md:171, :261 |
| L7 | Only 8 entries a corner; transition tables never held against SPICE | 8 entries: stated at README.md:171; transition tables: **a finding** (8b) |
| L8 | Slow held at exactly 4 counted; one fewer is a FAIL | stated at README.md:282–291, :171; PLAN.md:1231 |
| L9 | Scale and exchange per corner | slow and typical: stated at README.md:276–281; fast band and fast exchange: **a finding** (3) |
| L10 | The self-check is Liberty against Liberty | stated at README.md:261–265 |
| L11 | sky130's chain holds the mean of two arcs | stated at README.md:294–299 |
| L12 | sky130's room is lopsided | stated at README.md:268–270 |
| L13 | gf180mcuD has no SPICE line | stated at README.md:223–224, :257 |
| L14 | `chain_delay_ps` is compared with the same code | stated at README.md:148–153, :321 |
| L15 | One structure, schematic cells, assumed corners | stated at README.md:312–313, :87 |
| L16 | Simulator version | stated at README.md:159 (the image is pinned) |
| L17 | The five values: under the gate's hash; whether chosen after results | hash: stated at README.md:20–27; before or after: **a finding** (7) |
| L18 | Margin 0 accepted | **a finding** (6) |
| L19 | 15 bounds a spread of about 8 points | stated at README.md:267–268 and in targets |
| L20 | What the independence watch cannot see | stated at README.md:382–388, :539 |
| L21 | Stand-in simulators in the tests | stated at README.md:534–537 |
| L22 | What the masking covers | stated at README.md:449–451 |
| L23 | The check-2 cases are guarded | stated at README.md:164 |
| L24 | Time limits of 300 s and 900 s | stated at README.md:397 |
| L25 | On SG13G2 a definition mistake of any size is unseen by check 6 | **a finding** (2) |
| L26 | NaN in 3a and 3b | **a finding** (1) |
| L27 | Slow's unreached column; FAIL for want of convergence | **a finding** (8c, 8d) |

Before and after READMEs, limit by limit: the only limit removed was "a corner's table off by less than that is not seen" (before:261). It is still said at README.md:316–320.

## The eight common points

1. **Not finite.** NaN passes 3a and 3b (finding 1). The profile loader refuses NaN and inf (spec/profile.py:39, :89). Checks 1d, 5, the chain, the grid and the self-check all fail on NaN by reading. `grid_rules` refuses NaN and inf (run B).
2. **Where the values live.** The five values are read from `authority.json`. I found none of the old literals left (diff of gridpoint.py and check.py). Absent, null, string, bool, negative and NaN are refused, and `main` refuses before anything runs (run B), with the exceptions in finding 6. Literals that move check-6 figures remain in the code: the deck's step `/50`, stop `20×`, start `2×` (gridpoint.py:95–97), the first-guess floor `0.1×pin`, and `NEAR_RATIO` 0.02 with 1.4 / 0.6 for check 2. The README does not give the deck's step divisor.
3. **Lines read whole.** 16 cases (run B): every fault is named except two that read as no fault. A reason that is a number (`rests_on` 15) is taken. sky130A added as `grid_points` is taken; that is a legal value.
4. **Kept runs.**
   - Registry, README commands, stubs and `controls/` agree: 8 controls, and every stub is run by one.
   - Hashes from `gates/run --hash` match the registry (A `a361de23…`, pass lines `399cdafe…`).
   - Run A, three controls by their registry commands, compared under `steady()` (copied verbatim):
     - `fail_speaks`: 53 s, NOT PASSED, the same over 103 lines;
     - `fail_chain_at_typical`: 673 s, NOT PASSED, the same over 86 lines;
     - `pass_tool`: 541 s, PASSED, the same over 173 lines.
   - No other line varies. The tree is unchanged after each run.
   - `tests.txt` and `fail_typical_as_slow.txt` do not reproduce. Nothing calls them reproducible, but README:449 "Every kept run is made as gates/run runs a control" covers them loosely.
5. **Children.** Every gate child carries `-I -B` (check.py:182, :418, :752; the stubs run inside toolworker.py by runpy). The scenario cannot see a missing `-B` (finding 4, W1 and W2). One test child lacks `-B` (finding 9). After my runs the tree has no `__pycache__`.
6. **Can the tests fail?**
   - Baseline, in two separate processes: 59 of 59, names and results identical (141 s and 138 s).
   - I did not run the whole suite, as my brief says.
   - `one.py` on the round's six scenarios: all as they should be; 43 of 43 writer's breaks caught, including the five of WA6 as the writer reports.
   - My own twelve breaks: 3 caught, 9 not (finding 4).
7. **Errors the gate does not expect.** By reading only: simulator exceptions per corner are a FAIL for a held kit. 1a with the slow file missing falls to `guarded`, as README:540 says.
8. **Is the text true?** Every figure I checked in README:226–299 matches the kept run: 19 of 24, -3.2 to +4.8 (over the 19 counted entries: slow -1.27 to +0.99, typical -3.23 to +4.81, fast -2.09 to +2.27), 24.2, 34.7, 20.72 to 28.01, +3.3, 0.23, the per-arc figures, +36.2 to +39.4. The exceptions are findings 2, 3, 5 and 9.
   - `uncovered.py --lines` (run C, 452 s): 39 lines, exactly the README's list (21 / 2 / 3 / 12 / 1).
   - `budget.py --check`: "spec/targets.json matches spec/budget.py".

## My brief's points

1. **Re-making the figures:** done in run C (finding 3, and 8c).
2. **The five values:** see common point 2 and findings 6 and 7.
3. **Slow at the least count:** with real SPICE at slow (run C), a tolerance of 0.2 or 0.1 still counts 4 (inputs within 0.16 and 0.07 percent). With `rounds` 0 none is counted: FAIL "no entry counted". The code gives a FAIL, not a pass on 3 (finding 8d).
4. **Kept runs:** common point 4.
5. **Per-arc lines:**
   - By hand from the kept run, sky130 typical falling 57.511 / 72.221 is -20.4, and fast 31.832 / 44.124 is -27.9. Each pair of Liberty figures averages to the profile's `gate_delay_ps`.
   - The lines say "(no line)" and are marked as reports.
   - Every place that gives sky130's rise against fall matches the run, except A7 (finding 5).
6. **WA6's five breaks:** all caught. The typical-file break is made in the gate's code (the `libs` dict). The time-step case holds only "not the coarsest" (W3).
7. **Children:** common point 5.
8. **Words in budget.py and targets.json for gate A:** each sentence checked against the kept run; true. The one exception is the gf180 rule's tension in the lead's part, item 2.
9. **The text:** common point 8.

## The lead's part

1. **Registered hashes** for gate A and for X's pass lines (and X's gate) match `gates/run --hash`: **holds.**
2. **budget.py / targets.json:**
   - Section 6 against 9: the rule ("No, if A's SPICE check fails for a reason the lead cannot name") is at PLAN.md:784, in section 6, and it is not in section 9 (PLAN.md:842–846): **holds.** A note: the targets sentence gives a reason for gf180mcuD (no parasitics) and then applies the rule for a reason the lead cannot name. It needs "half the gap remains unexplained" to follow. Also, the brief's paraphrase ("a line not run gives no pass") is not the file's rule.
   - X sentence: **holds.** It is what WX6 finding 3 shows (every line met at all 100000 draws, with the squares, side, plate and pair answered honestly). WX3's flow is caught because it moves the squares too.
3. **A7, gate A rows:**
   - `spice_against_by_kit`: true, except "-22.9", which should be -27.9 (finding 5).
   - "Covered by the gate's hash and not by the pass-line hash" holds.
   - `spice_report_only`: holds.
4. **A6, gate D's L3 paragraph:** holds against WD7, `rtl/gate/authority.json` (900 s, 47 s, 19 times) and gate D's README. 900/59.2 is 15 times room, and 55–59 s is right. Two notes:
   - It cites "findings 1 to 3", but finding 2 (7 of 11 breaks missed) is not reflected.
   - It is silent on WD7 1(a), the dropped `synced` limit, which was part of the run that passed the whole gate.
5. **cdfc616:**
   - `ssc_residual_5g`'s last sentence matches the targets note: **holds.**
   - A1's AC common mode (150 and 100 mVpp, 0.03 to 500 MHz, no de-embedding, VRP against RP): **holds.**
   - `test_plan_amendments.py`, every "not seen" item tried (run C):
     - the quotation going on without `>`: passes, as the head says;
     - words after the closing mark: passes;
     - a note dated 1999-01-01: passes (the control 2026-02-30 fails test_5);
     - two headings numbered A8: passes.
   - The new length assertion: an opening with no answer, and an answer with no opening, each fail test_1. With the assertion removed, the second passes, so the assertion holds. The unchanged copy passes, and a changed owner's word fails test_1.

## What I did not check

- The whole suite with all its breaks (my brief keeps it for the writer and the lead).
- Five of the eight controls.
- 1a with a missing file, and the other unexpected errors, which I only read.
- Corner-file swaps other than by reasoning.
- Gate D itself.
- `GA6-report`, which I did not have.

The scale, exchange and column figures are arithmetic on the kept SPICE figures and the pinned Liberty files, not new simulations. Only the four slow-corner probes ran SPICE.
