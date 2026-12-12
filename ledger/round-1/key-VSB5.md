# Key: the errors planted in verifier VSB5's copy of the seam branch (seam-5 at 99aa7b8): the budget's fifth round and the lead's two wording mends on top of it. After planting, spec/targets.json is written again in the copy by its own spec/budget.py, so the copy agrees with itself; the budget's own tests pass on the copy (tried on a throwaway copy before this key was written)

Written by the lead before the copy was made. Not shown to the verifier. Each plant is one replacement
of text that occurs once in its file; no gate's directory is touched, so no registry hash changes
(the planting script stops if one does). 6 plants.

## VSB5-1 (the figure)  (spec/budget.py)

was:    '"clean run, or transient noise over at least 1e4 crossings with its bandwidth stated; the "'
became: '"clean run, or transient noise over at least 1e3 crossings with its bandwidth stated; the "'

The count of crossings a transient-noise measurement of the stage's random jitter must cover falls from 1e4 to 1e3 in the stage's line (tx_stage_uncorrelated_note). The lead's brief (B) and SB5's report both say at least 1e4. A tenth of the count makes the RMS a gate would accept that much less sure. The test that pins the phrase is changed with it (next entry), so the suite stays green.

## VSB5-1 (its test)  (tests/test_budget.py)

was:    '"at least 8 phases", "No mean is taken out", "no blind spot", "10 kHz to 20 GHz", "1e4 crossings",'
became: '"at least 8 phases", "No mean is taken out", "no blind spot", "10 kHz to 20 GHz", "1e3 crossings",'

Part of VSB5-1: the test follows the wrong figure.

## VSB5-2  (spec/budget.py)

was:    'recovery as the transmit figures (first order, 1.5 MHz), with no further tone inside or beside "'
became: 'recovery as the transmit figures (first order, 5.0 MHz), with no further tone inside or beside "'

The 2.5 GT/s inference record names the wrong clock-recovery corner: 5.0 MHz is the 5.0 GT/s corner; at 2.5 GT/s it is 1.5 MHz (the readers; CDR_CORNER_MHZ in the same file; SB5's report). A wrong figure in the words every 2.5 Gb/s receive key now points at.

## VSB5-3  (tests/test_budget.py)

was:    'self.assertEqual(carrying, {(pa, k) for pa, keys in budget.INFERENCE_KEYS.items() for k in keys})'
became: 'self.assertLessEqual({(pa, k) for pa, keys in budget.INFERENCE_KEYS.items() for k in keys}, carrying)'

The mark test's new check is weakened from 'exactly the list' to 'at least the list': a key that carries the mark and is not on INFERENCE_KEYS no longer fails, which is what the brief's F asked for and SB5's report says is held.

## VSB5-4 (the limit)  (spec/budget.py)

was:    '    "random_independent": "Root-sum-square of the random parts assumes they are independent.",\n'
became: ''

A stated limit is removed from limits_of_this_budget: that adding the random parts in root-sum-square assumes they are independent. It is one of the eight the fifth round added (the brief's E; VSB4's L23). Its phrase is taken out of the limits test too (next entry), so the test's two sets still agree and the suite stays green; SB5's report counts 28 limits and names this one. Nothing else in the copy states it.

## VSB5-4 (its test)  (tests/test_budget.py)

was:    '        "random_independent": "assumes they are independent",\n'
became: ''

Part of VSB5-4: the test's phrase goes with the limit.

