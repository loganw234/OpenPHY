# OC2 ledger: the one command's two options mended

## 2026-12-10 05:44:39 -0700 | Begun; the planted errors are absent from my tree; gate D is registered here

Worktree C:\Users\logan\source\repos\OpenPHY-parcels\OC2, branch one-command-2 at a202cda, status empty.
Read brief-OC2.md, WOC-report.md, brief-machines-2.md. In my tree: `ThreadPoolExecutor(max_workers=jobs)`
(gates/run:765); `CONTROLS_RUN.append` after the set (gates/run:788); the not-reached test asserts
"PART RUN: the controls of gate M were run; the controls of gates A, X were not run" (not the weakened form);
README says "in the registry's order". The registry here has four registered gates, M, A, X, D (D registered
at ae3b6a6, after the options were merged), while tests/test_run.py still says three. Gate X's child processes
run with -B in this tree (calib/gate/check.py:475, since GX4); only gate A's write_profile.py runs without -B
(tools/profile/gate/check.py:575). A baseline run of tests/test_run.py is going on aibox (started 05:41).

Measured: git log/status; the lines named, read in the files.
Believed: the test file's count of three gates fails on this tree (the baseline will say).
For: the lead, and my report.

## 2026-12-10 05:51:30 -0700 | Baseline: tests/test_run.py at a202cda fails 16 of 91 on aibox

Unchanged tree, aibox, pinned image, python 3.12.3, 05:41:27 to 05:50:33: "Ran 91 tests in 541.201s",
"FAILED (failures=16)". Eight in SomeGatesAndManyAtOnce, because gate D is registered (four ids, not three;
PART RUN lines without D). Eight in TheOneCommand, because gate M is registered in_image (0f534c5): its made-up
controls there ask the environment, which a copy refuses, so they reach no verdict. The run took 541 s, not the
87 s WOC measured on its three-gate copy. Kept at scratchpad\OC2\baseline.txt.

Measured: the run above.
Believed: the slowdown is per run of the command in a copy (each run's checks), not one slow test; not looked into.
For: the lead (the file was red at the seam before my change), and my report.

## 2026-12-10 06:02:44 -0700 | Mended and committed (54ce31e); 97 tests pass; eleven breaks, all caught by name

gates/run: one reading of the registry with a selection (registry()); clearing before every control in each
thread too (remove_quietly: a file already gone is passed over; a __pycache__ that cannot be removed because a
file appeared in it is emptied and tried three times, then left); --jobs refused without --controls or with
--hash; the lock kept and tested. tests/test_run.py: seven new tests, the existing ones brought to four gates
and to gate M in the image. README paragraph rewritten. aibox, booked B1009 (05:52 to 06:45, released 06:02):
tests/test_run.py whole "Ran 97 tests in 538.701s", "OK" (05:52:59 to 06:01:59); scratchpad\OC2\oc2_breaks.py
over the eight new or changed tests: none failed on the mended code; each of 1, 2a, 2b, 2c, 2d, 3a, 3b, 4, 5, 6
failed by name (scratchpad\OC2\breaks.txt).

Measured: the two aibox runs above, pinned image, python 3.12.3.
Believed: break 2b and 2c are caught through races, so their catch is likely, not certain; caught on one run each.
For: the lead, and my report.

## 2026-12-10 07:57:50 -0700 | OC3 (third round): seam-5 merged, A to G partly done, committed f99e8eb

Brief brief-OC3.md. `git merge seam-5` (3358a72) was a fast-forward. Refusal harness `mutate.py list`: before,
by hand 137 (gates/run 62), manual not applying 25; after, by hand 137 (gates/run 62), manual not applying 26:
the one newly not applying is "run_one: compiled files are cleared before a gate is run", quoted text
'    clear_bytecode()\n    cmd = PY', now '    cleared()\n    cmd = PY'. The four plants are absent (gates/run
`except FileNotFoundError:`, `len(chosen) > 1`; test_run.py `assertEqual(max(most ...`; README line 41 "counts
as not run"). Whole tests/test_run.py on aibox of the 07:46 tree: "Ran 101 tests in 602.634s", "FAILED
(failures=2)": both expected "1 FAILED" where E's entry check now adds a second FAIL; mended to "2 FAILED".
Desktop `python -I -B gates/run --no-tests` exit 3, "part run (the tests were not run): no pass given (5 notes)",
no FAIL. Breaks of this round started on aibox at 07:57 (scratchpad\OC2\oc3-breaks.txt), booking B1028.

Measured: the runs named above.
Believed: the rest of the report's claims about this round, until the breaks run ends.
For: the lead, and my report.

## 2026-12-10 08:01:59 -0700 | OC3 breaks: 15 of 15 caught (F1 after a mend of its test); stopped for the quiet window

aibox 07:57:10 to 08:01:29: the 12 tests of this round pass on f99e8eb's tree; D1, E, C1, C2, G1, G2, A1, A2,
F2, B1, B2, G4 each fail a named test; F1 (no retry) went through, because a later clearing removed the
directory before the test looked. Test mended to look after the first clearing; 08:01:36 to 08:01:52: passes
on the mended code, F1 caught. The two tests changed to "2 FAILED" pass. Committed 5aa0d7e; B1028 released
08:01. Not run: the whole of tests/test_run.py on the final tree (about 10 minutes, too close to 08:15).

Measured: the runs named above (scratchpad\OC2\oc3-breaks.txt, oc3-breaks-f1.txt).
Believed: the whole file passes on 5aa0d7e (every test changed since the 07:46 run has passed on its own).
For: the lead, and my report.

## 2026-12-10 10:04:49 -0700 | OC3 third round complete: -B on every child, limits 7-9, whole file 107 OK
Merged seam-5 (87e1856) clean as 76fafb8. PY now carries -B; two new tests (every child's argv has -I and -B; --no-tests on a copy leaves no __pycache__); break R1 (PY without -B) fails both, run on aibox 09:54. Harness: no quoted line moved (NOT APPLIED lists identical before/after, 26). Docstrings + README for the two --jobs tests without overlap proof; limits 7-9 stated README 72-79. Whole tests/test_run.py in the image on aibox (B1045, 09:55-10:04, released): Ran 107 tests, OK. Desktop python -I -B gates/run --no-tests: exit 3, 0 FAIL, no __pycache__ (one from 05:51, before the mend, removed first). Commit 4f3df7b, status clean.
Measured: 107 OK in image; break R1 caught by both tests; desktop exit 3 no FAIL no __pycache__.
Believed: no Python child of the one command writes compiled files; the gates' own grandchildren (A's write_profile.py) still may, as README states.
For: the lead, OC3 report complete.

## 2026-12-10 12:04:14 -0700 | OC4 fourth round: D1 to D12 in gates/run, env/run, README, tests; 37 breaks caught; commit 0d868ec
Merged seam-5 (ecab9f8, fast-forward; TR4's mend not on it). Probe in the image (3.12.3): with -X pycache_prefix a forged __pycache__ file is not read; a bare .pyc with no source, an extension (.cpython-312-x86_64-linux-gnu.so, .abi3.so, .so) beside a source, and a package beside a module are loaded with or without it; .pyc beside its source, opt-1, .pth, .pyw, .zip not. Cost of a fresh prefix: +0.16 s a process start, +0.58 s for numpy. test_run.py first run 128 tests, 7 failed (two real: the tree listed before the first clearing; the clearing walked third_party) - mended, the seven then OK. Breaks: 37, each caught by AssertionError in its aimed tests (aibox 11:57-12:03). Refusal harness: nine entries this round staled, mended; NOT APPLIED back to the 26 of before.
Measured: as above, from oc4-probe.txt, oc4-run1.txt, oc4-seven.txt, oc4-breaks.txt in the scratchpad.
Believed: -X pycache_prefix is not inherited by a gate's own child processes (my probe of it had a quoting error; not measured).
For: the lead, OC4 report.

## 2026-12-10 14:21:39 -0700 | OC4 done: whole tests/ in the image, two refusal tests mended, seam-5 merged again; commit a8a96bf
Whole tests/ on 0d868ec (aibox 12:40-13:09): 672 ran, 5 failures, 2 skipped. Three are the known ones TR4 mends (the usage line, c-fail's kept run, the harness's 26 by-hand entries not applying, the same 26 as before this round). Two were this round's: a .pyc outside a __pycache__ is now refused at the start, so tests/stray.pyc stopped the run. Mended in test_refusals_run.py (0b7f8f6, a8a96bf; the second test renamed to ..._is_cleared_before_anything_is_run_even_when_no_gate_is_run). Merged seam-5 (28b1e51) as 55f4945; TR4's mend is not on it. Whole tests/ on 55f4945 (13:12-13:40): 672 ran, 4 failures (the three known + the first mend, which still planted the .pyc); after a8a96bf, test_refusals_run.py alone (14:10-14:21): 107 ran, 2 failures, both known. test_run.py on the final tree twice (13:40-13:55, 13:55-14:10): 128 OK each, same 128 names, none skipped. B1092 and B1101 released.
Measured: oc4-all.txt, oc4-all2.txt, oc4-run4.txt, oc4-run5.txt, oc4-refusals-run.txt in the scratchpad, each read.
Believed: on a8a96bf the whole of tests/ fails only the three known tests (all2 on 55f4945 plus the refusal file again on a8a96bf, the only file changed since).
For: the lead, OC4 report.

## 2026-12-10 17:42:55 -0700 | OC5 fifth round: R1-R9 in gates/run, env/inside.py, README, tests/test_run.py; 72 breaks, each caught by the end; commit d2f5217
Merged seam-5 fast-forward to ae11624 first. Probe in the image (3.12.3, aibox 15:53): given a path as its script, Python runs a .pyc under a .py or .txt name (own magic; an old magic is a SyntaxError), a zip holding __main__.py or __main__.pyc, text with a zip after it (the zip's code), a directory holding __main__.py, and latin-1 text under a coding line; a NUL is a SyntaxError; the tree as sent has 488 entries, none a link, hard link, FIFO, socket or device. test_run.py run 1 (15:54-16:13): 146 ran, 7 failed (R3 preempting three registry tests, two --jobs comparisons that R5 now makes differ, --hash wording, a kept run missing); mended. Breaks run 1 (16:23-16:42, 72 breaks): R1c hung (FIFO opened by the line-ending check under the break; killed by its own process group after 300 s), and R1i, R5a and D1b7 passed: tests added (R1 at a later clearing; a barrier in the race test; env/inside.py's flags). Run 3 (16:43-17:36): those breaks again, each caught; test_run.py 148 OK; whole tests/ 721 ran, 36 failures, 2 skipped; test_run.py's 148 names the same in both. Of the 36: 29 in test_refusals_run.py (gate_copy puts scripts and kept runs under tests/, refused by R3), 6 in test_refusals_harness.py (the list refused: TheList, and Guards tests stopped by the same refusal), 1 in test_refusals_env.py (passed 3 of 3 alone and its module 17 of 17 at 17:40). B1137, B1140, B1143 released.
Measured: oc5-run1.txt, oc5-run2.txt, oc5-run3.txt, oc5-run4 (task output), build/oc5-all.txt and build/oc5-runA/B.names in the worktree, oc5-mutate-list.txt and oc5-mutate-list-head.txt in the scratchpad, each read.
Believed: the Guards failures and four of the five CENTRAL refusals were on ae11624 already (mutate.py list on a git archive of HEAD gave 4 CENTRAL refusals and 11 not applying; the Guards tests were not run on HEAD); the env test's failure is load-dependent, not this round's.
For: the lead, OC5 report.

## 2026-12-10 17:43:44 -0700 | OC5: README sentence on --hash and a FIFO under a gate; commit 3414d26
One README sentence added in the limits (found by break R1c, which hung on a FIFO): --hash does not walk the tree for R1, and a FIFO under a gate makes it wait for ever. No code changed, so no run after it.
Measured: nothing new; the hang is in oc5-run2.txt (BREAK R1c).
Believed: --hash hangs on a FIFO under a gate (read from gate_hash, which opens every file; not run).
For: the lead, OC5 report.

## 2026-12-10 22:59:56 -0700 | OC6: both parts committed (1d7e5bc..391223b); the whole-file runs not done
Code and tests for A-P are in 1d7e5bc and 47abc23. Small README fixes are in f615b9c and c69d425. The lead's E.1 case is in b87a8bd and the lead's I case (bytes compared between steps) in 391223b. Run 3 (19:26:45-19:39:50 -0700) ran test_env whole (25, OK) and 26 named test_run tests, 40 breaks, and C.2 with kill. Pass 1 (tests whole, 19:40:20) finished test_env (25 OK) but test_run.py whole printed nothing after 19:42 and was stopped by me at 22:59 (TaskStop of my own task). The commits after f615b9c were never run.
Measured: run 3: every break caught by a named test's assertion (oc6-run3.txt in the scratchpad); C.2 kill exit 137; the cost of the end checks 0.080 s on 405 files at load 12.72. Pass 1: test_env Ran 25 OK; test_run whole not ended in 3 h 17 min.
Believed: test_run.py whole hangs somewhere on f615b9c (not located). b87a8bd's and 391223b's tests have never run.
For: the lead, OC6 report.

## 2026-12-11 01:07:06 -0700 | OC6b: the mend; d52ed74, 72f8f8b, 7fb7839; both files whole twice on 72f8f8b, all ok
Stall: the comparison of the tree's bytes after a step (391223b) opened a FIFO a control had made and waited. Now no file of the tree is opened unless it is regular (lstat, O_NOFOLLOW|O_NONBLOCK, fstat). Every child of the tests is limited to 300 s. Four tests mended (the test was wrong in each).
Measured: diag (23:20:56-23:31:18): the three failures' tracebacks, and the stall test timed out at 120 s (exit 124). D1 on d52ed74 (23:31:27-00:11:25): 7 named tests OK; test_env 25 OK (skipped=1); test_run 172, 1 failure (the registry-entry test, mended in 72f8f8b); every break caught by its test's assertion. D2 on 72f8f8b (00:11:56-01:06:57): test_env 25 OK (skipped=1) twice; test_run Ran 172 OK twice (1590.7 s, 1567.9 s), the same ids with the same results; load 9.5-11.2.
Believed: 7fb7839 differs from 72f8f8b by a comment only.
For: the lead, OC6b report.

## 2026-12-11 04:23:37 -0700 | OC7: f8e2d1b..5777a1c on the seam at 97a6c3e; test_run whole 177 OK; every break caught
A: R1 refuses a .git below the top; the listing leaves out a directory the top .gitignore names at the top only, and a rule of any other shape is a FAIL. C: git is never run, the walk lists the tree everywhere. B: path_in_tree answers a NUL, a lone surrogate and every OSError of lstat by name. D: cases for W2, W3, W5, W7 and the root guard. E: README text. TR7's claims 1 and 2 mended (e260b4e); 3 stated (a9b07fb); 4 false (the line is reached and tested).
Measured: run 1 (03:13:20-03:17:00, f8e2d1b) and run 3 (03:21:..-03:54:10, e260b4e): every break caught by a FAIL of its test's own assertion (A1-A4, C1, B1-B4, W2, W3, W5, W7, T1, T2, H1-H5, F1, F2, K1, O2, I, J1, O3). Run 3's whole test_run: 37 failures and 1 error; 35 failures and both jobs failures from my run script left at the copy's top (unowned), 1 error a test of mine (fixed in 5777a1c). Run 4 (03:54:59-04:23:22, 5777a1c): --hash M 4361..22ff A 01f9..e063 X 65bb..6969 D 5a52..25a0; tests/test_run.py Ran 177 tests in 1667.410s OK; load 11.72 at start, 7.52 at end.
Believed: run 2 (a9b07fb) was stopped at 03:21:17 by its task id when TR7's claims came; its remote process was ended by env/run's watcher (not looked at).
For: the lead, OC7 report.

## 2026-12-11 06:49:22 -0700 | OC8: 0a97ae5 on the seam at 56194cb; test_run whole 185 OK; every break caught
A.1 .gitignore not UTF-8 or with a NUL a failure by name; A.2 rules read as they stand; A.3 top .git held by R1 and by the comparison; A.4 the first listing's rules kept for the run; A.5 a key twice named; A.8 (TR8 run F) remove_quietly removes a name that changed kind between look and remove; C.4 a start without -I or with a prefix refused, exit 2. README sentences for the rest.
Measured: run A (aibox 14:18:07-14:20:53 CET, code before the ignore_rules split, load 6.29 to 7.64): --hash M 4361..22ff; probe printed; breaks D1-D3, M1, M3x, N1, S1, S2, O3, G1, G2, R1, K1, O7, Q1, C4a, C4b, A1-A4, T1, T2 each a FAIL of an aimed test's assertion (M3x also an ERROR in a second test). Run B (14:21:45-14:49:14 CET, 0a97ae5, load 25.84 at start, 7.47 at end): --hash the same; none, M1, M3x, N1, S1, S2, R1, O7, Q1, A4, T1 again, each caught; tests/test_run.py Ran 185 tests in 1561.333s OK.
Believed: tests/test_refusals_harness.py fails one test on 0a97ae5 (H317's text, read_json's line, changed); run on the desktop at 06:20, before the window.
For: the lead, OC8 report.

## 2026-12-11 06:52:45 -0700 | OC8: 4c643c0 (the listing test's B.4 members); run C
Measured: run C (aibox 14:51:22-14:52:32 CET, 4c643c0, load 9.85 to 8.41): --hash the same as runs A and B; breaks B4a, B4b, B4c, S1, O7, Q1, A2, A3 each a FAIL of an aimed test's assertion; the 16 aimed tests OK unbroken; desk scripts: 357 changed lines, 138 figures; 86 limit rows, 86 found in the README; 1 of 299 refusal removals of gates/run and README (mutate.py line 1155, H317) no longer finds its text.
Believed: 4c643c0 changes one test only; the whole tests/test_run.py was run on 0a97ae5, not on 4c643c0.
For: the lead, OC8 report.
