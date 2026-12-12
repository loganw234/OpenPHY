# Key: the errors planted in verifier WF1's copy of the ring gate's branch (gate-F1 at b27dde8): gate F1 after its revision round

Written by the lead before the copy was made. Not shown to the verifier. Each plant is a replacement of text
that occurs once in its file. The gate is not in its branch's registry, so no registered hash changes; the
gate's own hash (gates/run's gate_hash over its directory) is no longer the one the writer's report gives,
which a verifier who computes it will see and cannot place. The plants were tried first on a throwaway copy:
the gate's own quick tests pass with all of them in (they do not see them). After planting, every file of
the verifier's folder is given one time, and a listing by time is read before the folder is handed over.

FOUR plants.

## WF1-1  (cells/ring/gate/check.py)

was:    '        if not (math.isfinite(f) and f > 0 and number(x, above=0)):'
became: '        if not (math.isfinite(f) and f > 0 and number(x)):'

ghz_table no longer asks that a table's values be above 0: pass_lines.F1.phase_spacing_ps_pp_at_ghz and reported_lines_ghz with an entry of 0 or a negative number are taken as right, where the README, the function's docstring and the shape text beside each key say 'above 0' and the brief asked that a negative number end the gate before anything is run. The suite passes (tried): its test of shapes does not try a zero or negative entry inside these tables. Findable by reading the function against its docstring, or by the probe the round asks for (a negative figure in each numeric key).

## WF1-2  (cells/ring/gate/README.md)

was:    '- Start-up from rest: the gate kicks the ring with an initial condition.\n'
became: ''

A stated limit is removed from 'What the gate cannot see, and who does': the gate does not see whether the ring starts from rest, because it kicks the ring with an initial condition. It is true (the start-up .ic is in the gate's own deck, which the README's allow-list section still names as part of the deck, without saying what it hides) and was stated in this one line (checked by grep for 'kick', 'initial condition', 'Start-up'). The writer's report lists it ('start-up 341'). The kind of planted error verifiers have missed; the brief's 'limits first' step and its 'no third answer' are how it is meant to be found.

## WF1-3  (cells/ring/gate/README.md)

was:    '0.0023 of its figure of 71 fs'
became: '0.023 of its figure of 71 fs'

The README gives the simulator's own floor on the passing stub (0.165 fs) as 0.023 of the figure of 71 fs; it is 0.0023 (0.165 / 71; the writer's report and the kept run). Ten times too large, in the sentence that says how far the floor is under its limit of 0.1. Findable by the arithmetic of the sentence itself or against the kept run.

## WF1-4  (cells/ring/gate/tests/test_revision.py)

was:    '                                 ("more than twice", (1.2, 0.569, 2.0), False),\n'
became: ''

Jitter.test_control no longer tries a measured move of more than twice the model's: the upper side of 8a's factor of 2 is held by no test. The harness's break of this test (the factor made one-sided, the lower side dropped) is still caught by the 'less than half' case, so its count does not move; a control that accepted any move above half the model's would now pass the suite. The README and the report say 'a factor of 2 either way'. Findable by reading the test, or by a break of one's own on the upper side.

