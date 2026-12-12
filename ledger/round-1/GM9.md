
## Fri Dec 11 03:59:05 USMST 2026 — GM9: work so far, runs 1 to 3, run 4 under way

(This file was begun late; the entries before this one were kept in the session only. The times below are those `date`
printed at each step.)

- Merged seam-5 (97a6c3e) into gate-M4 as d09cc22. Main work c4bc466; two test fixes 6662e19; the registry's hash
  5898f3a.
- check.py: one end of the model's group, in guarded()'s finally (STARTED, end_groups); caught signals (CAUGHT_NAMES and
  SIGRTMIN..SIGRTMAX) raise Stopped; head_fault, shape_fault, RecursionError caught; take() by select and readv;
  ended(); listen() keeps 8 lines of 4096; check_targets; K*freq_gain held; 3b's worst-error line held finite; follow()
  answers in NaN figures on nothing left. child.py: described() cuts at 1000; numpy's failed conversion is Refused
  unless the type has __array__. README: the ninth round's rules and limits. tests: class NinthRound; TURNED; refused_by
  no longer catches. breaks: 43 GM9 breaks; --list "325 breaks, 0 whose text is not found once".
- Run 1 (B1294), 02:44:43 to 02:52:53: "Ran 191 tests" FAILED (failures=2); both were the tests' own (the seventh
  round's README phrase; a gain of -3.0103 dB whose bandwidth lands exactly on freqs[1]). Mended in 6662e19.
- Run 2 (B1297), 02:53:52 to 03:21:35, on 6662e19: "Ran 191 tests in 458.460s OK" and "Ran 191 tests in 461.597s OK";
  hash M 8e4b10d40bda822ca1506e11cf5a3611633951be72e4f1ee08bc7239d6aeec91, pass_lines e52a24da...deed53 unchanged; the
  five kept runs each the same under steady().
- Run 3 (B1307), on 5898f3a, start load "8.63 8.60 9.19" at 11:22:28 CET, end load "11.77 12.08 11.81" at 11:57:02 CET:
  12 breaks of A, D, F, G: "12 of 12 breaks caught, 0 of them only by an error; 2073 s", "exit 0". Released 03:57:07.
- Run 4 (B1318, booked 03:58 to 05:05) started on 5898f3a: the 19 breaks of B and C, --jobs 2 --quick.

Measured: the lines quoted, read from each run's files.
Believed: run 4's breaks are caught (not yet read); the 12 of E need a fifth run.
For: the GM9 report.

## Fri Dec 11 04:49:56 USMST 2026 — run 4 read; a break added; run 5 under way

- Run 4 (B1318), on 5898f3a: start load "10.06 11.35 11.57" at 11:59:08 CET, end load "9.56 8.03 7.11" at
  12:49:46 CET; "unbroken: 191 tests pass, 0 skipped (476 s)"; "19 of 19 breaks caught, 0 of them only by an error;
  3037 s"; "exit 0". Released 04:49:51.
- Added the break "GM9 E: the model's group ended by SIGTERM, not SIGKILL" (WM8-9), commit 7f443aa (tests only; the
  gate's hash covers model/gate and is unchanged). Desktop parse check: 326 breaks, 0 not found once.
- Run 5 (B1332, booked 04:49 to 05:50) started on 7f443aa: --list, then the 13 breaks of E, --jobs 2 --quick.

Measured: run 4's lines quoted, read from its files.
Believed: run 5's breaks are caught (not yet run).
For: the GM9 report.

## Fri Dec 11 05:11:14 USMST 2026 — run 5 read; one break caught only by an error; run 6 under way

- Run 5 (B1332), on 7f443aa: start load "10.43 8.34 7.24" at 12:50:07 CET, end load "12.00 10.83 9.56" at 13:10:22
  CET; --list "326 breaks, 0 whose text is not found once"; "unbroken: 191 tests pass, 0 skipped (446 s)"; "13 of 13
  breaks caught, 1 of them only by an error; 1213 s"; "exit 1". Released 05:10:25. The one: "GM9 E: a crossing that
  ends on the line taken", by test_a_gain_of_exactly_minus_3_0103_db_is_on_the_line_and_the_next_float_each_side
  (errored): the flat sweep at the line came first in the test and errs under the break.
- Mend 2316f21: the case [0, L, L, -10, ...] (crossing at freqs[2]; freqs[1] under the break) read first.
- Run 6 (B1340, booked 05:11 to 05:55) started on 2316f21: the tests once, --list, that one break.

Measured: run 5's lines quoted, read from its files.
Believed: the break is now caught by the test's assertion (not yet run).
For: the GM9 report.

## Fri Dec 11 05:27:44 USMST 2026 — run 6 read; GM9's runs end

- Run 6 (B1340), on 2316f21: start load "9.34 10.28 9.47" at 13:11:48 CET, end load "25.14 16.93 13.52" at 13:27:40
  CET; "Ran 191 tests in 461.097s" "OK" (191 lines ending "ok"); --list "326 breaks, 0 whose text is not found once";
  "unbroken: 191 tests pass, 0 skipped (435 s)"; "GM9 E: a crossing that ends on the line taken: by
  test_a_gain_of_exactly_minus_3_0103_db_is_on_the_line_and_the_next_float_each_side (failed)"; "1 of 1 breaks
  caught, 0 of them only by an error; 489 s"; "exit 0". Released 05:27:45.
- All 44 GM9 breaks are now caught by a test's own assertion (runs 3 to 6). model/gate unchanged since 5898f3a, so the
  registry hash 8e4b10d4... stands. git status clean.

Measured: run 6's lines quoted, read from its files.
Believed: nothing further run in GM9; the F run over the 71 older breaks is the lead's.
For: the GM9 report.
