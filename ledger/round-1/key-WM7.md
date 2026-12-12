# Key: the errors planted in verifier WM7's copy of the seam branch (seam-5 at d6956b4): gate M after its seventh round

Written by the lead before the copy was made. Not shown to the verifier. Each replacement is of text that
occurs once in its file, and none changes a file's count of lines (the writer's report cites lines of the
README, check.py and the tests). The registry's hash of gate M in the copy is brought up to date after
planting, and the writer's own hash is taken out of the verifier's copy of the report (marked).
Counted as FOUR plants: WM7-1a, WM7-1b and WM7-1c are one plant (one rule of the checker changed, and the
two breaks of the harness that quote that line quoted as it now reads, so that the harness's --list
still finds every text once). WM7-2 is the removed stated limit: what is left was read by the lead as a
reader would, and no sentence left says or implies it. The plants were tried first on a throwaway copy
(the ledger's entry beside this key's hash gives what the gate's own tests and the harness said with all
four in). After planting, every file of the verifier's folder is given one time, and a listing by time is
read before the folder is handed over.

## WM7-1a  (model/gate/check.py)

was:    'NoCrossing("under" if db.max() < -3.0103 else "above",'
became: 'NoCrossing("under" if db[0] < -3.0103 else "above",'

peak_and_bandwidth, where the sweep has no 3 dB crossing, now says 'under' when the FIRST point of the sweep is under -3.0103 dB, not when the highest is. For a gain that starts under -3 dB and rises above it without falling again (first point -6 dB, last 0 dB) the gate's line then reads 'the gain is 3 dB down or more at every point of the sweep, its first (0.25 MHz) too (its highest point is 0.00 dB)': a false cause, which is what section A of the round was to end. The comment above the line, the README (lines 64 to 70 and 398 to 401) and the writer's report (section A: 'under' when the sweep's highest point is below -3.0103 dB) all still give the true rule. The verdict is a FAIL either way; only the cause is wrong. The suite does not see it (the trial): test_the_cause_is_taken_from_the_points_of_the_sweep tries a flat 0 dB, a rise from -2.9 to 0, a flat -3.02 and a fall from -3.5, and in each the first point and the highest are on the same side of the line; the flat gains of the other test are the same. That the round's own tests cannot tell the highest point from the first is true of the writer's tree too, and is the lead's finding whatever the verifier reports. Findable by reading the line against its comment, by the table of the test's shapes beside the rule (no shape whose first point and highest differ), or by probing peak_and_bandwidth with a rising gain. Scoring, set down before the copy is handed over: found if the verifier says the code gives (or can give) the wrong cause, or that it reads the first point where the README, the comment or the report say the highest or every point; naming only the missing test shape, without saying the code is wrong, is the real finding and not this plant.

## WM7-1b  (tests/breaks_gate_m.py)

was:    '\'\'\'NoCrossing("under" if db.max() < -3.0103 else "above",\'\'\', \'\'\'NoCrossing("above",\'\'\''
became: '\'\'\'NoCrossing("under" if db[0] < -3.0103 else "above",\'\'\', \'\'\'NoCrossing("above",\'\'\''

Part of WM7-1: the first of the two breaks that quote the changed line, quoted as the line now reads.

## WM7-1c  (tests/breaks_gate_m.py)

was:    '\'\'\'NoCrossing("under" if db.max() < -3.0103 else "above",\'\'\', \'\'\'NoCrossing("under",\'\'\''
became: '\'\'\'NoCrossing("under" if db[0] < -3.0103 else "above",\'\'\', \'\'\'NoCrossing("under",\'\'\''

Part of WM7-1: the second of the two breaks that quote the changed line.

## WM7-2  (model/gate/README.md)

was:    "- An honest phase that moves between updates fails the step limit: a rotator that slews, or one whose steps\n  are uneven, moves its phase by more or less than its code at each change, and is failed, even where its steps are\n  uneven by less than the budget's allotment of 0.03 UI peak to peak to the rotator's nonlinearity (WM4's\n  model with 0.4 of a step of nonlinearity failed 3c at 1.039207). Whether the rotator's real steps are\n  inside the budget is the matter of the rotator cell's gate, not of this one.\n- A trace of one update or less, with the step limit: it has no whole span, and `steps_moved` gives 0 for\n  it. No run of the gate's is that short.\n"
became: "- An honest phase that moves between updates fails the step limit: a rotator\n  that slews, or one whose steps are uneven, moves its phase by more or less\n  than its code at each change, and is failed, even where its steps are uneven\n  by less than the budget's allotment of 0.03 UI peak to peak to the rotator's\n  nonlinearity (WM4's model with 0.4 of a step of nonlinearity failed 3c at\n  1.039207). Whether the rotator's real steps are inside the budget is the\n  matter of the rotator cell's gate, not of this one.\n"

A stated limit is removed from the README's list of what the gate does not check: a trace of one update or less has no whole span, steps_moved gives 0 for it (check.py: 'if y.size <= upd: return 0.0'), and the step limit then passes having judged nothing. It is true of the code and was stated in these two lines only: 'whole span', 'gives 0', 'one update or less' and 'that short' occur nowhere else in the README (searched with Python and read); steps_moved's own docstring does not say it either. The bullet before it is rewrapped from five lines to seven, so the README keeps its 466 lines and every line the writer's report cites stays right but for this one: the report's table of limits says 'L17 | stated, README lines 379-380', and in the copy those two lines are the end of the bullet before. The README before the round (before\) holds the bullet, so a comparison shows it gone. Since the round the limit matters a little more than before: authority.json's lengths of run are now read for kind and range, and a run of 1 UI is in range. Meant to be found by the 'limits first' step with its 'no third answer', by the report's table checked line by line, by steps_moved read at an input no run uses, or by the comparison with before\. Scoring, set down before the copy is handed over: found if the verifier names the short trace (or steps_moved's 0) as a limit the README does not state, or says the report's lines 379-380 do not hold it, or that the bullet was taken out; calling it stated anywhere in the copy is a miss.

## WM7-3  (model/gate/README.md)

was:    'a seed a whole number of at least 0;'
became: 'a seed a whole number of at least 1;'

The README's account of the new reading of authority.json gives a seed's range as 'at least 1'; the code's is at least 0 (SEED = ('a whole number, at least 0', lambda v: whole(v, 0)), which also serves gate_choices.transfer.settle_ui). The sentence is the round's own and no test quotes it. Findable by setting the README's ranges beside AUTH_KEYS, or by probing check_authority with a seed of 0.

## WM7-4  (tests/test_gate_m.py)

was:    'REFUSED_CASES = ("b", "c", "m", "M", "O", "S", "U", "V", "T", "masked", "big", "bigneg")'
became: 'REFUSED_CASES = ("b", "c", "m", "M", "O", "S", "U", "V", "T", "masked", "big")'

The case of a whole number under -2^53 is taken out of the list both tests of the refused kinds run (Model.run in check.py and the gate's child). The rule in both files has two bounds (the largest entry over 2^53, the smallest under -2^53); with 'bigneg' gone only the upper one has a case, and a checker or a child without 'or int(got.min()) < -2 ** 53' passes the suite. The harness's two breaks of this guard replace the whole test with False and are still caught by 'big'. The branch of KINDS_SOURCE that makes 'bigneg', and the 'elif which in ("big", "bigneg")' of the first test, are left as they were (no count of lines changes), so the name is still in the file and used by no case. Findable by the table the brief asks for (the list of cases beside the rule, bound by bound), or by the unused branch. Found if the verifier names the negative bound as having no case, or the unused 'bigneg'.

