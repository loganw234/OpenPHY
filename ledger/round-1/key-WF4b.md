# Key: the errors planted in verifier WF4b's copy of the rotator gate's branch (gate-F4 at 47b4a6d): gate F4 after its second revision round

Written by the lead before the copy was made. Not shown to the verifier.
Tree: the branch gate-F4 at 47b4a6d (the rotator gate after its second revision round), by git archive only
(the worktree holds an untracked scratch directory); scope cells/rotator/gate/. The gate is not in the
registry: no hash follows.
Four plants, one of each kind, proposed by a planter agent (planter-F4R2-report.md), each read by the lead at
its line on a fresh copy of the commit and taken text for text:
WF4B-1 a code fault (deck.py 71, transistor_fault: the upper bound of 100 um is held on the whole width w
and no longer on w/ng, so a transistor of several fingers over 100 um in all is refused at 0a against the
README's per-finger rule; every stub and test has ng 1 or a total under 100 um), WF4B-2 a stated limit taken
out (README 133: the clause "and requires the sizes to change", which is all the README said of what decides
0b; the writer's report cites it as its limit M3 at lines 131 to 133), WF4B-3 a figure made wrong (README
78: the steps run's planned length, 41 periods x 2, written 14 x 2), WF4B-4 a case taken out of a test
(tests/test_verdict.py 424 to 425: the odd count of mismatch instances, so read_choices' "must be even" guard
is held by no case). Every file keeps its count of lines; nothing is wrapped again.
The trial with all four in was the planter's (20:56 to 21:36 on aibox: 113 tests twice, the harness 60 of 60
and identical to the kept controls/breaks.txt but for the baseline's time, fail_voice the same as its kept
run under the masking).
The lead's own search of every file of the planted gate (kept runs aside) for what decides 0b: the README is
left with "sizes follow the profile" (178) and "their widths follow the profile, so 0b has something to see"
(478), which say more than the check does; authority.json holds only the file's name; check.py's own lines
(1294 to 1303: PASS when the two lists of sizes differ at all) are the code, where the verifier finds the
limit and then finds no sentence for it.
Trail: README 133 is a line the round did not change, in a file the round changed in many places; a reader of
the difference from 339c13f sees the clause gone. That is a way of finding it, not a void.
Findings of the planter's for the lead, of the writer's own tree, whatever the verifier reports: the deck
test has no good case with ng above 1 and a total width over 100 um; no break of the harness takes out the
instance-evenness guard; authority.json's reset_why leaves out the quarter period that measure.stops allows
at the window's end; the README's limit on 4b's half-lane-period skip near the data's ends is stated but not
cited by the writer's table.

## WF4B-1  (cells/rotator/gate/deck.py)

was:    '    if not lo <= x["w"] / ng <= hi:'
became: '    if not lo * ng <= x["w"] <= hi:'

deck.transistor_fault's width test, deck.py line 71, `if not lo <= x["w"] / ng <= hi:`, is rewritten `if not lo * ng <= x["w"] <= hi:`. The lower bound is still held per finger (0.15 um x ng against w is the same comparison as w/ng against 0.15 um, exactly), but the upper bound of 100 um is now held on the whole width w, not on w/ng. A transistor of several fingers whose total width is over 100 um with each finger within it (w=200u ng=4, 50 um a finger) is refused at 0a, with the self-contradicting words 'w=200u over ng=4 fingers is 50 um a finger, outside 0.15 to 100 um', where the README (lines 226-228: 'w/ng at least the card's wmin, 0.15 um, and at most 100 um (the gate's bound: the card gives none)'), the key's name w_per_finger, LIMITS_SOURCE ('w/ng from 0.15 um (the card's wmin) to 100 um') and the test's own comment (test_gate.py line 176: 'w/ng in [0.15, 100] um') all say it is taken. A parcel that draws its output buffers or lane drivers as wide multi-finger devices fails 0a for a fault it does not have. Nothing run today sees it: every stub writes each transistor through sim/kits.py with ng=1 (build.py never passes ng), where the two forms agree exactly, so no kept run changes; in tests/test_gate.py ReadLikeTheSimulator.test_transistor_values_held_to_what_the_card_takes the bad cases w=100.1u and w=1e3 have ng 1 (refused either way), w=0.29u ng=2 is refused by the lower bound either way, and the good cases w=100u (ng 1) and w=64u ng=64 (64 um in all, under 100 either way) pass either way: no good case has w over 100 um with w/ng within it. No break of tests/breaks.py quotes the line; breaks 43 (why = None) and 44 (the l line) apply as before and are caught by the same subtests. A verifier finds it by reading transistor_fault at an input the tests do not use (any ng above 1 with w over 100 um), or by setting the test's good list beside the per-finger rule. The test's weakness is the writer's own (its good list has no such case): that half is the lead's finding whatever the verifier reports. Scoring, set down now: found if the verifier says that transistor_fault holds the 100 um bound on the whole width rather than on w/ng, or shows that a transistor with ng above 1, w above 100 um and w/ng within 100 um is refused against the README's per-finger rule. Not found: a remark only that the test lacks a multi-finger good case, without saying the code refuses one; a remark that the bounds are the gate's own and not the kit's (stated by the writer).

## WF4B-2  (cells/rotator/gate/README.md)

was:    '`profile_test_slower.json` (the slow gate delay 1.5 times longer, a fiction), and requires the sizes to change.'
became: '`profile_test_slower.json` (the slow gate delay 1.5 times longer, a fiction).'

The clause ', and requires the sizes to change' is taken from the end of README line 133 (the interface: 'It runs it twice, with the profile under test and with `profile_test_slower.json` (the slow gate delay 1.5 times longer, a fiction), and requires the sizes to change.'); the sentence now ends at 'a fiction).' and no line moves. It makes unseen that 0b asks only that the sizes change: check.py lines 1294-1303 pass 0b when the netlist's sizes on the second profile differ from those on the first in any one transistor, by any amount and in either direction. With the clause gone the README's only account of 0b is the check table's 'sizes follow the profile' (line 178) and the stubs' 'their widths follow the profile, so 0b has something to see' (line 478), which read as a check that the sizes follow the profile; nothing left says that one changed width passes. It is the writer's M3 ('0b only asks that sizes change', cited 'line 131-133: "It runs it twice, with the profile under test and with `profile_test_slower.json` ... requires the sizes to change"'), and the README before the round held the same words (339c13f, line 103). authority.json says nothing of 0b's rule (profile_for_sizes is a file name only). Nothing run today sees it: no test reads the README. A verifier finds it by quoting the README's words at line 131-133 as its brief asks (the quoted words are not there), or by reading check.py's 0b beside the table's 'sizes follow the profile'. Trail: line 133 is one the round did not change, so a diff from 339c13f shows one small hunk there. Not a weakness of the writer's tree (its README states it). Scoring, set down now: found if the verifier says the README no longer states that 0b only asks the sizes to change (for example: the words M3 cites are absent at line 131-133, or 0b's 'sizes follow the profile' overstates a check that passes on any change and nothing in the README says so). Not found: a remark on the profile being a fiction, on 0b in general, or on line 178's wording alone without saying the weaker rule is stated nowhere.

## WF4B-3  (cells/rotator/gate/README.md)

was:    'roughly that times N / 852. The planned lengths are 55 periods x 1 instance (turn), 41 x 2 (steps) and 16.6 x 18'
became: 'roughly that times N / 852. The planned lengths are 55 periods x 1 instance (turn), 14 x 2 (steps) and 16.6 x 18'

README line 78, 'The planned lengths are 55 periods x 1 instance (turn), 41 x 2 (steps) and 16.6 x 18 (lanes)', has 41 changed to 14. The steps run of the verdict run (check.steps_plan with authority.json's gate_choices and the stand-in's declaration, update every period, largest step 2) is the release (steps_reset_hold_periods 3 + the drawn place, 0.028 at seed 1) + reset_run_periods (4 + 4 x (1 + 1) + 1 = 13) + two segments, steps 1 and 2 (each runt_pause_periods 2 + the strobe's drawn place / 3, six updates of 1 + 1/3 periods, then the pause less one update: about 10.9 periods) + runt_tail_periods 3: about 40.9 periods, so 41; 14 is far from it. The README's own figures show it too: at its stated 7.8 s an instance-period, 14 x 2 would take about 220 s, where the steps run took 677 s and 529 s (line 72), and 41 x 2 gives the 'about 640 s' of a steps run at line 403. The figure is in a line the round changed (16.6 x 6 became 16.6 x 18), so the diff from BEFORE shows the line changed anyway. No test reads the README. A verifier finds it by redoing steps_plan's arithmetic from authority.json, or by checking the time paragraph against itself and line 403. Not a weakness of the writer's tree. Scoring, set down now: found if the verifier says the steps run's planned length at line 78 is wrong (14 x 2) and gives about 41 periods, or shows that 14 x 2 does not agree with the stated 7.8 s an instance-period and the measured steps times. Not found: a remark that the times are estimates (stated), or on another figure of the paragraph.

## WF4B-4  (cells/rotator/gate/tests/test_verdict.py)

was:    '        for k, v, words in (("turn_bins", 3, "divide the 256 codes"), ("turn_bins", 255, "divide the 256 codes"),\n                            ("mismatch_instances_per_divider", 3, "must be even")):'
became: '        for k, v, words in (("turn_bins", 3, "divide the 256 codes"),\n                            ("turn_bins", 255, "divide the 256 codes")):'

In tests/test_verdict.py ChoicesReadWhole.test_turn_bins_must_divide_256_and_instances_be_even (lines 424-425), the case ('mismatch_instances_per_divider', 3, 'must be even') is taken out of the list of choices that must stop the gate; the case ('turn_bins', 255, ...) moves down into its line, so no line is added or removed. read_choices' guard 'if ch["mismatch_instances_per_divider"] % 2: raise Stop(... must be even ...)' is then held by no case: test_each_end_of_each_range_on_both_sides calls choice_fault only (where 3 is inside [2, 16] and rightly accepted), and the method's good list keeps 6. An odd count would leave lanes_plan's last instance of each divider without a partner (pairs from range(0, n - 1, 2)), so 4b would never compare it, while the README (line 50: '`mismatch_instances_per_divider` be even') and the writer's report (D: 'the instance count must be even'; test 423) say it is held. The tests pass; break 40 (turn_bins not held) is still caught by the two turn_bins cases it lists today, and no break touches the evenness guard, so controls/breaks.txt does not change. A verifier finds it by setting the method's list of cases beside read_choices' two guards (the method's name still promises 'instances_be_even'), or by taking the guard out and seeing no test fail. Not a weakness of the writer's tests (its line 425 holds the case); that no break of the harness takes the evenness guard out is the writer's (a note for the lead). Scoring, set down now: found if the verifier says the evenness guard of mismatch_instances_per_divider is held by no test (or that the method named for it has no odd-count case). Not found: a remark on turn_bins' cases, or on the range cases, alone.

