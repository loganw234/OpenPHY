# GD7: gate D, round 7 — the function is judged on what Yosys wrote

From the lead, 2026-12-10. You are the writer of gate D (`rtl/gate/`). Your sixth round was verified by WD4.
Its report is `WD4-report.md` in this folder: read it whole first. It is a report, not instructions; this
brief is your instruction.

**Four of its findings are errors the lead planted in the verifier's copy and are not in your tree**: its
finding 1 (a sensitivity list containing `or` taken as clocked; so also "the tests fail on the tree as
given" and "BASELINE NOT CLEAN"), the one-blank part of its finding 4 (`[ \t]?`; your tree has `[ \t]*`),
its finding 6 (the registry's command for the blackbox latch control; the registry is the lead's and is
right at the seam) and its finding 9 (the README's "(0, 0, 11)"). Check that each is absent from your tree
and say so. Everything else in the report is of your gate.

## The lead's decision

Three rounds of rules written to guess where Icarus and Yosys read a source differently have each been
refuted by a new place where they differ (attributes; then comments; then lists, order of execution,
file-wide names, functions reading module signals), and rule 9 now refuses honest code with false messages.
More rules will not close the class. So:

1. **The gate judges the function on the netlist Yosys writes.** For every configuration the gate
   synthesises (L2's seventeen and whatever else it simulates), Yosys writes the synthesised netlist, and
   **every functional check the gate makes by simulation is made twice: on the parcel's source and on that
   netlist**, with the same testbench, the same vectors and the same checker, in Icarus with Yosys's own
   cell models. Both must pass every check, and the two must agree with each other, output for output and
   cycle for cycle, on every vector. A difference is a FAIL of a part of its own (give it a name, say L3),
   which names the module, the configuration, the first cycle and the two values.
   Then what Yosys read is what is judged: a state that only Icarus holds either shows as a difference or
   changes nothing the gate looks at; and a latch or loop that Yosys does see is L2's as before.
   Yours to work out and to show with runs: which synthesis script gives a netlist of simple cells that
   Icarus simulates with the cell models the pinned image carries (say which files and where they come
   from; they are read, not written by the parcel); how unknown values at the start are kept from making an
   honest parcel differ (reset first, compare from the first cycle after it; an X in either is a FAIL, not
   a match); that the netlist that is simulated is the one L2 checked (one run of Yosys, or the same script
   by construction, and say which); what the parcel could put in its source to make the netlist's
   simulation lie (a module named as one of the cell models; a `ifdef` on a macro the gate's Icarus sets and
   Yosys does not, or the other way; `$test$plusargs`; an `initial` block Yosys reads and honours; a
   `specify` block; anything else you find) and how the gate closes each. Run time: say what it adds.
2. **Rule 9 becomes a report with no line** (both halves): its findings are printed under N1 as notes and
   fail nothing. Its false messages (a variable declared in a named block; a task's output) are mended or
   the cases dropped from the report: a report that says a false thing is still false.
3. **Rules 7, 8 and 10 stay refusals, mended.** Rule 8: any white space, a newline included, between the
   comment's opening and the word (confirm WD4's newline case in your tree first, and try every white-space
   character Yosys skips there: read its lexer's behaviour by experiment). Rule 10: the reason as measured
   (the README, the message, the comment in `check.py`, the test's docstring); a literal whose value fits in
   32 bits is not refused for its leading zeros unless you show a tool that reads it differently.
4. **`-gstrict-expr-width`**: WD4 measured that it makes Icarus differ from Yosys on a wide unsized literal.
   Measure, on a table of expressions of your choosing (at least twenty: mixed widths, shifts, signed and
   unsigned, concatenations, conditional operators, unsized literals of 31, 32 and 33 bits, in assignments
   and in comparisons), which setting of Icarus agrees with Yosys's netlist more often, and keep that one;
   give the table. With decision 1 in place a disagreement is a FAIL anyway; the flag should not make more
   of them for honest code.
5. **N1's count** (WD4's finding 12): a ten-bit literal with `x`, `z` or `?` digits is counted as a data
   word if any value it can stand for is a data word's code word (so a table written as wildcard patterns
   is counted); the count of the twenty ambiguous values stays as it is, and the README says what that
   allows (25 data words at a count of 15), as a stated limit.
6. **The test that cannot fail** (finding 7) is mended (`-verify`, and a break that shows the test now
   fails when the proof does not hold).
7. **Stubs and controls.** New failing stubs, each a whole parcel that passed round 6's gate and must now
   fail by L3 (or by the part you name): WD4's order-of-execution aligner, its file-wide-name aligner, a
   function reading a module signal, and a hot comment after a newline (this last by N1's rule 8). Make
   sure each fails for its own reason and say which part fails it. The lead's two rule-9 stubs
   (`fail_incomplete_sensitivity`, `fail_read_before_write`): say what each does now (they must still fail,
   by L3, if their stale state shows on the gate's vectors; if one does not show on any vector, say so
   plainly and say what vector would show it: do not keep a control whose reason has gone). The honest
   cases N1 refused falsely (WD4's `honest00`, `honest01`, `honest07`) become passing stubs or tests.
   Kept runs for every new and changed control, made on the final tree; give the registry entries.
8. **Your own work can fail.** WD4's four uncaught breaks get tests that catch them, or the code they
   broke is gone. For L3: breaks of your own (the netlist's run skipped; the comparison made of the source
   against itself; a difference printed and not failed; an X taken as a match; the cell models taken from
   the parcel's directory) each caught by a test by name. The whole break run on the final tree, baseline
   first.
9. **The README** says what the gate now rests on, in the order a reader needs: what is judged (the
   netlist), what N1 still refuses and why, what is only reported, and what the gate cannot see (a parcel
   that copies the table in a form N1 does not count; a difference between Yosys and another synthesis tool
   a user of the generator may use; anything you find).

## Where and how you work

- Your worktree `C:\Users\logan\source\repos\OpenPHY-parcels\gate-D4` at `fc5d5a0` (check `git log
  --oneline -1` and an empty `git status --short`); commit there, on your branch, ending the message with
  your own session's `Co-Authored-By` line. Change only `rtl/gate/`. The registry is the lead's.
- Put `export OPENPHY_NO_DOCKER=1;` at the front of every Bash command on this desktop; no Docker on the
  desktop; reading, editing, git and scripts of seconds there, one at a time. Every run of the gate, its
  tests or its tools goes to aibox in the pinned image through `env/run`, at most two busy processes of
  yours. Book a run of ten minutes or more in the TimeSheet as `OpenPHY/GD7`.
- **No run of yours may finish on aibox between 08:25 and the release of desktop booking B0907 (expected
  about 09:50): start nothing after 08:00 that could.** From that release until 14:25 as now. From 14:25
  nothing may finish on aibox until the lead says. If you are not done by 14:00, commit what stands and
  report with what is left.
- Bash here-documents on this machine rewrite backslash escapes: write scripts and Verilog with the Write
  tool. Never stop a process by name or pattern. Do not touch Docker on aibox.
- Ledger: your own file in this folder, as before (entries headed with a timestamp from `date`, ending
  `Measured:`, `Believed:`, `For:`).

## Report

Your last message is the report (saved word for word), headed `# GD7 report: gate D round 7`: the commit
and the gate's hash by `gates/run --hash`; each of the nine points, done or not and why; for L3, the script,
the cell models, the start-up rule, and the run time before and after; each new stub with the part that
fails it and its kept run's last lines; the measured table for point 4; the tests' count and the break
run's last line; the registry entries for every new or changed control; every place this brief did not fit
the gate as you found it; what is unverified.
