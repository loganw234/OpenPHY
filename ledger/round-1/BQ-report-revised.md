Saved by the lead from BQ's second message of 2026-12-10 (received about 04:19), word for word, by a script from
the session's transcript. BQ revised its report after the lead's message carrying the owner's answer on the
sampler's clock: section B.0, summary items 3 and 4, error 12 and recommendations 4 and 5 are new or changed;
some tables are shortened. This is the report the lead would act on. Not yet read by a verifier.

**BQ's report, revised for the owner's answer on the sampler's clock**

The owner's answer is "Hold to 6 if able, settling with 5 if unable", which the lead reads as: F2's row stands at 1.5 GHz, and drops to 1.25 GHz only if a verified measured attempt fails. B now starts with what an ideal or near-ideal sampler can meet at each clock; the rest of the report is unchanged in substance.

Every figure is printed by a script in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\BQ\`. All are `python -I`, each ran in under 7 s on the desktop, the last at 04:17. The scripts are: `bq_eye.py` (module), `s1_pin.py`, `s2_clocks.py`, `s3_ideal.py` (run as `5 7` and as `2.5 7`), `s4_sweep.py`, `s5_budget.py`, `s6_sampler.py`, `s7_ways.py` and `s8_ideal_sampler.py`. Every circuit figure is GF2's or GF3's, from schematics. I re-ran none of them.

## Summary

1. **F3, 5 Gb/s, 6 dB, top capacitance, line 0.9.** An ideal source cannot meet it if the allotted duty error may differ from clock to clock (0.8853, by the gate's own clock model), or if the windows use both edges of one clock. It meets it by 0.0053 UI (1.1 ps) only under the gate's sixteen arrangements, which use one duty error common to all four clocks.
2. **F3, 5 Gb/s, 3.5 dB, and every 2.5 Gb/s line.** Meetable by an ideal source. The one stage measured took 14.2 ps of its own at 2.5 Gb/s, so no stage like it fits any 5 Gb/s line as set.
3. **F2 error ratio of 1e-13, under the gate's conversion.** No sampler on this kit can meet it at either clock. It needs a time constant of at most 11.1 ps at 1.5 GHz and 13.4 ps at 1.25 GHz. The kit's floor is a time constant of 49 to 64 ps at ss 1.08 V 125 C, and 26.7 to 31.7 ps even at typical. A failure there is the line's, not the circuit's. Under a conversion that fits an open eye, the line is met at every measured condition unless the input's noise scale exceeds 40 mV.
4. **F2 resolve.** A near-ideal latch on the kit's floor meets 333.3 ps (174 to 227 ps hot). It is marginal cold at 1.5 GHz (256 to 334 ps, on an assumed cold floor) and meets 400 ps. So a resolve failure at 1.5 GHz hot is the circuit's; cold it is not yet separable. The stub misses both clocks at ss 1.08 V by 8.5 to 123 ps.

## A. The output stage (row Q2)

### A.1 How a clock error moves the bit boundaries (`s2_clocks.py`)

**Setup.** Clock k (k = 0 to 3) rises at k UI and falls at k+2 UI, so its period is 4 UI. Write r_k for how late its rise is, d_k for how much longer its high time is, and f_k = r_k + d_k for how late its fall is. B_j is how late the boundary between bit j−1 and bit j is. An ideal source's eye, folded at 1 UI, loses max(B) − min(B), because every boundary carries the same pad response. `s3_ideal.py` confirms the loss adds to the pad's loss to within 1e-4 UI.

F1's gate defines the spacing figure as a positional band: max(mean+3sd) − min(mean−3sd). So "0.05 pp" means every clock's rise lies within a band 0.05 UI wide.

**Ways of forming the windows, and what each costs.** For S = 0.05 and duty 0.02:

| Model | How windows form | Boundary | Common duty costs | One clock moved ±S | Gate's sixteen give | Worst in the allotment |
|---|---|---|---|---|---|---|
| A (the gate's `ideal_eye` rule) | ck_j AND ck_(j−1); the later edge wins | B_j = max(r_j, f_(j+2)) | 0 | late: S; early: \|d\| | 0.02 to 0.05 | **0.07** if one clock's duty differs (r3 = 0.05, d3 = 0.02); the sixteen do not find this |
| A′ / B | same windows, opening edge wins; or rise-to-rise windows | B_j = r_j | 0 | S | 0.05 | 0.05 |
| C | fall to fall | B_j = f_(j+2) | 0 | S | 0.05 | 0.07 per-clock duty in a 0.02 band; 0.09 if each clock's duty is anywhere in ±0.02; neither found |
| D | two clocks, both edges (quadrature pair, XOR, or a tree's last 2:1 on both edges of one clock) | B = [r0, r1, f0, f1] | \|d\| | S | 0.02 to 0.07 | **0.07**, found |
| M (GF3's stub as built) | transmission gates, pmos complements from other clocks | B_j ≈ (r_j + f_(j+2))/2 | 0 | S/2 | 0.025 every one | **0.05** when ck1 and ck3 move together, not found; 0.06 per-clock duty band |

**Is the gate's rule right?**
- It is right only for model A with a common duty error, and only for a late clock. An early clock costs 0.02, not 0.05.
- GF3's stub (`sst_stub.py` lines 5–7 and 179–184) puts nmos on clock k and pmos on clock k+2. Windows therefore always overlap and never gap: model M.
- The measurement agrees with M. The stub's sixteen arrangements cost it a flat 0.0285 to 0.0352 UI at 2.5 Gb/s. Model A predicts two groups (0.02 and 0.05); M predicts all 0.025.
- The stage's worst arrangement (ck3 −0.05, duty −0.02) is one the rule prices at 0.02, yet it cost the stage 0.0352.

**What is worst, and does the search find it?**
- Moving two complementary clocks together (ck1 and ck3, ring phases 2 and 6: a quadrature error) costs 0.05 in models A, A′, C and M, and 0.07 in D. It is not among the sixteen.
- A duty error that differs between clocks gives 0.07 under model A. It is not among the sixteen either.
- The gate applies duty as ±0.02. If "0.02 pp" means the range of the error, that is twice the allotment; the reading is not written down.

### A.2 The budget shown whole (`s3_ideal.py`, `s1_pin.py`, `s4_sweep.py`)

- `bq_eye.py` reproduces GF3's 0.9730, 0.9554 and 0.9053 to 1e-4.
- Pattern order 6 against order 7 makes no difference to four decimals.
- "Room" is the ideal source's width under the worst arrangement, less 0.9: what is left for a real stage.
- "Sum" means a clock spread of S + 0.02. "Rule" means a spread of S.

| Rate | dB | C a side (pF) | Ideal loss to the pad alone (UI) | Room, sum | Room, rule |
|---|---|---|---|---|---|
| 5 | 3.5 | 1.016 | 0.0271 | +0.0029 (0.6 ps) | +0.0229 (4.6 ps) |
| 5 | 6 | 1.016 | 0.0447 | **−0.0147 (−2.9 ps)** | +0.0053 (1.1 ps) |
| 5 | 3.5 | 0.484 | 0.0174 | +0.0126 | +0.0326 |
| 5 | 6 | 0.484 | 0.0288 | +0.0012 | +0.0212 |
| 2.5 | 3.5 | 1.016 | 0.0136 | +0.0164 (6.6 ps) | +0.0364 |
| 2.5 | 6 | 1.016 | 0.0224 | +0.0076 (3.0 ps) | +0.0276 (11.0 ps) |
| 2.5 | 3.5 | 0.484 | 0.0087 | +0.0213 | +0.0413 |
| 2.5 | 6 | 0.484 | 0.0144 | +0.0156 | +0.0356 |

- **At 2.5 Gb/s with the budget's own D=2 spacing of 0.035:** the rooms at top capacitance are +0.0314 / +0.0514 (3.5 dB) and +0.0226 / +0.0426 (6 dB).
- **Under model M with the sixteen:** add 0.025 to the rule column.
- **The 1 nH bond wire alone** costs 0.014 UI at 6 dB, even at 0.01 pF.
- **What the one stage took.** At 2.5 Gb/s, 6 dB, top capacitance, it took 0.0356 UI = 14.24 ps of its own. At 5 Gb/s that would be 0.0712 UI, more than the 0.0553 an ideal source has there with no clock error at all.
  - At 2.5 Gb/s its losses did not add fully: its total was 0.0708, not 0.0856.
- **Plainly:** 5 Gb/s, 6 dB, top capacitance cannot be met by any source under per-clock duty or type-D windows, and leaves 1.1 ps under the sixteen. The rest are meetable in principle.

### A.3 What the protocols leave (FINDINGS only; `s5_budget.py`)

FINDINGS holds no transmit eye or transmit jitter limit for PCI Express at 5 GT/s or for USB at 5 Gb/s (section 2.5). I stop there for the limit itself.

`eye_width_at_ber_ui` = 0.7593 means a transmit total jitter of 48.1 ps at 5 Gb/s. Against what FINDINGS does hold:
- **USB receiver-test stimulus** (2.3), taken at 1e-12: 0.3702 UI. This is a receiver's tolerance, not a transmit limit.
- **The measured 130 nm transmitter** (item 49): TJ under 52 ps, which is 0.26 UI at 5 Gb/s. Its DJ of 28 ps (0.14 UI) is above our 0.1 UI bounded allotment. Its own figures are not dual-Dirac consistent: DJ + 2Q·RJ = 60.4 ps.

Bounded room at a fixed 0.7593, by random allotment:

| Random allotment | Bounded room (UI) |
|---|---|
| 1.27 ps (item 16) | 0.151 |
| 1.5 ps | 0.135 |
| 2.0 ps (the allotment) | 0.100 |
| 2.3 ps (item 49) | 0.079 |
| 3.0 ps (PCIe low-frequency limit, band-limited) | 0.030 |

Anchored instead at item 49's 0.26 UI: 0.119 at 2.0 ps, 0.098 at 2.3 ps.

### A.4 The ways out, priced at 5 Gb/s (`s7_ways.py`, `s5_budget.py`)

`budget.py`'s `used_ui` and `left_ui` contain no transmit term, so none of these moves them: 5 Gb/s stays at 0.6565 / 0.3435. The `left_ui` figures below are from my linked reading in `s5_budget.py`, which feeds the transmitter's own allotment into the 5 Gb/s receive row with no channel ISI.

| Way out | Line | Room at 6 dB, top (sum / rule) | eye_width_at_ber | left_ui (linked) |
|---|---|---|---|---|
| (a) 6 dB line lowered by the 6-vs-3.5 dB pad difference | 0.8824 | 0.6 / 4.6 ps | 0.7417 | about 0.445 |
| (a′) explicit stage allotment of 0.03 | 0.855 / 0.875 | 6 ps by construction | 0.715 / 0.735 | 0.42 to 0.45 |
| (a′) stage allotment of 0.0712 (the 14 ps measured) | 0.814 / 0.834 | 14.2 ps by construction | 0.673 / 0.693 | about 0.38 / 0.395 |
| (b) random 2.0 → 1.5 ps, moved to bounded | 0.8648 | 4.1 / 8.1 ps (3.5 dB: 7.6 / 11.6) | 0.7593 | 0.4535 |
| (c) D16 pad, 0.234 + 0.13 = 0.364 pF | 0.9 | 1.0 / 5.0 ps (3.5 dB: 3.0 / 7.0) | unchanged | unchanged |
| (d) 6 dB only at 2.5 Gb/s; 5 Gb/s at 3.5 dB | 0.9 | 0.6 / 4.6 ps at 3.5 dB | unchanged | unchanged |
| (e) spacing S = 0.03 (ring's share only, if the transmit clocks do not pass the rotator) | 0.9 | 1.1 / 5.1 ps | unchanged | unchanged |
| (b)+(c) | 0.8648 | 8.0 / 12.0 ps | 0.7593 | 0.4535 |
| (b)+(c)+(e) | 0.8648 | 12.0 / 16.0 ps (3.5 dB: 14.0 / 18.0) | 0.7593 | 0.4535 |

What must be measured, or read, for each to be real:
- **(a) and (a′):** a stage's own closure at 5 Gb/s.
- **(b):** a 1.5 ps ring transmit clock.
- **(c):** the pad as designed with the lane. FINDINGS 33's 587 ohm may mean the analog pad's pin sees far less than 0.766 pF; unread.
- **(d):** whether 3.5 dB is allowed at 5 GT/s. FINDINGS has only a −6 dB setting there, read once.
- **(e):** the plan's transmit clock path.

## B. The sampler (row Q1)

### B.0 Which lines an ideal or near-ideal sampler can meet as set (`s8_ideal_sampler.py`)

**How "near-ideal" is defined.**
- The time constant is the kit's floor: GF2's bare cross-coupled pairs, 49 to 64 ps at ss 1.08 V 125 C and 26.7 to 31.7 ps at typical.
- Cold, that floor is scaled by the stub's own 125 C to 27 C ratio (×1.47). This is an assumption: the bare pair was not run cold.
- The latch regenerates purely from 25 mV to 0.8 of the supply, differential, with no reset delay and no load delay. That takes about 3.54 time constants.

| Line | 1.5 GHz (held, per the owner) | 1.25 GHz (fall-back) |
|---|---|---|
| Resolve, ss 1.08 V 125 C | 174 to 227 ps against 333.3: **meetable** | against 400: meetable |
| Resolve, ss 1.08 V 27 C (cold floor assumed) | 256 to 334 ps: **marginal** | meetable |
| Resolve, typical | 97 to 116 ps: meetable | meetable |
| Error ratio 1e-13, gate's conversion | needs τ ≤ 11.1 ps; floor is 49 to 64 ps: **unmeetable by any sampler on this kit** | needs τ ≤ 13.4 ps: **unmeetable** |
| Error ratio, R1 conversion (B.2) | met by the stub itself unless σ_v > 40 mV (cold) or 58 mV (125 C) | unless σ_v > 63 to 73 mV |
| Offset (45 mV) and 3 GHz input | do not depend on the clock; the stub passed both (28.97 mV; 0.983) | same |

**So a failure at 1.5 GHz is the line's, not the circuit's, for the error ratio as converted.** It would be so at 1.25 GHz too: lowering the clock does not rescue that line. For resolve, a hot failure is the circuit's. Cold, a near-ideal latch has at most about 77 ps to spare, and possibly none. To make that separable, run a bare latch at ss 1.08 V, 27 C and −40 C.

### B.1 Resolve, measured (`s6_sampler.py`)

"Extracted" means divided by 0.8432, which is D13's ring ratio applied to a sampler's delay: an assumption.

| Condition | 1.5 GHz time | vs 333.3 | 1.25 GHz time | vs 400 | vs 400, extracted |
|---|---|---|---|---|---|
| ss 1.08 V 125 C | 440.0 | +106.7 | 454.4 | +54.4 | +138.9 |
| ss 1.08 V 85 C | 446.6 | +113.3 | 458.1 | +58.1 | +143.3 |
| ss 1.08 V 27 C | 456.6 | +123.3 | 464.9 | +64.9 | +151.4 |
| ss 1.20 V 125 C | 346.6 | +13.3 | 345.9 | −54.1 | +10.2 |
| tt 1.20 V 25 C | 278.5 | −54.8 | 280.6 | −119.4 | −67.2 |

The kept stub, loaded by four inverters only, at 1.5 GHz: 420.2 / 408.5 ps. That is 86.9 / 75.2 ps over 333.3, and 20.2 / 8.5 ps over 400.

- Against the near-ideal 174 to 227 ps, the stub's time constant (55.21 ps) is near the floor. The difference is its fixed delay: an intercept of about 201 ps, from reset, the input pair and the output latch. That is where a 1.5 GHz design must find time.
- **What 6 Gb/s adds over 5 Gb/s:**
  - 66.7 ps less time.
  - A final-decision input 3.5 times larger at 125 C (6.657 against 1.921 mV) and 2.4 times larger at 27 C (12.42 against 5.202 mV).

### B.2 The error-ratio conversion

**GF2's conversion.** ER = d_min / 25 mV, which is a uniform density at the threshold. That puts the input on the wrong side half the time: it describes a closed eye, so it does not fit a data sampler.

**Mine, for a data sampler.** A metastability error needs \|v\| < d_f, where v is the input at the sampling instant and d_f is GF2's "final d". So P_meta = P(\|v\| < d_f).
- **Reading R1.** The 50 mV pp smallest input is the eye at the sampler at 1e-12, with a Gaussian-like tail of scale σ_v below it. That gives **d_f ≤ 25 − 0.3143·σ_v mV**.
- **Reading R2 (harsher).** The 1e-12 contour sits at the threshold itself. That gives **d_f ≤ 0.0133·σ_v**.
- σ_v is a figure only M's link model, with a receive front end, can give.
- By the budget's own timing at 5 Gb/s, the sampling instant sits 10.9σ beyond the 1e-12 contour (P ≈ 1.4e-72).

| Condition | final d, 1.5 GHz (mV) | final d, 1.25 GHz (mV) | R1: largest σ_v (1.5 / 1.25 GHz) | R2: smallest σ_v (1.5 / 1.25 GHz) |
|---|---|---|---|---|
| ss 1.08 V 125 C | 6.657 | 1.921 | 58.4 / 73.4 mV | 500 / 144 mV |
| ss 1.08 V 85 C | 8.727 | 2.926 | 51.8 / 70.2 mV | 656 / 220 mV |
| ss 1.08 V 27 C | 12.42 | 5.202 | 40.0 / 63.0 mV | 934 / 391 mV |
| ss 1.20 V 125 C | 0.944 | 0.162 | 76.5 / 79.0 mV | 71 / 12.2 mV |
| tt 1.20 V 25 C | 0.140 | 0.0175 | 79.1 / 79.5 mV | 10.5 / 1.32 mV |

For scale, an eye exactly at the smallest input with all of its spread Gaussian has σ_v = 3.55 mV. That meets R1 everywhere; under R2 it is met only at typical at 1.25 GHz.

**Edge sampler.** A late decision is a stale phase-detector vote, not a bit error (GF2's belief). The fraction of stale votes is 2·d_f·ρ·g0/S. At ss 125 C, 1.25 GHz, S = 1 mV/ps it is 3% to 24%. S, the input's slope at the crossing, is unknown. This belongs to M as a loss of detector gain, plus a check of the output latch, which is not measured.

### B.3 The retimer route

A retimer taking the answer one lane period after the edge would have to meet:
- **Setup** below the slack at 27 C: 210.1 ps at 1.5 GHz (125.2 extracted) and 335.1 ps at 1.25 GHz (248.6 extracted).
- **Its own clock-to-output plus the next stage's setup** within one period. The kit flip-flop's 448 ps leaves 219 ps at 1.5 GHz and 352 ps at 1.25 GHz.
- **Hold** under the sampler's minimum clock-to-output. Neither is measured, and the fast corner was not run.

It adds 0.2 of a word of latency, so 2.2 words. M measured 3 and 4 words missing nothing, on seeds that are not the gate's, so this is believed fine but not run. It relaxes only the resolve line. It does not improve d_f (GF2 measured the chains saturating), and its setup raises d_f by an amount not measured.

## Errors in the lead's rows and in the budget

1. **`budget.py` lines 253–255.** The check leaves 0.030 for "pad settling", but an ideal source loses 0.0447 to the pad alone at 5 Gb/s, 6 dB, top capacitance. The check cannot see it.
2. **Q2(0), "This alone decides".** Incomplete: the answer also depends on whether the duty error is common to the four clocks, and on how windows are formed. Per-clock duty gives 0.8853 under the gate's own model.
3. **The gate's clock rule is not GF3's stub.** The stub is model M; the measured costs of the sixteen fit M. An early clock costs 0.02 under the rule, not 0.05.
4. **The sixteen miss paired moves** of complementary clocks (0.05) and per-clock duty (0.07).
5. **R2's order-6 against order-7 caveat.** No difference.
6. **`budget.py`'s link closure has no transmit term**, so Q2(a)'s "shown to close or not" cannot be computed by it.
7. **There is no receive voltage budget.** Nothing says the 50 mV pp is the eye at 1e-12; Q1(a) turns on that statement.
8. **Q1(b): "12.42 mV, half of the 25 mV".** Not a closure test. Under R1 it passes unless σ_v > 40 mV.
9. **The 0.07 used at 2.5 Gb/s.** The budget's own D=2 figure is 0.055, which gives 0.887 against the "0.872" in Q2(0).
10. **Q3: "1891 s".** That was the run before the rule changed; the kept control took 1557 s.
11. **The targets file's `transmit_clock_note`** compares figures taken over different bands.
12. **New.** The error-ratio line, under the gate's conversion, fails at 1.25 GHz as well as at 1.5 GHz. The owner's fall-back to 1.25 GHz therefore does not rescue F2 unless the conversion changes. Under the lead's reading, a 1.5 GHz failure on that line would pass the decision to 1.25 GHz, where it fails again for the same reason.

## What I could not settle, and what would settle it

- **The boundary model a real stage follows:** run the stub with paired moves and per-clock duty.
- **Whether the transmit clocks pass the rotator:** the lead's reading of D6 and D9.
- **The protocols' transmit limits, and whether 3.5 dB is allowed at 5 GT/s:** the standards, unread.
- **The analog pad's pin capacitance, and the package:** the pad's netlist and a package figure.
- **σ_v and the slope S:** M's link model plus a receive front end.
- **Whether the near-ideal resolve fits at 1.5 GHz cold:** a bare latch's time constant at 27 C and −40 C.
- **The rest of the sampler's figures:** the output latch, the retimer's setup and hold, the sampler's minimum clock-to-output, and the fast corner.

## Recommendation (BQ's own, apart from the findings)

1. **Write into the targets file that clock errors are applied to the clocks, never added.** Extend the gate's search with paired moves and per-clock duty.
2. **Make the transmit line depend on the de-emphasis and the capacitance**, with an explicit stage allotment taken from evidence. Put the transmitter into `budget.py`'s link closure so the change is priced.
3. **Work (b) and (c) in parallel.** Together they give 8 to 12 ps at 6 dB.
4. **For F2, replace the uniform conversion before any 1.5 GHz attempt is judged.** Otherwise "unable at 6" is automatic on the error-ratio line, and the fall-back to 5 is automatic too. The replacement is a line on d_f, with the voltage contract (50 mV pp at 1e-12) stated in the budget and σ_v asked of M. Keep the edge sampler as a stale-vote fraction fed to M.
5. **Hold the resolve line at 333.3 ps as the owner asks.** First run a bare latch cold, so that a cold miss can be called the circuit's or the line's.
