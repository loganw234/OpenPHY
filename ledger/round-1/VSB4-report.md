Saved by the lead from VSB4's message of 2026-12-10 (saved at 07:21 by the machine's clock, within a few minutes of its
arrival), word for word, by a script from the session's transcript. VSB4 is the verifier of the budget's fourth round
(brief-VSB4.md), on a planted copy of seam-5 at cdd3889.

# VSB4 report: the budget's fourth round

I ran everything in scratch copies under `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\VSB4\work\`. `tree\` is as I received it. My own scripts are in `work\`: `mysums.py` (my arithmetic), `perturb.py` (the inference-list check), `breaks.py` (my breaks), `leafdiff.py` and `sentdiff.py` (before against tree), and `my-limits.md` (my list of limits, written before I read the file's).

## Findings, most serious first

**1. The sampler's common-mode tone is 100 mVpp in the code and in `targets.json`. Every reader says 150 mVpp, and the budget's own words say 150 too.**
- Where:
  - `spec/budget.py:320`: `"common_mode_tone": {"mv_pp": 100.0, "mhz": 120.0, ...`, under `PCIE_RX` with standing "confirmed".
  - `pass_lines.F2.common_mode_tone_line.tone_mv_pp` = 100.0, taken from that entry at line 1245.
- What the sources say:
  - RP-report line 381 (VRX-CM-INT, 150 at both rates).
  - VRP-report line 150, RP2 lines 31 and 40, and the brief to SB4 (A5).
  - The budget's own `rests_on.F2.common_mode_tone_line` (line 1438) tells the gate's writer to apply "a 150 mVpp sinusoid".
  - SB4's report (A5) and its PLAN.md words ("150 mVpp common-mode tone") both say 150.
- Why it matters: gate F2 would read the line and apply two-thirds of the tone.
- The test holds the wrong figure. `test_the_common_mode_tone_is_a_line_for_the_sampler` (`tests/test_budget.py:700`) asserts `tone_mv_pp: 100.0`. In the same breath it asserts "150 mVpp" in the rests_on words, so it holds the contradiction in place.

**2. What the loop leaves of the 33 kHz residual is worked with the wrong formula.** The figure is 0.00609 in the file. The stated formula gives 0.00619. SB4's report says 0.0062.
- `spec/budget.py:1076`: `loop_leaves = res_ui * f / (f + fl)`.
- The note at line 1093 states the first-order magnitude, 0.375 × 0.033 / √(0.033² + 2²).
- My arithmetic:

  | Form | Result |
  |---|---|
  | √ form (the stated one) | 0.006187 UI |
  | f/(f+fl) form (the code's) | 0.006087 UI |

- So the note prints its own formula next to "0.0061". `targets.json` holds `first_order_loop_at_2_mhz_leaves_ui_pp` = 0.00609. SB4's report (A4) says "= **0.0062 UI**". The report is right and the tree is not.
- The test holds the wrong figure: `test_the_receive_side_per_protocol` (line 680) asserts 0.00609.
- The error is small against the 0.080 allotment, but it is a wrong sum. Any reader who checks the printed formula finds the printed figure does not match it.

**3. A limit the report says the file states is not in the file: whether a behavioural clock recovery, or a receiver package, applies to the eye at the pins.**
- SB4's report lists it as limit 5 of 20 ("now `limits_of_this_budget`"). It also lists it as one of the things "Missing from the file before this round".
- `LIMITS` (`spec/budget.py:962-990`) has 19 limits, not 20. This one is absent.
- Where the file comes closest, and why that is not enough:
  - The only nearby text is `stressed_eye_5g` ("(error ratio, random jitter inside, the clock)"), which covers 5.0 GT/s only.
  - `RX_ST_INFERENCE` ("what clock it is seen against") is also 5.0 GT/s only.
  - Nothing in `targets.json` states the package question (VRP2 finding 6).
  - Nothing states either question at 2.5 GT/s, although VRP2b's correction covers both rates.

**4. A test boundary the report calls tight is not tight, and a break inside the gap passes every test.**
- SB4's report says: "width 0.32 − 0.0462 refused, 0.32 − 0.0460 accepted".
- The test (`tests/test_budget.py:694`) accepts 0.32 − **0.0400**, which is 0.0061 UI from the boundary.
- My break 3 moved the receive refusal from `left < 0` to `left < 0.005` (`budget.py:1184`). All 65 tests pass.

**5. The 2.5 GT/s receive closure is "confirmed", but part of what it rests on is not stated in the text, and none of that is said.**
- What the 2.5 GT/s source words hold: the "confirmed" standing, and "the width is a total with its stress inside (note 10)" (`budget.py:1019-1022`, `rests_on`).
- What the readers say:
  - Only the 100 MHz Sj being inside is stated text.
  - RP2 section 4: "Is 0.40 UI a total at an error ratio? **Not found for 2.5 GT/s**".
  - VRP2b: the clock the eye is seen against is inference at 2.5 and at 5.0.
  - VRP2 answer 5: p1382 applies "a single 33 kHz Sj tone" at 2.5 and 5.0 GT/s with no amplitude given.
- What the budget says: nothing anywhere about the 33 kHz tone at 2.5 GT/s. Its 33 kHz discussion is the 75 ps residual at 5.0 only.
- So 0.0615 UI left at 2.5 GT/s, which sets that rate, rests on the same unstated points as reading (i) minus the random jitter, yet it carries "confirmed" with no limit stated.

**6. The stimulus for the stage's restated line cannot show one of its four tones, and a short simulation hides a second.**
- The line (`tx_stage_uncorrelated_note`, `budget.py:792-804`) takes each crossing's mean over the pattern's repetitions out, then holds what is left.
- The half-bit-rate tone is synchronous with the 40-UI pattern, which is 8 ns at 5 Gb/s (125 MHz) and 16 ns at 2.5 Gb/s (62.5 MHz):
  - 2.5 GHz = 20 × 125 MHz.
  - 1.25 GHz = 20 × 62.5 MHz.
  - So that tone moves each crossing by the same amount on every repetition. The mean removal takes it out whole, and that tone shows 0 for any stage.
- The 1 MHz tone needs at least 1 µs of simulation (125 repetitions at 5 Gb/s) to vary across repetitions. Over a few repetitions it looks like a constant offset per crossing, and the mean removal takes it out too.
- No simulation length is stated, and no band is stated for the "noise analysis" behind the random RMS.
- So a stage with poor supply rejection can meet the line on a short run with the "worst taken" over these four tones. `rests_on` warns only about a run with no stimulus at all.

**7. "All 32 combinations" may be fewer than the worst case.**
- `DUTY_NOTE` says "any clock's high time lies within 0.020 UI", which is a range per clock.
- `tx_stage_data_dependent_note` (lines 784-787) applies "the duty at either end" as a single variable: 2⁴ phases × 2 = 32, or 16 with one phase as the reference.
- If each of the four clocks has its own duty error, the vertices are 2⁸ = 256 (128 with a reference). The note's rule, "a gate that applies fewer says so and does not pass", would then not bind.
- The file does not say which reading is meant.

**8. The test for the inference mark cannot catch a key whose words lack the mark.**
- `transmit()` (lines 913-915) and `build()` (lines 1453-1456) append `INFERENCE_MARK` to every listed key's rests_on.
- So `test_every_key_that_leans_on_the_inference_carries_its_mark` fails only if both loops are deleted. It holds the mechanism, not the words.
- The list itself is complete for F1 and F3 (point 4 below).

**9. Nine of the 19 stated limits are held by no test.** The limits test holds 10 limits plus 7 sentences elsewhere, as SB4's report says. These nine have no test:
- `ssc_residual`
- `adjacent_edge_unmeasured`
- `pins_or_pad`
- `pad_model`
- `usb_far_end`
- `unread_protocols`
- `return_loss`
- `generator_de_emphasis`
- `channel_minimum`

My break 6 deleted `return_loss` and no test fails. The lead asked for the limits to sit where a test holds them. Half of them do not.

**10. Smaller points.**
- **Wrong section cited.** `PCIE_RX.separate_clock` (line 329), new this round, cites "8.3.5.3" for the second-order clock recovery with damping 0.707. The `CDR_CORNER_MHZ` comment (line 351) cites the same. On the specification's text (p1338-1339), the corners and both behavioural transfer functions are in 8.3.5.5, as VRP's finding cites. 8.3.5.3 is "Independent Refclk Measurement and Post Processing". The figures themselves are right.
- **`rates.5g0` does not add up to its own total.**
  - `incoming` is USB's stimulus (0.2 UI, "confirmed").
  - `used_ui`, `left_ui` and `random_total_ui_at_ber` are PCI Express's (0.9539, 0.0461, 0.2775).
  - So 0.2 + 0.2356 + 0.2775 = 0.7131, not 0.9539.
  - SB4 says why (test_p0a line 389) and puts a note on it, but the record still puts a "confirmed" standing beside an assumed margin.
- **Keys that read the not-data-dependent sum but are not on `INFERENCE_KEYS`.** Found by perturbation: `protocol_tx_limits.checks` and `protocol_tx_limits.usb_against_ours`. The checks carry the inference in their own `rests_on_inference` words (DD_INFERENCE), and USB is reported both ways, so neither is unmarked. But "Every key that reads the sum" (comment at lines 341-343) is true only of F1 and F3 pass lines.
- **PLAN.md line numbers.** SB4's new words for "lines 617 to 622" start at the sentence that is on line 616 in `tree\PLAN.md`.

## My list of limits beside the file's and the report's

I wrote `work\my-limits.md` (25 items) before reading `LIMITS`, the "about" words or SB4's "Limits" section. "File" below is `limits_of_this_budget` plus the words beside the lines. "Report" is SB4's 20.

| # | My limit | File | Report |
|---|---|---|---|
| L1 | Reading (i) at 5.0 GT/s is inference | stated (`stressed_eye_5g`, RX_ST_INFERENCE) | 3 |
| L2 | 75 ps residual inside or beside; loop assumed first order at 2 MHz, residual a sinusoid | stated (`ssc_residual`, ssc note) | 4 |
| L3 | No loop bandwidth line | stated (`loop_unknown`) | 13 |
| L4 | De-emphasis shift is inference | stated | 2 |
| L5 | Behavioural clock recovery and package for the eye at TP2, at 2.5 and 5.0 | **missing** (5.0 clock only; finding 3) | 5, claimed in file |
| L6 | Pins or pad; pad model assumed | stated | 10, 11 |
| L7 | No channel ISI or equaliser | stated (`channel_isi`) | 12 |
| L8 | USB connector and far end not checkable; USB's 1e-10 random applied at 1e-12 | stated (`usb_far_end`, incoming source) | 14 |
| L9 | Allotments unmeasured | stated | 1 |
| L10 | Adjacent-edge 0.5 ps; the stage line goes negative at 1 ps | stated | 8 |
| L11 | Common clock only | stated | 15 |
| L12 | One lane: crosstalk and lane skew | stated | 9 |
| L13 | Supply-tone stimulus assumed; blind spots (finding 6) | assumed record only; **blind spots not stated** | none |
| L14 | Edge band conservative; non-static part has no figure | stated | 7 |
| L15 | Table 8-15's "<" as a minimum | stated | 20 |
| L16 | 150 mVpp is applied at the sampler's inputs, but the specification places it at the pins (TP2); the receive front end between them is not worked out | **not stated** | none |
| L17 | No test duration; 1e-12 assumed for the 2.5 and 5.0 widths | duration stated; **the 1e-12 assumption at 2.5 not stated** | 17 |
| L18 | 2.5 GT/s closure "confirmed" while its error ratio, clock and 33 kHz tone are unstated | **not stated** (finding 5) | none |
| L19 | Unread protocols; stand-in | stated | 16 |
| L20 | Spread slope at 5 Gb/s unknown | stated (SPREAD note) | none |
| L21 | Far end's spectrum, PLL and reference-clock share | stated (loop question) | 13 |
| L22 | The receive sum assumes the sampler fully rejects the common-mode tone | **not stated** (only F2's line) | none |
| L23 | Gaussian tails; random parts in root-sum-square assume independence | tails stated; independence not stated | 6 |
| L24 | Reference clock and PLL recorded, not held | stated (PCIE_OTHER) | none |
| L25 | Channel change with temperature and humidity (p1369) | **not stated** | none |

The file's limits that were not on my list: return loss and the generator's de-emphasis. Both are borne out by RP and VRP2 (answer 4: "Not given: the generator's de-emphasis level").

Every limit the file states is borne out by the sources. I checked "three of the four limits at 5 Gb/s", "Q = 7.03" and "SATA's 0.52".

Summary: 6 limits are missing (L5, L13's blind spots, L16, L18, L22, L25), plus 2 partial (L17, L23). One of the missing ones (L5) is claimed by the report to be in the file.

I also compared before and tree sentence by sentence (`sentdiff.py`). No stated limit was dropped without a replacement. What went is the placeholder words, "not applied" (superseded) and the neighbouring-lane stimulus (replaced by "holds nothing about crosstalk").

## The eight points

**1. Figures read this round (read against the readers; 18 checked, 2 differ).**
- Agree:
  - Stressed eyes: 175 mVpp / 0.40 UI at 2.5 GT/s; 100 mVpp / 0.32 UI / 3.4 ps at 5.0 GT/s.
  - Channel: 130 / 0.35 and 85 / 0.30, at the die pad after the reference package, at 1e-12.
  - 120 MHz; off during calibration and on for the test (note 8, on the width and height rows).
  - 75 ps at 33 kHz, note 11, common clock.
  - 66.51 ps TTX-UTJ-SRIS; second order, damping 0.707, the same corners.
  - Corners 1.5 and 5.0 MHz.
- Differ: the tone's 150 mVpp (finding 1); the section cited (finding 10).
- Standing: the "<" is now "assumed", and RX_ST_INFERENCE is "assumed". The 2.5 GT/s closure's "confirmed" is overstated (finding 5). The 100 mVpp tone carries "confirmed".

**2. Sums (my own arithmetic, `mysums.py`, Q = 7.034484; pad loss from `spec/pad.py` as given). About 100 figures checked; 99 agree with both `targets.json` and SB4's report.**
- Receive side:

  | Sum | Used | Left |
  |---|---|---|
  | Receiver's own bounded parts, 2.5 GT/s (D=2) | 0.197813 | — |
  | Receiver's own bounded parts, 5 GT/s (D=1) | 0.235625 | — |
  | PCI Express 2.5 | 0.93850 | 0.06150 |
  | PCI Express 5, reading (i) | 0.95394 | 0.04606 |
  | PCI Express 5, reading (ii) | 1.05631 | −0.05631 |
  | PCI Express 5, reading (iii) | 1.19311 | −0.19311 |
  | USB 5 | 0.65647 | 0.34353 |

  - Reading (i)'s incoming bounded closure is 0.44083.
  - The ideal receiver's eye under (iii) is 0.08083.
  - PCI Express sets `left_ui` at both 2.5 and 5.
- Tracking that reading (ii) would need: 0.02369.
- The residual is the one that differs (finding 2).
- Transmit side:
  - Bands: 0.055 and 0.070.
  - Six checks with their rooms; leaves; binds; stage lines 0.05431 and 0.01241.
  - Band-static checks, for example pulse-width total 0.97241 against 0.9.
  - Ring 0.56863 / 0.85294 ps; sensitivity 0.01945 and −0.00517.
  - 2.5 GT/s pulse-width reading 0.92621 against 0.875.
  - All 12 shift-counted cases. Fail counts at 5 Gb/s: pulse-width total 8 of 8, pulse-width deterministic 7 of 8, total 4 of 8, deterministic 0. At 2.5 Gb/s nothing fails. These match the head sentence.
  - USB at 3.5 dB: 0.72222 / 0.84532; at 4.0 dB, worst loss 0.03074, min pulse total 0.84167.
  - Loop question: 0.28559 and 0.375 at 5; 0.22097 and 0.25 at 2.5.
  - Own link: 0.58932 used at 5 and 0.52918 at 2.5; 0.57932 without the stage's 0.010.

**3. Right sums.**
- Reading (i) is the budget's own method applied consistently: USB's stimulus is also bounded plus a root-sum-square random part. It is marked on the PCI Express entry and its reading.
- The 2.5 GT/s "confirmed": finding 5.
- Applied to PCI Express from higher rates: reading (i)'s "3.4 ps inside" rests on the 8.0 GT/s note 6 pattern (RP2), and it is marked as inference. Using the 1.5 and 5.0 MHz corners for the receiver's eye is marked at 5.0 only (findings 3 and 5).
- The stage's line: finding 6. The simulated line: finding 7.

**4. The inference's mark.**
- I perturbed the stage's allotment and all six PCI Express limits, one at a time, over every leaf of `targets.json` (`perturb.py`).
- Every F1 and F3 key that moves is on `INFERENCE_KEYS`, except the allotment itself and `ring_adjacent_edge_note`. The note has no rests_on and the test excludes notes.
- Outside the pass lines: finding 10.
- Every listed key carries the mark. The first test cannot fail on the words (finding 8). The second does catch a key taken off the list (my break 7).

**5. Tests.**
- `test_budget.py`: "Ran 65 tests in 10.560s", `OK`. `test_p0a.py`: "Ran 67 tests", `OK (skipped=1)`.
- SB4's table of VSB3's breaks: all six rows match the tests' code.
- Tight boundaries: leaves-takes-all ±1e-4 ps, the 2.5 GT/s total ±0.001 ps, the simulated line 0.9 / 0.8999, and the swing ±1e-6 against 1e-13 are as stated. The receive refusal is not (finding 4).
- My 14 breaks (`breaks.py`):

  | Break | Test that fails |
  |---|---|
  | 1 Reading (i) at Q, not 2Q | the build refuses; every test errors |
  | 2 left set by the largest sum | `…does_not_close_names_the_protocol`, `test_the_receive_side_per_protocol` |
  | 3 receive refusal at 0.005 | **none** |
  | 4 ideal eye at Q | `test_the_receive_side_per_protocol` |
  | 5 reading (ii)'s tracking read off (iii) | `test_the_receive_side_per_protocol` |
  | 6 `return_loss` limit deleted | **none** |
  | 7 `band_static` off the list | `test_a_key_that_reads_the_not_data_dependent_sum_is_on_the_list` |
  | 8 2.5 GT/s pulse reading's divisor | `test_the_band_static_part_and_the_2g5_pulse_width_reading` |
  | 9 2.5 eye height 150 | `test_the_common_mode_tone_is_a_line_for_the_sampler` |
  | 10 USB window top 4.5 dB | setUpClass and five sampler tests (the build fails) |
  | 11 SRIS figure 65.51 | `test_the_receive_side_per_protocol` |
  | 12 residual tone 30 kHz | `test_the_receive_side_per_protocol` |
  | 13 the "<" standing "confirmed" | `test_the_receive_side_per_protocol` |
  | 14 Rj 3.4 to 3.0 | two receive tests |

- 12 of 14 are caught. Two tests hold planted-looking values: 100 mVpp and 0.00609.

**6. What must not have moved.**
- `gates/run --hash` gives M `e52a24da…`, A `84f3df39…`, X `4bea78c8…`, D `3e2c50a3…`. Each equals `gates/parcels.json` and the report.
- `--check`: "matches".
- `pad.py` is byte-identical to `before\`.
- Leaf by leaf, before against tree:
  - 47 removed, 355 added, 39 changed.
  - Every changed number is named:
    - the own link, +0.010;
    - 2g5 0.52 → 0.60;
    - 5g0 left 0.3435 → 0.0461;
    - 5g0 random 0.2208 → 0.2775.
  - Gate A's rests_on and its `spice_within_percent_by_kit` (20.0) went and its new keys came. That is the seam-5 merge, inside the A hash.
- Nothing unnamed moved.

**7. Text.**
- SB4's report against the tree: every table figure matches except:
  - A4's 0.0062 (the tree has 0.0061 / 0.00609);
  - A5's "150 mVpp" (the tree has 100);
  - limit 5 "in the file" (it is not);
  - the "0.0460 accepted" boundary (the tree accepts 0.0400).
- The 25-line harness table was not run.
- PLAN.md words:
  - The F2 row says 150. That is right on the readers and contradicts the tree.
  - The 617 reference is off by one.
  - "0.40 UI at 2.5 GT/s, confirmed" carries finding 5's overstatement into the plan.
  - The D14 figures match PCIE_OTHER.
- No note in `budget.py` quotes more than a short phrase. I met no text addressed to an agent.

**8. Other.** Findings 7 and 10.

## Not checked

- Commits, branch and ledger (no git history in the copy).
- The refusal harness (not run).
- `pad.py`'s solver (used as given).
- USB's text (I relied on RU and VRU).
- Whether the 40-UI compliance-pattern length holds at 2.5 GT/s (I took it from the budget's own note). Finding 6 rests on it.

From the specification's text I read only the 8.3.5.3 to 8.3.5.5 headings and paragraphs (p1338-1339), to settle the section number.

What I computed myself is in `mysums.py` and `perturb.py`. What I ran is the tests, the hashes, `--check`, the leaf comparisons and the 14 breaks. Everything else here I only read.
