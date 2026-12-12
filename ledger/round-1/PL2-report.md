Saved by the lead from PL2's message of 2026-12-10 (saved at 10:19 by the machine's clock, within a few minutes of its
arrival), word for word, by a script from the session's transcript. PL2 is the writer of the plan's amendments in
their second mend (brief-PL2.md, on plan-amend-2 from seam-5 at 87e1856).

# PL2 report: the plan's amendments, second mend

The work is committed as **2a5628e** on `plan-amend-2`. The commit changes `PLAN.md` and adds `tests/test_plan_amendments.py`, and nothing else. Nothing was pushed. I finished at 10:19 by the machine's clock.

## Checks run before committing
- The new test: "Ran 6 tests … OK".
- `test_p0a.py`: "Ran 67 tests … OK (skipped=1)".
- `test_budget.py`: "Ran 66 tests … OK".
- `python -I -B gates/run --no-tests`: exit 3, no FAIL, "part run … (5 notes)". It left `spec/__pycache__`, which I removed.
- No `__pycache__` remains in the worktree or in my scratch folder.

## The four points that came from the lead's altered copy
All four are right in my tree:
- The owner's sampler answer is quoted "settling" at PLAN 966 and 566.
- A7 says X's departure was made "after gate X's figures were seen" (table row at 1125).
- A3 says 0.853.
- `common_mode_in_sums` was stated in the old list. It is now named by key at 1061 and in the limits list.

## WL3's findings and limits items
Line numbers are those of `PLAN.md` at 2a5628e.

| Item | What was done |
|---|---|
| 1, 2, 3 | Already right (above). |
| 4 | "What has and has not been checked" (1225–1263) is rewritten. Each sentence names its report (table below). The false sentences are gone ("recomputed by nobody", and "no one but the two agents who read that specification"). Added: the gates' figures, the F-gate drafts, the owner's quotations, and that the notes are unread. |
| 5 | Notes added to the rows of M, A and X (717, 718, 720). D's note now says "four lines … A6" and points to A7 (719). The F1, F2 and F3 notes now also point to A7, and F2's to A8 (721–723). |
| 6 | New notes, each pointing to A9: section 2 item 8 (154); D2 (217); D7 (310); D10's "Wrong if" (351); O5 (598); the budget item's spread stimulus (661). F2's row and section 7 (784) point to A8. D10 and O5 say what the reports show (next section). |
| 7 | The note at 295–298 is rewritten; it now marks the reading as the lead's. |
| 8 | A7 now gives the post-hoc standing for F2 (`smallest_input_mv_pp`, `metastability_final_input_max_mv`). For F3 it gives decisions 1 and 2, all five keys, each in a row that says "after". |
| 9 | A7's row for A covers: the gf180mcuD consequence; 19 of 24; "the room between two honest decks"; and that the targets file cites "section 9" for a sentence that is in section 6. A note was added at "What round 1 answers" (770). |
| 10, L28, L48 | All 33 limits are named in file order (1182–1221). `edge_band_conservative` and `common_mode_in_sums` are named. The straight-line edge is stated (1094). The 33 kHz tone's amplitude (1024) and the far end's spectrum (`loop_unknown`) are added. A3 says the ring's line leans on the de-emphasis inference (1041). |
| 11 | A4 adds that the tone's phase is swept or argued worst (1057). |
| 12 | A5 adds four things: a run with no tone, fewer than 8 phases or no noise does not pass; transient noise over at least 1e4 crossings; "every one of the four bit slots"; and that a subset with no showing does not pass (1062–1080). |
| 13 | The 3.0 ps note is rewritten from the file's `source` (375–379). |
| 14 | A1 is rewritten (976–993); the support is in the next section. |
| 15 | The first-rate question is quoted from `lead.md` 2560–2561, beside the answer (547–549). |
| 16 | Replaced "only a figure, its unit …" with what the file actually carries (971–973). WL2's count is now "eleven numbered findings", with no count of plants. The lead's 10:04 measurement of the owner's words is stated in its own words (966–968). |
| L40 | The plan now says drafts of the F1–F4 gates exist on their own branches, none is on the seam, and none is verified. I saw that the branches exist; that none is verified is the lead's word. |
| L41, L50 | The 0.0024 UI of room is stated (`room_ui`, 1031). |
| L42 | The missed 0.96 UI is stated (`missed_on_the_allotments_worst_case`). |
| L43 | The 20 mV noise scale is named in A7's F2 row (`sampler_input_noise_mv_rms_max`; the file gives 20). |
| L46 | No change: it is in other files (`model/gate/README.md:243`, `rtl/gate/authority.json:275`). Listed for the lead. |
| L49 | The 1e-10 / 1e-12 point is stated (`usb_rx_random_jitter_ps_rms`). |
| WL2 14b, 15, 22 | Answered by 10, 11 and 10 above. |

For B, section 12's introduction now says three things: the file stands and the plan is in error where they differ; the test holds them together in six ways and no other; and it cannot see truth. A7 is now a table by gate. F4 has a line saying nothing of it departs.

## Who checked what: each sentence and its report
- **A1:** RP gives the PLL figures in its account of Table 8-6 (RP-report 46–48, 92–102, 138).
  - The lead's reading of the table heading is in `lead.md` 5041–5043 (entry of 07:54).
  - VRP reports 62 cells of Table 8-6 and 61 agree, but does not name the PLL rows (VRP-report 73–77). It does check RP's worked PLL example (VRP-report 174).
  - This confirms the lead's check: nothing shows the bandwidth and peaking rows checked on the document.
  - VSB5-report 189 ("RP gives only pages") is wrong as to RP-report section 1.2.
- **Receive sums:** VSB4-report 158–173, VSB5-report 124–136, WL2-report 150, WL3-report 210.
- **Fail counts:** VSB4-report 182; WL3-report 42.
- **The plants:** VSB4-report 11–49 against SB5-report 21–25; VSB5-report 11–34 against SB6-report 21–26.
- **Both verifiers read the writer's words, not this section:** VSB4-report 245–249; VSB5-report 182.
- **Sixth round:** WL2-report 203.
- **Figures against the file:** WL2-report 135–156; WL3-report 198–228. Gate D recomputed by WL3: WL3-report 219.
- **Approved text by script:** WL2-report 133; WL3-report 106–112.
- **Reading and checking of the specifications:**
  - PCI Express: RP-report 10; VRP-report 8–11 and 71–88.
  - The stressed eye again: RP2/VRP2/VRP2b, line 7 of each.
  - USB: RU-report 8; VRU-report 8.
  - VSB4 read part of the PCI Express text: VSB4-report 262.
- **Gate A's 19 of 24:** GA6-report 28–39; WA6-report 130.
- **The search for sentences needing notes:** WL2-report 32–37; WL3-report 55–62.
- **A9, spread:**
  - RU puts the spread in Tables 6-17 and 6-18, and calls Table 6-16 an informative jitter budget (RU-report 17, 146, 179–194).
  - VRU checked those cells (VRU-report 73–75, 129–133).
  - Neither report compares the specification with the compliance log; I searched both for "log". The file's `spread` block still rests on the log alone. So the D10 and O5 notes say that comparison is owed.
  - The PCI Express reference clock: RP-report 51; VRP-report 161–169.
  - Idle-detect: RP-report 58.
- **3.0 ps:** RT-report 64; VRT-report 91.

## Approved-lines script
`scratchpad\PL2\approved_lines.py` checks every line of `a638535:PLAN.md` outside the header's first paragraph. A line passes whole, or word for word once notes are removed and white space joined. Output:
```
approved plan: 854 lines; header's first paragraph: lines 3 to 5, left out
lead's notes in the current plan: 23
non-blank approved lines checked: 714
  present as a whole line: 692
  present word for word across a note's insertion: 22 (approved lines 104, 146, 207, 283, 295, 335, 356, 376, 404, 513, 542, 600, 654, 655, 656, 657, 658, 659, 660, 701, 706, 718)
  MISSING: 0
```
I also ran it on a copy with 0.6 changed to 0.7. It printed "MISSING: 1 … approved line 383".

## The six tests and the breaks that fail them
Each break was made in a fresh scratch copy (`scratchpad\PL2\breaks.py`, `bk\`). The copy with no break passes: "OK". Each break fails only its own test, ending "FAILED (failures=1)".

| Test | Break | Last line |
|---|---|---|
| `test_1_the_owners_later_answers_are_quoted_exactly_and_whole` | "settle" for "settling" in section 12 | `PLAN.md:964 begins the owner's words 'Hold to 6 if able, settling with 5 if unable' and does not go on as he wrote them` |
| `test_2_every_limit_of_the_budget_is_named_in_section_12` | `return_loss` no longer in backticks | `Lists differ: ['return_loss'] != []` |
| `test_3_every_line_decided_after_figures_were_seen_is_named_beside_after` | (a) a copy of the targets file marks M's `tracking_error_ui_peak` post-hoc; (b) F2's row loses "after" | `['M.tracking_error_ui_peak'] != []`; `['F2.smallest_input_mv_pp'] != []` |
| `test_4_every_line_that_does_not_rest_on_the_row_alone_is_named` | a copy of the targets file rests F4 `steps` on the lead | `['F4.steps'] != []` |
| `test_5_the_lead_s_notes_are_in_form_and_point_to_amendments_that_exist` | (a) D's note loses its comma; (b) a note points to A10 | `PLAN.md:719 is not in the form …`; `PLAN.md:109 points to A10, which is not a heading in section 12` |
| `test_6_every_key_named_in_section_12_is_in_the_targets_file` | (a) section 12 names `room_left_ui`; (b) a copy of the targets file renames `missed_on_the_allotments_worst_case` | `['room_left_ui'] != []`; `['missed_on_the_allotments_worst_case'] != []` |

No test was taken out.

The head of the test file says what it cannot see. It holds names and exact quotations, not truth. It does not see a reworded or lower-case opening, notes in the preamble, or notes that are missing.

Two stricter readings are in the test:
- The opening may be split by indentation as well as by "> ".
- Every note must name at least one amendment.

## What I want the lead to decide
1. **A8 and A9 are new amendments.** They decide nothing. I added them so that every note points to a numbered amendment, which is the stricter reading of rule 2. Keep or recast them.
2. **The USB spread comparison is owed.** D10's test, the log against the specification, has not been made. RU places the limits in Tables 6-17 and 6-18, not 6-16. Who makes the comparison?
3. **Faults in `spec/` (I may not edit there):**
   - The PLL entry carries no standing.
   - `spread.standing_note` still says "a specification nobody has read".
   - `spice_report_only` cites "PLAN section 9" for a rule that is in section 6.
4. **Stale words in other files:** `model/gate/README.md:243` and `rtl/gate/authority.json:275` (WL3 L46).
5. **The 18.8 percent behind `wire_against_by_kit`.** I found no report giving the LEF's 68.78 aF/µm. WX-report 100 has a different LEF reading. A7 therefore quotes no gate X figure. Reconcile it if the plan should quote one.
6. **The sampler question in section 5** is still the lead's paraphrase, not a quotation of `lead.md` 2671–2672. Quote it if the header's "with the lead's question" should be held strictly.

## What I did not do or could not check
- I compared no figure with either specification; neither was looked for.
- The 61 unpinned notes are not recounted; WL2's count is cited.
- That none of the F-gate drafts is verified is the lead's word. I saw only that the branches exist.
- I did not read key files or the gate reports beyond the lines cited.
- No text in any file I read was addressed to an agent.
