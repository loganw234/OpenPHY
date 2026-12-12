Saved by the lead from GM8's last message of 2026-12-10 (saved within minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the agent's own transcript. GM8 is the eighth
round of gate M (the loop model's gate, model/gate/), by the gate's writer, after the verifier WM7. Its claims are
claims until a verifier has read them. Its last section, "For the lead only", answers the lead's question about
particular findings of the last verifier and is cut from any copy given to a verifier. The report's "&gt;",
"&lt;" and "&amp;" are as the message carried them.
# GM8 report: gate M, eighth round

**Commit:** 36a33bd on branch gate-M4, worktree `C:\Users\logan\source\repos\OpenPHY-parcels\gate-M4`, on top of seam-5 (c3bd7db, a fast-forward). Not pushed.

**Gate hash** (`gates/run --hash` on the final tree): `M 8dffec73d86b5b8494e3589b857a84060a4f0673bd4380cff51a713e4d08db38`. Pass lines unchanged: `e52a24da…deed53`.

**Two things did not get done:**
- **An open finding of my own (C).** Running the least values through the gate's own command found `gate_choices.ramp_ppm_per_us = 5e-324`. It stops check 3a with "the gate stopped on an error it did not expect (ZeroDivisionError)": the closed form `want` underflows to 0 (`check.py` 1104–1105). Not mended: the final tree's two test runs had already ended.
- **Part of C's run is not done.** 22 cases of the least side were cut off by my time budget, and the greatest side was not run. It is the lead's (estimate below).

## Limits

### My list: what this round's changes leave unseen

| # | Item | Where it ended |
|---|---|---|
| M1 | Which cause is printed is decided by the highest point only. A gain that dips between points is not seen. | Stated, README 447–448: "Which of the two causes is given is read from the highest of the sweep's 18 points (not from its first), and not between them." |
| M2 | Whether the two readings were made apart. | Stated, README 125: "That they were made apart, by two people, is not something the gate can know; it knows only that they are two files." |
| M3 | Gains, offsets, bit times and tone sizes are unbounded; run lengths are bounded but the time a figure asks for is not. | Stated, README 430–435: "it does not bound a gain, an offset, a bit time or a tone's size … Nor does it bound the time a figure asks for … Such a figure is guarded by the registry's hash." **M3a, a finding:** a figure at the small end (ramp 5e-324) stops the gate in its own arithmetic. The README names only 1e300 and the model's result. Not mended. |
| M4 | A process the model moves out of its group. | Stated, README 172: "A process the model starts and moves out of that group on purpose (a new session, say) is not killed: it outlives the gate". |
| M5 | The gate itself killed by a signal. | Stated, README 171: "A gate that is itself killed by a signal kills nothing". |
| M6 | A line put into the output above the gate. | Stated, README 155–157: "a model's process can put a line into the output above the gate … the gate's last line and its exit code are not moved by it". |
| M7 | The import test sees only check 3c's path. | Stated, README 165–166: "It sees the modules check 3c's path loads; the other checks' paths are held by the imports at the top, not by that test." |
| M8 | Keys of the setting the gate does not know are handed on. Keys outside `paper_loop.config` are refused. | Stated, README 472: "Keys of the setting the gate does not know. They are not read by the gate and are handed to the model". |
| M9 | A model that hangs. | Stated, README 429: "A model that hangs. There is no timeout". |
| M10 | The answer's head over 1 MiB, or a head that is not an object, has no test. | **A finding, not mended** (see table E). |

### WM7's L1–L20, set against my tree

| Row | Where it ended |
|---|---|
| L1 | Stated, README 479: "0.01 UI at 18 frequencies, on the paper's loop only." |
| L2 | Was finding 2; mended (A). Stated, README 68–69: "Which is decided by the highest of the sweep's points, not its first". |
| L3 | Stated, README 450: "not held to give every line it would give with the gate's own files". |
| L4 | Was finding 9; mended (D). Stated, README 124: "`jitter_tolerance.readings` names two different files". |
| L5 | Stated, README 393: "It is computed from the tracking error and a Gaussian"; README 428: "use one seed each". |
| L6 | Stated, README 383: "A wobble of the frequency trace that stays inside the limit…". |
| L7 | Stated, README 424: "Check 3a measures only the linear detector". |
| L8 | Stated, README 468: "A phase that stands off the code grid by the same fraction at every bit time". |
| L9 | Stated, README 460: "The rest of `spec/targets.json`, key by key." |
| L10 | Stated, README 458: "That a pass line is the right figure." |
| L11 | Stated, README 83–84: "a long double's extra digits are rounded to a double's". |
| L12 | Stated, README 452: "A result of another array type. A masked array is refused". |
| L13 | Stated, README 78–80: "The kinds refused are numpy's b, c, m, M, O, S, U, V and T … a test holds that numpy has no kind but these". |
| L14 | Stated, README 450 (as L3). |
| L15 | Stated, README 458: "`pass_lines.M` is read whole for kind, sign and range". |
| L16 | Stated, README 187: "The model adds the random part itself". |
| L17 | Stated, README 385: "a model that recognises the gate's stimuli is outside what it can find". |
| L18 | Stated, README 429: "There is no timeout". |
| L19 | Was finding 6; mended (C). Stated, README 113: "the reading also refuses every combination the checks' arithmetic cannot judge". M3a remains open. |
| L20 | Stated, README 418–419: "A trace of one update or less … No run of the gate's is that short". It is now held by the README test (break "GM8 C: the README's limit…", caught in run D). |

## A. The cause is read from the highest point

- **The rule.** `check.py` 747: `NoCrossing("under" if db.max() < -3.0103 else "above", …)`. The README says which points decide at 68–71 and 447–448.
- **The shapes**, in `EighthRound.SHAPES` (`test_gate_m.py` ~3040). Each is driven through `peak_and_bandwidth` and through `check_1a` (3 FAIL lines) and `check_1c` (1 FAIL line). Each line must carry "and the gain does not fall 3 dB inside the sweep: the bandwidth lies above the sweep's top (4.5 MHz)…", and "3 dB down" must be absent. Test: `test_the_cause_is_read_from_the_highest_point_of_the_sweep_not_its_first` (3046).
  1. **A rise across the line that does not fall again** (-6 to 0 dB). The highest point is above -3.01 dB and no point after it falls below. So the bandwidth lies above the sweep, which is "above".
  2. **A first point at -3.5 dB with a peak at +1 dB**, flat at +0.5 after. The gain is above the line from the second point on and never comes back under. So it is "above". The first point alone would have said "under".
  3. **A rise to +1 dB, then a fall that stops at -2.9 dB.** No crossing below -3.01 dB after the peak, so the bandwidth lies past the top, which is "above".
- **Through the gate's own command.** `test_a_high_pass_model_through_the_gates_own_command_is_told_its_true_cause` (3066) runs `check.py --only 1a,1c` with a high-pass model, corner at 1 MHz (WM7's). It gets exit 1, 4 FAIL lines each with the "above" words, and `GATE M: NOT PASSED`.
- **The break.** "GM8 A: the cause read from the sweep's first point" (`breaks_gate_m.py` 646). Caught in run B1 by the first test above (failed).

## B. Every rule of the reading has a test

**WM7's breaks**, each now in the harness (646–673) and each caught by a failure in run B1:

| Break | Caught by |
|---|---|
| WM7-2 (`check_1c.setting`) | `test_every_rule_between_rows_is_held_at_both_sides` |
| WM7-5 (a setting named twice) | same |
| WM7-6 (`to_hz` above `from_hz`) | same |
| WM7-7 (`settle_ui` under `ui_a_run`) | same |
| WM7-8 (a vote's group) | same, and `test_wm7s_files_bad_only_together…` |
| WM7-9 (`check_3a.settings`) | `test_every_rule_between_rows…` |
| WM7-10 (a seed under 0) | `test_every_row_of_the_authority_is_held_at_both_sides_of_each_bound` |
| WM7-12 (a density over 1) | same |
| WM7-13 (0 where above 0 is needed) | same |

Also caught: WM7-3 and "GM8 B: a whole number under -2^53 taken, in the child", and "GM8 B: a run longer than MOST_UI taken".

**The rows table.** `rows_table()` (`test_gate_m.py` ~2889) has one entry per row of `AUTH_KEYS`: 65 rows. The test asserts that the two sets are equal in both directions. Every taken value must give no fault from `held_to`, and every refused value exactly one fault naming the file and the key. TINY is 5e-324 and BIGF is 1.79e308.

| Kind of row (rows) | Taken | Refused (both sides) |
|---|---|---|
| A number above 0 (`ui_ps`, `phase_gain`, `freq_limit`, `random_jitter`, `loop_gain`, held/lost lines, ramp, control gains, `from_hz`/`to_hz`, `tone_ui_peak`, `settle_periods`, `periods_measured`) | TINY, 1, BIGF | 0, 0.0, -TINY, inf, nan, True, "1", None |
| A count (`word_ui`, `latency_words`, control latency, `latency_times`, `window_words`) | 1, 2^53 | 0, 2^53+1, 1.0, True |
| A seed (all seven) | 0, 2^53 | -1, 2^53+1, 0.0, True |
| A run (`transfer.ui_a_run`, `ui_measured_at_least`, `check_2/3a/3b/3c.ui_a_run`) | 1, MOST_UI | 0, MOST_UI+1, 1.0 |
| A settle (`transfer.settle_ui`, `tolerance.settle_ui_at_least`) | 0, MOST_UI | -1, MOST_UI+1 |
| Bins (`histogram_bins`, `check_3b.bins`) | 1, MOST_UI | 0, MOST_UI+1 |
| `dpc_steps_per_ui` | 2, 2^53 | 1, 2^53+1 |
| `max_steps_per_update` | None, 1, 2^53 | 0, 2^53+1, 1.0 |
| `transfer.points` | 3, MOST_UI | 2, MOST_UI+1 |
| `halvings` | 1, 64 | 0, 65 |
| A share (`counted_from_share_of_run`, `step_limit_slack_steps`, `still_phase_steps`) | 0, 0.0, 1-2^-53 | -TINY, 1.0, True |
| A density (both) | TINY, 1, 1.0 | 0, 1+2^-52, True |
| `bit_error_ratio` | TINY, 1-2^-53 | 0, 1, 1.0 |
| `declared_steps_tolerance_steps` | 0, 0.5-2^-54 | -TINY, 0.5 |
| `skip_periods` | 0, 0.0, BIGF | -TINY, inf, True |
| Control `freq_limit_steps_per_word` | None, TINY, BIGF | 0, inf |
| `paper_loop.config.detector` | {"kind":"bang-bang"} | linear, an extra key, {} |
| `paper_loop.config.decimation` | vote 1, vote 2^53 | vote 0, vote 2^53+1, an extra key, boxcar |
| Linear and control detector | bang-bang, linear gain TINY | gain 0, linear with no gain, kind "x", an extra key, {}, a string |
| Linear and control decimation | boxcar, vote 1, vote 2^53, gain TINY | vote 0, vote 2^53+1, gain 0, an extra key, kind "y", {} |
| `settings` | one, at TINY, at BIGF | [], an empty name, `freq_gain` 0, bandwidth 0, peaking inf, a non-object |
| `readings` | two names | [], one, the same twice, the same by case, three, a path, ".", "" |
| `offsets_ppm` | [TINY], [-BIGF, BIGF] | [], [0], [inf], [True] |
| `search_ui_pp` | [TINY, BIGF], [1, 1+2^-52] | [1,1], [0,1], [1], three entries, [1,inf], [2,1] |
| `check_3a.settings` | [x], [x,y] | [], [""], [1] |
| `seeds` (3b) | [0], [2^53], [0, 2^53] | [], [-1], [2^53+1], [1.0] |
| Names (`check_1c.setting`, `check_2.setting`, `check_3b.rate`) | "x" | "", 1, None |

**Rules between rows**, in `test_every_rule_between_rows_is_held_at_both_sides` (3121). Each has a taken side and a refused side:

| Rule | Taken | Refused |
|---|---|---|
| A setting named twice | as is | two the same |
| `check_1c.setting` / `check_2.setting` is one of the paper's | each of the paper's names | another name |
| `check_3a.settings` are among the paper's | a subset | one more name |
| lost ≥ held | equal | lost one ulp under |
| `to_hz` above `from_hz` | one ulp above | equal |
| `settle_ui` under `ui_a_run` | run-1 | run, run+1 |
| A whole period of the lowest tone | settle + least | settle + least - 1 |
| Paper vote divides its word | 1, 2, 4, 8 | 3, 16 |
| Linear vote divides its word | 8 | 3 |
| Check 2's window ≥ 2 UI | 2 | 1 |
| Check 2's window inside the counted part | ww | ww + 1 |
| A rate of `targets.json` | as is | "9g9" |
| The skip short of the runs | (run-1)/longest | run/longest·(1+1e-12), 10 |
| `config` holds only the rows' keys | as is | `update_ui` "x", "about" |
| Together, 3c's run longer than its update | word+1 | word, 1 |
| Together, the control vote divides 3c's word | 1, 4, 20 | 3, 40 |
| A reading's point within MOST_UI for 1b | 3.6 kHz | 3.4 kHz, TINY |
| The setting: 3b's run longer than its update | upd+1, None | upd, 1 |

No row or rule was left without a case. **Findings of my own, mended:** `transition_density` over 1 and seeds under 0 had no case before this round, and runs had no top (MOST_UI was added).

**Refused kinds of a result**, `test_the_refused_kinds_of_a_result_at_both_sides_of_2_to_the_53` (3209):

| Bound | Taken | Refused |
|---|---|---|
| +2^53 | i53 (2^53) | big (2^53+1) |
| -2^53 | i53neg (-2^53) | bigneg (-2^53-1) |

The kinds b, c, m, M, O, S, U, V, T and masked are in `REFUSED_CASES` (2501). They are held through Model and through the child by `test_each_refused_kind_alone_is_refused_by_model_run` and `…_by_the_gates_child`.

## C. Files bad only together

**What the reading refuses now** (README 113–123):
- `check_authority` (`check.py` 408): skip past the runs; no whole period; a vote that does not divide its word (paper and linear); check 2's window under 2 UI; a key outside `CONFIG_ROWS`.
- `check_together` (496): 3c's run ≤ its word; a control vote that does not divide 3c's word.
- `check_reading`: 1b's run past MOST_UI.
- `check_setting(run=)` (1157): 3b's run ≤ the update.

**A block handed whole to the model:** an extra key in `paper_loop.config` is **refused, not stripped**. README 122: "dropped, the file would say one thing and the model be given another".

**Tests.** `test_wm7s_files_bad_only_together_are_each_a_fail_line_of_m_and_run_no_model` (3223) runs each of WM7's five cases, plus a run of 10^8 and `halvings` of 2^53, through `main`. Each is a FAIL line of M, and no model is run. The 12 GM8 C breaks (677–697) were all caught by a failure in run B2.

**Through the gate's own command with the passing stub** (driver `gm8_extremes.py`, in the scratchpad, not committed):
- **Together:** 9 cases, "side together: VERDICT 9; 316 s". Every case ends in a verdict line, none in an unexpected error.
- **Least:** 32 cases, with the rows of `paper_loop.`, `jitter_tolerance.` and `gate_choices.tolerance.` skipped (each runs all of 1b). "side least: UNEXPECT 1, VERDICT 9, not run 22; 314 s". The UNEXPECT is `ramp_ppm_per_us = 5e-324` (finding M3a). 22 cases were not run because the 300 s budget was spent.
- **Greatest:** not run. A sweep of 2e7 points, or 1b's runs of 2e7 UI at every step of its search, would take days to years. A whole greatest side is the lead's to choose; README 433–435 states it.

## D. Both readings

`two_readings` (`check.py` 274) requires two entries naming two different files, compared without case. README 124–125 says it. Test: `test_one_reading_or_the_same_reading_twice_is_refused` (3240). Breaks GM8 D ×2, caught in run B2.

## E. A cause named truly

`Model.run` (695) and `child.py` give `returned()`: "the model's simulate() returned nothing (None)…". Test: `test_each_cause_the_gate_gives_is_what_the_model_did` (3250), through Model and through the child.

| What the model did | What the gate says | Test |
|---|---|---|
| Returned None | "returned nothing (None); it must return a dict…" | test_each_cause (Model and child) |
| Returned a list | "returned a list; …" | same |
| A dict without a key | "the model's result has no 'freq_ppm'" | same; test_a_model_that_breaks_the_contract |
| An array of a refused kind | "the gate refused the model's result: …" | test_each_refused_kind_alone_… (model_run, child) |
| Raised | "the model raised ValueError: made to raise" | test_each_cause |
| `sys.exit(4)` | "the model raised SystemExit: 4" | same |
| Ended its process | "the model's process ended before it answered (it exited, or it crashed)" | same |
| Wrote bytes that are no answer | "…wrote something that is not an answer on the gate's pipe for answers (UnicodeDecodeError)" | same |
| A head over 1 MiB / a head that is not an object | the same words, "(a head of N bytes)" / "(a head that is not an object)" | **None: finding M10, not mended** |
| Printed | "model said: …", nothing stops | test_each_cause |
| Hangs | nothing (no timeout) | none; README 429 |

Breaks GM8 E ×3: "in the child" was caught in B2. "In Model" and "not an answer" were caught in run D, after the mend below.

## F. What the model's process can reach

- **F1.** `test_nothing_is_imported_after_the_gates_head_but_ctypes_and_planted_names_are_not_loaded` (3314, Linux):
  - it runs `check.py -X importtime --only 3c` with ten planted module names at the tree's top and in `model/gate`;
  - no planted module was loaded, and nothing but ctypes is imported after the "gate M  model:" line.
  - Break "GM8 F: an import after the first child" was caught by a slow test (B2). README 160–166.
- **F2.** README 150–157 says only what the gate does, then "What runs above the gate, and where its output goes, is the one command's to state, not this file's", and the limit with WM7's `GATE M: NOT PASSED`, exit 1. The README test asserts that "`env/run`", "container" and "first process" are absent. Break "GM8 F: the README describes what runs above the gate again" was caught.
- **F3.** The child is started with `start_new_session` (587), and `close()` does `os.killpg(…, 9)` (674) on every way out. README 168–175 also states the gate killed by a signal, and a process that leaves the group.
  - Test: `test_a_process_the_model_leaves_in_its_group_is_gone_when_the_gate_ends` (3344, a forking model; `/proc` read by the recorded PID).
  - Breaks "GM8 F: the model's group not killed" and "the README without the process group" were caught.

## G. The end

- **Kept runs** (run C, each from a throwaway copy, compared under `gates/run`'s `steady()`): pass_loop, fail_latency and fail_no_saturation (45 lines each) and fail_step_limit and fail_step_dither (7 lines each) are all "the same under steady()". None needed remaking.
- **Tests twice on the final tree** (run C): "Ran 167 tests in 328.330s OK" and "Ran 167 tests in 369.777s OK", with the same names.
- **`--list`:** "269 breaks, 0 whose text is not found once".

## Added point: breaks caught only by an error

- **The seven tests now fail by their own assertion.**
  - `refused_by()` (`test_gate_m.py` 34) turns an error into `self.fail`. It wraps every `check_setting` call (15), `check_1b`, `check_1c`, `Model.run` and the E test.
  - `guarded()` has a `try/except ValueError → fail`.
  - `--only` choosing nothing → fail.
  - `test_1c` asserts the gate's own words.
- **The harness** (`breaks_gate_m.py` 876, 1024):
  - It prints `CAUGHT ONLY BY AN ERROR` apart, and its last line reads "N of M breaks caught, K of them only by an error".
  - It exits 1 if K > 0.
  - Under `--quick` it runs the slow tests when the fast ones only errored, and keeps the fast tests' errors.
  - My first version dropped those errors, which made two E breaks read NOT CAUGHT in run B2. Mended, with break "GM8 G" and a `--quick` case in `test_a_break_caught_only_by_a_test_that_errored_is_told_apart_and_is_no_success` (1948).

Run B1's lines:
```
CAUGHT       unexpected error not caught in the gate's words: by test_an_error_the_gate_did_not_expect_stops_it_in_its_own_words (failed)
CAUGHT       a result with no key is not refused: by test_each_cause_the_gate_gives_is_what_the_model_did (errored), test_a_model_that_breaks_the_contract_stops_the_gate (failed)
CAUGHT       a setting named that is not the paper's is taken: by test_1c_runs_the_setting_and_the_latency_gate_choices_name (failed)
CAUGHT       1b: readings of unequal length taken: by test_1b_fails_readings_with_different_numbers_of_points (failed)
CAUGHT       harness: --only split at commas: by test_only_chooses_any_break_by_its_whole_name_and_no_other (failed)
CAUGHT       GM5: a null step limit taken: by test_the_setting_must_hold_every_key_the_gate_and_the_call_read_each_of_its_kind (failed), test_each_key_of_the_setting_at_both_sides_of_its_kind (failed)
CAUGHT       GM5: a vote of no group taken: by test_the_setting_must_hold_every_key_the_gate_and_the_call_read_each_of_its_kind (failed), test_each_key_of_the_setting_at_both_sides_of_its_kind (failed)
21 of 21 breaks caught, 0 of them only by an error; 1254 s
```

## Runs

All on aibox through the start gate. Times are desktop `date`, and load is aibox's /proc/loadavg.

| Run | Start (load) | End (load) | What it ran | Last lines |
|---|---|---|---|---|
| A | 19:09:39 (11.04 11.34 12.18) | 19:28:12 (8.85 9.56 11.21) | tests, `--list`, 46 breaks | "Ran 166 tests in 365.835s" OK; "268 breaks, 0 whose text is not found once". I stopped it at 19:27 (TaskStop, then PID 66752 found by its own script name, and its ssh 63092) because 46 breaks × ~120 s would have passed an hour. |
| B1 | 19:28:57 (8.17 9.25 11.02) | 19:57:45 (10.55 9.28 9.42) | tests, `--list`, 21 breaks | "Ran 167 tests in 326.167s" OK; "21 of 21 breaks caught, 0 of them only by an error; 1254 s" |
| B2 | 19:58:49 (10.24 9.45 9.47) | 20:42:59 (12.46 12.67 12.48) | `--list`, 21 breaks | "18 of 21 breaks caught, 0 of them only by an error; 2514 s". The 3 NOT CAUGHT are mended and caught in D. Stopped after its breaks (PID 2208, ssh 63444): its later tests were of a tree I had since changed. |
| C | 20:43:16 (12.07 12.58 12.45) | 21:21:37 (14.43 14.54 14.29) | tests twice, `--list`, kept runs, extremes | as in G and C. Its breaks did not run: my script misquoted one name, "no break is named …". |
| D | 21:24:12 (13.77 14.22 14.21) | 21:33:24 (12.35 12.70 13.47) | 4 breaks | "4 of 4 breaks caught, 0 of them only by an error; 497 s" |

The TimeSheet bookings B1172 and B1168 were released at 21:34:04.

## Registry entry

In `gates/parcels.json`, M: `"gate_sha256": "8dffec73d86b5b8494e3589b857a84060a4f0673bd4380cff51a713e4d08db38"`. `pass_lines_sha256` and the kept fields are unchanged.

## Where the brief did not fit the code

- Rows of names, objects and lists have no least or greatest; they are tabled by the values taken and refused.
- "Both sides of every bound" at 2^53 made runs unrunnable, so I added a top: MOST_UI = 20,000,000.
- The greatest side of C is days to years of run.
- F1 is held as "no import after the gate's first line but ctypes", for check 3c's path only.
- "Every way out" cannot include the gate itself being killed by a signal; the README says so.
- README 401's sentence is now at 447.

## Unverified

- M3a: the ramp at 5e-324, open.
- The 22 least cases not run, and the whole greatest side. Other tiny values (`from_hz` 5e-324, say) may stop the gate the same way.
- The E table's head-size and non-object-head cases (M10).
- The lead's whole break run with this harness. Only the 46 GM8/WM7 breaks and the seven of the added point were run here, plus GM6 E2.

## For the lead only

- **Finding 2's code fault and finding 8:** `model/gate/check.py` line 747 reads `NoCrossing("under" if db.max() < -3.0103 else "above", …)`. There is no `db[0] < -3.0103`.
- **Finding 3:** the bullet is present at `model/gate/README.md` 418–419: "- A trace of one update or less, with the step limit: … No run of the gate's is that short".
- **Finding 7:** `model/gate/README.md` line 109 reads "a seed a whole number of at least 0".
- **Finding 5:** `tests/test_gate_m.py` line 2501 reads `REFUSED_CASES = ("b", "c", "m", "M", "O", "S", "U", "V", "T", "masked", "big", "bigneg")`.
