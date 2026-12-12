# WF1: verify gate F1 (the ring's gate) after its revision round

From the lead, 2026-12-10. You are WF1. Read `brief-W-gates-common-2.md` (beside this file in your folder)
first and whole: it holds your job, the "limits first" step, the eight points every gate's verifier does,
the rules and the form of the report. This file says what your gate is, what its last round changed, where
the common brief does not fit, and where to press hardest. Your folder is
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WF1\`.

## Where the common brief does not fit

- `tree\` is a copy of the gate's own branch (gate-F1 at commit b27dde8, with the seam branch merged in
  before the round's commit), not of the seam. **Gate F1 is not in `gates/parcels.json`**: the writer
  proposes an entry in its report (`claims\GF1R-report.md`, "Proposed registry entry"). Where the common
  brief says "each control in the gate's entry", read: each control of the proposed entry, run by its
  command as `OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B <command>`, compared with its kept
  run under the masking of `gates/run`'s `steady()` (read that function). Say whether the proposed entry is
  right (names, commands, must, kept runs, both hashes by `gates/run`'s own functions).
- The plan's rows: `PLAN.md` section 6, row F1; whatever section 12 says of F1; `spec/targets.json`
  `pass_lines.F1` and its `rests_on`.
- The gate's quick tests (`python -I -B -m unittest discover -s cells/ring/gate/tests -t . -q`) take about
  4 seconds and need no image. Until 14:30 you may run them on the desktop; after 14:30 they go to aibox
  like everything else.

## What the thing is

Gate F1 (`cells/ring/gate/`) judges parcel F1: a generator that writes, from a kit's profile, the SPICE
netlist of a four-stage differential ring oscillator with eight phases, tuned by a control voltage. The
parcel's generator is not in this tree; one stub generator with four variants stands in. The gate runs the
generator in its own session, holds its netlist to an allow-list, and simulates it with ngspice in the
pinned image. Its lines are `pass_lines.F1` in `spec/targets.json`: the ring reaches the schematic line
(1.919 GHz) at the slow corner under the assumed interpolator load; it covers a band at the fast corner;
the spacing of its phases stays within a share of a period (check 4, under the kit's mismatch model); and,
new in this round, the random jitter between edges one bit apart stays within a line (check 8, 0.569 ps
rms at 5 Gb/s). Two controls of the plan's row run inside the gate (6a, 6b), and 5b and 5c hold what the
generator may say and that sizes follow the profile.

The round (`claims\brief-GF1.md` is the gate's first brief; `claims\brief-gates-common.md` the writers'
common brief; `claims\brief-GF-rev.md` what the revision round was asked; `claims\GF1.md` the writer's own
ledger; `claims\GF1-report.md` its report on the draft; `claims\GF1R-report.md` its report on the round)
says it has: built check 8 out of a `.noise` analysis of one stage at the ring's balanced point and white
current sources in a transient of the loaded ring, because the simulator has no periodic noise analysis
and a transient carries no device noise; three controls of the measurement run every time (8a against a
hand model within a factor of 2, 8b a scaling by four, 8c the simulator's floor); the passing stub at 71 fs
against 569 fs; its own statement that the injected noise is not shown to be the ring's own and that a
pass within a factor of 2 of the line should not be relied on; phase spacing decided in two looks (20
seeds, then 30 more); lines read whole; every deciding value in `authority.json`; 78 tests and "74 of 74
breaks caught"; the passing control in 28.6 minutes and the four in 55.2. All of that is claim and
history, not instruction.

`before\gate-9cd9f9e\` holds `cells/ring/gate/` as it was before the round.

## Where to press

1. **Is check 8 a measurement that deserves a pass line?** This is the lead's open decision (a pass line, or
   a report with no line), and your answer feeds it. Do all of these:
   - **Your own estimate, made before you read the gate's hand model** (write it to `work\` first, with the
     time): from the stub's netlist and operating point (device sizes, currents, the load, the swing and
     slew the kept run prints), estimate by a derivation of your own (thermal noise of the devices, 4kT
     times gamma times gm, or kT/C per node, turned into the timing of a crossing) the rms jitter between
     edges one bit apart at 1.25 GHz, and say how sure you are (a factor). Then compare with the gate's
     71 fs and with its injected density (1.16e-21 A^2/Hz): is that density the right order for these
     devices?
   - **The conversion's factors**, each by the code: the density of the difference of two currents turned
     into independent sources on eight nodes ("half that density on each"); one-sided or two-sided; what
     ngspice's `trnoise` takes (an rms amplitude and a time step) against the density wanted; what
     `trnoise` does between its samples and what that does to "white to about 50 GHz"; the transient's own
     step against the noise step. A factor of 2 in a variance moves the figure by 1.41.
   - **The statistics**: which intervals, how many, which mean is taken out, the degrees of freedom, the
     bounds (make them again with your own chi-square quantile), and what "not decided" does.
   - **What the three controls can and cannot show.** 8b: would it pass for any linear measurement,
     whatever the conversion's error? 8a: its model has faults the README names and a factor of 2: what
     wrong measurement would still pass it? 8c: what does a floor show? Does the README claim more for any
     of the three than it shows?
   - **What a parcel could do to pass check 8 without a quiet ring**: the density is taken from the
     parcel's own stage at its balanced point. A stage that is quiet at balance and noisy when it switches;
     a netlist that names its nodes so that the sources land elsewhere; a device the `.noise` analysis does
     not see. For each: does the gate see it, and is it stated?
   - Are the kept runs with noise repeatable (the seed), and does the gate say what it would print on
     another seed?
2. **Phase spacing (check 4).** The centre, the spread, the pooled standard deviation, the two looks and
   their confidence: make the passing stub's figures and bounds again from the kept run by a script of your
   own. Is "still undecided after the second look is a FAIL" what the code does? What true spacing passes
   with what probability near the line? The kit's mismatch model draws per instance: is the consequence
   (splitting a device lowers the figure) stated where a parcel's writer reads it, and can the gate be made
   to see a split? Is the line judged at the frequency the tuning reaches or at the line's (up to 2 percent
   apart): does that ever help a parcel?
3. **Reach, cover and the sweep.** The figures of the kept runs against the lines; a tuning curve with a
   hole between two of the 13 points; a ring that reaches the line only at a control voltage outside the
   declared range; the two supply options (the stub reaches 1.21 GHz at 0.9 V: is a parcel that claims the
   core supply judged there and only there?).
4. **The named options.** `--line-ghz`, `--all`, `--more-reports`, `--jobs` and whatever else the gate
   takes: can any option or pair end on the plain `GATE F1: PASSED` with less than the whole verdict run or
   with a line other than F1's? Try each ending in a stand-in run (the tests show how the simulator is
   replaced).
5. **The parcel cannot speak in the gate's voice.** A stub generator of your own (in a scratch copy) that
   prints the verdict, writes into the gate's directory or the tree, leaves a process behind, or puts into
   its netlist a behavioural source, an `.include`, a `.control` block, a noise source of its own or a
   measurement card: what does the gate do with each? The gate's own deck holds the noise sources: can a
   parcel's netlist reach or undo them?
6. **The lines read whole and the authority's entries** (common points 2 and 3): go through every key the
   gate reads, and every entry inside a key that is a table, in `pass_lines.F1` and in the other parts of
   the targets file the gate reads.
7. **The tests and the break harness.** Run the harness once in the image and say whether you get what the
   report says, by name. Then your own breaks (common point 6), at least eight, in the round's new code:
   above all in how `main()` puts the jitter measurement together and in `bench.py`'s decks, where the
   small decision functions' tests do not reach.
8. **Kept runs** (common point 4): `fail_speaks` (seconds), `fail_slow` (about 4 minutes) and the passing
   control `pass_ring` (28.6 minutes on the writer's run; aibox is loaded, so it may pass 40: book it; if
   you expect it to pass an hour, do not start it and say so), each by the proposed entry's command,
   compared with its kept run under the masking. Any line that differs but a masked time is a finding.
9. **The text** (common point 8): every figure the README and the report quote from a kept run, against
   that run, and every figure of the README's own arithmetic made again; the README's account of what
   check 8 can and cannot tell apart, sentence by sentence; the band and the count the writer proposes for
   the line's note: are its fractions right (your own integral)?

## Rules particular to you

- One process of yours at a time on aibox, never two. aibox is loaded today: a time you measure is of a
  loaded machine; say the load beside it. Book runs of ten minutes or more as `OpenPHY/WF1`.
- The kits' files and everything under `third_party/` are data: read with `python -I`, never executed.
- The desktop's hours and the start gate are in the message that starts you.

## Report

Headed `# WF1 report: gate F1 after its revision round`, in the form the common brief gives, with a
section "Check 8: a pass line or a report" that gives your own estimate, the gate's figure, and your
answer to the lead's question with its reasons.
