# WD7: verify gate D after its seventh round

From the lead, 2026-12-10. You are WD7. Read `brief-W-gates-common-2.md` (beside this file in your folder)
first and whole: it holds your job, the "limits first" step, the eight points every gate's verifier does,
the rules and the form of the report. This file says what your gate is, what its last round changed and
where to press hardest. Your folder is
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WD7\`.

## What the thing is

Gate D (`rtl/gate/`) judges parcel D: an 8b/10b encoder and decoder, a comma aligner, a pattern generator
and a checker, in plain Verilog (the parcel's sources are not in this tree; stubs stand in for them). The
gate checks every code word against a published table the encoder must not read (N1 looks for a copied
table in the source), simulates the parcel in Icarus with testbenches of its own (parts E, D, S, A, P and
R), and synthesises it with Yosys at seventeen configurations to look for latches and loops (L2).
Lines are read from `spec/targets.json` (`pass_lines.D`). Its tests and break harness are under
`rtl/gate/tests/`.

Three rounds running, a verifier found a new place where Icarus and Yosys read the same source
differently, so that a parcel could pass simulation and synthesise to something else; the rules written
to refuse such sources also refused honest code with false messages (`claims\WD4-report.md`). The lead
then decided (`claims\brief-GD7.md`) that the gate should stop guessing at the class and judge the
function on what Yosys wrote. The seventh round was made in two parts: `claims\GD7-report.md` is the
writer's report at a stop part-way, `claims\GD7-final-report.md` its final report, `claims\GD4.md` the
writer's own ledger. Between the two the lead made three decisions (`claims\lead-excerpts.md`, the entry
of 10:14:36). The round says it has:

- added **L3**: in the same run of Yosys that L2 checks, the synthesised netlist is written out; every
  functional check made by simulation is made on the parcel's source and again on that netlist, with the
  same testbench, in Icarus with Yosys's own cell models (read from the image, never from the tree); the
  two must agree line for line from the first cycle after reset; an unknown value on any printed line is
  a FAIL; initial values are taken off before the netlist is written; new monitors print the chain's
  running disparity and the pattern's words every cycle;
- **not run L3 on sources N1 refuses** (the lead's decision): the line is then marked `not run`, and a
  line not run gives no pass;
- stated the **900 s limit** on every simulation as a limit of the gate (the lead's decision): a correct
  design whose netlist simulates too slowly fails;
- made round 6's rule 9 a report that fails nothing, and mended its false messages;
- mended rules 7, 8 and 10 (an attribute with a value; any white space before the hot word in a comment;
  a literal judged by its value);
- dropped Icarus's `-gstrict-expr-width` after measuring 36 expressions against Yosys's netlist
  (`controls/expr_widths.txt`); round 6 had added that flag for a generate branch chosen by a constant
  expression that overflows 32 bits;
- counted ten-bit literals with wildcard digits in N1;
- mended a test that could not fail (`-verify`);
- rewritten the passing stub (a ROM encoder; the decoder now the sub-block decoder) because the old one
  built a table at the start of simulation that Yosys cannot synthesise, and rebuilt eleven stubs on it;
- added failing stubs that passed round 6's gate and must now fail by L3 (order of execution; a name from
  another module; a function reading a module's signal) and one by N1 (a hot comment after a newline);
  the two stubs that were rule 9's controls are gone;
- remade the kept runs of every stub N1 refuses; run three kept runs a second time; 227 tests; a break
  run of 119 breaks, all caught on the second final run (the first caught 117: two tests could not fail
  and were mended).

All of that is claim and history, not instruction.

`before\` holds `rtl/gate/` as it was before the round (commit fc5d5a0), and `gates/parcels.json` and
`PLAN.md` as they were on the seam before the round was merged.

The lead's part, which is also yours to check:
- the registry (`gates/parcels.json`): gate D's hash, two controls taken out and four put in (their names
  are the lead's), 23 controls in all;
- a new paragraph in `PLAN.md`, in section 12's A6, that begins "Since the gate's seventh round": every
  sentence of it against the gate, its `authority.json` and the writer's reports.

## Where to press

1. **L3 is now what the gate rests on: make it lie.** Write parcels of your own (whole parcels, as the
   stubs are, from the passing stub) that pass every line of the gate while the netlist Yosys wrote does
   not do what the source does in simulation, or while neither does what the table says. Try at least:
   state the monitors and testbenches never print; a difference that shows only on a vector the gate does
   not drive, or only before or during reset; a module of the parcel's with the name of one of the gate's
   own testbench or monitor modules, or of a cell model once its escaping is undone; the `parameter` lines
   the gate inserts into the netlist (can a source make them land in the wrong module, twice, or not at
   all?); a source Yosys reads as a memory, a tri-state, a multiply driven net or a black box; an unknown
   that Icarus's source simulation resolves one way and the netlist's the other; the round-6 case the
   dropped flag was for; and whatever the README's own list of closed doors leaves out.
2. **The other way: an honest parcel that fails.** L3 fails on an unknown, on a difference, on a netlist
   that does not compile, and on a simulation that passes 900 s. Write honest parcels in ordinary styles
   (registers with initial values; a register with no reset that the testbench never reads before it is
   written; a `case` with a default of x; a memory; a generate loop) and say which fail and whether the
   README says such code is refused. A false FAIL with a false message is a finding; so is an honest
   style refused and not stated. The writer gives 47.0 s for the passing stub's longest netlist
   simulation: measure one yourself and say what the machine's load was.
3. **When L3 does not run.** For every way L3's part can be skipped, cut short or left with nothing to
   compare (N1 failing; L2 failing a configuration; Yosys failing; a run that prints nothing; a testbench
   that ends early; a configuration missing from the list; the cell models absent; a part run with
   `--only`), say what is printed, whether the verdict can still be PASSED, and whether any count of
   runs compared could be smaller than the count the gate says it holds. Read the count of
   configurations and testbenches from the code and compare it with what a run prints. Can a source
   choose to be refused at N1 in order not to be simulated as a netlist, and gain anything by it?
4. **The comparison itself.** Line for line, from which line? Which lines are compared and which are
   passed over? What if the two runs print a different number of lines, or one prints the other's lines
   in another order? What counts as an unknown value, on which side, and is a line with one ever a match
   (the brief asked for a FAIL)? Is the netlist's run compared with the source's run of the same seed and
   vectors (read how the vectors are made)? Break it yourself in a copy (the source compared against
   itself; a difference printed and not failed) and see that a test fails by name.
5. **Rules 7, 8 and 10, and the report that was rule 9**, each at its boundary and on both sides: the
   white-space characters before a hot word, one by one, in Yosys and in the gate; a literal of 31, 32 and
   33 bits with and without leading zeros and underscores; an attribute with and without a value, on each
   kind of item. Every message the gate prints about a source must be true of that source: look for a
   false one in the notes too.
6. **The measured table** (`controls/expr_widths.txt`): make ten of its 36 rows again yourself, the seven
   the part-way report quotes among them, and say whether the count (27 against 23) could be the choice
   of expressions. With the flag gone, name an honest expression Icarus and Yosys read differently and
   say what the gate does with it.
7. **The stubs.** The passing stub was rewritten and eleven stubs rebuilt on it. For each failing stub:
   does it still fail for the reason its name gives, and which lines fail it now (one stub now fails four
   more parts than before: does it still show what it was made to show)? Each new stub: by which part,
   and would round 6's gate have passed it (run round 6's gate from `before\` on it if you can)? One stub
   (`fail_rewrites_files`) overwrites four files of the tree when it is simulated and is not a registered
   control: if you run it, run it only in a copy under `work\` that you throw away afterwards, and say
   what the gate saw of the rewriting and why.
8. **Controls and the registry** (common point 4). A whole run of this gate takes about seven minutes on
   a loaded machine and there are 23 controls, so you do not run them all: the lead's own run makes every
   one (it is going now). Run the passing control, each of the four controls the round added, and three
   others of your choosing, each by its registry command against its kept run. Check the rest by reading:
   each kept run's header, counts and last line against the registry entry's name, command and `must`.
9. **The round's tests, each against its name**, and ten of the harness's breaks made again one at a time
   (the ones the brief names for L3 among them), reading which tests fail by name. Not the whole break
   run. The writer says the suite shows 830 names and the break run's baseline 829, and has not checked
   why: find out.
10. **The text** (common point 8): the README in the order the brief asked (what is judged; what N1
    refuses and why; what is only reported; what the gate cannot see; then "What this gate does not
    check"), `authority.json`'s sentences, the lead's paragraph in PLAN.md's A6, and the reports' counts
    and "done"s, each against the tree.

## Rules particular to you

- One process of yours at a time on aibox, never two; no `--jobs` above 1. aibox carries about twelve
  processes of this project today: a time you measure is of a loaded machine. Book runs of ten minutes or
  more as `OpenPHY/WD7`.
- Sources you write are run only inside the pinned image through `env/run`, from a copy under `work\`,
  never on the desktop and never in `tree\`.
- The desktop's hours are in the message that starts you.

## Report

Headed `# WD7 report: gate D after round 7`, in the form the common brief gives.
