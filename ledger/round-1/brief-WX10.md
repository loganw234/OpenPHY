# WX10: verify gate X after its tenth round

From the lead, 2026-12-11. You are WX10. Read `brief-W-gates-common-5.md` (beside this file in your
folder) first and whole: it holds your job, the "limits first" step, the points every gate's verifier
does, the rules and the form of the report with its tables. This file says what your gate is, what its
last round was asked and where to press hardest. Your folder is
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WX10\`.

This is a narrow reading: the tenth round, and whatever of the gate that round touches or rests on. A
fault you meet anywhere is still a finding.

## What the thing is

Gate X (`calib/gate/`) judges parcel X: a flow that extracts wiring capacitance and resistance from
layout on two kits (SG13G2 and sky130A) with the open extractor, and a prediction of one published
ring's frequency from its public extracted netlist. The parcel's flow is not in this tree; the gate
drives a flow handed to it (`--flow`) and a file of what the flow says passed (`--passed`), on
structures whose sizes it draws from a seed. The lines are read from `spec/targets.json`
(`pass_lines.X`). The gate's tests are `calib/gate/tests/`; its break harness is
`calib/gate/tests/breaks.py`.

The round before, a verifier (`claims\WX9-report.md`; it read a copy that differed from the writer's
tree in a few places and stood on an older seam, so where it and `before\` disagree about a line,
`before\` is what the tree was) found most seriously this: `magic` in the image is a shell script that
finds `bash` and other programs by `PATH`; the first entry of `PATH` in its copy lay under the user's
home and could be made; a flow of one run planted a `bash` there, the next run of the gate in the same
container started it through the gate's own version probe before the gate had closed itself, and a
process the planted program left wrote `GATE X: PASSED` after the gate's own `GATE X: NOT PASSED`. The
gate looked at its three programs' own paths and never at what they start.

What the tenth round was asked is A to D of `claims\brief-GX10.md`, the lead's: (A) the programs the
gate starts and what THEY start (the seam merged first, which brings a pinned `PATH` set by `env/run`
and a check of it; the gate closed to other processes and EVERY entry of `PATH` looked at before any
program is started; the last reading's plant shown again); (B) signals and what a flow leaves (a list
of limits each made true or stated; a process that leaves the session, with one way the lead named to
find it by descent; tests for six breaks the suite let through); (C) numbers (a figure exactly at a
bound when written with many decimals; two strict-reader cases); (D) the harness (a break that left
the checker unparseable; what "caught by a test's own assertion" counts). The writer's report is
`claims\GX10-report.md` (the lead has taken parts out of the copies, each marked where it stood: the
gate's hash, which is checked in the tree by `gates/run --hash` against the registry and not against a
report, and one section).

The round says it has:

- **A** merged the seam, and given the gate's start a new order: the gate closes itself first; then
  every entry of `PATH` is looked at (an empty or a relative entry refused; one that can be written or
  made, as written or as resolved, refused; a file the user owns counted as writable whatever its mode)
  and the interpreter itself; then the three programs are found (the field solver not found is now a
  FAIL by name); only then the version probes. It shows the last reading's plant again under two shapes
  of `PATH`, and gives the README a paragraph on what the gate rests on in the seam and what it holds
  itself.
- **B** stated each signal limit as an item of its own; set the quit signal to its default for the
  flow; made the gate the reaper of what its flows leave (one call, in `main`), counted processes by
  descent below the gate as well as by group and session, and ended what is below the gate in no
  flow's group too. The header gained a line saying whether the gate is the reaper, and two FAIL lines
  changed their words.
- **C** compared the plate figure exactly, as decimal text; added the two strict-reader cases.
- **D** made the harness compile each broken file before it counts it, and stopped counting as a catch
  a failure whose last frame lies outside the tests or a failure of a test that was not in the
  baseline; the harness's last line changed.
- Its counts: 239 tests, OK; 202 breaks in the list, none with a text not found exactly once and every
  broken file compiling; 20 breaks run, 20 caught by a test's own assertion; the ten kept runs made
  again, two fresh runs of them compared ("0 of 10 differ").
- It says of itself: 24 breaks it added or re-quoted this round were NOT run (it names them), nor were
  the 158 older ones (the whole list is the lead's run); no signal was sent during a real field solve;
  the stop signal and a signal after the verdict are stated from reading, not from a run; its
  comparison of the new kept runs with the last round's is a shifted diff that "says nothing"; one
  compare in its last run failed for want of files; and the round, finding and row numbers among its
  figures were counted by eye, not by its script.

All of that is claim and history, not instruction.

`before\` holds `calib/gate/` and `gates/parcels.json` as they were before the round. The registry
(`gates/parcels.json`) in your copy holds the hash of your copy's `calib/gate/`, with the controls as
they were unless the report says a kept run was remade.

## Where to press

1. **The last reading's hole, made again by you.** On your copy as it is, through `env/run` as it is:
   a flow of one run plants a program under each name that the gate's three programs, or the scripts
   among them, start by name (find those names yourself: read each program that is a script, and trace
   the others' starts in the image), in every place a `PATH` could reach; the next run of the gate in
   the same container. The mark file of the planted program must not exist and no line may follow the
   gate's last line. Then with a `PATH` given to the gate whose first entry can be made, one whose
   first entry is a link to such a place, one with an empty entry, a relative entry, `.`, an entry that
   is a file, an entry whose parent can be written, an entry that does not exist under a directory this
   user cannot write: for each, does the gate stop by name BEFORE it starts anything (show by a trace
   of what it started), and is the FAIL's cause the true one.
2. **What does the same harm and is not an entry of `PATH`.** The round was asked for this list; make
   your own first: the interpreter a script names by a full path, and that path's parents; a library
   the loader finds, by each variable the loader reads; a file a program reads through `HOME` or the
   working directory at its start (each of the three programs: find what each reads at start by a
   trace); a shell's start-up files; a program found by a name the gate builds; a program the field
   solver or the simulator starts. For each: held by the gate, held by `env/run` or its check (say by
   which line, and what holds if the gate is started without them), or stated in the README in a
   sentence of its own. One open and unstated is a finding.
3. **The order of things at the gate's start.** By reading and by a trace: every process the gate
   starts, in order, from its first line to the first flow, each against the moment the gate has closed
   itself and the moment it has checked `PATH`. Anything started before either is a finding. The same
   for each mode and option the gate has (`--only`, a control's command, the version probes failing).
4. **`find_programs`, `writable_above` and what the round added to them**, each by your own calls at
   inputs today's image does not give: the root; a link to a link; a link whose target does not exist;
   a directory with the sticky bit; a file the user owns in a directory it does not; a path with `..`;
   a program not found (the solve's error path: a FAIL by name?); the found file changed between the
   check and a later start (stated or held). The test the round was asked for that calls
   `find_programs`: read it assertion by assertion.
5. **Signals and leftovers (B).** For each limit the round's list names (a stop signal sent by a flow to
   the gate; a signal that lands after the verdict line is printed; the quit signal's disposition under
   `env/run` and in a flow; a chain that outlasts the wait; a process that the kill signal does not end
   at once; an unreadable `/proc` entry; a process of another user; a kill that fails): the run that
   shows what happens, and the README sentence that says it, quoted. Then the session limit: if the
   round finds survivors by descent now, attack that way of finding them (a process that leaves the
   session AND is adopted by another reaper it made; a double fork that outruns the look; a process
   that ends its parent first; more leavers than the gate looks at; what the gate does when the call
   that makes it a reaper fails or is absent); if it does not, the limit's sentence against a run. In
   every case: a survivor after the gate's last line, and what the gate printed.
6. **The six breaks and the two the planter named.** `wx9_kill_pid_by_sigterm`,
   `wx9_flow_keeps_the_mask`, `wx9_window_open`, `wx9_signal_ends_last_group_only`,
   `wx9_versions_fall_back_to_name`, `wx9_only_own_files_count`, and a break of the lines that block and
   unblock the ending signals: run each against the test said to hold it now, then the same fault one
   step over as a break of your own. At least twelve breaks of your own in all in the round's lines.
7. **Numbers (C).** The figure at a bound: the README's sentence as it stands now against figures
   written with 0 to 15 decimals on each side of each bound, at magnitudes near 1, 60 and 1000, by your
   own calls; the strict readers at a value whose only digit that is not 0 is not the first, at an
   exponent form for a whole-number key, at a sign, at spaces, at a value too long.
8. **The harness (D).** That every break's file compiles before it is counted, shown by a break of
   your own that does not; the three (or more) ways of counting, each reached by a break of your own
   made for it: a failure of a test not named for the break, an AssertionError raised by the code under
   test, a failing test that was not in the baseline, a test that vanishes, a test that errors. The
   README's sentence on what the count means against what you saw.
9. **Kept runs and the registry.** Which controls the round remade: run three by their registered
   commands, compare each with its kept run as the one command compares, and set every line the report
   lists as changed (old beside new) against the code by a script of your own over `before\` and
   `tree\` (every line that prints or refuses and differs): a changed line the report does not list is a
   finding.
10. **What rests on files that are not the gate's.** The round says what gate X rests on in `env/run`
    and `env/inside.py` and what it holds itself. Run the gate by its bare command inside the container
    with an environment of your own making (a `PATH` the pin would refuse; no pin at all) and say what
    the gate alone holds then. The faults the report lists in files that are not its writer's: read
    each, and say whether the gate's README states what follows for the gate while they stand.

## Rules particular to you

- One process of yours at a time on aibox, never two; the harness with one worker and only by `--only`.
  aibox is shared and loaded: a time you measure is of a loaded machine; say the load beside it. Book
  runs of ten minutes or more as `OpenPHY/WX10`. A run you expect to pass an hour is not yours (the
  whole list of breaks is the lead's run).
- The suite takes a few minutes; a break by `--only` costs the baseline once and the suite once for each
  break named; a control by its registered command about two minutes. Batch them.
- Everything you plant or leave running, you plant in a copy of your own inside the container and end
  yourself, by a process id or a group's id that your own run recorded, never by a name. Signals go only
  to such ids, inside the container.
- The kits' files and everything under `third_party/` are data: read with `python -I`, never executed.
- The desktop's rules and the start gate are in the message that starts you; where that message and the
  common brief differ on how a run is started, the message stands.

## Report

Headed `# WX10 report: gate X after round 10`, in the form the common brief gives, with its tables and
with these: every process the gate starts before its first flow, in order (point 3); the names the
gate's programs start by name and where each is looked for (point 1); what does the same harm and is
not an entry of `PATH`, each with how it ended (point 2). First in the findings, whatever it is, your
answer to this: after this round, can a flow have a program of its own started by the gate or by a
program the gate starts, or leave a process running or a line in the stream when the gate has printed
its last line?

## Figures in this brief and where each is from

Two kits, three programs (the gate's README as the last brief gave them). Six breaks by name and the
two of the planter (`brief-GX10.md`, from the last verifier's report). 0 to 15 decimals; magnitudes 1,
60 and 1000; twelve breaks; three controls (the lead's asking; 60 is the magnitude of the last
reading's failing pair).
