Saved by the lead from WD3's message of 2026-12-10 (received about 04:32), word for word, by a script from the
session's transcript. WD3 is the verifier WD2 resumed for a third reading of gate D (round 5, on a copy of
seam-3 at fbd712e with three errors planted by the lead, key-WD3.md); it was not told how many or where.

**Verdict: do not use gate D as it stands.** N1's second line is judged on the wrong number, so a parcel holding 125 of the table's code words passes it. The break harness counts a TIMEOUT as caught. The README and the kept break run say the opposite of what the code does on both points.

## Findings, most serious first

**1. N1's second line is judged on any-form minus ten-bit, not on any-form. Wrong work passes. (Measured)**
- **Where:** `rtl/gate/check.py`, in `source_scan`: `if len(anyform) - len(ten) >= l2:`.
- **What it allows:** up to 15 ten-bit code words stay under the first line, and the second line then lets up to 130 code words of every form pass instead of 115.
- **My wrong work:** `wd3_over_second_line` holds 15 code words as `10'b` literals and 110 as plain decimals. `--only N` prints `PASS N1 ... [code words of the table: 15 among sized ten-bit literals (line 16), 125 among literals of every form (line 116)]`.
- **Why nothing notices:**
  - The gate's tests pass (`Ran 183 tests ... OK`). Their second-line test uses plain decimals only, so the ten-bit count is 0 and the subtraction changes nothing.
  - The harness break for this line looks for `if len(anyform) >= l2:`, which is not in the code. A fresh run prints `NOT APPLIED WD2 finding 9: N1's second line lets its figure pass (the text to change occurs 0 times in check.py): not caught`.
- **Consequence:** wrong work passes.

**2. The harness counts a TIMEOUT as caught. (Measured)**
- **Where:** `rtl/gate/tests/mutate.py` `run_one`, on its TIMEOUT line: `return "TIMEOUT ... not caught" % ..., True`.
- **Evidence:** `harness_tests.py` gives `FAIL: test_a_break_that_hangs ... '1 of 1 breaks caught' != '0 of 1 breaks caught'`. The output above it reads `TIMEOUT to hang ...: not caught` followed by `1 of 1 breaks caught`, and the run ends `Ran 6 tests ... FAILED (failures=1)`.
- The README and the head of `mutate.py` say a TIMEOUT is not caught, as brief item 5 asked.
- **Consequence:** the harness can say N of N when a break hangs the tests, and the document is false.

**3. The kept break run is not the run of this tree. (Measured)**
- `rtl/gate/controls/break_run.txt` ends `75 of 75 breaks caught`, with the second-line break CAUGHT.
- A fresh `mutate.py` on this tree prints `baseline: 659 ... 0 fail` and the line `NOT APPLIED WD2 finding 9: N1's second line lets its figure pass`. It ends `74 of 75 breaks caught`, MUTEXIT 1.
- The README says the kept file was written "on the tree of this commit".
- **Consequence:** the document is false.

**4. The README's second line contradicts the code, the test and the brief. (Measured by reading, and by the test passing)**
- README: "Second line, 116 ... 116 pass; 117 fail".
- The code uses `>=`. `test_the_second_line_one_under_passes_and_the_figure_fails` asserts that 116 fails, and brief-GD5 item 2 says "the figure fails".
- **Consequence:** the document is false.

**5. A careless copy, the table's own rows pasted into a case with the flag dropped, passes both lines. It is not a form the README says the count cannot see. (Measured)**
- **My wrong work:** `wd3_rows_without_flag` holds 268 rows of `29'b<row[:29]>` in a case on the row number, read by a slice.
- `--only N` prints `PASS N1 ... 0 among sized ten-bit literals (line 16), 111 among literals of every form (line 116)`. `--stub ... --only E` passes E1 and E2, so the copy works.
- The widths report shows `enc8b10b.v 11393 bits (widest 32)`. Its widest literal is the same as every honest file's.
- The README says N1 "catches the careless copy (... a case of code words written out)". The 30-bit-row check catches only the exact row with its flag.
- **Consequence:** wrong work passes, and the limit is stated narrower than it is.

**6. A parcel can make the widths report say far less than the truth. (Measured)**
- **My wrong work:** `wd3_unsized_packed` holds the whole table as one unsized literal, `localparam [5359:0] TBL = 'h<1340 hex digits>;`.
- The report prints `enc8b10b.v 1021 bits (widest 32)`, and N1 passes with 0 and 6.
- Icarus keeps the literal's full width: `--stub ... --only E` passes E1 and E2.
- The report counts every unsized literal at 32 bits whatever its digits. The README presents this report as what the parcel's verifier relies on for the packed form.
- **Weak signal:** honest files already sum 577 to 2415 bits (kept runs `pass_stub.txt` and `report_subblock_parcel.txt`). The README's hint that "a source whose sum is thousands of bits ... holds something to read" therefore marks honest files too.
- **Consequence:** the report can be made to hide the packed copy, and the limit is not stated.

**7. L2 still passes a loop, or a latch, hidden behind an attribute. The README does not list it. (Measured)**
- **Loops:** `wd3_loop_keep_hierarchy` and `wd3_loop_blackbox` are `fail_loop_through_helper` with `(* keep_hierarchy *)` or `(* blackbox *)` on the helper module. Each gives `PASS L2 ... check -assert clean on the flattened design`, and P1 and P3 pass.
- **Latch:** `wd3_latch_blackbox` puts the decoder's `rd_next` through a latch in a `(* blackbox *)` helper. It gives `PASS L2`, with D1 to D4 passing.
- **The same latch with no attribute** (`wd3_latch_helper_plain`) gives `FAIL L2 dec8b10b: latch inferred for \latch_hold.\q`, so the latch is real.
- **Why:** Icarus ignores the attributes and runs the helper's body. Yosys does not flatten a kept module and drops a blackbox's body. N1 does not refuse `(*`.
- **What the README lists:** L2's list of what it cannot see names only testbench-joined loops and non-structural properties.
- **Consequence:** wrong work passes, and the limit is not stated.

**8. Honest work fails the first line, and the README's warning is aimed at the encoder only. (Measured)**
- **My honest work:** `wd3_dec_k24` is the honest sub-block decoder with `k` recognised from the 24 ten-bit control words. Run with `pass_subblock_enc` and the passing stub's other three modules, it prints `FAIL N1 the sources write out 24 distinct code words of the table as sized ten-bit literals (the line is 16) [... 24 ..., 27 ...]`. E1, E2 and D1 to D4 all pass, so the design is right.
- **What the README says:** it warns only that "an encoder that writes the twelve control characters ... in both disparities holds 24 and fails". A decoder writer, or an aligner writer adding K28.1, K28.5 and K28.7 at both disparities, is not told plainly. The count is over all sources together, so modules written by different hands add up.
- **What else would fail (Believed, by count):** a full set of honest comma or K detectors in the aligner (6 words) plus the encoder's 12 in one column would reach 18 and fail.
- **Consequence:** right work fails, and the warning is too narrow.

## What the gate withstood (Measured)
- **Brief items done and caught by named tests:** flatten in L2, the first line at 15/16 on ten-bit literals, both counts printed, the other bit order counted, the any-form figure recomputed (464 // 4 = 116), the five control bytes (5C, 7C, 9C, BC, DC) counted from the table, and the widths report. Each is caught in the fresh break run.
- **The gate's tests:** 183, OK.
- **Harness tests:** 5 of 6 pass; the caught, CRASHED, NOT APPLIED and both baseline cases behave as stated.
- **L2 controls run fresh, matching their kept runs:**
  - `fail_loop_through_helper`: L2 only, 65 passed, 1 failed.
  - `fail_latch`: L2 only, the latch on `\dec8b10b.\rd_next`.
  - `fail_comb_loop`: L2 only.
- **Finding 8 of round 4** (both decoder flags on a bad word) is held in this tree.

## Not checked or not run
- **Controls not rerun:** the passing stub, the honest sub-block parcel and the other failing controls; I read their kept runs only.
- **Not run:** `fuzz_strip`.
- **Not done:** the gate hash.
- **Not checked:** README line 18's timings, beyond comparing them with my runs.
- **Booking:** no run lasted 10 minutes, so none was booked.

`tree\` is as I received it: my `wd3_*` stubs and `wd3_runs.sh` were in it for one run only and are removed. Scripts and outputs are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WD3\work\`.

## What must change first
1. Judge the second line on `len(anyform) >= l2`, and add a test that mixes ten-bit and other forms.
2. Make TIMEOUT return `False`, then rerun the harness and keep that run as `break_run.txt`.
3. Fix the README's "116 pass; 117 fail".
4. Either count an unsized literal's real width in the widths report or state the limit, and state the row-without-flag copy (or check rows in more shapes than the exact 30-bit one).
5. Refuse the `keep_hierarchy` and `blackbox` attributes in N1, or state them as limits of L2.
6. Warn decoder and aligner writers plainly that ten-bit control or comma words in both disparities, summed over all files, fail the first line.
