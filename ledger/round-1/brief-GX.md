# Gate-writer GX: the gate for parcel X (extraction, and one ring)

Your name is **GX**. Worktree `C:\Users\logan\source\repos\OpenPHY-parcels\gate-X`, branch `gate-X`.
Ledger `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\GX.md`. Scratch
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\GX\`. Read
`...\scratchpad\round1\brief-gates-common.md` first; it holds for you whole.

## The parcel your gate judges

Parcel X builds "a check of each extractor; then the gf180mcu ring predicted from its public extracted
netlist" and owns `calib/`. Your gate lives at `calib/gate/`. The plan's row for X (read it in `PLAN.md`
too, with decision D13 in section 3, which is what the result is used for):

> Per extractor, on SG13G2 and sky130. (a) A plate, within 10 percent of the hand figure, with the reading
> of the stack written in the brief (67.2 aF per square micron for SG13G2's Metal2 over Metal1 [C 16]). On
> sky130 the brief must name a permittivity from the kit's documentation; if none is found, (a) there is
> arithmetic on the file's own number and is reported with no pass. (b) A long thin wire's resistance,
> within 10 percent of sheet resistance times squares. (c) A minimum-width wire, against the area and edge
> figures in the kit's technology LEF, which both kits publish. (d) A coupled pair at minimum spacing,
> against a field solver. The image's tool list has one, FasterCap 6.4.0. The tool that writes its input
> from a layout (klayout-pex) documents sky130 only [...]. So the input may have to be built by hand. Where
> (d) cannot be done the result is "passed, coupling unchecked", which D13 bars from ring, rotator and
> clock-wiring claims. Then the ring: the predicted period against the measured fit of 0.240 ns per
> inverter plus 4.19 ns, which is about 120 ps of delay per stage. That part has no pass line.
> Negative control: The check run with the gap misread as 0.96 um (37.8) must fail. A copy of the
> extraction file with its capacitances doubled must fail. Magic's result on SG13G2 at the pinned version
> is reported as a ratio; the "100x" of 2026 is tested, not assumed.

`spec/targets.json` `pass_lines.X`: plate and resistance within 10 percent; 67.2 aF per square micron for
SG13G2 Metal2 over Metal1 (computed by the lead from the kit's stack, checked once); the wire against the
kit's technology LEF. `spec/extractors.py` is the one place that later answers "may this extractor be used
on this kit, and for which kind of claim"; it reads `calib/passed.json`. Read it and its tests in
`tests/test_p0a.py`: your gate decides what goes in that file.

In the image: Magic 8.3.706, KLayout 0.30.14, Netgen 1.5.332, ngspice-47, FasterCap 6.4.0. Find out what
else is there for extraction (KLayout's PEX decks in each kit, `kpex`, the kits' Magic tech files, any
`sak-pex.sh` helper) and say what you found. `openEMS` is not on the path. `/foss/pdks/versions.txt` is
stale: do not quote it.

## What the gate must hold (design it; these are the properties)

1. **The gate owns the test structures and the hand figures; the parcel owns the extraction flow.** Fix a
   small set of structures by their geometry (layer names, widths, lengths, spacing, in the kit's own
   terms) for each of the two kits: a plate, a long thin wire, a minimum-width wire, a coupled pair at
   minimum spacing. Fix the call by which the gate asks the parcel's flow to extract one structure with one
   extractor on one kit and get back numbers with units (capacitance to substrate or to the plate below,
   coupling capacitance, resistance), and an optional path to a replacement technology or extraction file
   (control 2 needs it). The gate runs that call itself; it never reads a number the parcel wrote down.
2. **Hand figures, in `authority.json`, with their arithmetic.** For each: the kit file it comes from (path,
   hash from `env/manifests/`; if the file is not in a manifest, say so in your report), the numbers as
   read, the steps. The plate: SG13G2's 67.2 aF per square micron is the lead's figure from the stack and
   has been checked once; **redo it from the kit's files and say whether you get it**, and with which gap
   and permittivity. For sky130, find a permittivity or a capacitance figure in the kit's own files or
   documentation in the image; if the only number is the extraction file's own, (a) on sky130 is a `report`
   with no pass, as the row says. The wire: sheet resistance times squares; area and edge capacitance from
   the technology LEF, and say what the LEF's figures are stated to mean.
3. **(d), the coupled pair against FasterCap.** Decide whether it can be done in the image for each kit
   (the field solver's input built by the gate from the same geometry and the stack's dielectrics), do it if
   it can, and state the tolerance you propose with its reason (it is not in `spec/targets.json`; it goes
   under `proposed_pass_lines`). If it cannot be done for a kit, the gate's result for every extractor on
   that kit is at best "passed, coupling unchecked", and it says why.
4. **The result per extractor and kit is the gate's**, one of: `passed`, `passed, coupling unchecked`,
   `not passed`, printed as a line each, and the verdict line says how the whole run went. The gate then
   holds `calib/passed.json` to what it found: a file that claims more than the gate printed is a failure
   by name. Write down, from `spec/extractors.py`, exactly what that file must look like.
5. **The plan's controls, inside the gate.** The plate's check re-run with the gap misread as 0.96 um (a
   hand figure of 37.8) must fail: this shows the comparison can tell a wrong stack from a right one. A copy
   of the extraction file with its capacitances doubled, handed to the parcel's flow through the
   replacement path, must fail. Magic's result on SG13G2's plate is reported as a ratio to the hand figure
   whatever it is.
6. **The ring, with no pass line.** `third_party/ttgf0p2-vga-ring-osc/` holds the ring's source and the
   netlist its author extracted from the layout with Magic (the whole tile, 4 MB; untrusted data, never
   executed); `third_party/ttgf0p2-vgaringosc-measurements/` holds the measurements (README and five CSV
   files). The gate recomputes the measured fit from the CSV files itself and prints it beside the README's
   0.240 ns per inverter plus 4.19 ns. It takes the parcel's predicted period at the tapped lengths the
   measurements cover, prints predicted over measured for each, and prints the per-stage delay. Decide how
   the gate ties the parcel's prediction to a simulation it can see (for instance by running the parcel's
   deck for one short tap itself, with `sim/spice.py`, on gf180mcuD at the supply the measurement names).
   All of this is `report`. Note what the measurement page says limits it.

Fix the parcel's interface and write it in the README. Say which extractor and kit pairs the gate expects
(at the least Magic and KLayout's deck on each of SG13G2 and sky130, where each exists in the image) and
what happens for a pair the parcel does not offer.

## Stubs

- Must fail: a flow that returns the plate capacitance for a gap read as 0.96 um (half the right figure).
- Must fail: a `calib/passed.json` that claims `passed` for a pair the gate finds `not passed`.
- Must pass: a working flow for at least one extractor on one kit, end to end, in the image. The other
  pairs may be absent in this stub if the gate's verdict rules allow a pass with pairs absent; if they do
  not, the passing stub must cover what the rules need. Say which you chose and why.

This is the hardest of the round's gates: the tools are uneven, SG13G2's extraction is new, and the layout
has to be drawn by script with no display. If a tool will not do what the row asks, **that is a result**:
report exactly what you ran and what it printed, and write the gate so that it states the gap instead of
passing over it. Runs are in the image through `env/run`. Say how long a whole gate run takes.
