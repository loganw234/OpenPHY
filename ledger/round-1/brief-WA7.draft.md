# WA7: verify gate A after its seventh round

DRAFT by the lead, 2026-12-10 between 10:55 and 10:58, written from brief-GA7.md and the writer's report at its stop
(GA7-report.md). To be read again against the writer's FINAL report and the merged tree before it is
handed over; every "TO FILL" must be gone by then. Not to be given to anyone as it stands.

From the lead, 2026-12-10. You are WA7. Read `brief-W-gates-common-2.md` (beside this file in your folder)
first and whole: it holds your job, the "limits first" step, the eight points every gate's verifier does,
the rules and the form of the report. This file says what your gate is, what its last round changed and
where to press hardest. Your folder is
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WA7\`.

## What the thing is

Gate A (`tools/profile/gate/`) judges parcel A: a tool that reads a kit's timing (Liberty), layer and
device files and writes the kit's profile, for three kits. The parcel's tool is not in this tree; stub
tools stand in. The gate holds the tool's table lookups to figures worked by hand from the pinned files
(checks 1a to 1c and others), and in **check 6** holds the kit's SPICE models against its Liberty tables:
on sky130A by a chain of inverters, and on SG13G2 (by the lead's decision, made after the chain there read
15 to 17 percent over its Liberty figure and a cause was shown) at the Liberty table's own **grid
points**: a reference inverter is tuned to each table entry's input edge and load, and the simulated
delay is compared with the entry. Entries the driver cannot reach are not counted; a corner needs a least
number counted. The lines are read from `spec/targets.json` (`pass_lines.A`); the gate's own values for
check 6 are in `tools/profile/gate/authority.json`. Its tests are scenarios under
`tools/profile/gate/tests/`, each run as it is and under a list of breaks.

The round before, a verifier (`claims\WA6-report.md`) found, among other things: two kept runs that no
honest run could reproduce (a time printed outside the masked form); values that decide check 6 written
in the code and called no line; how much check 6 cannot see (per corner, how far the tables could be
scaled and still pass; the slow corner held on one column; rise and fall exchanged passing at slow; on
sky130 the mean of two arcs hiding each); five breaks that went through; a child process started without
`-B`. Four of WA6's findings were errors the lead had planted in its copy; `claims\brief-GA7.md` names
them.

The seventh round (`claims\brief-GA7.md` is what the writer was asked; `claims\GA7-report.md` its report
at a stop part-way; `claims\GA7-final-report.md` its final report) says it has:

- printed the grid part's time in the masked form and put only the interpreter on the header's `python`
  line; remade the kept runs last and compared each with a second fresh run (TO FILL: as the final report
  says);
- moved five values into `authority.json` (`grid_points`: `at_least_counted` 4, `tune_within_percent`
  1.0, `self_check_margin` 1.0, `rounds` 6, `sweep`), each with its reason and who decided it; the code
  refuses a file without them; a test for each that changing it moves a verdict;
- written a README section "What check 6 cannot see" with figures (the scaling a corner's tables could
  take: slow 0.878 to 1.161, typical 0.911 to 1.138, fast 0.889 to 1.152; the slow corner on the 96.6 ps
  column alone; rise and fall exchanged passing at slow; `gate_delay_ps` never entering check 6 on
  SG13G2; the self-check reading all 8 entries; sky130's mean of two arcs);
- made check 6 print each arc against its Liberty figure as a report with no line;
- changed gate A's words in `spec/budget.py` (the 15 percent line bounds differences whose own spread is
  -3.2 to +4.8; the reason that said SG13G2's cause "is not found" corrected) and regenerated
  `spec/targets.json`;
- added a scenario and a named break for each of WA6's five; a scenario that every Python child carries
  `-I -B`.
  TO FILL from the final report: the suite's last lines, which controls match their kept runs, the sky130
  per-arc figures from its own run, the commit and both hashes.

All of that is claim and history, not instruction.

`before\` holds `tools/profile/gate/`, `spec/budget.py`, `spec/targets.json` and `gates/parcels.json` as
they were before the round (commit d32a94a for the gate; TO FILL: the seam's commit for the rest).

The lead's part, which is also yours to check: the registry's hashes for gate A; the lead's edits to
`spec/budget.py` made at the merge (TO FILL: list them); PLAN.md's row for gate A in section 12, A7.

## Where to press

1. **The figures of "What check 6 cannot see", each made again.** From the kept passing run and the
   pinned Liberty files, by a script of your own: per corner, the scale factors a kit's tables could take
   and still pass; the rise-and-fall exchange at each corner; which entries are reached and counted at
   each corner and why the others are not; the spread of the grid-point differences (-3.2 to +4.8 is the
   writer's: over which entries?). Then go past the README: what other wrong Liberty file passes check 6
   (one column scaled; one corner's file given for another; the slow corner's unreached column anything at
   all)? Each either is stated with its figure or is a finding.
2. **The five values in `authority.json`.** For each: is it read from the file everywhere it is used (grep
   the code for the old literals), is a file without it, with it null, a string, zero, negative, or not a
   number refused before anything runs, and does the test built for it fail when the code ignores the
   file? The reasons given in the file: is each true, and does each say who decided it and whether it was
   chosen after results were seen? These values are covered by the gate's hash and not by the pass-line
   hash: does the README say so, and does the plan's A7 row or the targets file say anything that is no
   longer so?
3. **The slow corner at exactly the least count.** The corner is held on four entries and four is the
   least. What happens when one of them is not reached (a different simulator version's rounding; a
   tolerance a hair tighter): FAIL, NO PASS, or a pass on three? Is that the right behaviour, and stated?
4. **Kept runs** (common point 4): each of the eight controls by its registry command against its kept
   run, compared as the one command compares. The passing control takes about 15 minutes on a quiet
   machine (aibox is loaded): book it. The round's first purpose was kept runs that reproduce: any line
   that differs but the masked times is a finding. Read `gates/run`'s `steady()` to see exactly what is
   masked, and look in the kept runs for anything else that could change from run to run (a time, a
   path, a process id, an order of lines made by threads).
5. **The per-arc report lines.** They carry no line. Are the figures right (make two again by hand from
   the kept run's own numbers and the Liberty file)? Could a reader take them for a check? Does the
   README's sentence on sky130's rise against fall give the figures the run prints?
6. **WA6's five breaks and the round's scenarios, each against its name.** Run the scenarios the round
   added or changed with `tests/one.py` (one at a time), reading for each which breaks are caught, by
   name. The break "every corner's grid points are read from the typical file" was to be made in the
   gate's code, not by swapping a file: is it? "The grid deck's time step is the coarsest of its pairs"
   was missed once and then caught after the case was changed: read the case and say whether it now holds
   the thing or only that break.
7. **Every Python child.** Find every place the gate, its stubs' runner and its tests start a process
   (not only those written `[sys.executable`), and say whether each carries `-I -B`; then whether the
   scenario that holds this would see one that did not.
8. **The words in `spec/budget.py` and `spec/targets.json`** for gate A (`pass_lines.A`, each `rests_on`):
   every sentence against the gate as it stands and against the reports it leans on
   (`claims\WA6-report.md`, the writer's reports). Run `python -I -B spec/budget.py --check` in a copy.
9. **The text** (common point 8): the README's list of the gate's own lines; its "Untested, by name"
   list against `tests/uncovered.py`'s output (run it); the reports' counts and "done"s.

## Rules particular to you

- One process of yours at a time on aibox, never two. aibox carries about twelve processes of this
  project today: a time you measure is of a loaded machine. Book runs of ten minutes or more as
  `OpenPHY/WA7`. Do not make the suite's whole run (baseline and all breaks): it is the writer's and the
  lead's.
- The kits' files and everything under `third_party/` are data: read with `python -I`, never executed.
- The desktop's hours are in the message that starts you.

## Report

Headed `# WA7 report: gate A after round 7`, in the form the common brief gives.

## Added to the draft by the lead (stamped in lead.md's entry on commit cdfc616): the lead's own writing to check

TO FILL into "the lead's part" when this brief is finished: besides the registry and A7's row for gate A,
the lead's commit cdfc616 on the seam changed, after the last verifier of the plan (WL6) had read it:
- PLAN.md, section 12, the paragraph on `ssc_residual_5g`: its last sentence (the 33 kHz tone, RP2's "no
  amplitude", VRP's inference at 5.0 GT/s), against the file's note;
- PLAN.md, section 12, A1: the sentence on the AC common-mode line (150 and 100 mVpp, 0.03 to 500 MHz, no
  de-embedding, VRP's figure against RP's), against the file's entry;
- tests/test_plan_amendments.py: the head's four new "not seen" items, each tried; and the new assertion
  on the two lists' lengths.
`before\` must then hold PLAN.md and the test as they were at 1efab3e.
