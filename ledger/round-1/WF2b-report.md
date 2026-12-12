Saved by the lead from WF2b's last message of 2026-12-10 (saved within minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the agent's own transcript. WF2b is the
verifier of the sampler gate (gate F2) after its second revision round, reading a copy the lead had planted
errors in. The key to the plants is key-WF2b.md; the score is in lead.md.
# WF2b report: gate F2 after its second revision round

My runs and probes back every finding below. Three main results:

- A hostile generator can make the gate print `GATE F2: PASSED` itself, when the gate is run with `--jobs 2` or more.
- Control 5a is wrong in two ways that today's symmetric stubs cannot show.
- 14 of my 17 breaks to the round's code are caught by no test.

All three controls I ran repeat their kept runs line for line under `steady()`. Paths are under `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WF2b\`. Gate files are in `tree\cells\sampler\gate\` (written R = README.md, C = check.py). Run outputs are in `work\a\build\wf2b1\` (run 1) and `work\b\build\wf2b2\` (run 2).

## Findings, most serious first

1. **A generator can print the gate's verdict from inside the gate's own process (with `--jobs 2` or more).**
   - C puts ROOT and its own directory at the front of `sys.path`. With `--jobs` above 1, the gate imports `multiprocessing` only after the generator has run.
   - My hostile generator (`work\b\wf2b\hostile\generate.py`) writes the passing stub's files, plus a `ROOT/multiprocessing.py` that prints three lines and calls `os._exit(0)`.
   - With `--jobs 2` the gate printed 0a–0d PASS, then the fake `18 passed, 0 failed` and `GATE F2: PASSED`, exit 0 (`hostile_jobs2.txt`). A fake failing ngspice was first on PATH, so nothing was simulated.
   - `modules_after.txt` lists the modules first imported after the generator: 11 at `--jobs 2` (`multiprocessing`, `pickle`, `socket`, …) and 0 at `--jobs 1`. So the default and the proposed registry commands are not open to this route.
   - R 344-346 says only that a write elsewhere "is not watched". R 16 offers `--jobs N`. The statement leaves out that such a write can forge the verdict in the same run, and can change `authority.json`, the kept runs and `bench.py` for later runs (common point 10).
2. **5a predicts from the worse side's fit, but runs the control on the positive side only.**
   - C 1062-1065 takes `tau, a, e, label = max(fits)`. The control's stretched-clock instance is always xp + dc (`deck_control`, C 616-638).
   - Probe 3b: negative side worse (tau 80 ps), positive side exact (tau 54 ps). Result: `FAIL 5a … resolves at 365.3 ps … predicts 413.3 ps … differ by -48.0 ps (line … 20.0 ps)` and `GATE F2: NOT PASSED`.
   - Probe 3b2, the same fits with the sides swapped, passes.
   - So an honest sampler whose negative side is slower fails 5a falsely. Its report line also mixes the two sides (188.3 ps predicted against 213.5 ps measured). Neither stub can show this: their two sides fit identically (123.19 ps).
3. **When the balance term e exceeds the predicted input, 5a's result depends on floating-point rounding** (C 1072-1077).
   - `dc = exp(...) - e`. The second fallback clause, `dc + e <= 0`, is reached only by cancellation or underflow.
   - Probe 3c (tau 20, e 0.15 mV): `FAIL 5a … the input that would fail check 1 is -4.99e-05 V, under the floor`. A negative input is named as being under the floor.
   - Probe 3d (tau 5, e 0.1 mV), the same situation: it falls back and prints "the fit says even the smallest does not resolve by the line" while that same fit predicts 56.7 ps at 25 mV. It ends PASS.
   - `taus_after_line` 10 gives the same negative-input FAIL (−2.24e-05 V).
   - R 177 and `authority.json` `control_below_smallest.about` both say "(… if that is larger)". The code falls back when dc ≥ A or dc + e ≤ 0, so the text describes neither clause.
4. **R 189's figure is wrong.** It reads "the fit misses at that input by 131.9 ps against a band of 96.5 ps". The kept `controls/fail_half_gain.txt:31`, and my rerun of it, both say "differ by -113.9 ps" (605.6 − 719.5).
5. **A limit from the old README was dropped.**
   - `before\…\README.md` (limits section) said: "Layout: schematic only, no extracted parasitics; the load is four reference inverters and nothing for wiring."
   - The new README never says "layout", "extract" or "parasitic" (a Python count gives 0).
   - The writer's table (GF2R2-report.md:25) claims "Layout and the load … stated, README 305". R 305 is about ideal input sources.
6. **The proposed registry entry is not usable as written** (GF2R2-report.md:136-145).
   - It has no `"verdicts"` key. gates/run needs one: line 520 `fail`s an entry without it, line 463 reads it for the controls, line 809 indexes `parcel["verdicts"]`, and line 878 skips gates without it. All four registered entries in `gates/parcels.json` have one.
   - Three control commands are given as `"..."`. Written out from the first control they are:
     `["cells/sampler/gate/check.py","--work","cells/sampler/gate/stubs/fail_half_gain","--profile","cells/sampler/gate/profile_standin_sg13g2.json","--draw","1","--jobs","1"]`, and likewise with `fail_small_pair` and `fail_speaks`.
   - The entry's own command ends `FAIL -- … ProfileError: no profile at …/profiles/ihp-sg13g2.json` / `GATE F2: NOT PASSED`, exit 1 (`default_cmd.txt`; `no_args.txt` is the same). That matches R 21-23.
   - `pass_lines_sha256` ea01c0c8… matches `gates/run`'s own `pass_lines_hash("F2")`. `gate_hash` on this tree is b5f47579f31a3e93cc5f057cf09eda77f4069715db76f388382397df6ee6170a (`hashes.txt`).
7. **A NaN in the control can make 5a pass.** Probe 3j puts a NaN in one crossing of the control's fast instance. It is counted as "1 of 64 cycles wrong", check 1 "does not pass" on the control, and 5a prints PASS, `GATE F2: PASSED`. Elsewhere in the gate a non-finite figure fails its check by name. Here it can satisfy a negative control.
8. **Tests miss most of the round's new code.** Of 17 breaks of my own (`my_breaks.txt`), 14 were caught by no test:
   - **J1**: the hold read's two-sided test made either/or.
   - **J2**: the high output held to the low level.
   - **J3**: outn's hold read moved to the deadline.
   - **J5**: strict thresholds.
   - **F1**: 5a agreement one-sided.
   - **F2**: the fallback's second clause dropped.
   - **F3**: the better side's fit used.
   - **O1**: chi2_p held on one side.
   - **S1**: the conditioning ramp-out 200 ps, not 20.
   - **S2**: the balance search moving with the decision instead of against it.
   - **D1**: the upper end of `seed_range` not held.
   - **R1**: `nl.Refused` no longer caught in `run_deck`.
   - **L1**: 0 taken as a number above 0.
   - **L2**: inf taken as a number.

   Caught: J4, O2, H1. The code is right today at each point I probed (probe sections 1, 4 and 6); only the tests are missing. The writer's table (GF2R2-report.md:200) claims `--draw` is tested at "lo−1, hi+1, −5". The test (test_gate_f2.py:1112) tries `(lo - 1, -5)` only.
9. **Authority values are checked for presence only, not range.**
   - `hold_read_edges_before_next` 0.4 puts all 512 second reads inside the next edge (6.7 ps into it), and the gate prints `GATE F2: PASSED` with no word.
   - At −1, 32 reads fall after the transient ends.
   - Each of these also gives `PASSED`: `valid_high_of_supply` 0.5, `fallback_of_smallest` 1 or 2 (2 gives a control 50 mV above the line, "lateness −37.4 ps"), `taus_after_line` −1, `chi2_match_within` 1.
   - `seed_count` 0, and a flat ladder (tau 0), each end on "unexpected error: ZeroDivisionError" rather than a named cause.
10. **A typed number remains in a ramp the authority says it covers.** `balance_ramp_note` says the ramp covers "in and out". bench.py:117 still types the ramp-out as `t2 - 20.0`, and it is not in R's typed-number list (268-278). R 272 also calls the 10 ps tran step a "print step"; in ngspice it also caps the internal timestep.
11. **`same_within_mv` works as rounding buckets, not as "agree to this"** (C 783-784; authority `same_note`). Two offsets 2e-11 mV apart across a step count as different; two 0.98 q apart inside one step count as the same (probe 4). The test's cases (1e-8 and 1e-3 mV) cannot tell the two readings apart.
12. **Check 4 and the tone (text for the lead).**
    - `rests_on.common_mode_tone_line` says the writer must "show every F2 line met with it on".
    - R 158-159 runs check 4 without the tone, giving as its reason only that the tone line names four lines.
    - The writer's 72° is right (360 × 0.12 GHz × 1666.67 ps = 72.0°). Its cost ("about four times") is labelled an unmeasured estimate (GF2R2-report.md:89, 154).
13. **Limits stated nowhere:**
    - Checks 1, 2 and 5 run only the nominal netlist, so the smallest input is never run with the sampler's own offset.
    - The declared `edge_ps_designed_for` is read and printed but never used.
    - `--work` and `--profile` are free, so `GATE F2: PASSED` prints against the stand-in profile; only the header says which.
14. **Low.**
    - A non-integer `--draw` or `--jobs` ends with argparse's usage text on stderr, exit 2, and no FAIL or GATE line (`draw_1.5.txt`, `draw_abc.txt`). R 13-15 describes only the two GATE endings.
    - A crossing exactly at its own edge is faulted for cycles 7 and 9 ("-0.0 ps") but not cycle 5. That is float rounding at the bound added in C 711.
    - A missing hold key raises KeyError.

No text addressed to an agent was met in what I read.

## My limits (`work\my-limits.md`)

| Item | Ended |
|---|---|
| K1 slow corner only | stated at R 288-291 |
| K2 one kit | stated at R 292-295 |
| K3 entry's profile absent | stated at R 21-23, 350 |
| K4 schematic only, no parasitics or layout | a finding (5) |
| K5a ideal supply and clock | stated at R 300-305 |
| K5b `edge_ps_designed_for` unused | a finding (13) |
| K6 ideal input sources, kickback report only | stated at R 301-305 |
| K7 load is four reference inverters | stated at R 62-63, 351-352 |
| R1 two reads per cycle | stated at R 327-329 |
| R2 hold demand beyond the row | stated at R 60-62 |
| R3 one pattern | stated at R 322-323 |
| R4 common mode at the ends only | stated at R 316-318 |
| R5 nominal netlist, no offset at the smallest input | a finding (13) |
| R6 tone at 4 offsets | stated at R 310-315 |
| R7 5 Gb/s eye height at the 6 Gb/s clock | stated at R 153-157 |
| R8 tone at the pins | stated at R 306-309 |
| M1 two inputs | stated at R 324-326 |
| M2 final input is a report | stated at R 174 |
| M3 tau has no line | stated at R 355-357 |
| M4 edge sampler has no line | stated at R 332-333 |
| O1 40 instances | stated at R 319-321 |
| O2 4 locked phases, stretched clock | stated at R 312-315, 167-168 |
| O3 kit's mismatch model | stated at R 296-299 |
| O4 "same" is a bucket | a finding (11) |
| B1 check 4: one amplitude, no tone | stated at R 336, 158-159 |
| C1 5a shows "can fail" only | stated at R 182-190 |
| C2 false FAIL under floor_v | stated at R 337-341 |
| C3 wrong side's fit | a finding (2) |
| C4 fallback text false | a finding (3) |
| C5 half-gain is a registry stub | stated at R 180 |
| N1 noise, power, kickback | stated at R 285-287, 178 |
| T1 the generator's writes | a finding (1); the unwatched write itself is stated at R 344-346 |
| T2 0d weak | stated at R 347 |
| T3 `--work`/`--profile` free | a finding (13) |
| T4 authority not range-checked | a finding (9) |
| T5 10 ps tran step | stated at R 272, mis-described (10) |
| Q1 verdict at 1.5 GHz | stated at R 35-39 |

Old README limits against the new: all present except layout/parasitics (finding 5). WF2's items that ended "a finding" are each stated or mended now: K1 R 292, K2 296, K3 297-299, B1/B2 301-305, R2 327, R3 322, F1 337.

## The eight common points

1. **Non-finite figures.**
   - The log parser refuses `nan` and `inf` but reads `1e999` as inf (probe 8). `judge_resolve` faults NaN or inf in hold and crossing reads by name (cases j, k, n, o, r).
   - 5a counts a NaN as a fault and passes (finding 7).
   - `offset_figure` with n = 0 or 1 ends in ZeroDivisionError.
   - The Finite test covers checks 1, 3 and 4 only.
2. **Where values live.** 4 round entries were moved to `authority.json`, and the `AUTH_KEYS`↔README test holds. Still typed in the code: the 20.0 ps ramp-out (finding 10), the 10 ps step, and the +10 ps tran tail. No range checks (finding 9). `hold_note` says "chosen before any run of it was seen".
3. **Lines read whole.** 6 keys × {inf, 0, 0.0, −0.0} are all named by `line_faults`; 1e-300 is accepted (it is above 0). The eye-table shapes are named. The tests lack 0 and inf (L1/L2 missed).
4. **Kept runs.** Under `steady()`, 3 controls with 0 lines differing:
   - pass: 45/45 lines, 767 s, aibox load 7.46→10.68;
   - fail_speaks: 10/10 lines;
   - fail_half_gain: 45/45 lines, 890 s, load 6.89→13.05.

   fail_small_pair was not run. All 4 stubs have a control. Entry faults: finding 6.
5. **Children.** No `__pycache__` and no outputs were left after run 1 (`pycache.txt` empty; `ls_after.txt`). The breaks that remove `-B` are caught.
6. **Tests.**
   - Unbroken suite run twice: Ran 95 / OK both times, the same 95 names.
   - Writer's harness: "68 of 68 breaks caught, each by the test named for it".
   - 5 of the writer's breaks redone: 5 caught, each by its named test.
   - Mine: 17 breaks, 3 caught, 14 missed (finding 8).
7. **Unexpected errors.**
   - A failing simulator is named per deck with its exit code and its stdout ("fake-ngspice-for-the-probe").
   - ProfileError is named.
   - ZeroDivisionError (flat ladder, `seed_count` 0) is named as a Python error, not as its cause.
   - argparse errors give no GATE line.
   - A simulator timeout was not tried.
8. **Text.** 1 figure is wrong (R 189). The README drops 1 limit (layout). 2 texts misdescribe the code (R 177 and authority `about` on the fallback; `balance_ramp_note` "in and out"). 1 tension between `rests_on` and R 158-159.
   - Remade and true: 77.26 mV restart step (42.48 at 90/270), window −7.2° to +64.8°, 72°, 4.18 µV last balance step, chi² 25.694 / ratio 1.232.
   - Matching the kept runs: 1.584 mV, 456.5 ps, 106.0/273.1 ps, 1.714 mV, 719.5 ps, the settling gap 18.2°, and 828 s.

## The ten points of my brief

1. **The second read.**
   - Timing in every deck that reads it (resolve, final and control decks), at 1.5 GHz and under `--settling`: last read 11266.67 ps against a tran end of 11343.33 ps; 0 reads after the end; margin 33.3 ps before the next edge (40 ps under `--settling`).
   - Of 18 judge cases, all fail by name where they should, except m (missing key: KeyError). l (valid late, invalid at the deadline) is named for the deadline.
   - The no-latch stand-in (`work\b\wf2b\nolatch`) fails check 1 for this reason in all four cases: "not held to the next edge: outp 1.080 V, outn 0.592 V at 600.0 ps".
2. **5a.** Pass and half_gain were remade by hand and match. 14 probe cases; findings 2, 3, 7 and 9.
   - Overflow (tau 1, a 2000) falls back and is handled.
   - `fallback_of_smallest` 0 gives "0 V under the floor".
   - Can 5a pass a sampler that resolves below the smallest in time? Only if check 1 fails on the control for another reason, such as a NaN (finding 7).
3. **What decides a verdict.**
   - chi2_p: just inside and just outside on both sides are judged right.
   - "The same instance": finding 11.
   - `--draw`: 0, −0 and 1000000 refused (exit 1); 999999 and " 7" pass; 1.5 and abc exit 2 (finding 14).
4. **Check 4 and the tone:** finding 12.
5. **Tests and harness:** common point 6. The writer's table against the tests is given below.
6. **Text:** common point 8. The default command ends as R 21-23 says.
7. **Kept runs:** common point 4.
8. **Limits:** the table above, and findings 5 and 13.
9. **What prints PASSED:**
   - with the stand-in: no options; `--jobs 3`; `--only` listing all checks, with or without spaces; `--draw` given twice; `--draw 999999`;
   - and a hostile generator at `--jobs 2` (finding 1).

   `--settling` and `--tone-off` print "no verdict". `--only` with a subset or reordered gives "part run". `--mismatch` is not an option (exit 2). A refused `--draw` ends `FAIL -- --draw N is outside …` / `GATE F2: NOT PASSED`, exit 1.
10. **The parcel speaking in the gate's voice:** finding 1. ngspice reads the work directory's `.spiceinit` when the gate writes one, and HOME's only when it is absent (`ngspice_init*.txt`).

## Functions probed

| Function | Inputs tried |
|---|---|
| `judge_resolve` | a–r: whole flip; one output falls back (each way); both mid; exactly at 0.9/0.1 at the deadline and at the hold read; 1 nV under; NaN or +inf in the hold read; invalid at the deadline but valid late; hold key missing; NaN or −inf crossing; crossing at its own edge (cycles 5, 7, 9); crossing 1 ps past the line; NaN at cycle 0 |
| `hold_at` / decks | default, `--settling`, `hold_read_edges_before_next` 0.4, 0, −1, 10 |
| 5a block | symmetric; asymmetric both ways; e larger than the predicted input (two sizes); overflow; tau 0; tau negative; `taus_after_line` 0, −1, 10; `fallback_of_smallest` 0, 1, 2; NaN in the control; stretched instance missing |
| `offset_figure` | chi2_p just inside and just outside on both sides, 0.01, 0.1; `same_within` 2e-11, 0.98 q, 0.6 q, q, 1e-8, 1e-3; n = 0–3; figure at the line ± a hair |
| `main`/`options` | 22 argv sets (section 5 of `probe_funcs.txt`) |
| `line_faults` | 6 keys × inf, 0, 0.0, −0.0, 1e-300; eye table inf, 0, −1, {} |
| authority values | 11 values (probe 7) |
| log parser | 1e999, −1e999, nan, inf, 1e-999, 1e308, padded |

## Tests read case by case

| Test | Its cases | Code's rule | Missing |
|---|---|---|---|
| `test_draw_outside_its_range_is_refused` | lo−1, −5; hi passes | lo ≤ d ≤ hi | hi+1 (D1 missed; the table claims it) |
| `test_the_decision_is_read_again_before_the_next_edge` | `g_h…_p` line | both _p and _n | the _n side (J3) |
| `test_judge_a_decision_that_falls_back_is_caught` | both outputs flip whole | hhi ≥ hi AND hlo ≤ lo | one output only; mid; at threshold (J1, J2, J5) |
| Judge tests | good, low output invalid, … | ≥ / ≤ thresholds | equality on each side (J5) |
| `test_5a_lateness_must_agree_with_the_fit` | late by 0.3 and 0.2 tau | abs ≤ 0.25 tau | early side (F1) |
| `test_5a_input_is_the_fits_own` | symmetric fit | worse side's fit; dc ≥ A or dc + e ≤ 0 | asymmetric fit; second clause (F2, F3) |
| `test_chi2_p_must_match_z` | 0.1 | two-sided within | below z's probability (O1) |
| `test_offset_line` | 44, 46 | figure ≤ 45 | equality |
| `test_instances_the_same_within_the_authority` | 1e-8, 1e-3 mV | rounding bucket | across or inside a step |
| Lines number shapes | −1, True, nan, … | finite and > 0 | 0, inf (L1, L2) |
| `Finite.test_each_check_fails_on_nan` | checks 1, 3, 4 | every judged figure | check 2, gap, balance, 5a, offset figure |
| `search_input` (no direct test) | — | ramp, direction | S1, S2 |
| `run_deck` | — | catches `nl.Refused` | R1 |

## What I did not check

- fail_small_pair was not rerun.
- No simulator timeout was induced.
- `gates/run --controls` was not run.
- Check 4's cost with the tone was not measured.
- The real profile and the parcel's generator do not exist.
- The kit's files were not read.
- Planted errors were not hunted as such.

## What I ran and what I only read

**Ran on aibox**, through the start gate, one process at a time:
- Run 1 (16:53–17:10 MST): both controls, the tests twice, the harness.
- Run 2 (17:13–17:30 MST): probes, the module list, hostile and no-latch runs, default and no-argument runs, the `--draw` runs, the ngspice `.spiceinit` test, my breaks, the hashes, fail_half_gain.
- Booking B1145 is released.

**Ran locally** (each a second or two): the masked comparison, arithmetic, and the tree check. `tree\` matches the untouched copy by name and size: 385 of 385 files.

**Only read:** the README (both versions), check.py, bench.py, netlist.py, authority.json, the tests, break_gate.py, gates/run, parcels.json, targets.json, PLAN rows, and the claims.
