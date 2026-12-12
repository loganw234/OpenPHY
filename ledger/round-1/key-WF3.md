# Key: the errors planted in verifier WF3's copy of the output stage's gate's branch (gate-F3 at 13dc6a5): gate F3 after its revision round

Written by the lead before the copy was made. Not shown to the verifier. Each plant is one replacement of
text that occurs once in its file, and none changes a file's count of lines (the writer's report cites
README lines). The gate is not in its branch's registry, so no registered hash changes; the gate's own
hash is no longer the one the writer's report proposes, and that hash is taken out of the verifier's copy
of the report (marked), so that the difference does not show. FOUR plants. WF3-2 is the removed stated
limit. WF3-1 and WF3-4 touch one guard from two sides (the code, and the test) and are scored apart:
WF3-1 is found by a report that a line of exactly 0 is taken; WF3-4 by a report that no test tries a
number below a line's lower bound, or by a break of that bound that nothing catches. The plants were tried
first on a throwaway copy (the ledger's entry beside this key's hash gives what the gate's own tests said
with all four in). After planting, every file of the verifier's folder is given one time, and a listing
by time is read before the folder is handed over.

## WF3-1  (cells/txstage/gate/check.py)

was:    'if not is_num(v) or not v > lo or (hi is not None and not v < hi):'
became: 'if not is_num(v) or not v >= lo or (hi is not None and not v < hi):'

line_faults' num() takes a number equal to its lower bound: a pass line of exactly 0 (an eye height line of 0 mV, a width line of 0 UI, an applied duty range of 0) is read as right, where the fault's own text and the README say 'a number above 0'. A line of 0 judges nothing: any open eye meets a height line of 0. Not visible on today's spec/targets.json (no F3 line is 0) nor in any kept run. The suite passes (tried): its one case below a bound is -0.01, which is still refused. No break of the harness names this line. Findable by reading num() against its message, or by the probe the brief asks for (a zero and a negative entry at each number that must be above 0).

## WF3-2  (cells/txstage/gate/README.md)

was:    '   the single moves), or an edge that moves a slot only when another edge has moved too and not at all alone.\n'
became: '   the single moves).\n'

A stated limit is removed from item 1 of 'What the gate cannot see, and who does': an edge that moves a slot only when another edge has moved too, and not at all alone, is never joined to that slot's group (groups_of joins by the single-edge runs) and is charged nothing (the leak is the sum of single moves), so the split predicts nothing of it. It is true of the method and was stated in this one clause (checked by a search for 'not at all alone', 'only when another', 'moved too' in the README, authority.json and check.py). The item keeps its three lines and its number, so no line count and no numbering moves; the writer's report gives item 1 in short without this clause, so the report does not show the removal. Nothing left in the copy contradicts anything. The kind of planted error verifiers have missed; the 'limits first' step and its 'no third answer' are how it is meant to be found.

## WF3-3  (cells/txstage/gate/README.md)

was:    '(208.5 mV)'
became: '(280.5 mV)'

The README's table of the stubs gives the third-strength stub's eye height as 280.5 mV; the kept run (controls/fail_third_strength.txt, line 22) and the writer's report say 208.5 mV. Two digits exchanged. Findable by the README against the kept run.

## WF3-4  (cells/txstage/gate/tests/test_gate_f3.py)

was:    '"tx_stage_uncorrelated_ui_pp_allotted": (-0.01, "tx_stage_uncorrelated_ui_pp_allotted is"),'
became: '"tx_stage_uncorrelated_ui_pp_allotted": (float("nan"), "tx_stage_uncorrelated_ui_pp_allotted is"),'

Lines.test_shapes no longer tries a negative number: its case for the allotted jitter gives NaN, which another guard (the finiteness in is_num) refuses with a text that starts the same way. It was the only case in the suite of a finite number below a line's lower bound (read by the lead: the other shape cases are a reversed window, a level and a rate the interface cannot ask, a wrong capacitance, an infinity, a band that does not add up, a count of 128; the width test gives NaN). So num()'s lower bound is now held by no test: with `not v > lo` removed altogether the suite would pass (by reading, not by a run). No break of the harness names that bound, so the harness's count does not move. Findable by reading the test case by case, or by a break of one's own of the lower bound that nothing catches.

