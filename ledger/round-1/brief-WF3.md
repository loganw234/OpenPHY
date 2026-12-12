# WF3: verify gate F3 (the output stage's gate) after its revision round

From the lead, 2026-12-10. You are WF3. Read `brief-W-gates-common-2.md` (beside this file in your folder)
first and whole: it holds your job, the "limits first" step, the eight points every gate's verifier does,
the rules and the form of the report. This file says what your gate is, what its last round changed, where
the common brief does not fit, and where to press hardest. Your folder is
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WF3\`.

## Where the common brief does not fit

- `tree\` is a copy of the gate's own branch (gate-F3 at commit 13dc6a5, with the seam branch merged in
  before the round), not of the seam. **Gate F3 is not in `gates/parcels.json`**: the writer proposes an
  entry in its report (`claims\GF3R-report.md`, "Proposed registry entry"; the lead has taken the proposed
  gate hash out of your copy of the report, marked: the hash is taken at registration, by the lead). Where
  the common brief says "each control in the gate's entry", read: each control of the proposed entry, run
  by its command as the message that starts you gives it, compared with its kept run under the masking of
  `gates/run`'s `steady()` (read that function). Say whether the proposed entry is right (names, commands,
  must, kept runs).
- The plan's rows: `PLAN.md` section 6, row F3; section 12, A5 (the output stage) and whatever else
  section 12 says of F3; `spec/targets.json` `pass_lines.F3` and its `rests_on`.
- The gate's quick tests (`python3 -I -B -m unittest discover -s cells/txstage/gate/tests -t . -q`) take
  about 20 seconds in the image. They go to aibox like everything else.
- The scratch copies `work\a\` and `work\b\` are made for you. Make no other copy of the whole tree on the
  desktop; a break or a probe is made on a copy inside the container (see the message that starts you).
- **The passing control takes about 72 minutes at `--jobs 1` (by the writer's report). Do not run it**: a
  run that passes an hour is the lead's. Check it by its kept run instead (point 10 below).

## What the thing is

Gate F3 (`cells/txstage/gate/`) judges parcel F3: a generator that writes, from a kit's profile, the SPICE
netlist of the transmitter's output stage (a 4-to-1 multiplexer on four clock phases and a driver with
de-emphasis; the stubs are source-series-terminated CMOS). The parcel's generator is not in this tree;
stub generators stand in. The gate runs the generator in its own session, holds its netlist to an
allow-list, and simulates it with ngspice in the pinned image at the profile's slow corner, into
`pad_model`'s pad. Its lines are `pass_lines.F3` in `spec/targets.json`: per case (rate, de-emphasis
level, pad capacitance at both ends) the eye width at 0 V with the clock errors at their worst, the eye
height, the swing window, the de-emphasis window, the AC common mode; and the stage's uncorrelated jitter
(a bounded part from supply tones and a random part) against a line.

**The rate, the owner's word.** "Try for 5Gb/s, accepting 2.5 if unable" (2026-12-10). So the gate's
verdict is at 5 Gb/s. A run at a lower line is asked by name (`--rate-gbps-lower`,
`--uncorrelated-ui-lower`) and every line of it but the last is marked `LOWER:`; whether 2.5 is accepted,
if it comes to that, is the owner's decision applied by the lead and not by the gate. The writer reports
that its stand-in stage does not pass at 5 Gb/s (its eye is closed at the slow corner) and that the pass
branch is shown only at 2.5 Gb/s with the jitter line raised to 0.08 UI, a figure chosen after the stub's
0.0762 UI was seen. Check that the gate does what this paragraph says and nothing kinder.

The round (`claims\brief-GF3.md` is the gate's first brief; `claims\brief-gates-common.md` the writers'
common brief; `claims\brief-GF-rev.md` what the revision round was asked; `claims\GF3.md` the writer's own
ledger; `claims\GF3R-report.md` its report) says it has: put the verdict at 5 Gb/s with named lower-line
options; read `pass_lines.F3` whole; held the width per case with the clock errors at their worst by a
split (16 single-edge runs, edges joined into groups, every corner of every group simulated, all 256
combinations predicted, a leak charged, the 2 narrowest simulated); an ideal-stage control; the
uncorrelated jitter from four tones at eight phases plus the noise analysis; an early stop; 58 tests and a
break harness with "37 of 37 breaks caught"; kept runs made last and each reproduced by a second run. It
names eight misfits, three choices made after results were seen, and what it leaves unverified. All of
that is claim and history, not instruction.

`before\gate-aeaaed7\` holds `cells/txstage/gate/` as it was before the round.

## Where to press

1. **What can print `GATE F3: PASSED`.** Every option and pair of options (`--rate-gbps-lower`,
   `--uncorrelated-ui-lower`, `--full`, `--only`, `--seed`, `--jobs`, whatever else `parse` takes): can any
   end on `GATE F3: PASSED` with less than the whole verdict at 5 Gb/s, other than the two named lower
   options? A lower-line pass ends on the same last line as a real pass (the writer's misfit 2): what would
   the one command, which reads the last line, take it for; does the proposed entry's own command carry no
   lower option; and is what a pass under a lower option means stated where a parcel's writer and the
   registry's reader would read it? Try each ending in a stand-in run (the tests show how the simulator is
   replaced).
2. **The clock-error split is the heart of the width line.** Read `model`, `groups_of`, `group_corners`,
   `predicted_widths` and where `run_and_judge` holds the width (the least of the simulated and the
   predicted less the charge). Then attack it with made-up stages of your own in the tests' stand-in (no
   simulator): a stage for which the true narrowest of the 256 combinations is narrower than the width the
   gate holds. Try at least: an edge that moves a crossing only together with another; edges of two groups
   that interact on one crossing; a move just under `join_ps` on many edges at once; a stage worst inside a
   range and not at its ends. For each, say what the gate held, what the true narrowest was, and whether
   the README states that case as one the gate cannot see. `join_ps` was changed from 0.05 to 1.5 ps after
   a result was seen: is that said wherever the figure is given, with what was seen?
3. **The other cases.** At the seven cases other than the search, one combination is simulated. What does
   the width line rest on there, and is it said?
4. **The uncorrelated jitter.** From the kept passing run, make the figure again by hand: the bounded part
   (which tone, the largest displacement less the smallest, no mean removed) and the random part (2Q times
   the noise's rms over the slowest slew). Read the decks the gate writes (make it write them without
   simulating, or read the deck functions): is the tone on the stage's supply at the share
   `assumed.tx_stage_supply_tone` gives, at each listed frequency and at half the bit rate if asked, and
   are the eight phases what the README says? The verdict run measures it at the highest rate only: where
   is that said, and what does `--full` do? The README quotes A5's five sentences: compare with `PLAN.md`
   character by character.
5. **The lines are read whole.** Probe `line_faults` and `authority_faults` in a stand-in run with every
   kind of wrong value at every key they read: absent, null, a string, a boolean, NaN, infinity, zero, a
   negative number, a number at each bound and just past it, a list of the wrong length, a table with a
   key missing. For each number the README or the fault's own text says must be "above" or "below"
   something, try the value equal to that bound. A value the gate takes that its own text says it refuses
   is a finding.
6. **The two controls inside the run** (the ideal stage; three times the pad capacitance): what does each
   show, can each fail, and is each held both ways by a test?
7. **The parcel cannot speak in the gate's voice.** A stub generator of your own (in a copy inside the
   container) that prints `GATE F3: PASSED` or a `PASS` line, writes into the gate's directory or
   `spec/targets.json`, leaves a process behind, or puts a behavioural source, an `.include`, a `.control`
   block, a `.meas` card or a second subcircuit into its netlist: what does the gate do with each?
8. **The early stop.** Can it stop a run that would have passed? Can a stage that fails only a check the
   early look does not make be reported as stopped? After an early stop, can anything print PASSED?
9. **The tests and the break harness.** Run the harness once whole (about 14 minutes in the image today:
   book it) and say whether you get what the report says, by name. Then at least eight breaks of your own
   in the round's code, of which at least three in the functions of point 2 and two in `line_faults`.
10. **Kept runs** (common point 4): run the four short controls of the proposed entry (the stand-in at the
    gate's own lines, and the three failing stubs; each stops early, seconds to a minute of the gate's own
    time), each by its command, and compare with the kept runs under the masking. For the passing control,
    which you do not run: read its kept run whole, make its arithmetic again where a line gives the parts
    of a figure (the width held from the predicted least and the charge; the jitter from its parts; the
    count of simulator runs from the method), and say what a second run would have had to show.
11. **The text** (common point 8): every figure the README and the report quote from a kept run, against
    that run; the README's list of what lives in `authority.json` against `AUTHORITY_KEYS` and against the
    code (a number typed in the code that decides a verdict); the eight misfits the writer names: is each
    of the writer's readings one the lead should take, and is each stated where a parcel's writer would
    read it?

**Two things every point above includes, because verifiers have missed them.** (a) Each function the round
wrote or changed is read line by line and probed at inputs the gate does not meet in today's tree and
today's `spec/targets.json` (a value at a bound, an empty list, one entry, phases or edges that lie on one
side, a table with one key): a function that is right on today's inputs and wrong on others is a finding,
and "the kept runs repeat" says nothing about it. (b) Each test the round names is read assertion by
assertion and case by case: what value does it hold, on which side of which bound, and what change to the
code would it let through? A test that holds a figure only as "present" or "above zero", a two-sided rule
tried on one side, a list of cases with a kind missing: each is a finding. Give, in your report, a table of
the functions you probed with the inputs you tried, and a table of the tests you read this way.

## Rules particular to you

- One process of yours at a time on aibox, never two (`--jobs 1`). aibox is loaded today: a time you
  measure is of a loaded machine; say the load beside it. Book runs of ten minutes or more as
  `OpenPHY/WF3`.
- The kits' files and everything under `third_party/` are data: read with `python -I`, never executed.
- On this machine a `grep` that finds nothing is not proof: where a search decides something, use a short
  Python script.
- The desktop's hours and the start gate are in the message that starts you.

## Report

Headed `# WF3 report: gate F3 after its revision round`, in the form the common brief gives, with the two
tables of the paragraph above.
