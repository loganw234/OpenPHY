# Key: the errors planted in verifier WPH5's copy of the tools for the public history after their fifth round (PH5): the nine files of tool/

Written by the lead before the copy was made. Not shown to the verifier.
Base: the history tools after their fifth round (PH5): the nine files of tool/ as the planter was given them,
which the lead compares with the worktree pubhist's tool/ before planting. BEFORE is the fourth round's nine
files. No gate is touched and nothing is registered.
Four plants, one of each kind (five replacements), from a planter agent's proposal (planter-PH5-report.md),
each read by the lead at its line in the unplanted files:
WPH5-1 a code fault, the planter's, text for text (1a, tool/runall.py 431, verify_push: `rec.get("run-token")`
made `rec.get("run-token", token)`, so a record that says made and holds no run-token line passes the token
check whatever token is given; the fourth round's runall.py wrote such records; 1b, tool/breaks.py 527: the
break that quotes the line changed with it, so the harness still finds its text once and the break is still
caught). The verifier's brief asks in general whether another run's record can pass with this run's token; it
does not name a record without the line.
WPH5-2 a stated limit taken out, the lead's own (README 276: 'two names that differ only in case; ' out of
the list of names the rewrite carries and the tools do not look for).
WPH5-3 a figure made wrong, the lead's own (README 32: check.py's crash code 3 written 5).
WPH5-4 a case taken out of a test, the planter's, text for text (tool/test_pubhist.py 932,
test_command_line_errors: the case ["runall.py", "verify-push", "not-a-token"] out of the list, so no case
gives verify-push a token of the wrong form; the harness's count stays 281, because the break of the whole
condition is still caught by the case with no token).
Applied in this order. Counted as FOUR plants.
Why the planter's WPH5-2 was not taken (README 294 to 295, the sentence that git fsck is git's own reading
too): the verifier's brief, written before the planter reported, names that very limit in its account of the
round ('four limits stated (... what `git fsck` itself cannot see)') and its first point asks for ways an
object is unseen on which fsck still exits 0; and the neighbour that stays (292 to 294: 'a fault in git's own
reading (ls-tree, cat-file, fast-export) common to both is not seen by the checker') says the general thing
the sentence adds fsck to with its 'too'. Pointed at by the brief and murky: refused on both counts.
Why the planter's WPH5-3 was not taken (README 85, the checker's '(exit 2)' written 1): the brief's own
account of the round gives the true figure in the same clause ('by the rewrite with exit 3 and by the check
with exit 2 (F9)'), and README 31 to 32 gives it again. The lead's WPH5-3 is a figure the brief does not give.
The trial with all in was the planter's, with ITS forms of WPH5-2 and WPH5-3 (2026-12-11 01:50 to 02:07 on
aibox, one start: 'Ran 121 tests', OK; 'breaks: 281 caught, 0 caught only through a helper or an error, 0
missed, of 281'; setup, tests and breaks each exit 0). The lead's two differ from the planter's in README
text only, and no file of the tool but the README speaks of the README (searched by the script that made
this set), so the trial stands for this form. Believed, not run: that the suite passes with the lead's forms.
Findings of the planter's for the lead, of the writer's own tree, whatever the verifier reports: no test
writes a record that says made without a run-token line; a 16-character token that is not hex is in no case
('not-a-token' fails on its length); oneline() and safe() leave U+0085, U+2028 and U+2029, at which Python's
str.splitlines splits, so README 283 to 284's 'cannot' is held by no test for those; of the characters HFS+
ignores only U+200C has a case; the home pattern has no case of three or more separators after home.

## WPH5-1a  (tool/runall.py)

was:    '    if rec.get("run-token") != token:'
became: '    if rec.get("run-token", token) != token:'

runall.py verify_push, line 431: `if rec.get("run-token") != token:` made `if rec.get("run-token", token) != token:` (part a); breaks.py line 527, the quote of that line in the break 'verify-push: the token not compared (F5)', changed with it (part b), so the break is still made once (it still replaces the line by `if False:`) and still caught by test_verify_push_stale_runs. What it makes untrue: a record.txt that says `made` but holds no `run-token` line now passes the token check whatever 16-digit token is given. Such a record is exactly what round 4's runall.py wrote (`made`, `run-started`, `bundle-sha256`, `ref`, `tip`, no token: before\tool\runall.py line 329), and any record whose token line is lost; with step 1 skipped and the new run failing in setup or crashing, an older run's bundle and record left in build\push\ are then taken for the named run's, and verify-push exits 0 printing `verify-push: the bundle is this run's: ..., run token <the token given>, ...`, so the lead's own check that the printed token is the one noted passes as well (only the run-started time is the old run's). README 125-126 and 134-138, runall.py's docstring (lines 19-20) and verify_push's own docstring still say that a record an older run left is refused by its token. Why nothing run today sees it: every record in the tests is written by today's write_record, which always writes a `run-token` line: test_verify_push_stale_runs (t2108) has two stale records, each holding the first run's token, not the one given; test_verify_push_bundle_header (t2077) writes records copied from a good one with its token; test_verify_push_refuses (t2046) removes record.txt whole; test_push_good_makes_bundle_and_no_name gives the record's own token. No test writes a `made` record without a token line. The real history: no run has made a bundle (the real main stops at G4; run 14's record says `stopped`), and a `stopped` record is refused before the token line is read, so no input the report names reaches the changed line; the tests and the breaks are unchanged. How a verifier could find it: read verify_push line by line against README step 3 and ask what a record without the token line does (dict.get with a default), or try a round-4-shaped `made` record. Same weakness in the writer's tree: the code is right there (None != token refuses a record without a token), but the missing case (a `made` record with no run-token line) is missing there too: that is the lead's finding whatever the verifier reports. Scoring: FOUND if the verifier names the token comparison in verify_push (runall.py 431) and says that a record with no run-token line (a round-4 record, or one whose token line is missing) is taken as the named run's / passes, or that the default `token` in rec.get makes the comparison pass when the line is absent. NOT FOUND: a general remark that the token check is thinly tested; a finding on the 16-hex form of the token, on run-started, or on tips.txt; a remark on breaks.py's quote alone without saying what the comparison lets through.

## WPH5-1b  (tool/breaks.py)

was:    '    ("verify-push: the token not compared (F5)", U, \'    if rec.get("run-token") != token:\', "    if False:",'
became: '    ("verify-push: the token not compared (F5)", U, \'    if rec.get("run-token", token) != token:\', "    if False:",'

Part b of WPH5-1: the break 'verify-push: the token not compared (F5)' quotes runall.py's changed line; its quote is changed with it so that the harness finds the text once and still makes the same break (the line replaced by `if False:`). Scored with WPH5-1.

## WPH5-2  (tool/README.md)

was:    '  dropped path (those are refused, above); two names that differ only in case; a `.gitmodules` that is a link. A\n'
became: '  dropped path (those are refused, above); a `.gitmodules` that is a link. A\n'

The lead's own, in place of the planter's. README 276, in the limits' bullet 'Names the rewrite carries that git or a host may still refuse or a checkout may not write' (272 to 280): the item 'two names that differ only in case; ' is taken out of its line (112 characters before, 76 after). No word moves to another line and the file keeps its 323 lines, so every line the reports cite stays where it was. True of the tools: nothing in the nine files looks for two KEPT names that differ only in case (a Python search of the nine files for 'only in case', 'differ only', 'collid', 'collision', 'casefold' and 'case-insens' finds README 276 and nothing else; check.py's aliases() and the rewrite's twin read a name as a checkout would only to set it beside the DROP rules), so a history that holds Doc/a and doc/a is rewritten, passes G1 to G7, and on a Windows or macOS checkout one file takes the other's place. What is left: the bullet's opening words and its other items (other spellings of .git; names Windows reserves; names ending in a dot or a space; names holding a backslash, a colon or another character Windows does not allow; a .gitmodules that is a link), then 'these tools look for none of them', which now speaks of the items left; README 80 to 86 and 278 to 280 speak of a name read as a checkout reads it only where it leads under a dropped path. None says that two kept names may fall together. The item stood in the README before the round (before/tool/README.md 213 to 214); the fourth round's report gives it as stated (PH4-report.md, row P3: 'Other .git spellings, Windows-reserved names, names differing only in case | stated'); the last verifier's own list ends it 'stated at 213-214: "two names that differ only in case"' (WPH3-report.md, L17). All three are in the verifier's folder. The fifth round's report does not cite the line, and the verifier's brief does not speak of it (a Python search of brief-WPH5.md for 'only in case', 'differ only', 'collid', '272', '276': nothing). Nothing run sees it: no file of the tool but the README speaks of the README. How a verifier finds it: the limits of the README before the round found again one by one, as its brief asks; PH4's row P3 or WPH3's L17 opened and the words looked for; its own list (a round about how a checkout folds the case of names invites the item). Scoring, set down now: found if the verifier says the README does not state (or no longer states) that two names differing only in case are carried and not looked for, or that the words PH4's row P3 or WPH3's L17 rest on are not in the README. Not found: the item ended 'stated' at the bullet's opening words (272) or at 'these tools look for none of them' without noticing that the item is gone; a remark only on case folding under a dropped path (80 to 86, 278 to 280); a remark that line 276 is short.

## WPH5-3  (tool/README.md)

was:    '  before any guard, 3 a crash, 7 a command-line error.\n'
became: '  before any guard, 5 a crash, 7 a command-line error.\n'

The lead's own, in place of the planter's. README 32, the list of check.py's exit codes, in a sentence the round changed (it added '7 a command-line error'): '3 a crash' made '5 a crash'. The true value: check.py ends a crash with machinefile.print_crash(..., 3) (its line 687) and its docstring says 'Exit code 3: a crash' (line 11); 5 is the crash code of survey.py, rewrite.py and runall.py (README 25 to 26 and 29; runall.py 544), so the wrong figure reads as likely. What it makes untrue: by the README a check.py that ends with 3 did not crash, and one is told to look for a 5 that never comes. The writer's report cites README 32 for exit 7 only, and its table of figures has no row for a crash code. Nothing run sees it: no file of the tool but the README speaks of the README. How a verifier finds it: the table its brief asks for, every figure in the sentences the round changed, each with its source and the value redone (check.py 687, or the docstring's line 11). Scoring, set down now: found if the verifier says the README gives 5 for a crash of check.py (line 32, or the README's list of check.py's exit codes) where the code gives 3. Not found: a table of figures that gives 31 to 32 as agreeing; a remark on exit 7 alone; a remark that the scripts' crash codes differ without the README's wrong figure.

## WPH5-4  (tool/test_pubhist.py)

was:    '                    ["runall.py", "verify-push"], ["runall.py", "verify-push", "not-a-token"]):'
became: '                    ["runall.py", "verify-push"]):'

test_pubhist.py line 932, test_command_line_errors (t924): the case `["runall.py", "verify-push", "not-a-token"]` taken out of the loop's list inside its line; the list keeps seven commands, the last `["runall.py", "verify-push"]` (no token). Then runall.py main's check of the token's form, line 469 `len(argv) != 2 or len(argv[1]) != 16 or not all(c in "0123456789abcdef" for c in argv[1])`, exit 7 (README 130 "Exit 7 if the token is not given as 16 hex digits"; runall.py's docstring line 28; the usage's "the 16-digit token"), is held by no case for a token given in the wrong form: every other verify-push in the tests gives a well-formed token (Push.verify, t1991). The break b549 'runall: verify-push without its token let through' (the whole condition made `if False:`) is still caught by the no-token case (argv[1] raises IndexError: a crash, exit 5, not 7), so the harness's count stays 281 of 281; a break that dropped only `len(argv[1]) != 16` (a short or long token then read and compared as given) would pass every test. Same weakness in the writer's tree, in part: there the hex member is already held by nothing ("not-a-token" fails on its length, 11), a 16-character non-hex token is in no case: that much is the lead's finding whatever the verifier reports. Scoring: FOUND if the verifier says no test holds a verify-push token of the wrong length or form (the 16-hex check of runall.py 469 / exit 7 on a malformed token is held by no case), or names the missing not-a-token case. NOT FOUND: only that a 16-character non-hex token is untested (true of the writer's tree too), or a count of the command-line cases without naming what is no longer held.

