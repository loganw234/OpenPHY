# WX9: verify gate X after its ninth round

From the lead, 2026-12-11. You are WX9. Read `brief-W-gates-common-4.md` (beside this file in your folder)
first and whole: it holds your job, the "limits first" step, the points every gate's verifier does, the
rules and the form of the report with its three tables. This file says what your gate is, what its last
round changed and where to press hardest. Your folder is
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WX9\`.

This is a narrow reading: the ninth round, and whatever of the gate that round touches or rests on. The
whole gate was read three rounds ago and its eighth round one round ago (`claims\WX8-report.md`). You need
not do again what that report did where the round changed nothing; a fault you meet anywhere is still a
finding.

## What the thing is

Gate X (`calib/gate/`) judges parcel X: a flow that extracts wiring capacitance and resistance from layout
on two kits (SG13G2 and sky130A) with the open extractor, and a prediction of one published ring's
frequency from its public extracted netlist. The parcel's flow is not in this tree; the gate drives a flow
handed to it (`--flow`) and a file of what the flow says passed (`--passed`), on structures whose sizes it
draws from a seed. The lines are read from `spec/targets.json` (`pass_lines.X`). The gate's tests are
`calib/gate/tests/`; its break harness is `calib/gate/tests/breaks.py`.

The round before, a verifier (`claims\WX8-report.md`, of a copy of the eighth round) found: eleven breaks
of its own that the suite let through; that a child of a flow which leaves the flow's process group is
not ended; that a signal to the gate ends it and leaves the flow running; that the gate starts its
programs by name through `PATH`; some sentences and figures of the README. What the round was asked to do
is A to D of `claims\brief-GX9.md`, the lead's. The writer's report is `claims\GX9-report.md` (the lead
has taken parts out of the copies, each marked where it stood: the gate's hash, which is checked in the
tree by `gates/run --hash` against the registry and not against a report, and one section). The ninth
round says it has:

- (A) found what a flow leaves by its group **or** its session, zombies left out (`group_members`), and
  ended each such process by its own id as well as by the group (`end_group`, `kill_pid`), with a second
  FAIL when one still runs; caught SIGTERM, SIGHUP and SIGINT in the gate's own process
  (`catch_ending_signals`, `on_ending_signal`): every recorded group ended, no verdict line, exit 128
  plus the signal's number; blocked those three signals around a flow's start and its record; and
  written what the last ending checks before it signals a recorded id and what it does not;
- (B) given each break WX8's suite let through a test and a break of the harness, kept the plate's slack
  with cases that need it, refused a whole-number key written as a float (`2.0`), and made the harness
  count three ways (caught by a test's own assertion; only by an error or a vanished test; missed);
- (C) found its programs once, before any flow, as absolute paths (`find_programs`, `PROGRAMS`,
  `program_path`), failed by name when the file or any directory above it, as found or as resolved
  through links, can be written by the gate's user (`writable_above`), and started every later program
  by that path (the version probes; the field solve, which refuses a program that is not an absolute
  path); `sim/` is not changed, and the README says the tie's `ngspice` still rests on `sim/spice.py`;
- (D) mended the text: the count of breaks written without a figure, `spice_value` refusing a value
  written with a digit that is not 0 which a float takes to 0, the ranges' ground said, and what the one
  command makes of a forged verdict line;
- 217 tests three times with the same names; the round's breaks by name, each "caught by a test's own
  assertion" on the commit it was run on, three of them only after their tests were mended; three
  controls compared with their kept runs twice. It says what it did NOT run: eight older breaks whose
  quoted lines it touched, the whole harness, a signal sent into the blocked window, the thirty breaks
  again on the final commit's tests, the seven other controls.

All of that is claim and history, not instruction.

`before\` holds `calib/gate/` and `gates/parcels.json` as they were before the round.

The registry (`gates/parcels.json`) in your copy holds the hash of your copy's `calib/gate/`, with the ten
controls as they were.

## Where to press

1. **What a flow leaves behind (A), first.** With flows of your own, in a copy inside the container, each
   by `--flow` through the gate itself: a child left in the flow's group; a child that left the group by
   `setpgid` and stays in the session; one that left the session by `setsid`; one that does both in
   turn; a grandchild whose parent has ended; a child that ignores SIGTERM; a child that forks faster
   than it is found; a zombie; a process that is not the flow's and has the flow's id as its group by
   chance (read what `env/run` itself runs in the container). For each: is it ended, is it named, by
   which line, and what are the gate's last line and exit code? Read `group_members` field by field
   against `proc(5)`'s stat line (a process whose name holds a space or a closing bracket: which field is
   then read?) and `end_group` round by round. What does the README say the last ending checks, and is
   each word of it what the code does?
2. **Signals (A.2).** SIGTERM, SIGHUP, SIGINT and others (SIGQUIT, SIGUSR1, SIGPIPE, SIGALRM) sent to
   the gate while a flow runs, before the first flow, between two flows, during the last ending, twice
   in a row: the exit code, the lines printed, whether a verdict line can still appear, and what is left
   running each time. The blocked window: read it (which signals, around what, and does the flow's own
   process really start with them unblocked and at their default: a flow that prints its own signal
   mask and dispositions shows it); the writer says no test sends a signal into it: do so. What does
   `gates/run` make of each exit code (read its `run_one`)?
3. **Programs found once (C).** `find_programs`, `writable_above`, `program_path` line by line, then at
   inputs today's image does not give: a program that is a link to a link; a directory above that is a
   link; a file that cannot be written in a directory that can; the reverse; a directory two levels up
   that can be written; the root; a `PATH` with an empty, a relative or an absent entry, or the same
   program twice; a program that is on `PATH` and cannot be run; `PATH` unset. Is every later start by
   the path found (search the gate's files and the tree's files it loads for every start of a program by
   a script of your own, and give the table: file, line, program, how found), and is the environment the
   started program gets its own question (does the program started by a true path find OTHER programs or
   libraries by name: the field solver, the extractor, the simulator the tie starts)? What the README says
   stays open (the tie's `ngspice`): is it said in words a parcel's writer would understand?
4. **Strict readers after this round (B, D).** `spice_value` at each sign, at the smallest normal float
   and the floats beside it, at values a float takes to 0 written with and without a digit that is not 0,
   at "0" in every spelling you can think of (`-0`, `0e5`, `.0`, `0.`, `+0`, `00`, `0x0`); the plate's
   slack at each bound, a hair to each side, for a figure written with more and with fewer decimals; the
   pivot on both sides; a whole-number key written `2.0`, `2e0`, `2.`, `"2"`, `true`; a float key written
   whole. Each: taken or refused, by which line, and what the README says of it.
5. **Tests and harness (B).** The suite twice, the names compared. The writer's table "Tests added, case
   by case beside the code's rule", row by row against the tests themselves and the code's rule: **name
   the case for each member, each bound and each side, and name every one that has no case; where a test
   builds its cases by a loop, a slice, a range or a comprehension, write out what it yields first; a
   count of cases is not this table.** And **the list of lists is made by a script, not by eye**: every
   `for` in `tests/test_gate.py` that runs over a list, tuple, dict, range or slice written in the file
   (or over a name bound to one there), with its line and its test, written to a file in `work\`; every
   such loop that the round's diff touches or that stands in a test the writer's report names is a row
   of your table with its cases written out beside the code's own list or rule, and each other loop has
   a word beside it saying why it is not. A reading has made this table for the lists it chose and
   missed a case taken out of a list it did not open. Read how `breaks.py` decides its three counts and try to make it
   count an error, or a vanished test, as an assertion's catch. By `--only`: the eight older breaks the
   writer did not run (its report gives the command), and a choice of the round's own on the final
   commit, since the writer says thirty of them were not run again there. Then at least fourteen breaks
   of your own in the round's code: four in `group_members` and `end_group`, three in the signals' code,
   three in `find_programs` and `writable_above`, two in `strict.py`'s changed lines, one in the float
   refusal, one in the harness's counting. Count three kinds apart: caught by a test's own assertion;
   "caught" only by an error or by a test that has nothing to do with that code; missed. The harness's
   whole run (170 breaks, hours) is the lead's: do not start it.
6. **Controls and the registry.** The passing control and two failing ones of your choosing by their
   registered commands, each compared with its kept run under the masking of `gates/run`'s `steady()`;
   `gates/run --hash` against the registry in your copy; the writer says the seven controls it did not
   remake cannot have changed because `find_programs` prints nothing when it passes: is that so for
   every line the gate prints before its first flow?
7. **The limits and the text.** After your own list is made (the common brief's first step; keep it
   fine, one way to an item), three comparisons, each as a table with the README's words quoted.
   (i) The writer's table "Limits": **for every row it calls stated or mended, first write, from the
   code, what the limit is, one way to an item (a row that names a list is as many items as the code has
   ways); then open the README line by a script and quote the words that say EACH item. The writer's own
   quoted words found again at the line show only that the line did not move, a heading is not a
   statement of what stands under it, and a sentence that states two limits is two items: the first half
   quoted says nothing of the second.** (ii) Every sentence of the writer's REPORT, outside that table,
   that says what the gate cannot see, hold, check or close (its sections A to D and "Unverified" have
   several): found in the README by its words, or a finding. (iii) Every limit sentence of `before\`'s
   README found again in the tree's, clause by clause. A limit still true and no longer stated, or
   stated more weakly, is a finding.
8. **The figures.** The table the common brief asks for, and **make its list by a script, not by eye**:
   every run of digits in every README line that differs from `before\`'s README, written to a file in
   `work\`; each is a row of your table (where it stands, the figure, its source, the value you redid),
   or has a word beside it saying why it is not a figure (a line number, a name). Readings have passed a
   wrong figure in a changed paragraph that their table simply did not reach, with the right figure
   tabled from another line. The table of ranges in the README against `NUMBER_KEYS` and
   `authority.json`, row by row.
9. **What the one command makes of the gate (D).** The README's new sentences on a forged verdict line:
   make the forging flows yourself and run the gate as `gates/run` runs it (its registered command, or
   `gates/run --controls=X --no-tests` on a copy): what is counted, and is each sentence true?
10. **The suite and what it leaves.** A listing of the tree before and after the suite and after each
   of your runs, in the container; no `__pycache__`, no process of yours left.

**Two things every point above includes, because verifiers have missed them.** (a) Each function the round
wrote or changed is read line by line and probed at inputs the gate does not meet in today's tree and
today's `authority.json` (a value at a bound, an empty list, one entry, a sign the stubs never give): a
function that is right on today's inputs and wrong on others is a finding, and "the kept runs repeat" says
nothing about it. (b) Each test the round names is read assertion by assertion and case by case: what
value does it hold, on which side of which bound, and what change to the code would it let through? An
assertion any value would pass is a finding.

## Rules particular to you

- One process of yours at a time on aibox, never two; the harness with one worker and only by `--only`.
  aibox is shared and loaded: a time you measure is of a loaded machine; say the load beside it. Book
  runs of ten minutes or more as `OpenPHY/WX9`. A run you expect to pass an hour is not yours.
- The suite takes about two and a half minutes; a break by `--only` costs the baseline once and the
  suite once for each break named; a control by its registered command under two minutes. Batch them.
- Everything you plant or leave running, you plant in a copy of your own inside the container and end
  yourself, by a process id or a group's id that your own run recorded, never by a name.
- The kits' files and everything under `third_party/` are data: read with `python -I`, never executed.
- On this machine a `grep` that finds nothing is not proof: where a search decides something, use a short
  Python script.
- The desktop's rules and the start gate are in the message that starts you; where that message and the
  common brief differ on how a run is started, the message stands.

## Report

Headed `# WX9 report: gate X after round 9`, in the form the common brief gives, with its three tables
(limits, as the three comparisons of point 7; functions probed with the inputs tried; tests read, each
list of cases beside its rule), the table of figures of point 8, and the table of programs started of
point 3. First in the findings, whatever it is, your answer to this: after this round, can a flow leave a
process running when the gate has printed its last line, or have a program of its own started by the gate?
