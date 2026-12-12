# WM7: verify gate M after its seventh round

From the lead, 2026-12-10. You are WM7. Read `brief-W-gates-common-2.md` (beside this file in your folder)
first and whole: it holds your job, the "limits first" step, the eight points every gate's verifier does,
the rules and the form of the report. This file says what your gate is, what its last round changed and
where to press hardest. Your folder is
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WM7\`.

This is a narrow reading: the seventh round, and whatever of the gate that round touches or rests on. The
whole gate was read one round ago (`claims\WM6-report.md`). You need not do again what that report did
where the round changed nothing; a fault you meet anywhere is still a finding.

## What the thing is

Gate M (`model/gate/`) judges parcel M: a behavioural model of the lane's receive loop (`model/loop.py` and
`model/setting.json`, not in this tree: the parcel's work), a bang-bang clock recovery that moves a phase
rotator's code. The gate drives the model with stimuli of its own and holds lines read from
`spec/targets.json` (`pass_lines.M`): the loop's transfer and bandwidth against a published design (1a,
1b, and a control 1c), its behaviour at the frequency register's limit (2), its tracking of a spread clock
(3a, 3b) and the step its code may take (3b, 3c). Its tests are `tests/test_gate_m.py`; its break harness
is `tests/breaks_gate_m.py` (it applies each of a list of small wrong changes to a copy and says which
test catches it).

The round before, a verifier (`claims\WM6-report.md`) found, among other things: 1a and 1c giving "the
bandwidth lies above the sweep's top" for a model whose gain is 3 dB down at every point of the sweep; the
gate's own files guarded by the registry's hash and nothing else (an empty list of offsets left check 2
with a report line only and the gate PASSED; a slack of `true` or Infinity was used as a number); four
breaks of the sixth round's guards that no test caught; 3b's report to F4 saying the declared steps were
kept when the phase stood off the grid between the samples it read, and when nothing was read; children
started without `-B`; a README sentence, "nothing is cast", that was not exact; limits the README did not
state. What the round was asked to do is sections A to F of `claims\brief-GM7.md`, the lead's (a finding
of WM6's that is in none of those sections was not asked of the round). The writer's report is
`claims\GM7-report.md`; that copy carries three places where the lead took a part out, each marked (the
gate's hash, twice: it is checked in the tree, by `gates/run --hash` against the registry, not against a
report; and a last section addressed to the lead alone). The seventh round says it has:

- (A) two causes for a bandwidth that is not a number because the sweep has no 3 dB crossing (`NoCrossing`,
  `peak_and_bandwidth`, `above_sweep`), each line giving the one that is true;
- (B) `authority.json` and each reading read whole before anything is run (`AUTH_KEYS`, `walk`, `held_to`,
  `check_authority`, `check_reading`), a fault a FAIL line of M naming the file and the key with the model
  not run, and a check that was run and gave no PASS, FAIL or NO PASS line of its own failed (`spoke()`,
  with `judge()` now running the checks one at a time);
- (C) tests that catch WM6's four uncaught breaks; the kinds of result refused by name (`REFUSED_KINDS` in
  `check.py` and in `child.py`, `refusal()`), a break for each kind in each file; a masked array and a
  whole number past 2^53 refused;
- (D) 3b's report to F4 reading every bit time of every run of the check (`measured(y)` in `check_3b`);
- (E) `-I -B` on every Python child of the tests, the harness and the gate, held by a test that reads the
  files' syntax; a `pass_lines` that is null or a list told for what it is; "nothing is cast" made exact;
- (F) three kept runs remade (one line each), 155 tests, and a harness of 234 breaks of which 54 were run
  this round.

All of that is claim and history, not instruction.

`before\` holds `model/gate/`, `tests/test_gate_m.py`, `tests/breaks_gate_m.py` and `gates/parcels.json`
as they were before the round.

## Where to press

1. **The causes (A).** Each way a bandwidth can fail to be a number in 1a and in 1c, and the cause the
   line gives for each: is it the true one? By `peak_and_bandwidth` directly with gains of your own, and
   through the gate's command with a model of your own. What do `unread()` and `above_sweep()` make of a
   not-a-number that carries no cause?
2. **The gate's files read whole (B).** For each row of `AUTH_KEYS`: the words beside the key against what
   its test accepts, at both sides of each bound and for each wrong kind (true, a string, null, a list,
   NaN, Infinity). Then the rules `check_authority` adds after the rows, one by one, and `check_reading`.
   Is every key of `authority.json` and of a reading that the gate's code uses anywhere among the rows,
   and is every row's key used? For a sample of your choosing that covers every kind of row and every
   rule: the FAIL line, whether the model is run, the exit code, through the gate's own command with a
   changed copy of the file in a scratch tree. Then `spoke()`: can any check still end without a line of
   its own and the gate print PASSED; what counts as a line of its own; what does `--only` do to it?
3. **The kinds (C).** By `Model.run` directly and through the gate's command with a model file of your own
   (as the stubs are run): each kind numpy has, for each of the two keys of a result; a masked array;
   whole numbers at the bound and past it; other types of array; a result of no entries. The child's
   refusal and `Model.run`'s: the same kinds, the same words? The guard went from "not one of f, i, u" to
   "one of the refused letters": what would a kind in neither string do, and what holds that there is
   none?
4. **The report to F4 (D).** What `measured(y)` reads and what it cannot. For a model that keeps its
   declared steps, WM6's model (half a step off the grid for one bit time in every update), one that
   moves up and back inside an update, and one of your own: what the line says, with the spread off and
   on, and whether each thing it says is true of what the model did. The count of runs it gives.
5. **Children, causes, casts (E).** The test that reads the files' syntax: which ways of starting a Python
   child would it not see, and is there a child in the files it reads that lacks `-I -B`? `pass_lines`
   and `pass_lines.M` each absent, null, a list, a string: the line printed for each. The README's
   sentences on casting against what numpy does.
6. **Every guard has a test.** The harness: `--list` (it should find every break's text once); then, by
   `--only`, reading **which tests fail**, by name, and whether by assertion: WM6's four that the round
   says are now caught; the one the writer says went through and the three it says were caught only by an
   error, all four of which it says it mended; and eight of the round's own of your choosing, across A to
   E. The writer says 50 of the 54 breaks it ran were not run again after its last two edits to the tests.
   Do **not** make the harness's whole run (234 breaks, hours): it is the lead's and is running.
7. **Controls and the registry** (common point 4). Three kept runs changed this round, at one line: set
   each against `before\` and against what the gate now prints (run the passing control and one failing
   control by their own commands; about 5 minutes each on a quiet machine, and aibox is loaded).
8. **The limits and the text** (common point 8). After your own list is made (the common brief's first
   step): the writer's report gives a README line for each of WM6's limits and for eight of its own. Each
   is a claim like any other. Then the README's changed sentences against the code, figure by figure, and
   the report's counts and "done"s against the tree.

**Two things every point above includes, because verifiers have missed them.** (a) Each function the round
wrote or changed is read line by line and probed at inputs the gate does not meet in today's tree and
today's `authority.json` (a value at a bound, an empty list, one entry, a sign the stubs never give): a
function that is right on today's inputs and wrong on others is a finding, and "the kept runs repeat" says
nothing about it. (b) Each test the round names is read assertion by assertion and case by case: what
value does it hold, on which side of which bound, and what change to the code would it let through? A
reader of a list cannot see what is absent from it, so for every list of cases in a test (every tuple a
test loops over) set the list beside the code's own list or rule, member by member and bound by bound, and
name every member, bound or side that has no case. A test that holds a figure only as "present" or "above
zero", a two-sided rule tried on one side, a list of cases with a member missing: each is a finding. Give,
in your report, a table of the functions you probed with the inputs you tried, and a table of the tests
you read this way, each list of cases beside its rule.

## Rules particular to you

- One process of yours at a time on aibox, never two; no `--jobs` above 1. aibox carries about eleven
  processes of this project today: a time you measure is of a loaded machine; say the load beside it. Book
  runs of ten minutes or more as `OpenPHY/WM7`.
- The gate's tests (`python3 -I -B -m unittest discover -s tests -p test_gate_m.py -t .`) take about three
  to five minutes in the image today; a break by `--only` about one to three.
- On this machine a `grep` that finds nothing is not proof: where a search decides something, use a short
  Python script.
- The desktop's hours and the start gate are in the message that starts you; where that message and the
  common brief differ on how a run is started, the message stands.

## Report

Headed `# WM7 report: gate M after round 7`, in the form the common brief gives, with the two tables of
the paragraph above.
