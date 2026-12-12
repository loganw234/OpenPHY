# What holds for the four gates of the circuit parcels (F1 to F4), on top of the common brief

Read `brief-gates-common.md` first. This file adds what the four circuit gates share.

- **The kit and the corner.** Round 1's circuit claims are made on SG13G2 (`ihp-sg13g2`) at its **slow
  corner**, on schematic. A parcel's circuit is a *generator*: a Python command that takes a process profile
  (`spec/profile.py`) and writes a SPICE netlist; no dimension is a constant typed for one kit without
  coming from the profile or being computed from it, and the gate says how it holds that (at the least: the
  generator is run on a second profile whose gate delay differs, and its sizes must change).
- **The profile does not exist yet.** Parcel A writes each kit's profile and has not started. Your gate
  takes `--profile PATH`. For your stubs, write a stand-in profile for SG13G2 inside your gate directory
  that loads through `spec/profile.py`, with the slow, typical and fast corners taken from the kit's own
  timing files (process section, supply, temperature) and every figure's standing and source stated; mark
  it as a stand-in that A's profile replaces at the seam. `sim/kits.py` records which model sections exist
  and one choice of the lead's you must repeat and state: the slow corner pairs the slow transistors with
  the worst-case resistor and capacitor sections, the fast with the best.
- **Mismatch.** SG13G2's mismatch models vary a transistor only if its instance line carries `mm_ok=1`
  (the kit's standard-cell netlists do not), and a run repeats only with `.option seed=N` in the deck
  (`sim/spice.py` takes `seed`). `sim/kits.py` has the line templates and `sim/smoke.py` shows a working
  mismatch run (40 seeds, 6.56 mV against 6.9 mV from the kit's own figures). A gate that asks for a spread
  must itself make sure every transistor of the circuit under test varies, and must say how many seeds it
  runs, what that number can and cannot resolve of a three-sigma line, and how long it takes.
- **Stand-ins.** `spec/targets.json` `stand_ins` holds an ideal eight-phase source (`sim/phases.py` writes
  it and `sim/smoke.py` checks it) and an assumed interpolator load. A gate that uses one says so; at the
  seam test the lead replaces it with the other parcel's real cell.
- **Time.** A circuit gate may take many simulator runs. Design it to finish in under ten minutes if you
  can; if it cannot, say how long it takes, book runs of ten minutes or more, and give the gate a quick
  mode that gives no verdict (like `--only`) for the parcel's own iterations.
- **The passing stub is a real circuit**, hand-made by you, that meets the line at the slow corner. Making
  it is most of the work and is how the lead learns whether the line can be met at all. **If you cannot
  make a circuit that meets a line, do not move the line**: stop on that check, report the best you
  reached, what limits it and what you tried, and give the gate's pass branch a run against a lower line
  that is stated as lower in the gate's record. That result goes to the owner.
- **Reported figures** in a row ("Reported: ...") are `report` lines: the gate prints them from its own
  runs and gives them no pass.
- Each row's "negative control" is a check inside the gate or a stub of its own; say which, and keep its
  output.
