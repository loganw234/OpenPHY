Saved by the lead from VSL's message of 2026-12-10 (received about 04:24), word for word, by a script from the
session's transcript. VSL is the verifier of SL's report on the gap between SPICE and Liberty on SG13G2
(brief-VSL.md); it was given a copy of that report with three errors planted by the lead (key-VSL.md) and
was not told how many or where. Line numbers in it are those of its copy.

The cause stands in part. The table-interpolation part reproduces in my own decks, with a different driver and at a second corner. The other part, "the rest from real loads", is a leftover, not a measurement: measured directly at the same input, real loads take about 4 points off, the opposite sign. And the "nothing left over" claim holds by construction, not as a finding.

**Runs.** All on aibox in the pinned image, through `sim/spice.py run()`, with scripts of my own in `tree\vsl\` (`vlib.py` is my own Liberty reader; `libinfo.py`; `core.py`). Command: `OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I vsl/core.py slow`, then `... -- sh -c "python3 -I vsl/core.py typical; python3 -I vsl/core.py slow sg13g2_inv_4"`. Run times, aibox clock, 2026-12-10: 12:12–12:15 CET and 12:16–12:22 CET. Each run was under 10 minutes, so I made no booking, and only one process of mine ran at a time. Outputs are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\VSL\work\` (`core_slow.txt`, `core_typ_inv4.txt`). The JSON files are in `tree\build\vsl\`.

**Cross-checks.**
- My reader gives the Liberty FO4 as 96.682 / 61.388 / 40.81 ps.
- My own twolevel chain gives 111.64 ps at slow (+15.47%) and 71.507 ps at typical (+16.48%).
- My linear-ramp grid figures equal the investigator's split A: 26.557, 125.32 and 160.16 ps exactly, 54.543 against 54.539.

## Findings, most serious first

**1. The three-part split adds up to the gap by construction, and its "real loads" column is a remainder that mixes two effects.** Measured.
- `sl/summary2.py` (lines 57–59) defines p1 = (F−d)/d, p2 = (G−F)/d and p3 = (chain−G)/d. These telescope to (chain−d)/d whatever is in them, so "Left over 0" and "nothing is left unexplained" are arithmetic, not a finding.
- p1 and p2 are measured. p3 is the chain minus G, where G is the investigator's driver into an ideal load at the chain's slews.
- The chain and G differ in the load and also in the input waveform. The report itself says the chain's own waveform gives +0.1 to +3.0% over G. So report line 26 ("differ only in ideal versus real loads") contradicts the sentence after it.
- I measured the real-load term directly: the chain-shaped input at the chain's slew, into an ideal 4 × pin C and into four real inv_1 (each loaded by three).
  - Slow: 114.43 → 111.76 ps (−2.3%) rising; 117.07 → 112.27 ps (−4.1%) falling. That is about −3.9 points.
  - Typical: −2.7% and −4.2%, about −4.2 points.
- So at equal input, real loads make the chain faster. The +4.4 to +5.4 points that are not interpolation come from the chain's input edges: larger slews with long tails, about +9 points, minus about 4 points for the loads.
- That the long tails are themselves caused by the real loads is the report's attribution. Neither the report nor I tested it.
- Consequence: the column labels "Chain slews larger (real loads stretch the edge's tail)" and "Real loads at those slews −1.3 / −2.1 / −3.2" should not be read as measured causes. Only the first column is a measured cause.

**2. The interpolation part depends on the input driver, and it reverses under a linear ramp.** Measured, slow and typical.
- The fixed point solved on SPICE with an ideal load, against Liberty:

| Driver | Slow | Typical |
|---|---|---|
| buf_1-shaped input | 107.23 ps (+10.9%) | 68.345 ps (+11.3%) |
| Linear ramp | 89.35 ps (−7.6%) | 57.72 ps (−6.0%) |
| Chain-shaped input | 113.81 ps (+17.7%) | 72.12 ps (+17.5%) |

- The buf_1 figures reproduce the investigator's 106.44 / 68.341 with a different driver.
- Straight-line (bilinear) reading of SPICE's four grid values at the FO4 point, against SPICE there:
  - buf_1 shape: −8.0 / −9.7% (slow), −8.9 / −11.7% (typical).
  - Chain shape: −7.5 / −8.3% (slow), −8.7 / −11.5% (typical).
  - Linear ramp: −3.3 / −4.5% (slow), −4.8 / −7.0% (typical).
- Agreement with the table at the four grid points:
  - Linear ramp: −1.8 to −10.8% (slow), −1.3 to −12.1% (typical).
  - buf_1 shape: −1.4 to +5.3% (slow), −4.2 to +4.6% (typical).
  - Chain shape: −2.8 to +8.7% (slow).
- So "the tables are right at their grid points" holds only for a realistic, driver-made input. Within 3.2% is specific to the investigator's inv_1 driver; the buf_1 shape reaches +5.3% at (18.6 ps, 1 fF).
- The report's alternative check (line 39) inherits this dependence. It would need the driver fixed in its definition.

**3. Misquotation of the kit's release notes.** Report line 31 has Rev 0.1.0 naming an "'inv_1' active driver". The investigator's own kept dump (`sl-outputs\notes.txt` line 102) reads "'buf_1' active driver setting for all input pins". This matters: as written, the report makes its own inv_1 driver look like the characteriser's. Measured against that dump; I did not reopen ReleaseNotes.txt in the image myself.

**4. Wrong figure in the split table.** The slow "chain slews larger" entry is +5.7, but `summary2.txt` line 2 says +6.7. With +5.7 the row sums to 14.5, not the 15.5 it claims, while the "Left over" column still says 0. Measured (arithmetic).

**5. Wrong interval.** Line 1 says the first load interval is "1 to 39 fF". The index is 1, 23.4, 39 ... fF (`inspect_kit.txt` line 634; my `libinfo.py`), so the first interval is 1 to 23.4 fF. The FO4 load sits at 0.44 of it. Measured.

**6. Wrong ramp range.** Line 12 gives "−1.6…+0.8 %" for the ramp at Liberty's slew into the ideal load. `split_all.txt` has slow fall at −3.9% (93.124 against 96.917), and my run gives 93.127 ps, also −3.9%. The range is −3.9 to +0.8%. Measured.

**7. Wrong units.** Line 1 says "the other 3.9 to 4.9 points". Those figures are the chain against F, in percent of F. In points of Liberty, the part beyond interpolation is 15.5−10.1 = 5.4, 16.5−11.3 = 5.2 and 16.9−12.5 = 4.4 points. Measured (arithmetic).

**8. Minor inconsistency.** Line 34 says "a driven input matches the tables at grid points to about 1 %", while line 15 gives −3.2 to +3.2% for the same kind of comparison. Measured (against the kept outputs).

## Predictions (written in `work\predictions.txt` before my first simulation)

**The brief's premise about a larger inverter is false for this library.** The load axis scales with drive strength: inv_4's axis is 1, 93.6, 156 fF. Its FO4 load (42.2 fF) sits at 0.44 of its first interval, the same place as inv_1's. So I predicted the same error, not a different one.

- **P1 (narrower interval).** At a grid slew, SPICE at the middle of the second interval (31.2 fF) is within ±1.5% of the straight line between SPICE at 23.4 and 39 fF; at L in the first interval the line is low by 3–8%.
  - Second interval: 0.0 to −0.6% for every driver at both corners. Held.
  - First interval at L: −1.2 to −3.6% at 18.6 ps; −4.2 to −11.2% at 96.6 ps. The low end ran past my 8% at 96.6 ps.
  - At the middle of the second interval the table itself is "nearly right" under the buf_1 shape: −1.8 / −1.5% slow, −1.3 / −1.5% typical. Held.
  - A note against the report's framing: at the FO4 point the error is not only in load. Along slew alone, at grid loads, it is −1 to −8.8% depending on driver and corner.
- **P2 (inv_4, slow).** Bilinear error −6 to −11%; SPICE fixed point about 97–101 ps (+8 to +12%).
  - Got: bilinear −11.3 / −13.5% with the buf_1 shape and −10.5 / −11.7% with the chain shape. F with the buf_1 shape was 99.97 ps (+11.0%). Held, slightly larger than predicted.
- **P3 (driver).** Ramp interpolation error −2 to −4%, realistic −7 to −11%; ramp grid −2 to −12%; buf_1 shape within ±4%.
  - Realistic: held. Ramp: −3.3 / −4.5% at slow, −4.8 / −7.0% at typical, so larger than predicted at typical.
  - Ramp grid: held. buf_1 grid: one point at +5.3% and one at +4.6%, so not held.
- **P4 (another slew convention).** A ramp at 1.25× or 1.5× the index does not bring all four grid points within ±3%.
  - Held: 1.25× gives −3.9 to +8.6% and 1.5× gives +0.3 to +17.7% at slow. This rules out a different slew convention.
- **P5 (a load the characteriser added).** The implied extra load at the 1 fF grid points is under 0.3 fF.
  - buf_1 shape: −0.31 to +0.09 fF; chain shape: −0.42 to +0.19 fF. Held within noise, and the sign is mostly negative. This rules out a characteriser load of more than about 0.3 fF.

## What the report withstood

- The table part. Under realistic inputs, the straight-line reading of correct grid values is 7.5 to 13.5% low at the FO4 point. That holds for inv_1 at two corners and for inv_4, with two drivers that are not the investigator's (buf_1-shaped and chain-shaped). Liberty's FO4 is about 11% under a fine SPICE fixed point with ideal loads.
- The mechanism. The concavity is concentrated at the first load interval with slow input slew; the second interval interpolates almost exactly.
- The checks of the kept outputs:
  - The kit facts from the kept dumps: dates, revision, thresholds, derate, the two-transistor netlist, the model date, the "new versions of characterizer and simulator" quote.
  - The 7 to 12% bilinear range, the −3.2…+3.2% grid range, the F values and their percentages.
  - E2 −0.4…+1.3%, E3 111.63 / 111.64 ps.
  - Chain slews 15 to 23% above Liberty's, and the real-load charge figures (the report quotes the rising-edge value at each corner).
- The recommendation to size from the SPICE chain (111.6 / 71.5 / 47.7 ps) is true to its figures.

## What I did not check or run

- The fast corner (I ran slow and typical only).
- A real buf_1 instance as the driver with a tuned load. I used its output shape, time-scaled to each slew, as a waveform source, as a characteriser's active-driver mode does.
- Whether the chain's long-tailed edges are themselves caused by the real loads.
- ReleaseNotes.txt in the image, which I did not open myself (I relied on the kept `notes.txt` dump).
- The public issue page (#711). No web, as the brief says.
- The TimeSheet booking B0987 and the ledger, which I may not read.
- The 1p35, 1p50 and 1p65 V Liberty files.
