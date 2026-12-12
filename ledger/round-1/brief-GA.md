# Gate-writer GA: the gate for parcel A (process profile)

Your name is **GA**. Worktree `C:\Users\logan\source\repos\OpenPHY-parcels\gate-A`, branch `gate-A`.
Ledger `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\GA.md`. Scratch
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\GA\`. Read
`...\scratchpad\round1\brief-gates-common.md` first; it holds for you whole.

## The parcel your gate judges

Parcel A builds "a tool that reads a kit's timing, layer and device files and writes its profile" and owns
`tools/profile/` and `profiles/`. Your gate lives at `tools/profile/gate/`. The plan's row for A:

> (1) For each kit, three table lookups worked by hand by the lead from the pinned file: the tool agrees
> within 0.1 percent, and refuses a lookup outside the table by name. T6's delays are reported beside the
> tool's; T6 recorded no file hashes, so they are not the pass line. (2) One gate chain simulated in SPICE
> per kit is within 15 percent of the profile's delay. Outside that the gate fails and the lead decides, in
> the ledger. Authority: the hand arithmetic, and the simulator.
> Negative control: Doubling the named delay table of the named inverter at the named corner must double
> that figure. A table whose axes are in the other order, with values that differ across the diagonal,
> must still read right.

`spec/targets.json` `pass_lines.A`: `lookup_within_percent` 0.1, `spice_within_percent` 15.0.

The three kits are in `env/kits.json` (`ihp-sg13g2`, `sky130A`, `gf180mcuD`), with the files this project
reads from each and their hashes in `env/manifests/`. A profile is a JSON file that `spec/profile.py` loads
(`spec/profile.schema.json`; `tests/fixtures/profile_good.json` is a valid one). T6's delays are in
`research/FINDINGS.md` (search "T6"; around the lines on Liberty tables).

## What the gate must hold (design it; these are the properties)

1. **Three lookups per kit, worked by hand.** Nine in all. For each: the pinned timing file (path inside the
   image and its hash from the manifest), the cell, the pins, the arc and table, the corner, the input
   transition and the load. Between them cover: a point between grid points in both axes (bilinear
   interpolation), a point on the grid, a rise and a fall, more than one cell, and each kit's slow corner
   (the corner every claim in this project is made at). Take the raw numbers out of the file with text
   tools, not with a Liberty parser, and show the arithmetic in `authority.json` so it can be redone with a
   calculator. **The checker confirms that the numbers the authority quotes are still in the pinned file**
   (so the authority cannot drift from the file), and then compares the parcel's tool with the hand result
   to `lookup_within_percent`.
2. **Outside the table.** A lookup beyond either axis is refused by name (no extrapolation, no clamping).
   Fix the name of the error and what its message must contain.
3. **The plan's two controls, as checks on the parcel's tool.** Your gate writes a copy of one timing file
   in which the named delay table of the named inverter at the named corner is doubled, runs the tool on
   it, and the figure must double (to the same 0.1 percent). And a copy in which one table's axes are in the
   other order (the template's variables and both index lines exchanged, the values transposed, on a table
   whose values differ across the diagonal): the tool must still read the same value as from the original.
4. **The profile.** The tool writes a profile for each kit; your gate loads it through `spec/profile.py`
   (which validates it) and fails by name if it does not load. Say what the tool's command is.
5. **One gate chain in SPICE per kit, within 15 percent of the profile's delay.** This is the hard part, and
   the plan's row leaves it loose. **Define "the profile's delay" exactly** (which cell, what load, what
   input transition, rise, fall or their mean, which corners) so the profile's `gate_delay_ps` and your
   SPICE chain measure the same thing, and write that definition in the README as the parcel's contract.
   Simulate with `sim/spice.py` at each corner the profile names. What the lead already saw, alone and
   unverified, in `sim/smoke.py`: an inverter loaded by four of itself comes out at 78.2 ps on SG13G2 (tt,
   1.2 V), 77.3 ps on sky130A and 157.0 ps on gf180mcuD's 5 V library, against Liberty-derived figures of
   61.4, 80 and 250 ps whose load and slew were not the same, so those ratios (1.27, 0.96, 0.63) mean
   little. Compare like with like. **If like for like is still outside 15 percent on a kit, that is a
   finding, not a problem to tune away**: the gate fails there, you report the figures and what you ruled
   out (the wrong corner file, the supply, the temperature, wire parasitics in the cell netlist, the
   transition's definition points), and the lead decides. Do not widen the line.
6. **T6's delays** printed beside the tool's, as `report` lines.

The row's words "layer and device files": the profile also carries metal and device figures, and the row
gives them no check. Say so under "does not check", and if you see a cheap honest check (say, two figures
per kit against the technology LEF's own text, by hand), put it under `proposed_pass_lines`.

Fix the parcel's interface and write it in the README: the function the gate calls for one lookup (its
arguments, units and return), the command that writes a profile, and the error for outside the table. Note
what format each kit's timing files have in the image (plain or compressed, one file per corner or not).

## Stubs

- Must fail: a tool that reads a table's axes in file order without looking at which variable each is. It
  must fail the exchanged-axes check and nothing else.
- Must fail: a tool that clamps a lookup outside the table instead of refusing.
- Must pass: a small correct tool, the lead's. It need handle only what the gate asks.

Your gate needs the image (kit files, ngspice): run it through `env/run`. A whole run should take a few
minutes; say how long.
