# WD10: verify gate D after its tenth round

From the lead, 2026-12-11. You are WD10. Read `brief-W-gates-common-4.md` (beside this file in your folder)
first and whole: it holds your job, the "limits first" step, the points every gate's verifier does, the
rules and the form of the report. This file says what your gate is, what its last round changed and where
to press hardest. Your folder is
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WD10\`.

This is a narrow reading: the tenth round, and whatever of the gate that round touches or rests on. The
round before was read by a verifier (`claims\WD9-report.md`). You need not do again what that report did
where the round changed nothing; a fault you meet anywhere is still a finding.

## What the thing is

Gate D (`rtl/gate/`) judges parcel D: an 8b/10b encoder and decoder, a comma aligner, a pattern generator
and a checker, in plain Verilog (the parcel's sources are not in this tree; stubs stand in for them). The
gate checks every code word against a published table the encoder must not read (N1 looks for a copied
table in the source and refuses constructs the tools read differently), simulates the parcel in Icarus
with testbenches of its own, synthesises it with Yosys at seventeen configurations to look for latches and
loops (L2), and makes every simulation again on the netlist Yosys wrote, which must print the same lines
(L3). Lines are read from `spec/targets.json` (`pass_lines.D`); the gate's own settings from
`rtl/gate/authority.json`. Its tests and break harness are under `rtl/gate/tests/`.

`tree\` is a copy of the gate's branch, which holds the project's seam. `before\` holds `rtl/gate/` and
`gates/parcels.json` as they were before the round. What the round was asked is sections A to F of
`claims\brief-GD10.md` and a section G the lead added by message (what the gate runs as its own code: no
module of the gate's process may be loaded from a place a parcel can write); the writer's report is
`claims\GD10-report.md` (the lead has taken the gate's hash and the last section, addressed to the lead
alone, out of your copy, each marked: the hash is checked in the tree by `gates/run --hash` against the
registry, not against a report). The round says it has:

- **A** made a signal leave nothing running: every signal whose default ends a process and that a process
  can catch, but four fault signals, is caught (`caught_signals`, `CAUGHT`); the caught signals are held
  off from before a tool's fork until its group is recorded (`tool_run`, `pthread_sigmask`), and a tool
  starts with none held off (`_tool_signals`); a signal ends every live group, prints a FAIL line of G2 and
  the gate's NOT PASSED line and exits 128 plus the signal (`_on_signal`, `Signalled`, `run`, `cli`); a
  second signal is not taken; a probe of 1000 trials (`tests/signal_race.py`) that left no tool, and 52
  of 1000 with the hold-off removed;
- **B** given the version checks and `yosys-config --datdir` a limit (`compile_s`), and found each program
  once, by `realpath`;
- **C** made rule 12 refuse declared reals (`real_declarations`: `real`, `realtime`, `shortreal`), with a
  test of every row of the README's table and of rule 10 at upper case and at the exact edge;
- **D** read the settings at both ends (`_known`, `_why`, `_whole`, `load_settings`): unknown keys, a
  blank reason, a greatest value for each (`most_s`, `most_bits`, `WAIT_MOST_S`, the ends of a 64-bit
  whole number); targets or pass lines that are not an object stop by name; a monitor line of another
  form is refused (`judge_synced_stays`);
- **E** made the harness count truly: six outcomes in `mutate.py` (CAUGHT, ERROR ONLY, TIMEOUT, CRASHED,
  NOT CAUGHT, NOT APPLIED), `outcomes.py` marking a parent test whose subTests only errored, ten tests of
  the harness itself; 1421 ids now;
- **F** the text; **G** no `sys.path` insertion; the gate's own modules loaded by path from source
  (`own_module`, in `check.py` and `make_vectors.py`); a stop line `FAIL   G3` with exit 2 when a place in
  the tree or an existing relative directory is on `sys.path`; a test that plants modules in `rtl/gate`,
  at the tree's top and in the working directory and starts the gate three ways;
- 290 tests twice; 50 breaks run (46 caught by an assertion, then 3 of the other 4 after the tests were
  mended, one left a TIMEOUT); `pass_stub` the same as its kept run. The whole run of 219 breaks was not
  made.
It gives its own list of 12 limits and a table of WD9's 34, each with a README line, a table of each
test's cases beside the code's rule, a table of programs started and a table of figures, and a list of six
things unverified. All of that is claim and history, not instruction.

The lead's part, which is also yours to check: the registry line for gate D in `gates/parcels.json` (the
hash `gates/run --hash` gives on your tree, and that the round adds or changes no control).

## Where to press

1. **A signal leaves nothing (A).** Read `caught_signals`, `_tool_signals`, `tool_run`, `_on_signal`,
   `end_group`, `end_all_groups`, `run`'s way out and `cli` line by line. Then, in the container, with
   stand-in tools of your own (by whatever way the tests fake a tool: read how): **every member of
   `CAUGHT`, one by one**, sent to the gate while a tool runs (print `CAUGHT` in the image first and write
   the list out; the report says which members its end-to-end test sends and which it holds by membership
   only); a signal between a tool's start and its group's record (the probe `tests/signal_race.py`: read
   it, and run it with a few hundred trials, not a thousand, fixed and with the hold-off removed); a tool
   that itself must be ended by a signal the gate held off (does the tool start with a clean mask, and do
   its own children?); a second signal while the handler runs and during `end_group`'s wait; a signal
   that was ignored when the gate started (the report says SIGINT and SIGQUIT start ignored under
   `env/run`); a signal before the handlers are set; SIGKILL and the four faults (stated?). After each: is
   any process of any group left (read `/proc` by the PIDs you recorded, never by name), the gate's lines
   from the signal on, its exit code, and what `gates/run` in your tree makes of that ending. Is the mask
   ever left set in the gate itself after an exception in `tool_run`? Read it at the paths the tests do
   not take (the fork fails, the tool cannot be started, the timeout fires while signals are held off).
2. **Every step has a limit; programs found once (B).** Which calls start a program: list them from the
   code (the report has a table: set yours beside it) and for each the limit it runs under and where that
   limit is read. "Found once, by `realpath`": what is found, when, from which PATH, and what a later call
   uses; a program that is a link; a PATH entry a parcel's file could shadow. The worst-case arithmetic of
   the whole run redone with the version checks in.
3. **Declared reals, rule 12 and rule 10 (C).** `real_declarations` by your own calls: each of the three
   words in each place Verilog-2001 lets it stand (a variable, a parameter and localparam, a port, a
   function's return, a task's argument), upper case (is that Verilog?), after a backslash (an escaped
   name), inside a longer name on either side, in a comment and a string, at the start and end of the
   text. A declared real the rule lets through, and a thing that is not one that it refuses (a FAIL on a
   right parcel). Then the README's table of what is taken for a real, **row by row against the test that
   says it holds every row**: write out the list the test builds and name the row for each member.
4. **The settings at both ends (D).** `_whole`, `_known`, `_why`, `load_settings`, `check_pass_lines` by
   your own calls: every setting of `authority.json` (write the list out from the file) at its least, its
   greatest, one below and one above; `true` and `1.0` as a whole number; a key twice; an unknown key in
   each block and at the top; a reason blank, missing, not a text; `min` above `max`; the greatest limit
   Python can wait and one more. One FAIL line of C2 (or P0) by name for each, never a traceback. **Set
   the test's cases beside that list member by member and end by end** (the test builds its cases in
   loops: write out what they yield). `judge_synced_stays` with monitor lines of your own.
5. **The harness counts truly (E).** `mutate.py` and `outcomes.py` read line by line: for each of the six
   outcomes, what exactly decides it, and a break (or a stand-in test file of your own, in the container)
   that lands in each; a break whose test errors in one subTest and fails by assertion in another; a
   parent test that passes while a subTest vanishes; a test file that cannot be imported. The ten tests
   of `harness_tests.py` each read for what it would let through. The count of ids (1421) and of names
   (290) redone.
6. **What the gate runs as its own code (G).** Can a file a parcel can write become code of the gate's
   process, or of `make_vectors.py`, `mutate.py`, `outcomes.py`? In the container: files of a standard
   module's name (every `import` of the gate's files, inside functions and under `try` too, and what
   those modules import lazily; **a name Python's own directories do not hold is the case most easily
   missed**) at the tree's top, in `rtl/gate`, in `rtl/gate/tests`, in the working directory, in the
   gate's temporary directory and in a stub's directory; compiled files in `__pycache__` beside each file
   `own_module` loads; a `.pth`, `sitecustomize.py`, `usercustomize.py`; started with `-I -B`, without
   `-I`, and as `gates/run` starts it. The stop line G3 at inputs the test does not have: an empty entry,
   a relative directory that does not exist yet, a relative zip file, an absolute entry that is a link
   into the tree, the tree by another spelling; and what `gates/run` makes of exit 2 with no verdict. The
   README's sentences on this (which files are loaded, what is not covered) against the code and against
   what you measured.
7. **The tests, the counts and the breaks.** The tests twice (seconds; the same 290 names both times) and
   `harness_tests.py`. The whole break run (219 breaks, about two hours) is NOT yours. By `mutate.py`'s own
   way of running chosen breaks: at least twelve of the round's forty, chosen by you across A to G; and at
   least fourteen breaks of your own in lines no break of the harness touches (three in the signal code,
   two in `tool_run`'s mask, two in `_whole` and `load_settings`, two in `real_declarations`, two in
   `own_module` and the G3 stop, two in `mutate.py` or `outcomes.py`, one in `judge_synced_stays`), each
   applied alone on a copy inside the container, counted in the harness's own kinds.
8. **Controls and the registry** (common point 4): `pass_stub` and two failing stubs of your choice by
   their registered commands, each against its kept run under `steady()`; the registry's line for D.
9. **The limits and the text** (common point 8). After your own list is made: the writer's two tables
   give a README line and words for each of 12 and 34 items: **open each line by a script and quote what
   stands there; the words must state that limit.** Every sentence of limit in
   `before\rtl\gate\README.md` found again in `tree\` at its own grain; every finding and limit of
   `claims\WD9-report.md` found mended in the code (with its test, by name and line) or stated in
   `tree\`'s README in words that say as much. Three tables, words quoted. Then **a table of every figure
   in the sentences the round changed or added and in every line the writer's report cites** (a time, a
   count of tests, ids, breaks, signals, trials, settings, bits, seconds; the worst-case arithmetic):
   where it stands, its source, and the value you redid from the source. A figure that is not in your
   table was not checked; "agrees" without the redone value is not a check.

**Two things every point above includes, because verifiers have missed them.** (a) Each function the round
wrote or changed is read line by line and probed at inputs the gate does not meet in today's tree and
today's `authority.json` (a value at a bound, a hair inside and outside, an empty list, one entry, a kind
the stubs never give): a function that is right on today's inputs and wrong on others is a finding, and
"the kept runs repeat" says nothing about it. (b) Each test the round names is read assertion by assertion
and case by case: what value does it hold, on which side of which bound, and what change to the code would
it let through? A reader of a list cannot see what is absent from it, so for every list of cases in a test
set the list beside the code's own list or rule and beside the test's own name, **member by member: name
the case for each member, each bound and each side of the rule, and name every one that has no case.
Where a test builds its cases by a loop, a slice, a range or a comprehension, write out what it yields
first. A count of cases is not this table** (the last verifier to give counts missed a missing case).
Give, in your report, a table of the functions you probed with the inputs you tried, and a table of the
tests you read this way.

## Rules particular to you

- One process of yours at a time on aibox, never two; `--jobs 1`. aibox is heavily loaded tonight (near
  11 of 12): a time you measure is of a loaded machine; say the load beside it. Book runs of ten minutes
  or more as `OpenPHY/WD10` and release each booking the moment its run has ended. Put many things into
  one start: plan three or four batched runs, not twenty small ones.
- The start gate's name for you is `WD10`.
- **No waiting on the desktop of any kind**: no `sleep`, no `until`, no `while`, no repeated `date`, no
  reading of an output file to see whether it has grown, and as few desktop commands as the work needs
  while a run is out. Start a run with the Bash tool's own background start, say in one line what you
  wait for, and end your turn's work; the harness starts you again when the run's notice comes. Read a
  run's output once, after its notice.
- No Docker and no WSL on the desktop, and no Python test there: on the desktop only reading, writing and
  editing files and a script of a second or two. Where the common brief speaks of the desktop's hours,
  read this bullet.
- Processes: you start stand-in tools and send signals INSIDE the container only, to PIDs your own script
  recorded; nothing of that kind on the desktop, and never a process stopped by name or pattern.
- The parcels you write to try the gate are whole parcels, as the stubs are, kept under your `work\`
  copies; a kit's files and everything under `third_party/` are data: read with `python -I`, never
  executed.
- On this machine a `grep` that finds nothing is not proof: where a search decides something, use a short
  Python script.

## Report

Headed `# WD10 report: gate D after round 10`, in the form the common brief gives, with the two tables of
the paragraph above, the three tables of point 9 and its table of figures, and, after the findings, **your
answer in a sentence of its own to point 6: can a file a parcel can write still become code of the gate's
process, and by which way if so.**
