Saved by the lead from the plan's writer's message of 2026-12-10 (saved at 10:49 by the machine's clock, within a few
minutes of its arrival), word for word, by a script from the session's transcript. The writer is PL2 resumed for the
third mend of the plan's amendments (brief-PL3.md, on plan-amend-2); this is its final report.

# PL3 report: the plan's amendments, third mend

The third mend is done and committed as **903917e** on `plan-amend-2`. Nothing was pushed. All the required tests pass and the approved-lines check finds nothing missing.

**Merge.** `git merge seam-5` was clean. My branch was already inside seam-5, so the merge was a fast-forward to 88eb3b5 and made no merge commit. Only `PLAN.md` and `tests/test_plan_amendments.py` were edited.

## The eleven points
Line numbers are of `PLAN.md` at 903917e.

1. **A1: done**, at lines 1002–1007. VRP checked 62 cells of Table 8-6, of which 61 agree; the one that does not is VTX-AC-CM-PP at 5.0 GT/s (VRP lines 73 and 77). It also checked 30 cells of Table 8-11, all agreeing (VRP line 80). What is not shown is only whether the PLL rows were among those cells. The matching item in "What has and has not been checked" is mended the same way.
2. **A2, USB's informative figures: done**, at lines 1066–1073. The two figures missed, `min_pulse_total_ui` and `min_pulse_deterministic_ui`, are given in all three of the file's ways of counting, each beside its key. The text says plainly that they are informative and nothing is held to them.
3. **A2, the loop-bandwidth question: done**, at lines 1050–1062. It has its own paragraph under "What is open", headed "Beside that margin, and not in it". It gives:
   - the 2 MHz loop as the lead's word;
   - the figures by key: `largest_ratio`, `tone_at_2_mhz_reaches_us_ui`, `tone_bound_as_f_falls_ui`;
   - what is not known;
   - that the receiver's own test need not probe 2 to 5 MHz;
   - that none of it is in the 0.0461 UI;
   - what the file says of 2.5 Gb/s.

   The `loop_unknown` limit now points to it.
4. **A7, gate A's `spice_against_by_kit` row: done**, at line 1182. It adds the spread of about 5 (WA6 line 133) and the slow corner at exactly the least number of counted entries (GA6 line 42). The row is true to the file on my base; gate A's seventh round will change its words.
5. **Approved sentences with no note: done.** New notes are on:
   - D7's *Wrong if* (line 319);
   - D15's *Wrong if* for D8 and D9 (line 440) and for D12 (line 442);
   - O2's heading, whose kit half is open (line 527);
   - the first question of "What round 1 answers" (line 770).

   M's row note (line 726) now also names A9. A8 and A9 list them all.
   - **How I searched:** grep over sections 1–11 for "Wrong if", "first rate", "committed rate", "2.5 Gb/s", "first chip", "first silicon", "6 Gb/s", "5 Gb/s", "1.5 GHz", "lane clock", "sampler's clock", "spread", "USB log" and "compliance log".
   - **Looked at and left without a note:**
     - D5's screen table and D6's rate table: facts of the band, not the first rate.
     - Section 2's paper figures, and D18's oscilloscope bandwidth (12.5 GHz).
     - The pad sentences in D16 and D17.
     - D7's sharing sentence: it already has a note.
     - Section 11's notes on the earlier review.
     - The line-157 log text: section 2's own note covers it.
6. **Sentences that name no report: done.**
   - A3 (lines 1094–1097) cites GF1-report line 90, and GF1's ledger lines 457 and 465–476.
   - A5 (lines 1128–1132) cites GF3's ledger lines 195–209, 227 and 230–233.
   - "The F gates" (line 1342 on) cites each draft's commit (GF1-report line 5; GF2 ledger line 147; GF3 ledger line 197; GF4 ledger line 280). That the drafts are unverified, and that the revision rounds began between 09:58 and 10:29, are marked "the lead's word; no report".
   - The 19 of 24 count is now cited at GA6 line 16.
7. **The limits' guide words: done.** All 33 were redone against the file's whole sentences (lines 1247–1302), including `channel_isi` (must fit in `left_ui`), `incoming_meaning` and `unread_protocols` (SATA's 0.52 stands in). `swing_note` and `edge_band_note` are added to A5 at line 1134.
8. **Whose and when: done.** F1's ring line is covered in A3 (line 1079 on) and in A7's row. `reported_lines_ghz` is marked "reported, with no pass".
9. **The sampler's third step: done**, at line 578. It is marked as the lead's reading and cites the lead's ledger, entry of 04:15, reading 3.
10. **The test: done.**
    - Its head (lines 5–38) states how section 12, A7 and sections 1–11 are bounded, and that `tests/test_budget.py` holds the targets file to `spec/budget.py`.
    - **Check 1:** after the owner's words may come only a line's end, the file's end, a closing quotation mark (straight or curly), `)` or `]`.
    - **Check 3:** a script listed all 32 `rests_on` texts that hold "after". I decided every one is of this kind: each says a decision was made, decided or added after something. None is excluded, so the rule is now "post-hoc" or the word "after" anywhere.
    - **Check 4:** a script found 8 unlisted keys whose words begin with the row's words and say more. I listed all 8 in A7, and A7's sentence now says that keys not listed have the row's words alone. The test holds that each key whose words are not exactly the row's words is named inside A7.
    - **Check 5:** every `*[` and every "lead's note" or "lead note" (any case) in sections 1–11 must lie inside a well-formed note that ends with the pointer `(Section 12: An.)`. No other A-number may stand in the note. A script checked that the approved plan has no `*[` and no lead's note in sections 1–11 (it has 9 `*[`, all in the preamble). All notes now carry the pointer, and 9 doubled "See An in section 12" phrases were removed from notes.
11. **Introduction and "checked" list: done.**
    - The introduction (lines 948–981) now gives the three verifiers and their findings: WL2 eleven, WL3 sixteen, WL4 fourteen. It says five of WL4's points came from the lead's alterations, and that no verifier has read this third mend.
    - The checked list adds WL4's approved-text check (WL4 line 221).

## WL4's findings
1. Plant, not in my text: the test reads `for u in here`.
2. Plant, not in my text: A2 says 0.0024.
3. First half a plant (my text says 61). Second half answered (point 1).
4. Plant, not in my text: the row says "The lead's tolerance, its check added after P0a's review".
5. Answered (point 2).
6. Answered (point 3).
7. Answered (point 4).
8. Answered (point 5).
9. Answered (point 6).
10. Answered (point 10).
11. First item a plant: A5 has "Nothing between the listed frequencies is tried". The rest answered (point 7).
12. Answered (point 8).
13. Answered (point 9). The ledger's own 04:15 versus 04:20 inconsistency changes nothing, since the plan quotes no time.
14. Answered: `reported_lines_ghz` is marked, and A1's and A9's citations were already true.

## The test's breaks
Each break was made in a fresh scratch copy (`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\PL2\bk3\`). The unbroken copy passes. Each break failed exactly its own test and no other.
- **Test 1:** 1 (misquote), w1 ("…if unable or 1.25"), 1c ("…if unable, or 4").
- **Test 2:** break 2.
- **Test 3:**
  - 3a and 3b: PL2's, which now fail;
  - w4 ("made before");
  - w5 ("made once" throughout);
  - w6 (A's row loses "after");
  - w7 (F4's `band_ghz` begins with the row's words and adds a decision made after figures were seen);
  - 3c (M's steady tolerance row loses "after");
  - 3d (X's row says "following the verifiers").
- **Test 4:**
  - 4: F4's `steps` rests on the lead;
  - 4b: `steps` is the row's words plus "; the limit is computed";
  - 4c: A7 loses the `codes` row.
- **Test 5:**
  - 5a and 5b: PL2's;
  - w17: a lower-case note;
  - w18: "[Lead note: see A3.]";
  - 5c: "*[Note, …]*";
  - 5d: the pointer form removed;
  - 5e: a note names the file's "decision A5" outside its pointer.

  The output's labels for w18 and 5c say "section 6", but both were placed before D16, in section 3.
- **Test 6:** 6 and 6b.

The output is in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\PL2\breaks3_out.txt`.

## Checks before commit
- **Approved lines:** 714 checked, 687 present whole, 27 present across a note, MISSING 0. Only the header's first paragraph is left out, as before.
- **Figures:** every added figure was compared with `spec/targets.json` at its key by a script (`figs3.py`); all 15 agree.

Tests and their last lines:
- `test_plan_amendments.py`: "Ran 6 tests", OK
- `test_p0a.py`: "Ran 67 tests", OK (skipped=1)
- `test_budget.py`: "Ran 66 tests", OK
- `gates/run --no-tests`: exit 3, no FAIL, last line "part run (the tests were not run): no pass given (5 notes)"

No `__pycache__` was made.

## What is the lead's to decide, and what I could not do
- **Check 3:** I took every "after" in the file's `rests_on` words as a decision made after something, which is the stricter reading. Nothing was excluded.
- **A7:** I listed the 8 keys whose words go beyond the row's, rather than loosening A7's sentence. F4's three are only "and D6".
- **Preamble notes:** the two notes at lines 8–9 are outside test 5's scope and have no pointer.
- **D7 note:** it restates the lead's reading of the first-rate answer and is marked as such. The D15 (D12) note decides nothing.
- **Gate A:** the `spice_against_by_kit` row needs revising when gate A's seventh round merges.
- **Faults in `spec/`, reported, not edited:**
  - the PLL entry has no standing;
  - the stale `spread.standing_note`;
  - `spice_report_only` cites "section 9", but the rule is in section 6;
  - `budget.py` still says SG13G2's cause "is not found" (GA6 line 152; WA6 line 151).
- **Text addressed to agents:** none met in what I read. The ledgers are being written live, and GF2's and GF4's revision entries correct their own times. I did not open line 2 of the targets file, which WL4 reports says "Do not edit".
- **Nothing left undone.** Finished at 10:48.
