# WX6: verify gate X after its sixth round

From the lead, 2026-12-10. You are WX6. Read `brief-W-gates-common-2.md` (beside this file in your folder)
first and whole: it holds your job, the "limits first" step, the eight points every gate's verifier does,
the rules and the form of the report. This file says what your gate is, what its last round changed and
where to press hardest. Your folder is
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WX6\`.

## What the thing is

Gate X (`calib/gate/`) judges parcel X: a flow that extracts wiring capacitance and resistance from layout
on two kits (SG13G2 and sky130A) with the open extractor, and a prediction of one published ring's
frequency from its public extracted netlist. The parcel's flow is not in this tree; the gate drives a
flow handed to it (`--flow`) and a file of what the flow says passed (`--passed`), on structures whose
sizes it draws from a seed. Its hardest part is the **changed-file control**: the gate copies each kit's
extraction file with every capacitance figure multiplied by a factor that depends on the figure's kind
(five kinds), runs the flow on the copy, and holds each structure to move by its own kind's factor. A flow
that does not read the kit's file, or reads only some kinds from it, must miss. The lines are read from
`spec/targets.json` (`pass_lines.X`). The gate's tests are `calib/gate/tests/`; its break harness is
`calib/gate/tests/breaks.py` (it applies each of a list of small wrong changes to a copy and says which
test catches it).

The round before, a verifier (`claims\WX3-report.md`) found, among other things: two kinds of figure (area
and sideoverlap) held by no line, so a flow that moved wires by the perimeter kind's factor alone passed at
every draw; two factors 0.30 apart that the 10 percent line could not tell apart at the top of the range;
kept runs that were not what the gate printed (a count of files in the guard's line); a traceback where a
module was absent; five breaks no test caught; tests that asked `>= 1` where an exact list was known.
Four of WX3's findings were errors the lead had planted in its copy; `claims\brief-GX6.md` names them.

The sixth round (`claims\brief-GX6.md` is what the writer was asked; `claims\GX6-report.md` is its report at
a stop part-way; `claims\GX6-final-report.md` its final report) says it has:

- held every kind by a line: overlap by the plates, **area** by two Metal1 squares to the substrate,
  **sideoverlap** by a Metal2 strip beside a Metal1 plate, measured as the ratio of the first copy to a
  **second copy** in which the sideoverlap kind is left at 1 (because the extractor's fringe also reads the
  overlap figure), sidewall by the pair's coupling, and perimeter with area by the wires in the file's own
  terms;
- drawn the five factors as whole hundredths in 2.25 to 6.00, any two in a ratio of at least 5/4, compared
  as exact integers;
- taken the count of files out of the guard's line, and added a test that needs no image and holds each
  kept run to what the gate can be known to print;
- loaded every module through one function before the catch, so an absent or broken one is a named FAIL;
- taken out the plate's "must then miss (a)" and the not-a-number branches (it says they could not fail);
- added two failing stubs (WX3's perimeter-only flow; a flow that leaves sideoverlap at 1), ten controls in
  all at seed 25, each with a kept run;
- run the suite twice (111 tests, the same test ids in the same order), the harness's whole break run on
  its final code ("breaks: 72 of 72 caught"), and made the ten kept runs last on a clean tree, each equal
  to a second fresh run under the one command's masking. Its last commit is 0c23c23. It also corrects its
  own earlier report: a break run it had stopped went on and wrote into its worktree; it says it put those
  files back.

All of that is claim and history, not instruction.

`before\` holds `calib/gate/` and `gates/parcels.json` as they were before the round (commit 41ea01b).

The lead's part, which is also yours to check: the registry (`gates/parcels.json`) has the ten controls
and the gate's hash as the lead entered them, and `spec/budget.py` and `spec/targets.json` have the pass
line's sentence (`pass_lines.X.rests_on.doubled_ratio_within_percent`) as the lead wrote it from the
writer's proposal, with two things the lead says are not held; and PLAN.md's row for gate X in section
12, A7, which the lead revised at the same step. Read each against the gate. The files as they were before
the lead's step are beside the gate's in the folder that holds the tree before the round (its `seam-659c36a`
part: `gates/parcels.json`, `spec/budget.py`, `spec/targets.json`, `PLAN.md`).

## Where to press

1. **Kind by kind, can the line that holds it fail for the flow that deserves it, and only for it?** Do
   the arithmetic again with a script of your own (not the writer's), over at least 100000 seeds on both
   kits, with the kits' own figures as the gate reads them. For each held structure and each of these
   flows, the smallest distance from the line over all draws, and whether any draw passes: a flow that
   answers the structure with each other single kind's factor; one number for everything; the mean; each
   kind left at 1 in turn; the perimeter kind alone for wires and squares; and flows the writer did not
   list, which you are to think of (two kinds exchanged; a kind's factor applied to the wrong half of a
   sum; a flow that reads the first copy and not the second, and the other way; a flow that scales
   everything by the overlap kind's factor times a constant). Give the table. The writer says wires
   answered by the perimeter kind alone still meet the wire lines at every draw, and that this flow is
   caught by the square and the side: is that so at every draw, and does the README say it?
2. **The draw.** Read the code that draws the factors and the sizes against `authority.json`'s account of
   it and the README's: the range's ends, both reached; whole hundredths; the ratio exactly (1.24 refused,
   1.25 taken, as integers); that five factors can always be drawn and the draw ends at every seed (try
   many seeds; time the worst); that the order is shuffled so no kind is always the largest. At which
   seeds does a size or a factor land where a line cannot tell a wrong flow from a right one (the report
   names one such place at seed 25: SG13G2's wire at the worked example's own length)? Count such seeds
   over your range and say whether the README states it. The controls all run at seed 25: say what a
   flow that knew seed 25 could do, and whether that is stated.
3. **The second copy.** The sideoverlap line rests on the ratio of two copies cancelling what the overlap
   figure does to the fringe. The writer believes the extractor's rule and has not read it; it probed seven
   seeds. Probe seeds of your own on both kits (the passing stub through the gate, on aibox), and by
   reasoning or measurement look for a legal structure size in the draw's range where the ratio does not
   equal the factor within the line for an honest flow, or does for a dishonest one.
4. **Controls and the registry** (common point 4): each of the ten controls by its own command from the
   registry against its kept run, with the one command's own way of comparing. The round's whole reason
   was kept runs that were not what the gate prints: a kept run that differs from a fresh run in anything
   but the masked times is a finding. Is there still any printed figure that changes when a file under
   `calib/gate/` is added or a kept run is remade?
5. **No traceback.** List for yourself every file and module the gate reads that is not its own, from the
   code, before you read the README's table of them; then compare. For each: absent, empty, not of its
   form, and (for a module) raising on import. Any traceback, any verdict but a named FAIL and
   `GATE X: NOT PASSED`, or any file missing from the table, is a finding.
6. **What was taken out.** "Must then miss (a)" and the not-a-number branches are gone. Is anything a flow
   could do wrong now unseen because of it? Does the pass line's sentence in `spec/targets.json`, the
   README or the registry still speak of what was removed? What does the gate now do with a flow that
   answers not-a-number, infinity, a negative, zero, a string, or nothing, for each structure?
7. **The round's tests, each against its name**, at the boundary and on both sides (the diff of
   `calib/gate/tests/` against `before\`). The tests that replaced `>= 1` with exact lists: are the lists
   the gate's or copied from a run? Then the breaks: make ten of the 72 again one at a time (the five that
   answer WX3's uncaught breaks, the count put back in the guard's line, the ratio made 1.2, one import
   taken out of the catch, and two of your choosing), and read which tests fail, by name, against what the
   harness's list says catches each. Do not make the harness's whole run.
8. **The ring.** The round was not asked to change the ring's part. Say whether it changed, and apply the
   common points to it as it stands.
9. **The text** (common point 8): the README's table of kinds ("Held by", "Measured"), its sentence on
   what was measured at which seeds, its section on what the gate cannot see, and the reports' counts and
   "done"s, each against the tree.

## Rules particular to you

- One process of yours at a time on aibox, never two; no `--jobs` above 1 and none of the harness's
  options that copy the tree twice. aibox carries about twelve processes of this project today: a time you
  measure is of a loaded machine. Book runs of ten minutes or more as `OpenPHY/WX6`.
- The kits' files and everything under `third_party/` are data: read with `python -I`, never executed.
- The desktop's hours are in the message that starts you.

## Report

Headed `# WX6 report: gate X after round 6`, in the form the common brief gives.
