# WA7: verify gate A after its seventh round, and the lead's words about it

From the lead, 2026-12-10. You are WA7. Read `brief-W-gates-common-2.md` (beside this file in your folder)
first and whole: it holds your job, the "limits first" step, the eight points every gate's verifier does,
the rules and the form of the report. This file says what your gate is, what its last round changed and
where to press hardest. Your folder is
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WA7\`. `tree\` in it is a copy of
the branch seam-5 at commit 28b1e51.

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
in the code and called no line; how much check 6 cannot see; five breaks that went through; a child
process started without `-B`. Four of WA6's findings were errors the lead had planted in its copy;
`claims\brief-GA7.md` names them.

The seventh round (`claims\brief-GA7.md` is what the writer was asked; `claims\GA7-report.md` its report
at a stop part-way; `claims\GA7-final-report.md` its final report) says it has:

- printed the grid part's time in the masked form and put only the interpreter on the header's `python`
  line; remade the kept runs last and compared each with a second fresh run: the six short stubs each the
  same line for line after the one command's `steady()`; the two long ones (`pass_tool`, 859 s, and
  `fail_chain_at_typical`, 990 s) the same against second runs of 920 s and 903 s. It says two kept files
  that are not registered controls (`controls/tests.txt`, `controls/fail_typical_as_slow.txt`) still do
  not reproduce under `steady()`;
- moved five values into `authority.json` (`grid_points`: `at_least_counted` 4, `tune_within_percent`
  1.0, `self_check_margin` 1.0, `rounds` 6, `sweep`), each with its reason and who decided it; the code
  refuses a file without them; a test for each that changing it moves a verdict;
- written a README section "What check 6 cannot see" with figures (the scaling a corner's tables could
  take: slow 0.878 to 1.161, typical 0.911 to 1.138, fast 0.889 to 1.152; the slow corner on the 96.6 ps
  column alone; rise and fall exchanged passing at slow; the self-check reading all 8 entries; sky130's
  mean of two arcs);
- made check 6 print each arc against its Liberty figure as a report with no line; its own figures for
  sky130: the rising stage +13.9, +0.6 and -3.6 percent at slow, typical and fast, the falling stage
  -7.1, -20.4 and -27.9, the mean the line holds +3.7, -8.8 and -13.4;
- changed gate A's words in `spec/budget.py` (the 15 percent line bounds differences whose own spread is
  -3.2 to +4.8; the reason that said SG13G2's cause "is not found" corrected) and regenerated
  `spec/targets.json`;
- added a scenario and a named break for each of WA6's five; a scenario that every Python child carries
  `-I -B`;
- run the whole suite twice in the image (`controls/tests.txt`: "baseline: 59 of 59 scenarios hold",
  "breaks: 345 of 345 caught", "Ran 8 tests in 1664.014s", "OK"); run the eight registered controls
  through the one command (`gates/run --controls=A --jobs 1 --no-tests`, 2218 s), each "as it must" with
  its kept run reproduced; `uncovered.py --lines` listing 39 lines not run.
  Its commit is 1274269 on its branch; its hashes: gate A 96d60a57..., pass lines 779bc2a8... (on its
  branch; the seam's pass-line hash differs since the lead's edit below).

All of that is claim and history, not instruction.

`before\` holds: `gate-d32a94a\tools\profile\gate\`, the gate as it was before the round;
`seam-cdfc616\`, the seam before the round was merged (`spec/budget.py`, `spec/targets.json`,
`gates/parcels.json`, `PLAN.md`); `plan-1efab3e\`, `PLAN.md` and `tests/test_plan_amendments.py` as the
last verifier of the plan read them.

## The lead's part, which is also yours to check

No verifier has read any of this. Every sentence against what it speaks of; say for each item "holds" or
what is wrong.

1. `gates/parcels.json`: the registered hashes for gate A and for gate X's pass lines, against
   `python -I -B gates/run --hash` in your copy.
2. `spec/budget.py` (and `spec/targets.json` made from it), two edits at the merge:
   - in `pass_lines.A`, `spice_report_only`'s reason cited the plan's section 9 for the rule that a line
     not run gives no pass; it now cites section 6. Is the rule in section 6, and in no other?
   - in `pass_lines.X.rests_on.doubled_ratio_within_percent`, the sentence on a flow that meets the
     doubled-ratio lines at every draw: the file said the square and the side catch it; it now says no
     line of the gate catches it if it answers the squares, the side, the plate and the pair as it
     should, on a verifier's arithmetic (`claims\WX6-report.md`). Is the new sentence what that report
     shows, no more and no less?
3. `PLAN.md` section 12, A7, the two rows for gate A (`spice_against_by_kit`, `spice_report_only`): the
   words added "since the gate's seventh round", each figure and each statement against the gate, its
   kept passing run (`tools/profile/gate/controls/pass_tool.txt`), its authority file and the targets
   file.
4. `PLAN.md` section 12, A6, the paragraph on gate D's check L3, its last sentences (the lead's mend of
   today, commit 28b1e51): against `claims\WD7-report.md` (findings 1 to 3), the gate's authority file
   (`rtl/gate/authority.json`) and the gate's README. You need not verify gate D; only whether the
   paragraph says what those say.
5. From the lead's earlier commit cdfc616, after the plan's last verifier had read it:
   - `PLAN.md` section 12, the paragraph on `ssc_residual_5g`: its last sentence, against the targets
     file's note for that key;
   - `PLAN.md` section 12, A1: the sentence on the AC common-mode line (the two figures, the band, no
     de-embedding, one reader's figure against another's), against the targets file's entry;
   - `tests/test_plan_amendments.py`: the head's "not seen" items, each tried (make the change it says
     the test does not see, and see); and the assertion on the two lists' lengths.

## Where to press

1. **The figures of "What check 6 cannot see", each made again.** From the kept passing run and the
   pinned Liberty files, by a script of your own: per corner, the scale factors a kit's tables could take
   and still pass; the rise-and-fall exchange at each corner; which entries are reached and counted at
   each corner and why the others are not; the spread of the grid-point differences (-3.2 to +4.8 is the
   writer's: over which entries?). Then go past the README: what other wrong Liberty file, wrong profile
   or wrong tool passes check 6 (one column scaled; one corner's file given for another; the slow corner's
   unreached column anything at all)? Each either is stated with its figure or is a finding.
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
4. **Kept runs** (common point 4). The lead's own run of all eight controls through the one command is
   under way on the seam, so do not run all eight: run the passing control and two failing controls of
   your choice, each by its registry command, and compare each with its kept run as the one command
   compares. The passing control took the writer about 15 minutes; aibox is loaded: book it. The round's
   first purpose was kept runs that reproduce: any line that differs but the masked times is a finding.
   Read `gates/run`'s `steady()` to see exactly what is masked, and look in the kept runs for anything
   else that could change from run to run (a time, a path, a process id, an order of lines made by
   threads). The two kept files the writer says do not reproduce: does anything (the README, the
   registry, a test) call them reproducible or lean on them?
5. **The per-arc report lines.** They carry no line. Are the figures right (make two again by hand from
   the kept run's own numbers and the Liberty file)? Could a reader take them for a check? Does every
   place that gives sky130's rise against fall give the figures the run prints?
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
  project today: a time you measure is of a loaded machine; say the load beside it. Book runs of ten
  minutes or more as `OpenPHY/WA7`. Do not make the suite's whole run (baseline and all breaks): it is
  the writer's and the lead's.
- The kits' files and everything under `third_party/` are data: read with `python -I`, never executed.
- The desktop's hours and the start gate are in the message that starts you.

## Report

Headed `# WA7 report: gate A after round 7`, in the form the common brief gives, with a section "The
lead's part" that answers its five items one by one.
