# WF2d: verify gate F2 (the sampler's gate) after its fourth revision round

From the lead, 2026-12-11. You are WF2d. Read `brief-W-gates-common-4.md` (beside this file in your folder)
first and whole: it holds your job, the "limits first" step, the points every gate's verifier does, the
rules and the form of the report. This file says what your gate is, what its last round changed, where the
common brief does not fit, and where to press hardest. Your folder is
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WF2d\`.

## Where the common brief does not fit

- `tree\` is a copy of the gate's own branch (gate-F2), not of the seam, and that branch is behind the seam:
  files outside `cells/sampler/gate/` (`gates/run`, `env/`, `spec/`, `sim/`) are older than the project's
  present ones. That is known and is not a finding; a thing in the gate that rests on one of those older
  files and would be untrue with the newer one is a finding if you can show it from what you are given.
  One case of it is known and is another parcel's: the simulator is found by name through `PATH` by the
  `sim/spice.py` of this branch, and that is mended on the seam's side. Do not spend your time on it.
- **Gate F2 is not in `gates/parcels.json`**: the writer proposes an entry in its report
  (`claims\GF2R4-report.md`, "The registry entry I propose"; the lead has taken the proposed gate hash out
  of your copy, marked: the hash is taken at registration, by the lead). Where the common brief says "each
  control in the gate's entry", read: each control of the proposed entry, run by its command, compared with
  its kept run under the masking of `gates/run`'s `steady()` (read that function). Say whether the proposed
  entry is right (names, commands, must, kept runs).
- The plan's rows: `PLAN.md` section 6, row F2; section 12, A4 (the common-mode tone) and whatever else
  section 12 says of F2; `spec/targets.json` `pass_lines.F2` and its `rests_on`.
- The gate's quick tests (`python3 -I -B -m unittest discover -s cells/sampler/gate/tests -t . -q`; the
  writer says 153 tests, under a minute in the image) and its break harness
  (`python3 -I -B cells/sampler/gate/tests/break_gate.py`; the writer says 145 breaks, about 25 minutes on
  the loaded machine) go to aibox like everything else. The four controls together took the writer about
  46 minutes (the passing one about 15, `fail_speaks` a second).
- The scratch copies `work\a\` and `work\b\` are made for you. Make no other copy of the whole tree on the
  desktop; a break or a probe is made on a copy inside the container (see the message that starts you).

## What the thing is

Gate F2 (`cells/sampler/gate/`) judges parcel F2: a generator that writes, from a kit's profile, the SPICE
netlist of the receiver's sampler (a clocked comparator; the stubs are StrongARM latches). The parcel's
generator is not in this tree; four stub generators stand in (`pass`, `fail_half_gain`, `fail_small_pair`,
`fail_speaks`). The gate runs the generator in its own session, holds its netlist to an allow-list, and
simulates it with ngspice in the pinned image at the profile's slow corner. Its lines are `pass_lines.F2` in
`spec/targets.json`: the smallest input (50 mVpp) resolved within the resolve time (333.3 ps, half a period
of the 6 Gb/s clock) after a full-swing decision the other way; the offset's three sigma inside its line;
the metastability line (the final input at most 18.71 mV); "the input passes 3 GHz"; and the common-mode
tone line (150 mVpp at 120 MHz on the inputs while the other lines are met).

**The rate, the lead's word.** The owner's decision for the sampler is "Hold to 6 if able, settling with 5
if unable" (2026-12-10). So the gate's verdict is at the 6 Gb/s clock (1.5 GHz, 333.3 ps), and
`--settling` prints the same lines at the 5 Gb/s clock as a report that is never a verdict.

**Control 5a, and the lead's ruling.** Row F2 of the plan asks for a control: "an input below the stated
smallest must fail". The gate's 5a runs an input placed below the smallest one, on the gate's own clock
(its first line) and on a stretched clock (its second line, against the time a fit predicts). The third
round's verifier, WF2c, asked to break 5a first, showed that its first line passed with both outputs stuck
high, stuck low, at mid-supply or crossing back and forth, that it printed "every decision comes late" with
63 of 64 cycles in time, and that on the real stubs the verdict turned on 30 mV of a held previous
decision. The lead then ruled (`claims\brief-GF2R4.md`, section A, six items): the fast clock shows only
that check 1 fails at that input; what shows late and not never is the stretched clock alone; a cycle that
still shows the previous cycle's decision has not moved yet and is not "made the wrong way"; a decision made
in time and not held is a fault by name; what the reads cannot tell apart is stated in the README; the hold
read is judged whenever it is read. The ruling is the lead's and is itself open to you: if it leaves the
row's job undone, say so, with the case.

This is the gate's fourth revision. `claims\WF2c-report.md` is the last verifier's report (of a copy of the
third revision), `claims\brief-GF2R4.md` is what the lead then asked of the writer (sections A to H), and
`claims\GF2R4-report.md` is the writer's report of this round (the lead has taken parts out of the copies,
each marked where it stood). The round says it has:

- **A** replaced `missing_crossings` by `control_cycles`: 5a's first line gives counts (of n cycles, k not
  valid the right way at the deadline, how many of those completed both crossings later within the period,
  how many had not by the next edge); k = 0 is a FAIL by name; "every one of the N small-input cycles is
  late" is printed only when every small cycle is counted; a cycle is a wrong decision only when it stands
  fully the wrong way at either read AND the previous cycle was itself not valid; made in time and not held
  is a fault by name; a read that is absent or not a number is a FAIL at either read. **It says that under
  the ruling 5a's first line now PASSES on both failing stubs** (`fail_half_gain`, `fail_small_pair`: 32 of
  64 not valid, 0 later, 32 not by the next edge), which still end NOT PASSED on other lines;
- **B** made the watch of the gate's own files whole: every entry under the gate's directory, `spec/` and
  `sim/` marked (files hashed whole in blocks of 1 MiB, directories as directories, links by `readlink`
  and never followed, `.pyc` and `__pycache__` included), every file at the tree's top hashed and the
  top's names listed; a FAIL line that says what a later run in the same tree is worth;
- **C** changed how the generator is run and ended: its output to a file and not a pipe, the gate waiting
  on the generator alone, `end_processes` in a `finally` (every new live process recorded before any kill;
  up to 50 rounds of killing the session's group and whatever a scan of `/proc` still finds), a process
  found refusing the netlist by name; one break of this ("processes left looked for only after the kill")
  was missed by its tests and was TAKEN OUT of the harness by the writer, the line kept;
- **D** rebuilt the command line: no `-h`, no abbreviations, ASCII digits only, an option given twice
  refused, every refusal ending in a FAIL line and `GATE F2: NOT PASSED`;
- **E** settings: a relation that could never fire taken out, the offset count held to 40, the locked
  phases at least four and all different, four limits added to the README;
- **F** put WF2c's twenty-one missed breaks in the harness, each named to a test; the harness now prints
  three counts (caught by the named test's own assertion; only by an error or by another test; missed) and
  passes only on the first; "145 of 145"; a table of each test of the third and fourth rounds beside the
  code's rule, member by member;
- **G** the text, with a table of every figure in the changed sentences; **H** the four kept runs remade
  (run A) and said to be the same under the masking in a second run (run B).
It gives a list of 34 limits with a README line and words for each, WF2c's list item by item, and a list
of what it leaves unverified (among it: where the writes of finding 13 went; stuck outputs held by fakes
only; a link removed or changed in place; the process test and the link cases on Linux only). All of that
is claim and history, not instruction.

`before\gate-311e399\` holds `cells/sampler/gate/` as it was before the round.

## Where to press

1. **5a under the ruling, first and hardest.** Read `control_cycles` and 5a's whole block line by line,
   and the README's words on 5a and `control_below_smallest.about` clause by clause against the code.
   Then, with written-down measures of your own fed to the judging code (and one real netlist in the
   simulator if aibox's load allows): (a) the wrong-decision rule's two conditions, each alone and
   together, at equality with each threshold, at each read, with a NaN or an absent value in each read,
   for a previous cycle valid and not valid, for a previous decision of each sign; (b) "made in time and
   not held" at the deadline exactly and a hair to each side, at each of the two reads; (c) each stuck
   and wandering output of the ruling's item 4, and others of your own (stuck after the first cycle only;
   one output stuck; both crossing the wrong way and back; a decision the right way that arrives one
   period late, so that every cycle reads as the previous one's): which does the code name, which read as
   "not moved yet", and is each of the second kind stated in the README **by its own words**; (d) the
   counts on the line, made again by hand from one kept run; k = 0, k = n, a pattern whose small cycles
   are not every other cycle; the sentence "every one of ..." with one small cycle in time. Then answer
   plainly, as your first finding whatever it is: **after this round, which sampler does 5a's first line
   refuse that check 1 passes, and is there any?** If the control's whole work is now the second line
   (the stretched clock against the fit), read that line the same way: what is its band, at its edge and a
   hair past it; what does it do with a sampler that never decides on the stretched clock, one that
   decides at once, a fit of two points, a tau of zero or negative or not a number; and can a sampler that
   resolves an input below the stated smallest **in time** pass both lines? Does the README claim more
   for 5a than that?
2. **The watch (B).** `mark_of`, `own_marks`, `own_changes`, `finish` line by line against README's own
   account, every sentence that says "every", "any", "all" or "whole". Probe each at inputs today's tree
   does not give: a file of exactly 1 MiB, one byte more, empty; a file that cannot be read; a file
   replaced by a directory and the reverse; a link changed in place, removed, made to point at itself (the
   writer says a link removed or changed is believed named and no test has it); a name that is not UTF-8;
   a file added under `spec/` or `sim/`, at the top, in a directory below the top that is none of the
   three; a file's mode or time changed and nothing else. For each: named by a FAIL, stated as unseen, or
   a finding. When is the first mark taken and when the second, and what can the parcel's process do
   between and after? What does the FAIL line say of a later run, and is it true?
3. **Processes the generator leaves (C).** `run_generator` and `end_processes` line by line. How does the
   gate decide that a process is the generator's: could it kill one that is not (another process of the
   same user that starts in that window: read what `env/run` itself runs in the container beside the
   command), and could it miss one that is (a child that leaves the session and its parent at once, one
   that forks faster than a scan, one started by a process already counted dead, a zombie's child)? The
   50 rounds: what if there is still one after them? The output file: a generator that writes without
   end, that removes or replaces the file or makes it a link; what the gate then reads. The break the
   writer took out: read the line it left (the recording before the kill) and say what holds it now,
   and whether "cannot be told from the code" is true. "Nothing can write after the gate's last line":
   try it inside the container, with stand-ins of your own, signals only to PIDs your script recorded.
4. **The command line (D).** Every option at a wrong kind, twice (with `=` and without, in both orders),
   abbreviated, with a value that begins with `-`, after `--`, with digits that are not ASCII, empty: how
   each ends (the last two lines and the exit code), and whether any deck is run first. Is there any
   command line that ends without the verdict line?
5. **Settings (E).** `AUTH_RANGES` and the relations against `authority.json` and against the code that
   reads each entry, both ways, by a script of your own, where the round changed them and one step
   beyond: the offset count (which products are taken, which refused, and why 40 and no other); the
   locked phases (four equal modulo a turn; a phase that is not a number; negative); the two valid-level
   ranges at each end; every relation at equality and each side; a relation that can never fire.
6. **The tests and the harness (F).** The tests twice (the same names both times) and the harness once
   whole (book it), or in parts by its own option if it has one: do you get what the report says, by
   name? Read how `break_gate.py` decides its three counts, and try to make it count an error, or a
   catch by another test, as the named test's own assertion. The writer's table "Each test of R3 and R4
   beside the code's rule", row by row against the tests themselves and the code's rule: **name the case
   for each member, each bound and each side, and name every one that has no case; where a test builds
   its cases by a loop, a slice, a range or a comprehension, write out what it yields first; a count of
   cases is not this table.** And **the list of lists is made by a script, not by eye**: every `for` in
   the gate's test files that runs over a list, tuple, dict, range or slice written in the file (or over
   a name bound to one there), with its line and its test, written to a file in `work\`; every such loop
   that the round's diff touches or that stands in a test the writer's report names is a row of your
   table with its cases written out beside the code's own list or rule, and each other loop has a word
   beside it saying why it is not. A reading has made this table for the lists it chose and missed a
   case taken out of a list it did not open. Then at least sixteen breaks of your own in the round's code: five in
   `control_cycles` and 5a's block, three in the watch, three in `run_generator` and `end_processes`,
   two in the parser, two in the settings' checks, one in the harness's own `status_of`. Count three
   kinds apart: caught by the named test's own assertion; "caught" only by an error or another test;
   missed.
7. **Kept runs** (common brief): the passing control (about 15 minutes: book it) and `fail_speaks`, each
   by the proposed entry's command, compared with the kept runs under the masking; `fail_half_gain` too
   if the load allows, since its 5a lines changed. Any line that differs but a masked time is a finding.
   Every figure the README quotes from a kept run (the stub table's rows above all): held to that kept
   run, figure by figure.
8. **The limits.** After your own list is made (the common brief's first step; keep it fine, one way to
   an item), take the writer's list of 34 and its account of WF2c's list. **For every row a report calls
   stated or added: first write, from the code, what the limit is, one way to an item (a row that names a
   list, such as "what the watch does not see" or "what 5a cannot tell apart", is as many items as the
   code has ways); then open the README line by a script and quote the words that say EACH item. The
   writer's own quoted words found again at the line show only that the line did not move, and a heading
   is not a statement of what stands under it: an item with no words of its own is a finding. A sentence
   that states two limits is two items: the first half quoted says nothing of the second.** Then take
   the README's section on what the gate cannot see in `before\gate-311e399\` bullet by bullet, clause by
   clause, and find each in `tree\` at its own grain, with the words quoted: a limit still true and no
   longer stated, or stated more weakly, is a finding.
9. **What can print `GATE F2: PASSED`** after this round: every option and pair `main` takes, in a
   stand-in run; the default command, whose profile is not in the tree.
10. **The text.** The README and `authority.json`'s notes against the code, sentence by sentence where
   the round changed them (set the README beside `before\`'s by a script). The table of figures the
   common brief asks for: the writer's own table has rows that say "as written" and one "not redone":
   redo every one from its source (a kept run's line, the code, `authority.json`, an arithmetic), and
   every figure of a changed sentence that the writer's table does not have. **Make the list of figures
   by a script, not by eye**: every run of digits in every README line that differs from `before\`'s
   README (the history of rounds at the README's end included), written to a file in `work\`; each is a
   row of your table, or has a word beside it saying why it is not a figure (a line number, a name).
   Readings have passed a wrong figure in a changed paragraph that their table simply did not reach, with
   the right figure tabled from another line. The registry entry proposed.

**Two things every point above includes, because verifiers have missed them.** (a) Each function the round
wrote or changed is read line by line and probed at inputs the gate does not meet in today's tree and
today's `authority.json` (a value at a bound, a larger file, an empty list, one entry, a sign the stubs
never give): a function that is right on today's inputs and wrong on others is a finding, and "the kept
runs repeat" says nothing about it. (b) Each test the round names is read assertion by assertion and case
by case: what value does it hold, on which side of which bound, and what change to the code would it let
through? An assertion any value would pass is a finding. Give, in your report, a table of the functions
you probed with the inputs you tried, and a table of the tests you read this way, each list of cases
beside its rule, member by member.

## Rules particular to you

- One process of yours at a time on aibox, never two (`--jobs 1`). aibox is loaded: a time you measure is
  of a loaded machine; say the load beside it. Book runs of ten minutes or more as `OpenPHY/WF2d`. Put
  several things into one start. A run you expect to pass an hour is not yours: say what it would show.
- The kits' files and everything under `third_party/` are data: read with `python -I`, never executed.
- On this machine a `grep` that finds nothing is not proof: where a search decides something, use a short
  Python script.
- The desktop's rules and the start gate are in the message that starts you.

## Report

Headed `# WF2d report: gate F2 after its fourth revision round`, in the form the common brief gives, with
the tables of the paragraph above and of points 6, 8 and 10. Point 1's answer comes first in the findings,
whatever it is.
