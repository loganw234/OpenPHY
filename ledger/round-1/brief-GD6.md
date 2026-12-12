# Gate D, round 6: after the third reading (WD3)

From the lead, 2026-12-10. For GD4, the writer of gate D's rounds 4 and 5, in the same worktree
(`C:\Users\logan\source\repos\OpenPHY-parcels\gate-D4`, branch `gate-D4`, at `9459370`; check
`git log --oneline -1` and an empty `git status --short` first). The rules of `brief-gates-common.md` and
`brief-machines-2.md` hold as before, and so does the form of your report.

## What the verifier found

Your round 5 was merged on the seam branch, and the same verifier read it a third time on a copy in which
the lead had planted three errors. Its report is `.ledger/round-1/WD3-report.md`; read it whole. **Its
findings 1, 2 and 4, and finding 3 which follows from them, are the lead's plants and are not in your tree**
(the second line judged on a difference, a TIMEOUT counted as caught, "116 pass; 117 fail" in the README):
do nothing about those four, beyond the test in item 6. Its findings 5 to 8 are the gate's own. Its stubs and
the scripts that wrote them are in
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WD3\work\` (`stubs\`, `mkdec.py`,
`mkloops.py`, `mkstubs.py`, and its kept outputs); use them, as you used WD2's.

Two of the four are the lead's doing and not yours: the second line of N1 was the lead's assumption (brief-GD5
item 2), and so was leaving wide literals to a report (item 3). This brief withdraws the first and changes the
second.

## The lead's decisions (the lead's, recorded in the ledger, and the owner's to overrule)

A. **The second line is withdrawn.** The count of code words among literals of every form measures small
   integers, not copies: WD3's copy of the table's rows passed under it at 111, most of them the case's own
   row numbers, and in round 4 the same count at 16 failed honest constants. It stays on N1's line as a
   figure with no line.
B. **The first line stays at 16 and no longer counts the control symbols' words.** A right decoder, encoder
   or aligner may know the twelve control characters as ten-bit words at both disparities (24 words); a
   copy of the table holds the data symbols' words. So: 16 or more distinct code words **of data symbols**
   among sized ten-bit literals, over all sources together, fail; the control symbols' words among them are
   counted and printed with no line. (The table has no word that is both: T5.)
C. **Rows side by side are a tripwire with a line.** Any literal that holds, anywhere in its bits at its
   true width, the two code words of one table row side by side (20 bits; either word first; each word in
   either bit order) counts that row; 16 or more distinct rows over all sources fail. This replaces "a
   literal equal to a 30-bit row fails" (which it contains) and reverses the lead's decision of round 5 not
   to cut wide literals. Before you build the rule, measure what honest text gives: the count on the passing
   stub and on the honest sub-block parcel, and on 2000 literals of 32 bits and 200 of 64 from a fixed seed
   (a kept figure in the README and a test that holds it under the line). If chance alone comes within a
   factor of four of the line, stop and tell the lead.
D. **Attributes and synthesis comments are refused by N1**, because the two tools read them differently
   (item 4).

## The work

1. **N1's counts** as A and B: `authority.json` (`table_words_limit` stays 16, its note says what is counted;
   `table_words_limit_any_form` goes, with its note and its test), `check.py`, the line N1 prints
   (`[code words of the table: A data words among sized ten-bit literals (line 16), B control words among
   them, C words among literals of every form]`). Tests: WD3's honest decoder that knows the 24 control
   words as ten-bit literals passes N1 (keep it as a stub and a kept run with `GATE D: PASSED` on the right
   modules, as `report_subblock_parcel` is kept); 15 data words pass and 16 fail; 24 control words and 15
   data words together pass; a mix of forms prints the right three counts.
2. **The rows tripwire** as C: the rule, its line in `authority.json` (`table_rows_limit`, 16, standing:
   assumed, the lead's), the count on N1's line, tests at 15 and 16 rows, in each of the eight arrangements,
   inside a wider literal at an offset, and split across two literals (which is not counted, and the README
   says so). WD3's `wd3_rows_without_flag` and the packed copies (`report_packed_copy`, WD3's
   `wd3_unsized_packed`) become failing controls if the rule catches them as they are written; for each say
   which it is and why. A packing the rule does not catch (all of one column, then all of the other; words
   interleaved bit by bit) stays stated under "What the count cannot see", with one kept report stub.
3. **The widths report tells the truth.** An unsized literal is counted at the width the compiler holds it
   at (show by a test in the image what Icarus does with an unsized literal of 1340 hex digits, and count
   that), and for each source the report adds the widths that occur 16 or more times, each with its count
   (268 literals of 29 bits is the signal the sum hid). Kept runs for WD3's two stubs. The README's sentence
   that "a source whose sum is thousands of bits holds something to read" goes: honest files sum 577 to
   2415.
4. **What Yosys reads and Icarus runs differently** (WD3 finding 7). A loop or a latch in a helper module
   marked `(* keep_hierarchy *)` or `(* blackbox *)` passes L2, because Icarus runs the body and Yosys does
   not flatten it or does not read it.
   - N1 refuses `(*` in the code unless it is the `(*)` of a sensitivity list (with or without spaces
     inside). The price (an honest attribute such as `full_case` is refused) goes in the README with the
     others.
   - Then **look for the rest of the family yourself, in the image, with both tools**, as the earlier
     differential tests did for comments: every way a source can make Yosys 0.71 read less than, or other
     than, what Icarus runs. At the least: a comment that begins `synopsys` or `synthesis` followed by
     `translate_off` / `translate_on`, `full_case`, `parallel_case`; a `specify` block; `defparam` and a
     parameter overridden by name on a helper; an `initial` block that sets a register the logic reads; a
     `generate` branch chosen by a parameter the two tools could evaluate differently; anything in
     `yosys -h read_verilog` that is on by default and drops or rewrites source. For each: a file both
     tools accept, what each does with it, and whether a loop or latch can hide there. Each real difference
     gets a rule in N1 or a change in L2's script (if Yosys has a switch that makes L2 itself robust, use
     it as well as the rule, and show it bites), a failing stub with its kept run, a test, and a break in
     the harness. Each thing tried that is no difference gets one line in the README's list.
   - WD3's three stubs (`wd3_loop_keep_hierarchy`, `wd3_loop_blackbox`, `wd3_latch_blackbox`) become
     failing controls or tests; say which and why.
5. **The README**: every sentence rounds 4 and 5 wrote that this round changes (N1's two lines, "what N1
   is, in one sentence", "for a builder", the measured counts, what the count cannot see, L2's list of what
   it cannot see, the stubs table), a "History: round 6" section, and one plain paragraph **for the writer
   of each module** saying what of theirs N1 counts, since the count is over all sources together.
6. **Tests and the harness**: a break for each new rule and each changed one, each caught by a named test
   that passed on the unchanged copy; one test that the any-form figure printed for a mix of ten-bit and
   other literals is the whole count (WD3's point that no test mixed the forms); the harness's own tests;
   the break run kept as `controls/break_run.txt`. Every kept run whose output changed made again, with the
   reason.

## What you must not do

- Add no pass line this brief does not name, and change no number of one.
- Nothing outside `rtl/gate/`. `gates/parcels.json` is the lead's: report the new hash and each new or
  changed control's registry entry in full.
- No run of yours may finish between 08:25 and the release of desktop booking B0907 (expected about 09:50
  on 2026-12-10). Aibox is crowded: at most two busy processes; book ten minutes or more as `OpenPHY/GD6`.

## Report

Your last message, headed `# GD6 report: gate D round 6`: the commit; the gate's hash; for each of A to D
what was built and the test that holds it; the chance figures of C; the table of what you tried under item 4
with what each tool did; N1's counts on every stub; the tests' and harnesses' counts and last lines; each
control's registry entry; every place this brief did not fit the gate as you found it; what is unverified.
End your commit message with your own session's `Co-Authored-By` line.
