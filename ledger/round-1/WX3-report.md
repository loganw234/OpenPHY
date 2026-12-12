Saved by the lead from WX3's message of 2026-12-10 (saved at 06:28 by the machine's clock, within a few minutes of its
arrival), word for word, by a script from the session's transcript. WX3 is the verifier (Opus) of gate X after its
fifth round, on a planted copy of seam-5 at 6e912f1 (key-WX3.md, hashed before the copy was made).

# WX3 report: gate X after round 5

I ran everything below on aibox in the pinned image, through `env/run`, from scratch copies under `work\`. Each gate run went through a pipe, one process at a time. The aibox clock prints +0100. On the desktop I ran only the draw arithmetic (6 s), the margin parser and `gates/run --hash` on a copy. The aibox booking B1011 (06:09 to 06:35) is released. My last aibox run ended at 06:26, so nothing of mine runs near the 08:25 window. I did not edit `tree\`, and no file there is newer than the claims.

Outputs: `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WX3\work\t1\wx3\out\`, `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WX3\work\t2\wx3\out\` and `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WX3\work\t2\wx3\out\mybreaks\`.

## Findings, most serious first

**1. The plate is also accepted at the area kind's factor, so a flow that never reads the overlap kind passes. Measured.**
- Where: `calib/gate/check.py` line 840, `moved = within(ad / a, fo, dl) or within(ad / a, factors["area"], dl)`.
- The printed line, the README (line 159), the `rests_on` sentence in `spec/targets.json` and GX5's report all say the plate must move by the overlap kind's factor.
- My flow `work\t1\wx3\cheat_flow_areaplate.py` runs Magic on the kit's own file only and never extracts the copy. It reads factors off the copy, multiplies the plates by the **area** kind's factor, the p-n card by the sidewall kind's, and the wires by the perimeter kind's alone.
  - Seed 25: `PASS ... plate per area 400.24 ... 2.990 times before (the overlap kind's 2.36 ...)`, then `GATE X: PASSED`, exit 0 (`areaplate_s25.txt`).
  - No `--seed` (seed 12981385644063426004, area 2.25, overlap 2.59): plate at 13.1 % from the overlap factor is a `PASS`, then `GATE X: PASSED` (`areaplate_noseed.txt`).
- By arithmetic, this flow passes the plate and both wires at every one of seeds 0 to 99999, on both kits.
- The gate's own suite fails on this line, `Ran 101 tests ... FAILED (failures=1)`. The failing case is `ChangedFileControl.test_each_structure_held_to_its_own_kind (cfg={'plate_kind': 'defaultareacap'})`: `'passed' != 'not passed'` (`TESTS.txt`).
- With only this line reverted (copy `t2`), the suite gives 101 tests, OK.
- The README's statements about the one-number stub are false on this code:
  - It says "misses all four held terms" at seed 25. My fresh run passes the plate on both kits and prints `19 passed, 9 failed`, against the kept `17 passed, 11 failed`.
  - It says "at most 2 of 4" over seeds 0 to 99999. My arithmetic gives 3 of 4 at 1390 kit-draws.
- So the kept `controls/fail_one_number.txt` is not what the gate prints now.
- Consequence: wrong work passes, the gate's own tests are red, and so `breaks.py` cannot run on the tree as shipped (its baseline would fail). The kept `controls/breaks/` files cannot have come from this code.

**2. The break harness counts a crash of the tests as a catch again (WX2 finding 6, back). Measured.**
- Where: `calib/gate/tests/breaks.py` line 183, `if hit or rc != 0:`. Round 4 had `if hit:`.
- The docstring and README say a break is caught only when a test that passed fails. GX5's report (line 113) says a crash "would count as not caught".
- Run: the tree's own harness, loaded unchanged with my break list (`work\mybreaks.py`), on the reverted copy (`mybreaks.txt`).
  - My `wx3_suite_crashes` (a missing `:` in `def within`) printed `NOT CAUGHT`. Its kept file says `tests exit 1; Ran 1 test; caught by: NOTHING`.
  - Yet the count line read `breaks: 1 of 6 caught`.
  - The other five, all `NOT CAUGHT`, had tests exit 0. So the 1 counted is the crash.
- Consequence: the last line and the exit code can report a catch that no test made, and they contradict the harness's own per-break lines.

**3. Five breaks of mine to round-5 code are caught by no test. Measured.**
Baseline: 101 tests passed on the reverted copy; then every test passed with each break in place.
- `wx3_plate_must_miss_dropped`: `fails = True` in place of the must-miss-(a) check on SG13G2. As things stand this check is also vacuous: a plate that met (a) and then moved by 1.50 or more can never be within 10 % of the hand figure.
- `wx3_nan_coupling_passes`: a pair with no p-n coupling passes the control.
- `wx3_nan_wire_passes`: a wire with no capacitance passes the control.
- `wx3_two_files_one_name`: two extraction files with the same base name are allowed (one copy then overwrites the other).
- `wx3_no_file_named_allowed`: a `files.json` naming no file is allowed.

**4. README stated limit 3 is false. Measured and by arithmetic.**
- The README (line 343) says a flow that moves the wires by the perimeter kind's factor alone "would still miss the line at most draws". It never misses.
- Over seeds 0 to 99999 it meets both wire lines at every draw on both kits. The worst deviation is 6.2 % on SG13G2 (seed 97054) and 4.1 % on sky130A.
- `work\t1\wx3\cheat_flow_perim.py` (wires × perimeter factor only; plate × overlap; p-n × sidewall; Magic on the kit's file only) gave `GATE X: PASSED` at seed 25 and with no seed (wires off by 0.5 % to 2.4 %).
- GX5's own report (line 104) says the opposite: such a flow "would stay within the line". The README sentence was changed from it.
- Consequence: the area kind is effectively not held at all.

**5. Every kept run's guard line no longer matches what the gate prints on this tree. Measured.**
- Each kept run says `the 98 files the gate rests on`. All 12 of my fresh runs on an unchanged copy print `the 119 files`.
- 119 is calib/gate 91 + spec 10 + sim 5 + env 6 + gates 2, plus 3 ring files and 2 layouts.
- `steady()` in `gates/run` (line 626) masks only times and the Python version. So I expect `gates/run --controls` to fail all eight controls on this line, the passing one included. That is believed from the code; I did not run `gates/run --controls`.
- GX5's own count was 91 files under calib/gate, which with the other directories also makes 119. The kept runs look as if they were made before the break files and `made.txt` were written.

**6. A file the gate reads and does not own, not named by round 5: `spec/extractors.py`. Measured.**
- It is imported at module level (check.py line 44), outside `main`'s catch.
- Absent: the run ends in a Python traceback, last line `ImportError: cannot import name 'extractors' from 'spec'`, exit 1, with no `GATE X` line.
- Not Python: the last line is `SyntaxError: invalid syntax`.
- The README says no error ends in a traceback.

**7. `authority.json` `draw.why_kinds` is false at its boundary. By arithmetic.**
- It says two factors "are never within the 10 % line of each other at 3.00 or below". 2.70 against 3.00 gives |0.9 − 1| = 0.0999… ≤ 0.10, so it is within.
- Both values are drawn when the two top offsets are both 30. That happened in 963 of 100000 seeds (about 1 %).
- In those draws the 3.00 kind can be answered with the 2.70 kind's factor.

**8. The registered hash is not GX5's.**
- `gates/run --hash` gives X `5a1b1405…` and pass_lines `4bea78c8…`, which match `parcels.json`.
- GX5 reported `4233784b…`. So the registry was hashed over the changed `check.py`, `breaks.py`, `test_gate.py` and `README.md`, which are all dated 05:59, after GX5's commit. The registry accepts code whose tests are red.

**9. Lesser points.**
- `test_factors_at_least_030_apart` compares `round(b - a, 1) >= 0.30`, so it accepts gaps of 0.25 to 0.29. Only the pin to seed 25's factors would catch a narrower spacing.
- `test_one_number_read_off_the_copy` asks only `gate_fail >= 2`, so it passes with finding 1 in place. `test_mean_of_the_kinds` asks only `>= 1`.
- `magic_terms` (4 figures) are "read once" and not re-read in part `inputs`. The README says every figure the authority says it read is read again. The kit file's hash pins them indirectly.
- "Pair to the rest moved 8 to 14 % more" holds only at GX5's three seeds. At mine it ranged from +1.3 % (seed 4242, sky130A) to +12.1 % (seed 333, SG13G2). It is reported, not held, so this is wording only.

## The eight points

1. **Flows that should not pass.**
   - Six runs of my own flows: perim and areaplate, each at seed 25 and with no seed; one-number at 25; plus 100000 draws of arithmetic.
   - Results: findings 1, 4 and 7.
   - Stated limit 1 (an extractor of its own) holds. My perim flow, which reads each factor and scales by structure, passed.
   - Limit 2 (doctored private copy): I did not re-run it.
   - Limit 4 (pair to the rest) is true from the code.
   - The seed in a run without `--seed`: it comes from `os.urandom`. Nothing the flow can read holds it: no file, no environment variable, no argument. The flow sees every factor anyway as soon as it is handed the first copy (sky130A's), before SG13G2's base extraction, and the sizes from the GDS. Knowing the seed would add nothing.
   - Telling the copy from the kit's file needs no name trick: the control is the only call that carries `replace.json`.
   - The wire terms cancelling: finding 4.

2. **Honest flow.** The passing stub at seeds 1, 7, 333, 4242 and 77777, both kits, all `GATE X: PASSED`, each with 26 passed and 0 failed. Every held ratio equals its expected value to the printed three or four places, so it is 0.000 % off against a 10 % line. The resistance is 1.0000 everywhere.

3. **The draw.**
   - Re-implemented, it reproduces seeds 25, 101 and 2026 exactly.
   - Over 100000 seeds: none out of range, none closer than 0.30 (smallest gap 30 hundredths), always two decimals.
   - The shuffle is uniform: each kind takes each sorted place about 20 % of the time.
   - Sizes cover the full ranges: 151, 81, 31, 151 and 301 distinct values.
   - The copy against the kit's file, token by token at seed 25:
     - sky130A: 339 lines changed (27 area, 105 overlap, 21 perimeter, 165 sideoverlap, 21 sidewall).
     - SG13G2: 506 lines changed (25, 174, 25, 258, 24).
     - Each changed line has only its first number changed, by exactly its kind's factor, with whitespace kept. No other line changed, and `cscale 1` is unchanged.

4. **Files not owned.**
   - The 14 `NotOwned` tests pass. I tried 9 more cases.
   - An empty env manifest, targets as a list, `pass_lines.X` as a list, MANIFEST with `files` as a dict, MANIFEST as a list, and a header-only ring table: each gave a `FAIL` naming the file, `GATE X: NOT PASSED`, exit 1. The ring table is named through its hash.
   - Targets with lines but no `rests_on` is accepted, which is right.
   - `spec/extractors.py`: finding 6.

5. **Tests and harness.**
   - Tests on the tree: 1 failure (finding 1). On the reverted copy: 101 tests, OK.
   - Harness: findings 2 and 3.
   - Also from reading: a break whose text is absent leaves the old kept file for that break in place, stale.

6. **Registry.**
   - Eight controls, matching the README's table: names, commands with `--seed 25`, `must` and kept file.
   - Every flow stub is run by a control.
   - Hashes: finding 8.
   - The `rests_on` sentence describes the gate except for line 840 (finding 1).

7. **Text.**
   - Every figure the README quotes from `pass.txt` matches it: 267.30/267.44, 7721.8/7655.1 (+0.9 %), 10863.3/10848.0, 1.232, 6876.0/6875.5, 6.6 %/4.3 %, 84.77/84.75, 0.937/0.802.
   - GX5's table reproduced at seeds 101 and 2026 on both kits: plate, coupling, both wires, R and pair-to-rest all agree at the three places printed.
   - False on this code: findings 1, 4, 5 and 7.

8. **Other.** Findings 5 and 9.

## Not checked
- I did not run `gates/run --controls` or the tree's whole `breaks.py`.
- I did not run `tie.py`, KLayout-PEX, or WX2's doctored flow (limit 2).
- I did not re-run the fail_gap, fail_overclaim, fail_voice, fail_ignores_copy, fail_table or fail_mean controls; I read their kept runs.
- I did not read `strict.py`, `fieldsolve.py` or `layout.py` beyond what the runs exercise.
