# PH1 ledger: the public history

- 18:39:41 (date) Read brief-PH1.md whole. Made C:\Users\logan\source\repos\OpenPHY-parcels\pubhist\{tool,work}.
- 18:41:45 work/machine-name.txt written with printf from $COMPUTERNAME (15 bytes; never printed). Desktop git 2.45.2.windows.1.
- Read seam5/env/run: for `-- CMD` it needs env/run and env/kits.json only (env/inside.py serves --check and
  --write-manifests; env/manifests/ serve the kit check). The run copies the tree less .git/.ledger/build, runs in
  the image with the tree as working directory, and brings back every file written (build/ included).
- Read (git, desktop): seam-5 170 commits (44 merges), public-prep 146 (35 merges), main 32 (7); main and 28b1e51
  are ancestors of seam-5; union 177; one root. gates/parcels.json holds gate_sha256 (gate_hash in gates/run line
  214: sha256 over rel path + NUL + bytes + NUL, Python-sorted) and as_fetched_manifest_sha256 (sha256 of
  third_party/MANIFEST.json); third_party/MANIFEST.json holds sha256 per fetched file; pass_lines_sha256 over
  spec/targets.json's pass lines.
- public-prep diff against 28b1e51 (PLAN.md, README.md, tests/), removals read hunk by hunk: see report.
- Wrote tool/{rules.json (draft), rewrite.py, check.py, survey.py, test_pubhist.py, breaks.py, runall.py,
  README.md (limits)}. Parsed all six scripts on the desktop (0.5 s).
- 18:49:13 bundle: `git bundle create .../pubhist/work/private.bundle refs/heads/seam-5 refs/heads/public-prep
  refs/heads/main` in the private repository: 3,237,817 bytes. Run directory work/run1: env/run, env/kits.json,
  tool/, work/{private.bundle, machine-name.txt}: 3,334,914 bytes.
- 18:49:23 TimeSheet B1165 aibox shared 18:49-19:40 OpenPHY/PH1.
- 18:49 run 1 started (start gate, then env/run on aibox: tool/runall.py, all steps), background task b1hsh50pi.
- Run 1: gate 18:49:26 -> slot 18:50:00; ended 18:54:27 (date). Image: git 2.43.0, Python 3.12.3, nproc 1 in the
  container, aibox load 13.56 13.13 12.76. Steps (container clock, UTC): setup exit 1 (only `git bundle verify`
  needs a repository; the clone succeeded), tests exit 1 (every test: `fatal: invalid date format: 1000 +0100`,
  my test's epoch too small), breaks exit 0 (meaningless: the tests failed unbroken; breaks.py now runs each test
  unbroken first), survey exit 0 (177 commits, 1226 blobs, 427 paths ever, 14 in no tip), dry seam-5 and
  public-prep: G1 ok, G2 ok, G3 FAIL (7 blobs hold C:\Users\..., calib/gate/controls/breaks/*.txt, 57ff992..af4e12a;
  the draft rules had no user-path rule), G4 FAIL (seam-5: research dropped; public-prep: the 4 fixtures),
  G5 ok; two runs same hashes; main's 32 rewritten commits identical inside seam-5's rewrite and its tip an ancestor.
- Slip, recorded: one desktop command put the machine string into sed's argument list via $(cat file) to mask a
  grep line (not printed: the output showed <machine>). Not repeated; grep -f only from then on.
- Fixes: test dates 1700000000+; breaks.py checks each test passes unbroken; the subject paragraph is never taken
  as a trailer block (rewrite and check; test and two breaks added); survey column "find in tip of"; registry tally;
  rules: four user-folder replacements (C:\Users\logan\, C:/Users/logan/, /c/Users/logan/, C--Users-logan-, any case).
- 18:57:29 run 2 directory work/run2 (3,337,388 bytes); run 2 started, background task biz450uuc.
- Run 2: gate 18:57:32 -> slot 18:58:45; ended 19:03:34 (date); load 12.75 13.19 13.05, nproc 1. setup 0; tests
  24 ran OK (15.3 s); breaks 24 of 26 caught, the two misses are mine: the subject "a.txt: change a" does not
  match the trailer-line pattern (a dot), so the subject case was never tried; test subject now "Notes: change a".
  survey 0; dry seam-5: 170 commits, two runs same hashes, tip 250ea562533b, G1 G2 G3 G5 ok, G4 FAIL (34 research
  paths); 72 commits changed (4 fixtures, 7 calib breaks files), 0 left empty, 34 paths dropped; registry tally
  agreement unchanged by the rules in every item (gate 493/533, pass lines 517/525, fetched 2772/2772, manifest
  154/154, before = after). dry public-prep: 146 commits, tip 9a98a0e53b59, G4 FAIL on the 4 fixtures alone, rest
  ok. Incremental: main's 32 commits identical in seam-5's rewrite, tip an ancestor. grep of 7 sampled hashes 7/7.
- e8ea834 (public-prep) is not left empty: it also changes research/FINDINGS.md (35 files). 57ff992, 745fa65,
  af4e12a (the calib breaks files with the user path) have no calib/gate entry in their gates/parcels.json.
- run 3 (tests, breaks only; directory work/run3 without the bundle) started, background task bwor265sr.
- Run 3: gate 19:04:09 -> slot 19:06:15; ended 19:07:00 (date). tests: 24 ran OK (12.8 s); breaks: 19 named
  tests pass unbroken, 26 of 26 breaks caught. rewrite.py, check.py, rules.json byte-identical to run 2's copies
  (cmp), so run 2's dry run stands for the code as it is.
- 19:07:20 TimeSheet B1165 released. Nothing pushed, no remote, no gh, no network beyond the ssh of env/run.

## Second round (PH2)

- 19:12:48 (date) Read brief-PH2.md whole. The lead's rulings: rules stand, third_party home path left, FINDINGS/PLAN
  phrase kept, placeholders stand; DRAFT out of rules.json.
- rules.json: about now says the lead ruled on 2026-12-10. check.py: G6-sweep (own SWEEP patterns, ALLOWED list
  with reason, machine string from --machine-file in UTF-8 and UTF-16LE), every hit printed; "all six hold".
  test_pubhist.py: 14 new tests (message not UTF-8; mode; UTF-16LE only; pattern only; HEAD; alternates; shallow;
  grafts; G6 x4; survey x2). breaks.py: 25 new breaks (51 in all), survey.py copied with the others.
  runall.py: `push BRANCH REF` (survey of the branch alone, rewrite twice, six-line check, public.bundle,
  tips.txt, check.txt); "readers" of each changed file in the dry run (a Python search by name).
- On the desktop, git grep for readers of the changed files found only calib/gate/tests/breaks.py (it writes
  controls/breaks/) and the README; not proof, so the run searches in Python.
- 19:17:11 run 4 directory work/run4 (3,359,230 bytes); TimeSheet B1174 aibox shared 19:17-20:15 OpenPHY/PH2.
  Run 4 started 19:17:15 (start gate as PH2): push main refs/heads/main, tests, breaks, survey, dry-seam-5,
  dry-public-prep, incremental. Background task bsasdyda0.
- tool/README.md rewritten: the push in order (survey of main first), G1-G6 what each holds and does not, limits.
- Run 4: gate 19:17:15 -> slot 19:18:45; ended 19:24:20 (date); load 12.60 12.93 12.68, nproc 1. push main
  (expect refs/heads/main): survey 0, tips b3d37823ac2a twice, G1 G2 G3 G5 G6 ok, G4 FAIL (34 research paths),
  public.bundle 2,142,797 bytes. tests: 38 ran, 1 FAIL (test_stop_on_message_not_utf8: git commit converts a
  non-UTF-8 message to UTF-8 when UTF-8 is declared, so no stop; the test now declares ISO-8859-1 and asserts the
  raw byte is stored). breaks: 49 of 51 (that test; and "survey: machine not masked" missed: no text of the test
  carried the name through another kind). The fix to the test found a real fault: survey.py's table wrote a path
  unmasked (a file name holding the name); now masked; header addresses masked too. dry seam-5 and public-prep:
  as run 2 plus G6 ok; readers: the 4 fixtures' directory is named by tests/fixtures/refusals/{breaks,mutate}.py and
  tests/test_refusals_harness.py, no file names any of the four; calib/gate/tests/breaks.py writes controls/breaks/.
- G6 now also prints each hit ALLOWED let through ("G6 allowed"), with a test assertion.
- Run 5 started (push main refs/heads/main, tests, breaks, dry-seam-5, dry-public-prep), task bd7qn7r09.
- Run 5: gate 19:25:25 -> slot 19:27:30; ended 19:31:59 (date); load line read (setup.txt). push main: survey of
  main alone 32 commits, 340 blobs, no machine find; tips b3d37823ac2a twice; G1 G2 G3 G5 G6 ok, G4 FAIL (expected:
  main's own tree named, research still in it); G6 allowed: the one third_party file; public.bundle 2,142,797
  bytes. tests 38 OK (17.9 s); breaks: 33 named tests pass unbroken, 51 of 51 caught. dry seam-5 (tip
  250ea562533b) and public-prep (tip 9a98a0e53b59): G1 G2 G3 G5 G6 ok, G4 FAIL as before, same hashes twice.
  rewrite.py, check.py, survey.py, test_pubhist.py, breaks.py, runall.py, rules.json: cmp-identical to run 5's.
- 19:32:10 TimeSheet B1174 released.

## Third round (PH3)

- 20:34:04 (date) Read brief-PH3.md and WPH1-report.md whole.
- 20:36 Confirmed on my round-2 tree (before any edit; copy saved as work/round2-tool/, SHA-256 of check.py,
  README.md, test_pubhist.py as in the PH2 report): check.py line 38 has `(?:\\{1,2}|/)`; README line 42 says
  "more than one paragraph"; README lines 99-101 hold the specification limit; test_pubhist.py line 530 KINDS
  holds "key" (eight kinds).
- git grep (read): LICENSE on public-prep holds "licensed to You" twice (lines 57, 256): the stopping mark
  kind is made case-sensitive ("Licensed-to", "Downloaded-by") so that the licence text does not stop a push.
- 20:37-20:55 Edits (desktop, reading and writing files only; the scripts parsed with ast, each break's text
  counted once and each broken copy parsed): new tool/machinefile.py (read_machine refuses empty, BOM, line end,
  space, tab, NUL, non-ASCII, control byte; Masker masks the name in any case and NUL-split). rewrite.py:
  GIT_NO_REPLACE_OBJECTS=1; refuses refs/replace, info/grafts, shallow; refuses '.', '..', '' and slash entries;
  stops on header strings/patterns, on a replace string once NULs are out; drop case-blind; branch verified after
  import; output masked. check.py: G1-G7 (G7-moved new); G3 NUL-less and full paths; G5 --missing=print; G6 14
  patterns, headers, NUL-less, full paths; key floors as the survey's; refusals exit 2; all output masked.
  survey.py: stopping kinds from check.py's SWEEP and ALLOWED (read by ast), exit 4 unless --eye-only; header
  names; full paths; NUL-less layer; finds.json written. runall.py: push order survey-source (eye) -> rewrite x2
  -> survey-public (stops) -> check (must print all seven hold) -> bundle; old bundle removed first; masking from
  machinefile. test_pubhist.py rewritten (tests listed in the report); breaks.py: own/helper/error sorting,
  --run-one, stops on an unbroken failure; 123 breaks. README rewritten.
- 20:56:03 TimeSheet B1192 aibox shared 20:56-21:55 OpenPHY/PH3.
- 20:56 Run 6 directory work/run6 (3,443,968 bytes): push main refs/heads/main, tests, breaks, survey,
  dry-seam-5, dry-public-prep, incremental. Background task bcjq34tu0.
- Run 6: gate 20:56:06 -> slot 20:57:30; ended 21:08:32 (date); git 2.43.0, Python 3.12.3, nproc 1, load
  13.78 13.47 12.97. push main (expect refs/heads/main): survey-source 0; tips b3d37823ac2a twice (as PH2);
  survey-public exit 0 (0 stopping); G1 G2 G3 G5 G6 G7 ok, G4 FAIL (34 research paths), G6 allowed the one
  third_party file; stopped "the check did not print that all seven hold"; no public.bundle in build/push.
  tests: 76 ran, 2 FAIL (test_drop_ignores_case, test_g7_renamed_case: git mv will not make Research/; the test
  now renames by hand). breaks: stopped at once (exit 2), Rewrite.test_drop_ignores_case does not pass
  unbroken, no break made: the new stop works. survey (eye-only, three branches): 177 commits, 50 stopping finds
  in the source (eye-only run, exit 0). dry seam-5 tip 250ea562533b, public-prep 9a98a0e53b59, same twice, both
  G1 G2 G3 G5 G6 G7 ok, G4 FAIL (34 and 4 paths), survey of each rewrite exit 0; incremental 32 of 32, ancestor.
- 21:09 Run 7 directory work/run7 (tool, env, machine-name.txt): tests, breaks. Background task b1srrho70.
- Run 7: ended 21:17:20 (date). tests 76 OK. breaks: 118 caught, 1 helper/error, 4 missed of 123. Missed:
  machine file tab and NUL let through (the test's directory was named after the kind, so the word was in the
  path the message printed: directories now mf0..mf10); G6 file names not searched (full paths find the same
  names: the break now names test_g6_unreachable, which adds a tree no commit holds); runall prints the name (no
  line of runall's own held it: the push test now adds a branch named with the made-up name, which setup lists).
  Helper: survey table unmasked caught in no_name(), renamed assertNoName (an assertion helper).
- 21:17 Run 8 (work/run8; scripts cmp-identical to run 6's, tests and breaks changed): tests, breaks. Task barhz3wqj.
- Run 8: gate 21:17:57 -> slot 21:18:45; ended 21:25:39 (date); load not read (no setup step in runs 7 and 8).
  tests 76 OK (84.3 s); breaks: 67 named tests pass unbroken; 123 caught, 0 through a helper or an error, 0 missed.
  The nine files in tool/ cmp-identical to run 8's copy.
- 21:25:49 TimeSheet B1192 released. Nothing pushed, no repository made, no remote, no gh.

## Fourth round (PH4)

- 22:21:17 (date) PH4 started: brief-PH4.md and WPH2-report.md read whole. round-3 tool copied to work/round3-tool/.
- 22:22-22:38 Edits: machinefile (rule 4-15 of A-Z a-z 0-9 -, Masker any NULs, print_crash, DEL as control); rewrite (keep byte for byte, header_refusals before export, .git entries, alternates, ASCII-only fold, bytes trailer pattern, crash masked); check (keep byte for byte, unc-share and key-begin, ASCII fold, read_check for G3 G6, mask before cut, alternates, crash masked); survey (bytes patterns as G6, safe names, mask before cut, crash masked); runall (exit codes, setup stops, record.txt, verify-push, --keep); tests and breaks (204).
- 22:38 Run 9 directory work/run9: tests only, to find faults before the batched run.
- 22:41:16 Run 9 ended 22:40:21 (date): tests 100 ran, 3 FAIL 1 ERROR (survey keys test unpack; G3/G6 loop on a 'missing' line; a message NUL is cut by git's export, so the rewrite now refuses any message holding a NUL; git 2.43 itself refuses an empty entry name). Fixed. Run 10 (work/run10): tests again.
- 22:44:24 Run 10 ended (date): tests 100 OK (110.0 s). 22:44:32 TimeSheet B1214 aibox shared 22:44-23:50 OpenPHY/PH4. Run 11 (work/run11, with private.bundle): push main refs/heads/main, tests, breaks, survey, dry-seam-5, dry-public-prep, incremental.
- 22:58:16 Run 11 ended (date). Gate slot 22:45:00; load 11.67 10.97 10.30, nproc 1, git 2.43.0, Python 3.12.3. push main: tips b3d37823ac2a twice; survey-source 0, survey-public 0 (0 stopping); G1 G2 G3 G5 G6 G7 ok, G4 FAIL 34 paths; record.txt 'stopped'; no bundle; push exit 1, runall exit 4. tests 100 OK (95.1 s). breaks 198 caught, 1 helper/error, 4 missed of 203 (checker long s: holds() decides on bytes, so expected() was not reached: case now holds the name too; check raw read: Rules' own read refused first: check now also run with good rules and the bad --machine-file; survey not-UTF-8 break gave an error in the test's helper: helper reads finds.json only if there; email {3,}: case's domain had a longer part; verify-push tips break left a live clause). survey (3 branches, eye-only) 177 commits, 50 stopping. dry seam-5 250ea562533b, public-prep 9a98a0e53b59, same twice, G4 FAIL only (34 and 4 paths), survey of each 0. incremental 32 of 32, ancestor. Run 12 (work/run12): tests, breaks.
- 23:10:04 Run 12 ended 23:09:48 (date): gate slot 23:00:00; load 6.18 5.54 7.44, nproc 1. tests 100 OK (92.3 s); breaks 203 caught, 0 through a helper or an error, 0 missed; 91 named tests pass unbroken. run12/tool identical to tool/. 23:09:56 TimeSheet B1214 released. Nothing pushed, no repository made, no remote, no gh.

## Fifth round (PH5)

- 00:49:50 (date) PH5 started: brief-PH5.md and WPH3-report.md read whole. The nine files hash as PH4 ended them.
- 01:07:22 (date) Edits made: SWEEP and rules.json forbid patterns take a run of any separators (cygdrive, gh[pousr]_, ASIA added); names written under a drop refused (rewrite 3, check 2); header continuations and repeats refused; empty message rule in G1; G4 rev-parse --verify; machinefile builds the environment, refuses caller GIT_ variables, oneline, Parser exit 7; runall token and verify-push TOKEN; check fsck before guards; tests 121, breaks 281 (static check: each break text once, each test defined, 193 SWEEP cases agree). Run 13 (work/run13): tests only, to find faults.
- 01:10:34 (date) Run 13 ended 01:10:14 (date; gate passed 01:07:25): tests 121 ran, OK (149.6 s). Load not read (no setup step). TimeSheet B1261 aibox shared 01:10-02:30 OpenPHY/PH5. Run 14 (work/run14, with private.bundle): push main refs/heads/main, then tests, breaks, survey, dry-seam-5, dry-public-prep, incremental in one start.
- 01:36:29 (date) Run 14 ended 01:35:52 (date; started 01:10:37). Load 11.33 10.80 10.58, nproc 12, git 2.43.0, Python 3.12.3. Measured (build/*.txt read): setup 0; push main exit 1, tips b3d37823ac2a twice, G4 FAIL 34 paths only, record stopped, no bundle; tests 121 OK (165.2 s); breaks 281 caught, 0 through a helper or an error, 0 missed, 112 named tests pass unbroken; survey 177 commits, 50 stopping (eye-only); dry seam-5 250ea562533b and public-prep 9a98a0e53b59, same twice, G4 FAIL only (34, 4); incremental 32 of 32. runall exit 4. B1261 released 01:35:59.
- 01:37:22 (date) README.md line 205 mended after run 14 (a plain backslash listed as a separator G6 does not take; now a full-width backslash U+FF3C). No code read the README; final README SHA-256 cb6e1ec5...7ba4. Report follows.

## Sixth round (PH6)

- 03:18:31 (date) PH6 started 03:02 (lead message). Brief and WPH5 report read. Edits to check.py (SWEEP: windows-dashed widened, dashed-home, users-escaped), rules.json (forbid widened), rewrite.py (forbid stop), survey.py (gzip anywhere), machinefile.py (Parser), runall.py (verify-push checks the bundle), breaks.py, test_pubhist.py. Static check: 325 breaks, 0 bad; 268 SWEEP cases right. Run 15 (work/run15): tests only.
- 03:25:07 (date) Run 15 ended 03:21:16 (date; started 03:18:34). Load not read (no setup step). Measured (build/tests.txt read): 131 tests, 2 failures (Checker.test_check_string_left: the rewrite now stops on the forbid pattern; Checker.test_full_paths: the rewrite read a path without its leading slash, G3 reads it from the root). Mended: rewrite reads b"/" + path; the test expects the stop, then uses NO_FORBID_STOP. 24 SWEEP cases of the forms table added (292, 0 wrong by the static check). Run 16 (work/run16, a made-up private.bundle with main and verified, made by scratchpad ph6_madeup.py): B.3 steps 0 and 1 typed on the desktop, then push main refs/heads/verified tests on aibox. Task bewg5932t.
- 03:29:16 (date) Run 16 ended 03:28:32 (date; started 03:25:02). Load not printed by this run (setup.txt holds the bundle heads only). Measured (build/*.txt read): setup 0; push exit 0 (tips 8d799abdd2ee twice, check all seven hold, record made, token 879b392076d2fd95); tests 131 OK (176.8 s). B.3 step 3 on the desktop 03:28:39: verify-push exit 0, the line printed; but build/verify/orig.git and public.git were left (rmtree ignore_errors on read-only pack files, Windows). Mended (remove() with chmod); again 03:28:57: exit 0, clones gone; another token exit 6; another ref exit 6. By hand: git bundle verify in the run directory: "need a repository", exit 1; a mirror clone HEAD refs/heads/master, not resolving; after symbolic-ref HEAD refs/heads/main, bundle verify inside the clone exit 0.
- 03:29:32 (date) TimeSheet B1309 aibox shared 03:29-04:25 OpenPHY/PH6. Run 17 (work/run17, tool cmp to tool/ at copy, with private.bundle and scratchpad a3search.py): B.3 steps 0 and 1 typed (3 refs, refs/heads/main listed; build/push absent), then on aibox in one env/run: runall push main refs/heads/main tests breaks survey dry-seam-5 dry-public-prep incremental --keep; then a3search.py (counts, then removes every .git under build). Task b7i3z0bkm.
- 04:06:58 (date) Run 17 ended 04:06:33 (date; started 03:29:29). B1309 released 04:06:37. Load 10.23 9.72 9.45, nproc 12, git 2.43.0, Python 3.12.3. Measured (build/*.txt read): setup 0; push main exit 1: tips b3d37823ac2a twice, survey-public stopping 0, G1 G2 G3 G5 G6 G7 ok, G4 FAIL 34 paths, record stopped, no bundle; tests 131 OK (192.3 s); breaks 325 caught, 0 helper/error, 0 missed; survey 177 commits, 50 stopping (eye-only); dry seam-5 250ea562533b, public-prep 9a98a0e53b59, same twice, G4 FAIL only (34, 4), stopping 0 each; incremental 32 of 32, ancestor; runall exit 4. a3.txt: 28 forms x 3 branches, all 0 but /home/x 1 object on each. verify-push 021a1a32a9816977 main refs/heads/main on the desktop 04:06:48: exit 6, the record says the push stopped. run17/tool cmp-identical to tool/ (nine files). Nothing pushed, no remote, no network.
- 04:07:29 (date) Report tables made by script (scratchpad forms.txt, loops.txt, figures.txt, cli.txt, rulescases.txt); SHA-256 of the nine files taken; PH6 report written.

## Seventh round (PH7)

- 05:32:44 (date) PH7 started (lead message 05:32). brief-PH7.md and WPH6-report.md read whole.
- 05:41:07 (date) Edits (A: runall all_hold, take_back, survey and second hash at verify-push; B: windows-dashed and forbid 3 lookbehind, dashed-home [-_]+, survey layers to depth 3 with less-nuls, PDF anywhere, machinefile.spelling, hashed 8.3 names; C: header forbid less NULs, machine file and breaks.py refusals; D: tests and 43 new breaks). Static check 368 breaks bad 0, 143 tests defined, 307 SWEEP cases right. Run 18 (work/run18): tests only.
- 05:44:56 (date) Run 18 ended 05:43:51 (started 05:41:11). Load not read (tests step only). Measured (build/tests.txt read): 138 tests, 2 failures, both Crash.test_crash_before_name (check.py and survey.py now refuse a missing machine file, exit 2, and the refusal printed the path, which can hold the name). Mended: the refusal names the exception type alone; test expects 2, "refused", no "-gone"; break added (369, static bad 0). README edited (limits list written 05:41:26-05:41:45, README opened after). TimeSheet B1353 aibox shared 05:44-06:50 OpenPHY/PH7. Run 19 (work/run19, with private.bundle): push main refs/heads/main tests breaks survey dry-seam-5 dry-public-prep; then run 20 (work/run20): tests. Task bhighojtf.
- 06:18:25 (date) Runs 19 and 20 ended 06:17:08 (started 05:44:49). B1353 released 06:17:09. Load at start 6.12 9.69 11.84, at end of 19 8.10 13.31 12.06, end of 20 6.59 10.36 11.12; nproc printed 1. Measured (build/*.txt read): run 19 token 2b5ee4ce0d378c62: setup 0; push main exit 1 (tips b3d37823ac2a twice, survey-public stopping 0, G4 FAIL 34 paths alone, record stopped); tests 138 OK (154.0 s); breaks 367 caught, 0 helper/error, 2 missed of 369 (the name percent-escape: redundant with %2d in OTHER_SPELLINGS; header forbid raw only: no test case); survey 177 commits stopping 50 (as run 17); dry seam-5 250ea562533b, public-prep 9a98a0e53b59, same twice, G4 FAIL only, stopping 0 each (as run 17). Run 20 tests 138 OK (145.1 s). Mended: the %02x alternative removed (break repointed to %2d out), header test case /home/logan split by NULs added; README sentence on the name not replaced. Static 369 bad 0. TimeSheet B1362 aibox 06:18-07:05. Run 21: push main refs/heads/main tests breaks; run 22: tests. Task b2xqyxfhl.
- 06:28:05 (date) Runs 21 and 22 ended 06:27:20 (started 06:18:09). B1362 released 06:27:20. Load 6.36 9.43 10.73 at start, 14.05 12.65 11.65 end of 21, 8.31 10.50 10.98 end of 22. Measured (build/*.txt read): run 21 token 6f172a62d4d34f30: push main exit 1 (tips b3d37823ac2a twice, survey-public stopping 0, G4 FAIL alone, record stopped, no bundle); tests 138, 1 failure test_stop_on_header (the new case used /home/logan, which the tests own RULES do not forbid: the rewrite went on to fast-export, which refused the NUL header); breaks exit 2, no break made. Run 22 the same failure. Mended: the case uses users/alice, RULES forbid pattern (desktop: raw False, less NULs True). Static 369 bad 0. TimeSheet B1371 06:27-07:15. Run 23: push main refs/heads/main tests breaks; run 24: tests.
- 06:55:22 (date) Runs 23 and 24 ended 06:55:01 (started 06:28:02). B1371 released 06:55:01. Load 5.50 8.98 10.40 at start, 9.48 10.44 11.77 end of 23, 14.18 11.27 11.72 end of 24. Measured (build/*.txt read once): run 23 token 716aab9c868a6bc2: setup 0; push main exit 1 (tips b3d37823ac2a twice, survey-source stopping 46, survey-public stopping 0, G1 G2 G3 G5 G6 G7 ok, G4 FAIL 34 paths alone, record stopped, no bundle); tests 138 OK (166.6 s); breaks 369 caught, 0 helper/error, 0 missed; runall exit 4. Run 24 token a9c34be03f1f2c12: tests 138 OK (147.4 s), exit 0. Runs 23 and 24 tool/ cmp-identical to tool/ (nine files) at copy. The lead held the desktop sensitive from 06:25: no desktop computing after 06:27:56. Nothing pushed, no remote, no network.

## Eighth round (PH8)

- 10:59:47 (date) PH8 begun: brief in the lead message (folder paths kept under ledger/). Work in pubhist8/tool (base.sha256 checked: nine OK). Limits list written 10:59:29-10:59:43 (scratchpad ph8_limits.txt) before any code.
- 11:09:50 (date) Code written (rules.json key folder_paths_kept_under ["ledger/"] and folder_path on the four from entries; rewrite.py kept_dirs, kept_place, emit_blob per place; check.py read_kept_dirs, kept_place, blob_places, kept_blob, G2 G3 G6; FOLDER_PATH_NAMES; survey.py --rules, blob_kept); class Kept, 9 tests; 70 breaks added, 4 repointed (static: 439 bad 0). Run ph8run1 (scratchpad, invented name file) 11:06:38-11:09:03, load 2.50 2.16 2.14 to 3.96 2.93 2.44: 147 tests, 1 error (test_kept_machine_still_replaced: my reimport changed a blob length without its data line). Mended. TimeSheet B1421 aibox 11:09-12:20 OpenPHY/PH8. Run 2: ph8run2 tests breaks; ph8run2abs (new .py, base rules.json and test_pubhist.py, sha256 checked against base.sha256) tests; ph8run2b tests.
- 12:03:31 (date) Measured, run 2 (output read 11:39 onward): ph8run2 tests 147 OK (aibox 19:10:02-19:12:42 CET), breaks 438 caught, 1 caught only through an error, 0 missed, of 439 (19:12:42-19:33:55; runall exit 4): "unreferenced blobs emitted" planted a three-argument emit_blob call, a TypeError since PH8 gave it the argument kept. ph8run2abs (key absent, base test_pubhist.py) 138 tests OK, runall exit 0. ph8run2b 147 tests OK. B1421 released 11:39:14. Mended: the break's planted call takes kept False (breaks.py line 98); static 439 bad 0, sweep 307 wrong 0. TimeSheet B1426 aibox 11:40-12:15. Run 3 ph8run3 (copy cmp equal to pubhist8/tool but __pycache__): tests 147 OK 19:41:23-19:43:49 CET; breaks 439 caught, 0 through a helper or an error, 0 missed, of 439, 19:43:49-20:02:15; runall exit 0; load 5.09 6.02 5.37 to 5.09 5.25 5.32. B1426 released 12:02:15. After run 3, README line 172 only corrected (a forbid pattern has no mark in the rules); no code reads the README.
