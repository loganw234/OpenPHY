# PP2's ledger (appended only)

## 2026-12-10 15:06:30 USMST
Read brief-PP2.md whole and WPP1-report.md (14:58 onward). Worktree pubprep, branch public-prep at 6a92c8c.
Committed cf238d8 on top: NOTICE 4.7 (LICENSE and the guide, CERN's), NOTICE 4.3 made whole from a search
(scratchpad pp2/tablesearch.py, decimalscan.py, hexscan.py, stubheads.py; 350 files read outside .git, build,
third_party), README's Licence sentence "or that they state none", A10's lead's sentence (C) and the two files'
sizes and hashes in A10, tests/test_plan_amendments.py checks 8 to 10. Untracked pp2run/ (run script and breaks)
for the one run; it removes itself in the container's copy. Run 1 started through the start gate as PP2 (in the
background); not yet read.

## 2026-12-10 15:10:26 USMST
Run 1 (start gate as PP2): gate wait from 15:06:12, slot 15:10:01, env/run done 15:10:17 (container 22:10:05 to 22:10:17 UTC), env/run exit 0. Read: plan test on the tree 10 OK; --hash M/A/X/D and third_party unchanged; --no-tests exit 3 with no FAIL line; break 1 fails test_8 only, break 2 test_10 only, break 3 test_8 only, break 4 test_9 only. pp2run/ removed from the worktree (kept in scratchpad pp2/pp2run). Branch public-prep at cf238d8, clean.

## 2026-12-10 19:18:00 USMST
PP3 (third round, brief-PP3.md). Limits written first (scratchpad pp3/limits.md, 19:12). Committed 1a915d8 on cf238d8: A11 (PLAN.md:1398), lead's note at A10:1357, checks 11 to 13, README:218-223. Run 1 through the start gate as PP3: gate from 19:16:17, slot 19:17:30, env/run done 19:17:51 exit 0 (container 02:17:35 to 02:17:51 UTC, load 14.41). Read: plan test 13 OK; --hash unchanged; --no-tests exit 3, no FAIL; breaks 1-3 fail test_11 and test_12, break 4 test_13, breaks 5-6 test_12. pp3run/ removed; tree clean.

## 2026-12-10 19:23:04 USMST
PP3 mend. Committed 23fee00 on 1a915d8: A11 decision on what is sensitive (PLAN.md:1435-1440) and its closing sentence (1447-1449); lead's note after PLAN.md:964 (lines 965-970) giving fourteen checks; check 14 in the test file. Run 2 through the start gate as PP3: gate from 19:20:33, slot 19:22:31, env/run done 19:22:52 exit 0 (container 02:22:35 to 02:22:52 UTC, load 10.63). Read: plan test 14 OK; --hash unchanged; --no-tests exit 3 no FAIL; breaks 1-3 fail test_11 and test_12, 4 test_13, 5-6 test_12, 7 and 8 test_14. pp3run/ removed; tree clean.

## 2026-12-10 19:23:07 USMST
Correction to the entry above: the A11 decision on what is sensitive stands at PLAN.md:1438-1443 and the closing sentence at 1453-1455 (not 1435-1440 and 1447-1449).
