# WD9: verify gate D after its ninth round

From the lead, 2026-12-10. You are WD9. Read `brief-W-gates-common-3.md` (beside this file in your folder)
first and whole: it holds your job, the "limits first" step, the points every gate's verifier does, the
rules and the form of the report. This file says what your gate is, what its last round changed and where
to press hardest. Your folder is
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WD9\`.

This is a narrow reading: the ninth round, and whatever of the gate that round touches or rests on. The
round before was read by a verifier (`claims\WD8-report.md`). You need not do again what that report did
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

`tree\` is a copy of the gate's branch with the project's seam merged in (the lead's merge; it touches no
file under `rtl/gate/`). `before\` holds `rtl/gate/` and `gates/parcels.json` as they were before the
round. What the round was asked is sections A to G of `claims\brief-GD9.md`; the writer's report is
`claims\GD9-report.md` (the lead has taken the gate's hash and the last section, addressed to the lead
alone, out of your copy, each marked: the hash is checked in the tree by `gates/run --hash` against the
registry, not against a report). The round says it has:

- **A** made nothing the gate starts outlive it: every tool (the version checks and `yosys-config` too)
  goes through `tool_run`, in a session of its own; at a limit, on any exception and when a tool ends, its
  whole group is killed (`end_group`); `run` catches SIGTERM, SIGINT and SIGHUP, ends every live group and
  exits 128 plus the signal; no limit on the whole run (counted: 117,600 s worst case, about 33 hours);
- **B** read the settings whole in `main` (`load_settings`: three limits, rule 10's edge, six ranges each
  with a reason), a bad setting ending in one FAIL line of check C2; the edge of rule 10 moved into
  `authority.json`; sixteen settings each held by a test to the figure its own reason gives;
- **C** rule 10 counting unknown digits by base (binary 1, octal 3, hex 4, decimal none), and a new rule
  12 that refuses every real literal, on a measured table (`tests/real_forms.py`,
  `controls/real_forms.txt`: 14 forms in 5 contexts) with a README table of what is and is not taken for
  a real;
- **D** round 8's code at its edges: each pass line one below and one above its range, `synced` judged
  over the whole run and refusing a cycle given twice or out of order (`judge_synced_stays`), rule 11
  over every module of a file, pass lines that are not an object; an x before `synced` rises failing L3;
- **E** a test that no module is imported after the gate's first process (an audit hook, with the tools
  faked), and a statement of what the parcel's sources can reach;
- **F** the text; **G** no kept run changed (two remade fresh and the same); 270 tests (1162 ids) twice,
  "179 of 179 breaks caught" in a run of 70 minutes with one worker (`controls/break_run.txt`).
It gives a table of limits with the README's line and words for each, a table of each test's cases beside
the code's rule, and a list of six things unverified. All of that is claim and history, not instruction.

The lead's part, which is also yours to check: the registry line for gate D in `gates/parcels.json` (the
hash `gates/run --hash` gives on your tree, and that the round adds or changes no control).

## Where to press

1. **Nothing outlives the gate (A).** Read `tool_run`, `end_group`, `end_all_groups`, `_on_signal` and
   `run`'s way out line by line. Then, in the container, with stand-in tools of your own (a script named as
   the tool is, by whatever way the tests fake a tool: read how): a tool that forks and its child ignores
   SIGTERM; a tool whose child leaves the group (stated?); a tool that ends at once leaving a child; a
   limit of 1 s; each of the three signals sent to the gate while a tool runs, and a signal sent between a
   tool's start and its group being recorded (the report says this is not tested: can you make it happen,
   and what is left running?); a second signal during the handler; SIGKILL to the gate (stated?). After
   each: is any process of any group left (read `/proc` by the PIDs you recorded, never by name), what is
   the gate's last line and exit code, and would `gates/run` in your tree read that ending as a FAIL of D?
   Does killing a group ever kill something that is not the tool's (a group id reused, the gate's own
   group, a group of 0 or 1)? Read `end_group` at those values.
2. **Settings read whole (B).** `load_settings` with each setting absent, null, zero, negative, a
   fraction, a string, `true`, a list, a huge number; `min` above `max`, equal; a reason blank or missing;
   a block absent; an unknown key beside the known ones: one FAIL line of C2 by name for each, never a
   traceback, and the gate's last line and exit. Is every number that decides a verdict now in
   `authority.json`, and does the code read it from there at the time it judges (not at import, not
   twice)? The test that holds sixteen settings "to the figure their reason gives": set its sixteen beside
   `authority.json`'s settings and reasons, one by one: which settings have a reason with a figure and no
   case, and what the test would let through.
3. **Rule 10 and rule 12 (C).** Rule 10's count of bits for a literal with unknown digits: every base,
   each of x, z and ?, upper and lower case, underscores, a size given and not, signed forms, at both
   sides of the edge (`max_bits`), by calling the scan yourself; set the code's table of bits a digit
   beside the README's sentence and the test's 44 cases. Rule 12: the README's table of what is taken for a
   real and what is not, row by row against the pattern (`LITERAL`'s `real` part) and against Verilog-2001's
   own forms (a fraction, an exponent with and without sign and fraction, underscores, a real inside a
   name, a string or a comment, a time literal, a range `[1.5:0]`, a hierarchical name `a.0`, a delay): a
   real the rule lets through, and a thing that is not a real that it refuses (a FAIL on a right parcel).
   The kept table `controls/real_forms.txt` made again by its script and compared.
4. **Round 8's code at its edges (D).** `check_pass_lines` and the ranges: each line at min-1, min, max,
   max+1 by your own call; `judge_synced_stays` with texts of your own (a fall at the last cycle, a cycle
   twice, out of order, missing, of another shape, an x before and after the rise); rule 11 with a second
   and third module in a file, a name in a comment, a string, an escaped identifier, another case. For
   each: the line printed. Set every row of the report's table "each test's cases beside the code's own
   list or rule" beside the test as you read it.
5. **What the parcel's sources can reach (E).** The import test: what its hook sees and what it cannot
   (the report says the tools are faked: what follows for imports made while a real tool runs?). The
   README's statement of what the sources can reach, sentence by sentence against the code. The probe the
   report describes (a long undeclared name): what a tool's message can put on the gate's lines, at the
   start of a line, and whether the cut at 700 characters can be passed.
6. **The tests, the counts and the harness.** The tests twice (seconds; the same 270 names both times) and
   `harness_tests.py`. The break run whole takes about 70 minutes with one worker and is NOT yours: read
   `controls/break_run.txt` and `tests/mutate.py` instead, and run by hand, in the container on a throwaway
   copy, at least twelve of the round's own breaks chosen by you across A to E and at least twelve breaks
   of your own in lines no break of the harness touches (three in the process-group code, three in
   `load_settings`, two in rule 10's count, two in rule 12, two in `judge_synced_stays` or rule 11),
   counted in three kinds: a test fails by its own assertion; a test only errors or times out; nothing
   fails. Read how `mutate.py` decides "caught" (the report says a subTest named by a process id once made
   every break look caught: can anything else?).
7. **Controls and the registry** (common point 4): `pass_stub` (about six minutes on the loaded machine)
   and two failing stubs of your choice by their registered commands, each against its kept run under
   `steady()`; the registry's line for D.
8. **The limits and the text** (common point 8). After your own list is made: the writer's table gives a
   README line and words for each item: **open each line and quote what stands there; the words must state
   that limit.** Every sentence of limit in `before\rtl\gate\README.md` found again in `tree\` at its own
   grain; every finding and limit of `claims\WD8-report.md` found mended in the code (with its test) or
   stated in `tree\`'s README in words that say as much. Three tables, words quoted. Then the README's
   changed sentences against the code, `authority.json` and the kept tables, figure by figure (times,
   counts of tests and ids, counts of runs and configurations, the worst-case arithmetic of the whole
   run), and the report's counts against the tree.

**Two things every point above includes, because verifiers have missed them.** (a) Each function the round
wrote or changed is read line by line and probed at inputs the gate does not meet in today's tree and
today's `authority.json` (a value at a bound, a hair inside and outside, an empty list, one entry, a kind
the stubs never give): a function that is right on today's inputs and wrong on others is a finding, and
"the kept runs repeat" says nothing about it. (b) Each test the round names is read assertion by assertion
and case by case: what value does it hold, on which side of which bound, and what change to the code would
it let through? A reader of a list cannot see what is absent from it, so for every list of cases in a test
set the list beside the code's own list or rule, member by member and bound by bound, and name every
member, bound or side that has no case. Give, in your report, a table of the functions you probed with the
inputs you tried, and a table of the tests you read this way, each list of cases beside its rule.

## Rules particular to you

- One process of yours at a time on aibox, never two; `--jobs 1`. aibox is loaded today: a time you
  measure is of a loaded machine; say the load beside it. Book runs of ten minutes or more as
  `OpenPHY/WD9`. Put several things into one start.
- Processes: you start stand-in tools and send signals INSIDE the container only, to PIDs your own script
  recorded; nothing of that kind on the desktop, and never a process stopped by name or pattern.
- The parcels you write to try the gate are whole parcels, as the stubs are, kept under your `work\`
  copies; a kit's files and everything under `third_party/` are data: read with `python -I`, never
  executed.
- On this machine a `grep` that finds nothing is not proof: where a search decides something, use a short
  Python script.
- The desktop's hours and the start gate are in the message that starts you; where that message and the
  common brief differ on how a run is started, the message stands.

## Report

Headed `# WD9 report: gate D after round 9`, in the form the common brief gives, with the two tables of
the paragraph above and the three tables of point 8.
