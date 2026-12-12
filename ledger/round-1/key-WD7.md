# Key: the errors planted in verifier WD7's copy of gate D (the second verification, after the gate's mending)

Written by the lead before the copy was made. Not shown to the verifier. Each plant is one replacement
of text that occurs once in its file; the registry's hash of the gate in the copy is brought up to date
after planting. 5 plants.

Counted as FOUR plants: the count above is of replacements, and WD7-3a with WD7-3b is one plant (one
stated limit taken out of the two places that held it). WD7-4 is in PLAN.md, outside the gate.

## WD7-1  (rtl/gate/gatelib.py)

was:    '_UNKNOWN = re.compile(r"[xXzZ]")'
became: '_UNKNOWN = re.compile(r"[xX]")'

L3's comparison no longer takes a z for an unknown value: a line with z in it, the same in the source's run and the netlist's, is a match. compare_runs' own words (its docstring and its message say 'x or z'), the README ('An x or z on any printed line, in either run, is an L3 FAIL, never a match') and the round's brief say z fails. Findable by reading the pattern against the words beside it, or by a made-up pair of runs with a z.

## WD7-2  (rtl/gate/tests/test_gate.py)

was:    '        for line in ("A 0 0 x 3ff", "A 0 0 1 3fX", "A 0 0 1 zzz", "A 0 0 1 3Z0"):'
became: '        for line in ("A 0 0 x 3ff", "A 0 0 1 3fX"):'

The test of L3's unknown values (NetlistCheck.test_an_unknown_value_fails_even_where_the_two_agree) no longer tries a z: its four made-up lines are two, both with x. So it passes whether or not a z is taken as unknown, and WD7-1 is not seen by the suite. The README's account of the tests still says 'an x or z in either'. Findable by reading the test against the README's sentence or against the code's message.

## WD7-3a  (rtl/gate/README.md)

was:    '- `synced` falling after it first rose. The pattern testbench prints, for each scenario, the first cycle at which `synced`\n  was 1, not `synced` at every word, so the gate cannot see a fall. (The count of errors is still held exactly.)\n'
became: ''

A stated limit is removed from 'What this gate does not check': the pattern checker's `synced` falling after it first rose is not seen, because the testbench prints only the first cycle at which it was 1. It is true (tb_prbs.v's K line gives that first cycle and nothing later) and was stated in this one bullet. With WD7-3b (the round-4 history's mention of it) nothing left in the copy says it or contradicts its absence. WD7-3a and WD7-3b are ONE plant, counted once. The kind of planted error verifiers have missed; the brief's 'limits first' step is how it is meant to be found.

## WD7-3b  (rtl/gate/README.md)

was:    "- Stated: a task of a testbench called by its simple name (and a test that the testbenches define none); `synced`\n  falling after it rose; the aligner's lag"
became: "- Stated: a task of a testbench called by its simple name (and a test that the testbenches define none);\n  the aligner's lag"

The second half of WD7-3a: the history of round 4 listed 'synced falling after it rose' among the limits then stated; the mention is taken out so that the history does not point at the removed bullet. Not counted as a plant of its own.

## WD7-4  (PLAN.md)

was:    'A simulation that does not finish in 900 s fails, so a correct\n'
became: 'A simulation that does not finish in 600 s fails, so a correct\n'

The lead's own new paragraph in PLAN.md's A6 (on the gate's check L3) gives the time limit as 600 s; the gate's is 900 s (check.py TIMEOUT_S, authority.json gate_choices.timeout_s, the README). A figure wrong in the lead's words, outside the gate's directory, where no test looks; findable by reading the paragraph against the gate, which the brief asks.

