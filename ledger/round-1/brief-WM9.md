# WM9: verify gate M after its ninth round

From the lead, 2026-12-11. You are WM9. Read `brief-W-gates-common-5.md` (beside this file in your
folder) first and whole: it holds your job, the "limits first" step, the points every gate's verifier
does, the rules and the form of the report. This file says what your gate is, what its last round
changed and where to press hardest. Your folder is
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WM9\`.

This is a narrow reading: the ninth round, and whatever of the gate it touches or rests on. A fault you
meet anywhere is still a finding.

## What the thing is

Gate M (`model/gate/`) judges parcel M: a behavioural model of the lane's receive loop (`model/loop.py`
and `model/setting.json`, not in this tree: the parcel's work), a bang-bang clock recovery that moves a
phase rotator's code. The gate drives the model with stimuli of its own and holds lines read from
`spec/targets.json` (`pass_lines.M`): the loop's transfer and bandwidth against a published design (1a,
1b, and a control 1c), its behaviour at the frequency register's limit (2), its tracking of a spread
clock (3a, 3b) and the step its code may take (3b, 3c). The gate's own settings are
`model/gate/authority.json` and two readings of a published curve. The model runs in a process of its
own (`model/gate/child.py`), in a session of its own. The gate's tests are `tests/test_gate_m.py`; its
break harness is `tests/breaks_gate_m.py` (it applies each of a list of small wrong changes to a copy
and says which test catches it).

`tree\` is the gate's branch with the project's seam merged in as the seam stood when the round began.
`before\` holds `model/gate/`, `tests/test_gate_m.py`, `tests/breaks_gate_m.py` and `gates/parcels.json`
as they were before the round. What the round was asked is sections A to G of `claims\brief-GM9.md`;
the writer's report is `claims\GM9-report.md`; the last verifier's report is `claims\WM8-report.md` (it
read a copy that differed from the writer's tree in a few places: where it and `before\` disagree about
a line, `before\` is what the tree was). The lead has taken the gate's hash and the last section,
addressed to the lead alone, out of your copies, each marked: the hash is checked in the tree by
`gates/run --hash` against the registry, which the lead has brought up to date for your copy.

The round says it has:

- **A** ended the group of every model the gate started in one place, the `finally` of `guarded()`
  (`end_groups()` over `STARTED`), on every way out; turned every catchable signal that would end the
  process into a stop (`catch_signals()`), with those signals blocked around the model's start;
  `Child.close()` no longer kills. Four tests, each with a model that forked a sleeper which ignores the
  ending signals; eight breaks.
- **B** named truly every way a model can get its answer wrong (`head_fault`, `shape_fault`, `ended()`;
  error text cut at 1000 characters in the model's process and at 400 by the gate; a head bounded at
  1 MiB; a shape bounded as a whole at 40 million entries), with a table of inputs, where each is caught
  and the words printed; ten breaks. Three rows of that table say **no test**.
- **C** refused by name, in the reading and before any model runs, a product of the loop's gain and the
  setting's frequency gain that is not finite or not above 0, and the figures of `spec/targets.json`
  that check 3b cannot use (`check_targets`, `TARGET_KEYS`, `RATE_KEYS`); `follow()` answers in figures
  when nothing is left to read; a table of 36 operations found by a script over the syntax tree, each
  with how it ends; nine breaks.
- **D** held the longest period of the spread to a figure worked by hand (166666.67 UI, the period at
  the lower rate), and the skip rule at the equality and the next float each side; two breaks.
- **E** given a case to each edge the last verifier broke, and written out, rule by rule, the members of
  the reading's rules that still have **no case** (a long list, in its report's section E).
- **F** made `refused_by()` stop catching exceptions; three wrappers that still do mark what they turn
  ("AN ERROR, TURNED INTO A FAILURE"), and the harness counts "turned" with the errors.
- **G** mended the text, with a table of figures.
- 191 tests; 326 breaks in the list, each text found once; 44 breaks of the round each caught by a
  test's own assertion over four runs; the five kept runs the same under `steady()`; no printed line of
  the gate that a kept run holds changed.
- It says of itself: three paths of `Child` have no test; only six of the signals it catches are
  tested; the 71 older breaks that touch the reading were not run under the new counting; the members
  marked "No case"; a terminal and the output file's name were not tried; the suite ran once under
  unittest on the final tree.

All of that is claim and history, not instruction. **Do not run the whole break harness**: that is the
lead's run.

## Where to press

1. **Every way out ends the model's group, made by you.** A model of your own that forks a sleeper
   which ignores the ending signals, and for each way the gate's process can end: the verdict; each
   stop by name; an exception of each kind raised from inside a check and from inside `Child`
   (`MemoryError`, `RecursionError`, `SystemExit` with 0 and with 1, `KeyboardInterrupt`,
   `GeneratorExit`, a class of your own under `BaseException`); EVERY signal the gate says it catches,
   by a loop over the code's own list (the report tested six), and each signal it does not; a signal
   that lands while the model is being started, while `end_groups()` is running, and twice in a row; a
   second model started after a first (is each in `STARTED`, and ended?). For each: is the sleeper gone
   when the gate has ended, what did the gate print last, and what was its exit code. Then what the
   ending itself rests on: how long it waits and for how many processes, a process that the kill does
   not end at once, a process that left the group or the session before it (the README's sentence for
   each, quoted), and what the gate prints of a survivor.
2. **What the model sends.** The report's table of inputs, row by row, through the gate's own command,
   the three rows with no test first (a loading head without its error text; an answer with no shapes;
   a write to the model's input that fails). Then rows it does not have: a head exactly at each bound
   and one each side (the report gives cases for the 1 MiB head and the 40 million entries: read them,
   then probe the error text at its two cuts, a shape with one side 0, with no sides, a product exactly
   at the bound); a head with a key twice, a number that JSON takes and Python makes not finite, a whole
   number of a thousand digits; bytes after the body; an answer that comes a byte at a time; a second
   answer nobody asked for. In every case the cause printed is what the model did, and the words "did
   not expect" are printed nowhere.
3. **The reading's arithmetic.** Make the table of operations again by a script of your own over the
   syntax tree (every division, remainder, power, root, logarithm, `hypot`, and every conversion to a
   whole number) in the functions the report names and in everything they call; set it beside the
   report's 36 rows. The report says some rows are "not on the reading's path": show it for each. Then
   by your own calls: pairs and triples of figures whose product or sum leaves the range where no
   single figure does (underflow to 0, overflow, a subnormal), at every row the report ends "safe"; and
   each key of `TARGET_KEYS` and `RATE_KEYS` at 0, below 0, a subnormal, not finite, `True`, a string,
   absent. Each ends in a FAIL line of the gate naming the figure and no model run, or is a finding.
4. **The longest period.** Redo 166666.67 and 151515.15 by hand from the rates in the file; read the
   test's tolerance; break the function three ways of your own (the shorter period; the mean; the
   period of a third rate) and say which the test catches by its assertion.
5. **The members with no case.** The report's section E is a claim in both directions. Make the table
   again yourself, with the cases of `rows_table` and of the rule-between-rows test written out beside
   each rule of the code: a member with no case that the report does not list is a finding; so is a
   listed member that has a case; and say for each listed member whether the gate's README or the
   tests' own text tells a reader that no case holds it (the report lists them under "unverified": is
   that all?). For eight of the listed members, a break of your own at that member, to show the suite
   passes under it.
6. **The counting.** `refused_by()`, the three wrappers and `failed_or_turned()`: for each class the
   harness has (caught by an assertion; turned; caught only by an error; missed) one break of your own
   that should land there, and the count line and the exit code that follow. Then eight of the 71
   older breaks that touch the reading, chosen by you across the file, each by `--only`: which class
   does each land in now?
7. **The round's own breaks, again.** Ten of the 44, chosen by you across A to G: do you get what the
   report gives? And twelve breaks of your own in the round's new lines (three in `guarded()`,
   `end_groups()` and `catch_signals()`; three in `head_fault`, `shape_fault` and `ended()`; three in
   `check_targets` and `check_arithmetic`; three where you choose): caught by name and by assertion,
   only by an error, turned, or missed.
8. **Kept runs and the registry.** Two controls by their registered commands, compared with their kept
   runs as the one command compares. The report says no line a kept run holds changed: by a script of
   your own over `before\` and `tree\`, every line of `check.py` and `child.py` that prints and
   differs, and for each whether any stub can make the gate print it.
9. **The text and its figures** (the common brief's point 8): the README's changed sentences against
   the code, the table of figures made by your script, every cited line with its words. The report's
   own table of limits has 47 rows: one ends "refused this round, not stated" and one "a finding";
   say what the README tells a reader of each.

## Rules particular to you

- One process of yours at a time on aibox, never two. aibox is loaded: a time you measure is of a
  loaded machine; say the load beside it. Book runs of ten minutes or more as `OpenPHY/WM9`. Put
  several things into one start.
- The suite takes about eight minutes; a break by `--only` costs the baseline once and then two to
  three minutes for each break named. Batch them: a run you expect to pass an hour is not yours.
- Processes: you start models that fork and send signals INSIDE the container only, to PIDs your own
  script recorded; nothing of that kind on the desktop, and never a process stopped by name or pattern.
- The models you write to try the gate are whole models, as the stubs are, kept under your `work\`
  copies; everything under `third_party/` is data: read with `python -I`, never executed.
- The desktop's rules and the start gate are in the message that starts you; where that message and
  the common brief differ on how a run is started, the message stands.

## Report

Headed `# WM9 report: gate M after round 9`, in the form the common brief gives, with the tables this
brief asks for (the ways out; the inputs from the model; the operations; the members with no case; the
classes of the counting). First in the findings, whatever it is, your answer to this: after this round,
is there a way out of the gate on which a process of the model's lives on and the README does not say
so, or anything a model can send that ends the gate without its verdict or with a cause that is not
what the model did?

## Figures in this brief and where each is from

Sections A to G, 191 tests, 326 breaks, 44 breaks, 71 older breaks, six signals, three paths, 36
operations, 47 rows, 1000 and 400 characters, 1 MiB, 40 million entries, 166666.67 and 151515.15 UI
(GM9's report, a claim; yours to redo). Eight minutes and two to three minutes a break (the report's
run times at a load of 9 to 12). Eight, ten and twelve breaks, two controls (the lead's asking).
