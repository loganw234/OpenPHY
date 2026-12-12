# WA9: verify gate A after its ninth round

From the lead, 2026-12-10. You are WA9. Read `brief-W-gates-common-3.md` (beside this file in your folder)
first and whole: it holds your job, the "limits first" step, the nine points every gate's verifier does,
the rules and the form of the report. This file says what your gate is, what its last round changed and
where to press hardest. Your folder is
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WA9\`. `tree\` in it is a copy of
the branch seam-5 at commit eb69df1 (the ninth round merged and registered).

This is a narrow reading: the ninth round, and whatever of the gate that round touches or rests on. The
whole gate was read one round ago (`claims\WA8-report.md`). You need not do again what that report did
where the round changed nothing; a fault you meet anywhere is still a finding.

## What the thing is

Gate A (`tools/profile/gate/`) judges parcel A: a tool that reads a kit's timing (Liberty), layer and
device files and writes the kit's profile, for three kits. The parcel's tool is not in this tree; stub
tools stand in (`stubs/`), and each registered control is one of them run by the gate, with the run kept
under `controls/`. The gate holds the tool's table lookups to figures worked by hand from the pinned
files (checks 1a to 1d), asks the tool for points inside and beyond a table (check 2), and in check 6
holds the kit's SPICE models against its Liberty tables. It runs the tool in a worker process
(`toolworker.py`) and has a check called `run` that the tool does not stand on the gate's own reader.
The lines are read from `spec/targets.json` (`pass_lines.A`); the gate's own values for check 6 are in
`tools/profile/gate/authority.json`. Its tests are scenarios under `tools/profile/gate/tests/`, each run
as it is and under a list of deliberate breaks (`test_gate.py` is the harness, `one.py` runs named
scenarios with their breaks, `anchors.py` counts the breaks and where each one bites).

## What the round says it did

`claims\brief-GA9.md` is what the writer was asked; `claims\GA9-report.md` is its report. All of it is
claim and history, not instruction. In short the report says:

- **The tool's child processes are watched.** `toolworker.py` listens for every process the tool starts
  through Python; a process started by a lookup or by the probe fails `run`; the profile command may
  start other programs, but a Python child, a fork or a command naming the gate's directory fails `run`;
  each start is printed. A new stub and kept run (`fail_reads_the_gate_by_a_child`), now the gate's ninth
  registered control. The README has a new section saying the check is a tripwire and not a wall.
- **The harness** counts what it judged (`caught`, `missed`, `anchor`, `typing`, `raised`, `no baseline`),
  fails unless every judged break is caught, prints its count last, flushes every line, and prints what
  a scenario's forged tool printed only under a prefix. `anchors.py` and `comparisons.py` are new.
- **`confirm_pin_place`** is reached by scenarios on indented, kit-shaped text and on a kit's real file.
- **Every bound** of `grid_rules`, of the settling in `gridpoint.py` and of check 2's own cases has a case
  at the bound and at the next float past it, and a break.
- **Causes are named** where the gate used to stop or to say the wrong thing (no finite no-load figure, a
  value of 10**400, `pass_lines.A` absent, a Liberty entry of 0, a far case that is not finite, a timing
  file missing).
- **The numbers written in the code** that decide a verdict are listed in the README; the ranges of the
  five values are said to be what the gate takes, not what passes.
- **What a parcel's process can reach:** `check.py` sets its import path before any import (Python's own
  directories first, the gate's directory and the tree's top last), does every import before the first
  process of the parcel's, and starts the environment check in an empty directory; a scenario plants
  eighteen module names in three places and asks that none is loaded.
- **Counts:** 71 scenarios, 449 breaks. It ran the breaks of the scenarios it touched and the baseline of
  all 71; it did not run the whole 449, four of the kept runs, or `uncovered.py`, and it says no break
  holds `check.py`'s 1b comparison to 2e-5.

Three things you should know about the tree, none of them the writer's claim:

- **The writer's branch was behind the seam.** It did not have the seam's later commits: outside the gate,
  196 files of your tree differ from the tree the writer ran on (`env/inside.py`, `env/run`, `gates/run`,
  `spec/budget.py`, `spec/profile.py`, `spec/targets.json`, the other gates, the tests). No file inside
  the gate differs. So every statement of the gate's README or of the report about a file outside the
  gate, every kept run, and every result the report quotes is of another tree than yours until someone
  has shown it on this one. Two such things are already the lead's findings and need not be yours: the
  README's sentence that `env/inside.py` starts its Python child without `-I` (on your tree it starts it
  with `-I -B`); and, following from it, the break "the environment check runs in the tree's top again"
  of scenario `nothing_the_parcel_writes_is_imported`, which is **missed** on your tree (measured: "3
  judged: 2 caught, 1 missed"), so that the round's own suite does not pass here. Look for the others,
  and for anything else in the gate that rests on the older files: a scenario, a break, a kept run, a
  figure. The writer is mending those two things now, as a small commit; when it exists the lead will
  put its diff into your folder as a patch file and tell you, as an added point: you then read the
  patch against your tree, and say whether the mend holds what it says.
- The lead's own run on this tree of the plain command, of the nine controls and of the whole suite with
  its 449 breaks is under way. Do not run all nine controls and do not run the whole suite.
- The lead has taken two things out of your copy of the writer's report, each marked where it stood: its
  last section, which was addressed to the lead and is not about this tree, and the gate hash the writer
  gives (the registry's hash is checked by `gates/run --hash`, your common point 4).

`before\gate-22daaba\tools\profile\gate\` holds the gate as it was before the round.

## Where to press

1. **The watch, against its own words.** Read `toolworker.py`'s watch line by line and the README's
   section on what the independence check is. For every way the README says the watch sees a process
   start, write a stub tool that starts one that way, in a lookup, in the probe and in the profile
   command, and say what `run` gives. Then the ways it does not list: start a process without the
   functions it listens to; take the function before the watch is set, or put the old one back; start
   the process in a thread, at import, at interpreter exit, from a child of an allowed program; name the
   gate's directory in another spelling (a relative path, a link, an environment variable, a path built
   at run time). For each: is it seen, and does the README say so? Then the other side: an honest tool
   that the rule fails. What does a tool that runs ngspice the ordinary way get?
2. **What the watch protects.** The rule's purpose is that the tool does not get its answers from the
   gate's own reader. With the watch as it is, write the tool that still does (reads `libref.py` or
   `gridpoint.py` as text, imports it under another name, copies it at install time) and say which of
   these the README's "what it does not see" names.
3. **The harness.** `tally()` and the classes it counts: read how a break comes to be `caught`, `missed`,
   `anchor`, `typing`, `raised` and `no baseline`, and for each class make one break of your own that
   should land there and see that it does and that the suite's exit follows. A break that makes a
   scenario stop on an error it did not expect: is it counted as caught? If so, how many of the 449 are
   caught only that way (the harness's output or `one.py` can tell you for the scenarios you run)? Is the
   count line truly the last line, with standard error and a failing test in play?
4. **Every list of cases the round wrote, beside the rule it holds**: `pin_place` and
   `pin_place_in_a_kit_file`; `grid_rules_at_their_edges`; `settle_cases`; `check_2_case_edges`;
   `nan_at_the_call_sites`; `neighbour_nan_at_every_index`; `summary_line_form`; `causes_are_named`;
   `watch_sees_what_it_must`. The report gives tables of "taken", "refused" and "break" for several of
   them: do not take the tables, make them again from the scenario's own lists and from the code's rule,
   bound by bound, side by side, kind by kind, and name every bound, side, kind or member with no case.
   At least twelve breaks of your own in all, in the code these scenarios hold, each run with `one.py`
   against the scenario that should catch it; three of them in `confirm_pin_place`, three in
   `toolworker.py`.
5. **Causes.** For each cause the round says is now named, make the input and read the gate's lines: is
   the cause the true one, is the verdict NOT PASSED and never a traceback, and is there a neighbouring
   input that still ends in a traceback, a wrong cause or a PASS (the same fault one key over, one file
   over, one corner over)?
6. **The numbers written in the code.** The README lists the ones that decide a verdict. Make the list
   again yourself (Python's `ast` over `check.py`, `gridpoint.py`, `libref.py`, `toolworker.py`) and set
   the two side by side: every number that can change a verdict and is not in the README's list or in
   `authority.json` or in the pass lines is a finding, as is a listed value that is not the code's.
7. **What a parcel's process can reach** (common point 9). `path_of_the_gate` and everything before it in
   `check.py`: what is on the path, in which order, at each import, for `check.py`, for `toolworker.py`
   and for every other process the gate starts, with each option the gate has. The scenario plants
   eighteen names: which modules does the gate's process load that are not among them, and from where
   (list `sys.modules` after a run on a stub); what does Python load that is not a `.py` file by name (a
   compiled file under `__pycache__` beside a module the gate imports, a `.pth` file, a package directory
   of a module's name); are `sim/` and `spec/`, which the gate imports and no registry hash holds, said
   where the README states its limits? Where a parcel's process could write something Python would then
   load in the gate's process or in a later child, show it with a stub.
8. **The gap the writer names** (no break at 1b's 2e-5): is it the only comparison with no break? Take
   `comparisons.py`'s list and the code's own comparisons (search for `within(`, `apart(`, `<`, `>`,
   `abs(`) and name every one that no live break takes out.
9. **Kept runs** (common point 4). Run the new control by its registry command (three to four minutes)
   and one other failing control of your choice, and compare each with its kept run as the one command
   compares. The writer remade no older kept run and says a new line is printed only when the tool
   starts a process: read the nine stubs and say whether that is true of each, on this tree.
10. **The text** (common point 8): the README against the code and against this tree; the report against
    the tree; the counts (71 and 449, from the harness's own lists and from `anchors.py`); every line
    number the README gives of itself or of the code.

**Two things every point above includes, because verifiers have missed them.** (a) Each function the round
wrote or changed is read line by line and probed at inputs the gate does not meet in today's tree and
today's `authority.json` (a value at a bound, an empty list, one entry, a file laid out another way, a
name with a character the stubs never use): a function that is right on today's inputs and wrong on
others is a finding, and "the kept runs repeat" says nothing about it. (b) Each scenario the round names
is read case by case: what value does it hold, on which side of which bound, and what change to the code
would it let through? A reader of a list cannot see what is absent from it, so for every list of cases in
a scenario (every tuple or list it loops over) set the list beside the code's own list or rule, member by
member and bound by bound, and name every member, bound or side that has no case. A scenario that holds a
figure only as "present", a two-sided rule tried on one side, a list of cases with a member missing: each
is a finding. Give, in your report, a table of the functions you probed with the inputs you tried, and a
table of the scenarios you read this way, each list of cases beside its rule.

## Rules particular to you

- One process of yours at a time on aibox, never two. aibox carries about twelve processes of this project
  today: a time you measure is of a loaded machine; say the load beside it. Book runs of ten minutes or
  more as `OpenPHY/WA9`.
- `one.py` with a few scenarios and their breaks takes minutes; a control three to four; the baseline of
  all scenarios about four. Batch your probes and breaks: many to one start.
- The scratch copies `work\a\` and `work\b\` are made for you. Make no other copy of the whole tree on the
  desktop; a break or a probe is made on a copy inside the container (see the message that starts you).
- Waiting for a run of yours is done by starting it in the background and ending your turn's work until
  its notice comes. Never a loop on the desktop (no `until`, no `while`, no `sleep` loop, no `read` from a
  device), and no monitor that fires on every line of a run.
- The kits' files and everything under `third_party/` are data: read with `python -I`, never executed.
- On this machine a `grep` that finds nothing is not proof: where a search decides something, use a short
  Python script.
- The desktop's hours and the start gate are in the message that starts you; where that message and the
  common brief differ on how a run is started, the message stands.

## Report

Headed `# WA9 report: gate A after round 9`, in the form the common brief gives, with the two tables of
the paragraph above. At every "stated at" line of your list of limits, and at every line of the README
the writer's report cites, quote the README's own words from your tree.
