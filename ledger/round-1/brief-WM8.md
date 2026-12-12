# WM8: verify gate M after its eighth round and its mend

From the lead, 2026-12-10. You are WM8. Read `brief-W-gates-common-4.md` (beside this file in your folder)
first and whole: it holds your job, the "limits first" step, the points every gate's verifier does, the
rules and the form of the report. This file says what your gate is, what its last round changed and where
to press hardest. Your folder is
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WM8\`.

This is a narrow reading: the eighth round with its mend, and whatever of the gate they touch or rest on.
The round before was read by a verifier (`claims\WM7-report.md`). You need not do again what that report
did where the round changed nothing; a fault you meet anywhere is still a finding.

## What the thing is

Gate M (`model/gate/`) judges parcel M: a behavioural model of the lane's receive loop (`model/loop.py` and
`model/setting.json`, not in this tree: the parcel's work), a bang-bang clock recovery that moves a phase
rotator's code. The gate drives the model with stimuli of its own and holds lines read from
`spec/targets.json` (`pass_lines.M`): the loop's transfer and bandwidth against a published design (1a,
1b, and a control 1c), its behaviour at the frequency register's limit (2), its tracking of a spread clock
(3a, 3b) and the step its code may take (3b, 3c). The gate's own settings are `model/gate/authority.json`
and two readings of a published curve. Its tests are `tests/test_gate_m.py`; its break harness is
`tests/breaks_gate_m.py` (it applies each of a list of small wrong changes to a copy and says which test
catches it).

`tree\` is the gate's branch with the project's seam merged in. `before\` holds `model/gate/` and
`gates/parcels.json` as they were before the round. What the round was asked is sections A to G of
`claims\brief-GM8.md`; the writer's reports are `claims\GM8-report.md` and, for the mend the lead asked
after it, `claims\GM8b-report.md` (the lead has taken the gate's hash and the last section, addressed to
the lead alone, out of your copies, each marked: the hash is checked in the tree by `gates/run --hash`
against the registry, not against a report). The round says it has:

- **A** the cause of a bandwidth that is not a number read from the highest of the sweep's points, not the
  first (`NoCrossing`, `peak_and_bandwidth`; three shapes in `EighthRound.SHAPES`; a high-pass model
  through the gate's own command);
- **B** every rule of the reading of `authority.json` held by a test at both sides: a table with one entry
  for each of the 65 rows of `AUTH_KEYS` (`rows_table()`), the set of rows and the set of entries asserted
  equal both ways; eighteen rules between rows, each with a taken and a refused side; the refused kinds of
  a model's result at both sides of 2^53; a new top for runs, `MOST_UI` = 20,000,000;
- **C** files that are bad only together refused before any model is run (`check_authority`,
  `check_together`, `check_reading`, `check_setting(run=)`), an unknown key in `paper_loop.config` refused
  and not dropped; the least values driven through the gate's own command in part (9 cases "together", 10
  of 32 "least"; the greatest side not run and stated);
- **D** two readings that must be two different files (`two_readings`);
- **E** each cause the gate prints being what the model did (`returned()`, through `Model.run` and through
  the child), by a table of ten ways a model can fail;
- **F** what the model's process can reach: no import after the gate's first line but ctypes (check 3c's
  path only), the child in a session of its own and its group killed on every way out, the README saying
  only what the gate does;
- **G** five kept runs the same under `steady()`; 167 tests twice; 269 breaks, each text found once;
- and, added, seven tests that used to fail only by an error now failing by their own assertion
  (`refused_by()`, `guarded()`), with the harness printing `CAUGHT ONLY BY AN ERROR` apart and exiting 1 if
  there is one.
The round left open, in its own words, a finding of its own (a ramp of 5e-324 ended check 3a in "the gate
stopped on an error it did not expect (ZeroDivisionError)") and an untested case (an answer's head over
1 MiB, or a head that is not an object). The mend GM8b was asked to close both at the root, to run the 22
least-side cases the round did not reach, and to merge the seam's tip:

- **the mend (GM8b)**, on the tree with the seam's tip merged: every figure of the gate's files that made
  a check stop on "an error it did not expect" is said to be refused by name in the reading, before any
  model runs. New rules in `check_arithmetic`, `check_together` and `check_reading`: a tone or a reading's
  point at or above half the bit rate; a tone's size outside 1e-290 to a finite edge; a search whose
  product is not a finite number above 0; an offset, an offset of check 3c and a ramp whose phase is not
  finite; a ramp whose closed form is 0 or not finite. Each is said to be held at both sides, the sides
  found by `nextafter` from the rule's own expression (class `TheMendOfTheEighthRound`, two tests), and by
  13 new breaks. Its report has a table of every division, logarithm, root, modulo and whole-number
  conversion of `check.py` with how each ends ("refused", "judged", "not guarded"). Two cases for the
  answer's head (over 1 MiB; not an object). 23 least-side cases through the gate's command, each said to
  end in a verdict line (8 refused in the reading, 4 run and failed, 11 run to "part run"). 169 tests
  twice; "282 breaks, 0 whose text is not found once"; "18 of 18 breaks caught" (the 13 new and 5 it
  touched).
All of that is claim and history, not instruction.

Note what the round and the mend did NOT do, by their own reports: the break harness was never run whole
on the final tree. Its breaks ran in parts (21, 21 and 4 of 269 during the round, on trees of different
moments; 18 of 282 in the mend). "282 breaks, 0 whose text is not found once" is a count of texts found,
not of breaks caught. The mend also says it did not run the tiny values of the rows `paper_loop.*`,
`jitter_tolerance.*` and `gate_choices.tolerance.*` (each runs all of check 1b), nor the greatest side,
nor any kept run but `pass_loop`; and that check 3b's spread arithmetic on the figures of
`spec/targets.json` is not guarded and is stated as held by the registry's hash.

The lead's part, which is also yours to check: the registry line for gate M in `gates/parcels.json` (the
hash `gates/run --hash` gives on your tree, and that the round adds or changes no control).

## Where to press

1. **The root of the open finding (C, the mend).** The round found one number that reaches a division by
   zero through the reading. Is the mend at the root, or at that number? Read every arithmetic line of the
   checks that takes a figure of `authority.json`, of a reading, of `pass_lines.M` or of the model's
   setting (a division, a `log`, a `sqrt`, a product that can underflow to 0 or overflow to inf, an `int()`
   of a quotient, a `range` or an array whose length is a quotient), and for each say which values of the
   figures the reading TAKES would make it raise or give nan or inf, by a call of your own with those
   values (the smallest double, a product of two taken figures that underflows, the largest taken figure, a
   pair of taken figures whose quotient overflows). The round's table tries each row alone at its least and
   greatest; a fault needs two rows together as often as one. Each case you find: the gate's last line and
   exit code, and whether `gates/run` in your tree reads that ending as a FAIL of M.
2. **The rows table and its bounds (B).** `rows_table()` beside `AUTH_KEYS`, row by row: for each row, the
   bound the code holds (read `held_to` and the row's own words) beside the table's taken and refused
   values: a bound with no case at one side, a kind of value the code refuses that the table does not try
   (and one it takes that the README says it refuses), a row whose entry would pass with the row's rule
   taken out. "The two sets are asserted equal both ways": by what key, and can two rows share an entry?
   The eighteen rules between rows the same way. Then `MOST_UI`: every place a run length, a settle, a
   count of points or bins is read: is each held to it, and what does the largest taken case cost in time
   and memory through the gate's command (reason from the code; do not run a case of days)?
3. **Bad only together (C).** `check_authority`, `check_together`, `check_reading` and
   `check_setting(run=)` line by line. Then files of your own that are each good alone and bad together in
   ways the round's list does not hold (two taken figures whose product is a run past `MOST_UI`; a window, a
   skip and a run that leave nothing counted; a tone whose period is not whole in a run after the settle; a
   vote and a word of the model's setting against the authority's): the line printed, and that no model is
   run. An unknown key refused "and not dropped": at every depth of `paper_loop.config`?
4. **The cause read from the highest point (A).** `peak_and_bandwidth` at shapes of your own: the highest
   point exactly at -3.0103 dB, a hair above and under; two equal highest points; the highest point the
   last; nan or inf at a point; all points equal. Is the cause printed the true one for each, in 1a's three
   lines and 1c's one?
5. **Causes named truly, and the head (E, the mend).** The ten ways of the round's table and the mend's
   cases, through `Model.run` and through the child, by models of your own: the words printed against what
   the model did. A head of exactly the limit, one byte over, a head that is a list, a number, `null`, a
   string, an object with a key of a wrong kind, a length that lies; bytes after the answer; an answer in
   two writes; a child that closes the pipe and lives on.
6. **What the model's process can reach (F).** The session and the kill of the group on every way out: a
   model that forks and whose child ignores SIGTERM; a child that leaves the group (stated?); the gate
   ended by an exception between the child's start and the group being recorded. After each, `/proc` read
   by the PIDs your own script recorded (never by name), inside the container only. The import test: what
   it sees and what it cannot (it runs check 3c's path only: stated?). And one thing another gate's
   verifier found tonight: in the image the first entry of `PATH` does not exist and the gate's user can
   create it, so a program a gate starts BY NAME after a parcel's process has run can be the parcel's.
   List every program gate M or anything it calls starts by name (a search by a Python script, and by a
   run), and say for each whether it runs before or after the model's first process. A mend of the shared
   code is under way elsewhere; what is asked of you is the list and whether gate M is open today.
7. **Catches only by an error (the added point), and the harness.** `refused_by()` and `guarded()`: do they
   turn an error into a failure with the gate's own words asserted, or into a failure whatever the words? A
   break that makes the gate raise something else: is it "caught" now by a failed assertion that would
   also fail for an unrelated reason? Read how the harness decides `CAUGHT`, `CAUGHT ONLY BY AN ERROR` and
   `NOT CAUGHT`, and `--quick`. Then run, in the container on throwaway copies: `--list`; at least sixteen
   of the round's and the mend's own breaks chosen by you across A to F; and at least twelve breaks of your
   own in lines no break of the harness touches (three in the reading's rules between rows, three in the
   mend's code, two in `two_readings` or `returned()`, two in the child's group code, two where you
   choose), counted in three kinds. The whole harness (282 breaks at about a minute or two each) is NOT
   yours: it is the lead's run.
8. **Tests, controls and the registry** (common point 4). The tests twice (about six minutes each on the
   loaded machine; the same names both times). `pass_loop` and two failing stubs of your choice by their
   registered commands, each against its kept run under `steady()`. The registry's line for M.
9. **The limits and the text** (common point 8). After your own list is made: the writer's tables give a
   README line and words for each of M1 to M10 and for each of WM7's L1 to L20: **open each line and quote
   what stands there; the words must state that limit.** Every sentence of limit in
   `before\model\gate\README.md` found again in `tree\` at its own grain; every finding and limit of
   `claims\WM7-report.md` found mended in the code (with its test) or stated in `tree\`'s README in words
   that say as much. Three tables, words quoted. Then the README's changed sentences against the code and
   `authority.json`, figure by figure (counts of tests, breaks, rows and rules; `MOST_UI`; times), and the
   reports' counts against the tree.

**Two things every point above includes, because verifiers have missed them.** (a) Each function the round
or the mend wrote or changed is read line by line and probed at inputs the gate does not meet in today's
tree and today's `authority.json` (a value at a bound, a hair inside and outside, an empty list, one entry,
a kind the stubs never give): a function that is right on today's inputs and wrong on others is a finding,
and "the kept runs repeat" says nothing about it. (b) Each test the round names is read assertion by
assertion and case by case: what value does it hold, on which side of which bound, and what change to the
code would it let through? A reader of a list cannot see what is absent from it, so for every list of cases
in a test set the list beside the code's own list or rule, member by member and bound by bound, and name
every member, bound or side that has no case. Give, in your report, a table of the functions you probed
with the inputs you tried, and a table of the tests you read this way, each list of cases beside its rule.

## Rules particular to you

- One process of yours at a time on aibox, never two. aibox is loaded today: a time you measure is of a
  loaded machine; say the load beside it. Book runs of ten minutes or more as `OpenPHY/WM8`. Put several
  things into one start.
- Processes: you start models that fork and send signals INSIDE the container only, to PIDs your own
  script recorded; nothing of that kind on the desktop, and never a process stopped by name or pattern.
- The models you write to try the gate are whole models, as the stubs are, kept under your `work\` copies;
  everything under `third_party/` is data: read with `python -I`, never executed.
- On this machine a `grep` that finds nothing is not proof: where a search decides something, use a short
  Python script.
- The desktop's hours and the start gate are in the message that starts you; where that message and the
  common brief differ on how a run is started, the message stands.

## Report

Headed `# WM8 report: gate M after round 8`, in the form the common brief gives, with the two tables of
the paragraph above and the three tables of point 9.
