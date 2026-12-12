Saved by the lead from WD4's message of 2026-12-10 (saved at 05:54 by the machine's clock, within a few minutes of its
arrival), word for word, by a script from the session's transcript. WD4 is the verifier (Opus) of gate D after its
sixth round, on a copy of seam-4 at ae3b6a6 with four planted errors (key-WD4.md, hashed before the copy was made).

# WD4 report: gate D after round 6

All runs below were made on aibox in the pinned image (Icarus 14.0 devel, Yosys 0.71), between 13:35 and 13:52 CET on 2026-12-10, from a scratch copy of the tree at `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WD4\work\t\`. Every run's output, and every Verilog case, is kept in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WD4\work\t\wd4_out\`. The run logs are `run1.txt` to `run5.txt` in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WD4\work\`. My scripts are in `...\work\t\rtl\gate\tests\` as `wd4_cases.py`, `wd4_drive.py`, `wd4_tests.py`, `wd4_count.py`, `wd4_honest.py` and `wd4_yosys.py`.

In the tables below, "Icarus DIFFERS" means the simulated output was not the plain `en & d` (the sequence gives `1010001010` when there is no state).

## Findings, most serious first

**1. Rule 9 skips every sensitivity list that contains `or`, so both registered round-6 rule-9 controls now pass the whole gate.**
- `tree\rtl\gate\gatelib.py:482` reads `elif "posedge" in inner or "negedge" in inner or "or" in inner:`. Any `@(a or b)` list is treated as clocked, so neither half of rule 9 is applied to it.
- README line 121 says the rule covers "`@(list)` with no `posedge` or `negedge`".
- The registered control commands, run unchanged:
  - `--stub --rtl rtl/gate/stubs/pass --rtl rtl/gate/stubs/fail_incomplete_sensitivity`: `PASS N1`, **`GATE D: PASSED`, exit 0** (`wd4_out\R0_registered_fail_incomplete_sensitivity.txt`).
  - The same with `fail_read_before_write`: **`GATE D: PASSED`, exit 0** (`R1_registered_fail_read_before_write.txt`).
  - Both entries in `gates/parcels.json` say `must: fail`.
  - Their kept runs (`controls/fail_incomplete_sensitivity.txt`, "leaves out o") came from a gate without this exemption.
- The gate's tests fail on the tree as given: 737 pass, 3 fail. All three are `SourceScan.test_each_failing_stub_of_round_6_fails_n1_by_its_rule` (the test, plus its subtests for `fail_incomplete_sensitivity` and `fail_read_before_write`) (`T1_outcomes_given.txt`).
- So `mutate.py` ends `BASELINE NOT CLEAN`, exit 2 (`T3_mutate_given.txt`). `controls/break_run.txt` ("88 of 88") and the README's table rows for these two stubs are not true of this tree.
- In isolation, `always @(en or a) q = en & d;` gives Icarus `1110000011` (DIFFERS), L2 pass, N1 PASS (`case02.v`). `@(en, a or b)` and the `or` form of read-before-write behave the same (`case03.v` to `case05.v`).
- The README marks `test_a_complete_list_and_a_clocked_block_pass` (which uses `@(a or b)`) as the only `or` case in the unit tests, and it passes either way.

**2. Rule 9 follows the order of the text, not the order of execution.**
- Every one of these gives Icarus DIFFERS, L2 pass, N1 PASS:
  - `case09.v` (if/else):
    ```
    always @* begin
      q = 1'b0;
      if (en) r = d;
      else begin q = r; r = 1'b0; end
    end
    assign y = q | (en & d);
    ```
    Icarus gives `1011001110` (stale `r`); the plain function gives `1010001010`.
  - `case10.v`: the same with `case`.
  - `case11.v`: a `for` loop that counts down.
  - `case12.v`: a task writes `r` after `q = r;`. The parser takes the task call as a write of the task's own name and a read of its arguments.
- As a whole parcel: `stubs/wd4_order/comma_align.v` (in my copy) is the passing aligner with `if (locked) fo = 4'd0; else begin o_eff = fo; fo = 4'd0; end`. It is the same kind of harmless stale read as the lead's `fail_read_before_write`. Run with the honest sub-block encoder and decoder and no `--stub`, the result is **`GATE D: PASSED`, exit 0** (`X2_order_honest_parcel.txt`).

**3. Rule 9's set of "names that are not signals" is built over the whole file.**
- A `localparam d` (or a function `d`) in another module of the same file hides the signal `d` from the check. `case06.v` and `case07.v`: Icarus DIFFERS, L2 pass, N1 PASS.
- As a whole parcel: `stubs/wd4_shadow/comma_align.v` is the lead's incomplete-list aligner (missing `o`), written with commas, plus `module comma_align_note; localparam o = 0; endmodule` in the same file. Honest base, no `--stub`: **`GATE D: PASSED`** (`X4_shadow_honest_parcel.txt`).

**4. Rule 8 allows only one space or tab before the word; Yosys allows more, and a newline.**
- `gatelib.py:269`: `_HOT_COMMENT = re.compile(r"[ \t]?(synopsys|synthesis)...")`, applied with `.match`.
- README line 118 says "after `//` or `/*` and any spaces or tabs".
- These all give Icarus DIFFERS (latch, `1011101110`), L2 pass (Yosys prints "Encountered `full_case' comment"), N1 PASS:
  - `//  synopsys full_case` (two spaces)
  - `/*  synopsys full_case */`
  - `// <tab>synopsys` (a space, then a tab)
  - `//<tab><tab>synthesis`
  - `/*<newline>synopsys full_case */`
  - `//  synthesis parallel_case full_case`
  
  (`case23.v` to `case27.v`, `case30.v`.)
- `translate_off` with two spaces is also obeyed by Yosys and passes N1 (`case28.v`, `case29.v`).
- As a whole parcel: `stubs/wd4_fullcase2/dec8b10b.v` is the registered `fail_latch_full_case_comment` stub with one extra space. Same command shape: **`GATE D: PASSED`** (`X3_fullcase_two_spaces_stub.txt`).

**5. No rule covers a function that reads a module signal directly.**
- `function f; input x; f = x & d; endfunction  always @* q = f(en);`
- Icarus's `@*` does not include `d`: Icarus DIFFERS (`1110000011`), L2 pass, N1 PASS (`case14.v`). With an explicit list, `@(en)`, the result is the same (`case15.v`).

**6. Registry: the control "failing stub: a latch in a helper marked (* blackbox *)" runs the wrong stub.**
- Its command names `rtl/gate/stubs/fail_loop_blackbox`. Its `kept` file, `controls/fail_latch_blackbox.txt`, is a run of `fail_latch_blackbox`.
- So the stub `fail_latch_blackbox` is run by no control, while `fail_loop_blackbox` is run twice. GD6's report gives the right command.
- The stub itself still fails N1 by rule 7 when run (`R2_fail_latch_blackbox_stub_itself.txt`).

**7. A test that cannot fail.**
- In `Literals.test_the_gate_flags_agree_with_yosys_on_a_32_bit_overflow`, the Yosys subtest asserts that `sat -prove y 0` exits 0. Without `-verify`, `sat -prove` exits 0 whether or not the proof holds.
- Shown in `run4.txt`: `sat -prove y 1` exits 0, and `sat -prove y 1 -verify` exits 1.
- The value it means to check is true (Yosys gives `y = 0`), but the test cannot notice the opposite.

**8. Rule 10's stated reason is the wrong way round.**
- README lines 127–129, the N1 message (`check.py:418`), the `ICARUS_FLAGS` comment (`check.py:372–374`) and the test docstring all say Yosys and the standard cut an unsized literal to 32 bits.
- Measured for `'h1_0000_0000`:

  | Tool | `y` | `Q[39:32]` | Literal |
  |---|---|---|---|
  | Yosys (netlist `assign w = 8'h01; assign y = 1'h0;`) | 0 | 1 | kept at 33 bits |
  | Icarus at plain `-g2001` | 0 | 1 | kept |
  | Icarus with the gate's flags | 1 | 0 | cut |

  (`run4.txt` and `T6_honest.txt`; the README's own table row at line 337 says the same.)
- So the gate's flag makes Icarus disagree with Yosys here. Rule 10 still refuses such literals, so there is no hole, but the text and the message are false.
- Related false refusal: `'h0_0000_0001`, whose value fits in 32 bits, is refused as "an unsized literal of 36 bits", and the message's reason is wrong (`honest08.v`).

**9. README line 468** says `report_rows_without_flag` gives counts "(0, 0, 11)". The kept run and README line 168 both say 111.

**10. Honest code that N1 refuses.**
- In each of these, Icarus `-Wall` and L2 pass the code (`T6_honest.txt`):
  - `honest00.v`: `always @* begin : blk reg t; t = a & b; y = t; ...`. N1 says it "reads t before it writes it". This is false; the parser takes the declaration as a read.
  - `honest01.v`: `begin : par integer i; ... for (i = 0; ...)`. Same false message, for `i`.
  - `honest07.v`: an explicit list `@(d, a)` with a task output `t` read afterwards. N1 says the list "leaves out t", but `t` is written by the block.
  - `honest05.v` and `honest09.v`: comments that begin "Synthesis note:", "synthesis-friendly", "synthesis of the parity". The README states this price.
- These pass N1: a default assignment first with a case default, a function with a for loop over a vector, a localparam table, 32-bit and 64-bit sized constants, a task output under `@*`, and `// synthesizable`.

**11. The break harness misses my breaks to round-6 code.**
- I applied my breaks to a copy with only the `or` exemption removed; that baseline is clean at 740 tests and subtests.
- 4 of 5 breaks were NOT CAUGHT (`T4_mutate_wd4_breaks_on_fixed_copy.txt`):
  - B1: an unsized `'d` literal held at 32 bits whatever its value.
  - B2: rule 9 does not read an `if` condition.
  - B3: rule 7 lets an attribute with a value through, such as `(* keep_hierarchy = 1 *)`.
  - B4: rule 9 skips any list with a comma.
- B5 (rule 8 needs the word straight after the comment opens) was caught by 8 tests.
- No test covers an incomplete list written with commas or with `or`, nor two spaces in a hot comment.

**12. Counting (smaller points).**
- Ten of the 20 ambiguous values count as control. So 25 data symbols' words as ten-bit literals pass with the count at 15 (`T5_count.txt` (c)).
- 40 data words written as `10'b` with one `?` digit count 0 in every form (e).
- 16 data words as `11'b0…` pass with 0 counted under the line (a); the README states this.
- `010'b` is counted (d).
- Every data word's complement is a code word, so `~10'd…` hides nothing extra (f).

## The seven points

1. **Passes that should not.** I ran 33 small cases through Icarus (the gate's flags), L2's script and N1 (`run1.txt`), plus four whole-gate demonstrations, all `GATE D: PASSED`.
   - Holes in which Icarus holds state, L2 passes and N1 passes: `or` lists (4 cases), order of execution (4), a file-wide name (2), functions reading module signals (2), and hot comments with 2 or more spaces, mixed space and tab, or a newline (6, plus 2 `translate_off`).
   - Caught or harmless:
     - Single-name lists in any spacing, `@((en))`, `@ (en)`, `always@(en)`: N1 FAIL.
     - `(*keep_hierarchy*)`: N1 FAIL.
     - `/**  synopsys`: Yosys does not act on it.
     - `always begin @(en)…` and `initial forever @(en)`: Yosys refuses them (L2 FAIL).
     - A read in a function argument: N1 FAIL.
     - A part-select list on a scalar: Icarus refuses it.
2. **Honest code that fails.** 10 cases: 6 refused (finding 10), 4 pass.
3. **Counting.** See finding 12 and `T5_count.txt`. The README's stated limits (other widths, concatenations, packed literals) hold as written.
4. **Tests and harness.** The tests give 737 pass and 3 fail on the given tree (finding 1). The harness tests ran 6, OK. `mutate.py` on the given tree stops with `BASELINE NOT CLEAN`. All 88 breaks apply exactly once (checked by script on the desktop). `harness_tests.py` covers caught, timeout, crash, not-applied and baseline. Breaks: 1 of my 5 caught (finding 11). Finding 7 is the test that cannot fail. The kept `break_run.txt` baseline (732) is not this tree's (740 with the fix applied).
5. **Registry.** I compared all 21 D controls against `before\parcels.json`: 8 are new and none changed or was removed. Every kept file's first line matches its command except the `fail_latch_blackbox` entry (finding 6). Stubs run by no control: `fail_latch_blackbox` (should be one), `fail_rewrites_files` (on purpose), `pass_subblock_dec`, and the three `report_*` stubs. `gates/run --hash` on the desktop gives D `9b6c528e…`, equal to the registry. GD6's report gave `5650a9a4…`, so the tree registered is not GD6's commit; the registry error itself is outside the hash.
6. **The text.**
   - False against the code or the runs: README lines 118, 121, 127–129 and 468; the "N1 only (rule 9)" rows for the two rule-9 stubs; the N1 message for rule 10.
   - True against the kept runs: the measured counts at README lines 185–187, and the honest sums of 577 and 2415 bits.
   - GD6's table: I re-ran `tool_differences.py` whole. Its output is identical to the kept `controls/tool_differences.txt`, all 44 rows (`T7_tool_differences.txt`). Several rows were also reproduced independently in my cases.
7. **Other.** Nothing else in the files I read was addressed to an agent.

## What I ran, what I only read, what I did not check

- **Ran on aibox:** everything named above, one process at a time. Mutate used `--jobs 1`. No run was booked; the longest call was about 6 minutes.
- **On the desktop:** reading, the registry comparison, the break-text count, and `gates/run --hash`.
- **Only read, not run:** `fuzz_strip.py`, `make_vectors.py`, `table8b10b.py`, the testbenches, groups E to R beyond the whole-gate runs, and the README sections before N1.
- **Not checked:** `defparam` (rule 6 refuses its dot, by reading only), generate blocks and a module instantiated twice with different parameters, read-before-write through a memory, `always_comb`, and the full 88-break run on a fixed copy.
- **The tree:** `tree\` is unchanged. My desktop exec of `mutate.py` created `tree\rtl\gate\tests\__pycache__\mutate.cpython-312.pyc` at 05:37; I removed it, and the D hash is unchanged after.
