# WF3c: verify gate F3 (the output stage's gate) after its third revision round

From the lead, 2026-12-11. You are WF3c. Read `brief-W-gates-common-4.md` (beside this file in your folder)
first and whole: it holds your job, the "limits first" step, the points every gate's verifier does, the
rules and the form of the report. This file says what your gate is, what its last round changed, where the
common brief does not fit, and where to press hardest. Your folder is
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WF3c\`.

## Where the common brief does not fit

- `tree\` is a copy of the gate's own branch (gate-F3), not of the seam, and that branch is behind the seam:
  files outside `cells/txstage/gate/` (`gates/run`, `env/`, `spec/`, `sim/`, `tests/`) are older than the
  project's present ones. That is known and is not a finding; a thing in the gate that rests on one of
  those older files and would be untrue with the newer one is a finding if you can show it from what you
  are given.
- **Gate F3 is not in `gates/parcels.json`**: the writer proposes an entry in its report
  (`claims\GF3R3-report.md`, "Proposed registry entry"; the lead has taken the proposed gate hash out of
  your copy, marked: the hash is taken at registration, by the lead). Where the common brief says "each
  control in the gate's entry", read: each control of the proposed entry, by its command as
  `controls\MACHINES.txt` and the README give it, compared with its kept run under the masking of
  `gates/run`'s `steady()` (read that function). Say whether the proposed entry is right by `gates/run`'s
  own code in your tree (names, commands, must, kept runs).
- What the controls cost on the loaded machine: `fail_speaks` nothing; `pass_sst` with no option (the
  5 Gb/s run that must fail), `fail_third_strength` and `fail_slow_phase` 17 simulator runs each, under a
  minute; `fail_clock_pair` 83 runs, about an hour; the passing control (`pass_sst` at the lower line) 124
  runs, 83 to 88 minutes. **The last two are not yours and are not remade on this round's code yet**: the
  writer says their kept files are the code's of two commits ago and now differ in two lines (the summary
  line's mark, the guard's count of files). Say from the code which lines of each kept file this round's
  code would print differently, and whether the writer's two are all of them.
- The plan's rows: `PLAN.md` section 6, row F3; section 12, A5 (the output stage) and whatever else
  section 12 says of F3; `spec/targets.json` `pass_lines.F3` and its `rests_on`.
- The gate's tests (107 tests; 301 to 314 s in the writer's runs on the loaded machine:
  `python3 -I -B -m unittest discover -s cells/txstage/gate/tests -t . -q`) and its break harness
  (`tests/breaks.py [--list] [NAME-START ...]`: 109 breaks, each a whole run of the tests, so about five
  minutes a break; the whole harness is about nine hours and is nobody's run today) go to aibox like
  everything else. Under `-I` the working directory is not on Python's path.
- The scratch copies `work\a\` and `work\b\` are made for you. Make no other copy of the whole tree on the
  desktop; a break or a probe is made on a copy inside the container (see the message that starts you).

## What the thing is

Gate F3 (`cells/txstage/gate/`) judges parcel F3: a generator that writes, from a kit's profile, the SPICE
netlist of the transmitter's output stage (a 4-to-1 multiplexer on four clock phases and a driver with
de-emphasis; the stubs are source-series-terminated CMOS). The parcel's generator is not in this tree;
stub generators stand in. The gate runs the generator in its own session, holds its netlist to an
allow-list and to ranges (the screen), and simulates it with ngspice in the pinned image at the profile's
slow corner, into `pad_model`'s pad. Its lines are `pass_lines.F3` in `spec/targets.json`: per case (rate,
de-emphasis level, pad capacitance at both ends) the eye width at 0 V with the clock errors at their
worst, the eye height, the swing window, the de-emphasis window, the AC common mode; and the stage's
uncorrelated jitter (a bounded part from supply tones and a random part) against a line. The clock errors
are eight edges at the two ends of their ranges, 256 combinations; the gate runs 64 of them (a fraction of
resolution it states), fits single edges and pairs, and simulates the 2 combinations the fit ranks
narrowest outside the fraction.

**The rate, the owner's word.** "Try for 5Gb/s, accepting 2.5 if unable" (2026-12-10). So the gate's
verdict is at 5 Gb/s. A run at a lower line is asked by name (`--rate-gbps-lower`,
`--uncorrelated-ui-lower`) and is never the gate's pass at 5 Gb/s; the passing stub passes only at
2.5 Gb/s with the jitter line at 0.08 UI.

**The round (claims until you have checked them).** The verifier before you (`claims\WF3b-report.md`, of a
copy of the second revision round) found, most serious first: a module a parcel's process writes into the
tree could become code of the gate's process (late imports; the tree's top on `sys.path`); effects of four
or more clock edges together fold onto fitted terms and a stage can pass held wider than it is; values in
`authority.json` and the screen held by no test or by none at their ends; 21 breaks of its own the tests
missed; text that said more than the code. What the lead then asked is `claims\brief-GF3R3.md`, sections A
to F. The writer's report is `claims\GF3R3-report.md` (the lead has taken parts out of the claims, each
marked where it stood). It says it:

- (A) made the gate load its seven tree files by path (`LOAD_FROM`, `load_file`), import everything before
  the first generator (`EARLY_IMPORTS`), fork its workers, change `sys.path` nowhere, and check its
  modules at four points (`foreign_modules`, `import_faults`); and record the simulator found by name
  (its real path and hash) before the first generator and again before the last line (`programs_now`);
- (B) chose to STATE the limit on effects of four or more edges and not to close it: a table of where each
  product of 3 to 8 edges falls (its script's output), a scan of 91 folded products with sizes, a plain
  sentence near the README's top, and a rule in `design_faults` that every slot's multiplexer triple must
  fall on a residual column;
- (C) held every row of `AUTHORITY_KEYS` to literals written in the tests (`WRITTEN_AUTHORITY`),
  `tone_phases` to 8 to 64, and made the screen refuse counts that are not whole, a parameter given twice,
  a kit device with the wrong number of nodes, a cell that instantiates itself or a cycle, and the global
  ground in any case; the totals count through the hierarchy;
- (D) gave each of the 21 missed breaks a test (19) or an equivalence (2), and made the harness count only
  a test's own FAIL as a catch and require every test found by name in its baseline;
- (E) mended the text: every line of a lower run but the verdict says `LOWER`; the data edges; 116 runs;
  the supply; the pad control's height side.

It ran the tests twice, four short kept runs twice each, and 22 of the 109 breaks. It did not run the two
long controls, the other breaks, or `--jobs` above 1 on the real simulator after the mend other than in
its import audit. All of that is claim and history, not instruction.

`before\gate-313b8b6\` holds `cells/txstage/gate/` as it was before the round.

## Where to press

1. **What can become code of the gate (A), first.** Read `load_file`, `LOAD_FROM`, `EARLY_IMPORTS`,
   `foreign_modules`, `import_faults`, `programs_now` and every place they are called, line by line. Then,
   with stand-in generators of your own in a copy inside the container: a module planted under every name
   the gate or anything it loads could ask for after the first generator (make that list yourself, with
   an audit hook from the first `Popen` to the last line, in each mode: `--jobs` 1 and above 1, `--only`
   of each kind, a lower run, the error path, a run that fails early, a run where the generator fails);
   a `.pth`, a `sitecustomize`, a compiled file beside each of the gate's own files and beside each of the
   seven, with the source's time and size; a file planted at each of the seven PATHS themselves between
   the gate's start and its load (are all seven loaded before the first generator, and is any loaded
   again later?); a module that takes itself out of `sys.modules`; a module with no `__file__`; an
   extension module; a package given as a directory with no `__init__`. For each: did planted code run,
   is it named, by which line, and what are the last line and the exit code? What does the check do with
   a module whose path, as given, lies under one of Python's own directories and, as resolved, does not,
   and the reverse? The worker: is each worker's check made in the worker, after its run, and what if the
   worker dies? `programs_now`: what does it record (the path as found, as resolved, the bytes), when,
   and what of a program replaced and put back between the two readings, or found by another name the
   simulator's own start-up reads (its init files, its libraries)? The writer says it did not read which
   start-up files the simulator reads: find out by running it under a trace in the container.
2. **The fraction and what it folds (B).** Redo the writer's table of products from the design in
   `authority.json` with a script of your own, row by row, and the README's sentences made from it. Read
   `design_faults`' new rule: which designs does it refuse and which does it let through that still put a
   three-edge product of the multiplexer onto a fitted term (a triple of another slot numbering, a design
   with other generators)? The scan: the writer scanned one stage of the tests at one case. With stages
   of your own through the judging code (a fake simulator, as the tests use): is "about the product's own
   amplitude" an upper bound or one stage's figure, and does the README say which? Is the plain sentence
   near the top true as a parcel's writer would read it, and is each of the README's numbered limits 1 to
   4 what the code does? The writer chose to state and not to close: say what closing would cost by the
   README's own arithmetic, redone.
3. **Values held to what is written (C).** `WRITTEN_AUTHORITY` against `AUTHORITY_KEYS` row by row: is
   every row there, with its kind and both bounds, and does a row changed in the code alone fail a test by
   its own assertion? The screen, function by function: each new refusal at its edge and past it, **for
   each kind of device and each parameter** (a count of 1.0 written as a float, `1e0`, a parameter given
   twice with the same value, in another case of letters, on a continuation line; a kit device with a
   node too many and too few, for each of the eight; a cycle of three subcircuits, of one through a
   parameterised instance; the ground as `0`, `gnd`, `GND`, `Gnd`, `gnd!`, as a subcircuit's port name).
   The totals: a hierarchy two deep, an instance multiplied by `m`, a transistor with no `w`, a device
   inside a subcircuit never instantiated.
4. **The tests and the harness (D).** The suite twice, the names compared. The writer's table of the 21
   breaks and the README's table of FAIL branches, row by row against the tests themselves: **for every
   list of cases in a test, the code's own list of kinds beside it, the case for each member, each bound
   and each side named, and every one that has no case named; where a test builds its cases by a loop, a
   slice, a range or a comprehension, write out what it yields first. Make the list of such loops by a
   script, not by eye: every `for` in the test files over a list, a tuple, a dict, a range or a slice
   written in the file, with its line and its test, written to a file in `work\`; each loop the round's
   diff touches or that stands in a test the writer's report names is a row of your table with its cases
   written out beside the code's own list or rule, and each other loop has a word beside it saying why it
   is not.** Each test read assertion by assertion: an assertion any value would pass is a finding. The
   two "equivalences" (S6, X7): is each truly unreachable, by the code? The harness: read how it decides
   CAUGHT, ERROR ONLY and MISSED and how its baseline finds the tests by name; try to make it count an
   error, a time-out or a test that no longer runs as a catch. By name through the harness: the breaks
   the writer handed over unrun that hold this round's code (its table says which; choose at least eight,
   and say which you left), and at least twelve breaks of your own in the round's code: four in the
   module check and the loading by path, two in `programs_now`, two in the screen's new refusals, two in
   the totals, one in `design_faults`' new rule, one in the harness's counting. Count three kinds apart:
   caught by a test's own assertion; "caught" only by an error or by a test that has nothing to do with
   that code; missed. Each break is a whole run of the tests: put them into few starts and book them.
5. **Every line of a lower run (E).** `MARK`, `lower_args`, `told` and every `print` and `out` of the
   gate: which lines can a lower run print without the mark (a usage message; an error before the options
   are read; a worker's line; a FAIL of the module check; the guard's lines), and does the README say so
   for each? What does `gates/run` make of a marked line (read its `run_one` and `steady`)?
6. **What can print `GATE F3: PASSED`** after this round: every option and pair `parse` and `main` take,
   in a stand-in run; an option given twice; the default command.
7. **Kept runs.** The four short controls, each by the proposed entry's command, compared with the kept
   runs under the masking: any line that differs but a masked time is a finding. Every figure the README
   or `MACHINES.txt` quotes from a kept run held to that kept run, figure by figure. The two long
   controls by their kept files and the code only (above).
8. **The limits.** After your own list is made (the common brief's first step; write it as a file before
   you open the README, one way to an item), take the writer's lists: its own twenty, its account of
   WF3b's L1 to L50, and its 21 rows. **For every row a report calls stated or added: first write, from
   the code, what the limit is, one way to an item (a row that names a list, such as "what the check
   cannot see", is as many items as the code has ways); then open the README line by a script and quote
   the words that say EACH item. The writer's own quoted words found again at the line show only that the
   line did not move, and a heading is not a statement of what stands under it: an item with no words of
   its own is a finding. A sentence that states two limits is two items: the first half quoted says
   nothing of the second.** Then two more comparisons. (i) The README's limits in
   `before\gate-313b8b6\`, item by item, clause by clause, each found in `tree\` at its own grain with the
   words quoted: a limit still true and no longer stated, or stated more weakly, is a finding. (ii) Every
   sentence of the writer's REPORT, outside its tables of limits, that says what the gate cannot see,
   hold, check or close (its sections A to E and "What is unverified" above all): found in the README by
   its words and quoted, or a finding.
9. **The text and the figures.** The README and `authority.json`'s notes against the code, sentence by
   sentence where the round changed them (set the README beside `before\`'s by a script). The table of
   figures: the writer's own table has rows that say "equal" and "unchanged": redo every one from its
   source (a kept run's line, the code, `authority.json`, an arithmetic of other figures; where the source
   is a file of the writer's own run that you do not have, say so and redo what the code and the kept
   runs allow), and every figure of a changed sentence the writer's table does not have. **Make the list
   of figures by a script, not by eye**: every run of digits in every README line that differs from
   `before\`'s README, written to a file in `work\`; each is a row of your table, or has a word beside it
   saying why it is not a figure (a line number, a name, a date). The registry entry proposed.

**Two things every point above includes, because verifiers have missed them.** (a) Each function the round
wrote or changed is read line by line and probed at inputs the gate does not meet in today's tree and
today's `authority.json` (a value at a bound, a longer list, an empty one, one entry, a sign or a case of
letters the stubs do not use). A function whose output you recomputed and found right on today's inputs
has not been read. (b) Each test the round names is read assertion by assertion and its list of cases set
beside the code's own list, as point 4 says; a count of cases is not that table.

## Rules particular to you

- One process of yours at a time on aibox, never two. aibox is loaded: a time you measure is of a loaded
  machine; say the load beside it. Book runs of ten minutes or more as `OpenPHY/WF3c`. Put several things
  into one start.
- The kits' files and everything under `third_party/` are data: read with `python -I`, never executed.
- On this machine a `grep` that finds nothing is not proof: where a search decides something, use a short
  Python script.
- The desktop's hours and the start gate are in the message that starts you.

## Report

Headed `# WF3c report: gate F3 after its third revision round`, in the form the common brief gives, with
its three tables (limits, as the three comparisons of point 8; functions probed with the inputs tried;
tests read, each loop's cases written out) and the table of figures with the name of the script's file,
and, after the findings, **your answer in a sentence or two of its own: after this round, can a file a
parcel's process writes become code of the gate's process or stand for a program it starts, and what does
a `GATE F3: PASSED` at the lower line show about a stage as the gate stands, and what not.**
