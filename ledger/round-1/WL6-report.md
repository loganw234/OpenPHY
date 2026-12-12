Saved by the lead from WL6's message of 2026-12-10 (saved within a few minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the session's transcript. WL6 is the verifier of
the fourth mend of the plan's amendments, on a copy of seam-5 at ecab9f8 in which the lead had planted four errors
(key-WL6.md). The report's "&lt;" and "&gt;" are as the message carried them.

# WL6 report: the plan's amendments after their fourth mend

Everything I ran was made on this desktop, between 11:19 and 11:24 by `date`, on fresh copies under `work\runs\`. I used `python -I -B`, one process at a time, and no Docker or network. `tree\` is unchanged; I found no `__pycache__` in it. My files are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WL6\work\`:
- `my-limits.md`
- `figs.py`
- `approved_check.py`
- `runner.py`
- `breaks.py`

The limits list in `my-limits.md` was written before I read the plan's passages on what is not known and before the test's head (lines 1-309). I had seen the test code from line 300 on and the helper functions.

Line numbers are of `tree\PLAN.md` and `tree\tests\test_plan_amendments.py`.

## Findings, most serious first

**1. Check 7 lets one approved line be missing or changed, and neither the head nor section 12 says so.**
- `tests/test_plan_amendments.py:517` is `self.assertLessEqual(missing, 1, ...)`.
- The head (lines 33-39) and section 12's item 7 (PLAN.md:967-970) both say "every line" is still in the plan.
- Breaks B12_one_line, 7b, 7b2 and B18_one_in_note show it. In each, one approved physical line is deleted, altered or hidden in a note, the count is `missing=1`, and every test passes. At two missing lines check 7 fails (O9, 7c and B12b_two_lines).
- The intact tree has `missing=0`. I recomputed the hashes from `before\approved\PLAN.md`: 713 distinct lines, and the same 713 are held in the test, none missing and none extra (`approved_check.py`). So the tolerance has no use and should be `== 0`.
- Section 12 (PLAN.md:978) then says "Check 7 holds that", meaning no approved sentence removed. That overclaims, because a one-line deletion passes.
- The writer's report says its 7b ("one approved word changed") fails. My 7b changed one word in one approved line and passed. The report's "w17 now fails checks 5 and 7" is also not reproduced for one lower-cased note: the first note (`w17`) and the D13 note (`w17_D13`) fail check 5 only. It is reproduced when every note is lower-cased (`w17all`). The writer's breaks most likely ran against a strict `== 0`.

**2. The D10 note on separate references gives the wrong SRIS figure.**
- PLAN.md:342 says "SRIS ... at 5300 ppm (VRP-report, line 168)".
- VRP-report line 168 says SRIS is 5600 ppm.
- A9's bullet (PLAN.md:1264-1265) and the writer's report both say 5600, so the plan now contradicts itself.
- 5300 is the targets file's `spread.depth_ppm`, which is a different quantity (USB's, 5300.0 at targets.json line 2195).
- The brief asks that a note say what a report says, and this one does not.

**3. The new `ssc_residual_5g` paragraph gives a wrong figure.**
- PLAN.md:1337 says a first-order loop at 2 MHz leaves "0.00916 UI".
- The file's `first_order_loop_at_2_mhz_leaves_ui_pp` is 0.00619 (targets.json line 2185), and its note says 0.0062.
- I recomputed 0.375 x 0.033 / sqrt(0.033^2 + 2^2) = 0.006187.
- The name `first_order_loop_at_2_mhz_leaves_ui_pp` stands beside the wrong number. Check 6 holds names only, so it passes.

**4. The new paragraph on the "reports with no line" (PLAN.md:1335-1345) leaves out things the file states.** The brief says an omission is a finding however small. Each item below is stated in `spec/targets.json`.
- **`ssc_residual_5g`** (note, line 2186), five omissions:
  - "slow against any loop we will build";
  - RP2 finds no amplitude for the 33 kHz tone in the text, and VRP only infers at 5.0 GT/s that the 75 ps residual is that tone's amplitude;
  - the assumption that the residual is a sinusoid (a triangle's higher harmonics would leave more);
  - the assumption that the loop is first order;
  - "(the lead's A4)", the file's own label for the decision.
- **`own_link_report`** (about, line 271), four omissions:
  - it is closed as the receive budget closes (bounded parts added, random parts in root-sum-square at the error ratio);
  - the de-emphasis's shift through the pad is counted;
  - the transmitter's bounded part is 0.100 + 0.010 + the pad's loss;
  - the figure moved in the third round (0.5668 to 0.5793) and again in the fourth by 0.010, and the report's own figures (`used_ui`, `left_ui`) are not given.

**5. Two smaller omissions, in A1 and A2.**
- **A1** omits that `ac_common_mode_max_mv_pp` is over 0.03 to 500 MHz with no de-embedding (targets.json line 1189), and that its 5.0 figure is VRP's, with RP having given 150. The VRP-report 73/77 point is at PLAN.md:1020-1022 and is not tied to it.
- **A2's** paragraph on a far end's slow jitter does not say the entry's standing is "computed" (targets.json line 229).

**6. Test blind spots not stated in the head.** Each passed in my own breaks; none is fatal.
- **B1_lazy:** a lazy-continuation line of the owner's quote that does not begin with ">" passes check 1. The head says only that a ">" line may not follow.
- **B2_after_quote and B2b_bracket_then_more:** words after the closing quote or bracket on the answer's line pass. Section 12's item 1 reads as if the closing mark ends it.
- **B9_futuredate (2031) and B9b_predate (2025):** any real date passes check 5. The head says "real calendar date", which is accurate but only the form.
- **B6_curly:** a note in the form `(The lead’s note ...)` with a curly apostrophe and no "*[" is unseen by check 5. It is the head's stated "other bracketed form" case (head lines 49-50).
- **Smaller:** `zip(OPENINGS, ANSWERS)` (line 411) would silently drop a third answer added to one list only. Check 5 finds A-headings only by `^\*\*A(\d+)\. `, so duplicate headings are not seen.

**7. Counts in the writer's report that do not fit.**
- The report says "714 checked" for the approved-lines script and "713 distinct" for the test. Both are true: 714 non-blank lines, 713 distinct.
- Its claims of 7b and w17 failing are the ones in finding 1.

## Limits list: how each item ended

Item codes are those in `my-limits.md`.

| Item | Ended |
|---|---|
| L1 not a question of record: decides nothing | stated at PLAN.md:1077-1078 |
| L2 spec's first-order clock recovery, fc 1.5 / 5.0 MHz | stated at 1078-1079 and 1088 |
| L3 our loop taken as first order at about 2 MHz, the lead's word, no bandwidth stated | stated at 1079-1080 |
| L4 fl<fc: up to 2.5 times | stated at 1080-1082 |
| L5 only a deterministic tone, bounded by the deterministic limit (0.286 and 0.375) | stated at 1082-1084 |
| L6 fl>fc: nothing uncounted | stated at 1088-1089 |
| L7 not known: spectrum, loop's order and bandwidth, PLL and reference clock's share | stated at 1084-1086 |
| L8 the receiver's test: 33 kHz tone, band start 1.5 to 10 MHz, Table 8-10 note 6 | stated at 1086-1087 |
| L9 standing "computed" | a finding (5) |
| P1 `ac_common_mode_max_mv_pp` | the line is stated at 1034, 1145-1146 and 1020-1022; the band and no de-embedding are a finding (5) |
| P2 `ac_coupling_nf` | stated at 1032-1033 |
| P3 `lane_to_lane_skew_max_ns` | stated at 1031-1032 |
| P4 `pll_bandwidth_mhz_and_peaking_db` | stated at 1012-1014, 1026 and 1036-1038 |
| P5 `reference_clock_common_clock` | stated at 1030-1031 |
| P6 `ui_tolerance_ppm` | stated at 1028-1030 |
| S1 report, no line | stated at 1335; "(the lead's A4)" is a finding (4) |
| S2 cannot say whether inside the stressed eye | stated at 1336-1337 and 1320 |
| S3 first-order at 2 MHz leaves 0.00619, inside 0.08 | stated at 1337-1338 with a wrong number, a finding (3); "slow against any loop" is a finding (4) |
| S4 RP2 finds no amplitude; VRP infers at 5.0 | a finding (4); only 2.5 GT/s at 1069-1070 |
| S5 nothing of the tone counted beyond the residual | stated at 1341 |
| S6 0.0237 | stated at 1339-1340 |
| S7 assumed: sinusoid; first order | a finding (4); gate M's lines stated at 1340 |
| O1 report, no line | stated at 1343 |
| O2 no channel, largest pad loss | stated at 1342-1343 |
| O3 closed as the receive budget closes | a finding (4) |
| O4 de-emphasis shift counted | a finding (4) |
| O5 0.100 + 0.010 + pad's loss | the 0.110 split stated at 1050-1053 and 1059-1060; its use in the own-link figure is a finding (4) |
| O6 moved in the third and fourth rounds | a finding (4) |
| O7 figures | a finding (4); the plan gives none |
| R1 receive closure not changed by the transmit budget | stated at 1345 |
| R2 the receiver held to the protocol's test stimulus | stated at 1344-1345 |
| R3 own-link report, no channel, no line | stated at 1342-1343 |
| G1 `pad_loss_and_band_by_case`: computed by `spec/pad.py`, held to the study's figures | not a limit; A7's row (PLAN.md:1229) does not repeat it |
| G2 `pad_loss_and_band_by_case`: post-hoc, decision 1, the owner's to overrule | stated at 1229 |
| C1a `zip` truncation | a finding (6) |
| C1b lower-case or reworded opening | stated at test head line 45 |
| C1c text after the closing mark | a finding (6) |
| C1d lazy continuation | a finding (6) |
| C1e the head's constants decide | stated at head 41 |
| C5a preamble not searched | stated at head 46; sections 1 to 11 only, at item 5 (PLAN.md:961) |
| C5b date need only be real | stated at head 25; truth of the date is a finding (6) |
| C5c wrong pointer | stated at head 44 |
| C5d other bracketed form | stated at head 49-50 |
| C5e what the note says | stated at head 43 |
| C5g duplicate headings | a finding (6) |
| C7a one line missing | a finding (1) |
| C7b nothing added | stated at head 38-39 |
| C7c moved elsewhere | stated at head 39 |
| C7d only the whole line is held, with first-12-character heads | stated at head 36-37 |
| C7e order | stated at head 38 |
| C7f an unclosed note fails safe | not stated; it fails safe, so recorded only as a minor omission |

## Point 1: changed lines against their sources

| Plan line | Claim | Source | Agree? |
|---|---|---|---|
| 340-343 (D10 note) | SRNS 600 ppm, SRIS 5300 ppm (VRP-report 168) | VRP 168: SRIS 5600 ppm | No (finding 2) |
| 340-343 | no report sets that beside D10's figures | I could not check this beyond VRP and RU | not checkable |
| 359-361 (D10 *Wrong if* note) | RU puts the spread under Tables 6-17 and 6-18 and calls 6-16 informative (RU 17, 146, 180-186) | RU 17, 146 and the table at 177-186 | Agree |
| 953-975 | seven checks, test holds names, quotations and approved lines | seven tests run; test 7 has a tolerance | No (finding 1) |
| 977-984 | no approved sentence removed; each verifier's script (WL2-report 133, WL3 106-112, WL4 221, WL5 188) | the four lines read | Agree; the earlier writers' scripts are not in my claims |
| 993-996 | WL5 had ten findings; five came from the lead's alterations | WL5 report: ten numbered; the five plants are the brief's | Agree |
| 987-992 | eleven, sixteen and fourteen findings; four WL3 plants | WL2 eleven, WL3 sixteen, WL4 fourteen; the lead's ledger gives WL3 4 of 4 | Agree; "five of WL4's" has no source I have |
| 1000-1002 and 1392-1393 | the lead's ledger, 10:04:39, records a script over the transcript | `lead-excerpts.md` lines 96 and 123-125 | Agree |
| 1027-1034 | four more PCI Express figures, each "reported, no line yet", reasons as the file gives; only the AC common mode is a line | targets.json 1182-1259 | Agree |
| 1076-1089 | 2 MHz, 5.0 MHz, 2.5 times, 0.2856, 0.375, 1.0, the "not known" list | `by_rate` and `about` | Agree (figures printed by `figs.py`) |
| 1156-1158 | GF3 ledger 195-209 give the commit, runs and open question, not which lines | GF3.md 195-209 | Agree |
| 1159-1160 | rewritten gate holds swing, de-emphasis and AC common mode as lines (GF3 227, 230-233) | GF3.md 227, 230-233 | Agree; no report entry follows, so "has not reported" is right |
| 1229 | `pad_loss_and_band_by_case`: decision 1 of 2026-12-10, after the study's and its verifier's figures (post-hoc) | `rests_on` at targets.json 882 | Agree |
| 1263-1265 (A9) | SRNS 600, SRIS 5600 (VRP 168) | VRP 168 | Agree; it contradicts line 342 |
| 1335-1345 | the three entries | targets.json 254-273, 2089, 2186 | Partly (findings 3 and 4) |
| 1337 | 0.00916 | 0.00619 | No |
| 1338-1340 | 0.08 and 0.0237 | 0.08 and 0.0237 | Agree |
| 1368-1370 | WL5-report line 188; "the test's check 7 now holds it" | WL5 188 | Agree on the line; "holds it" see finding 1 |
| 1347 | 33 limits | `len(limits_of_this_budget)` minus the two meta keys = 33 | Agree (not a changed line) |

Where the same thing is said in two places, the two disagree only for SRIS (lines 342 and 1264-1265).

## Point 2: the notes in sections 1 to 11

- **D10's separate-references note (340-343).**
  - It stands after the approved sentence and decides nothing. It points to A9, which exists and names D10 (1263-1265).
  - It states a figure that is wrong (finding 2).
  - It states no meaning of the owner's answers, so no "lead's reading" mark is needed.
- **D10's *Wrong if* note (356-361).**
  - It stands after the approved sentence. It says what RU says, leaves "Table 6-16" as approved, decides nothing, and points to A9.
  - The *Wrong if* paragraph still reads "Table 6-16 (O5)" and is unchanged.
- **Approved text.** Check 7 on the intact tree has `missing=0`, so no approved word is changed. The 713 held hashes equal my recomputation from the approved plan.
- **Marking.** The notes at D7 and D13 that state what the owner's answer means say "as the lead reads it" (PLAN.md:407, and the D7 note, which I read via the diff). The two D10 notes make no such statement.

## Point 3: points a to h of the writer's brief

- **a: done and true.** A2's "not known" (1084-1086) names the PLL's and reference clock's share, and the receiver's test sentence gives the 1.5 to 10 MHz band start.
- **b: done and true.** Check 1 (lines 420-423) fails O1, O2, w1 and O2b. The head states the rule at lines 12-14. Lazy continuation is not stated (finding 6).
- **c: done.** Check 5 holds "[The lead" in any case or spacing and a real date. The introduction (961-965) says what is held. O6, O6b, O7 and O7b fail check 5.
- **d: done and true.** Both places cite the 10:04:39 ledger entry, which does say "Measured now (a script over the session's transcript)". The plan marks it as the lead's.
- **e: done but the text says too much.** The D10 bullet note is wrong in its figure (finding 2). The *Wrong if* note and A9's naming of D10 are right.
- **f: done but the text says too much.** The head names the three blind spots, but section 12's claim that check 7 holds the approved lines is false by one line (finding 1). The date is held to a real date.
- **g: the writer is right.** `pass_lines.F3.rests_on.pad_loss_and_band_by_case` exists at targets.json line 882, so WL5's finding 9, first half, is false. A7's row (PLAN.md:1229) is true to those words. A5's sentence (1156-1158) says only what GF3's ledger lines show.
- **h: done but too little.** Everything is covered by key except what finding 4 lists. The `pcie_other_figures` entries are covered correctly.

## Point 4: breaks

Each break was made in a fresh copy of the five files. "Fails" lists the failing test numbers. Baseline: all seven pass, `check7-missing=0`.

**The writer's breaks, made again**

| Break | What I did | Result |
|---|---|---|
| O1 | a further quoted line after the owner's answer | fails 1 |
| O2 | "... if unable at 5Gb/s" | fails 1 |
| w1 | "... if unable or 1.25" | fails 1 |
| O2b | second answer extended | fails 1 |
| O6 | "[The lead adds, ...]" before D16 | fails 5 |
| O6b | "[the  Lead: ...]" | fails 5 |
| O7 | note dated 2026-99-99 | fails 5 |
| O7b | note dated 2026-02-30 | fails 5 |
| O9 | D13's sentence deleted | fails 7 (missing 2) |
| 7b | one approved word changed | **passes**; the report says it fails |
| 7c | an approved sentence moved inside a note | fails 7 (missing 2) |
| O5 | X `plate_within_percent` made 20 | passes, as the head says |
| 3d | both "after"s in X's row changed | fails 3 |
| 3e | one "after" changed | passes, as the report says |
| w17 | the first note lower-cased | fails 5 only; the report says 5 and 7 |
| w17_D13 | the D13 note lower-cased | fails 5 only |
| w17all | every note lower-cased | fails 5 and 7 |

**My own breaks**

| Break | What I did | Result | Does the head say it is not seen? |
|---|---|---|---|
| B1_lazy | a non-">" line continues the quote | passes | no |
| B2_after_quote | `unable") and then 1.25` | passes | no |
| B2b_bracket_then_more | `unable) or 1.25 Gb/s` inside the quote | passes | no |
| B3_inquote | "settling with 6" in line 1000 | fails 1 | n/a |
| B4_lowercase | lower-case and altered opening at 561 | passes | yes, head 45 |
| B4b_alone | altered at 561, case kept | fails 1 | n/a |
| B6_curly | note opened as `(The lead’s note` | passes (missing 1) | yes, head 49-50 |
| B7_wrongA | pointer A8 changed to A3 | passes | yes, head 44 |
| B9_futuredate / B9b_predate | notes dated 2031 and 2025 | pass | partly (form only) |
| B10_decides | a note adds a decision | passes | yes, head 41-44 |
| B12_one_line | one approved physical line deleted | **passes** (missing 1) | **no** |
| B12b_two_lines | two physical lines deleted | fails 7 | n/a |
| B13_moved | an approved line moved to the end | passes | yes, head 39 |
| B14_added | a new sentence added between paragraphs | passes | yes, head 38-39 |
| B18_one_in_note | one approved line moved inside a note | passes (missing 1) | **no** |
| B19_noteclose | `)] *` for `)]*` | fails 5 and 7 (missing 24) | n/a |
| B20_dup_line | an approved line duplicated | passes | yes, head 38 |
| 7b2 | one word changed in an approved line | **passes** (missing 1) | **no** |
| B26_preamble | a bad note before section 1 | passes | yes, head 46 |
| B8b_afterH2 | a note in a "## 13" after section 12 | passes | by "sections 1 to 11" at item 5 |
| B8c_inside12 | a bad-date note inside section 12 | passes | yes, section 12 is not searched |

B8 and B8_after12 were not usable: the appended note landed inside section 12, since that is the last section.

## Point 5: other things

- **Counts that match:**
  - seven checks; "Ran 7";
  - 713 distinct approved lines;
  - ten, eleven, fourteen and sixteen findings;
  - 33 limits;
  - "Three entries" in the new paragraph.
- **"No verifier has"** (PLAN.md:995-996, 1393-1395): I met no reason to doubt "no verifier has read this fourth mend". The claim that earlier writers ran their own scripts (978) rests on reports I do not have.
- **A "was checked" with no report:** "the writers of the second and third mends checked it by their own script" (978-979). I did not have those writers' reports.
- **Brief point d** (a note citing a ledger entry) holds for the ledger entry.
- **The brief's "about 95 lines of PLAN.md":** the diff has 120 lines (diff output), roughly 95 added plus changed lines. I did not count more closely.

## What I did not check

- The writer's reports PL2 and PL3 and the brief for PL3, which I do not have.
- The ledger entries that the plan cites but `lead-excerpts.md` lacks (07:54, 03:58, 04:15). I did not open them.
- Every unchanged line of section 12 and the unchanged sentences of sections 1 to 11.
- "No report sets that beside this sentence's figures", for the D10 note. I only saw VRP and RU.
- The whole of `tests/test_budget.py` and `tests/test_p0a.py`. I ran only `test_plan_amendments.py`.
- Whether commit `a638535` is the approved plan. I used `before\approved\PLAN.md`.
- Any text addressed to an agent: I met none in the files I read. I did not read the targets file's header "about" that WL5 mentioned.
