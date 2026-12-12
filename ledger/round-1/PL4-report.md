Saved by the lead from the plan's writer's message of 2026-12-10 (saved within a few minutes of its arrival, at the
time the ledger's entry for it is stamped), word for word, by a script from the session's transcript. The writer is PL2
resumed for the fourth mend of the plan's amendments (brief-PL4.md, on plan-amend-2); this is its final report. The
report's "&gt;" is as the message carried it.

# PL4 report: the plan's amendments, fourth mend

The fourth mend is committed as **ecab9f8** on `plan-amend-2`. Nothing was pushed. It was finished at 11:13 by `date`, and every Python run was made before then.

Points a to f and h are done. Point g is done only in part: WL5 says `pad_loss_and_band_by_case` has no `rests_on` words, but the file does have them, so I left A7's row as it was (details under g).

**Merge.** `git merge seam-5` fast-forwarded cleanly to 4ae3b5d. From 903917e, three things changed under me:
- the lead's mend of check 5's pattern (8d027c5): a note's own words may no longer hold `]*`;
- the lead's rewrite of A7's row for X's `doubled_ratio_within_percent`;
- gate X's sixth round.

I kept all three. Only `PLAN.md` and `tests/test_plan_amendments.py` were edited.

## The five plants: none is in my text
Line numbers are of `PLAN.md` at ecab9f8.
1. A2 has "so its stimulus need not probe 2 to 5 MHz" at line 1087.
2. A2 has 0.2856 at line 1083.
3. A7's gate A row has "about 5" at line 1211.
4. The D7 note at lines 319–321 has both marks: "As the lead reads it" and "that is the lead's reading".
5. Check 1's lookahead has no space in the class (test line 412): `(?=$|\n|[\"\u201d)\]])`.

## Points a to h
- **a: done** (lines 1084–1088). "Not known" now names everything the file's entry names, including the transmitter PLL's and the reference clock's share. The receiver's test sentence gives the file's words: a 33 kHz tone, and random jitter whose band may start anywhere from 1.5 to 10 MHz (Table 8-10 note 6), so it need not probe 2 to 5 MHz.
- **b: done.** Check 1 now fails when the line after the owner's last word begins with ">". The head says so. O1 and O2 each fail check 1.
- **c: done.**
  - Check 5 now also holds every bracket that opens with "[The lead", in any case or spacing, and requires a real calendar date.
  - The introduction's item 5 (lines 961–965) says exactly what is held, and that a note in another bracketed form is not seen.
- **d: done**, in two places (lines 1000–1002 and 1393–1394). Both now cite the lead's ledger, entry of 10:04:39 (`lead.md` line 5450), "Measured now (a script over the session's transcript)", and are marked as the lead's.
- **e: done.**
  - A new note on D10's separate-references bullet (lines 340–343) gives VRP's report of SRNS at 600 ppm and SRIS at 5600 ppm (VRP-report, line 168), points to A9, and leaves the sentence as approved.
  - D10's *Wrong if* note (lines 359–361) now says RU puts the spread under Tables 6-17 and 6-18 and calls 6-16 an informative jitter budget (RU-report, lines 17, 146 and 180–186).
  - A9's PCI Express bullet now names D10's bullet (lines 1263–1265).
- **f: done.**
  - **Approved sentences removed:** the test now holds this itself (check 7), by a hash of each of the 713 distinct approved lines. The approved text is not copied into the repository. It does not hold order, place, duplicates or added text, and the head and item 7 (lines 967–970) say so. Line 978 also says who checked it before (my script; WL2, WL3, WL4 and WL5, each with its report line).
  - **Dates:** held to a real date.
  - **A figure changed while its words stay the row's:** stated in the head and at lines 972–974 as not seen.
- **g: partly done.** A5's sentence (line 1156 on) now says only what GF3's ledger lines 195–209 show: the draft's commit, runs and open question, and not which lines it held. WL5's claim about `pad_loss_and_band_by_case` is wrong: the file has its `rests_on` words at `spec/targets.json` line 882, and they say "the lead's decision 1 … made after the study's (BQ) figures … (post-hoc …)". They were also in WL5's base, 659c36a. So A7's row is true and I left it unchanged; writing "no words in the file" would be false.
- **h: done.**
  - A1 (lines 1027–1034) now gives the rest of `protocol_tx_limits.pcie_other_figures` by key, each "reported, no line yet" with the file's reason. Only the AC common mode is a line.
  - A new paragraph beside the limits (line 1335 on) covers `ssc_residual_5g` (its `note`), `own_link_report` and `receive_closure_note`, each with what is not held.
  - Every added figure was checked against the file by key (`figs4.py`, plus `figs3.py` again): all present.

The introduction now covers WL5 too: ten numbered findings, five of the lead's alterations, the fourth mend read by no verifier. Its own claim of seven checks is at line 953.

## Breaks
Each break was made in a fresh scratch copy. The output is in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\PL2\breaks4_out.txt` and `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\PL2\breaks3b_out.txt`.

New breaks for this mend (each failed only its own test, except O5, which is meant to pass):
- **Check 1:** O1 (a further quoted line), O2 ("…if unable at 5Gb/s"), w1 (made again), O2b (the second answer extended).
- **Check 5:** O6 ("[The lead adds …]"), O6b ("[the  Lead: …]"), O7 (dated 2026-99-99), O7b (dated 2026-02-30).
- **Check 7:**
  - O9: D13's sentence deleted;
  - 7b: one approved word changed;
  - 7c: an approved sentence moved inside a note.
- **O5** (X's `plate_within_percent` made 20) passes every test, as the head now states.

The third mend's breaks, run again: every one fails its own test, with two changes.
- **3d** needed both "after"s in the lead's new X row changed, and then fails check 3. A new break 3e changes only one of them and passes, which is correct, because the row still says "after".
- **w17** (a note in lower case) now fails checks 5 and 7: the bad note is not taken out before check 7 compares the approved lines.

## Checks before the commit
- Approved-lines script: 714 checked, 686 whole, 28 across a note, MISSING 0.
- `test_plan_amendments.py`: "Ran 7 tests", OK.
- `test_p0a.py`: "Ran 67 tests", OK (skipped=1).
- `test_budget.py`: "Ran 66 tests", OK.
- `gates/run --no-tests`: exit 3, no FAIL, last line "part run (the tests were not run): no pass given (5 notes)".
- No `__pycache__` was left.

## For the lead to decide
- **WL5's finding 9 on `pad_loss_and_band_by_case`:** it is not borne out by the file (line 882). Whether the brief's point g rested on it is yours to check.
- **Check 7's hashes:** they were made from `a638535:PLAN.md` and live in the test. If an approved sentence is ever amended by the owner, they must be made again.
- **The X row's two "after"s:** check 3 is satisfied while either stands.
- **Nothing left undone.** I did not add the USB spread comparison WL5 sketches, as the brief said. No text addressed to agents was met.
