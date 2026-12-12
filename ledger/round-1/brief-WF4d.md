# WF4d: verify gate F4 (the rotator's gate) after its fourth revision round

From the lead, 2026-12-11. You are WF4d. Read `brief-W-gates-common-4.md` (beside this file in your folder)
first and whole: it holds your job, the "limits first" step, the points every gate's verifier does, the
rules and the form of the report. This file says what your gate is, what its last round changed, where the
common brief does not fit, and where to press hardest. Your folder is
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WF4d\`.

This is a narrow reading: the fourth revision round, and whatever of the gate that round touches or rests
on. The whole gate was read one round ago (`claims\WF4c-report.md`). You need not do again what that
report did where the round changed nothing; a fault you meet anywhere is still a finding.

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
- The gate's tests (the writer says 155; the README gives the command) and its break harness
  (`tests/breaks.py`, the writer says 115 breaks, with `--only N,M,...`; each break costs the tests it
  names, after a baseline) go to aibox like everything else. `fail_voice` takes seconds; `MACHINES.txt`
  gives the other two controls' times. **The whole harness (an hour or more) and the whole verdict run
  are the lead's. Do not start either.** `--long` is not yours.
- Under `-I` the working directory is not on Python's path, so `-m unittest tests.x` cannot import; use the
  commands the README gives.
- The scratch copies `work\a\` and `work\b\` are made for you. Make no other copy of the whole tree on the
  desktop; a break or a probe is made on a copy inside the container (see the message that starts you).

## What the thing is

Gate F4 (`cells/rotator/gate/`) judges parcel F4: a generator that writes, from a kit's profile, the SPICE
netlist of the phase rotator (eight input phases, an 8-bit code, eight output phases) and of the lane
dividers (D = 1, 2, 4) with their reset. The parcel's generator is not in this tree; stubs stand in. The
gate runs the generator as its own process, holds its netlist to an allow-list (`deck.py`), and simulates
it with ngspice in the pinned image at the profile's slow corner. Its lines are `pass_lines.F4`: 1a to 1c
the steps, 2a and 2b runts, 3a and 3b phase spacing without and with mismatch, 4a and 4b the dividers'
reset and two lanes; 0a, 0b and 0d hold the generator's files, that its sizes change with the profile, and
that the kit's files are as they were.

**The round (claims until you have checked them).** The verifier before you (`claims\WF4c-report.md`, of a
copy of the third revision round) found: a start of the gate without Python's isolated flag lets a module
from a path of the caller's become the gate's code; the simulator's place was asked in one piece and PATH's
narrowing was held by no test; breaks of its own that the tests let through; 0b's members; pairs of
choices used together and held by no rule; sentences and figures. What the lead then asked is
`claims\brief-GF4R4.md`, sections A to G. The writer's report is `claims\GF4R4-report.md` (the lead has
taken its last section, addressed to the lead alone, out of your copy, marked). It says it has:

- (A) made the gate refuse, as its first act, a start that is not isolated (`sys.flags.isolated`), with a
  FAIL of 0a and the last line `GATE F4: NOT PASSED`; listed every Python child the gate and its tests
  start with its flags; and stated what the flag cannot refuse;
- (B) asked the simulator's place part by part (`simulator_dir`: the file, the file a link leads to, the
  directory holding it as resolved and as found, every directory above up to the root; a pass for what
  the gate's user can write and a pass for what it owns), with a test for each case and for the
  narrowing of PATH after the generator (`narrow_path`); an entry of PATH that does not exist and could
  be made is stated, not refused;
- (C) given each of WF4c's breaks that went through a case and a break of the harness; made the path
  refusal take a relative zip file; made the harness run its own `run_named.py`;
- (D) made 0b count a changed model, a transistor added or removed, and two swapped; refused a
  subcircuit named like a kit model at its definition; held a value that is not a number through the gate;
- (E) held twelve pairs of choices and one rule among three (`PAIR_RULES` and what stands beside it),
  each with cases at its edge and a hair past each key; named six pairs it leaves open in the README;
  and listed every `raise` a choice can reach;
- (F) given sentences of their own to what `--long`, a zombie, the `.spiceinit` copies and the lanes'
  length do not show, and redone figures;
- (G) run the tests twice (155), 35 breaks it added or touched, and the three failing controls twice.

It says it did not run the whole harness, the verdict run, `--long` under planting or with the new rules,
or any of the six open pairs, and that the ownership pass of the simulator's place has no case of its
own. All of that is claim and history, not instruction.

`before\gate-c3d78cf\` holds `cells/rotator/gate/` as it was before the round.

## Where to press

1. **A start that is not isolated (A), first.** Read the head of `check.py` line by line up to the first
   import that is read from a file: is anything read from a file, or run, before the check? Then, inside
   the container, starts of your own: every flag and environment variable that changes where Python
   reads code from or what it runs at start-up, each alone and with `-I` (make the list yourself from
   Python's own `--help` and `--help-env` in the image, and say which you tried and which not); the gate
   reached other than as the script (`-m`, `-c` with `runpy` or `exec`, imported and `main` called):
   which of these the check refuses, which it lets through, what the last line and the exit code are,
   and whether the README says so for each. The writer's table of Python children: redo it by a script
   of your own over every file under the gate (every `Popen`, `run`, `check_output`, `call`, `exec*`,
   `spawn*`, `os.system`), and set yours beside it row by row; a child started without `-I -B` that the
   table does not have is a finding.
2. **The simulator's place and the narrowing (B).** `simulator_dir` and `narrow_path` line by line, then
   probes inside the container with a stand-in simulator of your own on a PATH of your own, at inputs the
   writer's cases do not have (make the table of its cases first, beside the code's own list of places
   and passes: file, link's end, holding directory as resolved and as found, each directory above; the
   writable pass and the owned pass): a chain of links; a link whose end is a link; a place owned by the
   user and not writable; a place writable through a group; a sticky directory; a PATH with an empty
   entry, a relative entry, no PATH at all; the same name earlier on PATH as a directory or a file that
   cannot be run; a place that changes between the question and the start. For each: refused or taken,
   which words name which place, the last line and exit code. Then the narrowing: after it, what does
   the gate start by name, with which environment (does every start pass the narrowed PATH, or its own),
   and does the simulator itself start or read anything found through PATH or a variable the generator
   could have set? Show by a run whether a `ngspice` the generator leaves anywhere is started.
3. **0b and the deck (D).** `sizes_of`, `sizes_changed` and the refusal of a subcircuit named like a kit
   model, line by line: the least change of the generator's output that passes 0b and the greatest that
   fails it, by the code, against the README's sentence; names at the rule's edge in every spelling the
   deck's reader would take (make the list from the code).
4. **Choices (E).** By calling `read_choices` (and whatever else holds a rule): each of the twelve pairs
   and the rule of three at its edge and a hair to each side **of each key**; make the list of pairs the
   gate uses together yourself, from every place in `check.py`, `deck.py`, `measure.py` and `wave.py`
   where two choices meet in one expression, and set it beside the twelve and the six the README names
   as open: a pair in neither list is a finding. The writer's list of `raise`s: redo it by a script; one
   a choice can reach that ends in a traceback, or in a line that is not a `Stop:` or a FAIL naming the
   key, is a finding.
5. **The tests and the harness (C, and all of the above).** The tests twice, the names compared. The
   writer's tables (C's breaks; E's pairs with their cases; B.1's cases), row by row against the tests
   themselves: **for every list of cases in a test, the code's own list or rule beside it, the case for
   each member, each bound and each side named, and every one that has no case named; where a test builds
   its cases by a loop, a slice, a range or a comprehension, write out what it yields first. Make the
   list of such loops by a script, not by eye: every `for` in the test files over a list, a tuple, a
   dict, a range or a slice written in the file, with its line and its test, written to a file in
   `work\`; each loop the round's diff touches or that stands in a test the writer's report names is a
   row of your table with its cases written out beside the code's own list or rule, and each other loop
   has a word beside it saying why it is not.** Each test read assertion by assertion: an assertion any
   value would pass is a finding. The round's breaks (62 and 84 to 114) by `--only`, in few starts; then
   at least fourteen breaks of your own in the round's code (three in the isolated-start check and the
   path refusal, three in `simulator_dir`, two in `narrow_path` and its call, two in `sizes_of` and
   `sizes_changed`, three in the pairs and the rule of three, one in `run_named.py` or `breaks.py`'s
   counting), each applied alone inside the container, counted in three kinds: caught by a test's own
   assertion; "caught" only by an error or a vanished name; missed. Read how `breaks.py` decides each
   kind, and try to make it count an error or a test that no longer runs as a catch.
6. **What can print `GATE F4: PASSED`** after this round: every option and pair `main` takes, in a
   stand-in run with a fake simulator as the tests use; a part run; an option given twice.
7. **Kept runs.** `fail_voice` and one of the other two controls at least, each by its command against
   its kept run under `steady()`: any line that differs but a masked time is a finding. Every figure the
   README or `MACHINES.txt` quotes from a kept run, held to that kept run.
8. **The limits.** After your own list is made (the common brief's first step; write it as a file before
   you open the README, one way to an item), take the writer's two tables (its own L1 to L23 and WF4c's
   items 1 to 43). **For every row a report calls stated or mended: first write, from the code, what the
   limit is, one way to an item (a row that names a list, such as "what the flag cannot refuse" or "what
   it does not plant or run", is as many items as the code has ways); then open the README line by a
   script and quote the words that say EACH item. The writer's own quoted words found again at the line
   show only that the line did not move, and a heading is not a statement of what stands under it: an
   item with no words of its own is a finding. A sentence that states two limits is two items: the first
   half quoted says nothing of the second.** Then two more comparisons. (i) The README's limits in
   `before\gate-c3d78cf\`, item by item, clause by clause, each found in `tree\` at its own grain with
   the words quoted: a limit still true and no longer stated, or stated more weakly, is a finding. (ii)
   Every sentence of the writer's REPORT, outside its tables of limits, that says what the gate cannot
   see, hold, check or refuse (its sections A to F, "Where the brief did not fit the code" and
   "Unverified" above all): found in the README by its words and quoted, or a finding.
9. **The text and the figures.** The README and `authority.json`'s notes against the code, sentence by
   sentence where the round changed them (set the README beside `before\`'s by a script). The table of
   figures: redo every row of the writer's table from its source (the code, a kept run's line,
   `MACHINES.txt`, an arithmetic of other figures; where the source is a file of the writer's own run
   that you do not have, say so and redo what the tree allows), and every figure of a changed sentence
   the writer's table does not have. **Make the list of figures by a script, not by eye**: every run of
   digits in every README line that differs from `before\`'s README, written to a file in `work\`; each
   is a row of your table, or has a word beside it saying why it is not a figure (a line number, a name,
   a date).

**Two things every point above includes, because verifiers have missed them.** (a) Each function the round
wrote or changed is read line by line and probed at inputs the gate does not meet in today's stubs, tests
and `authority.json` (a value at a bound, a hair inside and outside each side, an empty list, one entry,
several where the stubs have one). A function whose output you recomputed and found right on today's
inputs has not been read. (b) Each test the round names is read assertion by assertion and its list of
cases set beside the code's own list, as point 5 says; a count of cases is not that table.

## Rules particular to you

- One process of yours at a time on aibox, never two. aibox is loaded: a time you measure is of a loaded
  machine; say the load beside it. Book runs of ten minutes or more as `OpenPHY/WF4d` and release each
  booking the moment its run has ended. Put many things into one start: three or four batched runs.
- The kits' files and everything under `third_party/` are data: read with `python -I`, never executed.
- On this machine a `grep` that finds nothing is not proof: where a search decides something, use a short
  Python script.
- The desktop's rules and the start gate are in the message that starts you; where that message and the
  common brief differ on how a run is started, the message stands.

## Report

Headed `# WF4d report: gate F4 after its fourth revision round`, in the form the common brief gives, with
its three tables (limits, as the three comparisons of point 8; functions probed with the inputs tried;
tests read, each loop's cases written out), the table of figures with the name of the script's file, the
table of Python children of point 1 and the table of pairs of point 4, and, after the findings, **your
answer in a sentence or two of its own: after this round, can a parcel's generator, or a caller's
environment, get code of its own run in the gate's process or started by the gate as its simulator, and
what did you try that the gate refused.**
