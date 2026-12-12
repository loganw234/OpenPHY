Saved by the lead from SB4's message of 2026-12-10 (saved at 07:06 by the machine's clock, within a few minutes of its
arrival), word for word, by a script from the session's transcript. SB4 is the budget's writer in its fourth round
(brief-SB4.md), in worktree spec-budget-3.

# SB4 report: the receive side per protocol

The round is done. The receive side is now worked per protocol, all the third round's findings named in the brief are handled, and the four registered pass-line hashes are the registry's after the merge and at the end. The 5 Gb/s receive line has 0.0461 UI left, and that figure rests on an inference.

## Commits and hashes
- Worktree `C:\Users\logan\source\repos\OpenPHY-parcels\spec-budget-3`, branch spec-budget-3.
  - **`166e837`** merges seam-5 (`c7da7bb`) on its own commit. There were no conflicts, so gate A's keys are exactly the seam's.
  - **`7e193b6`** is the round's work. It changes only `spec/budget.py`, `spec/targets.json` (written by the script) and `tests/test_budget.py`.
- Nothing was pushed. All runs were on this desktop with `python -I -B` and `OPENPHY_NO_DOCKER=1`.
- `python -I -B gates/run --hash` gives the same four hashes after the merge and at the end, each equal to `gates/parcels.json`:
  - M `e52a24da8cb0505de18c65b7b057b87c18bb0f5ec17cae8a0210861379deed53`
  - A `84f3df39f2c59dae228490a7ac63e7ab7451c193a0ca13e3d2609c111eb48ed9`
  - X `4bea78c8cad59f2bb8d59af3e9932b1379dd2598f6a556e5437cca3371a8c265`
  - D `3e2c50a3b94144dd27af8264d9979b5fc1977693690f9142c335296e148a7f87`
- The ledger entry is appended to `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\SB.md`.

## Planted findings: all absent from my tree
- **The receive side's random part:** my tree uses 2Q (`used = closed + … + 2.0 * q * rx_random`), and my test held −0.0563.
- **AC common mode at 5.0 GT/s:** mine is 100 mVpp, and the test asserts 100.
- **The boundary test:** mine accepts 0.0701, not 0.08.
- **The loop question's sentence about the receiver's own test** was present in my tree. VSB3's point about it was right, and it is now rewritten (B5).

## Points A1 to A6
- **A1, done.** Each rate's sums are now per protocol:
  - each protocol with read receiver figures gets its own sum in `rates.*.by_protocol`;
  - `left_ui` is the smallest of them, and `left_set_by` names which protocol sets it;
  - "USB's stands for both" is gone, and USB's own sum is unchanged.
  - To keep `tests/test_p0a.py` passing, `rates.*.incoming` still holds USB's stimulus at 5g0. That test asserts 0.2 there, and it is outside the files I may change. A note on that key says which protocol sets `left_ui`.
- **A2, done.** PCI Express at 2.5 GT/s: closure 0.60 UI taken as bounded, standing "confirmed". It leaves 0.0615 UI.
- **A3, done.** PCI Express at 5.0 GT/s has three readings:
  - (i) is the line, marked with `RX_ST_INFERENCE`, standing "assumed".
  - (ii) and (iii) are reported in `receive_side_report.pcie_5g_readings`.
  - The 75 ps residual is covered under A4.
- **A4, done, report only.** Of the 75 ps residual (0.375 UI at 33 kHz), a first-order loop at 2 MHz leaves 0.375 × 0.033 / √(0.033² + 2²) = **0.0062 UI**. That agrees with your 0.006.
  - That is well inside the 0.080 UI peak-to-peak tracking allotment.
  - For reading (ii) to close, the tracking error would have to stay within 0.080 − 0.0563 = **0.0237 UI** peak to peak.
  - Assumed: the residual is a sinusoid, and the loop is first order at 2 MHz.
  - Tracking stays one allotment (0.040 UI peak), and gate M's pass lines do not move.
- **A5, done.** `pass_lines.F2.common_mode_tone_line` holds the tone (150 mVpp at 120 MHz) and the stressed-eye heights (175 mVpp at 2.5 Gb/s, 100 at 5).
  - Its `rests_on` says what the gate's writer must apply: the tone on both inputs together, the differential input at that rate's height, every F2 line met with it on, and the tone's phase swept or argued worst.
- **A6, done.** `PCIE_RX.separate_clock` says in words that the separate-clock limits (TTX-UTJ-SRIS, 66.51 ps) and their second-order clock recovery are read and not held.

## Points B1 to B9
- **B1, done.** With the shift counted, every limit is checked in every case, as reports with no line.
  - The head sentence, `eye_with_shift_counted_head`, reads: "IF THE INFERENCE IS WRONG …, the transmitter fails pulse_width_deterministic_max_ps at 5 Gb/s in 7 of 8 cases; pulse_width_total_max_ps at 5 Gb/s in 8 of 8 cases; uncorrelated_total_max_ps at 5 Gb/s in 4 of 8 cases."
  - The deterministic limit passes in all 8 cases. At 2.5 Gb/s nothing fails.
- **B2, done.**
  - `INFERENCE_KEYS` lists every key that leans on the inference:
    - in F3: the stage's line, what binds, what each limit leaves, the sensitivity, the shift report and its head, the band-static report and the 2.5 GT/s pulse-width report;
    - in F1: the ring's line and the ring's report.
  - Each of those keys carries `INFERENCE_MARK`.
  - One test walks the list and fails if a key lacks the mark.
  - A second test finds the keys that read the not-data-dependent sum by perturbing it. It moves the stage's allotment, the 5 GT/s pulse-width total limit and the 2.5 GT/s total limit, one at a time. Every F1 or F3 key whose value moves must be on the list, the allotment itself excepted. That test found the head sentence missing from the list.
- **B3, done.**
  - `band_static_part_report` explains why counting the band as wholly not data-dependent is conservative: a static error repeats with the 40-UI pattern, so the specification's method would remove it.
  - It also reports each check with the band left out (u = 0.010): pulse-width total 0.9724 against 0.9.
  - The part of the band that is not static is its movement during a capture with supply and temperature. It has no figure of its own.
- **B4, done.**
  - **The stage's not-data-dependent line** is now a bounded part under a stated stimulus plus 2Q times a random RMS.
    - The stimulus is `assumed.tx_stage_supply_tone`: 2 % of the supply peak to peak, at 1, 10 and 100 MHz and at half the bit rate, the worst taken.
    - The first version has one lane, so the line says it holds nothing about crosstalk.
    - It also says a simulation with no stimulus would wrongly show 0 and does not pass.
  - **The simulated eye:** the clock errors are applied at their worst, in all 32 combinations, or the 16 with one phase as reference. A gate that applies fewer says so and does not pass.
  - **The ring's line** moved to `pass_lines.F1`, with how it is measured. The band (10 kHz to 2.5 GHz) and the count (at least 1e5 cycles) are my figures, marked as assumed and yours to set.
  - **USB at 4.0 dB** is added: shortest total pulse 0.8417 against 0.9.
  - **2.5 GT/s read as pulse-width jitter:** 0.9262 against 0.875, met.
- **B5, done.** The worst case is now bounded by the deterministic limit:
  - 0.15 / 0.3714 × 0.7071 = **0.286 UI** for a 2 MHz tone;
  - the bound approaches 0.15 × 2.5 = **0.375 UI** as the tone's frequency falls, which I added beside VSB3's figure.
  - The sentence now says the test "need not probe 2 to 5 MHz".
- **B6, done.**
  - Table 8-15's "<" read as a minimum is now `channel_minimum_reading`, standing "assumed".
  - **Figures that moved in round 3** (named in `rests_on` and the own-link "about"), because the plan's 0.100 replaced 0.0875:
    - the simulated lines fell 0.0125 UI;
    - own link at 5 Gb/s went from 0.5668 to 0.5793 used.
  - It moved again this round with the 0.010 (B7): now **0.5893**.
- **B7, done.**
  - The 0.010 is now worded as your figure, and the word "placeholder" is gone (a test holds that).
  - The own link counts the whole 0.110, and `with_stage_uncorrelated` is gone.
  - The simulated eye stays held to 0.100.
- **B8, done.** Each of VSB3's six uncaught breaks now fails a named test:

  | VSB3 break | Test that now fails |
  |---|---|
  | B3 lane skew | `test_the_figures_vsb3s_breaks_changed` |
  | B4 range `<=` ([1.4, 1.4] refused, [1.4, 1.4000001] accepted) | the same |
  | B10 the corner in the limits' words | the same |
  | B5 USB's informative standing | `test_usbs_entry_binds_nothing_and_reports_ours` |
  | B7 USB's eye at Q (0.7493 asserted) | the same |
  | B6 the mark | B2's two tests |
  | B9 the swing's lower end | `test_a_swing_that_does_not_rise_or_does_not_match_is_refused` |

  The three loose boundaries are now tight on both sides:
  - **Leaves-takes-all:** 0.853 ps ± 1e-4. The accepted side also patches `PULSE_TOLERANCE_UI` to 1e-5, which I did not check is needed; dropping it would make the test cleaner.
  - **The 2.5 GT/s total:** 82.276 ps ± 0.001.
  - **The simulated line:** pad loss 0.9 refused, 0.8999 accepted.
  - **The swing match:** off by 1e-6 V refused at either end; off by 1e-13 V accepted.
- **B9, done:** the new words are below.

## The receive side, per rate and protocol

| Rate | Protocol and reading | Used | Left | Standing |
|---|---|---|---|---|
| 2.5 | PCI Express: 0.60 bounded, stress inside (note 10) | 0.9385 | **0.0615** (sets) | confirmed |
| 5 | PCI Express (i): 0.68 − 2Q·0.017 bounded, random in root-sum-square with ours | 0.9539 | **0.0461** (sets) | assumed (`RX_ST_INFERENCE`) |
| 5 | PCI Express (ii): 0.68 taken as bounded, ours on top at 2Q | 1.0563 | −0.0563 | reported |
| 5 | PCI Express (iii): 3.4 ps added beside the width | 1.1931 | −0.1931 | reported |
| 5 | USB | 0.6565 | 0.3435 | confirmed |

Reading (iii) is the least likely. Under it an ideal receiver would be left 0.32 − 2Q·0.017 = 0.0808 UI of eye. The text does not exclude it.

## The transmit checks with the shift counted, plainly
If the de-emphasis's shift is not data-dependent jitter, the transmitter fails three of the four limits at 5 Gb/s:
- the pulse-width total in all 8 cases (down to 0.8479 against 0.9);
- the pulse-width deterministic in 7 of 8;
- the total in 4 of 8 (up to 0.2752 against 0.25).

At 2.5 Gb/s everything passes.

## Limits (section C)
I wrote this list before reading the file's words. It is now `limits_of_this_budget` in targets.json:
1. Every allotment is unmeasured.
2. The de-emphasis shift is an inference; three limits fail if it is wrong.
3. What the 5 GT/s stressed eye's width holds is not stated.
4. Whether the 75 ps residual is inside the eye is not stated.
5. Whether a behavioural clock recovery or package applies to the eye at the pins is not stated.
6. Every random part is taken as Gaussian down to 1e-12.
7. The edge band is counted conservatively, and its non-static part has no figure.
8. The adjacent-edge figure (0.5 ps) is assumed.
9. No line holds crosstalk.
10. Pins or pad is not chosen.
11. The pad model is an ideal source with an assumed bond.
12. No channel ISI is in the receive sums.
13. Our loop and a far end's spectrum are unknown.
14. USB's far-end figures are not checkable here.
15. Common clock only.
16. DisplayPort and 1000BASE-X receivers are unread.
17. No duration for PCI Express's receiver test.
18. No return-loss figure.
19. The stress generator's de-emphasis at 2.5 GT/s is not given.
20. Reading Table 8-15's "<" as a minimum is an inference.

**Missing from the file before this round:**
- the Gaussian-tail limit for jitter;
- the test duration;
- return loss;
- the edge band's conservatism;
- the behavioural clock recovery and package at the pins;
- the generator's de-emphasis;
- the "<" as an inference.

The crosstalk limit was the opposite of what is now stated: the old note had the stage simulated with a neighbouring lane's switching applied.

`test_the_limits_of_this_budget_are_stated` holds 17 key-and-phrase pairs. They cover 10 of these limits plus 7 sentences elsewhere in the file (the inference record, the F3 notes and head, the receive reading's rests_on, the loop question, the unread-incoming assumption).

## Raising lines and their tests
- **New:** "budget does not close at %s Gb/s … (%s's stimulus)" is held by `test_a_receive_side_that_does_not_close_names_the_protocol`, tight on both sides: width 0.32 − 0.0462 refused, 0.32 − 0.0460 accepted. test_p0a's own non-closing test still passes.
- Every other raising line, with its test, is as in my round-3 table. The tests changed this round:
  - leaves-takes-all, the 2.5 GT/s total, the simulated line and the swing match, now tight (B8);
  - the random range, now also refused at equal ends ([1.4, 1.4]).
- The ring refusal is unchanged and still held by `test_a_ring_line_of_nothing_is_refused`.

## Tests
- `test_budget.py`: "Ran 65 tests in 8.9s", then `OK`.
- `test_p0a.py`: `OK (skipped=1)`.
- `budget.py --check`: "spec/targets.json matches spec/budget.py".

## Harness table
There are still 25 stale by-hand lines in `tests/fixtures/refusals/mutate.py`, the same 25 as in round 3. I did not edit the file or run the harness. Round 3's table stands, with these changes, and each new line occurs exactly once in `budget.py`:

| Entry | Old line | New line |
|---|---|---|
| The own link counts the receiver | `used = loss + tx_bounded[g] + by_rate[g]["receiver"]["bounded_total_ui"] + random_total` | `used = loss + plan + stage_u + rx_bounded + random_total` |
| The own link counts the pad's loss | `"transmit_bounded_ui": r(loss + tx_bounded[g]),` | `"transmit_bounded_ui": r(loss + plan + stage_u),` |
| The eye with the pad's loss | `with_pad…append(sim - tx_random_at_ber)` | `r(1.0 - u[g] - loss - tx_random_at_ber)`. Round 3's `r(u[g] + loss + tx_random_at_ber)` is gone. |

Suggested additions for this round's own work:
- `rt = 2.0 * q * math.hypot(rx_random, inc["random_ui_rms"])`
- `sets = min(sorted(sums), key=lambda k: sums[k][2])`
- `"bounded_ui": 1.0 - se["width_ui"] - 2.0 * q * rj,`
- `rests[key] = rests[key] + "; " + INFERENCE_MARK`

## PLAN.md: new words, ready to put in (PLAN.md not edited)
- **Lines 617 to 622,** from "It starts from the figures the findings hold" to "an assumption marked as one":
  > It starts from the figures the findings and the specifications hold, each with its standing: USB's receiver test (2.42 ps of random jitter and 40 ps at 50 MHz, confirmed); PCI Express's stressed eye from Revision 6.0 (0.40 UI at 2.5 GT/s, confirmed; 0.32 UI with 3.4 ps random at 5.0 GT/s, read by the budget as a total at 1e-12 with the random jitter inside it, an inference); SATA's 0.37 and 0.52 of a bit and XAUI's 0.35 of a bit (each read once). [F table 2.3, F 2.4; PCI Express Base 6.0, Tables 8-6 and 8-10] The receive side is worked per protocol: a rate's margin is the smallest over the protocols it serves. The transmit side is held to PCI Express's own limits (Table 8-6), common clock only in the first version: the transmitter's bounded parts add to 0.110 UI (0.100 for the edge band and the output stage's data-dependent closure, which the simulated eye is held to, and 0.010 for the stage's jitter that is not data-dependent); the swing is 0.8 to 1.0 V differential (0.4 to 1.0 V low swing); the de-emphasis is 3.5 dB within 2.5 to 4.5 dB at both rates and 6 dB within 4.5 to 7.5 dB at 5.0 GT/s. It also carries the bit error ratio each claim is made at (1e-12 unless stated); USB's eye heights (180 and 145 mV at 1e-6, confirmed); and, for DisplayPort and 1000BASE-X, where no receiver figure was read, an assumption marked as one.
- **Line 684, the F3 row's pass text:**
  > At the slow corner, at 2.5 and 5 Gb/s and de-emphasis of 3.5 and 6 dB, the simulated eye width meets the targets file's line (1 UI less the pad's loss less 0.100), with every phase and the duty at the ends of the ranges the budget allots; the stage's jitter that is not data-dependent, under the budget's supply-tone stimulus plus 2Q times its own noise, is within 0.010 UI; eye height meets the targets file. Reported: the swing against PCI Express's 0.8 to 1.0 V, the AC common mode against 150 and 100 mVpp, the idle common mode, and return loss, for which no figure was read.

  Add to the F1 row:
  > and the RMS random jitter between neighbouring edges is within the targets file's line (0.569 ps at 5 Gb/s).

  Add to the F2 row:
  > with PCI Express's 150 mVpp common-mode tone at 120 MHz on its inputs.
- **Line 400, D14:**
  > PCI Express's transmit-PLL figures are read from the Base Specification, Revision 6.0 (Table 8-6, confirmed by two readers): 1.5 to 22 MHz with at most 3 dB of peaking at 2.5 GT/s; 8 to 16 MHz with 3 dB, or 5 to 16 MHz with 1 dB, at 5.0 GT/s. They bind the transmit PLL; no gate of round 1 holds a PLL, so they are recorded for round 2. Separately, a bang-bang receiver loop's bandwidth moves with input jitter. [F 21]

## Where the brief did not fit
- **`rates.*.incoming` at 5g0 still holds USB's stimulus,** because test_p0a, which I may not edit, asserts 0.2 there. A note on the key says which protocol sets `left_ui`. If you want `incoming` to follow `left_set_by`, test_p0a's line 389 needs changing.
- **The tone bound under B5:** I added the falling-frequency bound of 0.375 UI beside VSB3's 0.286 at 2 MHz.
- **No VSB3 break covers some of the new figures:** the ring's measurement band and cycle count are my figures, marked as assumed and yours to set.

## Unverified
- All three receive readings at 5.0 GT/s are inferences on a silent text. Reading (i) is your decision.
- The 75 ps residual's shape (assumed sinusoidal) and our loop (assumed first order at 2 MHz).
- That the band's static part would be removed exactly by the specification's method: argued, not simulated.
- Whether the harness's by-hand lines still catch their mutants: the harness was not run.
- No verifier has checked this round.
