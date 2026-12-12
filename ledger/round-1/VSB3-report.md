Saved by the lead from VSB3's message of 2026-12-10 (saved at 06:55 by the machine's clock, within a few minutes of its
arrival), word for word, by a script from the session's transcript. VSB3 is the verifier (Opus) of the budget's third
round, on a planted copy of spec-budget-3 at 8a02ebe (key-VSB3.md, hashed before the copy was made).

# VSB3 report: the budget's third round

Started 06:43, finished about 07:00 by the desktop's clock, well before 08:25. Everything ran in scratch copies under `work\`, and `tree\` is as I received it.

**What I computed, ran and only read.**
- **Computed myself:** `work\vsb3_sums.py`. It does its own arithmetic and uses only `spec/pad.py`, as given, for the pad loss.
- **Ran:**
  - the tests;
  - `gates/run --hash`;
  - `budget.py --check`;
  - a leaf-by-leaf comparison of `targets.json` before and after (`work\vsb3_targets_diff.py`);
  - 12 breaks to round 3's code (`work\vsb3_breaks.py`);
  - a check of the harness list (`work\vsb3_harness_lines.py`).
- **Only read:** the readers' reports, and the specification text at Table 8-10 and its notes (p1378–1381), 8.3.5.8 to 8.3.5.10 (p1344–1346) and 8.4.2.2.1 (p1382).

## Findings, most serious first

1. **The receive-side report uses Q where the budget's method uses 2Q. The tree, SB3's report and the right sum all disagree.**
   - **Where:** `spec/budget.py:851`, `used = closed + RX_BOUNDED_UNROUNDED[rid] + q * rx_random`. The text beside it (line 856) says the random part is added "as the receive budget does", but the receive budget uses 2Q (line 954).
   - **The tree** gives 0.9860 used and +0.0140 left at 5 Gb/s, and 0.8682 used and 0.1318 left at 2.5.
   - **SB3's report** gives −0.0563 left at 5 and 0.0615 at 2.5, and asks the lead for a decision on the 5 Gb/s figure. Those are the 2Q numbers, so the report does not describe the tree.
   - **The test locks in the wrong value:** `test_the_receive_side_is_reported_and_not_applied` asserts (0.986, 0.014) and 0.1318. Correcting the code to 2Q (my break B8) fails it.
   - **The right sum.** The text puts the 3.4 ps random jitter inside the stressed eye's width:
     - Table 8-10 note 6: "Rj may be adjusted to meet the target value for TRX-ST".
     - p1379: Rj, Sj and interference "are adjusted to fall within" the height and width limits.
     - So the width is the result of the whole stress.
   - **The error ratio** is 1e-12 by implication only. Note 4 names 1e-6 for 64.0 GT/s alone. The receiver's target is 1e-12 at all other rates (p1382). The 8.0 to 32 GT/s calibrations state "BER E-12". Nothing states it outright for 2.5 or 5.0, and RP's "1e-12 in Table 8-10" goes further than the table prints for those rates.
   - **My sums at 5 Gb/s** (incoming random 0.017 UI; ours 0.010; our bounded part 0.235625):

     | Reading | Used | Left |
     |---|---|---|
     | Rj inside the width, in root-sum-square: (0.68 − 2Q·0.017) + 0.235625 + 2Q·√(0.010² + 0.017²) | 0.9539 | **+0.0461** |
     | Whole closure taken as bounded, plus 2Q·0.010 (SB3's report) | 1.0563 | −0.0563 |
     | Whole closure plus Q·0.010 (the tree) | 0.9860 | +0.0140 |
     | Rj beside the width (added on top) | 1.1931 | −0.1931 |

     The sources support the first row, so on them the 5 Gb/s receive budget closes, with 0.046 UI left. SB3's "would close the receive budget" holds only if the incoming Rj is counted as bounded, which is inconsistent with the budget's own method. At 2.5 Gb/s there is no Rj, so both methods give 0.9385 used and 0.0615 left.
2. **AC common mode at 5 GT/s is 150 mVpp in the tree; VRP, the brief and SB3's report all give 100.**
   - **Where:** `budget.py:282`. It is a pass line (`pass_lines.F3.ac_common_mode_max_mv_pp`) with standing "read, confirmed".
   - **The tree contradicts itself:** its own "why" says "the 5.0 GT/s figure is VRP's (RP gave 150, VRP's finding 1)".
   - **Sources:** VRP finding 1 (p1350) reads 150, 100, 50, 50, 50, 25 across the rates. RP's table in `claims\` (line 119) also has 100. brief-SB3 point 7 has 100. SB3's report table has 100.
   - **The test locks it in:** `test_the_other_pcie_figures` asserts `{"2.5": 150.0, "5": 150.0}`. Mending it (break B11) fails that test.
   - **Effect:** the line is 50 % too loose. A stage with 120 mVpp of common mode passes it and fails the specification. It is also a "confirmed" figure that VRP corrected.
3. **The eye "with the shift counted" checks only the total limit, not the pulse-width limit that binds.**
   - **Where:** `budget.py:609–630`. With the shift counted, the pulse-width total at 5 Gb/s fails in all 8 cases: 1 − u − loss − Qa runs from 0.8479 to 0.8850 against 0.9.
   - The pulse-width deterministic limit fails in 7 of 8 cases: 2(u + loss) runs up to 0.2691 against 0.2. Only 3.5 dB at 0.484 pF passes, at 0.1948.
   - **Report omission:** the report also never says that its own shift-counted total is over the limit at 5 Gb/s: 0.2752 against 0.25, `within_every_case: false`.
   - **What it means:** the whole 5 Gb/s pass rests on the inference, much more than the report shows.
4. **Lines that lean on the inference without the mark.**
   - `ring_adjacent_edge_random_ps_rms_line` is a gate line, and its rests_on has no mention of the inference.
   - The same goes for `tx_stage_uncorrelated_binds`, `_leaves_ui`, `_sensitivity_ui_pp` and `ring_adjacent_edge_report`; I checked this in targets.json.
   - The checks themselves and `tx_stage_uncorrelated_ui_pp_line` are marked.
   - Dropping the mark from that line (break B6) fails no test.
5. **The loop question's "about 0.48 UI" worst case uses the wrong limit.**
   - A tone is deterministic, so it is bounded by TTX-UDJDD (0.15 UI), not the 0.25 UI total.
   - The bound is then 0.15 / 0.3714 × 0.7071 = **0.286 UI**.
   - Separately, "Rj starting at 1.5–10 MHz does not probe 2–5 MHz" is not borne out. Note 6's low end may be set at 1.5 MHz, and then the Rj covers 2–5 MHz.
6. **One row of SB3's raising-line table states a boundary the test does not hold.** "band takes the whole 0.100 … 0.0701 accepted", but the test (`test_budget.py:395`) accepts 0.08.
7. **Point 13 is called "Done", but PLAN.md's text was not rewritten.** The brief asks for the rewritten text in the report. The report gives the old lines and a list of what is stale.
8. **Lines that a wrong circuit could meet, and limits unstated.**
   - **`tx_stage_uncorrelated` (≤ 0.010 peak to peak after removing each crossing's mean):** a simulation with no noise sources returns 0 and passes. The budget gives:
     - no supply-noise amplitude;
     - no aggressor swing or coupling;
     - no count of repetitions (a random part's peak to peak grows with the count).
   - **`eye_width_min_ui_simulated`:** it relies on the gate applying the clock errors at their worst inside the band. How to reach that worst case is not stated. A gate that applies them weakly lets the stage take up to 0.100 of closure.
   - **The ring's line is filed under `pass_lines.F3`, not F1.** F1's keys hold no such line, so F1's gate cannot read it from its own entry. How it is to be measured (transient noise, noise bandwidth, number of cycles) is not stated.
   - **USB's shift-counted figures** use the 3.5 dB loss (0.0271), not the top of USB's 3–4 dB window (0.0307 at 4.0 dB).
   - **2.5 GT/s pulse width:** the note before Table 8-6 treats all 2.5 GT/s uncorrelated jitter as pulse-width jitter, which RP flagged. The budget says only "no pulse-width rows". If 100 ps were read as a pulse-width limit (shortest pulse ≥ 0.875), ours at 0.926 would meet it.
   - **TTX-UTJ-SRIS (66.51 ps, second-order clock recovery)** is not mentioned.
9. **Smaller points.**
   - **The edge band may be data-dependent too.** The band is counted entirely as not data-dependent. But a static phase-spacing or duty error repeats with the 40-UI compliance pattern, so the same method the inference relies on would remove it as data-dependent jitter. This makes the budget conservative, and the split is not stated.
   - **Table 8-15's "<" read as a minimum** is VRP's inference, yet it sits under the record's "confirmed" standing.
   - **The 5 Gb/s simulated lines and own-link figure moved.** The simulated lines fell by 0.0125 UI (0.8678 → 0.8553 at 6 dB, 1.016 pF) because 0.0875 became the plan's 0.100, and the own-link used figure at 5 rose from 0.5668 to 0.5793. This follows brief point 3, but the report says the 0.100 "stays" and never says these figures moved.

## The eight points

1. **Every figure read: 39 checked, 38 agree.**
   - **PCI Express (27 checked):** the transmit limits at both rates, the informative random range, both swings, the de-emphasis windows and levels, AC common mode at both rates, UI tolerance, the PLL figures, the reference clock, AC coupling, lane skew, both stressed eyes, both channel pass figures, the clock-recovery corners, the error ratio, and the swing figures listed from other places.
   - **USB (12 checked):** the connector's swing, de-emphasis and ppm; the far end's eye, Dj, Rj and Tj; at the pad the eye, Dj, the two smallest-pulse figures and the budget row.
   - **Pages and tables** all match the readers.
   - **The one that differs** is AC common mode at 5 GT/s (finding 2), which is also "confirmed" though VRP corrected it.
   - **The low-frequency 3.0 ps figure** was raised from "read once" to "confirmed" on RT and VRT's publishers' copies. It is history only.
   - **USB's minimum deterministic pulse** is 0.96, VRU's corrected figure.
2. **Every sum: 80 compared with targets.json, 78 agree.**
   - **Agree:** Q = 7.034484; bands; leaves; what binds; both stage lines; all six checks with their rooms; ring 0.5686 and 0.8529 ps; sensitivity; eye heights; 8 simulated lines; 12 shift-counted cases; 14 USB figures; own link at both rates; 12 loop ratios.
   - **Differ:** the receive side at both rates (finding 1).
   - **SB3's report against my arithmetic:** every figure in its tables matches, including its receive-side table. Its receive-side table and its AC common mode differ from the tree.
3. **The right sums.**
   - **The pulse-width total:** the "1 − u − Qa against 1 − limit / (2 UI)" reading is supported by Figure 8-21's label, "1 UI − TTX-UPW-TJ/2" (p1346, label only; the figure was not seen). It covers both edges, because a is already the RMS of the pair's difference and 2u is the width's deterministic peak to peak. The readers do not give this label.
   - **The receive side:** see finding 1.
   - **The inference marks:** see finding 4.
4. **Lines that cannot fail, and limits unsaid:** see findings 3 and 8. Two "about" texts do not match the report: the receive side's ("as the receive budget does") and the shift-counted 5 Gb/s eye being over the limit, which the report omits.
5. **The tests.**
   - **Run:** 57 tests in 7.6 s, `OK`.
   - **SB3's raising-line table:** 24 rows; 23 match the code; one does not (finding 6). Several sides are not tight to their boundary, as SB3 partly admits:
     - leaves-takes-all: 1.0 and 0.8 against the 0.853 boundary;
     - the simulated line and the swing match: the accepted side is only the normal build;
     - 2.5 GT/s total: 80 ps refused against a boundary of 82.3.
   - **My 12 breaks** (more than the 10 asked):

     | Break | Test that fails |
     |---|---|
     | B1 floor of `held()` one-sided | `test_the_pulse_width_total_is_held_on_both_sides` |
     | B2 pulse-width deterministic leaves limit/UI (factor of two) | `test_each_limit_can_be_the_one_that_binds` |
     | B3 lane skew at 5 given 2.5's 2.5 ns | none |
     | B4 random range `<` turned to `<=` | none |
     | B5 USB informative standing "read once" | none |
     | B6 inference mark dropped from the stage line's rests_on | none |
     | B7 USB eye random part at Q, not 2Q | none |
     | B8 receive side at 2Q (the correction) | `test_the_receive_side_is_reported_and_not_applied` |
     | B9 swing check on the upper end only | none |
     | B10 5 GT/s corner given 1.5 MHz in the limits' words | none |
     | B11 AC common mode at 5 set to 100 (the correction) | `test_the_other_pcie_figures` |
     | B12 ring refusal never fires | `test_a_ring_line_of_nothing_is_refused` |

     6 of 12 are caught. B8 and B11 are the two fixes, and those tests hold the planted values.
6. **What must not have moved.**
   - The four pass-line hashes (M, A, X, D) equal the report's and `gates/parcels.json`. `--check` is clean. `pad.py` is unchanged.
   - Outside F3 and the transmit and receive reports, these changed:
     - `rates.*.incoming.source` text at 1g25, 1g62, 2g5, 2g7 and 5g4, and the `5g0` note. This is named indirectly, through `ASSUMED`.
     - `allotments.tx_stage_uncorrelated_ui_pp`, which is named.
     - `assumed.pulse_capture_sigmas` was removed, which is named.
     - `read.*`: the swing, the de-emphasis restructure, and the low-frequency figure's standing. These are named.
     - own-link at 5 Gb/s: +0.0125, not named as a change.
   - No number in the rates or in any other parcel moved.
7. **The text.**
   - The PLAN.md quotes at lines 400, 617–622 and 684 match; "618 ff" in fact starts on 617.
   - All 25 harness entries are confirmed gone from budget.py, and each new line occurs exactly once.
   - "First three planted findings held by a test" is true.
   - No note in budget.py quotes more than a short phrase or copies a table.
   - Report against tree: the receive-side table, AC common mode at 5, the 0.0701 row and point 13 "Done" are not borne out.
8. **Other:** findings 5 and 9. I saw no text addressed to an agent, and no mark repeated.

## Not checked

- The commit, branch and ledger claims (the tree has no git history).
- The refusal harness itself (not run, as SB3's brief told it).
- `pad.py`'s solver (used as given).
- Figures 8-19 and 8-21 themselves (labels only).
- USB's text (I relied on RU and VRU alone).
- Whether the 75 ps SSC residual belongs in the receive sum.

Everything is in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\VSB3\work\`.
