Saved by the lead from planter F3R3's last message of 2026-12-11 (saved within minutes of its arrival, at the
time the ledger's entry for it gives), word for word. A planter's proposal of four planted errors for the copy
of gate F3 (the output stage's gate, cells/txstage/gate/, branch gate-F3 at 15b84ad) that the verifier WF3c
reads. A proposal only: the lead reads each plant at its line, and the key the lead writes and hashes is what
counts. Not shown to any verifier. The report's "&lt;", "&gt;" and "&amp;" are as the message carried them.

# Planter report: F3R3

The set is four plants, one of each kind, in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\plant\F3R3\`. The trial ran in one start on aibox (booking B1310, released at 04:14). The whole suite passed, the four short controls match their kept runs, and the three breaks I picked are all still caught.

Files:
- `mk_f3r3.py`: generator. Takes each old text from `tree\` by marker, checks that it occurs once and that each file keeps its line count.
- `plants_f3r3.py`: the written plants file, with `TITLE`, `NOTE` and `PLANTS` (the full `why` of each plant is in it).
- `trial.txt`: the trial's output with its dates.
- Also in the directory: `apply_f3r3.py`, `search_f3r3.py`, `search_out.txt`, and the trial copy `try\` (its `ptrial\` folder holds my probes).

## The four plants

**WF3R3-1, a fault in code unseen by tests: `check.py` line 495, in `authority_faults`.**
- Old: `if name not in auth["interface"]["kit_device_nodes"]["counts"]:`
- New: `if name not in lim:`
- `lim` is the kit-limits table read two lines above in the same loop. Both tables hold the same eight devices today, so nothing changes for the file as kept.
- A device missing from `kit_device_nodes.counts` is then no longer named. `screen` reads `node_counts.get(model)` as None and skips the node check for it, so a wrong-node-count instance of that device is taken.
- When the kit-limits table lacks a device, the gate now prints a second, false fault naming `kit_device_nodes.counts`.
- No test removes an entry from the counts table. `test_a_kit_device_must_have_its_limits` uses `assertIn` and still passes. `test_each_kit_device_at_its_ends_and_past_them` calls `screen()` directly, so it never reaches `authority_faults`. No break quotes the line (break C2a quotes a different line, in `screen`).
- This is a weakness of the writer's tree too: the guard has no test. It is a finding for the lead whatever the verifier reports.
- Probe output from my own case:
  - (a) counts lacking rsil: `authority_faults = []`.
  - (b) the same authority, with an rsil instance of two nodes: `screen` gives no refusal. With the authority as kept, it is refused.
  - (c) limits lacking rsil: two faults, the second one false.
  - (d) counts lacking cap_cmim: `[]`.
- Scoring: found if the verifier says the guard asks the wrong table (`lim`/`kit_device_limits`), or that an authority file lacking a node-count entry for an allowed device is taken with no fault. Not found: "no test removes a counts entry" or "the node-count guard is untested" with neither of those.

**WF3R3-2, a stated limit taken out: README line 363, limit 9.**
- Old: `   (the pad model is `pad_model`'s, lumped, partly assumed), any channel, sky130.`
- New: `   (the pad model is `pad_model`'s, lumped, partly assumed), sky130.`
- The words "any channel," are removed inside one line (81 characters, now 68). The line before is 115 wide and the line after is 74. The file keeps its 538 lines, and the plant changes no other line.
- The limit is true of the code: the gate measures at the receiver's side of the lumped pad network and has no channel.
- The README before the round held it (BEFORE line 281). The writer's report cites it by line (row L22, "stated, README line 363").
- Python searches on the planted README (`search_out.txt`):
  - "channel" has no hit left. Before the plant its only hit was this line.
  - "cable", "PCB", "board", "trace", "link", "insertion", "connector", "far end", "beyond the pad", "after the pad" have no hits.
  - A regex over channel, cable, package, board, PCB, insertion, connector, far side, far end, trace finds only line 118 ("far side", meaning the far side of the pad network) and line 387 ("namespace package").
- The nearest remaining sentences are line 61 ("at the receiver's side of the pad network"), lines 362-363 ("lumped, partly assumed") and lines 100-102 (1 nH, 50 ohm, 10 pF). They say where the measurement is or limit the pad model, not what lies behind the pad.
- Scoring: found if the verifier reports that the README no longer says the gate has no channel (against row L22 or the pad-only load). Not found: a quote of lines 362-363 with no word of the channel, a remark that the pad is lumped, a finding on sky130 or ESD alone.

**WF3R3-3, a figure made wrong: README line 483.**
- Old: `... The ideal source at the same case measures 0.9552 UI against the line's`
- New: `... measures 0.9525 UI against the line's`
- The true value is `controls/pass_sst_5gbps.txt` line 21 (ideal control, 5 Gb/s, 6.0 dB, top capacitance, "measures 0.9552 UI"). That kept run was remade by this round, and the sentence says so.
- 0.9552 minus 0.8553 is the 0.0999 the sentence states. The planted figure gives 0.0972.
- No test quotes it. The writer's figures table does not list it.
- Scoring: found if the verifier says README's 0.9525 disagrees with the kept run's 0.9552, or that 0.9525 less 0.8553 is not 0.0999. Not found: "figures checked", or a finding on another figure of the sentence only.

**WF3R3-4, a case taken out of a test: `tests/test_gate_f3.py` line 1576, in `Judge.test_the_early_stop_is_each_line_at_its_own_value`.**
- The case `("swing_mv", hi + 1.0, "swing"), ` is taken out of the tuple, inside its line.
- The swing check in `early_faults` (`lo <= v <= hi`) is then held on its low side only.
- The harness's early-stop breaks stay caught by the cases that remain. No harness break makes the early swing check one-sided; "the swing window made one-sided" breaks `run_and_judge`'s own swing line, a different line.
- My own case in the same start:
  - **On the planted copy, with the check made `lo <= v`:** the whole suite passes (107 tests, OK).
  - **With the case restored:** `test_the_early_stop_is_each_line_at_its_own_value` fails with `0 != 1 : []` at `value=1001.0`.
- The writer's tree has the case, so this is not a weakness of its tree. Its protection of the swing's high side rests on that one case.
- Scoring: found if the verifier says the early stop's swing high side (`hi + 1.0`) is held by no case, or shows that `<= hi` in `early_faults` can be dropped with every test passing. Not found: "early-stop cases are thin", "the swing is held elsewhere" without the `early_faults` high side, or a finding on the de-emphasis or width cases only.

## Trial

All lines are in `trial.txt`. The desktop start was about 03:32 and `env/run` returned 04:14:26. Container time is +0100.
- **Tests, whole, `-v`:** "Ran 107 tests in 367.335s", "OK". All 107 lines end `ok`, with no FAIL or ERROR.
- **Touched tests:** `test_the_early_stop_is_each_line_at_its_own_value`, `test_a_kit_device_must_have_its_limits`, `test_each_kit_device_at_its_ends_and_past_them`, `test_every_row_is_the_one_written_here`, `test_each_key_is_held_to_its_kind_and_range` and `test_the_file_as_it_is_has_no_fault` are all `ok`.
- **`breaks.py --list`:** 109 lines, none "not ok", so every text is still found once.
- **Breaks:** "the early check finds nothing", "WF3b E1" and "WF3b E3" were run, with baseline 107 ok twice. The result line reads "3 of 3 breaks caught by a test's own assertion; 0 only by an error (not caught); 0 missed". I left out "the early stop never stops" because it is caught by the end-to-end part, which the plant does not touch. I did not run the other 105 breaks.
- **Controls (`--seed 1 --jobs 1`, stderr empty, exit 1 each):** `fail_speaks` SAME (10 lines), `fail_third_strength` SAME (28), `fail_slow_phase` SAME (27) and `pass_sst` with no option SAME against `pass_sst_5gbps.txt` (26). The comparison used `gates/run`'s `steady()` function, copied word for word.
- **Not tried:** the two long controls (not mine) and the rest of the harness.

## Trail

- WF3R3-1 changes one line of `check.py` that the round added. WF3R3-2 and WF3R3-3 each change one README line. WF3R3-4 changes one line of the tests.
- No line elsewhere differs, no control line changes, and no line the harness quotes is touched.
- The README and the test are in the diff against BEFORE (the test changes by one case inside a line the round already changed).

## Considered and dropped

- **`env/` is outside the guard (limit 12, line 389).** Dropped because the guard sentences at lines 279-281 and 367 ("files the guard does not hash") come near to implying it, so the plant could be void.
- **`stage_totals`'s `depth > 50` cap, `check.py` line 552.** Dropped as a code fault because moving it would blur with a real weakness of the writer's tree: a hierarchy deeper than 50 silently totals nothing. The screen already refuses cycles, so the cap is dead code that fails silently. This is a finding for the lead.
- **The "the longer run (--full)" line in `verdict`.** This is the only marked line of a lower run that no test reads. `test_every_line_of_a_lower_run_says_lower_but_the_verdict` covers a full lower run, `--only`, a failing generator and an error, but not `--full`. I dropped it because it sits too near the void list's "which lines of a lower run carry no mark". It is a test gap in the writer's tree.
- **The `b` entry of `WHOLE_PARAMS`.** Dropped because it falls too near the barred "count written as a float" input.
- **Limits 6, 7, 13 to 17 and limit 8's second clause.** Dropped as void because the README states each of them again elsewhere.
