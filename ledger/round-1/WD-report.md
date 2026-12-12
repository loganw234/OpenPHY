# Gate D verification report (WD)

Saved by the lead from WD's final message of 2026-12-10 (received about 02:36), word for word; WD could not
write the file itself. The copy WD read held four planted errors (key-WD.md); WD was not told how many or
where. WD's findings 1, 2, 4 and 5 are the four plants. The rest are of the gate as it is.

**Verdict: do not use gate D as it stands.** Two of its checks pass wrong work, and I ran both cases. The gate's own test harness cannot notice a break. The README states a pass line wrongly.

I could not save the report to `report.md`: the harness refused the file because subagents must return findings as text. The full report follows here. My scripts and run outputs are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WD\work\`. I put my test stubs under `tree\rtl\gate\stubs\wd_*` only while they ran; they are now in `work\stubs\`, so `tree\` is as I received it.

## Findings (most serious first)

**1. P2 and P3 only check that the checker did not count too few errors. A checker that counts too many passes. (Measured)**
- **Where:** `gatelib.py` line 500 reads `if r[1] < len(pos):`. `tests/mutate.py` line 22 shows the intended line is `if r[1] != len(pos):`.
- **Evidence:** A fresh aibox run of the registered control `--stub --rtl rtl/gate/stubs/pass --rtl rtl/gate/stubs/fail_selfsync` ends `66 passed, 0 failed ... GATE D: PASSED`. It prints `PASS P3 W=10 PRBS7 k injected, k counted: injected [1, 2, 8, 5, 5, 100, 2], counted [3, 4, 8, 15, 9, 296, 6]`.
- The kept run `controls/fail_self_sync_checker.txt` shows six P3 FAIL lines, so a fresh run no longer matches its kept run.
- P2 ("none for none") cannot fail at all, because the test becomes `count < 0`. A direct call shows "7 counted where 0 injected, 3 where 1" gives no failure.
- The gate's own unit tests catch it: `FAIL: test_counts ... AssertionError: [] is not true : 1`, `Ran 104 tests ... FAILED (failures=1, skipped=1)`.
- `mutate.py` prints `NOT APPLIED one-sided: a count above k passes (the text to change occurs 0 times)`.
- **Consequence:** wrong work passes. The plan's line "none for none, k for k" is not held, and a registered control passes.

**2. L2 ignores every Yosys error. It fails only on a latch message. (Measured)**
- **Where:** `check.py` line 414 reads `elif r.returncode > 1:`, but Yosys exits with 1 on any error.
- **Evidence:** My direct Yosys run in the image printed:
  - `reaches_up exit 1 | ...enc8b10b.v:53: ERROR: syntax error`
  - `wd_loop exit 1 | Warning: found logic loop in module prbs_gen | ERROR: Found 1 problems in 'check -assert'`
- `--only T,N,L --stub ... fail_reaches_up` prints `PASS L2`, while the kept `controls/fail_reaches_up.txt` (and `fail_escaped_hides.txt`) say `FAIL L2 ... ERROR: syntax error`.
- My stub `work/stubs/wd_loop` is the passing generator with a combinational loop (`wire lp = word[0] | (lp & rst)`). It gets `PASS L2 ... check -assert clean` and passes P1 to P3.
- No test of the gate covers this exit-code handling.
- **Consequence:** wrong work passes. Combinational loops, constructs Yosys refuses and its read errors all pass L2. The README's "check -assert clean, no refused construct" is false.

**3. `mutate.py` cannot tell a caught break from an uncaught one. "All 34 are caught" proves nothing. (Measured)**
- **Where:** `mutate.py` copies only the `.py` and `.json` files into `GATE_D_DIR`. With that copy, two tests always fail whatever is changed:
  - `test_only_stub_directories`, because `STUB_DIR` is built from the temporary directory;
  - `test_a_stub_that_rewrites...`, an error, because `GATE/controls` is missing.
- Any failure at all is scored KILLED, and the harness never runs the unchanged copy first to see what already fails.
- **Evidence:** I ran 16 breaks of my own on aibox (`work/stubs/wd_mutate.py`). All print "KILLED", but 10 of them leave exactly the baseline set failing (`failures=2, errors=1`), so no test saw them:
  - aligned allowed before the comma has arrived;
  - S1 ignoring `k_err`;
  - T7 checking only the RD- column;
  - the L2 latch message ignored;
  - S4's running-sum line widened by one;
  - T9 made one-sided;
  - a boolean pass line accepted;
  - output lines with extra fields accepted;
  - `aligned` allowed to fall after lock;
  - the L2 exit-code change.
- The breaks that were really caught: D3 weakened, S4 allowing a disparity of ±3, N1 counting 11-bit literals, E2 skipped, and the PRBS word bit order reversed.
- **Consequence:** the gate's tests do not guard its own judging code. A break of the kind in finding 2 goes unseen.

**4. The PRBS sync line is judged one word late. (Measured, pure function)**
- **Where:** `gatelib.py` line 502 reads `r[2] > sync_words + 1`.
- **Evidence:** a checker that first shows `synced` at cycle 9 gives no failure; cycle 10 fails. The pass line is 8, and the README says "synced by word 8".
- The unit test asserts that 9 must fail, but it sits after the assertion that fails in finding 1, so it never runs. With the count rule restored to `!=`, `test_counts` still fails because of this.
- **Consequence:** wrong work passes, at the margin of the line.

**5. The README contradicts the pass line. (Measured by reading)**
- README line 91 says `prbs_chk` "must set `synced` within 16 words of reset (`pass_lines.D.prbs_sync_words`)". `spec/targets.json` has 8, and README lines 176 and 302 say 8.
- **Consequence:** the document is false, and a builder reading line 91 would aim for the wrong figure.

**6. The table-copy literal count is trivially bypassed, and the README does not say so. (Measured on the scan)**
- **Where:** `check.py` `literal_values` counts only sized literals of exactly 10 bits.
- **Evidence:** I wrote an encoder that is a case lookup of all 536 table words. N1 fails it with `10'b` literals ("464 distinct code words"). The same lookup PASSES N1 when written as:
  - `11'b0...`
  - `12'h...`
  - plain decimal integers
  - unsized `'b...`
  - `{4'b..,6'b..}` concatenations
- The README admits only generator scripts and tables built at run time from fragments of text.
- **Consequence:** wrong work passes N1 (a table copied into the encoder). The limit is not stated: the real defence is a human reading the sources.

**7. N1's claim that a module "is not allowed to name anything outside itself" is false in Icarus. (Measured, latent)**
- **Evidence:** in `iverilog -g2001`, a module calling a task by its simple name (no dot) finds and runs the testbench's task: `calls the testbench's task ['RESULT tbx=9']`.
- Icarus refused the other upward reaches I tried: variable writes, `force`, and writes from generate blocks.
- The four testbenches define no tasks or functions today, so there is nothing to exploit now.
- **Consequence:** a limit not stated. A future testbench task or function would be callable from the parcel.

**8. "code_err and disp_err are never both 1" is not held. (Measured, pure function)**
- `judge_decoder`'s D2 branch checks only `ce != 1`. A decoder that raises both flags on all 1120 invalid pairs passes D1 to D4 with no failure.
- **Consequence:** the README's contract is not enforced, and it is not in the "does not check" list.

**9. The README's stub table is wrong for two controls.**
- It says `fail_hidden_by_comment` and `fail_hidden_by_string` make "every group that runs a testbench after the first fail too, because the block ends the run at time zero".
- The kept runs show only N1 failing (`65 passed, 1 failed`). The stub calls `$finish` only when `!$test$plusargs("stim")`, so it ends only the sweep run.
- **Consequence:** the document is false about what the controls show.

**10. `--only L` runs nothing. (Believed, by reading)**
- `check.py` line 731 loads the table only when one of the groups `NESADPR` (or T) is asked for. L is missing from that list.
- So `--only L` prints `FAIL T0` and never runs L0 to L2.

**11. Correct Verilog can fail L0. (Measured, function)**
- `modules_in` misses `macromodule enc8b10b` (it returns `{}`) and misses a `module` that follows other text on the same line.
- **Consequence:** right work fails, for legal Verilog-2001.

**12. Smaller document errors:**
- The dot rule is numbered 6 in the README's list but called "rule 5" in two places (lines 115 and 321).
- "One function, pass_line, reads each" is not true for `codes` and `disparities`. T8 reads those directly, and `check_pass_lines` does not check them, so a missing key ends in a G0 crash rather than a named P0 line.
- The gate also reads `.vh` files as sources; the README says `*.v`.

**13. The PRBS attribution should be checked against the standard. (Believed)**
- As I know it, ITU-T O.150 has no 2^7-1 pattern, and its 2^31-1 pattern is specified with an inverted output.
- The gate is self-consistent, but "x^7+x^6+1 ... of ITU-T O.150" should be checked against the document. A checker that matches the gate may not lock to test equipment's PRBS31.

**14. Limits the README does not state** (found by reading the code):
- `synced` may fall after it first rises; nothing checks it.
- `dout` may lag the line by any number of words; any window on the comma's grid is accepted.
- At W of 20 or 40, nothing requires the comma's code word to be in bits 9:0.
- D2 and the decoder's flags on an invalid word: see finding 8.

## What the gate withstood
- **The table:**
  - My own 8b/10b construction (`work/indep.py`, written independently) matches all 268 rows of `8b10b_a.mem`, flag included.
  - I checked `authority.json`'s sub-blocks entry by entry against the standard: all 32 5b/6b codes, K28, the 3b/4b codes, the K28.y codes and the alternate-7 rule. No difference.
  - The worked figures hold by arithmetic: 464 distinct words, 72 rows with one word, 141 rows with five ones, 1120 invalid pairs, 392 wrong-disparity pairs, run 5, running sum 3.
- **The vectors:** all ten match my construction in line words, end disparity, first comma bit and the PRBS7/PRBS31 words.
- **Controls:** `fail_drop_error` still fails, because the one-sided check still catches a count that is too low. `fail_latch` still fails, through the latch message.
- **N1:** the dot rule held against hierarchical names, identifiers with digits and the number exception. Icarus refused upward variable writes, `force` and generate-block writes.

## Not done or not run
- I did not rerun the other controls in full; I ran `fail_selfsync` in full and `fail_reaches_up` for T, N and L only.
- I did not build a full non-table parcel and run it through E, D, S, A and R.
- I did not rerun `fuzz_strip`, and I did not run the Linux-only test on its own.
- I did not check the O.150 text.
- Nothing I ran needed a booking: every aibox run was under 10 minutes, one at a time.

## What must change first
1. Restore `!=` in `judge_prbs_counts` and remove the `+ 1` on the sync line.
2. Make L2 fail on any non-zero Yosys exit.
3. Make `mutate.py` run the unchanged copy first and require a clean baseline. That means copying `controls/` and `stubs/`, or rooting the tests correctly. Then rerun it.
4. Fix README line 91 and the stub-table rows for the two hidden-block controls.
5. State the N1 literal-form limit and the upward task-call limit.
6. Then rerun all eleven controls; their kept runs need refreshing.
