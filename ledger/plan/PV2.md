
## 2026-12-09 18:06:41 -0700 | PV2 started

PV2 (design review of PLAN-draft-1) started. Read the plan README, survey-1 README, urgent/ (empty), the draft.

Measured: the files named
Believed: nothing yet
For: anyone

## 2026-12-09 18:15:52 -0700 | PV2 finished: five findings

Report done: research/plan-review/PV2-design.md. Not approved as written. The five that matter most:
1. FATAL, D6+O2: under bit repetition on an N=4 lane every committed rate runs 5.0 to 6.48 Gb/s raw (DP 1.62 x4 = 6.48). "Commit 2.5, attempt 5" does not exist. Use per-lane dividers. COMPUTED; repetition sourced to Xilinx US7426252B1.
2. FATAL, D8/D9: at 5000 ppm the rotator must move 0.005 x W UI per update every W UI: 0.1 UI per 20-bit word. Sonntag 2006 (F 18) tracks about 972 ppm (3.98 bits per 8 UI on 9 bits); Hanumolu 2008 quotes about 490 ppm for a typical rotator loop and 28 ps recovered jitter for his wide-tracking one. Needs a fast phase accumulator and a rotator spec. SOURCED + COMPUTED.
3. CHANGE, D5: SG13G2 at 5 Gb/s is N=4 by the draft's own rule, not N=2; D6's band breaks D5 on sky130; round 1 gate C ("reproduce D5") would fail a correct planner. COMPUTED.
4. CHANGE, D10/D12: a gate-delay TDC alone gives 4 to 10 ps RMS at 100 MHz reference; band is fractional-N on every common reference; eight phases favour a ring with a regulator on SG13G2 now. COMPUTED + JUDGEMENT.
5. CHANGE, D11 and round order: the 0.69 is "not yet justified" in the SG13G2 chip's own report (C-only extraction, unmeasured supply, f13/f101 measured 0.97); section 2 swaps the two ratios. Put a behavioural model and SG13G2 cell feasibility in round 1, a cell-calibration tape-out in round 2, and decide the analog layout route first. SOURCED + JUDGEMENT.
Web text deleted from scratch. Scratch now:
drwxr-xr-x 1 logan 197609    0 Dec  9 18:15 .
drwxr-xr-x 1 logan 197609    0 Dec  9 18:04 ..
-rw-r--r-- 1 logan 197609 2779 Dec  9 18:10 calc.py
-rw-r--r-- 1 logan 197609  173 Dec  9 18:06 entry.txt

Measured: the draft, FINDINGS, survey lines cited, Sonntag 2006 and Hanumolu 2008 (pdftotext), ASICONE report ch. 7 (curl), US7426252B1 (curl); calc.py
Believed: survey readings of Poulton, Yang, F 25 rings; AMD divider facts from search digests only
For: the lead

## 2026-12-09 18:31:45 -0700 | PV2 re-check started

PV2 re-check of PLAN-draft-2 started.

Measured: nothing yet
Believed: nothing yet
For: anyone

## 2026-12-09 18:38:08 -0700 | PV2 re-check finished: five findings

Re-check done: research/plan-review/PV2-recheck.md. Approve with named changes. The five that matter most:
1. CHANGE: D6's rotate-at-f-then-divide needs eight rotated outputs, dividers with a common reset, glitch-free steps (a runt slips 1 to 2 UI), about 8 bits at D=1; round 1 has no parcel for it. Add F4. COMPUTED + JUDGEMENT.
2. CHANGE: M's 972 ppm gate is register arithmetic; make it reproduce Sonntag's measured bandwidth and peaking (1.6/1.8/2.1 MHz at 1.1/2/3.6 dB) and Hanumolu's >2500 ppm at 20 kHz, driven at 5300 ppm and 1250 ppm/us. SOURCED.
3. CHANGE: USB transmitters must spread: a Keysight USB 3.2 TX log tests TSSC-Freq-Dev-Min against -5300 to -3700 ppm and df/dt <= 1250 ppm/us (Table 6-16). PCI Express common clock shares one PLL; SRIS allows -0.3% (TI SNAA386). D7's groups must share reference and spread, not only frequency. SOURCED.
4. CHANGE: O8's calibration chip in round 3 returns after the lane is designed (SG13G2 precedent: about 13 months tape-out to measurement). Move to end of round 2; gate the lane tape-out on it.
5. CHANGE: F1 tests the ring at 1.08 V though D12 puts it behind a regulator (12%/100 mV per the asicone report: 1.62 GHz becomes about 1.8 to 2.1 GHz at 1.08 V); D13 has no design margin though SG13G2's ring ran at 0.77 of its slow-corner extraction. Also: section 2 item 7 says 0.01 UI where it is 0.1; D12 swaps F 25's figures.
Lead is right on both points it declined (bit-repetition consequence; Hanumolu's 28 ps).
Web text deleted. Scratch now:
-rw-r--r-- 1 logan 197609 2779 Dec  9 18:10 calc.py
-rw-r--r-- 1 logan 197609 1419 Dec  9 18:35 calc2.py
-rw-r--r-- 1 logan 197609   95 Dec  9 18:31 entry.txt

Measured: draft 2, plan_numbers.txt, FINDINGS 25/38/12, PV3 extraction lines, TI SNAA386 (pdftotext), USB TX log (pdftotext -raw), calc2.py
Believed: S5's row on the 90 nm ring multiplier; S6's reading of Poulton
For: the lead

## 2026-12-09 18:56:56 -0700 | PV2 pass 3 started

PV2 pass 3 (draft 3) started.

Measured: nothing yet
Believed: nothing yet
For: anyone

## 2026-12-09 18:59:10 -0700 | PV2 pass 3 finished

Pass 3 done: research/plan-review/PV2-pass3.md. Approve with five named changes. Conditions: O8 MET; F4 + budget MET; M's gate PARTLY (can be passed by re-coding C 12's closed form).
Lead right on all three: Sonntag Figs 11 and 12 are captioned "Calculated" (I was wrong); Hanumolu deferral fair (use Sonntag Fig. 17, measured jitter tolerance, instead); 0.77 x 0.84 stacking right in form, not conservative (other SG13G2 pair 0.48 to 0.53), 1.92 GHz likely out of reach on the core-fed regulator.
Changes: F1 "each supply" vs D15 "both supplies" disagree; X "plates only" must not carry ring claims; M gate on the time-step model plus Fig. 17; F4 needs INL (repeats at p x f: 6.6 MHz at 5300 ppm) and update rate; budget lacks any 2.5 Gb/s PCIe figure, BER, USB eye height, swing. Fix "1520" to 1250 and D10's "0.3 percent more from each".
Scratch now:
-rw-r--r-- 1 logan 197609 2779 Dec  9 18:10 calc.py
-rw-r--r-- 1 logan 197609 1419 Dec  9 18:35 calc2.py
-rw-r--r-- 1 logan 197609   87 Dec  9 18:56 entry.txt

Measured: draft 3, plan_numbers 12 to 17, FINDINGS 38, Sonntag captions (pdftotext of first-pass PDF)
Believed: none new
For: the lead
