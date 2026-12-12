Saved by the lead from VBQ's message of 2026-12-10 (received about 04:33), word for word, by a script from the
session's transcript. VBQ is the verifier of BQ's revised report (brief-VBQ.md), on a copy with four errors
planted by the lead (key-VBQ2.md); it was not told how many or where.

**VBQ verdicts on BQ's four summary items**

1. **Stands in part.** The ideal-source figures are right: 0.8853 UI under per-clock duty, and 0.0053 UI to spare under the sixteen. But "cannot be met" depends on a reading the targets file does not fix: whether the 0.02 duty error may differ from clock to clock, or whether windows use both edges of one clock. Under the stage GF3 actually built ("model M"), the gate's sixteen leave an ideal source 0.9303 UI.
2. **Stands in part.** The ideal source does meet every 3.5 dB and 2.5 Gb/s line. The stub's 14.2 ps cannot be carried to 5 Gb/s as a fixed time, because that stub does not open an eye at 5 Gb/s at all. The figure shows only that no stage like this stub fits.
3. **Stands in part.** The arithmetic is right: tau must be at most 11.13 ps at 1.5 GHz and 13.36 ps at 1.25 GHz, and at most 9.96 / 11.95 ps once the latch's own resolve time is counted. But "no sampler on this kit can meet it" does not follow. The 49 to 64 ps floor is GF2's bare CMOS cross-coupled inverter pair, at three sizings, in exploration runs that were not kept. SG13G2 also has bipolar devices (PLAN D21; FINDINGS 44). The claim follows only for a CMOS latch regenerating at that floor.
4. **Stands in part.** The resolve figures are right (174 to 227, 256 to 334, 97 to 116 ps). But the text says "about 2.54 time constants" where the figures use 3.54. And the "8.5 ps" miss compares a time measured with the 1.5 GHz clock against the 400 ps line of the 1.25 GHz clock.

All my scripts are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\VBQ\work\`: `w1_clocks.py` (boundary models), `w2_eye.py` (ideal source into the pad), `w3_budget.py` (A.2 to A.4 arithmetic) and `w4_sampler.py` (B). All were run with `python -I`, each in under 2 s.

**My eye definition (for A.2).** An ideal matched 50 ohm source with two-tap de-emphasis drives, per side: C to ground, then 1 nH, then 50 ohm. I solve it exactly in state space (eigen-decomposition, step responses superposed, periodic steady state). The pattern is the order-7 de Bruijn sequence. I fold the 0 V crossings modulo 1 UI; width is 1 UI less the shortest arc holding every crossing. The result does not change between 0.25, 0.1 and 0.05 ps steps. I get 0.9729 / 0.9553 UI at 5 Gb/s, top capacitance, against GF3's 0.9730 / 0.9554. The 1e-4 gap is GF3's Euler integrator against my exact solution. Orders 6 and 7 agree to four decimals in every case. A shift of any boundary adds to the pad's loss exactly: 0.05 gives 0.9053 and 0.07 gives 0.8853. **Measured.**

## Findings, most serious first

**F1. B.0, summary item 3, error 12: "unmeetable by any sampler on this kit".**
- The floor is GF2.md 22:55:05: "A bare cross-coupled inverter pair ... tau 56 to 58, 49 to 54 and 59 to 64 ps at ss 1.08 V 125 C; 30.3, 26.7 to 27.1 and 31.2 to 31.7 ps at tt 1.2 V 25 C". So the figures are GF2's, of a CMOS inverter pair at three sizes, from exploration scripts that were not kept.
- The kit's bipolar devices were never tried, and D21 names them as the fall-back.
- The supportable statement is: "no CMOS latch regenerating at about 49 ps meets the line under GF2's conversion".
- Consequence: if the lead acts on the copy, he tells the owner something stronger than the evidence.
- Arithmetic **Measured** (`w4`); the scope point is **Believed**, from reading the sources.

**F2. A.1 table, model A, "One clock moved ±S" cell: "late: |d|; early: S" is reversed.**
- By `w1` (and the gate's own `check.py` line 234), a late clock costs S. An early clock costs |d|, and nothing with no duty error.
- The report's own text says the same ("An early clock costs 0.02, not 0.05"), and so does its error 3.
- The kept control `controls/pass_sst.txt` line 13 shows it too: the ideal source loses 0.02, not 0.05, under ck3 −0.05 with duty −0.02 (0.9776 to 0.9576). My `w2` reproduces 0.9576.
- **Measured.** Likely a planted error.

**F3. A.2 table, row 5 Gb/s / 6 dB / 1.016 pF: "Ideal loss to the pad alone 0.0347" is wrong; it is 0.0447.**
- `w2` gives 0.9553. GF3 gives 0.9554. BQ's own `s4_sweep.py` prints 0.0447.
- The row's rooms (−0.0147, +0.0053), error 1 and the "0.0553" all use 0.0447.
- Consequence: anyone who copies the loss column misprices the budget by 0.01 UI.
- **Measured.**

**F4. A.2: "The 1 nH bond wire alone costs 0.024 UI at 6 dB, even at 0.01 pF" is wrong.**
- `w2`: 0.0140 UI at 5 Gb/s (width 0.9860), and 0.0070 at 2.5 Gb/s. BQ's own `s4` prints 0.0140.
- So the capacitance, not the wire, is the larger part of the 0.0447 (about 0.031 UI).
- This matters for way-out (c) and for D16's "wrong if".
- **Measured.**

**F5. B.0: "about 2.54 time constants" is wrong; it is 3.54.**
- ln(0.864 / 0.025) = 3.5427 at 1.08 V, and 3.648 at 1.2 V.
- The table's 174 to 227, 256 to 334 and 97 to 116 ps all use 3.54 (and 3.65 at typical). With 2.54 they would be 124 to 163 ps.
- **Measured.**

**F6. Summary item 1, "cannot be met": the answer hangs on the duty reading, and the worst cases are incomplete.**
Results of `w1`, applied to the ideal source in `w2`:
- **Model M** (the stub as built):
  - the sixteen cost 0.025, giving 0.9303 (passes by 6 ps);
  - complementary pair moved together: 0.05, giving 0.9053;
  - per-clock duty within a 0.02 band: 0.06, giving 0.8953;
  - per-clock duty anywhere in ±0.02: 0.07, giving 0.8853.
- **Model A:**
  - common duty, worst legal arrangement: 0.05;
  - per-clock duty (either reading): 0.07, giving 0.8853.
- **Models A′ and B:** 0.05 whatever the duty reading.
- **Model D:** 0.09 under the per-clock ±0.02 reading. BQ lists "0.07, found" for D, and gives 0.09 only for model C.
- **A further way BQ did not name:** a single-ended AND-OR logic multiplexer, which costs 0.02 for a common duty error and 0.07 in all sixteen arrangements.

So the line fails for an ideal source under any per-clock duty reading in every model except A′ and B. Under a common duty error it holds by only 0.005 UI wherever the worst legal arrangement is applied.

There is also a simpler point the lead can use. The budget itself puts pad settling inside `tx_bounded_ui_pp`. The pad loss (0.0447) plus the spacing (0.05) is already 0.0947 of the 0.1, whatever the clock model. That leaves about 1 ps for a real stage at 6 dB, top capacitance.

I found no reading that meets the line comfortably once the worst legal arrangement is applied, short of way-out (e) (spacing 0.03). **Measured**, except the choice of readings, which is **Believed**.

**F7. A.1, the stub is model M and the evidence for it.**
- The netlist reading is right. `sst_stub.py` line 183: `tg(src, mid, cb(k+3), cb(k+1))`. Line 184: `tg(mid, x, cb_k, cb(k+2))`.
- So the rise of ck_j turns window j's nmos on and window j−1's pmos off. The fall of ck_(j+2) does the reverse pair. The windows overlap and never gap.
- "Crossing mid-overlap" is an idealisation. The differential pair of multiplexers gives the same midpoint.
- The cited spread is **not in GF3's ledger**. GF3.md holds only the worst width (0.9068) and the control's closure. The figures 0.9068 to 0.9135 and the no-error 0.9420 are in the kept control, `controls/pass_sst.txt` lines 5 and 15.
- The inference holds. Under model A, eight of the sixteen arrangements would cost at least 0.05. Since shifts add exactly (`w2`), they would give at most about 0.892, yet every measured arrangement gave at least 0.9068.
- BQ's own `s2_clocks.py` docstring still labels model A "GF3's stub".
- **Believed** (inference from kept-run figures; additivity **Measured**).

**F8. A.3: "FINDINGS holds no transmit ... jitter limit at 5 GT/s (section 2.5)" is overstated.**
- FINDINGS 2.4 holds a PCI Express 5 GT/s low-frequency jitter limit of 3.0 ps RMS (read once). BQ itself uses it in its own table.
- Section 2.5 does not mention USB.
- The claim is true for eye and total-jitter limits.
- Item 49 was measured at 4.8 Gb/s, where 52 ps is 0.25 UI rather than 0.26.
- Every other A.3 figure checks: 48.14 ps, 0.3702 UI, 60.36 ps, and the room rows 0.1514, 0.1352, 0.1000, 0.0789, 0.0297; anchored at 0.26 UI, 0.1193 and 0.0982.
- **Measured** for the arithmetic; the FINDINGS reading is from the file.

**F9. Error 11 (the `transmit_clock_note`) does not stand.**
- The 2.0 ps allotment is used as full-band random jitter (2Q times the RMS).
- A band-limited RMS can be no larger than the full-band RMS, so the note's "inside it" holds in its direction.
- **Believed** (reasoning).

**F10. Summary item 2, the 14.2 ps.**
- 0.9776 − 0.9420 = 0.0356 UI = 14.24 ps (Measured). But the stub does not open an eye at 5 Gb/s at all, so a fixed-time carry understates it.
- Its losses at 2.5 Gb/s did not add (0.0708 against 0.0856, BQ's own figures).
- It compares the stage on a pattern of order 6 with the ideal source on order 7. That makes no difference for the ideal source (`w2`); for the stage it is not shown.
- The figure supports only "no stage like this stub", not "no real stage".
- **Believed.**

**F11. B.1 and summary item 4.**
- The 408.5 / 420.2 ps are with the 1.5 GHz clock. GF2's loaded runs resolve 14.4 ps later at 1.25 GHz (440.0 against 454.4 at 125 C), so the "8.5 ps" miss is likely understated.
- "Floor 49 to 64" is three sizes, not one floor: the floor is about 49 ps hot.
- The near-ideal latch leaves out reset and the four-inverter load that the line includes.
- **Measured** for the arithmetic, **Believed** for the rest.

**F12. B.2, the conversion.**
- "A uniform density means a closed eye" is partly right. GF2 states a bound ("density near the balance point no higher than uniform"), not that the input is uniform. A closed eye attains the bound; for an open eye it is loose by many orders of magnitude.
- For the edge sampler, GF2 itself notes the density at zero is about 10 times higher, so uniform is not conservative there.
- R1 and R2 are not the only readings. A bounded reading (50 mV pp as a hard minimum, no tail) gives P = 0 for any final d below 25 mV, so the line is trivially met.
- The budget's text (`sampler_smallest_input_mv_pp`: "differential, at the sampler's input", no error ratio given) supports neither R1 nor R2. If anything it reads as the bounded case, as BQ's own error 7 concedes.
- R1 and R2 recompute exactly:
  - Q13 − Q12 = 0.3143 and k = 0.01330;
  - R1: 58.4 / 73.4 ... 40.0 / 63.0 mV;
  - R2: 500.4 / 144.4 ... 10.5 / 1.32 mV;
  - σ for 25 mV at 1e-12 = 3.554 mV;
  - timing: 10.94 σ, P = 1.5e-72;
  - edge sampler: 3.1% to 24.4%.
- **Measured** for the arithmetic, **Believed** for the readings.

**F13. The twelve errors, each against its file.**
1. True. `budget.py` lines 252–255 leave 0.030; the pad alone takes 0.0447.
2. True.
3. True (`w1`, F7).
4. True under model A (0.05 for paired moves, 0.07 for per-clock duty). But it is not new: the gate's README already lists both as not run, and the rows quote that.
5. True in part. It holds for the ideal source; for the stage it is not shown.
6. True. `budget.py` lines 213–215 have no transmit term; 5 Gb/s stays at 0.6565 / 0.3435.
7. True.
8. True in part: it rests on R1.
9. Arithmetic true (0.887 against 0.872). The 0.07 at 2.5 Gb/s is the gate's documented convention, and `budget.py` line 252 itself says it overstates there.
10. True. GF3.md 00:53:58: the 1891 s run used the earlier gate and its control failed. The kept run took 1557 s (`pass_sst.txt` line 25).
11. Does not stand (F9).
12. True, under GF2's conversion and the CMOS floor (subject to F1).

## What the report withstood

- Every other cell of the A.1 table: A′, B, C and M, the sixteen, the common-duty costs and the paired moves.
- The A.2 rooms, including the D=2 rooms and the 2.5 Gb/s bottom-capacitance losses.
- All of A.4, recomputed (rounding of 0.1 ps and 0.005 apart). This includes way-out (c) from my own eye model: 0.0249 / 0.0150 UI at 0.364 pF, giving 1.0 / 5.0 and 3.0 / 7.0 ps. The linked `left_ui`: 0.4478, 0.4207 / 0.4407, 0.3795 / 0.3995 and 0.4534.
- All of the B.1 table and the B.3 slacks: 210.1 / 125.2, 335.1 / 248.6, and 218.7 / 352.0 ps.
- GF2's time constants are quoted correctly.
- The cold ratio is 1.4749. It remains an assumption: the bare pair was not run cold.

## What I did not check

- F1's gate definition of spacing as a positional band: gate-F1 is not among my permitted reads.
- How `sim/phases.py` applies the duty error.
- PLAN.md's rows, M.md and brief-machines-2.md: I relied on the rows' quotations of them.
- Whether a real pass-gate stage crosses at mid-overlap. Only a SPICE run with paired moves and per-clock duty would settle that.
- Of BQ's scripts I ran only `s4_sweep.py`; I read `s2_clocks.py`, `s6_sampler.py`, `s8_ideal_sampler.py` and `bq_eye.py`.
