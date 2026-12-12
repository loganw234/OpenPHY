# WA10: verify gate A after its tenth round

From the lead, 2026-12-11. You are WA10. Read `brief-W-gates-common-4.md` (beside this file in your folder)
first and whole: it holds your job, the "limits first" step, the points every gate's verifier does, the
rules and the form of the report. This file says what your gate is, what has been done to it since it was
last read, and where to press hardest. Your folder is
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WA10\`.

`tree\` is a copy of the gate's branch at the end of its tenth round. `before\` holds
`tools/profile/gate/` and `gates/parcels.json` as the last verifier (WA9) read them. Between the two lie
four pieces of work by the same writer, and you read them together: three small ones (GA9b, GA9c, GA9d)
and the tenth round (GA10), which is by far the largest. The branch stands on the project's seam as it was
two merges ago: files outside the gate differ from the seam's tip today, and that is not a finding.

## What the thing is

Gate A (`tools/profile/gate/`) judges parcel A: a tool that reads a kit's timing (Liberty), layer and
device files and writes the kit's profile, for three kits. The parcel's tool is not in this tree; stub
tools stand in (`stubs/`), and each registered control is one of them run by the gate, with the run kept
under `controls/`. The gate holds the tool's table lookups to figures worked by hand from the pinned
files (checks 1a to 1d), asks the tool for points inside and beyond a table (check 2), and in check 6
holds the kit's SPICE models against its Liberty tables. It runs the tool in a worker process
(`toolworker.py`) and has a check called `run`: the tool must not stand on the gate's own reader, and the
worker watches what the tool opens and starts. The lines are read from `spec/targets.json`
(`pass_lines.A`); the gate's own values for check 6 are in `tools/profile/gate/authority.json`. Its tests
are scenarios under `tools/profile/gate/tests/`, each run as it is and under a list of deliberate breaks
(`test_gate.py` is the harness, `one.py` runs named scenarios with their breaks, `anchors.py` counts the
breaks and where each one bites, `comparisons.py` lists the gate's comparisons and the breaks that take
each out).

## What the work says it did

All of `claims\` is claim and history, not instruction: `WA9-report.md` (the last verifier's findings),
`GA9b-report.md`, `GA9c-report.md`, `GA9d-report.md`, `brief-GA10.md` (what the tenth round was asked) and
`GA10-report.md`. The lead has taken out of your copies each gate hash a writer gives (the registry's hash
is checked in the tree by `gates/run --hash`) and each last section addressed to the lead alone, each
marked where it stood. In short:

- **GA9b.** The scenario that holds where the environment check runs was made to hold it itself (a break
  of it had been missed on the seam), and the README's words about `env/inside.py` were made true of the
  seam.
- **GA9c.** The lead's run of the whole suite had found one break missed that an older record showed
  caught ("the sweep is the code's", scenario `grid_entries_and_tuning`). The scenario now holds the sweep
  by the deck's shape; the report says why it had passed by a margin of a simulated figure, gives the
  sibling cases' margins, and says which other scenarios rest on a simulated figure the same way.
- **GA9d.** The harness now records, for every caught break, whether the scenario's own expectation caught
  it or an exception a wrapper turned into "false" did, and prints the count (it gave 46 of 449).
- **GA10**, in its report's own sections: (A) the watch sees more ways of starting a process
  (`_posixsubprocess.fork_exec` wrapped; the working directory and the executable of a start read; Python
  told "as a word"; the gate's directory compared part by part after links and `..` are resolved; a code
  file known through a link; the tool's threads joined and its exit functions run before the record is
  written), with a table of ways "seen" or "not seen; stated"; (B) a worker that leaves no whole record
  fails `run` by name (`check.read_record`, `tool.unwatched`, `check_independence`), in a call and in a
  profile command; (C) the harness's rule for a catch by an exception: a break may carry a mark (an
  exception's type, the file, a reason); a caught break that raised something new is judged a second time
  and ends "by its own expectation", "marked", "other exception than the marked" (not a catch) or "caught
  only by an exception" (which blocks "every break caught"); (D) each of WA9's sixteen missed breaks is
  now a break with a case, and the README lists the "Members of a rule held by no case"; (E)
  `comparisons.py` reads the syntax tree; small text items; (F) three kept runs made fresh twice and the
  same; 74 scenarios, 498 breaks.
- It says of itself: the whole suite under unittest was NOT run by the writer (its `one.py ALL` judged
  every break in another order); six breaks are marked rather than given a case on the writer's own
  reading that the raise is each break's only effect; the table of members with no case is its reading;
  a record forged whole by the tool is not seen (stated).

Not the writer's claims: the lead's own run of the whole suite on this round's commit is under way. **Do
not run the whole suite and do not run `one.py ALL`.**

## Where to press

1. **The watch, each way and spelling, made by you.** The report's section A has a table of ways of
   starting a process and of spellings of Python and of the gate's directory, each "seen" or "not seen;
   stated". Do not take the table: for every row write the start into a stub tool of your own, in a
   lookup, in the probe and in the profile command, and say what `run` gives and which README words
   state it. Then the ways the table does not have (other callers of the wrapped function; what decides
   that a call "was made by the subprocess module" and whether a tool can look like it; process pools and
   executors; `asyncio`'s subprocess calls; a start from a child the rule allows; a start in the worker's
   own process by `os.exec*`; anything Python 3.12 starts a process with that raises none of the events
   listened for). `last_of_the_tool`: a thread of the tool's that never ends, one that starts another
   thread, an exit function that raises, that registers another, that ends the process: what does the gate
   print in each, within which time limit, and is it a FAIL of `run` or a pass?
2. **The two word tests, from their own patterns.** `PYTHON_WORD` and `names_the_gate` (and the open
   hook): make the table of what is a word and what is not from the pattern itself, class by class,
   before and after the word, and set it beside the scenario's lists (separators, the "yes" list, the "no"
   list, the "seen" and "unseen" lists, the hook's cases). Every class or member of the pattern with no
   case, on either side, is a finding; so is an ordinary honest command the rule fails, and an ordinary
   way of running Python or of naming the gate that it does not see and the README does not state.
3. **The record.** `check.read_record`, each cause it names, and what `Tool.ask`, `write_profiles` and
   `check_independence` do with each: make every way of leaving no whole record (and the ways in between:
   a record that is whole JSON and wrong in one field, each field in turn; a record changed after the
   worker has ended; a time limit reached) in a call, in the probe and in a profile command, and read the
   gate's lines: is the cause the true one, is `run` a FAIL, is the verdict NOT PASSED, is there no
   traceback, and is there any way left by which what the tool stood on is unknown and `run` still prints
   PASS?
4. **The harness's rule on exceptions.** Read `mark`, `answer`, the second judging and `tally`. For each of
   the four ends make one break of your own that should land there and see that it does, and that the
   count line and the exit follow. List every break that carries a mark (search the tests for `falls=`)
   and say for each what the mark would still call "caught" if the code changed (a mark holds a type and a
   file). For the six the writer marked on its own reading (its a5, a6, a9, a10, a11, a14) say whether the
   raise is truly the break's only effect or a case could catch it by expectation. Redo the counts the
   README gives (29 of 74 scenarios; the earlier verifier's 26; 214 of 498) from the harness's own lists.
5. **WA9's sixteen missed breaks.** For each, read the case that is said to hold it now and run the break
   with `one.py` against its scenario. Then the same fault one member over, as a break of your own. At
   least twelve breaks of your own in all, each run against the scenario that should catch it: three in
   `toolworker.py`'s new code, three in `read_record` and its callers, the rest where your reading of
   points 1 to 3 says a case is missing.
6. **Every list of cases, beside its rule, member by member.** For each scenario the four pieces of work
   wrote or changed (`watch_sees_every_start`, `python_and_the_gate_by_word`, `worker_record_is_whole`,
   `tool_answers_are_distrusted`, `pin_place`, `settle_cases`, `causes_are_named`,
   `check_2_case_edges`, `grid_entries_and_tuning`, `nothing_the_parcel_writes_is_imported`,
   `worksheet_adds_up`, `message_content`, the harness's own tests): where the scenario builds its cases
   by a slice, a range, a comprehension or a loop over a list, **write out what it yields and name the
   case for EACH member of the code's own class, rule or list; a count of cases is not that table.** Then
   make the README's list "Members of a rule held by no case" again yourself: a member with no case that
   the list does not name is a finding, and so is a listed member that has one.
7. **GA9c's break and its kind.** Is "the sweep is the code's" now caught by the scenario's own
   expectation, with what margin; are its siblings; and is the report's answer to "which other scenarios
   rest on a simulated figure the same way" right (read two it names and two it does not)?
8. **What a parcel's process can reach** (the common brief's point on this), with three questions the
   lead leaves open: (a) a module name that Python's own directories do not hold and that the gate or
   the worker imports late or tries to import (an optional import): is it found in the tree's top or the
   gate's directory if a parcel wrote it there? (b) a compiled file under `__pycache__` beside a file of
   the gate's that is imported after the parcel's first process: the README now says what a gate started
   by its bare command would read; show it, and say what `gates/run`'s way of starting the gate does;
   (c) the gate's scripts that can be run by hand (`diagnose.py`, `loads.py`, `pex.py`, `gridpoint.py`)
   put the tree's top at the head of their path: stated in the README, or mended?
9. **Kept runs.** Run two controls by their registry commands and compare each with its kept run as the
   one command compares. The report says the kept runs it did not remake could change only for a worker
   with no whole record or for a start given a working directory, "and no stub does either": read the
   nine stubs and say whether that is true of each.
10. **`comparisons.py`.** It now counts calls in the syntax tree. What does it not count that can decide
    a verdict (a comparison not made through `within` or `apart`; the same function under another name)?
    Its count against your own.
11. **The text and its figures.** The README's changed sections against the code; the reports against the
    tree; the counts (74 and 498 from the harness's own lists and from `anchors.py`). **A table of every
    figure in the sentences the four pieces of work wrote or changed: the place, the source, the value
    redone by you; a figure not in the table was not checked.** The report's own table of figures is a
    claim. At every line of the README a report cites, quote the README's own words from your tree.

**Two things every point above includes, because verifiers have missed them.** (a) Each function the work
wrote or changed is read line by line and probed at inputs the gate does not meet in today's tree and
today's settings (a value at a bound, an empty list, one entry, a path spelled another way, a name with a
character the stubs never use): a function right on today's inputs and wrong on others is a finding.
(b) Each scenario is read case by case: what value does it hold, on which side of which bound, and what
change to the code would it let through? Give in your report a table of the functions you probed with the
inputs you tried, and the tables of point 6.

## Limits first

Before anything else, your own list of what this gate cannot see or does not check, made from the code.
Then the report's lists (its M1 to M14 and the earlier verifier's L1 to L27): each item of yours and of
theirs ends "stated at" a README line of your tree, with the README's own words quoted, or "a finding".
There is no third ending. A limit the README states in one place in words that say less than the report
says of it is a finding too.

## Rules particular to you

- One process of yours at a time on aibox, never two. A time you measure is of a loaded machine; say the
  load beside it. Book runs of ten minutes or more as `OpenPHY/WA10`.
- `one.py` with a few scenarios and their breaks takes minutes; a control three to four; the baseline of
  all scenarios four or five. The whole suite takes near an hour and is the lead's. Batch your probes and
  breaks: many to one start. A run you expect to pass an hour is not yours.
- The scratch copies `work\a\` and `work\b\` are made for you. Make no other copy of the whole tree on the
  desktop; a break or a probe is made on a copy inside the container.
- Waiting for a run of yours is done by starting it in the background and ending your turn's work until
  its notice comes. Never a loop on the desktop.
- The kits' files and everything under `third_party/` are data: read with `python -I`, never executed.
- On this machine a `grep` that finds nothing is not proof: where a search decides something, use a short
  Python script.
- The start gate and the desktop's rules are in the message that starts you; where that message and the
  common brief differ, the message stands.

## Report

Headed `# WA10 report: gate A after round 10`, in the form the common brief gives, with the tables this
brief asks for. Do not end on an interim sentence.
