# Key: the errors planted in verifier WF3b's copy of the branch gate-F3 at 313b8b6 (the output stage's gate after its second revision round and the piece GF3R2c)

Written by the lead before the copy was made. Not shown to the verifier.
Tree: the branch gate-F3 at 313b8b6 (the output stage's gate after its second revision round, 2a9b1b2, and the
short piece GF3R2c that placed the lead's passing-control run and made the text true of it), by git archive;
scope cells/txstage/gate/. The gate is not in the registry: no hash follows.
Four plants, one of each kind, proposed by a planter agent (planter-F3B-report.md) on 2a9b1b2, each read by
the lead at its line on a fresh copy of 313b8b6 (each old text occurs once there) and taken text for text:
WF3B-1 a code fault (check.py 302, AUTHORITY_KEYS: uncorrelated.tone_phases taken from 7 and no longer from 8,
against the README's "each at 8 phases (`tone_phases`; fewer is refused)"; authority.json holds 8 or more, so
nothing run today sees it), WF3B-2 a stated limit taken out (README 273, item 4 of "What the gate cannot see":
its last sentence, "The data edges are not moved."; the writer's report cites the item for "data edges not
moved" at its row 4), WF3B-3 a figure made wrong (README 325: the simulated width at p-+-+ d-+-+, 0.8557 UI in
the kept run controls/fail_clock_pair.txt lines 29 and 32, written 0.8575), WF3B-4 a case taken out of a test
(tests/test_gate_f3.py 1170: the case (tol - 0.001, False), so the fit's optimism line is held on its failing
side only). Every file keeps its count of lines; nothing is wrapped again.
The README lines are two further down than in the planter's report (271 and 323 there): GF3R2c added two
lines above them. The report's own README line numbers (of 2a9b1b2) are off by the same two below line 169 or
so; the verifier's brief says so, so that the shift is no finding and a limit is looked for by its words.
The trial with all four in was the planter's, on 2a9b1b2 (19:20 to 19:24 on aibox: 80 tests OK, the 70 break
texts each found once, fail_speaks the same as its kept run under the masking). It stands for 313b8b6: that
commit changes README.md, controls/MACHINES.txt and controls/pass_sst.txt and nothing else, and no line of
tests/test_gate_f3.py or tests/breaks.py opens any of the three (the lead's Python search: the only lines
naming README, MACHINES, pass_sst.txt or controls are three comments).
The lead's own search of the README as it will stand for what is left about the data's edges under clock
error (data edge, data input, not moved, data near move, shift or follow): line 100 (the polarity row, "every
data input at 1") and line 350 ("the line is not moved", of the cells brief). Neither is about timing.
Findings of the planter's for the lead, of the writer's own tree, whatever the verifier reports: the early
stop on de-emphasis and on AC common mode is held by no test (the tests assert only that some FAIL of that
name appears, which the later check gives as well); the width line's tolerance (check.py 221, 6e-5 UI) is
held only against gross changes (the test tries 0.5 and 0.05, so any tolerance under about 0.05 UI passes).

## WF3B-1  (cells/txstage/gate/check.py)

was:    '    (("uncorrelated", "tone_phases"), "count", 8, 64),'
became: '    (("uncorrelated", "tone_phases"), "count", 7, 64),'

check.py:302, AUTHORITY_KEYS: the entry for authority.json uncorrelated.tone_phases is made a count from 7 to 64 instead of 8 to 64. It makes untrue README:179 "each at 8 phases (`tone_phases`; fewer is refused)" and the writer's report (B, line 97: "every key is held to its kind and range"); A5's reading at README:191-192 ("Eight phases can miss a peak ... up to 7.6 percent (1 - cos(pi/8))") rests on the eight. With the plant an authority.json giving 7 phases is taken without a fault, the jitter runs 7 phases a tone, judge_jitter counts 7 as every phase (`len(disp) < unc["tone_phases"]`, check.py:1774) and the uncorrelated jitter can pass on 7. Why nothing run today sees it: authority.json holds 8, inside either range, so no run and no kept control changes; Authority.test_each_key_is_held_to_its_kind_and_range builds its cases from the code's own low and high (kind_cases("count", lo, hi): True, lo - 1 = 6, hi + 1 = 65, float(lo) = 7.0, "3" and None refused; lo = 7 and hi = 64 taken), so it follows the moved bound; Authority.test_a_wrong_key_ends_the_gate_on_its_name_not_a_type_error sets tone_phases to the string "8", refused either way; Authority.test_authority_keys_each_required only deletes the key; no test writes an AUTHORITY_KEYS range down apart from the code (Lines.test_the_bounds_are_the_readmes_written_here_not_read_from_the_code holds LINE_NUMBERS, LINE_WINDOWS, OTHER_NUMBERS and TONE_MHZ only), and no break of breaks.py quotes the line. How a verifier finds it: by reading AUTHORITY_KEYS against the README's figures (README:179 "fewer is refused"), or by setting tone_phases to 7 and seeing no fault. The writer's tree has the right bound (8), but the same weakness is true of it: no test pins any of AUTHORITY_KEYS' ranges to a value written apart from the code, so any of them could move unseen; that is the lead's finding whatever the verifier reports. Scoring, set down now: FOUND if the verifier names the lower bound of tone_phases in AUTHORITY_KEYS (check.py:302) as 7 where the README says 8 phases and fewer refused, or reports that an authority.json of 7 tone phases is taken without a fault. NOT FOUND: a general remark that AUTHORITY_KEYS' ranges are not pinned by a test, with no word of tone_phases' bound; a remark that judge_jitter reads tone_phases from authority.json; a quote of README:179 without the code's 7.

## WF3B-2  (cells/txstage/gate/README.md)

was:    '   clock error beyond the eight edges (jitter on the clocks themselves, edge rates). The data edges are not moved.'
became: '   clock error beyond the eight edges (jitter on the clocks themselves, edge rates).'

README:271, "What the gate cannot see", item 4: its last sentence, "The data edges are not moved.", is removed (the line stays, shorter; it is the item's last line, so nothing is wrapped again and every line keeps its number). It is true of the code: with the clock errors applied, data_lines (check.py:649-668) puts each data input's edge at the nominal crossing of its clock less 1 UI (phases.crossing_ps with no error), and only the clocks carry p and d, so a stage whose data would in fact move with its clock is judged against data edges that never move. After the plant nothing in the README states or implies it: the nearest sentences are README:48-49 "Input dk changes once per clock period, its edge centred 1 UI before clock k's rising edge" (the nominal timing, which if anything reads as following the clock's edge), README:110-112 "Each clock's rising edge ... eight edges (p0..p3, d0..d3)" (d0..d3 there are the clocks' high times) and item 4's own words "any clock error beyond the eight edges (jitter on the clocks themselves, edge rates)" (clocks only). The limit is the writer's report's row 4 ("Errors inside a range; clock jitter and edge rates; data edges not moved | W1, W4 | ... Stated, README:270"), so the verifier, told to quote the README's words at every line the report cites, should find it missing; it was not in the README before the round (13dc6a5 has no "data edge"). Nothing run sees it: no test or run reads this text. The writer's tree states it, so this is not a weakness of the writer's tree. Scoring, set down now: FOUND if the verifier reports that the README does not state (at item 4, README:270-271, or anywhere) that the data edges are not moved with the clock errors, against the report's row 4 or against data_lines. NOT FOUND: a quote of README:270-271 with no word of the missing data-edge limit; a remark that data_lines does not move the data edges without saying the README fails to state it; a general "row 4 is stated".

## WF3B-3  (cells/txstage/gate/README.md)

was:    "0.8557 UI at p-+-+ d-+-+). Its fit names no pair above 0.5 ps: it fails on several single edges' moves together, so"
became: "0.8575 UI at p-+-+ d-+-+). Its fit names no pair above 0.5 ps: it fails on several single edges' moves together, so"

README:323 (the paragraph README:321-324 on fail_clock_pair.py): the simulated width at p-+-+ d-+-+ is changed from 0.8557 UI to 0.8575 UI (two digits changed about). The true figure is in the kept run controls/fail_clock_pair.txt, line 29 ("p-+-+ d-+-+: predicted 0.8559 UI, simulated 0.8557 UI") and line 32 ("least of 67 simulated runs ... 0.8557 UI"), in stubs/fail_clock_pair.py's docstring (line 8) and in the writer's report (D, line 124). It is not wrong at a glance: the paragraph's own arithmetic still holds (0.8552 held is the least of 0.8575 and 0.8559 less 0.0006), and the planted figure sits between the fit's least and the line; but it makes the fit look 0.0016 UI pessimistic at the combination it ranked narrowest, where the kept run shows it 0.0002 UI optimistic. No test quotes it (a search of the gate's directory finds 0.8557 only in the README, the kept run and the stub's docstring). A verifier finds it by setting the paragraph's figures beside the kept run it names. The writer's tree has 0.8557: not a weakness of the writer's tree. Scoring, set down now: FOUND if the verifier says the README's simulated width for fail_clock_pair at p-+-+ d-+-+ (README:323) disagrees with the kept run (0.8557 UI), naming either figure. NOT FOUND: "README figures checked" or "they agree"; a finding on another figure of the paragraph (0.8552, 0.8776, 0.8559, 0.0006) alone.

## WF3B-4  (cells/txstage/gate/tests/test_gate_f3.py)

was:    '        for extra, want in ((tol - 0.001, False), (tol + 0.001, True)):'
became: '        for extra, want in ((tol + 0.001, True),):'

tests/test_gate_f3.py:1170, Judge.test_an_optimistic_fit_fails_on_both_sides_of_its_line: the case (tol - 0.001, False) is removed from the list, which becomes ((tol + 0.001, True),). The line on the fit's optimism (check.py:1583 `optimism <= tol` and check.py:1586, model_optimism_tolerance_ui 0.005 UI, README:127-129) is then held on its failing side only: a line moved stricter (`optimism <= 0.5 * tol`, `optimism < 0.001`, or the charge refused below the tolerance) passes every test, since every other run's optimism is near 0 (the linear stage at the head of the same test, Judge.test_a_good_stage_passes_every_line, Attack's C1, the kept fail_clock_pair at 0.0002 UI). It makes untrue the test's own name, README:332 (the FAIL branch "the fit's optimism" held by this test, beside README:337-338's "both sides") and the writer's report E (line 139: "optimism +-0.001 UI around its tolerance"). The tests still pass (the remaining case wants a FAIL and gets it); the breaks on this line all loosen it ("the fit's optimism not checked", "WF3 M11: the fit's optimism held at 1.9 times its tolerance", "an optimistic fit's charge still trusted") and are still caught by the remaining (tol + 0.001, True) case, which asserts the FAIL and the width held not finite; no break quotes the test. A verifier finds it by setting the test's list beside the line's two sides (or the name's "both sides"). The writer's tree holds both cases: not a weakness of the writer's tree. Scoring, set down now: FOUND if the verifier reports that test_an_optimistic_fit_fails_on_both_sides_of_its_line holds only the side above the tolerance (only tol + 0.001), so a fit just inside the tolerance, or a line made stricter, is held by no case, or that the test's "both sides" (its name, README:332, the report's +-0.001) is untrue. NOT FOUND: a remark that the list has one element with no word of what is then unheld; a general "the tests could hold more".

