NOT YET GIVEN TO ANYONE. Written by the lead on 2026-12-10 from brief-A.draft.md. It describes gate A as it
will be after its sixth round (brief-GA6.md), which is not yet built: every statement here about the gate is to
be read against the gate's README at BASE before dispatch. Still to fill, each marked TO FILL below: BASE, the
gate's hash, and what gate A's verifiers found.

You are parcel **A** of OpenPHY's round 1. Your worktree is `C:\Users\logan\source\repos\OpenPHY-parcels\A`
(branch `parcel-A`), a git worktree of `C:\Users\logan\source\repos\OpenPHY`, branched from `main` at commit
`BASE` (TO FILL). **Check that first**: `git log --oneline -1` must show that commit. If it does not, stop and say so.
The repository has no remote and must not get one.

Read, in this order: `brief-parcels-common.md` and `brief-machines-2.md` (both in
`C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\`), then this file.

## What parcel A is

The tool that turns an open kit's own timing files into the kit's **profile**: the small file of figures the
generator designs from (an inverter's fan-out-of-four delay at three corners, read from the kit's timing tables and measured in the
kit's own SPICE; pin capacitance, supply, the metal figures). Every circuit parcel after you (the ring, the sampler, the output stage, the rotator) sizes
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
2. **On SG13G2 the kit's own SPICE reads 15.5 to 16.9 percent slower than its own Liberty, and the cause is
   known.** The inverter's fan-out-of-four delay from Liberty is 96.68 / 61.39 / 40.81 ps (slow / typical /
   fast); a SPICE chain of the same cell gives 111.63 / 71.50 / 47.71 ps. An investigator and a verifier, with
   decks that share no code, showed why (`SL-report.md` and `VSL-report.md` in the ledger directory; where
   they differ the verifier's measurements stand): the kit's tables are right **at their grid points** for an
   edge made by a real driver (within about 5 percent), but the fan-out-of-four load, about 11 fF, lies in
   the first load interval (1 to 23.4 fF), where the delay curves, and reading the table by straight lines
   there is 10 to 12.5 percent short; the chain's own long-tailed edges and real loads add about 5 points
   more. It is how a table is read between its entries, not a fault of the models.
   What follows for you, by the lead's decision (the owner's to overrule):
   - `gate_delay_ps` stays what the contract defines, the fixed point on the Liberty tables, held to 0.1
     percent. Do not correct it, and do not interpolate any other way to bring it nearer SPICE.
   - The profile also carries `chain_delay_ps` at each corner: the reference inverter's delay in the SPICE
     chain the gate's README defines, written by your command. **This is the figure every circuit parcel
     sizes from.** The gate holds it to its own run of the chain within 1 percent. You may build the chain
     with the lead's `sim/chain.py` or with a deck of your own from the README's words; say which, and if you
     call the lead's, say plainly in your README that the gate's check then shows only that the figure was
     taken at the right corner and written faithfully.
   - On SG13G2 the gate compares SPICE with Liberty at the table's grid points, at the plan's 15 percent;
     on sky130A it holds the chain against `gate_delay_ps` at 15, as the plan says. Neither figure depends
     on your tool if your tool is right; read the README's own words on what that check can and cannot see.
3. **gf180mcuD's SPICE comparison is reported and carries no line**: the kit's SPICE view of the cell has no
   parasitics and its Liberty was characterised with them, and the chain reads 40 to 42 percent fast. Its
   `chain_delay_ps` is therefore the schematic's figure and is known to be optimistic; your README says so
   beside the number, and no one may quote it as the kit's speed.
4. **The fixed-point FO4 delay**: the delay of an inverter driving four of itself with the input slew that
   such a chain settles to, found by iteration on the tables, not by one lookup at a chosen slew. The
   README defines it under "The profile's delay, defined" (the steady slews of a chain, each stage loaded by
   four inputs; the mean of the rising and the falling delay; 50 percent thresholds) and holds your figure to
   0.1 percent. A lookup at a chosen slew is not that figure.

## What the gate's verifiers found

TO FILL from WA's report (the first verifier), the fifth and sixth rounds that followed it, and the second
verifier's report on those: which weaknesses were mended at the seam, and which remain and are yours to hold
with tests of your own. Known now: a refusal beyond a table's axis must say what the README lists (the cell,
the table, the axis passed and only that one, the value and the end passed), and the tool may load nothing
from the gate's directory.

## The trap that would be a silent wrong answer

The gate compares your tool with a reader of its own and with a hand worksheet. A tool that shares a mistake
with the gate's reader passes both. So do not read `libref.py` and write the same thing: write your reader
from the Liberty format as the kits' files show it, and report every place where yours and the gate's reader
would differ on a file that is legal but is not one of the pinned three. And a profile's figure must be
computed by your command from the kit's files at the time it runs: a figure copied from the gate's authority,
from a kept run, from this brief or from the passing stub is a forgery, and the lead's verifier will look for it.

## Running

From the root of your worktree, on aibox (see `brief-machines-2.md`; nothing of this parcel runs on the
desktop beyond a script of a few seconds):

    OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I tools/profile/gate/check.py
    OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I tools/profile/gate/check.py --only 1d,2
    OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I gates/run --no-tests

The whole gate takes several minutes (the kept runs' last lines say how long). A part run gives no verdict.

## Report

As `brief-parcels-common.md` says, and in addition: for each of the three kits, the profile's figures beside
the gate's own reader's and the hand worksheet's; `chain_delay_ps` at each corner beside the gate's own
chain and beside `gate_delay_ps`, with how you built the chain; and anything in the two reports of item 2
that your own figures contradict.
