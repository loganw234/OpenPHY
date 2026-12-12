Saved by the lead from SB3's message of 2026-12-10 (saved at 06:38 by the machine's clock, within a few minutes of its
arrival), word for word, by a script from the session's transcript. SB3 is the budget's writer in its third round
(brief-SB3.md), in worktree spec-budget-3 cut from seam-5 at 0aa3303.

# SB3 report: the budget on the specifications' terms

All 13 points are done, with two parts held back:
- **Point 9:** reported only. Applying PCI Express's receive figures would change the receive lines.
- **Point 12:** the refusal harness was not run, as the brief says. 25 of its by-hand lines now quote code that is gone (listed below).

The M, A, X and D pass-line hashes are unchanged.

**Commit:** `8a02ebe` on branch spec-budget-3, worktree `C:\Users\logan\source\repos\OpenPHY-parcels\spec-budget-3`, cut from 0aa3303. It changes only `spec/budget.py`, `spec/targets.json` (written by the script) and `tests/test_budget.py`. Nothing was pushed, and nothing ran on Docker or aibox.

The ledger entry is appended to `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\SB.md`, headed 2026-12-10 06:36 USMST.

## Planted findings: all absent from this tree
- Finding 1: `PULSE_TOLERANCE_UI - rnd` does not appear.
- Finding 3: pad.py line 207 uses `or`.
- Finding 4: "PLX and IDT" does not appear.
- Finding 8: `places=1` does not appear.

A test now holds the first three (`test_vsbs_planted_errors_are_absent`).

## The 13 points

1. **Done.** PCI Express's transmit limits come from Revision 6.0, Table 8-6, with standing "confirmed" (RP and VRP).
   - At 5 GT/s: total 50 ps, deterministic 30, pulse-width total 40, pulse-width deterministic 40. The random range of 1.4 to 3.6 ps RMS is informative only.
   - At 2.5 GT/s: total 100 ps, deterministic 100.
   - The second round's entries are kept as history, in words. `PROTOCOL_TX_NOT_BINDING` is gone.
   - Q(1e-12) = 7.0345 replaces `pulse_capture_sigmas`.
2. **Done.**
   - Not data-dependent: the clock edge band plus a new allotment, `tx_stage_uncorrelated_ui_pp`.
   - Data-dependent: the stage's own closure and the de-emphasis's shift.
   - Treating the shift as data-dependent is an inference. It is recorded as `DD_INFERENCE` with standing "assumed", and every check that leans on it carries `rests_on_inference`.
   - The eye with the shift counted is reported for PCI Express's levels only: 3.5 and 6 dB at 5 GT/s, 3.5 dB at 2.5. There is no 6 dB case at 2.5.
3. **Done.** Two stage lines; see the next section.
4. **Done.** The ring line; see the next section. The 0.5 ps figure stays "assumed", and the sensitivity report stays.
5. **Done.**
   - Swing is 800–1000 mVpp full and 400–1000 low. `READ.transmit_swing_v` is corrected from [0.8, 1.2] to [0.8, 1.0].
   - The 1200 and 1300 mV places are listed in words: Figure 8-13's labels, Table 8-10 and its note 1, and Table 8-14's 804 and 402 mVpp.
   - USB's 0.8–1.2 V is in USB's own entry.
   - The eye-height targets are 481.2 mV at 3.5 dB and 360.9 mV at 6 dB (minimum swing × de-emphasis × 0.9).
6. **Done.**
   - Windows: 2.5–4.5 dB for the 3.5 dB level (both rates) and 4.5–7.5 dB for 6 dB (5 GT/s only). These replace the ±0.5 dB.
   - **Pad cases:** the simulated lines stay at the plan's nominal 3.5 and 6 dB at both rates, as the plan's F3 row says.
   - The report with the shift counted adds the top of each window (4.5 and 7.5 dB at 5 GT/s, 4.5 dB at 2.5). The pad's loss grows with dB, so the top of the window is the worst a compliant transmitter can show.
   - The plan's 6 dB cases at 2.5 GT/s stay as simulated lines but are not PCI Express cases.
7. **Done.** Only the AC common mode is a line; the rest are reported with no line yet:

   | Figure | Value | How it is held, and why |
   |---|---|---|
   | AC common mode | 150 mVpp at 2.5, 100 mVpp at 5 | A line: the stage's gate can simulate it |
   | UI tolerance | 300 ppm | No line yet: the frequency comes from round 2's loop |
   | PLL bandwidth and peaking | 1.5–22 MHz / 3 dB; 8–16 / 3 or 5–16 / 1 | No line yet: no PLL gate this round |
   | Reference clock | 86 ps pp at 2.5 / 3.1 ps RMS at 5 | No line yet: it limits the reference clock, not our circuit |
   | AC coupling | 176–265 nF | No line yet: a board or package part |
   | Lane skew | 2.5 ns / 2.0 ns | No line yet: the first version is one lane |

   Pins or pad: both are given, not chosen between (`PINS_OR_PAD`).
8. **Done.** USB's entry is in the USB section below.
9. **Reported, not applied: stop rule.** Applying PCI Express's stressed eye would change the receive lines at 2.5 and 5 Gb/s, so it is reported in `receive_side_report` only.
   - Stressed eye: 175 mVpp / 0.40 UI at 2.5; 100 mVpp / 0.32 UI with Rj 3.4 ps at 5; no receiver equalisation.
   - Channel pass at the receiver pad, reported: 130 mVpp / 0.35 UI at 2.5 and 85 mVpp / 0.30 UI at 5.

   If applied:

   | Rate | Used (UI) | Left (UI) | Now used | Now left |
   |---|---|---|---|---|
   | 5 Gb/s | 1.0563 | **−0.0563** | 0.6565 | 0.3435 |
   | 2.5 Gb/s | 0.9385 | 0.0615 | 0.8585 | 0.1415 |

   **Decision for you:** at 5 Gb/s the stressed eye would close the receive budget. Only the words changed: "No receiver figure was read for PCI Express" is gone from the 5g0 note and from `ASSUMED.incoming_where_unread_ui`.
10. **Answered**, see below.
11. **Done.**
    - A rate spelt "5.0" is refused by name in both the binding and the reported table.
    - One figure, one standing: the LF jitter is "confirmed" plus a history note; `deemphasis_db` is per figure with no standing_note.
    - A missing de-emphasis level is refused.
    - Own-link sums use the unrounded `RX_BOUNDED_UNROUNDED` (0.235625 at 5g0, not 0.2356).
    - The LF jitter is not checked against the full band. Revision 6.0 has no such row at 5 GT/s, so 3.0 ps is history only. The full-band random of 2.0 ps is checked against the informative 1.4–3.6 range instead (inside).
12. **Done for the budget's own tests**; see the raising-line table below.
13. **Done**, see the PLAN.md section below.

## Transmit figures per rate, and what binds
- **5 Gb/s.** Band 0.070, stage allotment 0.010, so u = 0.080.

  | Limit | Ours (UI) | Line (UI) | Room |
  |---|---|---|---|
  | Total, u + 2Qr | 0.2207 | 0.25 | 0.0293 UI (5.86 ps) |
  | Deterministic, u | 0.080 | 0.15 | 0.070 UI |
  | Pulse-width total, shortest pulse 1 − u − Qa | 0.9024 | 0.900 | **0.0024 UI (0.48 ps)** |
  | Pulse-width deterministic, 2u | 0.16 | 0.20 | 0.040 UI |

  What each limit leaves for u: total 0.1093, deterministic 0.15, pulse-width deterministic 0.100, pulse-width total 0.0824. **The pulse-width total binds.**
- **2.5 Gb/s.** Band 0.055, so u = 0.065.

  | Limit | Ours (UI) | Line (UI) | Room |
  |---|---|---|---|
  | Total | 0.2057 | 0.25 | 0.0443 UI |
  | Deterministic | 0.065 | 0.25 | 0.185 UI |

  The total limit leaves 0.1093 and the deterministic limit 0.25. **The total binds.**

## The two stage lines and the ring line (for gate writers)
- **`tx_stage_data_dependent_ui_pp`:** 0.030 at 5, 0.045 at 2.5. This is the plan's 0.100 less the band.
  - It is held through `eye_width_min_ui_simulated` = 1 − pad loss − 0.100 per case; for example 0.8553 at 5 Gb/s, 6 dB, 1.016 pF.
  - Simulate the stage with the pad network, the clock errors applied inside the band, and the compliance pattern at the case's de-emphasis.
  - The smallest eye width at the crossing must be at least the line.
- **`tx_stage_uncorrelated_ui_pp`:** the allotment is 0.010; the line is 0.0124 at 5 (pulse-width total binds) and 0.0543 at 2.5 (total binds).
  - At 5: 0.100 − 7.034 × 0.0025 − 0.070 = 0.0124.
  - Simulate with ideal clock edges, supply noise and the neighbouring lane switching, over repetitions of the compliance pattern.
  - Subtract each crossing's own mean over the repetitions. The peak-to-peak of what is left must be at most the allotment, and is reported against the line.
  - **Decision for you:** the 0.010 allotment is my placeholder and needs your figure.
- **Ring line (F1):** at most 0.569 ps RMS of random jitter between neighbouring edges at 5 Gb/s, which is (0.100 − 0.070 − 0.010) / Q × 200 ps.
  - At 0.853 ps nothing is left for the stage. The figure in use, 0.5 ps, stays "assumed".
  - Sensitivity of the stage's not-data-dependent line: 0.0194 UI at 0.3 ps, −0.0052 UI at 1 ps.
  - No pulse-width limit exists at 2.5 Gb/s, so there is no ring line there.

## USB's entry, and the missed figure
- **Normative figures (cannot be checked here).** At the connector (Table 6-18): swing 0.8–1.2 V, de-emphasis 3–4 dB, 300 ppm. At the far end (Table 6-20): eye 100 mV, DJ 0.43 UI, RJ 0.23 UI, TJ 0.66 UI. The budget holds no connector, cable or reference equaliser, so it cannot check these alone.
- **Informative figures at the pad.** Ours are reported against them; nothing is bound.

  | Figure | USB's | Ours, shift left out | Ours, shift counted |
  |---|---|---|---|
  | Eye (UI) | ≥ 0.625 | 0.7493, meets | 0.7222, meets |
  | DJ (UI) | ≤ 0.205 | 0.110, meets | 0.1371, meets |
  | Budget row: Rj / Dj / Tj | 2.42 ps / 41 ps / 75 ps | 2.0 / 22.0 / 50.1, meets | 2.0 / 27.4 / 55.6, meets |
  | Deterministic shortest pulse (UI) | ≥ 0.96 | 0.89, **missed** | 0.8629, **missed** |
  | Total shortest pulse (UI) | ≥ 0.90 | 0.8724, **missed** | 0.8453, **missed** |

  "Ours" here counts every bounded part: band, data-dependent closure and the stage's allotment.
- **The missed figure, plainly:** USB's deterministic shortest pulse is 0.96 UI. Our band alone (phase spacing 0.050 + duty range 0.020) leaves 1 − 0.070 = 0.930, which is 0.030 short before the stage adds anything.
- The total shortest pulse of 0.90 would be met (0.9024) only if the data-dependent part is left out, as PCI Express's method does.

## Point 10: the loop bandwidth against the behavioural clock-recovery corner
- The specification weights a jitter tone at frequency f by f/√(f² + fc²), where fc is 1.5 MHz at 2.5 GT/s and 5.0 MHz at 5.0 GT/s. A first-order loop at 2 MHz (gate M's figure) leaves f/√(f² + 2²).
- **At 5 Gb/s**, a compliant far end's tones reach us up to 2.5 times what the limits count (fc/fL):
  - 2.497× at 0.1 MHz, 2.28× at 1 MHz, 1.90× at 2 MHz, 1.31× at 5 MHz.
  - Worst-case bound: a transmitter whose whole 0.25 UI total is a 2 MHz tone would reach us at about 0.25 × 0.707 / 0.371 ≈ 0.48 UI.
- **At 2.5 Gb/s** the ratio is at most 1 (0.75 at low f), so nothing is uncounted.
- There is no reported item in UI, because the far end's spectrum is unknown, as are our loop's order and true bandwidth. The budget states no loop bandwidth; it allots `tracking_ui_peak`.
- The receiver test's stimulus (a 33 kHz tone, and Rj starting at 1.5–10 MHz) does not probe 2–5 MHz either.
- The arithmetic is in `loop_bandwidth_question`, with standing "computed".

## Own link (a report with no line)
The 0.100 stays the whole bounded allotment, and the own-link report counts loss + 0.100. A second figure, `with_stage_uncorrelated`, adds the stage's 0.010 on top.

**Decision for you:** "the plan's 0.100 is the whole" and a separate not-data-dependent allotment cannot both hold. Band + data-dependent + not-data-dependent is 0.110.

## Hashes (`python -I -B gates/run --hash`): identical before and after
- M e52a24da8cb0505de18c65b7b057b87c18bb0f5ec17cae8a0210861379deed53
- A 93ce961d08c079e171448c077fa0fc5638b0c73580eec451245929f214a8dd06
- X 4bea78c8cad59f2bb8d59af3e9932b1379dd2598f6a556e5437cca3371a8c265
- D 3e2c50a3b94144dd27af8264d9979b5fc1977693690f9142c335296e148a7f87

A test now holds these hashes against `gates/parcels.json`.

## Tests
`python -I -B -m unittest discover -s tests -t . -p "test_budget.py"` ran 57 tests in 10.4 s; last line `OK`. `spec/budget.py --check` is clean.

## Each raising line and its test
| Raising line | Test |
|---|---|
| `_rate_of`: the rate is not a number | `test_a_protocol_table_that_is_not_well_formed_is_refused` ("a rate that is not a number"); `test_the_reported_record_is_refused…` ("not keyed by rate") |
| `_rate_of`: the rate is spelt %r | `test_a_rate_spelt_otherwise_is_refused_by_name_in_both_tables` (both tables) |
| `_rate_of`: not a rate the output stage is held at | not-well-formed test ("a rate the stage is not held at") |
| `_rate_of`: spec/rates.json does not serve | not-well-formed test and the reported-record test ("a protocol the rate does not serve") |
| `_positive` | not-well-formed test ("a limit of 0", "a limit as a bool") |
| must be a table keyed by rate | not-well-formed test ("not keyed by rate") |
| an entry is … nothing else | not-well-formed test ("an extra key", "no leaves_out") |
| must be given in words | not-well-formed test ("a blank measured_at", "a blank history") |
| holds at least one limit | not-well-formed test ("no limits") |
| not a kind of limit | not-well-formed test ("an unknown kind") |
| not under one UI | not-well-formed test: 200 ps refused, 199.9 accepted |
| random range / must rise | not-well-formed test ("a random range of one figure", "a random range that falls") |
| it is also entered as binding | `test_the_reported_record_is_refused_when_it_is_not_well_formed` |
| windows given for the levels | `test_a_missing_level_or_a_window_that_misses_its_level_is_refused` |
| level not inside its window | the same test, both sides |
| `held()` over/under, four kinds | `test_the_{uncorrelated_total,uncorrelated_deterministic,pulse_width_total,pulse_width_deterministic}_is_held_on_both_sides` |
| band takes the whole of the plan's 0.100 | `test_a_band_that_takes_the_plans_whole_0_100_is_refused` (0.07 refused, 0.0701 accepted) |
| … leaves … takes it all | `test_a_band_that_takes_what_the_limits_leave_is_refused` (1.0 ps refused, 0.8 accepted; not tight to the 0.853 edge) |
| no random jitter between neighbouring edges | `test_a_ring_line_of_nothing_is_refused` (0.03 refused, 0.0299 accepted) |
| simulated transmit line not above 0 | `test_a_simulated_line_at_or_under_0_is_refused` (the accepted side is the normal build) |
| swing's limits must rise | `test_a_swing_that_does_not_rise_or_does_not_match_is_refused`, both sides |
| `transmit_swing_v` is not the full swing | the same test (the accepted side is the normal build) |
| standing not a word of standings.json (existing walk) | not-well-formed test ("a standing outside the list") |
| pass lines and what they rest on do not match | `test_pass_lines_and_what_they_rest_on_must_match` |

## The refusal harness's by-hand list (not edited, not run)
25 lines in `tests/fixtures/refusals/mutate.py` quote code that is gone. The new line is given where one exists; each new line occurs exactly once in budget.py.

| Harness entry | Old line | New line |
|---|---|---|
| capture held to 5 sigma | `"value": 5.0,…"assumed"` | removed; suggest `"tx_stage_uncorrelated_ui_pp": 0.010,` |
| pulse random in UI | `return ASSUMED["pulse_capture_sigmas"]…` | `return adjacent_ps * g / 1000.0` |
| eye leaves its random part | `leaves[…eye width]…` | `/ ui - 2.0 * q * rr` |
| deterministic among binds | `leaves[…deterministic jitter]…` | `= lim["uncorrelated_deterministic_max_ps"] / ui` |
| smallest pulse leaves random | `leaves[…smallest pulse]…` | `/ (2.0 * ui) - q * a` |
| smallest binds | `binds = min(sorted(leaves)…` | `binds[g] = min(sorted(leaves[g]), key=lambda k: leaves[g][k])` |
| sensitivity | `bounded_by_rate(g, tx_random_at_ber, ps)[0]` | `leaves_for_uncorrelated(g, q, ps)[binds[g]]` |
| stage share | `stage[g] = tx_bounded[g] - band[g]` | `stage_dd[g] = plan - band[g]` |
| loss at own capacitance | `loss = pad.pad_loss_ui(…)` | `return pad.pad_loss_ui(g, db, c, l_nh, r_ohm)` |
| simulated line, two entries | `sim = 1.0 - loss - tx_bounded[g]` | `sim = 1.0 - loss - plan` |
| width at the error ratio | `eye_at_ber[g] = …` | `r(1.0 - u[g] - loss - tx_random_at_ber)` |
| eye with pad loss | `with_pad…append(sim - tx_random_at_ber)` | `r(u[g] + loss + tx_random_at_ber)` |
| eye floor / deterministic ceiling / pulse tolerance, four entries | the `if … PULSE_TOLERANCE_UI:` lines | `bad = ours > line + PULSE_TOLERANCE_UI if ceiling else ours < line - PULSE_TOLERANCE_UI` |
| nothing to spare | `exact = abs(ours - v) <= …` | `"nothing_to_spare": abs(room) <= PULSE_TOLERANCE_UI` |
| pulse counts random | `ours = 1.0 - tx_bounded[g] - rnd` | `1.0 - u[g] - q * adjacent_ui(g)` |
| two shift entries | `deemphasis_shift_left_out` lines | gone (fields removed) |
| de-emphasis tolerance | `"deemphasis_tolerance_db": READ[…]` | `deemph[key] = PCIE_DEEMPHASIS_WINDOW_DB[key]` |
| zero-dB words | `max(zero_db), bind_words` | gone |
| own link counts receiver | `used = loss + tx_bounded[g] + …` | `used = loss + plan + rx_bounded + random_total` |
| own link counts pad loss | `"transmit_bounded_ui": r(loss + tx_bounded[g]),` | `"transmit_bounded_ui": r(loss + plan),` |

## PLAN.md's transmit text (quoted; not edited)
- **Line 618 ff:** "…PCI Express's 3.0 ps and XAUI's 0.35 of a bit (each read once). … the transmit swing (0.8 to 1.2 V) and the de-emphasis levels; and, for 2.5 Gb/s PCI Express and for DisplayPort, where no jitter figure was read, an assumption marked as one."
- **F3 row (line 684):** "At the slow corner, eye height and width at 2.5 and 5 Gb/s meet the targets file, with the phase-spacing and duty-cycle error the budget allots applied, and with de-emphasis of 3.5 and 6 dB. Reported: the swing against the 0.8 V minimum read for PCI Express and USB, the idle common mode, and return loss, for which no figure was read."
- **D14 (line 400):** "PCI Express's transmit-PLL bandwidths were read from datasheets: 1.5 to 22 MHz at 2.5 GT/s, confirmed; 8 or 5 to 16 MHz at 5 GT/s, from one garbled copy. … the standard is unread."

These are now stale: the swing is 0.8–1.0 V; the 3.0 ps figure is history; the 6 dB case at 2.5 is not a PCI Express case; the swing minimum stays 0.8 V; and the PLL figures are now read from Revision 6.0.

## Where the brief did not fit
- **The 0.100 as the whole allotment** against a new not-data-dependent allotment: they add to 0.110. Handled as described under "Own link".
- **The allotment's figure:** the brief names no figure, so 0.010 is my placeholder. The ring line depends on it.
- **The receive side:** stopped under the brief's stop rule, as described in point 9.
- **The window-top cases** (4.5 and 7.5 dB) are my addition, in the report only.
- **Pulse figures at 2.5 Gb/s:** there is no pulse-width limit at that rate, so there is no ring line there.

## Unverified
- That the de-emphasis shift is data-dependent jitter (an inference, standing "assumed").
- The ring line, which depends on the placeholder allotment.
- The loop's real order and bandwidth: the 2 MHz figure is the lead's word, not measured.
- How the "<" in Table 8-15's channel figures reads: taken as a minimum, after VRP.
- Whether the harness's remaining by-hand lines still catch their mutants: the harness was not run.
