# WX7: verify gate X after its seventh round

From the lead, 2026-12-10. You are WX7. Read `brief-W-gates-common-2.md` (beside this file in your folder)
first and whole: it holds your job, the "limits first" step, the eight points every gate's verifier does,
the rules and the form of the report. This file says what your gate is, what its last round changed and
where to press hardest. Your folder is
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WX7\`.

This is a narrow reading: the seventh round, and whatever of the gate that round touches or rests on. The
whole gate was read one round ago (`claims\WX6-report.md`). You need not do again what that report did
where the round changed nothing; a fault you meet anywhere is still a finding.

## What the thing is

Gate X (`calib/gate/`) judges parcel X: a flow that extracts wiring capacitance and resistance from layout
on two kits (SG13G2 and sky130A) with the open extractor, and a prediction of one published ring's
frequency from its public extracted netlist. The parcel's flow is not in this tree; the gate drives a flow
handed to it (`--flow`) and a file of what the flow says passed (`--passed`), on structures whose sizes it
draws from a seed. Its hardest part is the changed-file control: the gate copies each kit's extraction
file with every capacitance figure multiplied by a factor that depends on the figure's kind (five kinds),
runs the flow on the copy, and holds each structure to move by its own kind's factor. The lines are read
from `spec/targets.json` (`pass_lines.X`). The gate's tests are `calib/gate/tests/`; its break harness is
`calib/gate/tests/breaks.py`.

The round before, a verifier (`claims\WX6-report.md`) found, among other things: one value in a netlist
(`1e309`) that stopped the gate with an OverflowError, in a pair the parcel had not claimed; five breaks
of its own that no test caught; a harness that counted a test ending in ERROR as a catch; numbers that
decide typed into the code; `pass_lines.X` not read whole, and one figure living in two files unheld; a
printed cause that was not the cause (the gate's own division by zero printed as the flow's failure); a
per area of zero or below accepted; and counts of how often a cheat meets a line by chance that the
README did not give. What the round was asked to do is F1 to F9 of `claims\brief-GX7.md`, the lead's (that
copy carries places where the lead took a part out, each marked). The writer's report is
`claims\GX7-report.md`; that copy carries places where the lead took a part out, each marked (the gate's
hash: it is checked in the tree, by `gates/run --hash` against the registry, not against a report; and one
section). The seventh round says it has:

- (F1) mended the readers so that no value a flow, a kit or the parcel writes stops the gate
  (`strict.spice_value`, `strict.load_json`, `_raw_lines`, `read_offers`, a `.subckt` with no name), with a
  table in the README of every reader, what it can raise and where that becomes a refusal;
- (F2) put WX6's five breaks in the harness, each caught by a named test, and listed for the guards of
  rounds 5 and 6 which test catches each (from round 6's kept run; ten of them run again this round);
- (F3) made the harness count FAIL only, print failed and errored tests apart, and given the five breaks
  that were caught by ERROR alone a test that fails by assertion;
- (F4) put seven numbers in `authority.json` (`numbers`), each with a why and a measurement, read whole by
  `numbers_of` before anything runs, with a table of them in the README;
- (F5) read `pass_lines.X` whole (`Lines`): unknown keys, kinds, a line finite and between 0 and 100, the
  plate figure held to the authority's to its written decimals, `wire_against`, `wire_against_by_kit`,
  `rests_on`;
- (F6) named each way the control can stop by its true cause (`stage`, `Stops`), an error of the gate's
  own named as the gate's and a FAIL even in an unclaimed pair, and remade the kept run
  `controls/fail_table.txt`;
- (F7) refused a per area of zero or below on the plates and the squares, before and with the changed
  copies;
- (F8) put its own counts in the README: over seeds 0 to 9999 held by a test (`ChanceAndGap`), over 0 to
  99999 stated and not held;
- (F9) small things (a stale comment; a test that left a directory in the tree);
- 150 tests twice, 42 of the harness's 104 breaks by name (all caught on the final code), nine kept runs
  compared with fresh runs and one remade.

All of that is claim and history, not instruction.

`before\` holds `calib/gate/` and `gates/parcels.json` as they were on the seam before the round was
merged.

The lead's part, which is also yours to check: the registry (`gates/parcels.json`) has gate X's hash as
the lead entered it after the merge, with the ten controls as they were.

## Where to press

1. **No value stops the gate (F1).** The README's table of readers is the claim: for each reader, what it
   reads, what it can raise, where that becomes a refusal. For each row, values and files of your own:
   numbers at the edge of what a float holds and beyond it, in each form the reader takes (a float, a
   whole number, an exponent, a scale suffix), files that are not UTF-8, empty, nested deep, of the wrong
   kind at each level. Then through the whole gate, with the passing stub's flow changed in one value: in
   a pair the parcel did not claim (a report and `GATE X: PASSED`?) and in a claimed one (that pair's FAIL
   with the true cause?). A traceback, or "an error the gate does not expect" caused by a value another
   wrote, is a finding. Is any reader missing from the table?
2. **A catch is a FAIL, and every guard has its test (F2, F3).** Read the harness: what it counts, what it
   prints, what it does when the baseline is not clean. Then by `--only`: WX6's five breaks and the five
   that were caught by ERROR alone, reading which tests fail, by name, and whether by assertion; and ten
   of your choosing from the 62 the writer did not run again, against the catcher the writer's report
   names for each. The harness's whole run (104 breaks) is the lead's and is going: do not start it.
3. **The numbers (F4).** `numbers_of` with each key absent, of each wrong kind, and at both sides of each
   bound of its rule. Is each number the one the code uses, at every place (search the code for numbers
   still typed that can decide)? The README's table against `authority.json`'s `why` and `measured`,
   figure by figure. What does a correct flow that is slower than a timeout get, and does the README say
   so?
4. **`pass_lines.X` read whole (F5).** `Lines` with each key absent, of each wrong kind, at both sides of
   each bound, an unknown key, `rests_on` in each wrong form, `wire_against` and `wire_against_by_kit` in
   each wrong form; the plate figure written with no, one, two, three and more decimals, at both sides of
   what "to its written decimals" allows, and in exponent form. What does the reading not hold, and does
   the README say so (its lines 44 to 60)?
5. **A printed cause is the cause; a per area of zero or below (F6, F7).** Each way the control can stop
   (`stage`, `held`, the per-area refusal) and the cause printed for each: a flow refused, a file that
   cannot be read, a figure the netlist does not give, a figure of zero, below zero, not a number,
   infinite, before and with the changed copies, on the plates and on the squares, in a claimed and in an
   unclaimed pair. The remade kept run `controls/fail_table.txt` against a fresh run. The writer says no
   honest flow gives a per area of zero or below: is there one in the draw's range?
6. **The counts (F8).** With a script of your own (not the writer's, and not the test's): the README's
   counts over seeds 0 to 9999 and over 0 to 99999, each sentence. Then the test that holds the first
   set: does it work from the gate's own draw and rule, or from figures typed into the test, and what
   change to the gate or to the README would it let through?
7. **The tests and what they leave (F9).** The suite twice (about two minutes each; 150 tests), the names
   compared. Does a run of the suite leave the tree as it found it (a listing before and after, in the
   container)?
8. **Controls and the registry** (common point 4). The lead's run of the ten controls is going and is not
   yours to repeat: run the passing stub and `fail_table` by their registered commands and compare each
   with its kept run under the masking of `gates/run`'s `steady()`. Then `controls/made.txt` against what
   the report says was remade and on which commit.
9. **The limits and the text** (common point 8). After your own list is made (the common brief's first
   step): the writer's report gives a README line for each of its own 25 items and each of WX6's 28. Each
   is a claim like any other. In your table of limits, every item that ends "stated at" carries the
   README's own words at that line (a short quotation), and for every line the writer's report cites for
   a limit you open the line and set its words beside the writer's claim: a line number alone is not an
   answer, and an item of yours that is wider than the sentence you cite is split until each part has its
   own ending. Then the README's changed sentences against the code and `authority.json`, figure by
   figure, and the report's counts and "done"s against the tree.
10. **What a flow's process can reach.** The round did not touch this, and it is asked because of what a
   verifier of another gate found today: a parcel's process that was refused the gate's own `/proc`
   entry wrote lines into the run's output through the `/proc` entry of a process above the gate (the
   shell that started it), and a process that outlived the parcel's own held that gate waiting for
   minutes with no FAIL. Gate X says its output is closed to the flow (the README's section on it, and
   the writer's item M16). With a flow of your own, started as `env/run` starts the gate and, if you can,
   under `gates/run`: can the flow, or a process it leaves behind, put a line into what a reader of the
   run sees, or hold the gate? Say what the gate's exit code and the one command's verdict are in each
   case, and whether the README states what you find. A second route, found the same day in a third
   gate: that gate had the tree's top at the front of its `sys.path` and first imported one of Python's
   own modules only after the parcel's process had run, so a file of that module's name written at the
   tree's top by the parcel's process ran inside the gate, printed the verdict and left with exit 0.
   For gate X: list the modules it first imports after the flow's first process has run (with every
   option the gate has), and where Python would look for each; if a flow's process can write a file
   Python would then load, show it.

**Two things every point above includes, because verifiers have missed them.** (a) Each function the round
wrote or changed is read line by line and probed at inputs the gate does not meet in today's tree and
today's `authority.json` (a value at a bound, an empty list, one entry, a sign the stubs never give): a
function that is right on today's inputs and wrong on others is a finding, and "the kept runs repeat" says
nothing about it. (b) Each test the round names is read assertion by assertion and case by case: what
value does it hold, on which side of which bound, and what change to the code would it let through? A
reader of a list cannot see what is absent from it, so for every list of cases in a test (every tuple or
list a test loops over) set the list beside the code's own list or rule, member by member and bound by
bound, and name every member, bound or side that has no case. A test that holds a figure only as
"present" or "above zero", a two-sided rule tried on one side, a list of cases with a member missing: each
is a finding. Give, in your report, a table of the functions you probed with the inputs you tried, and a
table of the tests you read this way, each list of cases beside its rule.

## Rules particular to you

- One process of yours at a time on aibox, never two; the harness with one worker and only by `--only`.
  aibox carries about twelve processes of this project today: a time you measure is of a loaded machine;
  say the load beside it. Book runs of ten minutes or more as `OpenPHY/WX7`.
- The suite takes about two minutes; a break by `--only` costs the baseline once and the suite once for
  each break named; the passing stub by its registered command a few minutes. Batch them.
- The kits' files and everything under `third_party/` are data: read with `python -I`, never executed.
- On this machine a `grep` that finds nothing is not proof: where a search decides something, use a short
  Python script.
- The desktop's hours and the start gate are in the message that starts you; where that message and the
  common brief differ on how a run is started, the message stands.

## Report

Headed `# WX7 report: gate X after round 7`, in the form the common brief gives, with the two tables of
the paragraph above.
