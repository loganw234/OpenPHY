# Key: the errors planted in verifier WX9's copy of gate X (the calibration gate) after its ninth round (GX9), the branch gate-X4 at 52a5948

Written by the lead before the copy was made. Not shown to the verifier.
Base: gate X (the calibration gate, calib/gate/) on the branch gate-X4 at 52a5948, after its ninth round (GX9).
BEFORE is a271098. The gate is registered: the copy's registry carries the planted gate's hash (set by
plant_w2.py), so that gates/run runs the copy; the hash is in no file the verifier is given but the registry.
Four plants, one of each kind, from a planter agent's proposal (planter-X9-report.md), each read by the lead at
its line in the unplanted tree:
WX9-1 a code fault, the lead's own (check.py 1569, find_programs: realpath where abspath stood).
WX9-2 a stated limit taken out, the planter's limit in the lead's form (README 609 to 611: the gate's own
children are not ended by the handler; words the README says at 600 to 602 stand in its place).
WX9-3 a figure made wrong, the planter's, text for text (README 362, the round's new sentence of ranges in
words: '10 to 10^7 lines' written 10^6; the true figure is NUMBER_KEYS' netlist_max_lines (int, 10, 10 ** 7)
in check.py and README 375's row, both in the verifier's tree; the brief does not give it; no test quotes the
line; the writer's Figures table has no row for it).
WX9-4 a case taken out of a test, the planter's, text for text (tests/test_gate.py 3027,
Bounds9.test_the_pivot_on_both_sides: the case (5e11, True) taken out of the loop's tuple, so the series whose
pivot is about 2e-12 of the largest conductance, sound and to be solved, has no case; PIVOT_RELATIVE is then
held from below by 1e6 alone, and a bound of 1e-11 passes the test. The report's row for the test ('1e6
solved; 5e11 solved; 2e12 refused') and README 388 to 391 claim the case. The brief's point 4 asks for the
pivot probed on both sides in the code and its point 5 for every loop of the round's tests written out; it
does not name the case.) Scoring of WX9-3 and WX9-4 as the planter's report gives it.
Applied in this order. Counted as FOUR plants.
The planter's trial (its own set, 02:54:41 to 03:09:25): 217 tests OK; five breaks caught by a test's own
assertion; the passing control by its registry command, seed 25, equal to the kept run line for line.
The lead's trial of the set as planted (all four in; a throwaway copy of 52a5948; one start on aibox in the
pinned image, 03:19:44 to 03:43:15 by the desktop's clock; load 8.99 at its start and 12.16 at its end; files
under S\plant\X9L\tree\build): the suite, "Ran 217 tests in 135.866s", "OK", with
Bounds9.test_the_pivot_on_both_sides, Programs9.test_a_planted_program_first_on_path_stops_the_gate and
Programs9.test_writable_above_as_found_and_as_resolved each "ok"; the passing control by its registry command,
seed 25, its output through a pipe: "30 passed, 0 failed, 53 reported; in 98 s", "GATE X: PASSED", 91 lines
equal to controls/pass.txt under gates/run's steady() (R\cmp_steady.py); seven breaks by --only
(f9_pivot_1e100, f9_pivot_1e3, c9_found_not_checked, c9_not_stopped, c9_versions_by_name,
c9_resolved_half_dropped, c9_found_half_dropped): "7 of 7 caught by a test's own assertion; 0 only by an error
or a vanished test; 0 missed".
What a probe of WX9-1 sees (the lead's case, x9_lead_cases.py, in the same start, uid 1000): a link named
magic in a new directory this user can write, pointing at the image's magic (/foss/tools/magic/bin/magic, which
this user cannot write: writable_above of it is None). find_programs(search=that directory) gives no FAIL and
records PROGRAM_PATHS {'magic': '/foss/tools/magic/bin/magic'}; writable_above of the link itself names the
link's directory, which is what the writer's code would have printed as a FAIL. On the image's own PATH the
planted code records the three resolved paths (magic found at /foss/tools/bin/magic, recorded as
/foss/tools/magic/bin/magic), and the control's 91 lines do not change.
Findings of the planter's for the lead, of the writer's own tree, whatever the verifier reports: no test has
a case for the root in writable_above; no case of spice_value's underflow has a digit other than 1; no break
covers the pthread_sigmask lines or unblock_ending_signals. The lead's own: no test calls find_programs.

## WX9-1  (calib/gate/check.py)

was:    '        found = os.path.abspath(found)\n'
became: '        found = os.path.realpath(found)\n'

The lead's own, in place of the planter's (a code fault). check.py 1569, in find_programs: the path found on PATH is resolved through links (os.path.realpath) where the writer's code made it absolute (os.path.abspath). writable_above is then given the resolved path, so both of its starts are the resolved place: the place the program was FOUND on PATH (a link, and the directories above the link) is never asked, and PROGRAM_PATHS holds, and every later start uses, the resolved file and not the path found. A link named magic in a directory this user can write, pointing at a program this user cannot write, is taken with no FAIL, where the writer's code names the link. The README (125 to 132: 'The file and the directories above it are checked both as found on `PATH` and as resolved through links'; 'every start of the three is by the absolute path found'), find_programs' own docstring ('a directory above it as found or as resolved') and the report (C) state the true rule. No test sees it: no test calls find_programs (a Python search of test_gate.py: the word occurs nowhere); Programs9.test_writable_above_as_found_and_as_resolved calls writable_above itself with a link, and the planted-program test plants plain files in a directory with no link in its path. No break of the harness quotes the changed line (c9_found_not_checked quotes the line below it, c9_resolved_half_dropped and c9_found_half_dropped the loop's head in writable_above). The verifier's brief asks for find_programs, writable_above and program_path line by line and at links; it does not name this line or this case. Why the planter's was not taken: its fault (the climb stops before the root) is the input 'the root', which the brief's point 3 lists by name. Scoring, set down now: found if the verifier says that find_programs resolves the found path before it checks or stores it, so that the place found on PATH is not checked (the as-found half is lost in find_programs), or that the gate starts the resolved file and not the path found, against the README's or the docstring's words; or shows a link in a directory the user can write, to a program it cannot, taken with no FAIL. Not found: a remark that find_programs has no test of its own, with the line read as right; writable_above found right, alone; a finding about PATH's entries that does not say the place found is unchecked.

## WX9-2  (calib/gate/README.md)

was:    " The gate's own children (the version probes,\nthe field solve's FasterCap) are not in a flow's group and are not ended by the handler; they end when their own\nwork or limit ends."
became: " On the three it catches (SIGTERM, SIGHUP,\nSIGINT) the gate ends every group it has recorded, prints no verdict line and exits 128 plus the signal's number,\nas said above."

The lead's form of the planter's removal (a stated limit taken out). README 609 to 611: the sentence "The gate's own children (the version probes, the field solve's FasterCap) are not in a flow's group and are not ended by the handler; they end when their own work or limit ends." is gone. True of the code: on_ending_signal calls end_groups(), which ends only the recorded groups, and then os._exit; a version probe or the field solve's FasterCap runs on after a signal. In its place stand words the README already says at 600 to 602 and the code bears (ENDING is SIGTERM, SIGHUP, SIGINT; on_ending_signal ends the groups, prints no verdict and exits 128 plus the number): "On the three it catches (SIGTERM, SIGHUP, SIGINT) the gate ends every group it has recorded, prints no verdict line and exits 128 plus the signal's number, as said above." Why not the planter's form: it left lines 610 and 611 empty, three empty lines in a row where the README has nowhere two, a trace of the planting; the file must keep its count of lines because the writer's report cites lines below. No word of any other line moves. What is left about the children: README 100 to 101 says what they are ('the tool probes ... and FasterCap in the field solve, none of them Python'), 131 that they are started by the path found; neither says a signal leaves them running. A Python search of the unplanted README for 'not ended by the handler', 'work or limit', 'own children (' and 'not in a flow's group': once each, all in the removed sentence. The limit is new text of round 9 (the README before has no such words), so the comparison with before's README cannot show it gone. The writer's report claims it in prose and by line: 'README 608 states what cannot be closed: SIGKILL, any other signal that ends the gate, and the gate's own children.' (GX9-report.md, section A; line 46 of the verifier's copy), and its limits table has no row for it. So it is found by the brief's comparison (ii), every sentence of the writer's report that says what cannot be closed found in the README by its words, or by the verifier's own list from the code. Scoring, set down now: found if the verifier says the README does not state, or the report's claim is not borne by the README, that the gate's own children (the probes, FasterCap) are not ended on a signal (by the handler) and run on, or cannot be closed. Not found: the report's line 608 read as holding (SIGKILL and other signals quoted, the children not looked for); a remark that 609 to 611 repeat 600 to 602, alone; only the SIGKILL or setsid limits named; 'the children are started by path' quoted as the statement.

## WX9-3  (calib/gate/README.md)

was:    '10 to 10^7 lines, 3 to 5000 nodes)'
became: '10 to 10^6 lines, 3 to 5000 nodes)'

README line 362, in the sentence that gives, in words, the basis of the ranges of NUMBER_KEYS (355-363): 'the three netlist limits (1000 to 10^9 bytes, 10 to 10^7 lines, 3 to 5000 nodes)'. The lines' range is written 10 to 10^6; the true range is check.py NUMBER_KEYS 'netlist_max_lines': (int, 10, 10 ** 7), which the README's own table at line 375 ('20000 (10 to 10^7)'), authority.json's value and the check at numbers_of agree on. The change is one digit; a figure of 10^6 lines is as round and as plausible beside 20000 lines; it is not seen at a glance. No test quotes the README's words (tests read the README at 1494 and 2148 only, for the controls' table and for the counts over seeds); the test of the ranges (test_gate.py 2451, NumberRanges) quotes the code's, which is unchanged. It is not one of the report's 'Figures' table rows. How a verifier finds it: it is told to table every figure in the sentences the round changed, with its source, and the sentence is new in round 9 (the ranges' basis in words, D); NUMBER_KEYS is its source. Scoring: FOUND if the verifier says README 362 gives the lines range as 10 to 10^6 (or 'one of 10 to 10^7 and ten to a million disagree') where the code and the README's table give 10 to 10^7. NOT FOUND if it says only that the ranges' sentence is hard to check or 'rests on nothing measured' (which the README says itself), or finds it for the wrong figure of the sentence.

## WX9-4  (calib/gate/tests/test_gate.py)

was:    '        for r, solved in ((1e6, True), (5e11, True), (2e12, False)):\n'
became: '        for r, solved in ((1e6, True), (2e12, False)):\n'

tests/test_gate.py Bounds9.test_the_pivot_on_both_sides (loop at 3027): the case (5e11, True), a series of 1 and 5e11 ohm, which has a least pivot about 2e-12 of the largest conductance and must be SOLVED, is taken out of the loop's tuple inside its line (no line added or removed). What remains is (1e6, True), pivot 1e-6, and (2e12, False), pivot 5e-13, refused. PIVOT_RELATIVE = 1e-12 (strict.py) is then held from below only: a pivot bound raised to 1e-11 or 1e-10 (which refuses the network of 5e11, a sound one the README says is solved 'to within 1e-4') is caught by no case, since 1e6 has a pivot of 1e-6 and no other test is near the bound (test_gate.py 2553 uses 1e300 against 1e-300). The writer's report ('Tests added', Bounds9 table row: '1e6 solved; 5e11 solved; 2e12 refused') and README 388-391 (which cites this test for 'one of 1 and 5e11 ohm is solved to within 1e-4') now state a case the test no longer has; the branch 'if r > 1e9' of the test's own tolerance (1e-4) is no longer reached. The harness's breaks are still caught: f9_pivot_1e100 (bound 1e-100: 2e12 is then solved, caught by the 2e12 case), f9_pivot_1e3 (bound 1e-3: 1e6 is then refused, caught by the 1e6 case, by assertion as before), d_pivot_absolute (caught by 2e12). Their quoted texts are in strict.py and breaks.py, which this plant does not touch. No break of the harness raises the bound to 1e-11 (the break that would have caught the missing case; the writer's tree has the case, so it is the plant's gap, not the writer's). A verifier finds it by setting the table of cases beside the test: 5e11 is in the report's table and README 388-391 and not in the loop. Scoring: FOUND if the verifier says the test lacks the case at 5e11 (or 'the upper side of PIVOT_RELATIVE is held by no case', or that a bound of 1e-11 passes the tests). NOT FOUND if it says only that the pivot test is thin, or that cases are few, without the 5e11 case or the raised-bound gap.

