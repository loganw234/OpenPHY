# Gate-writer GF1: the gate for parcel F1 (the ring)

Your name is **GF1**. Worktree `C:\Users\logan\source\repos\OpenPHY-parcels\gate-F1`, branch `gate-F1`.
Ledger `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\GF1.md`. Scratch
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\GF1\`. Read, in this order,
`...\scratchpad\round1\brief-gates-common.md` and `...\scratchpad\round1\brief-gates-cells.md`; both hold
for you whole.

## The parcel your gate judges

Parcel F1 builds "a four-stage differential ring with eight phases, as a generator from the profile" and
owns `cells/ring/`. Your gate lives at `cells/ring/gate/`. Read its row in `PLAN.md` section 6 (the table
under "First wave"), decisions **D12 and D13** in section 3, and `spec/targets.json`: `pass_lines.F1`,
`margin_d13`, `stand_ins.interpolator_load`. The row is the description; your gate makes it exact.

What `pass_lines.F1` holds: the schematic line for a 1.25 GHz oscillator, 1.919 GHz at the slow corner;
the band 1.25 to 1.62 GHz to be covered at the fast corner too; four interpolators on each phase; phase
spacing under mismatch, three sigma, 0.0075 of a period peak to peak (6.0, 5.0 and 4.63 ps at 1.25, 1.5
and 1.62 GHz); and the two lines that are only reported against (0.959 GHz for 625 MHz, 2.487 GHz for
1.62 GHz).

## What the gate must hold (design it; these are the properties)

1. **Reach.** At the slow corner, on schematic, with every phase loaded by four interpolator loads at the
   top of the stand-in's range, the ring's highest frequency reaches the line **at one or more of D12's
   supply options** (a ring behind a regulator fed from the 1.2 V core, leaving it perhaps 0.9 to 1.0 V;
   or fed from 3.3 V through a thick-oxide device); the other option is reported. Fix how the parcel
   states its supply options and how the gate applies them. The stand-in's load is in units of "one ring
   stage's own input capacitance": **the gate must measure that capacitance itself** from the generated
   netlist and attach the load itself; a load the parcel declares is not a load.
2. **The pass line is a parameter, for this gate only** (`PLAN.md`, "The gates": F1's line may have no
   passing circuit). `check.py --line-ghz` defaults to the row's line from `spec/targets.json`; the
   verdict line of any run at another line says so in words, so a pass against a lower line can never be
   read as F1's pass. The registry's command for F1 uses the default.
3. **Cover.** The control tunes the ring across 1.25 to 1.62 GHz at the fast corner as well as the slow
   (down to 1.25 GHz where the transistors are fastest and the supply highest, up to 1.62 GHz and to the
   line where they are slowest). Fix how the control is stated (a voltage, a current, a code).
4. **Eight phases, spaced.** Eight outputs 45 degrees apart; under mismatch the spacing error, three sigma,
   is inside the line at the frequencies the line names. Say how spacing is measured (which crossings,
   after how many cycles of settling), how many seeds, and what the estimate's own uncertainty is against
   the line.
5. **A generator, from the profile.** The frequency the parcel predicts from the profile's gate delay is
   written to a file by the generator **before** any simulation and the gate prints it beside the result
   (D12: 77 ps per stage at 1.62 GHz; D13: 65 ps a stage for the line, 0.67 of the slow-corner
   fan-out-of-four delay).
6. **The row's two controls, inside the gate.** Doubling each stage's load lowers the frequency by the
   amount predicted: decide what "predicted" is before you run it (for example from the frequency at two
   other loads) and what agreement you hold it to (propose the tolerance; it is not in the targets file).
   Swapping the process section changes the result.
7. **Reported**, each a `report` line from the gate's own runs: the reach against the lines for 1.62 GHz
   and 625 MHz; the lowest frequency at the fast corner; the control's gain at 625 MHz and 1.25 GHz; the
   supply sensitivity; a phase-noise estimate marked experimental (say what ngspice-47 can and cannot do
   here); the same generator's result on sky130A.

## Stubs

- Must pass: a hand-made four-stage differential ring, from your stand-in profile, against a line it
  meets. **Try first for the row's line, both supply options.** If it reaches it, that is the pass run and
  a result worth reporting at once. If not, the pass run is against a lower line, stated.
- Must fail: the same ring with one stage's devices made unequal (it fails spacing, and only spacing).
  Must fail: a ring too slow for the line it is run against (it fails reach, and only reach).
