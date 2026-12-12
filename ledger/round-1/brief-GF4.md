# Gate-writer GF4: the gate for parcel F4 (the rotator and the dividers)

Your name is **GF4**. Worktree `C:\Users\logan\source\repos\OpenPHY-parcels\gate-F4`, branch `gate-F4`.
Ledger `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\GF4.md`. Scratch
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\GF4\`. Read, in this order,
`...\scratchpad\round1\brief-gates-common.md` and `...\scratchpad\round1\brief-gates-cells.md`; both hold
for you whole.

## The parcel your gate judges

Parcel F4 builds "eight rotated phases from the ring's eight, an 8-bit code, and the dividers for D of 1,
2 and 4" and owns `cells/rotator/`. Your gate lives at `cells/rotator/gate/`. Read its row in `PLAN.md`
section 6 (the table under "First wave"), decisions D4 to D7 in section 3 (one turn of the 8-bit code is
one oscillator period, which is 4/D bit times), and `spec/targets.json`: `pass_lines.F4` with its
`rests_on`, `stand_ins.ideal_phase_source`, `frame`, and the receiver's allotments under each rate.
`sim/phases.py` writes the ideal eight-phase source; `sim/smoke.py` shows it checked.

What `pass_lines.F4` holds: the band 1.25 to 1.62 GHz; dividers 1, 2 and 4; 8 bits; monotonic steps; no
runt pulse; nonlinearity over a full turn 0.0075 of a turn peak to peak; phase spacing 0.02 UI peak to
peak at each divider (3.33 ps at 6 Gb/s, 6.4 ps at 3.125, 12.35 ps at 1.62).

## What the gate must hold (design it; these are the properties)

1. **256 steps, monotonic, and linear inside the line**, at the slow corner, on schematic, fed by the
   ideal source, across the band: the gate steps the code through a full turn and measures each output's
   phase against the input itself. Fix how phase is measured, how long the circuit settles after a code
   change before it is measured, and at which frequencies all 256 codes are run (a gate cannot run 256
   codes at every frequency, divider and output in ten minutes: choose, say what is covered and what is
   sampled, and put the full sweep behind a flag as a long run for the lead).
2. **No runt pulse on any code change**, including the changes that cross an octant (where the pair of
   input phases being mixed changes) and the wrap from 255 to 0, at the code-update rate the parcel
   declares. Fix what a runt is (a pulse narrower than a stated share of the period, or a missing or extra
   edge) and where the gate looks (every output, and after each divider).
3. **Phase spacing at each D**: the eight rotated phases and the divided clocks derived from them are
   spaced inside the line at D of 1, 2 and 4, without mismatch and under it (three sigma; say the seeds).
4. **The dividers come out of reset in the named state every time, and two lanes start together**: with
   reset released at every position within a clock period (swept), the divided phases come up in the one
   named order; two instances given the same reset come up alike. Fix the reset's interface and the named
   state.
5. **The row's two controls.** A stub that changes the code in the middle of an edge with no retiming
   must show the runt the gate looks for. A divider released one cycle late must be caught as a swap of
   phases. Each is a stub of its own with a kept run.
6. **Reported**: all of it again at 625 MHz; the fastest code-update rate and the largest step per update
   that make no runt (parcel M's model wants an update every 4 UI and steps of up to 2 codes of 1/64 UI at
   5 Gb/s; that is the lead's reference loop's setting and not yet M's result); the nonlinearity's shape
   over the turn (the plan expects it to repeat at 6.6 MHz under a 5300 ppm offset at 1.25 GHz); power.

Fix the parcel's interface: the generator's command, the subcircuit's name and pins (eight phases in, the
code and its update strobe, the divider's select and reset, the outputs), and what the parcel declares
(update rate, largest step, the load it was designed to drive).

## Stubs

- Must pass: a hand-made rotator and dividers that meet every line at the slow corner. Say what topology
  you chose (current-steering or inverter-based interpolators; how the octant is selected) and why.
- Must fail: a rotator whose code changes mid-edge with no retiming (the runt). Must fail: a divider
  released one cycle late (the swap). Must fail: an interpolator with a deliberately bowed characteristic
  (nonlinearity only).
