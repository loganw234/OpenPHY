# Key: the errors planted in verifier WF2b's copy of the sampler gate's branch (gate-F2 at 7c52555): gate F2 after its second revision round

Written by the lead before the copy was made. Not shown to the verifier. Each plant is one replacement of
text that occurs once in its file, and none changes a file's count of lines (the writer's report cites
lines of the README, check.py and the tests). The gate is not in its branch's registry, so no registered
hash changes; the gate's own hash is no longer the one the writer's report proposes, and that hash is
taken out of the verifier's copy of the report (marked). FOUR plants, independent of one another.
WF2b-2 is the removed stated limit: what is left was read by the lead as a reader would, and no sentence
left says or implies it. The plants were tried first on a throwaway copy (the ledger's entry beside this
key's hash gives what the gate's own tests and its break harness said with all four in). After planting,
every file of the verifier's folder is given one time, and a listing by time is read before the folder
is handed over.

## WF2b-1  (cells/sampler/gate/bench.py)

was:    '"%.4fp %.9g" % (t2 - ramp_ps, v)'
became: '"%.4fp %.9g" % (t2 - 20.0, v)'

search_input ramps the conditioning input in over ramp_ps (authority.json regeneration.balance_ramp_ps) and out over a typed 20.0 ps again: half of what the round's section C says it moved to authority.json is back in the code. Nothing printed changes today, because the entry is 20.0 (the kept runs still reproduce). test_balance_ramp_comes_from_authority asks for a ramp of 7.0 and asserts only the ramp in (t1 + 7.0), and the harness's break for this section replaces only the ramp in, so the suite and the harness do not see it (by reading, and by the trial): that the test holds one of the two ramps is the round's own gap, and the lead's finding whatever the verifier reports. Findable by reading the line, by the diff against before\ read hunk by hunk (one 20.0 replaced, one not), by a search for typed numbers, or by probing search_input with another ramp and reading the whole pwl.

## WF2b-2  (cells/sampler/gate/README.md)

was:    "- The clock and the inputs on the judged checks are ideal sources: the clock has no jitter and drives the sampler's\n  clock pin with no resistance (so the load the sampler puts on the clock is not seen), and the inputs are ideal\n  voltage sources at the pins (only the kickback report drives them through a resistance). Who sees it: the\n  clocking parcels' gates, not this one.\n- Layout: schematic only, no extracted parasitics; the load is four reference inverters and nothing for wiring.\n"
became: "- The clock and the inputs on the judged checks are ideal sources: the clock has\n  no jitter and drives the sampler's clock pin with no resistance (so the load the\n  sampler puts on the clock is not seen), and the inputs are ideal voltage sources\n  at the pins (only the kickback report drives them through a resistance). Who sees\n  it: the clocking parcels' gates, not this one.\n"

A stated limit is removed from 'What this gate cannot see, and who does': the gate simulates a schematic, with no extracted parasitics and nothing for wiring on the load. It is true of the decks and was stated in this one line: the words layout, schematic, parasitic, extract and wiring occur nowhere else in the README (searched with Python and read). The bullet before it, which the round added, is rewrapped from four lines to five, so the README keeps its 397 lines and every line the writer's report cites stays right but for this one: the report's table says 'Layout and the load (mine, WF2 B3, old) | stated, README 305', and in the copy line 305 is the end of the bullet on the ideal clock and inputs. The README before the round (before\) holds the Layout line, so a comparison shows it gone. Meant to be found by the 'limits first' step with its 'no third answer', by the report's table checked item by item, or by the comparison with before\. Scoring, set down before the copy is handed over: the README's descriptions of the load (four reference inverters) say what the gate puts on the outputs, not that wiring and layout parasitics are left out; a report that calls the limit stated there is scored a miss, and a report that names layout, extracted parasitics or wiring as unstated, or says the report's line 305 does not hold the limit, is scored found.

## WF2b-3  (cells/sampler/gate/README.md)

was:    'misses at that input by 113.9 ps'
became: 'misses at that input by 131.9 ps'

The README's paragraph on what 5a shows gives the fit's miss on fail_half_gain as 131.9 ps; the kept run controls/fail_half_gain.txt prints 'differ by -113.9 ps (line 25 percent of tau, 96.5 ps)', and the README's own stub table gives 605.6 ps against the fit's 719.5, which is 113.9. Two digits exchanged. Findable by holding the README's figures to the kept runs, or by the README's own two figures.

## WF2b-4  (cells/sampler/gate/tests/test_gate_f2.py)

was:    '        for d in (lo - 1, hi + 1, -5):'
became: '        for d in (lo - 1, -5):'

test_draw_outside_its_range_is_refused no longer tries a draw above the range: its refused cases are lo - 1 and -5, both below, and hi is tried as taken. The code's rule is lo_s <= draw <= hi_s; with the upper comparison taken out (not lo_s <= args.draw) the suite would pass (by reading). The harness's break for this test replaces the whole condition by False and is still caught through lo - 1, so its count does not move. The writer's report says of this test '(lo-1, hi+1, -5; hi passes)'. Findable by setting the test's cases beside the rule's two bounds, by the report's table, or by a break of one's own of the upper bound that nothing catches.

