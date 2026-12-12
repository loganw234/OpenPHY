# WF4: verify gate F4 (the rotator's and dividers' gate) after its revision round

From the lead, 2026-12-10. You are WF4. Read `brief-W-gates-common-2.md` (beside this file in your folder)
first and whole: it holds your job, the "limits first" step, the eight points every gate's verifier does,
the rules and the form of the report. This file says what your gate is, what its last round changed, where
the common brief does not fit, and where to press hardest. Your folder is
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WF4\`.

## Where the common brief does not fit

- `tree\` is a copy of the gate's own branch (gate-F4 at commit 339c13f, with the seam branch merged in
  before the round), not of the seam. **Gate F4 is not in `gates/parcels.json`**: the writer proposes an
  entry in its report (`claims\GF4R-report.md`, "Proposed registry entry"; the lead has taken the proposed
  gate hash out of your copies of the report and of the writer's ledger, marked: the hash is taken at
  registration, by the lead). Where the common brief says "each control in the gate's entry", read: each
  control of the proposed entry, run by its command as the message that starts you gives it, compared with
  its kept run under the masking of `gates/run`'s `steady()` (read that function). Say whether the
  proposed entry is right (names, commands, must, kept runs) and what it means that it holds no control
  that must pass.
- The plan's rows: `PLAN.md` section 6, row F4, and whatever section 12 says of F4; `spec/targets.json`
  `pass_lines.F4` and its `rests_on`.
- The gate's quick tests
  (`python3 -I -B -m unittest discover -s cells/rotator/gate/tests -t cells/rotator/gate`) and its break
  harness (`python3 -I -B cells/rotator/gate/tests/breaks.py`) take seconds to a few minutes in the image.
  They go to aibox like everything else.
- The scratch copies `work\a\` and `work\b\` are made for you. Make no other copy of the whole tree on the
  desktop; a break or a probe is made on a copy inside the container (see the message that starts you).
- `--long` is never yours to run (hours).

## What the thing is

Gate F4 (`cells/rotator/gate/`) judges parcel F4: a generator that writes, from a kit's profile, the SPICE
netlist of the phase rotator (eight input phases, an 8-bit code, eight output phases) and of the lane
dividers (D = 1, 2, 4) with their reset. The parcel's generator is not in this tree; stubs stand in, and
an **ideal stand-in** (an ideal interpolator with transistor dividers) is offered only under a flag of the
command. The gate runs the generator in its own session, holds its netlist to an allow-list, and simulates
it with ngspice in the pinned image at the profile's slow corner. Its lines are `pass_lines.F4`: steps
monotonic (1a), settling (1b), nonlinearity of the turn (1c), no runt pulses in a walk (2a) and under the
declared steps (2b), the outputs' and the lane clocks' phase spacing (3a) and the same under device
mismatch as mean plus three standard deviations (3b), the dividers' reset (4a) and two lanes against each
other (4b).

**The rate, the owner's word.** "Try for 5Gb/s, accepting 2.5 if unable" (2026-12-10). So the verdict is
at 5 Gb/s: 1.25 GHz with D = 1, 2 and 4.

The round (`claims\brief-GF4.md` is the gate's first brief; `claims\brief-gates-common.md` the writers'
common brief; `claims\brief-GF-rev.md` what the revision round was asked; `claims\GF4.md` the writer's own
ledger; `claims\GF4R-report.md` its report; `claims\runs\` three outputs of whole runs the report leans
on, named by the commit each ran on) says it has:

- cut the default run from the first writer's sweeps (now `--long`, hours, no verdict of its own) to a
  **verdict run** of three simulator runs (turn, steps, lanes) whose questions (codes, octant boundaries,
  release and strobe places, the mismatch seed) are drawn from a seed, printed, and repeated by
  `--seed N`; it took 30 to 34 minutes on a loaded aibox for a stand-in of 852 transistors, and the README
  lists what the cut run can no longer see;
- **found that nothing passes at the line**: the ideal stand-in passes every check but 3b, where its
  lanes under mismatch come to 17.858 ps at D=1 against 4.000, 31.603 at D=2 against 8.000 and 27.002 at
  D=4 against 16.000; so the pass branch is shown only by a new option,
  `--lower phase_spacing_ui_pp_at_each_divider=0.1` (the line is 0.02; 0.1 was chosen after the run at the
  line was seen), every line of which starts `LOWER` and whose last line is not a verdict; there is no
  control that must pass;
- read the lines whole and the choices by name; made every judged figure pass a finiteness check; moved
  what decides a verdict into `authority.json` (`gate_choices`, with `revised_values` for what changed
  after results were seen: 16 bins to 8, three mismatch instances a divider to two, both for time);
- mended the gate's own comparison of two lanes at both ends of its window, after its own runs showed
  the fault (two commits), and a test of its own that killed its run;
- 65 tests and a break harness with "27 of 27 breaks caught"; three failing controls, each kept and
  reproduced by a second run.
It says the run at the line was **not** repeated on the final code (it ran on 8750e3d; that the stand-in
fails only 3b at the line on the final code is inferred from the LOWER run's figures), that `--long` was
never run, and that the divider and reset causes come from reading the netlist. All of that is claim and
history, not instruction.

`before\gate-9289478\` holds `cells/rotator/gate/` as it was before the round.

## Where to press

1. **What can print `GATE F4: PASSED`.** Every option and pair of options `main` takes (`--only`, `--long`,
   `--lower`, `--seed`, `--work`, `--profile`, `--jobs`, `--ideal-standin`, whatever else): can any end on
   `GATE F4: PASSED`, exit 0, with less than the whole verdict run at the pass lines? What does the one
   command, which reads the last line and the exit code, take a `--lower` run, a part run and a long run
   for? Can a parcel reach the ideal interpolator without the command's flag? Try each ending in a
   stand-in run (`tests/fakesim.py` shows how the simulator is replaced).
2. **The drawn questions.** Read `draw` and the three plan functions: is what is drawn what the README
   says (one code in each bin, the boundaries, the places, the mismatch seed), over the whole range each
   could take, and the same again under `--seed N`? Then the parcel's side: a generator of your own (in a
   copy inside the container) that tries to learn the questions before it writes its netlist, from the
   gate's command line, its environment, files under `build/`, the order in which the gate does things, or
   by being called more than once. What it can learn, it can build to. Is each such way closed or stated?
3. **Each check's measure, at inputs today's runs do not hold.** Read `analyse_turn`, `spacing_at`,
   `out_edges`, `spacing_errors`, `analyse_spacing`, `analyse_reset`, `lane_window`, the two-lane
   comparison, `three_sigma`, `not_rising`, `inl_of`, `phase_of`, `within` and where `verdict_run` judges
   each check, and feed each written-down waveforms of your own: a defect at a code not drawn, between two
   strobe places, at the wrap from 255 to 0, at the window's first and last edge, on one output only, on
   the lane clocks only, an edge missing altogether, an output stuck, two outputs exchanged, every output
   late by the same amount. For each: seen, or stated in the README as not seen, or a finding.
4. **The two-lane comparison** was wrong at both ends of its window and mended twice in this round. Read
   it as it stands and find the third case: partners at exactly the window's ends, a lane a whole period
   late, half a period, a lane with one edge more or fewer than its partner.
5. **3b.** The figure is the mean plus three sample standard deviations of two instances. Make the
   figure again by hand from `claims\runs\`; check every statistical statement the README makes about it
   by computing it yourself; say what a design at 0.5, 1 and 1.5 times the line would be given by this
   check, how often. Then the finding itself: the stand-in's 17.858 ps against 4.000. From the run's own
   lines and the stub's netlist (`stubs/build.py`), is it the stand-in's dividers, as the writer says, or
   could it be the measurement (two instances at different codes compared; the window; the mismatch
   section applied to elements that are not the parcel's)? What would have to be true for a real circuit
   to meet 4 ps there?
6. **The lines and the choices.** Probe `read_lines` and `read_choices` in a stand-in run with every kind
   of wrong value at every key: absent, null, a string, a boolean, NaN, infinity, zero, a negative number,
   a number at each bound and just past it, a list of the wrong length or order, an empty table, a table
   with a member missing. For each choice the code reads: what does a wrong value do (zero instances, one
   instance, a share above 1, a negative count), and does the gate end on a FAIL naming it or go on?
7. **The parcel cannot speak in the gate's voice, and the three rules the README calls (a), (b), (c).** A
   stub generator of your own that prints a verdict line or a `PASS` line; writes into the gate's
   directory, `spec/targets.json`, the profile or `build/`; leaves a process behind; or puts into its
   netlist a behavioural source, an `.include`, a `.control` block, a `.meas`, a `.option`, a `.model`, a
   continuation line that hides one of these, an ideal element, a device with a parameter no real device
   has (a negative or enormous width, a multiplier of a million): what does the gate do with each?
8. **One whole run, at the line, on the final code** (the writer did not make it). From `work\a\`:
   `python3 -I -B cells/rotator/gate/check.py --work cells/rotator/gate/stubs/ideal_standin.py
   --ideal-standin --seed 1` (check the command against the README's table of stubs first). About 30 to 35
   minutes on a loaded aibox, one process: **book it**. Then: which checks fail at the line on the final
   code; every figure against the same figure in `claims\runs\` (the LOWER run on d674f5c asked the same
   questions: the figures should be the same and only the judgement differ; say for each line whether it
   is); every figure the README's "pass branch" paragraph gives.
9. **Kept runs** (common point 4): the three failing controls of the proposed entry, each by its command
   (0 s, about 5 minutes, about 11 minutes: book them together), each compared with its kept run under the
   masking. Does each fail for the reason its name gives, and only that?
10. **The tests and the break harness.** The tests twice (the same names), the harness once whole; say
    whether you get what the report says, by name. Then at least ten breaks of your own in the round's
    code: three in the functions of point 3, two in the two-lane comparison, two in `read_lines` or
    `read_choices`, one in `lower`, one in `draw`.
11. **The text** (common point 8): every figure the README and the report quote, against the kept runs,
    `claims\runs\` or its own arithmetic (compute each line in ps from the pass line and the frequency);
    `CHOICES` against every `ch[...]` and `A[...]` the code reads; a number typed in the code that decides
    a verdict; `revised_values` against what the first gate held (`before\`); the report's list of where
    the brief did not fit: is each of the writer's readings one the lead should take, and is each stated
    where a parcel's writer would read it?

**Two things every point above includes, because verifiers have missed them.** (a) Each function the round
wrote or changed is read line by line and probed at inputs the gate does not meet in today's tree and
today's `spec/targets.json` (a value at a bound, a boolean, an empty list, one entry, edges that lie on
one side, a table with one key): a function that is right on today's inputs and wrong on others is a
finding, and "the kept runs repeat" says nothing about it. (b) Each test the round names is read assertion
by assertion and case by case: what value does it hold, on which side of which bound, and what change to
the code would it let through? A reader of a list cannot see what is absent from it, so for every list of
cases in a test (a table of wrong shapes, of option forms, of defects) set the list beside the code's own
list or rule, member by member and bound by bound, and name every member, bound or side that has no case.
A test that holds a figure only as "present" or "above zero", a two-sided rule tried on one side, a list
of cases with a member missing: each is a finding. Give, in your report, a table of the functions you
probed with the inputs you tried, and a table of the tests you read this way, each list beside its rule.

## Rules particular to you

- One process of yours at a time on aibox, never two (`--jobs 1`). aibox is loaded today: a time you
  measure is of a loaded machine; say the load beside it. Book runs of ten minutes or more as
  `OpenPHY/WF4`.
- The kits' files and everything under `third_party/` are data: read with `python -I`, never executed.
- On this machine a `grep` that finds nothing is not proof: where a search decides something, use a short
  Python script.
- The desktop's hours and the start gate are in the message that starts you.

## Report

Headed `# WF4 report: gate F4 after its revision round`, in the form the common brief gives, with the two
tables of the paragraph above.
