# Gate-writer GF2: the gate for parcel F2 (the sampler)

Your name is **GF2**. Worktree `C:\Users\logan\source\repos\OpenPHY-parcels\gate-F2`, branch `gate-F2`.
Ledger `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\GF2.md`. Scratch
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\GF2\`. Read, in this order,
`...\scratchpad\round1\brief-gates-common.md` and `...\scratchpad\round1\brief-gates-cells.md`; both hold
for you whole.

## The parcel your gate judges

Parcel F2 builds "a clocked comparator, as a generator" and owns `cells/sampler/`. Your gate lives at
`cells/sampler/gate/`. Read its row in `PLAN.md` section 6 (the table under "First wave"), decision D4 in
section 3 (four data samplers and four edge samplers, each clocked at a quarter of the bit rate), and
`spec/targets.json` `pass_lines.F2` with its `rests_on`, and `research/FINDINGS.md` item 27 (the trim
range) and item 5 (what the open simulators' noise analysis is worth).

What `pass_lines.F2` holds: the smallest input, 50 mV peak to peak differential; resolved within 333.3 ps
(half a lane clock period at 1.5 GHz); offset, three sigma, inside 45 mV (the trim range read; "three sigma
inside it" is the lead's reading); a metastability error ratio of 1e-13; an input that passes 3 GHz.

## What the gate must hold (design it; these are the properties)

1. **Resolves the smallest input in time**, at the slow corner: clocked at 1.5 GHz, with the smallest
   input of either sign, the outputs reach valid logic levels within the line after the clock edge, cycle
   after cycle, including the cycle after a full-swing decision the other way (no memory of the last bit).
   Fix what "resolved" is (levels, measured where), the input's common mode and what range of it the
   parcel must state, and the output load (state it; a latch that drives nothing is not a sampler).
2. **Regeneration.** The time constant is measured by the gate (the growth of a small differential output
   in the regeneration phase), and with the time left in half a period it must give the error ratio in the
   line. Write the arithmetic that turns a time constant into an error ratio in `authority.json`, with its
   assumptions (the input's distribution, what counts as an error), before you measure anything.
3. **Offset.** Under mismatch, the input-referred offset's spread, three sigma, is inside the trim range.
   Say how offset is found for one seed (a search, a slow ramp) and how many seeds.
4. **The input passes 3 GHz.** Fix what that means for a sampler (the bandwidth of the path from the pins
   to the sampling node while tracking; the aperture) and measure it; if the row's words fit more than one
   meaning, choose, say so, and report the others.
5. **The row's two controls.** An input below the stated smallest must fail: the gate, run with the input
   set below the line's, must not pass check 1 (and by how much later it resolves is what the regeneration
   time constant predicts; print both). A stub with half the regeneration gain must fail.
6. **Reported**: noise, with no pass line (ngspice-47's noise analysis on a clocked circuit is not to be
   trusted; say what you ran), kickback onto the input, power at 1.5 GHz.

Fix the parcel's interface: the generator's command, the subcircuit's name and pins, what it must declare
(supply, common-mode range, clock levels and edge rate it was designed for). The clock the gate drives it
with has the ideal source's edge (a tenth of the period, `stand_ins.ideal_phase_source`).

## Stubs

- Must pass: a hand-made clocked comparator (a StrongARM latch with a following latch is the usual one)
  that meets every line at the slow corner.
- Must fail: the same with half the regeneration gain (fails the regeneration line; say what else moves).
  Must fail: one whose input pair is made too small for the offset line (fails offset only).
