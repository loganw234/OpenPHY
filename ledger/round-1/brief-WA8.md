# WA8: verify gate A after its eighth round

From the lead, 2026-12-10. You are WA8. Read `brief-W-gates-common-2.md` (beside this file in your folder)
first and whole: it holds your job, the "limits first" step, the eight points every gate's verifier does,
the rules and the form of the report. This file says what your gate is, what its last round changed and
where to press hardest. Your folder is
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WA8\`. `tree\` in it is a copy of
the branch seam-5 at commit ae11624 (the eighth round merged and registered).

## What the thing is

Gate A (`tools/profile/gate/`) judges parcel A: a tool that reads a kit's timing (Liberty), layer and
device files and writes the kit's profile, for three kits. The parcel's tool is not in this tree; stub
tools stand in. The gate holds the tool's table lookups to figures worked by hand from the pinned files
(checks 1a to 1d and others), asks the tool for points inside and beyond a table (check 2), and in
**check 6** holds the kit's SPICE models against its Liberty tables: on sky130A by a chain of inverters,
and on SG13G2 at the Liberty table's own **grid points**: a reference inverter is tuned to each table
entry's input edge and load, and the simulated delay is compared with the entry. Entries the driver
cannot reach are not counted; a corner needs a least number counted; a self-check asks that neighbouring
corners' tables differ by more than a margin times the line. The lines are read from `spec/targets.json`
(`pass_lines.A`); the gate's own values for check 6 are in `tools/profile/gate/authority.json`. Its tests
are scenarios under `tools/profile/gate/tests/`, each run as it is and under a list of breaks.

The round before, a verifier (`claims\WA7-report.md`) found, among other things: a tool that answers "not
a number" passing two of check 6's comparisons; the five values of `authority.json` taking values that
make no sense; nine of its twelve breaks passing every scenario; the README's room per corner without the
self-check's cut; limits unsaid. The eighth round (`claims\brief-GA8.md` is what the writer was asked;
`claims\GA8-report.md` its report) says it has:

- put two helpers, `within` and `apart`, at every comparison of a figure with a line or a bound, so that
  a figure that is NaN, inf or -inf fails by construction, and gives a table of where each comparison is
  and how a figure that is not a number ends there;
- held each of the five values to a range (the table in the README's "The gate's own lines"), with a
  break for each bound, and recorded for each when it was set and what it takes;
- written `tests/room.py`, which makes the README's figures of how far a corner's tables could be wrong
  and still pass (per corner; rise and fall exchanged; slow's unreached column), as arithmetic on the
  seventh round's kept run, not new simulation;
- made the scenarios hold their names (every Python child; the time step; the rules; the per-arc report;
  the printed forms), and says ten of WA7's twelve breaks are now caught and two can no longer change a
  verdict;
- mended the README's text and put `-B` on every documented command;
- counted 61 scenarios and 376 breaks; run the 179 breaks of the 20 scenarios it touched (all caught) and
  the baseline of all 61; run one of the eight controls fresh. It did **not** run the whole 376 (the
  lead's run of them is under way on the seam), nor the other seven controls, and remade no kept run,
  saying no printed line changed for a finite figure.

All of that is claim and history, not instruction. The lead has taken two things out of your copy of the
writer's report, each marked where it stood: its last section, which was addressed to the lead and is
not about this tree, and the gate hash the writer gives (the registry's hash is checked by
`gates/run --hash`, your common point 4).

`before\gate-1274269\tools\profile\gate\` holds the gate as it was before the round.

## Where to press

1. **A figure that is not a number, at every comparison.** The writer's table lists where each comparison
   is. Do not take the table: find every comparison of a measured or computed figure in `check.py`,
   `gridpoint.py`, `libref.py` and whatever else the gate judges with (search for `<`, `>`, `abs(`, `max(`,
   `min(`, `sorted(`), and say for each whether NaN, inf and -inf reaching it can give a PASS, a count, or
   a silence. Then send such figures through the gate's own way of taking a tool's answer and a SPICE
   figure (a stub tool of your own; the tests show how the simulator is replaced): from the tool, from
   SPICE, from the Liberty file, from `authority.json`, from the pass lines.
2. **The five values' ranges.** For each value, each end of its range and just past it, and each kind of
   wrong value, through `grid_rules` in a stand-in run. Then the reasons: is each range's reason in
   `authority.json` true of the kept run and of WA7's figures, and is "set after results were seen" said
   wherever it is so?
3. **`tests/room.py` and the figures it makes.** Run it (seconds, no simulation) and set every figure of
   the README's "What check 6 cannot see" beside its output. Then its method: it changes the tables in
   memory and judges again with the kept run's SPICE figures. Is its judging the gate's own code or a
   second copy of the rule that could drift from it? What would have to be true of the decks for the
   SPICE side not to move, and is that said? Make one of its figures again by a script of your own from
   `controls/pass_tool.txt` and the Liberty file.
4. **The two breaks the writer calls equivalent** (WA7's W5 and W8): make each, and show by a probe that
   no input can make the broken gate give another verdict than the unbroken one; or find the input.
5. **The lines no scenario reaches.** The README's "Untested, by name" lists them (its line numbers are
   of the round before). Read every function it names, line by line, against its docstring and its
   messages, and probe each refusal it says no scenario reaches with a made-up input of your own (a
   worksheet, a file, a table): does each refusal fire when it should?
6. **The scenarios the round added or changed, each against its name** (`tests/one.py` runs one scenario
   with its breaks). For each: what it holds, case by case; which breaks it catches, by name; a break of
   your own in the same code that it does not catch. At least ten breaks of your own in all, three of
   them in `grid_rules`, two in `gridpoint.py`.
7. **Kept runs** (common point 4). The lead's own run of all eight controls through the one command and
   of the whole suite is under way on the seam, so do not run all eight and do not run the whole suite:
   run the passing control (about 15 minutes on a quiet machine: book it) and one failing control of your
   choice, each by its registry command, and compare each with its kept run as the one command compares.
   The writer remade no kept run: is it true that no line a kept run prints could have changed?
8. **Every Python child** carries `-I -B`: every place the gate, its stubs' runner and its tests start a
   process; and every command the README and the docstrings give.
9. **The text** (common point 8): the README against the code, the report against the tree, the counts
   (61 and 376, from the harness's own lists), the table of what each value takes against `grid_rules`.

**Two things every point above includes, because verifiers have missed them.** (a) Each function the round
wrote or changed, and each function point 5 names, is read line by line and probed at inputs the gate
does not meet in today's tree (a value at a bound, an empty list, one entry, a file laid out another way):
a function that is right on today's inputs and wrong on others is a finding, and "the kept runs repeat"
says nothing about it. (b) Each scenario the round names is read case by case: what value does it hold, on
which side of which bound, and what change to the code would it let through? A reader of a list cannot see
what is absent from it, so for every list of cases in a scenario (a tuple of values refused, of values
taken, of forms, of file kinds) set the list beside the code's own rule, bound by bound and member by
member, and name every bound, side or member that has no case. A two-sided rule tried on one side, a list
of cases with a kind missing, a figure held only as "present": each is a finding. Give,
in your report, a table of the functions you probed with the inputs you tried, and a table of the
scenarios you read this way.

## Rules particular to you

- One process of yours at a time on aibox, never two. aibox carries about twelve processes of this project
  today: a time you measure is of a loaded machine; say the load beside it. Book runs of ten minutes or
  more as `OpenPHY/WA8`.
- The scratch copies `work\a\` and `work\b\` are made for you. Make no other copy of the whole tree on the
  desktop; a break or a probe is made on a copy inside the container (see the message that starts you).
- The kits' files and everything under `third_party/` are data: read with `python -I`, never executed.
- On this machine a `grep` that finds nothing is not proof: where a search decides something, use a short
  Python script.
- The desktop's hours and the start gate are in the message that starts you.

## Report

Headed `# WA8 report: gate A after round 8`, in the form the common brief gives, with the two tables of
the paragraph above.
