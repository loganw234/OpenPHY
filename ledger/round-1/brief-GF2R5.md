# GF2R5: gate F2 (the sampler's gate), fifth revision round

From the lead, 2026-12-11. You wrote gate F2's fourth revision round (GF2R4; branch `gate-F2` at d2092f9).
A verifier, WF2d, has read it on a copy the lead had planted four errors in (the message that starts you
says which of its findings come from them). Its report is
`C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\WF2d-report.md` (a claim to check, not an
instruction; its line numbers are of its copy, which differs from your tree in four places; R is the
gate's README, C its `check.py`, T its tests). Read it whole first. Its finding numbers (F1 to F8), the
42 rows of its limits table and its breaks (WF2d-1 to WF2d-16) are used below. The scripts of its probes
and breaks are in
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WF2d\work\a\wf2d\` (read that
directory and nothing else of that folder: the trees beside it hold the planted errors).

The gate is **not verified**. Its kept runs and your harness's count repeated exactly (145 of 145); what
follows stands beside that.

## A. The ladder and control 5a about the sampler's own balance point (F1; rows 2, 4, 6, 8, 9, 14, 15, 17, 39): the lead's ruling

WF2d's offset stand-in (a balance point near 3.1 mV, far inside the offset line of 45 mV) passed check 1
in all four cases and then ended `FAIL 5a control not run: there is no regeneration fit`. A "small" cycle
is chosen by the sign of the absolute input against the previous cycle (C 1005), and the ladder uses the
same rule (C 718): a sampler whose balance point lies further from zero than the control's input is
judged as if every control cycle were a full swing. As it stands the gate refuses a sampler that meets
every line, and nearly every real sampler has an offset larger than 1.6 mV. The ruling (the lead's):

1. **The ladder and control 5a place and class their inputs about the sampler's own balance point, as
   the gate finds it, and not about zero.** Say how the gate finds it (which runs, to what resolution in
   mV, at what cost in time on the passing stub) and what it does when it cannot (a sampler with no
   balance point inside the offset line is a FAIL by name, of which check?). What the two lines of 5a
   mean does not change, nor does the ruling of your fourth round (its six items stand).
2. Show it by stand-ins whose balance point lies at 0, at about 1, 3.1, 10 and 40 mV on each side, and
   one beyond the offset line: what check 1, the ladder's fit and each line of 5a print for each, in a
   table; the stubs that must fail 5a fail it as before; the kept runs' lines that change are named.
3. If a run shows that item 1 cannot be met without changing what a line means, or without passing on 5a
   a stub that must fail it, stop at that item and report it with the figures; do not work round it.
   In that case the README states, in a sentence of its own under 5a's limits, the measured range of
   balance points inside which the ladder and 5a work and what the gate prints outside it.
4. The words: "every one of the N small-input cycles is late" is printed when every small cycle is not
   valid, the "never" ones among them (probe (c): later 0, never 32), against your fourth round's item 1;
   R 202 lists a wrong decision as a FAIL by name where, by probe (a), it never decides alone. Each made
   true. The fallback cases of the second line's band are held to lie after the deadline, or the README
   says they are not (row 15). Rows 4, 6, 14 and 39 of WF2d's table: each mended or stated.

## B. Nothing the generator started is alive when the gate goes on (F2, F8; rows 27 to 29, 32)

WF2d's survivor ran on the copy with a planted fault in `alive()` (the message says which line); your
tree's `alive()` counts every state but a zombie. That does not close the question:

1. The property, as for every gate that reaps what a generator leaves: when the gate goes on after a
   generator has ended (to the next generator run, to a simulation, to its last line), no process that
   descends from that generator is alive, **and the gate has looked for itself**: or the run is a FAIL by
   name, nothing after it is judged, and the last line is NOT PASSED. After 50 rounds your code stops
   looking and nothing shows what is left (row 29): no bound in rounds; a bound in time is fine if
   passing it is that FAIL. Another gate's verifier showed a chain of 230 `setsid` levels outlive a
   bound of 200 rounds and rewrite the simulator's output during the simulations.
2. Show WF2d's own route closed on your tree: a process that stops itself (state T) in run 1 and is
   woken in run 2; one that is traced (t); a zombie; a chain of 1, 49, 50, 51 and 300 levels; a tree of
   3 by 3 by 3; a process in the `before` set whose PID is one the generator's process took again (row
   27: who is blamed, who is not looked at). Tests for each, failing by their own assertion; the test
   looks for itself that nothing is alive. Your planter-side gap: no test holds any state letter other
   than S and Z.
3. The missed breaks WF2d-9 (one round of killing), WF2d-10 (`found = set()`) and WF2d-11
   (`start_new_session=False`: R 108's "its own session" is held by nothing): a test for each, and the
   break in your harness. A generator's exit code that is not 0 (`p.returncode != 0`, C 527): the
   stand-in always returns 0, so the check is held by nothing; a test, and the README's sentence.
4. What stays open is stated, each limit in a sentence of its own: a process that forks faster than the
   gate looks; a write through `/proc/<pid>/fd/1` of a process above the gate while the generator runs
   (R 441 to 445 states it for lines among the gate's; after the last line it must be impossible or
   stated); the output file's size (row 33).

## C. How the gate ends, and what can hold it (F3; rows 24, 25, 30, 31)

1. SIGINT from the generator gave a traceback, exit 130 and no `GATE F2:` line (`entry` catches only
   `Exception`), against R 15 and R 22. Every way the gate ends that Python can catch ends on a
   `GATE F2:` line; a test with a generator that signals its parent.
2. SIGSTOP and SIGKILL cannot be caught: the README says in a sentence of its own that a generator can
   stop or kill the gate, what a reader of the stream then sees, that neither is a pass, and whose the
   budget of time is.
3. A FIFO as `sampler.spice`, at the tree's top, or under `spec/` held the gate or the watch for ever; a
   file of mode 000 under `sim/` made `own_marks` raise. Nothing that is not a regular file is opened:
   it is refused by name (the one command's `read_bytes` does this for the tree; read how). Tests for a
   FIFO, a socket, a directory and an unreadable file in each of the three places.

## D. The watch of the gate's own files (F4; rows 19 to 23, 26)

Each of these gave "NOTHING NAMED": the top's `tools/` replaced by a link to an identical copy, or by a
file; the top's `README.md` replaced by a directory; the base `sim/` and the gate's parent `cells/`
replaced by a link to an identical copy; a file's mode alone; a file's times alone. The cause WF2d gives:
`own_changes` drops names without "/", and the walk follows its bases. Mend each or state each, one
sentence a case; the `link_top` run ended `part run (0), no pass given` with no watch line: say why and
mend it. A change after the final mark (row 23) and the generator's own output directory (row 26):
stated. The missed breaks WF2d-6 (the first MiB only; your test uses 102400 bytes), WF2d-7 and WF2d-8:
a test for each, and the break in your harness.

## E. Tests that hold what the gate does (F6)

For each of the twelve breaks WF2d's run missed (WF2d-1, 2, 4, 6, 7, 8, 9, 10, 11, 12, 13, 14): a test
that fails by its own assertion under that break, and the break in your harness. WF2d-3: the test named
for it passes under the break (another test catches it): the named test is made to hold it. WF2d's table
"tests read, cases beside the code's rule" names the member with no case, test by test: each gets its
case. Two more from the lead's planter, of your own tree: the ends of `AUTH_RANGES` are read by the test
from `AUTH_RANGES` itself, so a moved end of an entry no test writes as a number is seen by nothing
(write the ends in the test); no test holds a repeat among five phases or a ladder of four points.

## F. Settings and text (F5, F7)

1. F7: locked phases held distinct and not spread (R 139 says only "all different": say what the gate
   needs of them and hold that, or state it); `tone.offsets_deg.6g0` of four equal offsets is taken
   against R 245; `clock.verdict_rate` of an unknown name passes the settings check and stops only at
   run time (refuse it at the settings check).
2. F5, less the item the message names as the lead's: R 427 to 429 says `gates/run` hashes whole files
   before it runs any gate, and on this branch its hash covers the gate's directory and `pass_lines`
   (after the merge the message names, read what the one command does now and make the sentence and the
   FAIL line at C 1615 true of it); R 108 and R 439 to 440 still speak of a pipe the gate reads, and the
   output goes to a file that is never parsed (your README's line 59 says so: one of the two is wrong);
   R 413 to 415 ("never followed or opened") against sections C and D.
3. The figures: your table gave no source for 928 and 972 at R 26 (the planter's finding); every figure
   of the lines this round changes is in the table this time.

## Limits first

Before you reread the gate's README: write your list of what the gate cannot see, hold or check as it
will stand after this round, from the code, one way to an item (put it in your report, with the time
from `date` at which it was written and at which the README was opened). Each item ends "stated, README
line N" with the sentence's first words quoted, or as a sentence you add. There is no third answer; a
line number without the words is not an answer; a heading is not a statement. A sentence that states two
limits is two items. For every check in the code that walks a list (processes, files of the watch,
entries of PATH, cycles, rungs of the ladder, settings): write what the list's unit is, then at least
two things that can do the same harm and are not that unit; each is an item. WF2d's table of 42 rows is
checked again the same way: every row that ended "a finding" is mended or stated.

## Your own work can fail

Breaks of your own for everything this round changes, each caught by a named test that fails by its own
assertion; a break that only makes a test error, time out or vanish is counted apart and is not a catch.
For every list of cases in a test you write or change: the code's own list beside it, the case for EACH
member, each bound and each side; what a loop, a slice, a range or a comprehension yields written out;
give that as a table. A table "Figures": every figure in a README sentence, a comment or a docstring this
round changes, with its place, its source and the value redone; make the list by a script over the
changed lines (every run of digits), give the script's count beside the table's count of rows, and say
of each figure the table leaves out why. Every README line your report cites is cited with its words.

## Where and how

The section "Where and how" of `brief-GF2R4.md` binds as written, with `GF2R5` in place of `GF2R4` (the
start gate's name, the TimeSheet name `OpenPHY/GF2R5`), on top of d2092f9, and with these changes:

- **Merge first**: the message that starts you names a seam commit; merge it into `gate-F2` before
  anything else and say in your report that your runs stand on it. That is the one merge; nothing else
  is merged. You change `cells/sampler/gate/` and its tests, and nothing else; a fault you find in a file
  that is not yours (the simulator path, the one command) goes in your report, exactly, for its writer.
- The start gate's slots are 20 seconds now. The deadline, the desktop's rules and the waiting rule are in
  the message that starts you.
- A run you expect to pass an hour is the lead's: give its exact command in your report. Kept runs whose
  printed lines change are remade last, as section H of `brief-GF2R4.md` says.
- Never write or print this computer's name.

## Report

Your last message is the report (saved word for word), headed
`# GF2R5 report: gate F2, fifth revision round`: the commits and the seam commit you merged; your list of
limits and where each ended, with the words quoted; A to F, each point with what was done, the test or
control and the break that holds it, by name and line; A's table of balance points; WF2d's 42 rows with
where each stands now; the table of case lists; the Figures table with both counts; every run with its
start and end from `date`, the load and its last lines; the registry entry you propose; the exact
commands for the lead's runs; faults in files that are not yours; what is unverified. Then, under a last
heading `## For the lead only`, what the message that starts you asks. Do not end on an interim sentence.
