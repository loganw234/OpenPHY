# VA: report on P0a (gate M, spec/budget.py, spec/targets.json)

Copy reviewed: `p0a-review/OpenPHY`, commit 57b5626, untouched. Experiments in `p0a-review/work-VA`
(copies `tree/`, `tree2/`; wrong models and their outputs in `variants/`; reruns `rerun_pass.txt`, `rerun_fail.txt`).
Ledger: `p0a-review/ledger/VA.md`.

## Findings, most serious first

**1. authority.json, `paper_loop.linear.loop_gain_per_word` = 0.0849375. It should be 0.0894375. Made wrongly.**
The note beside it says "10.6 x 4.32 / 512". That comes to 45.792 / 512 = 0.0894375, so two digits are swapped. Check 3a
(check.py:277, 289) builds its closed form from this figure. The closed form now reads 0.03086 / 0.01543 UI, where
0.02931 / 0.01466 is right. The stub's settled error is the right value, so it now passes at "off -5.03 %"
(rerun). With a 10 % line, the false centre means 3a accepts a K x frug between 0.86 and 1.055 of the paper's,
not 0.91 to 1.11. That passes an integral path up to about 14 % too weak and catches one only about 5 % too strong.
Paper: Table II on page 5 (KV 8*.54=4.32, KPD 10.6 per UI, KDPC 1 UI/2^9).

**2. fig17_lead.json, frug=2^-10, point at 2592.1 kHz: `jtol_ui_pp` 0.5406 does not match its own `y_px` 1074.4. Made wrongly.**
The file's own calibration gives 10^((822.5-1074.4)/727.5) = 0.4506. Reader 2 has 0.4508. My own reading gives 0.451:
the square's outer bottom edge is at page y 3356, its side is about 43.5 px, so the centre is at 3334.5. My axis puts 1 UI at
3082.5 px and uses 727.7 px per decade. The two readings differ by 1.199 at this point, which is a gated point. At every
other point the value follows from the pixel within 0.0001.
Consequences:
- (a) authority.json `readings_standing` is false for the file as committed. It says the largest ratio is 1.033 and that
  every visible marker agrees within 1 %, but this marker is visible.
- (b) The gate prints "paper 0.541 and 0.451" here, where the kept run prints "0.451 and 0.451".
- (c) The point still passes, because 1.2 is under the factor of 2. That is why the gate did not show the error.

**3. controls/pass_loop.txt and controls/fail_latency.txt were not produced by the files as committed. Made wrongly.**
I reran both stubs in a copy (`python -I model/gate/check.py --model model/gate/stubs/{pass_loop,fail_latency}.py
--setting model/gate/stubs/pass_setting.json`). The output matches the kept runs line by line, with these exceptions:
- the 1b line for frug=2^-10 at 2591 kHz differs (finding 2);
- both 3a lines differ (finding 1): closed form 0.03086 now against 0.02931 kept, and "off -5.03 %" now against "+0.00 %";
- the timings differ (132 s against 102 s, and 90 s against 67 s).
The verdicts do not change: the pass stub still gets 27 passed and GATE PASSED, and the fail stub gets 22 passed, 5 failed.
The negative control and the passing run in the record are therefore of different data than the gate holds.

**4. check.py:190, check 1a: the bandwidth line is checked on one side only. Gap.**
The code is `good = abs(d_db) <= ... and d_bw <= lines[...]`, with no abs on d_bw. README's table and the plan's row M say
"bandwidth within 15 percent". The control 1c (line 239) does use `abs(d_bw)`. I measured wrong models with 1a:
- Both gains x0.7: frug=2^-12 passes 1a with bandwidth 1.128 MHz, -29.5 %.
- Both gains x0.8: frug=2^-12 passes at -19.6 % and frug=2^-11 at -18.1 %.
- Both gains x0.85: those two pass at -14.4 % and -13.0 %.
Only the peaking line at frug=2^-10 caught these models. Outputs are in `work-VA/variants/gain_low.out`, `gain_08.out` and `gain_085.out`.

**5. budget.py:181: the rotator's nonlinearity does not scale with D. Made wrongly (conservative).**
The code is `inl_ui = ALLOT["rotator_nonlinearity_turn_pp"] * N_INTERLEAVE`, which gives 0.030 UI at every rate. The comment
on line 92 and PLAN D6 say a turn is one oscillator period, which is N/D = 4/D bit times. `step_ui` on line 180 does divide
by D. So the nonlinearity should be 0.015 UI at D=2 and 0.0075 UI at D=4. As written, every D=2 and D=4 row overstates
`bounded_total_ui` and `used_ui`, and understates `left_ui`, by 0.015 and 0.0225 UI. For example, 1g25 has left 0.1154 where it
should have 0.1379, and 2g5 has 0.1115 where it should have 0.1265. My own recomputation of every row, done independently,
agrees with the file in every other figure.

**6. budget.py:58, `xaui_total_jitter_ui` = 0.37. FINDINGS and the plan have 0.35. Made wrongly.**
FINDINGS 2.4 says "XAUI: 3.125 GBd, +/-100 ppm, 0.35 UI. [1]", and PLAN line 591 says "XAUI's 0.35 of a bit". The
standing "read once" is right. The figure feeds the 3g125 row (incoming 0.37), so `left_ui` there is 0.02 UI low
(0.2615 where it should be 0.2815).

**7. check.py:244-270, check 2 does not tie the frequency trace to the phase. Gap.**
I built a model with no frequency-register saturation at all, whose reported `freq_ppm` is only clipped at 971.7 ppm
(`work-VA/variants/no_flim.py`). It passes all four lines of check 2. At 3000 ppm it still "loses lock" (worst
113.7 UI, slope 2813.9 ppm), because it is still pulling in, not because it saturated. At 1000 ppm it holds lock with
0.013 UI where the right loop has 0.034. README says "Check 2 ties this trace to the recovered phase, so it cannot be
a free report". That is not true: nothing compares the trace with the slope of the phase except through their means.
The plan names check 2 as a check of inputs, so this matters less than it would elsewhere. But the README's claim is wrong,
and a model whose saturation is missing passes the one check meant to find it.

**8. Check 1b has little power to separate wrong models. Gap (the line is the plan's; the effect is a note on the gate).**
Every wrong model I ran passed every gated 1b point, except the model that returns its input. These were: both gains
x0.7 and x1.3; phug x0.7; frug x0.7; boxcar decimation instead of votes; a detector with no jitter; and the failing stub with
doubled latency (its ratios are 0.93 to 1.12). Two of the five gated points are the hidden crosses of frug=2^-12 at
1944 and 2594 kHz, which both readers mark UNCLEAR. The gate does not read the `unclear` flag, so 2 of the 5 points that give
1b its pass rest on markers nobody saw.

**9. Pass lines in targets.json that rest on allotments or on one reading do not say so where they sit. Gap.**
PLAN line 599 says "A line that rests on one reading or on an assumption says so." In `pass_lines`:
- `M.tracking_error_ui_peak`, `M.loop_dither_ui_pp`, `F2.smallest_input_mv_pp`, `F2.metastability_error_ratio`,
  F3's heights (from the 0.9 keep factor) and the F4 figures carry no standing.
- `F1.schematic_line_ghz` rests on one chip read once (FINDINGS 38 [1]) and does not say so in the line. The standing
  is in `margin_d13` only.
- `M.integral_path_within_percent` (1 %) and `M.ramp_error_within_percent` (10 %) are the lead's choices, not the
  plan's words ("matches its closed form"). They are not marked as the lead's.
The `allotments` block itself is marked "allotted", with a note, as it should be.

**10. targets.json: the phase-spacing lines are stated at 5 Gb/s, but the budget rows apply the same fraction of a UI at every rate. Gap.**
- `F1.phase_spacing_ps_pp` is 6.0 ps (0.030 UI at 200 ps). At 6 Gb/s and 5.4 Gb/s, rows that use the same oscillator period
  at D=1, the 6g0 row counts 0.030 UI = 5.0 ps and the 5g4 row 5.6 ps. A ring that just meets F1's 6 ps line uses
  0.036 UI at 6 Gb/s, which the tightest row (left 0.104) does not count.
- `F4.phase_spacing_ui_pp` (0.02) names no rate or D, though the plan's F4 row asks for "phase spacing at each D".

**11. The README's slew argument ("What this gate does not check"). Note: the arithmetic holds at the point it names and explains only that point.**
The needed frequency slew is (pp/2) w^2 W^2 x 512 steps per word per word, and two votes a word give 2 x frug. With
reader 2's values the ratio is 3.00 at 109 kHz for frug=2^-12, so "about three times" is right. But for frug=2^-10 at
109 kHz the ratio is 1.00, and the stub still reaches only 0.68 of the paper there and 0.28 at 409 kHz. For
frug=2^-12 the ratio rises to 16.5 at 706 kHz, where the stub reaches 0.83. Above the lowest point the proportional path
carries the tracking, so the slew argument does not account for the shortfall across the 110 to 560 kHz range the
sentence covers.

**12. fig17_lead.json, frug=2^-12 at 1944.8 and 2597.5 kHz (hidden crosses): 0.4867 and 0.4776. Note.**
Between the markers the two merged lines run from page y 3304 to 3329, and one line is 13 px thick. The lower line's
centre is near 3322.5, which gives 0.468. Reader 2's 0.4713 and 0.4653 agree with that. The lead's values sit near the
middle of the band, 3.3 % and 2.6 % above reader 2. Which line is the cross curve is an inference in both readings and
in mine.

**13. check.py hard-codes figures the docstring says it does not hold. Note.**
The docstring says "nothing is a constant here that could be a figure there". The code nevertheless holds:
- `ui_ps = 200.0` at line 329 (targets has `rates.5g0.ui_ps`);
- the lock thresholds 0.25 and 0.5 UI;
- the 1000 ppm boundary at line 263;
- the 100 ppm/us ramp;
- the gains of the 3c control loop.
None is wrong as far as I can tell, but they are not in the targets file.

**Out of scope, seen in passing (note):** spec/interface.json gives the PCI Express idle-detect threshold as "65 to 157
mV", where FINDINGS table 2.3 has "65 to 175 mV".

## Checked and found right

- **Paper figures in authority.json.** I compared them with the rendered Table II (page 5), section III-C (page 5), section
  III-D (page 6), the text under Fig. 12 and section IV-B (page 7). All agree: word 8 UI, latency 18, 512 steps per
  UI, phug 2^-3, the three frug values, 3.98 steps a word and 972 ppm (I get 971.68), 7.5 ps in 200 ps (0.0375 UI), KPD 10.6,
  KV 4.32, the three pairs, and BER about 1e-10 (the paper prints "1^-10"). The only exception is finding 1.
- **Voting gain.** By exact enumeration, two votes of four at transition density 0.5 give 0.546875 of a boxcar's gain, so
  "54.7 %" is right. KPD of a bang-bang detector at sigma 0.0375 UI and density 0.5 comes out at 10.64 per UI, which
  supports density 0.5.
- **Fig. 17 readings.** I recomputed all 66 values from their pixels and calibrations. Apart from finding 2, all follow
  from their pixels, and the two readings agree within 1 % on 30 of 33 pairs (3.3 % and 2.6 % on the hidden crosses).
- **My own calibration of Fig. 17.** From grid-line centroids on page7_600dpi.png: 100 kHz at 2830.5 px, 1000 kHz at 3936.5,
  3000 kHz at 4464.5 (agrees with 1106 px a decade). 1 UI at 3082.5, 0.5 UI at 3301.6, 0.2 UI at 3591.5 (727.5 to 728 px a
  decade). This agrees with both readers' calibrations.
- **My own readings of the five gated points.** Square at 2590 kHz: 0.451. Circles at 1944 and 2590 kHz: about 0.490 and
  0.485. Crosses at 1944 and 2590 kHz: hidden, about 0.468.
- **Checks 1b, 1c, 3b and 3c, read against README and row M.** 1b: points above the paper's bandwidth, both readings,
  factor 2 both ways, NO PASS when the readings differ by more than 2. 1c: two-sided. 3b: the lines are 0.040, then
  0.5 x (step + 2 x 0.040 + 0.020) = 0.0578, then step + dither = 0.0356, as README says, plus the spread-off control.
  3c: 1/64 UI per 20 UI is 781.25 ppm.
- **ber_of and tolerance.** The error ratio is density x [Q((0.5-e)/sigma) + Q((0.5+e)/sigma)], averaged over the
  histogram of tracking error, which is right for a sampler half a UI from the tracked edge with errors at the leading and
  trailing edge. The binning error is under 1e-4 UI. The bisection is geometric over 0.02 to 20 UI with 14 halvings, a
  final ratio of 1.0004. It assumes the error ratio is monotonic in amplitude, and it returns 20 silently if 20 UI is
  tolerated.
- **Wrong models that were caught.** A constant frequency trace is caught by 2. Ignoring max_steps_per_update is caught by
  3c. Ignoring update_ui is caught by 3b. A detector with no jitter is caught by 1a and 3b. Boxcar decimation is caught by 1a.
  Gains x1.3 are caught by 1a, 3a and 3b. The identity model is caught by almost everything.
- **Budget.** `python -I spec/budget.py --check` passes, and rerunning the script leaves targets.json byte-identical.
  - Q(1e-12) = 7.0345.
  - Every per-rate figure apart from finding 5's nonlinearity agrees with my own calculation: UI in ps, the step (4/D)/256,
    the bounded total, random 2Q x rss, used and left.
  - D13: 0.7726 and 0.8432 give factors 1.294 and 1.535, and lines of 1.618/1.919, 2.097/2.487 and 0.809/0.959 GHz. These
    agree with PLAN D13 and with FINDINGS 38's 130.8, 169.3, 188.8 and 223.9 MHz.
  - The spread stimulus (5300 ppm, 30 to 33 kHz, 1250 ppm/us) agrees with PLAN section 2 item 8.
  - All READ values and standings agree with FINDINGS, except XAUI (finding 6): 2.42 ps, 40 ps at 50 MHz, 180/145 mV at
    1e-6, 0.8 to 1.2 V and the de-emphasis levels [V], the DP levels [V], 45 mV [V], pads of 0.234/0.766 pF [V],
    0.13 pF [V], SATA 0.37/0.52 [1], PCIe 3.0 ps [1] and equaliser 6 to 12 dB [1].
  - The pad pole, F3 eye heights (481.2 and 360.9 mV), F3 width at the BER (0.7593) and F2's 333.3 ps are right.
- **Pass lines against the plan's rows.** The rows for M, A, D, X, F1, F2, F3 and F4 all have their numeric lines in
  targets.json. The lines the plan gives with no number have none in the file: X(d) coupled pair, the F1 and F3 controls'
  "amount predicted", and F4 reset and synchronous start. I found no line in the file that contradicts the plan. Some are
  the lead's additions, as listed in finding 9.
- **Allotments.** None looks impossible on its face. The tightest is `clock_random_ui_rms` 0.008, which is 1.6 ps RMS at
  5 Gb/s for the ring, regulator and clock path together. That is ambitious for a ring in a 130 nm process, but I have no
  figure to hold it against. None looks meaninglessly loose.

## What I did NOT check

- I did not run `python -I gates/run --controls`, `gates/`, or anything outside model/gate and spec/budget.py and
  targets.json. I did not check spec/profile.py, extractors.py, rates.json or interface.json beyond the one line noted.
- I did not check the paper's equations (8) to (10) or the lead's closed form (1.08/1.97/3.56 dB): no closed-form transfer
  of my own. I did not check the plan's "5.1 percent", which I make 5.2 from the rounded figures.
- I did not read any point of Fig. 17 below the bandwidth myself beyond the two readers' agreement. I did not read the
  thick line.
- I did not check whether the stub's model of the paper's loop is a faithful one: vote groups aligned to words, the
  latency as whole blocks, a phase register floored. I only treated it as a passing reference.
- I ran no combination of faults, so I cannot say that no wrong model passes the whole gate. I also did not check how
  sensitive the passing stub is to the seed: I ran it once, deterministically, and the result matched the kept runs.
- I did not check the 3b stimulus shape against a real USB spread profile, or the setting refusals (word width, update
  rate) with a setting that breaks them.
- I did not check the D13 lines against any source other than FINDINGS 38 and PLAN D13, or any figure in FINDINGS against
  its original source.
