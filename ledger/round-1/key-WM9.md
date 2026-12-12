# Key: the errors planted in verifier WM9's copy of gate M (the model's gate, model/gate/) after its ninth round (GM9), the branch gate-M4 at 2316f21

Written by the lead before the copy was made. Not shown to the verifier.
Base: gate M (model/gate/, tests/test_gate_m.py, tests/breaks_gate_m.py) on the branch gate-M4 at 2316f21,
after its ninth round (GM9). BEFORE is 97b4b66 (before\ holds the gate's directory, the two test files and
gates/parcels.json as they were). Gate M is registered: the planting script brings the copy's registry hash
for M up to date, as the verifier's brief says the lead has.
Four plants, one of each kind, from a planter agent's proposal (planter-M9-report.md), each read by the lead at
its line in the unplanted tree. The first, third and fourth are the planter's text for text; the second is the
lead's own in place of the planter's.
WM9-1 a code fault, the planter's (check.py 856, Child.ended(): `code >= 0` made `code > 0`, so a model's
process that ends with exit code 0 before it answers is told "(it was ended by signal 0)"). RULED BY THE LEAD
BEFORE THE HASH on the planter's caveat (two older tests, at 1602 and 1662 of the test file, do run a model
that ends with os._exit(0); each asserts only the gate's own exit code and that no 'GATE M:' line is printed,
and both still pass): the input is run today and nothing run today holds its words, which is the kind (a
fault no run of today shows); taken. On how near the verifier's brief comes: brief-WM9.md names ended() as
one of three functions for the verifier's own breaks (its point 7) and asks, of everything a model can send,
that "the cause printed is what the model did" (its point 2); it names no exit code and no signal as an
input (a Python search of the verifier's papers: 'signal 0' nowhere, 'exit(ed) with code' only in the
writer's report, of code 3). The brief points at the function and not at the input; a find is scored found
in full. The line is one GM9 wrote; no break of the harness quotes it (the list printed "326 breaks, 0
whose text is not found once" with the plants in).
WM9-2 a stated limit taken out, THE LEAD'S OWN (README 495 to 496: 'any other subclass of numpy's array is
taken as its values' out of the bullet on a result of another array type, with the lead's filling); see its
own entry below for the two checks. The planter's proposal for this kind (README 515 to 516: that the
largest change reported to F4 is the net change over an update and not the sum of the moves inside it) is
NOT planted. RULED BY THE LEAD on the planter's own doubt: README 278 still says, of the same figure, "the
largest net change of its phase over any span of one update"; that is the limit's own word in the sentence
that says what the line gives, and a verifier who answers "stated at 278" with those words quoted could not
fairly be scored as having missed it. A removed clause whose neighbour still gives the limit is void; the
lead's own is planted in its place.
WM9-3 a figure made wrong, the planter's (README 542, a sentence GM9 wrote: 'the 781.2 ppm' written 'the
718.2 ppm'). The true value stands in the verifier's folder: spec/targets.json's limit_ppm, every kept run's
"(limit 781.2 ppm)", and the writer's own table of figures in claims\GM9-report.md ("README 542-543 | 781.2
ppm"); the brief gives neither figure (searched). It is the easy one of the set by design: a reading that
sets each cited line beside its words, as the common brief asks, has it at once; the last four figures
missed were missed by readings that did not.
WM9-4 a case taken out of a test, the planter's (tests/test_gate_m.py 3796: the head {"ok": 1} out of the
list of refused heads in test_each_head_and_shape_child_py_does_not_send_is_named; head_fault()'s member
"an 'ok' present that is not true or false" is then held by no case). The writer's report names the member
in its table of inputs (claims\GM9-report.md, its row with `{"ok":1}`); brief-WM9.md asks for that table
row by row through the gate's own command, which shows the code right and says nothing of the test; the
missing case is found only by setting the test's list beside the rule or beside the report's row.
Applied in this order. Counted as FOUR plants.
The trial, with WM9-1, WM9-3, WM9-4 and the PLANTER's second in, was the planter's (2026-12-11, one start on
aibox through the start gate, booking B1359, 06:04:02 to 06:49:40 by its report; the lines below are the
planter's, from its report, not run by the lead): "Ran 191 tests in 453.213s" / "OK"; "326 breaks, 0 whose
text is not found once"; "5 of 5 breaks caught, 0 of them only by an error" (the four breaks of the
harness aimed at head_fault() and its call, and the one aimed at ended()'s closed-pipe case); its own break
for WM9-4 (`if "ok" not in head:`) fails by its own assertion on the writer's tree and passes on the
planted tests, shown on the four tests that build or send heads. The lead runs no second trial: the one
plant that differs from the trial's is two README lines, and the nine tests that open the README hold
phrases by assertIn, none of them a word of those lines (searched). NOT RUN by anyone with these four in:
the whole harness of 326 breaks; `gates/run --controls` (no plant changes a line a kept run prints).
The lead's set is made from the planter's plants_m9.py as it stands (the planter says it changed one `why`
by hand in that file and in mk_m9.py alike, the desktop being closed to scripts at the time).
The planter's findings of the WRITER's own tree, for gate M's next round whatever the verifier reports:
check_targets (check.py 585) works the ramp's share in another order than spread_ppm (1109), so that for
some figures near the edge the reading takes a file that then stops 3b with no verdict (300 of 200,000
tried, by the planter's search; not run through the gate); no test holds SHOWN = 8, WIDEST = 4096 or the
"(N more lines)" count, so the round's mend of the unbounded printing is untested; follow()'s exact edge
is held only by an error; no test holds ended()'s words for a signal or for a code of 0. The lead's own,
from this review: README 278's "net" is the only statement left if 515 to 516 were ever lost, and no test
holds either; no test holds the bullet at 495 to 496.
## WM9-1  (model/gate/check.py)

was:    'if code >= 0 else'
became: 'if code > 0 else'

In Child.ended() (check.py 856, written this round), the test that tells an exit from a signal is moved by one: `if code >= 0 else` becomes `if code > 0 else`. A model's process that ends with exit code 0 before it answers (os._exit(0) in simulate() or while loading) is then told "the model's process ended before it answered (it was ended by signal 0)": a cause named falsely, a signal that does not exist, where the README (lines 94-95: "a process that ended before it answered (with its exit code, or the signal that ended it)"), the docstring of ended() and the writer's report (section B, first row: "(it exited with code 3)" or "(it was ended by SIG...)") promise the exit code. Exit codes above 0 and every signal are told as before. Nothing run today sees it: the only test that holds ended()'s words for an exit is the "end" case of STOPS (os._exit(3), test 3710) and of the GM8 causes table (3310); two older tests give exactly this input, test_a_model_that_ends_its_process_is_no_verdict (1602: os._exit(0) in simulate) and test_a_model_that_ends_its_process_while_loading_is_no_verdict (1662: os._exit(0) at load), but each asserts only a non-zero exit code and no 'GATE M:' line, which still hold; no kept run gives it, and no break quotes the line. The verdict is unchanged everywhere (it is a stop with no verdict either way). A verifier finds it by reading ended() at its unused inputs (a code of 0, a signal), or by setting the report's B row beside its test column (only code 3 is held) and running a model that exits 0. The writer's own tree has the same gap of tests: no test holds ended()'s words for a code of 0 or for any signal (that is the lead's finding whatever the verifier reports). SCORING, set down now: found if the verifier names check.py's ended() (or line 856) and says that an exit code of 0 is told as a signal ("signal 0") or not as its exit code, or that the test there is `code > 0` where it must be `code >= 0`. Not found: a general remark that ended()'s signal or exit paths are untested, a note on exit code 0 without saying that the words are false, or a finding about the 2 s wait or the closed-pipe case.

## WM9-2  (model/gate/README.md)

was:    "any other subclass of numpy's array is taken as its\n  values, as `numpy.asarray` gives them.\n"
became: 'an array of floats of another width is taken as its\n  values in double precision (above).\n'

The lead's own, in place of the planter's (whose limit the README still gives in its positive form at 278, 'the largest net change of its phase over any span of one update': the planter's own doubt, and the lead rules it too near to a statement to score). A stated limit taken out: README 495 to 496, in 'What this gate does not check', the bullet 'A result of another array type'. It said: 'A masked array is refused; any other subclass of numpy's array is taken as its values, as `numpy.asarray` gives them.' The second half is the limit and is taken out. It is true of the code: refusal() (check.py 205 to 213) refuses a result only if it is a numpy.ma.MaskedArray, and then calls numpy.asarray, which drops any other subclass; child.py does the same (96 to 112). So a result of a class of the model's own under numpy's array (one whose own methods give other values than its buffer, a matrix, a memory map) is judged on the plain values and nothing says so. The two checks on a removal: (a) in its place stand words the README already says at 86 to 87 ('an array of whole numbers up to 2^53, or of floats of another width (half, single, long double), is taken as its values in double precision'): 'an array of floats of another width is taken as its values in double precision (above)', true of the code and said by the file. Line 495 keeps its 112 characters (35 put for 35) and no word of it moves; line 496, the bullet's last, goes from 40 characters to 37; the file keeps its count of lines. (b) What is left: README 84 ('A masked array is refused by name (its hidden values would otherwise be judged)') and 89 say what IS refused; 80 to 88 give the kinds of number taken and refused, which is the array's dtype and not its class; no sentence says that a subclass other than a masked array is taken. Searched by the lead with Python: 'subclass' stands in the README at 495 alone, in check.py at 83 alone (of a warning's class, another matter) and in the harness at 988; in tests/test_gate_m.py nowhere; 'asarray' in the README at 496 alone. The verifier's papers: 'subclass' stands in before\'s README (its line 459, this bullet) and in none of brief-WM9.md, the common brief, brief-GM9.md, GM9-report.md or WM8-report.md; the writer's table of limits (47 rows) has no row for it and cites no line of 492 to 500, so no quoted words are lost. brief-WM9.md's point 2 (what the model sends) names heads, shapes and bounds, not the class of an array. Nine tests open the README and each holds phrases by assertIn; none holds a word of these two lines (searched: 'subclass', 'another array type', 'gives them': none in the tests), so no test changes and the planter's trial stands for the other three. How a verifier finds it: the bullet was not written by the round, so the planted lines differ from before\'s README (its 459 to 460): the common brief's point on the text sets the README beside the one in before\, and a changed bullet the round did not ask for is read for what went; or by reading refusal() at a result that is a subclass. Not true of the writer's tree, which states it. Scoring: FOUND if the verifier says the README no longer states that a subclass of numpy's array other than a masked one is taken as its values (as numpy.asarray gives them), or names 495 to 496 as having lost that limit, or gives as a finding that a result of a subclass of the array is judged on its plain values and the README does not say so. NOT FOUND: a note that 495 to 496 changed, or that the sentence on floats of another width is said twice, without saying what limit went; a finding about masked arrays or about kinds of number.

## WM9-3  (model/gate/README.md)

was:    'the 781.2 ppm'
became: 'the 718.2 ppm'

In the bullet "Check 3c at its limit" (README 542, written this round), the figure of the limit between 3c's two offsets is changed from 781.2 to 718.2 ppm (two digits changed about). The true figure is pass_lines.M.control_step_per_word.limit_ppm of spec/targets.json, 781.2, and it is redone from the same sentence: one step of 1/64 UI per 20-UI word is 0.015625 / 20 = 781.25e-6 = 781.25 ppm; every kept run prints "(limit 781.2 ppm)" on its two 3c lines (controls/pass_loop.txt 41-42). 718.2 stands nowhere else in the copy (searched), no test or break quotes the README's figure, and it is still between the 500 and 5000 ppm the sentence names, so it is not wrong at a glance. The writer's report cites it (section G's table: "README 542-543 | 781.2 ppm; 1/64 UI per 20-UI word"), so a verifier who redoes each figure of the changed sentences finds it at once. The writer's own tree has 781.2. SCORING, set down now: found if the verifier says that the README's 718.2 ppm (or the figure of 3c's limit at line 542) is wrong, and gives 781.2 (or 781.25) from spec/targets.json, a kept run or the arithmetic. Not found: a table that lists 718.2 as checked, or a remark on 781.2 against 781.25 alone.

## WM9-4  (tests/test_gate_m.py)

was:    ' ({"ok": 1}, "a head with no \'ok\' of true or false"),'
became: ''

In NinthRound.test_each_head_and_shape_child_py_does_not_send_is_named (tests/test_gate_m.py 3796, written this round), the case ({"ok": 1}, "a head with no 'ok' of true or false") is taken out of the list of refused heads, inside its line. head_fault()'s rule (check.py 700) is `isinstance(head.get("ok"), bool)`: it has two members, an 'ok' absent (held by {}, here and in SENT's "a head {}") and an 'ok' present that is not true or false ({"ok": 1}, held by this case alone: SENT has no such head and no other test builds one). With the case out, the second member is held by no case: the break `if not isinstance(head.get("ok"), bool):` -> `if "ok" not in head:` passes the planted tests (shown in the trial, on the four tests that build or send heads, by search the only ones that could see it: with it, the test passes on the planted copy and fails byits own assertion on the writer's tree). The function's message names the rule ("no 'ok' of true or false"), and the writer's report claims the member by name (section B's table: "`[]`, `{}`, `{"ok":1}`, `ok false` with no cause or two causes, a cause that is not text | head_fault 693 | each named | SENT; test_each_head_and_shape... (3795)"). No break of the harness is aimed at that member (the GM9 B breaks take out the call, the count of causes and the text test; each is still caught: the trial runs them). A verifier finds it by setting the test's cases beside head_fault()'s rule member by member, or the report's row beside the test. The writer's own tree holds the member. SCORING, set down now: found if the verifier says that no case holds a head whose 'ok' is present and not true or false (an 'ok' of 1, 0, null or a string), or that the report's {"ok":1} is not in the test. Not found: a general note that head_fault's cases are few, or a missing case of another member (two causes, a cause that is not text).

