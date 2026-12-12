# Gate D, round 5: what the second verifier found in the mended gate

For GD4 (the writer of gate D's fourth round), from the lead, 2026-12-10. Your tree is the worktree
`C:\Users\logan\source\repos\OpenPHY-parcels\gate-D4`, branch `gate-D4`, at your commit a0a2d73. Everything
in `brief-GD4.md`, `brief-gates-common.md` and `brief-machines-2.md` still holds: edit only under
`rtl/gate/`; no Docker on the desktop; runs in the image on aibox, two busy processes of yours at most; no
run of yours may finish between 08:25 and the release of desktop booking B0907.

## What happened

Your round 4 was merged on the seam branch and a second verifier (WD2) was given a copy of it with four
errors planted by the lead in what you changed. It found all four, and it found faults of the gate as you
left it. Its report is `.ledger/round-1/WD2-report.md`. **Its findings 1, 2, 3 and 5 are the lead's plants
and its finding 4 follows from them: none of the five is in your tree.** (For your interest: with the two
plants in the code, three of your tests failed by name and the harness stopped with BASELINE NOT CLEAN; that
part of your work held.) Your work is its findings 6 to 9, and two things the lead read in the harness.

WD2's stubs are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WD2\work\stubs\`
(`wd2_packed`, `wd2_loop_through_helper`, and three made for the plants). You may read and copy them; they
are another agent's work, so read each before you use it.

## The work

1. **WD2's finding 7: a combinational loop that runs through a helper module passes L2.** `check -assert`
   looks inside one module at a time. Flatten the design before the check (after `hierarchy`, and say in the
   README where in the script and why), and show with the real Yosys in the image that: the passing stub and
   the honest sub-block encoder still pass L2; `fail_latch` and `fail_comb_loop` still fail L2 and nothing
   else; WD2's `wd2_loop_through_helper` now fails L2. Make that stub a failing stub of the gate with a kept
   run, and give the lead its registry entry in your report as you did for `fail_comb_loop`. If flattening
   changes what any other check sees, say so with the lines. State in the README what L2 still cannot see.

2. **WD2's finding 9, first part: honest work could fail N1. This is the lead's doing, not yours.** Item 6
   of your last brief asked for the count widened to literals of any width and base at the same line of 16.
   With any small constant now able to count (110 of the values 0 to 255 are code words in one bit order or
   the other), a parcel of five honest modules could reach 16 by its ordinary constants. The lead's decision,
   marked as the lead's and the owner's to overrule:
   - `table_words_limit` (16) goes back to what it judged before round 4 and what the first verifier
     judged: distinct code words among **sized ten-bit literals**, over all the parcel's sources.
   - a second line, `table_words_limit_any_form`, judges distinct code words among literals of **every**
     form the scan reads (ten-bit ones included). Its figure is the lead's assumption: **a quarter of the
     number of distinct code words in the table, rounded down** (count them from the table in the gate's
     code or a test; write the figure in `authority.json` with words that say whose assumption it is and
     what it rests on, and hold it with a test that recomputes it). A copy of the table needs hundreds of
     words in any form; honest sources are expected to hold a few tens.
   - print both counts on N1's line in every run. Give the lead, in your report, both counts for `pass` and
     `pass_subblock_enc`, and the largest any-form count you can reach with an honest design you would
     defend (say what you put in it): that is the measured margin under the second line.
   - the README tells a builder plainly what counts under each line, and that an encoder which writes out
     the twelve control characters as ten-bit words in both disparities holds 24 and fails the first line
     (one column and an inversion holds 12 and passes), if that is true of the scan; check it with a stub
     or a test rather than by reading.
   - tests: at the first line, 15 pass and 16 fail (as now, for ten-bit literals); at the second, one under
     passes and the figure fails, in a form that is not ten-bit; an honest source with many small constants
     of other widths that would have failed round 4's rule passes. Breaks for each in the harness.

3. **WD2's finding 6: the whole table as one wide literal read by part-select passes N1** ("5 distinct code
   words"), and the README's list of what the count cannot see does not name it. Do not try to catch it by
   cutting wide literals into ten-bit windows: more than half of all ten-bit values are code words, so an
   honest packed table of six-bit sub-block codes would fail. Instead:
   - add a **report with no pass line**: for each of the parcel's source files, the sum of the widths of the
     literals in it (an unsized one counted at 32 bits), printed in every run, with the widest single
     literal. The whole table packed is 5360 bits in one literal; honest sub-block tables are a few hundred.
     The line says it is a report. It is for the verifier of parcel D, whose brief will require a reading
     of it;
   - keep WD2's `wd2_packed` as a report stub beside `report_concat_copy`, with its kept run showing N1
     passing and the report line showing the figure;
   - name this form first in the README's list of what the count cannot see, and say there in one sentence
     what N1 is: it catches the careless copy (an include, a path, a case of code words); it does not catch
     a determined one; the verifier's reading of the encoder, with the report above in hand, is what holds
     the rest.

4. **WD2's finding 8:** the README says four of the twelve control bytes are code words (7C, 9C, BC, DC);
   WD2 counts five, with 5C. Settle it by a test that counts them from the table, and write what the test
   shows.

5. **The harness, two things** (WD2's finding 9, second part, and the lead's reading of `mutate.py`):
   - a time limit for each break's run of the tests (a few times the unbroken run's time, measured in the
     run); a break that passes it is printed as TIMEOUT and is **not caught**;
   - a break after which the tests do not run to the end is now printed CAUGHT with no test named. The rule
     in `brief-gates-common.md` is that a break is caught only when a named test that passed on the
     unchanged copy fails. Print it as CRASHED and count it as not caught. If a break of your list then
     stops counting, the list or the tests need the change, not the rule. Tests of the harness itself for
     both cases (a break that hangs, a break that kills the run), and for the two it already handles (text
     not found, baseline not clean): what is the last line and the exit code in each.

6. **The README's figures of its own runs** ("172 tests", "baseline: 611 ...", "64 of 64 breaks caught", "on
   the tree of this commit") are to be rewritten from runs on your final tree, and the break run's whole
   output is to be kept in the tree (`rtl/gate/controls/break_run.txt`, written by the run that the README
   cites), so that the lead and a verifier can read it against the tree. Say in the README how it was made.

7. Every kept run that your changes touch is remade from the final tree (all of them, if L2's script or N1's
   line changes what they print). No carriage returns.

## Report

As last time: your last message is the report; the ledger entry goes in `GD4.md` (append). Give the commit,
the gate's new hash from `python -I -B gates/run --hash`, the registry entries for the lead to add, the
baseline line and the last line of the break run, the tests' last lines, the table of controls, the counts
asked for in item 2, what you found that this brief did not ask for, and what you did not do or run.
End the commit message with the attribution line your own session's note gives for your model (corrected by
the lead at 04:06: the earlier briefs told agents to write the lead's model line, which was the lead's error).
