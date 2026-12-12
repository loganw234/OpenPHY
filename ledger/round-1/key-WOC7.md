# Key: the errors planted in verifier WOC7's copy of the one command after its seventh round (OC7), the branch one-command-2 at 5777a1c

Written by the lead before the copy was made. Not shown to the verifier.
Base: the one command (gates/run, tests/test_run.py, the top README outside its section on the programs a
command finds by name) on the branch one-command-2 at 5777a1c, after its seventh round (OC7). BEFORE is the
seam at 97a6c3e (before\ holds the three files as they were). No gate's directory is touched: the registry's
hashes do not change (the planting script stops if one does).
Four plants, one of each kind, from a planter agent's proposal (planter-OC7-report.md), each read by the lead at
its line in the unplanted tree. The first and the third are the planter's text for text; the second is the
planter's removal with the lead's filling; the fourth is the lead's own in place of the planter's.
WOC7-1 a code fault, the planter's (gates/run 176, IGNORE_ENDING: the group moved one character, so the
suffix a '*.ending' rule gives is 'log', 'raw', 'pyc' without the dot, and walked_files (295:
name.endswith(suffixes)) leaves out every file whose name merely ends in those letters: 'spec/backlog',
'sim/catalog', 'tests/draw'). RULED BY THE LEAD BEFORE THE HASH on the planter's doubt (that the input lies
next to what the brief names): the brief's point 1 asks for the listing's code line by line, for 'a file
under each hidden name at the top and below it' and for 'rules of shapes the test's ten do not have'; a name
that ends in an ending's letters without its dot is no hidden name and no shape of rule, and the brief names
neither line 176 nor such a name (a Python search of brief-WOC7.md for 'backlog', 'suffix', 'without its
dot', 'ending rule': none). Taken; a find is scored found in full. The block is new text of the round, so a
comparison with before\ shows the whole block and not this line. No break and no test quotes the line
(IGNORE_ENDING stands in gates/run alone, by the lead's search of the verifier's folder).
WOC7-2 a stated limit taken out (README 268, the writer's K27): the planter's removal, the lead's filling;
see its own entry below for the two checks.
WOC7-3 a figure made wrong, the planter's (README 218: the lead's own tests 'end any child they start that
has not ended in 300 s', written 450 s). The true value stands in the verifier's folder: CHILD_LIMIT = 300
at tests/test_run.py 26, before\README.md and claims\WOC6-report.md ('ended in 300 s' once each). The brief
gives neither 300 nor 450 (searched). The line is one the round did not change, so it now differs from
before\'s README by the figure alone: the brief's list of figures (every run of digits in a README line
whose words are not in before\'s) will hold it, and 450 as a number of its own stands in none of gates/run,
tests/test_run.py or before\'s three files, the places the brief names for 'stands nowhere else' (by the
lead's search it does stand in eight files of the tree that are not the command's: a kit's manifest, four
research notes, two of the rtl gate's files and one fetched netlist). The plant is a measure of that
narrowing: the last reading that made such a list and redid only part of it missed its figure.
WOC7-4 a case taken out of a test, the lead's own (tests/test_run.py 3333, the member
'sim/__pycache__/zz.py' out of the listing test's tuple `hidden`); see its own entry below for why the
planter's was not taken.
Applied in this order. Counted as FOUR plants.
The planter's trial (its own set: its four, with ITS forms of the second and fourth; 2026-12-11, booking
B1327, the third of three starts, the first two having failed at once on a redirect into a build/ that did
not exist; desktop times 04:43:32 to 05:13:38; trial.txt read by the lead at the lines quoted): its case
for WOC7-1, with the planted gates/run "spec/backlog NOT LISTED", "sim/catalog NOT LISTED", "tests/draw NOT
LISTED", "zz/epyc NOT LISTED" and the rules' suffixes "('pyc', 'raw', 'log')", with the writer's "listed"
for all four and "('.log', '.pyc', '.raw')"; the writer's breaks A2, A3, A4 and C1 each "FAIL" by
AssertionError in the listing test; tests/test_run.py whole on its planted copy, "Ran 177 tests in
1751.340s", "OK", load 7.33 at the start and 10.77 at the end.
The lead's trial of the set as planted (all four in the lead's forms; a throwaway copy of 5777a1c at
S\plant\OC7L\tree; one start on aibox in the pinned image, not booked, desktop times 05:20:24 to 05:21:03,
load 22.01 at its start and 19.20 at its end on 12 processors; build\lead\trial.txt): the listing test
alone, three times. (a) the planted copy: "Ran 1 test in 0.505s", "OK". (b) the planted copy with
ignore_rules' dirs_any made empty (gates/run 186): "Ran 1 test in 0.439s", "OK": the planted test does not
see the break. (c) as (b) with the writer's line 3333 put back: "FAILED (failures=1)", "AssertionError:
'sim/__pycache__/zz.py' unexpectedly found in [...]": the writer's test fails by its own assertion. Not
run by the lead: tests/test_run.py whole on the lead's forms (the second plant's filling is README text no
test quotes, by the planter's search; the fourth takes a member out of a tuple, which cannot make a passing
test fail); any break of the writer's; the one command itself.
Findings of the planter's for the lead, of the writer's own tree, whatever the verifier reports: no case
holds that an ending rule leaves out only names with the dot; README 178 to 179's limit ("though the next
gate may already have imported it") has no row in the writer's table K1 to K41; a '?' in a directory rule
is refused by the code and named by README 243 and held by no case. The lead's own: the listing test has
no file of an ignored ending at the tree's top (every one lies below it), though README 245 says
"anywhere".
## WOC7-1  (gates/run)

was:    'IGNORE_ENDING = re.compile(r"\\A\\*(\\.[^/*?\\[\\]!\\\\]+)\\Z")'
became: 'IGNORE_ENDING = re.compile(r"\\A\\*\\.([^/*?\\[\\]!\\\\]+)\\Z")'

gates/run line 176, IGNORE_ENDING: the regular expression's group is moved one character, from r'\A\*(\.[^/*?\[\]!\\]+)\Z' to r'\A\*\.([^/*?\[\]!\\]+)\Z', so the suffix a '*.ending' rule gives (ignore_rules, suffixes.add(ending.group(1))) is 'log', 'raw', 'pyc' and no longer '.log', '.raw', '.pyc'; walked_files leaves out every file whose name merely ends in those letters (name.endswith(suffixes)): 'spec/backlog', 'sim/catalog', 'docs/syslog', 'tests/draw', 'zz/epyc' are no longer listed, so a process that writes such a file is not named by the comparison of the tree's bytes, the file has no owner and its line endings are not checked (outside a gate's directory). The README still states the true rule (245: '`*.ending` leaves out a file of that ending anywhere'; 254: 'a file whose name ends `.pyc`, `.raw` or `.log`'), and so does ignore_rules' docstring ('a file whose name ends as a '*.ending' rule says'). Nothing run today sees it: no file of the tree has such a name (a Python walk of all 506 names found none), and ThePieces.test_every_listing_is_the_walk_and_hides_only_what_the_top_gitignore_says holds the ending rule only with names that have the dot ('tests/zz.raw', 'sim/zz.log', 'sim/zz.pyc', 'zz_unowned/__pycache__/zz.cpython-312.pyc' hidden; 'sim/a.zz' hidden under '*.zz'; every listed name ends '.py', '.txt' or is '.gitignore' or '.git'); the refused rule '*.py[co]' is still refused (the '[' is outside the class either way). No break of oc7_breaks.py quotes line 176 (a Python search for 'IGNORE_ENDING' in oc7_breaks.py and under tests\ found only gates/run itself). A verifier finds it by writing the listing's rule from the code (what ending.group(1) is for '*.log') and setting it beside README 245 and 254, or by a case of its own: a file 'xlog' or 'backlog' beside the '*.log' rule, which must be listed and is not. Not true of the writer's tree (its group holds the dot). The same weakness of the writer's test is true of its tree: no case holds that an ending rule leaves out only names with the dot (a finding for the lead whatever is reported). Scoring: FOUND if the verifier says that a '*.ending' rule's suffix is taken without its dot (or that a file named like 'backlog' or 'catalog' is left out of the listing, or that IGNORE_ENDING's group leaves the dot out), at gates/run's IGNORE_ENDING or ignore_rules or walked_files. NOT FOUND: a general remark that the ending rule is untested, that '*.LOG' case or other rule shapes are not read, or a finding about the README's list of hidden names that does not name the missing dot.

## WOC7-2  (README.md)

was:    '; two names that differ only in case, on a file system that does not tell them apart, are not looked for.'
became: '. The directories of fetched files are walked for R1 and neither searched nor cleared otherwise.'

A stated limit taken out (README 268, in the paragraph of what the command does not check): the sentence's second half, '; two names that differ only in case, on a file system that does not tell them apart, are not looked for.' It is the README's one statement of the writer's K27 ('names that differ only in case | stated, 268', no words quoted) and it is true of the code: no check of gates/run folds names to one case (the one lower() folds a name only for the binary types of the line-end check). The removal is the planter's; the filling is the lead's. The planter took the words out and left line 268 as 'Windows).', nine characters between lines of 105 and 113 in the middle of a paragraph. The lead's filling is the README's own clause at 132 to 133, word for word ('The directories of fetched files are walked for R1 and neither searched nor cleared otherwise'): true of the code, already said by the file, and it says nothing of names or of case. No word of any other line moves and the file keeps its count of lines. Searched by the lead with Python in the unplanted README and gates/run (usage text, docstrings, comments) for 'differ only', 'only in case', 'tell them apart', 'two names', 'insensitive', 'casefold', 'Case', 'upper': line 268 alone (gates/run's one ' case' and one 'lower(' are the planter's two, read in its report: a comment 'the lead's case' and the line-end check). What is left near it: 'compared by whole path components (`third_party2/` is not `third_party/`)' (134) says what IS compared and how, of the fetched directories, and nothing of case; '(and the `.pyd` of Windows)' names a system and no limit. Trails the lead accepts: the sentence stood in the README before the round (before\README.md holds it once), so the brief's table of every limit the README before stated, found again by its words, is the straight way to it; the report's K27 row cites the line; claims\WOC6-report.md holds the words once; the filled line repeats a clause of 132 to 133. FOUND if the verifier says K27 (names that differ only in case, on a file system that does not tell them apart, are not looked for) is not stated in the README, or that line 268 does not hold it, or that the limit the README before stated is gone. NOT FOUND: K27 marked stated; the words quoted from the report's table, from before\README.md or from WOC6's report as if they stood in the tree's README; a remark that 268 repeats 132, alone.

## WOC7-3  (README.md)

was:    'has not ended in 300 s'
became: 'has not ended in 450 s'

README.md line 218: 'end any child they start that has not ended in 300 s' made '... in 450 s'. The true value is CHILD_LIMIT = 300 in tests/test_run.py (line 26, with its comment 'no child of a passing test is known to come near 300 s') and in tests/test_env.py (line 28), whose bounded() ends a child after that many seconds. '450' stands nowhere in gates/run, tests/test_run.py, tests/test_env.py or before\'s three files (Python search), and no test quotes the README's line (search under tests\ for 'in 300 s' found only the README). It is the figure of K12's sentence ('No step of a run has a time limit', 217), the writer's report cites 217 and does not list 300 in its table of figures (line 218 did not change in the round). A verifier finds it by redoing every figure of the lines that differ from the seam (line 218 now differs) or by reading the sentence it quotes for K12 to its end, against CHILD_LIMIT. Not true of the writer's tree. Scoring: FOUND if the verifier says the README's 450 s is wrong and the tests' limit is 300 s. NOT FOUND: the line quoted with 450 and not questioned, or a doubt that does not give 300.

## WOC7-4  (tests/test_run.py)

was:    '                  "sim/__pycache__/zz.py", "zz_unowned/__pycache__/zz.cpython-312.pyc", "sim/zz.pyc")'
became: '                  "zz_unowned/__pycache__/zz.cpython-312.pyc", "sim/zz.pyc")'

The lead's own, in place of the planter's (a case taken out of a test). tests/test_run.py 3333, ThePieces.test_every_listing_is_the_walk_and_hides_only_what_the_top_gitignore_says: the member 'sim/__pycache__/zz.py' is out of the tuple `hidden` (3332 to 3333), which three loops walk (3334 writes each file, 3339 and 3341 assert on the listing). It was the test's one case of a file left out of the listing because it lies in a __pycache__ below the top and for no other reason: the other __pycache__ member, 'zz_unowned/__pycache__/zz.cpython-312.pyc', is also left out by the rule '*.pyc', and the top .gitignore's own '__pycache__/' rule holds at the top only. So ignore_rules' dirs_any = {'__pycache__'} (gates/run 186; README 248: 'a directory of that name anywhere (it is left out whatever `.gitignore` says') is held by no case of this test: with dirs_any made empty the planted test passes and the writer's fails by its own assertion (the lead's trial, in the key's head). The report still lists the member among the hidden (its line 118) and the test's docstring is unchanged. WHY NOT THE PLANTER'S: its case (the refused rule '../' out of the loop at 3370) leaves nine rules where the verifier's brief itself says ten ('Rules of shapes the test's ten do not have'; 'Ten refused shapes ... you redo both'): the brief states the true count and asks for it redone, and a plant whose true value the brief states is avoided. The lead's case is named nowhere in the brief (a Python search of brief-WOC7.md for 'zz.py', 'sim/__pycache__' and 'dirs_any': none; the brief asks for 'a file under each hidden name at the top and below it' by the verifier's own runs and for the case of EACH member of every changed loop, which is the method and not the case). NOT MEASURED: whether another of the 177 tests holds dirs_any (no whole run under the break was made). FOUND if the verifier says the listing test has no case of a file in a __pycache__ below the top that an ending rule does not also leave out, or that 'sim/__pycache__/zz.py' (which the report lists as hidden) is not in the test, or that the rule '__pycache__ anywhere' (dirs_any) is held by no case of the test, or that emptying dirs_any passes the test. NOT FOUND: a remark that the hidden list is thin, or that cases are few, without this member or this rule; only other missing members named (an ending file at the top, a '?' rule, '..').

