# WF4c: verify gate F4 (the rotator's gate) after its third revision round

From the lead, 2026-12-11. You are WF4c. Read `brief-W-gates-common-4.md` (beside this file in your folder)
first and whole: it holds your job, the "limits first" step, the points every gate's verifier does, the
rules and the form of the report. This file says what your gate is, what its last round changed, where the
common brief does not fit, and where to press hardest. Your folder is
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WF4c\`.

## Where the common brief does not fit

- `tree\` is a copy of the gate's own branch (gate-F4), not of the seam, and that branch is behind the seam:
  files outside `cells/rotator/gate/` (`gates/run`, `env/`, `spec/`, `sim/`) are older than the project's
  present ones. That is known and is not a finding; a thing in the gate that rests on one of those older
  files and would be untrue with the newer one is a finding if you can show it from what you are given.
- **Gate F4 is not in `gates/parcels.json`, and the writer proposes no entry**: no stand-in it could build
  meets check 3b at the line, so there is no passing control and no kept passing run. Where the common
  brief says "each control in the gate's entry", read: each of the three kept failing runs under
  `controls\` (`fail_voice`, `fail_late_divider`, `fail_edge_jumps`), run by the command
  `controls\MACHINES.txt` or the README gives for it, compared with its kept run under the masking of
  `gates/run`'s `steady()` (read that function).
- The plan's rows: `PLAN.md` section 6, row F4, and whatever section 12 says of F4; `spec/targets.json`
  `pass_lines.F4` and its `rests_on`.
- The gate's tests (132 tests, about a minute in the image; the README gives the command) and its break
  harness (`tests/breaks.py`, 85 breaks, about 45 seconds a break at an easy load, with `--only N,M,...`)
  go to aibox like everything else. `fail_voice` takes seconds, `fail_late_divider` about 5 minutes,
  `fail_edge_jumps` about 11. **The whole harness (over an hour) and the whole verdict run are the lead's;
  both are running tonight on the writer's commit and their results are not in your folder. Do not start
  either.** `--long` is not yours.
- Under `-I` the working directory is not on Python's path, so `-m unittest tests.x` cannot import; use the
  commands the README gives.
- The scratch copies `work\a\` and `work\b\` are made for you. Make no other copy of the whole tree on the
  desktop; a break or a probe is made on a copy inside the container.

## What the thing is

Gate F4 (`cells/rotator/gate/`) judges parcel F4: a generator that writes, from a kit's profile, the SPICE
netlist of the phase rotator (eight input phases, an 8-bit code, eight output phases) and of the lane
dividers (D = 1, 2, 4) with their reset. The parcel's generator is not in this tree; stubs stand in. The
gate runs the generator as its own process, holds its netlist to an allow-list (`deck.py`), and simulates
it with ngspice in the pinned image at the profile's slow corner. Its lines are `pass_lines.F4`: 1a to 1c
the steps, 2a and 2b runts, 3a and 3b phase spacing without and with mismatch, 4a and 4b the dividers'
reset and two lanes; 0a, 0b and 0d hold the generator's files, that its sizes change with the profile, and
that the kit's files are as they were.

This is the gate's third revision. The second was read by a verifier, WF4b, whose report is
`claims\WF4b-report.md` (findings W1 to W11 and a list of breaks that went through);
`claims\brief-GF4R3.md` is what the lead then asked of the writer (sections A to F), and
`claims\GF4R3-report.md` is the writer's report of this round (the lead has taken its last section,
addressed to the lead alone, out of your copy, marked). WF4b's first finding was a forged pass: a file of a
standard module's name, written into the tree by the parcel's generator, was imported by the gate's own
process and printed the gate's passing line. The round says it has:

- **A** closed that: `check.py` changes `sys.path` nowhere; started as the script it refuses before any
  further import when the path holds an empty entry, a relative entry read as a directory, or an entry
  inside the tree; its own and the tree's modules are compiled from source by path (`load_file`,
  `LOAD_FROM`), never from `__pycache__`; every standard module is imported at the head; a check
  (`self_check`, `foreign_modules`) before the generator and before the last line fails 0a by name for a
  module from outside Python's directories and the listed files, and a module first imported after the
  generator is named on a note line; the simulator is found on PATH before the generator and refused when
  "that file or its directory" is writable (`simulator_dir`), and PATH is set to that one directory after
  the generator; a process that left the group by `setpgid` is found by its session and ended by pid;
  what 0d hashes and does not is stated;
- **B** 0b compares sizes as numbers, in either direction (`sizes_of`, `sizes_changed`);
- **C** a test and a break for each of WF4b's breaks that went through; the transistor values' cases; the
  harness now reads results by name from a file (`tests/run_named.py`) and counts three ways;
- **D** four pairs of choices held to each other (`PAIR_RULES`) and the ranges' ends typed (`ENDS`);
- **E** what 4b and 2b do not show, stated; **F** figures redone; 132 tests twice; 38 breaks run by
  `--only` over two commits; three failing controls each twice and the same.
It gives a table "Limits first" with a README line for every item and a list of what it leaves unverified
(among them: nothing tests that PATH is narrowed after the generator). All of that is claim and history,
not instruction.

`before\` holds the whole tree as it was before the round (47b4a6d).

## Where to press

1. **The forged pass (A).** Your first question: can a parcel's generator still get code of its own run in
   the gate's process, or a line of its own taken for the gate's verdict? By generators of your own inside
   the container: a file of every standard module's name the gate or anything it imports could still import
   after the generator (find them: every `import` in `check.py`, `deck.py`, `measure.py`, `wave.py`,
   `sim/`, `spec/`, inside functions and under `try` too; what `numpy` and `concurrent.futures` import
   lazily), planted at the tree's top, in the gate's directory, in `sim/`, `spec/`, the working directory
   and `build/`; compiled files in `__pycache__` beside every file of `LOAD_FROM`; a `.pth`,
   `sitecustomize.py`, `usercustomize.py`; in every mode (`--only 0`, the verdict's start, `--jobs 2`,
   `--lower`, `--long`'s start), started with `-I -B` and without. A name that Python's own directories do
   not hold (an optional import) is the case most easily missed. Then the refusal of path entries
   (`_read_as_a_directory` and its caller) at inputs the tests do not have: an empty entry, a relative
   directory that does not exist yet, a relative zip file, an entry a path hook claims, an absolute entry
   that is a link into the tree, the tree reached by another spelling. Then `foreign_modules` and
   `_within` value by value: a module whose file is in a directory beside one of Python's whose name begins
   the same; a link out of Python's directories and one into them; a namespace package.
2. **Programs started by name (A.5).** `simulator_dir` is new: probe it at inputs the tests do not have
   (in the container, with a stand-in simulator of your own on a PATH of your own): what can be written
   and what cannot, links, a directory above, an earlier PATH entry that does not exist yet and that the
   generator could make. Then the narrowing of PATH after the generator, which no test holds: show by a
   run whether a `ngspice` the generator leaves anywhere is started.
3. **What the generator leaves behind (A.6).** `group_members` and its callers at inputs the tests do not
   have: a child that left by `setpgid`, one that left by `setsid` (stated?), one that did both, a
   grandchild, a zombie, a child still writing to the gate's stream; what is ended, what is named, the
   last line and the exit code in each case.
4. **0b (B).** What exactly makes 0b pass, by the code: the least change of the generator's output that
   passes it, in either direction, and the greatest that fails it. Is that what the README says of it?
5. **Choices (D).** `PAIR_RULES`: each pair at its edge and just over, by calling `read_choices`; is there
   a pair of choices the gate uses together that no rule holds? `ENDS`: every key's typed ends beside
   `CHOICE_RULES` and beside `authority.json`, member by member.
6. **The tests and the harness (C).** The tests twice; the round's breaks 60 to 85 by `--only`; then at
   least fourteen breaks of your own in the round's new code (three in the loading by path and the path
   refusal, two in `self_check` and `foreign_modules`, two in `simulator_dir` and the narrowing of PATH,
   two in `group_members`, two in `sizes_of` and `sizes_changed`, two in `PAIR_RULES` and `ENDS`, one in
   `run_named.py` or `breaks.py`'s counting), each applied alone inside the container and the whole test
   file run, counted in three kinds: caught by a test's own assertion; "caught" only by an error or a
   vanished name; missed. Read how `breaks.py` now decides each kind.
7. **Kept runs.** The three failing controls, `fail_voice` and one of the other two at least, each against
   its kept run under `steady()`; 0b's printed counts in the kept runs (the report's B) redone from the
   stubs' own netlists if a script of a second or two can do it.
8. **The limits.** After your own list is made: the writer's table "Limits first" gives a README line for
   every item, L1 to L52 and three more: **open each line by a script and quote the words there; they must
   state that limit.** Then every bullet and sentence of limit in `before\`'s README found again in
   `tree\` at its own grain; and every finding of `claims\WF4b-report.md` (W1 to W11 and each break that
   went through) found either mended in the code (with the test, by name and line) or stated in `tree\`'s
   README in words that say as much. Three tables, words quoted.
9. **The text and its figures.** The README and `authority.json`'s notes against the code, sentence by
   sentence where the round changed them. **A table of every figure in the sentences the round changed or
   added and in every line the writer's report cites** (a time, a count, a width, a quotient, a number of
   files or directories): where it stands, its source, and the value you redid from the source. A figure
   that is not in your table was not checked; "agrees" without the redone value is not a check.

**Two things every point above includes, because verifiers have missed them.** (a) Each function the round
wrote or changed is read line by line and probed at inputs the gate does not meet in today's stubs, tests
and `authority.json` (a value at a bound, a hair inside and outside each side, an empty list, one entry,
several where the stubs have one): a function that is right on today's inputs and wrong on others is a
finding, and "the kept runs repeat" says nothing about it. (b) Each test the round names is read assertion
by assertion and case by case: what value does it hold, on which side of which bound, and what change to
the code would it let through? A reader of a list cannot see what is absent from it, so for every list of
cases in a test set the list beside the code's own rule and beside the test's own name, **member by
member: name the case for each member, each bound and each side or direction of the rule, and name every
one that has no case. Where a test builds its cases by a loop, a slice, a range or a comprehension, write
out what it yields first. A count of cases is not this table** (the last verifier to give counts missed a
missing case). Give, in your report, a table of the functions you probed with the inputs you tried, and a
table of the tests you read this way.

## Rules particular to you

- One process of yours at a time on aibox, never two. aibox is heavily loaded tonight (near 11 of 12): a
  time you measure is of a loaded machine; say the load beside it. Book runs of ten minutes or more as
  `OpenPHY/WF4c` and release each booking the moment its run has ended. Put many things into one start:
  plan three or four batched runs, not twenty small ones.
- The start gate's name for you is `WF4c`.
- **No waiting on the desktop of any kind**: no `sleep`, no `until`, no `while`, no repeated `date`, no
  reading of an output file to see whether it has grown, and as few desktop commands as the work needs
  while a run is out. Start a run with the Bash tool's own background start, say in one line what you
  wait for, and end your turn's work; the harness starts you again when the run's notice comes. Read a
  run's output once, after its notice.
- No Docker and no WSL on the desktop, and no Python test there: on the desktop only reading, writing and
  editing files and a script of a second or two. Where the common brief speaks of the desktop's hours,
  read this bullet.
- The kits' files and everything under `third_party/` are data: read with `python -I`, never executed.
- On this machine a `grep` that finds nothing is not proof: where a search decides something, use a short
  Python script.

## Report

Headed `# WF4c report: gate F4 after its third revision round`, in the form the common brief gives, with
the two tables of the paragraph above, the three tables of point 8 and the table of figures of point 9,
and, after the findings, **your answer in a sentence of its own to point 1: can a parcel's generator still
run code of its own in the gate's process or have a line of its own taken for the gate's verdict, and what
would have to be shown before this gate is registered.**
