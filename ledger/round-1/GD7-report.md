Saved by the lead from GD7's message of 2026-12-10 (the transcript stamps it 15:11:52Z, which is 08:11:52 here),
word for word, by a script from the session's transcript. GD7 is the writer of gate D's seventh round; this is its
report at its stop before the quiet window (commit 74be86d on gate-D4), not its final report, which is
GD7-final-report.md.

THIS FILE WAS MADE AGAIN. The lead first saved this report here at about 08:12 (the ledger's entry of 08:12:21),
then at 11:22 wrote the final report over it by mistake under the same name. It was made again from the transcript
at the time the ledger's entry of the mistake is stamped; the report's words are the transcript's, the header is new.

# GD7 report: gate D round 7

**Status: part done.** I stopped at 08:11 for the quiet window, as your 07:47 message asked. What stands is committed as **74be86d** on gate-D4. `gates/run --hash` on that commit gives:
- **D 24a4133a4b34e8bb51e12aa54687346e155217b3d6d54f4f33764d76d8f6fd96**
- **pass_lines 3e2c50a3b94144dd27af8264d9979b5fc1977693690f9142c335296e148a7f87**, which is of this branch's `spec/targets.json`, not the seam's.

My aibox booking B1015 is released (08:10:59). The ledger entry is appended to `GD4.md`.

**Left for after 09:50, in order:**
1. A run of the tests, to check the `authority.json` edit (not run since that edit).
2. The ten kept runs not yet made:
   - `fail_unsized_packed`
   - `fail_name_from_another_module`
   - `fail_function_reads_signal`
   - `fail_hot_comment_newline`
   - `report_concat_copy`
   - `report_rows_without_flag`
   - `report_packed_copy`
   - `report_subblock_parcel`
   - `report_subblock_enc`
   - `fail_rewrites_files`, last and alone, with its four files restored from a copy.
3. The README lines that depend on those runs.
4. The final break run with `--keep rtl/gate/controls/break_run.txt`.
5. A final commit, the hash, and this report completed.

**Your 07:47 message:**
- From 07:47 two of my processes were still on aibox (the runs already going), not one. I emptied both run lists at 07:46 so nothing new would start.
- One run, `fail_unsized_packed` (started 07:45), had not finished by 08:10. I stopped it by its own task id and then its own ssh process id, not by name. env/run kills the remote command when its ssh closes, and no such process showed on aibox at 08:10:56.
- In `rtl/gate/authority.json`, the `about` sentence now says the plan gives no figure and that 4 and 8 are the lead's decision, the owner's to overrule. It no longer quotes the plan. The phrase appears nowhere else under `rtl/gate/`.
- No kept run should move from this edit, because no line of the gate prints that text; the remaining runs after 09:50 will confirm it.

**Planted errors, checked on fc5d5a0: none is in my tree.**
- There is no `"or" in inner`.
- `_HOT_COMMENT` was `[ \t]*`.
- The README says (0, 0, 111), not (0, 0, 11).
- The registry's command for `fail_latch_blackbox` is right.

## The nine points

**1. L3: done. Its kept runs are partly made.**
- **Script.** One run of Yosys per configuration (`check.yosys_script`). After L2's steps, the same run continues with `log L3-NETLIST-BEGIN; setattr -unset init; opt; memory; opt; techmap; opt; abc; opt_clean; hierarchy -top TOP; write_verilog -noexpr -noattr FILE`.
  - So the netlist simulated is the one L2 checked.
  - The marker line splits L2's output from the netlist's part. A configuration that L2 fails is not simulated, and the L3 line names it.
  - The gate inserts `parameter` lines into the netlist so the testbench's `#(.W(W))` still applies.
  - `abc` is needed: without it the netlists were 149,000 to 282,000 lines.
- **Cell models.** `simcells.v` from `yosys-config --datdir`, which in the image is `/foss/tools/yosys/share/yosys/simcells.v` (Yosys 0.71's own models of its cells).
  - It is read, never written. A path inside the tree is refused, and L3 fails.
  - The netlist is compiled with the cell models and the testbench, never with the parcel's sources.
- **Start-up rule.** `setattr -unset init` removes initial values, so the netlist's registers start unknown. The testbenches hold reset first and print from the first cycle after it.
  - The new monitors `tb/mon_chain.v` and `tb/mon_prbs.v` print the chain's running disparities and the pattern's words at every cycle out of reset.
  - An x or z on any printed line, in either run, is an L3 FAIL.
  - A difference names the testbench and configuration, the module, the first differing line (its letter and index) and the two lines.
- **How a source could make the netlist's simulation lie, and what closes each:**
  - *A module named as a cell model:* the cells are named `$_..._`; N1 refuses `$` and the backslash, and the parcel's sources are not compiled with the netlist.
  - *`ifdef`:* rule 4 refuses every backtick but `timescale` and `default_nettype`.
  - *`$test$plusargs`:* rule 2.
  - *An `initial` value Yosys honours:* `setattr -unset init`, with a test.
  - *`$display`:* Yosys 0.71 writes it as a `$print` cell, which the cell models do not define, so the netlist does not compile and L3 fails (seen in `fail_forged_row`).
  - *A `blackbox` helper:* it leaves the netlist without the module, and L3 fails.
  - *`specify` and `#` delays:* Yosys drops both, so any effect they have on the source shows as a difference. That Icarus ignores specify delays without `-gspecify` is believed, not run.
  - *A run that prints nothing:* L3 fails.
- **Run time on the passing stub:**

  | Run | Time |
  |---|---|
  | Round 6 gate | 81 s |
  | Round 7 gate with L3 | 420 to 425 s |
  | Round 7 gate without the L group | 104 s |
  | N1 and L alone (Yosys's 17 runs) | 15 s |

  So L3 adds about five minutes, nearly all of it the netlist simulations.
- **Results.** The passing stub and the honest k24 parcel pass L3 (42 runs).
  - The passing stub's old encoder built a lookup table when simulation started, which Yosys cannot synthesise. I rewrote it as a ROM encoder, and the decoder is now the sub-block decoder.
  - The eleven stubs that carried the lookup are rebuilt on it, each keeping its one fault.
  - Because the decoder now uses the encoder, `fail_enc_entry` also fails D1, D3, D4 and S2.

**2. Rule 9 is a report with no line: done.** It is printed as `report N1 notes`.
- A declaration in a named block is no longer read as a read.
- A block that calls a task is no longer read.
- Names that are not signals are each module's own.
- WD4's `honest00`, `honest01` and `honest07` are tests and pass.

**3. Rules 7, 8 and 10: done.**
- **Rule 7** now catches an attribute with a value, such as `(* keep_hierarchy = 1 *)`.
- **Rule 8** takes any white space before the word. WD4's newline case is confirmed. Measured in `tool_differences`:
  - Yosys takes the word after spaces, tabs, newlines and a carriage return.
  - It does not after a vertical tab, a form feed, a UTF-8 no-break space or `/**`.
  - Rule 1 refuses those other bytes before either tool reads them.
- **Rule 10** is now on the value, so leading zeros pass (`'h0_0000_0001`). The measured reason is in the README, the message, the `check.py` comment and the test's docstring.

**4. `-gstrict-expr-width`: done, and dropped.** Of 36 expressions (24 assignments, 12 comparisons), plain `-g2001` agrees with Yosys's netlist in 27 and the flag in 23, so `ICARUS_FLAGS` is now `["-g2001"]`. The full table is in `controls/expr_widths.txt`. A sample:

| Expression | Icarus -g2001 | Icarus strict | Yosys netlist | Agrees |
|---|---|---|---|---|
| 'h1_0000_0000 | 0000000100000000 | 0000000000000000 | 0000000100000000 | plain |
| 'b1 followed by 32 zeros (33 bits) | 0000000100000000 | 0 | ffffffff00000000 | neither |
| 'd4294967296 | 0000000100000000 | 0 | ffffffff00000000 | neither |
| 4294967296 | 0000000100000000 | 0 | 0000000100000000 | plain |
| 'hFFFF_FFFF | 00000000ffffffff | same | ffffffffffffffff | neither |
| ((2147483647+1) > 0) ? | 1 | 0 | 0 | strict |
| 'h1_0000_0000 >> 1 | 80000000 | 0 | 80000000 | plain |

Yosys sign-extends `'hFFFF_FFFF` to 64 bits. Rule 10 cannot catch that (the literal is 32 bits), so it is left to L3.

**5. N1 counts wildcard ten-bit literals: done.** A literal with x, z or ? digits counts once, as a data word if any value it stands for is one. The README states the limit: 25 data words can be written at a count of 15.

**6. The test that could not fail: done.** `gatelib.yosys_proves` uses `sat -prove ... -verify`. The test checks both that `y = 0` is proved and that `y = 1` is refused. A break that drops `-verify` was caught in the trial run.

**7. Stubs: done. Kept runs partly made.**

New stubs:

| Stub | Fails by | Kept run |
|---|---|---|
| `fail_order_of_execution` | L3 only | made: `66 passed, 1 failed, 6 reports in 268 s` / `GATE D: NOT PASSED` |
| `fail_name_from_another_module` | L3 only | not yet; trial run (N, L, A only) failed L3 only |
| `fail_function_reads_signal` | L3 only | not yet; trial run (N, L, A only) failed L3 only |
| `fail_hot_comment_newline` | N1 only (rule 8); L3 passes because the latch's enable is tied to 1 | not yet; trial run (N, L, E, D, S) failed N1 only |

- For the three L3 stubs, the first difference is at `A 1 1 0 000` (source) against `A 1 1 0 3ff` (netlist).
- **`fail_incomplete_sensitivity` and `fail_read_before_write` are withdrawn**, with their controls deleted. L3 passes both.
  - The first leaves `o` out of the list, but `o` only changes in the same time step as `locked`, which is listed. No vector can show its stale state.
  - The second reads `found & 1'b0`, so the stale value is always masked to 0. No vector can show it either.
- Kept runs made, copied into `controls/`: 19 of 29.

**8. Breaks: done. The final break run is not yet made.**
- There are tests and breaks for:
  - WD4's B1 to B4;
  - each mend above;
  - L3's own five breaks: the netlist's run skipped, the source compared with itself, a difference printed and not failed, an x taken as a match, the cell models taken from the tree;
  - five more L3 breaks: sources instead of cell models, initial values kept, L3 passing when no run was made, the netlist made in a second run of Yosys, and a latch given a netlist.
- That makes 112 breaks. Tests: `Ran 220 tests ... OK` (before the `authority.json` edit).
- The trial break run gave `112 of 112 breaks caught`, but it was invalid. One test named its subtests by a temporary path, so every break looked caught. I fixed it, and the test names are now identical over two runs (817). The final break run must come after the remaining kept runs.

**9. README: done.** A new section, "What the gate rests on", comes first and follows your order: what is judged, what N1 still refuses, what is only reported, and what the gate cannot see. The rules, flags, checks table, stubs table, tests and "History: round 7" are updated.

## Registry entries
These are the registered (pass/fail) controls only; the `report_*` runs and `fail_rewrites_files` are reports or evidence, not registered.

**Remove:**
- `failing stub: an incomplete sensitivity list in the aligner` (`fail_incomplete_sensitivity`)
- `failing stub: a variable read before it is written in the aligner` (`fail_read_before_write`)

**Add**, each `must: fail`:
```json
{"name": "failing stub: the order of execution is not the order of the text (WD4)", "command": ["rtl/gate/check.py", "--stub", "--rtl", "rtl/gate/stubs/pass", "--rtl", "rtl/gate/stubs/fail_order_of_execution"], "must": "fail", "kept": "rtl/gate/controls/fail_order_of_execution.txt"}
{"name": "failing stub: a name of another module hides a signal from a sensitivity list (WD4)", "command": ["rtl/gate/check.py", "--stub", "--rtl", "rtl/gate/stubs/pass", "--rtl", "rtl/gate/stubs/fail_name_from_another_module"], "must": "fail", "kept": "rtl/gate/controls/fail_name_from_another_module.txt"}
{"name": "failing stub: a function reads a module signal under always @* (WD4)", "command": ["rtl/gate/check.py", "--stub", "--rtl", "rtl/gate/stubs/pass", "--rtl", "rtl/gate/stubs/fail_function_reads_signal"], "must": "fail", "kept": "rtl/gate/controls/fail_function_reads_signal.txt"}
{"name": "failing stub: synopsys full_case after a newline in a block comment (WD4)", "command": ["rtl/gate/check.py", "--stub", "--rtl", "rtl/gate/stubs/pass", "--rtl", "rtl/gate/stubs/fail_hot_comment_newline"], "must": "fail", "kept": "rtl/gate/controls/fail_hot_comment_newline.txt"}
```
The other registered commands are unchanged; their kept runs moved.

## Where the brief did not fit
- **The lookup stub.** L3 needed the passing stub and eleven failing stubs rebuilt, because Yosys cannot synthesise the old lookup. As a side effect, a wrong encoder now also fails the decoder's checks.
- **When every configuration fails L2**, L3 prints FAIL "no simulation was run on a netlist" (seen in `fail_reaches_up` and `fail_escaped_hides`).
- **Kept runs no longer show one failure each.** Several controls now fail N1 and L3 together: `fail_hidden_by_comment`, `fail_hidden_by_string`, `fail_forged_row` (which also fails E1 and E2), `fail_latch_blackbox` and `fail_loop_blackbox`.
- **The constraints.** With seven-minute gate runs, one process from 07:47 and the quiet window, the kept runs and break run could not all be made before 08:15.

## Unverified
- That Icarus ignores specify delays without `-gspecify` (believed, not run).
- How `fail_unsized_packed` now fails: its run was stopped unfinished.
- The tests after the `authority.json` edit.
- The final break run.

Files are in `C:\Users\logan\source\repos\OpenPHY-parcels\gate-D4\rtl\gate\`: `README.md`, `check.py`, `gatelib.py`, `tests\test_gate.py`, `tests\mutate.py`, `tests\expr_widths.py` and `controls\`. Scratch outputs are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\GD4\r7\`.
