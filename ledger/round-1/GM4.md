# GM4: gate M, round 4 (append only)

## Thu Dec 10 06:26 USMST 2026 — start, and the planted findings

Worktree `OpenPHY-parcels/gate-M4`, branch gate-M4, at 0aa3303, `git status --short` empty at 06:12.
`step_line` holds `good = moved <= limit + slack` (no `round()`); the bandwidth test has `delta=1e-4`; the
harness returns `0 if caught_n == applied == len(chosen) else 1`; gate M's registry entry has `"in_image": true`.
The unchanged tree's tests on aibox in the image (06:13 to 06:16): `Ran 93 tests in 153.102s`, `OK`.
Work begun: the step limit made a sum of moves; 3c's loop and 3b's rate moved to gate_choices; warnings made
lines of the gate; the harness mended (outcomes per test, caught only by name, --only by whole name, nothing
applied no success); a fifth control `stubs/fail_step_dither.py`.

Measured: the four planted findings absent from the tree (read); the unchanged tree's tests pass (93, OK).
Believed: the -6 dB break is caught by the bandwidth test (to be run).
For: the report's "planted findings".

## Thu Dec 10 06:33 USMST 2026 — the tests on the changed tree

First run (06:26 to 06:29, aibox, image): 111 tests, one failure, `test_3b_counts_only_after_the_periods_it_skips`:
its made-up spread-off error changed sign at every bit time, which is a phase stepping up and down inside every
update and now fails the step limit (4.56 steps in 4 UI). Its error, like the others' of that kind, is now a
triangle of 64 UI (`ripple`). Second run (06:29 to 06:32, aibox, image): `Ran 111 tests in 167.546s`, `OK`.
The sample of the break harness (42 breaks: every new or changed one and twelve old) started at 06:32, booked
as B1014.

Measured: 111 tests pass on the tree as it stands at 06:29.
Believed: nothing more.
For: the report's tests and breaks.

## Thu Dec 10 06:45 USMST 2026 — the sample of the break harness

aibox, image, 06:32 to 06:43, `--jobs 2 --quick`, 42 breaks chosen by `--only` (each a whole name): every break
new or changed this round (30: nine of the step limit, the setting read again, the three halves, 3c's three
loop figures, 3b's rate, 1a at -4 dB, four of warnings, eight of the harness) and twelve old ones (say: lines not
escaped; a result that is not finite is not refused; no pass ignored; 1a at -6 dB; 1a no inverted run; 1b
Gaussian at twice the jitter; 2, 3a and 3c counted from the run's start; 3b counted from UI 0; counted share
written in; step limit: not held). `unbroken: 111 tests pass, 0 skipped (168 s)`; `42 of 42 breaks caught; 675 s`;
exit 0. The output is `build/breaks_gm4_sample.txt` in the worktree. "setting read again after the model
exists" is caught by four tests of TheVerdict that err (they hand judge() the setting path "x"), not by the
slow test that was written for it, which was not run (--quick).

Measured: 42 of 42 caught, each by name, as above.
Believed: the other 95 breaks are still caught (not run).
For: the report's breaks.

## Thu Dec 10 06:57 USMST 2026 — kept runs, WM3's models, parcel M's model, the commit

All on aibox in the image through env/run (two at a time), B1014, released 06:56:
- Kept runs remade (desktop clock): pass_loop 06:44 to 06:49, exit 0, `GATE M: PASSED`; fail_no_saturation
  06:44 to 06:49, exit 1; fail_latency 06:49 to 06:53, exit 1; fail_step_limit 06:53, exit 1; fail_step_dither
  (new) 06:53 to 06:54, exit 1. Against the old kept runs only the step line's words and the time changed; the
  passing stub moves 2.000000 steps in 3b and 1.000000 in 3c, as before; fail_step_limit 13.000000.
  fail_step_dither: 3c's two lock lines PASS, the step limit FAIL at 3.000000 steps.
- WM3's kinds of model through the tree's check_3b and check_3c (scratch script, every seed, whole runs;
  container 0992378d5a3f, 14:49 CET): one step up and down at every UI, 10 PASS 1 FAIL (6.000000 steps; net
  2.000000); two steps, 10 PASS 1 FAIL (10.000000; net 2.000000); on the grid with one move an update from UI 0,
  1, 2 or 3: 11 PASS each, 2.000000; 3c one move a word from UI 0, 7 or 19: 3 PASS, 1.000000; 3c a step up and
  ten UI later down: 2 PASS 1 FAIL, 3.000000 (net 1.000000).
- Parcel M's model at f6b8156 (a copy of model/loop.py and model/setting.json in an uncommitted scratch folder,
  removed after) through `check.py --only 3b,3c`: 14 passed, 0 failed; the step limit 2.000000 in 3b and
  1.000000 in 3c. Its phase changes only at its updates (np.repeat of the update codes), as read.
Commit 2f49414 on gate-M4. `python -I -B gates/run --hash`: M 0b93deb20f43a0188db5292a0632c42af651802f9b6deeb798078c2f3e8cba4f.

Measured: as listed.
Believed: the full break run (137 breaks) would catch all; not run (the lead's, over an hour).
For: the report.
