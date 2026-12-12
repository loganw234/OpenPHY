Saved by the lead from GX6's message of 2026-12-10 (saved at 08:00 by the machine's clock, within a few minutes of its
arrival), word for word, by a script from the session's transcript. GX6 is gate X's writer in its sixth round
(on gate-X4); this is its report at the stop before the quiet window, with work left.

# GX6 report: gate X round 6

**State: partly done. I stopped on the lead's 07:58 clock.** Round 6's code, tests, README and kept runs are committed as **c32bc58** on gate-X4 (branch only, no push). Three things are still to do:
- the whole break run on the final tree;
- making the kept runs again, last, on the committed tree;
- comparing each with a second fresh run using `steady()`.

The worktree is clean. Booking B1016 was released at 07:59, and nothing of mine runs on aibox now.

## Commit and hash
- Commit: `c32bc58 Gate X round 6 (GX6): every kind held, factors in a ratio of 5/4, no count in the guard's line`
- `python -I -B gates/run --hash` at c32bc58, run on the desktop at 07:59:
  - X `4f8c46e8dd5778717b5073c182d8c94b92c979b8d0e392cf8a5f0feb734b1074`
  - X pass_lines `bf45066872bb8506248e6514a1c9abfbdd48b7f1062499819f39021695948b00`

## Planted findings
None of the four planted errors is in gate-X4 at 41ea01b, checked by grep:
- no `or within(ad / a, factors["area"]`;
- breaks.py has `if hit:`;
- the README says "would stay within the line";
- the test rounds to 9 places.

## The nine points
1. **Kept runs: partly done.**
   - The guard's PASS line no longer has a count. It names what it guards.
   - `KeptRuns` (no image needed) checks each kept run against what the gate prints now: the header is the table's command, the draw lines are the seed's, and the guard line is exact with no count. It also checks that no line counts files, that the (a)/(b) sizes are the seed's, and that the verdict and counts match the PASS/FAIL lines.
   - `NotOwned.test_the_guard_line_carries_no_count` runs the guard and holds its line to the kept one.
   - I looked for other kept figures that depend on files outside calib/gate:
     - The kit count comes from authority.json, which is inside calib/gate.
     - The ring and manifest hashes are of pinned files, so they cannot change without the verdict changing.
     - The target lines change the verdict if they change.
     - The only times are "in N s", which `steady()` masks.
     - I found no path or targets hash in a kept line.
   - **Not done:** the kept runs in c32bc58 were made 06:59–07:16 on the uncommitted round-6 tree, not last on the committed tree. No second fresh run was compared with `steady()`.
2. **Every kind held: done.** The kinds, structures and arithmetic are below.
3. **Ratio of at least 1.25: done.**
   - Factors are whole hundredths in [2.25, 6.00]. Any two satisfy 4·larger ≥ 5·smaller, as exact integers.
   - Tests: `test_factors_in_a_ratio_of_at_least_125` (exact ratio, both ends reached, authority values) and `test_the_ratio_at_its_boundary`.
4. **No traceback: done.**
   - Every module is loaded through `_load` before the catch. An absent, broken or raising module gives `FAIL gate <files> could not be loaded (...)` and NOT PASSED. This covers spec/__init__.py and spec/extractors.py.
   - Held by `Modules.test_each_module_absent_or_broken` and breaks `*_imported_outside` ×5 and `load_failures_not_said`.
   - The README has a table of every file the gate reads and does not own, with the test that holds each:
     - spec/targets.json: `NotOwned.test_targets_absent`
     - third_party/MANIFEST.json: `NotOwned.test_manifest_absent`, `test_manifest_of_another_form`, `test_manifest_without_the_entry`
     - env manifest: `NotOwned.test_env_manifest_absent`
     - ring netlist and table: `NotOwned.test_ring_netlist_absent`, `test_ring_table_absent`, `test_ring_table_not_a_table`
     - kit magic_terms: `MagicTerms.test_a_figure_the_file_does_not_say_is_a_fail`
     - spec/extractors.py: `Modules`
5. **WX3's five breaks: done.**
   - `wx3_two_files_one_name` and `wx3_no_file_named_allowed` each have a test: `ChangedFileControl.test_two_extraction_files_one_name` and `test_no_extraction_file_named`.
   - `wx3_plate_must_miss_dropped`, `wx3_nan_coupling_passes` and `wx3_nan_wire_passes`: the code they broke is gone.
   - **"Must then miss (a)" is removed:** it could not fail. The nan branches are replaced by the single division in `held`.
6. **Done.**
   - The cheat tests now expect exact lists of missed lines, and the exact expected-ratio string `expected 5.907 = (4.73 x 560.2 + 5.99 x 7929.5) / 8489.7`.
   - Part inputs read the magic_terms defaultareacap and defaultperimeter figures again on both kits ("the 19 figures").
   - The "8 to 14 %" sentence is replaced. The README now gives what was measured (3.95 to 11.79 % above fs) and names the seeds (25, 101, 2026, 7, 1, 2, 3).
7. **Done.** Every failing stub still fails for its own reason at seed 25 (kept runs below).
   - New stubs: `fail_perimeter_flow.py` (WX3's flow) and `fail_sideoverlap_flow.py`.
   - Registry entries and the targets sentence are below.
8. **Breaks: partly done.**
   - There are 72 breaks, each caught by a named test, but only across two trial runs on trees that differ from c32bc58 only in one test and the README:
     - 19 of 20 (count_back_in_the_guard_line not caught, so I added its test);
     - then **"breaks: 53 of 53 caught"** with baseline 111 tests OK.
     - Every break was caught at least once.
   - The whole break run on c32bc58 started at 07:46. Its baseline passed (111 tests). I stopped it at 07:59 because it could not end by 08:15 and it ran two workers.
   - **No final break-run last line exists.**
9. **README kind by kind: done.** It has a kinds table ("Held by", "Measured") and a "What the gate cannot see" section.

## Kinds, structures and lines
The control file is copied with each kind's figures times its factor. Arithmetic is over seeds 0..99999 on both kits, 200000 kit-draws, by sim6.py. Every cheat failed at every draw.

| Kind | Structure | Line | Cheat margin |
|---|---|---|---|
| overlap | Metal2 over Metal1 plates, per area from two squares | ratio = f_overlap ±10 % | another kind's factor: ≥20.0 % off |
| sideoverlap | 2 µm Metal2 strip beside a 20 µm Metal1 plate | top-bot, first copy over a second copy with sideoverlap at 1, = f_sideoverlap ±10 % | 20.0 %; left at 1: ≥46.7 % |
| area | two Metal1 squares to the substrate, per area | = f_area | 20.0 % |
| sidewall | pair coupling p-n | = f_sidewall | 20.0 % |
| perimeter (with area) | wire_c, wire_r capacitance | = (f_area·A + f_perimeter·P)/(A+P) in the file's own terms | wires by area / overlap / sideoverlap / sidewall: ≥18.9 / 12.8 / 12.9 / 12.9 % |
| — | resistance | = 1 | — |

Other cheats over the same draws:
- one number for all: ≥41.8 % off on the side line, 55.6 % on the others;
- the mean of the factors: 52.4 %;
- a kind left at 1: 46.7–55.6 %;
- WX3's perimeter-only flow: 55.6 %, on the Metal1 square and the side.

The side needs a second copy because the side moves with the overlap kind too: ×1.0695 (SG13G2) and ×1.0353 (sky130A) when overlap alone is doubled. Over the second copy it equals f_sideoverlap to 4 places at every probed seed on both kits.

## New draw (seed 25)
- Factors: area 4.73, overlap 2.97, perimeter 5.99, sideoverlap 3.75, sidewall 2.37.
- SG13G2: plates 114/23, Metal1 squares 75/38, side 200, wire_r 362, wire_c 100, pair 194 (µm).
- sky130A: plates 83/37, squares 125/35, side 141, wire_r 153, wire_c 184, pair 130 (µm).
- At this seed SG13G2's wire_c is drawn at 100 µm, the worked example's own length, so the table flow's (c) passes there.

## Kept runs in c32bc58
All at `--seed 25`, made on aibox through env/run 06:59–07:16. Counts are passed/failed/reported, and each run's last line is shown.

| Kept run | Counts | Last line |
|---|---|---|
| pass | 30/0/53 | GATE X: PASSED |
| fail_gap | 39/2/61 | GATE X: NOT PASSED |
| fail_overclaim | 29/1/53 | GATE X: NOT PASSED |
| fail_voice | 8/5/41 | GATE X: NOT PASSED |
| fail_ignores_copy | 17/15/53 | GATE X: NOT PASSED |
| fail_table | 10/30/59 | GATE X: NOT PASSED |
| fail_one_number | 19/13/53 | GATE X: NOT PASSED |
| fail_mean | 17/15/53 | GATE X: NOT PASSED |
| fail_perimeter | 25/7/53 | GATE X: NOT PASSED |
| fail_sideoverlap | 27/5/53 | GATE X: NOT PASSED |

How the new stubs fail:
- fail_perimeter: the square moves 5.990 against 4.73, and the side 1.000 against 3.75, on both kits.
- fail_sideoverlap: the side is 1.000 against 3.75 on both kits.

**Not shown: that each equals a second fresh run.** That comparison was never run.

## Tests
110 tests passed at 07:19. 111 tests passed as the trial and stopped-run baselines, with the guard test added. The final break run's last line is still to come (see point 8).

## Registry entries
Each command is `python3 -I -B calib/gate/check.py --flow <flow> --passed <passed> --ring calib/gate/stubs/pass_ring.py --seed 25`, run from the root. "kept" is `calib/gate/controls/<name>.txt`.

| name | flow | passed | must |
|---|---|---|---|
| pass | pass_flow.py | pass_passed.json | PASSED |
| fail_gap | fail_gap_flow.py | fail_gap_passed.json | NOT PASSED |
| fail_overclaim | pass_flow.py | fail_overclaim_passed.json | NOT PASSED |
| fail_voice | fail_voice_flow.py | pass_passed.json | NOT PASSED |
| fail_ignores_copy | fail_ignores_copy_flow.py | pass_passed.json | NOT PASSED |
| fail_table | fail_table_flow.py | fail_table_passed.json | NOT PASSED |
| fail_one_number | fail_one_number_flow.py | pass_passed.json | NOT PASSED |
| fail_mean | fail_mean_flow.py | pass_passed.json | NOT PASSED |
| fail_perimeter | fail_perimeter_flow.py | pass_passed.json | NOT PASSED |
| fail_sideoverlap | fail_sideoverlap_flow.py | pass_passed.json | NOT PASSED |

All flow and passed files are under `calib/gate/stubs/`.

## Sentence for spec/targets.json `pass_lines.X.rests_on.doubled_ratio_within_percent`
"The changed-file control (GX6): each kit's extraction files copied with every capacitance figure times its kind's factor (five kinds, 2.25 to 6.00, any two in a ratio of at least 5/4), and for the side structure a second copy with the sideoverlap kind at 1; each structure must move by its own kind's factor (plate per area: overlap; side, first copy over second: sideoverlap; Metal1 square per area: area; pair coupling: sidewall; each wire: (f_area A + f_perimeter P)/(A+P) in the file's own terms) and the resistance by 1, within 10 %; Magic 8.3.706 followed each to four places at the probed seeds, and another kind's factor is at least 20 % away."

## Where the brief did not fit
- **Range is 2.25–6.00, not 1.50–4.00.** Under 1.50–4.00, a ratio of 5/4 forces a factor within 10 % of 2. From 2.25, no factor is within the line of 1 or 2.
- **Sideoverlap is held by a ratio of two copies**, because Magic's fringe also reads the overlap figure.
- **The break run uses `-f` and two tree copies** to stay under an hour. That clashes with the lead's later one-process rule, so the final run needs either one worker (longer) or the lead's leave for two.
- **"Must then miss (a)" and the nan branches are removed.**
- **Wires answered by the perimeter kind alone still meet their lines at every draw.** The perimeter kind is 93–96 % of a wire; the README says so. WX3's flow is caught by the square and the side lines, not by the wires.
- **The kept runs were not made last on the committed tree, and the second-run `steady()` comparison was not done.** This was the 08:15 clock.
- **The kept runs predate one test** (the guard test) and the README edits in c32bc58. No gate code changed after they were made.

## Unverified
- Magic's fringe rule is believed, not read from Magic's source. Only the probes at seeds 25, 101, 2026, 7, 1, 2, 3 show the two-copy ratio cancelling it.
- `KeptRuns` cannot check extractor or FasterCap figures; only the one command's comparison sees those.
- I believe env/run's watcher ended the stopped break run inside the container when ssh closed (env/run `TIED`), but I did not look on aibox.
- The 53-of-53 and 19-of-20 trial results are on a pre-commit tree, not c32bc58.

## Left, after the lead's release (about 09:50)
1. The whole break run on c32bc58, one process or as the lead allows: `env/run -- python3 -I -B calib/gate/tests/breaks.py`, about 25 minutes with two workers.
2. Make the 10 kept runs again on the committed tree, plus a second fresh run of each, and compare them with `steady()`. Scratch script: `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\GX4\controls6.sh`.
3. Commit those, then take the hash again.

The ledger entry is appended to `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\GX4.md`. The probes are kept outside the tree in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\GX4\gx6probe_copy`.
