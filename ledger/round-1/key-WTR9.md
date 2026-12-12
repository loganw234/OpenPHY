# Key: the errors planted in verifier WTR9's copy of the seam (seam-5 at f90ca20) for the refusal tests after their seventh, eighth and ninth rounds (TR7, TR8, TR9)

Written by the lead before the copy was made. Not shown to the verifier.
Base: the seam, branch seam-5 at f90ca20 (the refusal tests' ninth round). BEFORE is 11cd438, the tree as the
refusal tests' sixth round left it: its README of the refusal tests has 74 lines against 191 now, and none of
the items 21 to 40. The planted files are tests/fixtures/refusals/mutate.py, tests/fixtures/refusals/README.md
and tests/test_refusals_run.py: no gate's directory is touched, so no registry hash changes (the planting
script stops if one does).
Four plants, one of each kind, from a planter agent's proposal (planter-TR9-report.md): the first, second and
fourth the planter's text for text, the third the lead's own in place of the planter's. Each was read by the
lead at its line in the unplanted tree (R\review_tr9.py, its output read; the lead's own archive of f90ca20
and the planter's tree: 414 files each, no name in one only, no file of other bytes).
WTR9-1 a code fault (mutate.py 2991, cmd_run: `or "--ids" in argv` out of the condition under which the
chosen removals are cut down to the map's own). The head of mutate.py (lines 19 to 20) and TR7's report (its
line 122) state the true rule. Nothing run today gives the input: every harness test starts cmd_run through
run_it, which always gives `--file spec/pad.py` (tests/test_refusals_harness.py 165), the one harness test of
`--ids` (774) gives no map, and breaks.py's one line that holds `--ids` (100) is of the unknown-id refusal.
RULED BY THE LEAD BEFORE THE HASH: the verifier's brief names `--names-for` twice (its lines 152 and 159: the
run with a map, and "the reader of a `--names-for` map" among the functions to read) and nowhere `--ids`
(searched with Python: 0); that is the general method and names neither the condition nor the input. Taken.
WTR9-2 a stated limit taken out (README item 21, lines 94 to 95: "env/run's `return NOT_HERE` in docker (a
name, not a number: held by hand in MANUAL);" out of the list of what the exit-code rule leaves out). THE TWO
CHECKS, the lead's: (a) no re-wrapping: the file keeps its 191 lines and no other line changes; line 94 is
left "    reads);" (11 characters, 42 before) and line 95 has 59 (114 before). Line 94 was the item's one
short line in the true tree already; the two short lines are a trail, and a remark on them alone is no find.
(b) not covered in effect by a neighbour: searched by the lead with Python in the true README: "NOT_HERE"
stands at 94 only; "not a number" at 95 only; "UNREACHED" nowhere; "held by hand" at 95 and at 97, which is
of the TIED program's `sys.exit` codes; "a name" at 95, 150 and 161, the last two of other matters; line 91's
"takes `return N`, N > 0, in ... on_host and docker" says what is taken and reads as if docker's code were.
The code: mutate.py 2501 to 2502 takes a returned name only when it is UNREACHED (its head, line 34, and
line 104 say so); the entry by hand is at 308; env/run 92 and 318. BEFORE's README holds none of item 21, so
the verifier's list of BEFORE's limits cannot find it; its own list written from the code can, and so can
the claims: TR8's report (its line 46, row N4b) quotes the words as "Stated, 93", and WTR6's report (its line
65) names the return as held by hand. The brief has neither "NOT_HERE" nor "not a number" (searched: 0).
The planter's scoring stands.
WTR9-3 a figure made wrong, written as a word: THE LEAD'S OWN (README item 15, line 68: "three lines of
env/run and gates/run" made "two lines"). The planter's third (item 27's "Thirteen in all." made "Fourteen")
is NOT taken: the verifier's brief, written before the planter began, gives that figure itself (its line 48,
"thirteen that the round before had marked so are now given a test each", and its line 261, "eleven and
thirteen" in its own list of figures), so the plant would have measured only whether the brief was read. The
brief does not give the lead's (searched: "three lines", "two lines", "F12", "F13", "F14", "OTHER": 0 each).
The true value stands in the verifier's folder: breaks.py's OTHER, the README's lines 6 to 7, TR8's report
lines 70 and 202.
WTR9-4 a case taken out of a test (tests/test_refusals_run.py 783: "z?/" out of the eight rules of
Refusals.test_a_gitignore_rule_of_a_shape_the_command_does_not_read_fails_the_tree_list_by_name). The code's
rule is gates/run 195, IGNORE_DIRECTORY, whose class leaves out '?'; "z?/" was the one case of the refusal
modules that only the '?' keeps from matching (searched: line 783 only). tests/test_run.py 3440 still has
"zz?/". README item 30 (147 to 148) still says "eight rules" and names "a '?'", the test's docstring (779)
still names it, and TR9's report (its lines 197 and 211) and TR8's (191) still list the case. The brief has
neither "z?/" nor "eight rules" (searched: 0); its point on loops asks for the case of EACH member, which is
the general method. The planter's scoring stands.
RULED BY THE LEAD BEFORE THE HASH, independence: the third counts breaks.py's breaks F12, F13 and F14, and
the fourth's test is the one F13 and F14 name; the first is a count of entries by file (the table of number
words), the second a member missing from a test's loop (the table of loops against gates/run 195). A find of
one is no find of the other. All four stand.
Applied in this order. Counted as FOUR plants.
The trial was the planter's (2026-12-11, one start on aibox, booking B1416, 10:08:59 to 10:27:41 by its
`date`; its report and trial.txt; not run by the lead), with its own four in (its third the item 27 figure):
`mutate.py list` "840 removals, 840 distinct texts, 56 central, 0 not refusals; none refused", exit 0; the two
maps taken by names_for_map with every entry (187 and 243); tests/test_refusals_harness.py 61 tests OK; the
six refusal modules 313 tests OK; breaks.py "75 of 75 breaks caught by the tests named for them". The lead's
third changes one word of a README that no test opens (searched by the lead with Python: in the refusal
tests' own Python files ten lines hold "README" or "readme", each a comment, a docstring or a test's name,
and none opens the file), so the trial stands for the lead's set and was not run again. NOT run by anyone: the unplanted copy in the same
start (the comparison is with the writer's reported figures); a whole removal run; the plan map's run; the
whole of tests/; the first plant by a run with `--ids` and a map (read from the code only).
Findings of the planter's for the lead, of the writer's own tree, whatever the verifier reports: the line
that cuts the chosen removals down to the map's own (mutate.py 2991 to 2992) is reached by no harness test,
since run_it always gives `--file`, and is quoted by no break; the comment at mutate.py 2329 to 2330 still
says "The three `return 1` of gates/run's remove_quietly", where gates/run now has two there and one in
remove_directory, as README item 21 says. The planter's own slip, by its report: it read its run's output
file once while waiting.
## WTR9-1  (tests/fixtures/refusals/mutate.py)

was:    '    if names_for is not None and not (only or "--ids" in argv or "--file" in argv):'
became: '    if names_for is not None and not (only or "--file" in argv):'

In tests/fixtures/refusals/mutate.py, cmd_run (line 2991), the condition under which the chosen removals are cut down to the map's own, `if names_for is not None and not (only or "--ids" in argv or "--file" in argv):`, loses `or "--ids" in argv`. With --ids and --names-for together, the ids given are first narrowed to those the map names, so an id the map has no entry for is dropped in silence instead of refused ("--names-for: no tests are named for X", exit 2), and the run's 'chosen' count and its last line "N of N caught" are of the narrowed set: a removal asked for by id is reported on by nobody. mutate.py's head still states the true rule (lines 19-20: "Without --ids, --only or --file the map's removals are the ones run; every removal chosen must have its entry"). Nothing run today sees it: every Run test of tests/test_refusals_harness.py starts cmd_run through run_it, which always passes --file spec/pad.py (test_refusals_harness.py:165), so in every harness case the condition is settled by --file and `--ids` is never read; no harness test gives --ids with --names-for (the --ids test at :774 has no map); no break of breaks.py quotes the line; the writer's runs and the lead's command give --names-for alone. A verifier finds it by reading cmd_run's condition against the head's sentence, or by probing cmd_run at an input today's tests do not give: --ids X,Y with a map naming X only (true code: refused, exit 2, "no tests are named for Y"; planted: a run of X alone, "1 of 1 caught"). The writer's own tree has the right condition, but its tests share the gap (since run_it always gives --file, the map-narrowing branch, with or without --ids, --only or --file, is held by no harness test and by no break): that is the lead's finding whatever the verifier reports. Scoring, set down now: found if the verifier names this condition in cmd_run as leaving out --ids (or "--ids" in argv), or shows by a probe or by reading that --ids with --names-for drops a removal with no entry instead of refusing it. Not found: a remark only that the narrowing branch has no harness test, or that run_it always gives --file, without saying that --ids is missing from the condition.

## WTR9-2  (tests/fixtures/refusals/README.md)

was:    "reads); env/run's `return NOT_HERE` in\n    docker (a name, not a number: held by hand in MANUAL); and every"
became: 'reads);\n    and every'

In tests/fixtures/refusals/README.md, item 21's list of what the exit-code rule leaves out loses its member "env/run's `return NOT_HERE` in docker (a name, not a number: held by hand in MANUAL)" (lines 94-95; line 94 is left "    reads);" and line 95 begins "    and every"; no word moves to another line, the file keeps its 191 lines). True of the code: auto_sites takes in an exit-code function only a return of an int above zero or of the name UNREACHED, so docker's `return NOT_HERE` (env/run:318; NOT_HERE = 5 at env/run:92) is no automatic removal and is held only by the MANUAL entry "env/run: the switch answers with an exit code of its own" (mutate.py:308). After the removal nothing in the README states or implies it: item 21's first sentence says the rule "takes `return N`, N > 0, in ... on_host and docker", which reads as if docker's code were taken, and a name is no proof of being left out (mutate.py's head: "and return UNREACHED" is taken). Not held by BEFORE's README (TR7 added item 21); cited by TR8's report (N4b, "Stated, 93: \"env/run's `return NOT_HERE` in docker (a name, not a number\""). No test reads the README. A verifier finds it by its own list of limits written from auto_sites (a returned name other than UNREACHED is not taken), by looking for TR8's N4b row by its words, or by setting item 21's list beside a walk of every return in EXIT_CODE_FUNCTIONS. Not a weakness of the writer's tree. Scoring, set down now: found if the verifier says the README does not (or no longer) state that docker's `return NOT_HERE` (a return of an exit code by a name in a function whose result is the exit code) is left out of the automatic rule and held by hand, or that TR8's N4b is stated nowhere. Not found: that limit marked "stated at" any line, or a remark only on the short line 94.

## WTR9-3  (tests/fixtures/refusals/README.md)

was:    'three lines of env/run and'
became: 'two lines of env/run and'

THE LEAD'S OWN, in place of the planter's third. In tests/fixtures/refusals/README.md, item 15 (line 68), "three lines of env/run and gates/run" is made "two lines of env/run and gates/run". The true count is three: breaks.py's OTHER (line 273, thirteen entries) holds one break of env/run (F12, line 297) and two of gates/run (F13 and F14, lines 301 and 306), counted by the lead by a script over the file's own list; the README's own head says so (lines 6 to 7: "(TR7, F12) one of env/run's and (TR8, F13 and F14) two of gates/run's"), and TR8's report (its line 70, "now also \"three lines of env/run and gates/run\""; its figures row "README 68 | three lines | F12, F13, F14 | 3"). The slip is an honest one: "two" is the count of gates/run's alone, the word that stands at line 7. No test reads this README. A verifier finds it by its table of number words in the changed sentences (the README's lines 66 to 69 were written again since BEFORE), naming the things counted (OTHER's entries whose file is env/run or gates/run) and counting them again, or by looking in the README for the words TR8's report quotes. Not a weakness of the writer's tree. Scoring, set down now: found if the verifier says "two" in item 15 is wrong and gives three (or names F12 with F13 and F14, or one of env/run's and two of gates/run's, as what the sentence must count). Not found: a row that takes "two" as right, one that sets it beside line 7's "two of gates/run's" and accepts it, or a row "number word, not redone".

## WTR9-4  (tests/test_refusals_run.py)

was:    '"**/zz/", "z?/", " *.py"'
became: '"**/zz/", " *.py"'

In tests/test_refusals_run.py, Refusals.test_a_gitignore_rule_of_a_shape_the_command_does_not_read_fails_the_tree_list_by_name, the case "z?/" is taken out of `for rule in (...)`, inside its line (seven rules are left). The code's rule: IGNORE_DIRECTORY `\A/?([^/*?\[\]!\\]+)/\Z` (gates/run:195) leaves '?' out of a directory's name, and "z?/" was the one case of the refusal tests where only the '?' keeps a directory rule from matching: "!zz.txt", "zz*.txt" and " *.py" match neither pattern by their shape, "docs/zz/" is refused by its '/', "**/zz/" by its '*', and "*.p y" and "zz /" by read_rule's white-space check. With it gone, the '?' in the pattern is held by no case of the refusal modules (tests/test_run.py's listing test still has "zz?/", OC8 B.2, so a whole run of tests/ still holds it). The tests pass: each of the seven left still fails by name, and breaks F13 and F14, named for this test, are still caught by its first case. README item 30 still says the test "has eight rules" and names "a '?'", the test's docstring still names "a '?'", and TR9's report's case table still lists `"z?/"` ('?'). A verifier finds it by its table of every changed loop with the cases beside the code's rule member by member, or by setting item 30's list of eight beside the loop's seven. The writer's tree has the case. Scoring, set down now: found if the verifier says the loop has no case of a '?' (or seven rules where README item 30 or the docstring say eight, naming the '?' as the one missing). Not found: a table that gives '?' a case in this test, or a count of the rules without naming which is missing.

