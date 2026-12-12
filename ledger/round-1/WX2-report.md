Saved by the lead from WX2's message of 2026-12-10 (received about 04:33), word for word, by a script from the
session's transcript. WX2 is the second verifier of gate X (round 4, on a copy of seam-3 at af753ad with four
errors planted by the lead, key-WX2.md); it was not told how many or where.

Verdict: do not use gate X as it stands. On the judged command (no `--seed`), a flow that runs no extractor and never opens the changed copies passes the whole gate, because `new_seed()` can only ever draw seeds 0 to 3.

All runs were on aibox in the pinned image. Outputs are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WX2\work\` (`r1_tests.txt`, `r2_breaks_tree.txt`, `r3_out.txt`, `r4_out.txt`, `r5_breaks_reverted.txt`, and the stubs in `wx2\`).

**Findings, most serious first**

1. **The judged command only ever draws 4 seeds.** Measured.
   - Where: `calib/gate/check.py` line 414, `return int.from_bytes(os.urandom(8), "big") % 4`. The README (line 51) says the seed is os.urandom's.
   - Evidence: my `work\wx2\replay_flow.py` runs no extractor. It finds which of seeds 0 to 3 was drawn from the GDS sizes, answers with the gate's own references, and multiplies its capacitances by that seed's factor without opening `replace.json`'s copies.
   - R3a, no `--seed`: `report draw seed 2 (drawn from os.urandom) ... factor: 1.64` … `report extract result magic on ihp-sg13g2: passed` … `GATE X: PASSED`, exit 0.
   - Seeds 0, 1, 2 and 3: each `GATE X: PASSED`, exit 0.
   - Control R3c, seed 1000 (outside the set): the flow cannot place it, and the gate prints `GATE X: NOT PASSED`.
   - The gate's own test fails on this line: `test_no_seed_draws_from_urandom: AssertionError: 3 != 7` (r1).
   - Consequence: wrong work passes, and the document is false.

2. **The changed-file control lets the resistance move by the factor.** Measured.
   - Where: check.py line 759, `good = within(f2["r"] / rr, 1.0, dl) or within(f2["r"] / rr, factor, dl)`.
   - The README (lines 141 and 156-159), `rests_on` in targets.json and the printed line all say the resistance "must be 1 within 10 %".
   - Evidence: `scaleall_flow.py` runs Magic once on the kit's file and never extracts the copy. It reads the factor off the copy and multiplies every R and C by it. R3d: `PASS ... wire_r, resistance a-b 578.070 ohm, 2.4600 times before (... must be 1 within 10 %)`, then `GATE X: PASSED`.
   - The README's own example of what is caught ("a flow that scales everything it returns once it has worked out the factor") passes.
   - The test fails on this line: `test_resistance_must_not_follow_the_file: 'passed' != 'not passed'`.
   - Consequence: wrong work passes, and the document is false.

3. **The gate's own suite is red, so the break harness cannot run on the tree as shipped.** Measured.
   - Tests (r1): `Ran 75 tests ... FAILED (failures=2)`, the two tests above.
   - `breaks.py` on the tree (r2): `baseline: FAILED on the unchanged copy (... failing: ...test_resistance_must_not_follow_the_file, ...test_no_seed_draws_from_urandom); no break was run` and `breaks: 0 of 36 caught (no baseline)`, exit 1.
   - It also overwrote the kept `controls/breaks/baseline.txt` with that failing baseline. I restored the original.
   - Consequence: the README's test and break claims are false today.

4. **Without either error, the changed-file control is still met by reading one number from the copy.** Measured. This limit is not stated.
   - R3e is the same scale flow with the resistances left alone. It runs Magic only on the kit's file and never extracts any structure with the copies. Every held ratio is `2.460`, and the gate prints `GATE X: PASSED`.
   - The README (lines 286-291) states only the narrower case: a flow that reads the layout and the changed file and computes the figures itself.
   - In this run the gate printed a difference it does not hold: the pair's capacitance to everything but its partner moved `2.460` times, against Magic's 2.602 and 2.684 in the kept run.
   - Consequence: a limit not stated, and "every structure extracted again with the changed copies" is not established by the control.

5. **The hash check holds the file the flow names, not the file the extractor reads.** Measured. The limit is not stated.
   - Where: README lines 140 and 147-148 ("its extraction files are the kit's own").
   - Evidence: `doctored_flow.py` names the kit's files but always runs Magic on a private copy. In that copy every capacitance line naming a third metal is multiplied by 10: 96 figures on SG13G2 and 75 on sky130A (`doctored.txt`). It doctors the gate's copies the same way.
   - R3f: `report extract magic on ihp-sg13g2: extraction file ... the kit's own (sha256 0f9116fe9e04...)` … `result magic on ihp-sg13g2: passed` … `GATE X: PASSED`.
   - The kit files themselves are root-owned and not writable by the container user (uid 1000, R4a), so this route needs no write access to the kit.
   - Consequence: wrong work passes, and a limit is not stated.

6. **The break harness counts a crash of the tests as a catch.** Measured.
   - Where: `tests/breaks.py` line 136, `or (["tests.run.exit"] if rc else [])`. The mend brief item 7 and README lines 343-344 say a break is caught only when a test that passed on the unchanged copy fails.
   - Evidence: in a scratch copy with the two errors reverted (r4), a syntax-error break printed `h_tests_crash caught by run.exit`.
   - The other cases behaved correctly:
     - a break whose text is absent printed `NOT CAUGHT: the text to break is in calib/gate/check.py 0 times`;
     - a break that changes nothing printed `NOT CAUGHT`;
     - the last line was `breaks: 4 of 6 caught`, exit 1.
   - Consequence: a broken gate that merely makes the tests crash is reported as caught.

7. **README figure is wrong.** Measured.
   - Line 156 says the pair's capacitance to everything but its partner moved "2.468 on SG13G2". The kept `controls/pass.txt` and my fresh run both print `2.684 times before`.
   - Consequence: the document is false.

8. **Lesser points.**
   - The README's descriptions of the table stub (line 287 and lines 338-339: "(a) to (d) miss", "its plate doubles, nothing else moves, on all three pairs") are wrong for two pairs. The kept `fail_table.txt` shows the sky130A plate at 1.000 times (and −20.10 aF/um²) with only (b) and (c) missed, and `tbl`'s plate at 1.150. Measured. The document is false in detail.
   - Run with the README's own command (no `-B`), the passing control prints `the 100 files` against the kept run's `94`, because the gate's bytecode is counted by the guard. It matches under `gates/run`, which adds `-B`. Measured, R3g. Low impact.
   - The kept runs do not say which machine made them or when, as `brief-machines-2.md` asks. Believed, from reading the files.

**What the gate withstood**

- The registered passing control with seed 25 reproduces `controls/pass.txt` apart from the guard count and the time (R3g).
- With the two errors reverted, the baseline passes (75 tests), and **36 of 36** breaks are caught, each by a named test (r5). That includes the GX4 mends and the two plants as breaks (`h_seed_mod_4` by `Draw.test_no_seed_draws_from_urandom`, `h_resistance_may_follow_factor` by `ChangedFileControl.test_resistance_must_not_follow_the_file`). So the tests do hold the mend; it is the shipped code that breaks them.
- WX's findings in the code are mended:
  - 1: `and` is restored.
  - 3: `missed.append` is now in the no-solve branch.
  - 4: output to a regular file is refused.
  - 5: the ring is read first and guarded.
  - 6: unclaimed pairs report instead of failing.
  - 8: the five uncaught breaks are now in the harness.
  - 9: `fullmatch` for names, the README table row, the "chip" wording, and `__pycache__` guarded.
  - The README's sentence for SG13G2 (c) holds: lines 213 and 214 read `35.015` and `39.584` in the image.
  - The KLayout-PEX statement holds: no pex files under either kit; the catalogs are in `klayout_pex_protobuf` (R4a).
- With a seed outside 0 to 3, the replay flow cannot pass (R3c).

**Not checked or not run**

- I did not rerun the `fail_gap`, `fail_overclaim`, `fail_voice`, `fail_ignores_copy` or `fail_table` controls. I read their kept runs.
- I did not run `tie.py` or `gates/run`.
- I did not check `strict.py` beyond what the tests cover.
- I did not try the KLayout-PEX `.json` doubling path.
- GX4's ledger figures for factors 2 and 1.5 cannot be checked from the tree.

**What must change before use**

- Remove `% 4` from `new_seed()` and `or within(..., factor, dl)` from the resistance check, then run the tests and `breaks.py` green.
- In `breaks.py`, stop counting a crash as caught, and do not write `baseline.txt` from a failed baseline.
- Correct the README's 2.468 and its table-stub sentences.
- State in "What the gate cannot see" that:
  - a flow meets the changed-file control by reading one number from the copy, without extracting with it;
  - the hash check holds the path the flow names, not the file Magic reads.

My stubs were placed in `tree\calib\wx2\` only while they ran. They, the returned `tree\build\` and the stray `__pycache__` folders have been removed, and the restored `baseline.txt` matches. The tree's file hashes match those taken at the start. The two TimeSheet bookings (B0991, B0992) are released.
