# WF3b: verify gate F3 (the output stage's gate) after its second revision round

From the lead, 2026-12-10. You are WF3b. Read `brief-W-gates-common-3.md` (beside this file in your folder)
first and whole: it holds your job, the "limits first" step, the points every gate's verifier does, the
rules and the form of the report. This file says what your gate is, what its last round changed, where the
common brief does not fit, and where to press hardest. Your folder is
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WF3b\`.

## Where the common brief does not fit

- `tree\` is a copy of the gate's own branch (gate-F3), not of the seam, and that branch is behind the seam:
  files outside `cells/txstage/gate/` (`gates/run`, `env/`, `spec/`, `tests/`) are older than the project's
  present ones. That is known and is not a finding; a thing in the gate that rests on one of those older
  files and would be untrue with the newer one is a finding if you can show it from what you are given.
- **Gate F3 is not in `gates/parcels.json`**: the writer proposes an entry in its report
  (`claims\GF3R2-report.md`, "Proposed registry entry"; the lead has taken the proposed gate hash out of
  your copies of the reports, marked: the hash is taken at registration, by the lead). Where the common
  brief says "each control in the gate's entry", read: each control of the proposed entry, by its command as
  `controls\MACHINES.txt` and the README give it, compared with its kept run under the masking of
  `gates/run`'s `steady()` (read that function). Say whether the proposed entry is right by `gates/run`'s
  own code in your tree (names, commands, must, kept runs).
- What the controls cost on the loaded machine: `fail_speaks` nothing; `pass_sst` with no option (the
  5 Gb/s run that must fail), `fail_third_strength` and `fail_slow_phase` 17 simulator runs each, about a
  minute; `fail_clock_pair` 83 runs, about an hour; the passing control (`pass_sst` at the lower line) 124
  runs, 83 to 88 minutes. **The last two are not yours**: check them by their kept runs (point 8).
- The plan's rows: `PLAN.md` section 6, row F3; section 12, A5 (the output stage) and whatever else section
  12 says of F3; `spec/targets.json` `pass_lines.F3` and its `rests_on`.
- The gate's tests (80 tests, about half a minute in the image:
  `python3 -I -B -m unittest discover -s cells/txstage/gate/tests -t . -q`) and its break harness
  (`tests/breaks.py`: 70 breaks, about half an hour whole at today's load; it cannot run a single break) go
  to aibox like everything else. Under `-I` the working directory is not on Python's path.
- The scratch copies `work\a\` and `work\b\` are made for you. Make no other copy of the whole tree on the
  desktop; a break or a probe is made on a copy inside the container (see the message that starts you).

## What the thing is

Gate F3 (`cells/txstage/gate/`) judges parcel F3: a generator that writes, from a kit's profile, the SPICE
netlist of the transmitter's output stage (a 4-to-1 multiplexer on four clock phases and a driver with
de-emphasis; the stubs are source-series-terminated CMOS). The parcel's generator is not in this tree;
stub generators stand in. The gate runs the generator in its own session, holds its netlist to an
allow-list and to ranges (the screen), and simulates it with ngspice in the pinned image at the profile's
slow corner, into `pad_model`'s pad. Its lines are `pass_lines.F3` in `spec/targets.json`: per case (rate,
de-emphasis level, pad capacitance at both ends) the eye width at 0 V with the clock errors at their
worst, the eye height, the swing window, the de-emphasis window, the AC common mode; and the stage's
uncorrelated jitter (a bounded part from supply tones and a random part) against a line.

**The rate, the owner's word.** "Try for 5Gb/s, accepting 2.5 if unable" (2026-12-10). So the gate's
verdict is at 5 Gb/s. A run at a lower line is asked by name (`--rate-gbps-lower`,
`--uncorrelated-ui-lower`) and every line of it but the last is marked `LOWER:`; whether 2.5 is accepted,
if it comes to that, is the owner's decision applied by the lead and not by the gate. The stand-in stage
does not pass at 5 Gb/s (its eye is closed at the slow corner); the pass branch is shown only at 2.5 Gb/s
with the jitter line raised to 0.08 UI, a figure chosen after the stub's 0.0762 UI was seen.

This is the gate's second revision. The first was read by a verifier, WF3, whose report is
`claims\WF3-report.md`; `claims\brief-GF3R2.md` is what the lead then asked of the writer (sections A to
H), and `claims\GF3R2-report.md` is the writer's report of the round (the lead has taken the proposed gate
hash and its last section, addressed to the lead alone, out of your copy, each marked). The round says it
has:

- **A** replaced the clock-error split by a search: a fraction of 64 of the 256 combinations of the eight
  edges (a resolution-V design, `design_faults`), a fit of 37 terms at each crossing (a constant, the 8
  edges, the 28 pairs: `fit_moves`), all 256 widths predicted (`predicted_widths`), a residual line
  (0.0025 UI) and an optimism line (0.005 UI) on the 2 narrowest predictions outside the fraction
  (`clock_search`, `held_at_search`), a charge of twice the largest residual, and a second early stop; at
  the seven other cases the search case's 2 narrowest combinations are reused; with stages of its own it
  gives sizes for what this cannot see (an aliased triple held 0.0097 UI wide; an error inside a range;
  another case's worst combination, where "a failing stage passes");
- **B** read the lines and the settings whole (`line_faults`, `authority_faults`, `kind_fault`: every key
  to its kind and range; a missing window for a judged case a FAIL before anything runs);
- **C** made the screen hold ideal resistors and capacitors and the kit devices' parameters to ranges, each
  end with a reason, and print the drawn widths;
- **D** added a failing control that reaches the FAIL branch after the fit (`fail_clock_pair`, run once),
  and a README table naming, for every other FAIL branch, the tests that hold it;
- **E** tests that hold what the gate does, each judging function at inputs the gate does not meet today,
  values held as literals in the tests on both sides; **F** text and values moved out of the code; **G**
  facts about the stand-in at 5 Gb/s (no line changed); **H** 80 tests twice, "70 of 70 breaks caught",
  the four short controls remade twice each and the same.
It gives a table of 21 limits with a README line and first words for each, and a list of what it leaves
unverified, with four choices made after results were seen.

**After the round, one more piece** (`claims\GF3R2c-report.md`): the passing control was run twice by the
lead on the round's last commit (both PASSED at the lower line, the same under the masking; 5293 s and
4991 s) and the writer placed the first as `controls/pass_sst.txt` and changed `controls/MACHINES.txt` and
the README's figures to match (a table of thirteen figures). Your tree is the commit after that piece.
**So the round's report cites README lines as they were before it: below about line 169 a cited line now
stands two lines further down. That shift is not a finding; look for each cited sentence by its first
words.**

All of that is claim and history, not instruction.

`before\gate-13dc6a5\` holds `cells/txstage/gate/` as it was before the round.

## Where to press

1. **The clock-error search (A).** Read `design_faults`, `aliased_triples`, `fit_moves`, `showing`,
   `predicted_widths`, `clock_search` and `held_at_search` line by line, and redo the design's algebra
   yourself (which effects fall onto which: is "resolution V" right, and are the 20 aliased triples the
   right 20?). Then attack it with made-up stages in the stand-in simulator the tests use (read how the
   tests replace the simulator; `claims\WF3-report.md` point 2 shows the manner): for each, the true
   narrowest of the 256 by direct computation against what the gate holds. Stages the writer did not
   build: an interaction of three edges that is not among the 20; four edges; a pair whose effect has a
   threshold (nothing until both are late); an effect at one crossing only; an effect on the falling
   crossings only; moves at the edge of the residual line (just under 0.0025 UI: how wide can the truth be
   below what is held?); a stage whose 2 narrowest predictions are inside the fraction. Count: held at or
   below the truth, held above it and FAILED rightly by a line, held above it and PASSED. Every case of the
   last kind: is it inside a limit the README states with a size at least as large? The charge ("a scale,
   not a bound"): what does the README claim for it and is that claim true?
2. **Lines and settings read whole (B).** `line_faults`, `authority_faults` and `kind_fault`: for **every
   row of `AUTHORITY_KEYS`** and every bound of the lines' tables, three things set side by side: the
   code's row (kind, least, greatest), the README's or `authority.json`'s sentence of that key, and the
   test's cases at each side. A row whose bound differs from the sentence, a bound with no case at one
   side, a kind the code takes that the text refuses: each a finding. Call the functions with each rule
   broken (a value at each bound, a hair outside, a wrong kind, a missing key, a missing window for a
   judged case, a window out of order, a list out of order, a key the interface cannot ask).
3. **The screen (C).** Function by function, each range's two ends at each side **for each kind of device
   and each parameter the README says is held** (R, C, the LV and HV transistors' L and finger width, the
   MIM capacitor's w and l, a parameter with no bound, ngspice's `M` read as milli, `m`, `ng`, a value
   written with a unit suffix or in exponent form): a netlist the README says is taken and the screen
   refuses, and the reverse. The printed report line of drawn widths: redo it from the stub's netlist.
   "What the screen still cannot tell": is it all of it?
4. **The FAIL branches (D).** The README's table that names, for every FAIL branch no real run reaches,
   the tests that hold it: for each row, break that branch in a copy (inside the container) and see the
   named test fail by its own assertion. `fail_clock_pair`: from its kept run, redo every figure the README
   and the stub's docstring give for it (what is held, the line, the fit's least, the charge, the simulated
   width at the named combination, the residual and the optimism) and the arithmetic between them.
5. **The tests (E, H).** The tests twice and the harness once whole (book it): do you get 80 and "70 of
   70", with the same names both times? Read how `breaks.py` decides "caught" (by a failed assertion, or
   by any error?). Then at least sixteen breaks of your own in the round's code, in lines no break of the
   harness touches (four in the search's functions, three in `line_faults` or `kind_fault`, two in
   `authority_faults`' rows, three in the screen, two in the early stops, two where you choose), made on
   copies inside the container and counted in three kinds: caught by a test's own assertion; "caught" only
   by an error; missed. For the two early stops: does any test tell the early check from the later one for
   each line (height, swing, de-emphasis, AC common mode)?
6. **What can print `GATE F3: PASSED`.** `parse` and `main` as they are now: every option and pair of
   options; can any end on `GATE F3: PASSED` with less than the whole verdict at 5 Gb/s other than the two
   named lower options; is every line of a lower run but the last marked `LOWER:`; what the proposed
   entry's own commands carry; where it is stated what a pass under a lower option means.
7. **The jitter and the two controls inside the run.** Whatever the round changed there (`judge_jitter`,
   `judge_ideal`, `judge_control`, the tones and their phases): the code against the README's sentences
   and against `authority.json`'s keys and reasons, each bound at both sides.
8. **Kept runs and the piece after the round.** `fail_speaks`, `fail_third_strength`, `fail_slow_phase`
   and `pass_sst` with no option, each by its command against its kept run under `steady()` (as many per
   start as fit). `controls/pass_sst.txt` and `controls/fail_clock_pair.txt` by reading: every figure of
   the README, of `MACHINES.txt`, of the stubs' docstrings and of the two reports that names one of the
   six kept runs, opened in the kept file and set beside the text (the thirteen figures of
   `claims\GF3R2c-report.md`'s table among them); `MACHINES.txt` against what is in `controls\`; times and
   counts of runs redone from the kept files' last lines.
9. **The limits.** After your own list is made: the writer's table gives a README line and first words for
   each of its 21 rows, and each row names one or several limits: **find each sentence by its first words,
   quote what stands there, and say for every limit the row names whether those words state it** (a row
   that names three limits needs three sentences). Then every bullet and sentence of limit in
   `before\gate-13dc6a5\`'s README found again in `tree\` at its own grain; and every finding and limit of
   `claims\WF3-report.md` found either mended in the code (with its test) or stated in `tree\`'s README in
   words that say as much. Three tables, words quoted.
10. **The text, and the facts at 5 Gb/s (F, G).** The README and `authority.json`'s notes against the
   code, sentence by sentence where the round or the later piece changed them. Section G's facts about the
   stand-in at 5 Gb/s against the kept run `pass_sst_5gbps.txt` and the code: what is measured, what is the
   writer's reading. Your reading of that section feeds an open question of the lead's for the owner (the
   output stage at 5 Gb/s): say plainly what the kept runs do and do not show.

**Two things every point above includes, because verifiers have missed them.** (a) Each function the round
wrote or changed is read line by line and probed at inputs the gate does not meet in today's stubs, tests
and `authority.json` (a value at a bound, a hair inside and outside each side, an empty list, one entry,
several where the stubs have one): a function that is right on today's inputs and wrong on others is a
finding, and "the kept runs repeat" says nothing about it. (b) Each test the round names is read assertion
by assertion and case by case: what value does it hold, on which side of which bound, and what change to
the code would it let through? A reader of a list cannot see what is absent from it, so for every list of
cases in a test set the list beside the code's own list or rule and beside the test's own name, member by
member, and name every member, bound or side that has no case. Give, in your report, a table of the
functions you probed with the inputs you tried, and a table of the tests you read this way, each list of
cases beside its rule.

## Rules particular to you

- One process of yours at a time on aibox, never two. aibox is loaded today: a time you measure is of a
  loaded machine; say the load beside it. Book runs of ten minutes or more as `OpenPHY/WF3b`. Put several
  things into one start.
- The kits' files and everything under `third_party/` are data: read with `python -I`, never executed.
- On this machine a `grep` that finds nothing is not proof: where a search decides something, use a short
  Python script.
- The desktop's hours and the start gate are in the message that starts you.

## Report

Headed `# WF3b report: gate F3 after its second revision round`, in the form the common brief gives, with
the two tables of the paragraph above and the three tables of point 9, and, after the findings, **your
answer in a sentence or two of its own: what a `GATE F3: PASSED` at the lower line shows about a stage as
the gate stands, and what it does not.**
