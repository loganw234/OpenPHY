Saved by the lead from GF3R2's last message of 2026-12-10 (saved within minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the agent's own transcript. GF3R2 is the
writer of the output-stage gate (gate F3) in its second revision round. Its claims are claims until a verifier
has read them. Its last section, "For the lead only", answers the lead's start message about the errors the
lead had planted in the earlier verifier's copy, and is cut from any copy a later verifier is given.
# GF3R2 report: gate F3, second revision round

## Where it stands

- **Commit:** `2a9b1b2` on branch `gate-F3` (worktree `C:\Users\logan\source\repos\OpenPHY-parcels\gate-F3`), on top of 13dc6a5. There are five commits this round: 66345f6, 2ff3715, c12e53f, f2c5a23 and 2a9b1b2. Nothing was merged or pushed.
- **Scope:** only `cells/txstage/gate/` changed.
- **Status:**
  - The tests pass: 80 ok, run twice.
  - The break harness caught 70 of 70.
  - The four short controls were remade twice each, and each pair is SAME under the masking.
  - The new failing control `fail_clock_pair` reaches the clock-error fit and fails there.
  - `pass_sst.txt` was not remade. It takes over an hour, so it is handed to you below.
- **Proposed gate hash:** `gate_sha256` at 2a9b1b2 is `ec20dd7f6a45c239a7b81cce6a2b4922ea5b5723bd370ce80de33cde67de40a3`. I computed it with gates/run's own `gate_hash` on a clean worktree. Remaking `pass_sst.txt` will change it.

## Limits: three lists set side by side

Sources: my list, WF3's table (WF3-report.md:72-99), and the list before my revision (aeaaed7 README:121-122 and its "What it cannot stop"). Each item ends either "stated, README" with the line and first words of its sentence, or "mended".

| # | Limit | WF3 | aeaaed7 | Ended |
|---|---|---|---|---|
| 1 | A three-edge effect among the 20 products the design puts onto a pair | (W3) | | Stated, README:261 "A three-edge effect among the 20…", with its size (T3c held 0.0097 UI wide) |
| 2 | Effects beyond pairs outside those 20 | W3 | | Stated, README:264 "Beyond three edges…" (these FAIL rather than pass) |
| 3 | Another case's worst combination | W2 | | Stated, README:267 "At the seven cases other…", with its size (stage E) |
| 4 | Errors inside a range; clock jitter and edge rates; data edges not moved | W1, W4 | | Stated, README:270 "Clock errors other than the ends…", with its size (stage D) |
| 5 | A5's five sentences | J2 | | Stated, README:272 |
| 6 | Random part linear about one operating point | J3 | | Stated, README:274 |
| 7 | Terminations noiseless | J3 | | Stated, README:275 |
| 8 | 40-bit history | W5 | | Stated, README:276 "Histories longer…" |
| 9 | Slow corner only, one temperature and one supply, no mismatch, lumped pad, SG13G2 only | C1, C2, K1, K4, P1 | | Stated, README:278 "Mismatch, any corner…" |
| 10 | A stage that recognises the stimulus | | yes | Stated, README:280 |
| 11 | The generator is a process: it can rewrite files before the gate reads them, write unguarded files, and leave a process running | G2 ("a finding") | yes (dropped by GF3R) | Restored and stated, README:281 "The generator is a process…" |
| 12 | env/ is outside the guard | G2 | yes (dropped by GF3R) | Restored and stated, README:286 "`env/` is outside the guard…" |
| 13 | Early stops (now two) | G4 | | Stated, README:287 "When a run already fails…" |
| 14 | Jitter at the highest rate only | J1 | | Stated, README:290 |
| 15 | Idle common mode | R1 | | Stated, README:291 |
| 16 | Return loss | R1 | | Stated, README:292 |
| 17 | Height at one place; lone pulse reported only; polarity in one state; common-mode band | W6, W7, W8 | | Stated, README:293 "The height at one place…" |
| 18 | Time step and interpolation | G5 | | Stated, README:295 |
| 19 | Ideal R and C values; kit parameters | K2, K3 ("a finding") | | Mended: the screen holds both to ranges (README:229-250). What the ranges still allow is stated at README:297 "The screen's ranges allow…" and README:251 "What the screen still cannot tell…" |
| 20 | Stand-in profile and phase source; `--profile` | K1, G3 | | Stated, README:298 "The profile is GF3's stand-in…" |
| 21 | A pass against a lower option has the same last line | G1 | | Stated, README:300 "A pass against a lower option…" |

WF3's other "a finding" items:
- **K2 and K3:** mended (row 19).
- **G2:** stated (rows 11 and 12).

## A. The clock-error search

- **Design and fit.** The search is a resolution-V 2^(8-2) fraction:
  - p0..p3, d1 and d2 are free; d0 = p0 p1 d1 d2 and d3 = p2 p3 d1 d2.
  - 64 runs. Each crossing gets a fit of 37 terms: a constant, the 8 edges and the 28 pairs.
  - The design and residual-tolerance keys are in `authority.json`.
- **Code (check.py):**
  - `design_faults` (988) refuses a design that is not resolution V.
  - `aliased_triples` (1010) lists the 20 triples that fall onto a pair.
  - `fit_moves` (1026), `showing` (1063) and `predicted_widths` (1106).
  - `clock_search` (1526) holds the residual line (0.0025 UI, a FAIL by name) and the optimism line (0.005 UI) on the 2 narrowest predictions outside the fraction.
  - The charge is twice the largest residual.
  - `held_at_search` (1590).
  - A second early stop comes after the search case.
- **Removed:** `join_ps`, `max_group_edges`, the grouping and the singles.
- **The singles do not earn their 16 runs.** The 64-run fit holds every edge's and every pair's move, and nothing the singles saw is lost (README:142).
- **Stages, measured in runs A and B** (README:145-160). Line 0.8553 UI.
  - Pair stages (A, B four ways, B', C1) are all held 0.0001–0.0005 UI below their true narrowest of the 256. They FAIL where that narrowest is below the line, and C1 passes rightly.
  - C2 and T3 (later of three rises) FAIL on the residual (0.0065 and 0.0063 UI).
  - T3a, T3b and T3d are held at or below the truth.
- **Stated limits, with sizes from stages I built:**
  - T3c, an aliased triple of +5 ps: held 0.0097 UI wider than the truth.
  - D: held 0.8895 against 0.7897 UI over a grid of one edge.
  - E: at 5 Gb/s 3.5 dB bottom, held 0.9200 against a true 0.8450 and a line of 0.8826. A failing stage passes.
- **Cost:**
  - At the search case: 67 stage runs against 51 before.
  - At the other cases: 14 against 7.
  - Run D measured 83 runs (16 of them ideal) in 3459 s.
- **Other cases.** I chose to reuse the search fit's 2 narrowest combinations rather than run a fraction per case, which would cost at least 16 runs a case (112), and 16 runs cannot fit pairs. What is left is limit 3.
- **Tests:**
  - Model: 803, 816, 831, 842, 857, 868, 872.
  - Judge: 1051, 1061, 1089, 1132, 1154, 1165.
  - `Attack.test_every_stage_of_pairs_is_held_to_its_true_narrowest` (1367).
- **Breaks (breaks.py lines):** 97–119, including WF3's M2 (101), M3 (103), M11 (118) and M14 (109).
  - WF3's M1, M4 and M13 targeted `groups_of`, `join_ps` and grouping code, which is now gone.

## B. Lines and settings read whole

- **`line_faults` (121):**
  - Lists must hold distinct values in order and equal `lines_read`.
  - Tables must hold exactly the interface's keys, reported as "is absent" or "is a case the interface cannot ask".
  - Every number is held on both bounds.
  - A window must be two numbers, low below high, inside its bounds.
  - A missing window for a judged case is a FAIL before anything runs; only `deemphasis_without_window` is exempt.
  - The width line is held to its own arithmetic, and `clock_error_combinations.all` must be the whole number 256.
- **`authority_faults` (369) and `kind_fault` (327):** every key is held to its kind and range, and a FAIL names the key, never a TypeError. These run before the lines.
- **Tests:**
  - Lines: 101–256, including the new `test_the_bounds_are_the_readmes_written_here_not_read_from_the_code` (165).
  - Authority: 312–358, including `test_a_kit_limit_must_be_finite` (340) and `test_a_wrong_key_ends_the_gate_on_its_name_not_a_type_error` (358).
- **Breaks:** lines 32–67, including WF3's M5 (42), M6 (46), M7 (48) and M12 (64), and WF3's finding 2 (51).

## C. The screen

- **Ideal elements:**
  - R from 1 ohm to 1 Mohm, C from 0.01 fF to 10 pF, with a reason for each end in `authority.json`.
  - README:229-250 says what each kind stands for in a real stage.
- **Kit parameters** are held to the model cards (runs 1 and 2 read them in the image):
  - LV transistors: L 0.13–10 um; finger width w/ng 0.15–10 um.
  - HV transistors: L 0.45 (n) or 0.40 (p) to 10 um; finger width 0.30–10 um.
  - cap_cmim: w and l 7–75 um.
  - Where the kit states no bound, the bound is the gate's own and says so. A parameter with no bound (as, ad, ps, pd) is refused.
- **Report line:** the screen prints the drawn gate width and the totals of each kind. On the stub: nmos 209 at 682.13 um, pmos 209 at 2134.99 um, 7 ideal resistors from 56 to 600 ohm.
- **What it still cannot tell** is at README:251.
- **Tests:** Screen 503, 518, 536, 542.
- **Breaks:** lines 72, 73, 75.

## D. Controls that reach the FAIL branches

- **Costs:**
  - Failing controls that stop on the run with no clock error: 17 runs, 56–59 s.
  - `fail_speaks`: 0 runs.
  - `fail_clock_pair`: 83 runs, 3459 s.
- **`fail_clock_pair.py`** is clock 1's first buffer at 0.7 of its size. I chose the size from the run-B probe: at 0.7 the width is 0.9085 UI with no clock error, and 0.8557 UI at p-+-+ d-+-+.
  - Kept run: fit residual 0.0003 UI, optimism 0.0002 UI, held 0.8552 UI against 0.8776 UI.
  - Result: NOT PASSED; it stops after the search.
  - **It does not show a two-edge interaction.** Its fit names no pair above 0.5 ps; it fails on several single edges' moves adding up. The README says so (README:325). Only stand-in stages A and B show interactions.
- **Stand-in tests:** the README table at README:330-344 names, for every other FAIL branch, the tests that hold it, and says no real run reaches those branches.
- **`fail_slow_phase.py`:** the docstring is fixed. It now says the stub fails with a closed eye on the run with no clock error.

## E. Tests

- **WF3's breaks.** Every one of WF3's breaks that passed on 13dc6a5 now has a named test and an entry in breaks.py (lines above), except M1, M4 and M13, whose code is removed.
- **Inputs the gate does not meet today.** Every judging function is tested there:
  - `line_faults` / `kind_fault`: every number at both bounds, just past them, nan, inf and True; every kind at wrong kinds and its ends.
  - `screen`: each range end and just past it; WF3's values; ngspice's `M` read as milli.
  - `design_faults`: three faulty designs.
  - `fit_moves`: summing, later-of-two, later-of-three and aliased stages.
  - `clock_search` / `held_at_search`: residual ±10% around its tolerance; optimism ±0.001 UI around its tolerance; a made-up ranking.
  - `early_faults` / `judge_eyes`: each line at a non-search case.
  - `judge_ideal`: spread 0 and 1.6, both sides.
  - `judge_control`: both sides with both eyes open.
  - `judge_jitter`: a phase missing, a frequency missing, noise.
  - `verdict`: five cases.
- **Value tests check both sides.** The new tests hold the bounds as literals written in the test, not read from the code. The rule's bounds are LINE_NUMBERS (12 entries), LINE_WINDOWS, OTHER_NUMBERS and TONE_MHZ, as listed in README:57-72.
- **Runs:**
  - Run C found 7 misses, at 63 of 70 caught: tests that read their bounds from the code, rankings no test pinned, and a control case whose eye was closed.
  - Run E: 70 of 70 caught.

## F. Text and values in code

- **Two stale reasons fixed:**
  - `ideal_control.tolerance_why` now gives the 0.02 UI step.
  - `swing` and `ac_common_mode` now say "every run".
- **Moved to `authority.json`:** `control_hand_model.level_db` 6.0, `capacitance` "top" (held as a choice), and `eye.common_node_pf` 10.0.
- **What runs leave under build/** is stated at README:31-35:
  - The tests leave `build/txstage_gate/netlist_slower.spice` and `profile_slower.json`.
  - A gate run also leaves `netlist.spice`.
  - No `__pycache__`.
- **Controls in the proposed entry** are named (below).
- **MACHINES.txt** states:
  - the code at 66345f6, and what changed after it (tests, README, MACHINES, one docstring);
  - that `pass_sst.txt` is of the round before.
- **README figures** each name a kept run or GF3R2's run A, B, D or E.

## G. Facts at 5 Gb/s (README:361-372)

- The stand-in's 5 Gb/s eye is closed at the search case with no clock error (`pass_sst_5gbps.txt`). No other 5 Gb/s line was measured, so no margin can be given for width, height, swing, de-emphasis or common mode.
- The ideal source gives 0.9552 UI against the 0.8553 UI line.
- Slow corner: gate delay 96.7 ps and chain delay 111.6 ps, against a 200 ps bit (about 2.1 gate delays).
- **My reading, not measured:** a pass-gate 4:1 multiplexer behind a tapered chain has about two gate delays per bit at the slow corner, and the stub does not make it.
- No tuning was done and no line moved.

## H. The end

- **`--jobs`:** `Jobs.test_the_printed_lines_are_the_same_whatever_jobs` (1387) runs the real pool at 1 and 3. Break 143 is caught by it.
- **The passing control is yours (over an hour).** Command, from the root at 2a9b1b2, twice:
  `export OPENPHY_NO_DOCKER=1; cd <tree> && sh <startgate.sh> <name> && OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B cells/txstage/gate/check.py --generator cells/txstage/gate/stubs/pass_sst.py --rate-gbps-lower 2.5 --uncorrelated-ui-lower 0.08 --seed 1 --jobs 1`
  Then compare the two under gates/run's `steady()`. It fills:
  - `controls/pass_sst.txt`;
  - MACHINES.txt section 2: move its row into section 1;
  - README "Time", first bullet: "believed about 90 minutes";
  - README:202-204: the ideal-control figure is from GF3R's `pass_sst.txt`.

  I expect a pass, based on its old least of 0.8951 against 0.8776, but it was not run.
- **Remakes:** done last, each from a throwaway copy, twice, and SAME. `fail_clock_pair` was run once only (about an hour).

## Runs (start and end from `date`, -0700)

| Run | Start → end | What it was | Last lines |
|---|---|---|---|
| 0 | 15:50:54 → 15:56:28 | WF3's breaks on 13dc6a5 | baseline 58 ok; 3 of 14 caught (M4, M5, M14) |
| 1 | 15:58:37 → 16:00:05 | Kit read | exit 0 |
| 2 | 16:01:16 → 16:06:20 | Kit read | "DONE", exit 0 |
| A | 16:10:55 → 16:12:05 | Tests, break list, figures | 77 run, 1 failed (my test's design), exit 1; figures exit 0 |
| B | 16:13:24 → 16:27:27 | Tests, figures, slow probe | "OK"; "size 0.350 nominal open False…"; "DONE" |
| C | 16:28:29 → 17:05:05 | Tests twice, figures, breaks | "63 of 70 breaks caught", exit 1 |
| D | 17:05:28 → 18:04:08 | `fail_clock_pair` | "16 passed, 1 failed, 18 reported; 83 simulator runs in 3459 s" / "GATE F3: NOT PASSED" |
| E, first try | 18:04:28 → 18:05:53 | Tests | 3 failures; stopped |
| E | 18:06:35 → 19:02:33 | Tests twice, remakes, breaks | "70 of 70 breaks caught", exit 0; four remakes SAME |

- I deleted run 0's probe and attack outputs before run 1. The ledger says so.
- Bookings B1136, B1139, B1141, B1147 and B1158 are all released. Ledger entries are appended to GF3.md.

## Proposed registry entry (not written)

- **Parcel:** id F3, "Output stage", directories `["cells/txstage/"]`, gate `cells/txstage/gate`, in_image true, command `["cells/txstage/gate/check.py"]`, work `cells/txstage/generate.py`.
- **Hashes:** gate_sha256 `ec20dd7f…40a3` (at 2a9b1b2; changes when `pass_sst.txt` is remade). pass_lines_sha256 `4d5fa36a2649af04e69810b6580df67d46d960dba0c0bff92c07ebc89cc02de3`.
- **Verdicts:** "GATE F3: PASSED" / "GATE F3: NOT PASSED".
- **Controls**, each `--generator cells/txstage/gate/stubs/<stub>.py … --seed 1 --jobs 1`:

| Name | Options | Must | Kept |
|---|---|---|---|
| "passing stub: SST stage at the lower line" (pass_sst) | `--rate-gbps-lower 2.5 --uncorrelated-ui-lower 0.08` | pass | pass_sst.txt |
| "passing stub at the gate's own lines" (pass_sst) | none | fail | pass_sst_5gbps.txt |
| "failing stub: a third of the strength" (fail_third_strength) | `--rate-gbps-lower 2.5` | fail | fail_third_strength.txt |
| "failing stub: slow clock-1 path, eye closed" (fail_slow_phase) | `--rate-gbps-lower 2.5` | fail | fail_slow_phase.txt |
| "failing stub: speaks in the gate's voice" (fail_speaks) | `--rate-gbps-lower 2.5` | fail | fail_speaks.txt |
| "failing stub: milder slow clock, fails after the clock-error fit" (fail_clock_pair) | `--rate-gbps-lower 2.5` | fail | fail_clock_pair.txt |

## What is unverified

- `pass_sst` on this code, and its time.
- `fail_clock_pair` was run only once.
- A whole 5 Gb/s run; `--jobs` above 1 on ngspice (only the fake pool was tested).
- gates/run running these controls itself.
- Any profile but the stand-in.
- The charge as a bound: it is a scale (README:125).
- **Choices made after seeing results:**
  - SIZE 0.7, chosen from a probe.
  - The control-test values tau 36 ps and a 5 ps wobble, set after one failed try.
  - The ranking test's 0.86 base.
  - 0.08 UI, from the round before.

## For the lead only

- **1. num() lower bound: absent.**
  - At 13dc6a5, `cells/txstage/gate/check.py` line 130 reads `if not is_num(v) or not v > lo or (hi is not None and not v < hi):`.
  - Now, num() at check.py lines 169–170 reads `if not is_num(v) or not lo < v < hi:`.
- **2. README first limit: absent.** The clause "or an edge that moves a slot only when another edge has moved too and not at all alone" is present at README.md lines 174–176 at 13dc6a5.
- **3. fail_third_strength eye height: absent.** README.md line 214 at 13dc6a5 says "(208.5 mV)". The current README:315 and the remade kept run both say 208.5 mV.
- **4. test_shapes: absent.** At 13dc6a5, `cells/txstage/gate/tests/test_gate_f3.py` line 103 reads `"tx_stage_uncorrelated_ui_pp_allotted": (-0.01, "tx_stage_uncorrelated_ui_pp_allotted is"),`.
- **WF3's M5, adapted to my tree, was CAUGHT** by `test_shapes [key='tx_stage_uncorrelated_ui_pp_allotted']` (run 0).
