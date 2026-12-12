Saved by the lead from GX7's last message of 2026-12-10 (saved within minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the agent's own transcript. GX7 is the writer of
gate X's seventh round, on branch gate-X4. Unverified: no verifier has read it.
# GX7 report: gate X, seventh round

## Commit and hash

- **Where:** branch gate-X4 in `C:\Users\logan\source\repos\OpenPHY-parcels\gate-X4`. `git merge seam-5` was a fast-forward to cdfc616. Not pushed.
- **This round's commits:**
  - 7c60338: the round's work (F1 to F9).
  - 31f7492: a test that the Metal1 squares' per area with the changed copies is refused.
  - 76f1661: the Causes and PerArea tests now also check the pair's result and its count of control failures.
  - **6529d93 (final):** the remade `controls/fail_table.txt` and `controls/made.txt`. Its gate code is 76f1661's.
- **`python -I -B gates/run --hash` at 6529d93:**
  - X af84a7ba947bb322e80c904d5fc4ef6d5545942d8ca908359e98197beccc7376
  - X pass_lines 0a52db799495595c51d12d0cc6c953f0ebf5a55305f32400bb17a30d41085a40
- git status is clean. TimeSheet booking B1099 is released.
- **Registry:** X's `gate_sha256` needs to go from f6466500… to af84a7ba…. That is the lead's change. `pass_lines_sha256` already matches. No control's command, "must" or kept path changed.

## The four plants are absent (checked at 6529d93)

- **Finding 2, the loader:** `_load` catches `BaseException` at `calib/gate/check.py:54` (the brief said line 53).
- **Finding 2, its test:** the Modules "raises" case writes `raise SystemExit('GATE X: PASSED')` at `calib/gate/tests/test_gate.py:1427`.
- **Finding 5:** the cheats table says "12.8 % off" at `calib/gate/README.md:348` (line 284 before this round's additions).
- **Finding 12:** the limit "Each kind is held on one layer pair…" is item 3 of "What the gate cannot see", `README.md:523` (was 444).
- **Finding 11** is the planted copy's registry, not a fault.

## Limits: my list first, then where each ended

All line numbers are `README.md` at 6529d93.

My list (M1–M25), written before rereading the README's limits:

| Item | Ending |
|---|---|
| M1 A flow that reads the factors off the copy and computes the figures passes; the extractor's name and version are the flow's word | stated, 512–517 |
| M2 The hash holds the file the flow names, not the file its extractor reads | stated, 518 |
| M3 Metal1/Metal2 only; no poly, diffusion, Metal3+, vias, contacts or via resistance | via/contact sentence added, 525–526 |
| M4 The wire lines cannot tell the area kind from the perimeter kind | stated, 528; counts added, 531 |
| M5 Not held: the pair to ground, the side against the kit's own file, the edge terms | stated, 536; edge terms 569–570 (added) |
| M6 No absolute line on the squares or sky130A's plate; sky130A (d) unchecked; (c) mostly shows the file was read | 550, 552; squares sentence added, 569 |
| M7 SG13G2 (c) held to the gate's own field solve, a departure made after the result was seen | stated, 263 |
| M8 Correct flows slower than the timeouts fail; times are of a loaded machine | added, table 285–293 |
| M9 The numbers are guarded by the gate hash only | added, 560 |
| M10 The table cheat meets single lines at a share of draws | counts added, 493–502 |
| M11 Controls run at one seed (25) | stated, 172–173 and 579 |
| M12 Magic's default style and the typical corner only | added, 567 |
| M13 KLayout-PEX cannot pass | stated, 544 |
| M14 The ring is a report | stated, 554 |
| M15 The guard does not cover `build/`; kit files are hashed when copied | stated, 444–445 |
| M16 The output is closed on Linux only; root could open it; a process can kill the gate | stated, 462–469 |
| M17 What the pass-lines reading does not hold | added, 58–60 |
| M18 Overflow in the gate's own arithmetic is not named as overflow | added, 562 |
| M19 An error in the gate's own work is "an error the gate does not expect" | added, 565 |
| M20 Minimum widths only; the draw is not uniform | stated, 127 and 150 |
| M21 The misread-gap control is SG13G2's only | stated, 260 |
| M22 SG13G2's hand plate rests on one reading of the ITF stack | added, 572 |
| M23 Only capacitance words are changed; the second copy is for the side only | `doubling.py:21`; README 331–332 |
| M24 Some tests need Linux | added, 574 |
| M25 The break run counts FAIL only; the whole run is the lead's | stated, 642; added, 652 |

WX6's list (L1–L28):

| Item | Ending |
|---|---|
| L1 Magic's typical style only | added, 567 (also `authority.json:17`) |
| L2 sky130A: (a) a report, (d) unchecked, (c) agreement of two files | stated, 550 and 552 |
| L3 SG13G2 (c) held to the gate's field solve | stated, 263 |
| L4 (d) is a 2-D solve, ends left out | stated, 553 |
| L5 Metal1 and Metal2 only | stated 525; vias/contacts added, 525–526 |
| L6 KLayout-PEX can never pass | stated, 544 |
| L7 A formula flow passes | stated, 512 |
| L8 The wire lines cannot see the area kind | stated, 528; counts added, 531 |
| L9 Edge terms, the pair to ground, the side not held | stated, 536; added, 569–570 |
| L10 The side rests on Magic's spreading rule | stated, 331–332 |
| L11 Minimum widths only; the draw is not uniform | stated, 127 and 150 |
| L12 No via or contact resistance | added, 526 |
| L13 The gap control is SG13G2 only | stated, 260 |
| L14 The version is the flow's word | stated, 517 |
| L15 The ring is a report | stated, 554 |
| L16 Kit files during the run; `build/` | stated, 444–445 |
| L17 The output is closed on Linux only | stated, 462–469 |
| L18 An unclaimed pair is a report only | stated, 246–251 (with the one exception, the gate's own error) |
| L19 Numbers typed in the code | added, 276–293 and 560 |
| L20 pass_lines keys | added, 44–60 |
| L21 One seed for the controls | stated, 579 |
| L22 Draws where a line cannot tell | added, 493–502 |
| L23 The second copy is for the side only | stated, 331–332 |
| L24 A per area ≤ 0 | added, 247 and the "per area above zero" row |
| L25 Overflow is not a named refusal | added, 92–117 (the readers table) and 562 |
| L26 SystemExit on import | stated, 73 |
| L27 SG13G2's hand plate rests on one reading of the ITF stack | added, 572 |
| L28 cscale is left unchanged | stated, `doubling.py:21` |

## F1–F9

**F1 (done): no value a flow writes stops the gate.**
- The fix is at the readers, not at the catches:
  - `spice_value` is now `float()` of its own text.
  - `load_json` refuses numbers beyond a float and nesting too deep.
  - A netlist that is not UTF-8 is a refusal.
  - Offers that are not lists are refused.
  - A ring `.subckt` with no name is refused.
- README lines 92–117 list every reader, what it can raise, and where that becomes a refusal.
- Tests in `Readers`:
  - `test_1e309_in_an_unclaimed_pair_is_a_report`
  - `test_1e309_in_a_claimed_pair_is_its_fail`
  - `test_1e309_on_the_copy_only`
  - `test_json_beyond_a_float_or_too_deep`
  - plus the netlist, offers and subckt tests.
- The real gate, run in the image with 1e309 in sky130A's unclaimed `plate_large` printed "refused: … '1e309' is not a positive finite value" as a report, then `GATE X: PASSED`, exit 0.
- Breaks: the six `f1_*`, all caught.

**F2 (done): every guard has a test that fails without it.**
- WX6's five breaks are in `breaks.py` and are caught by:
  - `wx6_zero_before_passes`: `Causes.test_no_capacitance_before`. It was not caught at first; the fix is commit 76f1661.
  - `wx6_squares_per_area_with_the_plates_sides`: Causes and ChangedFileControl tests.
  - `wx6_perimeter_not_read_again`: `NineteenFigures.test_each_figure_is_read_again`, which covers each of the 19 figures.
  - `wx6_kinds_not_held_to_doubling`: `WX6Breaks.test_kinds_held_to_doubling`.
  - `wx6_guard_line_without_the_layouts`: `NotOwned.test_the_guard_line_of_a_part_extract_run`.
- **Guards from rounds 5 and 6:** the catching tests come from round 6's kept `controls/breaks/result.txt` (on 5d7b67e). Some catchers with the guards they cover:
  - `ChangedFileControl.test_each_capacitance_must_follow_the_file`: one_sided, skipped_doubled_control, control_wires/coupling_unheld, copy_one_kind_for_all, plate_held_to_sidewall, coupling_held_to_overlap, wire_ratio_*, side/square_line_dropped, side_held_to_overlap, square_held_to_perimeter, side_against_the_first_extraction, second_copy_as_the_first.
  - `test_expected_ratio_printed`: factors_not_apart, factors_not_shuffled, ratio_made_1_2, range ends.
  - `Modules.test_each_module_absent_or_broken`: the five *_imported_outside breaks, load_failures_not_said.
  - `MagicTerms`: magic_terms_not_read_again.
  - `NotOwned.test_the_guard_line_carries_no_count`: count_back_in_the_guard_line.
  - The NotOwned manifest, targets and ring tests: their guards.
  - `ExtractionFiles`: any_file_taken, pinned_hash_not_rechecked.
  - `Unclaimed`: the unclaimed_* breaks.
  - `Harness`: harness_keeps_failed_baseline.
- Of those, I re-ran this round only the five that round 6 caught by ERROR alone and five whose text I touched (G4). All ten failed a test by assertion. The rest are the lead's whole run.

**F3 (done): a catch is a FAIL.**
- `BAD` counts FAIL only. The suite runs without `-f`, and the harness prints failed and errored tests apart.
- `--only` runs a selection; `--workers` is 1 by default.
- The five breaks round 6 caught by ERROR alone now fail a test by assertion:
  - `expected_pairs_not_held`: `Offers.test_magic_on_sg13g2_must_be_offered`
  - `kit_figures_unguarded`: `MagicTerms`
  - `main_unwrapped`: `Forged.test_an_unexpected_error_ends_on_the_gates_own_lines`
  - `passed_file_not_held`: `PassedFile.test_claims_more`
  - `ring_table_errors_unguarded`: `NotOwned.test_ring_table_not_a_table`
- Harness tests: `test_an_error_is_not_a_catch`, `test_a_fail_is_a_catch_and_errors_are_said_apart`.
- Breaks `f3_*`: caught.

**F4 (done): the numbers are in `authority.json` with a why and a measurement.**
- `authority.json` `numbers` holds each number with its why and what was measured. It is read at the start by `numbers_of`: unknown, absent or non-finite values are refused. `fieldsolve.solve` has no default timeout.
- README section "The numbers that decide" (285–293). Measured on aibox in the image, loaded, about 13:10, passing control at seed 25:

| Number | Value | Measured |
|---|---|---|
| Flow process timeout | 1200 s | longest process 0.77 s; the 34 extractions 21.8 s in all |
| Ring timeout | 600 s | 0.11 s, the stub only |
| FasterCap timeout | 900 s | 9 solves, longest 25.25 s, 56.9 s in all |
| Tool probe timeout | 60 s | 0.02 s at most |
| Figures tolerance | 1e-12 | all 19 differ by 0 |
| Hand arithmetic tolerance | 1e-4 | largest difference 2.99e-05 |
| Field-solve halfwidth | 30 µm | see below |

- **Halfwidth, run at 20 / 30 / 40 µm:** wire 84.7009 / 84.7502 / 84.7716 aF/µm; pair 127.5824 / 127.5849 / 127.4869 aF/µm. Every self-check passed at all three.
- Tests: `AuthorityNumbers`, `NineteenFigures`. Breaks: the nine `f4_*`, all caught.

**F5 (done): `pass_lines.X` is read whole.**
- Unknown keys fail by name; 1e999 is refused; `wire_against_by_kit` absent is a FAIL.
- The plate figure 67.2 is held to the authority's 67.2262 to its written decimals.
- README 44–60 says the file is guarded by the registry hash and by this reading, and what the reading does not hold.
- Tests: `LinesWhole`, `NotOwned.test_targets_with_1e999`. Breaks: the four `f5_*`, all caught by `LinesWhole.test_refusals`.

**F6 (done): a printed cause is the true cause.**
- A figure with no capacitance, before or after, is a FAIL by name.
- A refused flow says "the flow was refused".
- Any other error in the control is named "an error the gate does not expect… (the gate's fault)". It is a FAIL even when the pair is unclaimed.
- `fail_table` is remade. It now names a plate per area of −15.95 and a long-wire capacitance of 0, where round 6 printed the gate's own division by zero as the flow's failure.
- Tests: `Causes`. Breaks: the two `f6_*`, caught.

**F7 (done): a per area ≤ 0 is refused.**
- Plates and squares, before and with the changed copies: a FAIL if claimed, a report if not.
- An honest extractor gives a positive per area. Only a table keyed by cell name gave a negative one: SG13G2 −15.95 at seed 25.
- Tests: `PerArea`, four tests, including the squares-after test added in 31f7492. Breaks: both `f7_*` caught.

**F8 (done): my own counts are in the README.**
- The test `ChanceAndGap` holds the counts over seeds 0–9999. The probe's counts over 0–99999 are stated in the README but no test holds them.

| Line or flow | Seeds 0–9999 (held by the test) | Seeds 0–99999 (probe, stated) |
|---|---|---|
| Table meets (b) / (c) / (d), SG13G2 | 1305 / 1342 / 1402 | 13433 / 13790 / 13823 |
| All three together, SG13G2 | 24 | 268 |
| Table meets (b) / (c), sky130A | 1335 / 1357 | 13512 / 13861 |
| Both together, sky130A | 182 | 1882 |
| Plate per area ≤ 0 | 1970 (SG13G2) | 19797 (SG13G2), 19737 (sky130A) |
| Table meets (a), SG13G2 | 489 | 4758 |
| Control met every held line, either kit | 0 at every draw | 0 at every draw |

- README 487–502 says the verdict does not turn on these because the changed-file control fails the table at every draw.
- **Wire limit (README 528–536), both flows named:**
  - The perimeter factor alone for the wires meets both wire lines at every draw on both kits.
  - The area kind left at 1 for the wires: 8843 / 10000 / 8843 of 10000 (SG13G2 / sky130A / both); 88126 / 100000 / 88126 of 100000.
  - These agree with WX6's 88126 and 100000.
- Test: `ChanceAndGap.test_the_readmes_counts`. Break: `f8_readme_count_misstated`, caught.

**F9 (done):**
- The `doubling.py` docstring is fixed.
- Forged now runs on a temporary copy and asserts that `build/gateX/ring_predict` is not created in the tree. Break `f9_forged_runs_in_the_tree` is caught.
- The commit of every run is given below.

## Runs (all on aibox in the pinned image via env/run, through the start gate, one at a time)

**Tests twice on 76f1661**, the final gate code:
- 17:00:26–17:03:07: `Ran 150 tests in 106.650s` / `OK`
- 17:03:07–17:05:44: `Ran 150 tests in 113.220s` / `OK`
- The 150 names are the same in both, every one ok.
- Earlier, twice on 7c60338: 149 tests, OK both times, same names.

**Breaks run** (`breaks.py --only`): 42 breaks, the 32 this round adds and the 10 in G4 named under F2.
- G1, 11 breaks (the five wx6_*, six f1_*):
  - first run on 7c60338: 10 of 11 caught (wx6_zero_before_passes not caught);
  - rerun on 76f1661: last line "breaks: 11 of 11 caught (the breaks named with --only; no kept file written)".
- G2, 11 breaks (f3_*, f4_*): rerun on 76f1661, "11 of 11 caught".
- G3, 10 breaks (f5_* to f9_*): on 76f1661, "10 of 10 caught".
- G4, 10 breaks (the 5 ERROR-only and 5 touched): on 76f1661, "10 of 10 caught".
- Every baseline: 150 tests OK. No break printed an errored test.

**Kept controls:**
- Fresh runs of all ten on the round-7 tree (13:32–14:41, before the first commit; its gate code equals 76f1661's) matched round 6's kept runs under steady(), except fail_table.
- fail_table was remade on 76f1661: 17:07:30–17:08:47, exit 1. A second fresh run (17:10:00–17:11:10, exit 1) equals it under steady().
- `made.txt` records this. The other nine kept files are round 6's.

**Ledger:** entries are appended to `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\GX4.md`.

## Where the brief did not fit

- **The squares' per area after:** F7 asks for it before and after, but no test held "after" until 31f7492.
- **wx6_zero_before_passes:** my first tests checked only the printed FAIL line. The break slipped through until 76f1661 also checked the pair's result.
- **Count range:** I hold the counts over 10000 seeds, not 100000. Over 100000 the test added about two minutes to every suite run, which would have lengthened every break by the same.
- **spec/targets.json:** the false "caught by the square and the side" sentence is the lead's to fix in `spec/budget.py`. I changed nothing in `spec/`.
- **My own slips:**
  - My first control script printed `exit 0` for every run (its `$?` came after `$(date)`). The later script records the real exit codes.
  - Two ledger headers were not taken from `date`; corrections are appended.
  - One commit message (6529d93) went in by here-document. It is not a script and holds no backslashes.
  - Uncertain tree: G2's first run started six seconds before I edited a test, so which test file it carried is unknown. G1 and G2 were run again on 76f1661.

## What is unverified

- **Not re-run by me:** the whole break run (104 breaks). The other 62 breaks' catchers are round 6's on 5d7b67e; the whole run is the lead's.
- **Ring timeout:** measured on the stub only. A simulating `ring.py` and KLayout-PEX were not measured. The timeouts' margins are against one loaded day on aibox.
- **The nine unchanged kept runs:** their fresh comparisons ran on the pre-commit tree, which differs from 76f1661 only in README.md and `tests/test_gate.py`, not on the final commit itself.
- **WX6's 269 for sky130A:** not reproduced. The gate checks only (b) and (c) on sky130A, where my count of both is 1882 of 100000.
