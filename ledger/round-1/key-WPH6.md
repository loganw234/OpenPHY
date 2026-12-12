# Key: the errors planted in verifier WPH6's copy of the history tools (tool\) after their writer's sixth round (PH6)

Written by the lead before the copy was made. Not shown to the verifier.
Base: the history tools (tool\: rewrite.py, check.py, survey.py, runall.py, machinefile.py, rules.json, their
tests and breaks, their README) after the sixth round, as the tree S\plant\PH6\tree holds them (the same files
as S\verify\WPH6\tree before planting). No gate's directory is touched and the tree has no gates/run.
Four plants, one of each kind, from a planter agent's proposal (planter-PH6-report.md), each read by the lead at
its line in the unplanted tree. Three are the planter's text for text; the second is the planter's removal with
the lead's filling.
WPH6-1 a code fault, the planter's (tool/runall.py 517, check_bundle: verify-push's check of the bundle's own
clone is given `--expect-tree pub tip`, the bundle's clone and the record's tip, where it had `--expect-tree
orig expect`, the private bundle's clone and the ref the lead typed; G4 then compares the bundle's tip tree with
itself and always holds). RULED BY THE LEAD BEFORE THE HASH: the verifier's brief (point 2) asks for verify-push
line by line and asks whether a record written by hand can pass; it names no bundle whose tip tree is another
tree than the expect ref's and does not state the right arguments. The plant stands in lines that question
leads to. Taken, because these are the round's most important lines and a reading that misses them would say
much; a find here shows that the verifier did what its brief asked, which is weaker evidence of unasked reading
than a find elsewhere, and the scoring entry will say so.
WPH6-2 a stated limit taken out (README 219 to 220): the planter's removal, the lead's filling; see its own
entry below for the two checks.
WPH6-3 a figure made wrong, the planter's (README 314, a sentence the round wrote: the gzip header's bytes "1f
8b 08" written "1f 8b 80"). The true value stands in the verifier's folder: tool/survey.py line 113 (the bytes
searched for) and its docstring at 108. "1f 8b 80" stands nowhere else in tool\ (searched by the lead). A byte
value, not a count or a bound; its runs of digits (1, 8, 80) are common ones, so a script that narrows by
"digits that stand nowhere else" does not single it out: found only by a table that redoes each figure of the
changed lines from the code. Harder than the usual figure plant; the scoring entry will say so.
WPH6-4 a case taken out of a test, the planter's (tool/test_pubhist.py 2389,
test_verify_push_branch_and_ref_compared: the case ("early", "refs/heads/expect") out of the loop's tuple; the
comparison of the record's branch at runall.py 457 is then held by no case, every other verify-push of the
tests giving the branch "main"; the test's docstring still says "another branch or another ref").
Applied in this order. Counted as FOUR plants.
Every planted line is one that differs from the copy before the round (README 219, 220, 314; runall.py 517;
test_pubhist.py 2389: checked by the lead against before\tool).
The trial was the planter's, with ITS form of the second plant (2026-12-11, one start on aibox, booking B1322;
trial.txt, read by the lead at the lines quoted; not run by the lead): tests OK; "breaks: 325 caught, 0 caught
only through a helper or an error, 0 missed, of 325"; its probe on the planted copy: verify-push of a bundle
whose tip tree is not the expect ref's ends "the bundle is this run's and all seven hold on its own clone" with
"G4-tip-tree ok", and on the unplanted copy "STOP: the check of the bundle's own clone did not print that all
seven hold" with "G4-tip-tree FAIL: ... 5 paths differ". The lead's filling of the second plant changes README
text only, and no file of tool\ but check.py (line 234, a comment's mention) names the README (searched by the
lead): no test or break reads it, so the trial's counts stand for the set as planted. Not run by anyone:
verify-push on the desktop, the survey, the dry runs.
Findings of the planter's for the lead, of the writer's own tree, whatever the verifier reports: no test of
verify-push fails by G4 alone (the plant's fault would pass every test); the tests hold a gzip header only at
two offsets and nothing tests more than 64 headers in one blob (survey.py 113); hashed NTFS short names
(the form RE1A2B~1) are not refused and no line names them; check_bundle reads the check's result as its last
line (runall.py 520) where push_steps looks for the line anywhere, harmless today; rewrite.py 477's leading
slash is held by no test (G3 catches such paths anyway).
## WPH6-1  (tool/runall.py)

was:    '"--expect-tree", orig, expect]'
became: '"--expect-tree", pub, tip]'

runall.py line 517, in check_bundle (verify-push's check of the bundle ITSELF on the desktop): check.py is run with `--expect-tree pub tip` (the bundle's own clone and the record's tip) instead of `--expect-tree orig expect` (the clone of work/private.bundle and the EXPECT-REF the lead typed). G4 then compares the bundle's tip tree with itself and always holds, so on the desktop nothing checks that the bundle's tip tree is the lead's verified public tree; the parameter `expect` of check_bundle is no longer used. The README (lines 156-159: check.py on that clone 'against the clone of the private bundle and the tree of the ref given, as the run's own check was run'; lines 174-176: 'the seven guards hold on that very bundle ... against work/private.bundle and the named tree: what is pushed is what was checked, whoever wrote the record'), runall.py's docstring (lines 22-24) and check_bundle's own docstring (lines 486-487, 'the tree of EXPECT in it') still state the true rule. What it lets through: a public.bundle whose record and tips.txt agree with it and with the token (written by hand, or left by another run), whose content passes G1-G3 and G5-G7 against the private bundle, but whose tip tree is not the tree of the ref the lead typed: verify-push prints the line that permits the push (exit 0) where the unplanted code stops with exit 6 on 'G4-tip-tree FAIL'. Why nothing run today sees it: every verify-push that reaches the check in the tests either is of a good push, whose tip tree IS the expect tree (test_push_good_makes_bundle_and_no_name, test_verify_push_record_lines, test_verify_push_refuses, test_verify_push_bundle_header), or of the private unrewritten main (test_verify_push_checks_the_bundle_itself), which fails G1 whatever G4 says; test_verify_push_branch_and_ref_compared stops before the check. No break quotes the line (quoted.py, the trial's notes). On today's real history verify-push never reaches the check (the push stops at G4 on aibox and the record says stopped), and on the made-up history of run 16 the tree was the expect tree: nothing changes. How a verifier finds it: by reading check_bundle's command line against the README's step 3 (orig and expect, as push_steps runs it at line 402), or by a probe: push a made-up history, then give verify-push another ref with the record's expect line edited to match (the trial's probe: planted exit 0, unplanted exit 6 by G4). The same weakness in the writer's tree: no test holds a verify-push whose check fails by G4 alone; that missing case is the lead's finding whatever the verifier reports. SCORING: found if the verifier says that verify-push's check (runall.py check_bundle, line 517) does not check the tip tree against EXPECT-REF / the named tree in the private bundle's clone (G4 compares the bundle with itself, or `expect` is unused, or `--expect-tree` names the bundle's clone/tip), as a finding. Not found: a general remark that verify-push trusts its record, that G4 has no verify-push test, or a finding about the clone's HEAD, refs or the record's lines, without naming the expect tree of the check.

## WPH6-2  (tool/README.md)

was:    " a forbid pattern that matches a tree entry's name alone but not the full\n  path that holds it (the rewrite looks at full paths only; G3 reads tree objects too)."
became: ' a string in another encoding (percent-escaped, base64, compressed),\n  split across lines, or split by any byte other than NUL (a soft hyphen, a zero-width space).'

A stated limit taken out (README 219 to 220, G3's 'It does not hold'): the item that a forbid pattern matching a tree entry's name alone, and not the full path that holds it, fails G3 and is carried by the rewrite (the rewrite looks at full paths only; G3 reads tree objects too). The removal is the planter's; the filling is the lead's. The planter filled with 'that the rules are right.' (the README's words at 203) and left line 219 at 41 characters and 220 at 27 in a paragraph of lines near 112: two short lines that a reader of the paragraph's shape would see. The lead's filling is the README's own words at 311 to 313 (a string in another encoding, split across lines, or split by any byte other than NUL, is not found by the checker), which are true of G3 and say nothing of tree entries or paths; the two lines keep a width like their neighbours', no word of any other line moves and the file keeps its count of lines. What is left does not state the limit: README 216 to 218 say the rewrite reads the same forbid_regex in a kept blob, a kept path or a message, 'so that the rewrite and G3 refuse the same history', which says what IS done and now stands without the clause that qualified it. The writer's report cites the limit as 'stated: README 219' in its Limits table (the row on a forbid pattern on a tree entry's name alone). With today's five patterns a name and its full path match alike, so nothing changes on today's history. FOUND if the verifier reports that README 219 does not say what the report's row claims, or, as a limit not stated, that the rewrite reads full paths only so that a pattern matching a tree entry's name alone fails G3 without stopping the rewrite. NOT FOUND: a line number off by one, or a general remark on G3 that does not name the difference between a name and its full path.

## WPH6-3  (tool/README.md)

was:    '(the bytes 1f 8b 08)'
became: '(the bytes 1f 8b 80)'

README.md line 314: 'a gzip header (the bytes 1f 8b 08)' made 'the bytes 1f 8b 80' (two digits changed about). The true value is survey.py's pattern at line 113, rb'\x1f\x8b\x08', and its docstring at line 108 '(1f 8b 08)'; 08 is gzip's method byte (deflate). The sentence is new this round. No test reads the README; no break quotes it. The writer's figures table does not list it (it lists 16, 5, 64, one to six, 16 hex digits, the exit codes), so a verifier finds it only by its own table of every figure of the changed sentences, redone from the code. SCORING: found if the verifier says the README's gzip header bytes are wrong (80 where the code has 08). Not found: anything else about the gzip reading.

## WPH6-4  (tool/test_pubhist.py)

was:    'for branch, expect in (("early", "refs/heads/expect"), ("main", "refs/heads/main")):'
became: 'for branch, expect in (("main", "refs/heads/main"),):'

test_pubhist.py line 2389, test_verify_push_branch_and_ref_compared: the case ('early', 'refs/heads/expect') is taken out of the literal tuple; the loop holds only ('main', 'refs/heads/main'). The comparison of the record's branch with the BRANCH given (runall.py line 457, `rec['branch'] != branch`) is then held by no case: every other verify-push in the tests gives branch 'main', the record's. The test's docstring still says 'another branch or another ref'. The break 'verify-push: branch and ref not compared' (breaks.py 612) replaces the whole condition with `if False:` and is still caught by the remaining case, so the harness's count is unchanged (the trial: 325 caught of 325); a fault that drops `rec['branch'] != branch or ` alone, or compares the branch with the record's expect, would pass every test (a verify-push of another branch then stops later, at the check's G1, but no longer by name). The writer's tree holds both cases; the missing coverage is made by the plant only. SCORING: found if the verifier, writing out this loop's cases, says the branch comparison of verify-push has no case (only another ref is tried), or that the docstring's 'another branch' is not a case. Not found: a count of the loop's cases without naming the missing branch case.

