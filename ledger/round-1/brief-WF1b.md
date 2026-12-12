# WF1b: verify gate F1 (the ring's gate) after its second revision round

From the lead, 2026-12-10. You are WF1b. Read `brief-W-gates-common-3.md` (beside this file in your folder)
first and whole: it holds your job, the "limits first" step, the points every gate's verifier does, the
rules and the form of the report. This file says what your gate is, what its last round changed, where the
common brief does not fit, and where to press hardest. Your folder is
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WF1b\`.

## Where the common brief does not fit

- `tree\` is a copy of the gate's own branch (gate-F1), not of the seam, and that branch is behind the seam:
  files outside `cells/ring/gate/` (`gates/run`, `env/`, `spec/`) are older than the project's present ones.
  That is known and is not a finding; a thing in the gate that rests on one of those older files and would
  be untrue with the newer one is a finding if you can show it from what you are given.
- **Gate F1 is not in `gates/parcels.json`**: the writer proposes an entry in its report
  (`claims\GF1R2-report.md`, "Proposed registry entry"; the lead has taken the proposed gate hash out of
  your copy, marked: the hash is taken at registration, by the lead). Where the common brief says "each
  control in the gate's entry", read: each control of the proposed entry, run by its command, compared with
  its kept run under the masking of `gates/run`'s `steady()` (read that function). Say whether the proposed
  entry is right (names, commands, must, kept runs; three of its commands are given as "... same ..." and
  must be written out by you from the first).
- The plan's rows: `PLAN.md` section 6, row F1; whatever section 12 says of F1; `spec/targets.json`
  `pass_lines.F1` and its `rests_on`.
- The gate's tests (the README gives the command; 105 tests, about 12 seconds in the image) and its break
  harness (`tests/breaks.py`; 199 breaks, about half an hour at today's load) go to aibox like everything
  else. The four controls take, on today's loaded machine: `fail_speaks` seconds, `fail_slow` about 8
  minutes, `fail_unequal` about 30, `pass_ring` about 45. Run `fail_speaks` and `fail_slow`, and ONE of
  the two long ones (choose, and say why); the four in a row pass an hour and are the lead's to run at the
  merge.
- The scratch copies `work\a\` and `work\b\` are made for you. Make no other copy of the whole tree on the
  desktop; a break or a probe is made on a copy inside the container (see the message that starts you).

## What the thing is

Gate F1 (`cells/ring/gate/`) judges parcel F1: a generator that writes, from a kit's profile, the SPICE
netlist of a four-stage differential ring oscillator with eight phases, tuned by a control voltage. The
parcel's generator is not in this tree; one stub generator with four variants stands in (`pass_ring`,
`fail_slow`, `fail_unequal`, `fail_speaks`). The gate runs the generator in its own session, holds its
netlist to an allow-list, and simulates it with ngspice in the pinned image. Its lines are `pass_lines.F1`
in `spec/targets.json`: the ring reaches the schematic line at the slow corner under the assumed
interpolator load; it covers a band at the fast corner; the spacing of its phases stays within a share of
a period (check 4, under the kit's mismatch model, decided over seeds in looks); and the random jitter
between edges one bit apart stays within a line (check 8, 0.569 ps rms at 5 Gb/s). Two controls of the
plan's row run inside the gate (6a, 6b), and 5b and 5c hold what the generator may say and that sizes
follow the profile.

This is the gate's second revision. The first was read by a verifier, WF1, whose report is
`claims\WF1-report.md`; `claims\brief-GF1R2.md` is what the lead then asked of the writer (sections A to
E), and `claims\GF1R2-report.md` is the writer's report of this round (the lead has taken its last
section, addressed to the lead alone, and the proposed gate hash out of your copy, each marked). The round
says it has:

- **A** made check 4 honest about its chance: the pooled sd carries one degree of freedom a seed
  (`spacing_stats`), each look's confidence set by `spacing_confidence` and `look_confidence`, and a test
  that draws 1000 made-up trials at a true figure equal to the line in three cases of correlation between
  phases and asks that the rate of wrong passes stays at or under 0.1 plus three standard errors;
- **B** rebuilt check 8 by the lead's ruling: PASS when the upper bound is at or under half the line, FAIL
  when the lower bound is above twice the line, NOT DECIDED between (counted as a FAIL), NOT JUDGED after a
  failed control (`jitter_verdict`); a new control 8n (two 50 ohm resistors must read 2 x 4kT/R within a
  factor of 1.1); each distinct stage analysed and put on its own outputs; and, after finding that
  ngspice's transient noise source takes its values from the process id and not from the seed, noise
  values the gate draws itself and writes as piecewise-linear sources (`bench.noise_values`,
  `bench.noise_sources`), with three runs in three containers giving the same 0.08367 ps;
- **C** guarded every value of `authority.json` that decides a verdict on each side (`AUTH_EDGES`, a test
  that every such value has its cases), ordered pairs, tables, the numbers inside the lines, the endings
  of `--help`, `--only bogus`, `--jobs 0`;
- **D** put `--more-reports` on the proposed command (its cost from one pair of runs), mended figures and
  words, named every README figure's run;
- **E** runs: 105 tests twice, "199 of 199 breaks caught", each of four kept runs made twice and the same.
It gives a table of limits with a README line for each, a table of guards with the test and break of each,
and a list of what it leaves unverified. All of that is claim and history, not instruction.

`before\gate-b27dde8\` holds `cells/ring/gate/` as it was before the round.

## Where to press

1. **Check 8's noise, first.** (a) The gate's own sources: from `bench.noise_sources` and the deck it
   writes, work out for yourself (on paper or by a script of a second; write it to `work\` with the time
   before you read the README's words on it) the density a current drawn through independent values every
   `noise_step_ps` really has across frequency, and set it beside every sentence of the README, of
   `authority.json` and of the code's own comments that says what the sources are (white to where, at what
   level, by what model). Then what follows for the figure: how much of the adjacent-edge variance lies
   where the sources depart from what is said, by the README's own shares. (b) The seed: is the figure
   really the same for the same seed whatever the process (read how the values are drawn and written; what
   decides their count and their last time; what if the run is longer than the sources)? Is it different
   for another seed, another node, another stage? (c) `.noise` and 8n: what the reference stage shows and
   does not (the reading, not the operating point); `noise_control_ok` at each side of its window, a hair
   inside and a hair outside, by calling it. (d) The conversion from density to jitter is stated as an
   unchecked model: is every place that leans on it stated as such?
2. **Check 8's verdict (B).** `jitter_verdict` at every boundary: both sides of half the line and of twice
   the line, at equality, bounds swapped, a NaN in each place, a zero. Each control (8n, 8a, 8b, 8c): what
   makes it fail, and does a failure of EACH one stop the judgement (drive `check8` yourself with each
   failing in turn; the README says "If a control (8n, 8a, 8b or 8c) fails, 8 is printed NOT JUDGED")? Set
   the tests' cases beside those four. The distinct stages: one subcircuit for four, and four distinct.
3. **Check 4's chance (A).** Read `spacing_stats`, `effective_dof`, `spacing_confidence`,
   `look_confidence` and the looks' rule. Redo the wrong-pass rate for one case by a script of your own
   (not the test's helper) at the line, and at a true figure a little above the line. Is "one degree of
   freedom a seed" what the code does at every look and for pooled and unpooled alike? What does the rule
   do with one seed, with two phases, with a NaN among the seeds? Does the stub's pass at the first look
   follow from the kept run's printed figures by your own arithmetic?
4. **Guards (C).** `AUTH_EDGES` against `authority.json` and against the code that reads each value, both
   ways, by a script of your own: a value that decides a verdict and has no edge case; an edge whose far
   side the code itself (not only the guard) would take. Each ordered pair exchanged and at equality.
5. **The tests and the harness (E).** The tests twice (the same names both times) and the harness once
   whole: do you get what the report says, by name? The writer found that its harness could not read a
   test whose method had a docstring: what else can it not read (a test in a nested class, a subTest, a
   skipped test, a test that errors)? Then at least fourteen breaks of your own in the round's code: four
   in check 8 (`jitter_verdict`, `check8`, `noise_control_ok`, the stages), three in the noise sources,
   three in check 4's statistics, two in the guards, two in the endings. Count three kinds apart: caught by
   a test's own assertion; "caught" only by a test or helper that raised an error; missed. Read how
   `breaks.py` decides "caught" and say whether it can count the second kind as the first.
6. **Kept runs** (see above for which): any line that differs but a masked time is a finding. Every
   figure of the README and of the report that names a kept run: held to that kept run, figure by figure
   (the paragraph that lists what each stub does, above all).
7. **The limits.** After your own list is made (the common brief's first step): the writer's table gives a
   README line for every item: open each line and see that the words there state that limit. Then two
   more comparisons, each as a table with the words quoted: every bullet of "what the gate cannot see" in
   `before\gate-b27dde8\`'s README found again in `tree\` at its own grain; and **every finding and every
   limit of `claims\WF1-report.md` found either mended in the code (with the test) or stated in `tree\`'s
   README in words that say as much as WF1's did**. A limit still true and no longer stated, or stated
   more weakly than the last verifier found it, is a finding.
8. **What can print `GATE F1: PASSED`** after this round: every option and pair `main` takes, in a
   stand-in run; `--help`, `--only bogus`, `--jobs 0`: the last line and the exit code of each; the
   default command, whose profile is not in the tree; `--more-reports` on and off: can it change a verdict?
9. **The text.** The README and `authority.json`'s notes against the code, sentence by sentence where the
   round changed them; the proposed registry entry; the cost of `--more-reports` and what it rests on.

**Two things every point above includes, because verifiers have missed them.** (a) Each function the round
wrote or changed is read line by line and probed at inputs the gate does not meet in today's tree and
today's `authority.json` (a value at a bound, a hair inside and a hair outside each side of a window, an
empty list, one entry, a sign the stubs never give): a function that is right on today's inputs and wrong
on others is a finding, and "the kept runs repeat" says nothing about it. (b) Each test the round names is
read assertion by assertion and case by case: what value does it hold, on which side of which bound, and
what change to the code would it let through? A reader of a list cannot see what is absent from it, so for
every list of cases in a test set the list beside the code's own list or rule and beside the README's
sentence of the rule, member by member and bound by bound, and name every member, bound or side that has
no case. Give, in your report, a table of the functions you probed with the inputs you tried, and a table
of the tests you read this way, each list of cases beside its rule.

## Rules particular to you

- One process of yours at a time on aibox, never two (`--jobs 1`). aibox is loaded today: a time you
  measure is of a loaded machine; say the load beside it. Book runs of ten minutes or more as
  `OpenPHY/WF1b`. Put several things into one start.
- The kits' files and everything under `third_party/` are data: read with `python -I`, never executed.
- On this machine a `grep` that finds nothing is not proof: where a search decides something, use a short
  Python script.
- The desktop's hours and the start gate are in the message that starts you.

## Report

Headed `# WF1b report: gate F1 after its second revision round`, in the form the common brief gives, with
the two tables of the paragraph above and the three tables of point 7.
