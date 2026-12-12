# Ledger of verifier VA (P0a review)

## 2026-12-09 20:17:04 -0700 | Start
Scope: model/gate/* and spec/budget.py, spec/targets.json. Copy under review is git commit 57b5626, read-only; experiments in work-VA.
Measured: nothing yet; listed the tree and the commit.
Believed: nothing yet.
For: the lead and the key comparison.

## 2026-12-09 20:22:26 -0700 | Read check.py, README, authority.json; reran both stubs
- check.py:190 tests the bandwidth of 1a on one side only (d_bw <= 15), while 1c:239 uses abs(). A loop with too low a bandwidth is not caught by 1a.
- authority.json linear.loop_gain_per_word is 0.0849375; 10.6 x 4.32 / 512 = 0.0894375 (digits swapped). The note beside it states the right formula.
- Reran pass_loop and fail_latency in a copy (work-VA/tree). Every line is identical to the kept runs except: 1b frug=2^-10 at 2591 kHz (paper "0.541 and 0.451" now, kept "0.451 and 0.451") and 3a (closed form 0.03086/0.01543 now, kept 0.02931/0.01466; off -5.03 % now, 0.00 kept). So the kept runs in controls/ were not made from the files as committed. Both still pass/fail as before; timing 132 s / 90 s.
Measured: python -I model/gate/check.py on both stubs, diff against controls/*.txt; my own arithmetic of 10.6*4.32/512.
Believed: the kept runs were made before authority.json and fig17_lead.json took their present values.
For: the lead (gate and kept runs must be regenerated after fixing).

## 2026-12-09 20:22:27 -0700 | Fig. 17 readings and the paper's figures
- Compared the two readings point by point, recomputing every value from its own pixel and calibration. All 33 pairs agree within 1 percent except: frug=2^-10 at 2592 kHz, lead 0.5406 vs reader2 0.4508 (ratio 1.199). The lead's own y_px 1074.4 gives 0.4506 by its own calibration, so its jtol value does not follow from its pixel. Also frug=2^-12 at 1944 and 2597 kHz differ by 3.3 and 2.6 percent (both hidden). authority.json says the largest ratio is 1.033: false for the file as committed.
- My own calibration from the 600 dpi page: vertical grid lines located by column sums at 100..1000 kHz (2830.5 .. 3936.5 px, 1106 px/decade; 3000 kHz at 4464.5 agrees); horizontal grid lines 1 UI at 3082.5, 0.5 at 3301.6, 0.2 at 3591.5 (727.5 to 728 px/decade). Markers at the five gated points, from edges of the binary image: square 2590 kHz centre y 3334.5 -> 0.451; circle 1944 kHz centre ~3308 -> 0.490; circle 2590 kHz ~3311 -> 0.485; the crosses at 1944 and 2590 kHz are not visible: between the markers the two merged lines run 3304..3329 (each line is 13 px thick), so the lower line's centre is ~3322.5 -> 0.468. Reader2's 0.471/0.465 fit that; the lead's 0.487/0.478 sit near the band's middle.
- Paper Table II (page 5 rendered at 300 dpi): KDPC 1/2^9, KV 8*.54=4.32, KPD 10.6 per UI, phug 2^-3, frug 2^-12/-11/-10, NEL 18. Section III-D: 3.98/(8*512)*1e6 = 972 ppm (I get 971.68); phug 8*2^-6. Under Fig. 12: 1.1/2/3.6 dB, 1.6/1.8/2.1 MHz. IV-B: BER "approximately 1^-10" (a typo for 1e-10). sigma 7.5/200. All in authority.json agree, except loop_gain_per_word.
- Exact count: two votes of four with transition density 0.5 give 0.546875 of a boxcar's gain (authority says 54.7 percent, right); at density 1 it would be 0.375. KPD of a bang-bang detector at sigma 0.0375 UI and density 0.5 is 10.64 per UI (right).
Measured: script comparing readings; PIL column/row profiles of page7_600dpi.png; viewed Table II on rendered page 5 and section III-D on page 6; exact enumeration of the vote.
Believed: that the lower of the two merged lines is the cross curve (inference, as reader2 says).
For: the lead.

## 2026-12-09 20:22:40 -0700 | Budget and targets
- python -I spec/budget.py --check in a copy (work-VA/tree2): "matches", exit 0; rerunning the script leaves targets.json unchanged (git diff empty).
- READ against FINDINGS: every value, unit and standing agrees except xaui_total_jitter_ui = 0.37, where FINDINGS 2.4 has "XAUI: 3.125 GBd, +/-100 ppm, 0.35 UI [1]" and PLAN line 591 has "XAUI's 0.35 of a bit". It feeds 3g125's incoming (0.37), so left_ui there is 0.02 UI too small.
- Per-rate rows recomputed by my own script: UI, step (4/D)/256, random 2*Q*hypot (Q = 7.0345), used and left all match. But rotator_nonlinearity_ui_pp is 0.030 at every D: budget.py:181 multiplies the 0.0075-turn allotment by N_INTERLEAVE (4) and not by N/D, while its own comment and D6 say a turn is 4/D UI and step_ui on the line above does divide by D. At D=2 it should be 0.015, at D=4 0.0075; left_ui would be 0.015 / 0.0225 UI larger.
- D13: 130.8/169.3 = 0.7726, 188.8/223.9 = 0.8432; lines 1.618/1.919, 2.097/2.487, 0.809/0.959 GHz agree with PLAN D13 and FINDINGS 38 (SG13G2 [1]).
Measured: --check; my own recomputation of every rate row; side-by-side with FINDINGS 2.3, 2.4, 26-30, 35, 38, 4.2 and PLAN D6, D13, section 2 item 8, the P0 bullets and rows M..F4.
Believed: that the conservative error in nonlinearity is a slip, not a choice (the comment says otherwise).
For: the lead.

## 2026-12-09 20:26:40 -0700 | Wrong models against the gate
Variants of pass_loop.py in work-VA/variants, each run through the full gate with pass_setting.json (outputs *.out there). No variant passed the whole gate. What each was caught by:
- gains x0.7: 1a (2 of 3; frug=2^-12 PASSES 1a with bandwidth -29.5 %), 2, 3a, 3b. gains x0.8 and x0.85 (1a only): frug=2^-12 and 2^-11 PASS 1a with bandwidth -19.6 / -18.1 % and -14.4 / -13.0 %; only frug=2^-10's peaking catches them. Confirms the one-sided bandwidth line.
- gains x1.3: 1a, 3a, 3b. phug x0.7: 1a, 2, 3b. frug x0.7: 1a, 2, 3a, 3b. boxcar instead of votes: 1a only. detector without jitter: 1a, 3b. max_steps_per_update ignored: 3c only. update_ui ignored: 3b only. constant frequency trace: 2 only. identity: nearly everything.
- 1b failed for none of these except identity: +-30 % gain, no detector jitter, boxcar decimation, half the latency's worth (fail_latency) all pass 1b.
- A model with no frequency-register saturation at all that reports its frequency trace clipped at 971.7 ppm PASSES all four lines of check 2 (--only 2): at 3000 ppm it still "loses lock" (worst 113.7 UI, slope 2813.9 ppm) because it is still pulling in. So check 2 does not tie the trace to the phase, against README's claim.
- README slew claim: (pp/2) w^2 W^2 512 / (2 frug) with reader2's values: 3.00 at 109 kHz, frug=2^-12 (claim holds as stated); 1.00 at 109 kHz for frug=2^-10, where the stub still gets 0.68; the ratio rises with frequency (16.5 at 706 kHz) where the proportional path carries the tracking. Arithmetic right at the point stated; it explains only that point.
Measured: 13 gate runs on variants (10 full, 2 --only 1a, 1 --only 2); slew arithmetic.
Believed: none of the variants is the only way to be wrong; a combination could pass more.
For: the lead.

## 2026-12-09 20:27:46 -0700 | Report written
reports/VA-report.md: 13 findings (6 made wrongly, 5 gaps, rest notes), what was found right, and what was not checked.
Measured: everything listed in the entries above.
Believed: the ordering by seriousness.
For: the lead and the key comparison.
