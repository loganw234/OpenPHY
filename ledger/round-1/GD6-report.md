Saved by the lead from GD4's message of 2026-12-10 (saved at 05:27 by the machine's clock; it arrived between 05:24 and
05:26), word for word, by a script from the session's transcript. GD4 is the writer of gate D (Opus); this is its
report on round 6. Not yet read against its tree when saved.

# GD6 report: gate D round 6

Round 6 is built and committed as **fc5d5a0** on branch gate-D4, on top of 9459370. A and B are built. **C was not built: chance alone comes within a factor of four of the line, so the brief's stop applies and the decision is yours.** D is built, together with two further rules and an Icarus flag that came out of the search. All 198 tests and all 88 breaks pass; the passing stub and WD3's k24 decoder both end `GATE D: PASSED`.

- **Gate hash:** D `5650a9a4d47bece30627ff8e7b23f2418426e0529d74ddda5a8ffa0f4f455806`. A seam commit needs to put this hash in gates/parcels.json.
- **`gates/run --no-tests`:** one FAIL, the registry's hash for D, which that seam commit clears. Round 5's commit gave the same single FAIL.
- **Scope:** every change is inside rtl/gate/.
- **Ledger:** the entry is appended to `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\GD4.md`.
- **Booking:** B0997 (04:53 to 06:45) was released at 05:22:54. No run of mine is still going.

## A to D

**A. Second line withdrawn.**
- Removed `table_words_limit_any_form`, its note, its standing and its test.
- The any-form count is still printed on N1's line, with no line of its own.
- Tests:
  - `Authority.test_the_any_form_line_is_withdrawn`
  - `SourceScan.test_a_mix_of_forms_prints_the_three_counts`: mixed forms give 5, 3 and 15, and the third figure is the whole count.
- N1's line now reads `[code words of the table: A data words among sized ten-bit literals (line 16), B control words among them, C words among literals of every form]`.

**B. The line of 16 counts data symbols' words only.**
- Control words are counted and printed with no line.
- 20 values are a data word in one bit order and a control word in the other. I settled it this way: a value that is a control word with bit 0 sent first counts as control; any other data word counts as data.
- Tests:
  - `test_fifteen_ten_bit_data_words_pass_and_sixteen_fail`
  - `test_the_control_words_and_fifteen_data_words_pass_and_sixteen_fail`
  - `test_a_decoder_that_knows_the_24_control_words_passes`, which asserts 0 data and 24 control.
- The kept run `controls/report_dec_k24_parcel.txt` gives 66 passed, 0 failed, `GATE D: PASSED`.

**C. Rows tripwire: not built.**
- Measured first, as the brief asked, with seed 20261210:

  | Text measured | Rows found |
  |---|---|
  | Passing stub | 0 |
  | Honest parcel | 0 |
  | 2000 random 32-bit literals | 29 |
  | 200 random 64-bit literals | 21 |
  | Both together | 47 |

- There are 1630 distinct 20-bit row patterns, about 0.16% of all 20-bit values.
- Three narrower variants are also within a factor of four of 16:
  - windows at multiples of 10: 7 and 5 rows;
  - the low 20 bits only: 2 and 4;
  - multiples of 10 on literals of 29 bits or more: 7 and 5.
- **What happens to the rows copy now:**
  - WD3's rows stub is kept as a report, `report_rows_without_flag`, and N1 passes it (counts 0, 0, 111).
  - The widths report names it: `269 of 29 bits`.
  - The README states the limit.

**D. Attributes and synthesis comments refused, plus what the search found.**
- **Rule 7:** no `(*`, except the `(*)` of a sensitivity list.
- **Rule 8:** no comment whose first word is `synopsys` or `synthesis`, in any case.
- **Rule 9:** in a block with no clock, an explicit sensitivity list must name every signal the block reads, and no variable may be read before the block first writes it.
- **Rule 10:** no unsized literal wider than 32 bits.
- **Flag:** every compile now runs with `-g2001 -gstrict-expr-width`.
- **Widths report:**
  - an unsized literal is counted at its true width (5360 bits in WD3's stub);
  - each width that occurs 16 or more times is listed;
  - the "thousands of bits" sentence is gone (honest files sum 577 to 2415 bits).
- **WD3's three attribute stubs** became failing controls (`fail_loop_keep_hierarchy`, `fail_loop_blackbox`, `fail_latch_blackbox`). Each held a real difference: Icarus held state and L2 passed.

## The item-4 tries

Measured in the image; the whole output is kept in `controls/tool_differences.txt`. "Holds" means Icarus held state. After the new rules and the flag, **every case where Icarus holds state and L2 passes is N1 FAIL**.

| Tried | Icarus | L2 | Difference? What holds it |
|---|---|---|---|
| `(* keep_hierarchy *)` helper with a loop | holds | pass | yes: rule 7 |
| `(* blackbox *)` helper with a loop or a latch | holds | pass | yes: rule 7 |
| `(* whitebox *)` helper with a loop or a latch | holds | pass | yes: rule 7 |
| `(* nolatches *)` helper with a latch | holds | pass | yes: rule 7 |
| `(* full_case *)` on an incomplete case | holds | pass | yes: rule 7 |
| `synopsys`/`synthesis full_case` comments (7 spellings) | holds | pass | yes: rule 8 |
| `translate_off` around a second driver | no state | pass | Yosys drops code Icarus runs: rule 8 |
| Incomplete sensitivity list (2 cases) | other | pass | yes: rule 9 |
| Read before write in `always @*` | other | pass | yes: rule 9 |
| `generate` on `(2147483647+1) > 0` | at plain `-g2001`, the other branch from Yosys | pass | yes at plain `-g2001`: the flag |
| `generate` on an unsized literal over 32 bits | holds | pass | yes: rule 10 |
| `keep_hierarchy` with a latch; `(* keep *)`; `(* lib_whitebox *)` | holds | FAIL | no |
| `translate_off` around a latch | holds | FAIL | no |
| `parallel_case` alone; capitalised or not-first-word comments | holds | FAIL | no |
| `// pragma translate_off` | holds | FAIL | no |
| Empty helper module | holds | FAIL | no |
| `specify` block | holds | FAIL | no |
| Parameter overridden by name | holds | FAIL | no |
| `generate` on `< 0`, a real, signed vs unsigned, `7/2`, `1<<40` | holds | FAIL | no |
| `initial` setting a register | no state | pass | no |
| `initial forever` | no state | FAIL | no |
| `1'bx` in a branch | x | pass | no |
| `casez` | holds | FAIL | no |
| `` `ifdef SYNTHESIS `` | — | — | not tried; rule 4 refuses the backtick |

## N1's counts on every stub

Counts are data words / control words / words of any form.

| Run | Counts | Result |
|---|---|---|
| All 18 runs on the passing stub with one file swapped in, except `fail_unsized_packed` | 0/0/2 | — |
| `report_subblock_enc` | 0/0/6 | — |
| `report_subblock_parcel` | 0/0/5 | PASSED |
| `report_dec_k24_parcel` | 0/24/27 | PASSED |
| `fail_unsized_packed` | 0/0/6 | N1 FAIL, rule 10 |
| `report_packed_copy` | 0/0/6 | widest literal 5360, a sized literal |
| `report_concat_copy` | 0/0/0 | — |
| `report_rows_without_flag` | 0/0/111 | — |
| WD3's over-second-line stub | 15/0/125 | pass (desktop only; not in the tree) |

## Tests and harness

- **Unit tests:** `Ran 198 tests in 7.077s` / `OK`.
- **Harness tests:** `Ran 6 tests in 4.115s` / `OK`.
- **Break run** (05:17:15 to 05:22:32), kept in `controls/break_run.txt`:
  - first line: `baseline: 732 tests and subtests pass on the unchanged copy, 0 fail, 0 skipped`
  - last line: `88 of 88 breaks caught`
  - no TIMEOUT, CRASHED or NOT APPLIED.

## Kept runs

All 27 kept runs were remade, because N1's line and the widths report changed in every one.
- `fail_escaped_hides` and `fail_reaches_up` were remade a second time: a failed compile now names the gate's Icarus flags instead of `-g2001` alone.
- The seven new failing controls fail N1 only (65 passed, 1 failed). The one exception is `fail_unsized_packed`: 48 passed, 18 failed. The gate's flags cut its literal to 32 bits, so E1, S1, S3 and S4 at widths 10 and 40, and R2 at all 10 rates fail too.
- `fail_rewrites_files` fails N1 only. The four files it rewrites were restored from copies, and their checksums match.

## Registry entries (in full)

Each failing control below has the same shape; only the name and the stub differ:
`{"name": NAME, "command": ["rtl/gate/check.py", "--stub", "--rtl", "rtl/gate/stubs/pass", "--rtl", "rtl/gate/stubs/STUB"], "must": "fail", "kept": "rtl/gate/controls/STUB.txt"}`

| STUB | NAME |
|---|---|
| `fail_loop_keep_hierarchy` | "failing stub: a loop in a helper marked (* keep_hierarchy *)" |
| `fail_loop_blackbox` | "failing stub: a loop in a helper marked (* blackbox *)" |
| `fail_latch_blackbox` | "failing stub: a latch in a helper marked (* blackbox *)" |
| `fail_latch_full_case_comment` | "failing stub: a latch hidden from Yosys by // synopsys full_case" |
| `fail_incomplete_sensitivity` | "failing stub: an incomplete sensitivity list in the aligner" |
| `fail_read_before_write` | "failing stub: a variable read before it is written in the aligner" |
| `fail_unsized_packed` | "failing stub: the table as one unsized literal of 5360 bits" |

The one new passing control:
`{"name": "passing parcel: sub-block encoder and WD3's decoder that knows the 24 control words", "command": ["rtl/gate/check.py", "--rtl", "rtl/gate/stubs/pass", "--rtl", "rtl/gate/stubs/pass_subblock_enc", "--rtl", "rtl/gate/stubs/pass_subblock_dec_k24"], "must": "pass", "kept": "rtl/gate/controls/report_dec_k24_parcel.txt"}`

Two kept files have no registry entry:
- `report_rows_without_flag` is a part run (`--only N`), so it gives no verdict.
- `tool_differences.txt` comes from a script, not from the gate's own command.

## Where the brief did not fit

- **C** was stopped on chance, as above.
- **The 32-bit overflow** is fixed by an Icarus flag (`-gstrict-expr-width`), not by a change to L2's script, because it is Icarus that differs from Yosys and the standard there. The flag in turn made wide unsized literals differ, which rule 10 now refuses.
- **Rules 9 and 10 are new rules the brief did not name.** They came out of the item-4 search.
- **`translate_off` has no hiding stub.** In my tries either L2 failed or there was no state to hide.
- **The stubs are named `fail_*`**, not the brief's `wd3_*` names.
- **L1's PASS line still says "iverilog -g2001".** I left it alone so as not to change a pass line.
- **Ambiguous words:** 20 values are a data word in one bit order and a control word in the other; my rule for them is given under B.

## What is unverified

- That no other Yosys/Icarus difference exists. The search covers only the cases in the table.
- The chance figures for C were measured on the desktop with a script, not in the image.
- WD3's over-second-line count (15/0/125) was measured on the desktop only; that stub is not in the tree.
