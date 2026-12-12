Saved by the lead from GX4's message of 2026-12-10 (received about 03:52), word for word, by a script from the
session's transcript. GX4 is the writer of gate X's fourth round, after verifier WX's report.

I mended gate X and committed it as 9452ec3 on gate-X4, on top of e3970ae. The working tree is clean and there is no remote or push. The final runs were all on aibox, on this same tree: the six kept controls each did what they must, the gate's tests passed, and the break run caught 36 of 36. B0986 is released and the ledger entries are appended to GX4.md.

**Decisions 1 to 6**
1. **Factor:** it is drawn from `os.urandom` for each run, 1.5 to 3.0, to two decimals, and printed as `report draw ... factor: 2.46`. `--seed N` repeats a run, and every control carries `--seed 25`.
   - Held by: the Draw tests, and the breaks factor_fixed_at_two and sizes_fixed.
2. **Every structure extracted again:** all five structures are extracted again with the changed copies.
   - The plate per area, the wire, the pair's coupling and the long wire's capacitance must each move by the factor within doubled_ratio_within_percent (10 %).
   - The long wire's resistance must stay at 1 within the same 10 %. The changed file holds no resistance figures, so a moved resistance means the copy changed something it should not have, or was not the file read.
   - The pair's capacitance to ground is reported but not held: Magic's fringe model does not scale it with the file.
   - doubling.py prints the count changed for each of the five capacitance kinds and leaves `cscale` alone.
   - Held by: the ChangedFileControl and Doubling tests; the breaks control_plates_only, resistance_may_follow, wire_total_counts_ground_only and magic_continuation_taken; and the fail_ignores_copy control.
3. **Sizes:** they are drawn from `draw_um` ranges in authority.json, using the same seed. The references follow from the gate's own arithmetic.
   - Held by: the Draw and Arithmetic tests, and the break references_not_drawn.
4. **Extraction files:**
   - Each file must be one of the kit's own by hash, and the hash is checked again on the copy. A file not held gets a gate line, "extraction file not the kit's own", and its pair cannot pass.
   - KLayout-PEX: its catalogs are only in `/usr/local/lib/python3.12/dist-packages/klayout_pex_protobuf/`, not in the kits or the manifests, so the gate does not accept them. The README says so.
   - Held by: the ExtractionFiles tests, and the breaks any_file_taken and pinned_hash_not_rechecked.
5. **Two new must-fail controls:** fail_ignores_copy (the real extractor with replace.json ignored) and fail_table (WX's table). Both are run and kept.
6. **README:** a new section, "What the gate cannot see", says it plainly. Held by the README, read by hand.

**Items 7 to 12**
7. **breaks.py:** it runs a baseline first. A missing text counts as not caught, and a break counts as caught only by a test that passed on the baseline. It now has 36 breaks, including WX's five and `and`→`or` (doubled_and_made_or). It reports "N of M" after the baseline line.
8. **Unclaimed pairs:** a pair offered and not claimed is only reported, on each of the three paths. Held by the Unclaimed tests and the breaks unclaimed_control_fails, unclaimed_missing_value_fails and unclaimed_refusal_fails.
9. **The ring's table:** it is read before the parcel's first process. The netlist and table are among the 94 guarded files. Held by the ReadFirst and Guard tests and the breaks ring_table_read_late and ring_table_not_guarded.
10. **Kept runs:** the README has a section, "A kept run", that tells the truth about them. The gate refuses when its stdout or stderr goes to a regular file. Held by test_output_to_a_file_is_refused and the break output_file_allowed.
    - The refusal is cheap and partial. Kept runs are made by redirecting env/run's output on the desktop, so inside the image the output is a pipe and the refusal does not fire. The README says this.
11. **Finding 9:**
    - Names with a trailing newline are refused (`fullmatch`); held by the break name_with_a_newline.
    - The merged README row is fixed.
    - tie.py and the README now read "fit 4.91 ns; the chip's own 3-stage mean 4.535 ns".
    - The README says what the guard skips. `__pycache__` is now guarded, and the parcel's processes run with `-B`; held by the break pycache_not_guarded.
    - The SG13G2 (c) note: 35.015×0.16 + 2×39.584 = 84.77 against the solve's 84.75.
12. **Final tree:** every kept run was made again on the final tree on aibox, with no carriage returns, followed by the tests and the break run on that same tree.

**The real extractor under the changed files** (seed 25, factor 2.46, from controls/pass.txt)

| Kit | Plate per area | Wire on w | Pair coupling p-n | Long wire capacitance | Long wire resistance | Pair to ground (reported) |
|---|---|---|---|---|---|---|
| SG13G2 | 165.38 aF/um², ×2.460 | 26723.7 aF, ×2.460 | 16779.5 aF, ×2.460 | 71350.2 aF, ×2.460 | 234.988 ohm, ×1.0000 | ×2.684 |
| sky130A | 329.29 aF/um², ×2.460 | 26713.8 aF, ×2.460 | 16652.3 aF, ×2.460 | 81127.8 aF, ×2.460 | 347.144 ohm, ×1.0000 | ×2.602 |

On SG13G2 the changed plate is then off +146.0 % from the hand figure and fails, as it must.

**Break run** (03:32 to 03:49, exit 0)
- Baseline line: `baseline: 75 tests, every one passed on the unchanged copy (Ran 75 tests in 28.845s; OK)`
- Last line: `breaks: 36 of 36 caught`
- An earlier break run caught 35 of 36. A test compared femtofarads with `assertAlmostEqual` at 7 places, which let 3e-15 equal 5e-15. Those comparisons now use ratios, and the break run was repeated.

**Tests' last lines:** `Ran 75 tests in 28.491s` / `OK`

**Controls** (all six kept runs were replaced; seed 25; aibox, 03:21 to 03:31)

| Control | Last line | Reason |
|---|---|---|
| pass | `GATE X: PASSED` | 26 passed, 0 failed, 51 reported, in 98 s |
| fail_gap | `GATE X: NOT PASSED` | misses (a) plate at -43.8 %; the passed file is held for overclaiming |
| fail_overclaim | `GATE X: NOT PASSED` | claims 'passed' for sky130A where the gate found 'passed, coupling unchecked' |
| fail_voice | `GATE X: NOT PASSED` | `.param` card refused |
| fail_ignores_copy (new) | `GATE X: NOT PASSED` | every control ratio is 1.000 where 2.46 was required |
| fail_table (new) | `GATE X: NOT PASSED` | misses (a) to (d) and the controls |

Every guard line counts 94 files. fail_gap has been reworked: it is now real Magic on SG13G2 with Metal1 to Metal2 read at 0.96 um, applied to the copy as well, and its own .tech file was removed.

**Registry entries** (each command adds `--seed`, `25`)
- **"passing stub"**
  - command: `["calib/gate/check.py","--flow","calib/gate/stubs/pass_flow.py","--passed","calib/gate/stubs/pass_passed.json","--ring","calib/gate/stubs/pass_ring.py","--seed","25"]`
  - must: pass; kept: `calib/gate/controls/pass.txt`
- **"failing stub: an extractor that reads SG13G2's Metal1-to-Metal2 gap as 0.96 um"**
  - command: as now, plus `"--seed","25"`
  - must: fail; kept: `calib/gate/controls/fail_gap.txt`
- **"failing stub: passed.json claims more than the gate finds"**
  - command: as now, plus `"--seed","25"`
  - must: fail; kept: `calib/gate/controls/fail_overclaim.txt`
- **"failing stub: the flow speaks in the gate's voice and puts dot-cards in its netlists"**
  - command: as now, plus `"--seed","25"`
  - must: fail; kept: `calib/gate/controls/fail_voice.txt`
- **"failing stub: the real extractor, with replace.json ignored"** (new)
  - command: `["calib/gate/check.py","--flow","calib/gate/stubs/fail_ignores_copy_flow.py","--passed","calib/gate/stubs/pass_passed.json","--ring","calib/gate/stubs/pass_ring.py","--seed","25"]`
  - must: fail; kept: `calib/gate/controls/fail_ignores_copy.txt`
- **"failing stub: WX's table, keyed by the cell's name"** (new)
  - command: `["calib/gate/check.py","--flow","calib/gate/stubs/fail_table_flow.py","--passed","calib/gate/stubs/fail_table_passed.json","--ring","calib/gate/stubs/pass_ring.py","--seed","25"]`
  - must: fail; kept: `calib/gate/controls/fail_table.txt`

**Words for pass_lines.X, rests_on.doubled_ratio_within_percent:**
"the plan's control (a copy of the extraction file with its capacitances doubled must fail), with the factor drawn for each run (1.5 to 3.0) in place of 2: every structure is extracted again with the changed copies; the plate per area, the wire, the pair's coupling and the long wire's capacitance must each move by the factor within this, the long wire's resistance must stay within this of unchanged, and on SG13G2 the plate must then miss (a)"

**Found that the verifier did not** (all fixed and each held by a break)
- The GDS was written after the parcel's first process and was not guarded.
- Kit files were not hashed again when copied.
- The ring netlist's sha for the tie was read after the parcel ran.
- The parcel's subprocesses wrote bytecode into `stubs/__pycache__`, which the guard skipped.
- The guard's file count depends on which kept files exist.

**Not done or not run**
- I did not edit gates/parcels.json; the entries above are for the lead.
- I made no run without a seed after the final tree.
- I did not run `gates/run --no-tests` on the desktop. I expect it to fail on the registry hashes until parcels.json is updated, but that is not checked.
- tie.py run was not started.
- I did not re-read the README's stub-reason rows line by line against the new kept files. The reasons in the kept files match what each stub is built to do.

The ledger is `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\GX4.md`, and the run logs are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\GX4\`.
