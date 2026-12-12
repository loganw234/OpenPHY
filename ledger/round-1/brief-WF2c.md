# WF2c: verify gate F2 (the sampler's gate) after its third revision round

From the lead, 2026-12-10. You are WF2c. Read `brief-W-gates-common-3.md` (beside this file in your folder)
first and whole: it holds your job, the "limits first" step, the points every gate's verifier does, the
rules and the form of the report. This file says what your gate is, what its last round changed, where the
common brief does not fit, and where to press hardest. Your folder is
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WF2c\`.

## Where the common brief does not fit

- `tree\` is a copy of the gate's own branch (gate-F2), not of the seam, and that branch is behind the seam:
  files outside `cells/sampler/gate/` (`gates/run`, `env/`, `spec/`) are older than the project's present
  ones. That is known and is not a finding; a thing in the gate that rests on one of those older files and
  would be untrue with the newer one is a finding if you can show it from what you are given.
- **Gate F2 is not in `gates/parcels.json`**: the writer proposes an entry in its report
  (`claims\GF2R3-report.md`, "Registry entry I propose"; the lead has taken the proposed gate hash out of
  your copy, marked: the hash is taken at registration, by the lead). Where the common brief says "each
  control in the gate's entry", read: each control of the proposed entry, run by its command, compared with
  its kept run under the masking of `gates/run`'s `steady()` (read that function). Say whether the proposed
  entry is right (names, commands, must, kept runs).
- The plan's rows: `PLAN.md` section 6, row F2; section 12, A4 (the common-mode tone) and whatever else
  section 12 says of F2; `spec/targets.json` `pass_lines.F2` and its `rests_on`.
- The gate's quick tests (`python3 -I -B -m unittest discover -s cells/sampler/gate/tests -t . -q`, 125
  tests, about half a minute in the image) and its break harness
  (`python3 -I -B cells/sampler/gate/tests/break_gate.py`, 101 breaks, about twelve minutes at today's load)
  go to aibox like everything else.
- The scratch copies `work\a\` and `work\b\` are made for you. Make no other copy of the whole tree on the
  desktop; a break or a probe is made on a copy inside the container (see the message that starts you).

## What the thing is

Gate F2 (`cells/sampler/gate/`) judges parcel F2: a generator that writes, from a kit's profile, the SPICE
netlist of the receiver's sampler (a clocked comparator; the stubs are StrongARM latches). The parcel's
generator is not in this tree; four stub generators stand in (`pass`, `fail_half_gain`, `fail_small_pair`,
`fail_speaks`). The gate runs the generator in its own session, holds its netlist to an allow-list, and
simulates it with ngspice in the pinned image at the profile's slow corner. Its lines are `pass_lines.F2` in
`spec/targets.json`: the smallest input (50 mVpp) resolved within the resolve time (333.3 ps, half a period
of the 6 Gb/s clock) after a full-swing decision the other way; the offset's three sigma inside its line;
the metastability line (the final input at most 18.71 mV); "the input passes 3 GHz"; and the common-mode
tone line (150 mVpp at 120 MHz on the inputs while the other lines are met).

**The rate, the lead's word.** The owner's decision for the sampler is "Hold to 6 if able, settling with 5
if unable" (2026-12-10). So the gate's verdict is at the 6 Gb/s clock (1.5 GHz, 333.3 ps), and
`--settling` prints the same lines at the 5 Gb/s clock as a report that is never a verdict.

This is the gate's third revision. The second was read by a verifier, WF2b, whose report is
`claims\WF2b-report.md`; `claims\brief-GF2R3.md` is what the lead then asked of the writer (sections A to
H), and `claims\GF2R3-report.md` is the writer's report of this round (the lead has taken its last section,
addressed to the lead alone, and the proposed gate hash out of your copy, each marked). The round says it
has:

- **A** closed what the parcel's generator can reach in the gate's own process: every import made at the
  top of `check.py`, every directory of the tree taken off `sys.path` before the parcel's first process
  (`close_path`), threads in place of `multiprocessing`, and a watch (`own_marks`, `own_changes`, `finish`)
  that hashes the gate's own directory and lists the names at the tree's top, with a named FAIL on a change;
- **B** rebuilt control 5a: of the worse side only (the larger tau, the positive on a tie); each fallback
  named; a flat ladder a FAIL by name; 5a passing only by a late decision. **And a departure from the
  lead's brief, stated by the writer: a crossing that is missing counts as "late" when the cycle was not
  valid at the deadline and the other decision is not held at the deadline or before the next edge;
  otherwise it is a FAIL by name.** The brief had said a missing crossing fails 5a; under that rule the
  passing stub failed 5a;
- **C** made check 4 carry the tone: one deck for each of four held phases, a line a phase, the aperture
  reported at the worst;
- **D** given all 59 entries of `authority.json` a kind, two ends and a reason (`AUTH_RANGES`,
  `auth_faults`, relations between values), made "the same instance" a distance, refused options that are
  not whole numbers on the gate's own lines, judged a crossing at its own edge alike at every cycle;
- **E** put WF2b's seventeen breaks in the harness (101 breaks, "101 of 101"), each named to a test;
- **F** proposed a registry entry; **G** named every README figure's run; **H** remade the four kept runs,
  each said to be reproduced by a second run (the second of them is a run the lead made: the message that
  starts you says how it ended).
It gives a table of limits with a README line for each, a table of judging functions with the inputs they
are tested at and each list of cases beside its rule, and a list of what it leaves unverified. All of that
is claim and history, not instruction.

`before\gate-7c52555\` holds `cells/sampler/gate/` as it was before the round.

## Where to press

1. **The departure in 5a, first and hardest.** The lead has accepted it for now and wants it broken if it
   can be. Read `missing_crossings()` and the 5a block whole, and the README's and
   `control_below_smallest.about`'s words on it clause by clause against the code. Then, with written-down
   measures of your own fed to the judging code, and with at least one real netlist in the simulator if
   aibox's load allows: can a sampler that resolves an input below the stated smallest **in time** leave
   crossings missing in the way the rule counts as late, and so pass 5a? Can a sampler whose control
   decision is simply never made (outputs stuck, both high, both low, oscillating) pass 5a as "late"? What
   does "the other decision is not held" read, at which times, on which outputs, and what happens at
   equality with each threshold and with a NaN in each read? Is every way the rule can say "late" one where
   check 1 would have failed that sampler at that input? Say plainly whether 5a after this round still does
   the row's job ("an input below the stated smallest must fail"), and what the passing stub's kept run
   shows of it (which cycles are missing, what the two reads were).
2. **The rest of 5a (B).** From the kept runs, make the control's input and the prediction again by hand
   from the fit's printed tau, a and e, for the worse side. The tie rule: who holds it, with what inputs,
   and what if the two taus differ by a rounding? Each fallback's clause: reachable, named, tested on both
   sides? On `fail_half_gain` and `fail_small_pair` 5a's first line now FAILs "made the wrong way": the
   writer believes the tone moves their balance point past the control input and says it is not shown.
   Show it or refute it from the kept runs and one run of your own if the load allows.
3. **What the generator can reach (A).** Read `close_path`, `own_marks`, `own_changes`, `finish` and
   `entry` line by line against the README's section on it (every sentence that says "every", "any",
   "all"). Probe each at inputs today's tree does not give: a file of the gate's directory changed at its
   start, in its middle, at its very end, a file larger than any there today, a file added, removed,
   renamed, a directory added, a `__pycache__` or `.pyc` put there, a link; a name added at the tree's top
   and one changed in place. For each: named by a FAIL, stated as unseen, or a finding. What do the three
   tests of the watch actually call, and with what? When is the first mark taken and when the second, and
   what can the parcel's process do between? Is anything imported, or any path put back, after the
   generator has run (threads, `entry()`'s restore, a late import inside a function)?
4. **Check 4 with the tone (C).** `deck_bandwidth` against `rests_on.common_mode_tone_line`, word for
   word. The four phases: why these, what a phase between them could do, and is that stated? Each phase's
   line and the "worst" report: made again from a kept run's figures. `--tone-off`: what it prints and
   whether it can end in PASSED.
5. **Settings read whole (D).** `AUTH_RANGES` against `authority.json` and against the code that reads
   each entry, both ways, by a script of your own: a key the code reads that has no range; a range whose
   end the code cannot take (feed each end and a hair past it to the code that uses it, not only to
   `auth_faults`); every relation between two values, each side and at equality; a relation that can never
   fire. `same_within_mv` as a distance at the distance exactly. The parser: every option at a wrong kind,
   and how each refusal ends (last line, exit code).
6. **The tests and the harness (E).** The tests twice (the same names both times) and the harness once
   whole: do you get what the report says, by name? The writer's table of judging functions and of case
   lists, row by row, against the tests themselves and against the code's rule: a row's cases that are not
   all in the test is a finding. Then at least fourteen breaks of your own in the round's code: four in
   5a and `missing_crossings`, three in the watch and `close_path`, two in `deck_bandwidth` and check 4's
   judging, three in `auth_faults` and the ranges, one in the parser, one in `offset_figure`. Count three
   kinds apart: caught by a test's own assertion; "caught" only by a test or helper that raised an error;
   missed. Read how `break_gate.py` decides "caught" and say whether it can count the second kind as the
   first.
7. **Kept runs** (common brief): the passing control (about 15 minutes at today's load: book it) and
   `fail_speaks` (seconds), each by the proposed entry's command, compared with the kept runs under the
   masking; a third control if the load allows. Any line that differs but a masked time is a finding.
   Every figure of the README and of the report that names a kept run: held to that kept run, figure by
   figure (the stub table's rows above all).
8. **The limits.** After your own list is made (the common brief's first step): the writer's table gives a
   README line and its opening words for every item, its own and WF2b's: open each line and see that the
   words there state that limit. Then take the README's section on what the gate cannot see in
   `before\gate-7c52555\` bullet by bullet and find each in `tree\` at its own grain, with the words
   quoted: a limit still true and no longer stated, or stated more weakly, is a finding.
9. **What can print `GATE F2: PASSED`** after this round: every option and pair `main` takes, in a
   stand-in run; a refused option's last line and exit code; the default command, whose profile is not in
   the tree.
10. **The text.** The README and `authority.json`'s notes against the code, sentence by sentence where
   the round changed them. The registry entry proposed. The README's sentence about the second run of each
   kept run.

**Two things every point above includes, because verifiers have missed them.** (a) Each function the round
wrote or changed is read line by line and probed at inputs the gate does not meet in today's tree and
today's `authority.json` (a value at a bound, a larger file, an empty list, one entry, a sign the stubs
never give): a function that is right on today's inputs and wrong on others is a finding, and "the kept
runs repeat" says nothing about it. (b) Each test the round names is read assertion by assertion and case
by case: what value does it hold, on which side of which bound, and what change to the code would it let
through? A reader of a list cannot see what is absent from it, so for every list of cases in a test set the
list beside the code's own list or rule **and beside the writer's table of cases in its report**, member by
member and bound by bound, and name every member, bound or side that has no case. Give, in your report, a
table of the functions you probed with the inputs you tried, and a table of the tests you read this way,
each list of cases beside its rule.

## Rules particular to you

- One process of yours at a time on aibox, never two (`--jobs 1`). aibox is loaded today: a time you
  measure is of a loaded machine; say the load beside it. Book runs of ten minutes or more as
  `OpenPHY/WF2c`. Put several things into one start.
- The kits' files and everything under `third_party/` are data: read with `python -I`, never executed.
- On this machine a `grep` that finds nothing is not proof: where a search decides something, use a short
  Python script.
- The desktop's hours and the start gate are in the message that starts you.

## Report

Headed `# WF2c report: gate F2 after its third revision round`, in the form the common brief gives, with
the two tables of the paragraph above. Point 1's answer comes first in the findings, whatever it is.
