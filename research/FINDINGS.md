# OpenPHY surveys 1 and 2: what is established

*Note of 2026-12-10, for the public repository:* the surveyors' and verifiers' reports this file cites (S1 to
S9, T1 to T6, V1 to V7, which stood in `research/survey-1/` and `research/survey-2/`) and the ledgers under
`.ledger/` are not in this repository; the owner keeps them. A citation such as (S3 3.2) names a report and a
section of it there. Nothing else in this file has changed.

*Note of 2026-12-12:* items 36, 38 and 40 were corrected from two later surveys, and a dated note was added to
section 11 and a bullet to section 12. Survey 3 read the web again for reference figures (surveyors RS1 to RS3, one
for each kit, and second readers RR1 to RR3); survey 4 read the SG13G2 ring's own report (surveyor RS4, second
reader RR4). Later the same day item 38 was changed again from survey 5, which read a fuller report of that ring's
measurement (surveyor RS5, second readers RR5a and RR5b); section 12 was given a bullet for that survey, and its
bullet before that one was changed where it tells who has set the lists of what the first surveyors and their
second readers left unread against the plan. Later again item 38 was changed from survey 6, where it tells of
SG13G2's fitting reports: that survey read in part the maker's reports for the low-voltage devices (surveyor RS6c,
second reader RR6c). Their reports are in the round's ledger, which is not in this repository; the owner keeps it,
and with it the keys that list the places the lead altered as a control (section 12). A citation such as (RS2 S7;
RR2) names a row of a surveyor's table and its second reader. Nothing else in this file has changed.

Written by the lead on 2026-12-09 from the fifteen surveyors' reports and the seven verifiers' reports in
`research/survey-1/` and `research/survey-2/`. The ledgers under `.ledger/` are the record. This file is a
reading of them and loses to them wherever they differ. It states facts and their standing. What the lead makes
of them is in the plan, not here.

## How to read the marks

- **[V]** A second reader confirmed it on the source's own text. The second reader is a verifier who was given
  the claim and not the report, or a surveyor who was told not to read the first one's work.
- **[1]** One reading. A surveyor fetched it and nobody has re-read it. "[1, by V5]" and the like mean a verifier
  found it while checking something else: a careful reading, but still one.
- **[C]** Computed by an agent from files it fetched. The line says whether a second agent recomputed it.
- **(S3 3.2)** and the like point to the report and section that holds the source and the anchor.

Three standing limits apply to everything below. They are lettered so that "item 1" always means the numbered
item in section 1.

a. **No standard was read.** PCI Express, SATA, Ethernet, DisplayPort and USB figures come from vendors'
   datasheets, test labs, working notes and compliance documents. A [V] on such a figure means two readers agree
   on what that document says. PCI-SIG's site cannot be read from here at all; the USB 3.2 specification is free
   but is a 24 MB archive, and fetching it is the owner's call.
b. **Most papers behind IEEE's paywall were not read.** The literature rows lean on authors' copies, theses and
   course pages.
c. **Several neighbouring projects are days or weeks old and say they were written by AI agents.** What they
   report is what their files say. None has silicon.

**The control on the verifiers.** Each verifier's claim list carried three claims the lead had altered, and no
verifier was told. The key was written before dispatch and kept out of the ledger until the verifier reported.
The seven verifiers caught twenty-one of twenty-one, each at the altered part.

---

## 1. The field

1. **No open-source serial link of 1 Gb/s or more has published silicon measurements on sky130, gf180mcu or
   IHP SG13G2.** [V] Three surveyors found none by different routes, and V1 could not find one in twelve more
   searches. An absence cannot be proved; a thesis behind a paywall could be missed. (S1 2.1, S3 2.5, V1 claim 2)
2. **The fastest open link on an open PDK is OpenSERDES (Purdue, sky130): 2 Gb/s over a 34 dB channel, from
   post-layout simulation.** 437.7 mW, 219 pJ/bit. It has no PLL and its clock recovery is fed an external clock.
   GPL-3.0, last commit 2022-03-26. Its parasitics were extracted in Cadence Virtuoso. [V] (S4 2.4, V1 claim 1)
3. **Open protocol layers above the PHY exist and are proven only on FPGA vendors' closed transceivers.**
   `usb3_pipe` enumerates at 5 Gb/s on an Artix-7 transceiver. [V] openCologne-PCIE puts a PIPE interface in
   front of Cologne Chip's proprietary SerDes, Gen1 x1 only, with Gen2 called future work. [V] LiteSATA and
   LitePCIe target vendor transceivers. [1] (S1 2.4, 2.5; V1 claims 5, 18)
4. **No open generator has produced a measured clock or link block on an open PDK.** The FASoC PLL generator
   supports only tsmc65lp and gf12lp, with private cells and commercial tools. [V] A thesis from the same group
   reports a measured 65 nm PLL [V]; that the chip came out of the generator is one surveyor's reading, and the
   thesis chapter does not name FASoC. [1]
   OpenFASoC has no PLL generator; its `lc-dco` is unfinished and sky130-only. [V] Glayout's public page shows
   one transistor checked on sky130, not a ported amplifier. [V] (S1 2.6, S4 2.2, V1 claims 3, 6)
5. **The open simulators cannot yet give a PLL's jitter directly.** ngspice's periodic steady state is
   experimental and works only on free-running oscillators; its transient noise is experimental. [V] Xyce has
   harmonic balance; no published use of it for PLL jitter was found. [1] The published way to predict a loop's
   jitter without commercial tools is a linearised model checked against silicon. [1] (S1 2.8, S5 2.9, V1 claim 4)
6. **The neighbours.** About ten open SerDes and PLL projects appeared between July and December 2026. See
   section 5.

## 2. What the protocols ask of a shared lane

### 2.1 The dividing line

7. **PIPE 7.1 (September 2025) has a "SerDes architecture" in which the PHY keeps only the serialiser, the
   deserialiser, clock recovery and the analog buffers.** Encoding (8b/10b, 128b/130b), the elastic buffer and
   loopback sit on the controller's side. It was defined in PIPE 5.0. Data widths 10, 20 and 40 bits are general;
   80 and 160 are for PCI Express only; USB4 uses 56. [V] (S2 2.1, V2 claim 1)
8. **DisplayPort and USB4 must use that architecture.** PIPE's DisplayPort mode at 10, 13.5 and 20 Gb/s runs the
   parallel clock at 312.5, 421.875 and 625 MHz on a 40-bit bus, of which 32 bits carry data. [V] (T3, V5 claim 13)
9. **PIPE leaves several things the analog block must do to the base specifications:** SATA's out-of-band
   bursts, PCI Express's beacon and USB's low-frequency signalling. [1] Receiver detection is different: PIPE
   has a control signal for it (TxDetectRx), shared by PCI Express and USB and not used by SATA, and the analog
   doing of it is the PHY's. [V for the receiver-detection line] (S2 2.2, 2.3; V2 claim 2)
10. **PIPE already carries the equalisation interface the next rates need:** an 18-bit transmit coefficient
    word in three six-bit fields, eleven presets, and a PHY answer time of at most 128 ns. The same word is used
    for USB at 10 Gb/s and for DisplayPort. [V] (T2, V6 claim 1)
11. **PIPE's own licence line allows copying "for internal use only" and grants no patent licence.** [V] Tables
    from it are in these reports. They should be looked at again before this repository is made public.
    (S2 2.8, T4, V2 claim 3)

### 2.2 Rates

| Protocol | Line rates in the first range | Coding | Standing |
|---|---|---|---|
| PCI Express | 2.5, 5 Gb/s | 8b/10b | [V] |
| USB 3 | 5 Gb/s (10 Gb/s later, 128b/132b) | 8b/10b | [V] |
| SATA | 1.5, 3, 6 Gb/s | 8b/10b | [V] |
| DisplayPort | 1.62, 2.7, 5.4 Gb/s (8.1 and 10 to 20 later) | 8b/10b, then 128b/132b | [V] |
| Ethernet | 1.25 Gb/s (1000BASE-X), 3.125 GBd per lane (XAUI) | 8b/10b | [1] |

So one lane must cover 1.25 to 6 Gb/s. 2500BASE-X and QSGMII line rates were not found. (S2 2.10, S7, T3)

### 2.3 Electrical figures that two readers agree on

| Item | Figure | Where it was read | Standing |
|---|---|---|---|
| PCI Express and USB transmit swing | 0.8 to 1.2 V differential peak to peak | TI datasheets | [V] |
| PCI Express 2.5 GT/s de-emphasis | 3.0 / 3.5 / 4.0 dB | TI datasheets | [V] |
| PCI Express idle-detect threshold | 65 to 175 mV | TI, IDT datasheets | [V], three readers |
| Receiver-detect step, PCI Express and USB | at most 600 mV | TI datasheets | [V] |
| Reference clock, PCI Express | 100 MHz; TI's datasheets give +300 and -2800 ppm "including SSC-dictated variations" | TI (Renesas for the 100 MHz only) | [V] |
| Spread-spectrum clocking, PCI Express | 30 to 33 kHz, 0 to -0.5 percent | Renesas AN-843 | [V] |
| PCI Express transmit PLL bandwidth, 2.5 GT/s | 1.5 to 22 MHz | TI datasheet | [V] |
| PCI Express transmit PLL bandwidth, 5 GT/s | 8 to 16 MHz (3 dB peaking) or 5 to 16 MHz (1 dB) | one datasheet, found only as a distributor's garbled copy | [1]; V2 could confirm it only there |
| SATA out-of-band burst | 106.7 ns | four documents | [V] |
| SATA COMINIT/COMRESET gap | 320 ns (310.4 to 329.6) | four documents, two of them re-read | [V] |
| SATA COMWAKE gap | 106.7 ns (103.5 to 109.9) | four documents, two of them re-read | [V] |
| SATA out-of-band threshold | 50 to 200 mV at 1.5 Gb/s; 75 to 200 mV above | TI note | [V], one source |
| USB low-frequency signalling detect | 100 to 300 mV | TI datasheet | [V] |
| USB receiver test: random jitter | 2.42 ps RMS, at a bit error ratio of 1e-10 | USB-IF test specification | [V] |
| USB receiver test: sinusoidal jitter | 40 ps at 50 MHz | USB-IF test specification | [V] |
| USB receiver test: eye height | 180 mV testing a host, 145 mV testing a device, at 1e-6 | USB-IF test specification | [V] |
| DisplayPort drive levels | 400 / 600 / 800 / 1200 mV by 0 / 3.5 / 6 / 9.5 dB; ten allowed pairs | Linux driver tables | [V] |
| DisplayPort AUX channel | Manchester coded, 1 Mb/s (0.8 to 1.2) | TI datasheet | [V] |

### 2.4 Figures that rest on one reading

- PCI Express: coupling capacitor 75 to 200 nF; lane-to-lane skew 20 ns at 2.5 GT/s and 8 ns at 5 GT/s; at
  5 GT/s a -6 dB de-emphasis setting and a low-frequency jitter limit of 3.0 ps RMS. [1] (S7)
- SATA: transmit swing minimum 400 mV at 1.5 and 3 Gb/s; 200 to 240 mV after the channel at 6 Gb/s; total
  jitter 0.37 UI (1.5 and 3) and 0.52 UI (6); +/-350 ppm; spread-spectrum 30 to 33 kHz and 5000 ppm from a 2006
  working note. [1] (S7, S2)
- USB low-frequency signalling timing (period 20 to 100 ns, burst 0.6 to 1.4 us, repeat 6 to 14 us): one
  test lab's page. [1] (S2, V2 claim 9)
- XAUI: 3.125 GBd, +/-100 ppm, 0.35 UI. [1] (S7)
- DisplayPort AUX levels: 0.29 to 1.38 V peak to peak, coupling 75 to 200 nF, common mode up to 2.0 V. [1] (T3)
- USB 10 Gb/s: total jitter 67.1 ps, eye 70 mV at 1e-6, coupling 75 to 265 nF, reference receiver an
  equalising amplifier plus one feedback tap. [V] Only the 70 mV is in USB-IF's own test document; the rest is
  in Tektronix's guide alone. (T2, V6 claim 7)
- SFP+ electrical interface (SFF-8418): 9.95 to 11.1 GBd, host transmitter total jitter 0.28 UI. [V] (T2, V6
  claim 8)

### 2.5 Not found

Ethernet's electrical figures for 1000BASE-X, SGMII and QSGMII. PCI Express 5 GT/s figures from more than one
document. The PCI Express and SATA standards themselves. Two SATA figures are in dispute between documents: the
transmit rise-time minimum, and the clock-recovery corner frequency. (S7)

### 2.6 What a test of the lane needs

12. **A bare lane cannot sit the USB, SATA or PCI Express compliance tests.** The USB transmitter test needs the
    device to enter a compliance state and step through patterns; the receiver test needs loopback. SATA's
    published test method asks for its built-in test modes, or "any other mechanism" that makes the product send
    the patterns. So compliance is a property of lane plus adapter. [V] (T5, V5 claims 4, 16)
13. **SATA-IO publishes its test documents openly**, with limits per generation. [V] (S7, T5, V5 claim 16)

## 3. How such lanes have been built

### 3.1 The clock rate

14. **At 5 to 6.25 Gb/s every design read whose clocking was stated runs at half the bit rate or slower.**
    [V for the shape] They are on 90 and 65 nm; three of the nine designs tabulated gave no clock figure, and
    none of the 5 to 6 Gb/s ones is on 0.18 um. Examples: one shared 3.125 GHz clock for 6.25 Gb/s on 90 nm with
    a half-rate receiver; quarter-rate transmit and eighth-rate receive at 4.8 to 8 Gb/s on 65 nm; quarter-rate
    at 2 Gb/s on 0.18 um. Full-rate recovery
    circuits probably exist at 3.125 Gb/s on 0.18 um; two were named in search listings and could not be
    opened. (S5 2.1, S6 2.1, V3)
15. **A rule of thumb with one source:** a simple link reaches 6 to 8 fan-out-of-four gate delays per bit, and a
    half-rate one about 3 (if the on-chip clock period is 6 such delays) or 4 (at a practical 8). Yang's 1998
    Stanford thesis says so, and Palermo's course quotes it. Two readers agree on the words [V]; it is still
    one source, and no measurement here tests it. (T2, S6 2.1, V6 claim 5)

### 3.2 Several lanes

16. **The measured multi-lane design read most closely shares one LC PLL among the lanes and gives each receiver
    its own phase rotator.** Poulton and others, 90 nm, 6.25 Gb/s; 14 mW per transceiver and 1.27 ps RMS at the
    transmitter output are one reading each. [1] Its receiver is half-rate: two data and two edge samplers on four quadrature
    clocks. Its phase control is 7 bits. It is built for links that share a reference, and it has no figure for
    frequency offset. [V for the shared clock, the half-rate receiver and the 7 bits] (S5 Table 2, S6, V3)
17. **Per-lane oscillators in what was read do not recover a clock.** The 90 and 65 nm designs with an
    injection-locked ring per lane take a forwarded clock and only deskew it. [1] (S5 contradiction 7)

### 3.3 Clock recovery, frequency offset and spread spectrum

18. **A second-order digital loop driving fine phase steps is the published way to track offset.** A 0.13 um,
    5 Gb/s digital loop has a 9-bit phase controller (1/512 UI) and a frequency integrator of 3.8 ppm per step;
    the loop logic runs decimated by 8. [V for the 9 bits] (S5 Table 3, V3)
19. **Tracking spread-spectrum clocking at the rate the standards use is not demonstrated in what was read.**
    The one measured wide-tracking loop (0.18 um, 2 Gb/s, 14 mW) tracks 5000 ppm at 10 kHz and 2500 ppm at
    20 kHz, and claims nothing at 30 to 33 kHz. [V] The lead reported this to the owner as demonstrated before
    V3 checked it; that was wrong. (S5 2.5, V3)
20. **One 5 Gb/s receiver on 65 nm states 10,600 ppm in total as its test condition** (600 ppm of offset plus
    5000 ppm of spread at each end, at 32 kHz); the paper does not call it a design target. An ADC-based
    feed-forward design, 178 mW. [V]
    (S4 2.10, V3)
21. **A bang-bang loop's bandwidth is not fixed: it falls as input jitter rises.** [V] Three published ways to
    hold it: a background estimate of loop gain (150 kHz held across supply and noise, 183 fs, 65 nm, measured
    [V]); a linear detector in place of the bang-bang one; a split loop. (S4 2.7, S5 2.4, V3)

### 3.4 Clock generation

22. **Digital PLLs at 3.7 to 5 GHz with measured jitter exist on 65 nm. All are custom, and those that name
    their oscillator use LC.** 183 fs to about 1 ps RMS. [V for the 183 fs design] None was found on 180, 130 or
    90 nm above 2.5 GHz. (S5 2.2, Table 1)
23. **Synthesised, cell-based PLLs in what was read stop near 3 GHz**, and the 3.0 to 3.25 GHz one is a thesis
    whose own simulated and measured figures disagree. [V for the thesis] (S4 2.1, V3)
24. **Ring oscillators at 2.5 to 5 GHz, measured: 1.4 to 2.3 ps RMS.** A 90 nm 2.5 GHz ring multiplier at 2 ps
    and 2.2 mW; a 65 nm ring inside a PLL at 5 GHz at 1.41 ps. [V for the 2 ps] LC-based loops above are at 0.18
    to 0.55 ps, over different bands. (S5 2.3, V3)
25. **A ring's supply sensitivity has published fixes at 0.13 and 0.18 um:** calibrating a compensating current
    (3.95 against 8.22 ps with 10 mV of supply noise at 1.4 GHz), or a replica regulator in a slow loop (1.9 ps at
    1.5 GHz). [1] (S5 2.6)
25a. **A ring oscillator near 5 GHz was built and measured on 0.18 um in 2001.** A half-rate 10 Gb/s recovery
    circuit by Savoj and Razavi used a three-stage ring at 2.5 V and 72 mW; their later design on the same node
    used an LC oscillator. [1, by V6] (V6 claim 4)

### 3.5 Drivers, receivers and pads

26. **Every driver that says how sets its output impedance by trimming or calibration.** One enables 18 of 22
    driver slices for 50 ohm. [V] A SATA driver steps segments against 375 and 125 mV targets. [1] The usual
    reference is an off-chip precision resistor. (S6 2.2, V3)
27. **Every receiver read cancels sampler offset with a per-sampler adjustment**, in one case an 8-bit setting
    per sampler. [1] One design trims 45 mV. [V] (S6 2.4, V3)
28. **The receive equaliser at these rates is a degenerated amplifier with switched resistance and capacitance,
    and needs no inductor.** 6 to 12 dB of peaking. [1] (S6 2.5)
29. **Receiver detection needs a switchable high-impedance termination and a timer:** 5 kilohm and up to 120 ns
    in one FPGA family. [V] A loss-of-signal detector answers in 8 to 10 ns. [V] (S6 2.6, 2.9; V3)
30. **The pad network decides the matter at 5 Gb/s and above.** That it does not at 2.5 Gb/s is the lead's
    inference from two designs at 5 to 6.25 Gb/s, and it does not hold on gf180mcu, whose library pads T6 calls
    marginal at 2.5 Gb/s. One design reached 6.25 Gb/s with
    under 130 fF of protection diodes and no inductor. [V] Another says that with a large protection device the
    transmitter cannot pass 5 Gb/s without a T-coil. [V] A 0.18 um amplifier with T-coil protection ran at
    40 Gb/s and survived 700 to 800 V human-body-model. [V] (S6 2.12, T5, V3, V5 claim 8)

### 3.6 Above 6 Gb/s

31. **From 8 GT/s the standards' reference receiver gains a decision-feedback equaliser:** one tap at 8 GT/s,
    and only for the longest calibration channel; two at 16 GT/s. The text Intel quotes says the reference
    receiver is "not intended to serve as a guideline" for real ones. Published loss budgets are 22 dB at
    8 GT/s and 28 dB at 16 GT/s. [V] (T2, V6 claim 6)
31a. **The oldest silicon that could be opened:** 10 Gb/s with a 4-tap transmit and 5-tap receive equaliser on
    90 nm, half-rate with an LC PLL, 300 mW for a pair with its PLL (2006); a 10 Gb/s equalising receiver on
    0.13 um at 133 mW (2007); at 0.18 um only clock-recovery circuits at 10 Gb/s. [V] (T2, V6 claims 2 to 4)

## 4. What the open PDKs can do

### 4.1 Gate speed, computed from the kits' own timing files

[C] by T6 from the kits' Liberty tables, with no simulator. V6 recomputed, with its own parser, the typical
delays of all three kits, IHP's slow-corner delay and the flip-flop rows; every figure V6 computed matches
T6's to three digits. The slow-corner delays of sky130 and gf180mcu are T6's alone. That confirms arithmetic on
the tables. It does not test the tables against silicon; item 38 is what exists for that. The two agents'
conventions for the delay differ by up to 2.8 percent on gf180mcu (248 against 255 ps).

The kits' slow corners are not the same corner: IHP 1.08 V at 125 C; sky130 hs 1.60 V at 150 C; sky130 hd
1.60 V at 100 C; gf180mcu 4.5 V at 125 C. Each kit also ships slower files than these (sky130 at 1.28 V,
gf180mcu at 1.62 V and 3.0 V).

| | IHP SG13G2 (1.2 V) | sky130 hs (1.8 V) | sky130 hd (1.8 V) | gf180mcu (5 V) | gf180mcu (3.3 V) |
|---|---|---|---|---|---|
| Fan-out-of-four delay, typical | 61 ps | 72 ps | 80 ps | 238 to 248 ps | 333 to 345 ps |
| The same, slow corner | 97 ps | 115 ps | 138 ps | 415 to 437 ps | not computed |
| A 5 Gb/s bit, in those delays | 3.3 | 2.8 | 2.5 | 0.8 | 0.6 |
| A 2.5 Gb/s bit | 6.5 | 5.5 | 5.0 | 1.6 | 1.2 |
| Fastest library flip-flop, typical | 3.08 GHz | 3.10 GHz | 1.88 GHz | 0.89 to 1.17 GHz | 0.58 to 0.80 GHz |
| The same, slow corner | 1.91 GHz | 1.62 GHz | 0.88 GHz | 0.63 GHz at 4.5 V (9-track) | 0.28 GHz at 3.0 V (7-track) |

gf180mcu is a 3.3 and 5 V process. At 5 V its typical gate delay is 3.0 to 3.4 times sky130's and 3.9 to 4.0
times IHP's. [C] The lead had assumed the 60 ps that one table in the literature gives for a 0.18 um design;
the survey that found that figure warns that the same paper's own 0.18 um chip is listed at 186 ps. IHP's library has no flip-flop without a reset.
(T6, V6 claims 9 to 11)

For scale: figures simulated from predictive models give 35.5 ps at 130 nm and 18.8 ps at 65 nm, both at
1.2 V, and such models run low against real kits; Yang's own estimate is 500 ps per um of channel length,
which is 65 ps at 0.13 um. [1, by V6]

### 4.2 Pads

| Library pad | Capacitance | Pole with 25 ohm | Standing |
|---|---|---|---|
| IHP input pad | 0.234 pF | 27 GHz | [V] capacitance, two agents plus V5 |
| IHP analog pad | 0.766 pF | 8.3 GHz | [V] |
| sky130 general-purpose pad | 1.117 pF | 5.7 GHz | [V] |
| gf180mcu bidirectional pads | 2.79 to 3.34 pF | 1.9 to 2.3 GHz | [V] |

32. **The sky130 analog pad's and the gf180mcu analog pad's library figures are placeholders.** All five sky130
    analog cells carry the same 1.061 pF; the gf180mcu analog pad carries zero on a cell marked not to be used.
    [V] (T5, T6, V5 claims 2, 3)
33. **IHP's analog pad has a 587 ohm resistor between the pad and its protected pin.** [V] With the 0.61 pF
    the library gives that pin, T6 computes a 0.45 GHz pole on the protected pin only; the pad pin itself is
    before the resistor. [C, T6 only] (T6, V6 claim 13)
33a. **The published sky130 analog pad cannot be used to estimate what it puts on a fast pin.** Its netlist's
    series element is a metal strap of about 11 micro-ohm, the file holds no capacitor, the protection diodes
    sit on the core side, and the plain `analog_pad` is a copy of the pad without protection. [V] That the 150 ohm in
    SkyWater's guide describes a pad that is not published is the lead's reading; T6 did not reconcile the two.
    (T6, S3, V6 claim 13)
34. **Standard digital pads cannot carry these rates.** sky130's is rated 33 MHz out and 66 MHz in. [V] Tiny
    Tapeout's analog path allows under 500 ohm and under 5 pF, a pole near 64 MHz. [V for the limits, C for the
    pole] (S3 2.7, T5, V1 claims 8, 9)
35. **IHP's bond-pad model is an empty placeholder.** [V] (S3, V1 claim 10)

### 4.3 Metal and passives

36. IHP has two thick top metals, 2.0 um at 0.021 ohm per square and 3.0 um at 0.0145. [V] Those two resistances are
    the greatest values of IHP's process specification and not its targets: 0.021 is the greatest of TopMetal1's
    0.015, 0.018 and 0.021 (least, target, greatest), and 0.0145 the greatest of TopMetal2's 0.0075, 0.011 and
    0.0145. The same specification has a second row for each metal, from a snake structure: 0.014, 0.018 and 0.022
    for TopMetal1 at a width of 1.5 um, and 0.0075, 0.011 and 0.0145 for TopMetal2 at 2.0 um, the three of its first
    row; so the greatest value it gives for TopMetal1 is 0.022, not 0.021. [V; RS3 K13; RR3] Survey 3's rows give no
    thickness of either metal: which thickness goes with which metal's name rests on the first surveys. sky130's
    thickest routing metal is 1.2 um at 0.0285. [V] The 0.0285 is the nominal of its table, between limits of 0.0212
    and 0.0358, so the two kits' resistances here are not on one basis. [V; RS1 K10; RR1] gf180mcu's top metal is
    0.69, 0.99, 1.19 or 3.035 um by option. [V] sky130 also has a redistribution layer above its metals. [1] (S3,
    T6, V1 claim 17, V6 claim 12; survey 3)
37. sky130's library inductor model is two 4.96 nH halves at 2.059 ohm each, and states neither a quality
    factor nor a self-resonance. [V] T6's crude estimate from the netlist is a quality factor near 45 at 3 GHz
    and self-resonance no higher than 3.4 GHz. [C, T6 only] A sky130 project's own octagonal inductor is
    2.408 nH at a quality factor of 7.26 at 5 GHz. [V] (T6, V6 claim 15, V7 claim 1)

### 4.4 How far the models can be trusted

38. **Silicon against simulation on the open kits: pairs the surveys have read.** Survey 3 found more than the three
    rings of the first surveys. It did not look everywhere, and this item does not retell all it found: the last
    bullet names the rest by row. The three ring oscillators first:
    - sky130: 113.35 MHz measured against 214 MHz simulated at nominal conditions, a ratio of 0.53. [V, three
      readers] The 214 MHz is a comment in a Verilog file: whether it is from a schematic or an extracted layout is
      not stated, no testbench was read, and the silicon's corner is unknown. [1, by PV3] Survey 3 saw a testbench
      for this ring named in a search result and could not open it. [1; RS1] The same file gives the ring's least
      frequency, 50.25 MHz measured, beside 90 MHz from SPICE at its trim 24: 0.56, the lead's arithmetic. [V; RS1
      S2; RR1] By the surveyor's reading alone, the file does not say at which trim either measured figure was
      taken. [1; RS1] (S3 2.6, V1 claim 11, V7 claim 11, PV3 3.1; survey 3)
    - IHP SG13G2: a 13-stage ring measured 130.8 MHz against 188.8 MHz from the extracted layout and 223.9 MHz from
      the schematic, in a row the report labels as the schematic with a pad: 0.69 by the report, and 0.58 by our
      arithmetic. The report itself calls the 13-stage result "not yet justified". The extraction was capacitance
      only. The report gives no reading of the supply at the chip; a reading of it with a multimeter at the board's
      jumpers is among the measurements the report says are still to make. The chip ran below the slow-corner
      extraction too: 0.77 of its 169.3 MHz, our arithmetic; the report's own sentence puts that corner 10 % above
      the chip, which its figures do not bear (169.3 is 29 % above 130.8). The report names three candidate causes
      and says none is measured. A 101-stage ring on the same chip read 135.4 MHz, almost the same as the 13-stage
      one and 4.9 times its extracted prediction of 27.7 MHz. The report calls that a functional anomaly and offers
      three readings of it, several edges circulating among them; it shows none. Neither reader fetched an image, so
      the report's plots were not read, one of the extracted 13-stage ring against its supply with the measured
      frequency among them; and a fuller report of the rings' measurement, to which by the surveyor's list this one
      points in another repository, was opened by nobody then. It was read since, on the owner's second word, by a
      fifth survey and two second readers (PLAN.md, A20; RS5, RR5a, RR5b): its text gives the rings' measured
      figures as names filled in at build, and neither the text nor the tables and logs beside it state any of the
      three things that follow. Not stated for the measured figures: the temperature as a number, how many chips
      were measured, and how the table's two figures were formed from the five runs the report speaks of. By the
      second reader's arithmetic alone, on the logs, the two equal the mean of the three runs that hold a reading of
      a ring running alone; no sentence of the report says so. The chip's cells are two custom libraries, and the
      report says their timing library was adapted from sky130's and not characterised on SG13G2. For the rings'
      stages the report gives device sizes; by the surveyor's reading alone it names no library cell for them. From
      a report dated October 2026 on IHP's September 2025 open run. [V: read at the report by a surveyor and again
      by a second reader, RS4 and RR4; before them 1, by V6, the quoted words and the 0.77 read again by PV2 and by
      the lead; the two clauses that say "alone" are one reading each]
    - gf180mcu: rings on a Tiny Tapeout chip, measured 2026-11-09, fit about 120 ps per stage at 3.3 V. The 7-track
      library gives 116.5 ps for that gate at fan-out one. The measurement page does not state the library; the
      design's source names the 7-track, 5 V-rated library's `inv_2`, run at 3.3 V. The project published no
      simulated frequency as a result. Its design source carries undated comments with a number beside some taps
      (820 at 3 stages, 98 at 25, 38 at 65) and no corner; what the numbers are is not stated. So the one check
      whose kind is known is against the library table. [1, by V6; the library by PV3; the comments V: RS2 S1 and
      S3; RR2]
    Single devices and further rings, from survey 3. Each figure below was read by a surveyor and again by a second
    reader on the source's own text, or is arithmetic on such figures. The measured currents per um, and sky130's
    model figures per um, are a current divided by the device's width; gf180mcu's 141, 415 and 163 MHz are a divided
    clock from the page multiplied back by its divider. That is the surveyor's arithmetic, redone by the second
    reader. Each ratio was redone by the second reader, except SG13G2's 0.92 and 0.95, which the lead and one agent
    redid (FC1):
    - sky130, one n-channel and one p-channel device from the raw measurement data published for the kit, which its
      repository says were collected under contract by CoolCAD Electronics, W 1.68 um and L 0.15 um, measured at 1.8
      V on gate and drain: 486.9 uA per um against 501.7 for the model's typical corner (0.97), and 173.8 against
      192.4 (0.90). The model figures are the kit's table for W 7 um, not a run for those dies, and the table states
      no bias for them (read twice in the n-channel row, once in the p-channel row): that they are at 1.8 V too is
      not shown. The measurement files state no temperature, probe or instrument. [V; RS1 S4, S6, K1, K2; RR1]
    - IHP SG13G2, one n-channel and one p-channel device from the maker's open measurement files, W 10 um and L 0.13
      um, at 1.2 V on gate and drain and 27 C: 442.7 uA per um against 479 for the kit's typical model (0.92), and
      193.2 against 203.1 (0.95). The model figures are from a run quoted in a public issue of the kit's repository,
      number 1259, not from a run of ours. [V; RS3's second part S7, S8; RS3 K16; RR3]
    - gf180mcu, three more rings on Tiny Tapeout chips, each from its project's page: a 9-stage ring at about 141
      MHz against about 415 MHz that the page calls measured in simulation (0.34); a 13-stage ring at about 163 MHz
      against about 101 MHz in SPICE at 3.3 V (1.62); a 21-stage ring at 127 MHz against about 120 MHz on its page,
      which shows a simulation of the layout extracted with Magic. No page states how many chips were measured. For
      the first two no supply or temperature of the measurement is stated. For the third the page says its devices
      run on the 3.3 V core supply, neither reader's row gives a temperature, and the one who measured it reports a
      signal of about 100 mV at a loaded analog pin. The second reader found no instrument named on the page or in
      that report, where the surveyor's row had named one; that rests on the second reader alone. [V; RS2 S7 to S9;
      RR2]
    - Not retold here, by row. On gf180mcu: a bandgap, a capacitor, two oscillators with a control voltage and a
      buffer on Tiny Tapeout chips, and the maker's own plots of mismatch against its model (RS2 S10 to S14, K20,
      K21); and a converter from a paper, read once, which the second reader could not reach (RS2 S20). On SG13G2:
      the two devices' thresholds and currents against the maker's own fitting reports for its RF devices, whose
      simulated currents are 488 and 232 uA per um (RS3's second part S9, S10, K17, K18), where the reports for the
      low-voltage devices themselves, read since in a sixth survey, give 479 and 203 (PLAN.md, A21); and a third
      party's comparison of the kit's
      models with one die's measurement files at four temperatures, in a pull request that says an AI tool wrote it,
      read once, which the lead treats as a claim to redo and not as a figure (RS3 S4). One agent listed the pairs
      in the surveys' rows and counted 26 (its report FC1); nobody has checked that list against the rows, so this
      item is not offered as complete.
    And one extracted-against-schematic pair without silicon: an SG13G2 ring whose routed, extracted netlist runs at
    0.48 to 0.53 of its schematic. [V] (S9, V7 claim 12)
    Places elsewhere in this repository rest on this item as it stood, were written before surveys 3 and 4, and are
    not changed with this file. `spec/budget.py` (in two places), `spec/targets.json` (in the two written from them)
    and a row of the plan's amendment A7 that cites D13 call the SG13G2 chip's ratio of silicon to simulation read
    once. The plan's section 2 says that three rings have been measured against a prediction, and
    `research/plan_numbers.py` labels them so; this item now tells of more. A verifier's search found these places
    and the lead read them; the list is not offered as complete.
39. sky130's and gf180mcu's transistor models are binned BSIM4; IHP's are PSP 103.6, a different model family
    that the simulator must support. [V] sky130 has an open report of non-physical behaviour since 2022. [V]
    gf180mcu's corners are described as "primarily for predicting static logic delay". [1] One open report says
    IHP's low-voltage PMOS output conductance is about half of IHP's own measurement at long channel lengths.
    [V] (S3 2.8, 2.9; T6; V1 claim 12; V6 claim 14)
40. **All three of these kits call themselves early.** IHP: "early access" [V]. sky130: "experimental preview" [1].
    gf180mcu: the README of its repository says "Experimental Preview"; survey 3's surveyor read it there, and its
    second reader saw the words on the same page while reading something else, which by the account of the marks
    above is still one reading. [1; RS2, seen also by RR2] (S3, V1 claim 17; survey 3)
41. A fourth open kit exists at 55 nm (icsprout55, Apache-2.0). Its own README says it has not passed silicon
    testing and forbids commercial mass production; its stated first run was "tentatively" December 2025 and the
    README has not been updated with an outcome. [V] (T1, V4 claim 16)

## 5. Clocks and links on the open PDKs: the neighbours

What these projects' own files say. None has silicon, and several contradict themselves between a README and
a data file. V7 re-read every line below in the projects' files.

42. **No open project shows a PLL, oscillator or delay-locked loop at 1.25 GHz or above on an open PDK with its
    loop closed on the extracted layout, or measured.** [V, an absence that stood] The nearest: a sky130 LC
    oscillator extracted and open loop; a 55 nm oscillator scan at 703 to 1896 MHz, transistor level and open
    loop; and a 1.3 to 3.6 GHz fractional-N PLL taped out on sky130's first shuttle, for which no result was
    found and whose development branch nobody read. (S9, V7 A1)
43. **The furthest complete lane is on sky130** (`whitedeerpro-arch/serdes_sky130`, MIT, 19 commits in nine
    days): a 5 GHz LC oscillator whose window across corners is 4.469 to 5.350 GHz, a quarter-rate datapath at
    1.25 GHz in four phases, macros that pass rule and netlist checks, and the LC PLL's closed loop still
    pending. Its result files are kept off the repository. [V] (S8, V7 claim 1)
44. **The two SG13G2 link designs both use bipolar current-mode logic and a half-rate clock.** The BRICD
    tutorial (a book, with no chip repository) says "130 nm CMOS has almost no margin at 5 Gb/s". The other
    targets 10 Gb/s and says "Do not design a PLL or VCO here". Both are AI-assisted, so their agreement is not
    two independent findings. [V] (S8, V7 claims 2, 3)
45. **The one paper on a 2.4 GHz LC PLL on SG13G2 is post-layout simulation**, its own repository says the
    paper's phase noise "is not reproduced by this run" and that the closed loop has not been simulated on the
    extracted netlist, and the tutorial above lists that PLL as "measured". [V, by V1, V3 and V7] (S9)
46. **The one multi-PDK generator of clock macros (`adpll_gen`, Apache-2.0, a fork of ckdur's) makes ring
    oscillators that run at 13 to 48 MHz as hard macros in every kit.** Its transistor-level oscillator on IHP
    spans 212 to 624 MHz. All nine of its process profiles are marked not qualified, and its README says its
    evidence "does not support a 1.6 GHz complete loop". Its one jitter figure, 4.0 ps, rests on an assumed
    bandwidth and on result files that are not in the tree. [V] (S9, V7 claims 7 to 9)
47. **The one multi-PDK generator of a SerDes's digital layer (`luyanaa/OpenSERDES`) is under GPL-3.0**, covers
    four kits, and its synthesised receiver closes timing at 22.3 Mb/s on SG13G2. [V] The Purdue original names
    Cadence Virtuoso for its analog parts. [V] (S8, V7 claims 5, 6)
47a. **An open digital PLL on gf180mcu reaches sustained lock on 21 of 135 simulated cold starts**, below
    200 MHz, after about 1,900 commits by AI agents. [V] (S9, V7 claim 13)
47b. **FASoC's PLL generator is a closed-form model with fitted constants per process and an exhaustive search
    over four integers.** The constants are public; the cells, flow and measurements are not. [V] (S9, V7 claim 14)

## 6. Routes to silicon

| Route | Process | Price read | Limits | Standing |
|---|---|---|---|---|
| ChipFoundry chipIgnite | sky130 | $14,950 per tape-out | up to 15 mm2; QFN or bare die | [V] |
| wafer.space | gf180mcu | $3,000 to $8,000 per slot | 4.9 to 20.1 mm2; 1,000 dies; run 3 closed 2026-12-09 | [V] |
| Europractice, IHP SG13G2 | SG13G2 | EUR 7,300 per mm2 | minimum charge 0.8 mm2 | [V] |
| Europractice, SG13G2 open source | SG13G2 | EUR 2,800 per mm2 | only above 100 mm2 cumulative | [V] |
| Europractice, GF 180 MCU | gf180mcu | EUR 913 per mm2 | minimum charge 6 mm2 | [V] |
| IHP open runs | SG13G2 | free in 2024 to 2025 for non-commercial use; a 2025 slide sketches EUR 2,400 to 3,500 from 2026 | open licence required; under 2 mm2 preferred; samples stay IHP's | [V] for the licence rule, [1] for the rest |
| Tiny Tapeout analog | sky130 | EUR 70 per tile, two tiles minimum; pins EUR 40, then 100 | path too slow for these rates (item 34) | [V] |

sky130 is not on Europractice's 2026 list. [V] Efabless has been shut since March 2025. [V] No route states a
bandwidth or inductance for its package. (S3 3.3, T5, V1 claims 13 to 15, V5 claims 6, 7)

48. **Package figures that could be read:** bond wire about 1 nH per mm [V]; a vendor's modelled averages for
    small QFN leads of 0.74 to 1.12 nH and 0.32 to 0.35 pF, for logic packages [1, by V5]. No measured
    comparison of a QFN against chip-on-board for a serial chip was found. (T5, V5)

## 7. Proving a chip

49. **A measured reference exists for the bench this project could afford.** A 130 nm chip in a 100-pin QFN was
    measured at 4.8 Gb/s with a real-time oscilloscope for jitter and an FPGA board's transceiver for errors:
    deterministic jitter 28 ps, random jitter 2.3 ps RMS, total under 52 ps at 1e-12, no errors in 16 minutes on
    each of 20 chips. It is a closed process, and what was measured was its transmitter; the FPGA was the
    receiver. [V] (T5, V5 claim 1)
50. **An FPGA transceiver's eye scan is a second sampler with time and voltage offsets and an error counter.**
    At 6 Gb/s it reaches 1e-12 in about 3 minutes and 1e-15 in 2,780 minutes. [V] Every FPGA vendor exposes the
    same four instruments: pattern generator and checker, loopbacks, loss-of-signal, eye scan. [1] (T5, S6 2.8)
51. An on-chip two-dimensional eye monitor was published on 0.13 um in 2005. [1] (S6 2.10)

## 8. DisplayPort, and the GPU's other links

52. **A DisplayPort-only PHY reaches HDMI only through an active converter.** One such part takes ordinary
    DisplayPort 1.4a on 1, 2 or 4 lanes. [V] Passive adapters need the source to send HDMI signalling on the same
    pins and to answer on a side channel, and VESA's own slide says "USB Type-C will NOT support DisplayPort
    Dual Mode". [V] (T3, V5 claims 10, 12, 17)
53. **The AUX channel is a separate analog block**, and PIPE gives it only raw pins. [V for the rate, 1 for the
    rest] (T3)
54. **Link training sets the transmitter's drive level at run time.** The source starts at the lowest swing and
    no pre-emphasis, the sink asks for increases, and a source gives up after five unchanged requests or at
    maximum swing and falls back in rate. [V] (T3, V5 claim 11)
55. **No open DisplayPort source core exists for a chip or for the 10 to 20 Gb/s rates.** One MIT-licensed
    FPGA core from 2019 calls itself alpha; an active one needs a paid licence to ship. [V] (T3, V5 claim 15, A1)
56. The DisplayPort standard is for VESA members only. Memory interfaces follow the DFI specification; no open
    memory PHY chip was found. [1] (T3)

## 9. Intel 16 and FinFET access

57. **Intel 16 has almost nothing public:** no supplies, metal stack or passives on Intel's pages; its descent
    from the 22 nm low-power node is in the press only. [V, with Intel's own page read through a digest]
58. **No public price, form or schedule exists for Intel 16.** MOSIS 2.0 lists Intel 18A only. Intel's shuttle
    page says it is for "select customers and university partners". One university course gets access by a
    paper NDA with the instructor and then Intel's own. [V] (T1, V4 claims 15, 17, 18, A2)
59. **A Berkeley thesis reports a 160 Gb/s transmitter "taped out in Intel16 process".** Its abstract describes
    improvements to an open generator framework and its title is about automated generation; the abstract does
    not say in so many words that the transmitter came out of the generator. The thesis body is 14.7 MB and
    unread. [V for what the abstract says] (T1, V4 claim 12)
60. **The frameworks read all keep a closed process in a separate plugin or repository.** Hammer's open tree
    holds only open kits, and Chipyard names separate plugin submodules for processes under NDA. [V] BAG 3 and
    Hdl21 are described the same way. [1] (T1, V4 claim 13)
61. **Priced FinFET access that is public:** TSMC 16 nm through Europractice for member universities, EUR 16,850
    for 1 mm2 on the small-area programme, after TSMC's review and an NDA. [V] (T1, V4 claim 14)

## 10. Licences

Nothing here is legal advice. It is what the texts say.

62. **CERN's own FAQ says CERN-OHL-S "does not exclude" PDKs and standard cells from what must be published,
    and that those who want a reciprocal licence with proprietary ones should use CERN-OHL-W.** [V] (T4, V4 claim 1)
63. **CERN-OHL-W has a term, "External Material", for things joined to the design only through a documented
    interface that the design's own source describes; their source need not be supplied. CERN-OHL-S has no such
    term.** [V] Whether a private process plugin would qualify is the lead's reading and no CERN text says so.
    (T4, V4 claim 2)
64. **Code under either GPL version cannot be combined with a design under S or W.** The FAQ's answer is "No",
    and an earlier draft's GPL-3 option was dropped. [V] So the GPL-3.0 prior art (OpenSERDES and its forks) can
    be studied and not merged. (T4, V4 claim 3)
65. **Shuttles' own terms differ.** Tiny Tapeout requires terms compatible with Apache-2.0. IHP's open runs
    require an open licence and name none. wafer.space allows closed designs. [V] Whether a CERN licence meets
    Tiny Tapeout's rule was not checked. (T4, V4 claims 6, 7, 11)
66. **Standards bodies' patent terms differ.** USB-IF: any party may sign, royalty-free, conditional on a
    reciprocal licence, within an adoption period of about a year, and the scope excludes "semiconductor
    manufacturing technology". VESA: reasonable and non-discriminatory terms to members and non-members, and a
    royalty may be charged. SATA-IO: among members only. PCI-SIG: unread. [V] (T4, V4 claims 8 to 10)
67. **A chip design under CERN-OHL-S exists:** an "Ethernet focused ASIC chip" for a gf180mcu run. Whether it was fabricated
    is not established. [1, by V4] No CERN statement on the output of a licensed generator was found. [V, an
    absence that stood] (V4 A1, A3)
68. The CERN licence texts may be used "in unmodified form only". [V] (T4, V4 claim 4)

## 11. Open disagreements, and things nobody could read

- Whether the PCI Express pole pairs are limits on the transmit PLL or filters applied to the reference: at the
  level of a datasheet that says it copies the standard's transmitter table, they are transmit-PLL limits. The
  standard is unread.
- SATA transmit rise-time minimum and clock-recovery corner (section 2.5).
- Full-rate designs at 3.125 Gb/s on 0.18 um: named, unread.
- The fan-out-of-four rule rests on one 1998 thesis. Palermo's own two documents give 30 and 40 ps for the
  same 90 nm node.
- The 101-stage ring on the SG13G2 chip that ran 4.9 times faster than predicted.
- Leads nobody followed: the 1.3 to 3.6 GHz PLL on sky130's first shuttle; the SG13G2 chip report's other
  measurements; a 2024 journal paper said to model QFN bond wires to 100 GHz.
  *[2026-12-12: survey 4 read the SG13G2 chip report's other measurements, once: an analog-to-digital converter's
  figures. Neither reader of survey 4 found a measurement of jitter, phase noise or supply current there; the second
  reader went through the converter's chapter by search and not line by line. (RS4; RR4)]*
- Four jitter figures were taken from a SATA-IO change notice that calls itself an internal working document.
  They are not used unless the public test document carries the same figure.

**Unread, and the owner's call to fetch:** the USB 3.2 specification (free, 24 MB); the SATA specification
($75); IEEE 802.3 clauses; anything from PCI-SIG; three Berkeley theses on generated links, one on Intel 16
(14.7 MB, 50 MB, one unsized); a 2025 slide set on class tape-outs in Intel 16; the DisplayPort and dual-mode
standards (members only); the DFI specification; papers behind IEEE Xplore listed in S5 section 6 and S6. A PDF
of SATA Revision 3.0 appears to be served from sata-io.org; nobody here opened it.

## 12. The method's own record

- **Planted errors:** 21 of 21 caught by the seven verifiers.
- **Refuted or corrected by verifiers:** "no analog block generated on two open PDKs" (weakly: ring macros
  exist); "no full-rate design at 2.5 to 6 Gb/s" (at the low end); "no chip project under a CERN licence";
  "no primary source gives a QFN lead model"; "no measured ring oscillator on SG13G2 or gf180mcu"; "no stated
  fan-out-of-four figure for 130 and 65 nm"; the lead's report that spread-spectrum tracking was shown; the
  surveyor's line that the Intel 16 transmitter was made with the open framework; "ran out of margin", which
  the source words as "almost no margin".
- **The lead's slips:** a PDF route that swaps table rows, given to every agent before it was tried on a table;
  a rule against saving fetched text that eleven of fifteen agents broke because it fought the work; a brief that
  conflicted with the rules file; a wrong assumption about gf180mcu's speed; one sum done by hand and wrong;
  two findings passed to the owner in a surveyor's words before a verifier had read the source.
- **`pdftotext -layout` gave wrong row pairings in six tables across the two surveys.** `-raw` and `-table`
  agreed with each other every time they were compared.
- **Times in report headers are not the clock's.** The ledger stamps are.
- **This file was itself checked on 2026-12-09**, in the review of the plan (PV1 part 5, 79 items; PV3 on
  item 38). One figure was wrong (the gf180mcu pad pole, now 1.9 to 2.3 GHz), four marks were too strong and
  eleven lines said more than their reports; items 1, 4, 9, 14, 16, 20, 30, 33, 33a, 38, 40, 49 and 67,
  four rows of table 2.3, and the tables of sections 4.1 and 4.2 were corrected. Two things in it had come from the lead's memory and
  not from any report: "an LC PLL" in item 49 and "Ethernet switch" in item 67.
- **Cost:** 22 agents, 5,420,197 tokens by the harness's notices (survey 1: 2,955,603; survey 2: 2,464,594;
  the seven verifiers 1,547,622 of that). The lead's own use is not measured.
- **Surveys 3 and 4 (2026-12-12)** read the web again for reference figures: three surveyors, one for each kit, and
  then one surveyor on the SG13G2 ring's own report, all of them and their second readers AI agents that the lead
  started and briefed, which the owner allowed to be read for its figures, copying no file; the tables of numbers
  and the logs in the folder below that report were read too, on the lead's ruling. The rows went to second readers,
  who were given the rows and not the reports; eight rows did not go: two that the lead set aside (RS1 S3 and S11),
  two that the surveyor's own later rows replaced (RS3 S1 and S2), a third party's check (RS3 S4), and three on
  other parts of the SG13G2 chip (RS4 S54 to S56). The lead had altered the rows in sixteen places as a control,
  listed in keys written before the second readers began, and the second readers caught fifteen. The one missed was
  a condition added to a measured figure in the sky130 ring's row, a trim setting that the source does not give for
  it; what item 38 says of that ring's trim therefore rests on the surveyor alone. Items 36, 38 and 40 were
  corrected from rows read twice; where a sentence rests on one reading, it says so. What the correction does not
  show: that a source is right where two readers agree on what it says; which revision of a page or file was read,
  beyond the time of reading each row gives and a revision where a row names one; that "not stated" means more than
  that the readers did not find it; and anything about the older text of these items, whose reports were not read
  again. No other item of this file was read again or set against the new surveys' rows. The lead's own check of the
  figures was a script that looked for each figure in both readers' rows; it sees no clause that holds no figure. A
  verifier then read the corrected text on a copy in which the lead had planted five errors; it found the five and,
  besides them, faults and loose wordings of the lead's own, which were mended, but for five remarks on wording that
  were passed over. A second verifier then read the mended text beside the plan's amendment A19, on a copy with
  seven planted errors, one of them in this file; it opened no source and held the text to the readers' reports, in
  the parts of them it cites. It named six of the seven, the one in this file among them; the one it missed was in
  the plan. It found this file and that amendment to disagree in two places, where the fault was the amendment's,
  and in this file three things mended since: the second row of TopMetal2 was told as "the same three figures" in
  words that read as TopMetal1's, the budget file was named once for its two places, and the third ring's missing
  instrument was not told. The planted error it missed was a clause on what a surveyor had not read; so the lead set
  the fourth surveyor's own table of what it left unread against item 38, which no reader had been asked to do, and
  added what was missing there: the report's plots and the fuller report elsewhere. The same was not done then for
  the reports of the first three surveyors and of their second readers; one reader has done it since, against the
  plan's amendment A18 and the reference file, and what it found is told in A18. No item of this file was changed
  from it. A verifier then read A18's mend and this bullet's words on it, on a copy with planted errors, and the
  words here for whose reports they were are mended after its reading. Nobody has read these last mends, and no
  whole run of the repository's one command has been made on a tree that holds this text; that command and the tools
  that carry a tree to the public repository do not read prose.
- **Survey 5 (2026-12-12)** read the fuller report of the SG13G2 rings' measurement in its authors' other
  repository, which the owner allowed to be read for its figures in a second answer, copying no file: one surveyor,
  then two second readers who were given its 133 rows and lines with eight changes of the lead's among them and
  named all eight. In item 38 one sentence was changed from it and one added, and nothing else in this file but
  this bullet and the note at the file's head. What it found, and what its readers did not read, is in PLAN.md,
  A20. A verifier has since read those sentences and that amendment on a copy with planted errors; the amendment
  and this bullet were mended after its reading, and nobody has read those mends.
