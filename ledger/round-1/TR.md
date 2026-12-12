## 2026-12-09 22:35:29 -0700 | TR starts: refusals listed, baseline running on aibox
Worktree OpenPHY-parcels/tests-refusals at b01da60. Read brief-TR, brief-machines, VC's mutate6.py, last of lead.md.
Wrote build/refusals/mutate.py (not committed: build/ is ignored): lists every refusal from the syntax tree (fail calls, raises,
errors.append) and removes each in a private copy. Count at b01da60: spec/profile.py 44 (32 raise, 12 errors.append),
spec/extractors.py 11 (raise), gates/run 56 (53 fail, 3 raise); text count by grep-like scan gives the same 44/11/56.
Added 50 by-hand mutants for what is not a call or raise (exit codes, ok withheld, verdict conditions, continue after fail).
Booked aibox B0958 shared until 00:15. Baseline (tests as at b01da60) started on aibox, 3 workers.
Measured: counts from the script; env/run --check on aibox ended ENVIRONMENT: as pinned; test_run.py alone takes 146 s on the desktop.
Believed: baseline will show about 31 survivors as VC said.
For: the tests of the survivors.

## 2026-12-09 22:48:13 -0700 | aibox unreachable; baseline moved to the desktop; first tests written
env/run to aibox answered "Timeout, server aibox not responding" (ssh exit 255) twice (22:36, 22:40); booking B0958 stays, will release.
env/run does not send build/, so the mutation script is also at tests/tr_mutate.py (untracked, not to be committed). Baseline run on the
desktop instead (no Docker, plain Python, 3 workers; the desktop is free of timed runs until 08:30 on 12-10).
Profile side of baseline (finished): 11 survivors in spec/profile.py: lines 58, 65, 76, 107, 148, 185, 191, 207, 213, 285, 297.
Wrote tests/test_refusals_profile.py (82 tests, pass on the clean tree) and tests/test_refusals_run.py (about 95 tests, being run).
Found while writing: profile._check_schema({"type": ["a"]}, {}) crashes with TypeError (unhashable list in "schema['type'] not in _TYPES"), not a refusal by name.
Measured: out file build/refusals/out/baseline-desktop.txt.
Believed: the gates/run survivors will be about 20.
For: finishing the baseline of gates/run, then the removal run with my tests.

## 2026-12-09 23:51:09 -0700 | baseline and first removal run done on aibox: 57 of 170 survived before, 0 after
aibox came back at about 23:10. Whole baseline there takes 4 minutes (desktop: tests of the one command 160 s each). env/run leaves
.env-run-argv.json in the root, which gates/run reads as "under no owner", so the existing tests of gates/run FAIL inside the image
unless the copy leaves it out (my script does; the lead should know: it also hits any test of gates/run run through env/run).
Pyc trap found and removed: two mutants of one file of the same length and the same second reuse a stale .pyc (Ap213 was reported
caught by a supply test); runs now use python -I -B. Baseline rerun with -B gave the same 170 results as the first.
Baseline (tests as at b01da60): 113 CAUGHT, 57 SURVIVED of 170 (111 refusals found in the syntax tree + 59 by hand).
Of the 111: 30 survived (11 in spec/profile.py, 0 in spec/extractors.py, 19 in gates/run).
After (existing + my tests/test_refusals_profile.py 85 tests, tests/test_refusals_run.py 84 tests): 170 CAUGHT, 0 SURVIVED (aibox, 3 workers, 6 minutes).
Measured: build/refusals/out/baseline2-aibox.txt and after2-aibox.txt.
Believed: the 4 weakened-test runs (looser words, no absent-words, no exit code, any error) will show survivors.
For: the weakened runs, then commit, then the final run with the committed script.

## 2026-12-10 00:35:03 -0700 | TR REPORT: tests of the refusals; 57 of 170 removals survived before, 0 after
Worktree OpenPHY-parcels/tests-refusals, branch tests-refusals, from b01da60. Commits 3e8f10e and 1b6034c. The report is the final message of TR; its heads:
2. Counted by syntax tree: spec/profile.py 44 (32 raise, 12 errors.append), spec/extractors.py 11 raise, gates/run 56 (53 fail, 3 raise) = 111; a text count agrees. 59 more removals by hand (exit codes, ok withheld, verdict conditions): my judgment, not proved whole. 170 removals.
3. Baseline at b01da60 (aibox, tests/fixtures/refusals/baseline-b01da60.txt): 113 caught, 57 survived: 30 of the 111 (11 profile, 0 extractors, 19 gates/run) and 27 by hand.
4. Tests: tests/test_refusals_profile.py (85), tests/test_refusals_run.py (84), script and outputs under tests/fixtures/refusals/. Removal run with them, on aibox, 3 workers, about 6 min: 170 of 170 caught. Weakened tests: looser words 2 survive, no absent-words 11, no refusal needed 1; three other weakenings (exit code skipped, any error will do, empty regexes) made nothing survive.
5. Caught only by a trick: _walk_quantities return (private function called directly); isinstance(claim, str) (an object whose __eq__ lies).
6. Found: env/run leaves .env-run-argv.json so gates/run and test_run.py fail in the image; _check_schema crashes with TypeError on a list type; test_run.py asserts a phrase gates/run never prints ("failed, as it must"); a pyc trap in removal runs of one file (use -B).
7. Not done: no full-suite run on the desktop after the last edit; by-hand list not proved whole; desktop baseline stopped by me at 93 results (92 agreed with aibox, one was cut by the stop). Bookings B0958, B0968 released.
Measured: build/refusals/out/final-all-console.txt (170 CAUGHT), final-W6-console.txt, weak-W*.txt; whole suite in the image 316 tests, 3 failures (all in test_run.py, from .env-run-argv.json).
Believed: that each catch is for the refusal named, from the first failing test the run prints; not checked beyond that.
For: the lead to decide on env/run's leftover file and on the three proposed edits (profile.py line 64, test_run.py line 303, the two redundant checks).
