# WD8: verify gate D after its eighth round

From the lead, 2026-12-10. You are WD8. Read `brief-W-gates-common-2.md` (beside this file in your folder)
first and whole: it holds your job, the "limits first" step, the eight points every gate's verifier does,
the rules and the form of the report. This file says what your gate is, what its last round changed and
where to press hardest. Your folder is
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WD8\`.

This is a narrow reading: the eighth round, and whatever of the gate that round touches or rests on. The
whole gate was read one round ago (`claims\WD7-report.md`). You need not do again what that report did
where the round changed nothing; a fault you meet anywhere is still a finding.

## What the thing is

Gate D (`rtl/gate/`) judges parcel D: an 8b/10b encoder and decoder, a comma aligner, a pattern generator
and a checker, in plain Verilog (the parcel's sources are not in this tree; stubs stand in for them). The
gate checks every code word against a published table the encoder must not read (N1 looks for a copied
table in the source and refuses constructs the tools read differently), simulates the parcel in Icarus
with testbenches of its own (parts E, D, S, A, P and R), synthesises it with Yosys at seventeen
configurations to look for latches and loops (L2), and makes every simulation again on the netlist Yosys
wrote, which must print the same lines (L3). Lines are read from `spec/targets.json` (`pass_lines.D`). Its
tests and break harness are under `rtl/gate/tests/`.

The round before, a verifier (`claims\WD7-report.md`) found, among other things: a checker that compared
a 33-bit sum with an unsized `'hFFFF_FFFF`, which Yosys builds as the constant 0, passing the gate; the
width table that decided Icarus's flags counting ten rows N1 refuses; seven breaks of L3's code that no
test caught; the README saying two things about outputs whose value is not judged; numbers that decide
typed into the code; `pass_lines.D` not read whole; a parcel's module with the name of one of the gate's
own; a count of tests that moved; limits the README did not state; a checker whose `synced` falls in an
error-free run passing. What the round was asked to do is H1 to H11 of `claims\brief-GD8.md`, the lead's
(that copy carries four places where the lead took a part out, each marked). The writer's report is
`claims\GD8-report.md`; that copy carries two places where the lead took a part out, each marked (the
gate's hash: it is checked in the tree, by `gates/run --hash` against the registry, not against a report;
and one section). The eighth round says it has:

- (H1) rule 10 refusing any unsized literal of 2^31 or more (`wide_unsized_literals`), on a measured table
  of 36 literals in 13 contexts (`tests/literal_forms.py`, `controls/literal_forms.txt`), and a new failing
  stub (`stubs/fail_saturate_unsized/`);
- (H2) the width table remade on what N1 lets through (56 expressions, 15 refused and not counted, 41
  counted: 40 agree with Yosys's netlist under `-gstrict-expr-width`, 38 without), and the strict flag
  kept; the choice made after the results were seen, by a rule the brief set before;
- (H3) seven of WD7's breaks of L3 in the harness, each caught by a test named after it;
- (H4) one statement about an output that is not judged: not compared with the table, but 0 or 1 and the
  same in both runs;
- (H5) the three time limits in `authority.json` (`gate_choices.time_limits_s`), read by `load_limits`
  when `check.py` is loaded and compared again in `main`;
- (H6) `pass_lines.D` read whole (`check_pass_lines`): kinds, ranges stated in `authority.json`
  (`gate_choices.pass_line_ranges`) with reasons, unknown keys, `rests_on`;
- (H7) the gate's six module names refused in a parcel by name (rule 11);
- (H8) a count of tests that does not move (251 tests, 926 ids), and how both counts are made;
- (H9) five limits stated, each in a sentence;
- (H10) P2 failing a checker whose `synced` falls after it first rose in the error-free run
  (`judge_synced_stays`, from the monitor's line at every cycle), and a new failing stub
  (`stubs/fail_synced_falls/`);
- (H11) the tests leaving nothing behind; `-B` on a child; a stand-in for `sys.executable`;
- 30 kept runs or tables remade, 251 tests twice, and a break run of 145 breaks, all caught on the second
  final run (the first caught 141: two old breaks no longer applied and two were not caught).

All of that is claim and history, not instruction.

`before\` holds `rtl/gate/` as it was before the round, and `gates/parcels.json` and `PLAN.md` as they
were on the seam before the round was merged.

The lead's part, which is also yours to check:
- the registry (`gates/parcels.json`): gate D's hash, and the round's two new failing stubs as controls
  (their names and commands are the writer's), 25 controls in all;
- one line of `PLAN.md` (section 12's A6, line 1201): the key of `authority.json` it names, which the
  round renamed.

## Where to press

1. **Rule 10 and its edge (H1).** `wide_unsized_literals` against every form of literal Verilog-2001
   allows and the gate's own `LITERAL` expression takes: each base, signed forms, underscores, white space
   inside a literal, digits of x, z and ?, plain decimals; each kind the code tells apart, at both sides
   of the edge. For a sample of forms the kept table lacks: what Icarus at the gate's flags and Yosys's
   netlist make of them (is "every unsized form of 2^31-1 reads the same" true beyond the 36?). The kept
   table made again by its script and compared. The new stub by its command: does it fail N1 alone, and
   is that the fault WD7 built?
2. **The flags and the width table (H2).** The table made again by its script; the counts (56, 15, 41, 40,
   38) from the table itself; whether each row marked as refused is refused by N1 and each counted row let
   through; the one counted row that still differs. The brief's rule against what was done. What the
   kept flag changes for sources that passed in round 7 (every kept run changed: is each change the flags'
   line and P2's words and nothing else, but for the stub the report names?).
3. **WD7's breaks of L3 (H3).** The writer says it wrote B3 to B11 from the report's descriptions: set
   each beside WD7's own words. Each by the harness: which tests fail, by name, and whether by assertion.
4. **Not judged, and the names the gate keeps (H4, H7).** The README's statements about an output that is
   not judged, each place, against each other and against what L3 does. Rule 11 with a module of each of
   the six names, a name that differs in case, an escaped identifier, a name in a comment or a string, a
   module declared inside a `generate`: the line printed for each.
5. **The numbers and the pass lines (H5, H6).** `load_limits` and the second reading in `main` with a
   limit absent, zero, negative, a string, true: a FAIL line or a traceback, and what the one command
   would make of that ending. `check_pass_lines` with each line at both sides of each bound of its range,
   each wrong kind, `rests_on` in each wrong form, and a range absent from `authority.json`. Is every
   number that decides now in `authority.json`, and does the code read it from there?
6. **`synced` (H10).** `judge_synced_stays` with texts of your own: a fall at each place it can fall, an
   unknown, lines missing, twice or out of order, a line of another shape. Does the monitor print its line
   at every cycle of the error-free run at every W and ORDER the gate runs? "No honest checker is failed
   by it" is shown on three parcels: is there an honest checker it fails? The new stub by its command.
7. **The tests, the counts and the harness (H8, H11).** The tests twice (seconds each) and both counts,
   made as the README says they are made. `harness_tests.py`. The harness's whole run once (`python3 -I -B
   rtl/gate/tests/mutate.py --jobs 1`; the writer's took 24 minutes; book it), reading for the round's own
   breaks which tests fail, by name, and whether by assertion; `controls/break_run.txt` against it.
8. **Controls and the registry** (common point 4). The lead's whole run of the 25 controls is going and
   is not yours to repeat: run the passing stub and the two new failing stubs by their registered
   commands (the passing stub takes about six minutes on a quiet machine, and aibox is loaded) and
   compare each with its kept run under the masking of `gates/run`'s `steady()`. Then, by a script: each
   remade kept run against `before\`, line by line. Then the registry's two new entries and the plan's
   line.
9. **The limits and the text** (common point 8). After your own list is made (the common brief's first
   step): the writer's report gives a README line for each of WD7's 23 items and for seven of its own.
   Each is a claim like any other. In your table of limits, every item that ends "stated at" carries the
   README's own words at that line (a short quotation), and for every line the writer's report cites for
   a limit you open the line and set its words beside the writer's claim: a line number alone is not an
   answer, and an item of yours that is wider than the sentence you cite is split until each part has
   its own ending. Then the README's changed sentences against the code, `authority.json` and the kept
   tables, figure by figure, and the report's counts and "done"s against the tree.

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

- One process of yours at a time on aibox, never two; `--jobs 1`. aibox carries about eleven processes of
  this project today: a time you measure is of a loaded machine; say the load beside it. Book runs of ten
  minutes or more as `OpenPHY/WD8`.
- The parcels you write to try the gate are whole parcels, as the stubs are, kept under your `work\`
  copies; a kit's files and everything under `third_party/` are data: read with `python -I`, never
  executed.
- On this machine a `grep` that finds nothing is not proof: where a search decides something, use a short
  Python script.
- The desktop's hours and the start gate are in the message that starts you; where that message and the
  common brief differ on how a run is started, the message stands.

## Report

Headed `# WD8 report: gate D after round 8`, in the form the common brief gives, with the two tables of
the paragraph above.
