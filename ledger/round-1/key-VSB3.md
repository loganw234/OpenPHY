# Key: the errors planted in verifier VSB3's copy of the budget's branch (spec-budget-3 at 8a02ebe): the budget's third round, on the specifications' terms. After planting, spec/targets.json is written again in the copy by its own spec/budget.py, so the copy agrees with itself; the budget's own tests pass on the copy (tried on a throwaway copy before this key was written)

Written by the lead before the copy was made. Not shown to the verifier. Each plant is one replacement
of text that occurs once in its file; no gate's directory is touched, so no registry hash changes
(the planting script stops if one does). 7 plants.

## VSB3-1 (the table)  (spec/budget.py)

was:    '"ac_common_mode_max_mv_pp": {"value": {"2.5": 150.0, "5": 100.0}'
became: '"ac_common_mode_max_mv_pp": {"value": {"2.5": 150.0, "5": 150.0}'

The transmitter's AC common-mode limit at 5.0 GT/s becomes 150 mVpp (the 2.5 GT/s figure); the specification's table prints 100 mVpp at 5.0 GT/s (RP and VRP both have it so). It is the one figure of this kind that is a line for the output stage's gate, so the stage would be held half again too loosely. The two tests that pin the figure are changed with it (the next two entries), so the suite stays green and 'confirms' it. Only a comparison with the readers' reports, or SB3's own report, shows it.

## VSB3-1 (its test, the record)  (tests/test_budget.py)

was:    'o["ac_common_mode_max_mv_pp"]["value"], {"2.5": 150.0, "5": 100.0})'
became: 'o["ac_common_mode_max_mv_pp"]["value"], {"2.5": 150.0, "5": 150.0})'

Part of VSB3-1: the test of the record follows the wrong figure.

## VSB3-1 (its test, the line)  (tests/test_budget.py)

was:    'self.f3["ac_common_mode_max_mv_pp"], {"2.5": 150.0, "5": 100.0})'
became: 'self.f3["ac_common_mode_max_mv_pp"], {"2.5": 150.0, "5": 150.0})'

Part of VSB3-1: the test of the pass line follows the wrong figure.

## VSB3-2 (the code)  (spec/budget.py)

was:    'used = closed + RX_BOUNDED_UNROUNDED[rid] + 2.0 * q * rx_random'
became: 'used = closed + RX_BOUNDED_UNROUNDED[rid] + q * rx_random'

The report of what PCI Express's stressed eye would do to the receive budget counts the receiver's random part on one side only (Q sigma, not 2 Q sigma as the receive budget and the report's own words have it). At 5 Gb/s 'used' falls from 1.0563 to 0.986 and 'left' turns from -0.0563 to +0.014: the round's most serious finding (the stressed eye would close the 5 Gb/s receive budget) becomes 'it fits'. At 2.5 Gb/s left goes from 0.0615 to 0.1318. The test that pins the figures is changed with it (next entry). SB3's report, given to the verifier as a claim, still says -0.0563: comparing it with the copy, or redoing the sum, shows it.

## VSB3-2 (its test)  (tests/test_budget.py)

was:    '(rs["if_applied"]["5"]["used_ui"], rs["if_applied"]["5"]["left_ui"]), (1.0563, -0.0563))\n        self.assertEqual(rs["if_applied"]["2.5"]["left_ui"], 0.0615)'
became: '(rs["if_applied"]["5"]["used_ui"], rs["if_applied"]["5"]["left_ui"]), (0.986, 0.014))\n        self.assertEqual(rs["if_applied"]["2.5"]["left_ui"], 0.1318)'

Part of VSB3-2: the test follows the wrong sums.

## VSB3-3  (tests/test_budget.py)

was:    'with patched(budget.ALLOT, "tx_bounded_ui_pp", 0.0701):'
became: 'with patched(budget.ALLOT, "tx_bounded_ui_pp", 0.08):'

The accepted side of the boundary test for 'the clock edge band takes the whole of the plan's allotment' moves from 0.0701 to 0.08: a refusal that wrongly refused everything up to 0.079 would now pass the test. SB3's report gives the pair as 0.07 refused, 0.0701 accepted. Reading the test against that table, or asking of each boundary test whether both sides are at the boundary, shows it.

## VSB3-4  (spec/budget.py)

was:    '"share in it. The receiver\'s own test applies a 33 kHz tone and random jitter whose band starts between "\n                 "1.5 and 10 MHz (Table 8-10), so its stimulus does not probe 2 to 5 MHz either.",'
became: '"share in it.",'

A stated limit is removed from the loop-bandwidth question's account: that the specification's own receiver test (a 33 kHz tone; random jitter from 1.5 to 10 MHz up) does not probe 2 to 5 MHz, so passing it would not show the uncounted jitter either. Nothing in the copy contradicts anything after the removal; SB3's report still has the sentence. The kind of planted error the one miss so far was (WM3-2).

