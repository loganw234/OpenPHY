# PL3: the plan's amendments, third mend (on the verifier WL4's report)

From the lead, 2026-12-10. For the writer of the second mend (PL2), resumed. WL4 read your mend on a copy of
the seam in which the lead had planted five errors. Its report is `WL4-report.md` in the ledger folder (its
line numbers are of its copy: PLAN.md's are within a line or two of the seam's). Read it whole first.

## What in WL4's report is not in the real text

Five of its points are the lead's plants and are **not** in your text. Check each is as you wrote it and do
nothing more for it:
- its finding 1: `tests/test_plan_amendments.py`, the third check's condition read `for u in said` in its
  copy; yours reads `for u in here`. (So its "3a and 3b do not fail" is of the planted copy. Its own run
  with the word put back shows your breaks and its w4 to w7 failing test 3.)
- its finding 2: "0.0042 UI of room"; yours says 0.0024.
- its finding 3, first half: "finding that all 62 agree"; yours says 61. **The second half is real** (below).
- its finding 4: M's `steady_error_within_percent` as "The row's own figure"; yours says the lead's
  tolerance, its check added after P0a's review.
- its finding 11, first item: A5's "Nothing between the listed frequencies is tried" taken out; yours has it.

Everything else in the report is of your text and is yours to answer. The lead's decisions on each:

## What is owed

1. **A1 overstates what is not shown** (finding 3, second half). VRP checked the cells of Table 8-6 (62; 61
   agree, and say which does not) and of Table 8-11 (30, all agreeing; RP puts the receiver's PLL rows
   there). What is not shown is only whether the PLL rows were among those cells. Say exactly that, with the
   lines.
2. **A2, USB's informative figures** (finding 5). The "thin places" paragraph names only the clock band
   against the deterministic smallest pulse. The file's `usb_against_ours` shows more that is missed, with
   nothing bound to it. Name the keys and give the figures as the file has them, each beside its key, and
   say plainly that these are informative and nothing is held to them.
3. **A2, the loop-bandwidth question** (finding 6): `loop_bandwidth_question`. It is the lead's decision 10
   of the budget's third round, corrected in the fourth, "a question answered, deciding nothing". It goes
   into "What is open in A2 and is the owner's", in the file's own terms and no stronger: at 5 Gb/s, with
   our loop taken as first order at about 2 MHz (the lead's word) against the specification's 5 MHz corner,
   a compliant far end's tone below the corner can reach our receiver larger than the limits count it; the
   figures by key (`largest_ratio`, `tone_at_2_mhz_reaches_us_ui`, `tone_bound_as_f_falls_ui`); what is not
   known (the far end's spectrum, our loop's order and real bandwidth); that the receiver's own test need
   not probe 2 to 5 MHz; and that none of it is in the 0.0461 UI. Say also what the file says of 2.5 Gb/s.
   Then add the key to the list a reader is pointed to. This is the finding the owner most needs to see:
   write it so that a reader of A2 alone cannot miss that it stands beside the margin.
4. **A7, gate A's row for `spice_against_by_kit`** (finding 7): add what WA6 and GA6 say and the row leaves
   out (the line now bounds a quantity whose own spread the verifier puts at about 5; at the slow corner
   exactly the least number of entries is counted, and one more out of reach fails the corner), each with
   its report and line. Gate A's seventh round is running and changes this key's words in the file; the
   lead will revise the row at that merge. Write it true to the file as it is on your base.
5. **Approved sentences with no note** (finding 8): D7's "Wrong if" (the first rate), D15's "Wrong if" for
   D8 and D9 (the USB log's spread), the first question of "What round 1 answers" (the same). Add the
   notes, add them to A8's or A9's list, and search again as WL4 did: every approved sentence that names
   the first rate, the committed rate, 2.5 Gb/s as the first chip's, the sampler's clock, or the USB log's
   spread figures. Say in your report how you searched and what you looked at and left without a note, and
   why.
6. **"Each sentence names the report that shows it"** (finding 9). Three sentences do not: the F gates'
   drafts being unverified; A3's "the gate's first draft holds no jitter check"; A5's "not yet written to
   these lines". The cell gates' first writers left `GF1-report.md` and their own ledgers `GF1.md` to
   `GF4.md` in the ledger folder (the closing entries are their reports): cite what those show, by file and
   line; where a sentence rests on the lead's word alone, say "the lead's word; no report". All four gates
   are being revised now (rounds started 2026-12-10 between 09:58 and 10:29, none reported): say so, as the
   lead's word. The count "19 of 24" is at GA6-report line 16: mend the citation.
7. **The limits' guide words** (finding 11): `channel_isi` (it must fit in what is left), `incoming_meaning`
   (say what it holds), `unread_protocols` (what stands in). Go through all 33 again, each against the
   file's whole sentence: a guide word may be short, but it may not drop the part that tells a reader what
   is or is not tried. And two things that are in the file's notes and in no limit: the duty range that no
   gate yet holds, and what the first draft of the output stage's gate applied (`edge_band_note`); the
   load the full swing is measured into and the other swing figures not chosen between (`swing_note`). A5
   holds the swing and names neither: add both to A5, by key.
8. **F1's ring line: whose and when** (finding 12). The file's `rests_on` words for
   `ring_adjacent_edge_random_ps_rms_line` say which decisions made it and when. A3 and A7's row say so.
   Likewise `reported_lines_ghz`: "reported, no pass" (finding 14).
9. **The sampler's three steps** (finding 13). The lead's ledger entry of 04:15 reads the two answers
   together as three steps for the sampler (the clock of 6 Gb/s, then of 5, then of 2.5 at divider 2). The
   plan's reading under O2 gives two. Add the third, marked as the lead's reading like the rest. (The
   "about 04:20" in that entry was corrected by the entry after it, of 04:15:08; the plan quotes no time,
   so nothing changes there.)
10. **The test** (findings 1 and 10, and its limits b5, b7, b11, b12, b14). Mend what can be held, and state
    in the head what cannot:
    - check 1: the owner's words must also **end** where his end. Decide what may follow them (a closing
      quotation mark, a line's end, a closing bracket) and fail anything else. Show "…if unable or 1.25"
      failing.
    - check 3: widen "decided after figures were seen" to what the file's words actually say. WL4 names two
      that the present rule passes by: "added after P0a's review" and "after verifiers WX and WX2". List by
      a script every `rests_on` text that holds "after", decide for each whether it is of this kind, and
      make the rule take every one you decide is (say in your report which you decided are not, and why).
    - check 4 and A7's sentence "Keys not listed rest on the plan's row": WL4 names two unlisted keys whose
      words begin with the row and then add something (`control_step_per_word`,
      `sg13g2_metal2_over_metal1_af_um2`). List by a script every unlisted key whose words say more than
      the row's words, and either list it in A7 or make the sentence say what is true of the unlisted. Then
      hold it: the test fails if an unlisted key's words go beyond what the sentence allows.
    - check 5: a note not spelled exactly "The lead's note" is seen by nothing. Hold every bracketed note
      in sections 1 to 11 (the approved text has none of that shape of its own: check that by a script
      against the approved plan and say so), not only those so spelled. And a note's pointer must be an
      amendment, not any "A" and a number: the targets file calls the lead's decisions of the fourth round
      A1 to A6 as well. Choose a form for the pointer that cannot be confused, use it in every note, and
      hold it.
    - state in the head: how section 12 is bounded; that `tests/test_budget.py`, not this test, holds the
      targets file to `spec/budget.py`.
    - every changed or new check is shown failing under the break it is named for, in a scratch copy, and
      passing on the mended plan. Make WL4's w1, w4 to w7, w17 and w18 again and say what each now does.
11. Section 12's introduction and "What has and has not been checked" brought up to date: three verifiers
    have now read this section (WL2, WL3, WL4: eleven, sixteen and fourteen numbered findings); by the
    lead's record five of WL4's points came from the lead's alterations; this third mend has been read by
    no verifier.

## Rules

- Work in your worktree `C:\Users\logan\source\repos\OpenPHY-parcels\plan-amend`, on your branch. First
  `git merge seam-5` (the seam is at 88eb3b5: your mend with the lead's one edit under O2, and gate M's
  fifth round; a merge, no rebase; if it is not clean, stop and report). Edit only `PLAN.md` and
  `tests/test_plan_amendments.py`. Not `spec/`: where you find the file wrong, report it.
- **No approved sentence is removed or reworded.** Run your approved-lines script again at the end and give
  its counts.
- The figures stay the file's: every figure you add stands beside its key and is read from
  `spec/targets.json` on your base by a script, not typed from this brief or from WL4's report.
- The owner's words, exactly and whole: `Try for 5Gb/s, accepting 2.5 if unable` and
  `Hold to 6 if able, settling with 5 if unable`. Every reading of them is marked as the lead's.
- The specifications are not to be opened: what a report says of them is what you cite.
- Desktop only, short single commands, `export OPENPHY_NO_DOCKER=1;` at the front of each, `python -I -B`,
  one process at a time, scripts by the Write tool. **Finish before 14:30**: from then until 06:00 tomorrow
  no Python test or script of more than a second or two may run on this desktop. If you are not done by
  14:10, commit what is whole, and report what is left.
- Tests to show at the end: `tests/test_plan_amendments.py`, `tests/test_p0a.py`, `tests/test_budget.py`,
  and `python -I -B gates/run --no-tests` (exit 3, no FAIL), each with its last line. Remove any
  `__pycache__` you make.
- Commit on your branch with your own session's Co-Authored-By line. Push nothing.

## Report

Your last message, headed `# PL3 report: the plan's amendments, third mend`: the commit; each of the eleven
points, done or not and where (file and line); for each of WL4's findings 1 to 14 one line (a plant and not
in the text, checked; or answered, where); the list of what you searched for under point 5; the test's
breaks with the test each failed under; the approved-lines counts; the tests' last lines; what you could not
do and what is the lead's to decide. An interim sentence as the last message loses the report.
