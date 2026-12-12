Saved by the lead from GD4's message of 2026-12-10 (received about 04:18), word for word, by a script from the
session's transcript. GD4 is the writer of gate D's fourth and fifth rounds; this is its report on the fifth
(brief-GD5.md, after verifier WD2).

# GD4 report: gate D round 5

All seven items in brief-GD5.md are done. The tests, the harness tests and the break run all pass on the final tree, and every kept run was remade from it.

**Commit:** `9459370` on branch gate-D4 (parent `a0a2d73`). The commit message ends with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`, as the coordinator corrected. The ledger entry is appended to `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\GD4.md`.

**New hash** (`python -I -B gates/run --hash`): `D cee4ae4d7a08160ecb5e81caec5895b781eff394d75b5f3f4ac36c7a6a1c011c`. `gates/run --no-tests` gives one FAIL, the expected one: the registry still holds the old hash for D.

## Registry entries for the lead
```json
{ "name": "failing stub: a combinational loop through a helper module (WD2)",
  "command": ["rtl/gate/check.py", "--stub", "--rtl", "rtl/gate/stubs/pass", "--rtl", "rtl/gate/stubs/fail_loop_through_helper"],
  "must": "fail", "kept": "rtl/gate/controls/fail_loop_through_helper.txt" }
```
There are three new report runs, not controls. Register them only if reports belong in the registry:
- `report_packed_copy.txt`: `--rtl rtl/gate/stubs/report_packed_copy --only N`
- `report_subblock_parcel.txt`: `--rtl rtl/gate/stubs/pass --rtl rtl/gate/stubs/pass_subblock_enc --rtl rtl/gate/stubs/pass_subblock_dec`. This run ends `GATE D: PASSED`.
- `break_run.txt`: written by `mutate.py --keep`.

## Break run (aibox, 04:10:59 to 04:14:51, written by `--keep` to `controls/break_run.txt`)
- Baseline: `baseline: 659 tests and subtests pass on the unchanged copy, 0 fail, 0 skipped`
- Last line: `75 of 75 breaks caught`, exit 0.
- No break came out TIMEOUT, CRASHED or NOT APPLIED, so the list did not need changing under the new rule.
- 11 breaks are new and 4 were rewritten to the new literal code.

## Tests' last lines (aibox, final tree)
- Gate tests: `Ran 183 tests in 6.261s` / `OK`
- Harness tests: `Ran 6 tests in 4.151s` / `OK`. These are in `tests/harness_tests.py`, with no `test_` prefix so they don't run inside every break. Each states the last line and exit code it expects:

| Case | Last line | Exit |
|---|---|---|
| Break caught | `1 of 1 breaks caught` | 0 |
| Break hangs (TIMEOUT) | `0 of 1 breaks caught` | 1 |
| Break kills the run (CRASHED) | `0 of 1 breaks caught` | 1 |
| Text not found (NOT APPLIED) | `0 of 1 breaks caught` | 1 |
| Baseline has a failing test | `BASELINE NOT CLEAN: 1 tests do not pass on the unchanged copy: t.one` | 2 |
| Baseline does not run to the end | `BASELINE NOT CLEAN: the tests did not run to the end on the unchanged copy` | 2 |

The time limit is 5 times the unchanged run's time, measured in the run, with a floor of 30 s. In the cited run that came to 30 s, from a baseline of 4.7 s.

## Controls (all remade, aibox, two at a time; no carriage returns)

| Run | Passed / failed | What fails |
|---|---|---|
| pass_stub | 66/0, PASSED, 109 s | none |
| fail_encoder_entry | 60/6 | E1, S1, S3, R2 |
| fail_dropped_error | 60/6 | P3 |
| fail_self_sync_checker | 60/6 | P3 |
| fail_latch | 65/1 | L2 only |
| fail_comb_loop | 65/1 | L2 only |
| **fail_loop_through_helper** | 65/1 | L2 only: `Found 1 problems in 'check -assert'` in all 6 generator configurations |
| fail_hidden_by_comment | 65/1 | N1 |
| fail_hidden_by_string | 65/1 | N1 |
| fail_reads_table | 65/1 | N1 |
| fail_reaches_up | 45/21 | N1, plus others by accident (as before) |
| fail_escaped_hides | 45/21 | N1, plus others by accident (as before) |
| fail_forged_row | 63/3 | N1, E1, E2 |
| fail_rewrites_files (evidence only) | n/a | N1 only |
| report_concat_copy | N1 passes | none |
| **report_packed_copy** | N1 passes | none; widths line `enc8b10b.v 6349 bits (widest 5360)` |
| report_subblock_enc | N1 and E pass | none |
| **report_subblock_parcel** | 66/0, PASSED, 86 s | none |

The passing stub passes L2 with `flatten`; its L2 line now says "check -assert clean on the flattened design".

Flattening changes no other check: only L2's Yosys script contains it, and every other group uses the simulator.

What L2 still cannot see is in the README: a loop that exists only where the testbench joins two of the five modules (each is synthesised as its own top), and anything that is not netlist structure.

## N1 counts (ten-bit line of 16, any-form line of 116)

| Sources | Ten-bit | Any form |
|---|---|---|
| Passing stub (`pass`) | 0 | 2 |
| `pass_subblock_enc` alone | 0 | 5 |
| `pass_subblock_enc` overlaid on `pass` (kept run) | 0 | 6 |
| Honest parcel: sub-block encoder and decoder, plus the passing stub's aligner, generator and checker | 0 | 5 |
| Largest honest design I would defend: the honest parcel, plus a control encoder writing the 12 control words in one column with inversion, plus a detector for both K28.5 words | 13 | 16 |

- Both counts are on N1's line in every run, stub mode included.
- The rows above come from a short desktop script. The tests and kept runs ran on aibox.
- Tests confirm:
  - The 12 control characters in both disparities give 24 and fail the first line.
  - One column plus an inversion gives 12 and passes.
  - Ten-bit literals: 15 pass and 16 fail.
  - In plain decimals: 115 pass and 116 fail.
  - 60 eight-bit constants that are code words pass. Round 4's rule failed them.
- The 116 is in authority.json, marked as the lead's assumption (standing "assumed"). `Authority.test_the_any_form_line_is_a_quarter_of_the_table` recomputes it as 464 // 4.

## Finding 8: WD2 was right, five control bytes are code words
The test `Authority.test_which_control_bytes_are_code_words` counts them from the table: 5C, 7C, 9C, BC and DC.
- In the testbenches' bit order: 7C, 9C, BC, DC.
- In the other order: 5C, 9C, BC, DC.

My earlier count of four was wrong because of the bug below.

## Found that the brief did not ask for
- **Round 4's N1 never counted the other bit order.** It reversed the word's string and read it back, which gives the same number. With both orders there are 550 code word values, not 464. The new `table_word_values` counts both. A test (`test_the_other_bit_order_is_counted`) and a break hold it.
- **fail_rewrites_files wipes authority.json, including uncommitted edits.** After its run I restored authority.json from git and applied my round-5 edit again. Anyone running it with uncommitted edits to the four files it rewrites will lose them.
- **I added an honest sub-block decoder**, `stubs/pass_subblock_dec/`. Its model was checked against the table on all 2048 (word, disparity) pairs before the file was written. With `pass_subblock_enc` it makes a parcel with no table that passes the whole gate without `--stub`.
- **The run-time line in the README is updated** from this round's runs: 64 to 109 s for a failing stub, 109 s for the passing one.

## Not done or not run
- I did not edit `gates/parcels.json`, `spec/`, `tests/`, `env/` or `gates/run`.
- The `old_scan_*` kept runs were not remade. They are runs of the gate before round 2, kept as evidence.
- There is no real-Yosys unit test for `flatten`. The unit test checks the script with a stand-in for Yosys; the real Yosys evidence is the kept runs.
- The largest honest count, 13 and 16, comes from a desktop script, not from a stub or a kept run.

The aibox booking B0989 is released. I never had more than two processes running there.
