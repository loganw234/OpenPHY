# Key: the errors planted in verifier WTR's copy of the seam branch (seam-3 at fbd712e): the refusal tests and their removal harness

Written by the lead before the copy was made. Not shown to the verifier. Each plant is one replacement
of text that occurs once in its file; no gate's directory is touched, so no registry hash changes
(the planting script stops if one does). 4 plants.

## WTR-1  (tests/test_refusals_run.py)

was:    '        self.refuses("FAIL  gate M, control \'c-fail\': it must fail and it did not", "--controls",\n'
became: '        self.refuses("FAIL  gate M, control \'c-fail\'", "--controls",\n'

The test of the one command's most important refusal (a control that must fail and passes) no longer asserts on that refusal's words, only on a prefix that another refusal's message shares (the control that reaches no verdict prints 'FAIL  gate M, control 'c-fail': the gate reached no verdict'). The brief's rule is that a test fails for the reason its name gives, by its words. Reading the test beside its two neighbours shows it.

## WTR-2  (tests/fixtures/refusals/mutate.py)

was:    '    named = any(l.startswith(("FAIL:", "ERROR:")) for l in out.splitlines())\n'
became: '    named = any(("FAIL:" in l or "ERROR:" in l) for l in out.splitlines())\n'

The removal harness counts a removal as CAUGHT when the words FAIL: or ERROR: stand anywhere in a line of the tests' output, not only where unittest names a failing test at the start of a line; a gate's own printed line can then make a removal look caught. The harness's own tests hold this (test_the_words_fail_inside_a_line_do_not_name_a_test), so running tests/test_refusals_harness.py shows it, and so does reading.

## WTR-3  (tests/test_refusals_harness.py)

was:    '        self.assertEqual(n["NOT APPLIED"], 2)\n        self.assertEqual(code, 1)\n'
became: '        self.assertEqual(n["NOT APPLIED"], 2)\n'

The harness's own test that a removal which no longer applies fails the run has lost its assertion on the exit code: its name still says 'and fails the run'. A tally that kept such a removal in the total and still returned 0 would pass it. Only reading the test against its name shows it; nothing fails.

## WTR-4  (tests/fixtures/refusals/mutate.py)

was:    '     \'if proc.returncode == 0 and last == v["passed"]:\', \'if proc.returncode == 0:\'),\n'
became: '     \'if proc.returncode == 0 and last == v["passed"]:\', \'if last == v["passed"]:\'),\n'

The by-hand removal described as "run_one: 'passed' needs the passed last line" no longer removes that condition: it now removes the exit-code condition, which the entry two above it already removes. So the refusal 'a gate that exits zero with another last line has not passed' is never removed by the harness, while the list still names it and the run still counts it CAUGHT. Reading each by-hand entry's description against its replacement shows it; so does looking for two entries with the same text.

