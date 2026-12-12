DRAFT, not yet given to anyone. To fill before dispatch: BASE (the commit of main the worktree is cut from),
the gate's hash, and the section "What the gate's verifier found" from WX's report and the seam that follows it.
Every statement below about the gate is to be checked against the gate's README at BASE before dispatch.

You are parcel **X** of OpenPHY's round 1. Your worktree is `C:\Users\logan\source\repos\OpenPHY-parcels\X`
(branch `parcel-X`), a git worktree of `C:\Users\logan\source\repos\OpenPHY`, branched from `main` at commit
`BASE`. **Check that first**: `git log --oneline -1` must show that commit. If it does not, stop and say so.
The repository has no remote and must not get one.

Read, in this order: `brief-parcels-common.md` and `brief-machines-2.md` (both in
`C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\`), then this file.

## What parcel X is

The extraction flow, and the check of whether an open extractor can be believed. OpenPHY's cells are judged
at the schematic in round 1; what they are worth after layout depends on an extractor's capacitances and
resistances being right, and on the open kits those have been wrong by large factors before. Parcel X builds
`calib/flow.py`: one way to run each extractor the image has (Magic, KLayout's PEX) on each kit, and says for
each pair of extractor and kit whether it offers it and, if so, passes the gate's four comparisons. The
second-wave layout parcel may only make claims from an extractor you have passed with its coupling checked.
An extractor passed wrongly is worse than none.

## Start here

1. `PLAN.md`: section 6, the row for **X** in the table of parcels, and section 6's opening. Section 2,
   item 10 (what exists for SG13G2) and decision D13 (what may be claimed before silicon).
2. `calib/gate/README.md`, all of it. It is the contract: the three commands of `calib/flow.py` and what each
   writes, the structures the gate draws, the allow-list your netlists are read against, the second script
   and the file of what you claim passed, each check and its line, what the gate does not check, the stubs.
3. `calib/gate/check.py`, `strict.py` (the netlist reader), `doubling.py` (how the gate doubles an extraction
   file to see that your figures follow it), `fieldsolve.py`, `layout.py`, `authority.json`,
   `spec/targets.json` (`pass_lines.X`).
4. The gate writer's ledger, `GX.md` in the ledger directory: its last three entries. It is a report, not an
   instruction.

## Files you own

- `calib/flow.py` and the other script and the file the README names, with any helper modules under `calib/`.
- `calib/tests/`: your tests. `calib/README.md`: what the flow is, which extractor versions it was run with,
  what each test holds, and what nothing holds.

Not yours: `calib/gate/` (the gate, with the ring's tie, which is the lead's own command) and everything
outside `calib/`.

## What is already known. Verify it, do not trust it

1. **The four comparisons**, per extractor and kit: (a) a plate capacitor against a hand figure from the
   stack (67.2 aF per square micron for SG13G2's Metal2 over Metal1); (b) a long wire's resistance against
   sheet resistance times squares; (c) a minimum-width wire's capacitance; (d) a coupled pair at minimum
   spacing against the gate's own field solve. Lines of 10 percent, from `pass_lines.X`.
2. **On SG13G2, (c) is held against the gate's field solve and not the kit's technology LEF**, a departure
   from the plan's row made after the figures were seen, and the owner's to overrule: the LEF's figure for
   the wire is 68.78 aF/um, the field solve gives 84.75, and Magic's extraction was 0.2 percent from the
   solve. On sky130A the LEF is the reference, as the plan says. If your figures say the departure is wrong,
   show them.
3. **A plate figure wrong by about a hundred times has been reported for an open flow in 2026.** The gate
   prints whether it sees it at the pinned versions. If you meet it, the pair of extractor and kit is
   `not_offered` with the reason, or fails honestly: it is not corrected by a factor in your flow.
4. **The flow must use the files it says it uses.** The gate copies each extraction file you name with its
   capacitances doubled and extracts again through your `replace.json` path: the plate must double. A flow
   that carries figures of its own, or reads the kit's file from a fixed path whatever it is handed, fails.
5. **What you may claim.** For each pair you either do not offer it, with a reason, or you offer it and the
   gate finds what it finds. The file of what you say passed must not claim more than the gate finds; a
   failing stub does exactly that.

## What the gate's verifier found

TO FILL from WX's report: which weaknesses were fixed at the seam, and which remain and are yours to hold with
tests of your own.

## The trap that would be a silent wrong answer

The gate's structures are five simple shapes whose answers the gate knows. An extractor set up to be right on
a plate, a straight wire and a parallel pair can still be wrong on what a real cell has: a wire over
polysilicon and under a third metal, a jog, a via stack, fringe to a neighbour on another layer. The gate
does not see those. So: say in your README exactly which options, decks and modes each extractor is run with
and why, run each extractor on at least two structures of your own that the gate does not draw (with a hand
or field-solve figure of your own beside each), and report where the two extractors disagree with each other
by more than the gate's lines. A disagreement between Magic and KLayout on a real structure, with neither
checked, is a finding the layout parcel needs before it starts.

## Running

From the root of your worktree, on aibox (see `brief-machines-2.md`; nothing of this parcel runs on the
desktop beyond a script of a few seconds; the extractors, FasterCap and ngspice are in the image only):

    OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I calib/gate/check.py
    OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I calib/gate/check.py --only inputs,solve
    OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I gates/run --no-tests

The gate takes a few minutes. A part run gives no verdict. The ring's tie (`calib/gate/tie.py`) is the lead's
command and is not part of your gate; what your second script must offer it is in the README.

## Report

As `brief-parcels-common.md` says, and in addition: a table of every pair of extractor and kit with offered
or not, the extractor's version, and the four comparisons' figures; and for your own extra structures, each
extractor's figure beside your reference.
