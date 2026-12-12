# WD7: verify gate D after its seventh round

DRAFT by the lead, 2026-12-10 between 10:55 and 10:58, written from brief-GD7.md and the writer's report at its stop
(GD7-report.md). To be read again against the writer's FINAL report and the merged tree before it is
handed over; every "TO FILL" must be gone by then. Not to be given to anyone as it stands.

From the lead, 2026-12-10. You are WD7. Read `brief-W-gates-common-2.md` (beside this file in your folder)
first and whole: it holds your job, the "limits first" step, the eight points every gate's verifier does,
the rules and the form of the report. This file says what your gate is, what its last round changed and
where to press hardest. Your folder is
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WD7\`.

## What the thing is

Gate D (`rtl/gate/`) judges parcel D: an 8b/10b encoder and decoder, a comma aligner, a pattern generator
and a checker, in plain Verilog (the parcel's sources are not in this tree; stubs stand in for them). The
gate checks every code word against a published table the encoder must not read (N1 looks for a copied
table in the source), simulates the parcel in Icarus with testbenches of its own (parts D, A, S and
others), and synthesises it with Yosys at seventeen configurations to look for latches and loops (L2).
Lines are read from `spec/targets.json` (`pass_lines.D`). Its tests and break harness are under
`rtl/gate/tests/`.

Three rounds running, a verifier found a new place where Icarus and Yosys read the same source
differently, so that a parcel could pass simulation and synthesise to something else; the rules written
to refuse such sources also refused honest code with false messages (`claims\WD4-report.md`). The lead
then decided (`claims\brief-GD7.md`) that the gate should stop guessing at the class and judge the
function on what Yosys wrote. The seventh round (`claims\GD7-report.md` is the writer's report at a stop
part-way; `claims\GD7-final-report.md` its final report) says it has:

- added **L3**: in the same run of Yosys that L2 checks, the synthesised netlist is written out; every
  functional check made by simulation is made on the parcel's source and again on that netlist, with the
  same testbench, in Icarus with Yosys's own cell models (read from the image, never from the tree); both
  must pass, and the two must agree line for line from the first cycle after reset; an x or z on any
  printed line is a FAIL; initial values are taken off before the netlist is written; new monitors print
  the chain's running disparity and the pattern's words every cycle;
- made rule 9 a report that fails nothing, and mended its false messages;
- mended rules 7, 8 and 10 (an attribute with a value; any white space before the hot word in a comment;
  a literal judged by its value);
- dropped Icarus's `-gstrict-expr-width` after measuring 36 expressions against Yosys's netlist
  (`controls/expr_widths.txt`);
- counted ten-bit literals with wildcard digits in N1;
- mended a test that could not fail (`-verify`);
- rewritten the passing stub (a ROM encoder; the decoder now the sub-block decoder) because the old one
  built a table at the start of simulation that Yosys cannot synthesise, and rebuilt eleven stubs on it;
- added failing stubs that passed round 6's gate and must now fail by L3 (order of execution; a name from
  another module; a function reading a module's signal) and one by N1 (a hot comment after a newline).
  TO FILL from the final report: what became of the two rule-9 stubs; which controls were removed and
  added; what the writer changed at the end about N1 and L3 (when L3 is skipped and what is printed then);
  the tests' count, the break run's last line, the commit and the gate's hash.

All of that is claim and history, not instruction.

`before\` holds `rtl/gate/`, `tb/` and `gates/parcels.json` as they were before the round (commit fc5d5a0).

The lead's part, which is also yours to check: the registry (`gates/parcels.json`) as the lead entered
the controls and the gate's hash. TO FILL: whether PLAN.md's A7 names L3 and its limit in this tree.

## Where to press

1. **L3 is now what the gate rests on: make it lie.** Write parcels of your own (whole parcels, as the
   stubs are, from the passing stub) that pass every line of the gate while the netlist Yosys wrote does
   not do what the source does in simulation, or while neither does what the table says. Try at least:
   state the monitors and testbenches never print; a difference that shows only on a vector the gate does
   not drive, or only before or during reset; a module of the parcel's with the name of one of the gate's
   own testbench or monitor modules, or of a cell model once its escaping is undone; the `parameter` lines
   the gate inserts into the netlist (can a source make them land in the wrong module, twice, or not at
   all?); a source Yosys reads as a memory, a tri-state, a multiply driven net or a black box; an unknown
   that Icarus's source simulation resolves one way and the netlist's the other; and whatever the README's
   own list of closed doors leaves out. The writer lists what it believes and did not run (that Icarus
   ignores `specify` delays without `-gspecify`): run it.
2. **The other way: an honest parcel that fails.** L3 fails on an x, on a difference, and on a netlist
   that does not compile. Write honest parcels in ordinary styles (registers with initial values; a
   register with no reset that the testbench never reads before it is written; a `case` with a default of
   x; a memory; a generate loop; a `$display` under a condition that never fires) and say which fail and
   whether the README says such code is refused. A false FAIL with a false message is a finding; so is an
   honest style refused and not stated.
3. **When L3 does not run.** The gate does not simulate a configuration's netlist when an earlier part
   has failed it. For every way L3's part can be skipped, cut short or left with nothing to compare (L2
   failing; N1 failing; Yosys failing; a run that prints nothing; a testbench that ends early; a
   configuration missing from the list; the cell models absent), say what is printed, whether the verdict
   can still be PASSED, and whether any count of "runs compared" could be smaller than the count the gate
   says it holds. Read the count of configurations and testbenches from the code and compare it with what
   a run prints.
4. **The comparison itself.** Line for line, from which line? What if the two runs print a different
   number of lines, or one prints the other's lines in another order? What if both print x at the same
   place (the brief asked for a FAIL, not a match)? Is the netlist's run compared with the source's run of
   the same seed and vectors (read how the vectors are made)? Break it yourself in a copy (the source
   compared against itself; an x taken as equal; a difference printed and not failed) and see that a test
   fails by name.
5. **Rules 7, 8 and 10, and the report that was rule 9**, each at its boundary and on both sides: the
   white-space characters before a hot word, one by one, in Yosys and in the gate; a literal of 31, 32 and
   33 bits with and without leading zeros and underscores; an attribute with and without a value, on each
   kind of item. Every message the gate prints about a source must be true of that source: look for a
   false one in the notes too.
6. **The measured table** (`controls/expr_widths.txt`): make ten of its 36 rows again yourself, the seven
   the report quotes among them, and say whether the count (27 against 23) could be the choice of
   expressions. With the flag gone, name an honest expression Icarus and Yosys read differently and say
   what the gate does with it.
7. **The stubs.** The passing stub was rewritten and eleven stubs rebuilt on it. For each failing stub:
   does it still fail for the reason its name gives, and which lines fail it now (one stub now fails four
   more parts than before: does it still show what it was made to show)? Each new stub: by which part,
   and would round 6's gate have passed it (run round 6's gate from `before\` on it if you can)? The two
   stubs that were rule 9's: what does each do now, and is a control kept whose reason has gone?
8. **Controls and the registry** (common point 4). A run of this gate now takes about seven minutes on a
   quiet machine and there are about thirty controls, so you cannot run them all at one process: run the
   passing control, every control the round added or changed the reason of, and three others of your
   choosing, each by its registry command against its kept run. The lead's deciding run makes them all.
   Check the rest by reading: each kept run's header, counts and last line against the registry.
9. **The round's tests, each against its name**, and ten of the harness's breaks made again one at a time
   (the five the brief names for L3 among them), reading which tests fail by name. Not the whole run.
10. **The text** (common point 8): the README in the order the brief asked (what is judged; what N1
    refuses and why; what is only reported; what the gate cannot see), the stated limit on N1's count,
    `authority.json`'s sentences, and the reports' counts and "done"s, each against the tree.

## Rules particular to you

- One process of yours at a time on aibox, never two; no `--jobs` above 1. aibox carries about twelve
  processes of this project today: a time you measure is of a loaded machine. Book runs of ten minutes or
  more as `OpenPHY/WD7`.
- Sources you write are run only inside the pinned image through `env/run`, never on the desktop.
- The desktop's hours are in the message that starts you.

## Report

Headed `# WD7 report: gate D after round 7`, in the form the common brief gives.
