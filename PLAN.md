# OpenPHY plan of record

**APPROVED by the owner, 2026-12-09.** His words are at the end of section 1, and his answers are entered at
O3, O4 and O9 in section 5 and in section 10. The paragraph below is the header draft 7 carried when he read
it. The lead rewrote the end of this paragraph on 2026-12-10; as approved it ended "it; apart from those
entries the text is as he approved it." What is not as he approved it: this paragraph's end; his two answers
of 2026-12-10 in section 5, which stand there with the lead's question and the lead's reading of each beside
them (the questions and the readings are the lead's, not his); the lead's notes of that day (in italics
inside square brackets, each beginning "The lead's note"); and section 12, which the lead added and the owner
has not read. The rest is as he approved it.
*[The lead's note, 2026-12-11: after the repository was first published the owner wrote that he had reviewed
section 12 and that there was nothing to do there. His words are in that section, with the lead's reading of
which text they are said of and of what they do and do not cover. What the section has gained since then he
has not read. (Section 12: A13.)]*

**DRAFT 7, 2026-12-09. Not approved.** Three reviewers, told to refute it, read this plan three times. The
design reviewer would not approve draft 1, would approve draft 2 with changes, and approved draft 3 with five
more. The citation and method reviewers each named the lines of draft 3 that still had to change. Draft 4 made
those changes, and a fourth checker compared it with draft 3 change by change and found sixteen faults in how
they were made. Draft 5 answered them. The same checker read the answers, accepted most, and named eight more
lines. Draft 6 changed them, and a fifth checker read that step and named five more. This draft changes those;
no checker has read these last changes, which section 11 lists with everything nobody could check. Nothing
here is to be acted on until the owner has said yes.

Written by the lead. The record is in `.ledger/plan/`; the reviewers' reports are in `research/plan-review/`.
*[The lead's note, 2026-12-10: neither the record nor the reviewers' reports is in the public repository; the
owner keeps them. (Section 12: A10.)]*

**The marks.**

- **[F n]** rests on numbered item n of `research/FINDINGS.md`, with the standing that item has there.
  "[F table 2.3]", "[F 2.4]" and "[F 4.1]" name a table or section of it.
- **[S n]**, **[T n]**, **[V n]** rest on a surveyor's or verifier's report in `research/survey-1/` or
  `research/survey-2/`, where no findings item carries the point. *[The lead's note, 2026-12-10: those reports,
  and the reviewers' reports that the mark R below names, are not in the public repository; the owner keeps
  them, and the marks cite them by name. (Section 12: A10.)]*
- **[R]** found in the review of this plan. The reviewer and finding are named: "PV2-4" is the fourth finding
  of PV2's first report, "PV2R-4" of its re-check, "PV2P-4" of its third pass. "PV3 pass 3, 1.4" is a section
  of PV3's third report, and "PV4 7" a finding of the fourth checker's first report, on draft 4; "PV4's re-check" is its second, on
  draft 5. The line says who
  read the source.
- **[C n]** computed by `research/plan_numbers.py`, block n. Its output is `research/plan_numbers.txt`.
- **[J]** an engineering judgement by the design reviewer (PV2) that it could not source. No silicon stands
  behind PV2 or the lead.
- **[L]** the lead's own judgement, or a check the lead made itself.
- **[O]** the owner's decision.

Each direction is followed by **Wrong if**: the measurement that would show it wrong. Section 2 states facts;
each stands or falls by the source it names.

---

## 1. The owner's words

All from 2026-12-09, verbatim and whole. The lead checked each against the session's transcript on that date.
The reviewers could not open the transcript and say so in their reports.

**On method:**

> Good evening, today we will be starting a longer term project, but before we begin, Id like you to look into
> HonestFramework and ParcelRound (how I prefer to work with AI, once directory back), as well as TimeSheet and
> Overseer (how physical resources are managed when needed with multiple AI collaborators)

**On working rules**, in answer to the lead's three questions (the name to book shared hardware under in
TimeSheet; whether the Overseer desk is in force; which model subagents use). The same message goes on to the
project paragraph below.

> 1. OpenPHY
> 2. Yes but you likely wont need it yet, research work mostly for now
> 3. Sonnet as default subagent, more complex work goes to Opus

**The project:**

> We are going to begin working on designing a fully open source high speed PHY set, beginning with a unified
> SerDes aiming to allow different adapters to be placed with it for different protocols, aiming for PCIe Gen2
> (Gen1 would be an acceptable compromise for a first version), as well as similar speed signals like Ethernet,
> USB, SATA, etc. As the current space lacks open source high speed options, that is where our project will aim
> to approach. The project will likely grow to become very large in time, and is not expected to be 'finished'
> anytime soon, as well, we will have to build it in such a way that it serves as a generator to allow designers
> to plug in their PDK information to generate a compatible design. ADPLL's may be a useful direction to
> investigate here.

**Scope**, in answer to six questions (rate ceiling; lanes; process; what a user receives; silicon; licence):

> 1. The goal is to ideally continue going up in speed, though understandable if that will require waiting for a
> smaller process size like Intel 16nm.
> 2. Aim for several lanes since they will be needed in the future
> 3. Open PDK's for now, the 180-65nm range is good. Eventually aiming to be placed on Intel Foundry 16nm
> 4. Undecided yet
> 5. Yes, a physical working chip is the ideal goal of this project, acting as the PoC to bring towards Intel or
> another foundry
> 6. Undecided as of yet, likely CERN-OHL
>
> A longer term goal of the project is to develop an open source GPU, this is the foundational structure of that
> in a way, no specific GPU work needs to be done currently, but that is the general 'driving force' for the
> design, along with providing open source options for high speed signals

**Display and memory**, approving the second survey:

> Yes, queue it. We will avoid HDMI and only use DP, it can be easily converted anyway by the user. The memory
> controller will be a second project once this is further along, though any parallel development is good

**Approval**, in answer to four questions. (This bracket is the lead's description of what he asked, taken
from section 10 and O9; none of it is the owner's wording: whether to create a repository and whether it is
private; the tool image download and three small fetches; whether the Overseer desk or TimeSheet covers that
download and the disk; whether his long-run rule from another project holds here.) The owner's message, whole:

> 1. Create it private for now
> 2. Fine to download
> 3. No need to request for downloads
> 4. Yes, long runs go back to you to prevent idle agents (Over an hour)
> *Plan is otherwise approved

**The lead's reading, which is the lead's and not the owner's.** The first thing to deliver is one working
serial lane and the generator that made it, shown on open process kits. The owner's aim is PCI Express Gen2
(5 Gb/s); this plan commits its first silicon to the 2.5 Gb/s he called an acceptable compromise and attempts
5 Gb/s on the same chip. *[The lead's note, 2026-12-10: on the rate the lead reads the owner's answer of that
day, quoted whole under O2 in section 5, as overruling this sentence. That it does is the lead's reading. The
sentence is left as it was approved. (Section 12: A8.)]* The owner
named Intel Foundry 16nm; that it is a FinFET process is the lead's reading
of the findings. No GPU work is planned. Memory work is not planned here either, though the owner said parallel
development is good; that is a gap he may want filled.

## 2. What the surveys and the review established

Facts, each with its standing. What the lead makes of them is in section 3.

1. **No open serial link of 1 Gb/s or more with published silicon was found on the three open kits.** An
   absence that stood through three surveyors and a verifier's twelve searches; it cannot be proved. [F 1]
   About ten neighbouring projects appeared between July and December 2026. None has silicon, and the furthest
   has its clock loop "still pending". [F 6, 42, 43]
2. **Three rings have been measured on these kits against a prediction, and they do not agree with each
   other.** [F 38; C 8]
   - sky130: 0.53 of a simulated figure whose basis (schematic or layout) is not stated anywhere.
   - SG13G2: 0.69 of a capacitance-only extraction, 0.58 of the schematic, and 0.77 of the same extraction at
     the slow corner. Its own authors call the result "not yet justified".
   - gf180mcu: about 120 ps of delay per stage measured against 116.5 ps in the library table. That is
     agreement, on one fit, with no simulation by the project to compare.
3. **The kits are not one speed class.** At the typical corner a gf180mcu gate at 5 V is 3.0 to 3.4 times
   slower than sky130's and 3.9 to 4.0 times slower than SG13G2's. [F 4.1; C 9]
4. **By library capacitance alone, with 25 ohm, the pads' poles are 8 to 27 GHz on SG13G2, 5.7 GHz on sky130's
   general-purpose pad, and 1.9 to 2.3 GHz on gf180mcu.** [F 4.2; C 10] No kit's pad can simply be used: IHP's
   bond-pad model is an empty placeholder and its analog pad has 587 ohm in front of the protected pin; sky130's
   published analog pad has no usable model. [F 33, 33a, 35]
5. **PIPE's "SerDes architecture" leaves the PHY only the serialiser, the deserialiser, clock recovery and the
   analog buffers**, and DisplayPort and USB4 must use it. [F 7, 8] Its licence allows reproduction "for
   internal use only" and grants no patent licence. [F 11]
6. **The frameworks read keep a closed process in a separate repository.** [F 60] CERN-OHL-W has a term for
   material joined through a documented interface. Whether a private process plugin would qualify is the lead's
   reading; no CERN text says so. [F 63]
7. **On clock recovery, from the review.** The two papers were read by PV2 and again by the lead; the first
   also by PV3.
   - A frequency offset of p ppm moves the data by p millionths of a bit time every bit, whatever the rate.
     At 5000 ppm a loop that updates once per 20-bit word must move 0.1 of a bit time per update. [C 4]
   - The 0.13 um, 5 Gb/s digital loop of F 18 updates every 8 bit times. Its authors compute a ceiling of
     972 ppm from its register widths; nothing in the paper measures a tracking limit. [C 4; R: PV2-2, PV3R 3.1]
   - A second paper puts a conventional phase-interpolator loop with typical parameters at "about 490 parts per
     million". [R: PV2-2] Its own wide-tracking design (the one in F 19) had 28 ps of recovered-clock jitter,
     which its authors put down to a loop bandwidth of about 32 MHz against a target of 6. [R: PV2R part A]
     The paper calls the 32 MHz "measured". [L: read by the lead alone, 2026-12-09]
8. **On spread-spectrum clocking, from the re-check.** [R: PV2R-3; both documents read by PV2 and again by the
   lead; both are second-hand to standards nobody has read] *[The lead's note, 2026-12-10: the owner has since
   given copies of the USB 3.2 specification and the PCI Express Base Specification, and both have been read.
   No report compares the spread figures of this item with them; see A9 in section 12. (Section 12: A9.)]*
   - *USB transmitters must spread.* A USB 3.2 transmitter compliance log passes a frequency deviation only
     between -5300 and -3700 ppm, a modulation rate of 30 to 33 kHz, and a slope of at most 1250 ppm per
     microsecond. It cites the specification's Table 6-16. That slope is 3.8 times a 33 kHz triangle's. [C 13]
     The run was at 10 Gb/s; whether the slope limit is the same at 5 Gb/s is not in the log.
   - *PCI Express is more than one case.* A Texas Instruments note says that in the common-clock arrangement
     both ends are "clocked by the same PLL". Spread there is 0 to -0.5 percent at 30 to 33 kHz. [F table 2.3,
     from another vendor's note; L: the lead read the same figures on page 4 of this note, alone] With
     separate references up to 600 ppm is allowed between the ends, and where each spreads on its own the most is
     -0.3 percent. (The same note elsewhere says independent spread "adds another 5000 ppm"; it does not agree
     with itself.)
9. **On the rings and the tools.** [R: PV3 section 3 and PV3R section 3; one reading each unless marked]
   - Only the gf180mcu ring has a public extracted netlist (Apache-2.0). The SG13G2 ring's source is in a
     submodule on a host that did not answer, and that repository's licence text is GPL-3.0. The sky130 figure
     is a comment in a Verilog file with no testbench.
   - At that SG13G2 chip's tape-out the kit had no parasitic-extraction rules. Afterwards its authors found
     Magic's capacitances "about 100x too large" and used a windowed KLayout run, capacitance only. Today the
     kit ships a Magic extraction file (version 1.0.1, March 2026, "pre-release") and calls itself "Early
     Access". No KLayout extraction deck for it was found.
   - The kit's own files agree on one plate capacitance. Metal2 over Metal1 works out by hand at
     67.22 aF per square micron, and the Magic file says 67.225. [C 16] The gap is 0.54 um: the kit's
     cross-section script sets Metal1 at 0.42 um and the via above it at 0.54 um and deposits the layer as their
     sum, which is the stack file's 0.96 um. [R: PV3 pass 3, section 3; L: the script's lines read again by the lead] The lead had read it so; PV3 first read
     0.96 um as the gap and got 37.8. The Magic file's other figure, 73.947, is a high-capacitance corner. No
     independent permittivity was found for sky130: its Magic file's 70.519 implies 4.50, and 3.9 would give
     61.1.
   - SG13G2's transistor models come with five process sections and with mismatch libraries. Nobody here has
     run the mismatch libraries in ngspice. No transistor corner is documented at 1.08 V and 125 C, the
     corner of the kit's slow timing file: a slow SPICE run is the slow section at that supply and temperature
     by the user's choice.
   - One container (IIC-OSIC-TOOLS, release 2026.11) carries all three kits and the tools, in an image of about
     4 GB that wants 20 GB of free disk. IHP's transistor models must be compiled before ngspice runs them.
   - Docker Desktop (29.2.1) and WSL2 are already installed and running on this machine, and other projects'
     images and distributions are there. Drive C: has 117 GB free and is 94 percent full. No Verilog simulator
     is on the path. [L: checked 2026-12-09; PV3 ran the same checks on its third pass]
10. **On what round 1's gates can stand on.** [R: PV3R section 3; one reading each unless marked]
    - The 0.13 um loop's paper gives enough to rebuild its linear model: its Table II and equation (8). Rebuilt,
      the model gives peaking of 1.08, 1.97 and 3.56 dB and bandwidths of 1.65, 1.85 and 2.21 MHz, against the
      paper's 1.1, 2 and 3.6 dB and 1.6, 1.8 and 2.1 MHz. [C 12; the table read from the page image by PV3 and
      by the lead] Those curves are the paper's calculation, as its captions say. Its measured results are
      the detector's transfer and the jitter tolerance, and limit-cycle plots taken on a similar loop. Nobody
      has read their values from the page.
    - A published 8b/10b table lists all 256 data bytes and 12 control symbols at both disparities, under an
      MIT licence. A second published table agrees with it on all 268 codes, at both disparities. One
      row's disparity flag differs, and by the count of ones the second table's is the wrong one. Whether the
      two tables are independent was not shown.
    - Code that lays out devices on SG13G2 exists (gdsfactory's IHP kit, Apache-2.0; Glayout, MIT; IHP's own
      PyCells). No analog block laid out on that kit by any of them was found.

## 3. Direction

### 3.1 The lane carries raw words; adapters own the protocol

**D1.** The lane's digital face is a raw parallel word of 10, 20 or 40 bits with its clock, in each direction,
as in PIPE's SerDes architecture. Encoding, the elastic buffer and loopback belong to adapters. [F 7]
Scrambling and link training do too, on one surveyor's reading that no verifier re-read. [S2]

**D2.** The lane still does analog work that the protocols need: receiver detection (PIPE has a control signal
for it; the doing is the PHY's) [F 9]; a signal detector with a settable window, since the windows read differ
(65 to 175 mV, 50 or 75 to 200 mV, 100 to 300 mV) [F table 2.3]; transmit idle fast enough for out-of-band
bursts of 106.7 ns [F table 2.3]; transmit swing and de-emphasis set at run time, which DisplayPort's training
needs [F 54] and PIPE's coefficient word carries [F 10]; termination set by calibration [F 26]. *[The lead's
note, 2026-12-10: PCI Express's idle-detect window has since been read in its Base Specification. No report
sets it beside the windows in this sentence; see A9 in section 12. (Section 12: A9.)]*

**D3. [L]** OpenPHY writes its own interface document in its own words, names the PIPE signals it lines up with,
and copies no PIPE table. The document gives each service's timing, so that anything standing in for the lane
(D20) can be held to it. [J: PV2-12]

*Wrong if:* an adapter for one of the five protocols needs something a raw word plus D2's services cannot
give. Round 1's adapter skeleton tests the first coding layer only; the full test is each adapter as it is
written.

### 3.2 The datapath and the frequency plan

**D4.** The datapath is interleaved by a factor N: 2N clock phases at 1/N of the bit rate, N data samplers and
N edge samplers, and an N-to-1 output stage. The designs read at 5 to 6.25 Gb/s whose clocking was stated run
at half rate or slower, on 90 and 65 nm; one runs at quarter rate at 2 Gb/s on 0.18 um. [F 14, 16]

*Wrong if:* parcels F1 and F4 show that eight phases cannot be held inside the spacing error the budget
allots. Then N drops to 2, or phase calibration becomes part of the lane.

**D5. [L, J]** The generator chooses N by scoring three things it can compute from a kit.

1. *The clock period in gate delays.* The literature's rule, from one 1998 thesis, is a period of 6 to 8
   fan-out-of-four delays for a clock made of ordinary gates. [F 15] Applied at each kit's slow corner it gives
   the table below. [C 1] It is a first screen. Custom clocking has beaten it: a ring near 5 GHz on 0.18 um in
   2001. [F 25a]
2. *The number of phases against a phase-error budget.* Each doubling of N doubles the phases to match. One
   measured design had about 8 degrees of error in 90, one sigma. [R: PV2-4, from surveyor S6's reading; the
   paper was not reopened]
3. *The last stage and the pad.* The pad network decides the result at 5 Gb/s. [F 30] One node toggles at the
   full rate whatever N is. [R: PV2-4, from T2]

N is capped at 4 unless phase calibration is planned. [J: PV2-4]

| Kit and its slow corner | 1.25 Gb/s | 2.5 Gb/s | 5 Gb/s | 6 Gb/s | Top rate at N=4 by this screen |
|---|---|---|---|---|---|
| IHP SG13G2 (1.08 V, 125 C; 96.7 ps) | 1 | 2 | 4 | 4 to 8 | 5.2 to 6.9 Gb/s |
| sky130 hs (1.60 V, 150 C; 115.2 ps) | 1 to 2 | 2 to 4 | 4 to 8 | 8 | 4.3 to 5.8 Gb/s |
| sky130 hd (1.60 V, 100 C; 137.5 ps) | 2 | 4 | 8 | 8 | 3.6 to 4.8 Gb/s |
| gf180mcu 7-track (4.5 V, 125 C; 436.5 ps) | 4 to 8 | 8 to 16 | 16 or more | 16 or more | 1.1 to 1.5 Gb/s |

Each cell is the smallest N at 6 delays to the smallest at 8. The table is printed by the script. [C 1, 2] The
kits' slow corners are not the same corner, and only IHP's slow-corner delay has been recomputed by a second
agent. [F 4.1]

*Wrong if:* the screen's ceiling for SG13G2 (a lane clock of 1.29 to 1.72 GHz [C 2]) is more than a quarter
away from what F1's ring and F4's dividers reach at the slow corner. Then the screen is not used to rank kits.
The quarter is the lead's threshold. [L]

**D6.** One oscillator band and a divider in each lane. The line rate is N x f / D, with N = 4 and D of 1, 2
or 4. A band of 1.25 to 1.62 GHz then gives all ten rates of the first range, and the datapath always runs at
the line rate. [C 3]

| Oscillator | D=4 | D=2 | D=1 |
|---|---|---|---|
| 1.25 GHz | 1.25 Gb/s (1000BASE-X) | 2.5 (PCI Express) | 5 (PCI Express, USB) |
| 1.35 GHz | | 2.7 (DisplayPort) | 5.4 (DisplayPort) |
| 1.5 GHz | 1.5 (SATA) | 3 (SATA) | 6 (SATA) |
| 1.5625 GHz | | 3.125 (XAUI) | |
| 1.62 GHz | 1.62 (DisplayPort) | | |

Draft 1 instead kept the clock fixed and sent each bit two or four times. That ran the phases and the output
stage at 5 to 6.48 Gb/s for every rate. [R: PV2-1; C 3] Repeating bits is a real practice for rates below a
transceiver's range, and needs its own comma detection. [R: PV2-1, from one patent, one reading]

*The rotator sits at the oscillator's frequency, with the dividers after it.* [L; J: PV2R-1 agrees and prices
it] Rotating after the divider would ask one rotator to cover 312.5 MHz to 1.62 GHz. Rotating before it costs
this, which is why the rotator and its dividers are a cell parcel in round 1 (F4):

- all eight phases are rotated, by four matched interpolators in each lane;
- the dividers need a common reset that cannot glitch, or the data and edge samplers swap;
- a runt pulse that reaches a divider is counted, and slips the lane 2 bit times at D=2 and 1 at D=4, so code
  changes must be free of runts and not only monotonic; [C 14]
- a step of 1/64 of a bit time at D=1 takes an 8-bit rotator code; [C 14]
- transmit lanes need a synchronous start, or they are skewed by up to D-1 oscillator periods.

*The committed rate has two routes.* 2.5 Gb/s is 1.25 GHz with D=2, or 625 MHz with D=1, which needs neither
the top of the band nor the dividers. [J: PV2R-1; C 17] Round 1 reports both. *[The lead's note, 2026-12-10:
"the committed rate" was 2.5 Gb/s when this was approved. The owner's answer of that day on the first rate
is quoted whole under O2 in section 5. As the lead reads it, 5 Gb/s is tried first, 2.5 Gb/s is the rate he
accepts if 5 Gb/s cannot be reached, and these are the routes of that accepted rate. (Section 12: A8.)]*

DisplayPort's 1.62 Gb/s needs the very top of the band. A divide-by-3 would give it from 1.215 GHz [C 17], but
eight even phases from an odd divider is awkward [L]; it is listed and not adopted.

The band is per kit. By the screen in D5, SG13G2's lane clock may reach 1.29 to 1.72 GHz and sky130 hs's 1.09
to 1.45 GHz. [C 2]

**D7.** Lanes that share an oscillator share its frequency, its reference and its spread. [C 3; R: PV2-8,
PV2R-3] By frequency one group can carry PCI Express, USB and 1000BASE-X together (all from 1.25 GHz), or
SATA's three rates, or DisplayPort's 2.7 and 5.4 Gb/s, and not PCI Express and DisplayPort at once. By spread it
is narrower: by the compliance log of section 2, item 8, a USB lane's source must spread, and every lane on
it then spreads too. *[The lead's note, 2026-12-10: the USB 3.2 specification has since been read. No report
compares it with the compliance log; see A9 in section 12. (Section 12: A9.)]* That a
1000BASE-X lane may not spread is PV2's judgement; the findings have Ethernet's tolerance only as XAUI's
100 ppm, read once. The generator must allow more than one source in a macro, each with its own reference input
and its own spread setting. [J: PV2R, answer 2] The first chip has one, switchable.

*Wrong if:* round 1's cell work (parcels F1 to F4) shows that on SG13G2 at the slow corner the ring cannot
reach 1.25 GHz with D13's margin, or the rotator and dividers cannot hand over eight clean phases, or the
output stage cannot open an eye at 5 Gb/s into the pad and 50 ohm. Then the band, N or the first rate changes
before anything else is built. *[The lead's note, 2026-12-10: the owner has since answered on the first rate
(section 5, O2). As the lead reads it, 5 Gb/s is tried first and 2.5 Gb/s is accepted if 5 Gb/s is shown out
of reach; that is the lead's reading. (Section 12: A8.)]*

### 3.3 Clocks and clock recovery

**D8.** One clock source is shared by a group of lanes and each receiver has its own phase control. That is
the measured multi-lane design read most closely; it was built for links that share a reference and gives no
figure for frequency offset. [F 16] Per-lane oscillators in what was read do not recover a clock. [F 17]

**D9.** Each receiver's clock recovery is a digital loop with a proportional and an integral path driving a
phase rotator (the paper's "digital-to-phase converter"). [F 18; the paper read by PV2, PV3 and the lead; the name is also in V3's report] It is
split in two. The filter's arithmetic may run slowly, on decimated samples, in ordinary synthesised logic that
moves between kits. A phase accumulator between the filter and the rotator runs at the rotator's own clock; it,
the rotator and the dividers are one hard cell, made per kit, and the plan's hardest. [R: PV2-2; C 4]

**D10.** Spread-spectrum clocking is several cases, from section 2, item 8.

- *PCI Express on a common clock*, with or without spread: both ends share the reference, and the receiver's
  loop sees only what the two paths leave of the spread. [J: PV2-2, PV2R-3]
- *PCI Express on separate references:* up to 600 ppm between the ends; where each end spreads on its own
  by up to 0.3 percent, up to 0.3 percent more between them. [R: PV2P-5] *[The lead's note, 2026-12-10:
  VRP reports that Revision 6.0 splits separate references into SRNS, with no spread, at 600 ppm, and SRIS,
  with each end spreading on its own, at 5600 ppm (VRP-report, line 168). No report sets that beside this
  sentence's figures; the sentence is left as it was approved. (Section 12: A9.)]*
- *USB:* by the compliance log, the transmitter must spread, and the receiver must follow a far end that
  spreads on its own.
- *SATA:* 5000 ppm at 30 to 33 kHz was read once [F 2.4]. Whether a SATA transmitter must spread was not
  established.

One paper tests against 10,600 ppm with both ends spreading. [F 20] Tracking at 30 to 33 kHz is not
demonstrated in anything read. [F 19] Two consequences. The receiver's loop is tested in round 1 against
the USB log's figures, the slope as well as the depth. And a USB lane's transmit clock must be modulated, so
the loop around the oscillator (D11) must be able to spread by half a percent at 30 to 33 kHz inside the slope
limit. That is a requirement on round 2.

*Wrong if:* the USB 3.2 specification's Table 6-16 (O5) differs from the compliance log; or parcel M finds
that following the far end's spread is not the binding case. *[The lead's note, 2026-12-10: the USB 3.2
specification (Revision 1.1) has since been read by one agent and checked by a second. Neither report compares
its spread figures with the compliance log, and the targets file's spread stimulus still rests on the log
alone. So this test has not been made; it is owed. RU puts the spread's figures under Tables 6-17 and 6-18
and calls Table 6-16 an informative jitter budget (RU-report, lines 17, 146 and 180 to 186); the sentence's
"Table 6-16" is left as it was approved. (Section 12: A9.)]*

**D11. [O for the direction; J for the choices]** The owner named digital PLLs as a direction to investigate.
The plan investigates and does not presume the answer. Four candidates for the loop around the oscillator:

- a bang-bang detector with a way to hold its gain [F 21], and a small delay cell for fractional ratios
  [J: PV2-5];
- a fine time-to-digital converter, which is a second custom cell per kit;
- an analog charge-pump loop around the same oscillator;
- a multiplying delay-locked loop: a coarse frequency loop, a bang-bang fine loop, and the reference edge
  replacing the ring's own. The best ring figure in the findings, 2 ps at 2.5 GHz on 90 nm, is this structure.
  [F 24; the structure from S5's table, one reading] It gives whole-number ratios only, unless a delay cell is
  added. [J: PV2R-10]

Ratios on a 100 MHz reference are 12.5, 13.5, 15, 15.625 and 16.2; on 25 MHz, 50, 54, 60, 62.5 and
64.8. [C 6]

A converter whose step is one typical fan-out-of-four delay (about 60 ps on SG13G2) is not among the
candidates. By a
formula the lead and PV2 both recall and neither sourced, its step alone gives 4 to 19 ps of jitter [C 5],
against a 3.0 ps low-frequency limit read once for 5 GT/s [F 2.4]. The two figures are not taken over the same
band, so the comparison is rough. *[The lead's note, 2026-12-10: the targets file has the 3.0 ps from
publishers' copies of the PCI Express Base 2.x tables (research RT, checked by VRT), and FINDINGS 2.4 had it
once; its standing there is "confirmed". The Base Specification, Revision 6.0, has since been read, and its
table has no such row at 5.0 GT/s, so the file keeps the 3.0 ps only as history, not checked and not used.
The comparison above has not been made again with the figures of section 12. (Section 12: A9.)]*

*Wrong if:* round 2's jitter estimate (D15), once it has reproduced a published figure, puts a gate-delay
converter inside the budget.

**D12. [J: PV2-6, PV2R-4]** The first oscillator on SG13G2 is a four-stage differential ring behind a
regulator. It gives the eight phases directly. Two published fixes for a ring's supply sensitivity are a
compensating current (3.95 ps against 8.22 ps with 10 mV of supply noise, at 1.4 GHz) and a replica regulator
(1.9 ps at 1.5 GHz), on 0.13 and 0.18 um. [F 25, one reading] An LC oscillator gives two phases and would need
a tank and a divider near 6.5 GHz to make eight; it is a side branch and not on round 2's path. The ring needs
77 ps per stage at 1.62 GHz. [C 7]

The regulator's input is a decision for round 2. Fed from the 1.2 V core, it leaves the ring perhaps 0.9 to
1.0 V; at the 12 percent per 100 mV of the one SG13G2 ring measured, 1.62 GHz there is worth 1.79 to 2.07 GHz at
1.08 V. [C 15; the slope read by PV2 and the lead] Fed from the 3.3 V supply through a thick-oxide device, it
costs a second kind of transistor. F1 reports the ring both ways.

D13's line for a 1.25 GHz oscillator is 1.92 GHz on schematic: 65 ps a stage, 0.67 of the kit's slow-corner
fan-out-of-four delay, with four interpolators on each stage. [C 15] PV2 judges that plausible from the 3.3 V
supply and unlikely from the core. [J: PV2 pass 3, section 4] If the ring misses it both ways and reaches the
line for 625 MHz, the first chip is a 2.5 Gb/s chip. *[The lead's note, 2026-12-10: as the lead reads the
owner's answer of that day (section 5, O2), this is the case in which he accepts 2.5 Gb/s. (Section 12: A8.)]*
*[The lead's note, 2026-12-24: on schematic the ring reaches the 1.92 GHz line from the core. Parcel F1's ring,
in the tree since the merge told in section 12, reaches 2.104 GHz at the slow corner from 0.9 V, the voltage
assumed for the regulator fed from the core (no regulator is designed), with the gate's stand-in for the
interpolators' load and no layout. Gate F1 passes on it on devices split six ways, which the owner accepted on that
day, stated loudly. (Section 12: A23.)]*

**D13.** *For claims:* until OpenPHY has silicon of its own, a frequency is claimed only at the slow corner, on
a layout extracted with an extractor that has passed parcel X's check, and is reported beside the ratios others
measured (section 2, item 2). X records one of two results for an extractor that passes: "passed", or "passed,
coupling unchecked" where its coupled-pair check could not be done. The second may not carry a claim about a
ring, a rotator or clock wiring, and `spec/extractors.py` refuses it for those by name. [R: PV2P-1, PV4 7]
Draft 1's factor of 0.6 was a number that looked like a rule. It sat inside the four ratios, above two of them
and below two. [R: PV1 finding 8, PV2-7]

*For design:* a margin from the one SG13G2 chip, until a calibration chip (O8) reports. [J: PV2R-5] That chip
ran at 0.77 of its slow-corner extraction, and its extraction at 0.84 of its schematic. So a design must show,
at the slow corner, 1.29 times the frequency it needs on extracted layout and 1.53 times on schematic:
1.62 and 1.92 GHz for a 1.25 GHz oscillator, 2.10 and 2.49 GHz for 1.62 GHz, 0.81 and 0.96 GHz for
625 MHz. [C 15] One chip stands behind those two ratios, and its authors do not yet trust them. The schematic
line is only a screen: another SG13G2 design's extraction, with no silicon, ran at 0.48 to 0.53 of its schematic
[F 38], which would put the line for 1.25 GHz at 3.05 to 3.37 GHz. [C 15; R: PV2 pass 3, section 4] The extracted line
is the one that binds. Parcel L in round 1's second wave measures it, if an extractor passes with its coupling
checked. A ring's ratio says little about an LC tank or a
driver. [J]

*Wrong if:* O8's chip gives a ratio below 0.77. Then the margin was too small, and anything sized by it is
re-checked before the lane tapes out.

**D14.** PCI Express's transmit-PLL bandwidths were read from datasheets: 1.5 to 22 MHz at 2.5 GT/s, confirmed;
8 or 5 to 16 MHz at 5 GT/s, from one garbled copy. Whether they bind the transmit PLL or describe filters
applied to the reference is an open disagreement, and the standard is unread. [F table 2.3, section 11] It
stands or falls by the standard, which cannot be read from here. Separately, a bang-bang receiver loop's
bandwidth moves with input jitter. [F 21] *[The lead's note, 2026-12-10: the standard has since been read from
a copy the owner gave. D14's sentences before "Separately" are replaced by amendment A1 in section 12; they
are left as they were approved. (Section 12: A1.)]*

**D15.** The open simulators cannot yet give a loop's jitter directly. [F 5] OpenPHY needs its own jitter
estimate, and it is not trusted until it reproduces a published silicon figure within a factor of two.
*[The lead's note, 2026-12-12: the owner has since asked whether circuits known to exist should be run through
the generator on each kit, and said yes to an amendment on it. Amendment A17 founds a reference set for each
kit, where such a figure would stand; amendment A18 names the first sets, and they hold no figure of jitter,
since none was found. (Section 12: A17, A18.)]*

*Wrong if* (D8, D9): parcel M cannot find a rotator step, update rate and latency that follow the USB log's
spread inside the tracking error the budget allots; then USB and SATA need a different structure from PCI
Express, and the plan says so before round 2. *[The lead's note, 2026-12-10: the USB log's spread is still
the only stimulus the targets file holds; no report compares it with the USB 3.2 specification. (Section 12: A9.)]* *Wrong if* (D12): parcel F1's ring misses D13's line for
1.25 GHz at the slow corner at both supplies. *[The lead's note, 2026-12-10: the owner has since answered on
the first rate (section 5, O2); what this case means under that answer is the lead's reading, and the reading decides nothing here.
(Section 12: A8.)]*

### 3.4 Pads and the package

**D16.** The pad, its protection and the bond wire are designed with the lane, per kit, and the generator
carries a pad-capacitance budget. [F 30] gf180mcu's library pads are marginal even at 2.5 Gb/s. [T6, one
reading] Because IHP's bond-pad model is empty [F 35], round 1's pad model is built from the library's
capacitance figures [F 4.2], an assumed protection capacitance and 1 nH; the assumption is written in the
targets file and marked as one. [J: PV2R-9]

*Wrong if:* parcel F3's eye at 5 Gb/s is set by something other than the pad network.

### 3.5 Proving it

**D17.** Every lane carries its own instruments: pattern generator and checker, loopbacks, a signal detector,
and an eye monitor that is a spare sampler with time and voltage offsets. [F 50, 51]

**D18.** The first chip is measured in a QFN against an FPGA board's transceiver and an oscilloscope, as one
130 nm chip on a closed process was at 4.8 Gb/s. [F 49] That bench proves a transmitter. It does not prove a
receiver's jitter tolerance, tracking of a spread clock from a separate reference, or the oscillator's phase
noise. For those it needs a reference source that can spread, a way to measure phase noise, and test channels
of known loss; and the oscilloscope needs about 12.5 GHz for 5 Gb/s. [R: PV2-11, judgement; the 12.5 GHz is
surveyor T5's computation] These are a cost for the owner to see before round 4.

**D19.** Compliance is claimed only for a lane with an adapter, since a bare lane cannot enter the test
states. [F 12] The first chip claims rates, bit error ratio and jitter, and no standard.

**D20. [L, J]** Adapters are tried on FPGA boards, with the FPGA's transceiver standing in for the lane behind
a thin shim that makes it obey OpenPHY's interface document. This proves an adapter against the document, not
against OpenPHY's lane. Open USB and PCI Express cores have run on FPGA and vendor transceivers [F 3]; none
was shown to use this interface.

*Wrong if:* the chip's own eye monitor and checker disagree with the oscilloscope and the FPGA's counter on the
same link; then the instruments cannot stand in for a bench. D20 is wrong if an adapter that passes through the
shim fails on OpenPHY's lane for a reason the interface document should have carried.

### 3.6 The closed kit later

**D21.** The generator's core is CMOS only. Both SG13G2 neighbours use bipolar current-mode logic [F 44], which
the other kits do not offer for fast logic [L]. A kit's plugin may use what the kit has.

*Wrong if:* F2 or F3 fails at SG13G2's slow corner in CMOS. Then that kit's plugin uses its bipolar devices,
and the claim that one CMOS core serves every kit is narrowed to the kits where it was shown.

**D22. [L, J]** Everything about a process sits behind one documented interface: a profile of numbers, and
cells described as parameterised generators over that profile, not as layouts drawn per kit. [R: PV2-10,
PV2-13] How layout is generated on SG13G2 is open (section 2, item 10); round 1 decides it by building one
cell. A closed kit's plugin lives in a separate, private repository. Intel 16 has no public price, form or
schedule; the one route read of is a university course's, under NDA. [F 58] Before any such access the
generator should be run on a FinFET rehearsal kit. One open one (ASAP7) is in the tool container [R: PV3's first report, 3.3, one
reading]; its design rules have no resistor, capacitor or inductor, so it cannot rehearse passives. [T1, one
reading] What a 130 nm proof carries to 16 nm is the architecture, the digital loops, the calibrations and the
flow, and not sizing, supplies, the driver or any layout. [J: PV2-13]

*Wrong if:* a second kit cannot be added without changing the generator's core. Every cell generator must
therefore produce a sized schematic on sky130 as well as SG13G2 from its first day.

## 4. Parts of a lane this plan has not designed

The list is PV2's (PV2-10, PV2R). The rounds are the lead's, and differ from PV2's where marked.

| Part | Decided in |
|---|---|
| How analog layout is generated | Round 1, second wave (PV2: round 2) |
| The rotator, its accumulator and its dividers | Round 1 as feasibility (F4); built in round 2 |
| The reference input and fractional ratios; spread on the transmit side; the regulator and supply domains | Round 2. F1 reports the ring at both supply options in round 1 |
| The driver's type and supply. A voltage-mode driver on SG13G2's 1.2 V core reaches 1.2 V at nominal supply and 1.08 V at the low one, so it misses DisplayPort's 1200 mV level at the low supply [J: PV2-10] | Round 1 reports, round 2 decides |
| The channel loss the lane is built for, and the receive equaliser | The lead proposes a loss figure in the targets file with P0a; round 3 builds |
| Electrical idle, common mode, AC coupling | Round 3. F3 reports the idle common mode in round 1 |
| Checking a mixed-signal design with open tools | Round 2 (PV2: round 3). Round 1 has only M's behavioural models |
| Skew between lanes, clock distribution, the dividers' start | F4 reports in round 1; round 3 builds |
| An assumed protection capacitance for the pad | With P0a, before F3 |
| Power, area and electrostatic-discharge targets | Before any tape-out, O8's included |

## 5. Decisions that are the owner's

**O1. Licence.** The owner: "likely CERN-OHL". What the texts say: CERN's FAQ points those with a proprietary
kit to CERN-OHL-W [F 62]; W has the "External Material" term and S does not [F 63]; code under either GPL
cannot be combined with S or W [F 64]; a chip design under CERN-OHL-S exists, and whether it was fabricated is
not established [F 67]. Not settled by any text read: what licence a generator's output carries; whether a
CERN licence meets Tiny Tapeout's rule [F 65]. *The lead's recommendation:* CERN-OHL-W-2.0 for hardware
sources, the owner's choice for the generator's software, and a qualified person to read both before anything
is public. This is not legal advice. Round 1 can start in a private repository without a licence file.
*[The lead's note, 2026-12-10: the owner has since answered O1; his words, and the lead's decisions on them,
are in section 12. (Section 12: A10.)]*

**O2. The first kit for silicon and the first rate.** Needed before round 2 ends. *[The lead's note,
2026-12-10: the owner has since answered the rate half, below; the kit half was not asked and is open. (Section 12: A8.)]* The table's figures are the
findings' [F 4.1 for the delays; the other rows from the items section 2 cites]. The script prints the delays
at each kit's nominal supply, and not those at 3.3 V. [C 9]

| | SG13G2 | sky130 | gf180mcu |
|---|---|---|---|
| Gate delay, typical | 61 ps | 72 to 80 ps | 238 to 248 ps at 5 V; 333 to 345 at 3.3 V |
| Library pad | 0.23 to 0.77 pF | no usable analog pad model | 2.8 to 3.3 pF |
| Thick metal | 2 and 3 um | 1.2 um | up to 3 um by option |
| Transistor models | one continuous model; one open report against it | binned; open defect report since 2022 | binned |
| Measured ring against prediction | 0.69, "not yet justified" | 0.53, basis unstated | agrees with the library table, one fit |
| Extraction | unsettled (section 2, item 9) | Magic, the kit's usual route | Magic |
| Cheapest route read | open runs: free in 2024 to 2025 for non-commercial use, a slide sketches EUR 2,400 to 3,500 from 2026; or EUR 5,840 minimum through Europractice | $14,950 for up to 15 mm2 | $3,000 for 4.9 mm2; next run not dated |
| Catch | "early access"; samples from open runs stay IHP's | no route through Europractice | by the D5 screen, about 1.1 to 1.5 Gb/s at N=4 |

*The lead's recommendation, as narrowed by PV2:* SG13G2 first, CMOS only. sky130 second, at the level of
profiles and sized schematics until SG13G2 cells have been measured. First silicon commits to 2.5 Gb/s by
either route of D6 and attempts 5 Gb/s on the same lane. *[The lead's note, 2026-12-10: on the rate this
sentence the lead reads the owner's answer, quoted just below, as overruling it. It is left as it was
approved. (Section 12: A8.)]* Two things
could reopen this: no trustworthy
extraction on SG13G2 (parcel X), and IHP's sample rule if it stops a designer measuring an open-run chip, which
nobody checked.

*The owner's answer on the first rate, 2026-12-10 (added after the plan's approval).* The lead had asked "which
rate should the first cells be built for, 2.5 Gb/s first (my lean) or hold at 5 Gb/s?" (the lead's ledger,
entry of 03:58). He was asked about the rate only, so the half of O2 about the first kit is not answered:

> Try for 5Gb/s, accepting 2.5 if unable

As the lead reads it, this overrules the recommendation's sentence on the rate, and the sentence of the lead's reading in section 1
that says the plan "commits its first silicon to the 2.5 Gb/s he called an acceptable compromise and attempts
5 Gb/s on the same chip". *The lead's reading of the answer, which is the lead's and not the owner's:* the
cell parcels (F1 to F4) are built for and judged at 5 Gb/s at the slow corner; 2.5 Gb/s is accepted without a
further word of his when 5 Gb/s is shown out of reach by a parcel's measured attempt that a verifier told to
refute has failed to break, and he is told when that happens. A pass line that an ideal circuit cannot meet
is not such a showing. No row of section 6 is changed by this: F3's row already names both rates, F4's holds
"each D", F1's is stated at the oscillator's frequency, which the rate's divider does not change, and F2's is
stated at the lane clock of 6 Gb/s (1.5 GHz), on which the owner's next answer bears. *[The lead's note,
2026-12-24: the fall-back this reading describes was not taken for the output stage. Asked that day whether to
revise gate F3's pad control first or to accept 2.5 Gb/s now, a verifier having redone the 5 Gb/s attempt and found
its account true, the owner answered "Revise the control"; the first rate stays 5 Gb/s, and gate F3's control was
revised by its gate's writer. (Section 12: A23.)]*

*The owner's answer on the sampler's clock, 2026-12-10 (added after approval).* The lead had asked "For the
first version, is the sampler judged at 5 Gb/s's clock (400 ps) with 6 Gb/s only reported, or held to 6
Gb/s's (333 ps) as the plan's row says?" (the lead's ledger, entry of 04:15; the clocks are 1.25 GHz and
1.5 GHz, and 333 ps is 333.3 ps):

> Hold to 6 if able, settling with 5 if unable

*The lead's reading, which is the lead's and not the owner's:* F2's row stands as written. If 1.5 GHz is shown
out of reach, by the same kind of showing as above, the sampler is judged at 1.25 GHz without a further word
of his, and he is told. It is an answer about the sampler and raises no other cell's row. Read together with
his answer on the first rate, the lead reads the sampler as having three steps: the clock of 6 Gb/s, then
the clock of 5 Gb/s, then that of 2.5 Gb/s at divider 2, where, as the entry says, the lane clock halves and the
time doubles (the lead's ledger, entry of 04:15, reading 3). That too is the lead's reading.

**O3. A repository, and where the record lives.** The folder is not a git repository. Whether to create one,
where it is hosted and whether it is private are the owner's. The method wants the ledger outside every working
tree and ignored by version control; today `.ledger/` is inside this folder. *Recommendation:* a private
repository made from this folder with `.ledger/` ignored, and agents' working trees elsewhere. `research/`
holds tables taken from PIPE ("for internal use only") and should stay out of anything public until reviewed.
*[The lead's note, 2026-12-10: what that review was, what followed it, and what of research/ is in the public
repository are in section 12; the owner has since asked for a public repository. (Section 12: A10.)]*
*[The lead's note, 2026-12-11: the ledger itself stays out of version control, as this says. By the owner's word of
2026-12-11 a frozen copy of it is in the public repository, under `ledger/`. (Section 12: A14.)]*
*Answered 2026-12-09:* "Create it private for now". [O] The lead's reading: a repository in this folder with
no remote. Hosting it anywhere, even privately, sends its contents to an outside service and is asked
separately.

**O4. Tools, and what they do to this machine.** No install is needed for a container runtime: Docker Desktop
and WSL2 are here and running. What is needed is a download of the tool image (about 4 GB, 20 GB of disk, on
a drive that is 94 percent full with 117 GB free), with the three kits in it. Other projects' images and
distributions on this machine are not touched. The model parcel needs only Python, which is here. Every other
parcel needs the image, the adapter parcel included, since no Verilog simulator is installed. Three small things
would be fetched: one published 8b/10b table (8 kB, MIT), and the gf180mcu ring's two repositories, its design
(Apache-2.0) and its measurements (CC BY 4.0).
The SG13G2 ring's repository carries a GPL-3.0 text; the plan does not fetch it. The facts about this machine
are the lead's own check. [L: section 2, item 9]
*Answered 2026-12-09:* "Fine to download" and "No need to request for downloads". [O] The lead's reading: the
first covers the tool image and the three small fetches named above; the second means a download needs no
request on the Overseer desk and no TimeSheet booking. His answer does not mention disk space; the lead takes
the approval of the download to cover the space it uses, and that is the lead's inference.

**O5. Documents.** Those that would change the most: the USB 3.2 specification (free, 24 MB), which would
settle D10 at first hand; and the Berkeley thesis on the Intel 16 transmitter (14.7 MB). The full list is in
the findings, section 11. *[The lead's note, 2026-12-10: the owner has since given a copy of the USB 3.2
specification, and it has been read. D10 has not been settled by it: no report compares its spread figures
with the compliance log. (Section 12: A9.)]*

**O6. HDMI.** "Easily converted" holds for active converters and not for passive adapters. [F 52] The plan
builds DisplayPort only, as the owner said.

**O7. What a user receives.** Still "Undecided yet". Round 1 does not need it.

**O8. A small calibration chip before the lane.** PV2's proposal, and the lead agrees. It is taped out at the
end of round 2 from round 2's cells, and the lane does not tape out until its ring, rotator and driver have
been measured, unless the owner chooses to overlap the two with the risk stated. [J: PV2R-6] The reason for
the order: the one SG13G2 precedent took about 13 months from its tape-out run to its ring measurement.
[R: PV2R-6, one reading] PV2's list for the chip: the ring and its regulator; the rotator and dividers with a
way to measure phase spacing; rings with stepped wire loads, to calibrate extraction; a sampler with an offset
setting; the 4-to-1 stage, driver and pad with a pattern generator; a point to inject supply noise; a fast
synthesised accumulator; a bare bonded pad; and a candidate delay cell or converter for D11's loop, if round 2
has chosen one. The routes and prices are in O2's table. Spending is the owner's.

**O9. Long runs.** For another project the owner ruled on 2026-09-29: "dont have the individual agents all
run the full suites, have them hand back large runs to you to monitor rather than them, but they should still
verify and test as much as they can quickly". (ParcelRound's METHOD.md on `origin/main`, read by the lead and
by PV3.) The lead proposes the same here and asks whether it holds.
*Answered 2026-12-09:* "Yes, long runs go back to you to prevent idle agents (Over an hour)". [O] The lead's
reading: a run expected to pass an hour is handed to the lead to start and watch, and the agent that asked
for it does not wait on it. A run of ten minutes or more on this machine is still booked in TimeSheet, as
before.

## 6. Round 1

Round 1 exists to decide by measurement what draft 1 decided by judgement: the frequency plan, the loop's
structure, the rotator's specification, whether the four hard cells can be made on SG13G2 at its slow corner,
whether that kit's layout can be extracted and trusted, and how layout is generated.

### P0: the lead's, past a verifier before any parcel starts

P0 has two parts, because the second cannot exist until the tool image is here. [R: PV3 pass 3, 1.3] *P0a* needs
only Python and a repository: the owning files, the registry, the one command, and the gates that are
software. *P0b* needs the image, so it waits on O4: the environment, the SPICE runner, the smoke test, and the
gates that run a simulator. Each part goes past a verifier. Any later change to a file under `spec/` or to a
gate is a seam commit and goes past a verifier too.

*One owning file for each shared fact (P0a).* The plan's own tables are prints of these or of the script.
Where the plan's prose and one of these files differ, the file wins.

- `spec/rates.json`: the ten rates, with protocol, oscillator frequency and divider.
- `spec/interface.json`: word widths and the list of services. `docs/interface.md` is the lead's and agrees
  with it.
- `spec/profile.schema.json` and `spec/profile.py`: the schema of a process profile and the one loader every
  reader uses. A range stays a range and each value carries its standing. Each kit's corners are named in its
  profile (process section, supply, temperature), so "the slow corner" has one owner.
- `spec/budget.py`, which writes `spec/targets.json`: a jitter and eye budget per rate, made before any pass
  line. [J: PV2R-7] It starts from the figures the findings hold, each with its standing: USB's receiver test
  (2.42 ps of random jitter and 40 ps at 50 MHz, confirmed), SATA's 0.37 and 0.52 of a bit, PCI Express's
  3.0 ps and XAUI's 0.35 of a bit (each read once). [F table 2.3, F 2.4] It divides them among the transmit
  clock, the rotator's step, nonlinearity and tracking error, the ring and the sampler. It also carries the
  bit error ratio each claim is made at (1e-12 unless stated); USB's eye heights (180 and 145 mV at 1e-6,
  confirmed); the transmit swing (0.8 to 1.2 V) and the de-emphasis levels; and, for 2.5 Gb/s PCI Express and
  for DisplayPort, where no jitter figure was read, an assumption marked as one. [J: PV2P-4; F table 2.3]
  *[The lead's note, 2026-12-10: in this item the sentence that begins "It starts from" and the sentence that
  begins "It also carries" are replaced by amendment A2 in section 12, written after the USB and PCI Express
  specifications were read. They are left as they were approved. (Section 12: A2.)]*
  The same file holds the band, N, D13's margin, the spread stimulus (5300 ppm, 30 to 33 kHz, 1250 ppm per
  microsecond), the assumed pad and channel figures, and every pass line in the round. *[The lead's note,
  2026-12-10: the targets file still takes this spread stimulus from the compliance log of section 2, item 8,
  alone; see A9 in section 12. (Section 12: A9.)]* It also holds what
  two stand-ins need, so that the ring and the rotator need not wait for each other: an assumed load for one
  interpolator, and the frequency and spacing of an ideal eight-phase source. [R: PV3 pass 3, 1.4] A line that rests on one reading or on an
  assumption says so.

*The environment (P0b).*

- `env/`: the image pinned by digest; a check that prints each tool's version and build date, which every gate
  runs first; `env/kits.json`, the one list of kits, with each kit file's path and hash; where the tree is
  mounted. The list of kits itself is written in P0a, so that the registry can check it; the paths and hashes
  are filled in here.
- The ideal eight-phase source: a netlist under `sim/`, the lead's, with its frequency and spacing read from
  the targets file.
- `sim/`: the one SPICE runner. It takes its corner from the profile and compiles IHP's models.
- A smoke test: one inverter on each kit; and one run of SG13G2's mismatch library, to learn whether ngspice
  takes it.

*The gates.*

- `gates/parcels.json` and `gates/run` (P0a): the registry of parcels, their directories, their gates and
  each gate's hash, and the one command. It walks the registry and the tree and fails by name in both
  directions: a parcel with no gate, a gate with no parcel, a gate whose hash has changed, a rate with no test
  vector, a kit with no profile. In P0a the registry lists only M, whose gate exists then; the other parcels
  are entered with their gates in P0b. The kit check runs against the list of kits from P0a on; the check of kit
  files against their hashes from P0b on.
- Each parcel's gate, at `gate/` under its first directory, is the lead's and not the parcel's: the checker and
  the authority's data. Before the brief goes out the lead runs it against a stub that must fail and a stub
  that must pass. The failing run is the negative control, and its output is kept; the passing run shows the
  gate can be passed. For F2 to F4 the passing stub is a hand-made circuit that meets the line. [R: PV3 pass 3,
  4.1] *[The lead's note, 2026-12-21: this sentence is kept as it was approved. By the owner's two answers of
  that day, quoted in section 12, it no longer binds F3 and F4 while each one's control that must pass is
  announced as it is now: gate F3's is a circuit of transistors judged at a looser line (2.5 Gb/s only, and
  0.08 UI of uncorrelated jitter where the line is 0.01 UI), and gate F4's an interpolator of ideal elements
  judged at a phase spacing of 0.15 UI where the pass line is 0.02; the gate's own run of it, its entry in the
  registry and every run of the one command say so. Gate F2's passing control meets the gate's lines and F1's
  its row's, by their kept runs. (Section 12: A22.)]*
  F1's line may have no passing circuit (D12). For F1 only, the gate takes its pass line as a parameter, and
  the passing run is a hand-made ring against a lower line, stated in the gate's record, so that a real
  circuit still shows the pass branch. F1 itself is held to the line in its row. [R: PV4's re-check, finding 5
  and section 3; PV5 5] The parcel builds what must pass
  the gate; it may add tests and may not change the gate. The gate file is the authority, and its row in the
  table below is a description of it. The gates for M are in P0a; they hold the values of the paper's Fig. 17,
  read from the page image by the lead and by a second reader. Every other gate needs a simulator or a kit
  file from the image, and is in P0b.
- `spec/extractors.py` (P0a): the one place that answers whether an extractor may be used on a kit, and for
  which kind of claim. It reads `calib/passed.json`, which parcel X writes with one of D13's two results for
  each extractor and kit, and refuses by name. With no such file it refuses everything, so it can be tested
  before X exists.
- Seam tests that belong to no parcel, written in P0a and run when the parcels return: a profile written by A
  validates, loads through `spec/profile.py`, and F1's generator takes its first step from it; an extractor
  that has not passed is refused.
- `.gitignore` (with `.ledger/`), `.gitattributes` forcing LF, a check that refuses a CRLF script by name, the
  README and the licence file are the lead's (P0a).

### First wave

Each parcel owns every file under its directories except `gate/`, and nothing else; the briefs list the
files.

| Parcel | Builds | Owns | The gate, and the authority it is tested against | Negative control |
|---|---|---|---|---|
| **M. Loop and link model** | A time-step model of the receiver's loop and rotator, and of a transmitter, channel and pad | `model/` | (1) The gate itself drives the parcel's time-step model, with Table II's parameters, 7.5 ps of Gaussian jitter and a small sinusoidal jitter swept in frequency, and measures the paper's three pairs: peaking within 0.3 dB, bandwidth within 15 percent. A closed form in `model/` does not count. [R: PV2P-2] The jitter is what gives a bang-bang detector a gain; the brief also asks for a linear detector mode, for diagnosis. [R: PV3 pass 3, 2.1] Authority: the paper's calculated curves, which the lead's closed form meets within 0.04 dB and 5.1 percent. [C 12] Also in (1), from the start: the model's jitter tolerance is within a factor of two of the paper's measured one (its Fig. 17) above the loop's bandwidth. [R: PV2P-2] The lead and a second reader read that figure from the page image in P0a, before M's brief goes out, and the gate holds both readings. The model must pass against both; if the readings differ by more than the factor of two, the check is reported and carries no pass. (2) The integral path alone saturates at 972 ppm. That is a check of inputs and is named as one. (3) A linear loop's steady error under a frequency ramp matches its closed form. [C 13] It is then driven with the spread stimulus in the targets file and held to the tracking error the budget allots *[The lead's note, 2026-12-10: lines are added by amendment A7 in section 12; the spread stimulus rests on the compliance log alone (A9). (Section 12: A7, A9.)]* | Doubling the loop's latency must fail (1): it gives 2.62 dB where the paper has 2 [C 12]. One 1/64 step per 20-bit word must lose lock at 5000 ppm and hold at 500 (its limit is 781 ppm [C 4]). With the spread off the tracking error must fall |
| **A. Process profile** | A tool that reads a kit's timing, layer and device files and writes its profile | `tools/profile/`, `profiles/` | (1) For each kit, three table lookups worked by hand by the lead from the pinned file: the tool agrees within 0.1 percent, and refuses a lookup outside the table by name. T6's delays are reported beside the tool's; T6 recorded no file hashes, so they are not the pass line. (2) One gate chain simulated in SPICE per kit is within 15 percent of the profile's delay. Outside that the gate fails and the lead decides, in the ledger. Authority: the hand arithmetic, and the simulator *[The lead's note, 2026-12-10: lines are added, and the lead's decisions under (2) recorded, by amendment A7 in section 12. (Section 12: A7.)]* | Doubling the named delay table of the named inverter at the named corner must double that figure. A table whose axes are in the other order, with values that differ across the diagonal, must still read right |
| **D. Adapter skeleton** | 8b/10b coding, comma alignment, pattern generator and checker, in plain Verilog | `rtl/`, `tb/` | Every code word against the published table of section 2, item 10, which the encoder does not read. The checker counts none for none injected and k for k. Authority: the published table *[The lead's note, 2026-12-10: four lines are added by amendment A6 in section 12, and their keys are listed in A7. (Section 12: A6, A7.)]* | A wrong entry in the encoder's table must fail. An error the checker is told to drop must show as a miscount |
| **X. Extraction and one ring** | A check of each extractor; then the gf180mcu ring predicted from its public extracted netlist | `calib/` | Per extractor, on SG13G2 and sky130. (a) A plate, within 10 percent of the hand figure, with the reading of the stack written in the brief (67.2 aF per square micron for SG13G2's Metal2 over Metal1 [C 16]). On sky130 the brief must name a permittivity from the kit's documentation; if none is found, (a) there is arithmetic on the file's own number and is reported with no pass. (b) A long thin wire's resistance, within 10 percent of sheet resistance times squares. (c) A minimum-width wire, against the area and edge figures in the kit's technology LEF, which both kits publish. (d) A coupled pair at minimum spacing, against a field solver. The image's tool list has one, FasterCap 6.4.0. [R: PV3 pass 3, 5.3, read on the main branch; L: the lead read the same entry at the 2026.11 tag] The tool that writes its input from a layout (klayout-pex) documents sky130 only, and PV3 found no SG13G2 setup for it [R: PV3 pass 3, 5.3]; the lead did not find it in the tag's tool list [L]. So the input may have to be built by hand. Where (d) cannot be done the result is "passed, coupling unchecked", which D13 bars from ring, rotator and clock-wiring claims. [R: PV2R-8, PV2P-1, PV3 pass 3, 5.4] Then the ring: the predicted period against the measured fit of 0.240 ns per inverter plus 4.19 ns, which is about 120 ps of delay per stage. That part has no pass line *[The lead's note, 2026-12-10: lines are added, and a departure from (c) and a change to the control recorded, by amendment A7 in section 12. (Section 12: A7.)]* | The check run with the gap misread as 0.96 um (37.8) must fail. A copy of the extraction file with its capacitances doubled must fail. Magic's result on SG13G2 at the pinned version is reported as a ratio; the "100x" of 2026 is tested, not assumed |
| **F1. Ring** | A four-stage differential ring with eight phases, as a generator from the profile | `cells/ring/` | On SG13G2 at the slow corner, schematic, loaded by four of the assumed interpolator loads: at one or more of D12's supply options it reaches D13's schematic line for 1.25 GHz (1.92 GHz), and the others are reported [R: PV2P-1]; its control covers the band at the fast corner too; the spacing of its eight phases under mismatch is inside the budget. *[The lead's note, 2026-12-24: this row is kept word for word; parcel F1's ring is in the tree since the merge told in section 12. Gate F1 passes on that ring on devices split six ways (each transistor six instances, each resistor two). On that split its check of the spacing under mismatch passed at 1.25, 1.5 and 1.62 GHz, with upper bounds of 0.00494, 0.00564 and 0.00609 of a period against 0.0075. With every device one instance that check is not decided at 1.62 GHz (0.00781 against 0.0075, at 50 seeds). The owner accepted the pass on the split on 2026-12-24, so long as it is stated loudly; the ring's README believes the split honest for the transistors by the kit's mismatch model, and it is not measured on silicon. (Section 12: A23.)]* Reported: its reach against the lines for 1.62 GHz and 625 MHz; its lowest frequency at the fast corner and its gain at 625 MHz and 1.25 GHz; its supply sensitivity; a phase-noise estimate, marked experimental. The frequency predicted from the profile's gate delay is written down before the run. The same generator's sky130 result is reported. Authority: the kit's models *[The lead's note, 2026-12-10: one line is added by amendment A3 in section 12, and the row's lines are listed by key in A7. (Section 12: A3, A7.)]* | Doubling each stage's load must lower the frequency by the amount predicted. Swapping the process section must change the result |
| **F2. Sampler** | A clocked comparator, as a generator | `cells/sampler/` | At the slow corner: resolves the smallest input in the targets file within half a lane clock period at 1.5 GHz; its offset spread is inside the trim range the targets file gives [F 27]; its regeneration time constant meets the error rate the budget allots; its input passes 3 GHz. Noise is reported with no pass line, since the open simulators' noise analysis is experimental [F 5] *[The lead's note, 2026-12-10: one condition is added by amendment A4 in section 12, and the row's lines are listed by key in A7. The owner's answer of that day on the sampler's clock, quoted whole under O2 in section 5, bears on "at 1.5 GHz"; as the lead reads it, the row stands as written. See A8. (Section 12: A4, A7, A8.)]* | An input below the stated smallest must fail. A stub with half the regeneration gain must fail |
| **F3. Output stage** | The 4-to-1 last stage and a driver into 50 ohm and D16's pad model | `cells/txstage/` | At the slow corner, eye height and width at 2.5 and 5 Gb/s meet the targets file, with the phase-spacing and duty-cycle error the budget allots applied, and with de-emphasis of 3.5 and 6 dB. Reported: the swing against the 0.8 V minimum read for PCI Express and USB, the idle common mode, and return loss, for which no figure was read *[The lead's note, 2026-12-10: this cell is replaced by amendment A5 in section 12, and the row's lines are listed by key in A7; it is left as it was approved. (Section 12: A5, A7.)]* | Three times the pad capacitance must close the 5 Gb/s eye by the amount a hand model, written first, predicts *[The lead's note, 2026-12-24: this control is kept word for word. By the owner's answer of that day, quoted in section 12, gate F3 no longer judges it by a hand model. Its model, written first by the gate's writer that day and committed before the code that computes it, is a rule, not a figure: in each run the gate carries the stage's own record at the top capacitance through the pad network to three times the pad's capacitance, using the stage's output admittance read from its return-loss run, and the closures between the two records are the prediction. Each measured closure must lie within its band, 0.002 UI for the width or 10 mV for the height plus 20 percent of the prediction, and one prediction must lie farther from 0 than its band. The hand model is kept whole in the gate's files and not used. The control no longer judges the stage's own edge, which the eye's width and height lines judge; a further failing control shows one bench failing, at one seed: the gate's passing stub at the looser line of its control that must pass, on a bench whose run at three times the pad is made at the top capacitance instead. By the gate's README, a bench whose closure is wrong by less than the band passes. The rate stays 5 Gb/s, and no pass line moved. (Section 12: A23.)]* |
| **F4. Rotator and dividers** | Eight rotated phases from the ring's eight, an 8-bit code, and the dividers for D of 1, 2 and 4 | `cells/rotator/` | At the slow corner, schematic, from 1.25 to 1.62 GHz, fed by the ideal eight-phase source: steps are monotonic; no code change makes a runt pulse; phase spacing at each D, and the nonlinearity over a full turn, are inside the budget; the dividers come out of reset in the named state every time, and two lanes start together. Reported: the same at 625 MHz; the fastest code-update rate and the largest step per update that make no runt. [J: PV2R-1, PV2P-3] Under a 5300 ppm offset at 1.25 GHz the nonlinearity repeats at 6.6 MHz [C 14]; a loop of about 2 MHz does not remove that, and it shows as deterministic jitter. [J: PV2P-3] | A stub that changes code mid-edge without retiming must show the runt the gate looks for. A divider released one cycle late must be caught as a swap of phases |

*Left to the briefs, by PV3's list.* [R: PV3 pass 3, 4.1 and 5] Each parcel's files, one by one. Which reader A uses for
each timing-file format: sky130's upstream files are JSON, and the image's are gzipped text. Where each rate's
test vector lives. A permittivity for sky130's plate check, with its source. That X's ring check also reads
the ring's measurements repository. M's linear detector mode.

**Second wave, briefed from what the first returns.** *L, the layout route* (`layout/`): reads what exists for
SG13G2 (section 2, item 10), then takes F1's ring to a layout that passes the kit's checks, is extracted by an
extractor X has passed with its coupling checked, and is simulated again (with coupling unchecked the result
is reported and carries no claim); the same generator code must make a second variant from changed
parameters with no hand edit. *C, the planner* (`tools/planner/`): D5's three scores as a tool, tested on cells
worked by hand, refusing any plan that needs N above 4. *If M says no:* a model of the wide-tracking loop of
F 19, held to that paper's measured 2500 ppm at 20 kHz. PV2 asked for this in the first wave [R: PV2R-2]; the lead
defers it because it is a second structure whose parameters were lost when the paper's text was extracted.

**READY** means: the gate passes from a clean checkout by the one command; the negative control has been run
and its failing output kept; the report ends with what the parcel did not do. A verifier runs both again.

**Order.**

1. P0a, verified. It needs O3's answer, since a clean checkout needs a repository.
2. M starts when P0a exists. It needs only Python.
3. When the owner has answered O4: P0b, verified; then A, D and X. *[The lead's note, 2026-12-12: by the owner's
   word of that day the speed-up of the one command comes before A, D and X. (Section 12: A16.)]*
4. F1 to F4 start when A's SG13G2 profile has passed its seam test. Their pass lines come from the budget and
   not from M. M's result is compared with F4's rotator afterwards, and any change to the targets then is a
   seam commit. When F1 and F4 have both reported, the lead runs each gate again with the other's real cell in
   place of its stand-in; that is a seam test.
5. The second wave.

The long pole is M if O4 is answered soon, and the owner's answer if not. [R: PV3R]

**What round 1 answers, and what answer would say no.**

- *Can a digital loop with a rotator that can be built follow USB's spread?* No, if M finds no setting that
  keeps the tracking error inside the budget, or if the setting it finds is finer or faster than F4 can make.
  Then USB and SATA need another structure than PCI Express. *[The lead's note, 2026-12-10: "USB's spread"
  here is the compliance log's, which no report has compared with the USB 3.2 specification. (Section 12: A9.)]*
- *Can SG13G2 make the ring, the sampler, the output stage and the rotator for this band at its slow corner?*
  No, if any of F1 to F4 misses its line. If F1 reaches the line for 625 MHz and not for 1.25 GHz, the first
  chip is a 2.5 Gb/s chip and 5 Gb/s waits. PV2 judges that this is the likely result if the regulator is fed from
  the core. [J: PV2 pass 3, section 4] *[The lead's note, 2026-12-10: as the lead reads the owner's answer of
  that day (section 5, O2), this is the case in which he accepts 2.5 Gb/s. (Section 12: A8.)]*
- *Is there an extraction on SG13G2 that can be trusted?* No, if no extractor passes X with its
  coupling checked. Then no claim about a ring, a rotator or clock wiring can be made from a layout on that
  kit, and O2 is reopened.
- *Does the profile describe a kit well enough to choose from?* No, if A's SPICE check fails for a reason the
  lead cannot name. *[The lead's note, 2026-12-10: the lead has recorded in the targets file that, by this
  sentence, gf180mcuD is not yet shown to be described well enough to choose from, and that SG13G2's gap has
  a shown cause. (Section 12: A7.)]*

**What round 1 does not do:** close any loop around the oscillator; lay out more than one cell; choose the
loop's detector; spend anything on silicon.

## 7. After round 1, as intent only

Each round gets its own plan, verified before the owner approves it.

- **Round 2:** the loop around the oscillator, chosen among D11's four, with spread on the transmit side; the
  rotator and its accumulator built; the regulator; the hard cells in layout; the jitter estimate, checked
  against a published figure; a way to check analog and digital together. It ends with O2 decided and, if the
  owner approves the spend, the calibration chip (O8) taped out. *[The lead's note, 2026-12-10: the owner has
  since answered the rate half of O2 (section 5); the half about the first kit was not asked and is open. See
  A8 in section 12. (Section 12: A8.)]*
- **Round 3:** the lane's design, with pad and protection, instruments and behavioural models, while the
  calibration chip is being made.
- **Round 4:** the calibration chip measured; then the lane chip, and the bench of D18.
- **Beside these, from round 1 on:** adapters on FPGA boards (D20). They depend on nothing analog.

## 8. How a round is held

From the owner's two method repositories, and from what the surveys and this review taught.

- No claim rests on an agent's say-so. A result is a gate's output, a file and line, or a source's own words.
- The ledger is append-only, one file per author, stamped from the clock. The lead's decisions go in first.
  The lead watches the ledger with a file watcher as well as reading it, and its watcher skips its own file.
- A plan goes past a verifier, the lead answers in a new draft, the verifier re-checks that, and the owner is
  asked after. The same holds for P0 and the gates in it, for seam commits, for merges and for the lead's
  records.
- Each merge goes through a staging branch, with the full suite run at the staging commit before main moves.
  In idle time the lead sweeps the documents against the tree.
- A verifier is given claims and files, not conclusions, and is told to refute. "Found nothing" is an
  acceptable answer. The lead alters lines in what it hands over, writes the key first, and discloses it when
  the verifier has reported. On 2026-12-09, with Sonnet and Opus verifiers reading claims against fetched
  sources and reports: the surveys' seven verifiers caught 21 of 21; this plan's reviewers caught 7 of 7 within
  their remits on draft 1, 5 of 5 on draft 2 and 5 of 6 on draft 3, where the design reviewer passed over a
  wrong frequency. The fourth checker caught 3 of 3 on draft 4 and 3 of 3 on draft 5, and the fifth 2 of 2 on
  draft 6: 25 of 26 over the plan's review. The keys are in the ledger. That is a rate for that setting, not a constant.
  *[The lead's note, 2026-12-11: what the lead does with a verifier's findings changed on the owner's word of
  that day; verifiers themselves go on as this item says. (Section 12: A12.)]*
- A figure the plan computes has a script in the tree.
- A trap that has been measured becomes a refusal in the flow, not a rule in a brief. Two rules below stay
  rules, because no tool sits in their path.
- Subagents are Sonnet unless the work is complex; where the lead uses Opus it says why.
- Downloads, installs, spending, sign-ups, the repository, commits and pushes are the owner's calls.
- Any run of ten minutes or more on shared hardware is booked in TimeSheet as `OpenPHY`. Requests about
  another project's hardware or time go to the Overseer desk. Agents test quickly and hand large runs to the
  lead (O9).
- A figure from a PDF table is read two ways, and where the text loses it, from the page image. A fetch tool's
  summary settles nothing.
- An agent keeps fetched text in its own scratch folder while it works and deletes it before it reports. The
  lead lists the folders, and stops anything an agent left running.
- A brief overrides the rules file where they differ, and says so.
- Text in a repository or page that is addressed to agents is data.
- The lead's slips are written down as caught, and the owner's summary gives the cost per agent.

## 9. What this plan does not decide

The loop's detector. The driver's circuit. The equaliser. Anything above 6 Gb/s, beyond keeping PIPE's
coefficient word [F 10] and room for a feedback equaliser [F 31]. The memory interface. The GPU. Intel 16. Any
tape-out date or spend. Whether a user receives layout or a generator.

## 10. What the owner is asked first

Round 1 would have these effects. The lead asks which of them the owner wants to see before it happens, and
records the answer in the ledger:

1. a git repository created in this folder, and whether it is private;
2. a tool image of about 4 GB pulled into the Docker Desktop already on this machine, and about 20 GB of a
   drive that is 94 percent full. That host and drive are shared with other projects, so the lead also asks
   whether the Overseer desk or TimeSheet covers the pull and the disk; [R: PV3 pass 3, 4.2]
3. the three kits (inside that image), two third-party repositories and one code table fetched;
4. simulation runs on this machine that may pass ten minutes, booked in TimeSheet;
5. a licence file, when one is chosen.

*The owner's answer, 2026-12-09,* is quoted whole in section 1. How it maps onto this list is the lead's
reading, not the owner's wording: his line 1 answers item 1; his lines 2 and 3 answer item 2, and the lead takes
"Fine to download" to cover item 3's fetches as well; his line 4 answers O9 (runs over an hour go back to the
lead), not item 4, so item 4 stands as proposed: a run of ten minutes or more on this machine is booked in
TimeSheet. Item 5 waits on O1. *[The lead's note, 2026-12-10: O1 is answered, and the licence file is
LICENSE at the top of the tree; on item 1, the owner has since asked for a public repository. (Section 12:
A10.)]*

## 11. This plan's own record

- **Draft 1**, three reviewers. PV1 (citations): 76 rows, 73 with a verdict: 41 held, 23 said more than their
  source, 5 were wrong, 4 were in no source. PV2 (design): not approved; two findings it called fatal, eight
  changes, a list of twelve omissions. PV3 (method and feasibility): one parcel could not be done as written;
  twelve checklist lines not met. The findings file was checked in the same pass and corrected in thirteen
  items and three tables.
- **Draft 2**, the same three. PV1: 30 of its 32 faults answered and 2 partly; of 99 citations 85 held; all
  sixteen corrections to the findings file made correctly. PV2: would approve with eight named changes, three
  of them conditions. PV3: method largely carried; round 1 could not run as drawn.
- **What draft 3 changed.** The model's gate now tests dynamics against the paper's curves. A budget comes
  before every pass line. The rotator and dividers are a round 1 parcel. The cell parcels no longer wait on
  the model. The extraction check was rewritten. Spread-spectrum was restated from two documents. The ring
  carries a design margin. The calibration chip moved to the end of round 2. The gates are written by the lead
  before dispatch.
- **Draft 3**, the same three, a narrow pass on what changed. PV2: approved with five named changes; its three
  conditions met, the third in part. PV1: of its ten top findings nine answered and one partly; nine faults
  named in its list, the first three of them places the lead had altered as a test. PV3: method carried;
  round 1 close but not runnable as written, with eight lines named.
- **What draft 4 changed.** The lines the three reports named. The main ones: the model's gate is run by the
  gate itself on the time-step model; the ring passes on one supply option or more; an extractor whose
  coupling is unchecked may not back a ring claim; the rotator's nonlinearity and update rate are measured;
  the budget gained the bit error ratio, the eye heights and marked assumptions for the rates with no jitter
  figure; P0 was split by what needs the tool image; the ring and the rotator got stand-ins for each other;
  the gates became the lead's files, with a passing stub as well as a failing one; the plate reading is
  sourced to the kit's own files. The whole list, change by change, is the table in PV4's report. *[The lead's note,
  2026-12-10: PV4's report is not in the public repository; the owner keeps it. (Section 12: A10.)]*
- **Draft 4**, one fresh checker (PV4), comparing it with draft 3 change by change. Of 62 changes: 39 made as
  asked, 10 made wrongly, 13 that no report asked for. Three of the ten were places the lead had altered as a
  test, and PV4 found all three. Sixteen findings.
- **What draft 5 changed**, each at PV4's word. The paper's measured jitter tolerance is in the model's gate
  from the start, with two readers named. "Passed" for an extractor has two values, and the file that refuses
  an extractor knows them. Every item of P0 says which part it is in. The field-solver sentence says who read
  what, and where. Two statements that only the lead has read are marked so. This record no longer says "and
  no others".
- **Draft 5**, PV4 again, on its own findings. Of sixteen: nine answered, three partly, three not followed,
  one not answered. It accepted the lead's reasons on two of the three not followed, and on the third for the
  ring only. It named eight lines that must still change. Three of the eight were places the lead had altered
  as a test.
- **What draft 6 changed.** The eight lines PV4 named, and three smaller notes from the same report. Three of
  the eight were the altered places, so five lines changed in the plan itself. The
  passing stub is a hand-made circuit for every cell gate; the ring's may meet a lower stated line. The layout
  parcel measures D13's binding line only if an extractor passes with its coupling checked. The registry in
  P0a lists only the model's parcel. Two marks name their section. The counts of altered lines caught are
  listed below as unchecked. The clocking note's page is given, and the model's gate says what happens if the
  two readings of the paper's figure differ.
- **Draft 6**, one fresh checker (PV5), on that step only. Of PV4's eight lines: seven made correctly, one
  made wrongly. Five lines named. Two of the five were places the lead had altered as a test.
- **What draft 7 changed.** The three that were real, and two smaller notes. The record says what "five lines"
  meant. The mark on the ring's passing stub names its finding. The ring's gate takes its pass line as a
  parameter, so that the stub's lower line and the ring's own line are both stated. The model must pass
  against both readings of the paper's figure. No checker has read these changes; they are listed, word for
  word, in the ledger.
- **Where the lead did not follow a reviewer.** PV2 called the paper's bandwidth figures measured; the paper's
  captions say calculated, and PV2 agreed on its third pass. PV2 asked for the wide-tracking loop to be
  modelled in the first wave; it is deferred (section 6), and PV2 agreed. PV2 questioned the stacked margin of
  D13; on its third pass it found the form right, the figure not conservative, and the schematic line
  probably out of reach, which D12 and D13 now say. PV3 worked the plate capacitance from a 0.96 um gap; the
  lead read 0.54 um, and PV3 confirmed that from the kit's own script. PV4 asked that two statements only the
  lead had read be dropped unless marked (the clocking note's spread figures, and the paper's word
  "measured"); the lead read both again on the documents and kept them, marked as read by the lead alone, and
  PV4 accepted that.
- **What nobody could check.** The standards themselves: PCI Express, SATA, and USB's Table 6-16. The values
  in the paper's measured jitter-tolerance figure. Whether the field solver in the image can be fed from a
  layout on either kit without hand work. The SG13G2 ring's submodule licence. Every line marked "one
  reading", among them the gf180mcu ring's fit. Every line marked as read by the lead alone: the clocking
  note's spread figures, the paper's word "measured", the tool list at the 2026.11 tag. The lead's check of
  the owner's words in section 1 against the transcript. The counts of altered lines caught (sections 8 and
  11), which rest on keys in the ledger that no reviewer saw. The last changes, in draft 7. And one judgement
  with no silicon behind it: that the 1.92 GHz schematic line is probably out of reach with the regulator fed
  from the core. If it is, the ring's gate will have been shown able to pass only at a lower line.
  *[The lead's note, 2026-12-10: of the standards named in this item, USB 3.2 and PCI Express (the Base
  Specification, Revision 6.0) have since been read from copies the owner gave; SATA has not. What has and
  has not been checked against them is in A1, A9 and the end of section 12. (Section 12: A1, A9.)]*
  *[The lead's note, 2026-12-24: the judgement on the 1.92 GHz line from the core has since been tried on
  schematic. Parcel F1's ring, in the tree since the merge told in section 12, reaches 2.104 GHz at the slow corner
  from 0.9 V, and gate F1 passes on it at its row's line on devices split six ways, a pass the owner accepted that
  day, stated loudly. No regulator, layout or silicon stands behind it. (Section 12: A23.)]*

## 12. Amendments after approval

The owner approved this plan on 2026-12-09. The lead wrote this section afterwards. When the repository was
first published this paragraph said that the owner had not read it; that evening he wrote that he had
reviewed section 12. His words are in A13, with the lead's reading of them. A13 itself he has not read, as
he has read nothing this section gained after his message. It says what has
changed since his approval, which decisions are the lead's and his to overrule,
which were made after figures were seen, what is open, and what nobody has checked.

The figures are not this section's. `spec/budget.py` writes `spec/targets.json`, and that file holds every
figure, pass line and limit of the budget, each with the words it rests on (`rests_on` beside each pass line,
and `limits_of_this_budget`). Where this section and that file differ, the file stands and this section is in
error. This section names the file's keys so that a reader can find each one. Its words are a guide to the
file, not a copy of it.

A test, `tests/test_plan_amendments.py`, holds this plan to the file and to the approved text in seven ways, and in no other:
*[The lead's note, 2026-12-10: the test now holds the plan in fourteen ways. The seven listed below are those it
had before the public repository was decided. Checks 8 to 10 were added on 2026-12-10 in the second round of the
amendment on the public repository; checks 11 to 13 with the amendment on its history; check 14, added with
this note, holds the count the newest such note gives to the number of checks the test holds. The list below
stops at seven: the test file's own account at its head describes all fourteen and is the record of what each
holds. (Section 12: A10, A11.)]*
1. wherever the plan has the opening words of the owner's two later answers, his words go on exactly and whole,
   and end where his end: what follows them is a line's end, a closing quotation mark or a closing bracket;
2. every key of `limits_of_this_budget` is named in this section;
3. every pass-line key whose `rests_on` words say it was decided, made or added after something (figures,
   results, a review, a reading or a verifier's check), or call it post-hoc, is named in this section, in a
   sentence or table row that says "after";
4. every pass-line key whose `rests_on` words are not the plan's row's words alone is named in A7;
5. in sections 1 to 11, every "*[", every bracket that opens with "[The lead" (in any case or spacing), and
   every "lead's note" or "lead note" lies within a note of the form used, dated with a real date and ending
   with a pointer of the form "(Section 12: A7.)"; every amendment a pointer names is a heading here, and no
   other amendment number stands in the note. A note in another bracketed form that does none of these is
   not seen;
6. every key this section names in backticks is a key of the file;
7. every line of the approved plan, outside the header's first paragraph, is still in the plan word for word
   once the lead's notes are taken out, held by a hash of each line kept in the test (the approved text itself
   is not copied into the repository). It does not hold the lines' order, or that nothing was added between
   them.

The test holds names, exact quotations and the approved lines. It cannot see whether a sentence here is true,
or whether a figure in this section or in the targets file is right: a figure changed in the file while its
`rests_on` words stay the row's words passes every check. It does not hold the targets file to
`spec/budget.py`: `tests/test_budget.py` does.

No approved sentence has been removed or reworded, except the end of the header's first paragraph, which says
so itself. Check 7 holds that; before it, the writers of the second and third mends checked it by their own
script (no approved line missing), and WL2, WL3, WL4 and WL5 each by their own (WL2-report, line 133;
WL3-report, lines 106 to 112; WL4-report, line 221; WL5-report, line 188). A sentence that an amendment replaces or adds to carries a lead's note that points to the
amendment. So does each approved sentence that the owner's later answers or the later readings bear on, as
far as they have been found: A8 and A9 list them. The verifiers WL2, WL3 and WL4 named such sentences
(WL2-report, lines 32 to 37; WL3-report, lines 55 to 62; WL4-report, lines 61 to 64), and the writers of this
section's second and third mends searched the plan for more. That every one has been found is not shown.

This section was first written on 2026-12-10. A verifier told to refute it (WL2) read it that day on a copy
the lead had altered in places as a test. Its report has eleven numbered findings. The section was mended on
them, and a second verifier (WL3) read the mended section in the same way. Its report has sixteen numbered
findings and a table of the limits it listed for itself. By the lead's record, four of WL3's points came from
places the lead had altered in its copy and are not in this text. The section was mended a second time on
WL3's report, and a third verifier (WL4) read that in the same way. Its report has fourteen numbered findings.
By the lead's record, five of WL4's points came from the lead's alterations and are not in this text. The
section was mended a third time on WL4's report, and a fourth verifier (WL5) read that in the same way. Its
report has ten numbered findings. By the lead's record, five of WL5's points came from the lead's
alterations and are not in this text. The section as it stands is a fourth mend, on WL5's report. No
verifier has read this fourth mend, or the notes it adds or changes in sections 1 to 11.

**What happened after approval.** On 2026-12-10 the owner answered two questions. Both are entered in section
5, each with the lead's question beside it: the first rate ("Try for 5Gb/s, accepting 2.5 if unable") and the
sampler's clock ("Hold to 6 if able, settling with 5 if unable"). The lead's ledger, entry of 10:04:39,
records a measurement by a script over the session's transcript: each of the two answers stands as a whole
message of the user's, word for word as section 5 quotes them. No report shows it; it is the lead's. What
the plan's sentences make of them is in A8; every reading there is the lead's.

He also gave the lead two specifications: USB 3.2 (Revision 1.1) and the PCI Express Base Specification,
Revision 6.0. Who read and checked what in them is at the end of this section. Neither document is in this
repository, and no extract of either. From them the targets file cites figures with their units and where
they stand, a few short quoted labels, and accounts of method in its own words. No other standard has been
read. SATA's and XAUI's figures stand as the findings hold them, each read once.

**A1. PCI Express's transmit-PLL figures.** *Replaces D14's sentences before "Separately".*
The targets file records PCI Express's PLL bandwidth and peaking from the Base Specification, Revision 6.0,
under `pll_bandwidth_mhz_and_peaking_db`: 1.5 to 22 MHz with at most 3 dB of peaking at 2.5 GT/s; 8 to 16 MHz
with 3 dB, or 5 to 16 MHz with 1 dB, at 5.0 GT/s.
- The reader RP gives these figures in its account of Table 8-6, the transmitter's table, from its own
  extraction of those pages. It gives the same figures for the receiver's Table 8-11. (RP-report, lines 46 to
  48, 92 to 102 and 138.)
- The lead read on the project's extract that the rows stand under Table 8-6's heading. That extract's layout
  is scrambled there. (The lead's ledger, entry of 07:54.)
- RP's verifier, VRP, reports checking 62 cells of Table 8-6 at the two rates and finding 61 that agree; the
  one that does not is VTX-AC-CM-PP at 5.0 GT/s (VRP-report, lines 73 and 77). It also reports checking 30
  cells of Table 8-11, all agreeing (VRP-report, line 80). It checks RP's worked example of a
  second-order PLL (VRP-report, line 174).
- So both tables were checked by a second agent. VRP does not name the PLL rows among the cells it checked,
  so what is not shown is only whether those rows were among them.
- The file's entry carries no standing, and holds the figures as "reported, no line yet".
- The same block of the file (`protocol_tx_limits.pcie_other_figures`) holds four more of PCI Express's
  transmit-side figures from Revision 6.0, each "reported, no line yet": the UI tolerance
  (`ui_tolerance_ppm`), held by no gate of this round since the frequency comes from round 2's loop and the
  reference clock; the common-clock reference clock's jitter (`reference_clock_common_clock`), a limit on the
  reference clock and not on a circuit of ours in this round; the lane-to-lane skew
  (`lane_to_lane_skew_max_ns`), since the first version is one lane; and the AC coupling capacitance
  (`ac_coupling_nf`), which the output stage must drive and its gate may report. Of that block only the AC
  common mode (`ac_common_mode_max_mv_pp`) is held as a line (A5): 150 mVpp at 2.5 GT/s and 100 mVpp at
  5.0 GT/s, over 0.03 to 500 MHz with no de-embedding. The 5.0 GT/s figure is VRP's, where RP gave 150: it
  is the one cell of Table 8-6 on which the two readers did not agree (above).

The approved D14 left open whether these figures bind the transmit PLL or describe filters applied to the
reference. On RP's reading the lead takes them to bind the transmit PLL. That is the lead's decision, the
owner's to overrule. It binds nothing in round 1, which holds no PLL; the figures are recorded for round 2.

**A2. What the budget starts from and what it holds the transmitter to.** *Replaces, in section 6's item on
`spec/budget.py`, the sentence that begins "It starts from" and the sentence that begins "It also carries".
The sentence between them, on what the budget divides the figures among, stands.*
It starts from the figures the findings and the specifications hold, each with its standing: USB's receiver
test (2.42 ps of random jitter and 40 ps at 50 MHz, confirmed); PCI Express's stressed eye from Revision 6.0
(Table 8-10): at 2.5 GT/s a width of 0.40 UI that the 100 MHz tone is stated to reach, read as a total at
1e-12 seen against a first-order 1.5 MHz clock recovery (an inference); at 5.0 GT/s 0.32 UI with 3.4 ps of
random jitter, read as a total at 1e-12 with the random jitter inside it (an inference); SATA's 0.37 and 0.52
of a bit and XAUI's 0.35 of a bit (each read once). [F table 2.3, F 2.4; PCI Express Base 6.0, Tables 8-6 and
8-10] The receive side is worked per protocol: a rate's margin is the smallest over the protocols it serves.
The transmit side is held to PCI Express's own limits (Table 8-6), common clock only in the first version:
the transmitter's bounded parts add to 0.110 UI (0.100 for the edge band and the output stage's
data-dependent closure, which the simulated eye is held to, and 0.010 for the stage's jitter that is not
data-dependent); the swing is 0.8 to 1.0 V differential (0.4 to 1.0 V low swing), where the approved sentence
had 0.8 to 1.2 V; the de-emphasis is 3.5 dB within 2.5 to 4.5 dB at both rates and 6 dB within 4.5 to 7.5 dB
at 5.0 GT/s. It also carries the bit error ratio each claim is made at (1e-12 unless stated); USB's eye
heights (180 and 145 mV at 1e-6, confirmed); and, for DisplayPort and 1000BASE-X, where no receiver figure
was read, an assumption marked as one.

*The lead's decisions in A2, each the owner's to overrule:* working the receive side per protocol; common
clock only in the first version (`separate_clock`); the split of 0.110 UI into 0.100 and 0.010; holding the
transmitter's swing and de-emphasis to PCI Express's windows; counting the shift that de-emphasis gives the
crossings as data-dependent jitter, which is an inference from the specification's words
(`de_emphasis_shift`). If that inference is wrong, the targets file says what follows: at 5 Gb/s the
transmitter fails the pulse-width total limit in 8 of its 8 cases, the pulse-width deterministic limit in 7
and the uncorrelated total limit in 4; at 2.5 Gb/s it passes.

*What is open in A2 and is the owner's.* Every receive-side margin for PCI Express rests on an inference
about how the stressed eye's width is to be read (`stressed_eye_2g5`, `stressed_eye_5g`, `width_at_1e12`).
At 2.5 GT/s the text does not state the error ratio, the clock the eye is seen against, or the 33 kHz tone's
amplitude. On the reading taken, 0.0461 UI is left at 5 Gb/s and 0.0615 UI at 2.5 Gb/s. On the two other
readings of the 5.0 GT/s figures that the budget works, the receive side does not close: 0.0563 UI short on
one, 0.1931 UI short on the other. USB at 5 Gb/s leaves 0.3435 UI. No report that recomputed these sums says
which reading is right, and no circuit has been simulated against any of them. This bears on the
owner's answer on the rate. The lead has not taken it as a showing that 5 Gb/s is out of reach.

*Beside that margin, and not in it: a compliant far end's slow jitter (`loop_bandwidth_question`).* The
targets file records this as a question answered that decides nothing (the lead's decision 10 of the budget's
third round, corrected in its fourth). At 5 Gb/s the specification counts a far end's jitter through a clock
recovery whose corner is 5.0 MHz (`spec_corner_mhz`); our receiver's loop, taken as first order at about
2.0 MHz (`our_loop_mhz`; the lead's word, and the receive budget states no bandwidth), leaves more of a slow
tone than the specification counts. A tone well below both corners can reach our receiver up to 2.5 times as
large as the limits count it (`largest_ratio`). A far end whose whole deterministic allowance is a 2 MHz tone
reaches us at 0.2856 UI (`tone_at_2_mhz_reaches_us_ui`), and the bound tends to 0.375 UI as the tone's
frequency falls (`tone_bound_as_f_falls_ui`). Not known, as the file's entry says: the far end's jitter spectrum, so no figure in UI of what a
real far end sends; our loop's order and real bandwidth; and the transmitter PLL's and the reference clock's
share in it. The receiver's own test applies a 33 kHz tone and random jitter whose band may start anywhere
from 1.5 to 10 MHz (Table 8-10 note 6, as the file has it), so its stimulus need not probe 2 to 5 MHz.
None of this is in the 0.0461 UI left at 5 Gb/s. At 2.5 Gb/s the corner is 1.5 MHz, below our loop's, and
nothing is uncounted (`largest_ratio` 1.0). The file's figures are by rate under `by_rate`.

*Thin places the file states.* At 5 Gb/s PCI Express's pulse-width total check (`pulse_width_total_max_ps`)
is met with 0.0024 UI of room (`room_ui`). USB's informative deterministic smallest pulse (0.96 UI) is missed: the clock's
edge band alone, at its allotted worst case, leaves 0.930 UI, 0.030 UI short, and nothing is bound to it
(`missed_on_the_allotments_worst_case`). The file sets every bounded part of our transmitter against USB's
informative figures at the pad (`usb_against_ours`), and two are missed in each of its three ways of counting:
USB's smallest pulse in total (`min_pulse_total_ui`, 0.9 UI) against ours of 0.8724 with the de-emphasis
shift left out (`shift_left_out`), 0.8453 with it counted (`shift_counted`) and 0.8417 with it counted at
4.0 dB (`shift_counted_at_4_0_db`); and the deterministic smallest pulse (`min_pulse_deterministic_ui`,
0.96 UI) against ours of 0.89, 0.8629 and 0.8593 in the same three ways. These figures are informative:
nothing is held to them, and no line fails on them. USB's 2.42 ps of random jitter was stated at an error ratio of
1e-10 and is applied here at 1e-12 (`usb_rx_random_jitter_ps_rms`).

**A3. The ring's jitter between neighbouring edges.** *Adds one line to the pass text of F1's row.*
The RMS random jitter between neighbouring edges is within the targets file's line: 0.569 ps at 5 Gb/s
(`ring_adjacent_edge_random_ps_rms_line`; the figures beside it are in `ring_adjacent_edge_report`). The line
is what PCI Express's pulse-width total limit at 5.0 GT/s leaves the ring with the clock's edge band fully
used and the output stage's part at its allotment; the allotment is the lead's. The line itself is the lead's
decision 4 of the budget's third round, made after the owner's copies of the two specifications were read and
checked and after the verifier VSB checked the budget's second round, and was moved to F1 with its measurement
stated by the lead's decision B4 of the fourth round, made after VSB3 checked the third round and RP2, VRP2 and
VRP2b read the stressed eye; each is the owner's to overrule (the `rests_on` words of
`ring_adjacent_edge_random_ps_rms_line`; `ring_adjacent_edge_report` is the third round's decision 4 alone).
The line leans on the inference that the de-emphasis's shift is data-dependent, and its `rests_on` words say so. The ring's line
and the output stage's line come out of the same limit, so they trade against each other: with 0.5 ps
between neighbouring edges, which is assumed and which nobody has measured (`adjacent_edge_unmeasured`), the
limit leaves the stage 0.0124 UI at 5 Gb/s; at the ring's line of 0.569 ps it leaves the stage its allotment
of 0.010 UI and no more; at 0.853 ps it leaves nothing; at 1 ps the stage's line would be negative (-0.0052
UI; `tx_stage_uncorrelated_sensitivity_ui_pp`). The band and the number of cycles it is measured over (10 kHz
to 2.5 GHz and at least 1e5 cycles in the targets file) are assumed, the lead's (`ring_measurement`). Gate F1's
README (its check 8) argues against both and proposes another, which the targets file has not taken: for edges
one bit apart and a phase spectrum falling as 1/f^2, the band's upper edge leaves out about 12 percent of the
rms; the lower edge and the count do nothing for white noise, the count setting only the uncertainty; its
proposal is the band "edge to edge, sources white to at least 20 GHz" and a count set by the uncertainty
wanted. *Open:* D15 says the open simulators cannot yet give a loop's jitter directly, and F1's row reports the
ring's phase noise as experimental. The gate's first draft held no jitter check: its writer lists jitter among
what it did not check (GF1-report, line 90). Its revision of 2026-12-10 added a check 8 that injects noise
sources into a transient, and lists what that cannot see (GF1's ledger, lines 457 and 465 to 476). Gate F1 as
it stands in the tree holds this line as a pass line by that check, judged by the lead's ruling of 2026-12-10
that its README gives: a pass only when the upper bound of the measured rms is at or under half the line, a
failure when its lower bound is above twice it, and between, not decided, which is a failure. Its README lists
what the measurement cannot see, the ring's own noise while it switches and flicker noise among them.

**A4. The sampler under PCI Express's common-mode tone.** *Adds one condition to the pass text of F2's row.*
The sampler meets its lines (the smallest input, the resolve time, the offset and the metastability line)
with PCI Express's common-mode tone on its inputs: 150 mVpp at 120 MHz, at the stressed eye's differential
height (175 mVpp at 2.5 Gb/s, 100 mVpp at 5), with the tone's phase against the sampling clock swept or argued
worst (`common_mode_tone_line`). [PCI Express Base 6.0, Table 8-10] Holding the sampler to it is the lead's
decision. The tone is defined at the receiver's pins; how much of it reaches the sampler from there is not
modelled (`common_mode_at_pins`). The receive sums count the tone only through the sampler's lines, and
nothing of it is in the sums (`common_mode_in_sums`).

**A5. The output stage.** *Replaces the pass text of F3's row. The row's control stands.*
At the slow corner, at 2.5 and 5 Gb/s and de-emphasis of 3.5 and 6 dB: the simulated eye width meets the
targets file's line (1 UI less the pad's loss less 0.100), with the clock errors at their worst, each of the
four phases and each of the four clocks' duty at either end of its range (256 combinations, 128 with one
phase as the reference, or a subset as below); the stage's jitter that is not data-dependent is within
0.010 UI, measured as each supply tone's displacement against a clean run at eight or more phases of the
tone, no mean taken out, plus 2Q times its own noise from 10 kHz to 20 GHz or from transient noise over at
least 1e4 crossings with its band stated; eye height meets the targets file (481.2 mV at 3.5 dB, 360.9 mV at
6 dB); the full swing lies in PCI Express's 0.8 to 1.0 V; the de-emphasis ratio lies in its window (2.5 to
4.5 dB for the 3.5 dB level at both rates, 4.5 to 7.5 dB for the 6 dB level at 5 Gb/s); the AC common mode is
at most 150 mVpp at 2.5 Gb/s and 100 mVpp at 5. A run that applies no tone, fewer than eight phases or no
noise does not pass. A subset of the clock-error combinations may be applied only if the gate shows from its
circuit that it holds the worst case for every one of the four bit slots; the gate prints the combinations it
applied and where the showing is, and a subset with no such showing does not pass. Reported: the idle common
mode, and return loss, for which no figure was read (`return_loss`). The 6 dB cases at 2.5 Gb/s are simulated
for the eye, as the approved row has them; they are not PCI Express cases.

*Where A5 differs from the words the budget's writer proposed.* Those words listed the swing and the AC
common mode as reported and left the de-emphasis window out. The targets file holds the swing's window, the
de-emphasis windows and the AC common mode's maximum among the output stage's lines, by the lead's decisions
5, 6 and 7 of the budget's third round, and A5 follows the file. The output stage's gate had a first draft,
committed and run by its first writer (its report: GF3's ledger, lines 195 to 209); those lines give its
commit, its runs and its open question, and do not say which of these lines it held. In its revision of
2026-12-10 its writer recorded the swing, the de-emphasis and the AC common mode as lines in the rewritten gate
(GF3's ledger, lines 227 and 230 to 233). Gate F3 as it stands in the tree holds each of them as a line at
every case it judges, but for the de-emphasis at 6 dB and 2.5 Gb/s, which has no window and is reported
(`cells/txstage/gate/README.md`, "The lines, and where each lives").

*What the swing and the edge band rest on that A5 does not show.* The full swing is measured into the
compliance test load, which the text does not define; the specification gives other swing figures in other
places, for what may be other quantities, and the file lists them and does not choose between them
(`swing_note`). The clock's duty range is 0.020 UI peak to peak (0.010 either way); gate F3 applies it, each of
its four clocks' high time at either end of it, and no other gate applies a duty range (`edge_band_note`).

*The lead's decisions in A5, each the owner's to overrule:* the supply tones (2 percent of the supply peak to
peak at 1, 10 and 100 MHz and at half the bit rate, with no supply network modelled; assumed); the way the
jitter that is not data-dependent is measured; that a gate may apply a subset of the clock-error
combinations on its own showing. No line of the budget judges that showing: a verifier of the gate must
(`subset_showing`).

*What A5's measurement cannot show* (`supply_tone_stimulus`, `clock_path_supply`, `combinations_physical`,
`edge_band_conservative`). Eight phases can miss a peak that falls between them, and so under-read a single
tone's peak-to-peak displacement by up to 7.6 percent (1 - cos(pi/8)). Nothing between the listed
frequencies is tried. How long "after settling" is has no figure. Turning noise into timing by the slowest
slew takes the edge as a straight line there. The tone is on the stage's supply with ideal clock edges, so
supply noise that reaches the stage through the clock path feeding it is not tried. Whether the four phase
spacings' summing to one period makes some of the 256 combinations impossible is not worked out; the count is
an upper bound on what a gate applies. The clock's edge band is counted wholly as not data-dependent, which
is conservative; the part of it that is not static has no figure of its own.

**A6. Lines of gate D that its row does not give.** *Adds to the pass text of D's row.*
The aligner locks to a comma within 4 words (`comma_lock_words`), and the pattern checker synchronises
within 8 words (`prbs_sync_words`). The plan gives no figure for either. Both are the lead's decision on the
gate writer's proposal, the owner's to overrule. The targets file also holds a longest run of 5
(`max_run_length`) and a largest running sum of 3 (`max_running_sum`), which the row does not name: gate D
computes both from the published table (its check T9) and holds the table and the parcel's line to them. The
file's 268 code words (256 data and 12 control) and 2 disparities are the row's own. The verifier WL3
recomputed the 268 rows, the run of 5 and the sum of 3 from the published table (WL3-report, line 219).

Since the gate's seventh round (2026-12-10) gate D also holds a line that neither the row nor the targets file
gives; it is the gate's own, its check L3. Every simulation the gate makes on the parcel's source it makes
again, with the same vectors, on the netlist Yosys 0.71 writes for the same modules, and the two must print
the same lines with no unknown value in either. Two limits come with it, both the lead's decisions of
2026-12-10 on the gate writer's measurements, the owner's to overrule (`rtl/gate/authority.json`, under
gate_choices: time_limits_s and l3_not_run_at_n1). A simulation that does not finish in 900 s fails, so a correct
design whose netlist simulates too slowly fails; the gate's writer measured 47 s for the passing stub's
longest netlist simulation. And where the gate's rule N1 refuses the sources, their netlists are not
simulated: L3's line is then marked not run, and a line not run gives no pass. L3 does not show that another
synthesis tool's netlist would agree with Yosys's, nor timing. This is the gate writer's final report (GD7-final-report).
A verifier (WD7, 2026-12-10) has since read L3 and measured that simulation at 55 to 59 s on three runs, on a
machine loaded at 11 to 12.5 on its 12 processors: about 15 times room under the limit, where the gate's
authority file states 19 times from the writer's 47 s. It found as well that L3 sees a difference between
source and netlist only where the difference changes a printed line: a checker with an unsized literal of 32
bits, which Icarus and Yosys read differently and the gate's rule 10 lets through, passed the whole gate
with a netlist that is not its source (WD7-report, findings 1 to 3). An eighth round of the gate is to refuse
such literals; no verifier has read that round yet.

**A7. Pass lines of the targets file that do not rest on the approved row alone.** *Adds to the rows of M, A,
X, D, F1, F2 and F3, and names F4's allotments.* Each line below is listed by its key under `pass_lines`. Its reason stands in the
file, in that key's `rests_on` words; the words here only say what kind of line it is, whose it is, and
whether the file says it was decided after figures were seen or after a reading or a verifier's check. Every
decision here is the lead's, the owner's to overrule. The file labels some of the lead's decisions of the
budget's fourth round with a letter and a number (its "decision A5", "decision B4"); where a row below gives
such a label it is the file's, not an amendment of this section. Keys not listed here have the plan's row's words, and nothing more, as their whole `rests_on`
words.

| Gate | Keys | What they are, and whose |
|---|---|---|
| M | `integral_path_saturates_ppm` | Computed from the paper's Table II. |
| M | `control_step_per_word` | The row's, with the file's word that the limit is computed. |
| M | `integral_path_within_percent`, `ramp_error_within_percent` | The lead's tolerances: the row gives the checks and no number. |
| M | `steady_error_within_percent` | The lead's tolerance, its check added after P0a's review. |
| M | `tracking_error_ui_peak`, `loop_dither_ui_pp` | Allotments, the lead's; nothing measured behind them. |
| A | `chain_within_percent` | The lead's assumption: the room between two honest decks of the same chain in the same simulator, set before any parcel's figure was seen. |
| A | `spice_against_by_kit` | The lead's decision, made after the cause of SG13G2's chain reading over its Liberty figure was shown: that kit's SPICE is held to its Liberty table at the table's grid points, not on its chain. The comparison was chosen after results were seen (post-hoc); the line it is held to is the plan's. Its grid-point check counted 19 of 24 entries (GA6-report, line 16). What that leaves out: the plan's 15 now bounds a quantity whose own spread gate A's verifier puts at about 5, not the chain's 15 to 17 (WA6-report, line 133); and at the slow corner exactly the least number of entries is counted, so one more entry out of reach there fails that corner (GA6-report, line 42). Since the gate's seventh round (2026-12-10): the targets file gives that spread as -3.2 to +4.8 percent, the gate writer's figures; five values that decide the grid-point part (the least number of entries counted, which is 4; the tuning tolerance; the self-check's margin; the rounds; the sweep) are the gate's own, in `tools/profile/gate/authority.json`, covered by the gate's hash and not by the pass-line hash; and on sky130A, where the chain is still the check, the gate now reports each arc apart: in the gate's kept passing run the rising stage reads +13.9, +0.6 and -3.6 percent against its Liberty figure at the slow, typical and fast corners and the falling stage -7.1, -20.4 and -27.9, while the chain's line holds only the two together, so that line cannot see what trades rise against fall. These are the gate writer's final report and kept run (GA7-final-report, sections 3 to 5); no verifier has read the seventh round yet. |
| A | `spice_report_only` | The lead's decision, made after gate A's figures were seen (post-hoc): gf180mcuD's SPICE chain is reported with no line. The file says that, by the plan, a kit whose SPICE check does not pass for a reason the lead cannot name is not yet shown to be described well enough to choose from, and that this holds for gf180mcuD. That bears on O2's choice of kit and on "What round 1 answers". The file cited the plan's section 9 for that rule until 2026-12-10; the rule is in section 6, and the file now says section 6. |
| X | `wire_against_by_kit` | A departure from the row's (c), the lead's decision, made after gate X's figures were seen (post-hoc): on SG13G2 the minimum-width wire is held to the gate's field solve and not to the technology LEF, whose figure is reported beside it with no line. |
| X | `doubled_ratio_within_percent` | The row's control ("doubled") with a factor drawn for each kind of capacitance figure in each run (five kinds; 2.25 to 6.00, any two in a ratio of at least 5/4) in place of 2, and for the side structure a second copy with the sideoverlap kind at 1: the lead's decisions after the verifiers WX, WX2 and WX3, with the range and the ratio the gate's writer's, kept after the wrong flows' margins were computed over the draws (GX6-final-report, "Departures the lead took"). The plate is no longer held to miss (a) on the copy: that check could not fail and was taken out. What the words themselves say is not held: wires moved by the perimeter kind's factor alone meet the wire lines, and the two copies' ratio rests on seven probed seeds. No verifier has read the gate's sixth round. |
| X | `wire_against`, `sg13g2_metal2_over_metal1_af_um2` | The row's: the first for a kit not named in `wire_against_by_kit`; the second's figure computed by the lead from the kit's stack and checked once ([C 16]). |
| X | `coupling_within_percent`, `wire_within_percent` | Assumed by the lead on the gate's proposal, where the row gives no number. |
| X | `field_solve_selfcheck_within_percent`, `field_solve_settled_within_percent` | The gate's own checks on its field solve. |
| D | `comma_lock_words`, `prbs_sync_words`, `max_run_length`, `max_running_sum` | See A6. |
| D | `codes` | The row's own figure: 256 data and 12 control code words. |
| F1 | `phase_spacing_turn_pp`, `phase_spacing_ps_pp_at_ghz` | Allotments, the lead's: the phase-spacing line, three sigma under mismatch, as a share of a period and in picoseconds. |
| F1 | `schematic_line_ghz`, `reported_lines_ghz` | Computed from one chip's ratio of silicon to simulation, read once (D13). The second is reported, with no pass. |
| F1 | `ring_adjacent_edge_random_ps_rms_line`, `ring_adjacent_edge_report` | The line and its report are the lead's decision 4 of the budget's third round, made after the specifications were read and checked and after the verifier VSB checked the second round; the line was moved to F1 by the file's decision B4 of the fourth round, made after VSB3 checked the third. See A3. |
| F2 | `smallest_input_mv_pp` | An allotment, and a contract between the link model and the sampler: the lead's decision 6 of 2026-12-10, made after the study's (BQ) figures and its verifier's (VBQ) were seen (post-hoc). |
| F2 | `metastability_final_input_max_mv` | The row's regeneration time constant held as a largest final input, computed with an allotted noise scale (`sampler_input_noise_mv_rms_max`, set large on purpose; the link model owes a bound on it): the lead's decision 7 of 2026-12-10, made after the study's (BQ) figures and its verifier's (VBQ) were seen (post-hoc). |
| F2 | `metastability_error_ratio` | An allotment, the lead's: a tenth of the bit error ratio. The edge sampler has no metastability line. |
| F2 | `offset_three_sigma_inside_mv` | One design's trim range, confirmed; that three sigma must lie inside it is the lead's reading. |
| F2 | `common_mode_tone_line` | A line by the file's decision A5 of the budget's fourth round, made after VSB3 checked the third round and RP2, VRP2 and VRP2b read the stressed eye. See A4. |
| F2 | `resolve_within_ps` | The row's: half a lane clock period at 1.5 GHz. |
| F3 | `capacitance_pf`, `pad_loss_and_band_by_case` | Both ends of the pad's capacitance range carry a line, worked per case: the lead's decision 1 of 2026-12-10, made after the study's (BQ) figures and its verifier's (VBQ) were seen (post-hoc). |
| F3 | `edge_band_ui_pp`, `applied_phase_spacing_ui_pp`, `applied_duty_cycle_ui_pp` | One edge band for every edge that bounds a bit, the rate's own phase spacing, and the duty read as a range: the lead's decision 2 of 2026-12-10, made after the study's (BQ) figures and its verifier's (VBQ) were seen (post-hoc). |
| F3 | `swing_full_mv_pp`, `swing_low_mv_pp`, `deemphasis_window_db`, `ac_common_mode_max_mv_pp` | Read from Revision 6.0's Table 8-6; held as lines by the lead's decisions 5, 6 and 7 of the budget's third round, made after the specifications were read and checked and after VSB checked the second round (A5). |
| F3 | `swing_min_v_reported_against`, `eye_height_min_mv` | The swing reported against PCI Express's table; the height line is the smallest full swing, de-emphasised, times an allotted share. |
| F3 | `tx_bounded_ui_pp`, `tx_stage_data_dependent_ui_pp`, `eye_width_min_ui_simulated`, `clock_error_combinations` | The plan's 0.100 as an allotment, and the simulated eye-width line with the clock errors at their worst: the lead's decisions of the budget's third, fourth and fifth rounds, each made after the verifier's check of the round before (A5). |
| F3 | `tx_stage_uncorrelated_ui_pp_allotted`, `tx_stage_uncorrelated_ui_pp_line`, `tx_stage_uncorrelated_binds`, `tx_stage_uncorrelated_leaves_ui` | The stage's jitter that is not data-dependent: the allotment, the line the limits leave, and which limit sets it: the lead's decisions of the third to fifth rounds, each made after the verifier's check of the round before (A2, A5). |
| F3 | `transmit_clock_random_ps_rms_at_5g`, `tx_adjacent_edge_random_ps_rms` | An allotment, and an assumed figure (0.5 ps) that F1 is to measure (A3). |
| F3 | `band_static_part_report`, `eye_with_shift_counted_head`, `eye_with_shift_counted_report`, `pulse_width_reading_2g5_report`, `tx_stage_uncorrelated_sensitivity_ui_pp` | Reports with no line, the lead's decisions of the third and fourth rounds, each made after the verifier's check of the round before (A2, A3). |
| F4 | `phase_spacing_ui_pp_at_each_divider`, `phase_spacing_ps_pp_at_fastest_rate`, `nonlinearity_turn_pp` | Allotments, the lead's, for the row's "inside the budget". Nothing of F4 departs from its row. |
| F4 | `band_ghz`, `dividers`, `rotator_bits` | The row's and D6. |

**A8. The owner's later answers and the sentences they bear on.** *Adds nothing to a row.* The owner's two
answers of 2026-12-10 stand whole in section 5, under O2, with the lead's question and the lead's reading of
each. Every statement of what they mean, here and in the notes, is the lead's reading and not his words. The
approved sentences they bear on, each of which carries a lead's note: section 1's reading of the first
silicon's rate; D6's "committed rate"; D7's *Wrong if*, which ends "the first rate changes"; D12's case in
which the first chip is a 2.5 Gb/s chip; D15's *Wrong if* for D12, the ring missing D13's line for 1.25 GHz;
O2's heading, whose kit half is open; O2's recommendation on the rate; F2's row, which holds the sampler at the lane clock of 1.5 GHz; the second
question of "What round 1 answers"; and section 7's "It ends with O2 decided". The half of O2 about the first
kit was not asked and is open.

**A9. Sentences the later readings bear on that no amendment replaces.** *Adds nothing to a row.* Each of
these carries a lead's note. What the reports show is stated; nothing here settles what they leave open.
- *The spread-spectrum figures of section 2, item 8, and D7, D10, D15's* Wrong if *for D8 and D9, O5 and
  the first question of "What round 1 answers", which rest on them.* The USB 3.2
  specification (Revision 1.1) was read by RU and checked by VRU. RU gives the spread's depth and rate under
  its Table 6-17, the slope under its Table 6-18, and calls Table 6-16 an informative jitter budget
  (RU-report, lines 17, 146 and 179 to 194). VRU checked the cells of those tables (VRU-report, lines 73 to 75
  and 129 to 133). Neither report compares the specification with the compliance log. The targets file's
  `spread` block rests on the log alone, and its `standing_note` still calls the log second-hand to a
  specification nobody has read. So D10's test, whether the specification differs from the log, has not been
  made, and O5's "would settle D10" has not been acted on. That comparison is owed. RU also reports an
  engineering change that gives a slope limit to the generation it read (RU-report, line 323); nobody has set
  that beside section 2's sentence that the log does not say whether the slope limit holds at 5 Gb/s.
- *PCI Express's spread figures in section 2, item 8*, taken from a Texas Instruments note, and D10's
  bullet on separate references, whose figures VRP gives from Revision 6.0 as SRNS at 600 ppm and SRIS at
  5600 ppm (VRP-report, line 168); no report sets them beside D10's. The Base
  Specification's reference clock and its spread were read by RP and checked by VRP (RP-report, line 51;
  VRP-report, lines 161 to 169). No report compares them with the note's figures.
- *D2's signal-detect windows.* PCI Express's idle-detect window was read in Revision 6.0 (RP-report, line
  58). No report sets it beside D2's windows.
- *D11's 3.0 ps.* The targets file has it from publishers' copies of the PCI Express Base 2.x tables (research
  RT, checked by VRT; RT-report, line 64; VRT-report, line 91), and FINDINGS 2.4 had it once. The file gives
  it standing "confirmed" and keeps it as history only: Revision 6.0's table has no such row at 5.0 GT/s, and
  it is not checked and not used.
- *Section 6's item on `spec/budget.py`*, where the budget holds the spread stimulus, and M's row, which
  drives the loop with it: it is the log's, as above.
- *Section 11's "What nobody could check"*: the standards named there.

**A10. A public repository, the licence, and what of `research/` is public.** *Adds nothing to a row. Answers
O1; corrects O3's sentence on `research/`; bears on section 10's items 1 and 5 and on the sentences that send a
reader to the reviewers' or the surveyors' reports.* This amendment was written on 2026-12-10 by a writer (PP1)
to the lead's brief, and no verifier has read it.

*The owner's words.* On 2026-12-10 the owner wrote three messages on making the repository public. Each is
quoted whole, as he wrote it. The questions are the lead's, in the lead's words; each message is recorded in the
lead's ledger, at the entry named. That the words below are his messages word for word rests on the lead's brief
to this amendment's writer; nobody has compared them with the session's transcript by a script, and no verifier
has.

The first, on a public repository and on this repository's README (the lead's ledger, entry of 12:44:41). The
lead's brief to this amendment's writer names no question of the lead's that it answered:

> *Go ahead and make a public github remote to push to as well once you reach a decent point for it. The Readme may need updating for it as well with whats been done so far

The second (the lead's ledger, entry of 12:54:42), in answer to the lead's three questions: may the commits go
out with the name and mail address they carry; what of `research/`; which licence. His message is three lines;
the empty quotation lines between them are the lead's, so that each shows as a line:

> Address public is fine
>
> Keep the research folder out of the repo except for needed or safe items
>
> CERN-OHL-W-2.0, if needed multiple licenses can be utilized (incase the code would be better under another license)

The third (the lead's ledger, entry of 13:24:46), in answer to the lead's two questions: should the owner's
tools' and machine's names and the times of his messages be scrubbed from the public copy, "scrub them, or leave
as is"; and what name the copyright notice carries:

> Leave as is, Logan W. for the name

*The lead's decisions on them, each the lead's and the owner's to overrule.*
- The public copy keeps what the third message's first question named: this plan quoting his messages whole,
  the names of his tools and method repositories, the build machine's name, and run times. None of it is
  scrubbed.
- The copyright notice reads "Copyright Logan W. 2026."
- The licence is the CERN-OHL-W v2 for all of the project's own files: "v2", not "v2 or later", since his words
  name 2.0. He allowed more than one licence where the code would be better under another, and named none;
  none other is used.
- One notice for the tree, not a header in every file: CERN's guide to the licence says the notice is to be
  included "for instance as a header", and a header in each file would change every gate's hash. The notice
  covers every file of the tree except the material of others it lists. *[The lead's note, 2026-12-12: since A15
  the files under `ledger/` are under the MIT License and not under the CERN-OHL-W v2, and the notice excepts
  them too. (Section 12: A15.)]*
- `research/` in the public tree holds three files: `research/FINDINGS.md`, `research/plan_numbers.py` and
  `research/plan_numbers.txt`, the three that the code and this plan need. That two reviewers read them is the
  lead's word; no report of theirs is in this repository. The other files of `research/` (the surveyors' and
  verifiers' reports in `research/survey-1/` and `research/survey-2/`, and the reviewers' reports in
  `research/plan-review/`) are not in the public tree; the owner keeps them.
- The public repository starts from one commit that holds the tree, made by the lead. *[The lead's note,
  2026-12-10: withdrawn; the owner has since said that the history is kept, rewritten where a commit holds what
  stays out, and the public repository carries the main branch's history commit for commit. (Section 12:
  A11.)]* The source location is
  https://github.com/loganw234/OpenPHY; the lead creates that repository, and if its name must change the lead
  changes the notice.

*Where the licence stands in the tree.* The licence's text, byte for byte as CERN publishes it, is the file
LICENSE at the top of the tree (14540 bytes, SHA-256
9682f98d4fe43f33e618a14da9b324f7b4c170fdc811ea261041898e4e0744ce). CERN's guide to it is
`docs/licence/cern_ohl_w_v2_howto.pdf` (73577 bytes, SHA-256
d4bb9f31df7c0033597dbc76ebd2df8f9d440d3f2982870792b18233eb71d993), the notice is
`docs/licence/NOTICE`, and the record of changes the guide asks for is `docs/licence/CHANGES.txt`. The notice
and the record stand under `docs/licence/` and not at the top because the one command owns a file at the top of
the tree only if it is one of the files it names itself, and changing that list is a change to `gates/run`.
So that the notice is also at the top, the lead added to the README's section "Licence" on 2026-12-10, after
the writer had reported, the notice's copyright line, its two paragraphs of licence and disclaimer, and its
source location, each word for word; the last paragraph of the notice's part 2 (where the licence's text, the
guide and the record of changes are) is in that section in other words. That addition is the lead's.

*O1 (section 5).* Answered on 2026-12-10, by the third line of the owner's second message above. O1's
recommendation that a qualified person read the licences before anything is public is the lead's; no such
reading is recorded in this plan or in this tree. Section 10's item 5, a licence file when one is chosen: the
file is LICENSE. Section 10's item 1 asked whether the repository is private; the owner's first message above
asks for a public one "once you reach a decent point for it", and that the tree is at such a point is the lead's
judgement.

*O3 (section 5), corrected.* O3 says that `research/` "should stay out of anything public until reviewed". What
followed: the owner's answer above (the second line of his second message), and the lead's decision to keep the
three files named above and no other. Of those three, `research/FINDINGS.md` holds PIPE's figures in its items 7
to 10 and its licence line's words in item 11, and no table taken from PIPE: this amendment's writer read every
table of that file for it. Item 11 says that tables from PIPE are in the surveyors' reports; those reports are
among the files the owner keeps.

*Sentences that send a reader to a report.* The sentences of this plan that send a reader to
`research/plan-review/` or to a surveyor's or verifier's report (the header's line on where the reviewers'
reports are, the marks [S n], [T n], [V n] and [R], and section 11's pointer to PV4's report) now send the reader
to files the owner keeps; each such sentence carries a lead's note that says so, and the citations by name stay,
since they are true. The reports that this section names (for example the WL2-report and the RP-report) and the
lead's ledger are not in this repository either.

**A11. The public repository's history.** *Adds nothing to a row. Withdraws A10's decision that the public
repository starts from one commit; the rest of A10 stands.* This amendment was written on 2026-12-10 by a writer
(PP3) to the lead's brief, and no verifier has read it.

*The owner's words.* On 2026-12-10 the owner wrote two messages on the public repository's history. Each is
quoted whole, as he wrote it, and each is recorded in the lead's ledger at the entry named. That the words below
are his messages word for word rests on the lead's brief to this amendment's writer; nobody has compared them
with the session's transcript by a script, and no verifier has.

The first (the lead's ledger, entry of 18:29:40). It followed a status report of the lead's whose last step
named main moving, then "the cleaned single commit and the push"; the lead had asked no question:

> We can keep the full commit history instead of a single cleaned commit, if thats what you meant by that

The second (the lead's ledger, entry of 18:31:47), in answer to the lead's question, in the lead's words:
"Which do you want: the history rewritten to leave those out, the history as is, or the one commit?" "Those"
were what the lead had just listed: the files under `research/` that the public tree leaves out, paths into
the owner's user folder, and his computer's name.

> Rewrite sensitive areas if needed, keep history

*The lead's decisions on them, each the lead's and the owner's to overrule.*
- The public repository carries the main branch's history, commit for commit, with each commit's author,
  dates and message. A10's sentence that it starts from one commit is withdrawn; a lead's note there says so.
- A commit is rewritten only where it holds what stays out. What stays out of every commit: the files under
  `research/` other than `research/FINDINGS.md`, `research/plan_numbers.py` and `research/plan_numbers.txt`;
  the name of the owner's computer, replaced by "<machine>"; paths into his user folder, replaced by "<home>".
  Files fetched from others (under `third_party/`) are left byte for byte as fetched.
- Every commit's hash differs from the one it had in the private history. Each rewritten commit's message ends
  with a line "Original-commit: <the 40 hexadecimal digits it had>", so a hash this plan, the README or a
  commit message cites is found with "git log --grep=<hash>".
- The rewrite is made by a tool and checked by a second tool that shares no code with it; both, and the rules
  they read, are kept by the lead outside this repository for now and go past a verifier before they are used.
  Whether they join the repository is not decided.
- What is sensitive, the owner's second message leaves to the lead ("if needed"). The lead counts as such the
  owner's own computer's name and the paths into his user folder, and nothing that A10 said is kept: the names
  of his tools and method repositories, the build machine's name and run times stay, as A10 says, and nothing
  of A10's first decision is withdrawn. The build machine is the machine the runs are made on, which this plan
  and the gates' files name (aibox). The owner's own computer is another machine, a Windows computer; its name
  is in this repository's history only where the output of a run made on it was kept (four old test fixtures).
- The rest of A10 stands: the main branch only; the licence, the notice, the three files of `research/`; the
  source location.

*What this amendment does not show.* No rewritten history exists in this tree, and nothing in it checks one: that
every commit leaves out what the decisions above name, that each rewritten commit carries its
"Original-commit:" line, and that a commit of the rewritten history passes its own tests are not shown here,
and the tools that would show them are not in this repository. A search of this tree (every file outside
`third_party/`, read by a script as bytes, on 2026-12-10) found no other sentence of this plan that says the
public repository has one commit or a squashed or cleaned history, and no commit hash cited in this plan or the
README. Which machine's name stays and which is taken out is the lead's decision above on what is sensitive: the
build machine's name stays, as A10's first decision says, and the owner's own computer's name is taken out. The
test of this section holds the two messages above as it holds A10's three (its checks 11
and 12) and holds the lead's note at A10's sentence (its check 13); it holds nothing else of this amendment.

**A12. Verifier rounds that devolve.** *Adds nothing to a row. Adds to section 8's item on verifiers.* This
amendment was written on 2026-12-11 by the lead, and no verifier had read it when it was written.

*The owner's words.* On 2026-12-11 the owner wrote one message on verifier rounds. It is quoted whole, as he
wrote it, and it is recorded in the lead's ledger at the entry of 07:33:32. It followed the lead's messages on
gate A's twelfth round, gate X's tenth and the simulator's start-up file:

> *If verifier rounds begin devolving into semantics or niche edge cases it's acceptable to give them a pass

*The lead's reading of it, the lead's and the owner's to overrule.* Verifiers go on as before: told to refute,
measured by planted errors, their briefs unchanged. What changes is what the lead does with a verifier's
findings. Each finding is put, in the ledger, into one of two groups.
- It holds (another round before the seam or the push) if it is: a wrong verdict or a false pass on an input
  an honest parcel or an ordinary mistake produces; a regression, a crash or a hang on an ordinary path; a
  sentence untrue about what is checked on an ordinary path; or, for the tools that publish the private
  history, anything that would let private data out, or let a bundle be pushed that is not the one checked, in
  a form today's history or a likely one holds.
- It is passed over (logged as a follow-up for a later round that does not hold the seam) if it is: a new way
  for a process written to attack a gate to get round a watch its README already calls a tripwire; an input no
  honest tool makes (a pipe or a link put in the gate's way, a signal sent to the gate, an odd shell spelling,
  a truth value where a number belongs); wording, line numbers and counts in a report; a missing test case or
  an uncaught break for a rule the code holds; a stated limit that could be stated more exactly.
- Each pass given under the owner's word is said so in the ledger and to the owner, with what was passed over.
- What stays as it was: the planted-error measure of every verifier; the deciding run of the whole seam with
  its controls; no unverified branch pushed; and the strict line on private data for the history tools, since
  a push cannot be taken back.
- What the same entry applied from then on, which is also the lead's: each verification then pending is the
  last for its work unless it brings a finding of the first group, so a mend made after a last verification
  is read by a verifier only in a later round, not before the seam or the push. The entry also has every
  verifier's start message from then on ask for its findings in two groups, both in full, a finding the
  verifier cannot place going in the first; it calls that a matter of the report's form and no leave to look
  less. The lead did not hold to that for every later verifier: the brief of this tree's own verifier asked
  for its findings by an order of harm instead. The entry's other rulings of that hour (gate A's pass,
  subject to the lead's run of its whole suite; the run of gate X's 202 breaks no longer holding the seam;
  the question of the simulator's start-up file kept in the first group until its writer had answered) are
  in the ledger.

*Passes given under it, and what each leaves untrue or inexact in a file of this repository.* A reader of a
gate's README should know which of its sentences a verifier has found inexact and nobody has yet mended. Each
line below is a verifier's finding as the verifier told it; the lead has not redone the verifiers' runs, but
for the one named in gate X's line.

- Gate A at c01920b (its verifier after the eleventh round; which commit the verifier was given is the lead's
  record). Its README says the tree's top comes last where the three hand scripts look for their modules: it
  comes before the gate's own directory, so a file with the name of one of the gate's own modules, planted at
  the tree's top, is taken (one with the name of a module of Python's own was not). The hand scripts are not
  part of the gate; that they are run by a person and give no verdict is the lead's reading, not the
  verifier's. Found, and not stated or stated only in part: a tool written to attack the gate can make the
  path of the worker's record a pipe, after which the gate waits without end, or reads a record the tool
  wrote (the README says a process must watch for the worker's end to hit a window it has not measured; the
  verifier found that framing untrue); it can replace a function of Python's inside the worker (the README
  names the watch's own wrapper and hook, not the worker's modules); the parcel's own process can signal the
  gate: ended by the signal, the gate prints no verdict line; stopped by it, the gate is held; interrupted,
  it fails by name (the README speaks only of signals from whatever started the gate, and not of a stop); a
  truth value or a string that reads as a number, where a figure belongs, is taken as a number; two honest
  shell lines that only name Python are failed as starting a Python process.
- The one command at 4c643c0 (its verifier after the eighth round). The top README says a field of the wrong
  shape elsewhere in the registry is a FAIL: three fields ("name", "in_image", "entered") have no check of
  their shape. It says a line of the file .gitignore is read as it stands: a lone carriage return is read as
  a line end (one before the line feed is dropped, as git drops it). It says a bad .gitignore is a FAIL "that
  says which": made not UTF-8, given a NUL or made a directory in the middle of a run, it is named as changed
  or removed, not for what it is. It says the comparison leaves out `build/` at the top "and only it": a
  regular file named "build" at the top is listed and never compared. It says a symbolic link is neither
  followed nor removed: by the verifier's reading, with no run to show it, the clearing has a narrow window
  in which a directory swapped for a link is followed. Not stated: the text of a ".git" that is a file is not
  compared; code on PYTHONPATH runs before the refusal of a start without -I is printed.
- Gate M at 2316f21 (its verifier after the ninth round; which commit the verifier was given is the lead's
  record). Its README says the model's process group is killed on each signal whose default is to end a
  process and that a process can catch: a signal that arrives inside the model's start, when the gate's
  process has more than one thread, or inside the ending of the groups, leaves the model's processes alive,
  and neither window is stated. It says a head that the gate's own child does not send is refused: a head
  that says ok and also carries a refusal stops the gate on an error it did not expect. It says a figure of
  the targets file that check 3b cannot use is a FAIL line that names it: figures within the last bit of the
  ramp's bound pass the reading and then stop check 3b with exit code 1, no verdict and no FAIL line. Under
  its stated limit that there is no timeout: an answer followed by more bytes, or a second answer, can leave
  gate and model waiting on each other (the verifier could not read the causes; that it takes a model that
  writes to the gate's pipe on purpose is the lead's reading). Not stated: an exit raised with code 0 inside
  a check ends the gate with exit code 0 and no verdict line.
- Gate X at 6c8e5a8 (its verifier after the tenth round). The most serious, named plainly: a flow can write a
  file of a module's name into a directory at the tree's top that the image's own installation puts on every
  Python's search path, and the next run of the gate in that tree imports it; in the verifier's run a control
  that must fail ended with exit code 0 and a forged last line. The gate's own code does not hold this. The
  project's launcher (`env/run`, since the simulator path's mend round) masks the file that names that
  directory, so in a container it starts the directory is on no search path; the lead ran the verifier's own
  probe on the merged tree through the launcher and it forged nothing (the lead's ledger, entry of 10:07:43).
  The gate's README says what the gate rests on the seam for here (its lines 162 to 165); its sentence at
  lines 95 to 96, which the verifier found false, holds only with that launcher: that is the lead's reading.
  Not stated: the list of leftover processes is cut at ten; two shell variables (BASH_ENV, ENV) are not
  looked at; the refusal of output to a file is reached only after three probes of versions have started. No
  test holds that "." is refused as an entry of the search path, nor that the header follows the reaper's
  state.
- The simulator path at 99b3106 (its verifier after the mend round). The top README says no Python of another
  prefix was found under the image's tool directories: the verifier's run found two virtual environments
  there, each with a Python of its own, that nothing of the tree starts and that are not on the pinned search
  path. The docstring of the test at `tests/test_env.py` 773 says "member by member": three of the first
  process's four refusals (a relative entry, the flags it was started with, a site directory the user can
  write) are held by no test, nor is the resolved leg of `env/inside.py`'s writer_of. Not stated, or stated
  less exactly than it could be: the README's account of the eight loader variables is narrower than the
  image's lists; four exit codes and six writable places are not in it; the pin of the start-up file is read
  from `env/kits.json` in the tree, which a parcel's process can write (only the one command's comparison of
  the tree after the step holds that, and only if the file is not put back before the step ends); a site file
  pinned as empty is taken as masked whatever it is.
- The tools that rewrite the history for publication are not files of this repository. Their verifier (after
  the seventh round) found, by a search of its own in the three rewritten branches, no private path and no
  whole name of the owner's computer; it listed places that hold a part of that name and left them for the
  lead to read. The lead searched the seam's files and the three branches' commit messages for that part
  and read every place found: none is the name cut short. That is the lead's reading of the lead's own
  search, and no verifier has read it. What was passed over is in the lead's ledger, entry of 10:15:18.
- The tests of the one command's refusals (`tests/test_refusals_run.py` and the harness under
  `tests/fixtures/refusals/`, after their ninth round) were with their verifier when this was written. What
  it found, and the lead's grouping of it, is in the lead's ledger and not here.
- The tree that held this amendment was given to a verifier after it was first written, and on what that
  verifier found the lead mended, the same day: gate A's line on the window and on signals, the line on the
  history tools, the item on what the entry applied, the sentence before the owner's message, and this item
  and the paragraph below. The mended text was given to that verifier again after this was written. Both
  reports are in the lead's ledger and not here.
- After that second reading the lead ran the whole one command on this tree, without the controls, for an
  early look, and it failed: five tests of two files, and nothing those tests test. Four tests of
  `tests/test_run.py` forge a compiled file and ask Python, in their own process, where it goes. Since its
  fourth round the one command starts its tests with a place of their own for compiled files, so started by
  the one command the four put the forged file where no process they start looks, and stop, saying they
  show nothing. Started by unittest with no such place they pass, which is how the lead's own run of all
  its tests had been started that morning; that run was not the one command. One test of
  `rtl/gate/tests/test_gate.py`, of gate D's tenth round, starts the gate without -I and expects Python to
  put the gate's directory first on its path; since a later round of the simulator path `env/run` sets
  PYTHONSAFEPATH for every process in the image, and with it Python does not. The two rounds were verified
  each on its own branch, without the other's change. The lead mended the tests and not what they test: the
  four take the place beside the source whatever their own process was given, the one test's starts are
  made without that setting, and gate D's hash in `gates/parcels.json` is the mended directory's. What that
  shows of the work before it: the lead's own ledger records no run of the whole one command, its own tests
  included, that passed on any tree after that fourth round, and the seam was merged without one. When this
  was written no verifier had read the mends and no whole run had been made on the mended tree; what
  followed is in the lead's ledger.

*What this amendment does not show.* The grouping is the lead's judgement each time, and no verifier has read
the groupings. A finding passed over is not mended. The list above is the lead's selection and is not the
whole of what was passed over: this tree's verifier listed more findings of the same kind in the same
reports, of gate A, the one command, gate M, the simulator path and gate X, and the refusal tests' writer
found more in other writers' files. The lead has not set that list against the reports. A reader finds
those only in the reports and the ledger, and the lead's ledger is not in this repository. Whether the
whole one command with its controls passes on the tree that holds this amendment is not recorded in the
tree: the lead's run of it is made on the tree as it is to be published and is recorded in the ledger. No
test of this section holds this amendment's words. The owner's message stands here as the lead copied it
from the conversation: a verifier compared it with the lead's own copy of it, and nobody has compared it
with the conversation. The other paragraphs of this section say what stood when each was written, the
latest on 2026-12-10; the rounds of the gates and of their verifiers since then are in the lead's ledger.

**A13. The owner's review of this section, and figures in the README.** *Adds nothing to a row.* This
amendment was written on 2026-12-11 by the lead, and no verifier had read it when it was written.

*The owner's review.* The repository was first published on 2026-12-11, with this section as it then stood,
A1 to A12 and what stands around them. The README then said of this section that the owner had not read it,
and so did this plan in two places. The same evening the owner wrote one message, quoted whole, as he wrote
it; the lead had asked no question about this section:

> Lets go ahead with the ledger copy and figures, Ive also reviewed section 12, nothing to do there.

The lead's reading of it, the lead's and the owner's to overrule:
- He read this section as it was published and overrules none of the decisions it calls the lead's and his to
  overrule, and asks for no change to it.
- It is the owner's word, not a verifier's reading. Nothing that "What has and has not been checked" lists
  as unchecked is checked by it.
- This amendment, and whatever this section gains after it, he has not read.
- The three sentences change in the commit that adds this amendment: the README's, this section's first
  paragraph, and the paragraph at the head of this plan, which keeps its words and gains a note.
- The first half of his message is his leave to go on with two pieces of work: the figures below, and a
  public copy of the lead's ledger, which is not in the repository when this is written and gets an
  amendment of its own when it is.

*The figures.* The owner asked for them on 2026-12-11, while a run was out, in one message, quoted whole:

> While we wait for the deciding run, can we dispatch a small parcel tasked with creating some visuals for the project? Mostly just to give the readme some visual content, since it doesnt directly touch any code it shouldnt impact the outcome of the deciding run

Shown renderings of the four, he wrote, whole:

> They look great, nice work

The lead's reading, and what was done:
- A small parcel outside the plan's rows, with no gate: one writer, an agent, in one directory of the
  lead's, `docs/figures/`. It holds four drawings (the aim; the rates; the parcels and their gates; how the
  work is done), the one program that writes them, `docs/figures/make.py`, a text of its own with each
  figure's limits, `docs/figures/README.md`, and a table the program writes of what each text in a figure
  rests on, `docs/figures/SOURCES.md`. The lead placed the four in the README and wrote
  `tests/test_figures.py`.
- A figure is a claim like any sentence here. The program reads every number and name that a data file of
  the tree holds from that file, and holds each of its other words to words quoted from a file of the
  tree: it stops when the quoted words no longer stand there. That holds that the words are still in the
  file. It does not hold that a figure says no more than they do: that is a reader's judgement, and a
  verifier's.
- The figures say what exists and what does not in words as well as by outline, and they are drawn from
  the tree as it is on the day of this amendment: no circuit exists and no parcel's work is in the tree.
  The test runs the program's own comparison with the lead's tests, so a figure that the tree's data has
  moved away from fails the one command until it is drawn again.
- His second message is a word on how they look. It is not a reading of what they say.
- The figures did not hold the first publication and were not in it: a tree with them is a tree the run
  that decided that publication did not run on.

*What nobody had checked when this was written.* No verifier had read the figures, the program, their
placing in the README, the test or this amendment, and the one command had not been run whole on a tree
that holds them; what followed is in the lead's ledger. No one had seen the figures as a browser draws
them: the renderings the writer, the lead and the owner looked at were made by another program, whose
fonts are not a browser's. The alternative texts and captions in the README are the lead's: the lead's
test holds each alternative text to a least length, and nothing holds what they say.

*Open, the owner's.* The figures are under the repository's licence, as the notice covers every file of
the tree but the material of others; another licence for them is his to choose (A10).

**A14. The ledger's public copy.** *Adds nothing to a row. Bears on O3's sentence that the method wants the
ledger ignored by version control, and on section 8's item on the ledger: both stand, of the ledger itself.*
This amendment was written on 2026-12-11 by the lead, and no verifier had read it when it was written. A
verifier then read it on a planted copy of the tree, with the copy of the ledger as it was then made. On
2026-12-11 the lead changed the amendment for what that reading found and the copy was made again; a second
verifier read that change, again on a planted copy. On 2026-12-12 the lead changed the amendment once more for
what the second reading found, each thing told where it belongs below, and the copy was made a fourth time; no
verifier had read this last change or the fourth making when it was written.

*The owner's words.* Three messages of 2026-12-11, each quoted whole, as he wrote it, and recorded in the
lead's ledger at the entry named. The first (entry of 09:22:56) followed a message of the lead's that said, of
an amendment to this plan, that the ledger stays private and that he should say if he would rather the
amendment were not there; the lead had asked nothing about publishing the ledger:

> The ledger for this round (since we began) can be archived and put into the public repo as well. Retaining history is a key focus

The second (entry of 10:53:56) followed the lead's list of what the copy then stood in for, paths into his
user folder among it; the lead had asked no question:

> Folder paths and general non sensitive information can remain in the ledger as it's a more complete record of events

The third (entry of 11:10:31) answered the lead's one question, whether the names of his own other projects
and machines should also stay in as written or stay masked:

> Leave masked as you have them now

His leave to go on with the copy is the first half of the message that A13 quotes.

*The lead's reading, the lead's and the owner's to overrule.*
- What goes in: the whole of the ledger since the work began (the plan's record, the two surveys, round 1 and
  the one file of round 2), every file, as plain files under `ledger/`. It is a copy frozen at 2026-12-11
  20:35:08 -0700: a file written later, or what a file gained later, is not in it and goes into a later copy.
  The ledger itself stays where it is, outside version control, and goes on being written; the copying does
  not change it.
- What is changed in the copy, and nothing else:
  - the name of the owner's computer, and thirty other strings that are his and not this project's (the names
    of his own other projects and machines, the name and the id of a session of his desk, and the labels of
    two sessions of another project of his): each is written as a stand-in. Nineteen were listed when he wrote
    his third message. The other eleven are those names in another spelling, or a second label of the same
    kind, and the lead takes his answer to cover them. One a search of the first making found standing at four
    places. Four stood in the second making, in four files, where three readers' reports and the lead's brief
    to the readers quote one by one what the list held only inside a longer phrase: the names of two machines
    and a word of a machine's name, which the first verifier of this amendment found, and a session's label,
    which the lead then found beside them (the word and the label are listed with the marks they are quoted
    in, so that the ordinary word and the ordinary label stand elsewhere). The four stood at 16 places. Six
    stood in the third making, at eight places of the lead's own ledger: that label and a second label of the
    same project where a booking is signed with the project's name, a slash and the label (three places, which
    the second verifier found), and the second label alone where the project's own words are passed on (five
    places, which the lead found when it then read every place of both labels). Each is listed with the words
    beside it, so that the same letters stand elsewhere as what they are there, the labels of items in reports
    and the name of a guard. None of those three makings was published;
  - anything shaped like a key or a token, invented or not: its prefix and a mark;
  - what is not ours to publish, cut line by line, with one line left in its place that says why and how
    many lines went: an extract of either specification the owner supplied (a figure with its unit and where
    it stands may stay; a quotation longer than a short phrase and a table copied whole are cut; a report
    that is such an extract from end to end has its body cut), every figure from a document marked
    confidential, a mark naming who downloaded a document, a long passage of another publisher's text;
  - a private matter;
  - two changes that hide nothing private and are made so that the checks before a push can run over the
    copy: the two words of a download's mark, joined by a hyphen where the ledger quotes them as an example,
    and the SHA-256 of a file that is not published, with which a reader could test a guess at what was
    taken out.
- What stays in: folder paths as they were written, the owner's own user folder among them, by his second
  message; twelve names the lead took as general (seven that name five public programs, two that name public
  images, the ids of two containers and the model of a graphics card, all met on his machines); the name of
  the maker of the document marked confidential, on 80 lines, and the names its files were saved under (what
  is cut is every figure taken from it); his name and his commit address (A10); the names of his two method
  repositories, of the tools the work was booked and overseen with, and of the second machine; the times of
  runs; his own messages.
- Folder paths stay in the copy and nowhere else. The rest of the history keeps A11's rule against them: the
  history tools let them stand only in a regular file under `ledger/`. That change to the tools was made for
  this copy. A verifier read the changed tools on a planted copy and found the four errors planted in it. Of
  the true tools it found that under `ledger/` a path of the form of a network share is let through whole, the
  name of its host with it. The lead counted such paths in the copy that is here: 33 places, and no host among
  them is a name of the owner's (the two names Windows gives the share of a Linux distribution, a question
  mark, the words of examples, pieces of patterns in quoted code, and one invented host in a table of the tool
  writer's report). So the tools are used for this push as they are, and for no later copy until that gap is
  closed or stated in their own README.
- The lists of names and of cuts, the rules they were made by, the frozen bytes and the record of what each
  file was before are kept outside the repository and are never published: a list of what was taken out
  would give it back.
- The copy is a record and no part of the design: no program of the tree takes anything from it. The one
  command reads it only to hold it, as it holds the files fetched from others (every file's bytes against the
  manifest) and as it holds every file of the tree (each under an owner, and none changed, added or removed by
  a step of a run): `gates/parcels.json` lists `ledger/` among the lead's directories and among the
  directories held by a manifest, with the hash of `ledger/MANIFEST.json`. Its check of line endings leaves
  the copy alone, as it leaves the fetched files alone: three files of the copy hold carriage returns, as
  their sources did.

*How the copy was made and checked.*
- A tool makes the copy and a second tool, which shares no code with the first, checks it. Neither is a file
  of this repository. A verifier read both on a planted copy, with an earlier freeze of the ledger. It found
  two of four planted errors. Of the true tools it found, among lesser things, that a pasted key's body would
  stay where only the line that begins it is replaced, that the hash of the computer's name is neither hidden
  nor looked for, and that a listed name in another spelling stays. The lead did not change the tools' code
  for this copy and asked no second reading of them. Instead the verifier's own search of a copy, a script
  that uses no code of either tool, was run by the lead on each making. The first making was not published:
  the search found one listed name in a second spelling at four places. The second was placed in the tree and
  read there by the first verifier of this amendment; it was not published either, for the four strings told
  above, which the search could not see, since it looks for what the list holds. For the third making the list
  had them, and the lead changed three passages of the README that the tool writes into a copy, five
  sentences, which that verifier had found saying more than is so (which names are stood in, which hashes are
  hidden, and that no size of a source is here). Before the third making was placed the lead also searched it
  for every part of every listed name standing alone. Of the places found it read some and sampled the rest
  (one part stands alone at more than forty thousand places): what it read were ordinary words (a company's
  name, the word for a served machine, a unit, the project's own name, the name of an experiment at CERN that
  the lead had let stand). Of the two strings listed with their marks, the word stands alone at 18 places and
  the label at 124 in any letter case, counted where no letter or digit stands beside it (the label at 65 in
  its exact case); the lead had not read every one, and wrote here that all were other uses. That was not so
  of the label. The second verifier read every place of the label in its exact case: two were the session's
  label after its project's name, a second label of that project stands on the line above one of them, and the
  third making was not published. The lead then read every place where the word and either label stand alone
  (the word's 18 are ordinary uses and, three times, a part of an invented name, of one planted for the
  readers and of one in a verifier's test), and listed by script the places where a label of that form stands
  beside a word of booking, timing or releasing (36 finds on the third making), each read: the five told
  above, and no other label that is a session's. For the fourth making the list holds the six, and one word of
  the README's text was changed (sessions, where it said session); a making run a few minutes earlier with the
  first two of the six, before the lead had read the second label's places, was not placed. Nothing else of
  the tool was changed after the reading of the tools told above. No verifier has read the tools since; that
  the tool as it is differs from the tool that was read only in those three passages, that word among them,
  rests on the lead's own comparison of the files by script. The fourth making is the copy that is here. On it
  the first label stands alone in its exact case at 63 places and the second at 259, each read by the lead,
  none a session's name, and in another letter case at 59 and 11, each read, names of runs, files, tests,
  breaks and functions; every part of a listed name that stands alone at fifty places or fewer was read at
  every place (twelve parts, 170 places): ordinary words; eleven other parts, which stand alone at 177 to
  45,154 places and were common words wherever the lead sampled them, were not read through; a script that
  lists every token that stands across a slash from a stand-in gives 50 distinct tokens after a stand-in and
  54 before one, each read, none a session's label. On it the verifier's search found the computer's name and
  each of the thirty strings, as it is listed, at 0 places, and in the other spellings that the search makes
  of them the computer's name and twenty-eight of the strings at 0 places (the other two are the word and the
  first label that are listed with their marks: their letters without the marks stand elsewhere, as said); 307
  forms of hashes (of each changed source, of the private lists, of the computer's name, of each string and of
  each cut; written as hex, as hex with other characters between, or in base64) at 0 places; no line shaped
  like a key's body after any of the four lines that begin a pasted key; no cut line of 30 characters or more
  standing elsewhere in the copy (33 shorter ones do, the longest of 28 characters); and, of the 115,636
  source lines that hold nothing to change and are in no cut, none that differs. The checking tool passed its
  five checks on the copy; the tool's dry run, a second making from the same inputs, gave the same bytes; the
  tools' 134 tests passed and each of the 127 breaks of their harness was caught, in the same run. The copy
  holds, as the ledger recorded them, the SHA-256 of three private lists of earlier makings, at four places:
  the tool hides the hash of a list it is run with, not of an earlier one. The lead lets them stand, since a
  hash tests a guess only at a whole list, and each of these lists holds the hash of every changed source or a
  run of random digits. The tools make no copy of a later freeze until the three gaps are mended or the same
  searches are run on that copy.
- Which lines are cut is a judgement, made by readers and ruled on by the lead, not by a rule. There were
  three passes of readers, each measured by passages planted beforehand with the key hashed first. The first
  read every file and found 60 of 60 planted lines; by a second measure, its rows covered 76 of the 89 lines
  of the ledger that a script found holding a listed name or the name of the confidential document's maker.
  The second read every file again and found 72 of 72 planted clauses. The third read what the ledger had
  gained by the freeze and found 14 of 14; it brought no new cut and no new name. Neither of the first two
  passes alone found every line that is cut; together they did. What no reader marked is in the copy as it was
  written.
- The copy's figures, as `ledger/MANIFEST.json` gives them: 733 files of the ledger, 10,118,341 bytes and
  116,776 lines (735 files with the manifest and the copy's own README); 213 replacements (the computer's name
  at 0 places, the thirty strings at 176, key shapes at 15, the download mark's words at 18, a hash at 4); 32
  cuts of 1,556 lines in 16 files (17 of figures from a document marked confidential, 12 of a specification, 2
  of a private matter, 1 of a download's mark, none of another publisher's text). 42 files differ from their
  source and 691 are byte for byte the same.
- The amendment and the copy come into the main branch in one commit, so that no commit of its history holds a
  making other than the one that is here. The seam's own branch had two commits before that one: the commit
  that added this amendment with the second making, and the commit that changed it with the third. Both hold
  what stays out; they are kept in the private repository on a branch that is merged nowhere, and are no part
  of the history that A11 makes public. Before each of the two, and before the one commit, the lead ran four
  things on the commit's tree, in the image: the figures' check (every file ok), the test of the figures and
  the test of this plan (5 and 14 tests, all passing), and the one command without its tests and without its
  controls. Each time that part run ended with no FAIL line, its line for the directories held by a manifest
  counted 752 files in `third_party/` and `ledger/`, and it gave no pass, as a part run gives none. The one
  command had not been run whole on any of the three trees when this was written: the push that publishes the
  commit is made only after it has been, with its controls, on the tree that is pushed, and has given its
  pass.

*What this does not show, and what nobody has checked.*
- A passage of a specification retold in other words that no reader marked; a private name of a shape that no
  rule and no list has; whether a cut took more than it had to. No one has read the copy from end to end since
  it was made: the readers read the ledger, and the searches look for what is listed. The first verifier of
  this amendment searched every file of the second making by shape and read twenty of its 733 files whole; the
  second read every place where one listed string, the first label, stands bare in its exact case in the
  third. A listed name in a spelling that neither the list nor the search has would stand: eleven stood so and
  were found, the last six in a making that the lead had searched and taken to be clean, and nothing shows
  that they were the last. The tools that make the public history do not know the list of names. That no
  commit of that history holds a listed name rests on the one commit told above and on a search by the lead of
  every object the history reaches, for every string of the list as it is listed: of the public history as it
  stood before this commit the search found none, and it is made again on the history that is pushed, before
  the push. When the last change to this amendment was written no verifier had read it, the fourth making, the
  word changed in the README's text or the line of the one command that was changed again; what a reading of
  them finds is in the lead's ledger. No test of the lead's names `ledger/`: the check that holds it is the
  one that holds `third_party/`, and the tests of that check break files of `third_party/` only (the two
  verifiers' own breaks of the copy on scratch trees, 28 and 11 by their counts, are their reports' and no
  test). The one command holds the copy while the registry lists it. A commit that changes a file of the copy
  together with the manifest and the registry's hash is not stopped by it. A commit that takes `ledger/` off
  the registry's list of directories held by a manifest is stopped only by the check of line endings, and only
  because of the files that hold carriage returns; a file of the copy changed in the same commit is then not
  seen. Either shows as a change to the registry, which is the lead's file. The one command does not hold a
  file's mode (a file of the copy made executable passes). It holds each file by its hash in the manifest and
  compares nothing else of the manifest: not the size and the counts the manifest gives for a file with the
  file, and not its totals with its entries (the second verifier changed a file's size and count and the
  totals on a scratch tree, with the registry's hash made to fit, and the part run gave no FAIL line). The
  copy's own README says that nothing in its manifest is computed from a source's bytes; a cut's first and
  last line are the source's line numbers, so the count of lines a file had before its cuts follows from the
  manifest. Where the ledger itself recorded the size of a source, the number stands as written: at 62 places
  it is of a file the copy changes, by a search that counts a line which names the file and holds the number
  (61 a count of lines, one a size in bytes). The forms of the tool's stand-ins also stand where the ledger
  quotes them, and in the copy's own README, with nothing replaced there (the stand-in for the computer's name
  stands at 69 places, though the name itself was replaced at 0; the mark of a key at 29 places for 15
  replacements): only the manifest's counts for a file tell the two apart. A report in the copy says what its
  writer found when it was written: a fault it names may have been mended since. Times in the copy are the
  desktop's local time unless a line says otherwise, and some runs' own clocks print UTC under another zone's
  name.
- The copy did not hold the first publication and was not in it.
- Sentences of this section written before this amendment that say the lead's ledger, or a report this
  section names, is not in this repository (in A10, A12 and A13) say what stood when each was written, and
  are left as written. From the commit that adds this amendment, a report they name is under
  `ledger/round-1/` by its name if it was written before the freeze. The reports behind
  `research/FINDINGS.md` and the reviewers' reports in `research/plan-review/` are not in the copy; the
  owner keeps them (A10). What the copy holds of the surveys and of the plan's review is each agent's own
  ledger file.
- A line number this plan gives for a report is the report's as it was written. Where the copy has a cut above
  that line, the same words stand at an earlier line of the copy. Where the line itself lies inside a cut, its
  words are not in the copy at all: so with many of the lines this section cites from the reports on the two
  specifications, some of which are cut from near their head to their end. `ledger/MANIFEST.json` gives each
  cut's first and last line.

*Open, the owner's.* What is stood in for and what stays in are his to widen or narrow. The copy is under the
repository's licence, as the notice covers every file of the tree but the material of others; another licence
for it is his to choose (A10). He had not seen the copy when this was written.
*[The lead's note, 2026-12-12: he has since written that he reviewed the copy, and that its licence can be the
MIT License if it fits well enough. The lead judged that it fits, and from the commit that adds this note the
copy is under that licence. (Section 12: A15.)]*

**A15. The licence of the ledger's public copy.** *Adds nothing to a row. Replaces, in A14's last paragraph, the
sentence that the copy is under the repository's licence.* This amendment was written on 2026-12-12 by the lead,
and no verifier had read it when it was written. One verifier has read it since, in its first form and on a copy
with planted errors. After that reading the lead changed this paragraph, the sentence below on the lead's two
messages, the clause on his message in A10 and the sentence on what the owner was told, and added a note at A10
and a clause to the README's paragraph on the copy's licence; no verifier has read those changes. The owner has
read none of the wording this amendment tells of. The whole one command had not been run on a tree that holds
this amendment when either form of it was written.

*The owner's words.* One message of 2026-12-12, quoted whole, as he wrote it, and recorded in the lead's ledger
at the entry of 06:39:44. It came after the copy was published that morning, and after two messages of the
lead's: the first said that the licence of the ledger's copy and of the figures was open and his, the second
that it stayed open. The lead had put no question:

> I've reviewed the ledger copy and figures, the license for the ledger can be MIT if it fits well enough

*The lead's reading, the lead's and the owner's to overrule.*
- "the ledger" is the public copy: every file under `ledger/`, this copy and any later copy placed there. The
  ledger itself is not published and no licence is stated for it.
- "if it fits well enough" leaves the judgment to the lead, and he asks for no question back. The lead judged
  that it fits. For it: the copy is text files, briefs, reports and records with code, commands and their output
  quoted, and the MIT License's own words are of "software and associated documentation files"; its terms are
  that its notice stays with copies and that there is no warranty, and both suit a record; his message in A10
  allowed more than one licence, though its words there are of code. Against it: it was written for software, a
  Creative Commons licence is the more usual choice for prose, and it says nothing of attribution beyond keeping
  its notice. The lead took neither as a reason to come back to him. This is a judgment of use, not legal
  advice, and nobody with legal training has read it.
- He names no licence for the figures. They stay under the repository's licence, as they have been since
  they were placed.
- "I've reviewed the ledger copy and figures": he has read both. A14's last sentence, that he had not seen the
  copy, says what stood when it was written. His words are not read as a review of what this section has
  gained since his message in A13.

*What changed with it.* `docs/licence/MIT.txt` is new: the MIT License's text with his copyright line.
`docs/licence/NOTICE` gained part 5, which states the licence of the files under `ledger/`, and item 4.8 on
the licence's text; its part 3 no longer says that the notice covers every file but the material of others.
The README's section "Licence" and its table say the same, and `docs/licence/CHANGES.txt` has an entry. No
file under `ledger/` was changed, and none could be: the one command holds each to the copy's manifest. So the
copy does not name its own licence; the notice and the README do. The licence's condition is that its notice
goes with copies, and the notice is not in `ledger/`: who copies that directory alone must take
`docs/licence/MIT.txt` with it (the notice's part 5 says so).

*What it does not do, and what nobody has checked.*
- The licence covers what is his. The ledger quotes others in short: figures and short passages from
  specifications, papers and datasheets, lines of other projects' files, the output of programs. Those stay
  their authors' (the notice's part 5 says so). Nobody has listed them one by one; what A14 tells of the cuts
  is what was done about the longer ones.
- Lines of this tree's own files that the ledger quotes (the one command, the tests, sentences of the README and
  of this plan) are, as they stand in the copy, under the MIT License, while the files themselves stay under the
  CERN-OHL-W v2. The lead made no exception for them: with one, a reader could not tell which lines of a file of
  the copy are under which licence. No circuit exists yet, so no design source is quoted. That was so when this
  was written: since the merge that brings A23 the tree holds three cell parcels' generators of circuits. When
  this amendment was first committed it said that the owner had been told, and he had not been; the lead told him
  afterwards, in a message of the same morning. An exception is his to ask for.
- The copy was first published on 2026-12-12 under the notice as it then stood, the CERN-OHL-W v2 for every
  file. What that earlier statement still gives anyone who took the copy then is a legal question the lead
  does not answer.
- Most of the ledger was written by AI agents. Whether such text carries copyright, and so what a licence of
  it grants, is a legal question the lead does not answer; the notice claims for the copy what it claims for
  every other file.
- The MIT License's text was not written from memory. Its words from "Permission is hereby granted" to the
  end were compared by a script of the lead's, with every run of white space made one space, with two
  published copies fetched on 2026-12-12 (the notice's item 4.8 names them) and with
  `third_party/8b10b/LICENSE`: 162 words, the same in all four. No test holds that, or the copyright line, or
  any sentence of the notice's part 5 and item 4.8, of the README's paragraph on it or of this amendment.
  Check 9 of `tests/test_plan_amendments.py` holds the README's first four paragraphs to the notice's parts
  1 and 2 as before; check 10 looks for "or later" in the notice, the README and A10, and so reads the new
  text of the first two.
- The public repository's page names one licence, which its host reads from the file LICENSE at the top of
  the tree. Nothing on that page names the copy's licence but the README.

*Open, the owner's.* The judgment of fit, the wording of the notice's part 5, and whether lines of the
project's own files quoted in the ledger should be excepted.

**A16. The order of work: the one command's speed-up comes before parcels A, D and X.** *Adds nothing to a row.
Changes the order that section 6 gives.* This amendment was written on 2026-12-12 by the lead. No verifier had
read it when it was written, and no whole run of the one command had been made on a tree that holds it. A
verifier read it the same day on a copy with planted errors; its findings are mended in this text or, where the
lead's ledger says so of one, passed over, and no verifier had read the mended text when the mends were made. A
second verifier then read the mended text; its findings are mended or passed over in the same way, and no
verifier had read those mends when they were made. A third then read those mends, with A18's and with the
amendment after it, on a copy with planted errors, and named no fault in this amendment's text; a verifier's
reading shows nothing of a place it did not name. The owner has not read it.

*The owner's words.* Two messages of 2026-12-12, each quoted whole, as he wrote it; both are recorded in the
lead's ledger at the entry of 03:40:43. That entry is later than the last entry of the ledger's public copy, so
it is not under `ledger/`. The first came while the whole run of the seam that brought in the ledger's copy was
out:

> What exactly causes the long wait for the command? Might be possible to speed it up a bit either with multiple workers or maybe a cache system for tests?

The lead answered with the measurement below and a recommendation, and asked whether the speed-up should be the
next parcel, before A, D and X, or after them. It offered two answers, "Yes, next parcel" and "After A, D, X".
His answer:

> Yes, next parcel

*What was measured for the answer.* The lead's, from one run, and approximate: the one command prints no times,
so the split was read from the times of the files that run left behind. The whole run of the seam before, the
one that placed the README's figures, took 4 h 44 min 1 s: the lead's tests about 41 minutes; gate A's own tests
about 27; gate X's and gate D's own tests with gate M's controls about 62; gate A's controls about 67; gate X's
about 16; gate D's about 71. Everything runs one after another (the command's option for more than one job
covers the controls of different gates only), and nothing is kept from one run to the next. The answer also said
that the lead's tests had taken 64 minutes against 39 in a rehearsal with the ledger's copy in the tree. The
whole run of that tree was still out when the lead answered. It took 5 h 43 min 28 s: that is the lead's later
measurement, and it was not part of the answer.

*The lead's reading, the lead's and the owner's to overrule.*
- The next parcel is the speed-up of the one command. It comes before parcels A, D and X, which item 3 of
  section 6's order puts next.
- Its scope is what the lead recommended to him, as the lead's ledger then read it: the times of each part
  printed, without changing a line that is compared or held (those words are the ledger's and not the
  message's); and the whole run made in parts, each part on its own copy of the tree, the parts joined into one
  verdict, the output and the verdict being those of a run with one worker. What the parts are is the parcel's
  to say, and this amendment lists none. Parts on separate copies are meant to remove the hazard the README
  states for two gates' steps running at once on one tree, not to accept it.
- A cache of results is not in that parcel. It is a later parcel of its own, and a cached result never counts in
  a run that decides a merge or a push. The message to the owner said a push; that it holds for a merge too is
  the lead's. The reason: a cache hit is a claim that nothing changed, and a key that misses one input gives a
  pass that was never run.
- The parcel goes the way of every change to the one command: a writer, a verifier told to refute it on a copy
  with planted errors, and a whole run.
- Until it is verified and merged, the run that decides a seam is made as before,
  `gates/run --controls --jobs 1`. Whether a run in parts may then be the run that decides is not decided here.
  The lead decides it after the verifier's report, and after one serial run and one joined run of the same tree
  have been compared, and tells the owner.

*Where it stood when this was written.* The parcel's writer had committed twice on a branch of its own and had
not reported. No verifier had read its work and nothing of it was merged. This amendment says nothing of what
was built.

*What it does not do, and what nobody has checked.* It changes no gate, no pass line and no parcel's content.
The split of the run's time is one run's, read from file times. The estimate the lead gave the owner, 1.5 to 2
hours for a whole run in parts against 4.7, is believed and not measured. The plan's test holds that the note at
section 6's order is in form and points to an amendment that exists (its check 5). Its check 6 reads a section's
names in backticks and passes over a name that holds a slash; every such name in this amendment holds one, so
that check holds nothing here. The test holds no sentence of this amendment.

**A17. Reference circuits for each kit.** *Adds nothing to a row. Bears on D15. No note stands at a parcel's
row, since which parcel builds what is not decided here.* This amendment was written on 2026-12-12 by the lead.
No verifier had read it when it was written, and no whole run of the one command had been made on a tree that
holds it. A verifier read it the same day on a copy with planted errors; its findings are mended in this text
or, where the lead's ledger says so of one, passed over, and no verifier had read the mended text when the mends
were made. A second verifier then read the mended text; its findings are mended or passed over in the same way,
and no verifier had read those mends when they were made. A third then read those mends, with A18's and with the
amendment after it, on a copy with planted errors, and named no fault in this amendment's text, though it found
A18 to claim this amendment's rule on unstated conditions for members that do not meet its words (mended there);
a verifier's reading shows nothing of a place it did not name. The owner has not read it. The lead's message
that his second message below answers gave him its outline: the two tiers, that a reference circuit is made by
the generator itself, lines written before results, members chosen by what the lane leans on, what a pass would
not show, and a survey first. The rest is the lead's, and he has not seen it.

*The owner's words.* Two messages of 2026-12-12, each quoted whole, as he wrote it. The lead's ledger records
the first at the entry of 07:35:51 and the second at the entry of 07:42:58. Both entries are later than the last
entry of the ledger's public copy, so they are not under `ledger/`. The first:

> Regarding the plan currently, would it be wise to establish some basic 'measurement circuits' to run through the generator for each process to try adding another layer of verification? Things which are widely published so their data is easily acquired and validated. That way if our generator creates a viable circuit known to exist already we can have a bit more certainty in its correctness

The lead answered that it would be wise, with the outline of what this amendment writes down, and asked: "Shall
I write this into the plan as an amendment and start the survey: yes, or not now?" The second:

> Yes, amend the plan and start the survey

*What the plan and the findings already held.*
- Parcel X's row in section 6 has one ring, on gf180mcu, predicted from its public extracted netlist and set
  against a measured fit.
- D15 trusts no jitter estimate of the project's own until it gives a published silicon figure within a factor
  of two.
- Section 2's first item: no open serial link of 1 Gb/s or more with published silicon was found on the three
  open kits. So a circuit known to exist already is, on these kits, a cell or a device and not a lane.
- Item 38 of `research/FINDINGS.md` is all that the earlier surveys found of silicon set against simulation on
  the open kits: three rings, one for each kit. On sky130 the measured frequency is 0.53 of the simulated one,
  and the source does not say whether a schematic or an extracted layout was simulated. On SG13G2 it is 0.69 of
  the extracted layout's and 0.58 of the schematic's, and the report itself calls that result "not yet
  justified". On gf180mcu the measured fit, about 120 ps a stage, stands against the library table's 116.5 ps: a
  check against a table, not against a simulation. Each has the standing that item gives it.

*The lead's reading, the lead's and the owner's to overrule.*
- His "measurement circuits" are read as a reference set for each kit: a short, named list of simple circuits
  and devices, each with a published figure, the conditions it was published for, and its source.
- "Run through the generator" is read strictly. A reference circuit is made by the generator's own steps, the
  ones a lane's cell goes through: the kit's profile, the sizing, the netlist, the simulation's setup, and the
  extraction where there is a layout. A published netlist simulated as it stands checks the simulator, the
  models and the setup, and not the generator. Where a source publishes its netlist both are done, and the two
  results are told apart.
- "For each process": the set belongs to bringing a kit in, beside its profile, and is run before any cell made
  on that kit is trusted. The kits now are the three that `env/kits.json` names; a kit brought in later gets its
  set then. For a closed kit (section 3.6) the figures would be private to whoever holds the kit; the set's form
  is the same.
- Two tiers, kept apart and never added into one score. The kit's own numbers are what its maker publishes about
  it: the tables of device figures in its documents and the delay tables of its timing files. They and the
  models have one maker, so a miss there is taken first as a fault of the project's own, in how the generator
  sized or wrote the circuit or in how the simulation was set up. It can also be the maker's model missing the
  maker's own table: rows of the survey show that this happens, and A18 gives two members of this tier no line
  for that reason. A pass says little of silicon. Measured silicon is a published measurement of something
  fabricated on the kit. Only it can show how far the models are from silicon, and item 38 shows that it can be
  far.
- Lines before figures. Each member's published figure, its conditions, its source and its pass line, or the
  words that it has none and a ratio is reported, are written down and held as the budget's figures are, before
  that member is simulated. A line set or changed after a result was seen is named as such, as check 3 of the
  plan's test holds for the budget's lines. Whether they stand in `spec/targets.json` or in a file beside it is
  not decided here.
- A member is chosen for a quantity the lane leans on: the delay of a ring's stage and of an inverter, a
  device's current and threshold, capacitance and a wire's resistance, a resistor (the termination), matching
  (the sampler's offset), noise and jitter (D15). The list is the lead's, and it is not argued to be complete.
  Where nothing published is found for a quantity on a kit, the set says so in a row of its own, and no weaker
  figure stands in for it.
- A figure whose source does not state its conditions (supply, temperature, corner, load, schematic or extracted
  layout) is a member with a wide band or no member, and its row says which and why.
- "Widely published" is read as: readable at its source without an agreement, and read there by two readers
  before it enters the tree. A figure from a document that needs an agreement, or that is marked confidential,
  is not used.

*What a pass will not show.* That a lane's cell is right: the reference circuits are simple, and the surveyors
report no measured figure of a circuit at 1 GHz or above on any kit (one reports a simulated one), which no
second reader has checked. That the models hold away from the measured point. Anything of silicon, where only
the kit's own numbers were met. And a miss against measured silicon does not say whose it is: item 38's sources
leave open what was simulated, what supply the chip had, or whether the result is understood, so the source, the
model, the extraction and the generator are each a candidate. A pass by a wide band is weak, and the set gives
each band's width beside its result.

*What is done, and what is not.* A survey was started on 2026-12-12: three surveyors, one a kit, briefed to read
the web and to download no source. All three have reported. The brief was not wholly kept, in five ways. One
surveyor fetched the page of a repository that the brief barred by its licence and, as raw files, a report's
contents page, six of its chapters, its licence and its README, before it could see the licence. It read the
contents page and three chapters, then stopped, deleted its copies and reported it. The brief had not given the
repository's address, which was the lead's fault. What that surveyor read is still in its transcript on the
lead's machine. No figure that the surveyor read there is used, and none stands in its report. Item 38 of
`research/FINDINGS.md` holds figures of that ring from the earlier surveys; they stand as they did, and no set
names them. A second surveyor saved four of a kit's model files to read them. A third read nearly twice the
pages its brief allowed. Two made more calls to a code host's interface than the one the brief allowed. And two
rows of one report were read from a copy that carries a licensed-download stamp; the lead set them aside. The
reports were not verified when this was written: no second reader had read a figure of theirs at its source, and
nothing of them is in the tree. As they then stood, read once, the reports contradict parts of items 36, 38 and
40 of `research/FINDINGS.md`; nothing is changed there by this amendment. Not written when this was written: the
members of any kit's set, their figures, bands and lines; where they are held; which parcel builds what (the lead
then expected the kit's own numbers to extend parcel A and measured silicon to extend parcel X, and had not decided
it); and where this stands in the order after A16's parcel. A18 named them the same day, before any reference
circuit was simulated (A21's head says that none had been when A21 was written): the members, with their figures,
bands and lines, held in `spec/reference.json`; a parcel of their own, R, to build most of them, and gate X's kind
of check for gf180mcu's wire, plate and ring; and R after A16's parcel, beside A, D and X. A19 and A21 have added
members since. This amendment changes no pass line and no gate. The plan's test holds that the note at D15 is in
form and points to an amendment that exists (its check 5). Its check 6 reads a section's names in backticks and
passes over a name that holds a slash; every such name in this amendment holds one, so that check holds nothing
here. The test holds no sentence of this amendment.

*Open, the owner's.* How much of a set a kit needs before a cell made on it is trusted, and whether a kit for
which no measured silicon is found may be used on its maker's numbers alone.

**A18. The first reference set of each kit.** *Adds nothing to a row of section 6. Names a parcel, R, here and
not in section 6's table. Bears on D15.* This amendment was written on 2026-12-12 by the lead. No verifier had
read it when it was written, and no whole run of the one command had been made on a tree that holds it. The
owner has not read it, and he has been asked about no member and no line in it. A verifier read it the same day,
with A16 and A17 as mended, on a copy with planted errors; its findings are mended in this text or, where the
lead's ledger says so of one, passed over, and no verifier had read the mended text when the mends were made. A
second verifier then read the mended text, with the amendment after this one, on a copy with planted errors; its
findings on this amendment are mended in the same way, and no verifier had read those mends when they were made.
A reader of the lead's then set what the seven reports of this survey say their readers left unread against this
amendment (WU18: one reader, no error planted to measure it, no source opened). The paragraph on what was not
found is mended from its table and a list of what was seen and not read is added after it, each item of both
read by the lead at the report it cites; no verifier had read that mend when it was made. A verifier read it
afterwards on a copy with errors planted (WN18); seven places of this amendment and of A19 were mended after its
reading and a sentence on a sixth survey was added, and no verifier has read those.

*What it rests on.* A17's rules, and the survey A17 tells of. After A17 was written, three second readers, one
for each kit, read the surveyors' claims again at their sources: 102 numbered rows and the paragraphs between
them, with twelve changes made by the lead among them (figures, conditions, things a row said its source does
not state, and one simulated figure made to read as measured; one of the twelve stood in a paragraph and not in
a numbered row) and a key written and hashed first. The readers named eleven of the twelve. Counted by the
lead's script over the rows of the readers' tables, 76 rows were the same at the source, 10 differed, 15 were
the same in part and 1 was not reached; nine of the ten that differed are the lead's planted changes. One
reader's own totals are not those of its own lists and another counts paragraphs as rows, so the script's count
of table rows is used. Five of the surveyors' rows went to no second reader: two that the lead had set aside for
the stamp their copy carries (S3 and S11 of sky130's), two that the surveyor's own later rows replaced (S1 and
S2 of SG13G2's) and one that retells a check which says an AI tool wrote it (S4 of SG13G2's). The second reader
of SG13G2 did not read two of the paragraphs it was given. No member rests on any of these. The surveyors' and
the readers' reports are in the lead's ledger, later than the last entry of the ledger's public copy. A member
below uses only figures that its second reader found the same at the source. Where that reader's verdict on a
row a member rests on is not that the row is the same, the file says why beside the row: the difference was the
lead's planted change and the reader's own reading gives the surveyor's figure back; or, for the ring, a
condition that the surveyor's row carried over to a second chip is not that chip's, which the member's row
tells. The lead's ledger had ruled that such a row goes back to its source by the lead before it is named
anywhere. That was not done: the lead opened no source, and the explanation beside the row stands in the
ruling's place. The same holds for one row that stands beside members as what was known of a simulation (K17 of
SG13G2's, where the reader's difference is in other cells of the row). Two readings are two readings: nobody had
read a source a third time when this was written, and this plan records no such reading since. Members have been
simulated since: gate R, registered on 2026-12-13, simulates the netlists that a work gives for the members it
judges, and the kept runs of its controls give the results for the members as its stubs make them
(`reference/gate/README.md`, "Stubs and kept controls" and "The kept passing run"); with the merge that brings A22
parcel R's work, `reference/generator.py`, is in the tree, and its README gives the gate's measurement of each
member it makes (`reference/README.md`, "The members").

*Where the sets are held.* In `spec/reference.json`, a file beside the budget's. For each member it gives its
kit, its tier, what is made, the published figure, the conditions its source states and does not state and what
the lead assumes in their place, its line, its source, the two rows that read it, what was known of any
published simulation when the line was written, and whether the line was set after a result of the project's own
(none was). Three checks in the plan's test file hold that file's form, hold each row of the tables below to the
file's own words, and hold the sentences under what was not found and what was not named to the file's. They
stand in a class of their own and are not counted among the fourteen checks of that file's first class, which
the lead's note near the head of this section counts; they hold this amendment's tables and its lists of what
was not found and of what was not named to the file, and nothing else of the plan: not its list of what was seen
and not read, and not its own wording of the sentence on a ring's stage, where the file holds A19's. No gate read
the file when this was written; gate R, registered on 2026-12-13, reads it now (`reference/gate/check.py`; the
README's "A whole run in parts"). They do not hold that a figure is its source's.

*The lines.*
- Inside, for the kit's own numbers and for the matching member: the result at the kit's typical corner lies
  inside a band. For the kit's own numbers the band is the minimum and the maximum of its maker's table, and it
  is wide, from 10 to 32 percent either side in this set. For the matching member the band is the lead's, 20
  percent either side. The ratio to the typical figure is reported beside it. Where a member's source leaves a
  condition unstated, its row says which and what the lead assumes in its place; by A17's rule such a member has
  a wide band or is no member. Each of the kit's own numbers keeps its maker's own band, least to greatest,
  which is the wide band meant, and none is given a narrower one. The matching member, whose source does not
  state the count of samples behind a point, has the lead's band of 20 percent, an assumption and no maker's.
  The measured devices of the next line have no band at all, though sky130's two state no temperature, probe,
  instrument or count of samples and SG13G2's two no instrument. For those the lead lets the span between the
  kit's slow and fast corners stand in the place of a band; A17's words do not say that it may, and the owner
  has not been asked.
- Between the corners, for a measured device: the measured figure lies between the results at the kit's slow and
  fast corners, at the conditions the measurement states. The ratio of measured to the typical result is
  reported. Each source gives one device: sky130's rows name one die by its label, and SG13G2's files name a
  module and state no die.
- No line: the result and its ratio are reported, and the row says why there is no line.
- A miss will fail the gate of the parcel that builds the member, once that gate is built (parcel R's for
  sixteen of these nineteen, of which SG13G2's two members for a device's threshold have no line to miss; gate
  X's for gf180mcu's wire and plate, if they are built; the nineteenth, that kit's ring, has no line to miss
  either), and the lead decides in the ledger what it shows; what a miss means in each tier is A17's, with the
  exception A17 names. No line here is set or changed after a result of the project's own. Several are written
  knowing a published simulated figure, the maker's own or a third party's. The file names those that the lead
  found in the rows a member rests on and in the rows that stand beside it; the lead looked for no other, and
  nobody has set that list against the reports.

*sky130A.* Three of the kit's own numbers (the ids with a k) and two of measured silicon (with an s). The
measured devices come from the open repository of raw device data for this kit.

| member | what is made | the published figure | conditions: stated, not stated, assumed | line |
|---|---|---|---|---|
| sky-k-idn | one nfet_01v8, W 7 um and L 0.15 um; its drain current at the typical corner | 3.512 mA in the table's MODEL column at TT, row IDSNS15; under the heading EDR 3.510 mA, 3.039 to 3.981 | the table states no bias and no temperature; assumed by the lead: gate and drain at 1.8 V, source and body at 0 V, 27 C | inside 3.039 to 3.981 mA, 13 percent either side of 3.510; the ratio to 3.512 is reported |
| sky-k-idp | one pfet_01v8, W 7 um and L 0.15 um; its drain current at the typical corner | 1.347 mA in the MODEL column at TT, row IDSPS15S; under EDR 1.347 mA, 0.917 to 1.777 | as for the n-device, with gate and drain 1.8 V below the source | inside 0.917 to 1.777 mA in magnitude, 32 percent either side of 1.347; the ratio to 1.347 is reported |
| sky-k-rpoly | one resistor of the kit's generic poly kind; its resistance for each square | 48.2 ohm a square, 42.2 to 55.8, row RSGPVDP, which the table words as poly with NGNIT | no width, current or temperature is stated; the same table gives the electrical width of poly drawn 0.15 um as 0.094 um, so the result turns on the width: the gate's writer fixes the width and the count of squares and writes them down before the run; 27 C assumed | inside 42.2 to 55.8 ohm a square, 12 percent under to 16 percent over; the ratio to 48.2 is reported |
| sky-s-idn | one nfet_01v8, W 1.68 um and L 0.15 um; its drain current at the slow, typical and fast corners | 818.07 uA measured with gate and drain at 1.8 V, source and body at 0 V; 212.12 uA with the drain at 0.1 V; one device, die label 8392_3_4 | temperature, probe, instrument and the count of samples are not stated; 27 C assumed | 818.07 uA lies between the results at the slow and the fast corner; the ratio of measured to the typical result is reported, and so is the figure at 0.1 V |
| sky-s-idp | one pfet_01v8, W 1.68 um and L 0.15 um; its drain current at the slow, typical and fast corners | 291.96 uA in magnitude measured with gate and drain 1.8 V below the source, body at the source; 30.155 uA with the drain 0.1 V below; one device, die label 8397_4_3 | as for the n-device | 291.96 uA lies between the magnitudes of the results at the slow and the fast corner; the ratio of measured to the typical result is reported, and so is the figure at 0.1 V |

*gf180mcuD.* Five of the kit's own numbers and two of measured silicon. The matching member is the maker's own
measurement set beside its own model; the surveyor filed it with the kit's numbers, and it is named here as
measured silicon because its measured points are silicon.

| member | what is made | the published figure | conditions: stated, not stated, assumed | line |
|---|---|---|---|---|
| gf-k-idn | one 3.3 V n-device, W 10 um and L 0.28 um; its drain current for each micron of width at the typical corner | 510 uA/um, 430 to 590, the table's saturation current | stated: drain and gate at 3.3 V in magnitude; no temperature is stated for this row; 25 C assumed by the lead, the temperature another row of the table states | inside 430 to 590 uA/um, 16 percent either side of 510; the ratio to 510 is reported |
| gf-k-idp | one 3.3 V p-device, W 10 um and L 0.28 um; its drain current for each micron of width at the typical corner | 250 uA/um in magnitude, 210 to 290 | as for the n-device, with the signs turned | inside 210 to 290 uA/um in magnitude, 16 percent either side of 250; the ratio to 250 is reported |
| gf-k-rpoly | one resistor of the kit's unsalicided P+ poly, 5 um wide; its resistance for each square | 350 ohm a square, 280 to 420, the table's wide P+ poly, unsalicided | stated: 5 um wide, measured at 100 uA; no temperature is stated; 25 C assumed | inside 280 to 420 ohm a square, 20 percent either side of 350; the ratio to 350 is reported |
| gf-k-wire | a long thin wire of one of Metal 1 to Metal 5, laid out and extracted as gate X's wire check does; its resistance for each square | 90 mohm a square, 76 to 104, for each of Metal 1 to Metal 5 | no width, current or temperature is stated; the gate's writer fixes the layer and the width and writes them down before the run | inside 76 to 104 mohm a square, 16 percent either side of 90; the ratio to 90 is reported |
| gf-k-plate | a plate of Metal 2 over Metal 1, laid out and extracted as gate X's plate check does; its capacitance for each square micron | 0.0394 fF/um2, 0.0337 to 0.0472, the row the file labels M2-M1 | stated: the table is for the 0.18 um back end; no size, frequency or temperature is stated | inside 0.0337 to 0.0472 fF/um2, 14 percent under to 20 percent over; the ratio to 0.0394 is reported |
| gf-s-ring | the ring of section 6's row for parcel X, predicted from its public extracted netlist | a measured fit of the period against the count of stages: 0.240 ns times the count, plus 4.19 ns, over 14 taps of 3 to 161 stages on chip 1, residuals -0.66 to +0.76 ns; a second chip about 2 percent slower | stated: 3.300 V at the core supply, room temperature and not controlled, a scope on a divide-by-8 pad, 8 times the median of 30 single-period readings, 3 runs each; the second chip's readings were taken another way, by its second reader's note | no line here or anywhere: section 6's row for X reports this ring with no pass line, amendment A7 adds none, and this amendment adds nothing to them |
| gf-s-match | a pair of 3.3 V n-devices and a pair of p-devices, each device W 0.44 um and L 0.28 um, so that 1 over the root of W times L is 2.85 for each micron; the spread, one sigma, of the difference of the pair's linear thresholds over a Monte Carlo run | about 25 mV for the n pair and for the p pair, read by eye off the maker's plot of measured and simulated points by two readers; the second gives its reading as good to about 1 mV | stated: the threshold is the gate voltage at a drain current of 0.1 uA times W over L, with the drain at 0.1 V; not stated: the count of samples behind a point; the rows give a point by its 1 over the root of W times L and not by its W and L, and the size above is the lead's choice | inside 20 to 30 mV, 20 percent either side of 25: the lead's assumption, wide because the figure is read off a plot and its sample count is not stated |

*ihp-sg13g2.* Five of the kit's own numbers and two of measured silicon. The measured devices are the maker's
own measurement files.

| member | what is made | the published figure | conditions: stated, not stated, assumed | line |
|---|---|---|---|---|
| sg-k-idn | one low-voltage n-device, W 10 um and L 0.13 um; its drain current for each micron of width at the typical corner | 480 uA/um, 380 to 600, row IDSN013 | stated: drain and gate at 1.2 V, body at 0 V; the page says its measurements are typically made at 27 C, and that its transistor figures must not be used for circuit simulation | inside 380 to 600 uA/um, 21 percent under to 25 percent over; the ratio to 480 is reported |
| sg-k-idp | one low-voltage p-device, W 10 um and L 0.13 um; its drain current for each micron of width at the typical corner | 215 uA/um in magnitude, 170 to 270, row IDSP013 | as for the n-device, with the signs turned | inside 170 to 270 uA/um in magnitude, 21 percent under to 26 percent over; the ratio to 215 is reported |
| sg-k-vtn | the n-device of the row above; its threshold by the page's own method | 0.50 V, 0.43 to 0.55, row VTN10x013 | stated: drain at 0.05 V; the threshold is the gate voltage extrapolated from the point of greatest slope, less half the drain voltage; 27 C | inside 0.43 to 0.55 V, 14 percent under to 10 percent over 0.50, the page's minimum and maximum; the ratio to 0.50 V is reported; the low-voltage devices' own model report gives this device's simulated threshold as 550, 498 and 436 mV at the slow, typical and fast corners, so the typical lies inside the band and the slow at its top; the reason A18 gave for no line rested on the RF devices' reports |
| sg-k-vtp | the p-device of the row above; its threshold by the page's own method | 0.47 V in magnitude, 0.41 to 0.53, row VTP10x013 | as for the n-device, with the signs turned | inside 0.41 to 0.53 V in magnitude, 13 percent either side of 0.47, the page's minimum and maximum; the ratio to 0.47 V is reported; the low-voltage devices' own model report gives this device's simulated threshold as 524, 460 and 411 mV in magnitude at the slow, typical and fast corners, all three inside the band; the reason A18 gave for no line rested on the RF devices' reports |
| sg-k-rppd | one resistor of the kit's unsalicided p-poly, 2 um wide or wider; its resistance for each square | 260 ohm a square, 235 to 285, row RSRPPD | the page's code A.i, whose words neither report gives; the documents advise 2 um or wider for precision; 27 C as the page's general condition | inside 235 to 285 ohm a square, 10 percent either side of 260; the ratio to 260 is reported |
| sg-s-idn | one low-voltage n-device, W 10 um and L 0.13 um; its drain current at the slow, typical and fast corners | 4.427 mA measured with gate and drain at 1.2 V and body at 0 V, which is 442.7 uA/um; 3.946 mA with the drain at 0.6 V; 0.730 mA at 0.05 V; one device, module S540 | stated in the file: 27 C; it names its source-measure channels and no instrument | 4.427 mA lies between the results at the slow and the fast corner; reported: the ratio of measured to the typical result, the other two figures, and the threshold by the page's method against 0.489 V, which two readers worked from the file's 50 mV steps and which is coarse to about 25 mV |
| sg-s-idp | one low-voltage p-device, W 10 um and L 0.13 um; its drain current at the slow, typical and fast corners | 1.932 mA in magnitude measured with gate and drain 1.2 V below the source, which is 193.2 uA/um; 1.587 mA with the drain 0.6 V below; 0.219 mA with it 0.05 V below; one device, module S548 | as for the n-device | 1.932 mA lies between the magnitudes of the results at the slow and the fast corner; reported: the ratio of measured to the typical result, the other two figures, and the threshold by the page's method against 0.439 V in magnitude, worked the same way |

*Not found, by the surveyors' one reading.* The second readers were given rows to read again, not absences to
search for. Each sentence below tells what was not found in what the surveyors read, and no more. The places
that they saw and did not read, where a thing named below could stand, are listed after these sentences.
- Noise and jitter (D15): no measured phase noise, jitter or device noise was read on any of the three kits. On
  gf180mcu one row gives the spread of a ring's frequency read at a pad, which its surveyor says is not a jitter
  figure, and the maker's plots of its models beside hardware, flicker noise among them by their surveyor's
  word, were not read. Of SG13G2's own model reports the two that were read say that no flicker-noise
  measurement had been made on its devices when they were written.
- A comparator's offset: no measured comparator or sense amplifier was found on any kit. Matching has one
  member, on gf180mcu, from its maker's plot. On sky130 and SG13G2 only the models' own mismatch parameters were
  found, and those are not a published figure of a circuit. One paper on gf180mcu gives measured figures of an
  amplifier, its offset among them by the surveyor's row alone; the second reader did not reach a copy it could
  read (S20).
- A ring's stage with its conditions stated: on sky130 the one measured ring in the rows read twice states no
  trim setting, supply or temperature for its measured figure, and the kit's own table of ring delays states
  no library, supply or temperature, so neither is a member. On SG13G2 the one measured circuit found is a
  ring in a repository the project does not read. Item 38 of research/FINDINGS.md holds figures of that ring
  from the earlier surveys, with its report's own words that the result is not yet justified; no set names
  them.
- A measured line driver or output stage and a measured pad capacitance: none was found on any kit. Anything
  measured at 1 GHz or above: no figure was read on any kit. SG13G2's two RF model reports list S-parameter
  measurements of its RF devices; the surveyor read those reports' front matter and tables and not their
  plots, and gives no figure from them. By the surveyors' word the libraries' own pad figures for sky130 and
  SG13G2 stand in items 32 to 35 of research/FINDINGS.md from the earlier surveys; they were not read again.

*Seen and not read.* From that reader's table, each item read by the lead at the report it cites. It is one
reader's table of seven reports, with no error planted to measure it; the reader opened no source, so it tells
where something was left unread and not what stands there. None of these places had been read again when this
list was made. A sixth survey has read in most of them since, one surveyor a kit and no second reader; its
reports are in the lead's ledger, and nothing of them is in this tree.
- sky130A: a public dataset of NIST's, of measurements of this kit's test tiles at low temperature, whose README
  says that it holds ring oscillators of standard cells and some measurements at room temperature. Its page and
  README were read and its archives were not fetched (RS1).
- sky130A: in the repository of measured device data that this kit's two measured members come from, one
  n-device's file and one p-device's were read. The other devices' files, its notebooks and the documents of its
  test tile's pads were not (RS1).
- sky130A: a paper of NIST's on the noise of a ring oscillator, of which the page was read and the paper was
  not, in a process that the page does not name; a paper on measured analog cells, read no further than its
  abstract because the copy carries a licensed-download mark; and a shuttle chip's project of which a search
  summary gives a ring's measured frequency beside a simulated one, which the surveyor of another kit saw and
  nobody read (RS1, RS3).
- gf180mcuD: the plots of the maker's document that set its models beside hardware for each 3.3 V and 6 V
  device, and its mismatch plots for the 6 V devices and the bipolar devices (RS2).
- gf180mcuD: of the measured ring's own project, a one-page report, a figure, the extracted netlist and a file
  of statistics. A comment in its testbench that guesses one tap's frequency was read by the surveyor alone
  (RS2, RR2).
- gf180mcuD: 84 pages of shuttle projects were fetched by a script that scanned their feedback sections, and
  were not read through (RS2).
- ihp-sg13g2: of the maker's model reports the two on RF devices were read, by the surveyor and by the second
  reader, and no other. The two on the low-voltage devices, which the issue behind row S3 names, were larger
  than the readers' tool takes (RS3, RR3).
- ihp-sg13g2: the specification was read as pages and not in its PDF form (RS3). The second reader's rows for
  two members, the p-device's current and its threshold, give as the place read the build of the page that its
  address calls latest, and the file names the build that its address calls main, by that build's revision;
  that reader also read cells of the main build's tables by a script, and its rows do not say that these two
  were among them (RR3).
- ihp-sg13g2: the second reader, which did not search for what the surveyor said it had not found, remarks that
  the specification's page of measurement conditions lists a matching coefficient of the MOS devices (RR3).
- ihp-sg13g2: the folders of measured data other than the MOS devices', and the documents of the test
  structures, were listed and not opened (RS3).
- ihp-sg13g2: two ring projects on a shuttle chip, whose pages state no measurement and whose results are said
  to be in a sheet that the reader could not read; a repository of the maker's that gathers designs sent for
  manufacture, none of which was opened; and papers on bipolar rings and on other circuits, seen in search
  summaries only (RS3).
- One surveyor wrote that it recalls, with no source, papers of the maker's with gate delays of CMOS ring
  oscillators and with measured device noise and mismatch, and that it did not find them (RS3).

That reader's table has 66 rows; it stands in the reader's report in the lead's ledger, later than the last
entry of the ledger's public copy. It marks 27 as bearing on what this amendment says and not told by it. The
twelve items above, with the amplifier and the RF devices' measurements in the sentences before them, tell of 23
of those; the four others the reader gives as of little weight (its rows U03, U05, U06 and U34), and the lead
has not read those at the reports. It marks twelve more as told only by a sentence about a class of things,
seven of them by the first words of the paragraph on what was not found and five by other sentences of this
amendment or of the findings file; ten as told already; and seventeen as bearing on nothing here. The lead means
to have the places most likely to hold a figure for a set (the dataset, the low-voltage model reports, the plots
of models beside hardware, the shuttle chips' rings) read by a further survey before parcel R's gate is written;
a member may come of that only by a later amendment.

*Read twice and not named in this first set.* Every numbered row that was read twice is a member's row, or
stands beside a member as what was known of a simulation, or is in this list by its id. The script that wrote
this amendment holds the lists to the rows' ids; no test does.
- sky130A, rows of RS1 that RR1 read again: the measured ring and the table's ring delays told of above (S1, S2,
  K5, K6, K7, K8, K9); the thresholds of its tables, where no method of extraction is stated and, for the short
  n-device, the table's own model figure lies below its band (K3, K4); its other resistors and the resistors'
  temperature coefficients (K11, K12, K19); its capacitors and its interlayer, oxide, overlap and junction
  capacitances (K13, K14, K15, K18); its models' mismatch and noise parameters (K16, K17); what its pads' guide
  says of their limits (K20); measurements of a memory test chip (S8, S9, S10); a paper's measured devices at 77
  K and 300 K, given as a fitted model's error and not as figures (S12).
- gf180mcuD, rows of RS2 that RR2 read again: the other taps and tests of the ring's own project (S2, S4, S6);
  other rings and oscillators on shuttle chips (S7, S8, S9, S10, S11); a voltage reference, a buffer, a
  capacitor, two converters, a timer, a gate and digital designs on shuttle chips, each of which needs its
  designer's own circuit (S12, S13, S14, S15, S16, S17, S18, S19); one paper's converter and amplifiers, which
  the second reader did not reach (S20); its thresholds, off current and 5 V devices (K1, K2, K5, K6, K7); its
  gate oxide capacitance, its capacitor, its high-resistance poly, and its resistors' temperature coefficients
  and matching (K8, K11, K13, K14, K21); an inverter's figures in its library's timing file and databook, and
  the library's corners (K15, K16, K17); its pads' protection target and delay (K18, K19).
- ihp-sg13g2, rows of RS3 that RR3 read again: a third party's reading of the p-device's file (S3); a measured
  oxide capacitor and a measured junction (S5, S6); its long-channel threshold (K3); its Miller and junction
  capacitances (K6, K7), and its oxide thickness, where the second reader found the surveyor's row not the
  source's (K8); its other two resistors (K9, K11); its metals' sheet resistances, its capacitor and its
  metal-to-metal capacitances (K12, K13, K14, K15); two more tables of the maker's model reports (K19, K20); its
  pads' simulated drive currents and their timing file (K21, K22, K23); its models' statistics (K24). Rows K16,
  K17 and K18 stand beside members above as what was known of a simulation.

*Who builds them, and when.* Sixteen of the nineteen, the devices, the resistors and the matching pairs, are
built by a parcel of its own, called R here. It owns a directory of its own, its gate is written first from the
file, and it uses the lead's simulation harness under `sim/`, which gate A uses. The other three, gf180mcu's
wire, plate and ring, are gate X's kind of check. The ring is X's already. The wire and the plate are built only
if an extractor is run on gf180mcu: section 6 asks that of SG13G2 and sky130 alone, and this amendment does not
widen that row. R stands after A16's parcel, beside A, D and X; the lead knows of nothing in them that it needs.
The registry reserved no letter for it when this was written; parcel R has stood in it since its gate was registered
on 2026-12-13 (the README's "A whole run in parts"), and its entry in `gates/parcels.json` names the gate
`reference/gate/` and the work `reference/generator.py`. For an inverter's delay nothing is added: by the recorded
output of gate A's own control tool, its chain of inverters is already set against each kit's timing file at three
corners. sky130A's chain is held there to a line of 15 percent; SG13G2's chain is reported, and that kit is held to
the same line at the points of its timing table instead; gf180mcuD's is reported with no line. That is the gate's
tool and its recorded output, not parcel A's own work. That work, `tools/profile/liberty.py`, did not exist when
this was written; it has stood in the tree since parcels M, A and D were merged on 2026-12-16 (commit e5b0dc6), and
the one command runs gate A on it (the README's "A whole run in parts").

*What a pass of these sets will not show.* What A17 lists. And: that the lead's assumed conditions are the
source's, where the source states none (among them sky130's bias and temperature, gf180mcu's temperature, and
each size the lead chose); what the heading EDR and the word NGNIT stand for in sky130's tables, which nothing
read says; anything of a kit's spread, from one measured device of each kind; anything of jitter, noise, a
comparator's offset, a driver, a pad or a circuit at 1 GHz or above, for which no set has a member; anything, by
a line, of a threshold on any kit, of a capacitance or a wire's resistance on sky130 and SG13G2, or of a ring's
stage: rows of these were read twice, and no member has a line for them (the list above says which rows). A pass
of a between-corners line shows little more than that the project's simulation gives the published model's
corners back: for each of the four, the lead knew before the line was written that the measured figure lies
between the published corners. Nothing on this text's way out holds a figure to its source: the one command runs
the checks named above, the tools that rewrite the history for the public repository look for names, and the
host only renders. The file gives a source by its place; only SG13G2's specification page is given with a
revision, and no source with a licence. Parcel R's gate, registered on 2026-12-13, holds by their hashes the kits'
model files that its simulations read, and gives for each member the revision of its source as the lead's table
records it, with notes where that is not known (no reader recorded a commit); nothing compares a source today with
what was read (`reference/gate/README.md`, "Revisions (property 12)").

*Mended with it.* A17 said of the repository that one surveyor fetched that no figure of it stands in the tree.
Item 38 of `research/FINDINGS.md` has held figures of that ring since the earlier surveys. A17's sentence now
says what is so: no figure that the surveyor read there is used or stands in its report, and item 38 stands as
it did.

*Not done by this amendment.* No member is built or simulated. Parts of items 36, 38 and 40 of
`research/FINDINGS.md` are contradicted by rows read twice; they are not mended here, and their correction is a
commit of its own. The owner's two questions under A17 stand. A later amendment may add a member to a set, take
one out or change a line; a line changed after a result is named as such, as A17 says. The lead asked him
whether the ring's report in the repository the project does not read may be read for its figures, and he has
answered; the amendment after this one tells of it. Until that amendment SG13G2 has no measured circuit in its
set.

**A19. The measured ring on SG13G2: its report read on the owner's word, and the ring of 13 stages named in that
kit's set with no line.** *Adds nothing to a row of section 6. Adds one member to the set A18 names for SG13G2.
Changes no pass line and no gate.* This amendment was written on 2026-12-12 by the lead. No verifier had read it
when it was written, and no whole run of the one command had been made on a tree that holds it. A verifier then
read it the same day, with the mends of A16 to A18 and of the findings file, on a copy with planted errors, and
would not have let it be merged as it stood. Of the seven errors planted it named six; the one it missed was a
clause taken out of this amendment's account of what the surveyor did not read. Its findings are mended in this
text or, where the lead's ledger says so of one, passed over, and no verifier had read those mends when they
were made. Four things that reading does not show. The verifier opened no source: it held the texts to the
surveyors' and the second readers' reports, in the parts of them it cites, and to the lead's copy of the owner's
messages. A place the verifier did not name is not shown sound by it. Where a mend changed a sentence, nobody
has checked that every other place that tells the same thing was changed with it, beyond the places this
amendment and item 38 of the findings file name. And nobody has checked that no mend took a true clause out,
beyond that one reading. This amendment and the findings file's corrections were written on two branches, and
the merge that joined them checks nothing: that verifier was the first to read the two against each other, and
found them to disagree on where the ring's figures are still called read once and on whether the project had
read the report before; both are mended here. The owner has not read it. His answer below allows a reading. He
was not asked whether the ring should be a member of a set: that it is one, and with no line, is the lead's
decision and his to overrule.

*The owner's words.* One message of 2026-12-12, quoted whole, as he wrote it. The lead's ledger records it at
the entry of 09:03:09, which is later than the last entry of the ledger's public copy. The lead had asked him
whether a reader may open the report in the repository of this ring, which is under GPL-3.0 and which the lead
had barred to the third survey, to read its figures, copying no file; the two answers offered were "Yes, read
only" and "Keep it barred". The report was not new to the project: item 38 of research/FINDINGS.md has held
figures of this ring since the plan phase, read then from this same report. His answer:

> Yes it may

*The lead's reading of it* (the lead's; his to overrule). What is allowed is what was asked and no more: a
reader may open the report and read its figures. No file of that repository is saved anywhere: what is fetched
goes through a pipe to the screen, and what a reader read stays in the record of its work on the owner's
machine. A figure, its unit, where it stands and a short phrase may enter this tree; no table whole, no
paragraph, no image. The report's own tables of numbers and logs of its measurement lie in a folder below the
report's; they were read for their figures on the lead's ruling, which he was told of. Not allowed: the design's
own files (netlists, layouts, code, scripts, and the folder of the report's simulation files), a mirror or a
fork of the repository, and any use of its code or layout by the generator. The answer does not make the ring a
member.

*What was read, and by whom.* A fourth survey, of this one report. One surveyor read its contents page, eight of
its chapters whole and six text files of its data folder, and set down 56 rows and a list of what the report
does not state for its measured figures (RS4). One chapter, on another fault of the chip, was only searched for
words about the rings; the report's PDF and its source file were not read. Nor were its pictures and plots:
neither reader fetched an image. One of them, by its caption as the surveyor gives it, plots the extracted ring
of 13 stages against its supply with the measured frequency, and the surveyor found its points nowhere in the
text. Of the logs of the five runs the surveyor read one whole; the second reader read the same one whole, parts
of two others, and searched four. By the surveyor's list alone the report points to a fuller report of the
rings' measurement in another repository (github.com/ckdur/RISCVConsole); nobody has opened it and the owner was
not asked about it, so what this amendment calls not stated is not stated in the report that was read. The lead
found these three things missing here only after a verifier's reading, by setting the surveyor's own table of
what it left unread against this paragraph. The same was not done then for the reports of the first three
surveyors and of their second readers, on which A18's members rest. One reader of the lead's has done it since
for all seven of them, with no error planted to measure it, and A18's paragraphs on what was not found and on
what was seen and not read tell what it found. A second reader was then given 53 of the rows and the 12 lines of
that list, with four changes made by the lead among them and a key written and hashed first, and read each at
the report (RR4); the three rows it was not given are of other things on the chip. It named all four changes. By
the lead's count of its table it found 57 of the 65 the same, 3 different and 5 partly so; its own count says 55
the same, which its table does not bear out. Four rows were not the same without a change of the lead's (S3,
S26, S27, S50): no sentence of this amendment rests on them, and the lead did not go back to the report for
them. Where that reader says a thing is not stated, it read five chapters by line or by search and four by
search only, and says so. Its brief asked it to write its own list of what the report does not state before it
opened the claims; by its transcript it read the report first, and it wrote that list down nowhere before its
report. By their transcripts and by the lead's listing of their folders neither reader saved a file of the
repository; the lead has not read their two short filter scripts line by line. Both reports are in the lead's
ledger, later than the last entry of the ledger's public copy. Nobody has read the design's files, and on the
owner's terms nobody may.

*The member.* One row more for ihp-sg13g2, in the form of A18's tables and held to the file by the same checks.
With it that kit's set has five of the kit's own numbers and three of measured silicon, and the three sets have
twenty members, seventeen of them parcel R's to build.

| member | what is made | the published figure | conditions: stated, not stated, assumed | line |
|---|---|---|---|---|
| sg-s-ring | a ring of 13 inverting stages of low-voltage devices at L 0.45 um, each stage a p-device of width 4 x 3.4 um and an n-device of 4 x 1.3 um as the report writes the widths (the rows read do not say whether as fingers), made from the report's words and from no file of the design; its frequency at the slow, typical and fast corners, with no wiring, no pad and none of the measured ring's three special stages | 130.8 MHz measured at the ring, which is the pad's 4.088 MHz times the divider's 32, this ring running alone; 4.0 percent lower while the chip's other ring runs; a spread of 1.24 percent over 132 restarts | stated: the ring's supply from a 1.2 V regulator on the board, room temperature with no number, a gate of 1 s for the pad's figure; not stated in the report, nor in the fuller report read since: the supply as measured at the chip, how many chips, which runs the table's figures were formed from; not stated in the report: the load of an ordinary stage; by the fuller report's figure, which draws N-3 ordinary stages for a ring of N, the three special stages are among the thirteen | no line: the report itself calls this result not yet justified, it gives no reading of the supply at the chip, and the ring made here is the report's stage by its words and not the measured ring; reported: the result at the three corners and its ratio to the measured 130.8 MHz, beside the report's own simulated 223.9 MHz (schematic with the pad) and 188.8 MHz (extracted, typical) |

*Why a member, and why no line.* Its report is the one report of a measured circuit on this kit that any survey
found, and the owner allowed it to be read. A line between the corners would fail on the report's own figures:
the measured 130.8 MHz lies below its extracted ring's slow corner, 169.3 MHz. A line drawn wide enough to pass
would be drawn knowing the result. The report does not claim to understand the result: it names three candidate
causes and says none is measured, and a reading of the supply with a multimeter at the board's jumpers is among
the measurements it says are still to make. So the ring is reported and decides nothing, as A18's ring on
gf180mcu is. What is reported is worth having all the same: with A18's two measured devices of this kit it sets
beside each other how far a device and how far a circuit of the same kit lie from their models.

*What is made is not the measured ring.* Parcel R makes a ring of thirteen stages from the stage the report
gives in words, and simulates it without wiring. By the rows read, the measured ring has three special stages
(one opens and closes the ring, one is a stage under test with a header and a footer of its own whose output
also goes to a pad through about 587 ohm, one has a header), a divider by 32 and an output pad, in a macro of
the authors' own layout. None of that is made here, and none of it may be taken from the design's files. So the
ratio that is reported mixes three things that this member cannot tell apart: how far the kit's models are from
this chip, what the wiring and the special stages cost, and how the measurement's unstated conditions stood. The
report's own two simulated figures are reported beside it for that reason. By the lead's judgement the schematic
figure is the nearer of the two to what is made here, which has no wiring; but that figure is with the pad,
which is not made, and the 242.6 MHz that the report's data table gives in the row whose column named pad holds
0 may be nearer still, if that column means what its name suggests; the report's text does not explain it.

*Read twice and not named.* Held to the file word for word, as A18's lists are.
- ihp-sg13g2, rows of RS4 that RR4 read again: the same chip's ring of 101 stages, measured at 135.4 MHz where
  its extracted netlist gives 27.7 MHz, which the report calls an open anomaly (S16, S18, S31, S33, S45, S46);
  and 35 rows on the chip, its cells, the 13-stage ring's other measurements and the report's simulations and
  doubts (S1 to S7, S12 to S14, S20, S22 to S29, S34 to S38, S40 to S42, S44, S47 to S53), four of which the
  second reader found partly not the source's (S3, S26, S27, S50). Row S39 stands beside the member above as
  what was known of a simulation.

*Found since, where A18 says nothing was found.* Held to the file word for word. A18's own sentence on a ring's
stage stands in A18, changed since it was written only in its words on sky130's ring, and is no longer true of
SG13G2; the file holds this one in its place.
- A ring's stage with its conditions stated: on sky130 the one measured ring in the rows read twice states no
  trim setting, supply or temperature for its measured figure, and the kit's own table of ring delays states
  no library, supply or temperature, so neither is a member. On SG13G2 the measured rings found are two on one
  chip, of 13 and of 101 stages, in one report read on the owner's word; it gives no reading of the supply at
  the chip and no temperature as a number, and A19 names the ring of 13 stages as a member with no line.

*What a pass of SG13G2's set will not show.* Anything of this ring: it has no line, and a set passes without it.
That the ring made here is the measured one. What the supply at the chip, the temperature or the count of chips
was. Whose the gap is. And all that A17 and A18 list.

*Changed with it.* `spec/reference.json` holds the member and the two sentences above, and its account names
this amendment. The three checks of the plan's test that hold that file now read A18 and A19 together: one row
for each member in one of the two, each listed sentence once in the two. They are still not counted among the
fourteen; no other test names the file and no gate's code does. After a verifier's finding the first of the
three also holds that a member with a line has words that do not begin "no line" and that hold the word of the
line's kind; it still does not hold that the words say what the line's numbers mean. A18's own sentences are not
changed. Three of them are out of date with this amendment and stand as written: its counts of members (nineteen
in all, two of measured silicon on SG13G2, sixteen for parcel R); its sentence that the one measured circuit
found on SG13G2 is in a repository the project does not read and that no set names its figures; and its words
that no source is given with a licence, which this member's source is. Its words that, until this amendment,
SG13G2 has no measured circuit in its set are true as written.

*Not done by this amendment.* Nothing is built or simulated. A row of amendment A7 that cites D13,
`spec/budget.py` in two places and `spec/targets.json` in the two written from them still say that this ring's
figures were read once; section 2 still says that three rings have been measured, and `research/plan_numbers.py`
labels them so. None of these is changed here: they are a later seam's. Item 38 of the findings file lists the
same places, and neither list is offered as complete. `research/FINDINGS.md` is corrected in a commit of its
own, as A18 says. Rows S54 to S56 of the survey, on the chip's converter, its serial port and its pads, went to
no second reader and are used nowhere.

**A20. The fuller report of that ring's measurement, read on the owner's second word: what it adds to A19's
member and what it leaves unstated.** *Adds nothing to a row of section 6. Adds no member and sets no line.
Changes one cell of A19's row for its member, and that member's conditions, source, rows read and known figures
in the file. Changes no pass line, no gate and no check.* This amendment was written on 2026-12-12 by the lead.
No verifier had read it when it was written, and no whole run of the one command had been made on a tree that
holds it. A verifier read it afterwards on a copy with errors planted (WA20); five places of it and one string
of the file were mended after its reading, and no verifier has read those mends. The owner has not read it. His
answer below allows a reading; what is made of that reading here is the lead's, and his to overrule.

*The owner's words.* One message of 2026-12-12, quoted whole, as he wrote it. The lead's ledger records it at
the entry of 11:53:56, which is later than the last entry of the ledger's public copy. A19 says that the report
it read points to a fuller report of the rings' measurement in another repository
(github.com/ckdur/RISCVConsole) and that nobody had opened it. The lead asked him whether a reader may open that
fuller report, for figures only and copying no file; the two answers offered were "Yes, read only" and "Leave
it". His answer:

> Yes, read only

*The lead's reading of it* (the lead's; his to overrule). The terms are those of his first answer: a reader may
open that report and read its figures, no file of the repository is saved anywhere, and a figure, its unit,
where it stands and a short phrase may enter this tree. The report was not where the fourth survey's row had
placed it: the folder of the measurement's results holds no report. Its text stands in a folder beside that one.
The lead ruled that this text is the report his answer allows, with the tables and logs of the results folder as
for the first report, and told him. Read on that ruling: the three text files of the report's folder, the eleven
files of the results folder, the repository's page, the first lines of its licence file, listings of those two
folders, and the list of commits of the results folder. The surveyor also listed, once and by its names only,
the folder that the results folder stands in; the lead's brief allowed that listing only if the results folder
was not at its believed place, and it was there. Not allowed and not read: the build file and the script that
stand in the report's folder, any picture, plot or PDF, any code, netlist or simulation file, anything else of
the repository, a mirror or a fork. The other places the first report points to are not covered by his answer,
and nobody has opened them. The answer makes nothing a member and sets no line.

*What was read, and by whom.* A fifth survey. One surveyor read the eleven files of the results folder and then
the three files of the text, and set down 111 rows on them, three rows on the repository and its licence, a
paragraph on where the report is published, and for each of the two folders a list of nine conditions with what
the source states of each (RS5, two reports). Two second readers were then given all of that, one the folder's
64 rows and lines and one the text's 69, each with four changes made by the lead among them and a key written
and hashed first, and read each at the source (RR5a, RR5b). By the order of its calls each wrote its own list of
what the source states before it opened the rows. Each named its four changes. Their own counts of their
verdicts do not add up, and both say so; by the lead's count of their tables RR5a found 50 of its 64 the same, 3
different, 8 partly so and 3 not at the source, and RR5b found 55 of its 69 the same, 5 different, 3 partly so,
5 not at the source and one that it did not read, a row on three plots that are not in the repository. Of the
eight found different, seven are changes of the lead's; the lead's eighth change is among those found partly so;
the one difference that is the surveyor's own is the file in which two sections of the text stand. The rows not
at the source are rows that themselves say a thing was not found. This amendment rests on rows that the second
reading found the same, on rows that the lead had changed and for which the second reader gave the source's own
value, which is the surveyor's, and for the licence on one row found partly so, as it says there. What no second
reader read: the build file and the script of the report's folder, any picture, plot or PDF, and anything else
of the repository. RR5b did not read one of the five runs' logs or the log of the programming tool. RR5a covered
296 lines of one log by a script alone, read three lines of the licence file, and read of the repository's page
only what a search for six words showed. Each searched for the words its report lists and for no others. By
their transcripts and by the lead's listing of their folders no reader of the three saved a file of the
repository; the lead has not read their short filter scripts line by line. The four reports are in the lead's
ledger, later than the last entry of the ledger's public copy.

*What the fuller report is.* Its text is a form. The measured figures of the two rings are names in it, filled
in from the results folder when the report is built, and no built report, table or plot stands in the listings
that were read; the rest of the repository was listed by nobody. So those figures stand as numbers only in the
folder's README, its tables and its logs. The text does not say where a built report is published, and the first
report's pointer to a file of it is borne out by nothing that was read. The repository's licence file begins
"MIT License", by the surveyor and by the three lines one second reader read; that is recorded and not judged,
and no file of the repository is in this tree.

*What it leaves unstated.* The four things that A19 gives as not stated for the measured figure are not stated
in the fuller report's text or in its results folder either, by the surveyor and by both second readers: the
supply as measured at the chip, the temperature as a number, how many chips were measured, and which runs the
table's two figures were formed from. The text itself lists a reading of the supply with a multimeter at the
board's jumpers among its next steps, and its "some 40 mV lost in the supply path" while the other ring runs is
its estimate and no reading. By the arithmetic of all three readers the table's 130.8 and 135.4 MHz are the
means of the readings of each ring alone in three of the five runs; no source says so. So the member still has
no stated supply at the chip, no temperature and no count of chips, and A19's reasons for no line stand. The
first of them is the first report's alone: neither the fuller report's text nor its results folder calls the
result not yet justified, by the surveyor and by the second reader of each, who searched for the words. The
count of 132 restarts in the member's figure stands in the folder's README as in the first report; neither
second reader rebuilt it from the logs it read.

*What it adds.*
- The three special stages are among the stages counted. The text says that three stages are special, and its
  figure of the ring draws N-3 ordinary inverters for a ring of N, with N 13 or 101. So by that figure the
  measured ring of 13 has ten ordinary stages and three special ones; no sentence of the text says so in words.
- The stage's devices are as the first report gives them, and the text does not say whether the four in each
  width are fingers.
- The report's simulations were made with ngspice-47 and the kit's PSP103 models on schematic netlists. Its
  extraction was made with KLayout-PEX in its 2.5D mode, with coupling capacitance and with no resistance.
- The text gives the ring's frequency as moving "about 12 percent per 100 mV" of supply and, by one second
  reader's remark, does not say whether that is simulated or measured. The folder's README says that the
  extracted ring would run at the measured frequency "with about 0.97 V". Neither is a measurement of the
  supply.
- The instrument is a counter in the board's FPGA with a gate of 1 s, and the pad carries the ring's frequency
  divided by 32.
- The measurement is dated 2026-10-29 in the folder's README and in its file of versions, and nowhere in the
  text.

One thing the source says against itself: the folder's README says that one control bit of the ring has no
effect, and the log beside it gives 392706 against 417320 edges in 100 ms for the ring of 13 with that bit
changed. Setting the two side by side is the readers' doing and not the source's. This amendment takes no figure
from that sentence of the README.

*The member.* It stays as A19 names it: a ring of thirteen like stages made from the report's words, reported
with no line. Its row is changed in one cell, the conditions, which now says that the fuller report leaves the
same three things unstated and that the three special stages are among the thirteen. The second check of the
plan's test holds that row to the file, so the row is changed where it stands, in A19. What is made is not
changed. By the figure above the measured ring has ten such stages and three special ones, so the ring made here
differs from it in three stages as well as in wiring, divider and pad; A19's paragraph on that stands.

*What A19 says that is out of date.* A19's sentences are not changed, but for that cell. One is out of date with
this amendment and stands as written: that nobody has opened the fuller report and that the owner was not asked
about it. What A19 calls not stated can now be said of both reports, for the four things named above and for no
others.

*What this amendment does not show.* That a built report, which nobody here has seen, says no more than its text
and its results folder. That the tables and logs of this results folder are the same files as those of the first
report's data folder: nobody has set the one against the other. That the source is right where three readers
agree on what it says. Which revision of the text was read, beyond the branch's name and the time of each
reading; the results folder's list of commits shows one, c32ae7a. What the pictures and plots show. And all that
A17 to A19 list.

*Changed with it.* `spec/reference.json`: the member's conditions, its source, the rows it gives as read, and
one clause more of what was known of a simulation, since the results folder holds further simulated figures of
this ring over corners, supply and temperature. The file's account of itself names this amendment. The plan's
test is not changed: its first check of the file still asks two entries of rows read, one that begins with a
surveyor's report and one that begins with a second reader's, and each of this member's two now goes on to the
fifth survey's. `research/FINDINGS.md`: item 38's sentence that the fuller report was opened by nobody now tells
of this reading, and the file's last section names the fifth survey. That file was changed in this amendment's
commit and not in a commit of its own, as A18 and A19 have it for their corrections. README.md: its passage on
the sets names this amendment.

*Not done by this amendment.* Nothing is built or simulated. No figure of the fuller report or of its results
folder is given a line or used as a target. The file's list of rows read twice and not named is not extended:
the fifth survey's other rows are further figures of the same measurement of the same two rings, the report's
simulations and its doubts, and they are in the readers' reports in the lead's ledger. The places that A19 lists
as still saying that this ring's figures were read once are not changed.

**A21. The sixth survey: lines for SG13G2's two thresholds, the reports behind two of its currents named, and two
measured devices on gf180mcuD.** *Adds nothing to a row of section 6. Adds two members to the set A18 names for
gf180mcuD. Gives SG13G2's two members for a device's threshold a line each, which changes one cell of each of
their rows in A18. Changes what the file says was known before a result for SG13G2's two members for a device's
current. Changes no other line, no gate and no check of the one command.* This amendment was written on 2026-12-12
by a writer under the lead's brief, but for its sentence below on the lead's key, which the lead rewrote. No
verifier had read it when it was written, and no whole run of the one command had been made on a tree that holds
it. A verifier read it afterwards on a copy with errors planted (WA21); seven places of it, this one among them,
one string of the file and the note of 2026-12-12 in `research/FINDINGS.md` were mended by the lead after its
reading, and no verifier has read those mends. The branch it stands on had not been merged. The tree it is built
on, commit 21982b4, was itself under its whole run and not merged when this was written. The owner has not read it
and has decided nothing in it: the decisions are the lead's, and his to overrule. It was written before any member
of a reference set had been simulated by anybody in this project.

*What it rests on.* A18 says that the lead means to have the places most likely to hold a figure for a set read by
a further survey before parcel R's gate is written. This is that survey, the sixth. Three surveyors, one for each
kit, read the places that the third survey saw and did not read (RS6a for sky130A, RS6b for gf180mcuD, RS6c for
ihp-sg13g2). Three second readers, one for each kit, then read the surveyors' rows again at their sources (RR6a,
RR6b, RR6c). Each was given its rows with four changes made by the lead among them, and the lead's key to the
twelve changes was written first. Counted by a script over the rows of the readers' tables: RR6a found 16 of its
33 rows the same, 2 different and 15 partly so; RR6b found 31 of its 44 the same, 3 different and 10 partly so,
and found different a line above one of the tables it was given; RR6c found 27 of its 46 the same, 3 different and
16 partly so. Not every row went to a second reader. These did not: RS6a's S1 to S4, the dataset's ring
frequencies that the surveyor's script took from waveforms; RS6b's S1 to S8, its readings by eye of the maker's
plots of models beside hardware, its S24 and S26 to S29, and its table of shuttle projects; and RS6c's S11 to S14,
K9 and its places c2, c3 and c6. No member rests on those, and where a sentence below tells of one it says that it
went to no second reader. A figure used here is the surveyor's, in the surveyor's report, and its second reader
found it the same at the source; where that reader's verdict on a member's row is not that the row is the same,
the file says why beside the row. The six reports are in the lead's ledger, later than the last entry of the
ledger's public copy. Nobody has read a source a third time. The lead's key records that the lead looked, in the
surveyor's fetched copy of the source, at ten of the twelve places it changed, and no more; of the eleventh, a
temperature that the changed line says is stated beside a table, it records the lead's search of the text of the
table's page in each of two reports, which found none; of the twelfth, a current that the surveyor's script took
from a data file, it says that the lead had not redone the figure.

*SG13G2's two thresholds.* A18 gives sg-k-vtn and sg-k-vtp no line, because the maker's own model report gives a
simulated threshold at the edge of the page's band or outside it. The rows that reason rests on, K17 and K18 of
the third survey's second part, are of the model reports for the RF devices. The sixth survey read the model
reports for the low-voltage devices themselves (RS6c, its place c1). Their table of target against simulated
values gives, for the device 10 um by 0.13 um, at the slow, typical and fast corners (RS6c K1 and K5):
- the n-device: a simulated threshold of 550, 498 and 436 mV, against targets of 550, 500 and 440; a simulated
  current for each width of 382, 479 and 581, against targets of 380, 480 and 580;
- the p-device: a simulated threshold of -524, -460 and -411 mV, against targets of -520, -460 and -410; a
  simulated current for each width of -161, -203 and -261, against targets of -160, -205 and -260.

The surveyor's line above that table says that the unit of the current is not shown, and that the page states no
corner conditions, supply or temperature. The second reader read every figure above the same at the source (RR6c
K1 and K5). It marks both rows partly so for one reason alone: the line above the table, as it was given to it,
said that a temperature of 25 C stands beside the table, which was the lead's planted change, and the reader found
no temperature in that page's text. It viewed no page as a picture, so a label in the page's image is neither
found nor ruled out, by its own words.

So the simulated threshold at the typical corner lies inside the page's band for each member: 0.498 V inside 0.43
to 0.55, and 0.460 V in magnitude inside 0.41 to 0.53. Each member now has a line of the kind inside, with the
band its row of A18 already gave, the page's minimum and maximum. The second check of the plan's test holds A18's
rows to the file, so the line cell of each of the two rows is changed where it stands, in A18; its other cells are
not. The n-device's slow figure, 550 mV, stands at the top of its band. The rows do not say by what method the
report takes its threshold, at what drain voltage or at what temperature. The page's own method, which the
members' conditions give, is the gate voltage extrapolated from the point of greatest slope less half the drain
voltage, at a drain of 0.05 V. That the report's threshold and the page's are the same quantity is not shown.

The two sets of reports disagree. For the same device the RF reports give a simulated typical threshold of 430 mV
and 358 mV in magnitude and a current of 488 and 232 (RS3 K17, K18; RR3); the low-voltage reports give 498 and 460
mV and 479 and 203. By the surveyor, both sets carry the same title date and model version (RS6c, its notes on
where an earlier report is out of date). Nobody here knows why their simulated columns differ. The sixth survey's
surveyor did not read the RF reports again, and its second reader did not read them (RR6c N11, and its list of
what it did not read). The low-voltage reports' typical currents, 479 and 203, agree with the issue's run that the
file already gives beside the two current members, 479 and 203.1 uA/um (RS3 K16; RR3 K16: SAME); that is not shown
to be the kit's present model either.

*SG13G2's two currents.* For sg-k-idn and sg-k-idp the file's words of what was known before a result said that
"the maker's own model report gives" 488 and 232 uA/um. Those figures are of the RF devices' reports, and the
words now say so. They add the low-voltage reports' simulated currents at the three corners given above, with the
rows read. No line is changed. The same words, of the maker's own model report and its 488 and 232, stand under
sg-s-idn and sg-s-idp and are not changed here.

*gf180mcuD: the maker's own measured currents.* The maker's document for this kit sets, in its section 2.5, a
column that it heads Measurement beside its specification for typical devices (RS6b, its table K). For the 3.3 V
n-device and p-device, W 10 um and L 0.28 um, that column gives a current for each micron of width of 508 uA/um
and 254.1 uA/um in magnitude, beside the specification's typical 510 and 250 (RS6b K22, K23). These are the
devices of gf-k-idn and gf-k-idp: the same kind, width and length, and the specification's typical figures are the
ones those members carry (RS2 K3, K4; RR2 K3, K4: SAME). The second reader read both rows the same (RR6b K22,
K23). It also found the line above the table changed: it had been given a sentence that the column is the median
of several dice, the lead's planted change, and it said that the source states this only for its noise
measurement, and that no instrument or count of dice is stated for these figures.

The maker's document says how its models were made. As the surveyor quotes it, the "models were fitted to the
hardware first, and then re-centered to match the EP specification nominal target" (RS6b K29). So the model's
typical result is expected at the specification's figures, 510 and 250, and not at the measured 508 and 254.1.
That sentence was read by the surveyor alone. In the second reader's copy of the row it had been replaced by other
words of the same paragraph, the lead's planted change, and the reader marked the row the same without finding it.

Two members are added, of the tier silicon, built by parcel R. Each makes the kit member's device and reports its
current at the slow, typical and fast corners. The line is between the corners, with the measured figure. The
specification's slow and fast figures for the n-device, 430 and 590 uA/um, stand in the same row as the measured
figure (RS6b K22); the row for the p-device gives none (RS6b K23), and the specification's table that gf-k-idp
rests on gives 210 and 290 in magnitude (RS2 K4); the rows do not say whether that table and section 2.5 are one
document. The measured figures lie between them, at 0.996 and 1.016 of the typical figures by this amendment's
arithmetic. The same column gives measured thresholds, 0.644 V and -0.733 V. They are read and not named, by the
lead's decision: the set stays short, and the method of the measured threshold is the maker's and would be a
second thing to get right.

| member | what is made | the published figure | conditions: stated, not stated, assumed | line |
|---|---|---|---|---|
| gf-s-idn | one 3.3 V n-device, W 10 um and L 0.28 um, the device of gf-k-idn; its drain current for each micron of width at the slow, typical and fast corners | 508 uA/um measured, in the column that the maker's section 2.5 heads Measurement, for its typical device; beside it the specification's typical figure, 510 uA/um | stated: the saturation current with the body at 0 V and drain and gate at Vdd, the table's own words for its measured and simulated results, and values for 25 C unless specified; not stated: the number of devices and of dice and the instrument behind the column, and whether its typical row is one device; Vdd taken as 3.3 V by the lead, the row not giving its value; the maker's document says its "models were fitted to the hardware first, and then re-centered to match the EP specification nominal target", so the model's typical result is expected at the specification's figure and not at the measured one; that sentence was read by the surveyor alone | 508 uA/um lies between the results at the slow and the fast corner; the ratio of measured to the typical result is reported, and so is the ratio to the specification's 510 |
| gf-s-idp | one 3.3 V p-device, W 10 um and L 0.28 um, the device of gf-k-idp; its drain current for each micron of width at the slow, typical and fast corners | 254.1 uA/um in magnitude measured, in the same column, for its typical device; beside it the specification's typical figure, 250 uA/um in magnitude | as for the n-device, with the signs turned | 254.1 uA/um lies between the magnitudes of the results at the slow and the fast corner; the ratio of measured to the typical result is reported, and so is the ratio to the specification's 250 |

With these the set for gf180mcuD has five of the kit's own numbers and four of measured silicon, and the three
sets have twenty-two members, nineteen of them parcel R's to build.

*Read twice and not named.* Held to the file word for word, as A18's lists are. Only the places that the lead's
brief named are listed. The sixth survey's other rows that were read twice (on sky130A the dataset's devices and
the regulator's other figures; on gf180mcuD the measured ring's other rows, the maker's other tables and its
record of releases; on ihp-sg13g2 the reports' other devices, the second tab of the author's sheet, the
specification's resistors and matching condition, and the two ring projects' own pages) are in the readers'
reports, are named nowhere here, and are no member. So this list is not a list of every row read twice.
- sky130A, rows of RS6a that RR6a read again: a further measured oscillator on a shuttle chip, in a project of a
  regulator and an oscillator, whose supply, count of stages and instrument are not stated, whose own simulation,
  8.1 to 10.8 MHz, does not meet its measured 6.25 MHz, whose output pad was not in that simulation, which only
  the surveyor's row says, its second reader having been given the row without that sentence, and whose ring is
  current-starved, so that its frequency rests on a bias source of its own (S18, S19); a public dataset of
  low-temperature measurements, which holds rings at 4, 20, 50 and 100 K only and room-temperature files for five
  devices only (its place a1, S5 to S9); a paper on a ring's noise that does not by its own text name this kit,
  and whose stated supply and length do not fit it, which is the surveyor's inference (its place a2, in no
  numbered row); and measured devices of one size in the raw-data repository, whose three like devices of one
  module give 202.4, 212.6 and 187.7 uA, from 6.6 percent under to 5.8 percent over their mean of 200.9 by this
  amendment's arithmetic, a caution on what one device's figure carries for sky-s-idn and sky-s-idp, whose lines
  are not changed (S10).
- gf180mcuD, rows of RS6b that RR6b read again: the second chip's ring of five stages of a larger inverter, which
  the ring's own readme calls unconfirmed (S19); the design's own expected frequencies in the comments of its
  source, which carry no corner, date or kind (S21); the maker's mismatch plots for the 6 V devices and the
  bipolar devices, read by eye again (S9 to S12); and the measured thresholds of the column that gives gf-s-idn
  and gf-s-idp their currents, 0.644 and -0.733 V, read and not named because the set stays short and the method
  of the measured threshold is the maker's and would be a second thing to get right (K22, K23).
- ihp-sg13g2, rows of RS6c that RR6c read again: the rings of a shuttle project whose author's sheet gives four
  frequencies for four lengths of ring, 108.07, 54.186, 27.32 and 13.69 MHz for 125, 251, 501 and 1001 inverters
  (S1 to S4). The sheet states no supply, temperature, count of chips, instrument or date; it heads its table as
  initial results, and by its second reader it nowhere calls the cells measurements; and no row read twice says
  which cell the ring is made of. Before it could be a member, the project's design files, which nobody has read,
  would have to be read for the cell and the stage, and a source found for the supply, the temperature, the count
  of chips, the instrument and the date of the readings, and for whether the cells are measurements.

*Found since, where A18 says nothing was found.* A18's paragraph on what was not found, and the file's list of the
same, are true as they stand of what was read when they were written, and are not changed. The sixth survey adds
these under their heads; none of them is a member.
- Noise and jitter: the two reports for SG13G2's low-voltage devices, and the one for its 3.3 V n-device, carry
  the same sentence as the RF reports, that no flicker-noise measurement had yet been made on its devices (RS6c
  K10; RR6c K10: SAME, for the two low-voltage reports). On gf180mcuD the maker's document states how its
  flicker-noise measurement was taken (RS6b K30; RR6b K30: SAME), and the surveyor read four of its noise plots by
  eye (RS6b S3, S4), which went to no second reader. No figure of noise is named.
- A comparator's offset: on gf180mcuD the maker's mismatch plots for the 6 V devices and the bipolar devices were
  read by eye again (RS6b S9 to S12; RR6b). On SG13G2 the specification names a matching coefficient of the MOS
  devices among its conditions of measurement, and no row of its MOS tables gives a value (RS6c K12; RR6c K12:
  SAME). No measured comparator was found.
- A ring's stage with its conditions stated: on sky130A a further measured oscillator, on a shuttle chip, whose
  supply, count of stages and instrument are not stated; and a dataset whose rings were measured at low
  temperature only. On gf180mcuD the second chip's ring of a larger inverter, unconfirmed by its own readme. On
  SG13G2 the rings of a shuttle project, from its author's sheet, which states no supply, temperature, count of
  chips, instrument or date. The list above gives each with its rows.
- Anything measured at 1 GHz or above: on SG13G2 the surveyor read the text of the maker's reports on the
  high-frequency noise of its bipolar devices, at 2.5 to 26 GHz, and took no figure from them; that place went to
  no second reader (RS6c, its place c3). No driver, output stage or pad's capacitance was found.

*What A18 lists as seen and not read, and what the sixth survey read of it.* Item by item, in A18's order, from
the surveyors' own lists of what they did not read and the second readers' parts on what they did not read. A18's
list is not changed.
- sky130A, the NIST dataset: read by RS6a, its two archives fetched and unpacked, with their listings, readmes,
  eight of the deck's slides, three sheets of the workbook in part, eight ring waveforms and five device files
  read. RR6a read the rows on it again, but not S1 to S4. Unread by the surveyor: the deck of layouts, the data of
  capacitors, diodes, resistors, via chains and the transistor module, 86 of the 94 ring waveforms and every ring
  plot, the files of the tile measured at 4 K beyond their headers, and the rest of the deck and the workbook.
  Unread by the second reader besides: the workbook, the deck of layouts, every picture, the files of the tile
  measured at 4 K, which it listed, and the device files' sweeps of drain voltage.
- sky130A, the repository of measured device data: read in part by RS6a, its pad documentation's table, the
  listings of its folders and eight files of one size of n-device; RR6a read the same eight files and the table in
  part. Unread by both: the pad documentation's other forms, the notebooks, every other data file and the
  repository's history.
- sky130A, the NIST paper on a ring's noise: RS6a read its text to the end of its first figure and searched the
  rest by word; RR6a read its text but for the references, and neither looked at a plot. The paper on measured
  analog cells with a licensed-download mark was read by nobody in this survey. The shuttle chip's project with
  the measured ring was read by RS6a and again by RR6a, as text; neither looked at its plots, so the temperature
  endpoints of its sweep are not known. The same shuttle's other ring projects were not read.
- gf180mcuD, the maker's plots of models beside hardware: RS6b looked at 15 of the 49 plots of its MOS devices, by
  its own count, two of which it says elsewhere it did not look at beyond the page's listing (its S6), and at the
  two mismatch plots. RR6b looked at the two mismatch plots and at none of the 49, and the readings of the 49 went
  to no second reader. Unread by both: 34 of the 49, every plot of the bipolar devices and diodes, and the
  mismatch plots after the two. Of the models repository's 410 workbooks, which the surveyor found to be a
  simulator's output, the surveyor opened four and the second reader searched the words of one.
- gf180mcuD, the measured ring's own project: RS6b read its readme, its one-page report as text, its figure, its
  files of statistics and its testbench; RR6b read the same, but did not look at the report's plots. The
  testbench's comment that guesses one tap's frequency has now been read by both (RS6b S23; RR6b S23: SAME).
  Unread by both: the extracted netlist, every capture of the scope, and the first chip's sweep file, which the
  earlier survey's two readers had read.
- gf180mcuD, the shuttle projects' pages: RS6b scanned the descriptions of 179 projects by a script and read 24
  pages whole; this place went to no second reader. Unread: the feedback of the pages not fetched.
- ihp-sg13g2, the maker's model reports: the two for the low-voltage devices were read by RS6c, in part: of each
  its front matter, its corner table and its sections 8 and 9, and of the n-device's also sections 1 to 3, the
  headings and three pages of plots. RR6c read parts of both by text, as its list of what it did not read gives
  them, viewed no page as a picture, and searched the n-device's pages of plots only for their captions. Unread by
  both: the plots, the reports made for the second simulator, and the p-device's report for 3.3 V; the second
  reader did not read the RF reports or the report for the 3.3 V n-device either.
- ihp-sg13g2, the specification in its PDF form: read whole as text by RS6c; RR6c read pages 1 to 7, 10 to 12 and
  its attachment, and searched the rest. Neither searched its parts that are pictures only. What A18 says of the
  builds of the page that the third survey's second reader read is not answered by this survey.
- ihp-sg13g2, the matching coefficient of the MOS devices: the specification names it among its conditions and
  gives no value in its MOS tables (RS6c K12; RR6c K12 and N14: SAME).
- ihp-sg13g2, the other folders of measured data and the documents of the test structures: read by RS6c, the seven
  documents whole and the folders in part; this place went to no second reader. Unread: the other folders' data
  files, the layout files and the plots.
- ihp-sg13g2, the two ring projects and the sheet: RS6c read both projects' pages and two tabs of the sheet, and
  RR6c read the same tabs whole; the sheet's other tabs and the projects' design files were read by nobody. The
  maker's repository of designs sent for manufacture: RS6c read its listing and five text files and opened no
  design; no second reader. The papers on bipolar rings and on other circuits were read by nobody in this survey.
- The papers that one surveyor of the third survey recalled with no source: the sixth survey's reports say nothing
  of them.

*What no second reader read, where a row here rests on it.* The plots and pictures of every place (RR6a: the
pictures of the dataset and of the shuttle project; RR6b: the 49 plots and the ring report's plots; RR6c: every
plot, and the reports' pages of plots searched only for their captions). The RF reports, on this round (RR6c). The
workbooks (RR6a did not read the dataset's workbook; RR6b searched one workbook's words only). The licence files
(RR6a and RR6b did not read them). Every searched part was searched for the words its report lists and no others.

*What a pass will not show.* That the low-voltage reports' threshold is taken by the page's method, at its drain
voltage and temperature: the rows state none of these for the report. Why the RF and the low-voltage reports'
simulated columns differ, or which of them, if either, is the kit's present model. For gf180mcuD's measured
column: how many devices and dice stand behind it, what instrument, what Vdd (taken as 3.3 V), or that its typical
row is one device. A pass of these two between-corners lines shows little: the models were moved to the
specification's typical figure, and the measured figure lies within 0.4 and 1.6 percent of it, which the lead knew
before the lines were written. Anything of a kit's spread: sky130A's three like devices of one module lie from 6.6
percent under to 5.8 percent over their mean, so one device's figure carries that much at least. That a figure is
its source's: nothing on this text's way out holds one to its source, as A18 says. And all that A17 to A20 list.

*What A18 and A19 say that is out of date.* Their sentences are not changed, but for the two cells of A18's rows
named above. Out of date with this amendment and standing as written: A18's and A19's counts of members, and of
those that parcel R builds; A18's words that SG13G2's two members for a device's threshold have no line to miss,
and that a pass shows nothing, by a line, of a threshold on any kit; and A18's words that the sixth survey had no
second reader and that nothing of it is in this tree.

*Changed with it.* `spec/reference.json`: the two new members, the lines and the line words of sg-k-vtn and
sg-k-vtp and their rows read, the words of what was known before for those two and for sg-k-idn and sg-k-idp, the
words of the tier for the kit's own numbers, which said that two members have no line, the three items above under
what was not named, and a sentence of its account of itself on this amendment. The plan's test: its three checks
of that file now read A18, A19 and A21 together, and its account says so; nothing else in it is changed.
README.md: its passage on the sets names this amendment. `research/FINDINGS.md`: one sentence of item 38 set the
two SG13G2 devices against the maker's fitting reports with the RF reports' currents and did not say whose devices
those reports were of; it now names the RF devices and gives the low-voltage reports' currents. That file is
changed in a commit of its own; after a verifier's reading its note of 2026-12-12 was made to tell of that change,
in a further commit.

*Not done by this amendment.* Nothing is built or simulated. No gate is written and no check of the one command is
changed. The file's item under what was not found on a ring's stage, and A18's matching passage, are not
rewritten. The rows that went to no second reader are listed under what this amendment rests on, and no member
rests on one. A member may come of the places still unread only by a later amendment.

**A22. The four cell gates registered, and the owner's two answers on the controls that must pass of gates F3
and F4.** *Adds nothing to a row of section 6. Enters gates F1 to F4 in the plan's record. Keeps section 6's
sentence on the passing stub of F2 to F4 word for word, and records that by the owner's two answers it no longer
binds F3 and F4 while each one's control that must pass is announced as it is now. Changes no figure of a pass line
and no gate's code. It changes the words of one note among gate F3's pass lines, `edge_band_note`, and so the hash
of those pass lines in the registry; and the last paragraph of gate R's README, and so that gate's hash in the
registry. The merge that brings it adds to the one command (`gates/run`) the warnings told below, and these checks:
before anything runs, that a control's "stand_in" or "looser_line", where it has one, is a sentence on one line;
where the registry's check reaches a control's entry, that its kept run holds a kind's words if and only if the
entry has that kind's key, and, when the control is run, the same of what its gate prints now; on a parcel's own
work, that a gate which passes and prints either kind's words there is a failure in place of its pass; and, in the
join of a run in parts, that each part warns as a run of the tree warns, and that no part says a gate passes on its
parcel's work where the gate printed either kind's words there. Mends in place the sentences of this section that
the merge made untrue, which are listed below.* This amendment was written on 2026-12-21 by a writer under the
lead's brief (SH1). No verifier had read it when it was written, and no whole run of the one command had been made
on a tree that holds it. The owner has read none of it and has decided only the two answers it quotes; what is made
of them here is the lead's, and his to overrule.

*The gates entered.* With the merge that brings this amendment the gates of F1 to F4 stand in the tree, at
`cells/ring/gate/`, `cells/sampler/gate/`, `cells/txstage/gate/` and `cells/rotator/gate/`, each registered in
`gates/parcels.json` with its command, its controls and their kept runs, its gate's hash and the hash of its pass
lines. When this was written the parcels' own work was not in the tree, and the one command noted each of the four
gates as not run; since the merge that brings A23 the work of F1, F2 and F3 is in the tree, and the one command
notes gate F4 alone as not run. Each gate's README says what it holds, what it cannot see, and how it was written
and revised. Their controls that must pass, by their kept runs and the registry: gate F1's is a hand-made ring that
passes at its row's line; gate F2's a sampler of the gate's own stubs, a StrongARM latch, that passes at the gate's
lines; gate F3's a hand-made stage of transistors judged at a looser line; gate F4's an interpolator of ideal
elements, judged at a looser line too. The last two are not the passing stub section 6 asks for: the same stage
does not pass gate F3 at its own lines (its kept run `cells/txstage/gate/controls/pass_sst_5gbps.txt`), and no stub
passes gate F4 at its pass lines (its README).

*The owner's two answers.* On gate F4, asked on 2026-12-21 at about 06:47 "May the rotator gate use its
ideal-element stand-in as the control that must pass?", he answered:

> Yes accept it, but ensure it notifies loudly that it is using a stand-in

On gate F3, asked first at about 12:27 the same day "May the output stage gate use a circuit at looser limits as
its must-pass control?", with two answers offered, "Accept, loudly" and "Don't accept", he answered, at about
15:48:

> Accept, loudly

*What each changes.* Section 6's sentence "For F2 to F4 the passing stub is a hand-made circuit that meets the
line" is kept word for word. By the first answer it no longer binds F4, and by the second it no longer binds F3,
in each case only while that gate's control that must pass is announced as it is now (below); a lead's note
beside the sentence says so. If either control ceased to be announced so, the sentence would bind its gate
again. Gate F4's control that must pass is an interpolator of ideal elements
(`cells/rotator/gate/ideal_interp.cir`) in place of transistors, judged at a phase spacing of 0.15 UI where the
pass line is 0.02 (`phase_spacing_ui_pp_at_each_divider`). Gate F3's is a circuit of transistors
(`cells/txstage/gate/stubs/pass_sst.py`) judged at 2.5 Gb/s only, where the gate also judges 5 Gb/s, and at
0.08 UI of uncorrelated jitter, where the line is 0.01 UI (`tx_stage_uncorrelated_ui_pp_allotted`). For F2 the
sentence binds as before, and gate F2's control that must pass meets it.

*How each is announced, as read from the tree.*
- *The gate's own block.* Gate F3, given either option of its lower line, prints a block as its first lines and
  again directly above its last line: a row of 120 asterisks; lines that each begin "WARNING: LOOSER LINE, NOT THE
  PASS LINE:" and say which line is loosened, to what and beside what, and that a pass there is no pass of gate F3;
  and a second row. Every line it prints but the block's and the last carries "LOWER: ". Gate F4, given its option
  for the stand-in, prints a block in the same two places, whose lines each begin "WARNING: STAND-IN, NOT A CIRCUIT"
  and say that the interpolator is made of ideal elements and not of transistors, a looser line beside the pass line
  where one is given, and that the run shows nothing about any circuit; above the last line of the control that must
  pass the block also names the results that passed at the looser line and would fail at the pass line. Each gate's
  kept run of that control has the block at its head and above its last line, which is the gate's passing line
  (`cells/txstage/gate/README.md`, "The lower line"; `cells/rotator/gate/README.md`, "The control that must pass"
  and "The stand-in's warning").
- *The registry's keys.* In `gates/parcels.json` the entry of gate F3's control that must pass has the key
  "looser_line", a sentence of the lines it is judged at, and the entry of gate F4's has the key "stand_in", a
  sentence of what stands in for what and of the line it is judged at. Gate F3's failing controls whose runs print
  its block have a "looser_line" too (four when this was written, five since gate F3's revision told in A23), and
  gate F4's two failing controls that use the stand-in a "stand_in".
  The one command fails by name a control whose gate prints a kind's words and whose entry has not its key, or the
  other way about: in its kept run, wherever the registry's check reaches the control's entry (a check that stops,
  as on an entry that is missing or of the wrong shape, holds no kept run's words that it had not reached, and the
  run fails all the same), and in what the gate prints when the control is run.
- *The one command's warnings.* After the line of a control that did as it must, a line for each key its entry
  has, the stand-in's first: "WARNING: STAND-IN, NOT A CIRCUIT: gate F4, control '...', which must pass:" or
  "WARNING: LOOSER LINE, NOT THE PASS LINE: gate F3, control '...', which must pass:", then the entry's
  sentence. In every run that reaches its last line, the same line for each such control that must pass, in a
  block directly above the last line between two rows of "!", each with a line under it: "This control is there
  to show that the gate can pass. Whatever it gives, it shows nothing about any circuit." for the stand-in, and
  "This control is judged at a looser line than the pass line. A pass there says nothing of the pass line." for
  the control at a looser line; and the same lines among the start's, after the registry's check, where the run
  comes so far.
- *The words of its last line.* Beside the count of notes, or after the count of failures, the last line names
  the gates: on this tree "IN 1 GATE EVERY CONTROL THAT MUST PASS IS A STAND-IN, NOT A CIRCUIT: F4; IN 1 GATE
  EVERY CONTROL THAT MUST PASS IS JUDGED AT A LOOSER LINE, NOT THE PASS LINE: F3".
- *On a parcel's own work.* A gate that prints either kind's words while it judges its parcel's work, and passes
  there, is a FAIL by name in place of its ok line, which says that the gate does not pass because what passed
  is no circuit, or was judged at a looser line, not the pass line; the join holds each part to the same.

These rules are the one command's (`gates/run`), and the README tells them, with what the command does not find,
under "A control that is a stand-in" and "A control judged at a looser line".

*Changed with it.* Mended in place, as the merge made them untrue: in A3, the sentence on the band and count of the
ring's line, and the sentences after "Open:" on whether that line is held and on gate F1's jitter check; in A5, the
sentences on the output stage's gate draft and its revision round, and the sentence on the clock's duty range; under
"The budget's other limits", the words on `ring_measurement`; under "What has and has not been checked", the bullet
on the F gates. Outside this section: the lead's note in section 6; in `spec/budget.py`, and so in the targets file,
the words of `edge_band_note` among gate F3's pass lines, whose hash in `gates/parcels.json` changes with them, and
of `ring_measurement`, whose new words the budget's test holds; in `reference/gate/README.md`, its last paragraph,
which said that the work did not exist yet and that the gate had not been run on it, and so gate R's hash in
`gates/parcels.json`; and in `gates/parts.json` and the README's "A whole run in parts", the twelve units of the
four gates, as a part of their own. Mended in place with it, apart from those, as sentences already untrue before
the merge: in A17, the sentences on what was not yet written and on the amendment that would name it; in A18, the
sentence that no gate reads the reference file, the sentence that the registry reserves no letter for parcel R, the
words that parcel A's own work does not exist yet, the words that no member has been simulated, and the sentence
that parcel R's gate fixes the revision it reads before it is built. Brought by the merge and not written for this
amendment (SI1's and SI2's commits): in `gates/run`, the checks and warnings named in the head; in
`tests/test_run.py`, their tests; and in the refusal harness, `tests/fixtures/refusals/mutate.py` and
`tests/fixtures/refusals/tr9-plan-names-for.json`, its removals of that code, new and changed, each of which the
tests must catch, and one removal's signature. Brought by the merge too, by SH1's mends of 2026-12-21: gate F3's
looser line said in the README's figures as gate F4's stand-in is, in `docs/figures/make.py`, which reads each
control's "looser_line", and so in the two figures it draws again, `docs/figures/fig-parcels.svg` and
`docs/figures/fig-method.svg`, and in `docs/figures/SOURCES.md`; in `docs/figures/README.md`, which says what the
figures do and do not show of it; in `tests/test_figures.py`, a test that the figures see that key or its words
taken away; and in the README, the alternative texts of those two figures and its sentence on which controls must
pass. Brought by the merge too, by SH1's mends of 2026-12-22: in `docs/figures/make.py`, each string of a data file
that a figure cites by its value found as JSON spells it in the file, the four figures and `docs/figures/SOURCES.md`
unchanged; in `tests/test_figures.py`, a test that a looser line holding a quotation mark and a letter outside
ASCII, written as JSON writes them, is drawn; and in `docs/figures/README.md`, what that search finds and what it
does not, and which tests of that file draw a state other than the tree's.

*Not done by this amendment.* No gate's code and no figure of a pass line or of a target is changed, nor anything of
the pass lines but the words of gate F3's note, nor anything under a gate's directory but the paragraph of gate R's
README, both named above, and no control is run. Nothing here shows that a circuit can pass gate F3 at its own lines
or gate F4 at all: the owner's answers accept the two controls as they are announced, not as circuits that meet the
line. The ring's line in A3, its band and its count stand as the targets file has them; gate F1's proposal for the
band and the count is its README's, and is not in the file.

**A23. Parcels F1, F2 and F3 merged with gate F3's revision, and the owner's four answers of 2026-12-24.** *Adds
nothing to a row of section 6 and changes no approved word: F1's row and F3's control stand word for word, and a
lead's note beside each says what has changed. Enters in the plan's record the work of parcels F1, F2 and F3, merged
into the tree beside their gates, and the revision of gate F3's pad-capacitance control. Changes no figure or word of
a pass line, and so no hash of a gate's pass lines in the registry. The merge that brings it changes gate F3's hash
there, by the gate's revision, adds one failing control to gate F3's entry, and marks F1, F2 and F3 merged. It changes
the words of the reason the targets file gives for the ideal eight-phase source, which is no line
(`stand_ins.ideal_phase_source.why`, and the same words under `assumed`), and the parts file's account of times.
Mends in place the sentences of this section that the merge made untrue, which are listed below.* This amendment was
written on 2026-12-24 by a writer under the lead's brief (SH2). No verifier had read it when it was written, and no
whole run of the one command had been made on a tree that holds it. The owner has read none of it and has decided
only the four answers it quotes; what is made of them here is the lead's, and his to overrule.

*The work entered.* With the merge that brings this amendment the work of three cell parcels stands in the tree
beside its gate: parcel F1's generator of the ring under `cells/ring/`, F2's of the sampler under `cells/sampler/`
and F3's of the output stage under `cells/txstage/`. The registry marks each merged, as it marks M, A, X, D and R,
and the one command runs gates F1, F2 and F3 on that work by the commands the registry gives them. Gate F4 is still
noted as not run: `cells/rotator/` holds its gate alone. What each parcel's README reports of its gate on its work,
as the README says it:
- *F1.* Gate F1 passed on the ring at the supply option core_regulated, on commit bc31132, on devices split six
  ways (each transistor six instances, each resistor two); the owner's second answer below is on that split. On
  schematic the ring reaches 2.104 GHz at the slow corner from 0.9 V, against the row's 1.92 GHz, with the gate's
  linear stand-in for the interpolators' load. The README says that on SG13G2 every commit from cc7e9bf on writes
  the same stage, byte for byte (`cells/ring/README.md`: its head, "Status", "The method: from the gate delay to the
  stage delay" and "What the gate cannot see, and what holds it here").
- *F2.* Gate F2 passed on the sampler: its run g02, on commit b0d2953, ended "21 passed, 0 failed; in 234 s" and
  "GATE F2: PASSED". The README says that the two files the generator writes are byte for byte the same through
  the parcel's later commits (`cells/sampler/README.md`, "Runs counted here").
- *F3.* Gate F3 as registered, its pad control revised, passed the stage at its own lines, with no looser line for
  the stage, while the gate's own control that must pass, a hand-made stage, is judged at a looser line, not at the
  pass line (A22): 56 passed, 0 failed, 32 reported, in the README's run r5g1
  (`cells/txstage/gate/check.py --jobs 4 --seed 15928344`, 132 simulator runs, from a copy of the parcel's commit
  f2e48af with the revised gate's directory, which writes the same netlist as the merged commit). The seed sets the
  supply tones' phases; the registry's command for gate F3
  gives none, so the gate draws one and prints it (`cells/txstage/gate/README.md`). Its control: three times the
  pad's capacitance closed the 5 Gb/s 6 dB width by 0.0226 UI against the model's 0.0241 UI, the line 0.0172 to
  0.0309 UI, and the height by -0.9 mV against -0.2 mV, the line -10.3 to 9.8 mV. The run's output is not in the
  tree: the README says it is kept in an ignored folder of the build. Under the gate as first registered, with the
  hand model's band of 0.0329 to 0.0769 UI, the same stage was NOT PASSED on that one line (54 of 55 passed) and
  passed only at that gate's looser line, 2.5 Gb/s only, while that gate's own control that must pass was judged at
  a looser line too, not at the pass line; the README keeps those runs as the old gate's
  (`cells/txstage/README.md`, its head and "Runs").

*The owner's four answers.* The lead asked each on 2026-12-24. Each time given is that of the lead's first reading
of the clock after the answer (-0700). The questions and answers are quoted as the lead's brief to this
amendment's writer gives them; the writer did not see the session's transcript. Gate F3's README and its model
quote the first question in shorter words.

First, asked "Gate F3's pad control: **revise the control first**, or **accept 2.5 Gb/s now**? A verifier redid the
5 Gb/s attempt and found its account true.", he answered, before 05:04:06:

> Revise the control

Second, asked "Accept the ring's spacing pass on devices split six ways, stated loudly?", he answered, before
07:07:45:

> Accept, loudly

Third, asked "Merge F1 and F2 into main now, or wait to merge them with F3?", he answered, before 10:14:32:

> Wait for F3

Fourth, asked "Should I merge F1, F2, F3 and gate F3's revision into main now, or not yet?", he answered, before
16:13:38:

> Go ahead with the merge

*What each changes.*
- *The first: gate F3's pad control.* The F3 row's control is kept word for word: "Three times the pad capacitance
  must close the 5 Gb/s eye by the amount a hand model, written first, predicts"; a lead's note beside it says what
  follows. Gate F3 no longer judges it by a hand model. Its model, "control_model" in
  `cells/txstage/gate/authority.json`, was written by the gate's writer (GF3R6) on 2026-12-24, before any stage or
  stub was simulated at the control's case under it, and committed alone before the code that computes it. The hand
  model it replaces is kept whole beside it, as "control_hand_model_replaced", and is not used. The model is written
  first, as the row asks, but it is a rule and not a figure of its own. In each run, at the highest rate run, 6 dB
  and no clock error, the gate takes from the stage's own runs the far side's differential record at the top
  capacitance (1.016 pF a side) and the stage's output admittance per side, a conductance and a capacitance fitted
  from the return-loss run between 0.5 and 3 GHz; it carries the record through the pad network (the pad's
  capacitance, the bond wire and the termination) to three times the pad's capacitance with the protection
  unchanged (2.548 pF a side). That is exact for a source that is linear and time-invariant, which a driver while
  it switches is not. The closures of width and height between the two records are the prediction. The run made at
  2.548 pF must close each within its band, the prediction plus or minus 0.002 UI for the width or 10 mV for the
  height, plus 20 percent of the prediction; and at least one prediction must lie farther from 0 than its band, or
  the control fails (`cells/txstage/gate/README.md`, "The pad-capacitance control"). One failing control is added
  to the registry: the passing stub at its looser line on a bench whose run at three times the pad is made at the
  top capacitance (the gate's option --control-bench untripled). It must fail, and its kept run fails on the
  control's width line alone (`cells/txstage/gate/controls/fail_untripled_bench.txt`). What the control does not
  hold, by that README: it no longer judges the stage's own edge, so a stage whose closure is what the network makes
  of its own edge passes it however slow that edge is, and such a stage is judged by the eye's width and height
  lines; it holds the bench to the network only to within its band, so a bench wrong by less can pass; it can fail
  honest work, a source so stiff or so slow that three times the pad moves neither closure past its floor; it is
  made in one case only; and the README lists what else it does not hold, each item of the code as it stands. By
  the answer the first rate stays 5 Gb/s: the owner's "Try for 5Gb/s, accepting 2.5 if unable" of 2026-12-10 was
  not used to fall back (a lead's note in section 5 says so), and no line of the targets file moved; gate F3's pass
  lines keep the hash they had in the registry. The looser line of gate F3's control that must pass (A22) is
  unchanged, 2.5 Gb/s only and 0.08 UI of uncorrelated jitter, and gate F3's README says the revision left it as it
  was ("The lower line"). Under the revised model that control's kept run closed the width by 0.0333 UI against a
  prediction of 0.0303 UI (its band 0.0223 to 0.0384 UI).
- *The second: the ring's spacing.* F1's row is kept word for word, "the spacing of its eight phases under mismatch
  is inside the budget" among it; a lead's note beside it says what follows. Gate F1 holds that line by its check 4:
  the eight phases within 0.0075 of a period, three sigma, peak to peak, judged at the figure's upper bound, at the
  slow corner with the kit's mismatch, at 1.25, 1.5 and 1.62 GHz (`cells/ring/gate/README.md`). Gate F1 passes on
  parcel F1's ring on devices split six ways: each transistor six instances of four fingers, each resistor two
  instances a side. On that split check 4 passed with upper bounds of 0.00494, 0.00564 and 0.00609 of a period. A
  copy of bc31132 with every device one instance of the same total width and fingers, nothing else changed, passed
  check 4 at 1.25 and 1.5 GHz (0.00685 and 0.00743) and was not decided at 1.62 GHz (0.00781 against 0.0075, at 50
  seeds); that copy is not the same circuit (its top frequency 2.278 GHz against 2.104). The README believes the
  split honest for the transistors: the kit's mismatch model draws each instance's width and length once, with a
  sigma not scaled by size, so six instances make six draws, which it takes to be nearer silicon, where each of a
  device's 24 fingers has its own edges, than one draw. That reason covers the transistors only: by the model's
  lines the resistors' split does not lower their modelled mismatch. It is a belief, not measured on silicon
  (`cells/ring/README.md`: its head, "Status", and the row "Mismatch beyond the model, and the split into
  instances" under "What the gate cannot see, and what holds it here"). By the answer the pass on the split counts
  as a pass of gate F1 only as it is stated loudly: every status that counts gate F1 or its check 4 as passing
  says in the same sentence that the pass is on devices split six ways, as the ring's README does at its head and
  the lead's notes of this day do.
- *The third and fourth: the merge.* As the lead takes them, F1 and F2 waited for F3, and the three parcels and gate
  F3's revision go into the private main together, in one seam, with this amendment. Neither answer is a word to
  publish: nothing of it goes to the public repository without the owner's word at the time.

*Changed with it.* Mended in place, as the merge made them untrue: in A22, the sentence that the parcels' own work is
not in the tree and that the one command notes each of the four gates as not run, and the count of gate F3's
failing controls that have a "looser_line"; in A14, after the sentence that no circuit exists yet, a sentence that
says when that was so (the sentence itself stands, word for word, since `docs/figures/make.py` quotes it); under
"The budget's other limits", the words beside `adjacent_edge_unmeasured`; under "What has and has not been
checked", the bullet on the F gates. Outside this section: the lead's notes in section 5 at the lead's reading of
the owner's answer on the rate, in D12, in section 6 beside F1's row and beside F3's control, and in section 11 at
the judgement on the 1.92 GHz line from the core; in `spec/budget.py`, and so in the targets file, the reason
given for the ideal eight-phase source, which said it was F4's input until F1's ring exists and now says until the
seam test puts F1's ring in its place (section 6, Order 4); in `gates/parts.json`'s account and the README's "A
whole run in parts", that the units of gates F1, F2 and F3 that run the gate on the work now run it on work that is
there, with what is known of their times and what is not. Brought by the merge and not written for this amendment:
the three parcels' work; gate F3's revision, its README, its tests and its kept runs (GF3R6's commits); gate F4's
four kept runs, made again from the lead's serial whole run of the seam because the targets file's sha256, which
gate F4 prints, moved with the reason above, and the words of that gate's README and `controls/MACHINES.txt` on
them; and in `gates/parcels.json`, F1, F2 and F3 marked merged, gate F3's new hash and its new failing control,
whose "looser_line" names the passing control's, and gate F4's new hash; and in `tests/test_p0a.py`, the seam
test of section 6 on a profile from A and F1's first step, written against F1's generator as merged, where before
it skipped (the lead's commits).

*Not done by this amendment.* No gate's code, no figure or word of a pass line, nothing under a gate's or a parcel's
directory and no figure is changed, and no control or gate is run. That parcel F3's stage passes gate F3 as revised,
judged at the gate's own lines while the gate's own control that must pass is judged at a looser line, not at the
pass line, is the parcel's README's account of its run r5g1, at one seed, whose output is not in the tree; nothing
here shows that any circuit passes gate F4. The targets file's words on the 0.5 ps between neighbouring
edges are not changed: they stand among the pass lines of F1 and F3 (F1's `ring_adjacent_edge_note`; F3's
`tx_stage_uncorrelated_sensitivity_note` and its `rests_on` words for `tx_adjacent_edge_random_ps_rms`), where a
change would move those gates' pass lines' hashes in the registry; among the limits (`adjacent_edge_unmeasured`),
whose words the budget's test holds; and in the figure's own reason under `assumed`, from which F3's `rests_on`
words are made. The 0.5 ps is the lead's estimate for the ring and two clock paths together (that reason); gate
F1's check 8 gives, on parcel F1's ring, 0.0609 ps rms against the line's 0.569 ps, of the ring alone, with noise
sources of the gate's own, and the ring's README says the check does not hold the ring's own noise as it is, or
flicker noise (`cells/ring/README.md`, "What the gate cannot see, and what holds it here"). Whether those words
should now say so is the lead's. The README's other sentences are not changed here.

**The budget's other limits.** The targets file states 33 limits of the budget under
`limits_of_this_budget`. The file's sentences are the limits; the words here are a guide to them, in the
file's order, and each keeps the part that says what is or is not tried. Those an amendment above already
states are named there too.
- `adjacent_edge_unmeasured`: the 0.5 ps between neighbouring edges is assumed; nobody has measured it (A3; A23
  says what gate F1 gives of the ring's part, and why these words are left).
- `allotments_unmeasured`: every allotment is a proposal with nothing measured behind it.
- `behavioural_clock_and_package`: whether a behavioural clock recovery or package is applied to the eye at the
  pins, at either rate, is not stated.
- `bounded_added_linearly`: bounded parts are added linearly, which is conservative, as their worst cases may
  not coincide.
- `channel_isi`: no channel's or test channel's intersymbol interference is in the receive sums; it must fit
  in what the sums leave (`left_ui`), which at 5 Gb/s is the 0.0461 UI of A2.
- `channel_minimum`: reading the channel table's "<" as a minimum is an inference.
- `channel_with_temperature`: the receiver must keep its error ratio as the channel's loss changes with
  temperature and humidity; no sum or line counts that change.
- `clock_path_supply`: the supply tone is applied with ideal clock edges, so supply noise through the clock
  path is not tried (A5).
- `combinations_physical`: whether all 256 combinations are possible is not worked out; the count is an upper
  bound (A5).
- `common_mode_at_pins`: the tone is specified at the pins and applied at the sampler; what the front end
  between them does to it is held by no line (A4).
- `common_mode_in_sums`: the tone is counted only through the sampler's lines; nothing of it is in the sums
  (A4).
- `crosstalk_not_held`: one lane, so no line holds crosstalk from a neighbouring lane.
- `de_emphasis_shift`: the de-emphasis shift taken as data-dependent is an inference; if it is wrong the
  transmitter fails three of the four limits at 5 Gb/s (A2).
- `edge_band_conservative`: the edge band is counted wholly as not data-dependent, which is conservative; the
  part of it that is not static has no figure (A5).
- `gaussian_tails`: every random part is taken as Gaussian to 1e-12; a tail that is not Gaussian is not seen.
- `generator_de_emphasis`: the stress generator's de-emphasis at 2.5 GT/s is not given.
- `incoming_meaning`: `rates.*.incoming` holds the stimulus of the protocol that sets the rate's margin, so at
  5 Gb/s it is not USB's; USB's is under `by_protocol`.
- `loop_unknown`: our loop's order and real bandwidth, and a far end's jitter spectrum, are unknown; tracking is
  one allotment. What that leaves open at 5 Gb/s is in A2 (`loop_bandwidth_question`).
- `pad_model`: the pad's loss is an ideal source into an assumed bond and termination; no extracted pad is in
  it.
- `pins_or_pad`: whether PCI Express's transmit figures are at the pins or the die pad is not chosen.
- `random_independent`: root-sum-square of the random parts assumes they are independent.
- `return_loss`: return loss has no figure (A5).
- `ring_measurement`: the ring line's band and cycle count are assumed, the lead's; gate F1's README argues that
  the band's upper edge leaves out part of the rms and that the lower edge and the count do nothing for white
  noise, and proposes another, which the file has not taken (A3).
- `separate_clock`: common clock only; the separate-reference limits are read and not held (A2).
- `ssc_residual`: whether the 75 ps residual at 33 kHz is inside the stressed eye is not stated.
- `stressed_eye_2g5`: at 2.5 GT/s the error ratio, the clock and the 33 kHz tone's amplitude are not stated;
  the receive line there rests on an inference (A2).
- `stressed_eye_5g`: what the 5.0 GT/s width holds is not stated; the receive line there rests on an
  inference (A2).
- `subset_showing`: no line judges a gate's showing for a subset; a verifier of that gate must (A5).
- `supply_tone_stimulus`: the supply tones' amplitude and frequencies are assumed, no supply network is
  modelled and nothing between the listed frequencies is tried; eight phases can under-read a tone's peak; the
  settling time has no figure; the edge is taken as straight (A5).
- `test_duration`: no duration or bit count for PCI Express's receiver test was found.
- `unread_protocols`: DisplayPort and 1000BASE-X receivers are unread; SATA's 0.52 stands in for them.
- `usb_far_end`: USB's normative figures at the connector and the far end cannot be checked by this budget
  alone.
- `width_at_1e12`: the stressed eye's width taken at 1e-12 at both rates is assumed (A2).

*Beside the limits, the file's reports with no line.* Three entries say what is reported and not held.
- `ssc_residual_5g` (its `note`): whether the 75 ps residual at 33 kHz is inside the stressed eye cannot be
  said (`ssc_residual`). A first-order loop at the lead's 2 MHz leaves 0.00619 UI of it
  (`first_order_loop_at_2_mhz_leaves_ui_pp`), inside the 0.08 UI pp the tracking allotment holds
  (`tracking_allotted_ui_pp`); for the second reading of the 5.0 GT/s eye to close, the tracking error would
  have to stay within 0.0237 UI pp (`tracking_for_reading_ii_to_close_ui_pp`), and gate M's pass lines do not
  move. Nothing of the 33 kHz tone is counted beyond the residual. The residual taken as a sinusoid and the
  loop as first order at 2 MHz are assumed. The receiver's test applies one 33 kHz tone at 2.5 and at
  5.0 GT/s; RP2 found no amplitude for it in the text, and that the 75 ps residual is that tone's amplitude
  at 5.0 GT/s is VRP's inference.
- `own_link_report` and `receive_closure_note`: our own transmitter, at the case of the largest pad loss,
  straight into our own receiver with no channel, is a report with no line (the lead's decision 5 of
  2026-12-10, as the file names it). The receiver is held only to the protocol's own test stimulus, which stands for a
  compliant transmitter and channel; the receive closure is not changed by the transmit budget.

The file's limits, inference records and method texts are held whole by the budget's tests (45 texts); its
other notes, 61 by a verifier's count (WL2-report, line 81), are held by a phrase or by nothing.

**What has and has not been checked.** Each sentence names the report that shows it.
- *The receive sums.* The verifiers of the budget's fourth and fifth rounds, VSB4 and VSB5, recomputed the
  margins in A2 with their own arithmetic and agree with the targets file (VSB4-report, lines 158 to 173;
  VSB5-report, lines 124 to 136). WL2 and WL3 recomputed them again from the file (WL2-report, line 150;
  WL3-report, line 210). None of them says which reading of the stressed eye is right.
- *The fail counts in A2.* VSB4 recomputed the twelve cases with the shift counted and got 8, 7 and 4 of 8 at
  5 Gb/s and none at 2.5 (VSB4-report, line 182). WL3 recounted them from the file (WL3-report, line 42).
- *The plants.* VSB4 and VSB5 each worked on a copy the lead had altered. The first four findings of each are
  the four places the next round's writer then lists as the plants (VSB4-report, lines 11 to 49, with
  SB5-report, lines 21 to 25; VSB5-report, lines 11 to 34, with SB6-report, lines 21 to 26). Both read the
  budget writer's proposed words for the plan, not this section (VSB4-report, lines 245 to 249; VSB5-report,
  line 182).
- *The budget's sixth round.* WL2 read it: no number in the targets file changed (WL2-report, line 203).
- *This section's earlier writings against the file.* WL2 and WL3 compared their figures with the targets
  file (WL2-report, lines 135 to 156; WL3-report, lines 198 to 228). The figures they found wrong are mended.
  WL3 also recomputed gate D's figures from the published table (A6).
- *The approved text.* WL2 and WL3 each compared the plan with the approved text by a script and found every
  approved line outside the header's first paragraph present word for word (WL2-report, line 133; WL3-report,
  lines 106 to 112), WL4 the same on the second mend (WL4-report, line 221) and WL5 on the third (WL5-report,
  line 188). This fourth mend was checked the same way by its writer's script, and the test's check 7 now
  holds it.
- *The PLL figures in A1.* VSB5 compared them with RP's report (VSB5-report, line 182), and WL2 and WL3 with
  the targets file. VRP checked the cells of Tables 8-6 and 8-11 on the document; whether the PLL rows were
  among them is not shown (A1).
- *The specifications' text.* RP read PCI Express's Revision 6.0 on its own extractions of the tables, and VRP
  checked it on extractions of its own (RP-report, line 10; VRP-report, lines 8 to 11 and 71 to 88). RP2 read
  the stressed eye again on the project's extract, and VRP2 checked that reading on extractions of its own,
  with VRP2b's correction (RP2-report, line 7; VRP2-report, line 7; VRP2b-report, line 7). RU read USB 3.2
  on the project's extract, extracting again the tables that extract scrambled, and VRU checked it, extracting
  each table it checked itself (RU-report, line 8; VRU-report, line 8). VSB4 read the paragraphs 8.3.5.3 to
  8.3.5.5 of PCI Express's text to settle a section number (VSB4-report, line 262). No other agent has checked
  a figure in this section on a specification's text. A1 says what is not shown for the PLL figures.
- *The gates' figures.* A7 quotes what gate A's run gives on SG13G2: the 19 of 24 grid-point entries counted
  and the slow corner at the least number counted, as its writer reports them (GA6-report, lines 16 and 42),
  and its verifier checked the count against the kept run (WA6-report, line 130); the spread of about 5 is the
  verifier's (WA6-report, line 133). A7 quotes no measured figure of gate X.
- *The F gates.* Each of the four first writers reports its draft committed on its own branch (GF1-report,
  line 5; GF2's ledger, line 147; GF3's ledger, line 197; GF4's ledger, line 280). That no first draft has been
  verified is the lead's word; no report. With the merge that brings A22 the four gates stand in the tree, each
  registered in `gates/parcels.json` with its gate's hash and its pass lines' hash; that is read from the
  tree. Each gate's README tells of its writers' rounds and names verifiers whose readings it cites: gate
  F1's WF1, WF1b, WF1c, WF1d and WF1e; gate F2's WF2, WF2b, WF2c and WF2d; gate F3's WF3, WF3b, WF3c, WF3d and
  WF3e; gate F4's WF4, WF4b, WF4c and WF4d. Gate F3's README cites WF3e's runs of 2026-12-24 as the lead's message
  of that day reports them, and no report of WF3e's. That the lead ran gate F3's six controls on the seam's draft
  of the merge (c2de3cb) on aibox, and that each did as it must, is the lead's word; no report. With the merge
  that brings A23 the work of parcels F1, F2 and F3 stands in the tree, and gate F3 at its revision with its seventh
  control; that is read from the tree. What each parcel's README reports of its gate's runs on its work is told in
  A23 as the README says it. The three parcels' READMEs name no verifier (searched outside their gates'
  directories; the output stage's cites figures of an earlier and a later verifier, unnamed), and no run of the
  one command on a tree that holds the merge is reported in this section. A3 and A5 say what gates F1 and F3 hold
  of the lines those amendments add.
- *The owner's later answers.* The lead's ledger, entry of 10:04:39, records the lead's measurement of them
  against the session's transcript by a script (see "What happened after approval"). No verifier has.
- *The notes.* The lead's notes in sections 1 to 11 that this fourth mend adds or changes, and this section as
  it now stands, have been read by no verifier.
