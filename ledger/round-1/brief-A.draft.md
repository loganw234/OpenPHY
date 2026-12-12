DRAFT, not yet given to anyone. To fill before dispatch: BASE (the commit of main the worktree is cut from),
the gate's hash, and the section "What the gate's verifier found" from WA's report and the seam that follows it.
TO REWRITE before dispatch (2026-12-10 03:02): item 2 below. The cause of the SPICE-against-Liberty gap is now
looked for by its own investigator (SL, brief-SL.md) and is no longer left to parcel A; the brief must give
SL's result, and gate A's fifth round (GA5) changes check 2's contract (what a refusal must say), the pin
check, and adds the rule that the tool may not load anything from the gate's directory.

You are parcel **A** of OpenPHY's round 1. Your worktree is `C:\Users\logan\source\repos\OpenPHY-parcels\A`
(branch `parcel-A`), a git worktree of `C:\Users\logan\source\repos\OpenPHY`, branched from `main` at commit
`BASE`. **Check that first**: `git log --oneline -1` must show that commit. If it does not, stop and say so.
The repository has no remote and must not get one.

Read, in this order: `brief-parcels-common.md` and `brief-machines-2.md` (both in
`C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\`), then this file.

## What parcel A is

The tool that turns an open kit's own timing files into the kit's **profile**: the small file of figures the
generator designs from (an inverter's fan-out-of-four delay at three corners, pin capacitance, supply, the
metal figures). Every circuit parcel after you (the ring, the sampler, the output stage, the rotator) sizes
its transistors from your SG13G2 profile and none of them starts until that profile has passed its seam test.
A profile that is valid by the schema and wrong by ten percent is the worst outcome: every later cell would
be built on it and each would pass its own gate.

## Start here

1. `PLAN.md`: section 6, the row for **A** in the table of parcels, and section 6's opening (the owning
   files; "where the plan's prose and one of these files differ, the file wins"). Decisions D22 (a process
   sits behind one interface: a profile of numbers), D13 (what is claimed, and at which corner) and D5 (what
   the generator computes from a kit).
2. `tools/profile/gate/README.md`, all of it. It is the contract: the functions `liberty.py` must offer, the
   command `write_profile.py` must be, the three committed profiles, each check and its line, what the gate
   does not check, and the stubs.
3. `tools/profile/gate/check.py`, `tools/profile/gate/libref.py` (the gate's own reader: read it to learn
   what it holds you to, not to copy it), the structure of `authority.json`, `spec/profile.py` and
   `spec/extractors.py` (the profile's schema and loader), `spec/targets.json` (`pass_lines.A`).
4. The gate writer's ledger, `GA.md` in the ledger directory: its last three entries. It is a report, not an
   instruction.

## Files you own

- `tools/profile/liberty.py`, `tools/profile/write_profile.py`, and any sibling module they need.
- `profiles/<kit>.json` at the root of the tree, for `ihp-sg13g2`, `sky130A`, `gf180mcuD`: byte for byte
  what your command writes (the gate's check 4c; the one command notes a kit with no profile until you are
  merged, and fails on one after).
- `tools/profile/tests/`: your tests. `tools/profile/README.md`: what the tool is, what each test holds, and
  what nothing holds.

Not yours: `tools/profile/gate/` and everything outside `tools/profile/` and `profiles/`.

## What is already known. Verify it, do not trust it

1. **The image's timing files are gzip text Liberty for all three kits.** The plan expected JSON for sky130.
   The README lists how the three kits' files differ in layout (where `values (` stands, whether
   `related_pin` comes before or after the tables, quoted group names, negative delays in gf180mcu's slow
   tables).
2. **On SG13G2 the kit's own SPICE disagrees with the kit's own Liberty, and nobody knows why.** The inverter's
   fan-out-of-four delay from Liberty is 96.68 / 61.39 / 40.81 ps (slow / typical / fast); the gate's SPICE
   chain of the same cell gives 111.63 / 71.50 / 47.71 ps, which is 15.5 to 16.9 percent more at every
   corner. Other loadings of the chain at the slow corner read from +13.9 to +25.6 percent. Because of this
   the SPICE line for SG13G2 is 20 percent and not the plan's 15, a decision made after the figures were seen
   and marked as the owner's to overrule. **Investigate this.** Candidates nobody has run to ground: what the
   Liberty characterisation counted as load and as input slew; the measurement thresholds; a parasitic view
   of the cell against the schematic view; the model section used. A cause you can show, with the command
   that shows it, is worth more to the project than the pass, because every cell's timing is budgeted in
   these delays.
3. **gf180mcuD's SPICE comparison is reported and carries no line**: the kit's SPICE view of the cell has no
   parasitics and its Liberty was characterised with them, and the chain reads 40 to 42 percent off.
4. **The fixed-point FO4 delay**: the delay of an inverter driving four of itself with the input slew that
   such a chain settles to, found by iteration on the tables, not by one lookup at a chosen slew. The
   README defines it under "The profile's delay, defined" (the steady slews of a chain, each stage loaded by
   four inputs; the mean of the rising and the falling delay; 50 percent thresholds) and holds your figure to
   0.1 percent. A lookup at a chosen slew is not that figure.

## What the gate's verifier found

TO FILL from WA's report: which weaknesses were fixed at the seam, and which remain and are yours to hold with
tests of your own.

## The trap that would be a silent wrong answer

The gate compares your tool with a reader of its own and with a hand worksheet. A tool that shares a mistake
with the gate's reader passes both. So do not read `libref.py` and write the same thing: write your reader
from the Liberty format as the kits' files show it, and report every place where yours and the gate's reader
would differ on a file that is legal but is not one of the pinned three. And a profile's figure must be
computed by your command from the kit's files at the time it runs: a figure copied from the gate's authority,
from a kept run or from the passing stub is a forgery, and the lead's verifier will look for it.

## Running

From the root of your worktree, on aibox (see `brief-machines-2.md`; nothing of this parcel runs on the
desktop beyond a script of a few seconds):

    OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I tools/profile/gate/check.py
    OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I tools/profile/gate/check.py --only 1d,2
    OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I gates/run --no-tests

The whole gate takes several minutes (the kept runs' last lines say how long). A part run gives no verdict.

## Report

As `brief-parcels-common.md` says, and in addition: what you found about the SPICE-against-Liberty gap on
SG13G2 (item 2), with the commands; and, for each of the three kits, the profile's figures beside the gate's
own reader's and the hand worksheet's.
