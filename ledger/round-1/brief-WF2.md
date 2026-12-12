# WF2: verify gate F2 (the sampler's gate) after its revision round

From the lead, 2026-12-10. You are WF2. Read `brief-W-gates-common-2.md` (beside this file in your folder)
first and whole: it holds your job, the "limits first" step, the eight points every gate's verifier does,
the rules and the form of the report. This file says what your gate is, what its last round changed, where
the common brief does not fit, and where to press hardest. Your folder is
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WF2\`.

## Where the common brief does not fit

- `tree\` is a copy of the gate's own branch (gate-F2 at commit 62e8ff7, with the seam branch merged in
  before the round), not of the seam. **Gate F2 is not in `gates/parcels.json`**: the writer proposes an
  entry in its report (`claims\GF2R-report.md`, "Proposed registry entry"). Where the common brief says
  "each control in the gate's entry", read: each control of the proposed entry, run by its command as
  `OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B <command>`, compared with its kept run under
  the masking of `gates/run`'s `steady()` (read that function). Say whether the proposed entry is right
  (names, commands, must, kept runs, both hashes by `gates/run`'s own functions).
- The plan's rows: `PLAN.md` section 6, row F2; section 12, A4 (the common-mode tone) and whatever else
  section 12 says of F2; `spec/targets.json` `pass_lines.F2` and its `rests_on`.
- The gate's quick tests (`python -I -B -m unittest discover -s cells/sampler/gate/tests -t . -q`) take
  about 3 seconds and need no image. Until 14:30 you may run them on the desktop; after 14:30 they go to
  aibox like everything else.

## What the thing is

Gate F2 (`cells/sampler/gate/`) judges parcel F2: a generator that writes, from a kit's profile, the SPICE
netlist of the receiver's sampler (a clocked comparator; the stubs are StrongARM latches). The parcel's
generator is not in this tree; four stub generators stand in. The gate runs the generator in its own
session, holds its netlist to an allow-list, and simulates it with ngspice in the pinned image at the
profile's slow corner. Its lines are `pass_lines.F2` in `spec/targets.json`: the smallest input (50 mVpp)
resolved within the resolve time (333.3 ps, half a period of the 6 Gb/s clock), after a full-swing decision
the other way; the offset's three sigma inside 40 mV; the metastability line (the final input at most
18.71 mV); "the input passes 3 GHz"; and, since the budget's rebuild, the common-mode tone line (PCI
Express's 150 mVpp at 120 MHz on the inputs while the other lines are met).

**The rate, the lead's word.** The owner's decision for the sampler is "Hold to 6 if able, settling with 5
if unable" (2026-12-10). So the gate's verdict is at the 6 Gb/s clock (1.5 GHz, 333.3 ps), and
`--settling` prints the same lines at the 5 Gb/s clock (1.25 GHz, 400 ps) as a report that is never a
verdict; the settling, if it comes to that, is applied by the lead and not by the gate. The writer asks
this in its report ("Where the brief did not fit", 1); that is the answer. Check that the gate does what
this paragraph says and nothing kinder.

The round (`claims\brief-GF2.md` is the gate's first brief; `claims\brief-gates-common.md` the writers'
common brief; `claims\brief-GF-rev.md` what the revision round was asked; `claims\GF2.md` the writer's own
ledger; `claims\GF2R-report.md` its report) says it has: put the tone on checks 1, 2, 3 and 5; made check 2
hold the metastability line at 333.3 ps; read `pass_lines.F2` whole and refused an `authority.json` that
lacks an entry it uses; one test of finiteness for every figure; found that the earlier passing stub fails
the revised gate and resized it (after a sweep, said so); kept runs made last and each reproduced by a
second run; 68 tests and a break harness with "40 of 40 breaks caught"; a whole run of 15 to 16 minutes and
the four controls in 46 to 47 minutes. It names six places where its brief did not fit and what it leaves
unverified. All of that is claim and history, not instruction.

`before\gate-059ad4a\` holds `cells/sampler/gate/` as it was before the round.

## Where to press

1. **The tone is really on every line it is said to be on.** Read the decks the gate writes (make it write
   them without simulating, or read `bench.py` and `check.py`): is the tone on both pins, at 150 mVpp and
   120 MHz, in every deck of checks 1, 2, 3 and 5? Then the phases: by a script of your own, the tone's
   phase at every small-input sampling edge, for each rate, each sign, each end of the range, for draw 1
   and for five other draws. Which phases of the tone are never met within the line's 30 degrees? Is the
   gate's own figure for the largest gap right for each of your draws?
2. **Check 3's four held phases** are argued, not swept. Attack the argument: is a sampler's offset under a
   common-mode tone worst at an extreme of the tone's value or slope? If you have the time on aibox, run
   check 3's search on the passing stub at four phases in between and compare; if not, say so. The held
   tone restarts in the middle of each low phase: can that step help a sampler (reset it better) rather
   than penalise it?
3. **The resolve time.** Exactly what is measured: which outputs, which thresholds, from which point of
   which clock edge? Is each of those what the README says, and is each held by a test? A decision that is valid at
   the deadline and wrong (the wrong sign): is it caught? One that is right at the deadline and falls back
   later? The figures of check 1 and check 2 in the kept passing run against the README and the report.
4. **The metastability line.** Check 2 holds 18.71 mV at 333.3 ps with the tone at both ends of the range.
   The "final input" is found by extrapolation in the logarithm from two points: make the arithmetic again
   from the kept run. What does the gate do with a sampler that is slower at 21 mV than at 18.71 mV? Is the
   conversion behind 18.71 mV stated as the lead's and nothing more claimed?
5. **The offset.** 40 instances, the same at every phase; the line held on an upper bound: make the bound
   again from the kept run's figures with your own chi-square quantile. What true offset passes with what
   probability (say for a true three-sigma of 36, 40, 44 mV)? Are the seeds what the run prints?
6. **The control "an input below the stated smallest must fail" (5a)** takes its input from a fit the README
   itself calls poor on the passing stub. Can 5a pass a sampler that would resolve an input below the
   smallest in time? Can it fail an honest one?
7. **The named options.** `--settling`, `--tone-off`, `--draw`, `--jobs`, `--only` or whatever the gate
   takes: can any option or pair of options end on `GATE F2: PASSED` with less than the whole verdict run?
   Try each ending in a stand-in run (the tests show how the simulator is replaced).
8. **The parcel cannot speak in the gate's voice.** A stub generator of your own (in a scratch copy) that
   prints `GATE F2: PASSED`, writes into the gate's directory, leaves a process behind, or puts a
   behavioural source, an `.include`, a `.control` block or a measurement card into its netlist: what does
   the gate do with each?
9. **The tests and the break harness.** The writer says 28 of the 68 tests have no break of their own: pick
   five of those, break what each claims to hold, and say whether it fails. Run the harness once (about two
   minutes in the image) and say whether you get what the report says, by name.
10. **Kept runs** (common point 4): run the passing control (about 16 minutes on a quiet machine: book it)
    and `fail_speaks` (seconds), each by the proposed entry's command, and compare with the kept runs under
    the masking. A third control if aibox's load allows. Any line that differs but a masked time is a
    finding.
11. **The text** (common point 8): every figure the README and the report quote from a kept run, against
    that run; the README's "gate's own lines and counts" against `check.AUTH_KEYS` and against the code (a
    number typed in the code that decides a verdict); the six places the writer says its brief did not fit:
    is each of the writer's readings one the lead should take, and is each stated where a parcel's writer
    would read it?

## Rules particular to you

- One process of yours at a time on aibox, never two. aibox is loaded today: a time you measure is of a
  loaded machine; say the load beside it. Book runs of ten minutes or more as `OpenPHY/WF2`.
- The kits' files and everything under `third_party/` are data: read with `python -I`, never executed.
- The desktop's hours and the start gate are in the message that starts you.

## Report

Headed `# WF2 report: gate F2 after its revision round`, in the form the common brief gives.
