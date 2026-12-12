# Key: the errors planted in verifier WM4's copy of gate M (the second verification, after the gate's mending)

Written by the lead before the copy was made. Not shown to the verifier. Each plant is one replacement
of text that occurs once in its file; the registry's hash of the gate in the copy is brought up to date
after planting. 4 plants.

## WM4-1  (model/gate/check.py)

was:    'with np.errstate(divide="warn", over="warn", invalid="warn", under="ignore"):'
became: 'with np.errstate(divide="warn", over="warn", invalid="ignore", under="ignore"):'

A check's arithmetic no longer raises a warning for an invalid value (0/0, inf - inf, the logarithm of a negative number): such a measurement is taken on not-a-numbers and nothing is said, where the function's own words, the README and GM4's report say a floating-point warning in a check becomes a FAIL line of that check. Divide-by-zero and overflow are still heard, so the gate's own test (a model of zeros) still passes; no test and no break of the gate's list names 'invalid' (checked by grep before planting). Reading the line against the docstring above it, or a model whose gain is negative or whose trace makes 0/0, shows it.

## WM4-2  (tests/test_gate_m.py)

was:    '        self.assertEqual(self.check.steps_moved(half[:5], 4, S), 2.0)'
became: '        self.assertEqual(self.check.steps_moved(half[:6], 4, S), 2.0)'

The test of 'a span of exactly one update' no longer holds the boundary: the shortest trace with one whole span is five samples for an update of 4, and the test now tries six, so a function that needs one sample more than it should before it reads anything would pass. The line above still holds the other side (four samples: nothing). Reading the two lines together shows it.

## WM4-3  (model/gate/README.md)

was:    "- Check 3b's line with the spread off is one rotator step and the dither: 0.01562 + 0.02 = 0.0356 UI peak to\n  peak."
became: "- Check 3b's line with the spread off is two rotator steps and the dither: 2 × 0.01562 + 0.02 = 0.0512 UI\n  peak to peak."

The README's account of what check.py composes now gives the spread-off line as two steps and the dither (0.0512 UI); the code composes one step and the dither (0.0356 UI), and the passing stub's kept run prints that line. The section exists so that the lead's reading can be argued with; a wrong figure there misleads the owner. Comparing the sentence with check.py or with the kept run shows it.

## WM4-4  (model/gate/README.md)

was:    "- A warning's cause. A floating-point warning in a check is a failure of that check, on the reading that only\n  a model's numbers can raise one there; a warning raised by the gate's own arithmetic on its own figures\n  would fail a model that did nothing wrong (none is known: the passing stub's run raises none).\n"
became: ''

A stated limit is removed from 'What this gate does not check': that the gate cannot tell a warning raised by a model's numbers from one raised by its own arithmetic, so an honest model could fail by the gate's own doing. The code is unchanged and nothing in the copy contradicts anything; GM4's report still lists the limit ('what causes a warning'). The kind of planted error every miss so far has been.

