# Key: the errors planted in verifier WD3's copy of gate D (the second verification, after the gate's mending)

Written by the lead before the copy was made. Not shown to the verifier. Each plant is one replacement
of text that occurs once in its file; the registry's hash of the gate in the copy is brought up to date
after planting. 3 plants.

## WD3-1  (rtl/gate/tests/mutate.py)

was:    '(the tests did not end within %.0f s): not caught" % (name, limit), False\n'
became: '(the tests did not end within %.0f s): not caught" % (name, limit), True\n'

A break whose tests pass the time limit is printed 'TIMEOUT ... not caught' and then counted as caught, so the last line and the exit code are those of a run in which it was caught. The gate's ordinary tests do not see it; tests/harness_tests.py (not found by discovery) does, and so does reading the line.

## WD3-2  (rtl/gate/check.py)

was:    '    if len(anyform) >= l2:\n'
became: '    if len(anyform) - len(ten) >= l2:\n'

N1's second line no longer counts the ten-bit literals, though the README says 'ten-bit ones included' and the message printed still gives the full count. A copy written partly as ten-bit literals (up to 15) and partly in other forms passes with up to 130 distinct code words where the line is 116. The round's own tests of the second line use plain decimals only, so they may not see it.

## WD3-3  (rtl/gate/README.md)

was:    '  included. 115 pass; 116 fail.'
became: '  included. 116 pass; 117 fail.'

The README states the second line one word too high: the code fails at 116 (>= the line) and the tests say 115 pass and 116 fail. A builder reading it is told a count that fails will pass.

