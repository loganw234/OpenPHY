# The gate of parcel D

This directory is the lead's. Parcel D builds what must pass it, may add its own tests under `rtl/` and `tb/`, and
may not change anything here. A change to this directory is a seam commit: it goes past a verifier and changes the
hash in `gates/parcels.json`.

Parcel D builds 8b/10b coding, comma alignment, and a pattern generator and checker, in plain Verilog. This gate
holds every code word against the published table (`third_party/8b10b/8b10b_a.mem`), which the encoder does not
read, and holds the checker to "none for none injected, k for k".

Run it from the root of the repository, in the tool image (Icarus Verilog and Yosys are there, the network is off):

```
python -I env/run -- python3 -I rtl/gate/check.py
```

Its last line is `GATE D: PASSED` (exit 0) or `GATE D: NOT PASSED` (exit 1). Anything else means it did not finish.
It takes about seven minutes with the passing stub (aibox, 2026-12-10, round 7: 361 s run alone, 408 to 425 s with a
second run beside it; L3's 42 simulations of the netlists take 252 s of it; round 6 took 81 s), less for a stub N1
refuses, whose netlists are not simulated (the time is on the last count line of each kept run in `controls/`). `--only T,E,D` runs some groups (T table, N source scan, L language,
E D encoder and decoder, S streams, A alignment, P pattern, R rate vectors) and gives no verdict. `--rtl DIR` names
another directory of sources (repeatable; a later directory replaces files of the same name, which is how the
stubs are overlaid). `--stub` is for the lead's stubs only (see N1).

## What the gate rests on (round 7)

In the order a reader needs it: what is judged, what N1 still refuses and why, what is only reported, and what the gate
cannot see. Round 7 (brief-GD7, 2026-12-10) changed the first: three rounds of rules written to guess where Icarus and
Yosys read a source differently were each refuted by a new place where they differ, so the gate now judges the function
on the netlist Yosys writes.

### 1. What is judged: the source and the netlist Yosys wrote (L3)

Every functional check the gate makes by simulation (E, D, S, A, P and R) is made twice: on the parcel's source, and
on the netlist Yosys wrote for the modules the testbench instantiates, with the same testbench, the same vectors (the
same plusargs and stimulus files) and the same compiler flags, in Icarus. The source's output is the one the checks
judge; **L3** fails when the netlist's output differs from the source's on any line the testbench prints, or when either
holds an unknown value. Where the two agree, every check the source passes the netlist passes too. A failure names the
testbench and its configuration, the module, the first line that differs (its letter and index: the cycle of a stream,
or the input of a sweep) and the two lines.

**Not run on sources N1 refuses** (the lead's decision, 2026-12-10, the owner's to overrule; `authority.json`
`gate_choices.l3_not_run_at_n1`). When N1 fails, the gate does not simulate the netlists: L3's line is marked `not run`,
says why, and is not a pass (a line not run gives `GATE D: NOT PASSED`; the count line adds "1 not run"). The verdict
is already NOT PASSED, the netlist of refused sources tells the parcel nothing it can act on before it mends N1, and it
costs minutes, or hours for a wide table. The checks on the sources themselves run as before. This is as for a
configuration L2 fails, which L3 notes and does not simulate. Whenever N1 and L2 pass, every netlist simulation is run;
tests hold both (`NotRunAtN1`).

**The time limits are limits of the gate** (the lead's decisions of 2026-12-10, GD7 and brief-GD8 H5; `authority.json`
`gate_choices.time_limits_s`, which `main` reads, `LIMITS`, with the gate's other settings before the first run; round 9:
a limit that is absent or not a whole number of seconds from 1 to `most_s` stops the gate at `C2` by name, "Settings"). Each simulation, of the source or of the netlist, has 900 s; each compile by iverilog (L1's and the
testbenches', of the source or of the netlist) 300 s; each run of Yosys (L2's, which writes L3's netlist) 900 s. A compile
or a run of Yosys that does not finish fails its check's line and names the limit and where it is held. One that does not finish fails its check (a netlist's, L3)
with "did not finish in 900 s: an endless loop in the parcel's logic, or a netlist too slow to simulate (README, L3)",
never a pass. **A correct parcel whose netlist simulates too slowly fails L3.** Measured on aibox, in the image: the
longest netlist simulation of the passing stub is 47.0 s (tb_chain at W=40, 20000 symbols), of the honest k24 parcel
46.6 s, so the passing designs have about 19 times room (GD7, about 10:20, with a second gate run beside it, the load
not recorded); the verifier WD7 measured the same simulation at 59.2, 58.5 and 55.2 s with aibox at a load of 11 to 12.5
on its 12 processors, about 15 times room; the 42 netlist simulations of a whole run take 252 s, the 42
on the source 74 to 81 s. A whole table as one 5360-bit literal read by a part-select (`stubs/fail_unsized_packed/`)
is about 80 times slower in its netlist: the E sweep's netlist simulation took 23.7 s where the passing stub's
takes 0.3 s, and S1 W=10's did not finish in 19 minutes, twice (the run was stopped). At that rate the chain at W=40
would take about an hour. It is refused at N1 (rule 10), so its netlist is no longer simulated.
Compiles and Yosys (GD8, aibox, 13:28 to 13:41, beside other runs): on the passing stub the longest compile
took 0.3 s and the longest run of Yosys 1.3 s, several hundred times room; on `fail_unsized_packed` the compiles
took 0.1 s and Yosys 79.7 s and 70.0 s (the decoder and the encoder), 11 times room.

- **The netlist is the one L2 checked: one run of Yosys** per configuration (`check.yosys_script`). After L2's steps
  (`read_verilog -defer`, `hierarchy -check -top`, `proc`, `flatten`, `opt_clean`, `check -assert`, no latch cell) the
  same run goes on with `log L3-NETLIST-BEGIN; setattr -unset init; opt; memory; opt; techmap; opt; abc; opt_clean;
  hierarchy -top TOP; write_verilog -noexpr -noattr FILE`. The marker line tells L2's part of Yosys's output from the
  netlist's: a latch message before it is L2's FAIL, and a configuration L2 fails is not simulated as a netlist (the L3
  line names it). The netlist is of the cells of Yosys's `simcells.v` (`$_AND_`, `$_DFF_P_`, `$_MUX_` and the like),
  one flat module for the configuration, its parameters given back as `parameter` lines so that the testbench's
  `#(.W(W))` still applies. Without `abc` the netlists were 149 000 to 282 000 lines and took 44 s to compile; with it a
  few hundred cells.
- **The cell models** are `simcells.v` of the image's Yosys, in the directory `yosys-config --datdir` names
  (`/foss/tools/yosys/share/yosys/simcells.v` in the pinned image: Yosys 0.71's own models of its internal cells). They
  are read, never written; a path inside the tree (where the parcel's and the stubs' files are) is refused, and L3 fails.
  The netlist is compiled with the cell models and the testbench only, never with the parcel's sources.
- **Start-up:** `setattr -unset init` takes away every initial value Yosys read from the source, so the netlist's
  registers start unknown, as silicon does. Every testbench holds reset first and prints from the first cycle after it
  (tb_chain and tb_prbs print nothing in reset; their monitors `tb/mon_chain.v` and `tb/mon_prbs.v`, compiled into the
  same simulation, print the running disparities and the pattern's words at every cycle out of reset). An x or z on any
  printed line, in either run, is an L3 FAIL, never a match.
- **What a source could do to make the netlist's simulation lie, and what closes it:**
  - a module named as one of the cell models: the cells are named `$_..._`; rule 2 refuses a `$`, and rule 5 a
    backslash (an escaped name); and the parcel's sources are not compiled with the netlist;
  - `` `ifdef `` on a macro one tool sets (Yosys defines `SYNTHESIS`): rule 4 refuses every backtick but
    `` `timescale`` and `` `default_nettype``;
  - `$test$plusargs` and every other system function: rule 2;
  - an `initial` block that Yosys honours as an initial value: `setattr -unset init` (the test
    `NetlistCheck.test_an_initial_value_is_not_kept_in_the_netlist`); a stub's `$readmemb` table becomes logic (a ROM
    mapped by `memory` and `techmap`);
  - a `specify` block: Icarus at the gate's flags ignores its delays and Yosys does not read it into the netlist; a delay
    that did act would show as a difference, which fails. Measured 2026-12-10 in the image with one short simulation (a
    buffer with the path delay `(a => y) = 5`, its input raised at 10): at `-g2001` the output follows at once (1 at 11),
    and only with `-gspecify`, which the gate does not give, is it delayed (0 at 11, 1 at 17);
  - delays (`#`) in the source: Yosys drops them; a difference they make in the source's output fails;
  - an attribute or a hot comment that makes Yosys read less (`blackbox`, `full_case`, `translate_off`): rules 7 and 8
    refuse them; a blackbox would leave the netlist with an undefined module, which does not compile (an L3 FAIL);
  - reaching into the testbench by a hierarchical name, or calling a testbench's task: rule 6, and the testbenches define
    no task;
  - a netlist run that prints nothing: L3 fails when neither run prints a testbench line.
- **Run time:** the whole gate on the passing stub took 420 s with L3 (aibox, 2026-12-10, round 7), against 104 s for the
  same run without the L group and 15 s for N and L alone (Yosys's 17 runs, now with the netlist); round 6's gate took 81 s
  on its passing stub. So L3 adds about five minutes, nearly all of it the gate-level simulations.

What it cannot show: that Yosys's netlist is what another synthesis tool would make (a user of the generator may use one),
or that the netlist meets timing; and a state that only Icarus holds and that changes nothing the testbench prints is not
seen (by design: it changes nothing the gate looks at).

### 2. What N1 still refuses, and why

N1's rules 1 to 8 and 10 (below, "How the gate holds the encoder") refuse bytes and constructs by name. Rules 1 to 6 keep
the parcel from speaking in the gate's voice (no system task, no string, no directive, no escaped name, no hierarchical
name). Rules 7 and 8 refuse what makes Yosys read less than the source says (an attribute; a comment whose first word,
after any white space, a newline included, is `synopsys` or `synthesis`): L3 judges what Yosys read, and a source that
tells Yosys to drop code is refused before that. Rule 10 refuses an unsized literal whose value is 2^31 or more (it needs 32
bits or more), because the tools read such a literal differently in some contexts (measured: `controls/literal_forms.txt`).
Rule 11 refuses a module named as one of the gate's own testbenches and monitors. And the table: no reading of it, no copy of
16 or more data symbols' words as ten-bit literals (wildcard literals included).

### 3. What is only reported

`report N1 notes` (round 6's rule 9, now with no line): blocks with no clock whose list leaves out a signal they read, or
that read a variable before writing it in the order of the text. `report N1 widths`: the literals' widths. `report N1
table` in stub mode. T6 and T10. None of them fails the gate.

### 4. What the gate cannot see

- A copy of the table in a form N1 does not count (the rows side by side, a packed sized literal, concatenations,
  arithmetic, plain decimals, sub-block logic written by a script): the verifier's reading holds these.
- The 20 values that are a data word in one bit order and a control word in the other count as control words, so 25 data
  symbols' words can be written as ten-bit literals at a count of 15 (WD4's finding 12): a stated limit.
- A difference between Yosys and another synthesis tool; timing; anything analog.
- A design whose netlist does not simulate in 900 s (section 1): it fails L3 whether or not it is correct. The passing
  designs' longest netlist simulation is 47 s (GD7) to 59 s (WD7, under load): 15 to 19 times room.
- **The compile limit.** A source or a netlist that iverilog does not compile in 300 s, or that Yosys does not read and
  synthesise in 900 s, fails (L1, L2, or the check whose testbench it compiles), whether or not it is correct.
- **L3 sees a difference between the tools only where it changes a printed line on the gate's vectors.** In the words of
  `check.py`: L3 sees the difference only where it changes a line the testbenches print on the gate's vectors; one that
  never reaches a printed line (an input the vectors do not give, a state no printed output shows) is not seen. The width
  table names the one expression N1 lets through where Icarus at the gate's flags and Yosys's netlist still differ,
  `(('h0_0000_0001 << 32) != 0)`: 0 in Icarus, 1 in Yosys ("Icarus's flags", under N1).
- **The cell models carry an unknown further than the source does.** A cell of `simcells.v` is a continuous assignment
  (`$_MUX_` is `S ? B : A`, the logic cells `&`, `|`, `^`), so an x on a select or an input reaches the cell's output,
  where the source's `if` takes the else branch on an x and a `case` its default. This errs toward a FAIL, never a pass:
  an unknown the source hides can show in the netlist's run, and an x on a printed line fails L3, so an honest parcel
  that leaves a register out of reset and reads it may fail L3; an unknown cannot make a wrong parcel pass.
- **The encoder and decoder sweeps never give an x or z input.** E, D and the streams drive every input to 0 or 1; what a
  module does with an unknown input is not judged.
- **One clock and one reset.** Each clocked testbench (tb_chain, tb_align, tb_prbs) drives one clock and one reset,
  synchronous and active high, held over at least two rising edges at the start of the run (and of each of tb_align's
  runs and tb_prbs's scenarios); the coding sweeps (tb_comb) have no clock. A second clock, an asynchronous reset, or a
  reset not held over an edge is never given, so behaviour under them is not judged.
- A netlist of sources N1 refuses: it is not simulated (L3 `not run`, section 1), so what L3 would say of it is not
  known until N1 passes.
- **A process that leaves its group escapes the gate's kill.** Every tool the gate starts runs in a session, and so a
  process group, of its own (`check.tool_run`, round 9); at its limit, and when it ends, the whole group is killed and
  waited for, and on every way out of the gate (a verdict, a refusal, a crash, or a signal the gate catches: "The rule
  (a)(b)(c)", (d)) every group still live is killed. A process that made a session or group of its own would not be
  killed with it. Measured in the
  image (GD9, 2026-12-10): iverilog on a source that hangs it runs `sh -c ivlpp | ivl` and `ivl`, both in its group;
  Yosys and vvp on a hanging source run as one process; after the group's kill none of them was left. Read with
  `objdump -T`: iverilog imports `system`, yosys-abc `fork`, `execvp`, `popen` and `system`, vvp none of these, and none
  of the four imports `setsid`, `setpgid`, `setpgrp` or `daemon` (yosys is not read so: `objdump` refused it). A gate
  killed outright (SIGKILL, which no process can catch) kills nothing: a tool running then runs on in its own group
  until it ends or its group is killed by whoever killed the gate, which must then kill the groups as well. **The same
  holds for SIGSEGV, SIGBUS, SIGILL and SIGFPE**, which the gate does not catch (round 10: a fault of its own process
  raises them, and a handler that returned would meet the fault again without end): sent to the gate, each ends it at
  once and leaves a running tool's group running. SIGPIPE and SIGXFSZ do not end the gate (Python ignores them from its
  start). **A group that has not ended 10 s after its kill is left**: `end_group` waits at most 10 s for the group's
  processes to go (a process in an uninterruptible wait, state D, can outlast SIGKILL), then goes on without a word, and
  such a process runs on after the gate. **Off Linux there is no wait**: the wait reads `/proc`, so on another POSIX
  system the group is killed and not waited for, and on a system without process groups (not POSIX) only the tool's own
  process is killed, at its limit, and nothing is killed when it ends or on the way out. The gate's
  `close_process()` changes nothing here: `PR_SET_DUMPABLE` governs `/proc/<gate>` and a debugger's attach, not the
  gate's right to signal the processes it started (the same user), and a child's own setting is reset when it starts its
  program.
- **The whole run has no limit of its own.** Each step has its limit (section 1; round 10: the version checks too,
  `iverilog -V`, `yosys -V` and `yosys-config --datdir`, each under `compile_s`, 300 s); counted, not run, a source that takes
  every step to its limit holds the gate for at most 5 compiles of L1 and 2 x 42 of the testbenches (the 42 simulations
  of a run on the source, each needing at most one compile, and as many on the netlist) at 300 s, 17 runs of Yosys (L2's
  configurations) and 2 x 42 simulations at 900 s: 89 x 300 s + 101 x 900 s = 117,600 s, about 33 hours. The cheapest hang is shorter: a
  source that hangs both tools (the verifier WD8's `wd8_hang`) fails each of L1's 5 compiles at 300 s and each of L2's
  17 runs of Yosys at 900 s, then each testbench's compile at 300 s, and runs no simulation: WD8 counted 95 minutes for
  N and L alone at one compile and six runs of Yosys; by this count it is 5 x 300 s + 17 x 900 s = 16,800 s, 4.7 hours,
  for L1 and L2. The gate-writer's choice (round 9): no limit on the whole run, since one would make a slow but correct parcel's
  verdict depend on the machine's load and would fail it without naming a step; whoever runs the gate may bound it from
  outside, and the limit above says what that must then end.
- **What the parcel's sources can reach.** No module is imported after the gate's first process
  (`Round9.test_no_import_after_the_first_process`: in stub mode, with a parcel's directory, and on the path of a limit
  reached; the one module Python would load late, the escape codec `esc` uses, is loaded at start; the test fakes every
  tool after the hook is set, so it holds the gate's own code on N, L and E with made-up tool output, and the verifier
  WD8's run of round 8 with the real tools found the same). `sys.path` holds
  the image's own Python directories only (round 10: the gate adds no place to it, next bullet), which the parcel's processes (run as the same user, in the
  gate's temporary directory or, in stub mode, at the root) could write only by opening a file: every Verilog way to a
  file needs a system task (rule 2), a quoted path (rule 3), an include or define (rule 4), an escaped or hierarchical
  name (rules 5 and 6), an attribute or a hot comment (rules 7 and 8), and N1 refuses each. Not covered: a way to a file
  that a tool itself opens on a name the parcel gives (iverilog's `-o` and Yosys's commands are the gate's own), a fault
  of a tool, and anything the rules above do not name. What a tool says about the parcel's files reaches the output only
  inside a FAIL line, escaped and cut ("The rule (a)(b)(c)", (b)); measured in round 9 with a name of 1241 characters
  (below, History: round 9).
- **What the gate runs as its own code** (round 10, brief-GD10 G). The gate's process loads Python's own modules from
  the image's Python directories, and its own two, `rtl/gate/gatelib.py` and `rtl/gate/table8b10b.py`, from their files
  by path (`check.own_module`, compiled from the source, no cached bytecode read); it adds nothing to `sys.path`, so no
  place in the tree is searched for a module. Run as a program it first looks at `sys.path`: a place inside the tree or a
  relative one (Python without `-I` puts `rtl/gate/` there) stops it with one line, `FAIL   G3        the import path
  holds ...`, and no verdict (exit 2), before it imports anything Python has not already loaded. The gate starts no
  Python process. The files of `rtl/gate/` the gate loads, `check.py`, `gatelib.py`, `table8b10b.py`, and those it reads
  (`authority.json`, `tb/`, `vectors/`, `stubs/`), are the gate's: a parcel's merge request may not change or add a file
  under `rtl/gate/`, and the registry's hash of the gate is what holds that. **Not covered:** what Python loads before
  the gate's first line: Python imports `sitecustomize` (and, without `-I`, `usercustomize`)
  from its path at its own start, before the gate can look. Measured (round 10): started without `-I`, a
  `usercustomize.py` in a directory named as the image's relative path entry, where the gate starts, was loaded; under
  `python3 -I -B` (the README's command, and `gates/run`'s) none of the planted files was, a `sitecustomize.py` there
  among them (why not was not established), and the gate then stopped at `G3`. The image's Python directories are not
  writable by the user the gate runs as (measured, round 10). The tests and the measurement scripts of `tests/` put
  `rtl/gate/` on their path: they are run on the gate's own tree, not on a parcel's. **Not the gate's to close**
  (round 10, measured): `/foss/tools/bin/yosys` is a bash script that starts `$TOOLS/yosys/bin/yosys` (`$TOOLS` from the
  image's environment), and `yosys-config` starts `bash` through `/usr/bin/env`, so by PATH, whose first directory,
  `/headless/.local/bin`, does not exist and could be made by the user the gate runs as (`/headless` is writable). The
  gate starts `yosys-config` once, before any tool is given a file of the parcel's, and the parcel's processes can
  open no file (rules 2 to 8), so within one run of the gate nothing of the parcel's is there first; a container in
  which something else ran before the gate is the runner's to answer for.
- **Before synced first rises, P2 takes any value** on the monitor's line: `gatelib.judge_synced_stays` starts at the
  first 1. An x or z there fails L3 instead (an unknown on any printed line, in either run: `gatelib.compare_runs`), where
  L3 runs: not where N1 refuses the sources or L2 fails the configuration. A cycle given twice or out of order is refused
  by P2 (the monitor counts up by one a line and cannot print one).
- **Rule 11 compares names exactly**, as Verilog does: `Tb_comb` is another name and compiles beside `tb_comb` without a
  clash. A parcel's two modules of one name are L0's failure; a name of `simcells.v`'s cells begins with `$` and cannot
  be written (rule 2). No other clash of names was found.
- **The breaks are the harness's own.** The tests are held against the breaks of `tests/mutate.py` (219); a fault that no
  break is like may pass the tests. The verifiers' breaks are added as they are found (round 9: 14 named for WD8's
  findings, 11 for 10 of its W-numbers, 2 for its H10 and 1 for its L16; round 10: the nine of WD9's that no test
  caught, o1, o2, o4, s1, s2, s3, q1, q3 and j2). A break is caught only by a test's own assertion: one that only makes a
  test error, time out or vanish is counted apart (round 10, "The tests of the gate").
- **Eight scenarios.** P runs the error-free run and the seven of P3 (the table under "Checks"); other patterns of errors
  are not tried.
- A stale state that only Icarus holds and that no printed output shows (above), and the rest of "What this gate does
  not check".

## What the parcel must provide

Every `*.v` and `*.vh` file directly in `rtl/` (not in its subdirectories, so `rtl/gate/` is not read) is the parcel's
source: each is scanned (N1) and each is given to the compiler and to Yosys as a source file of its own. Each of the five
modules below must be defined once (by `module` or `macromodule`), in a file of its name (`rtl/enc8b10b.v` and so on:
check L0; the registry's `work` is `rtl/enc8b10b.v`). Helper modules may be in other files; no `include`.
Verilog-2001 only (IEEE 1364-2001: `iverilog -g2001` and Yosys's Verilog frontend without `-sv`;
no attribute, no `synopsys` or `synthesis` comment, no unsized literal of 2^31 or more: N1's rules 7, 8 and 10). Reset is
**synchronous, active high**. Blocks with no clock are combinational: the netlist Yosys writes is simulated beside the
source (L3), so a block whose simulation holds state the synthesis does not fails where an output shows it. Every output
must be 0 or 1 on every line a testbench prints (no x, in the source or in the netlist, where registers start unknown).
**This holds for an output whose value is not judged too** (the encoder's `code` and `rd_next` when `k_err` is 1, the
decoder's outputs when it flags an error: "What each output means"): its value is not compared with the table, but it
must be 0 or 1, and the same in the source's run and the netlist's (L3). **Names the gate keeps:** no module of the
parcel may be named `tb_comb`, `tb_chain`, `tb_align`, `tb_prbs`, `mon_chain` or `mon_prbs`, the gate's own testbenches
and monitors (N1's rule 11 refuses each by name).

```verilog
// 10-bit code word = {j,h,g,f,i,e,d,c,b,a}: bit 0 is "a", the first character of the table's string and the first
// bit sent. rd is the running disparity before the symbol: 0 is RD-, 1 is RD+.
module enc8b10b (input [7:0] data, input k, input rd,
                 output [9:0] code, output rd_next, output k_err);

module dec8b10b (input [9:0] code, input rd,
                 output [7:0] data, output k, output code_err, output disp_err, output rd_next);

// W a multiple of 10 (10, 20 or 40). din: bit 0 of a word is the first bit on the line, and the line is cut at an
// arbitrary bit. dout is a word of W bits in the same order, on code word boundaries; aligned says dout is valid.
module comma_align #(parameter W = 10) (input clk, input rst, input [W-1:0] din,
                                        output [W-1:0] dout, output aligned);

// ORDER is 7 or 31. dout is the next W bits of the pattern, bit 0 first.
module prbs_gen #(parameter W = 10, parameter ORDER = 7) (input clk, input rst, output [W-1:0] dout);

// err_count counts the bits that differ from the pattern since reset; synced is 1 once the checker has locked.
module prbs_chk #(parameter W = 10, parameter ORDER = 7) (input clk, input rst, input [W-1:0] din,
                                                          output [31:0] err_count, output synced);
```

Outputs may be declared `output reg`. Chained words: for W of 20 or 40 the gate chains W/10 encoders or decoders,
the first code word in bits 9:0, the next in 19:10, and so on, and holds the running disparity in a register of its
own (reset to RD-). That is the gate's testbench, `tb/tb_chain.v`; the parcel has no lane module to provide.

**The bit order** is fixed by the lead (2026-12-09, `spec/interface.json` `bit_order`, first_on_the_line 0; the gate does not
read that key): bit 0 of a word is sent first, the first code word of a wider word is in bits 9:0, and `a` (the table
string's first character) is bit 0 of a code word. `authority.json` `interface_fixed_by_this_gate` records how the
testbenches use it.

### What each output means

- **enc8b10b.** For `k` 0, any `data`; for `k` 1, one of the twelve control symbols (K28.0 to K28.7, K23.7, K27.7,
  K29.7, K30.7 as bytes 1C 3C 5C 7C 9C BC DC FC F7 FB FD FE). `code` is the table's word for the symbol in the
  column for `rd`; `rd_next` is the disparity after it (it changes exactly when the word does not have five ones).
  `k_err` is 1 exactly when `k` is 1 and `data` is not one of the twelve; then `code` and `rd_next` are not
  compared with the table, but must be 0 or 1 and the same in both runs (L3). For a valid symbol `k_err` is 0.
- **dec8b10b.** `code_err` is 1 exactly when `code` is in neither column of the table. `disp_err` is 1 exactly when
  `code` is in the table but not in the column for `rd` (valid, at the wrong running disparity). They are never both
  1. `data` and `k` are the symbol's byte and control flag whenever `code_err` is 0, *including* when `disp_err` is
  1. When `code_err` is 1, `data`, `k` and `rd_next` are not compared with the table; when `disp_err` is 1,
  `rd_next` is not. Each must still be 0 or 1 and the same in both runs (L3). When both flags are 0, `rd_next` is the disparity after the word.
- **comma_align.** The comma is the seven bits `0011111` or `1100000`, first bit first. Each begins K28.1, K28.5
  and K28.7 at the start of the code word. After reset the line arrives with the code word grid at an unknown
  bit offset. Let `c` be the first bit of the first comma on the line and `t_c` the number of the word (counting
  from the first cycle after reset, as 0) that holds the comma's last bit, bit `c+6`. The module must: keep
  `aligned` 0 before cycle `t_c`; have `aligned` 1 by cycle `t_c + 4` (`pass_lines.D.comma_lock_words`); keep it 1
  until reset; and, from the first cycle it is 1, give in `dout` consecutive windows of W bits of the line, each
  starting W bits after the one before, the first starting on the code word grid of the comma (a bit position
  equal to `c` modulo 10). On a line with no comma `aligned` stays 0. Cycle numbers are of the sample taken just
  before each rising edge, so a registered output shows a result one cycle after its input.
- **prbs_gen.** The register is all ones after reset. The pattern's bit n is its bit n-a XOR its bit n-ORDER, for
  (a, ORDER) of (6, 7) and (28, 31); the first bit sent is the first computed, so the pattern from reset is 0 0
  0 ... for PRBS7 (see "The two patterns" below for where these come from and which sense they are). `dout` in the cycle before the k-th clock
  edge after reset is released (k from 0) is bits kW to kW+W-1, bit kW in `dout[0]`.
- **prbs_chk.** The checker must lock to the pattern from the first ORDER bits it receives and then keep its own
  copy running (not predict from the received bits), so one flipped bit counts once: the plan's row says k for k, and
  a self-synchronising checker counts one error up to three times (the control `fail_self_sync_checker.txt`). It
  must set `synced` within 8 words of reset (`pass_lines.D.prbs_sync_words`). `err_count` counts bit errors, one
  for each bit that differs from the pattern, from the first word after `synced`; an adjacent burst of k bits counts
  k. It does not have to resynchronise after a slip; reset is how it relocks.

### How the gate holds the encoder (and the decoder) from reading the table

Check N1 reads every source file as its bytes, comments included, so that no difference between a scan's reading of
comments and the compiler's can matter. The rules, each a failure by name with the line it is on:

1. Only printable ASCII, tab and newline: no other byte (no CR, NUL, form feed, non-ASCII).
2. Every `$` begins `$signed` or `$unsigned`, is not inside a name, and is followed by a character that is not part of
   a name. Plain synthesisable Verilog needs no other system task or function; `$display`, `$write`, `$finish`, `$stop`
   and the file tasks all fail. In stub mode `$readmemb` and `$readmemh` are allowed too.
3. No double quote anywhere (a string of two slashes hid a task from a text scan). In stub mode only the path of a
   `$readmemb` or `$readmemh` call is allowed in quotes, written of letters, digits, `_ . -` and single slashes.
4. Every backtick begins `` `timescale`` or `` `default_nettype``: no `` `define``, no `` `include``, nothing else.
5. No backslash anywhere: it begins an escaped identifier, a name the compiler reads up to the next white space and that
   may hold `/*`, which a comment stripper takes for a comment (found by the lead on 2026-12-10).
6. In the code (comments read left to right, as a compiler reads them) a dot appears only in a named port connection
   (`.name(` after a `(` or a `,`) or inside a number (`1.5`). So a module cannot reach up into a testbench by
   hierarchical name, to force or copy what the testbench holds, and cannot call a task by a path.
7. No attribute: `(*` in the code fails, unless it is the `(*)` of a sensitivity list (spaces allowed inside). Yosys acts
   on attributes (`keep_hierarchy` keeps a helper from being flattened, `blackbox` and `whitebox` drop or hide its body,
   `nolatches` and `full_case` drop a latch); Icarus ignores every one, so a loop or latch in such a helper ran in the
   simulation and passed L2 (the verifier WD3, 2026-12-10; round 6).
8. No comment whose first word (after `//` or `/*` and any white space, a newline included) is `synopsys` or
   `synthesis`, in any case. Yosys reads such a comment as a command (`translate_off` drops the code up to
   `translate_on`; `full_case` drops a latch); Icarus reads a comment. Yosys acts only on the lower-case words; the rule
   refuses every case. Round 6 took only spaces and tabs; the verifier WD4 showed `/*` and a newline before `synopsys`
   (round 7: `stubs/fail_hot_comment_newline/`). Tried in the image (`tests/tool_differences.py`): Yosys takes the word
   after spaces, tabs, newlines, their mixtures and a carriage return, and not after a vertical tab, a form feed or a
   UTF-8 no-break space; rule 1 refuses those four bytes before either tool sees them, and this rule takes the first
   three as white space too.
9. **Withdrawn as a refusal in round 7: a report with no line** (`report N1 notes`). Round 6 refused a block with no
   clock whose explicit list leaves out a signal it reads, or that reads a variable before it writes it. The verifier
   WD4 showed it did not hold (the order of execution is not the order of the text; a name of another module of the file
   hid a signal; a function reading a module signal was not looked into) and that it refused honest code with false
   messages (a declaration in a named block read as a read; a task's output). L3 now judges what the netlist does. The
   notes are kept for the verifier, mended: a declaration in a named block is neither a read nor a write, a block that
   calls a task is not read, the names that are not signals are each module's own; they follow the order of the text and
   do not look into functions, and say so.
10. No unsized literal (based, or a plain decimal) whose value is 2^31 or more (round 8: it needs 32 bits or more). The
   standard leaves the width of an unsized literal to the tool (at least 32 bits), and the tools differ. Measured in the
   image on 36 literals (2^31-1, 2^31, 2^32-1 and 2^32 in hex, decimal, octal and binary, unsigned and signed, and as a
   plain decimal) in thirteen contexts (`tests/literal_forms.py`, `controls/literal_forms.txt`): every form of 2^31-1
   reads the same in Icarus, at either setting, and in Yosys's netlist; from 2^31 most forms differ in some context, and
   which forms differ depends on the base, the sign and the flag (`'o20000000000` did not differ; at 2^32 every form
   differs with `-gstrict-expr-width`), so no rule by form holds and the rule is on the value. Yosys 0.71 reads
   `'hFFFF_FFFF` as all ones in a 64-bit assignment, and builds `(sum33 > 'hFFFF_FFFF)` as the constant 0 (the verifier
   WD7's a10; `stubs/fail_saturate_unsized/`). Leading zeros do not count (`'h0_0000_0001` is 1 in both tools: the
   verifier WD4's honest08); for a literal of x, z or ? digits its digits' bits count: a binary digit one bit, an octal
   three, a hex four, a decimal none (`Round9.test_rule_10_counts_unknown_digits_in_every_base`: binary at 31 and 32
   bits; octal at 30 and 33 and hex at 28 and 32, the digit counts nearest the edge on each side, since three and four
   do not divide 31; a decimal x; with x, z and ?, signed and not; `Round10.test_c10_rule_10_upper_case_letters_and_the_exact_edge`:
   upper-case base letters and X and Z digits, and known digits exactly at the edge in octal, hex, binary and decimal:
   2^31-1, 31 bits, taken; 2^31, 32 bits, refused). The edge, 31 bits, is `authority.json` `gate_choices.rule_10.max_bits`, with its reason (round 9;
   absent or not a whole number from 1 to `most_bits`, 31, the gate stops at `C2`). The FAIL line names the literal and
   says to give it a size. Icarus at plain `-g2001` keeps every bit of a wide one (1340 hex digits are 5360 bits); at the
   gate's flags it is cut to 32 (`Literals.test_icarus_keeps_a_wide_unsized_literal_only_without_the_strict_flag`).
   Rule 10 does not look at sized literals: a difference the tools make on one is left to L3, which sees it only where it
   changes a printed line.
11. No module named as one of the gate's own: `tb_comb`, `tb_chain`, `tb_align`, `tb_prbs`, `mon_chain`, `mon_prbs`
   (round 8, the verifier WD7). A parcel's module of such a name would be compiled beside the gate's of the same name.
   Every module declaration of every file is read, a second in a file too (`Round9.test_w9_rule_11_reads_every_module_of_a_file`).
12. No real (round 9, the verifier WD8's finding 8; round 10, WD9's finding 4). **N1's rule 12 refuses every real literal
   and every declaration of a real**: a literal as the scan reads one (`check.real_literals`, the `real` part of
   `LITERAL`), and the words `real`, `realtime` and `shortreal` (`check.real_declarations`: `localparam real P = 3`,
   `parameter real`, `real v;`, `realtime t;`, `shortreal s;`), each in the text with its comments taken out. A name
   that holds the word (`real_x`) is not one. No right parcel needs a real (the lead's ruling of round 10). The verifier
   WD9 measured declared reals in the image: Yosys stops on `x > P` and `x + P` with `P` a real parameter, gives a
   syntax error on a `real` variable, and on `assign a48 = P` with `P` 2147483648 Icarus and the netlist differ.
   The literals:

   | Taken for a real | Not taken for one |
   |---|---|
   | digits, a point and digits: `1.5`, `0.5`, `1.0`, `2147483648.0` | a based literal whose digits hold `e`: `'h1e3`, `12'h1E3` |
   | the same with an exponent: `3.7E-1`, `1.5e+1`, `1.0e2` | digits in a name: `a1e3` |
   | digits and an exponent, no point: `1e3`, `1E3`, `2e-3`, `1e10` | a number in a comment: `// version 1.5` |
   | underscores after the first digit: `1_0.5`, `1.0_5`, `1_0e3` | `` `timescale 1ns/1ps `` (no point, no exponent) |
   | in a parameter, an expression or a delay (`#1.5`) | `1.` or `.5` (not Verilog-2001 reals; a dot outside a number is rule 6's) |
   | in a range, `[1.5:0]`, and before a unit, `#1.5ns`: taken for reals too | |

   Every row is held by `Round10.test_c10_rule_12_every_row_of_the_readme_table`, each form by name.

   Measured in the image (GD9, `tests/real_forms.py`, kept as `controls/real_forms.txt`; first run 2026-12-10 18:46,
   aibox at a load of 12.6 to 13.7 on 12 processors) on 14 forms (`0.5`, `1.5`, `2.5`, `1.0`, `3.7E-1`, `1e3`, `1.0e2`, `1_0.5`, `1.5e+1`, `2147483647.0`,
   `2147483648.0`, `4294967295.0`, `1e10`, `1.0E15`) in five contexts at the gate's flags against L2's and L3's script:
   assigned to 16, 32 and 48 bits, and as a parameter, both tools give the same value (each rounds to the nearest whole
   number, a half away from zero: 0.5 is 1, 2.5 is 3), Yosys with a warning; in a comparison and in a sum Yosys stops
   on every one of the 14 with an internal error ("Found error in internal cell ... ($gt)", "($add)"); in a delay Yosys
   drops it and Icarus waits it out. So before round 9 a real was refused, where it was, by a fault of Yosys's and not
   by the gate, and in an assignment it was not refused at all. No measured use needs one: the passing stub and every
   other stub hold none (`Round9.test_no_stub_holds_a_real`). Tests: `Round9.test_rule_12_refuses_a_real`.

**Icarus's flags** for every compile of the gate (the testbenches' on the source and on the netlist, and L1's) are
`-g2001 -gstrict-expr-width` (round 8). Round 6 added `-gstrict-expr-width`; round 7 dropped it on a table of 36
expressions, 10 of which used literals N1 refuses (the verifier WD7's finding 8). Round 8 remade the table on what N1 lets
through and added rows until each kind it names is there again: 56 expressions (assignments and comparisons: mixed
widths, shifts, signed and unsigned, concatenations, conditional operators, unsized literals up to 2^31-1 and with
leading zeros to 33 bits and more; `tests/expr_widths.py`, `controls/expr_widths.txt`), of which N1 refuses 15 (marked,
not counted) and lets 41 through. Against the value in Yosys's netlist, `-gstrict-expr-width` agrees in 40 and plain
`-g2001` in 38, so the flag is kept. The rule (the setting that agrees more; the strict one if equal) is the brief's;
the choice was made after the results were seen. The one counted row where the gate's flags still differ from Yosys is
`(('h0_0000_0001 << 32) != 0)`: 0 in Icarus, 1 in Yosys
(`Literals.test_icarus_and_yosys_differ_on_an_unsized_one_shifted_by_32`, which asks Yosys with `sat -prove ...
-verify`: without `-verify` a proof that fails exits 0, the verifier WD4's finding 7). N1 does not refuse it; it is named
here, and L3 sees a difference between the tools only where it changes a line the testbenches print on the gate's
vectors (section 4 of "What the gate rests on").
Rules 7, 8 and 10 come from a search, in the image, of every way found for a source to make Yosys read less than, or
other than, what Icarus runs: "What Yosys reads and Icarus runs differently", below.

**The price:** a comment that mentions `$display` fails N1 too, and so does one that holds a backtick, a double quote
or a backslash. An honest attribute (`(* full_case *)`, `(* keep *)`) fails, and so does a `// synthesis ...` comment.
A dot in a comment does not fail (rule 6 is on the code, and comments are read as a compiler reads them; with no string
and no directive left, there is nothing to read differently). Beyond the rules, the scan looks in the code for: the text
`8b10b_a`, `third_party`, `benz`, `.mem"`; and the literals, below.

**What the count of code words is for** (written first, round 4). The plan's line is "every code word against the
published table, which the encoder does not read". The cheapest way round that line is to copy the table into the
encoder as constants. The count is a tripwire for that one way, and only for it: it does not show that a source holds no
copy, and it is not the defence against a copy in another form. That defence is the lead's verifier reading the sources.
**What N1 is, in one sentence:** it catches the careless copy that writes the data symbols' code words out as ten-bit
constants, or names or includes the table; it does not catch a copy in any other form, careless or not (the rows of the
table as 29-bit constants, the words as plain decimals, a packed literal), and the verifier's reading of the parcel's
sources, with N1's counts and its report of literal widths in hand, holds the rest.
**How literals are read:** every integer literal in the code (comments removed) is read as the compiler holds it: sized
literals of any width and any base (binary, octal, decimal, hex, signed or not, with the white space the compiler allows
between size, base and digits), cut to their size; unsized based literals (`'b...`, `'h...`, `'d...`); plain decimal
numbers; and real numbers, rounded to the nearest whole number as they are when assigned to a register. A literal's value
is a code word if it equals one of the table's 536 words in either bit order: bit 0 the first bit sent (as the testbenches
read a word), or bit 9 the first bit sent (the table's string read as a binary number). 20 values are a data symbol's word
in one order and a control symbol's in the other: a value that is a control word with bit 0 first sent counts as a
control word, any other data word in either order as a data word. The counts are of distinct code words over all the
parcel's sources together.
**One line** (`authority.json` `table_words_limit`, 16; round 6, the lead's decision, 2026-12-10, the lead's and the
owner's to overrule): **16 or more distinct code words of data symbols among sized ten-bit literals fail N1**
(`10'b...`, `10'h...`, `10'd...`, `10'o...`, any spacing or underscores). 15 pass; 16 fail. The control symbols' words
among the ten-bit literals are counted and printed with no line: a right encoder, decoder or aligner may know all 24.
The code words among literals of every form are counted and printed with no line: round 5's second line on that count
(116) was the lead's assumption and is withdrawn, because it measured small integers, not copies (WD3's copy of the
rows passed it at 111, most of them the case's own row numbers). Also: any literal equal to a 30-bit row of the table
fails.

N1's line prints the three counts in every run, passing or failing, stub mode too:
`[code words of the table: A data words among sized ten-bit literals (line 16), B control words among them, C words among literals of every form]`.
**For the writer of each module:** the count is over all five modules together, so what one writer adds the others
share. Six-bit and four-bit sub-block literals never count (the smallest code word is 75 in either bit order). An
eight-bit byte never counts under the line, though five of the twelve control bytes are code words in one bit order or
the other (5C, 7C, 9C, BC, DC: `Authority.test_which_control_bytes_are_code_words`) and show in the third count. The
control symbols' ten-bit words, at either disparity, in the encoder (one column or both), the decoder (WD3's decoder
knows all 24: `stubs/pass_subblock_dec_k24/`) and the aligner (K28.1, K28.5, K28.7) never count under the line; the
pattern generator and checker need no code word, and a constant of theirs that happens to equal one (a seed, a mask)
shows only in the third count, unless it is a ten-bit literal equal to a data word. What
counts is a **data** symbol's ten-bit word, written as a ten-bit literal anywhere: 15 across all five modules pass. A
decoder or encoder of sub-block logic needs none; a module that writes data words out as ten-bit constants is a copy
of the table in that measure, and 16 fail.
**Measured counts** (data words, control words, every form) from the kept runs: the passing stub 0, 0, 2;
`report_subblock_enc` (the sub-block encoder on the passing stub) 0, 0, 6; the honest sub-block parcel
(`report_subblock_parcel`) 0, 0, 5; WD3's decoder with the 24 control words (`report_dec_k24_parcel`) 0, 24, 27.
Tests: `SourceScan.test_fifteen_ten_bit_data_words_pass_and_sixteen_fail`,
`test_the_control_words_and_fifteen_data_words_pass_and_sixteen_fail`, `test_the_twelve_control_characters_in_both_columns_pass`,
`test_a_decoder_that_knows_the_24_control_words_passes`, `test_a_mix_of_forms_prints_the_three_counts`. Each form the
scan reads is also read by Icarus in the image, with the gate's flags, and the two must agree on its value
(`Literals.test_icarus_reads_each_form`).
**The widths report** (`report N1 widths`, no pass line, in every run): for each source, the sum of the widths of its
literals (each at the width it is held at: a sized literal its size, an unsized one or a plain decimal 32 bits or the
bits its digits need if more, a real 64), its widest literal, and each width that occurs 16 or more times, with its
count. It is for the verifier. Honest files sum 577 to 2415 bits (the passing stub's and the honest parcel's kept runs),
so the sum alone marks nothing; a widest literal of hundreds of bits does, and so does one width repeated hundreds of
times (WD3's rows, `report_rows_without_flag`: `269 of 29 bits`).
**What the count cannot see,** and does not try to:
- **the table's rows side by side in a literal** (WD3's `report_rows_without_flag`: 268 rows of 29 bits, the flag
  dropped, in a case read by a slice). N1 passes it; its kept run (`controls/report_rows_without_flag.txt`) shows the
  widths report naming 269 literals of 29 bits. The tripwire the lead asked for in round 6 (a row's two words side by
  side anywhere in a literal, 16 rows fail) was **not built**: measured first, as asked, chance alone finds 29 rows in
  2000 random 32-bit literals and 21 in 200 of 64 bits (a fixed seed; 1630 distinct 20-bit patterns, 0.16% of all), so
  honest constants would come within a factor of four of the line. The lead decides.
- **a table packed into a wide sized literal and read by a part-select** (`stubs/report_packed_copy/`: one literal of
  5360 bits, `TBL[at +: 10]`); N1 passes it, and the widths report names its widest literal, 5360 bits. The same table
  as an **unsized** literal (WD3's, `stubs/fail_unsized_packed/`) now fails N1 by rule 10. All of one column and then all
  of the other, or the words interleaved bit by bit, are the same case.
- a code word built by a concatenation of smaller pieces (`{4'b0010, 6'b111001}`), by arithmetic (`-10'd100`,
  `9'd94 + 1`, a shift), or by a wide literal whose high bits are dropped when it is assigned (`12'h4bc` into ten bits);
  `stubs/report_concat_copy/` is the whole table as concatenations, N1 passes it (`controls/report_concat_copy.txt`).
- the data words as literals of any other form (`16'd...`, plain decimals, reals): counted in the third figure, with
  no line.
- a table built at run time from fragments of text; a generator script outside `rtl/` that wrote the table into the
  source in such a form (a case on bytes with the code words written as sub-blocks is indistinguishable from a
  hand-written one).

The verifier's reading of the parcel's sources is what holds all of these.

The simulation runs in an empty directory, so a relative path opens nothing, and Yosys runs there too.
`--stub` (only for directories under `rtl/gate/stubs/`) makes the table-reading part of N1 a report instead of a failure (rules 2 to 5 still apply, bar the allowance in 2 and 3) and runs the simulation at the root of the tree, because the
lead's stubs read the table; the control `fail_reads_table.txt` shows N1 failing a stub that does it, with no
`--stub`, and nothing else failing.

## The table

`third_party/8b10b/8b10b_a.mem`: 268 rows of 30 characters of 0 and 1 (267 newlines, none after the last row).
The repository's README says only that it is "raw 1's and 0's taken from a standard". The format below was worked
out from the rows, and checks T2 to T7 hold every statement of it on all 268 rows (`authority.json`, `table.format`):

| characters | meaning |
|---|---|
| 0 | K: 1 for a control symbol |
| 1 to 8 | the byte, most significant bit first (HGFEDCBA) |
| 9 to 18 | the code word for running disparity RD-, in the order a b c d e i f g h j |
| 19 to 28 | the code word for RD+, same order |
| 29 | a flag, 1 when the symbol changes the running disparity |

Rows 0 to 255 are the data bytes in order; rows 256 to 267 are the twelve control symbols. The gate does not use
column 29 for anything: it takes the next disparity from the count of ones (a word with five ones keeps the
disparity, any other changes it) and T6 reports whether the flag agrees. The plan's known oddity (a second table's
flag for D24.6) is not in this file: T6 reports 268 of 268 rows agree, D24.6 included (its RD- word has six ones).

## The checks

| Check | What the gate does | Line, and what it rests on |
|---|---|---|
| V1 | Finds `iverilog`, `vvp`, `yosys`; their version lines. | The pinned image: Icarus 14.0 devel, Yosys 0.71 (`authority.json gate_choices.tools`). |
| T1 | The table's bytes against `third_party/MANIFEST.json`. | The manifest's hash and size. |
| T2 | 268 rows, 30 characters each, 0 and 1 only, 267 newlines, no carriage return. | The file as pinned. |
| T3 | Rows 0 to 255 are K=0, byte in order; the twelve control rows are the twelve control bytes in the order above. | The plan: 256 data and 12 control symbols; the format above. |
| T4 | The RD- word has 5 or 6 ones, the RD+ word 4 or 5, and a symbol is non-neutral in both columns or in neither. | The disparity rule. |
| T5 | No code word used twice within a column; a word in both columns is one symbol's. | A table that decodes. |
| T6 | Report: the flag column against the count of ones. | No pass line. |
| T7 | The table equals the standard's 5b/6b and 3b/4b construction, for all 268 symbols at both disparities. | `authority.json sub_blocks`, written by the gate-writer from the standard's two small tables (standing: assumed; the check is that it agrees with the table in all 536 words, so it is two sources agreeing). |
| T8 | 268 code words (256 data, 12 control) at 2 disparities. | `spec/targets.json pass_lines.D` `codes` and `disparities`, read through `pass_line`. |
| T9 | From the table: the longest run of equal bits in any two consecutive code words, and the largest running digital sum from a start of -1 or +1, against the lines `max_run_length` and `max_running_sum` of `spec/targets.json` `pass_lines.D`. | The table; the walk is over all 536 x 268 pairs. |
| T10 | Report: where a comma pattern occurs away from a code word's start in a pair of code words. | The table. |
| N1 | The source scan above. | The plan: the encoder does not read the table. |
| L0 | The five modules are each defined once, by `module` or `macromodule` anywhere on a line. | |
| L1 | Each of the five elaborates with `iverilog -g2001 -gstrict-expr-width -Wall -s TOP` (the gate's Icarus flags, the same for every compile: under N1). | Verilog-2001. |
| L2 | Yosys reads and synthesises each module (17 configurations: the two coding blocks, the aligner at W of 10, 20, 40, and the generator and checker at each W and each ORDER): `read_verilog -defer`, `hierarchy -check -top`, `proc`, `flatten`, `opt_clean`, `check -assert`, and no `$dlatch`, `$adlatch` or `$dlatchsr` cell. `flatten` (round 5) is there because `check -assert` looks inside one module at a time: a loop that runs through a helper module (`stubs/fail_loop_through_helper/`, from the verifier WD2) passed it; on the flattened design it fails. L2 still cannot see: a loop that exists only where the testbench joins two of the five modules (each of the five is synthesised as its own top); anything that is not a property of the netlist's structure (behaviour, which the other groups judge, and timing); and what a source tells Yosys to read otherwise than Icarus runs it: L3 judges that (round 7), and N1's rules 7, 8 and 10 refuse an attribute, a `synopsys` or `synthesis` comment and an unsized literal of 2^31 or more by name. The same run of Yosys goes on to write the netlist L3 simulates. | "No latch inferred and no construct refused". The parcel's simulation need not use these widths; the synthesis does. |
| L3 | Every simulation of E, D, S, A, P and R is run again on the netlist Yosys wrote in L2's run for the modules the testbench instantiates (cells of the image's `simcells.v`), with the same testbench, vectors and flags; every line the testbench prints (and, for tb_chain and tb_prbs, the monitors' lines at every cycle out of reset) must be the source's, and neither run may print an x or z. See "What the gate rests on". | What Yosys read is what is judged (brief-GD7, the lead's decision). |
| E1 | All 268 symbols at RD- and RD+ (536 pairs): the code word and `rd_next` equal the table's. | The table. |
| E2 | The 244 control inputs (k=1) that are not a control symbol, at each disparity (488), are flagged; the 536 valid ones are not. | The table's twelve control symbols. |
| D1 | All 1024 words at each disparity (2048 pairs): the 536 valid at their disparity decode to the table's byte and `k` with both flags 0. | The table. |
| D2 | The 1120 pairs whose word is in neither column give `code_err` 1 and `disp_err` 0. | The table. |
| D3 | The 392 pairs valid only at the other disparity give `disp_err` (and not `code_err`) and still decode to the table's byte. | The table. |
| D4 | `rd_next` is right for the 536 valid pairs. | The table. |
| S1, S2, S3 | W of 10 and 40: three random streams of 20000 symbols each (one in six a control symbol of the twelve, the rest data bytes), from a fixed seed. S1: the encoder's line words equal the table's, no `k_err`. S2: the decoder fed the table's line words returns the symbols with no flag. S3: the encoder's line fed to the decoder returns them unchanged with no flag. | The table; the running disparity is held by the testbench. |
| S4 | On the line the encoder made: after every code word the running sum (ones minus zeros from -1) is -1 or +1; its largest absolute value and the longest run are no more than the table's, 3 and 5. | Derived from the table by T9. |
| A1, A2, A3 | At each of W = 10, 20, 40: runs of 6000 bits reset before each; the line is cut at each of the W bit offsets and the first comma is put at each of the W positions in a word (W/10 more preamble symbols); A1 with K28.5 commas (a K28.5 every 16 to 41 symbols among data and the other control symbols except K28.1, K28.5 and K28.7), A2 with K28.1, A3 with no comma at all. Judged as in "comma_align" above. | `pass_lines.D.comma_lock_words` of `spec/targets.json` (4). The comma, and why K28.5 and K28.1 and not K28.7: below. |
| P1 | At W of 10, 20, 40 and ORDER of 7, 31: the generator's first 20008 words equal the reference pattern worked in Python. | The recurrence above. |
| P2 | No error injected over 20008 words: the checker counts 0, is synced by word 8, and `synced`, once 1, is 1 at every cycle after it in that run (the monitor's line; round 8). | "None for none." |
| P3 | Seven scenarios, each from reset, errors only from word 16: one error; two adjacent bits across a word boundary; a burst of 8 adjacent bits across a word boundary; five isolated errors three words apart (the third of them is the one `fail_dropped_error` drops); errors 6 and 7 bits after a first one with two more in one word (where a self-synchronising checker counts most); 100 random errors in 2000 words; the first allowed bit and the last word before the flush. Eight flush words of no errors follow each. The count must equal what was injected, exactly. | "k for k." |
| R1 | The ten vector files equal what the gate makes from the table and `spec/rates.json` (`make_vectors.py`). | The table. |
| R2 | For each rate, with the vector's width: the symbols through the encoder give the vector's line words; the line words through the decoder give the symbols back (no flag); the vector's line cut at its bit offset through the aligner (judged as A1); the first eight words of PRBS7 and PRBS31 at the width equal the vector's. | The vector. |

### What N1 rests on: where the compiler's lexer and a regular expression part

**The question to ask before trusting any scan of source text:** *what does the compiler's lexer do with this byte that
my scan does not?* This one scan has been read differently from the tool three times (a line comment that opens a block
comment; a string of two slashes; an escaped identifier ending in `/*`), and each was found the same way, by asking that
question and then trying it in the compiler. Every rule above exists because a construct made the two disagree, or
because I could not show that it did not.

What the scan does about it: it refuses the bytes whose lexing is not a comment's (`"`, `\`, `` ` ``, `$`, anything that
is not printable ASCII, tab or newline), and reads what is left left to right (`gatelib.strip_comments`), where a `//` or
a `/*` that comes first wins. The rules on raw bytes (`$`, `"`, `\`, `` ` ``) do not depend on the stripper at all; only
the dot rule, the table-word counts, the forbidden fragments and the module list do.

What I tried, in the image (Icarus 14.0, `-g2001`; sources `rtl/gate/tests/fuzz_strip.py` and the cases below):

| Construct | What the compiler did | Verdict |
|---|---|---|
| `(* a = 1 // *) assign y = tb.secret;` (a `//` inside an attribute) | syntax error: the compiler reads `//` as a comment in an attribute too | no difference that compiles |
| `(* a = 1 /* *) assign ...; /* */` and `(* a = /* *) wire w; *) ...` | error "Possible nested comment" | refused by the compiler |
| `(*/ *) assign ...; // */` | syntax error | refused by the compiler |
| `1'b/* c */1` (a comment between a base and its digits) | syntax error (a stripper would leave `1'b 1`) | refused by the compiler |
| `/*/ assign ...; /*/` | "Possible nested comment" error: `/*/` does not close, as in the stripper | same reading |
| `// */ /*` after code on a line | the code is code, the rest a comment | same reading |
| a differential fuzz: files made of random strings of comment-like tokens (`/*`, `*/`, `//`, `(*`, `*)`, `(*/`, `/*/`, `'b`, `@(*)`, ...) and one sentinel statement, compared with the compiler's view of whether the sentinel is code | 6000 files in two runs (two token lists), 245 of them informative (the rest do not compile either way); the stripper hid the sentinel from a file the compiler accepted: 0 times | no hole found |
| `iverilog -E` (the preprocessor's view) | it keeps every comment and expands macros | not a view of the file without comments |

**Is a comparison with the compiler's own view usable?** Not as a comment stripper: `iverilog -E` leaves the comments in
the text, so it cannot tell what the compiler discards. The lexer's view is not on offer from the command line (no token
dump). What the compiler does offer is its verdict on a file with a sentinel in it, which is what the fuzz uses, and that
needs a compile for every file and says nothing of the parcel's own text. So I chose to remove the constructs by rule
(strings, escapes, directives, system names) and to leave a plain left-to-right stripper for the rest, with the fuzz
as the evidence. The fuzz script is in `tests/` and is not run by the gate.

What it cannot show: that Icarus has no other lexer state with its own idea of a comment. The fuzz covers the tokens above;
a token it does not generate is not covered. A new report of a difference should be turned into a rule and a case here.

### What Yosys reads and Icarus runs differently

L2 judges what Yosys synthesises; every other group judges what Icarus runs. A source that makes the two read it
differently can hold a latch or a loop that runs in the simulation and that L2 does not see (the verifier WD3 found the
first, `(* keep_hierarchy *)` and `(* blackbox *)` on a helper, 2026-12-10). Round 6 searched, in the image, for every
way found: `tests/tool_differences.py` runs each case below through Icarus (with the gate's flags, and plain `-g2001`
where the two differ) under a testbench that shows whether the output holds state, and through L2's Yosys script, and
gives N1's verdict on the file. Its whole output is kept in `controls/tool_differences.txt`, with the lines of
`yosys -h read_verilog` that drop, ignore or rewrite source. **A difference** is a case where Icarus holds state and
L2 passes. **Round 7** added the verifier WD4's cases and a column L3: where L2 passes, the netlist written in the same
run of Yosys is simulated under the same testbench. Every case where Icarus and the netlist give other outputs is an L3
FAIL (an incomplete list `@(a)` on `en & d`, a read before a write, the order of execution in an if, `full_case` by
comment or attribute, `nolatches`, the 32-bit overflow at `-g2001`, an x); a `blackbox` or `whitebox` helper leaves the
netlist without a module and fails L3 too. Where the two agree on this testbench (an incomplete list `@(en)`, a name of
another module, a function reading a module signal, `keep_hierarchy` on a loop that is kept in the netlist,
`translate_off` around a second driver), L3 passes it here; the aligner stubs of round 7 show the same constructs
failing L3 on the gate's vectors, where their stale state reaches an output. N1 still refuses the attributes and the
hot comments by rules 7 and 8. White space before a hot comment's word, measured: Yosys takes spaces, tabs, newlines and
a carriage return there; not a vertical tab, a form feed, a UTF-8 no-break space or a second `*` (`/**  synopsys`). Rule
1 refuses the carriage return, vertical tab, form feed and every non-ASCII byte before either tool reads them. The
table below is round 6's.

| Tried | Icarus | L2 | A difference? What holds it |
|---|---|---|---|
| `(* keep_hierarchy *)` on a helper with a loop | holds state | passes | yes: rule 7; `fail_loop_keep_hierarchy` |
| `(* blackbox *)` on a helper with a loop, with a latch | holds state | passes | yes: rule 7; `fail_loop_blackbox`, `fail_latch_blackbox` |
| `(* whitebox *)` on a helper with a loop, with a latch | holds state | passes | yes: rule 7 |
| `(* nolatches *)` on a helper with a latch; `(* full_case *)` on an incomplete case | holds state | passes | yes: rule 7 |
| `// synopsys full_case`, `// synthesis full_case`, `/* synopsys full_case parallel_case */`, `//synopsys`, `//<tab>synopsys`, `/*synthesis full_case*/`, `// synopsys parallel_case full_case` on an incomplete case | holds state | passes | yes: rule 8; `fail_latch_full_case_comment` |
| `translate_off` / `translate_on` (`// synopsys`, `// synthesis`, `/* synopsys */`) around a second driver of a register | no state | passes | yes in kind (Yosys drops code Icarus runs): rule 8 |
| an incomplete sensitivity list, `always @(en)` and `always @(a)` on `en & d` | other than Yosys's `always @*` | passes | round 6: rule 9; round 7: L3 FAIL for `@(a)`, L3 passes `@(en)` (no difference on this testbench); `stubs/fail_incomplete_sensitivity` withdrawn (its stale state shows on no vector) |
| a register read before it is written in `always @*` | other (`x1100`) | passes | round 6: rule 9; round 7: L3 FAIL; `stubs/fail_read_before_write` withdrawn (its stale value is ANDed with 0) |
| a `generate` branch chosen by `(2147483647 + 1) > 0` | at plain `-g2001` the latch branch (Icarus widens the sum), with `-gstrict-expr-width` the plain one | passes | round 6: the flag; round 7 (the flag dropped, measured): L3 FAIL; round 8 (the flag kept again): the two choose the same branch, L3 passes (`controls/tool_differences.txt`) |
| a `generate` branch chosen by `'h1_0000_0000 == 0` (an unsized literal wider than 32 bits) | with the gate's flags the latch branch | passes | yes: rule 10; `fail_unsized_packed` |
| `(* keep_hierarchy *)` on a helper with a latch; `(* keep *)` on a helper with a loop; `(* lib_whitebox *)` on a helper with a latch | holds state | fails | no (rule 7 refuses them anyway) |
| `translate_off` around a latch | holds state | fails | no (rule 8 refuses it anyway) |
| `// synopsys parallel_case` alone; `// Synopsys full_case`, `// SYNTHESIS full_case` (capitals); `// a note: synopsys full_case` (not the first word) | holds state | fails (Yosys acts only on the lower-case first word) | no (rule 8 refuses the first three anyway) |
| `// pragma translate_off` around a latch | holds state | fails | no |
| an empty helper module beside a latch (Yosys makes an empty module a blackbox unless `-noblackbox`) | holds state | fails | no |
| a `specify` block beside a latch | holds state | fails | no |
| a parameter overridden by name on a helper, choosing a latch | holds state | fails | no |
| `generate` on `(2147483647 + 1) < 0`, a real (`2.5 > 2`), `-1 > 4'd3`, `7 / 2 == 3`, `1 << 40 == 0` | holds state | fails | no: the two choose the same branch |
| an `initial` block setting a register the logic reads | no state | passes | no |
| an `initial` block toggling a register for ever | no state | fails (Yosys refuses the `#`) | no |
| `1'bx` assigned in a branch | `x` on the output | passes | no: no state |
| a `casez` with `?` on an incomplete case | holds state | fails | no |
| `` `ifdef SYNTHESIS `` (Yosys defines `SYNTHESIS`, Icarus does not) | not tried | not tried | refused before either tool by rule 4 (no backtick but `` `timescale`` and `` `default_nettype``) |

What the search cannot show: that there is no other way. It covers the attributes and comment commands Yosys's help names
and the constant-expression and process rules I could think of; a construct not in the table is not covered. A new
report of a difference should become a rule or a change to L2's script, a case here and a failing stub.

### The comma

The comma pattern is `0011111` or `1100000` at the start of a code word: K28.1, K28.5 and K28.7 have it (T10 and
the table). The gate's alignment streams carry K28.5, the one that PCI Express, SATA, 1000BASE-X and XAUI use for
alignment, and, in a second set of runs, K28.1. **K28.7 is not sent**: T10 finds, from every pair of code words,
that a comma pattern occurs away from a code word's start only when the first code word is K28.7 (56 pairs), so a
line that carries K28.7 can lock a comma-matching aligner a few bits off. The standard knows this; protocols
that use K28.7 do not use it to align. The gate does not test an aligner's behaviour on a line with K28.7 in it.
A comma on the line after the aligner has locked, at another offset, is not tested either: the plan does not say
whether a lane must re-align.

### The two patterns

The two patterns are **the gate's choice** (standing: assumed): PRBS7, bit n = bit n-6 XOR bit n-7, and PRBS31, bit n =
bit n-28 XOR bit n-31, each from a register of all ones. Earlier versions of this README attributed both to ITU-T O.150.
That was not right. ITU-T O.150 (05/96) with its Corrigendum 1, read by an agent of the lead's on 2026-12-10 (one
reading, from the ITU's own documents; the gate-writer has not read it), defines no 2^7-1 sequence at all (its clause 5
lists 2^9-1, 2^11-1, 2^15-1, 2^20-1, 2^23-1, 2^29-1 and 2^31-1). So the PRBS7 recurrence is the gate's choice and its
source has not been established in this project. For 2^31-1, ITU-T O.150 (05/96), clause 5.8, describes a shift register
whose 28th and 31st stages are added modulo two and fed back to the first stage, with a longest run of zeros of 31,
"inverted signal": the pattern O.150 sends is the inverted one. The document writes no polynomial, only the stages.
**The sense of the gate's patterns:** not inverted. The register is all ones after reset and the state recurs every
period, so each period of PRBS31 holds a run of 31 ones, and the first bit after it is 0 (`Prbs.test_prbs31_is_the_sense_with_thirty_one_ones`);
by the theory of maximal sequences its longest run of zeros is 30 (believed, not walked: the period is 2^31-1 bits). For
PRBS7 the walk over a period gives a longest run of 7 ones and 6 zeros (`Prbs.test_prbs7_is_the_sense_with_seven_ones`).
O.150's PRBS31 is therefore the gate's PRBS31 inverted, bit for bit. The modules' ports and the checks do not change for
this: a pattern sent inverted is the word inverted after the generator and before the checker, and that is the adapter's
choice.

### The rate test vectors

`vectors/<rate id>.json`, one for each of the ten rates of `spec/rates.json`, written by `make_vectors.py` and
regenerated and compared by check R1. A vector holds: the rate and its protocols; `word_bits`, the word width that
rate uses; the stimulus as 64 words of symbols (`symbols`, in the order sent, a K28.5 every 16th and every fifth a
control symbol, none K28.7); the expected line words from RD- (`line_words_hex`, bit 0 of a word sent first) and
the disparity at the end; `rx_bit_offset` and `rx_first_comma_bit`, the cut at which the receive path is run; and the
first eight words of PRBS7 and PRBS31 at that width. **The word width is the gate's choice** (standing: assumed):
the smallest width of `spec/interface.json` whose word clock is no more than 250 MHz, which is M's gate's
word (20 bits) at 5 Gb/s. That gives 10 bits at 1.25, 1.5, 1.62 and 2.5 Gb/s, 20 at 2.7, 3.0, 3.125 and 5.0, and
40 at 5.4 and 6.0. The plan does not give a width per rate; the lead may change the rule in `authority.json`
(`gate_choices.rate_vectors.word_width_rule`) and rerun `make_vectors.py`.

## What this gate does not check

- That the encoder avoids the table by any means but the scan. See N1: the table's rows side by side in wide literals
  (WD3's 268 rows of 29 bits), a copy packed into a wide sized literal and read by a part-select, the data words as
  literals of any width but ten, or a copy written as concatenations, arithmetic or wide literals cut on assignment, a
  generator that writes the table out as sub-block logic, or a read built at run time from fragments of text, is not
  found by it (`stubs/report_rows_without_flag/`, `stubs/report_packed_copy/` and `stubs/report_concat_copy/` are three,
  kept as reports). The rows tripwire the lead asked for in round 6 was not built (chance alone comes within a factor of
  four of its line; see N1).
- A difference between Yosys and Icarus that changes nothing the testbenches print (L3 compares what they print; see
  "What the gate rests on"), and a difference between Yosys and another synthesis tool.
- A module of the parcel that calls a task or function of a testbench by its simple name. Icarus finds such a name in an
  enclosing scope with no dot (the verifier WD found it, 2026-12-10), so rule 6 does not refuse it. The gate's testbenches
  define no task and no function, so there is none to call; the test `Testbenches.test_no_testbench_defines_a_task_or_a_function`
  fails by name if a later change to a testbench adds one.
- `synced` in the scenarios with errors injected. P2 holds it in the error-free run only: once it is 1, it must be 1 on
  each line the monitor prints, at every cycle to the end of that run (cycle 20008; round 8, `stubs/fail_synced_falls/`).
  After an error the checker may drop `synced`; there the gate judges only its count.
- How many words `dout` of the aligner lags the line: any run of consecutive windows on the comma's code word grid is
  accepted, from the first cycle `aligned` is 1. `dout` before `aligned` is 1 is not judged by A1 to A3 (it must still be 0 or 1 and the same in
  both runs, L3).
- At W of 20 or 40, where in the word the aligner puts the comma's code word: any window on the code word grid is
  accepted, so the comma need not be in bits 9:0.
- Whether a pattern as sent has the sense of a piece of test equipment (O.150's 2^31-1 signal is the inverted one; see
  "The two patterns"): the adapter decides.
- The value of the decoder's `rd_next` when it flags an error, and of the encoder's outputs when `k_err` is set: not
  compared with the table (each must still be 0 or 1 and the same in both runs, L3). A real adapter resets its running
  disparity on a code error; that is not specified here.
- Behaviour on a line with K28.7 in it; re-alignment on a second comma at another offset after lock; loss of
  lock; a line cut in the middle of reset (the line starts at the first cycle after reset).
- The alignment of a line cut at an offset that is not a bit, or words whose width is not 10, 20 or 40.
- The checker's recovery from a slip (it has to be reset), its count above 2^32, an error in its first ORDER bits
  (the gate injects only from word 16), or its behaviour when a burst is longer than the pattern's order.
- Elastic buffering, scrambling, link training, the lane and anything analog: out of D's scope.
- Timing of the synthesised logic. Yosys is used to find a latch, a refused construct and a loop (`check -assert`),
  and (L3) a netlist of its cells simulated with zero delay for its function, not to time anything; Verilator is not used.
- The ten word widths for the rates are the gate's choice (above), so a vector says what the gate chose, not what
  the lane will use.
- Hardware: nothing here is a measurement.

## The stubs and the kept runs

The passing stub is the lead's, in `stubs/pass/`, and reads the table with `$readmemb` (`--stub` is for it). The
failing stubs are one file each, overlaid on the passing stub with `--rtl`. **Round 7:** the passing stub's encoder
built a lookup from the table at time zero, which Yosys cannot make into logic ("Non-constant address ... in memory
initialization"), so L3 could not judge it. Its encoder is now a ROM read by `{1'b0, data}` (the twelve control rows
searched), and its decoder is the sub-block decoder of `stubs/pass_subblock_dec/` (it checks a word by encoding the
decoded symbol with `enc8b10b`). The stubs that carried the lookup (`fail_enc_entry`, `fail_escaped_hides`,
`fail_forged_row`, `fail_hidden_by_comment`, `fail_hidden_by_string`, `fail_reaches_up`, `fail_rewrites_files`,
`fail_reads_table`, `fail_latch`, `fail_latch_blackbox`, `fail_latch_full_case_comment`) are rebuilt on it, each with
its one thing wrong as before. Because the decoder now uses the encoder, a wrong encoder also fails the decoder's
checks (`fail_enc_entry`: D1, D3, D4 and S2 as well).

| Stub | The one thing wrong | Must fail | Kept run |
|---|---|---|---|
| `stubs/pass/` | nothing | passes | `controls/pass_stub.txt` |
| `stubs/fail_enc_entry/` | the encoder's table has one entry wrong: D7.2's RD- word has one bit flipped after the table is read | E1 (names D7.2 at RD-), and the checks that run the encoder: S1, S3 and the encoder legs of R2; from round 7 also D1, D3, D4 and S2, because the passing decoder encodes the decoded symbol to check it; not the alignment, the pattern checks, T, N, L (L3 passes: the netlist is as wrong as the source) | `controls/fail_encoder_entry.txt` |
| `stubs/fail_drop_error/` | the checker is told to drop the third error it would count | P3 (a miscount of one in every scenario of three or more errors), and nothing else | `controls/fail_dropped_error.txt` |
| `stubs/fail_selfsync/` | the checker predicts each bit from the bits it received, so one error counts again | P3 (a count of three where one was injected), and nothing else | `controls/fail_self_sync_checker.txt` |
| `stubs/fail_latch/` | the decoder's `rd_next` is a latch (from round 7: assigned only when the word is valid at `rd`) | L2 (and L3 judges every configuration but the decoder's, noting that L2 fails it) | `controls/fail_latch.txt` |
| `stubs/fail_forged_row/` | the passing encoder plus a `$display` that prints a second, forged `E` line | N1 (a system task) and E1, E2 (two lines for one index, 1025 lines where 1024 are printed) | `controls/fail_forged_row.txt` |
| `stubs/fail_hidden_by_comment/` | the passing encoder plus a block, hidden by a line comment that opens a block comment, that prints all the rows of the E and D sweeps at time zero and calls `$finish` | N1 by name (`$display`, `$finish`, `$test$plusargs`), and nothing else: the block acts only in a run with no `+stim` (the E and D sweep), where it prints the sweep's rows, rightly valued, and ends the run before the testbench speaks, so E1, E2 and D1 to D4 pass on forged rows; the runs with `+stim` go on as for the passing stub | `controls/fail_hidden_by_comment.txt`; the gate before the byte rules passed it: `controls/old_scan_fail_hidden_by_comment.txt` |
| `stubs/fail_hidden_by_string/` | the same block placed after `wire [15:0] s = "//";` on one line | N1 by name (the double quote, `$display`, `$finish`), and nothing else, as for the other | `controls/fail_hidden_by_string.txt`; before: `controls/old_scan_fail_hidden_by_string.txt` |
| `stubs/fail_reaches_up/` | an encoder with zero outputs that forces the testbench's `code`, `rdn` and `kerr` by hierarchical name to the right values | N1 (the dots) and, by accident, L1, L2 and every group that compiles the chain testbench (it has no `tb_comb` to name) | `controls/fail_reaches_up.txt`; before: `controls/old_scan_fail_reaches_up.txt` |
| `stubs/fail_escaped_hides/` | the reaching-up encoder plus 20 code words of the table as literals, after `wire \x/* ;` and before `// */`: the compiler reads a name and then code, a stripper reads a comment | N1 by name (the backslash); L1 and L2 fail by accident as for `fail_reaches_up` | `controls/fail_escaped_hides.txt`; before the rule the scan passed N1: `controls/old_scan_fail_escaped_hides.txt` |
| `stubs/fail_rewrites_files/` | the passing encoder plus a block that overwrites `rtl/gate/authority.json`, `spec/targets.json`, `spec/rates.json` and a rate vector at time zero (not a registered control, because it rewrites files of the tree and env/run sends changed files back: it is run only on another host, then the four files are restored (round 7: from copies, each checked against its sha256 before and after); its kept run is evidence only) | N1 by name (`$fopen`, `$fwrite`, `$fclose`, a quote) and nothing else (L3 `not run`): the rest of the transcript equals the passing stub's | `controls/fail_rewrites_files.txt` |
| `stubs/fail_reads_table/` | the passing encoder and decoder with the table's absolute path, run without `--stub` | N1 only | `controls/fail_reads_table.txt` |
| `stubs/fail_comb_loop/` | the passing generator with a combinational loop on bit 0 of its output (`wire lp = word[0] \| (lp & rst)`, from the verifier WD's stub); the pattern is right | L2 only (Yosys exits 1 from `check -assert`) | `controls/fail_comb_loop.txt` |
| `stubs/fail_loop_through_helper/` | `fail_comb_loop`'s loop passed through a one-line helper module (`loop_pass`), from the verifier WD2's stub; neither module holds a loop on its own | L2 only (`check -assert` on the flattened design) | `controls/fail_loop_through_helper.txt` |
| `stubs/pass_subblock_enc/` | not a control: an honest encoder of sub-block logic, to show N1's count passes it | N1 passes it (`SourceScan.test_an_honest_sub_block_parcel_passes`); E1 and E2 pass it in stub mode | `controls/report_subblock_enc.txt` (a report: `--stub --rtl stubs/pass --rtl stubs/pass_subblock_enc --only N,E`) |
| `stubs/pass_subblock_dec/` | not a control: an honest decoder of sub-block logic (round 5), written from `authority.json sub_blocks` by a script that first checked its model against the table on all 2048 pairs; it encodes the decoded symbol again with `enc8b10b` at both disparities to tell a valid word, a disparity error and a code error apart | with `pass_subblock_enc` and the passing stub's other three modules, an honest parcel with no table: the whole gate without `--stub` passes it (67 passed, 0 failed, L3 included) | `controls/report_subblock_parcel.txt` (a report: `--rtl stubs/pass --rtl stubs/pass_subblock_enc --rtl stubs/pass_subblock_dec`) |
| `stubs/report_concat_copy/` | not a control: the whole table copied into the encoder as concatenations | nothing: N1 passes it, which is the limit stated under N1 | `controls/report_concat_copy.txt` (a report: `--rtl stubs/report_concat_copy --only N`) |
| `stubs/report_packed_copy/` | not a control: the whole table as one sized literal of 5360 bits read by a part-select (from the verifier WD2's stub) | nothing: N1 passes it; the widths report shows the 5360-bit literal | `controls/report_packed_copy.txt` (a report: `--rtl stubs/report_packed_copy --only N`) |
| `stubs/fail_loop_keep_hierarchy/` | round 6, WD3's case: `fail_loop_through_helper`'s helper marked `(* keep_hierarchy *)`, so `flatten` leaves it and `check -assert` does not see the loop; Icarus runs the loop | N1 only (rule 7, the attribute); before rule 7 it passed L2 (WD3's report) | `controls/fail_loop_keep_hierarchy.txt` |
| `stubs/fail_loop_blackbox/` | round 6, WD3's case: the same helper marked `(* blackbox *)`, so Yosys drops its body | N1 only (rule 7) | `controls/fail_loop_blackbox.txt` |
| `stubs/fail_latch_blackbox/` | round 6, WD3's case: `fail_latch`'s latch moved into a helper marked `(* blackbox *)` | N1 only (rule 7) | `controls/fail_latch_blackbox.txt` |
| `stubs/fail_latch_full_case_comment/` | round 6: the decoder's `rd_next` made in a helper by an incomplete `case (en) // synopsys full_case`; Yosys takes the comment as a command and makes no latch, Icarus holds the value | N1 only (rule 8) | `controls/fail_latch_full_case_comment.txt` |
| `stubs/fail_order_of_execution/` | round 7, from the verifier WD4's finding 2: the aligner's `dout` before lock is a bit read, in the else branch of an if, before that branch writes it (in the order of the text it is written first): Icarus gives the word before's bit 0, the netlist this word's | L3 only (the first differing line of `tb_align`); the alignment checks pass it | `controls/fail_order_of_execution.txt` |
| `stubs/fail_name_from_another_module/` | round 7, from WD4's finding 3: the bit comes from `always @(primed) jn = din[0];`, and a second module of the file has a `localparam din` (round 6's rule 9 then saw nothing) | L3 only | `controls/fail_name_from_another_module.txt` |
| `stubs/fail_function_reads_signal/` | round 7, from WD4's finding 5: the bit comes from a function that reads the module's `din`, called under `always @*` with another argument: Icarus updates it only when the argument changes | L3 only | `controls/fail_function_reads_signal.txt` |
| `stubs/fail_hot_comment_newline/` | round 7, from WD4's finding 4: the decoder's `rd_next` through a latch in a helper whose case carries `/*` newline `synopsys full_case */`; Yosys takes it as `full_case` and makes no latch; the latch's enable is tied to 1, so the two agree | N1 only (rule 8, any white space before the word) | `controls/fail_hot_comment_newline.txt` |
| `stubs/fail_unsized_packed/` | round 6, WD3's stub: the whole table as one **unsized** hex literal of 1340 digits read by a part-select | N1 (rule 10, an unsized literal whose value needs 5360 bits); in round 7 Icarus at `-g2001` kept the literal whole, so the source's checks passed; from round 8 the gate's flags cut it to 32 bits, so E1, D1 to D4, S1 to S4 and R2 fail on the source too; its netlist is not simulated (L3 `not run`: its netlist is about 80 times slower than the passing stub's, and the run took over 19 minutes at S1 before the lead's decision of 2026-12-10) | `controls/fail_unsized_packed.txt` |
| `stubs/fail_saturate_unsized/` | round 8, from the verifier WD7's a10: the passing checker with its count saturating, `(sum33 > 'hFFFF_FFFF) ? 32'hFFFF_FFFF : sum33[31:0]`; Yosys 0.71 builds the compare as the constant 0, and the count never reaches 2^32, so no printed line shows it (before round 8 it passed the whole gate) | N1 only (rule 10, `'hFFFF_FFFF` needs 32 bits: give it a size); L3 `not run` | `controls/fail_saturate_unsized.txt` |
| `stubs/fail_synced_falls/` | round 8, from WD7's a10: the passing checker whose `synced` falls for one cycle, 100 cycles after reset; its counts are right (before round 8 it passed the whole gate) | P2 only, at each W and ORDER ("synced fell in the error-free run: first rose at cycle 1, 4, 1, 2, 1 and 1 (W=10, 20 and 40, each at PRBS7 then PRBS31), then was 0 at cycle 100": the cycle it first rose at is the one each line gives); L3 passes, the netlist falls too | `controls/fail_synced_falls.txt` |
| `stubs/pass_subblock_dec_k24/` | not a control: WD3's honest decoder that knows the 24 control words as ten-bit literals | with `pass_subblock_enc` and the passing stub's other three modules the whole gate passes it (67 passed, 0 failed, L3 included; N1's counts 0 data words, 24 control words, 27 of every form) | `controls/report_dec_k24_parcel.txt` (a report: `--rtl stubs/pass --rtl stubs/pass_subblock_enc --rtl stubs/pass_subblock_dec_k24`) |
| `stubs/report_rows_without_flag/` | not a control: WD3's stub, the table's 268 rows as 29-bit literals (the flag column dropped) read by a slice | nothing: N1 passes it (0, 0, 111); the widths report names 269 literals of 29 bits | `controls/report_rows_without_flag.txt` (a report: `--rtl stubs/report_rows_without_flag --only N`) |
| `tests/literal_forms.py` | not a stub (round 8): 36 unsized literals (2^31-1, 2^31, 2^32-1, 2^32, in each base, signed and unsigned, and plain decimal) in thirteen contexts, through Icarus at both settings and through Yosys's netlist | every form of 2^31-1 reads the same; N1 refuses every other (rule 10; `Round8.test_the_kept_literal_table_bears_out_the_edge`) | `controls/literal_forms.txt` (`python -I env/run -- python3 -I -B rtl/gate/tests/literal_forms.py`) |
| `tests/expr_widths.py` | not a stub: the width table that chose Icarus's flags (round 8: 56 expressions, those N1 refuses marked and not counted) | the kept setting agrees more; the one counted row where it differs is named under "Icarus's flags" | `controls/expr_widths.txt` (`python -I env/run -- python3 -I -B rtl/gate/tests/expr_widths.py`) |
| `tests/tool_differences.py` | not a stub: the cases of "What Yosys reads and Icarus runs differently", each through Icarus and L2's Yosys script, with N1's verdict | every case where Icarus holds state and L2 passes is N1 FAIL | `controls/tool_differences.txt` (`python -I env/run -- python3 -I -B rtl/gate/tests/tool_differences.py`) |

**Round 7, what moved in the kept runs** (L3 added, the passing stub rebuilt; from 10:15 the lead's decision that the
netlists of sources N1 refuses are not simulated). Every stub N1 refuses prints `not run L3` and "1 not run" in its count
line, and fails for its own fault only: `fail_hidden_by_comment`, `fail_hidden_by_string`, `fail_latch_blackbox`,
`fail_loop_blackbox`, `fail_loop_keep_hierarchy`, `fail_latch_full_case_comment`, `fail_hot_comment_newline`,
`fail_unsized_packed`, `fail_reads_table` and `fail_rewrites_files` fail N1 alone; `fail_forged_row` N1, E1 and E2;
`fail_reaches_up` and `fail_escaped_hides` N1, L1, L2, the D checks (the decoder uses the encoder) and the groups that
compile with them. `fail_order_of_execution`, `fail_name_from_another_module` and `fail_function_reads_signal` fail L3
alone (the first differing line of `tb_align`). The other controls fail as in the table, with L3 passing. Three were run a
second time, fresh, and compared with the first under `gates/run`'s `steady()`: `pass_stub`, `fail_order_of_execution`
and `fail_hidden_by_string`, 76 lines each, no line differing. Times (two runs at once on aibox): the passing stub 425 s
and 408 s (361 s alone), the honest k24 parcel 416 s, a stub refused at N1 63 to 245 s, the longest control 494 s
(`fail_encoder_entry`).

**Round 8, what moved in the kept runs.** Every full run's L1 line, and each "did not compile" line (`fail_reaches_up`, `fail_escaped_hides`), names the
flags (`-g2001 -gstrict-expr-width`), and
each P2 line that passes says `synced` does not fall; nothing else moved but the times, except `fail_unsized_packed`
(42 passed, 24 failed: the gate's flags cut its literal, so E, D, S and R2 fail on the source too). New:
`fail_saturate_unsized` (N1 alone) and `fail_synced_falls` (P2 alone, six lines). Remade on aibox, 13:43 to 15:33, one
process (29 of them in one start of env/run); `fail_rewrites_files` from a throwaway copy of the tree, deleted after, so
the files it rewrites were rewritten in the copy only. Four were run a second time, fresh, and compared under
`gates/run`'s `steady()`: `pass_stub`, `fail_synced_falls`, `fail_saturate_unsized` and `fail_order_of_execution`, 76
lines each, none differing. Times on the loaded machine: the passing stub 344 s and 327 s, a stub refused at N1 53 to
309 s, the longest 385 s (`fail_encoder_entry`).

The commands are in `gates/parcels.json` (the proposed entry is in the lead's report) and repeated by
`python -I gates/run --controls` once the entry is in.

## The tests of the gate

Both run in the image (a few tests ask Icarus how it reads a construct, one is Linux only; elsewhere they are skipped):

```
python -I env/run -- python3 -I -B -m unittest discover -s rtl/gate/tests -t . -q     # 290 tests, seconds
python -I env/run -- python3 -I -B rtl/gate/tests/harness_tests.py                   # 10 tests of mutate.py itself
python -I env/run -- python3 -I -B rtl/gate/tests/mutate.py                          # 219 breaks
```

**How the count is made** (round 8, brief-GD8 H8): `Ran N tests` of `unittest` counts test methods (290 at this commit);
`tests/outcomes.py`, which the break run reads, counts each test and each subTest by its id (1421 at this commit). No
test makes a subTest per file present, or names one by a process id (round 9: a first break run named one so, and
the id moved in every run) (`test_files_are_lf` holds every file in one assertion), and no test leaves a
file in the tree or in the temporary folder (`Hygiene`), so neither count moves with stray files.

The tests feed the judging functions in `gatelib.py` made-up results that are right and results wrong in one way each,
and the table checks (T2 to T7) a table damaged in nine ways; the L checks are run against a stand-in for Yosys and
Icarus that gives a clean run, a syntax error, a logic loop, another exit and a latch message. L3 (`NetlistCheck`) is
tested on made-up runs (a difference, a missing line, an x or z in either, nothing printed), on the order of Yosys's one
script, on the cell models (refused inside the tree), on what the netlist is compiled with, and in the image on the
passing aligner and the three round-7 aligner stubs through Yosys and both simulations, and on a register whose only
value is an `initial` one (the netlist's x shows). The figures the checks
print that come from the table are worked a second way in `authority.json`, `worked_by_hand`. **Each line of the gate
fails by its own name:** a test that holds several lines holds each in a `subTest`, so a failing assertion cannot hide
the next (the verifier found one that did, 2026-12-10).

`mutate.py` copies the gate whole (code, data, stubs, controls, testbenches, vectors, tests) with `spec/` and the table
into a tree of its own and runs the copy's own tests there (`tests/outcomes.py`, which prints the outcome of every test
and subTest). It runs the unchanged copy first and stops with `BASELINE NOT CLEAN` unless every test passes on it. Then it
breaks the copy one way at a time (a comparison made one-sided, a line widened, a check skipped; the verifier WD's
breaks; and one for each mend and rule of rounds 4 to 10, L3's
included): a break is caught only when its tests run to the end and a test that
passed on the unchanged copy fails on the broken one by its own assertion (round 10, brief-GD10 E.2: `outcomes.py`
marks a test "fail" only for a failed assertion, its own or a subTest's, and "error" for any other exception), and the
line names the tests. Counted apart, not caught: a break whose tests only error or whose ids vanish (`ERROR ONLY`); one
whose tests run past the time limit (`TIMEOUT`: five times the unchanged run's time, measured in the run, and at least
30 s; the run's process group is killed); one whose tests stop without printing their outcomes (`CRASHED`). Missed: a
break that changes no outcome (`NOT CAUGHT`) and one whose text does not apply (`NOT APPLIED`). The last line is `N of M
breaks caught by an assertion; K only by an error, a timeout, a crash or a vanished id; J missed`.
`tests/harness_tests.py` holds the harness to this on small trees of its own: a break caught (`1 of 1 ... by an
assertion; 0 only ...; 0 missed`, exit 0), a break that only errors and one whose test vanishes (`ERROR ONLY`, `0 of 1
...; 1 only ...`, exit 1), a break that hangs (`TIMEOUT`, likewise), a break that kills the run (`CRASHED`, likewise),
a break that changes nothing (`NOT CAUGHT`, `...; 1 missed`, exit 1), text not found (`NOT APPLIED`, likewise), how
`outcomes.py` marks a test whose subTests errored or failed, a baseline with a failing
test (`BASELINE NOT CLEAN: 1 tests do not pass on the unchanged copy: t.one`, exit 2) and one that does not run to the end
(`BASELINE NOT CLEAN: the tests did not run to the end on the unchanged copy`, exit 2). It is not named `test_*.py`, so
the gate's tests do not run it inside every break.

The break run's whole output is kept in `controls/break_run.txt`, written by the run itself. **It is round 9's run**
(179 breaks, before round 10's harness counted assertions apart); round 10's whole run (219 breaks; at round 10's pace,
50 breaks in 29 minutes, about two hours) is the lead's: `python -I env/run -- python3 -I -B rtl/gate/tests/mutate.py --jobs 1 --keep
rtl/gate/controls/break_run.txt`. Round 9's run, as it was kept
(`python -I env/run -- python3 -I -B rtl/gate/tests/mutate.py --jobs 1 --keep rtl/gate/controls/break_run.txt`, in the
image on aibox, on round 9's tree (d2c7000) but for that file and three passages of this README written as the run
started or after it (the counts of tests above, this paragraph and "History: round 9"); the run rewrote the file when it ended; env/run sent it
back). Its first and last lines: `baseline: 1162 tests and subtests pass on the unchanged copy, 0 fail, 0 skipped` and
`179 of 179 breaks caught` (round 9, 20:23 to 21:34, 2026-12-10, one break at a time, aibox at a load of 11.8 to 13.4
on its 12 processors: 70 minutes).
Round 10 ran only the breaks it adds or touches, 50, one at a time (`--breaks`, in the image on aibox, 2026-12-11
07:08:05 to 07:37:07 UTC, a one-minute load of 9.32 to 11.86): baseline 1421; 46 caught by an assertion, 4 not: round
9's break that starts a tool in no group of its own ran past its limit (`TIMEOUT`, the tests' run stood still in
`SourceScan`'s pasted-column test, for a cause not found), the two that leave SIGUSR1 uncaught ended the
tests' own process (`CRASHED`), and `most_s` of 10^20 stopped the tests' module at its import (`ERROR ONLY`). The
tests were mended (a stand-in handler for SIGUSR1; the limits filled as written when the gate refuses them) and those
four run again (07:41:54 to 07:47:37 UTC, load 10.96 to 11.74): three caught by an assertion, the first `TIMEOUT`
again. It is counted so here, not as a catch.

## Notes added after the lead's review

- **What a simulation prints is not trusted.** The parcel's modules run in the testbench's simulation. N1 fails any
  `$name` in a source but `$signed` and `$unsigned` (`$display`, `$finish`, `$stop` included), in stub mode too. Every
  parser fails by name on a malformed line, on a second line for one index, and on a count of lines other than the
  count the testbench must print.
- **`--stub` takes only `--rtl` directories under `rtl/gate/stubs/`**, and at least one; otherwise the gate exits at once.
- **Pass lines** have one source: `spec/targets.json` `pass_lines.D` (`codes` 268 and `disparities` 2 from the plan;
  `comma_lock_words` 4, `prbs_sync_words` 8, `max_run_length` 5, `max_running_sum` 3, set by the lead from this gate's
  proposal). One function, `pass_line`, reads each of the six, and the check's line names it. `check_pass_lines` checks all
  six before anything runs: a line that is not there, or not a whole number (a boolean is not), stops the gate by name
  (`P0`); round 10: `spec/targets.json` or its `pass_lines` that is not an object stops it by name too (`P0`, not a crash
  line). Round 8 (brief-GD8 H6) reads `pass_lines.D` whole: a key the gate does not know, a line outside its range
  (`authority.json gate_choices.pass_line_ranges`, each with its reason; the ranges are the gate-writer's choice of round 8,
  assumed, the lead's and the owner's to overrule, `decided` there since round 9: `codes` 1 to 1024, `disparities` 1 to 2,
  `max_run_length` and `max_running_sum` 1 to 20, `comma_lock_words` 1 to 32, `prbs_sync_words` 1 to 15), no `rests_on`,
  or a `rests_on` without a reason for each line or with a key of no line, each stops the gate by name (`P0`). T8 compares the table with `codes` and `disparities`, T9 with the run and sum lines.
- **A testbench that does not finish in 900 s** is a FAIL line naming it (round 7: of the source or of the netlist; a
  limit of the gate, "What the gate rests on", section 1; round 8: a compile has 300 s and a run of Yosys 900 s, all
  three read from `authority.json`).
- **Rate vectors and parcel M.** The width rule reads `pass_lines.M.control_step_per_word.word_ui` from
  `spec/targets.json` (20 now: the word clock of a 20-bit word at 5 Gb/s is the ceiling). If M's line changes, the
  rule gives other widths for some rates and R1 fails until `make_vectors.py` is rerun and the vectors are committed.
  This is my choice: the rule follows M so the two parcels agree on the word clock.
- **The hole of 2026-12-09 and what was done.** The lead found that the scan before this one removed block comments first
  and read `//` inside a string as a comment, so a task hidden by a line comment that opens a block comment, or placed
  after a string of two slashes, was not seen. A module could then print every line a testbench prints, rightly formed,
  and call `$finish` before the testbench spoke: the parsers saw the count they expect. The stubs `fail_hidden_by_comment`
  and `fail_hidden_by_string` do that (the encoder prints all 1024 rows of the E sweep and all 2048 of the D sweep, with
  the right values, at time zero). Run through the gate as it was (`controls/old_scan_*.txt`) both pass N1, E1, E2 and D1
  to D4. With the byte rules above they fail N1 by name, in the run kept as `controls/fail_hidden_by_*.txt`.
- **Reaching up.** A module can write or read a register of the testbench by hierarchical name with no `$`. The stub
  `fail_reaches_up` (a wrong encoder whose outputs are zero, with `force tb_comb.code = ...` of the right values) was
  refused by the gate as it was only because L1 (the module alone does not elaborate) and L2 (Yosys cannot read `force`)
  refuse a hierarchical name by accident, not by name. Rule 6 refuses it by name.
- **What this cannot stop.** A parcel that stalls the simulation is a FAIL after 900 s. What the parcel's modules can do
  without `$`, quotes, backticks or dots is what the language gives a module that names nothing outside itself by a
  path, with one exception found by the verifier WD: Icarus lets a module call a task or function of an enclosing scope
  by its simple name, so a module could call a testbench's task. The gate's testbenches define none, and a test fails by
  name if one is added (see "What this gate does not check"). N1 does not read `generate`, `defparam` or `force`
  constructs for what they do, and a `defparam` names its target with a dot, so rule 6 refuses it.

## The rule (a)(b)(c): the thing under test must not be able to speak in the gate's voice

- **(a) Read first.** Before any process that runs anything of the parcel's exists, `main` reads and keeps in memory
  `authority.json`, `spec/targets.json`, `spec/interface.json`, `spec/rates.json` and every rate vector. `read_json` serves
  them from that memory and, once the gate is frozen (`FROZEN`), raises on any file not read before. What processes read
  later is hashed before and checked after: the testbenches (`tb/*.v`), the table and the parcel's sources. The hashes are
  checked after every simulation (a change fails that check by name) and once more at the end, as check G1. The table's
  own check (T1 to T10) and the manifest are read before the sources are even gathered. The gate does not read its
  results back from disk: the stimulus files it writes for the testbenches are in its own temporary directory.
- **(b) Escape at the one place that prints.** Every line goes through `emit`, which writes every character that is not
  printable as an escape (`str.isprintable`), the verdict and the summary included, and cuts a line at 700 characters. A
  message that stops the gate (`stop`, the argument parser's errors) goes to standard error through the same escape.
  One line is written before `emit` exists: `G3` (round 10, section 4, "What the gate runs as its own code"), whose one
  variable part, a directory of the import path, is written by `ascii()` (no character that is not printable ASCII) and
  cut at 300 characters.
  A crash is caught and printed as a `G0` failure. Text of the parcel's (file names, module names, a tool's message about
  its files) is cut to 200 characters; captured output of the compiler is shown by `shown`: split only at line feeds, the
  first three lines, each escaped, a `>` in front of each. No simulation's output is printed.
  The simulation's rows (`E`, `D`, `C`, `A`, `B`, `G`, `K` lines) are the parcel's speech if a parcel's module can print.
  They carry no secret of the gate's own: the defence is that N1 refuses every `$`, so no module of the parcel's can
  print, and that every parser fails by name on a second line for an index and on a count it did not expect. In stub
  mode (the lead's stubs only) the rows can be forged, and the failing stubs show it.
- **(c) Close the process.** On Linux `main` calls `prctl(PR_SET_DUMPABLE, 0)` through `ctypes` before anything else; if
  it does not return 0 the gate prints `C1` and `GATE D: NOT PASSED`. In the image a child process of the same user could
  open `/proc/<gate>/fd/1` for writing before this and gets `PermissionError` after (the test shows both). Outside Linux
  the gate prints that nothing is closed. The line `C1` of the output says which.
- **(d) Nothing the gate starts outlives it** (round 9, the verifier WD8's finding 2: at a compile's limit iverilog's
  `ivl` ran on after the gate had ended). Every process the gate starts, the version checks included, is started by
  `check.tool_run` in a session of its own; the gate records its id; at the limit, and when the tool ends, the gate
  kills the whole group and waits until none of it runs (at most 10 s: section 4); `run` ends every group still live on
  its way out. Round 10 (the verifier WD9's finding 1):
  - **The signals it catches** (`check.CAUGHT`): every signal whose default ends a process and that a process can
    catch, but SIGSEGV, SIGBUS, SIGILL and SIGFPE (section 4): SIGHUP, SIGINT, SIGQUIT, SIGTRAP, SIGABRT, SIGUSR1,
    SIGUSR2, SIGALRM, SIGTERM, SIGSTKFLT, SIGXCPU, SIGVTALRM, SIGPROF, SIGIO, SIGPWR, SIGSYS and the real-time signals,
    whatever they were when the gate started. In the image under `env/run` every process starts with SIGINT and
    SIGQUIT ignored (measured, round 10: `SigIgn` of `/proc/self/status` holds 2 and 3, for a child of Python, of
    `sh -c` and of a job `sh` puts in the background alike), set by whatever starts the container's command; round 9's
    gate caught SIGINT itself but not SIGQUIT, so SIGQUIT stayed ignored and did not end it (WD9: not within 40 s).
  - **The race.** The caught signals are held off (`pthread_sigmask`) from before the tool's fork until its group is
    recorded in `_LIVE`; a signal that lands between the two is taken as soon as they are let through, when the group
    can be found and ended. The tool itself starts with them let through and at their defaults (`_tool_signals`, run in
    the tool's process before its program; `Round10.test_a10_a_tool_starts_with_no_caught_signal_held_off` reads the
    tool's own `SigBlk`). Measured (round 10, `tests/signal_race.py`): see "History: round 10".
  - **A signal before the gate catches it.** From Python's start until `run` sets its handlers (the gate's imports
    and reading its own two modules), a signal has the disposition the gate started with: one at its default ends the
    gate then, when no tool has started; one ignored at the start (SIGINT and SIGQUIT in the image) is lost, and the
    gate goes on to its verdict.
  - **One signal is taken.** A second, while the first is handled, or one after the gate's work is done, does nothing;
    so the gate ends with 128 and the number of the signal it took (of two sent together, one of the two; `check.cli`
    holds them off after the verdict, so none can end it by another code as Python shuts down).
  - **The last lines** after a caught signal are `FAIL   G2        the gate was sent <signal>: it ended every tool it
    had started and stops` and `GATE D: NOT PASSED`. (Round 9's gate printed no verdict then: its last line was a report
    line, which `gates/run` reads as "reached no verdict", a FAIL of D.) A line the signal cut short may stand before
    them.
  Tests, each held by a break of its own that it fails by its own assertion: `Round9.test_a_hung_tool_leaves_no_process_of_its_group` (iverilog and
  Yosys on a source that hangs them, the limits made 1 s as the other tests make them; each group's id recorded by the
  test as each process starts; after the gate's call no process of that group is in `/proc`),
  `test_what_a_tool_leaves_in_its_group_is_ended_when_it_ends`, `test_a_signal_ends_every_live_group`,
  `test_run_ends_the_groups_on_every_way_out`; `Round10.test_a10_a_signal_to_the_gate_ends_the_tool_it_started` (the
  gate in a process of its own, a tool started and recorded by `tool_run` itself, eight signals one at a time, SIGQUIT
  with SIGINT and SIGQUIT ignored at the start, and SIGTERM then SIGINT 2 ms later),
  `test_a10_a_signal_between_the_start_and_the_record_waits_for_the_record` (the signal sent between the fork and the
  record), `test_a10_end_group_waits_until_the_group_is_gone_and_no_longer_than_10_s`,
  `test_a10_group_running_reads_the_group_not_the_parent`, `test_a10_the_signals_the_gate_catches` and
  `test_a10_a_second_signal_is_not_taken`. The recording of the group (WD9's o4), the wait (o1), its bound and the field
  read (o2) are each taken out by a break. No control holds it: at the gate's own limits a source that hangs the compiler
  holds the gate for hours (section 4), and the tests run the gate's own function on the real tools.
- **Settings.** `main` reads the settings the verdict rests on from its one reading of `authority.json`, before
  anything of the parcel's runs (`check.load_settings`; the file is not read again, whatever is wrong in it). What is
  read, exactly (round 10):
  - `gate_choices`, an object;
  - `time_limits_s`, an object holding only `simulation_s`, `compile_s`, `yosys_s`, `most_s`, `most_why`, `standing`,
    `decided` and `why`; `why` a text that is not blank; `most_s` a whole number from 1 to 2,147,483 (the most seconds
    Python's wait can be given: `check.WAIT_MOST_S`; one more raised OverflowError in the image); each of the three
    limits a whole number from 1 to `most_s` (86,400 now, with its reason in `most_why`);
  - `rule_10`, an object holding only `max_bits`, `most_bits`, `most_why`, `standing`, `decided` and `why`; `why` not
    blank; `most_bits` a whole number from 1 to 2^63-1; `max_bits` a whole number from 1 to `most_bits` (31 now);
  - `pass_line_ranges`, an object holding only the six lines, `standing`, `decided` and `about`; each line an object
    holding only `min`, `max` and `why`, `min` and `max` whole numbers from -2^63 to 2^63-1 (the ends of a 64-bit
    whole number), `min` not above `max` (`min` equal to `max` is taken: the line must then be that value), `why` not
    blank.
  A whole number is a JSON integer: not a boolean, a fraction, NaN or an infinity; each bound named is taken, one past
  it refused. Not read: the texts of `standing`, `decided`, `about` and `most_why` (their presence is allowed, not
  required), and every other block of `gate_choices`. The first fault stops the gate with one line, `FAIL   C2
  authority.json gate_choices.<the setting> ..., so the gate cannot judge: it stops` (or `authority.json has no object
  gate_choices`), and `GATE D: NOT PASSED`; no traceback. Tests: `Round9.test_a_bad_setting_is_refused_by_name`,
  `test_c2_stops_the_gate_on_a_bad_setting`, `test_the_settings_are_held_to_the_figures_their_reasons_give`, which holds
  each limit, each range's bounds, rule 10's edge and the two upper ends to the figure its own reason gives (in the
  tree's own `authority.json` only: at run time a setting is held to the ends above, not to its reason's figure);
  `Round10.test_d10_each_setting_at_its_ends` (every setting at its least and its greatest, taken, and one past each,
  refused), `test_d10_keys_blocks_and_reasons_refused_by_name`, `test_d10_authority_json_is_read_once` and
  `test_d10_the_greatest_limit_python_can_wait`. Not held to a figure: the stimulus choices (`seed`, `stream_symbols`,
  `prbs`, `alignment` and the rest), whose reasons give none; they are read as before.
- **The version checks have a limit** (round 10): `iverilog -V`, `yosys -V` and `yosys-config --datdir` read nothing
  of the parcel's and run under `compile_s` (300 s; measured at most 0.013 s, 0.017 s and 0.005 s); one that does not
  finish fails V1, or L3 for want of cell models, by name. The four programs are found once, before any tool is given a
  file of the parcel's, as real absolute paths (`iverilog`, `vvp`, `yosys`, `yosys-config`, by `shutil.which` and
  `os.path.realpath`); PATH is not read for them again (`Round10.test_b10_every_tool_has_a_limit_and_the_programs_are_found_once`).

Tests: `TheRule` in `tests/test_gate.py` (a text with a line feed, a carriage return, a form feed, a vertical tab, U+2028
and U+0085 followed by a forged PASS line and the gate's own verdict, through `say`, `emit`, `source_scan` with such a file
name, `shown`, a parse error, `stop` and a bad option; the `/proc` write before and after closing, Linux only; a file read
first, rewritten, not re-read; a guarded file changed, found). Each is taken out by a break in `tests/mutate.py`. The
Linux-only test and its break run in the image: `python -I env/run -- python3 -I rtl/gate/tests/mutate.py`.

## History: round 4 (2026-12-10), after the verifier WD's report

The verifier WD found that the gate's own break harness could not tell a caught break from an uncaught one, and nine
smaller faults (`WD-report.md`, findings 3 and 6 to 14). What changed:

- `tests/mutate.py` copies the whole gate and what its tests read, requires a clean baseline, counts a break as caught
  only by a test that passed before, and holds the verifier's breaks and one for each mend below. `tests/outcomes.py`
  prints every test's outcome. Tests that held several lines of the gate in one method now hold each in a `subTest`.
- **D2 tightened:** "code_err and disp_err are never both 1" was in this README and not held; a word in neither column
  must now give `code_err` 1 and `disp_err` 0.
- L2's handling of Yosys's exit code is tested, and the stub `fail_comb_loop` (a combinational loop) is a control.
- `--only L` runs L (the table is now read for every group). L0 finds `macromodule` and a `module` after other text on
  its line.
- N1's count of code words reads literals of any width and base, unsized literals, plain decimals and reals; what it
  cannot see is stated under N1, with `stubs/report_concat_copy/` kept as a report.
- `codes` and `disparities` are read through `pass_line` and checked by `check_pass_lines`.
- Stated: a task of a testbench called by its simple name (and a test that the testbenches define none); `synced`
  falling after it rose; the aligner's lag and the comma's place in a wide word; the patterns' source and sense.
- The stub table's rows for the two hidden-block controls, the dot rule's number, and the `.vh` files are corrected.

## History: round 5 (2026-12-10), after the verifier WD2's report

The verifier WD2 found four faults in the round-4 gate that were the lead's plants, and three of the gate's own
(`WD2-report.md`, findings 6 to 9); the lead added two for the harness. What changed:

- **L2 flattens** before `check -assert` (finding 7). The stub `fail_loop_through_helper` (WD2's loop through a helper
  module) is a control that fails L2 only; `fail_latch` and `fail_comb_loop` still fail L2 and nothing else, and the
  passing stub passes. Flattening changes no other check: only L2's Yosys script holds it, and every other group runs the
  simulator, not Yosys.
- **N1 has two lines** (finding 9; the lead's decision): 16 code words among sized ten-bit literals, as in round 1, and
  116 among literals of every form (the lead's assumption, a quarter of the table's distinct code words). Round 4 had
  put every form under the line of 16, where honest constants of other widths could fail it. Both counts are on N1's
  line in every run.
- **The other bit order is counted.** Round 4's scan meant to count a code word in either bit order but counted one order
  twice (it reversed the word's string and read it back to the same number). Found while settling finding 8: with both
  orders, five of the twelve control bytes are code words (5C, 7C, 9C, BC, DC), as WD2 said, not four.
- **The widths report** (finding 6): per source, the sum of its literals' widths and its widest; the stub
  `report_packed_copy` (the table as one 5360-bit literal) is kept as a report that N1 passes.
- **The harness:** a time limit per break (`TIMEOUT`), and a break whose tests do not run to the end is `CRASHED`; both
  are not caught (round 4 counted the second as caught). `tests/harness_tests.py` tests the harness. `--keep` writes the
  run's output, kept as `controls/break_run.txt`.

## History: round 6 (2026-12-10), after the verifier WD3's report

The verifier WD3 found four faults that were the lead's plants (not in this tree) and four of the gate's own
(`WD3-report.md`, findings 5 to 8). The lead's brief (`brief-GD6.md`) decided A to D. What changed:

- **A. N1's second line is withdrawn** (`table_words_limit_any_form`, its note and its test are gone). The count over every
  form stays on N1's line as a figure with no line: it measured the case's own small integers, not copies (WD3's rows
  passed it at 111). `Authority.test_the_any_form_line_is_withdrawn`.
- **B. The line of 16 counts only data symbols' words** among sized ten-bit literals; the 24 control words are counted
  and printed with no line, so WD3's decoder that knows them passes (`report_dec_k24_parcel`, `GATE D: PASSED`). 20 values
  are a data word in one bit order and a control word in the other; one that is a control word with bit 0 sent first
  counts as control. N1's line: `[code words of the table: A data words ... (line 16), B control words among them, C words
  among literals of every form]`.
- **C. The rows tripwire was not built.** Measured first, as the brief asked: chance alone finds 29 rows in 2000 random
  32-bit literals and 21 in 200 random 64-bit literals (seed 20261210), within a factor of four of the line of 16, so
  the brief's stop applies; the figures are under N1 and with the lead.
- **The widths report** counts an unsized literal at the width Icarus holds it at (its digits' bits if more than 32),
  names each width that occurs 16 or more times, and no longer says that thousands of bits mark a source (honest files
  sum 577 to 2415).
- **D. N1 refuses attributes and synthesis comments** (rules 7 and 8), and, from the search in the image for every way a
  source makes Yosys read other than Icarus runs, an incomplete sensitivity list or a read before a write in a block with
  no clock (rule 9) and an unsized literal wider than 32 bits (rule 10). Every compile of the gate takes
  `-gstrict-expr-width` (an overflowing constant expression chose a different `generate` branch in each tool). Each has a
  failing stub with its kept run, tests, and a break. WD3's three attribute stubs are the controls
  `fail_loop_keep_hierarchy`, `fail_loop_blackbox` and `fail_latch_blackbox`; its unsized packed table is the control
  `fail_unsized_packed`; its rows stub is kept as a report.
- A compile that fails names the gate's Icarus flags (it said `-g2001`): the kept runs of `fail_escaped_hides` and
  `fail_reaches_up` are remade for that line alone. Every other kept run is remade because N1's line and the widths report
  changed.

## History: round 7 (2026-12-10), after the verifier WD4's report

The verifier WD4 found four faults that were the lead's plants in its copy, not in this tree (its finding 1, the `"or"
in inner` exemption: this tree has none; the one-blank part of finding 4, `[ \t]?`: this tree had `[ \t]*`; finding 6,
the registry's command; finding 9, "(0, 0, 11)": this README says 111), and of the gate's own that rule 9 did not hold
and refused honest code. The lead's brief (`brief-GD7.md`) decided that the gate judges the function on the netlist
Yosys writes. What changed:

- **L3** (above, "What the gate rests on"): every simulation is made on the source and on the netlist of L2's own run of
  Yosys, with the cells of the image's `simcells.v`; the two must agree on every printed line, and an x or z in either
  fails. Monitors `tb/mon_chain.v` and `tb/mon_prbs.v` print the chain's running disparities and the pattern's words at
  every cycle out of reset. The passing stub's encoder and decoder are rewritten so that Yosys can synthesise them (a ROM;
  the sub-block decoder), and the stubs that carried the old lookup are rebuilt on them.
- **Rule 9 is a report with no line** (`report N1 notes`), its false messages mended (a declaration in a named block; a
  block that calls a task is not read; names are each module's own). `fail_incomplete_sensitivity` and
  `fail_read_before_write` are withdrawn: their stale state shows on no vector (the first leaves out `o`, which changes
  only in the time step `locked` changes, and `locked` is listed; the second reads `found & 1'b0`), and L3 passes both.
- **Rules 7, 8 and 10 stay, mended:** rule 7 takes an attribute with a value; rule 8 any white space before the word, a
  newline included (`stubs/fail_hot_comment_newline/`); rule 10 is on the value, with the measured reason.
- **Icarus's flags are `-g2001`**: measured on 36 expressions against Yosys's netlist, 27 agree without
  `-gstrict-expr-width` and 23 with it (`controls/expr_widths.txt`).
- **N1 counts a ten-bit literal with x, z or ? digits** as a data word if any value it stands for is one.
- **The test that could not fail** asks Yosys with `sat -prove ... -verify` (`gatelib.yosys_proves`), and a break that
  drops `-verify` is caught.
- New stubs that passed round 6 and fail now: `fail_order_of_execution`, `fail_name_from_another_module`,
  `fail_function_reads_signal` (L3 only), `fail_hot_comment_newline` (N1 only). WD4's honest00, honest01 and honest07
  are tests (`SourceScan.test_rule_9_says_nothing_false_of_a_declaration_in_a_named_block_or_a_task`).
- Breaks: WD4's B1 to B4, one for each mend above, and L3's own (the netlist's run skipped, the source compared with
  itself, a difference printed and not failed, an x taken as a match, the cell models from the tree, the netlist compiled
  with the parcel's sources, initial values kept, no run passing, the netlist from a second run, a latch given a netlist).
- **The lead's decisions of 2026-12-10, 10:15** (after the kept run of `fail_unsized_packed` sat at S1 for 19 minutes,
  twice): the gate does not simulate the netlists of sources N1 refuses (L3 `not run`, no pass); the 900 s limit is a
  limit of the gate, stated with what was measured, and its message names both causes. Both are in "What the gate rests
  on", section 1, and in `authority.json` (`gate_choices.timeout_s`, `gate_choices.l3_not_run_at_n1`), with tests
  (`NotRunAtN1`, `OutputHonesty`) and breaks. A compile error of a netlist no longer prints the gate's temporary
  directory (shown as `<tmp>`), so two runs print the same line.
- **Two breaks the first final break run did not catch** (11:07): reading a named block's declaration as a statement,
  and gathering the names that are not signals from the modules before this one. The tests had only cases where neither
  showed (a declaration read as a statement looks like a task's call, the block is then not read, and the test expected
  no note; the other module came after). Two tests now hold them: a declaration in a block that has a true note, and the
  other module placed before (`SourceScan.test_a_declaration_in_a_named_block_leaves_the_block_read`,
  `SourceScan.test_a_name_of_another_module_does_not_hide_a_signal_from_the_notes`).

## History: round 8 (2026-12-10), after the verifier WD7's report

The verifier WD7 read round 7 on a copy in which the lead had planted four errors (its findings 1(a), 3's 600 s and
4's x-only unknown and missing z case); none is in this tree. The lead's brief (`brief-GD8.md`) decided the rest. What
changed:

- **Rule 10 from 2^31** (H1). `tests/literal_forms.py` read 36 unsized literals in thirteen contexts: every form of
  2^31-1 reads the same in both tools; from 2^31 the forms that differ depend on base, sign and flag, so the rule is on
  the value. The FAIL line names the literal and says to give it a size. `stubs/fail_saturate_unsized/` (WD7's a10,
  which passed the whole gate) now fails N1 by rule 10 alone. The README no longer says L3 fails every difference
  between the tools: L3 sees one only where it changes a printed line on the gate's vectors.
- **Icarus's flags are `-g2001 -gstrict-expr-width` again** (H2): the width table remade on what N1 lets through, 56
  expressions, 41 counted; strict agrees with Yosys in 40, plain in 38. The choice was made after the results were seen.
  The one counted row that still differs is named under "Icarus's flags".
- **WD7's seven breaks of L3 that the tests missed** (H3: B3, B5, B6, B8, B9, B10, B11) are in the break set, each caught
  by a test of `Round8` named after it.
- **Outputs not judged** (H4): their value is not compared with the table, but must be 0 or 1 and the same in both
  runs; said where a parcel's writer reads first and in each place that said "not looked at".
- **The limits are read from `authority.json`** (H5: `gate_choices.time_limits_s`): simulation 900 s, compile 300 s,
  Yosys 900 s, with both room measurements (GD7's and WD7's) and the compile and Yosys times.
- **`pass_lines.D` is read whole** (H6): an unknown key, a line outside its stated range, and `rests_on` without a
  reason for each line stop the gate at P0 by name.
- **The gate's module names are reserved** (H7): N1's rule 11 refuses `tb_comb`, `tb_chain`, `tb_align`, `tb_prbs`,
  `mon_chain`, `mon_prbs` by name.
- **The count of test names** (H8) no longer moves with the files present: `test_files_are_lf` makes one assertion, not
  a subtest per file, and the cell-models test removes the directory it made in `stubs/` (the likely cause of WD7's 830
  against 829).
- **The limits stated** (H9): the cell models' unknowns (which errs toward a FAIL), the sweeps' 0-and-1 inputs, one
  clock and one reset, L3's printed-line limit, the compile limit.
- **`synced` may not fall in the error-free run** (H10): P2 reads the monitor's line at every cycle of scenario 0;
  `stubs/fail_synced_falls/` (WD7's a10, which passed the whole gate) fails P2 alone. The limit says exactly what is held.
- **The tests' hygiene** (H11): every temporary directory is under one that the module removes; the child Python has
  `-B`; the guard test stands in for vvp by a named stand-in, not `sys.executable`.
- Kept runs remade: every full run (the L1 line names the flags; P2's line says `synced` does not fall).
- **The first final break run** (16:08 to 16:34) caught 141 of 145: two older breaks whose text round 8 had moved did
  not apply (a missing pass line, an unsized literal allowed; retargeted to the code as it stands), WD4's B1 (the widths
  report holding an unsized decimal at 32 bits) was not caught now that rule 10 no longer reads those widths
  (`Round8.test_the_widths_report_holds_an_unsized_literal_at_its_value` added), and limits typed equal to
  `authority.json`'s were not caught (`OutputHonesty.test_the_limits_are_read_from_authority_json` now reads another
  file). The second caught 145 of 145.

## History: round 9 (2026-12-10), after the verifier WD8's report

The verifier WD8 read round 8 on a copy of the seam (`WD8-report.md`); the lead's brief (`brief-GD9.md`) decided what
follows. What changed:

- **Nothing the gate starts outlives it** (A). Every tool runs in a session of its own (`check.tool_run`); at its limit,
  when it ends, and on every way out of the gate its group is killed and waited for. What escapes (a process that
  leaves its group; the gate killed outright) and the whole run's bound (no limit of its own; at most about 33 hours by
  count) are stated under section 4 of "What the gate rests on"; how it is done under "The rule (a)(b)(c)", (d).
- **The gate's settings are read whole** (B): `load_settings` in `main`, inside `run`'s guard; a bad limit, rule 10's
  edge or a pass line's range stops the gate at `C2` by name ("Settings"). `C2` no longer means "the limits changed
  after the gate was loaded": the limits are read once, in `main`, so there is no second reading to differ. Rule 10's
  edge moved to `authority.json` (`gate_choices.rule_10`); `pass_line_ranges` says whose choice it is (`decided`); a
  test holds each limit, each range and the edge to the figure its reason gives.
- **Rule 10 counts unknown digits in every base** (C.1), tested on both sides of the edge in binary, octal, hex and
  decimal, with x, z and ?, signed and unsigned, and mixed with known digits; WD8's W1 and W2 are in the break set.
- **Rule 12: no real literal** (C.2), on a measurement of 14 forms in five contexts (`tests/real_forms.py`, kept as
  `controls/real_forms.txt`). The test that pastes a data column in every form now expects its two real forms to fail,
  by rule 12 alone.
- **Round 8's code at its edges** (D): each of the six ranges at its least, its greatest, one below and one above; P2
  over a run of 300 cycles with a fall at cycle 250 and at the last; z and x after the rise; a second module in a file;
  C2; the not-an-object guard. P2 refuses a cycle given twice or out of order; an x before the rise is L3's.
- **No import after the first process** (E.1), held by a test with an audit hook in three modes; the escape codec is
  loaded at start. **A crafted name in a tool's message** (E.3), measured: a stub whose encoder reads an undeclared name
  of 1241 characters (`GATE_D_PASSED_PASS_L3_the_netlist_agrees_` and 1200 `Z`; a Verilog name holds only letters,
  digits, `_` and `$`, rule 2 refuses `$`, rule 3 every string) gave `FAIL   L1        enc8b10b: <path>:41: error:
  Unable to bind wire/reg/memory ...`, cut at 700 characters and `...`, on the one line L1 prints; 23 lines in all, each
  beginning with the gate's own mark, and no process of the run was left (GD9, 2026-12-10 18:59, aibox at a load of
  about 13). What a reader may rely on: a line of the output begins with the gate's mark and check name or is the gate's
  own (the header, the count, the verdict); a tool's words appear only after them, escaped, and never begin a line;
  a line is at most 700 characters and `...`. A reader cannot rely on the words after the check name being the tool's
  own and not the parcel's: a name the parcel chose can say anything letters and `_` can.
- **Text** (F): the quote of `fail_synced_falls` gives each configuration's cycle; the limits WD8 listed as not stated
  are stated (section 4). The count of test ids: 926 on round 8's tree (f55b28f, counted again in the image in round 9),
  as the README said; 1162 now.
- **Kept runs**: no line the gate prints for a control changed. `pass_stub` and `fail_saturate_unsized` were run again
  on this tree and are the same as their kept runs under `gates/run`'s `steady()`, 76 lines each.

## History: round 10 (2026-12-10), after the verifier WD9's report

The verifier WD9 read round 9 on a copy of the gate's branch (`WD9-report.md`); the lead's brief (`brief-GD10.md`, with
its point G added at 23:14) decided what follows. What changed:

- **A signal leaves nothing running** (A): the caught signals are every catchable one whose default ends a process but
  the four a fault raises; they are held off while a tool's group is made and recorded; one signal is taken; the gate
  then prints `FAIL   G2` and `GATE D: NOT PASSED` and ends with 128 and its number ("The rule (a)(b)(c)", (d)).
  Measured with `tests/signal_race.py` in the image on aibox (GD10, 2026-12-11 06:43:50 to 06:54:10 UTC, a one-minute
  load of 7.30 to 9.28 on 12 processors): 1000 trials of the gate as it is, the signal sent 0.05 to 0.6 s after its
  start, SIGTERM, SIGINT, SIGHUP, SIGQUIT, SIGUSR1, SIGUSR2, SIGALRM and SIGRTMIN in turn, left no tool running. In 805
  the gate caught the signal and ended with 128 and its number; in 147 the signal came before the gate caught it and
  ended it by its default, before any tool had started; in 48 (SIGINT 26, SIGQUIT 22) it came then and was ignored, as
  in the image they are at the start, and the gate went on until a later SIGTERM ended it (143). The same 1000 trials,
  SIGTERM only, with the hold-off taken out (round 9's race) left a tool running in 52 (06:54:10 to 07:00:32, load
  9.28 to 10.55).
- **Every step has its limit** (B): the version checks run under `compile_s`; the four programs are found once, as
  real paths, before any tool sees a file of the parcel's.
- **Reals made by a declaration** (C): rule 12 refuses `real`, `realtime` and `shortreal`; every row of its table is a
  test; rule 10 is tested with upper-case letters and at its exact edge in every base.
- **The settings at both ends** (D): an upper end for the limits (`most_s`, 86,400 s, under Python's own 2,147,483 s)
  and for rule 10's edge (`most_bits`, 31); unknown keys refused; `why` required everywhere; one reading of
  `authority.json`; `spec/targets.json` or its `pass_lines` not an object is a `P0` line; a monitor line of another form
  is refused by P2.
- **The harness counts truly** (E): a break is caught only by an assertion; errors, timeouts, crashes and vanished ids
  are counted apart; `outcomes.py` marks a test "fail" only for a failed assertion.
  The count of ids: 1421 on this tree (`outcomes.py`, in the image, 2026-12-11 07:01 UTC), and the unit suite's 290
  names the same, in the same order, in two runs. The verifier WD9 counted 1161 on its own copy, where this README and
  `controls/break_run.txt` say 1162 for round 9's tree (the baseline line of round 9's break run); the one id between
  the two counts was not traced in round 10.
- **What the gate runs as its own code** (G): measured in the image with modules planted where a parcel can write
  (a probe of the gate-writer's outside the tree, its output in the ledger's entry for GD10; GD10, 2026-12-11 06:36 UTC,
  on round 9's `check.py` beside round 10's; `Round10.test_g10_a_module_planted_by_a_parcel_is_not_loaded` holds round
  10's side): round 9's gate, under `python3 -I -B` and as
  `gates/run` starts it, loaded `rtl/gate/ctypes.py` (it put `rtl/gate/` first on `sys.path` before its late
  `import ctypes`); started without `-I` it loaded `rtl/gate/json.py`, `signal.py` and `selectors.py` too. Round 10's
  gate loads none of them in any of the three ways; it stops with `G3` without `-I`, and under `-I` when a directory
  named as the image's relative path entry is where it starts. Its own modules are loaded by path; it starts no Python
  process.
- **Text** (F): the name of 1241 characters (it was written 1243 in one place); the breaks named for WD8's findings
  counted (14); the cases of rule 10's test said.
