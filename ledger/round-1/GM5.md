# GM5: gate M, fifth round (ledger, append only)

## Thu Dec 10 07:47 USMST 2026 — the edits, before any run

Worktree C:\Users\logan\source\repos\OpenPHY-parcels\gate-M4, branch gate-M4, on 2f49414.

- The plants: README.md line 210 says one rotator step, 0.01562 + 0.02 = 0.0356 UI; check.py line 70 has
  `invalid="warn"`; test_gate_m.py has `half[:5]`; README "A warning's cause." is there (line 269 at 2f49414).
- check.py: `unread()` tests every figure a line judges with np.isfinite and FAILs by name (1a, 1b, 1c, 2, 3a,
  3c); 3b fails a run whose figures are not finite (`readable`, and a FAIL line counting such runs); the step
  sums are kept with np.maximum (Python's max dropped a NaN); 1c no longer counts a NaN bandwidth as a miss;
  `SETTING_KEYS` and `check_setting` require ten keys, each of its kind; 3b's null-limit branch removed.
- tests: the boundary at 0.99e-6 and 1.01e-6; moves in the first and the last update; check 2's lost line both
  sides; divide, overflow and invalid each heard; complex-dot overflow and zeros (1c no PASS); each check's
  figures not finite; the setting's keys.
- breaks: WM4's six with this tree's texts, 18 more for GM5; 160 in all, each text found once (`--list`).
- README: the warnings and the finite test, parcel M's model measured by the sum, 8 lines shown, the setting's
  keys, eleven limits, and the key for USB's bounded jitter (the lead's addition).

Measured: `breaks_gate_m.py --list` on the desktop: 160 breaks, 0 not found once. No run on aibox yet.
Believed: the tests pass; not yet run.
For: the GM5 report.

## Thu Dec 10 07:53 USMST 2026 — tests, the commit, the hash

- aibox, image, env/run, one process: `python3 -I -B tests/test_gate_m.py`, 07:47 to 07:50: `Ran 120 tests in
  165.532s`, `FAILED (failures=1)`: test_3b_fails_a_figure_it_cannot_read expected 24 runs; two seeds give 18.
  Fixed the test. Rerun 07:50 to 07:53: `Ran 120 tests in 171.916s`, `OK`. (README prose, the authority's
  step_limit_note and the README's lines changed after that run's upload; no test reads them.)
- Commit 58992d6 on gate-M4. `python -I -B gates/run --hash`: M d584157d94db148ad0291dbfb2be14d4c569e962bb7319ccb65ba42cc93e2687,
  pass_lines e52a24da8cb0505de18c65b7b057b87c18bb0f5ec17cae8a0210861379deed53.
- Booking B1030, aibox shared, 07:51 to 08:15. Started 07:53: `breaks_gate_m.py --jobs 1 --quick` on WM4's six.
  A controls run failed at once (its script was in build/, which env/run does not send); moved to an untracked
  tests/gm5_controls_scratch.py, to be removed after.

Measured: as listed.
Believed: the five controls' output is unchanged (no printed line changes for finite figures); not yet run.
For: the GM5 report.

## Thu Dec 10 08:04 USMST 2026 — WM4's six breaks, three controls

- aibox, image, one process, 07:53 to 07:59: `breaks_gate_m.py --jobs 1 --quick` with WM4's six by `--only`:
  unbroken 120 pass (155 s); `6 of 6 breaks caught; 368 s`, exit 0. Each caught by a test that failed:
  overflow by test_a_division_by_zero_an_overflow_and_an_invalid_value_are_each_heard; the last span and the
  first spans by test_steps_moved_reads_the_first_and_the_last_update_of_a_trace (failed; the five-sample
  test_steps_moved_takes_a_span_of_exactly_one_update errored on both, an empty array); 3b over a word by 13+
  test_3b_* (failed); 1c's bandwidth by test_1c_passes_only_when_the_doubled_latency_misses_a_line; 2's lost
  lock by test_lock_is_lost_only_past_the_authoritys_lost_line. Saved: scratchpad gm5_breaks_wm4.txt.
- aibox, 07:59 to 08:03, commit 58992d6's tree: fail_step_limit, fail_step_dither (--only 3c) and pass_loop by
  their registry commands against the kept runs, masking only " in N s" at a line's end: 7/7, 7/7, 45/45
  lines, 0 differing; exits 1, 1, 0. Started 08:03: fail_latency and fail_no_saturation.

Measured: as listed.
Believed: the 18 GM5 breaks are each caught; not run (time).
For: the GM5 report.

## Thu Dec 10 08:10 USMST 2026 — the last two controls; stopped for the quiet window

- aibox, 08:03 to 08:09: fail_latency and fail_no_saturation against their kept runs: 45/45 and 45/45 lines,
  0 differing, exits 1 and 1. With the three above, the five controls' output is unchanged on 58992d6's tree.
- tests/gm5_controls_scratch.py removed; worktree clean at 58992d6. B1030 released 08:09:58. Nothing of mine
  is running on aibox.

Measured: as listed.
Believed: as above.
For: the GM5 report.

## Thu Dec 10 10:33 USMST 2026 — after the quiet window: breaks, tests, parcel M, the commit

All on aibox in the image through env/run, one process at a time; B1041 (09:53 to 10:40) and B1055 (10:40 to
10:55), both released 10:33.
- 09:53 to 10:20: `breaks_gate_m.py --jobs 1 --quick` with 26 breaks by `--only` (the 18 GM5 ones and the 8 whose
  texts GM5 rewrote): unbroken 120 pass (138 s); `25 of 26 breaks caught; 1653 s`, exit 1. NOT CAUGHT: "1c: no
  crossing taken for a miss (as before GM5)", whose added `or math.isnan(bw)` unread() makes unreachable.
  "GM5: a key left out not refused" was caught by an error (KeyError) only. Saved: scratchpad gm5_breaks_26.txt.
- Mended: the 1c break now restores 1c as before GM5 whole (bw out of unread(), and `or math.isnan(bw)`); the
  keys test turns a KeyError into a failure. 10:21 to 10:25: those two: `2 of 2 breaks caught; 205 s`, exit 0;
  1c by test_1a_1b_and_1c_fail_a_figure_they_cannot_read and test_1c_passes_only_when_the_doubled_latency_misses_a_line
  (failed); keys by test_the_setting_must_hold_every_key_the_gate_and_the_call_read_each_of_its_kind (failed).
- 10:25 to 10:28, the final tree: `Ran 120 tests in 178.275s`, `OK`.
- 10:28 to 10:33: parcel M's model and setting at f6b8156 (git show into an untracked pmscratch/, removed after)
  through the whole gate: `30 passed, 0 failed, 0 with no pass; 380.0 million UI simulated in 297 s`,
  `GATE M: PASSED`, exit 0; step limit 2.000000 in 3b and 1.000000 in 3c.
- Commit 5120e10. `gates/run --hash`: M d584157d94db148ad0291dbfb2be14d4c569e962bb7319ccb65ba42cc93e2687 (as at
  58992d6: only tests changed). git status clean.

Measured: as listed.
Believed: the whole run of 160 breaks catches all; not run (the lead's).
For: the GM5 report.
