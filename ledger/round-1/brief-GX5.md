# Gate X, round 5: after the second verifier (WX2)

From the lead, 2026-12-10. For GX4, the writer of gate X's round 4, in the same worktree
(`C:\Users\logan\source\repos\OpenPHY-parcels\gate-X4`, branch `gate-X4`, at `9452ec3`; check
`git log --oneline -1` and an empty `git status --short` first). The rules of `brief-gates-common.md` and
`brief-machines-2.md` hold as before, and so does the form of your report.

## What the verifier found

Your round 4 was merged on the seam branch and a second verifier read it on a copy in which the lead had
planted four errors. Its report is `.ledger/round-1/WX2-report.md`; read it whole. **Its findings 1, 2, 6 and
7, and finding 3 which follows from the first two, are the lead's plants and are not in your tree** (seeds 0
to 3 only; the resistance allowed to follow the factor; a crash of the tests counted as a catch; 2.468 for
2.684): do nothing about those. With the two code plants reverted it ran your baseline clean and 36 of 36
breaks caught, each by a named test. Its findings 4, 5 and 8, and the last part of 3, are the gate's own. Its
stubs and outputs are in
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WX2\work\` (`wx2\scaleall_flow.py`
with the resistances left alone is finding 4's flow; `wx2\doctored_flow.py` is finding 5's).

## The lead's decisions (the lead's, recorded in the ledger, and the owner's to overrule)

A. **The changed copy is no longer one factor.** A flow that runs the real extractor on the kit's own file,
   reads one number off the copy and multiplies its capacitances by it passes the control as it stands
   (finding 4). So the copy is made with a **separate drawn factor for each kind of capacitance figure** the
   copier already tells apart and counts (area, perimeter or fringe, sidewall or coupling, and any other
   kind `doubling.py` finds in the two kits' files: you say which kinds there are and which structure's
   figure each feeds). Each factor is drawn from the run's seed, 1.50 to 3.00 in hundredths, and any two of
   them differ by at least 0.30.
   - The plate per area must move by the area kind's factor, and the pair's coupling by the coupling kind's,
     each within the line (`doubled_ratio_within_percent`, 10), if the real extractor's figures do (below).
   - The wire's capacitance and the long wire's capacitance are sums of an area part and an edge part. Each
     must move by a ratio that the gate works out from the kit's file's own figures for that wire (the
     figures the README already quotes for SG13G2; the same from sky130A's file, read and kept in
     `authority.json` with their lines) and the two factors, within the line; and the gate prints the
     ratio it expected.
   - The resistance must stay at 1 within the line, as now.
   - **Run the real extractor first, before the gate holds anything**, as you did in round 4: at three
     seeds, on both kits, what does Magic's figure for each structure do when the kinds are scaled apart?
     If a figure does not follow the file's own terms within the line (as the pair's capacitance to
     everything but its partner does not follow one factor now), it is reported and not held, and you say
     so with the figures. If the plate or the coupling does not follow its one kind, stop and tell the lead.
   - WX2's scaling flow (one number read off the copy; every capacitance multiplied by it) becomes a
     failing control, and so does a flow that reads each kind's factor off the copy and multiplies every
     capacitance by their mean.
B. **What is stated and not held**, under "What the gate cannot see", in plain words: (i) a flow that reads
   each kind's factor off the copy and works each structure's figure out from the layout is an extractor of
   its own, and passes; (ii) the hash check holds the file the flow **names**, not the file the extractor
   reads: a flow that names the kit's files and runs the extractor on a doctored private copy passes
   (finding 5). The defence in both is the parcel's verifier reading the flow's source and running the
   extractor by hand on one structure; the lead puts that in the verifier's brief.

## The work

1. Decision A: `doubling.py`, the draw (`authority.json` `draw`), `check.py`, the lines the gate prints, the
   README ("Each run draws its own structures and factor", the checks table's row, "Why the changed-file
   control holds the terms it holds", with your new measured figures in place of round 4's). The pass line's
   name and number do not change; its `rests_on` words in `spec/budget.py` are the lead's, and you report
   the sentence that would now be true of it.
2. The two failing controls of A, each with its kept run at seed 25, and the existing controls' kept runs
   made again (their figures change with the draw); say for each what changed.
3. Decision B: the README.
4. `tests/breaks.py` never writes `controls/breaks/baseline.txt`, or any kept file, from a baseline that
   failed (the last part of finding 3): the kept file changes only when the baseline passes, and a test of
   the harness holds it.
5. Finding 8: the README's sentences about the table stub, corrected from its kept run pair by pair; the
   README's commands written as `gates/run` runs them (with `-B`), or the count's dependence on it said; and
   for every kept run, which machine made it and when, in a file beside the runs that the gate does not
   print (so the comparison of a kept run with a fresh one is unchanged).
6. Tests and deliberate breaks for every new line of A (each kind's factor used where it should be, the
   expected ratio of a sum, the 0.30 apart, the two new failing flows), each caught by a named test that
   passed on the unchanged copy. The counts and the harness's last line, and that line kept in the tree.

## What you must not do

- Add no pass line and change no number of one.
- Nothing outside `calib/gate/`. `gates/parcels.json`, `spec/budget.py` and `spec/targets.json` are the
  lead's: report the new hash and each new or changed control's registry entry in full.
- No run of yours may finish between 08:25 and the release of desktop booking B0907 (expected about 09:50
  on 2026-12-10). Aibox is crowded: at most two busy processes; book ten minutes or more as `OpenPHY/GX5`.

## Report

Your last message, headed `# GX5 report: gate X round 5`: the commit; the gate's hash; the kinds the copier
tells apart on each kit and which structure each feeds; Magic's measured ratios at three seeds beside what
the gate expects; what is held and what is only reported, with why; each kept run's last line; the tests'
and the harness's counts and last lines; each control's registry entry; every place this brief did not fit
the gate as you found it; what is unverified. End your commit message with your own session's
`Co-Authored-By` line.
