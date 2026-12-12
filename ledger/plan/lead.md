# Plan review: the lead

## 2026-12-09 18:05:25 -0700 | Plan of record, draft 1, goes to three reviewers before the owner sees it

**Where things stand.** Both surveys are finished and verified. The lead wrote `research\FINDINGS.md` from the
twenty-two reports, and then `PLAN.md`, draft 1, from the findings. The method puts a plan of record past a
verifier before the owner is asked to approve it, and the lead's records go past one too. The findings file is
the lead's record, so it is checked in the same pass.

**Decision: three reviewers, each with one job.**
- PV1, Sonnet: citations, arithmetic and consistency. Every statement in the draft that cites the findings is
  checked against them and against the reports beneath; every number is recomputed; the owner's words are
  compared with the ledger; and a sample of the findings file's own marks is checked against the verifiers'
  reports. No web.
- PV2, Opus: the design. It is told to refute the direction and every line marked as the lead's own judgement,
  to find what is missing, and to say whether round 1 is the right first round. Opus, because this is the
  judgement-heavy part: it has to weigh an architecture against a literature, which is the "more complex work"
  the owner named.
- PV3, Sonnet: the method and round 1's feasibility. The draft against ParcelRound's before-dispatch checklist;
  and whether the three published rings, the open tools and the test vectors that round 1 needs exist as the
  draft assumes.

**The control.** The reviewers read a copy of the draft in the session scratch folder, not `PLAN.md`. The copy
differs from the draft in places the lead chose, and the key is in the lead's scratch folder, written at 18:04
before dispatch. The key and the count are disclosed here when the reviewers have reported. `PLAN.md` in the
repository stays the true draft throughout, so that the owner never opens an altered file.

**Rules for this pass** are in `README.md` here. They fold in what the surveys taught: a brief overrides the
rules file; fetched text may be kept while working and is deleted before reporting; a table from a PDF is read
two ways.

Measured: the files named exist; the copy differs from the draft only in the chosen places (by `diff`).
Believed: nothing.
For: the owner, the reviewers' reader

## 2026-12-09 18:07:27 -0700 | Three reviewers dispatched on draft 1

All three reviewers were started in one message after the opening entry above, at about 18:06.

- PV1, Sonnet: citations, arithmetic, consistency, the owner's words, and a check of the findings file's own
  marks against the reports. No web.
- PV2, Opus: the design. Eleven questions put to it, and every line marked as the lead's judgement.
- PV3, Sonnet: the draft against ParcelRound's before-dispatch checklist and HonestFramework; and whether the
  rings, tools and test vectors round 1 depends on exist as the draft assumes.

Each reads the copy in the session scratch folder (`plan\draft\PLAN-draft-1.md`) and is told not to open the
repository's `PLAN.md`, this file, or another reviewer's files. PV2 and PV3 are also kept out of the survey
ledgers' lead files; PV1 is allowed them, because it checks the owner's quoted words against the entries where
they were first recorded.

The earlier ledger watch ended at 18:02 and is not re-armed: the harness tells the lead when each reviewer ends.

Measured: three reviewers started; the briefs are in the transcript.
Believed: nothing.
For: the owner

## 2026-12-09 18:24:22 -0700 | Three reviewers report: draft 1 does not stand; key disclosed; the lead's slips and decisions

**All three reviewers have reported on draft 1** (their ledger stamps: PV2 18:15:52, PV1 18:17:57, PV3 18:19:11).
The lead read each report in full. Draft 1 does not stand: the design reviewer would not approve it, and the
lead agrees with its two gravest findings.

**The control, now disclosed.** The copy the reviewers read differed from `PLAN.md` in three places, written
down at 18:04 before dispatch:
- a. D5 table, SG13G2 at 5 Gb/s: the copy said N=2; the rule and the true draft give N=4.
- b. O1: the copy said "CERN-OHL-W has been used for a fabricated chip"; the findings say a design under
  CERN-OHL-S exists and that fabrication is not established.
- c. Section 2 item 2: the copy swapped the two silicon ratios (0.69 to sky130, 0.53 to SG13G2).
PV1 caught all three, each at the altered part. PV2 caught a and c; b is a licence line and outside its job.
PV3 caught a and c; b likewise outside its job. No reviewer was told that anything was planted. So every
reviewer caught every altered line within its remit: seven catches of seven.

**What the reviewers found that is real.**
- PV2 (design, Opus), two it classes as fatal. (1) D6 covered the lower rates by sending each bit two or four
  times on a lane built at N=4, so every "committed" rate ran the clock phases and the output stage at 5 to
  6.48 Gb/s raw, and the recommendation to commit to 2.5 Gb/s and attempt 5 had nothing behind it. (2) D8 put
  the clock-recovery loop's logic at the word rate; at 5000 ppm the phase must move 0.1 UI per 20-bit word, and
  the 0.13 um loop the findings cite tracks about 972 ppm by its own figures. Also: the gate-delay rule is the
  wrong thing to gate on; a gate-delay time-to-digital converter alone gives 4 to 10 ps of jitter; eight phases
  at this band favour a regulated ring on SG13G2; the 0.6 factor is a placeholder; the transmit side's spread
  spectrum and what a group of lanes may mix are missing; round 1's gates could not fail usefully; a list of
  twelve omissions, the first being how analog layout is generated at all.
- PV1 (citations): of 76 cited statements, 41 hold, 23 say more than their source, 5 are wrong (three of them the
  planted ones), 4 are in no source. Of 79 items of the findings file checked, 63 hold, 11 say more than their
  report, 1 is wrong, 4 carry too strong a mark. The owner's quotations are exact, but one is cut mid-sentence
  and two "working rules" are the lead's paraphrase under a heading that says verbatim.
- PV3 (method and feasibility): parcel B cannot be done as written (the gf180mcu project published no simulated
  figure; the SG13G2 ring's source is in a submodule on a host that did not answer, under a GPL-3.0 licence
  text; the sky130 figure is a comment in a Verilog file with no testbench); the shared facts have no single
  owning file; parcel A's gate does not define the delay it tests; the plan does not name the effects the owner
  should be asked about (administrator installs, a 4 GB image and 20 GB of disk, three third-party downloads,
  where the ledger lives); the verifier's re-check and two standing rules are missing from section 7.

**What the lead checked itself before accepting PV2's sources.** Read on the source's own text, two ways for
the PDFs (default and `-raw`):
- Sonntag and Stonick, JSSC August 2006: "the frequency integrator only gets to move the DPC once every 8 UI"
  and "can change the input to the DPC by 3.98 bits every 8 UI", on a 9-bit controller. 3.98 / (8 x 512) is
  972 ppm. The paper presents this as the limit that follows from the register widths its authors chose for
  their target, not as a limit of the architecture. PV2's figure holds; "the design tracks about 972 ppm" is
  the fair wording.
- Hanumolu, Wei and Moon, JSSC February 2008: "a maximum frequency tolerance of about 490 parts per million"
  for a conventional interpolator loop with typical parameters; and "the recovered clock jitter degraded to
  28 ps". The paper goes on: "This rather large recovered clock jitter is because of a larger than expected PLL
  bandwidth", 32 MHz against a 6 MHz target. So PV2's "paid for its range" says more than the paper: the
  authors put the 28 ps down to a missed bandwidth, not to wide tracking as such.
- The SG13G2 ring report, chapter 7: "not yet justified", "the extraction is capacitance only", post-layout
  188.8 / 169.3 / 209.8 MHz at typical, slow and fast, "measured 0.97, predicted 6.93". All as PV2 said.
  130.8 / 169.3 is 0.77: the chip ran below its own slow-corner extraction.
- PV1's corrections to the findings file, against the reports it names (V2 claims 11 and 13, T6 3.1a and 3.1b,
  T2 line 12, V3 claims 3a and 4, T5, V4 A1): all as PV1 said.

**The lead's slips, as caught.**
1. D6's bit repetition was the lead's own idea, marked as such, and it emptied the plan's main recommendation.
   The lead wrote "commits to 2.5 Gb/s" without working out what speed the circuits would run at.
2. D8's "loop logic at the word rate" was written without the one multiplication that shows it cannot work.
3. D5's rule was presented as the way the generator chooses, and round 1's gate C was "reproduce the lead's
   table": a gate whose authority was the lead's own script, which was not in the tree.
4. Two things in the findings file came from the lead's memory and from no report: "an LC PLL" for the
   reference chip (item 49) and "Ethernet switch" (item 67). One figure in it was wrong (the gf180mcu pad pole).
5. The owner's sentence on the GPU was cut at a comma and closed with a full stop.
6. **A false statement to the owner at about 18:08.** The lead told him it had "spotted one real typo": that
   the plan's 238 ps for gf180mcu should be 248. It should not. The findings give 238 to 248 ps at 5 V (two
   libraries) and 333 to 345 at 3.3 V, and the plan's "238 to 345" spans both. The lead said it from memory
   without opening the file. To be corrected in the next message to him.
7. The earlier report to the owner that parcel B would use "three published rings": none of the three is
   usable in the way the draft assumed. The surveys had not looked at whether the rings' sources were public,
   and the lead did not ask before building a parcel on them.

**Decisions, before draft 2 is written.**
- Bit repetition is dropped. The frequency plan becomes one oscillator band with per-lane division, so that
  the datapath always runs at the line rate. With N=4 and division by 1, 2 or 4 the same band of 1.25 to
  1.62 GHz gives all ten rates (script: `research/plan_numbers.py`, block 3).
- The clock-recovery loop is split: slow arithmetic may run decimated, and a phase accumulator runs at the
  rotator's own clock. The rotator and that accumulator are named as a hard cell.
- The gate-delay rule is kept as a first screen and stops being a gate.
- The first oscillator on SG13G2 is a regulated ring; LC becomes a side branch. This takes PV2's judgement,
  marked as a reviewer's judgement, with a measurement in round 1 that can overturn it.
- 0.6 is called a placeholder. The plan proposes a small calibration tape-out before the lane; spending is the
  owner's.
- Round 1 is rebuilt around a behavioural model of the loop and link, and slow-corner feasibility of the three
  hard cells on SG13G2, with gates that have an outside authority. The ring-calibration parcel is cut down to
  what is public: the gf180mcu ring (its extracted netlist is published under Apache-2.0).
- sky130 stays the second kit at the level of profiles and sized schematics, not extracted layout, until
  SG13G2 cells are measured. This is PV2's recommendation and narrows what the lead had proposed.
- The findings file is corrected in place (17 places), with a note in its section 12.
- Not accepted as written: PV2's "if 5 Gb/s fails, every lower rate fails with it" (a repeated bit does relax
  the eye and the phase-error budget; the point that the phases and the last stage run at the raw rate stands);
  PV2's reading of the 28 ps (above). PV3's "the Owns column lists directories": at plan level a directory is
  what can be named; the briefs will list files.
- Draft 2 goes back to the same three reviewers, as the method asks ("the verifier re-checked that"), again as
  a copy with altered places and a key written first.

**Cost of this pass so far:** PV1 322,047, PV2 188,515, PV3 272,877 tokens: 783,439, by the harness's notices.

**Scratch folders, by the lead's listing at 18:35:** PV1 holds its four scripts and `entry.txt`; PV2 holds
`calc.py` and `entry.txt`; PV3 is empty. PV3 disclosed one slip: a `cat` of PV1's ledger file sent to
`/dev/null`.

Measured: the three reports read in full; the quoted phrases above read by the lead on the sources; the
script's output; the listing.
Believed: PV3's readings of the ring repositories and of the tool container's documentation (one reading each).
For: the owner

## 2026-12-09 18:30:59 -0700 | Draft 2 written; it goes back to the same three reviewers

`PLAN.md` is now draft 2, written from the three reports and the decisions in the entry above. The numbers in
it come from `research/plan_numbers.py`, which is in the tree with its output beside it.

**Two corrections to the lead's entry above** (the ledger is append-only, so they go here):
- That entry gives the lead's listing of the scratch folders as "at 18:35". The entry itself is stamped
  18:24. The listing was made at about 18:22, and the 18:35 was not from the clock.
- That entry says the findings file was corrected in "17 places". Counted: thirteen items, four rows of table
  2.3, and the tables of sections 4.1 and 4.2.

**The re-check.** The same three reviewers are continued, each with its own earlier context, and each is asked
three things: whether each of its findings was answered; what is wrong in the new text; and its own job done
again on draft 2. They may now read each other's reports, since draft 2 cites them. They still may not open
this file, the lead's scratch folder or `PLAN.md`. They read a copy, `plan\draft\PLAN-draft-2.md`, and the key
for it was written at 18:30 before this entry.

Measured: `diff` of the copy against `PLAN.md` shows only the chosen lines; the script runs and its output is
saved.
Believed: nothing.
For: the owner

## 2026-12-09 18:56:21 -0700 | Re-check of draft 2 read; key disclosed; draft 3 written and sent for a third, narrow pass

All three re-checks of draft 2 are in and read in full: `research/plan-review/PV1-recheck.md`, `PV2-recheck.md`,
`PV3-recheck.md`. PV2 would approve with named changes. PV1 and PV3 each say one more short draft. `PLAN.md` is
now draft 3.

**The key for draft 2** (written at 18:30 before dispatch, in the lead's scratch until now). The reviewers'
copy differed from `PLAN.md` in three places:
- a2. Section 2 item 7: "0.01 of a bit time" for 0.1. Caught by PV1 (finding 1) and PV2 (part A, PV2-2).
- b2. Section 2 item 8: the SG13G2 ring repository's licence as "Apache-2.0" for GPL-3.0. Caught by PV1
  (finding 3) and PV3 (finding 1).
- c2. D12: the two ring figures swapped. Caught by PV1 (finding 2) and PV2 (part A, PV2-6).
Within remit: PV1 three of three, PV2 one of one (and c2, outside it), PV3 one of one. No reviewer was told.

**The lead's slips, as the re-check and the lead's own checks found them.**
1. O9 quoted the owner's long-run rule cut at "to monitor", inside quotation marks, with a full stop. The rule
   goes on "rather than them, but they should still verify and test as much as they can quickly". The lead had
   opened the file to check the quotation and copied only its first lines. PV3 caught it. This is the second
   time the lead cut an owner's sentence (draft 1 cut the GPU sentence at a comma).
2. Draft 2 marked "32 MHz against a target of 6" as resting on PV2's report, which did not carry it. It was the
   lead's own reading of the paper. PV1 caught it. The figures are right (the paper's text, lines found again).
3. Draft 2 put [F 21] on a sentence half of which was PV2's judgement, [F 30] on a point from PV2, and used
   three marks it never defined.
4. Draft 2 gave PV1's count as 76 statements; 73 carried a verdict.
5. Draft 2 called the calibration chip "PV2's proposal ... taped out in round 3". PV2 had said round 2.
6. Draft 2 compared the gf180mcu ring with "0.240 ns per stage" in one place and "120 ps per stage" in another.
   They are the same fit: a period slope and a delay.
7. The lead's script printed a plate capacitance of 0.00: the constant was wrong by its units. Its own output
   showed it and it was fixed before anything quoted it.
8. Draft 2 said that reproducing 972 ppm would test the model. Both PV2 and PV3 showed it is arithmetic.

**What the lead checked itself, on the source's own text, before using it.**
- The owner's quotations in section 1: found in the session transcript as typed messages (the first, and the
  working-rule answers, which no reviewer could reach).
- The long-run rule: ParcelRound `METHOD.md` on `origin/main`, the whole sentence.
- The USB compliance log and the TI clocking note that PV2 found: the lines PV2 quotes are there.
- The 0.13 um loop's Table II: the page rendered at 220 dpi with the Ghostscript already on this machine and
  read by eye. K_DPC 1 UI/2^9, K_V 8 x .54 = 4.32, K_PD 10.6 per UI, phug 2^-3, frug 2^-12, 2^-11, 2^-10,
  N_EL 18. PV3 had the same values and wrote the last symbol as NFL.
- The linear loop from that table: `plan_numbers.py` block 12 gives 1.08, 1.97, 3.56 dB and 1.65, 1.85,
  2.21 MHz. PV3's deleted scratch script gave the same.
- The container runtime: `docker --version` and `wsl -l -v` on this machine. Docker Desktop 29.2.1 is
  installed and running. PV3's finding that an administrator install is needed does not apply here.

**Where the lead did not follow a reviewer.**
- PV2 calls the paper's three bandwidth and peaking pairs measured. The paper's captions read "Calculated".
  They are used as a check of the model's arithmetic.
- PV2 asks that the model also reproduce the second paper's 2500 ppm at 20 kHz in the first wave. Deferred to
  the second wave, and only if the first structure fails: it is a different loop, and its parameters did not
  survive text extraction.
- PV3 works a plate capacitance of 37.8 aF per square micron from the kit's stack file and finds the kit's
  Magic file at 67.2 and 73.9. With the gap read as 0.96 - 0.42 = 0.54 um the hand figure is 67.22, and 73.947
  is 67.225 x 1.1. The reading of the file format is the lead's recollection and is not sourced; the agreement
  to four figures is the evidence. PV3 is asked to settle it on the file.

**Decisions in draft 3.** A budget before every pass line. The model's gate on the paper's curves, with doubled
latency as its control. A fourth cell parcel for the rotator and dividers. The cell parcels read their pass
lines from the budget and no longer wait on the model. The extraction check rewritten with a resistance check
and narrow wires. A design margin from the one SG13G2 chip. The calibration chip at the end of round 2. Gates
written by the lead and run against a failing stub before a brief goes out. The findings file's three standing
limits lettered, so that an item number means one thing.

**Scratch.** The lead's fetched files (one web page, the paper's PDF copy and two page images) are deleted.
PV1's folder holds eight scripts and its entry text; PV2's two scripts and its entry text; PV3's is empty. No
fetched text is left in any of them.

**Cost of the re-check.** PV1 240,170 tokens, PV2 264,311, PV3 180,326: 684,807. With the first pass
(783,439) the plan review stands at 1,468,246. The lead's own use is not in these figures.

**Next.** Draft 3 goes to the same three for one narrow pass on what changed, again as a copy with altered
places; the key was written before this entry.

Measured: the reports are on disk and were read whole; the script runs and its output is saved; `diff` of the
copy against `PLAN.md` shows only the chosen lines.
Believed: the reading of the stack file's 0.96 um.
For: the owner

## 2026-12-09 19:08:11 -0700 | Third pass read; draft-3 key disclosed; draft 4 written; its changes go to a diff check

All three third-pass reports are on disk and were read whole: `research/plan-review/PV1-pass3.md`,
`PV2-pass3.md`, `PV3-pass3.md`. `PLAN.md` is now draft 4. No reviewer has read draft 4's changes; the plan's
header says so.

**The key for draft 3, disclosed.** The reviewers' copy differed from `PLAN.md` in three places, written down
before dispatch (`plan-key.txt` in the lead's scratch):
- a3. D13: "1.62 and 1.82 GHz for a 1.25 GHz oscillator". True: 1.92. Remit: PV1, PV2.
- b3. Section 2 item 8: the USB log's slope limit as "1520 ppm per microsecond". True: 1250. Remit: PV2, PV1.
- c3. Section 2 item 10: the second 8b/10b table agrees "on 266 of the 268 code words". True: all 268.
  Remit: PV3, PV1.

**Who caught what.** PV1: a3, b3 and c3, three of three. PV2: b3; it did not mention a3, and its report quotes
1.92 from parcel F1 three times without remarking that D13 said 1.82. PV3: c3, and b3 outside its remit. Within
remits: 5 of 6. The miss is PV2's on a3. Over the three drafts the reviewers caught 17 of 18 within remit.

**Verdicts.** PV2: approve draft 3 with five named changes; of its three conditions, two met and the third
(the model's gate) met in part. PV1: not yet fit; every fault of its re-check answered, the three altered
places and nine smaller faults named. PV3: method carried; round 1 close but not runnable as written.

**The lead's slips in draft 3, as the reviewers found them.**
- "6 percent" where the script prints 5.1 (PV1).
- A phrase put in quotation marks as the paper's name for its rotator, written from memory. PV1 marked it
  uncheckable; the lead opened the paper, which says "digital-to-phase converter (DPC)". The quoted phrase was
  wrong and is replaced.
- "0.3 percent more from each" for separate references with independent spread; it is between the two ends
  (PV1, PV2).
- "one typical gate delay" for the fan-out-of-four delay, a second time (PV1).
- Marks: `[PV3, one reading]`, `[J: PV2R]` with no number, a bare `[PV2R-2]`, and no [L] on O4's machine facts
  (PV1; the bare one found by the lead's own scan).
- F1's gate asked every supply option to pass while D15 is wrong only if both miss (PV2).
- The model's first gate could still be passed by a closed form (PV2).
- P0 was ordered before O4 although half of it needs the tool image (PV3).
- F1's gate was loaded by F4's cell and F4 fed by F1's ring, both starting together (PV3).
- `gate/` had two claimants, the parcel and the lead (PV3).
- O4 counted one third-party repository where X needs two (PV3).
- In answering: the lead first wrote that the rotator's nonlinearity repeats "above the loop's bandwidth" as
  if our loop's bandwidth were known; reworded to PV2's own sentence about a loop of about 2 MHz.
- In answering: one edit script stopped on an anchor that was not in the file. It writes only after every
  anchor is checked, so nothing was half-applied; the scratch copy made in the same command was replaced.

**Where a reviewer was not followed, or was wrong.**
- PV1 marked two statements as saying more than their source: that the clocking note gives the 0 to -0.5
  percent spread at 30 to 33 kHz, and that the 32 MHz loop bandwidth was "measured". PV1 could read only PV2's
  summary. The lead read both again on the documents: the note's line 130 has the spread figures, and the
  paper says "The measured PLL bandwidth was about 32 MHz". Both stand and are now marked as the lead's
  reading.
- PV3's first plate figure (37.8) is withdrawn by PV3 itself: the kit's cross-section script sets
  `t_metal1 = 0.42`, `t_via1 = 0.54` and `imd1 = deposit(t_metal1+t_via1)`. The entry of 18:56 listed the
  0.54 um reading under Believed; it is now measured, by PV3 and by the lead's own fetch of that script.
- PV2 agreed on its third pass with all three points where the lead had not followed it.

**The lead's own checks in this pass.**
- The paper's text: "digital-to-phase converter (DPC)"; Fig. 16 "Measured combined phase detector and
  decimator transfer function", Fig. 17 "Measured jitter tolerance", Figs. 18 and 19 measured on "another
  similar DPLL".
- One fetch agent (Sonnet, a lookup): the cross-section script's lines as above, with `t_mimdiel = 0.04`; and
  the container's tool list at its 2026.11 tag: `rftk-fastercap` v6.4.0, `magic` 8.3.706, `ngspice-47`,
  `verilator` v5.054, and no entry for a tool that writes a field solver's input from a layout.
- Three new figures added to `research/plan_numbers.py` (block 14: the nonlinearity's repeat rate; block 15:
  the schematic line under the other extraction ratio, and the ring's stage delay; block 9: the gate delays
  O2's table quotes). The saved output matches a fresh run.
- A scan of draft 4 for the three altered values, for wording the edits replaced, and for marks outside the
  plan's list: none left.

**Decisions in draft 4.** P0 in two parts, split by what needs the tool image. The gates are the lead's files,
hashed in the registry, each run against a failing stub and a passing one. The ring and the rotator each get
a stand-in for the other, and a seam test swaps the real cells in. The ring passes on one supply option or
more. The model's first gate is run by the gate on the time-step model, with windows of 0.3 dB and 15 percent;
doubled latency still fails it on bandwidth (29 to 44 percent off) [C 12]. A second gate on the paper's
measured jitter tolerance joins once two readers have read that figure from the page. The extraction check has
four parts; an extractor whose coupled-pair check could not be done is marked "coupling unchecked" and may not
back a claim about a ring, a rotator or clock wiring. The budget carries the bit error ratio, USB's eye
heights, the transmit levels, and marked assumptions for the rates with no jitter figure.

**Not done.** Fig. 17's values were not read from the
page. The transcript check of section 1 is the lead's alone. Nothing was installed, fetched into the tree,
committed or initialised.

**Scratch.** `plan/lead/`: the true copies of drafts 1 to 4, the key, and the ledger bodies. `plan/draft/`: the
three reviewers' copies. `plan/PV1/`: nine scripts and its entry text. `plan/PV2/`: two scripts and its entry
text. `plan/PV3/`: empty. The fetch agent saved no file.

**An oddity.** PV1's ledger stamps its third pass as started at 18:45:00, before the copy of draft 3 it read
was written. The stamp was not taken from the clock. Its finishing stamp (19:00:03) fits its report's file
time.

**Cost.** Third pass: PV1 326,516 tokens, PV2 306,909, PV3 248,574: 881,999. The fetch agent: 17,905. The plan
review over three passes: 2,368,150. With the two surveys (5,420,197 for 22 agents): 7,788,347. The lead's own
tokens are not in these figures and were not measured; the account's usage card reads 90 percent of the weekly
all-models limit and 14 percent of the weekly Fable limit at this entry.

**Next.** The lead's work goes past a verifier, and draft 4's changes are the lead's work. They go to one
fresh checker (PV4, Sonnet: a narrow, mechanical check) as a comparison of the reviewers' copy of draft 3 with a
copy of draft 4 that has three altered places. The key was written before this entry. The plan's header says
that no reviewer has read draft 4's changes; it is corrected when PV4 reports.

Measured: the three reports are on disk and were read whole; every replacement in `PLAN.md` matched exactly
once before it was written; the script's saved output matches a fresh run; the scan for the altered values
finds none; the two source passages and the kit script's lines were read on the sources today.
Believed: that draft 4's edits introduce no new error; nobody but the lead has read them yet.
For: the owner

## 2026-12-09 19:19:40 -0700 | Diff check of draft 4 read; draft-4 key disclosed; draft 5 written and sent back to the same checker

PV4's report is on disk and was read whole: `research/plan-review/PV4-diff-check.md`. It compared the
reviewers' copy of draft 3 with a copy of draft 4: 44 changed places, 62 changes. 39 made as asked, 10 made
wrongly, 13 that no report asked for. Sixteen findings. Verdict: draft 4 not ready for the owner.

**The key for draft 4, disclosed.** Three places in PV4's copy differed from `PLAN.md`:
- a4. F4's gate: the nonlinearity "repeats at 8.6 MHz". True: 6.6.
- b4. Order step 2: "M starts when P0b exists." True: P0a.
- c4. Section 2 item 10: "the first table's is the wrong one". True: the second table's.
PV4 found all three, as its findings 3, 1 and 2. Three of three. They are three of its ten "made wrongly".

**The other seven made wrongly, and the gaps, are the lead's.**
- The paper's Fig. 17 check was written as joining the gate "once" the figure had been read, with no step that
  reads it, and with "P0a's verifier" named as a reader.
- The field-solver sentence credited PV3 with reading the 2026.11 tag. PV3 read the main branch; the lead read
  the tag. The same sentence pointed at "the one PV3 read of" without naming it.
- Section 11 said PV1 found "every fault of its re-check answered" (it said nine of ten and one partly) and
  that PV3 named "seven lines" (eight). The header said draft 4 made the reviewers' changes "and no others";
  thirteen of its changes were asked for by no report.
- "Coupling unchecked" was a label with no place in `calib/passed.json` or `spec/extractors.py`, and parcel L
  could have used an extractor that D13 bars.
- Two statements that only the lead had read were added without [L]: that the clocking note carries the spread
  figures, and that the paper calls its 32 MHz "measured".
- "5 percent" where the script prints 5.1. This is the third wrong form of one number: 6, then 5, then 5.1.
  The lead took the rounded figure in PV1's verdict line over the 5.1 in PV1's own finding.
- PV3's passing stub, "a hand-made ring that meets the line", was weakened to "may be an ideal source".
- O2's new mark said the script prints the table's gate delays; it prints those at nominal supply, not the
  3.3 V ones. The mark it replaced had been written from memory minutes earlier and was never read by anyone.
- "268 code words" for 268 codes; a sentence with no verb; D12's sentence without its 625 MHz condition; "gate
  delay" for the fan-out-of-four delay a third time; eight marks naming PV3's report and no section; four P0
  items under neither part; the ideal eight-phase source with no owner; a changed quotation in D9 with no mark
  of its own.

**Draft 5.** Thirty-one edits, each anchor checked before any was written. Fig. 17 is in the model's gate from
the start, read by the lead and a second reader in P0a. An extractor that passes is recorded as "passed" or
"passed, coupling unchecked", and `spec/extractors.py` refuses the second for ring, rotator and clock-wiring
claims; L needs the first. Every P0 item carries its part. The script's one changed line is wording.

**Not followed, with reasons.**
- Findings 8 and 9 asked that the two lead-only statements be dropped. Both were read again on the documents
  today (the note's extracted text, line 130; the paper's, lines 831 to 832) and are kept, marked [L] as read
  by the lead alone.
- Finding 11 asked that every cell gate's passing stub be a hand-made circuit. Kept for F1 to F4 where the
  lead can make one. Where it cannot, an ideal source is used and the gate's record says only the checker was
  shown able to pass. F1's line may be such a case, since PV2 judges it probably out of reach from the core.

**What this says about the lead's edits.** Seven of 59 unaltered changes were made wrongly, about one in
eight, in a draft the lead had called final. The third pass would have gone to the owner with them if the
changes had not been checked. The method's rule that the lead's work goes past a verifier found this; the
lead's own scan did not.

**Next.** Draft 5 goes back to PV4 once, for its own findings, as a copy with three altered places. The key was
written before this entry.

**Scratch.** `plan/PV4/`: `d3.md`, `d4.md`, `diff.txt`, `run.txt`. `plan/lead/`: true copies of drafts 1 to 5,
the key, the edit script for draft 5, the ledger bodies. `plan/draft/`: the reviewers' copies of drafts 1 to 5.

**Cost.** PV4's first run: 191,586 tokens. The plan review so far: 2,559,736. With the surveys: 7,979,933. The
lead's own tokens are not in these figures.

Measured: the report is on disk and was read whole; PV4's three findings match the key written before
dispatch; every replacement for draft 5 matched exactly once; the script's saved output was regenerated.
Believed: that draft 5 answers the sixteen findings; PV4 has not yet said so.
For: the owner

## 2026-12-09 19:23:31 -0700 | PV4's re-check read; draft-5 key disclosed; draft 6 written; one last small check

PV4's re-check is on disk and was read whole: `research/plan-review/PV4-recheck.md`. Of its sixteen findings on
draft 4: nine answered, three partly, three not followed, one not answered. Verdict: draft 5 not yet fit;
eight lines named, each a one-line change.

**The key for draft 5, disclosed.** Three places in PV4's copy differed from `PLAN.md`:
- a5. D13: "coupling unchecked" arising "where its plate check could not be done". True: its coupled-pair check.
- b5. Section 11: "12 made wrongly". True: 10.
- c5. D12: "reaches the line for 1.62 GHz". True: 625 MHz.
PV4 found all three, as the first three of its eight lines. Three of three, a second time.

**The five that were the lead's.**
- The counts of altered lines caught sit in sections 8 and 11 with no mark, and were not listed among the
  things nobody could check. PV4 had raised this before (its finding 16) and the lead had added to the counts
  without answering it.
- The passing-stub exception was open to all four cell parcels on the lead's own say-so. PV4 accepts it for
  the ring only, with a lower stated line so that a real circuit still shows the pass branch.
- D13 said parcel L "measures" the binding line; under D13's own rule L carries no claim if the extractor's
  coupling is unchecked.
- The registry check "a parcel with no gate" would fail in P0a, where only M's gate exists.
- Two marks without a section.
And three smaller notes: the clocking note's page not given (it is page 4 of the fetched PDF); nothing said
what happens if the two readings of Fig. 17 differ; "PV4 7" did not say which of PV4's reports.

**On the three not followed.** PV4 accepts the two lead-only readings as marked, and says no reviewer should
be quoted as supporting them. It accepts the stub exception for F1 only; the lead now follows that.

**Draft 6.** Nine edits and a rewritten record section, anchors checked before writing. The header and
section 11 now say what each round found. "What nobody could check" gained the lead-only readings by name,
the counts of altered lines, and the two judgements with no silicon behind them.

**Next.** The eight lines go to one fresh checker (PV5, Sonnet: a small mechanical check) as a comparison of
PV4's copy of draft 5 with a copy of draft 6 that has two altered places. The key was written before this
entry. This is the last check: what PV5 names is fixed and listed, and the plan then goes to the owner with
whatever is still open stated.

**Scratch.** `plan/PV4/` gained `d5.md`, `diff45.txt`, `run2.txt`. `plan/lead/` gained the true copies of
drafts 5 and 6 and the two edit scripts. `plan/draft/` gained the copies of drafts 5 and 6. `plan/PV5/` is new
and empty.

**Cost.** PV4's re-check: 233,638 tokens. The plan review so far: 2,793,374. With the surveys: 8,213,571. The
lead's own tokens are not in these figures.

Measured: the report is on disk and was read whole; PV4's first three lines match the key written before
dispatch; every replacement for draft 6 matched exactly once; the copy differs from `PLAN.md` in two lines.
Believed: that draft 6 makes the five real lines correctly; PV5 has not yet said so.
For: the owner

## 2026-12-09 19:25:55 -0700 | PV5 read; draft-6 key disclosed; draft 7 is the text that goes to the owner

PV5's report is on disk and was read whole: `research/plan-review/PV5-last-lines.md`. It compared PV4's copy of
draft 5 with a copy of draft 6. Of PV4's eight lines: seven made correctly, one made wrongly. Three smaller
notes: all made. Five lines named.

**The key for draft 6, disclosed.** Two places in PV5's copy differed from `PLAN.md`:
- a6. Section 11: "eleven answered" of PV4's sixteen findings. True: nine.
- b6. The gates block: "For F3 and F4 the passing stub is a hand-made circuit". True: F2 to F4.
PV5 found both, as its findings 2 and 1. Two of two. Its "one made wrongly" is b6, so all eight of PV4's lines
were made correctly in `PLAN.md`.

**Over the plan's review:** draft 1, 7 of 7 within remits; draft 2, 5 of 5; draft 3, 5 of 6; draft 4, 3 of 3;
draft 5, 3 of 3; draft 6, 2 of 2. 25 of 26. The one miss is PV2's on a frequency in D13.

**The three that were the lead's, and two notes.**
- Section 11 said draft 6 changed "the five lines that were real". PV4 named eight; "five" was the lead's
  count after removing the three altered places, which no reader of the plan could know.
- The mark `[R: PV4's re-check, 5]` named neither finding nor section, and its form was not in the marks list.
- The ring's passing stub "meets a lower line" while the ring's gate is at 1.92 GHz; the plan did not say how
  one gate holds two lines.
- Notes: the model's gate did not say what happens if the two readings of Fig. 17 differ by less than a factor
  of two and the model passes one only; and the closing list called the lead's own stub rule a judgement.

**Draft 7.** Nine edits. They are not sent to a checker: the entry of 19:23 said PV5 was the last check. The
exact difference between draft 6 and draft 7 follows, so that anyone can read what no checker has.

```diff
-**DRAFT 6, 2026-12-09. Not approved.** Three reviewers, told to refute it, read this plan three times. The
+**DRAFT 7, 2026-12-09. Not approved.** Three reviewers, told to refute it, read this plan three times. The
-lines. This draft changes those lines. Section 11 lists what changed and what nobody could check. Nothing here
-is to be acted on until the owner has said yes.
+lines. Draft 6 changed them, and a fifth checker read that step and named five more. This draft changes those;
+no checker has read these last changes, which section 11 lists with everything nobody could check. Nothing
+here is to be acted on until the owner has said yes.
-  of PV3's third report, and "PV4 7" a finding of the fourth checker's first report, on draft 4. The line says who
+  of PV3's third report, and "PV4 7" a finding of the fourth checker's first report, on draft 4; "PV4's re-check" is its second, on
+  draft 5. The line says who
-  4.1] F1's line may have no passing circuit (D12). For F1 only, the passing stub is a hand-made ring that
-  meets a lower line, stated in the gate's record, so that a real circuit still shows the pass branch.
-  [R: PV4's re-check, 5] The parcel builds what must pass
+  4.1] F1's line may have no passing circuit (D12). For F1 only, the gate takes its pass line as a parameter, and
+  the passing run is a hand-made ring against a lower line, stated in the gate's record, so that a real
+  circuit still shows the pass branch. F1 itself is held to the line in its row. [R: PV4's re-check, finding 5
+  and section 3; PV5 5] The parcel builds what must pass
-| **M. Loop and link model** | A time-step model of the receiver's loop and rotator, and of a transmitter, channel and pad | `model/` | (1) The gate itself drives the parcel's time-step model, with Table II's parameters, 7.5 ps of Gaussian jitter and a small sinusoidal jitter swept in frequency, and measures the paper's three pairs: peaking within 0.3 dB, bandwidth within 15 percent. A closed form in `model/` does not count. [R: PV2P-2] The jitter is what gives a bang-bang detector a gain; the brief also asks for a linear detector mode, for diagnosis. [R: PV3 pass 3, 2.1] Authority: the paper's calculated curves, which the lead's closed form meets within 0.04 dB and 5.1 percent. [C 12] Also in (1), from the start: the model's jitter tolerance is within a factor of two of the paper's measured one (its Fig. 17) above the loop's bandwidth. [R: PV2P-2] The lead and a second reader read that figure from the page image in P0a, before M's brief goes out, and the gate holds both readings; if they differ by more than the factor of two, the check is reported and carries no pass. (2) The integral path alone saturates at 972 ppm. That is a check of inputs and is named as one. (3) A linear loop's steady error under a frequency ramp matches its closed form. [C 13] It is then driven with the spread stimulus in the targets file and held to the tracking error the budget allots | Doubling the loop's latency must fail (1): it gives 2.62 dB where the paper has 2 [C 12]. One 1/64 step per 20-bit word must lose lock at 5000 ppm and hold at 500 (its limit is 781 ppm [C 4]). With the spread off the tracking error must fall |
+| **M. Loop and link model** | A time-step model of the receiver's loop and rotator, and of a transmitter, channel and pad | `model/` | (1) The gate itself drives the parcel's time-step model, with Table II's parameters, 7.5 ps of Gaussian jitter and a small sinusoidal jitter swept in frequency, and measures the paper's three pairs: peaking within 0.3 dB, bandwidth within 15 percent. A closed form in `model/` does not count. [R: PV2P-2] The jitter is what gives a bang-bang detector a gain; the brief also asks for a linear detector mode, for diagnosis. [R: PV3 pass 3, 2.1] Authority: the paper's calculated curves, which the lead's closed form meets within 0.04 dB and 5.1 percent. [C 12] Also in (1), from the start: the model's jitter tolerance is within a factor of two of the paper's measured one (its Fig. 17) above the loop's bandwidth. [R: PV2P-2] The lead and a second reader read that figure from the page image in P0a, before M's brief goes out, and the gate holds both readings. The model must pass against both; if the readings differ by more than the factor of two, the check is reported and carries no pass. (2) The integral path alone saturates at 972 ppm. That is a check of inputs and is named as one. (3) A linear loop's steady error under a frequency ramp matches its closed form. [C 13] It is then driven with the spread stimulus in the targets file and held to the tracking error the budget allots | Doubling the loop's latency must fail (1): it gives 2.62 dB where the paper has 2 [C 12]. One 1/64 step per 20-bit word must lose lock at 5000 ppm and hold at 500 (its limit is 781 ppm [C 4]). With the spread off the tracking error must fall |
-  wrong frequency. The fourth checker caught 3 of 3 on draft 4 and 3 of 3 on draft 5. The keys are in the
-  ledger. That is a rate for that setting, not a constant.
+  wrong frequency. The fourth checker caught 3 of 3 on draft 4 and 3 of 3 on draft 5, and the fifth 2 of 2 on
+  draft 6: 25 of 26 over the plan's review. The keys are in the ledger. That is a rate for that setting, not a constant.
-- **What draft 6 changed.** The five lines that were real, and three smaller notes from the same report. The
+- **What draft 6 changed.** The eight lines PV4 named, and three smaller notes from the same report. Three of
+  the eight were the altered places, so five lines changed in the plan itself. The
+- **Draft 6**, one fresh checker (PV5), on that step only. Of PV4's eight lines: seven made correctly, one
+  made wrongly. Five lines named. Two of the five were places the lead had altered as a test.
+- **What draft 7 changed.** The three that were real, and two smaller notes. The record says what "five lines"
+  meant. The mark on the ring's passing stub names its finding. The ring's gate takes its pass line as a
+  parameter, so that the stub's lower line and the ring's own line are both stated. The model must pass
+  against both readings of the paper's figure. No checker has read these changes; they are listed, word for
+  word, in the ledger.
-  11), which rest on keys in the ledger that no reviewer saw. And two things that are judgement, with no
-  silicon behind them: that the ring's gate may be shown able to pass only at a lower line, and that the
-  1.92 GHz schematic line is probably out of reach with the regulator fed from the core.
+  11), which rest on keys in the ledger that no reviewer saw. The last changes, in draft 7. And one judgement
+  with no silicon behind it: that the 1.92 GHz schematic line is probably out of reach with the regulator fed
+  from the core. If it is, the ring's gate will have been shown able to pass only at a lower line.
```

**What the owner is asked, and what he is told is unchecked.** Section 10 of the plan (five effects of round
1) and O1 to O9. Section 11's last bullet is the list of what nobody could check.

**Not done.** Fig. 17 was not read from the page. Nothing was installed, fetched into the tree, committed or
initialised. The memory note that holds the owner's kickoff words is left whole until a plan is approved.

**Scratch.** `plan/PV5/`: `d.diff`. `plan/lead/`: true copies of drafts 1 to 7, the key for every draft, three
edit scripts, the draft 6 to 7 difference, the ledger bodies. `plan/draft/`: the checkers' copies of drafts 1
to 6. `plan/PV1/`, `plan/PV2/`, `plan/PV4/`: their scripts and outputs. `plan/PV3/`: empty.

**Cost.** PV5: 91,899 tokens. The plan review, five agents over seven runs and one fetch: 2,885,273. With the
two surveys (5,420,197 for 22 agents): 8,305,470. The lead's own tokens are not in these figures and were not
measured.

Measured: the report is on disk and was read whole; PV5's findings 1 and 2 match the key written before
dispatch; every replacement for draft 7 matched exactly once; the difference above is `diff -U0` of the two
files; the script's saved output matches a fresh run.
Believed: that draft 7's nine edits are right. No checker has read them.
For: the owner

## 2026-12-09 19:32:30 -0700 | The owner approved the plan and answered the four questions

The owner read the lead's report on draft 7 and answered. His message, whole:

> 1. Create it private for now
> 2. Fine to download
> 3. No need to request for downloads
> 4. Yes, long runs go back to you to prevent idle agents (Over an hour)
> *Plan is otherwise approved

The four numbers answer the four items the lead's report listed as needed before round 1: (1) whether to
create a git repository here and whether it is private; (2) the tool image, about 4 GB down and 20 GB on disk,
and three small fetches; (3) whether the Overseer desk or TimeSheet covers that download and disk; (4) whether
his long-run rule from another project holds here.

**The lead's reading, which is the lead's.**
- (1) A repository is created in this folder. "Private" is met by having no remote. Hosting it, even
  privately, sends the contents outside and is a separate question to him; no push is made.
- (2) The image and the three fetches listed in O4 may be downloaded. Nothing else is covered by this answer.
- (3) Downloads need no request to the desk and no TimeSheet booking. Runs of ten minutes or more on this
  machine are still booked as `OpenPHY`, as he said at the start.
- (4) A run expected to pass an hour goes to the lead to start and watch, so that no agent sits idle on it.
  "(Over an hour)" is read as the threshold.
- "Plan is otherwise approved": draft 7 is the plan of record. The last nine edits in it had been read by no
  checker, and the report told him so.

**Done on this answer.** `PLAN.md` carries an approval line at its head, his message in section 1, and his
answers at O3, O4, O9 and section 10. Six insertions; nothing else in the plan changed. They go past P0a's
verifier with the rest of the lead's work.

**Next, in the plan's order.** The repository and its first commit. The image download, in the background.
P0a: the owning files, the registry, the one command, and the model's gate with the paper's Fig. 17 read by
two readers. Then P0a past a verifier, and only then parcel M.

Measured: the message above is copied from the conversation as he typed it; the six insertions each matched
their anchor exactly once.
Believed: the readings marked as the lead's.
For: the owner
