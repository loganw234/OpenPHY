
## Thu Dec 10 18:56:19 USMST 2026 — GM8 starts

Brief brief-GM8.md read whole; WM7-report.md read whole. Merged seam-5 into gate-M4.

Measured: the merge (above).
Believed: nothing run yet.
For: the GM8 report.

## Thu Dec 10 19:17:57 USMST 2026 — GM8 changes made, run A under way

- check.py: rows with tops (MOST_UI = 20 million UI for runs and bins, 64 halvings), detectors and decimations of the
  one call's, two readings; rules between rows (period of the lowest tone, votes dividing words, window of 2 UI, 3b skip
  against its runs, paper_loop.config only its rows' keys); check_together (3c); a reading's 1b run under MOST_UI; 3b's
  runs against the setting's update; returned() and NOT_AN_ANSWER; the child's process group killed at close();
  numpy.ma and the unicode_escape codec at the top. child.py: a result that is not a dict told as returned.
- README: A, B/C, D, E, F1-F3 paragraphs; limits on short traces and on far figures.
- tests: class EighthRound (14 tests); KINDS_SOURCE i53neg; two expected messages updated. breaks: 34 added; GM6 E2's
  old text rewritten. --list on the desktop: "268 breaks, 0 whose text is not found once".
- Run A: start 19:09:39 (load 11.04), remote began 03:11:22 CET (19:11:22 here): "Ran 166 tests in 365.835s" OK;
  --list "268 breaks, 0 whose text is not found once"; 46 breaks by --only running.

Measured: the lines quoted.
Believed: the breaks will be caught (not yet read).
For: the GM8 report.

## Thu Dec 10 19:29:02 USMST 2026 — run A stopped; the lead's added point; run B1

- Run A: its 46 breaks took about 120 s each ("done 1 of 46 ... 125 s", "done 2 of 46 ... 117 s"), so the run would have
  passed an hour. I stopped it at 19:27: TaskStop on my background task, then Stop-Process on PID 66752 (python -I env/run
  -- sh tests/gm8_runA.sh, found by its command line, which names my own script) and its ssh child 63092. The container
  created 19:11:21 on aibox was gone at 19:28. Its first part stands: "Ran 166 tests in 365.835s" OK.
- The lead's added point (seven breaks caught only by an error): the harness now tells "CAUGHT ONLY BY AN ERROR" apart,
  counts it in its last line, runs the slow tests where the fast ones only errored, and exits 1 on any; the seven tests
  fail by their own assertion (refused_by(), and try/except in two). Two new tests are put among the slow ones.
- Run B1 (tests, --list, 21 breaks) started 19:29.

Measured: the lines quoted; the container's absence (docker ps on aibox).
Believed: nothing of run B1 yet.
For: the GM8 report.

## Thu Dec 10 20:03:19 USMST 2026 — run B1 read; run B2 started

- Run B1 19:28:57 to 19:57:45 (aibox load 8.17 9.25 11.02 at start, 10.55 9.28 9.42 at end): "Ran 167 tests in 326.167s" OK;
  "268 breaks, 0 whose text is not found once"; "21 of 21 breaks caught, 0 of them only by an error; 1254 s" (the seven of
  the lead's added point, GM6 E2, GM8 A, and the WM7 and GM8 B breaks). README edited after it started (F1 wording, a line wrap).
- Run B2 started 19:58:49 (load 10.24 9.45 9.47): --list, 21 breaks, tests, kept runs, extremes together and least, tests.

Measured: the lines quoted, read from scratchpad/gm8/runB1.txt and runB1.log.
Believed: B2 takes about 65 minutes.
For: the GM8 report.

## Thu Dec 10 20:44:58 USMST 2026 — run B2 read and stopped; two mends; run C

- Run B2 19:58:49 to 20:42:59 (load 10.24 9.45 9.47 at start, 12.46 12.67 12.48 at end): "268 breaks, 0 whose text is not found once";
  "18 of 21 breaks caught, 0 of them only by an error; 2514 s". NOT CAUGHT: the README's limit on a trace of one update or less;
  None told as a raise, in Model; something that is not an answer an error the gate did not expect.
- Why the two E breaks: my harness mend dropped the fast tests' outcomes when it ran the slow ones (told replaced, not merged), so
  a break the fast tests caught only by an error read NOT CAUGHT. Mended (merged; break "GM8 G: the fast tests' errors dropped
  when the slow ones are run", a --quick case in the harness test). And the E test now calls Model.run through refused_by().
  The README bullet had no test: the eighth round's README test now holds its words.
- B2 stopped at 20:42 after its breaks (its tests were of a tree I had since changed): TaskStop, then Stop-Process on PID 2208
  (python -I env/run -- sh tests/gm8_runB2.sh, by its command line) and its ssh 63444. Its container was gone at 20:45.
- Run C started 20:43:16 (load 12.07 12.58 12.45): tests 1, --list, 4 breaks, kept runs, extremes together and least, tests 2.

Measured: the lines quoted, from scratchpad/gm8/runB2.txt and runB2.log; docker ps on aibox.
Believed: the two E breaks are caught by a failure now (run C will say).
For: the GM8 report.

## Thu Dec 10 21:34:10 USMST 2026 — run C and run D read; commit; bookings released

- Run C 20:43:16 to 21:21:37 (load 12.07 12.58 12.45 at start, 14.43 14.54 14.29 at end): "Ran 167 tests in 328.330s" OK and
  "Ran 167 tests in 369.777s" OK (same names); "269 breaks, 0 whose text is not found once"; its breaks did not run (a name
  misquoted by my script: "no break is named ..."); kept runs all five "the same under steady()"; extremes together
  "side together: VERDICT 9; 316 s"; least "side least: UNEXPECT 1, VERDICT 9, not run 22; 314 s" (the UNEXPECT:
  gate_choices.ramp_ppm_per_us = 5e-324, ZeroDivisionError in check 3a: an open finding, not mended).
- Run D 21:24:12 to 21:33:24 (load 13.77 14.22 14.21; 12.35 12.70 13.47): "4 of 4 breaks caught, 0 of them only by an error; 497 s".
- gates/run --hash: M 8dffec73d86b5b8494e3589b857a84060a4f0673bd4380cff51a713e4d08db38; pass_lines unchanged. Commit 36a33bd.
- B1172 and B1168 released 21:34:04.

Measured: the lines quoted, from scratchpad/gm8/runC.txt, runD.txt and their logs; the hash and the commit.
Believed: nothing beyond them.
For: the GM8 report.

## Thu Dec 10 21:50:03 USMST 2026 — GM8b: merge, the mend, run E

- Merged 11cd438 (seam-5) with --no-ff: e57b86a. GM8's runs stood on c3bd7db.
- check_arithmetic (check.py) refuses by name: a tone of 1a/1c or a reading's point not under half the bit rate; tone_ui_peak under
  1e-290 or with a sum over a run not finite; search_ui_pp whose product is not finite above 0; an offset of check 2 or 3c, or
  check 3a's ramp, that makes a phase not finite; a ramp whose closed form is not finite above 0. whole_periods returns 0 past half
  a cycle a UI. Tests: TheMendOfTheEighthRound (two), the E test's two head cases. 13 breaks.
- Run E started 21:48:14 (load 7.78 8.01 9.84): tests, --list, 18 breaks. After it started I changed check_arithmetic's a_ui to
  check 3a's own expression (slope*1e-6*ui_s/1e-6): run F holds the tests twice on the final tree.
- Booked B1199 aibox 21:52-23:10 as OpenPHY/GM8.

Measured: the smoke of check_authority on the real files (as is: []).
Believed: run E ends near 22:15.
For: the GM8b report.

## Thu Dec 10 21:57:50 USMST 2026 — run E stopped; run G

- Run E 21:48:14 to 21:55:51 (load 7.78 8.01 9.84; 8.57 8.72 9.54): "Ran 169 tests in 325.616s" "FAILED (failures=1)": my new test's
  check 3c case, ('pass_lines.M.control_step_per_word.must_', []): at the file's 600000 UI no finite offset makes a phase that is
  not finite. Mended (the case runs with check 3c's runs at MOST_UI). Stopped (TaskStop; PID 70344, ssh 65380) since its breaks
  would have stopped on the failing unbroken copy. Its container was gone by 21:58.
- My edges re-computed with the gate's own functions outside the tests (gm8b_smoke2.py): faults 0.
- Run G started 21:56:40 (load 9.22 8.85 9.54): tests final 1, --list, 18 breaks, pass_loop kept, extremes least (the 22 and the
  ramp), tests final 2.

Measured: the lines quoted.
Believed: run G ends near 22:50.
For: the GM8b report.

## Thu Dec 10 22:49:38 USMST 2026 — run G read; commit; booking released

- Run G 21:56:40 to 22:47:09 (load 9.22 8.85 9.54; 10.24 10.81 10.34): "Ran 169 tests in 337.279s" OK and "Ran 169 tests in
  332.394s" OK; "282 breaks, 0 whose text is not found once"; "18 of 18 breaks caught, 0 of them only by an error; 1203 s";
  pass_loop "the same under steady()"; "side least: VERDICT 23; 809 s".
- Commit 97b4b66 on merge e57b86a; gates/run --hash M ee7fa56c807fafe9cbec65e7c5434e280dbdd0791b2be7644d3cca6ca0a1246b in
  gates/parcels.json; status clean. B1199 released.

Measured: the lines quoted, from scratchpad/gm8/runG.txt and runG.log; the hash.
Believed: nothing beyond them.
For: the GM8b report.
