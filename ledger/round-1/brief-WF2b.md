# WF2b: verify gate F2 (the sampler's gate) after its second revision round

From the lead, 2026-12-10. You are WF2b. Read `brief-W-gates-common-2.md` (beside this file in your folder)
first and whole: it holds your job, the "limits first" step, the eight points every gate's verifier does,
the rules and the form of the report. This file says what your gate is, what its last round changed, where
the common brief does not fit, and where to press hardest. Your folder is
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WF2b\`.

## Where the common brief does not fit

- `tree\` is a copy of the gate's own branch (gate-F2 at commit 7c52555), not of the seam. **Gate F2 is not
  in `gates/parcels.json`**: the writer proposes an entry in its report (`claims\GF2R2-report.md`,
  "Registry entry"; the lead has taken the proposed gate hash out of your copy of the report, marked: the
  hash is taken at registration, by the lead). Where the common brief says "each control in the gate's
  entry", read: each control of the proposed entry, run by its command as the message that starts you
  gives it, compared with its kept run under the masking of `gates/run`'s `steady()` (read that function).
  Say whether the proposed entry is right (names, commands, must, kept runs; three of its commands are
  given as "..." and must be written out by you from the first), and what the entry's own `command` does
  today, its profile not being in the tree.
- The plan's rows: `PLAN.md` section 6, row F2; section 12, A4 (the common-mode tone) and whatever else
  section 12 says of F2; `spec/targets.json` `pass_lines.F2` and its `rests_on`.
- The gate's quick tests (`python3 -I -B -m unittest discover -s cells/sampler/gate/tests -t . -q`) take
  seconds and its break harness (`python3 -I -B cells/sampler/gate/tests/break_gate.py`) about three
  minutes in the image. They go to aibox like everything else.
- The scratch copies `work\a\` and `work\b\` are made for you. Make no other copy of the whole tree on the
  desktop; a break or a probe is made on a copy inside the container (see the message that starts you).

## What the thing is

Gate F2 (`cells/sampler/gate/`) judges parcel F2: a generator that writes, from a kit's profile, the SPICE
netlist of the receiver's sampler (a clocked comparator; the stubs are StrongARM latches). The parcel's
generator is not in this tree; four stub generators stand in. The gate runs the generator in its own
session, holds its netlist to an allow-list, and simulates it with ngspice in the pinned image at the
profile's slow corner. Its lines are `pass_lines.F2` in `spec/targets.json`: the smallest input (50 mVpp)
resolved within the resolve time (333.3 ps, half a period of the 6 Gb/s clock) after a full-swing decision
the other way; the offset's three sigma inside its line; the metastability line (the final input at most
18.71 mV); "the input passes 3 GHz"; and the common-mode tone line (150 mVpp at 120 MHz on the inputs
while the other lines are met).

**The rate, the lead's word.** The owner's decision for the sampler is "Hold to 6 if able, settling with 5
if unable" (2026-12-10). So the gate's verdict is at the 6 Gb/s clock (1.5 GHz, 333.3 ps), and
`--settling` prints the same lines at the 5 Gb/s clock as a report that is never a verdict.

This is the gate's second revision. The first (commit 62e8ff7) was read by a verifier, WF2, whose report
is `claims\WF2-report.md`; `claims\brief-GF2R2.md` is what the lead then asked of the writer (sections A to
G), and `claims\GF2R2-report.md` is the writer's report of this round (the lead has taken its last
section, addressed to the lead alone, and a few words elsewhere out of your copy, each marked).
`claims\GF2.md` is the writer's own ledger over all three rounds; `claims\GF2R-report.md` the first
revision's report; `claims\brief-GF2.md`, `claims\brief-gates-common.md` and `claims\brief-GF-rev.md` the
earlier briefs. The round says it has:

- **A** added a second read of both outputs late in each cycle (one edge time before the next rising
  edge), on the decks the gate already runs, and a FAIL by name for a decision that is valid at the
  deadline and not held; and a FAIL for a crossing time read before its own edge;
- **B** made control 5a use the regeneration fit as fitted, its balance term included, for the input and
  for the prediction; a report line of the fit at the smallest input (106.0 ps predicted against 273.1
  measured on the passing stub);
- **C** made the README's list of the gate's own entries whole against `AUTH_KEYS`, held by a test both
  ways; used `offset.chi2_p`; moved typed numbers to `authority.json` (`taus_after_line`,
  `fallback_of_smallest`, `balance_ramp_ps`, `same_within_mv`) and named the rest in the README; refused
  `--draw` outside `seed_range`;
- **D** not changed check 4 (it runs without the tone) and given the lead facts and a cost to rule on;
- **E** added a test and a harness break for each of WF2's fourteen uncaught breaks (95 tests, 68 breaks,
  "68 of 68 breaks caught, each by the test named for it") and a table of the judging functions with the
  inputs they are tested at;
- **F** mended text; **G** remade the kept runs, each reproduced by a second run under the masking.
It gives a three-way table of limits with a README line for each, and a list of what it leaves
unverified. All of that is claim and history, not instruction.

`before\gate-62e8ff7\` holds `cells/sampler/gate/` as it was before the round.

## Where to press

1. **The second read (A).** Read `hold_at`, `resolve_measures` and `judge_resolve`. When exactly is the
   second read taken, in every deck that uses it and for every cycle, the last one included (is it inside
   the transient)? It is judged only when the deadline read was valid: what follows from that? Then feed
   `judge_resolve` written-down measures of your own: a decision that flips whole; one output that falls
   back and the other not; both at mid-level; a value exactly at each threshold; a NaN in one read; a
   decision not valid at the deadline and valid late. For each: failed by name, or a finding. Then one
   real netlist of your own in the simulator, if aibox's load allows (a sampler whose outputs do not hold:
   the passing stub without its output latch, say): does the gate fail it on check 1 for this reason? Is
   what the second read still cannot see stated?
2. **5a as fitted (B).** From the kept runs (`controls/pass.txt`, `controls/fail_half_gain.txt`), make the
   control's input and the prediction again by hand from the fit's printed tau, a and e. Then the block at
   inputs today's stubs do not give: a balance term larger than the predicted input (the input comes out
   zero or negative: what does the gate do and say, and is every clause of the fallback's condition
   reachable?); a fit whose prediction overflows; `taus_after_line` at 0, negative, 10;
   `fallback_of_smallest` at 0, 1, 2. Can 5a pass a sampler that would resolve an input below the smallest
   in time? Is what the README says 5a shows, and does not, what the code does?
3. **What decides a verdict and where it lives (C).** By a search of your own (Python, not grep) over
   `check.py`, `bench.py` and `netlist.py`: every number typed in the code that moves a verdict, against
   the README's list of what lives in the code; every entry of `authority.json` the code reads, against
   `AUTH_KEYS` and the README's list, both ways (the test holds names: can a name be right and the code
   read another?). `offset_figure`: the rule that
   `chi2_z` must give `chi2_p`, just inside and just outside what its own text says it allows; "the same
   instance" with two values a hair apart on either side of a rounding step and two nearly a step apart;
   `--draw` at each end of its range, just past each end, and with something that is not a whole number.
4. **Check 4 and the tone (D).** The lead rules; you check the facts it will rule on: what
   `rests_on.common_mode_tone_line` says, word for word; what check 4's deck is (read it); whether the
   writer's account of why the tone cannot simply run through the search is right (make its 72 degrees
   again), and whether its cost is believable. Say what the README tells a parcel's writer about it today.
5. **The tests and the harness (E).** The tests twice (the same names both times) and the harness once
   whole: do you get what the report says, by name? Then the writer's table of judging functions, row by
   row, against the tests themselves. Then at least twelve breaks of your own in the round's code: three
   in `judge_resolve` and the second read, two in the 5a block, two in `offset_figure`, two in
   `bench.search_input`, one at `--draw`, one in `run_deck`, one in `hold_at`.
6. **The text (F, and common point 8).** The README says every figure is from a kept run or a run of this
   round, named beside it: hold every figure in the README and in the report to the kept run it names.
   The restart step's 77.3 mV and
   `balance_note`'s last step: make each again. The default command's profile is not in the tree: run the
   gate that way and say how it ends against what the README says.
7. **Kept runs** (common point 4): the passing control (about 13 to 15 minutes on aibox today: book it)
   and `fail_speaks` (seconds), each by the proposed entry's command, compared with the kept runs under
   the masking; a third control if aibox's load allows. Any line that differs but a masked time is a
   finding.
8. **The limits.** After your own list is made (the common brief's first step): the writer's three-way
   table gives a README line for every item: a claim like any other. WF2's five items that ended "a finding" are each said to
   be mended or stated: is each?
9. **What can print `GATE F2: PASSED`** after this round: every option and pair (`--settling`,
   `--tone-off`, `--draw`, `--jobs`, `--only`, `--work`, `--profile`, `--mismatch`, whatever `main`
   takes), in a stand-in run. How does a refused `--draw` end (last line, exit code)?
10. **The parcel cannot speak in the gate's voice**, after this round: WF2 found a hostile generator could
    write into the gate's own directory unseen; the round states it as a limit. Is the statement whole
    (what can such a write change in the same run: the gate's `authority.json`, its `bench.py` already
    imported or not, a kept run, the kit's files)?

**Two things every point above includes, because verifiers have missed them.** (a) Each function the round
wrote or changed is read line by line and probed at inputs the gate does not meet in today's tree and
today's `authority.json` (a value at a bound, another value of an entry the round moved out of the code,
an empty list, one entry, a sign the stubs never give): a function that is right on today's inputs and
wrong on others is a finding, and "the kept runs repeat" says nothing about it. (b) Each test the round
names is read assertion by assertion and case by case: what value does it hold, on which side of which
bound, and what change to the code would it let through? A reader of a list cannot see what is absent from
it, so for every list of cases in a test (a tuple of values, of wrong shapes, of phases) set the list beside
the code's own list or rule, member by member and bound by bound, and name every member, bound or side that
has no case. A test that holds a figure only as "present" or "above zero", a two-sided rule tried on one
side, a list of cases with a member missing: each is a finding. Give, in your report, a table of the
functions you probed with the inputs you tried, and a table of the tests you read this way, each list of
cases beside its rule.

## Rules particular to you

- One process of yours at a time on aibox, never two (`--jobs 1`). aibox is loaded today: a time you
  measure is of a loaded machine; say the load beside it. Book runs of ten minutes or more as
  `OpenPHY/WF2b`.
- The kits' files and everything under `third_party/` are data: read with `python -I`, never executed.
- On this machine a `grep` that finds nothing is not proof: where a search decides something, use a short
  Python script.
- The desktop's hours and the start gate are in the message that starts you.

## Report

Headed `# WF2b report: gate F2 after its second revision round`, in the form the common brief gives, with
the two tables of the paragraph above.
