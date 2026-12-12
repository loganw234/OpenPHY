Saved by the lead from BQ's message of 2026-12-10 (received about 04:17), word for word, by a script from the
session's transcript. BQ is the study agent on rows Q1 and Q2 (brief-BQ.md): arithmetic only, on the gate
writers' figures. Not yet read by a verifier. BQ gives "about 04:40" as the time of its last script; the
report arrived at about 04:17, so that time is not right. The lead's message about the owner's answer on
the sampler reached BQ after this report was written.

**BQ's report: whether the Q1 and Q2 pass lines can be met, and what the ways out cost**

Every figure below is printed by a script in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\BQ\`. All are `python -I`, each ran in under 7 s on the desktop, the last at about 04:40. The scripts are: `bq_eye.py` (module), `s1_pin.py`, `s2_clocks.py`, `s3_ideal.py` (run as `5 7` and as `2.5 7`), `s4_sweep.py`, `s5_budget.py`, `s6_sampler.py` and `s7_ways.py`. Every circuit figure is GF2's or GF3's, from schematics. I re-ran none of them.

## Summary

1. **F3, 5 Gb/s, 6 dB, top capacitance, line 0.9.** An ideal source cannot meet it if the allotted duty error may differ from clock to clock (0.8853, by the gate's own clock model), or if the windows use both edges of one clock. It meets it by 0.0053 UI (1.1 ps) only under the gate's sixteen arrangements, which use one duty error common to all four clocks.
2. **F3, 5 Gb/s, 3.5 dB, top capacitance.** An ideal source meets it with 0.6 ps (sum counting) or 4.6 ps (gate's rule) to spare. The one stage measured took 14.2 ps of its own at 2.5 Gb/s, so no stage like it fits any 5 Gb/s line as set. The 2.5 Gb/s lines leave an ideal source 3 to 22 ps.
3. **F2 resolve line.** 333.3 ps, and 400 ps (exactly 5 Gb/s), are both missed at ss 1.08 V at every temperature run, by 8.5 to 123 ps. 400 ps is met at ss 1.20 V and at typical. This is a circuit's shortfall, not an impossible line.
4. **F2 error ratio of 1e-13.** As GF2 converted it, the line cannot be met at all: it needs a time constant under 11.1 ps. The conversion is wrong for a data sampler, because a uniform density at the threshold means a closed eye. Under a conversion that fits an open eye, every measured condition meets it unless the input's noise scale at the sampler exceeds 40 mV. That rests on a voltage statement the budget does not make, and on a figure only M can give.

## A. The output stage (row Q2)

### A.1 How a clock error moves the bit boundaries (`s2_clocks.py`)

**Setup.** Clock k (k = 0 to 3) rises at k UI and falls at k+2 UI, so its period is 4 UI. Write r_k for how late its rise is, d_k for how much longer its high time is, and f_k = r_k + d_k for how late its fall is. B_j is how late the boundary between bit j−1 and bit j is. An ideal source's eye, folded at 1 UI, loses max(B) − min(B), because every boundary carries the same pad response. `s3_ideal.py` confirms the loss adds to the pad's loss to within 1e-4 UI.

The F1 gate defines the spacing figure as a positional band: max(mean+3sd) − min(mean−3sd). So "0.05 pp" means every clock's rise lies within a band 0.05 UI wide, and moving one clock by the whole 0.05 is a legal arrangement.

**Ways of forming the windows, and what each costs.** For S = 0.05 and duty 0.02:

| Model | How windows form | Boundary | Common duty costs | One clock moved ±S | Gate's sixteen give | Worst in the allotment |
|---|---|---|---|---|---|---|
| A (the gate's `ideal_eye` rule) | ck_j AND ck_(j−1); the later edge wins | B_j = max(r_j, f_(j+2)) | 0 | late: S; early: \|d\| | 0.020 to 0.050 | 0.050 common duty; **0.070** if one clock's duty differs (r3 = 0.05, d3 = 0.02); the sixteen do not find this |
| A′ / B | same windows, opening edge wins; or ck_j AND NOT ck_(j+1) (rise to rise) | B_j = r_j | 0 | S either way | 0.050 | 0.050 |
| C | fall to fall | B_j = f_(j+2) | 0 | S | 0.050 | 0.070 per-clock duty in a 0.02 band; 0.090 if each clock's duty is anywhere in ±0.02; neither found |
| D | two clocks, both edges (quadrature pair, XOR, or a tree whose last 2:1 uses both edges of one clock) | B = [r0, r1, f0, f1] | \|d\| | S | 0.020 to 0.070 | **0.070**, found |
| M (GF3's stub as built) | transmission gates whose pmos complements are other clocks | B_j ≈ (r_j + f_(j+2))/2 | 0 | S/2 | 0.025 every one | **0.050** when ck1 and ck3 move together, not found; 0.060 per-clock duty band; 0.070 each clock's duty anywhere in ±0.02 |

**Is the gate's rule right?**
- It is right for model A with a common duty error, and only for a late clock. An early clock costs \|d\| = 0.02, not 0.05.
- It is not the stage GF3 built. `sst_stub.py` (lines 5–7 and 179–184) uses transmission gates: nmos on clock k and pmos on clock k+2 on the node side; nmos on k+3 and pmos on k+1 on the data side. Window j therefore opens at min(r_j, f_(j+2)) and window j−1 closes at max(r_j, f_(j+2)). There is never a gap, only contention, which puts the crossing near mid-overlap: model M.
- The measurement agrees with M. At 2.5 Gb/s the stub's sixteen arrangements cost it 0.0285 to 0.0352 UI against 0.9420 with no clock error: a flat spread. Model A predicts two groups (0.02 and 0.05); M predicts all 0.025.
- The stage's worst arrangement (ck3 −0.05, duty −0.02) is one the rule prices at 0.02, yet it cost the stage 0.0352. So the `ideal_eye` figure printed "with the same arrangement" is not the ideal for the same topology.

**What is worst, and does the search find it?**
- Moving two complementary clocks together (ck1 and ck3, ring phases 2 and 6: a quadrature error, the natural error of a differential ring) costs 0.05 in models A, A′, C and M, and 0.07 in D. It is not among the sixteen.
- A duty error that differs between clocks gives 0.07 under the gate's own model A. That is exactly the "additive 0.07". It is not among the sixteen either; the README admits as much.
- The authority's argument that split arrangements give "less on any one" holds only for windows bounded by one edge of one clock.
- The gate applies duty as ±0.02. If "0.02 pp" means the range of the error, that is twice the allotment. Whether pp means the range or the magnitude is not written down.

### A.2 The budget shown whole (`s3_ideal.py`, `s1_pin.py`, `s4_sweep.py`)

- `bq_eye.py` reproduces GF3's figures to 1e-4: 0.9730, 0.9554 and 0.9053.
- Pattern order 6 against order 7 makes no difference to four decimals. VS's caveat in R2 is resolved.
- "Room" is the ideal source's width under the worst arrangement, less 0.9: what is left for a real stage.
- "Sum" means a clock spread of S + 0.02 (model A with one clock's duty differing, or model D). "Rule" means a spread of S (the gate's sixteen under model A).

| Rate | dB | C a side (pF) | Ideal loss to the pad alone (UI) | Room, sum | Room, rule |
|---|---|---|---|---|---|
| 5 | 3.5 | 1.016 (top) | 0.0271 | +0.0029 (0.6 ps) | +0.0229 (4.6 ps) |
| 5 | 6 | 1.016 (top) | 0.0447 | **−0.0147 (−2.9 ps)** | +0.0053 (1.1 ps) |
| 5 | 3.5 | 0.484 (bottom) | 0.0174 | +0.0126 | +0.0326 |
| 5 | 6 | 0.484 (bottom) | 0.0288 | +0.0012 | +0.0212 |
| 2.5 | 3.5 | 1.016 | 0.0136 | +0.0164 (6.6 ps) | +0.0364 (14.6 ps) |
| 2.5 | 6 | 1.016 | 0.0224 | +0.0076 (3.0 ps) | +0.0276 (11.0 ps) |
| 2.5 | 3.5 | 0.484 | 0.0087 | +0.0213 | +0.0413 |
| 2.5 | 6 | 0.484 | 0.0144 | +0.0156 | +0.0356 |

- **At 2.5 Gb/s with the budget's own D=2 spacing of 0.035 (not the 0.05 F3 applies):** the rooms at top capacitance are +0.0314 / +0.0514 (3.5 dB) and +0.0226 / +0.0426 (6 dB).
- **Under model M with the sixteen:** add 0.025 to the rule column. With the paired move, M equals the rule column.
- **The 1 nH bond wire alone** sets a floor of 0.014 UI at 6 dB even at 0.01 pF (`s4`).
- **What the one stage took.** At 2.5 Gb/s, 6 dB, top capacitance, it took 0.9776 − 0.9420 = 0.0356 UI = 14.24 ps of its own. At 5 Gb/s that would be 0.0712 UI.
  - Even with no clock error, 5 Gb/s, 6 dB, top capacitance leaves an ideal source only 0.0553 UI. So a stage of that kind meets no 5 Gb/s line as set, by either counting, if its loss adds.
  - At 2.5 Gb/s it did not add fully. The stage's total was 0.0708 against the 0.0856 that "own loss + 0.05" would give.
- **Plainly:**
  - 5 Gb/s, 6 dB, top capacitance, line 0.9 cannot be met by any source if duty may differ between clocks, or if the windows are of type D.
  - Under the sixteen as they stand, it leaves a real stage 1.1 ps if losses add.
  - The 5 Gb/s 3.5 dB lines and every 2.5 Gb/s line are meetable in principle.

### A.3 What the protocols leave (FINDINGS only; `s5_budget.py`)

FINDINGS has no transmit eye-width or transmit jitter limit for PCI Express at 5 GT/s or for USB at 5 Gb/s. Section 2.5 says neither standard was read. I stop there for the protocol limit itself.

What FINDINGS does hold, set against `eye_width_at_ber_ui` = 0.7593 (a transmit total jitter of 0.2407 UI = 48.1 ps at 5 Gb/s):
- **USB receiver-test stimulus** (2.3: 40 ps sinusoidal plus 2.42 ps RMS, taken at 1e-12): 0.3702 UI. The transmit allotment is smaller, but this is a receiver's tolerance, not a transmit limit.
- **The measured 130 nm transmitter** (item 49, 4.8 Gb/s): TJ under 52 ps, which is 0.26 UI at 5 Gb/s, an eye of 0.74. Its DJ of 28 ps (0.14 UI) is above our 0.1 UI bounded allotment. Its own figures are not dual-Dirac consistent: 28 + 2Q·2.3 = 60.4 ps, more than 52.
- **PCI Express 5 GT/s low-frequency jitter limit** (2.4, read once): 3.0 ps RMS, a band-limited figure.

Bounded room at a fixed 0.7593, by random allotment:

| Random allotment | Bounded room (UI) | Simulated line |
|---|---|---|
| 1.27 ps (item 16) | 0.1514 | 0.849 |
| 1.5 ps | 0.1352 | 0.865 |
| 2.0 ps (the allotment) | 0.1000 | 0.900 |
| 2.3 ps (item 49) | 0.0789 | 0.921 |
| 3.0 ps | 0.0297 | 0.970 |

Anchored instead at item 49's 0.26 UI: bounded 0.1193 at 2.0 ps, 0.0982 at 2.3 ps.

### A.4 The ways out, priced at 5 Gb/s (`s7_ways.py`, `s5_budget.py`)

`budget.py`'s `used_ui` and `left_ui` do not depend on any transmit allotment, so no way out moves them: 5 Gb/s stays at 0.6565 / 0.3435 and 2.5 Gb/s at 0.8585 / 0.1415. The `left_ui` figures below are from my linked reading in `s5_budget.py`, which feeds the transmitter's own allotment into the 5 Gb/s receive row with no channel ISI.

| Way out | Line | Room, sum | Room, rule | tx_bounded | eye_width_at_ber | left_ui (linked) |
|---|---|---|---|---|---|---|
| (a) 6 dB line lowered by the 6-vs-3.5 dB pad difference | 0.8824 | 0.6 ps | 4.6 ps | 0.1176 | 0.7417 | about 0.445 |
| (a′) explicit stage allotment of 0.03: 1 − pad − clock − 0.03 | 0.8553 (sum) / 0.8753 (rule) | 6 ps by construction | 6 ps by construction | 0.145 / 0.125 | 0.715 / 0.735 | 0.42 to 0.45 |
| (a′) stage allotment of 0.0712 (the 14 ps measured) | 0.8141 (sum) / 0.8341 (rule) | 14.2 ps by construction | 14.2 ps by construction | 0.186 / 0.166 | 0.673 / 0.693 | about 0.38 / 0.395 |
| (b) random 2.0 → 1.5 ps, moved to bounded | 0.8648 | 4.1 ps (6 dB), 7.6 ps (3.5 dB) | 8.1 ps (6 dB), 11.6 ps (3.5 dB) | 0.1352 | 0.7593 | 0.4535 |
| (c) D16 pad, 0.234 + 0.13 pF = 0.364 pF | 0.9 | 1.0 ps (6 dB), 3.0 ps (3.5 dB) | 5.0 ps (6 dB), 7.0 ps (3.5 dB) | unchanged | unchanged | unchanged |
| (d) 6 dB only at 2.5 Gb/s; 5 Gb/s at 3.5 dB, top capacitance | 0.9 | 0.6 ps | 4.6 ps | unchanged | unchanged | unchanged |
| (e) spacing S = 0.03 (ring's share only, if the transmit clocks do not pass the rotator) | 0.9 | 1.1 ps (6 dB) | 5.1 ps (6 dB) | unchanged | unchanged | unchanged |
| (b)+(c) | 0.8648 | 8.0 ps (6 dB) | 12.0 ps (6 dB) | 0.1352 | 0.7593 | 0.4535 |
| (b)+(c)+(e) | 0.8648 | 12.0 ps (6 dB), 14.0 ps (3.5 dB) | 16.0 ps (6 dB), 18.0 ps (3.5 dB) | 0.1352 | 0.7593 | 0.4535 |

What must be measured, or read, for each to be real:
- **(a) and (a′):** a stage's own closure at 5 Gb/s. None has opened.
- **(b):** a 1.5 ps transmit clock on a ring. Measured references are 1.27 to 2.3 ps on 90 to 130 nm, and none is ours.
- **(c):** the pad as designed with the lane (D16). FINDINGS 33's 587 ohm in IHP's analog pad may mean its pad pin sees much less than 0.766 pF; that is unread.
- **(d):** FINDINGS holds only "a −6 dB setting" at 5 GT/s, read once. Whether 3.5 dB is allowed there is not in FINDINGS.
- **(e):** that the transmit clocks do not pass the rotator. That is my reading of D6 and D9, not established.

Q2's (d), lowering an assumption to fit a line, has a defensible basis only in (c) and (e).

## B. The sampler (row Q1; `s6_sampler.py`)

### B.1 Resolve

0.9/0.1 times are GF2's, with stage 1 loaded by a copy of itself and four inverters. "Extracted" means divided by 0.8432, which is D13's ring ratio applied to a sampler's delay: an assumption.

| Condition | 1.5 GHz time | vs 333.3 | 1.25 GHz time | vs 400 | vs 400, extracted |
|---|---|---|---|---|---|
| ss 1.08 V 125 C | 440.0 | +106.7 | 454.4 | +54.4 | +138.9 |
| ss 1.08 V 85 C | 446.6 | +113.3 | 458.1 | +58.1 | +143.3 |
| ss 1.08 V 27 C | 456.6 | +123.3 | 464.9 | +64.9 | +151.4 |
| ss 1.20 V 125 C | 346.6 | +13.3 | 345.9 | −54.1 | +10.2 |
| tt 1.20 V 25 C | 278.5 | −54.8 | 280.6 | −119.4 | −67.2 |

The kept stub, loaded by four inverters only, at 1.5 GHz: 420.2 / 408.5 ps. That is 86.9 / 75.2 ps over 333.3, and 20.2 / 8.5 ps over 400.

- **What 5 Gb/s needs:** 400 ps at 1.25 GHz. It is missed at ss 1.08 V by 8.5 to 64.9 ps on schematic.
- **What 6 Gb/s adds:**
  - 66.7 ps less time.
  - A final-decision input 3.5 times larger at 125 C (6.657 against 1.921 mV) and 2.4 times larger at 27 C (12.42 against 5.202 mV).

### B.2 The error-ratio conversion

**GF2's conversion.** ER = d_min / 25 mV, which is a density of 1/(50 mV) at the threshold. It needs τ < 333.3 / 29.93 = 11.13 ps even if the smallest input resolves instantly. A uniform density over ±25 mV puts the input on the wrong side half the time: it describes a closed eye, so it does not fit a data sampler. For an edge sampler it is the right order: the edge sampler's density at zero is 0.4 to 3.2 times the uniform one at a slope of 1 mV/ps.

**Mine, for a data sampler.** A metastability error needs \|v\| < d_f, where v is the input at the sampling instant and d_f is GF2's "final d". So P_meta = P(\|v\| < d_f).
- **Reading R1.** The 50 mV pp smallest input is the eye at the sampler at 1e-12, with a Gaussian-like tail of scale σ_v below it. Then P(v < d_f) = Qf(7.0345 + (25 − d_f)/σ_v) ≤ 1e-13, which gives **d_f ≤ 25 − 0.3143·σ_v mV**.
- **Reading R2 (harsher).** The 1e-12 contour sits at the threshold itself, so the eye has just closed at the BER. Then **d_f ≤ 0.0133·σ_v**.
- σ_v, or the density of v near the threshold, is the figure only M's link model, with a receive front end, can give.
- By the budget's own timing figures at 5 Gb/s, the sampling instant is 10.9σ beyond the 1e-12 timing contour (P ≈ 1.4e-72). By those figures, data-sampler metastability is negligible for any d_f below 25 mV, provided the voltage eye is open.

GF2's final d set against both readings:

| Condition | final d, 1.5 GHz (mV) | final d, 1.25 GHz (mV) | R1: largest σ_v (1.5 / 1.25 GHz) | R2: smallest σ_v (1.5 / 1.25 GHz) |
|---|---|---|---|---|
| ss 1.08 V 125 C | 6.657 | 1.921 | 58.4 / 73.4 mV | 500 / 144 mV |
| ss 1.08 V 85 C | 8.727 | 2.926 | 51.8 / 70.2 mV | 656 / 220 mV |
| ss 1.08 V 27 C | 12.42 | 5.202 | 40.0 / 63.0 mV | 934 / 391 mV |
| ss 1.20 V 125 C | 0.944 | 0.162 | 76.5 / 79.0 mV | 71 / 12.2 mV |
| tt 1.20 V 25 C | 0.140 | 0.0175 | 79.1 / 79.5 mV | 10.5 / 1.32 mV |

For scale, an eye exactly at the smallest input with all of its spread Gaussian has σ_v = 3.55 mV. That meets R1 at every condition. Under R2 it is met only at typical at 1.25 GHz.

**Edge sampler.** A late decision is a stale phase-detector vote, not a bit error (GF2's belief, not measured). The fraction of stale votes is 2·d_f·ρ·g0/S. At ss 125 C, 1.25 GHz, S = 1 mV/ps it is 3% (with USB's 40 ps sinusoid) to 24% (random jitter only). S, the input's slope at the crossing, is not in the budget. This belongs to M as a loss of detector gain, plus a separate check of the output latch's own metastability, which is not measured.

### B.3 The retimer route

A retimer taking the answer one lane period after the edge would have to meet:
- **Setup** below the slack left at the worst condition (27 C): 335.1 ps at 1.25 GHz (248.6 extracted) and 210.1 ps at 1.5 GHz (125.2 extracted).
- **Its own clock-to-output plus the next stage's setup** within one period. The kit flip-flop's 448 ps (ss, 125 C) leaves 352 ps at 1.25 GHz and 219 ps at 1.5 GHz; cold was not run.
- **Hold** under the sampler's minimum clock-to-output.

Neither the retimer's setup and hold nor the sampler's minimum clock-to-output is measured, and the fast corner was not run.
- **Latency:** +4 UI is 0.2 of a word, so 2.2 words. M measured 3 and 4 words missing nothing, on seeds that are not the gate's, so 2.2 is believed fine but not run.
- **Metastability:** a retimer does not improve d_f. GF2 measured the chains saturating. d_f is defined 5 ps before the next edge, so a real setup raises it; by how much is not measured.

## Errors in the lead's rows and in the budget

1. **`budget.py` lines 253–255.** The check allows 0.07 of 0.10 and leaves 0.030 for "pad settling". An ideal source loses 0.0447 to the pad alone at 5 Gb/s, 6 dB, top capacitance, so the allotment is overspent and the check cannot see it.
2. **Q2(0), "This alone decides whether an ideal source can meet the 6 dB line".** Incomplete. The answer also depends on whether the duty error is common to the four clocks (a choice of stimulus), and on how the windows are formed. By the gate's own model, one clock with its own duty error gives 0.8853.
3. **The gate's clock rule does not describe GF3's stub.** The stub uses transmission gates (model M). The measured costs of the sixteen (flat at 0.0285 to 0.0352) fit M, not the rule. Also, "one clock 0.05 UI late costs 0.05" holds only for a late clock: under the same rule an early clock costs 0.02.
4. **The gate's sixteen miss paired moves of complementary clocks** (0.05 in every model; twice what the sixteen give under M) and per-clock duty (0.07 under A).
5. **R2's order-6 against order-7 caveat.** No difference to four decimals (`s4`).
6. **`budget.py`'s `used_ui` and `left_ui` contain no transmit term.** Q2(a)'s "shown to close or not" cannot be shown with the script as written. At 5 Gb/s the incoming term is USB's test stimulus (TJ 0.3702), which is larger than the transmitter's own 0.2407.
7. **There is no receive voltage budget.** Nothing says the 50 mV pp is the eye at 1e-12. Q1(a)'s conversion turns on that statement.
8. **Q1(b): "the budget may not close ... 12.42 mV, half of the 25 mV".** Under reading R1, 12.42 mV meets the line unless σ_v > 40 mV. The figure is not a closure test.
9. **The 0.07 used at 2.5 Gb/s** (Q0, and the "0.872" in Q2(0)). The budget's own D=2 figure is 0.055, which gives 0.887. That is still under 0.9.
10. **Q3: "the output stage's passing control alone took 1891 s".** 1891 s was the first run, before the rule changed. The kept control took 1557 s.
11. **The targets file's `transmit_clock_note`** compares a whole-band 2.0 ps with a low-frequency 3.0 ps limit. PLAN D11 already warns that the bands differ.

## What I could not settle, and what would settle it

- **Which boundary model a real stage follows at 5 Gb/s:** run the stub at 2.5 Gb/s with paired moves and per-clock duty added to the sixteen.
- **Whether the transmit clocks pass the rotator:** the lead's reading of D6 and D9.
- **The transmit limits for PCI Express at 5 GT/s and USB at 5 Gb/s, and whether 3.5 dB is allowed at 5 GT/s:** the standards, which are unread.
- **The capacitance in front of the analog pad's 587 ohm resistor:** the pad's netlist.
- **The package** (QFN lead of 0.32 to 0.35 pF and 0.74 to 1.12 nH; FINDINGS 48) is not in the pad model.
- **σ_v and the slope S:** M's link model plus a receive front end.
- **The rest of the sampler's figures:** the output latch's regeneration, the retimer's setup and hold, the sampler's minimum clock-to-output, the fast corner, and −40 C.

## Recommendation (BQ's own, apart from the findings)

1. **Write in the targets file that the clock errors are applied to the clocks, never added.** Add four paired moves and per-clock duty arrangements to the gate's search.
2. **Make the transmit line depend on the de-emphasis and the capacitance:** 1 − (ideal pad loss + clock spread + an explicit stage allotment), computed in `budget.py`. Put the transmitter into the link closure so the change is priced.
3. **Take the stage allotment from evidence, not 0.**
4. **Work (b) and (c) in parallel.** Together they give 8 to 12 ps at 6 dB.
5. **For F2, adopt a line on d_f.** State the voltage contract (50 mV pp at 1e-12) in the budget, ask M for σ_v, and keep the edge sampler as a stale-vote fraction fed to M.
