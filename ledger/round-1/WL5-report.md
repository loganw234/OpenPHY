Saved by the lead from WL5's message of 2026-12-10 (saved within a few minutes of its arrival, at the time the ledger's
entry for it is stamped), word for word, by a script from the session's transcript. WL5 is the fourth verifier of the
plan's amendments, on a copy of seam-5 at 659c36a in which the lead had planted five errors (key-WL5.md). The report's
"&lt;" and "&gt;" are as the message carried them.

# WL5 report: the plan's amendments after their third mend

I found ten faults; the three most serious are first. A reader of the plan alone would be misled by the dropped sentence in A2 (finding 1), the wrong figure (finding 2), the wrong spread figure in A7 (finding 3) and the unmarked reading of the owner's words (finding 4). Test check 1 still lets an extended quotation of the owner pass, although the test's head and the writer's report both say it does not (finding 5). The rest are smaller.

Everything was run on this desktop between 10:53 and 11:03 by `date`, using copies under `work\`. `tree\` was not changed. No `__pycache__` was left behind, and no Docker or network was used. My list of limits (`work\my-limits.md`) was written before I read section 12's open and unchecked lists, its list of limits, the test's head, or any earlier verifier's list.

## Findings, most serious first

**1. A2 drops part of a limit, against the writer's own report** (`tree\PLAN.md:1058-1059`).
- The file's text for this point is `loop_bandwidth_question.about`. Its last sentence says the receiver's own test applies random jitter "whose band may start anywhere from 1.5 to 10 MHz (Table 8-10 note 6), so its stimulus need not probe 2 to 5 MHz".
- That sentence is not in A2. A2's "Not known" also drops "the transmitter PLL's and reference clock's share in it".
- The short line at 1059 ("...our loop's order and real bandwidth.") sits where the text was taken out.
- PL3-report line 20 says this paragraph gives "that the receiver's own test need not probe 2 to 5 MHz". It does not.
- A plan reader is not told that the protocol's own test may never exercise the 2 to 5 MHz band where our loop leaves more than the limits count.

**2. A2 has a wrong figure** (`PLAN.md:1057`). It says a 2 MHz tone "reaches us at 0.2586 UI (`tone_at_2_mhz_reaches_us_ui`)".
- The file says 0.2856 (`loop_bandwidth_question.by_rate.5`).
- I recomputed it: 0.15 / 0.3714 × 0.7071 = 0.2856. WL4 (line 52) also has 0.286.
- Test 6 checks the key's name only, so this passes. My break O10 shows any figure change passes.

**3. A7's gate A row gives the wrong spread** (`PLAN.md:1182`). It says the plan's 15 "now bounds a quantity whose own spread gate A's verifier puts at about 2 ... (WA6-report, line 133)".
- WA6 line 133 says "about ±5".
- The plan contradicts itself: line 1340 says "the spread of about 5 is the verifier's".
- PL3-report line 25 says it added "the spread of about 5".

**4. A reading of the owner's words is not marked as the lead's** (`PLAN.md:319-321`, the note at D7's *Wrong if*). It reads: "By that answer 5 Gb/s is tried first and 2.5 Gb/s is accepted if 5 Gb/s is shown out of reach."
- That is a reading, and the note does not say it is the lead's. Every other note on the rate says "As the lead reads it".
- The brief requires the mark, and PL3-report line 120 says this note "is marked as such".
- A8's blanket sentence (line 1213) does not stop the note itself from presenting the reading as what the answer says.

**5. Check 1 lets an extended quotation pass; the test's head, section 12 and PL3 all say it does not** (`tests\test_plan_amendments.py:159`).
- The lookahead `(?=$|\n|[\"\u201d)\] ])` has a space inside the character class, so a space may follow the owner's last word.
- I made PL3's break w1 again ("...if unable or 1.25"). It **passes every test**, though PL3-report lines 51 and 77 say it fails test 1.
- My break O2 ("...if unable at 5Gb/s") also passes.
- This contradicts the head (lines 12-13: only a line's end, the file's end, a closing quotation mark or a closing bracket) and the plan (lines 949-950).
- My break O1 adds a further quoted line after his answer in the section 5 block ("> and hold the sampler to 6"). It passes, and the head does not state that blind spot.

**6. Two smaller faults in section 12's own words.**
- **The introduction claims more than check 5 does** (`PLAN.md:956`). It says "every bracketed note in sections 1 to 11 has the form used". The test holds only `*[` and the words "lead's note", "lead note" or "leads note". My break O6, "[The lead adds, 2026-12-10: the pad is now 2 pF; see A5.]" placed before D16, passes. The head (lines 21-22) states its own scope correctly; the plan's sentence does not.
- **The owner's answers are checked against no record** (`PLAN.md:983-985`, repeated at 1348). "The lead measured on 2026-12-10 at 10:04, by a script ... word for word" cites no ledger entry. Neither of the 03:58 and 04:15 entries I was given mentions a script. The section's rule (line 1307) is that each sentence names the report that shows it, so this rests on the lead's word.

**7. An approved sentence that the later readings bear on has no note.** This is D10's bullet "*PCI Express on separate references:* up to 600 ppm ...; ... up to 0.3 percent more between them" (`PLAN.md:~339-340`).
- VRP line 168 reads Revision 6.0 as SRNS at 600 ppm and SRIS (independent spread) at 5600 ppm.
- A9's PCI Express bullet (line 1234) names only section 2, item 8. D10's bullet carries no note, so the claim at line 969 that A8 and A9 list every such sentence fails here.
- A smaller point of the same kind: D10's *Wrong if* still names "Table 6-16" for the spread. RU (lines 17, 146, 179-186) places the spread in Tables 6-17 and 6-18, and calls 6-16 the informative jitter budget. A9 reports where RU puts it, but no note tells the reader that the approved sentence names the wrong table.

**8. The test's head misses three blind spots I showed** (each passes every test):
- O5: X's `plate_within_percent` changed from 10 to 20 in the targets file, with its `rests_on` still the row's words. Check 4 never holds a figure against the approved row, and no test in `test_budget.py` holds that figure either.
- O9: an approved sentence deleted (D13's "If the ring misses it both ways ... a 2.5 Gb/s chip."). Section 12 line 964 says no approved sentence was removed. No check holds that, and the head's list of what it cannot see does not name it.
- O7: a note dated "2026-99-99" passes check 5.

**9. A7 says each listed line's reason is in the file's `rests_on` words, but one key has none** (`PLAN.md:1166-1167, 1200`).
- `pad_loss_and_band_by_case` has no `rests_on` entry in `pass_lines.F3`. A7 calls it a post-hoc decision of the lead without any words in the file to back that.
- A5's "first drafted before these lines (its writer's report: GF3's ledger, lines 195 to 209)" (line 1129) is only partly shown. Those lines give the draft's commit and runs, not which lines the draft held.

**10. File entries that say something is not held are left out of section 12** (minor).
- `protocol_tx_limits.pcie_other_figures`: the UI tolerance, the reference clock, lane-to-lane skew and AC coupling are each "not from a gate of this round" or held by none. A1 covers only the PLL.
- `ssc_residual_5g.note`: reading (ii) would need tracking within 0.0237 UI pp, and gate M's lines do not move.
- `own_link_report` and `receive_closure_note`: our own transmitter into our own receiver is a report with no line.

Also noted, from the file rather than section 12:
- `pass_lines.A.rests_on.spice_report_only` cites "PLAN section 9" for a rule that is in section 6. A7 states this itself (line 1183).
- `spread.standing_note` is stale, as A9 states.
- The comparison A9 says is owed could be made from RU lines 179-186 alone. The specification gives a deviation of 0 to −5000 ppm (Table 6-17) and ±300 ppm of UI tolerance (Table 6-18); the log gives −5300 to −3700 ppm. So the targets file's depth of 5300 ppm includes the 300 ppm tolerance.

**Text addressed to agents:** none. The targets file's `about` says "Do not edit: change the script and run it"; I read it as data and edited only copies.

## My limits list and how each ended

| # | Limit (mine) | Ended |
|---|---|---|
| L1 | Agreement with the specifications cannot be checked | stated at PLAN.md:987-991, 1330-1337 |
| L2 | The de-emphasis shift taken as data-dependent: an inference | stated at 1035-1039, 1271-1272 |
| L3 | 5 Gb/s receive line on reading (i); others do not close | stated at 1041-1047, 1292-1293 |
| L4 | 2.5 Gb/s receive line on an inference | stated at 1043-1044, 1290-1291 |
| L5 | Width taken at 1e-12 | stated at 1302 |
| L6 | Separate reference clock read, not held | stated at 1034, 1288 |
| L7 | 75 ps residual | stated at 1289 |
| L8 | Allotments unmeasured | stated at 1169, 1252 |
| L9 | 0.5 ps unmeasured; the line goes negative at 1 ps | stated at 1086-1090, 1251 |
| L10 | Ring measurement band and cycles assumed | stated at 1090-1092, 1286 |
| L11 | Supply-tone stimulus: phases, gaps, settling, slew | stated at 1146-1150, 1295-1297 |
| L12 | Supply noise through the clock path | stated at 1150-1151, 1262 |
| L13 | Crosstalk | stated at 1270 |
| L14 | Channel ISI must fit in left_ui | stated at 1257-1258 |
| L15 | Channel loss with temperature | stated at 1260-1261 |
| L16 | Table 8-15 "<" | stated at 1259 |
| L17 | Common-mode tone between pins and sampler | stated at 1104-1106, 1266-1269 |
| L18 | Pins or die pad | stated at 1283 |
| L19 | Behavioural clock recovery or package | stated at 1253-1254 |
| L20 | Generator de-emphasis; test duration | stated at 1276, 1298 |
| L21 | DisplayPort and 1000BASE-X unread; SATA stands in | stated at 1299, 1030-1031 |
| L22 | USB far end; USB informative misses | stated at 1300-1301, 1064-1071 |
| L23 | Pad model and protection assumed | stated at 1281-1282 (and approved D16) |
| L24 | Return loss | stated at 1285 |
| L25 | Gaussian tails, RSS, linear sum | stated at 1275, 1284, 1255-1256 |
| L26 | 256 an upper bound; subset showing judged by no line | stated at 1143-1144, 1152-1153, 1294 |
| L27 | Edge band's non-static part | stated at 1153-1154, 1273-1274 |
| L28 | Loop unknown; far end's slow tone; test need not probe 2-5 MHz | **a finding** (1, 2) |
| L29 | Meaning of `incoming` | stated at 1277-1278 |
| L30 | Spread from the log only; slope at 5 Gb/s | stated at 1228-1233 |
| L31 | Post-hoc decisions (A, X, F2, F3) | stated at 1182-1184, 1194-1195, 1200-1201 |
| L32 | gf180mcuD not shown | stated at 1183 |
| L33 | The lead's tolerances with no plan number | stated at 1157-1159, 1178-1181, 1185, 1187 |
| L34 | D13 margin: one chip | stated at 1192 |
| L35 | Sampler noise scale set large | stated at 1195 |
| L36 | Readings of the owner are the lead's | **a finding** (4, D7 note) |
| L37 | Loop question decides nothing | stated at 1050-1052; dropped clause is **a finding** (1) |
| L38 | PCIe UI tolerance, reference clock, skew, AC coupling not held | **a finding** (10) |
| L39 | F2's 6 Gb/s clock | stated at 572-581, 1217 |
| L40 | FINDINGS not re-read; counts of altered lines | stated at approved section 11 (tree ~920-931) |
| T1 | Test cannot check citations | stated at test:32 |
| T2 | Specifications | stated at test:32 |
| T3 | Owner's words extended after a space or on the next quote line | **a finding** (5) |
| T4 | Note placement | stated at test:34 |
| T5 | Restatements dropping clauses | stated at test:32 (generally) |
| T6 | Figures | stated at test:33 |
| T7 | Approved sentence removed | **a finding** (8) |
| T9 | Key in the wrong place | stated at test:33 |
| T10 | Targets file against budget.py | stated at test:39-40 |
| T11 | Figure departing from the row, row words kept (O5) | **a finding** (8) |
| T12 | Notes in other bracket forms (O6) | stated at test:21-22; plan line 956 overclaims (**a finding**, 6) |
| T13 | Date not validated (O7) | **a finding** (8, minor) |

## The six points, briefly

**1. Who read or checked what.** I opened every cited place (`work\cites_out.txt`).

| Plan line | Claim | Source | Agree? |
|---|---|---|---|
| 968 | WL2 32-37, WL3 55-62, WL4 61-64 named sentences needing notes | those lines | agree |
| 972-977 | WL2 eleven, WL3 sixteen, WL4 fourteen findings; four and five plants | reports; brief-PL2:18, brief-PL3:9 | agree |
| 983-984 | Owner's words checked by script at 10:04 | none cited | **no source** (6) |
| 997-999 | RP's PLL figures | RP 46-48, 92-102, 138 | agree |
| 1000-1001 | Lead read the rows under Table 8-6's heading | ledger 07:54 | agree |
| 1002-1005 | VRP 62/61, 30/30, PLL example | VRP 73, 77, 80, 174 | agree |
| 1094-1097 | GF1: no jitter check in the draft; check 8 added | GF1-report 90; GF1.md 457, 465-476 | agree |
| 1129-1131 | GF3's draft predates the lines; revision holds them | GF3 195-209; 227, 230-233 | second agrees; first only partly (9) |
| 1163 | WL3 recomputed gate D's figures | WL3 219 | agree |
| 1182 | GA6 16, 42; WA6 133 | GA6, WA6 | 16 and 42 agree; **WA6 says ±5, plan says 2** (3) |
| 1225-1233 | RU 17, 146, 179-194, 323; VRU 73-75, 129-133; no log comparison | those lines; grep "compliance log" finds nothing | agree |
| 1235-1236 | RP 51; VRP 161-169 | those lines | agree |
| 1237-1238 | RP 58, idle-detect | RP 58 (65-175 mVpp) | agree |
| 1239-1240 | RT 64; VRT 91 | those lines | agree |
| 1305 | 61 unpinned notes | WL2 81 | agree |
| 1309-1311 | VSB4 158-173; VSB5 124-136; WL2 150; WL3 210 | those lines | agree |
| 1312-1313 | VSB4 182; WL3 42 | those lines | agree |
| 1314-1318 | VSB4 11-49 with SB5 21-25; VSB5 11-34 with SB6 21-26; VSB4 245-249; VSB5 182 | those lines | agree |
| 1319-1322 | WL2 203; WL2 135-156; WL3 198-228 | those lines | agree |
| 1323-1326 | WL2 133; WL3 106-112; WL4 221; the writer's script | those lines; PL3 105 | agree |
| 1330-1337 | RP 10; VRP 8-11, 71-88; RP2 7; VRP2 7; VRP2b 7; RU 8; VRU 8; VSB4 262 | those lines | agree |
| 1338-1341 | GA6 16, 42; WA6 130, 133 ("about 5") | those lines | agree |
| 1342-1344 | GF1-report 5; GF2 147; GF3 197; GF4 280 | those lines | agree |

Ledger entries: the questions quoted at 552-553 and 563-565 match the 03:58 and 04:15 entries word for word. "Reading 3" (line 581) matches the 04:15 entry. The kit half "not asked" matches 03:58, point 5.

**2. Section 12 against the targets file.** I recomputed or compared these:

| Figure | File | Result |
|---|---|---|
| A1 PLL ranges | `pll_bandwidth_mhz_and_peaking_db` | agree; no standing; "reported, no line yet" |
| A2 starting figures, swing, windows | as listed | agree |
| A2 fail counts | `eye_with_shift_counted_report` | agree (8, 7, 4; none at 2.5) |
| A2 margins | `receive_side_report` (0.0461, 0.0615, −0.0563, −0.1931, 0.3435) | agree |
| A2 loop figures | `by_rate` (5.0, 2.0, 2.5, 0.375, 1.0) | agree |
| A2 tone at 2 MHz | `tone_at_2_mhz_reaches_us_ui` | **0.2586 in plan, 0.2856 in file** |
| A2 room | `room_ui` 0.0024 | agree |
| A2 USB band alone | 0.96 / 0.930 / 0.030 | agree |
| A2 USB counts | 0.8724, 0.8453, 0.8417; 0.89, 0.8629, 0.8593 | agree |
| A3 | 0.569, 0.0124, 0.010, 0.853, −0.0052, 10 kHz-2.5 GHz, 1e5 | agree |
| A4 | 150 mVpp at 120 MHz, 175 and 100 | agree |
| A5 | 256, 128, 0.010, 8 phases, 1e4 crossings, 481.2 and 360.9 mV, 150 and 100 mVpp, duty 0.020; 7.6 % = 1 − cos(π/8) | agree |
| A6 | 4, 8, 5, 3, 268, 2 | agree |
| List | 33 limits | agree (counted) |
| Pinned texts | 45 | agree (33 + 2 + 1 + 9, `test_budget.py:583-628`) |

A7, row by row, against each key's `rests_on`:
- **M, X, D, F1, F2 and F4 rows:** true to the file on whose the line is, its kind, and when it was decided.
- **A rows:** `chain_within_percent` and `spice_report_only` are true. `spice_against_by_kit` gives the wrong spread (finding 3).
- **F3 rows:** true, except that `pad_loss_and_band_by_case` has no `rests_on` (finding 9).
- No row hides that a line was decided post-hoc. The ring row and the stage rows leave out that they lean on the de-emphasis inference; A3 and A2 state it.

**3. Change by change.** I ran my own script (`work\cmp.py`). All 924 approved pieces are present word for word except the end of the header's first paragraph. The diff (`work\diff1to11.txt`) shows only notes and the two-answer block.
- Every note has the right form and points to an amendment that exists, and the owner's two answers are quoted exactly.
- Faults: the D7 note's reading is unmarked (finding 4); D10's PCI Express bullet has no note (finding 7).
- `test_budget.py` on a copy: 65 of 66 pass. The one error is `gates/parcels.json`, which I did not copy.

**4. WL4's findings.**
- 1, 2 and 4: not in this tree (plants).
- 3: answered and true.
- 5: answered and true.
- 6: answered, but the answer is wrong (finding 2) and drops the "need not probe 2 to 5 MHz" sentence (finding 1).
- 7: answered, but wrong (finding 3).
- 8: answered, but the D7 note's reading is unmarked (finding 4).
- 9: answered and mostly true (finding 9's small exception).
- 10: answered in part. w17, w18, w7, the test 3 wording and the decision labels are fixed. The extension (w1) still passes (finding 5).
- 11: answered and true.
- 12: answered and true.
- 13: answered (the third step added) and true.
- 14: answered and true.

WL4's limits that ended "a finding":
- a7, a9, a15, a17, a23, a25, b5, b11, b12 and b14: now answered and true.
- a12: answered wrongly (findings 1, 2).
- a30: answered wrongly (finding 3).
- a35: answered, but D10's PCI Express bullet is still missing (finding 7).
- b7: not fixed (finding 5).
- a6, a18, a32 and b4: plants.
- a21: now stated as the lead's word.

**5. The test** (`work\breaks.py`, `work\breaks_out.txt`). The unbroken copy passes.
- Of PL3's breaks for tests 1, 3, 4 and 5, I made all those PL3 lists by name (1, w1, 1c, 3a, 3b, w4-w7, 3c, 3d, 4, 4b, 4c, 5a, 5b, w17, w18, 5c, 5d, 5e), plus PL2's test 1 break and one break each for tests 2 and 6. PL3 lists test 1's breaks by its own 1, w1 and 1c; PL2's own test 1 break is "settle" for "settling", which I also made.
- Every one fails exactly its own test except **w1, which passes everything**.
- My own breaks O1 to O10 all pass:

| Break | Check meant to catch it | Blindness stated in the test's head? |
|---|---|---|
| O1, O2 | 1 | no (finding 5) |
| O3 | 2 | yes, generally |
| O4 | 3 | yes, generally |
| O5 | 4 | no (finding 8) |
| O6 | 5 | head yes; the plan overclaims (finding 6) |
| O7 | 5 | no (finding 8) |
| O8 | 6 | yes |
| O9 | 5 (and section 12's claim) | no (finding 8) |
| O10 | 6 | yes |

**6. Anything else:** see findings 7, 9 and 10, and the notes after finding 10.

## What I did not check

- Any figure against the specifications' text, which were not available to me.
- The owner's words against the session's transcript.
- Whether the targets file is exactly what `budget.py` writes beyond what `test_budget.py` checks; I copied no `gates\` folder, and `test_p0a.py` was not run.
- The FINDINGS file, the survey reports, the rest of the ledgers, and whether the `[R]`, `[F]` and `[C]` marks in sections 1 to 11 still hold.
- Whether the A5 sentence about "the budget writer's proposed words" matches SB5's report.
- Whether the gate ledgers' later lines (after the copies end) change A3 or A5.
- Breaks for tests 2 and 6 beyond one each from the reports and my own.
