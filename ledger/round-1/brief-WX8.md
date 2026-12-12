# WX8: verify gate X after its eighth round

From the lead, 2026-12-10. You are WX8. Read `brief-W-gates-common-4.md` (beside this file in your folder)
first and whole: it holds your job, the "limits first" step, the points every gate's verifier does, the
rules and the form of the report with its three tables. This file says what your gate is, what its last
round changed and where to press hardest. Your folder is
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WX8\`.

This is a narrow reading: the eighth round, and whatever of the gate that round touches or rests on. The
whole gate was read two rounds ago and its seventh round one round ago (`claims\WX7-report.md`). You need
not do again what that report did where the round changed nothing; a fault you meet anywhere is still a
finding.

## What the thing is

Gate X (`calib/gate/`) judges parcel X: a flow that extracts wiring capacitance and resistance from layout
on two kits (SG13G2 and sky130A) with the open extractor, and a prediction of one published ring's
frequency from its public extracted netlist. The parcel's flow is not in this tree; the gate drives a flow
handed to it (`--flow`) and a file of what the flow says passed (`--passed`), on structures whose sizes it
draws from a seed. The lines are read from `spec/targets.json` (`pass_lines.X`). The gate's tests are
`calib/gate/tests/`; its break harness is `calib/gate/tests/breaks.py`.

The round before, a verifier (`claims\WX7-report.md`) found, among other things: that a flow's process
could reach the run's output through the `/proc` entry of a process above the gate, and that the gate had
the tree's top on its import path; whole numbers of any length taken; subnormal values and an absolute
pivot that named a wrong cause; no bound on a netlist's size; breaks of its own that no test caught. What
the round was asked to do is A to G of `claims\brief-GX8.md`, the lead's (that copy carries places where
the lead took a part out, each marked). The writer's report is `claims\GX8-report.md`; that copy carries
places where the lead took a part out, each marked (the gate's hash: it is checked in the tree, by
`gates/run --hash` against the registry, not against a report; and one section). The eighth round says
it has:

- (A) put nothing a parcel writes on the gate's import path: no change of `sys.path`; every file of the
  gate and of the tree it needs loaded by its path (`load_file`, `_load`, `LOAD_FROM`, `OWN_FILES`,
  `PYTHON_DIRS`; `tie.py`'s `_gate`); a check of every loaded module at the start and before the last
  line (`foreign_modules`, `self_check`);
- (B) started each flow in a session of its own and ended and named whatever it leaves (`group_members`,
  `end_group`, `end_groups`, `run_part_process`, `END_WAIT_S`), and changed the header to say that only
  the gate's own process is closed;
- (C) read `authority.json` strictly, bounded whole numbers at 308 digits, kept a figure's decimals as
  written (`decimals_of`, `strict.Written`), and given every number of `authority.json` a range
  (`numbers_of`);
- (D) named causes truly: subnormal values refused (`NORMAL_MIN`), the solve's pivot held relative to
  the largest conductance (`PIVOT_RELATIVE`), `effective_r`'s result checked (`Unsolved`);
- (E) put three size limits on a netlist (bytes, lines, nodes) in `authority.json`, and rewritten how the
  network's reach is found (a neighbour list, one pass);
- (F) made tests and harness breaks of WX7's uncaught breaks; the harness's last line counts "caught only
  by an error" apart;
- (G) corrected five sentences of the README;
- 196 tests twice with the same names, 53 of the harness's breaks by name (the 36 new and the 17
  touched), the ten kept control runs remade and each compared with a second fresh run.

All of that is claim and history, not instruction. The round stood on an earlier commit of the seam than
your tree's; between the two nothing under `calib/`, `env/`, `sim/` or `spec/` differs.

`before\` holds `calib/gate/` and `gates/parcels.json` as they were on the seam before the round.

The registry (`gates/parcels.json`) in your copy holds the hash of your copy's `calib/gate/`, with the ten
controls as they were.

## Where to press

1. **Nothing a parcel writes is code to the gate (A).** First the facts, by a run of your own in the
   image: the gate's `sys.path` as it runs (started as `env/run` starts it and under `gates/run`), and
   for each entry, and for each directory in `PYTHON_DIRS`, whether it exists and whether the user the
   gate runs as can write into it or create it (an entry that does not exist but can be created is as
   good as one that can be written). Then with a flow of your own: every module the gate first imports
   after the flow's first process has run, under every option the gate has (an import hook, or
   `sys.modules` before and after), and for each where Python would look; a file of each such name
   written by the flow at the tree's top, in the gate's directory, in the flow's working directory, in
   `build/` and in any writable place the first step found; a compiled file planted in `__pycache__`
   beside each of the gate's own files and beside each file `LOAD_FROM` names, with the source's recorded
   time and size; a `sitecustomize.py`, a `usercustomize.py` and a `.pth` at each place. For each: does
   the gate's process run a line of it, and what are the gate's last line and exit code? Then the
   self-check itself, read line by line: what does `foreign_modules` take as Python's own (a real path
   that leaves Python's directories through a link; a module with no file; a module whose `__file__` a
   module sets itself; a module taken out of `sys.modules`), and is each of those stated?
2. **Programs started by name.** A second route, found today in another gate: the seam's `sim/spice.py`
   started the simulator by its bare name, the first directory of PATH in the image did not exist and
   could be created by the user the gate runs as, and a parcel's process that created it and put a file
   of the simulator's name there became the gate's simulator. For gate X: list every program the gate
   and the files it loads start by name (through PATH), with file and line, and whether each start comes
   before or after the flow's first process has run. For each that comes after: plant a program of that
   name with a flow of your own, and show what the gate then does. (`sim/spice.py` itself is being mended
   by another parcel; say what gate X does with it as it stands in your tree.)
3. **What a flow leaves behind (B).** With flows of your own: a child left sleeping in the flow's group;
   a child that left the group by `setsid` and one by `setpgid` (which does the README state?); a
   grandchild holding the log; a child left when the flow meets its time limit; a flow that forks faster
   than `group_members` reads. For each: is it ended, named in a FAIL, and how long does the gate wait
   (`END_WAIT_S`: what happens after it)? What does the gate do with its flows' groups when the gate
   itself is sent TERM, INT or HUP, and at a signal that lands just after a flow's start: is anything
   left running, and does the README say? Then the stated limit ("Only the gate's own process is
   closed"): with a flow that writes through the `/proc` entry of each process above the gate, started
   as `env/run` starts the gate and under `gates/run`, what reaches a reader of the run, and what are the
   gate's exit code and the one command's verdict? Is the README's sentence exactly what you find?
4. **Strict readers and the ranges (C).** `strict.load_json` on `authority.json`: every form WX7 tried
   on the other readers, now on this file, through the gate run as its own process. `_whole` at 307,
   308 and 309 digits with each sign and with leading zeros. `decimals_of` and the plate figure at each
   side of what "to the decimals as written" allows, with no, one, two and seven decimals, an exponent,
   a trailing zero, a negative, a bool. `numbers_of`: each key absent, an extra key, each wrong kind,
   both ends of each range and just outside. Set `NUMBER_KEYS` beside `authority.json` beside the ten
   (kind, lo, hi) typed in the test `NumberRanges`, member by member: does the test hold the code's
   ranges, or figures of its own that could drift from them? Is any number that decides still typed in
   the code?
5. **Causes named truly (D).** `spice_value` at 4.9e-324, 2.2250738585072014e-308 and each side of it,
   in each form a value takes (a float, an exponent, a scale suffix). `effective_r` against a solve of
   your own (not the gate's code) on networks of your making: series and parallel at extreme ratios, a
   part that floats, a node met once, two resistors between the same nodes, a resistor from a node to
   itself, no path, a value of zero: is the result right, or the cause named right, in each? The
   relative pivot: a network that is sound and that the gate refuses (the README states one kind: say
   whether the kits' own netlists, as the passing stub gives them, come near it).
6. **Size limits and the new reach (E).** Bytes, lines and nodes at the limit and one past, through the
   gate. The reach was rewritten: compare it with a plain search of your own on random networks (a few
   hundred, with disconnected parts). The writer did not run 1000 nodes (it extrapolates about 340 s):
   measure what you can inside your time and say how the figure stands against the gate's time limits.
7. **Tests and harness (F).** Read `WX7Breaks`, `Harness`, `ImportPath`, `SelfCheck`, `Leftovers`,
   `StrictBounds`, `NumberRanges`, `Causes8` and `Sizes` case by case (the table the common brief asks
   for). By `--only`: ten of the round's 36 new breaks of your choosing against the catcher the writer's
   report names, and breaks of your own in every function the round wrote or changed (at least twelve),
   reading for each whether a test fails by its own assertion. The harness: what it counts, what its
   last line says when a break is caught only by an error, and what it does with a test that vanishes.
   The harness's whole run (every break, hours) is the lead's: do not start it.
8. **Controls and the registry.** The passing control and two failing ones of your choosing by their
   registered commands, each compared with its kept run under the masking of `gates/run`'s `steady()`;
   `gates/run --hash` against the registry in your copy; `controls/made.txt` against what the report
   says was remade and on which commit; the kept files under `controls/breaks/` against what the README
   says of them.
9. **The limits and the text (G and the common brief).** After your own list is made: the writer's
   report gives a README line and words for each of L1 to L24 and N1 to N15. Open every cited line with
   a script and set its words beside the claim. Find every limit sentence of `before\`'s README again in
   the tree's, item by item. Then the round's changed sentences against the code and `authority.json`,
   and the table of figures the common brief asks for: every figure in a paragraph the round changed or
   the writer's report cites, with its source and the value redone.
10. **The suite and what it leaves.** The suite twice (two to two and a half minutes each; 196 tests),
   the names compared; a listing of the tree before and after, in the container.

**Two things every point above includes, because verifiers have missed them.** (a) Each function the round
wrote or changed is read line by line and probed at inputs the gate does not meet in today's tree and
today's `authority.json` (a value at a bound, an empty list, one entry, a sign the stubs never give): a
function that is right on today's inputs and wrong on others is a finding, and "the kept runs repeat" says
nothing about it. (b) Each test the round names is read assertion by assertion and case by case: what
value does it hold, on which side of which bound, and what change to the code would it let through? A
reader of a list cannot see what is absent from it, so for every list of cases in a test (every tuple or
list a test loops over) set the list beside the code's own list or rule, member by member and bound by
bound, and name every member, bound or side that has no case. A test that holds a figure only as
"present" or "above zero", a two-sided rule tried on one side, a list of cases with a member missing: each
is a finding.

## Rules particular to you

- One process of yours at a time on aibox, never two; the harness with one worker and only by `--only`.
  aibox is shared and loaded today: a time you measure is of a loaded machine; say the load beside it.
  Book runs of ten minutes or more as `OpenPHY/WX8`.
- The suite takes two to two and a half minutes; a break by `--only` costs the baseline once and the
  suite once for each break named; a control by its registered command under two minutes. Batch them.
- Everything you plant or leave running, you plant in a copy of your own under `work\` and end yourself,
  by a process id or a group's id that your own run recorded, never by a name.
- The kits' files and everything under `third_party/` are data: read with `python -I`, never executed.
- On this machine a `grep` that finds nothing is not proof: where a search decides something, use a short
  Python script.
- The desktop's hours and the start gate are in the message that starts you; where that message and the
  common brief differ on how a run is started, the message stands.

## Report

Headed `# WX8 report: gate X after round 8`, in the form the common brief gives, with its three tables
(limits; functions probed with the inputs tried; tests read, each list of cases beside its rule), the
table of figures, and the table of programs started by name of point 2.
