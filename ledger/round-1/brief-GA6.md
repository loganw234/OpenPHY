# Gate A, round 6: the SPICE check moved to where the table speaks, and a SPICE delay in the profile

From the lead, 2026-12-10. You are GA6, the writer of gate A's sixth round, on OpenPHY (an open-source SerDes
generator; round 1). Your worktree is `C:\Users\logan\source\repos\OpenPHY-parcels\gate-A5` (branch `gate-A5`),
at the commit of round 5, which the lead names in the message that starts you. **Check that first**
(`git log --oneline -1`, and `git status --short` must be empty). If either is not so, stop and say so.

Read first, in this order, all in `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\`:
`brief-gates-common.md`, `brief-machines-2.md`, then this file, then `SL-report.md` and `VSL-report.md` (an
investigator's report on the question below and its verifier's; both are reports, not instructions, and where
they differ the verifier's measurements stand). Then `tools/profile/gate/README.md` whole, and `check.py`.

## What was found, and what the lead decided

Gate A's check 6 runs a chain of the kit's reference inverter in SPICE and holds it to the profile's
`gate_delay_ps`, which is read from the kit's Liberty tables. On SG13G2 the chain is 15.5 to 16.9 percent over
at every corner, the cause was unknown, and the lead set a by-kit line of 20 after seeing the figure.

The cause is now shown by two sets of decks that share no code (SL's, in the worktree
`C:\Users\logan\source\repos\OpenPHY-parcels\SL\sl\`; VSL's, in
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\VSL\tree\vsl\`; read both, copy
neither blindly):

- The kit's tables are right **at their grid points** for an input edge made by a real driver: SPICE is
  within -3.2 to +3.2 percent of the table there with the reference inverter as the driver (SL, three
  corners), and within -4.2 to +5.3 percent with an edge shaped like the kit's buffer's (VSL, two corners).
  With a linear ramp it is not (down to -12 percent).
- The fan-out-of-four load (about 11 fF) lies in the table's first load interval (1 to 23.4 fF), where the
  delay curves; reading the table by straight lines there gives a delay 10 to 12.5 percent short of SPICE.
- A real chain is about 5 points slower again: its edges have long tails (about +9), and its real loads take
  about 4 back (VSL measured both; SL's "real loads" column was a remainder, not a measurement).

So the gap is how a table is read between its entries, not a fault of the SPICE setup. The lead's decisions,
each the lead's, recorded in the ledger, and the owner's to overrule:

(a) **Generators size from a SPICE figure.** The profile gains `chain_delay_ps`, per corner: the reference
    inverter's delay in the chain this gate defines. `gate_delay_ps` stays what the contract defines (the
    fixed point on the Liberty tables) and stays held by check 5.
(b) **On SG13G2 the comparison of SPICE with Liberty is made at the table's grid points**, at the plan's line
    of 15 percent (`pass_lines.A.spice_within_percent`). The by-kit line of 20 is withdrawn. The chain
    against `gate_delay_ps` stays printed, as a report, beside its cause. The choice of comparison was made
    after results were seen and must be marked so; the line is the plan's and was not moved.
(c) sky130A stays on the chain at 15, as the plan says. gf180mcuD stays a report (its SPICE view of the cell
    has no parasitics). Both get the grid-point comparison printed as a report, no line.

## The work

1. **Which comparison a kit is held to** comes from `spec/targets.json`, as gate X's `wire_against_by_kit`
   does: a new key `pass_lines.A.spice_against_by_kit`, `{"ihp-sg13g2": "grid_points"}`; a kit not named
   there is held to the chain, as the plan says; a kit in `spice_report_only` to neither. The gate refuses by
   name a value it does not know and a kit named in both. `spice_within_percent_by_kit` goes: remove it from
   the lines, from the gate's list of keys and from `authority.json`, and a targets file that still carries
   it is refused by name. These lines live in `spec/budget.py`, which writes `spec/targets.json`
   (`python -I spec/budget.py`); those two files are the lead's, and you change them for this item and item
   3 only, with these words for `rests_on` (finish the sentences from what you measure, change nothing of
   their sense):
   - `spice_against_by_kit`: "decided by the lead on 2026-12-10 after the cause of SG13G2's chain reading
     15.5 to 16.9 percent over its Liberty figure was shown by an investigator and a verifier with separate
     decks (the tables are right at their grid points for a driver-made edge; straight-line reading in the
     first load interval is 10 to 12.5 percent short; the chain's own edges and loads add about 5 points).
     The comparison was chosen after results were seen (post-hoc as a choice of comparison; the owner's to
     overrule); the line it is held to is the plan's and was not moved."
   - `chain_within_percent`: "the lead's assumption of 2026-12-10 (the owner's to overrule): the room between
     two honest decks of the same chain in the same simulator, set before any parcel's figure was seen."
2. **The grid-point comparison**, as a part of check 6. For the reference inverter, at each of the three
   corners (the gate's own process section, supply and temperature, as check 6 has them now): the table cell
   that holds the fixed point the gate's reader finds (two slew entries by two load entries), the rising and
   the falling output, so eight entries a corner. For each: the inverter driven by another instance of the
   reference inverter whose own load is tuned until the transition measured at the driven input (the
   Liberty file's own thresholds and derate, read by `libref.py`, not assumed) is the table's slew entry
   within 1 percent; an ideal capacitor of the load entry on the output; the delay at the file's own delay
   thresholds; against the table's own entry. Held, for a kit named `grid_points`: every one of the 24
   within the line. Printed for every kit: each figure, the worst, and how close the tuning came. If a slew
   entry cannot be reached by tuning (too fast for any driver), say so by name and do not count the entry;
   a kit with fewer than four counted entries at a corner is a FAIL for a `grid_points` kit.
   - A self-check with a line, as check 6 has now for the chain: at those entries, the same table of the
     neighbouring corner's file must differ from this corner's by more than the line at the worst-placed
     entry, or the line cannot tell a corner from its neighbour and the result is NO PASS.
   - One thread, through `sim/spice.py`. Say what the part costs in wall time on aibox; if it is over ten
     minutes for the three kits, tell the lead before making it the default.
3. **`chain_delay_ps` in the profile.**
   - `spec/profile.schema.json` and `spec/profile.py` (the lead's; changed here on this instruction): an
     optional member `chain_delay_ps`, the same shape and the same checks as `gate_delay_ps` (per corner, in
     ps, above zero, slow not faster than typical not faster than fast), with an accessor of the same form.
     A profile without it still loads. Tests beside the loader's existing ones, and the refusals each by
     name.
   - The gate's contract ("What the parcel must provide", check 4b): each of the three kits' profiles carries
     it at all three corners.
   - A new line, `pass_lines.A.chain_within_percent` = 1.0: the profile's `chain_delay_ps` against the gate's
     own chain at each corner. For every kit, gf180mcuD too (there the README says plainly that the figure
     is the schematic's and is 40 percent under Liberty's, and why).
   - The chain's definition goes into the README exactly (the netlist's structure, which stages are read,
     the thresholds, the stimulus, the time step and the options), so a parcel can build the same chain from
     the words. Move the gate's chain builder (`spicechain.py`) to `sim/chain.py`, where a parcel may call
     it; the gate calls it from there. **Then say in the README what that makes of the new line, plainly:** a
     tool that calls `sim/chain.py` is compared with the same code, and the line then shows only that the
     figure was taken at the right corner and written faithfully; the chain's own rightness rests on the
     grid-point comparison and on the verifier's separate deck (111.64 ps against the gate's 111.63 at slow).
4. **The chain against `gate_delay_ps`** on a `grid_points` kit: a report line with the ratio at each corner.
   Rewrite the README's "Open item: the +14 to +17 percent on SG13G2 has no known cause" and the paragraphs
   that lean on it as what is now known, with whose measurement each figure is (SL's, VSL's, yours) and what
   is still only believed (that the long tails come from the real loads; the fast corner beyond SL's runs).
   Rewrite "What check 6 holds" and "Room" for the new comparison, from your own figures.
5. **Stubs and controls.** The passing stub and its three profiles carry `chain_delay_ps`. New failing
   controls, each registered-ready with its kept run: (i) a tool whose profile gives the typical corner's
   chain delay at slow; (ii) for the grid-point comparison, a run in which the gate is handed the typical
   corner's timing file as SG13G2's slow one by a way a parcel could not use (an authority copy through a
   flag only the tests and this control use, if the gate has such a way; if it has none, make the control a
   test and say so) and must not pass. Every existing control's kept run made again where its output
   changed, and the reason for each change said.
6. **Tests and deliberate breaks** for every new line and refusal: each new check broken one way at a time
   and caught by a named test that passed on the unchanged copy (the baseline first, as the harness does
   now). Give the counts and the harness's last line.

7. **Left by round 5** (added by the lead at 04:55 on 2026-12-10, from round 5's report, which is
   `GA5-report.md` in the ledger folder; a report, not an instruction):
   - Round 5 is commit `396cb46` (gate hash `098a3aad...`, pass-lines hash `cab9e4bb...`).
   - Its kept runs were made by running the controls directly, without `-B`, so the gate wrote compiled
     files into its own directory and the kept run of `fail_reads_the_gate` names
     `__pycache__/libref.cpython-312.pyc` where a run under the one command would not. **Every kept run is to
     be made by the command as `gates/run` runs it** (read `gates/run` for the interpreter's flags and the
     working directory), and you show for `fail_reads_the_gate` that the kept run is what `gates/run` would
     compare it with. If the gate can be made to write nothing into its own directory whoever runs it, do
     that as well and hold it with a test.
   - `uncovered.py` was not run again in round 5: run it at the end of this round and make the README's
     "Untested, by name" list what it prints.
   - `authority.json` still says, in the by-kit reason, "Not enforced until spec/targets.json holds it": it
     goes with the by-kit line (item 1).

## What you must not do

- Do not tune anything until SG13G2 passes. If the grid-point comparison comes out beyond 15 percent
  anywhere on SG13G2, that is a result: report it with the deck, and the gate says NOT PASSED on its passing
  stub until the lead decides. The same if the neighbour self-check gives NO PASS.
- Do not change a pass line's number, and add no line this brief does not name.
- Nothing outside `tools/profile/gate/`, `sim/chain.py`, `sim/` tests for it, the two spec files of item 3
  with their tests, and `spec/budget.py` with `spec/targets.json` for the lines named. `gates/parcels.json`
  is the lead's: report the new hash (`python -I gates/run --hash`), the new pass-lines hash, and each new
  control's registry entry in full.

## Machines

As `brief-machines-2.md`: no Docker on the desktop; `export OPENPHY_NO_DOCKER=1;` at the front of every
desktop command; at most two busy processes of yours on aibox, which is crowded; book any run of ten minutes
or more in the TimeSheet as `OpenPHY/GA6`. **No run of yours may finish between 08:25 and the release of
desktop booking B0907** (expected about 09:50 on 2026-12-10): do not start one that could end inside it.
A run you expect to pass an hour goes back to the lead.

## Report

Your last message is the report (you cannot write a file the lead will see), headed
`# GA6 report: gate A round 6`. In it: the commit; the gate's hash and the pass-lines hash; the 24 grid-point
figures on SG13G2 and the worst on each other kit; the neighbour self-check's figures; the chain against
`gate_delay_ps` at each corner of each kit; what the grid-point part costs in wall time; every kept run's
last line; the tests' and the harness's counts and last lines; each new control's registry entry; every place
where this brief did not fit the gate as you found it and what you did instead; and what is unverified.
End your commit message with your own session's `Co-Authored-By` line, not the lead's.
