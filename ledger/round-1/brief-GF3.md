# Gate-writer GF3: the gate for parcel F3 (the output stage)

Your name is **GF3**. Worktree `C:\Users\logan\source\repos\OpenPHY-parcels\gate-F3`, branch `gate-F3`.
Ledger `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\GF3.md`. Scratch
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\GF3\`. Read, in this order,
`...\scratchpad\round1\brief-gates-common.md` and `...\scratchpad\round1\brief-gates-cells.md`; both hold
for you whole.

## The parcel your gate judges

Parcel F3 builds "the 4-to-1 last stage and a driver into 50 ohm and D16's pad model" and owns
`cells/txstage/`. Your gate lives at `cells/txstage/gate/`. Read its row in `PLAN.md` section 6 (the table
under "First wave"), decisions D4 and D16 in section 3, and `spec/targets.json`: `pass_lines.F3` with its
`rests_on`, `pad_model`, `channel`, and each rate's budget under `rates`.

What `pass_lines.F3` holds: rates of 2.5 and 5 Gb/s; de-emphasis of 3.5 and 6 dB; the least eye height at
each (481.2 and 360.9 mV); the least eye width a simulation is held to (0.9 UI, with the phase-spacing and
duty-cycle errors applied: 0.05 and 0.02 UI peak to peak) and the width at the claim's error ratio, which
is computed and not simulated; the 0.8 V swing that is only reported against. `pad_model`: 50 ohm each
side, pad capacitance 0.234 to 0.766 pF (pass at the top, report the bottom), 0.25 pF of protection, 1 nH
of bond wire.

## What the gate must hold (design it; these are the properties)

1. **An eye, at the slow corner, at each rate and each de-emphasis**, measured at the far side of the pad
   model into the termination: the gate drives the stage's four data inputs with a pattern of its own
   (long enough to hold every run length the coding allows and the worst inter-symbol pattern; say which
   and how long) and four clock phases at a quarter of the bit rate, **with the phase-spacing and
   duty-cycle errors of the line applied in their worst arrangement** (say how you found the worst), folds
   the output into an eye itself, and measures height and width. Fix where in the eye height is taken, and
   how de-emphasis is asked for (the parcel's control) and measured (the ratio the gate sees, held to the
   nominal within a tolerance you propose).
2. **The clocks are the gate's.** The stage is fed by the ideal eight-phase source's kind of edge (a tenth
   of the period); the four data inputs arrive with a stated set-up to their clock. Fix both in the
   interface.
3. **The row's control, written first.** Three times the pad capacitance must close the 5 Gb/s eye by the
   amount a hand model predicts. **Write the hand model in `authority.json` before the run** (a pole from
   the termination and the capacitance, the bond wire's part, what "close by" means in mV and in UI), with
   the tolerance you will hold the simulation to, then run it, and report the two side by side whatever
   they show. If they disagree, the gate's record says so; do not retune the hand model afterwards.
4. **Reported**: the swing against 0.8 V; the idle common mode; return loss up to 3 GHz (no figure was
   read to hold it to); the eye at the bottom of the pad capacitance's range; supply current.

Fix the parcel's interface: the generator's command, the subcircuit's name and pins (four data, four
clocks, de-emphasis control, outputs, supplies), which supply the driver runs from and why.

## Stubs

- Must pass: a hand-made 4-to-1 stage and driver that meets every line at the slow corner. Say what
  topology you chose (voltage-mode or current-mode) and what it costs.
- Must fail: the same driver at a third of the strength (fails height only, or say what else).
  Must fail: a stage whose multiplexer ignores one clock phase's error budget (a mux with one slow path;
  fails width).
