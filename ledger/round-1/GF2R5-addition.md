Saved by the lead from gate F2's writer's last message of 2026-12-11 (its notice after the lead's message
that the desktop window was lifted; saved at the time the ledger's entry for it gives), word for word. It
is the ADDITION to GF2R5-report.md: the three steps that report left undone (the kept controls split into
controls/, the README's kept-run figures, the commit with its hashes and figures table). Final commit by
its word: fb5ac77 on branch gate-F2, standing on the seam as it was at a0c5959. A claim, not evidence:
nothing in it has been run or read against the files by the lead yet. The whole break harness and run B of
the controls at fb5ac77 are the lead's and are held: gate F2 does not hold the seam. Its hashes are cut
(marked) from any copy a verifier is given, and so is its last section, "For the lead only". The report's
"&lt;", "&gt;" and "&amp;" are as the message carried them.

# GF2R5 addition: the round finished

All three steps the lead left me are done, and the short check run on the final commit passed. The final commit is **fb5ac77** on branch `gate-F2`, which stands on seam a0c5959 (merge dcaa10a). Nothing was pushed.

## What each step changed

1. **`controls/` now holds run A.** `split.py` cut run A's four outputs out of `t7.txt`, run at 7deb135 between 14:44:21 and 15:18:16 +0100. Each file runs from its `=== control S` line to its `=== end S` line, and each ends on its `GATE F2:` line.

   | File | Lines | Last line | Change |
   |---|---|---|---|
   | `pass.txt` | 49 | `GATE F2: PASSED` | 16 lines changed |
   | `fail_half_gain.txt` | 49 | `GATE F2: NOT PASSED` | 16 lines changed |
   | `fail_small_pair.txt` | 47 | `GATE F2: NOT PASSED` | 14 lines changed |
   | `fail_speaks.txt` | 11 | `GATE F2: NOT PASSED` | unchanged |

2. **The README's kept-run figures now come from run A.**
   - Line 36: 748 s (GF2R4's run took 848 s).
   - Lines 260 to 267 (what 5a shows):
     - control input 1.585 mV;
     - the fit's prediction at 25 mV: 106.4 ps;
     - rms residual 45.39 ps;
     - 456.3 against 437.9 ps, 18.4 ps apart, band 30.8 ps;
     - `fail_half_gain` missed by 112.6 ps against a band of 96.1 ps.
   - Line 561 (the tau limit): 45.39 and 106.4.
   - Line 574 (pass row): 1.585 mV; 437.9 against the fit's 456.3, after the line.
   - Line 575 (`fail_half_gain` row): 605.2 against 717.7; 1.717 mV.
   - Lines 579 to 586: the kept runs are now named as GF2R5's run A at 7deb135. Against GF2R4's kept runs under `steady()`, `fail_speaks` is the same. The other three differ only in check 2's balance, ladder and tau lines and in 5a's lines. Run B is the lead's.
   - Line 591: tau 123.02.
   - Plant line 37 is untouched.

3. **Committed and checked.** Commit fb5ac77, then the hashes and the figures script.
   - The hashes, taken by `GF2R2/hashes.py` with `gates/run`'s own functions:
     - `gate_sha256` 593cd8ac7ddf60c32e118c8275a92391d9127c4768ae763f835da7ed6d931ba4
     - `pass_lines_sha256` ea01c0c8245120c576376fc2e73e87ecbaf77dce09f21c604f79d54d22246788
   - `figs.py` against d2092f9 found 59 lines with figures. The table below has 59 rows.

## Figures table

The script skips the bare integers 0 to 6.

| README line | Figures | Source, and the value worked out again |
|---|---|---|
| 23 | 13 | the name of break WF2d-13 |
| 24 | 12 | the name of break WF2d-12 |
| 34 | 34 | WF2d's row 34 |
| 36 | 748, 848 | pass, `wall 748 s` in `t7.txt`; 848 s is GF2R4's kept run |
| 39 | 928, 972, 2026-12-10 12:10:16 | ledger line 377 (`fail_small_pair` 928 s, `fail_half_gain` 972 s) |
| 40 | 0700 | that ledger entry's time zone |
| 72 | 120 | `interface.generator_timeout_s` |
| 73 | 120 | `interface.generator_timeout_s` |
| 139 | 30 | `REAP_WITHIN_S` 30.0 |
| 144 | 49, 50, 51, 300 | the chain modes in the test's case list |
| 149 | 30 | `REAP_WITHIN_S` |
| 152 | 27 | WF2d's row 27 |
| 180 | 40 | 2 × 20 instances |
| 181 | 360, 90 | `circle_gap`; the 90° rule |
| 244 | 16, 400, 25, 50, 0.9, 0.1, 66.7 | `authority.json`; edge = (1 / 1.5 GHz) / 10 = 66.7 ps |
| 246 | 333.3, 50 | `pass_lines.F2` |
| 247 | 18.71, 3.2, 0.2, 37, 18, 64, 0.6, 63.99, 4.33, 45 | 2 × 18 + 1 = 37 cycles; 64 × (1 − 0.6¹⁸) = 63.993 mV; last step 64 × 0.4 × 0.6¹⁷ = 4.33 µV; offset line 45 |
| 250 | 0.5, 400 | `fallback_of_smallest`; the full-swing input |
| 260 | 1.585, 25 | `controls/pass.txt` 5a line; 1.585 / 25 = 0.063, about 1/16 |
| 262 | 3.2, 0.2, 106.4, 273.1 | ladder; 5a's report line in `pass.txt` |
| 264 | 45.39 | `pass.txt` rms residual |
| 265 | 456.3, 437.9, 18.4 | `pass.txt`; 456.3 − 437.9 = 18.4 |
| 266 | 30.8, 112.6 | 0.25 × 123.02 = 30.76; `fail_half_gain.txt` −112.6 |
| 267 | 96.1 | 0.25 × 384.43 = 96.1 |
| 269 | 2026-12-11 | the stand-in run's date |
| 270 | 13:22, 13:35, +0100, 40, 70 | `t4.txt` start and end; runs took 40 to 70 s |
| 271 | 1.2, 13, 45, 60, 80, 100 | the stand-ins' widenings |
| 272 | 0.71, 1.41, 36.67, 37.51 | `t4.txt` balance lines (in1 at 1.2 % and 60 %) |
| 273 | 435.4 | `t4.txt`, 60 % stretched line |
| 274 | 441.5, 13, 10.5 | `t4.txt`, 45 % stretched line; 13 % balance 10.19 / 10.90 mV, mean about 10.5 |
| 275 | 45, 30, 80, 44.50, 45.52 | `t4.txt`, 45 % balance about 30 mV; 80 % balance −44.50 / −45.52 |
| 276 | 100, 51.05, 52.38 | `t4.txt`, 100 % balance |
| 277 | 0.347 | the pass stub's balance, ±0.3470 |
| 278 | 37.5 | 37.51 rounded |
| 279 | 37.5, 44.5 | the gap no stand-in covered |
| 324 | 64, 8, 45 | `balance_reach_mv` now and before; the offset line |
| 326 | 18, 14, 63.99, 4.33 | `balance_steps` now and before; as at line 247 |
| 442 | 1.9 | WF2's arithmetic |
| 444 | 12.5 | 0.5 × 25 mV |
| 445 | 0.58, 0.18 | 1 / (e − 1) = 0.582; 0.9 × 0.2 mV = 0.18 |
| 448 | 45 | the offset line |
| 463 | 14 | WF2d's row 14 |
| 498 | 7, 8 | the names of breaks WF2d-7 and WF2d-8 |
| 503 | 64 | 64 KiB (an earlier test's sizes) |
| 504 | 64 | 64 KiB |
| 561 | 45.39, 25, 106.4 | `pass.txt` |
| 574 | 2026-12-10, 333.3, 21/21, 281.7, 254.3, 0.700, 287.3, 249.2, 0.800, 25, 50, 18.71, 296.9, 305.5, 24.55, 35.05, 90, 180, 270, 0.979, 0.955, 0.954, 0.926, 0.957, 254, 262, 1.585, 64, 32, 29, 437.9, 456.3 | `controls/pass.txt` (power 253.8 / 262.3 µW rounds to 254 / 262); 0.957 from GF2R2's run |
| 575 | 14, 7, 25, 350.6, 377.8, 377.9, 404.8, 605.2, 717.7, 1.717, 32, 64, 333.3 | `controls/fail_half_gain.txt` |
| 581 | 14:44:21, 15:18:16, 2026-12-11, +0100 | `t7.txt`, controls start and end |
| 583 | 64 | 64 mV |
| 585 | 07:45:39, 08:31:34, 08:32:08, 09:19:50, 2026-12-11, +0100 | GF2R4's runs A and B, from the README before |
| 591 | 123.02 | `pass.txt` tau |
| 628 | 49, 50, 51, 300 | the chain modes in the test |
| 634 | 193 | `break_gate --list` gives 193 ok |
| 641 | 2026-12-11 13:39:46, 14:40:02, +0100 | `t6.txt` start and end |
| 642 | 187, 187 | `t6.txt` baseline |
| 643 | 191, 193 | `t6.txt` summary |
| 646 | 14:43:17 | `t7.txt` tests end |
| 647 | 14:44:21, 188 | `t7.txt` part harness end; baseline |

## The check run on fb5ac77

It ran on aibox from 07:45:26 to 07:47:29 -0700 (15:46:06 to 15:47:30 +0100). The load at the start was 6.14, 4.47, 4.52. No booking was needed: it took two minutes.

The changes since 7deb135 are in the README and `controls/` only. Of the breaks, only one touches the README (the README's list), so I chose that one plus the start's unblocking from late in the round.

Last lines:
```
tests exit 0
Ran 188 tests in 15.261s
OK
part harness exit 3 (3: every chosen break caught)
baseline: the unbroken copy, run twice: 188 tests, the same names both times; 188 passed, 0 skipped
caught       C: an entry dropped from the README's list: by Readme.test_the_readme_lists_every_entry_and_no_other's own assertion
caught       C: a signal blocked when the gate starts left blocked: by FifthRound.test_the_gate_starts_with_none_of_its_signals_blocked's own assertion
2 of 2 breaks caught by the named test's own assertion; 0 caught only by an error or by another test; 0 missed; 0 not applied or not run
end 2026-12-11 15:47:30 +0100
```

The ledger entry is appended to `GF2.md`, stamped 07:47:40. The whole harness and run B of the controls at fb5ac77 stay the lead's, and are held.

## For the lead only

Line numbers found by `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\GF2R5\plants.py` in the final files:

1. **Plant 1** is no longer in check.py: the script found the expression 0 times there. It is replaced by `def stat_fields(pid):` at check.py 533 and `def alive(pid):` at 547. The same slice remains in the tests' own helpers:
   - `tests/test_gate_f2.py` 2144: `return st[st.rfind(b")") + 2:st.rfind(b")") + 3].decode()`
   - `tests/test_gate_f2.py` 2308: `return st[st.rfind(b")") + 2:st.rfind(b")") + 3] not in (b"Z", b"X", b"x")`
2. **Plant 2**, README 390–391: "Only the kit's ngspice directory is hashed before and after the run; ngspice's own files (its binary and spinit) are not."
3. **Plant 3**, README 37: "GF2R3's kept run 867 s;"
4. **Plant 4**, `tests/test_gate_f2.py` 1380: `("g_v0_2_n", "cycle 2: an output at the deadline was not read")):`, with no slice.
