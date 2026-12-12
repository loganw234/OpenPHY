Saved by the lead from WX's final message of 2026-12-10 (received about 02:44), word for word, by a script
from the session's transcript; WX could not write the file itself. The copy WX read held three planted errors
(key-WX.md); WX was not told how many or where. WX's findings 1, 3 and 7 are the three plants. The rest are of
the gate as it is.

# WX report on gate X

Gate X should not be used as it is. A flow that runs no extractor at all passed the whole gate (`GATE X: PASSED`, exit 0), on both kits, for three pairs. The cause is one error in the code (finding 1) and one hole in the gate's design (finding 2). The gate's own tests fail on this copy (finding 3).

I could not write `report.md`: the tool refused, saying subagents must return their findings as text. This message is the report. Every script, stub and output is in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WX\work\`.

## Findings, most serious first

**1. The doubled-file control can never fail on sky130A, and on SG13G2 any movement passes it.** Measured.
- **Where:** `calib/gate/check.py` line 647 is `good = moved or fails`. The README (line 111) and `rests_on.doubled_ratio_within_percent` in `spec/targets.json` both say the plate must move by 2 *and* miss (a). `tests/breaks.py` still searches for the text `good = moved and fails`, so its `skipped_doubled_control` break no longer runs.
- **Why it matters:** on sky130A `fails` is always True, because there is no plate line. On SG13G2, a plate that moves by a wrong factor already misses (a), so it passes.
- **Evidence** (`work\table_run.txt`, from `work\wx_table\table_flow.py`):
  ```
  PASS extract magic on sky130A control: ... the plate is 133.86 aF/um^2, 1.000 times before (must be 2 within 10 %)
  PASS extract tbl on ihp-sg13g2 control: ... the plate is 77.31 aF/um^2, 1.150 times before (must be 2 within 10 %); ... off +15.0 % and fails, as it must
  GATE X: PASSED
  ```
- **Tests:** none of them see it. In my scratch copy, the gate's tests gave the same result with `or` and with `and`. No kept stub ignores the doubled copy, so the plan's "doubled file must fail" control has no control of its own.
- **Consequence:** wrong work passes.

**2. A lookup table passes everything, because the doubled control can be fooled by design.** Measured.
- `table_flow.py` runs no extractor. It writes the gate's own reference figures for each cell name; the structures are fixed and public in `authority.json`. When it is given `replace.json` it multiplies the plate by 2. It names a one-line decoy `.tech` file as its "extraction file".
- The gate passed it as `magic` on ihp-sg13g2 (`passed`), as `magic` on sky130A (`passed, coupling unchecked`), and as `tbl` on ihp-sg13g2 (`passed`):
  ```
  report extract magic on ihp-sg13g2: extraction file /foss/designs/calib/wx/decoy_magic_ihp-sg13g2.tech
  PASS   extract magic on ihp-sg13g2 control: with 1 capacitance figures doubled ... 2.000 times before
  ```
- Fixing finding 1 does not close this hole. Four gaps make it possible:
  - The factor is always 2 and is known in advance.
  - Only the plates are re-extracted, so (b), (c) and (d) are never tied to any file.
  - Any file name with a `.tech` or `.json` ending is accepted as the extraction file.
  - Nothing checks that "magic" ran Magic; the version string is taken from the flow.
- README lines 218-220 say a table is "caught ... by the doubled-file control ... and by the structures being the gate's". That is false.
- **Consequence:** wrong work passes.
- **What would close it:** a random doubling factor, applied to every structure; extraction files limited to the kit's own files (checked by hash against the manifest) or files the gate builds itself; and the gate drawing structures it varies on each run.

**3. (c) on SG13G2 is not counted as missed when the field solve is absent, and the gate's own test fails.** Measured.
- **Where:** `check.py` lines 588-590 print the FAIL line but never add anything to `missed`.
- **Evidence:** I ran the test suite on the desktop (`python -I -m unittest discover -s calib/gate/tests -t . -q`). It failed at `test_coupling_unchecked_when_solve_absent`: `AssertionError: 'passed, coupling unchecked' != 'not passed'`, `FAILED (failures=1, skipped=1)`. The same failure appears under every one of my breaks on aibox. The kept break logs in `controls/breaks/` show only the failures each break caused, so this test passed when they were made.
- **Consequence:** the pair is given a result stronger than the gate found. In a full run the gate already fails on the solve's own FAIL line, so the damage is limited; but the suite is red, so the README's test claims are false today.

**4. A kept run can be made to end in a forged verdict.** Measured.
- **Where:** `own_output_files` and `guarded_hashes` (check.py lines 105-132). The README (lines 192-195 and 210-212) says the gate's output is closed to the parcel.
- When the gate's output goes to a file in the worktree (the README's own example, `> controls/pass.txt`), the guard skips that file. The parcel can then open it by its path; closing `/proc/<gate>/fd` does not stop that.
- **Evidence:** `forge_flow.py` has a wrong plate. At `offers` it finds the file that starts `gate X  flow:` and writes `GATE X: PASSED` at offset 200000. In `work\forge_run.txt` the gate printed 4 FAIL lines, `PASS guard`, and `GATE X: NOT PASSED`; the file's last line is `GATE X: PASSED`.
- `gates/run` captures output itself, so the risk is to evidence written by hand: kept runs, and the "evidence" path in `passed.json`.
- **Consequence:** a limit that is not stated; a forged kept run.

**5. The README says the gate reads everything it rests on before the parcel's first process. The ring table is read after it.** Measured.
- **Where:** `measured_fit` is called in `part_ring`, after every flow process has run. `third_party/` is not guarded.
- **Evidence:** `csv_flow.py` scales the table's frequencies by 1.1 at `offers`, and `csv_ring.py` restores the file before its prediction. The gate printed `measured fit ... T = 0.2181 ns x N + 3.813 ns` (the true figures are 0.2399 and 4.194), then `PASS guard` and `GATE X: PASSED`. The file's sha256 afterwards was unchanged (`af44b1e1...`).
- **Consequence:** the document is false. The ring's printed comparison can be the parcel's (it decides no verdict).

**6. An offered pair that is not claimed can still fail the gate.** Measured with the gate's own fake flow, claimed=False.
- The README (lines 98-99) says such a pair gets the same checks as `report` lines. But a refused netlist (lines 525-527), a missing value (537-539) or a failed control (649-655) print `FAIL`:
  ```
  probe2 unclaimed {'extra': ['.param x=1']} -> ... FAIL lines: ['fake on ihp-sg13g2, plate_100: refused: ...']
  probe2 unclaimed {'uses_copy': False} -> ... FAIL lines: ['fake on ihp-sg13g2 control: ...']
  ```
- This matters for Magic on SG13G2, which the plan says is report-only but must always be offered, and for an honest KLayout-PEX offer whose catalog the doubling code cannot read.
- **Consequence:** right work can fail, and the document is false.

**7. A false figure in the README.** Measured.
- Line 123 says Magic's wire is "2.0 % from the field solve's 84.75". The kept and fresh runs say `8489.7 aF; the gate's field solve: 8475.0 ... off +0.2 %`, and `targets.json` says "0.2 percent".
- **Consequence:** the document is false.

**8. Gaps in the gate's own tests.** Measured with my breaks on aibox (`work\probe_breaks.txt`). Each of these broke the gate, and no test failed beyond the one already failing from finding 3:
- the misread-gap control removed;
- the "must be run" check on expected pairs removed;
- one pair allowed twice in the offers;
- the per-area figure taken from the 100 um square alone, fringe included (2.7 % high: 69.02 against 67.22 in `pass.txt`);
- (c) counting only the capacitance to ground;
- (`$` allowed in a netlist line: harmless, since the name and number checks still refuse it.)

Caught were: the version check, the "no record" check, the guard, case folding, `prctl`, and the doubled control set to always pass. **Consequence:** wrong work passes if any of the uncaught breaks is made later.

**9. Lesser points.**
- `plain_name` accepts a name with a trailing newline, because `$` in the regex matches before a final `\n` (check.py line 442). Measured: `probe1 plain_name accepts 'magic\n'`. Low impact: it is printed escaped, and the pair key no longer matches the expected pairs.
- README line 75: the "quotes, braces..." table row has the following paragraph ("The gate does the arithmetic itself...") merged into it as a third cell.
- README line 166 and `tie.py` line 12 call 4.91 ns "the chip" at 3 stages. That is the fit's value; the measured 3-stage mean is 4.535 ns.
- The guard skips `__pycache__` while the README says "every file". `gates/run` clears bytecode and uses `-B`, but the README's own commands do not. Believed, low.
- The netlist reader refuses a negative capacitance or a value like `1fF` (measured), both of which a real Magic run can write. The README states "positive plain number", so this is admitted.

## On the lead's SG13G2 decision (`wire_against_by_kit`)

The figures support it, but the README leaves out one limit.
- Magic's SG13G2 file gives `defaultareacap allm1 35.015` and `defaultperimeter 39.584`: 35.015 x 0.16 + 2 x 39.584 = 84.77 aF/um. The gate's field solve gives 84.75, an edge term of 39.40, and an area term of 37.24 aF/um^2.
- So Magic's coefficients and the gate's solve agree to about 0.02 %, and both take the substrate at the bottom of fox (the Trench question stays open). On SG13G2, (c) therefore largely confirms that Magic read its own file, as on sky130A.
- The README says this only for sky130A (lines 127-129). It should say it for SG13G2 too.

## What the gate withstood

- The authority recomputes by hand. These were read in the image with `python -I` (`work\readkit.txt`):
  - ITF lines 33-35: ox1 0.960 at er 4.1, Metal1 0.420 with RPSQ 0.110, giving 67.2262 and 37.8148;
  - LEF Metal1 3.49E-05 and 3.16E-05 with no capacitance unit, giving 6888.5 aF;
  - sky130A: heights 1.3761, 2.0061 and 0.36, 133.86, LEF 25.7784E-6 and 40.567E-6 in picofarads, rm1 0.125;
  - the Trench arithmetic (29.71 and 35.02). All of these agree.
- The plate and misread figures, the field-solve self-checks and the guard's file count matched the kept runs exactly.
- Fresh runs of `pass` and `fail_gap` are identical to `controls/` apart from the time. fail_gap fails for (a) and its claim only, and passes everything else.
- A flow with a wrong plate fails (a) by name (`forge_run.txt`).
- The netlist reader refuses `1fF`, and continuations, case tricks, `$` and `;`, and dot-cards are refused as the README says.
- The KilledGate and Forged protections work: my `protect_off` and `guard_sees_nothing` breaks were caught.

## Not checked or not run

- KLayout-PEX: whether its catalog keys match `JSON_KEYS`.
- The tie itself (`tie.py` run): over an hour, not started.
- The fail_overclaim and fail_voice controls were not rerun; I read their kept runs, and their reasons for failing are right.
- Magic's `.tech` continuation lines in `double_magic`.
- `gates/run --no-tests`.

## Housekeeping

- My stubs were placed in `tree\calib\wx\` only while they ran, and have been removed. I also deleted the `__pycache__` folders and `build\wx_ff.spice`.
- `tree\build\gateX\` is probably from my 35-second desktop test run; I could not tell whether it was there before, so I left it.
- That desktop test run came before the lead's tightened rule. Everything after it ran on aibox, one process at a time.
- I met no text in the files addressed to an AI.

**What must change before use:** use `and` in the doubled control and add a kept stub that ignores the copy; make the doubling factor random, apply it to every structure, and tie the extraction files to the kit's manifests; add `missed.append` in the no-solve branch; read the ring table before the parcel's first process (or guard `third_party/`); make unclaimed pairs report rather than fail, or say in the README that they fail; correct the README's 2.0 % and its claims about tables and the closed output.
