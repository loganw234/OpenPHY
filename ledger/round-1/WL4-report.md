Saved by the lead from WL4's message of 2026-12-10 (saved at 10:37 by the machine's clock, within a few minutes of its
arrival), word for word, by a script from the session's transcript. WL4 is the verifier of the plan's amendments after
their second mend (brief-WL4.md), on a copy of seam-5 at b62ef5d in which the lead had planted five errors
(key-WL4.md); the line numbers are of that copy.

# WL4 report: the plan's amendments after their second mend

Everything I ran or wrote is under `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WL4\work\`. That covers `my-limits.md` (written before I read section 12 or the test's head), `cmp_plan.py` and `cmp_plan2.py` (approved plan against the tree), `cites.py` (the cited report lines), and `breaks.py` with its outputs `breaks_out.txt` and `breaks_fixed_out.txt`. I left `tree\` untouched, made no `__pycache__`, and used no network.

Tests run on a full copy of the tree (`work\full`):
- `test_plan_amendments.py`: 6 OK.
- `test_p0a.py`: 67 OK, 1 skipped.
- `test_budget.py`: 66 OK.
- `spec/budget.py --check`: "matches".

One file has text addressed to whoever edits it: `targets.json:2` says "Do not edit: change the script and run it". I treated it as data. Nothing else I read was addressed to an agent.

## Findings, most serious first

**1. Test 3 checks nothing per key.** (`tests/test_plan_amendments.py:164-165`)
- The code builds the matching units (`here = [u for u in said if "`%s`" % key in u]`) and then never uses them. The condition is `if not any(re.search(r"\bafter\b", u) for u in said)`.
- So the test passes whenever "after" appears anywhere in section 12. It does not check that a post-hoc key is named, or that "after" stands in the key's own sentence or row.
- PL2 reported two breaks that fail test 3: 3a, a targets copy marking M's `tracking_error_ui_peak` post-hoc; 3b, F2's row losing "after". In this tree **neither fails** (`breaks_out.txt`).
- My own breaks also pass every test:
  - w4: X's `wire_against_by_kit` row changed from "made after" to "made before gate X's figures were seen". This is the kind of fault WL3 found.
  - w5: every "made after the study's (BQ)" in section 12 changed to "made once".
  - w6 and w7: a post-hoc key whose row says no "after".
- With the one-word fix `said` → `here` in the condition, all of these fail test 3 (`breaks_fixed_out.txt`).
- This makes three texts false: item 3 of section 12's introduction (PLAN:942-943), the head of the test file (lines 10-11), and PL2's report table (PL2-report:99).
- This may be the lead's own edit. It is a real fault either way.

**2. A2 states the thinnest margin wrongly.** PLAN:1032-1033 says the 5 Gb/s pulse-width total is met "with 0.0042 UI of room (`room_ui`)". The file has `room_ui` 0.0024, `room_ps` 0.48 (`targets.json:1093-1094`). I recomputed it: 0.9024 − 0.9 = 0.0024. PL2's own report (line 43) says 0.0024.

**3. A1 misreports VRP.** PLAN:986 says VRP found "that all 62 agree". VRP-report:77 says **62 checked, 61 agree**; the miss is VTX-AC-CM-PP at 5.0 GT/s (VRP finding 1). PLAN:989 then says "no report shows a second agent checking these figures, their table or their rows on the document". That overstates the absence:
- VRP did check Table 8-6, the PLL figures' table (62 cells).
- It also checked Table 8-11's 30 cells, all agreeing; RP puts the receiver's PLL rows there (RP-report:138).
- What is not shown is only whether the PLL rows were among those cells.

**4. A7 gets M's `steady_error_within_percent` wrong.** PLAN:1121 calls it "The row's own figure."
- The file (`targets.json:1008`) says: "the lead's choice of tolerance; the plan gives the check and no number (added after P0a's review, which showed check 2 could be passed with no saturation)".
- The approved row (3) gives no number.
- The plan's line hides both whose the line is and that it was added after a review's result. WL3's copy had this right (WL3-report:220).
- No test sees it: the file's words contain "after" but not "seen", so test 3 does not ask for it.

**5. A2's USB "thin place" understates what USB's informative figures show.**
- PLAN:1033-1035 names only that the clock band alone leaves 0.930 UI against 0.96.
- The file (`usb_against_ours`, lines 1341-1424) shows our transmitter also misses USB's `min_pulse_total_ui` of 0.9 in every way it is counted: 0.8724 with the shift left out, 0.8453 with it counted, 0.8417 at 4.0 dB.
- The deterministic smallest pulse is missed by more than the band alone: 0.89 and 0.8629.
- Nothing is bound to these figures, but a reader of A2 is not told they are missed.

**6. A2 leaves out the file's loop-bandwidth question (`loop_bandwidth_question`, `targets.json:146-229`).**
- At 5 Gb/s a compliant far end's tone below 5 MHz can reach our receiver up to 2.5 times as large as the limits count it: 0.286 UI at 2 MHz, tending to 0.375 UI.
- The receiver's own test need not probe 2 to 5 MHz.
- Against a 0.0461 UI margin this bears directly on A2's "This bears on the owner's answer on the rate". Section 12 gives only `loop_unknown` ("tracking is one allotment").

**7. Gate A in A7 repeats wording a verifier faulted.** PLAN:1124 repeats the file's "the line it is held to is the plan's".
- WA6-report:133 says that wording "hides that 15 now bounds a quantity whose own spread is about ±5, not the chain's 15 to 17".
- GA6-report:42: the slow corner has exactly the minimum 4 entries counted, and "One more entry out of reach there would make that corner FAIL".
- A7 gives neither.

**8. An approved sentence about the first rate has no note.**
- D7's *Wrong if* (PLAN:316-319) ends "Then the band, N or the first rate changes before anything else is built". A8's list (PLAN:1152-1155) does not include it.
- Same kind, smaller: D15's *Wrong if* (D12) at PLAN:438-439, and the first question of "What round 1 answers" (PLAN:759-761, USB log's spread).
- Section 12 says only "as far as they have been found", so this is not a false claim. But the brief's point 3 asks for every such sentence.

**9. "What has and has not been checked" does not keep its own rule ("Each sentence names the report that shows it").**
- "*The F gates*" (PLAN:1259-1260) names no report. PL2-report:42 says "that none is verified is the lead's word". The tree has no F gate at all.
- A3's "The gate's first draft holds no jitter check" (PLAN:1052) and A5's "not yet written to these lines" (PLAN:1083-1084) also rest on no report here.
- The citation for gate A's "19 of 24" (GA6-report lines 28 to 39) misses the line that states the count (GA6-report:16, "24 entries; 19 counted").

**10. The test's head leaves out blind spots I demonstrated.**
- Test 1 holds the start of a quotation, not its end. "Try for 5Gb/s, accepting 2.5 if unable or 1.25" passes (w1), though the head says the words go on "exactly as his words do" and the brief says "exactly and whole".
- Test 5 sees only text spelled "The lead's note". A lower-case note, or "[Lead note …]", is neither checked nor counted (w17, w18).
- Test 4 asks only for keys whose `rests_on` does not *begin* with "the plan's row for this parcel". A key that begins so and then adds a post-hoc decision is not required (w7). The test also never holds A7's "Keys not listed rest on the plan's row" (PLAN:1115). In this file that sentence is already loose for M `control_step_per_word` ("the limit is computed") and X `sg13g2_metal2_over_metal1_af_um2` ("computed by the lead … checked once").
- Test 3's "decided after figures were seen" is narrower than the file's own wording. "Added after P0a's review" (M) and "after verifiers WX and WX2" (X `doubled_ratio_within_percent`) are outside it.
- Test 5 would take "decision A3" as pointing to amendment A3. The file names the lead's fourth-round decisions A1 to A6, the same labels as the plan's amendments. For example, A4's tone line is the file's "decision A5", and the file's "(A6)" means "common clock only".
- The test does not check that `targets.json` is what `budget.py` writes. `test_budget` does.

**11. Limit glosses that drop the part a plan reader needs.**
- `supply_tone_stimulus` (PLAN:1217, and A5) drops "nothing between the listed frequencies is tried".
- `channel_isi` (PLAN:1191) drops "it must fit in left_ui". That matters at 0.0461 UI left.
- `incoming_meaning` (PLAN:1203) says only "what `rates.*.incoming` now holds".
- `unread_protocols` (PLAN:1219) drops "SATA's 0.52 stands in".
- Not in the limits list but in the file, and not in section 12:
  - "No gate yet holds the duty range: the output stage's gate draft applied +-0.020, which is twice it" (`edge_band_note`).
  - The full swing is measured "into the compliance test load (which the text does not define)", with other swing figures in the text not chosen between (`swing_note`). A5 holds the swing to 0.8 to 1.0 V without saying either.

**12. F1's ring line: whose and when.** A7 ("See A3") and A3 say only "the allotment is the lead's".
- The file (`F1.rests_on.ring_adjacent_edge_random_ps_rms_line`) makes the line itself the lead's decision 4 of the third round and B4 of the fourth.
- Both were made after the specifications were read and checked and after a verifier checked the budget.
- A7's blanket sentence covers whose it is, but not when.

**13. The ledger excerpt is inconsistent with itself.** `lead-excerpts.md:41-43`: an entry stamped 04:15:01 says the owner's message was "received about 04:20". The plan does not quote that time.
- The same entry's reading 3 gives three steps for the sampler (6, then 5, then 2.5 Gb/s).
- The plan's reading under O2 (PLAN:570-572) gives only 6 then 5. That is not wrong, but it says less.

**14. Smaller points.**
- A1's correct statements and A9's citations hold (table below).
- F1 `reported_lines_ghz` is "reported, no pass" in the file, which A7's row does not say.

## My limits and how each ended

These are the items in `work\my-limits.md`. PLAN line numbers are the tree's.

| Item | Ended |
|---|---|
| a1 figures vs the specifications not checkable | stated at 1247-1254 |
| a2 de-emphasis inference and its fail counts | stated at 1017-1021 |
| a3 stressed-eye inferences at both rates; width at 1e-12 | stated at 1023-1030 |
| a4 allotments unmeasured | stated at 1187, 1114 |
| a5 0.5 ps assumed; 0.569 / 0.853 / −0.0052 | stated at 1039-1048 |
| a6 pulse-width total room | **a finding** (2: wrong figure) |
| a7 supply tone, clock path | stated at 1086-1100; "nothing between frequencies" is **a finding** (11) |
| a8 crosstalk | stated at 1198 |
| a9 channel ISI, temperature, "<", return loss | stated at 1191-1193, 1209; "must fit in left_ui" is **a finding** (11) |
| a10 common mode at pins and in sums | stated at 1059-1061 |
| a11 pad model, pins or pad, assumed protection and bond | stated at 1206-1207; approved D16 |
| a12 separate clock, SSC residual, loop unknown, loop-bandwidth question | first three stated at 1211-1212, 1204; the loop question is **a finding** (6) |
| a13 combinations, subset showing | stated at 1089-1099 |
| a14 ring band and cycles | stated at 1048-1050 |
| a15 test duration, unread protocols, USB far end, generator de-emphasis, behavioural clock | stated at 1188, 1202, 1218-1220; "SATA 0.52 stands in" is **a finding** (11) |
| a16 Gaussian, root-sum-square, linear addition, conservative band | stated at 1190, 1200-1201, 1208 |
| a17 meaning of `incoming` | **a finding** (11) |
| a18 post-hoc decisions | A, X, F2, F3 stated at 1124-1140; M's steady tolerance is **a finding** (4) |
| a19 readings of the owner's answers are the lead's | stated at 553-572, 969, 1149-1151 |
| a20 D13 margin from one chip | stated at D13 (approved) and 1132 |
| a21 F gates unverified; gate figures from runs | stated at 1255-1260, but without a report: **a finding** (9) |
| a22 spread comparison owed | stated at 1160-1169 |
| a23 F3 draft applied twice the duty range | **a finding** (11) |
| a24 20 mV noise scale | stated at 1135 |
| a25 swing load undefined, other figures | **a finding** (11) |
| a26 6 dB cases at 2.5 Gb/s | stated at 1077-1078 |
| a27 reports with no line | stated at 1146 |
| a28 stage's uncorrelated method and bands | stated at 1067-1070, 1086-1088 |
| a29 0.9 share of height | stated at 1142 |
| a30 gate A: 5 of 24 not counted; slow corner at the minimum; WA6's caveat | 19 of 24 stated at 1124; the rest is **a finding** (7) |
| a31 X's departure | stated at 1126 |
| a32 M tolerances | stated at 1120; steady is **a finding** (4) |
| a33 D's 4 and 8 words | stated at 1103-1105 |
| a34 sampler clock | stated at 563-572, 1154 |
| a35 approved sentences needing notes | **a finding** (8) |
| b1 truth of sentences | stated at test head 21 and PLAN 949 |
| b2 figures | stated at test head 22 |
| b3 key in wrong place | stated at test head 21-22 |
| b4 test 3's "after" | **a finding** (1: does not work at all) |
| b5 row-words prefix in test 4 | **a finding** (10) |
| b6 `rests_on` outside the pass lines | stated by scope at test head 10-13 ("pass-line key") |
| b7 quotation extension; unmarked reading | reworded opening and unmarked reading stated at head 22-24; extension is **a finding** (10) |
| b8 approved text not held | stated (head line 5 "nothing else"; PLAN 1244) |
| b9 notes missing or misplaced | stated at head 22-23 |
| b10 key anywhere in the file | stated at head 17-18 |
| b11 targets current with budget.py | **a finding** (10, minor) |
| b12 how section 12 is bounded | not stated; fails safe for tests 2 and 4. **a finding**, minor |
| b13 glosses of limits | stated at head 21 |
| b14 notes not spelled "The lead's note"; decision labels colliding with amendment numbers | **a finding** (10) |

## The six points, briefly

**1. Who read or checked what.**

| Plan line | Claim | Report and lines | Agree? |
|---|---|---|---|
| 981-983 | RP gives the PLL figures for Tables 8-6 and 8-11 from its own extraction | RP 46-48, 92-102 ([X] at 94), 138 | agree |
| 984-985 | the lead read the rows under 8-6's heading; extract scrambled | ledger 07:54 (excerpts 82-84) | agree |
| 986-988 | VRP: 62 cells, "all 62 agree"; PLL rows not named; checks RP's PLL example | VRP 73-77, 92, 174 | **no**: 61 of 62. Also VRP checked 8-11's 30 cells (finding 3) |
| 989 | no report shows a second check of the figures, the table or the rows | VRP 73-88 | **overstated**: the table was checked |
| 1106-1109 (A6) | WL3 recomputed 268, 5, 3 | WL3 219 | agree |
| 1161-1164 (A9) | RU: Tables 6-17 and 6-18, and 6-16 informative; VRU checked those cells | RU 17, 146, 179-194; VRU 73-75, 129-133 | agree |
| 1167-1169 | RU's ECN gives the slope limit | RU 323 | agree |
| 1171-1172 | RP and VRP on the reference clock and SSC | RP 51; VRP 161-169 | agree |
| 1173-1174 | idle-detect window read | RP 58 | agree |
| 1175-1176 | 3.0 ps from RT, checked by VRT | RT 64; VRT 91 | agree |
| 1227-1230 | VSB4 and VSB5 recomputed the margins; WL2 and WL3 again | VSB4 158-173; VSB5 124-136; WL2 150; WL3 210 | agree |
| 1231-1232 | VSB4 got the fail counts; WL3 recounted | VSB4 182; WL3 42 | agree |
| 1233-1237 | plants: the first four findings of each = SB5 and SB6's lists; both read the writer's words | VSB4 11-49 / SB5 21-25; VSB5 11-34 / SB6 21-26; VSB4 245-249; VSB5 182 | agree. That they read the proposed words, not the plan, is a fair reading of "PLAN.md words" |
| 1238 | sixth round: no number changed | WL2 203 | agree |
| 1239-1241 | figures compared with the file | WL2 135-156; WL3 198-228 | agree |
| 1242-1244 | approved text compared by script | WL2 133; WL3 106-112 | agree. My own script also finds every approved line present, apart from the header's end, 24 notes and the two-answer block |
| 1245-1246 | VSB5 compared the PLL figures with RP | VSB5 182 | agree |
| 1247-1254 | readers' extraction methods; VSB4 read 8.3.5.3-5 | RP 10; VRP 8-11, 71-88; RP2, VRP2, VRP2b line 7; RU 8; VRU 8; VSB4 262 | agree |
| 1255-1258 | 19 of 24 from gate A's run, checked by its verifier | GA6 28-39; WA6 130 | agree in substance; the count is at GA6 16 (finding 9) |
| 1259-1260 | F gate drafts not verified | none | **no report** (finding 9) |
| 954-955 | WL2 and WL3 named sentences needing notes | WL2 32-37; WL3 55-62 | agree |
| 1224 | 61 unpinned notes | WL2 81 | agree. The 45 pinned texts I counted myself in `test_budget.py:584-628` |

The three ledger entries:
- 03:58 and 04:15: the plan quotes both questions word for word. The owner's answers in the ledger match the plan exactly.
- 07:54: supports A1's sentence on the lead's reading of the table heading.
- The ledger's own 04:15 versus 04:20 inconsistency is finding 13.

**2. Section 12 against the targets file.** These agree:
- 0.40 / 1.5 MHz, 0.32 / 3.4 ps; 0.37, 0.52, 0.35; 2.42 ps and 40 ps; 180 / 145 mV at 1e-6.
- 0.110 = 0.100 + 0.010; swing 0.8-1.0 and 0.4-1.0 V; windows 2.5-4.5 and 4.5-7.5 dB.
- Fail counts 8, 7, 4. Margins 0.0461, 0.0615, −0.0563, −0.1931, USB 0.3435 (I recomputed 0.6 + 0.1978 + 0.1407 and 0.4408 + 0.2356 + 0.2775).
- 0.96, 0.930, 0.030; 1e-10 and 1e-12.
- 0.569, 0.0124, 0.853, −0.0052 (recomputed: 0.5686, 0.01241, 0.8529, −0.00517).
- 150 mVpp at 120 MHz; 175 and 100 mVpp. 256 and 128; 1e4; 10 kHz to 20 GHz; 7.6 percent (1 − cos π/8 = 0.0761).
- 481.2 and 360.9 mV (recomputed: 800 × 10^(−3.5/20) × 0.9 and 800 × 10^(−6/20) × 0.9). 150 and 100 mVpp AC common mode.
- Gate D: 4, 8, 5, 3, 268, 2. PLL ranges. 33 limits (counted). 45 texts. 19 of 24. 1.50-3.00 and 0.30. 333.3 ps, 1.25 and 1.5 GHz.
- Every backticked key exists (test 6 also passes).

Disagree: 0.0042 (finding 2) and "all 62 agree" (finding 3).

A7, row by row:

| Rows | Verdict |
|---|---|
| M `integral_path_saturates_ppm`, the two tolerances, the two allotments | true |
| M `steady_error_within_percent` | **false** (finding 4) |
| A `chain_within_percent`, `spice_report_only` | true |
| A `spice_against_by_kit` | true but omits WA6's caveat (finding 7) |
| X (all rows) | true; `doubled_ratio_within_percent` is "after WX and WX2" as the file says |
| D | true |
| F1 phase spacing, schematic | true; reported lines omit "no pass" |
| F1 ring | whose and when not given (finding 12) |
| F2 (all rows) | true, post-hoc marked where the file says so |
| F3 (all 26 keys) | present and true to the decisions' numbers and rounds |
| F4 | true; nothing departs |

**3. The plan, change by change.**
- Every approved line outside the header's first paragraph is present word for word (`cmp_plan2.py`: the only insertions are the 24 notes and the two-answer block under O2).
- The owner's words are quoted exactly at 551, 568 and 966-967, and every reading of them is marked as the lead's.
- All 24 notes are in form and true, as far as the reports show.
- A sentence still standing with no note: finding 8.

**4. WL3's findings.**
- 1, 2, 3: not in this tree (correct at 568, 966-967; 1126 says "after"; 1047 says 0.853).
- 5, 6, 7, 8, 9, 10, 11, 12, 13, 15, 16: answered and true.
- 4 and 14: answered, but the A1 rewrite misreports VRP's 62 and overstates the absence (finding 3).

WL3's limits items:
- L2, L15, L19, L20, L27, L28, L29, L35, L43, L48, L49: answered and true.
- L29 regressed: M's steady tolerance (finding 4).
- L40: answered on the lead's word only (finding 9).
- L41 and L50: answered with a wrong figure (finding 2).
- L42: answered in part (finding 5).
- L46: not answered in the plan; it concerns other files, listed for the lead.

**5. The test.**

What each check holds at its boundary:
1. Each case-sensitive "Try for 5" or "Hold to 6", spaces or line-break plus indentation plus "> ", must be followed by his full words. Extra words after them pass.
2. Set equality of the limit keys against names in single-line backticks anywhere in section 12.
3. As coded: only that some sentence of section 12 contains "after" (finding 1).
4. Keys whose `rests_on` does not begin with the plan's-row words must be named anywhere in section 12.
5. Text spelled "The lead's note" between sections 1 and 12 must be in form and name at least one existing A-number.
6. Each backticked name is a key, or a dotted path, anywhere in the file.

PL2's breaks:
- 1, 2, 4, 5a, 5b, 6a and 6b fail as reported.
- **3a and 3b do not fail.**

My breaks:
- These fail their test: w2 (opening spaced), w13 (new limit in the file), w14 (wrong dotted path).
- These pass every test:
  - w1 (quotation extended), w3 (opening reworded; stated in the head).
  - w4, w5, w6, w7 (post-hoc rows; finding 1).
  - w8 (figure changed; stated), w9 (note points to the wrong amendment; stated), w10 (note deleted; stated).
  - w12 (approved sentence changed; covered by "nothing else").
  - w15 (false limit gloss; stated), w16 (reading unmarked; stated).
  - w17 and w18 (malformed note; not stated).

**6. Other:** findings 5 to 7, 11 and 13.

## What I did not check

- Any figure against the USB or PCI Express text: not available, not looked for.
- WX, WX2, BQ, VBQ, the full ledger, and the F gate drafts: not in my folder.
- `gates/run`, and gates A and X: they need the image.
- The 61 unpinned notes: not recounted.
- Whether the owner's two quotations match the session's transcript: I checked them only against the ledger excerpt.
- Whether VSB4 and VSB5 read the writer's proposed words rather than the plan: their wording supports that reading, and I could not confirm it further.
