Saved by the lead from WD2's message of 2026-12-10 (received about 03:36), word for word, by a script from the
session's transcript. WD2 is the second verifier of gate D, after the gate's fourth round. Its copy held four
planted errors (key-WD2.md); it was not told how many or where. Its findings 1, 2, 3 and 5 are the four plants,
and its finding 4 follows from them. Findings 6 to 9 are of the mended gate as it is.

Do not use gate D as it stands. The mend of the decoder's two flags (finding 8) is missing from the code, and the gate's own tests fail on this tree. The break harness would also have scored that missing mend as caught, because it counts a break whose text does not apply as caught.

## Findings, most serious first

**1. D2 was not tightened, though the README and history say it was. Wrong work passes. (Measured)**
- **Where:** `rtl/gate/gatelib.py` line 340 still reads `if ce != 1:`. The README (lines 72-73, 188, 433-434) says a word in neither column must give `code_err` 1 and `disp_err` 0.
- **Evidence, my wrong work:** I built `wd2_both_flags`, the passing decoder with `disp_err = e[9] | code_err`, so it raises both flags on a bad word. `--stub --rtl stubs/pass --rtl wd2_both_flags --only D` prints `PASS D2 1120 (word, disparity) pairs whose word is in neither column give code_err and not disp_err`. That line is false of what it just passed.
- **Evidence, the gate's tests:** the run ends `FAIL: test_code_error_flagged_as_both ... AssertionError: [] is not true` and `Ran 172 tests ... FAILED (failures=2)`.
- **Evidence, the harness:** the two breaks in `mutate.py` lines 31-32 look for `if (ce, de) != (1, 0):`, which occurs 0 times in `gatelib.py`.
- **Consequence:** wrong work passes, and the document is false.

**2. `mutate.py` counts a break that does not apply as caught. (Measured)**
- **Where:** `rtl/gate/tests/mutate.py` line 132 returns `"NOT APPLIED ... not caught", True`, so the break is added to the caught count. Its own head and README line 356 say such a break is not caught.
- **Evidence:** I added four test breaks of my own to a scratch copy (`work/F`), with finding 1 fixed so the baseline was clean. The run printed `baseline: 611 tests and subtests pass ... 0 fail, 0 skipped`. It then printed `NOT APPLIED WD2PROBE text absent ...: not caught`, yet the last line was `67 of 68 breaks caught` (MUTEXIT 1). The only break counted as missed was my no-op change.
- On the tree as given, the two D2 breaks are exactly such non-applying breaks. Had the baseline been clean, they would have been scored as caught, so the harness would have hidden finding 1.
- **Consequence:** the harness can say "N of N" while a mend is absent. This is the same kind of failure as WD's finding 3.

**3. N1's limit is off by one against the README. Wrong work passes. (Measured)**
- **Where:** `check.py` line 384 reads `if len(found_words) > sc["table_words_limit"]` with a limit of 16. README line 128 says "16 or more distinct ones fail N1".
- **Evidence, my wrong work:** `wd2_sixteen_words`, an encoder that copies 16 code words of the table, gives `PASS N1 ... 16 distinct code words ... (line 16)`. With 17 words it fails.
- **Evidence, the gate's tests:** `FAIL: test_fifteen_table_words_pass_and_sixteen_fail (n=16) 'PASS' != 'FAIL'`.
- **Consequence:** wrong work passes at the line, and the document is false.

**4. The README claims a clean tree that this tree is not. (Measured)**
- **Where:** README lines 340 and 357-358 say 172 tests and `baseline: 611 ... pass` / `64 of 64 breaks caught` "on the tree of this commit".
- **Evidence:** on this tree, `mutate.py` prints `BASELINE NOT CLEAN: 3 tests do not pass on the unchanged copy: ...test_code_error_flagged_as_both; ...test_fifteen_table_words_pass_and_sixteen_fail; ...(n=16)` and exits 2. The unit tests end `FAILED (failures=2)`.
- **Consequence:** the document is false. The kept runs could not show findings 1 and 3, because both only matter outside the registered stubs.

**5. The README gives the wrong figure for the comma lock. (Measured by reading)**
- **Where:** README line 80 says `aligned` must be 1 "by cycle `t_c + 5` (`pass_lines.D.comma_lock_words`)". `spec/targets.json` has `comma_lock_words: 4`, and README lines 193 and 368 say 4. The code uses `tc + lock_words`, which is 4.
- **Consequence:** the document is false. A builder reading line 80 would aim one word late and fail A1 and A2.

**6. The scan misses a whole-table copy written as one wide literal, and the README does not say so. (Measured)**
- **Evidence, my wrong work:** `wd2_packed` is an encoder holding all 536 code words as one `5360'h...` localparam, read with `TBL[at +: 10]`. Without `--stub`, `--only N` gives `PASS N1 ... 5 distinct code words`. With the passing decoder in stub mode, `--only E` gives `PASS E1` and `PASS E2`.
- **What the README says:** its list of what the count cannot see (lines 134-140, 280-282) names concatenations, arithmetic, wide literals whose high bits are dropped, run-time text and generator scripts. It does not name a packed table indexed by part-select, which is the simplest complete copy. The 30-bit row check does not catch it either.
- **Consequence:** wrong work passes N1, and the limit is stated narrower than it is.

**7. L2 does not see a combinational loop that runs through a helper module. (Measured)**
- **Evidence, my wrong work:** `wd2_loop_through_helper` is the `fail_comb_loop` generator with the loop passed through a one-line helper module. `--only L,P` gives `PASS L2 ... check -assert clean` and `PASS P1`, `PASS P3`.
- **Why:** `check -assert` runs without `flatten`, so it looks inside one module at a time.
- **What the README says:** line 303 says Yosys finds "a loop (check -assert)", and the `fail_comb_loop` control suggests loops are covered.
- **Consequence:** wrong work passes, and the limit is not stated.

**8. Smaller document errors. (Measured)**
- README line 130 says four of the twelve control bytes are code words (7C, 9C, BC, DC). By my count from the table, there are five: 5C (92) is one as well.

**9. Believed, by reading:**
- N1's word count is taken over all of the parcel's sources together. 110 of the values 0 to 255 are code words in one bit order or the other. An honest parcel that compares 10-bit K-character words in its decoder (8 words), names the control bytes in its encoder (5) and holds a few comma words in its aligner could reach 16. Right work could then fail, and the README does not warn of it.
- `mutate.py` runs each copy's tests with no timeout, so a break that makes a test hang stops the harness forever.

## What the gate withstood (Measured unless marked)
- **Other mends, each with a test:** `--only L` runs L0 to L2 (finding 10), and `macromodule` and a `module` after other text on its line are found (finding 11). `codes` and `disparities` go through `pass_line` and `check_pass_lines` (finding 12), and a testbench that defines a task fails by name (finding 7). Each is caught by a named test in the `work/F` harness run.
- **Harness rewrite:** it copies the whole gate, requires a clean baseline (exit 2 and a named list otherwise), and names the tests that catch each break.
  - With findings 1 and 3 patched in a scratch copy, all 64 of its own breaks were caught. These include all of WD's breaks, the L2 exit-code break and the one-sided synced break.
  - A break that kills the tests prints `CAUGHT ... (the tests did not run to the end: no output)`. A no-op break prints `NOT CAUGHT`.
- **Registered controls, run fresh on aibox:** `pass` (66 passed, PASSED), `fail_comb_loop` (L2 only), `fail_selfsync` (6 × P3) and `fail_drop_error` (6 × P3). Their last lines and FAIL lines match the kept runs.
- **Kept runs read against the README's stub table:** the two hidden-block rows are now right.
- **N1's literal forms:** widened as described, with tests.
- **PRBS7 sense:** my walk over one period gives a longest run of 7 ones and 6 zeros, as the README says.

## Not checked or not run
- **Controls not rerun:** `fail_enc_entry`, `fail_latch`, the hidden-block, reaches-up, escaped-hides, forged-row and reads-table controls; for these I only read the kept runs.
- **Not run:** `fuzz_strip`, and a full non-table parcel.
- **O.150 attribution:** I could not check it. The README says an agent of the lead's read the document, which I cannot confirm.
- **Booking:** no run lasted 10 minutes, so none was booked.

`tree\` is as I received it. My stubs (`wd2_*`) and `wd2_runs.sh` were put in it only for one run and are removed. My scripts, stubs and run outputs are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WD2\work\`, and the patched scratch copy is `work\F`.

## What must change before the gate is used
1. Set D2 to `(ce, de) != (1, 0)`.
2. Change N1's limit to `>=` (or change the README and the test to say 17).
3. Make `mutate.py` line 132 return `False`, then rerun it and check that the baseline is clean.
4. Fix README line 80 to t_c + 4, and the count of control bytes that are code words.
5. Add to the README's "cannot see" list the packed wide-literal table, and loops through a helper module (or add `flatten` before `check -assert`).
6. Refresh the claimed baseline and break-count lines from a run on the final tree.
