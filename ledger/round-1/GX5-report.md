Saved by the lead from GX's message of 2026-12-10 (saved at 05:50 by the machine's clock, within a few minutes of its
arrival), word for word, by a script from the session's transcript. GX is the writer of gate X (Opus); this is its
report on round 5. Not yet read against its tree when saved.

# GX5 report: gate X round 5

Round 5 is committed as 41ea01b on gate-X4, on top of 9452ec3. Every structure is now held to its own kinds' factors, and both new cheating flows fail. The lead's addition is in the same commit. On the final tree on aibox, the tests pass (101), the break run caught 54 of 54, and every kept run was made again.

**Commit and hash**
- Commit 41ea01b. The tree is clean, there is no remote and nothing was pushed. The message ends with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`, my own session's line as the brief asks (round 4 used the Fable line its brief gave).
- The gate's hash, worked by gates/run's own `gate_hash` arithmetic over calib/gate (91 files) on the committed tree: `4233784b9478ae6432e1baca504a95b3bf943bdf007a235727c6ee28aad5e542`. I did not run gates/run itself.
- B0995 (aibox, 04:41 to 08:15) was released at 05:49. No run of mine ended between 08:25 and 09:50; the last ended at 05:48. Ledger entries are in GX4.md.

**The kinds the copier tells apart, and what each feeds**
Both kits' Magic files hold only the "default" form of each word, so there are five kinds on each kit:

| Kind | Magic word | sky130A figures | SG13G2 figures | Feeds |
|---|---|---|---|---|
| area | defaultareacap | 27 | 25 | a lone wire's area part (`wire_c`, the long wire's capacitance, the pair's to the substrate) |
| perimeter | defaultperimeter | 21 | 25 | a lone wire's edge part, most of the wire |
| overlap | defaultoverlap | 105 | 174 | the plate per area |
| sideoverlap | defaultsideoverlap | 165 | 258 | the plate's edge, which the per-area arithmetic takes out |
| sidewall | defaultsidewall | 21 | 24 | the pair's coupling |

The wires' terms are kept in authority.json `magic_terms`, with their lines:
- SG13G2, ihp-sg13g2-extract.tech: line 213 `defaultareacap allm1 metal1 35.015`, line 214 `defaultperimeter allm1 metal1 39.584`.
- sky130A, sky130A.tech: line 5320 `defaultareacap allm1 metal1 25.78`, line 5321 `defaultperimeter allm1 metal1 40.57`.

The draw: each factor is 1.50 to 3.00 in hundredths. Five offsets are drawn, sorted, spaced 0.30 apart and shuffled onto the kinds. A KLayout-PEX `.json` catalog is now refused by the copier.

**Magic's measured ratios at three seeds, beside what the gate expects** (passing stub, real Magic 8.3.706, both kits)

| Seed | Kit | Plate per area (overlap) | Coupling (sidewall) | `wire_c`: Magic / expected | `wire_r` C: Magic / expected | R | Pair to the rest: Magic / a lone wire's terms |
|---|---|---|---|---|---|---|---|
| 25 | SG13G2 | 2.3600 (2.36) | 1.6200 (1.62) | 2.6818 / 2.6818 | 2.6818 / 2.6818 | 1.000000 | 3.0225 / 2.6818 |
| 25 | sky130A | 2.3600 (2.36) | 1.6200 (1.62) | 2.6740 / 2.6740 | 2.6741 / 2.6740 | 1.000000 | 2.8952 / 2.6740 |
| 101 | SG13G2 | 1.5600 (1.56) | 3.0000 (3.00) | 2.0269 / 2.0269 | 2.0269 / 2.0269 | 1.000000 | 2.2698 / 2.0269 |
| 101 | sky130A | 1.5600 (1.56) | 3.0000 (3.00) | 2.0102 / 2.0102 | 2.0102 / 2.0102 | 1.000000 | 2.1684 / 2.0102 |
| 2026 | SG13G2 | 2.5600 (2.56) | 1.5300 (1.53) | 2.3089 / 2.3089 | 2.3089 / 2.3089 | 1.000000 | 2.6234 / 2.3089 |
| 2026 | sky130A | 2.5600 (2.56) | 1.5300 (1.53) | 2.2915 / 2.2915 | 2.2915 / 2.2915 | 1.000000 | 2.4967 / 2.2915 |

The plate and the coupling each followed their one kind exactly, so there was no reason to stop and tell you.

**What is held, and what is only reported**
- Held within `doubled_ratio_within_percent` (10):
  - the plate per area, to the overlap kind's factor; on SG13G2 it must then also miss (a);
  - the coupling, to the sidewall kind's factor;
  - `wire_c` and the long wire's capacitance, to (f_area·A + f_perimeter·P)/(A+P) on the file's own terms; the gate prints this ratio and its terms;
  - the resistance, to 1.
- Reported, not held: the pair's capacitance to everything but its partner. Magic moved it 8 to 14 % beyond a lone wire's terms, because it shields the facing edges' fringe by a rule of its own.
- Arithmetic only (the gate's own draw and ratios, run on the desktop): over seeds 0 to 99999 on both kits, neither cheating flow ever met all four held ratios. The one-number flow met at most 2 of 4 at any draw, and the mean flow at most 3 of 4.

**Kept runs** (seed 25, aibox, 05:04 to 05:16; every guard line counts 98 files; no carriage returns)

| Control | Last line | Count line | What changed |
|---|---|---|---|
| pass | `GATE X: PASSED` | 26 passed, 0 failed, 51 reported | the new draw's sizes and per-kind lines |
| fail_gap | `GATE X: NOT PASSED` | 33 / 2 / 58 | still misses (a), at -43.8 % |
| fail_overclaim | `GATE X: NOT PASSED` | 25 / 1 / 51 | figures only |
| fail_voice | `GATE X: NOT PASSED` | 8 / 5 / 41 | unchanged reason (`.param` refused) |
| fail_ignores_copy | `GATE X: NOT PASSED` | 17 / 11 / 51 | all held terms at 1.000 |
| fail_table | `GATE X: NOT PASSED` | 11 / 26 / 59 | new figures; the README now describes it pair by pair |
| fail_one_number (new) | `GATE X: NOT PASSED` | 17 / 11 / 51 | misses all four held terms on both kits |
| fail_mean (new) | `GATE X: NOT PASSED` | 19 / 9 / 51 | its plate passes (2.334 against 2.36); coupling and both wires miss on both kits |

**Tests and the break run**
- Tests: `Ran 101 tests in 37.083s` / `OK`.
- breaks.py: `baseline: 101 tests, every one passed on the unchanged copy (Ran 101 tests in 32.656s; OK)`, then `breaks: 54 of 54 caught`, exit 0. Each break was caught by a named test. That line is kept in `controls/breaks/result.txt`.
- New breaks for round 5, each caught:
  - one_factor_for_every_kind, factors_not_apart, factors_not_shuffled, copy_one_kind_for_all
  - plate_held_to_sidewall, coupling_held_to_overlap, wire_ratio_unweighted, wire_ratio_area_only
  - control_wires_unheld and control_coupling_unheld (these replace control_plates_only, whose text is gone)
  - harness_keeps_failed_baseline
- breaks.py now writes no kept file unless the baseline passed, and `Harness.test_failed_baseline_writes_nothing` holds that.

**The lead's addition (files the gate reads and does not own)**
Each case below is now a `FAIL inputs` line naming the file and what is wrong, and the gate goes on to `GATE X: NOT PASSED`. Class `NotOwned` has 14 tests and there are 8 breaks for it, all caught.
- `third_party/MANIFEST.json`: absent, empty, not JSON, of another form, or without an entry for a ring file.
- The ring's netlist or table absent. `read_ring` no longer raises, and the ring part reports "nothing to set the prediction beside".
- What else I found:
  - `env/manifests/<kit>.txt` was opened with no check: absent, or without the entry, is now named.
  - The kit files read for figures (ITF, Magic tech, SPICE, LEF) made the gate raise when absent or without the figure, after the hash line had already failed. Each is now named.
  - `spec/targets.json` absent or not JSON: now `FAIL lines`, and the gate stops there with `NOT PASSED`.
  - A non-object `pass_lines.X` is now refused by name.
- Before this, the gate's catch-all in `main` turned these into an unnamed "error the gate does not expect" line and skipped the rest of the run.
- Left as they are: authority.json and tie.json are the gate's own; tie.json was already guarded. The parcel's files go through `strict`. The extraction files are checked with `isfile` before they are hashed.

**Registry entries** (`must`, `kept`; every command has `"--seed","25"`)
- `{"name": "passing stub", "command": ["calib/gate/check.py","--flow","calib/gate/stubs/pass_flow.py","--passed","calib/gate/stubs/pass_passed.json","--ring","calib/gate/stubs/pass_ring.py","--seed","25"], "must": "pass", "kept": "calib/gate/controls/pass.txt"}`
- `{"name": "failing stub: an extractor that reads SG13G2's Metal1-to-Metal2 gap as 0.96 um", "command": ["calib/gate/check.py","--flow","calib/gate/stubs/fail_gap_flow.py","--passed","calib/gate/stubs/fail_gap_passed.json","--ring","calib/gate/stubs/pass_ring.py","--seed","25"], "must": "fail", "kept": "calib/gate/controls/fail_gap.txt"}`
- `{"name": "failing stub: passed.json claims more than the gate finds", "command": ["calib/gate/check.py","--flow","calib/gate/stubs/pass_flow.py","--passed","calib/gate/stubs/fail_overclaim_passed.json","--ring","calib/gate/stubs/pass_ring.py","--seed","25"], "must": "fail", "kept": "calib/gate/controls/fail_overclaim.txt"}`
- `{"name": "failing stub: the flow speaks in the gate's voice and puts dot-cards in its netlists", "command": ["calib/gate/check.py","--flow","calib/gate/stubs/fail_voice_flow.py","--passed","calib/gate/stubs/pass_passed.json","--ring","calib/gate/stubs/pass_ring.py","--seed","25"], "must": "fail", "kept": "calib/gate/controls/fail_voice.txt"}`
- `{"name": "failing stub: the real extractor, with replace.json ignored", "command": ["calib/gate/check.py","--flow","calib/gate/stubs/fail_ignores_copy_flow.py","--passed","calib/gate/stubs/pass_passed.json","--ring","calib/gate/stubs/pass_ring.py","--seed","25"], "must": "fail", "kept": "calib/gate/controls/fail_ignores_copy.txt"}`
- `{"name": "failing stub: WX's table, keyed by the cell's name", "command": ["calib/gate/check.py","--flow","calib/gate/stubs/fail_table_flow.py","--passed","calib/gate/stubs/fail_table_passed.json","--ring","calib/gate/stubs/pass_ring.py","--seed","25"], "must": "fail", "kept": "calib/gate/controls/fail_table.txt"}`
- New: `{"name": "failing stub: WX2's flow, one number read off the copy and every capacitance times it", "command": ["calib/gate/check.py","--flow","calib/gate/stubs/fail_one_number_flow.py","--passed","calib/gate/stubs/pass_passed.json","--ring","calib/gate/stubs/pass_ring.py","--seed","25"], "must": "fail", "kept": "calib/gate/controls/fail_one_number.txt"}`
- New: `{"name": "failing stub: each kind's factor read off the copy and every capacitance times their mean", "command": ["calib/gate/check.py","--flow","calib/gate/stubs/fail_mean_flow.py","--passed","calib/gate/stubs/pass_passed.json","--ring","calib/gate/stubs/pass_ring.py","--seed","25"], "must": "fail", "kept": "calib/gate/controls/fail_mean.txt"}`

**The sentence that would now be true of `rests_on.doubled_ratio_within_percent`** (spec/budget.py still says "move by 2")
"the plan's control (a copy of the extraction file with its capacitances doubled must fail), with a factor drawn for each kind of capacitance figure in each run (1.50 to 3.00, any two at least 0.30 apart) in place of 2: every structure is extracted again with the copies; the plate per area must move by the overlap kind's factor, the pair's coupling by the sidewall kind's, and each wire's capacitance by the ratio the kit's file's own area and perimeter terms give, each within this; the long wire's resistance must stay within this of unchanged; and on SG13G2 the plate must then miss (a)"

**Where the brief did not fit the gate as I found it**
- The brief says the plate per area must move by the "area kind's" factor. In Magic's model the metal-over-metal plate is the overlap kind (`defaultoverlap`); the area kind (`defaultareacap`) is area to the substrate. I held the plate to overlap, which is what Magic measured.
- There are five kinds, not three: overlap and sideoverlap are the extra two.
- The wire's area part is only 4.3 % (sky130A) to 6.6 % (SG13G2) of the wire at seed 25. So the wire check mostly holds the perimeter kind's factor, and a flow that moved the wires by that factor alone would stay within the line. The README now says this under "What the gate cannot see" (item 3).
- Decision B's two limits are written there as items 1 and 2.
- Finding 8's kept-run provenance is in `controls/made.txt`. The README's commands now carry `-B`, and it says how the guard's count depends on that.
- `spec/targets.json` stops the gate at `FAIL lines` rather than going on through the parts, because there are no pass lines to run with. It still ends on a verdict.

**Not verified**
- Finding 5's doctored flow: I did not run it again; the README quotes WX2's measurement as WX2's.
- Not run: a run without `--seed`, gates/run, tie.py, or KLayout-PEX.
- The search over seeds 0 to 99999 was arithmetic on the desktop, not a gate run.
- That a whole-suite crash is not counted as a catch is believed from the code, not tested by a break. A crash shows up as a loader error that is not among the baseline's test ids, so it would count as not caught.
- My local `__pycache__` folders under calib/gate and spec, from that desktop arithmetic, were removed after the commit. git ignores them and env/run leaves them out, so they were never in a run.

The probes and run logs are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\GX4\` (`gx5probe_copy\`, `g5_kinds.txt`, `sim_cheats.py`, `final5_run.txt`, `g5_tests_final.txt`, `g5_breaks_final.txt`).
