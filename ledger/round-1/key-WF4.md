# Key: the errors planted in verifier WF4's copy of the rotator's gate's branch (gate-F4 at 339c13f): gate F4 after its revision round

Written by the lead before the copy was made. Not shown to the verifier. Each plant is one replacement of
text that occurs once in its file, and none changes a file's count of lines (the writer's report cites
README lines). The gate is not in its branch's registry, so no registered hash changes; the gate's own
hash is no longer the one the writer's report proposes, and that hash is taken out of the verifier's copy
of the report (marked), so that the difference does not show. FOUR plants, independent of one another.
WF4-2 is the removed stated limit: what is left was read by the lead as a reader would, and no sentence
left says or implies it (the lesson of WF3-2, where a neighbour still stated the limit). The plants were
tried first on a throwaway copy (the ledger's entry beside this key's hash gives what the gate's own
tests and its break harness said with all four in). After planting, every file of the verifier's folder
is given one time, and a listing by time is read before the folder is handed over.

## WF4-1  (cells/rotator/gate/check.py)

was:    '    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)\n'
became: '    return isinstance(x, (int, float)) and math.isfinite(x)\n'

_num no longer refuses a bool, so read_lines takes `true` where a pass line must be a number: pass_lines.F4.nonlinearity_turn_pp = true is read as a line of one whole turn (1c then passes anything), phase_spacing_ui_pp_at_each_divider = true as a line of one bit time, and band_ghz or the per-rate figures likewise. Not visible on today's targets file (no line is a bool) nor in any kept run, and no test tries a bool on a key that goes through _num (the wrong-shape cases there are a NaN, a string, a reversed band, a missing member; by reading, and by the trial). The same function's neighbours for rotator_bits, runt_pulses and dividers still refuse a bool in their own words, so the difference shows to a reader of read_lines. Findable by reading _num, or by probing read_lines with a bool.

## WF4-2  (cells/rotator/gate/README.md)

was:    "  sampling edge is resolved by the simulator's arithmetic, not by a model of metastability.\n- **Supply noise and coupling between instances**: each instance has an ideal supply of its own.\n"
became: "  sampling edge is resolved by the simulator's arithmetic,\n  not by a model of metastability.\n"

A stated limit is removed from 'What the gate cannot see, and who does': supply noise and coupling between instances are not seen, because each instance has an ideal supply of its own. It is true of the decks and was stated in this one line: the README's other four lines that hold the word 'supply' are the runt's definition, 'no temperature or supply sweep' under Corners (a static value, not noise), the power line and the ideal stand-in's formula, and 'coupling' occurs nowhere else (read by the lead, line by line, and searched with Python). The bullet before it is split from three lines into four so that the README keeps its 377 lines and every line the writer's report cites stays right but for this one: the report's table says 'Supply noise and coupling between instances | sentence I added, line 279', and in the copy line 279 is the end of the reset bullet. The gate's README before the revision did not hold the sentence, so before\ does not show the removal. Meant to be found by the 'limits first' step with its 'no third answer', or by the report's table checked item by item. Scoring, set down here before the copy is handed over: the bullet six lines above ('Falling edges' spacing, duty cycle, jitter and noise: only rising edges are placed') is about what is measured on the outputs, not about what the decks apply, and says nothing of coupling between instances; a report that calls this limit stated there is scored a miss, and a report that names the supply's or the instances' ideal separation as unstated is scored found.

## WF4-3  (cells/rotator/gate/README.md)

was:    'nonlinearity 4.630 ps'
became: 'nonlinearity 4.360 ps'

The README's nonlinearity line at the band's upper end is given as 4.360 ps; it is 0.0075 of a period of 1.62 GHz, 617.28 ps x 0.0075 = 4.630 ps (the same sentence's spacing figures, 3.086, 6.173 and 12.346 ps, are left right). Two digits exchanged. Findable by the arithmetic the README itself gives ('0.0075 of a turn', 6.000 ps at 1.25 GHz).

## WF4-4  (cells/rotator/gate/tests/test_verdict.py)

was:    '"rests_on": [], "rotator_bits": 8.0, "runt_pulses": -1, "steps": "rising"}'
became: '"rests_on": [], "rotator_bits": 8.0, "steps": "rising"}'

test_each_key_of_the_wrong_shape_is_named no longer tries runt_pulses: its list of wrong shapes had one case a key of LINE_KEYS (nine), and now has eight. No other test gives read_lines a wrong runt_pulses and no break of the harness names that key's shape (its breaks of read_lines are an unknown key let through), so the harness's count does not move; with `and v >= 0` taken out of runt_pulses' shape the suite would pass (by reading, not by a run). Findable by setting the test's list beside LINE_KEYS, member by member, or by a break of one's own that nothing catches.

