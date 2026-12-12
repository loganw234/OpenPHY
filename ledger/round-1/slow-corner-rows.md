# The 5 to 6 Gb/s rates at SG13G2's slow corner: what was found, and the rows that are the owner's (sixth writing)

Written by the lead on 2026-12-10. Verifier VS broke the first writing and found eight errors in the second,
eight in the third and seven in the fourth (planted ones included; its reports are in the scratch folder
slow-review). It read the fifth and found two more, and the sixth, where it found the one error the lead had
planted and none of the lead's own. This is the sixth as VS read it, with one note of VS's added in R2; section
6 says how it was checked. The counts of the lead's own errors given in the lead's ledger are the lead's
statement. This writing puts findings and choices; where the lead leans it says so and says on what. Nothing
here is the owner's decision. The lead has re-run none of the circuit figures; each names its source. Every
circuit figure below is from a schematic, not from an extracted layout.

## 1. What the plan says

- The owner, at the start (part, verbatim): "aiming for PCIe Gen2 (Gen1 would be an acceptable compromise for a
  first version)".
- PLAN.md line 101, the head of the paragraph and part of it: "**The lead's reading, which is the lead's and not
  the owner's.** ... this plan commits its first silicon to the 2.5 Gb/s he called an acceptable compromise and
  attempts 5 Gb/s on the same chip."
- O2, in the plan's section of decisions that are the owner's: "**O2. The first kit for silicon and the first
  rate.** Needed before round 2 ends." Under it, as the lead's recommendation: "First silicon commits to 2.5
  Gb/s by either route of D6 and attempts 5 Gb/s on the same lane." So the first rate is open, and his.
- The "wrong if" after D7: "round 1's cell work (parcels F1 to F4) shows that on SG13G2 at the slow corner the
  ring cannot reach 1.25 GHz with D13's margin, or the rotator and dividers cannot hand over eight clean phases,
  or the output stage cannot open an eye at 5 Gb/s into the pad and 50 ohm. Then the band, N or the first rate
  changes before anything else is built."
- D13: "until OpenPHY has silicon of its own, a frequency is claimed only at the slow corner, on a layout
  extracted with an extractor that has passed parcel X's check, and is reported beside the ratios others
  measured". The slow corner in the kit's files is ss, 1.08 V, 125 C. spec/targets.json, margin_d13:
  extraction_over_schematic 0.8432 ("from one reading of one chip ..., which is read once").
- D16: the pad model is "built from the library's capacitance figures [F 4.2], an assumed protection capacitance
  and 1 nH; the assumption is written in the targets file and marked as one." Its "wrong if": "parcel F3's eye
  at 5 Gb/s is set by something other than the pad network." The targets file: total 0.484 to 1.016 pF, "F3 must
  pass at the top of the capacitance range and reports the bottom"; the assumed 0.25 pF of protection is "About
  twice the 0.13 pF of the one design read that reached 6.25 Gb/s without an inductor."
- D21: "The generator's core is CMOS only." "*Wrong if:* F2 or F3 fails at SG13G2's slow corner in CMOS. Then
  that kit's plugin uses its bipolar devices, and the claim that one CMOS core serves every kit is narrowed to
  the kits where it was shown."
- The row of F2 (part): "At the slow corner: resolves the smallest input in the targets file within half a lane
  clock period at 1.5 GHz; ... its regeneration time constant meets the error rate the budget allots".
- The row of F3 (part): "At the slow corner, eye height and width at 2.5 and 5 Gb/s meet the targets file, with
  the phase-spacing and duty-cycle error the budget allots applied, and with de-emphasis of 3.5 and 6 dB."
- spec/targets.json: F2 resolve_within_ps 333.3, smallest_input_mv_pp 50.0, metastability_error_ratio 1e-13 ("an
  allotment: the lead's proposal ... nothing is measured behind it"); F3 eye_width_min_ui_simulated 0.9 (the
  same kind of allotment), applied clock errors 0.05 and 0.02 UI. spec/budget.py line 106: tx_bounded_ui_pp
  0.100, "phase spacing, duty cycle and pad settling together (F3)".

## 2. What was measured

By the gate-writers, with hand-made circuits (stubs), one night's work each, in the pinned image, on schematics.
Not by the parcels, which have not started.

2.1 Gate delay (fan-out of four), slow / typical / fast: 96.68 / 61.39 / 40.81 ps by the kit's timing file;
111.63 / 71.50 / 47.71 ps by a SPICE chain of the kit's cell (gate A's kept run). The SPICE chain is 15.5 to
16.9 percent above the timing file and the cause is not known. A second measure (five of the kit's inverters in
a chain, each driving the next and three more: GF1.md 01:28:54, and gate A's first look, which had 121.4) gives
121.3 ps slow. Gate A's table (GA.md 00:01:50) has, at slow, the plain chain 25.6 percent above the timing file,
two chains whose load copies are themselves loaded 13.9 and 14.2, and the arrangement that was kept (every load
drives three more copies) 15.5, which is the 111.63. That GF1's chain is the plain arrangement is the lead's
inference from its figure agreeing with gate A's to 0.1 ps; GF1 does not say what its load copies drive. So most
of the difference between the two measures is the arrangement's, and what is not explained is the 15.5 to 16.9
percent that remains. One bit at 5 Gb/s (200 ps) is 2.07 slow gate delays by the timing file and 1.79 by the
kept SPICE figure; at 6 Gb/s 1.72 and 1.49; at 2.5 Gb/s 4.14 and 3.58. The kit's timing files give the slow
corner at 125 C only.

2.2 The sampler (GF2-final.md). The gate's kept stub, loaded by four inverters, at the slow corner: +25 mV after
a full opposite decision reaches 0.9/0.1 of the supply 420.2 ps after the edge (408.5 ps at the other
common-mode end), against the line of 333.3. Loaded by a further copy of itself as well:

| condition | tau | 1.5 GHz: 0.9-0.1 / final d | 1.25 GHz: 0.9-0.1 / final d |
|---|---|---|---|
| ss 1.08 V 125 C | 55.21 ps | 440.0 ps / 6.657 mV | 454.4 ps / 1.921 mV |
| ss 1.08 V 85 C  | 63.36 ps | 446.6 ps / 8.727 mV | 458.1 ps / 2.926 mV |
| ss 1.08 V 27 C  | 81.43 ps | 456.6 ps / 12.42 mV | 464.9 ps / 5.202 mV |
| ss 1.20 V 125 C | 38.27 ps | 346.6 ps / 0.944 mV | 345.9 ps / 0.162 mV |
| tt 1.20 V 25 C  | 31.92 ps | 278.5 ps / 0.140 mV | 280.6 ps / 0.0175 mV |

("Final d": the smallest input above the balance point for which the first stage is right and full-rail just
before its own next edge.) At 1.08 V the circuit is slower cold than hot; -40 C was not run. Measured: chains of
copies of the sampler on alternate phases stop gaining after the first stage. Believed by GF2, not measured:
that a decision not taken by the reset edge becomes a wrong bit and never a metastable level passed on; the
output latch's behaviour for an input at the boundary was not probed. The kit's own flip-flop (sg13g2_dfrbpq_1)
takes 448 ps from its clock to 0.9 of the supply at the slow corner. The conversion of 1e-13 into a time
constant (an input spread uniformly over 25 mV either side, one evaluation phase) is GF2's, written into the
gate; by it 1e-13 needs tau under about 11 ps (333.3 / ln(1e13) = 333.3 / 29.93), and the stub has 55 ps at slow
and 32 at typical. The fast corner was not run.

2.3 The output stage (GF3.md). Before any stage was run (entry of 2026-12-09 22:25:47): an ideal 50 ohm source
with ideal de-emphasis into the gate's pad model at its top capacitance (1.016 pF, 1 nH, 50 ohm) gives at 5 Gb/s
0.9730 UI at 3.5 dB and 0.9554 UI at 6 dB; with the 0.07 UI of applied clock error taken off, 0.903 and 0.885
UI, against the line of 0.9. At the bottom capacitance (0.484 pF): 0.9826 and 0.9713 UI, so 0.913 and 0.901 with
the clock error off. Two hand-made multiplexers were tried at 5 Gb/s at the slow corner (NAND gates with
full-rate selects; then pass gates). Neither opened an eye: the second gave 12 to 16 crossings in 64 bits where
the pattern has 32. At 2.5 Gb/s at the slow corner the pass-gate stub's eye met every line (worst width 0.9264
UI), on a stub whose pad-capacitance control failed (three times the capacitance widened its eye by 0.0121 UI:
its de-emphasis switched early). The stub was then changed (each group's path scaled), and by GF3's entry of
2026-12-10 01:24:53 the changed stub passed the gate at 2.5 Gb/s: worst width 0.9068 UI at 6 dB, which is 0.0068
UI over the line (the faulty stub had 0.9305 at 6 dB); de-emphasis measured 5.51 dB for 6, "0.01 dB inside the
proposed tolerance"; the control's closure 0.0356 UI, inside the hand model's band of 0.0165 to 0.0384. That run
is not a kept control either (the gate changed after it); the final runs were started at 01:25. Nothing was run
at 3.125 Gb/s, at typical, or cold. The same entry computes the ideal source again with the clock rule now in
the gate, in which a duty error common to the four clocks costs an ideal source nothing and one clock 0.05 UI
late costs 0.05 UI: 0.9053 UI at 5 Gb/s, 6 dB, top capacitance, "not the 0.885 of adding 0.07". By the same rule
3.5 dB gives 0.9730 - 0.05 = 0.923 (arithmetic; GF3 gives the 6 dB figure only). GF3: "Neither is a stage's
measurement." This report was added to the gate tonight at the lead's request, and the rule in it for how a
clock error moves a bit boundary is GF3's writing; whoever's it is, it is a way of counting and not a
measurement.

2.4 The rotator (GF4.md, to 2026-12-10 01:30:31). The hand-made interpolator, after two changes, steps over its
first codes (2.05 to 3.72 ps a code against 2.41, after a first move of 6.79 ps that GF4 marks "from the start")
but over codes 0 to 31 it is not monotonic: code 15 to 16 moves -54.7 ps ("The binary weights do not add"). Its
quick part run fails four checks (1a, 1b, 1c, 2a): the deviation over the turn is at least 42.8 ps against a
line of 4.63, about nine times; 2a's faults include one runt; the interpolating node swings 0.01 to 0.84 V only.
GF4 reports no passing stub, and believes the circuit and not the gate fails 1a, 1c and 2a. Run at the slow
corner at 1.62 GHz only.

2.5 The ring (GF1.md). The kept stub (symmetric p loads, regulated 1.2 V) reaches 2.326 GHz loaded at the slow
process and temperature (2.285 with fingers), against 1.919; on the 0.9 V option 1.245 GHz, under the line. Its
phase spacing under mismatch was 0.0126 of a period at 1.62 GHz against the line of 0.0075. A larger stub
(widths times four, six instances a device; stage input 99.66 fF where the first had 24.96) gives 0.00678,
0.00672 and 0.00664 of a period at 1.25, 1.5 and 1.62 GHz (01:22:37), under the line "narrowly": the line lies
inside each figure's 90 percent band (at 1.62 GHz, 0.00550 to 0.00848), and the measured figure is 17 percent
above GF1's own fit. That run was of spacing only. A stub with widths times four reached 2.916 GHz at 1.2 V in
an earlier run (23:58:33); the six-instance version's reach has not been run. Its cost has not been measured
either: it is four times as wide (VS's estimate, scaling the first stub's 7.86 mW at 1.25 GHz with width, is
about 31 mW a ring), plus the area.

2.6 The loop model's latency (M.md; parcel M, not yet merged). M counts latency in words of 20 bit times and its
setting uses 2. Round 1 (22:51:09), at the levels the gate then held: "Three words miss the spread-off line on 7
of 16 runs." Round 2 (00:54:19), at the two levels the gate now holds, in rate runs on seeds that are not the
gate's: "3 and 4 words miss nothing at the held levels; 5 misses spread-off on 39 of 64"; and "Believed: that
latency 4 words would pass the gate as it now is (not run on the gate's seeds)." A lane period is 4 bit times at
divider 1, a fifth of a word; no run has a latency that is not a whole number of words.

## 3. The lead's reading

R1. Neither "wrong if" (D7's, D21's) has fired in its own terms: both speak of the parcels' work and only stubs
exist. The first rate is O2, open, the owner's. What supports 2.5 Gb/s so far is thin: two runs of the output
stage's stub that met the lines, the first on a stub whose control failed and the second 0.0068 UI over the
width line, neither a kept run of the gate as it now is; and the ring and the rotator are open at every rate
(R5).

R2. Two lines are out of reach of every stub tried, and one of them of an ideal source too by one way of
counting; both are the lead's own allotments. F3's width at 6 dB at 5 Gb/s, at the top of the capacitance range
where F3 must pass: an ideal source is 0.015 UI short of the line if the applied clock error is added (0.885)
and 0.005 UI inside it by the gate's clock rule (0.9053). The lead's lean, not a finding: no real stage fits in
0.005 UI (the one stage that has passed anything, the changed stub at 2.5 Gb/s, has 0.9420 UI at 6 dB with no
clock error where the ideal source has 0.9776: it takes 0.0356 UI there, which is 14 ps, and would be 0.07 UI of
a 5 Gb/s bit if it took the same time there; from GF3's run kept aside as build/gf3ctl_second, which the lead
read after VS's fifth report; VS notes that the ideal figure is for a pattern of order 7 and the stage's run for
one of order 6, and that this 0.0356 is not the control's closure in 2.3, which happens to be the same size). At
3.5 dB the two countings leave 0.003 and 0.023 UI; by the second an ideal source has room there; whether a real
stage has is not shown either way. F2's 1e-13, as GF2 converted it: out of reach at slow and at typical. Apart
from the lines, the stubs' results are evidence, weak but real, about these circuits on this kit at this corner:
two closed eyes at 5 Gb/s, which a shortfall of 0.003 UI does not explain, and a regeneration time constant of
55 to 81 ps.

R3. F2's resolve line is missed at the slow corner by the kept stub (420.2 against 333.3 ps) and met at typical
(278.5). If a retimer takes the answer a whole lane period after the edge (666.7 ps at 1.5 GHz), the worst
figure measured (456.6 ps, cold, with the heavier load) leaves 210.1 ps on the schematic; scaled by the targets
file's 0.8432 for extraction it is 541.5 ps and leaves 125.2 ps (that figure is a ratio of ring frequencies from
one chip; using it on a sampler's delay is an assumption). Both before the retimer's setup, which nobody has
measured. What retiming costs: a new cell, unmeasured (the kit's flip-flop takes 448 ps from clock to output at
the slow corner, so the stage after it has a timing question too); a hold race against the output latch's next
update, which starts at that same edge; one lane period more latency in the receive loop, which is a fifth of a
word in M's model and has not been run (2.6); and nothing for the dead zone, which is fixed in the evaluation
phase.

R4. What may be a real limit of static CMOS on this kit: a last multiplexer whose bit is 1.8 to 2.1 slow gate
delays (the kept SPICE figure and the timing file). Belief, from the count and from two failed stubs. VS read
public pages (the lead has not) and reports: a lecture's rule of thumb that a 4-to-1 CMOS multiplexer reaches
"potentially" about two gate delays a bit "with low fanout", which puts the slow corner at the margin and
typical inside it; one paper (TI, 2005, 6.25 Gb/s, 0.13 um) with the last multiplexer and the driver in
current-mode logic of MOS transistors, and one vendor's page with the driver so; neither bipolar; VS could not
find at what corner either was shown.

R5. Open at every rate, the 2.5 Gb/s of the lead's recommendation included, because the ring and the rotator run
at 1.25 to 1.62 GHz whatever the divider: a rotator stub that is about nine times off its line and makes a runt,
and a ring whose phase spacing is met only narrowly and only by a stub four times as wide, at a cost in power
and area not yet measured. The spacing bears on F3 as well. With the first stub's 0.0126 of a period it is
0.0504 UI at divider 1 against the 0.03 the budget allots the ring, 0.02 UI more off the 5 Gb/s eye than F3
applies; at divider 2, 0.0252 against 0.015. With the larger stub's 0.00664 to 0.00678 it is inside both.

R6. The kit's slow corner (125 C) is not the worst condition measured for the sampler: at 1.08 V it is slower at
27 C. No other cell has been run cold. The kit's timing files have no cold slow corner, so the process profile,
from which every generator sizes, cannot see one as it stands.

## 4. Rows that are the owner's

For each: the choices found, what each costs, and what measurement would decide. The lead's lean is marked.

Q0. The first rate (O2, "Needed before round 2 ends"). Nothing found settles it. What 2.5 Gb/s rests on tonight:
two output-stage runs that are not kept, the second 0.0068 UI over its width line; no working rotator; a ring
whose spacing is met only by a stub four times as wide. All on schematics. The width at 2.5 Gb/s rests also on
how the clock error is applied, which is choice (0) of Q2.

Q1. F2's row. As the gate stands F2 cannot be passed by the stubs tried, at the slow corner or at typical.
- (a) Keep the row's words and change only the conversion: take the spread of the input at the sampling point
  from the link model (parcel M's) in place of a uniform one. Changes no row, only the gate's authority, and
  keeps a time-constant line. It may still fail. It rests on M's link model, which nothing yet holds to
  hardware. The edge samplers of D9's loop would need an allotment of their own under it: at a crossing the
  input is near zero far more often than a uniform spread says, and a wrong edge decision is noise in the phase
  detector, not a bit error.
- (b) GF2's restatement. Resolve: the smallest input is right and full-rail when a retimer takes it a lane
  period after the edge; the half-period time stays as a report. Error ratio: a line on the final-decision
  input, its value from the link budget as a loss of eye opening; plus a separate check kept for the edge
  samplers, with the output latch's own regeneration measured. Costs: R3's list; the row's words change
  ("regeneration time constant"); and the budget may not close, since cold at 1.5 GHz the final-decision input
  is 12.42 mV, half of the 25 mV either side.
- (c) Leave the row and accept that F2 fails at this corner, which is D21's "wrong if" in its own terms once the
  parcel has tried.
What would decide between (a) and (b): the retimer measured at the cold slow point; the output latch's
regeneration; M's model with a fifth of a word more latency; (a)'s conversion computed once M's link model is
merged. The lead leans to (a) first, because it changes nothing of the owner's and can be computed; this is a
lean with no measurement behind it.

Q2. F3's width line at 5 Gb/s. As set, at 6 dB at the top capacitance an ideal source has between 0.015 UI too
little and 0.005 UI to spare (2.3); the lead's lean is that no real stage can pass it. At 3.5 dB the room is
0.003 or 0.023 UI. Choices:
- (0) How the applied clock error is counted: added to the eye's closure (0.07 UI), or passed through the clock
  rule now in the gate, by which a duty error common to the four clocks costs nothing. This alone decides
  whether an ideal source can meet the 6 dB line. The second counting spends none of the budget's duty allotment
  at F3 while budget.py keeps that allotment inside the transmitter's 0.1 UI. It is not written in
the targets file, and must be, whichever is chosen. A real stage is given the error in the same way: "one clock
moved the whole 0.05 UI either way, all clocks' duty cycle moved 0.02 UI either way", the worst of sixteen such
arrangements (the gate's README, which lists as not run "Duty-cycle error that differs from clock to clock, and
phase arrangements that split the budget among clocks"). The sixteen are searched at 5 Gb/s and 6 dB when that
rate is run, and the worst found there is used for the other eyes; when 2.5 Gb/s alone is run they are searched
at 2.5 Gb/s (check.py line 613). The run that passed was of the second kind: its sixteen gave 0.9068 to 0.9135
UI against 0.9420 with no clock error, so the arrangements took 0.0285 to 0.0352 UI. So the choice bears on the
one passing result at 2.5 Gb/s too: with the whole 0.07 UI counted against it that stub would have 0.872 UI,
under the line (arithmetic on the run's figures).
- (a) Re-allot the budget, shown whole: raise the transmitter's bounded allotment and take it from elsewhere,
  with the link's total (eye_width_at_ber 0.7593) shown to close or not.
- (b) Design the pad with the lane, as D16 says: a smaller protection capacitance or inductive peaking, studied
  and measured.
- (c) Hold 6 dB at 2.5 Gb/s only, and 5 Gb/s at 3.5 dB. Whether a 5 Gb/s link may be run at 3.5 dB alone under
the standards the plan aims at has not been read by anyone here. (VS saw a search tool's summary of one vendor's
guide that offers 3.5 and 6 dB as settings at that rate; it read neither the guide nor a standard.)
- (d) Lower the applied clock error or the assumed capacitance. This moves an assumption to fit a line.
Withdrawn: the lead's own idea in the second writing (hold the stage to what it adds against an ideal source).
VS broke it five ways; the plainest is that GF3's faulty stub, whose de-emphasis switched early, widened its eye
with more capacitance and would have passed. Whatever is chosen: the height lines stay absolute, the
three-times-capacitance control stays on the absolute figure, and with the first ring stub's spacing (R5) a
further 0.02 UI goes; with the larger stub's, none. The lead has no lean it can support among (a) to (d); (a)
and (b) can be worked in parallel as measurements.

Q3. D13's slow corner. The choice is whether claims gain a cold point at the slow process and low supply. What
would decide: each cell's stub run at 1.08 V at 27 C and -40 C. The time is not known (the output stage's
passing control alone took 1891 s; the rotator's stub does not work yet, so running it cold measures nothing). A
cold corner also needs a cold figure in the process profile, which is a change to parcel A, not only runs; and
since the kit's timing files have none, it would come from SPICE, which stands 15.5 to 16.9 percent from the
timing file at the corners that have both (Q6).

Q4. How the attempt at 5 Gb/s goes on. What the plan pre-sets, when its conditions fire: D7, "the band, N or the
first rate changes"; D21, the SG13G2 plugin "uses its bipolar devices". Neither has fired. The choice now is
whether to measure the alternatives before a parcel fails rather than after: a last stage in current-mode logic
of MOS transistors, one that multiplexes in the driver's own segments, and the kit's bipolar route, side by side
at the slow corner hot and cold. Costs: a study parcel's time, on the same machine and in the same days as the
parcels; static current in any current-mode stage; and a bipolar stage is a second family of circuit to generate
and check. The lead leans to measuring, so that a firing finds figures for every route the plan names.

Q5 (a notice, not a choice). The rotator and the ring's spacing are open at every rate (R5): the rotator stub is
about nine times off its nonlinearity line and makes a runt; the ring meets its spacing only at four times the
width. Parcels F1 and F4 carry them; nothing is asked of the owner yet. If parcel F4 cannot hand over eight
clean phases, that is D7's "wrong if" in its own terms.

Q6 (a notice). The gate delay in the process profile, from which every generator sizes, is the timing file's;
the kit's own SPICE gives 15.5 to 16.9 percent more on SG13G2 at all three corners, by a cause not found. Gate
A's line for that kit was widened from the plan's 15 to 20 percent to let a correct tool pass (a line moved
after its figures were seen; the targets file marks it as the owner's to overrule, and it is put to him with
this writing, not before). It bears on every rate.

## 5. Not done

- No circuit figure re-run by the lead. No run of any cell at -40 C. Nothing at the fast corner for the sampler.
- Nothing on an extracted layout.
- The retimer's setup and hold; the output latch's regeneration; a fifth of a word more latency in parcel M's
  model.
- The output stage at 2.5 Gb/s on a stub whose control passes; anything at 3.125 Gb/s.
- The cause of the 15.5 to 16.9 percent between the SPICE chain and the timing file.
- The public pages VS cites, by the lead.

## 6. How this writing was checked

Six passes by one verifier (VS, an agent told to refute), each on a copy in which the lead had planted errors
whose key was hashed in the lead's ledger before the copy was made. VS found all thirteen planted errors (3, 2,
3, 3, 1, 1). Of the lead's own it found, by the lead's count, 10, 6, 5, 4, 1 and 0. Its last line on the sixth:
"Section 4 is fit to put to the owner once 0.9315 is corrected to 0.9135"; 0.9315 was the lead's plant in VS's
copy, and this text has 0.9135. Added after VS's last read: the note in R2 that begins "VS notes", which is VS's
own. VS checked quotations and arithmetic against the gate-writers' ledgers and files; it ran no circuit, and
neither did the lead.


## 7. The owner's answer to Q0 (added 2026-12-10, after the sixth writing; not read by VS)

Logan, 2026-12-10 about 03:56, whole: "Try for 5Gb/s, accepting 2.5 if unable". Q0 is answered: the first
cells are built for 5 Gb/s, and 2.5 Gb/s is accepted if 5 cannot be reached. Q1 to Q4 are not answered by
it. The lead's reading of it is in the lead's ledger under the same date.

Logan, 2026-12-10 about 04:20, whole, to the lead's question whether the sampler is judged at 5 Gb/s's clock
(400 ps) or held to 6 Gb/s's (333 ps): "Hold to 6 if able, settling with 5 if unable". F2's row stands as
written, with the step down to the clock of 5 Gb/s accepted in advance. The lead's reading of it is in the
lead's ledger under the same date. Q1's choices (a) to (c) are not answered by it.
(Correction: "about 04:20" in the paragraph above should read "about 04:14"; the lead guessed the time.)
