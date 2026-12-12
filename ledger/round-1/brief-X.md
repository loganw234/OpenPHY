NOT YET GIVEN TO ANYONE. Written by the lead on 2026-12-10 from brief-X.draft.md, against gate X's README on
the seam branch (seam-3, gate X of round 4, hash bfea4f12...). Still to fill before dispatch, each marked
TO FILL below: BASE (the commit of main the worktree is cut from), the gate's hash at BASE, and what the second
verifier (WX2) found. If the gate changes again after WX2, every statement here is read against its README
again.

You are parcel **X** of OpenPHY's round 1. Your worktree is `C:\Users\logan\source\repos\OpenPHY-parcels\X`
(branch `parcel-X`), a git worktree of `C:\Users\logan\source\repos\OpenPHY`, branched from `main` at commit
`BASE` (TO FILL). **Check that first**: `git log --oneline -1` must show that commit. If it does not, stop and
say so. The repository has no remote and must not get one.

Read, in this order: `brief-parcels-common.md` and `brief-machines-2.md` (both in
`C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\`), then this file.

## What parcel X is

The extraction flow, and the check of whether an open extractor can be believed. OpenPHY's cells are judged
at the schematic in round 1; what they are worth after layout depends on an extractor's capacitances and
resistances being right, and on the open kits those have been wrong by large factors before. Parcel X builds
`calib/flow.py`: one way to run each extractor the image has (Magic, KLayout's PEX) on each kit, and says for
each pair of extractor and kit whether it offers it and, if so, passes the gate's comparisons. The
second-wave layout parcel may only make claims from an extractor you have passed with its coupling checked.
An extractor passed wrongly is worse than none.

## Start here

1. `PLAN.md`: section 6, the row for **X** in the table of parcels, and section 6's opening. Section 2,
   item 10 (what exists for SG13G2) and decision D13 (what may be claimed before silicon).
2. `calib/gate/README.md`, all of it. It is the contract: the three commands of `calib/flow.py` and what each
   writes, the structures the gate draws and how their sizes are drawn anew on every run, the allow-list your
   netlists are read against, the second script (`calib/ring.py`) and the file of what you claim passed
   (`calib/passed.json`), each check and its line, what the gate cannot see, what it does not check, the
   stubs. Where this brief and the README differ, the README is the contract: tell the lead of the difference.
3. `calib/gate/check.py`, `strict.py` (the netlist reader), `doubling.py` (how the gate makes a copy of an
   extraction file with its capacitance figures multiplied, to see that your figures follow the file),
   `fieldsolve.py`, `layout.py`, `authority.json`, `spec/targets.json` (`pass_lines.X`).
4. The gate writers' ledgers, `GX.md` and `GX4.md` in the ledger directory: the last three entries of each.
   They are reports, not instructions.

## Files you own

- `calib/flow.py`, `calib/ring.py`, `calib/passed.json`, with any helper modules under `calib/`.
- `calib/tests/`: your tests. `calib/README.md`: what the flow is, which extractor versions it was run with,
  what each test holds, and what nothing holds.

Not yours: `calib/gate/` (the gate, with the ring's tie, which is the lead's own command) and everything
outside `calib/`.

## What is already known. Verify it, do not trust it

1. **The four comparisons**, per extractor and kit: (a) a plate capacitor per area against a hand figure from
   the stack (67.226 aF per square micron for SG13G2's Metal2 over Metal1; on sky130A a report only, since the
   kit's files hold no permittivity); (b) a long wire's resistance against sheet resistance times squares;
   (c) a minimum-width wire's capacitance; (d) a coupled pair at minimum spacing against the gate's own field
   solve (SG13G2 only; on sky130A the best result is therefore `passed, coupling unchecked`). Lines of 10
   percent, from `pass_lines.X`.
2. **On SG13G2, (c) is held against the gate's field solve and not the kit's technology LEF.** That is a
   departure from the plan's row, made by the lead after the figures were seen, and the owner's to overrule:
   the LEF's figure for the wire is 68.78 aF/um, the field solve gives 84.75, and Magic's extraction in the
   kept run is 0.1 percent from the solve. The README says plainly how little this shows: Magic's own file
   gives 84.77 aF/um for that wire, so (c) mostly shows that the extractor read the kit's file, on both kits.
   On sky130A the LEF is the reference, as the plan says. If your figures say the departure is wrong, show
   them.
3. **A plate figure wrong by about a hundred times has been reported for an open flow in 2026.** The gate
   prints whether it sees it at the pinned versions (the gate writers' runs did not: Magic 8.3.706 gave the
   plate at 1.000 times the hand figure). If you meet it, the pair of extractor and kit is `not_offered` with
   the reason, or fails honestly: it is not corrected by a factor in your flow.
4. **The flow must use the files it is handed, and must work from the layout it is handed.** Every run of the
   gate draws, from one seed, the size of each of its five structures and a factor between 1.50 and 3.00. It
   copies each extraction file you name with every capacitance figure multiplied by that factor, hands the
   copies in through `replace.json`, and extracts every structure again: the plate per area, the wire's
   capacitance, the pair's coupling and the long wire's capacitance must each move by the factor within 10
   percent, and the long wire's resistance must stay where it was within 10 percent. Your flow learns the
   sizes only from the GDS. A flow that carries figures of its own, answers a cell by its name, reads the
   kit's file from a fixed path whatever it is handed, or scales what it returns, fails. The plan's row says
   "doubled"; the drawn factor in its place is the lead's decision after the first verifier's finding, and
   the owner's to overrule.
5. **The judged run draws anew each time.** The registered controls carry `--seed 25`; the command that
   judges you carries no seed. So your flow has to pass at any draw, and one passing run of yours is one
   draw. Run the gate at no fewer than five seeds of your own choosing (`--seed N`), keep each run's last
   line and its `report draw` line, and report every one, the failures included.
6. **KLayout-PEX cannot pass today, and that is not yours to mend.** Neither kit in the image holds a
   KLayout-PEX file: its catalogs are in its own Python package, which is not the kit and not in
   `env/manifests`, so a KLayout-PEX offer names a file the gate holds no hash for. Offer it and let the gate
   report what it finds, or declare it `not_offered` with that reason; say in your report what the lead would
   have to pin for it to be judged. Do not copy its catalogs into the tree, and do not name a file of your
   own as the kit's.
7. **What you may claim.** For each pair you either do not offer it, with a reason, or you offer it and the
   gate finds what it finds. `calib/passed.json` holds one record for every pair the gate finds passing, with
   the result the gate printed, and none for anything else; a claim stronger or weaker than the finding, or a
   finding with no record, fails by name. The `evidence` path in it is your word and proves nothing by itself
   (README, "A kept run").
8. **The ring.** `calib/ring.py predict` writes your predicted period of the published gf180 ring at each of
   the 14 measured taps. It has no pass line and nothing in it can fail the gate; the tie (`calib/gate/tie.py`)
   is the lead's command, run after you report. Say how each period was got (extraction and simulation, of
   what, with which models and corner), and do not state the measured fit as a prediction: the lead's passing
   stub does exactly that and says so.

## What the gate's verifiers found

The first verifier (WX, 2026-12-10) passed the whole gate with a table that ran no extractor: it answered
each cell by its name with the gate's own reference figures and doubled its plate when handed `replace.json`.
Round 4 closed that with the draw (item 4 above; the table is now a failing control). WX also appended a
passing verdict to the file the gate's output was going to; the gate now refuses to run with its output or
error in a regular file, and the verdict that counts is the one `gates/run` reads through a pipe.

What the README says the gate still cannot see, and so what your verifier will look for in your source: a
flow that reads the drawn layout and the changed file and computes the figures itself, under an extractor's
name. The extractor's name and version text are your flow's word. **A verifier will read `calib/flow.py` to
see that every figure in a netlist comes from the named extractor's run on the handed layout, and will run
the extractor by hand on one structure to compare.** Make that reading easy: one place where each extractor
is called, its command line and deck in the README, nothing between its output and the netlist you return
but what the allow-list forces (say what that is, card by card).

TO FILL from the second verifier's report (WX2): which further weaknesses were mended at the seam, and which
remain and are yours to hold with tests of your own.

## The trap that would be a silent wrong answer

The gate's structures are five simple shapes whose answers the gate knows. An extractor set up to be right on
a plate, a straight wire and a parallel pair can still be wrong on what a real cell has: a wire over
polysilicon and under a third metal, a jog, a via stack, fringe to a neighbour on another layer. The gate
does not see those. So: say in your README exactly which options, decks and modes each extractor is run with
and why, run each extractor on at least two structures of your own that the gate does not draw (with a hand
or field-solve figure of your own beside each), and report where the two extractors disagree with each other
by more than the gate's lines. A disagreement between Magic and KLayout on a real structure, with neither
checked, is a finding the layout parcel needs before it starts. The gate's own kept run already shows one
such thing: with the file's figures multiplied by 2.46, the pair's capacitance to everything but its partner
moved by 2.602 on sky130A and 2.684 on SG13G2, because Magic's fringe-shielding model does not scale with the
file. Find out what that model does to a wire between two neighbours, and say.

## Running

From the root of your worktree, on aibox (see `brief-machines-2.md`; nothing of this parcel runs on the
desktop beyond a script of a few seconds; the extractors, FasterCap and ngspice are in the image only):

    OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I calib/gate/check.py
    OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I calib/gate/check.py --seed 7
    OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I calib/gate/check.py --only inputs,solve
    OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I gates/run --no-tests

The gate takes a few minutes. A part run gives no verdict. To keep a run, redirect the output of `env/run`
on the machine that sends it (`... > somefile.txt` after the whole command): inside the image the gate's
output is then a pipe. Do not redirect inside the image; the gate refuses to run with its output in a file.

## Report

As `brief-parcels-common.md` says, and in addition: a table of every pair of extractor and kit with offered
or not, the extractor's version, and the four comparisons' figures at each seed you ran; the changed-file
control's ratios at each seed; and for your own extra structures, each extractor's figure beside your
reference.
