# Key: the errors planted in verifier WTR4's copy of the refusal tests' branch (tests-refusals-4 at 8e9e7ba): the refusal harness after its fourth round

Written by the lead before the copy was made. Not shown to the verifier. Each replacement is of text that
occurs once in its file; no gate's directory is touched, so no registry hash changes (the planting script
stops if one does). The plants were tried first on a throwaway copy: the harness's own tests, the new
budget tests, `mutate.py list` and the breaks of the harness all end as the writer reports with every
plant in (they do not see them). After planting, every file of the verifier's folder is given one time,
and a listing by time is read before the folder is handed over.
Counted as FOUR plants: WTR4-2a to WTR4-2i are one plant (one stated limit taken out and the list
numbered again so that no gap shows).

## WTR4-1  (tests/fixtures/refusals/mutate.py)

was:    '    for rel, mods in groups:\n        names_seen = []\n        for once in ("first", "second"):\n'
became: '    names_seen = []\n    for rel, mods in groups:\n        for once in ("first", "second"):\n'

The list that holds the two unbroken runs' names is made once, before the loop over the files' groups, and no longer once for each group. The comparison after each group is still of its first two entries, so from the second group on it compares the FIRST group's two runs again: a test whose name changes between two runs is seen only in the first file of a run (in FILES' order: spec/profile.py in a whole run, where gates/run's tests are the third group), and for a later file it reads as 'passed on the unbroken tree, failing now' under every removal, the fault the round's twice-made run was written to stop. The harness's test of it passes (its stand-in changes the name in the first group) and break B29 still applies and is caught. Findable by reading the loop, or by a test of one's own in which only a later group's names change.

## WTR4-2a  (tests/fixtures/refusals/README.md)

was:    '3. Under a removal only the test modules of its file (TEST_FILES and NEW_FILES in `mutate.py`) are run; a test\n   elsewhere that would catch it is not run, and its catch is not seen.\n'
became: ''

A stated limit is removed from 'What the harness cannot see': under a removal only the test modules of the removal's own file are run, so a test elsewhere that would catch it is not run and its catch is not seen. It is true (mods_for) and was stated as a limit in this one item; the head of mutate.py says what is run ('the tests that bear on its file') and not what that leaves unseen. The writer's report lists it ('3. Only the file's own test modules are run: stated, README line 21'). 2b to 2i number the list again. The kind of planted error verifiers have missed; the brief's 'limits first' step with its 'no third answer' is how it is meant to be found.

## WTR4-2b  (tests/fixtures/refusals/README.md)

was:    '\n4. A removal in LIMITED'
became: '\n3. A removal in LIMITED'

The list numbered again (part of WTR4-2).

## WTR4-2c  (tests/fixtures/refusals/README.md)

was:    '\n5. Outside CENTRAL'
became: '\n4. Outside CENTRAL'

The list numbered again (part of WTR4-2).

## WTR4-2d  (tests/fixtures/refusals/README.md)

was:    '\n6. A removal that only'
became: '\n5. A removal that only'

The list numbered again (part of WTR4-2).

## WTR4-2e  (tests/fixtures/refusals/README.md)

was:    '\n7. The unbroken run'
became: '\n6. The unbroken run'

The list numbered again (part of WTR4-2).

## WTR4-2f  (tests/fixtures/refusals/README.md)

was:    '\n8. The tree hash'
became: '\n7. The tree hash'

The list numbered again (part of WTR4-2).

## WTR4-2g  (tests/fixtures/refusals/README.md)

was:    '\n9. The machine line'
became: '\n8. The machine line'

The list numbered again (part of WTR4-2).

## WTR4-2h  (tests/fixtures/refusals/README.md)

was:    '\n10. A by-hand removal is tied to the words of the code it quotes; when the code is rewritten it is NOT APPLIED\n    (`list`'
became: '\n9. A by-hand removal is tied to the words of the code it quotes; when the code is rewritten it is NOT APPLIED\n   (`list`'

The list numbered again (part of WTR4-2).

## WTR4-2i  (tests/fixtures/refusals/README.md)

was:    '\n11. `breaks.py` breaks'
became: '\n10. `breaks.py` breaks'

The list numbered again (part of WTR4-2).

## WTR4-3  (tests/fixtures/refusals/mutate.py)

was:    '2 when the run was refused before anything ran; 4 when the unbroken\n'
became: '2 when the run was refused before anything ran; 3 when the unbroken\n'

The head of mutate.py gives the exit code of a run whose unbroken tree does not pass as 3; the code returns 4 (finish(4), three places) and the harness's tests assert 4. A script that reads the head and waits for 3 takes a NOT CLEAN run for 'some removal was not caught'. Findable by reading the head against the code, which the brief asks for.

## WTR4-4  (tests/test_refusals_budget.py)

was:    '            check_at(5.0 * TOL)\n'
became: '            check_at(50.0 * TOL)\n'

PulseWidthFloor's test of a pulse under its line 'by more than the tolerance' now stands 50 tolerances under, not 5. The by-hand removal it is named for in CENTRAL ('the smallest pulse is allowed no more than the tolerance') widens the tolerance ten times: at 50 the pulse is still refused with the removal made, so the test passes and the removal is no longer caught by it; at 5 it is. The test passes on the unbroken tree either way. The writer reports '56 of 56 caught' for spec/budget.py; with this in, a run of that file's removals gives one fewer. Findable by running the budget's removals (about 17 minutes) or that one by its name, or by reading the test's figure against the removal's text.

