# Key: the errors planted in verifier VSB4's copy of the seam branch (seam-5 at cdd3889): the budget's fourth round, the receive side per protocol. After planting, spec/targets.json is written again in the copy by its own spec/budget.py, so the copy agrees with itself; the budget's own tests pass on the copy (tried on a throwaway copy before this key was written)

Written by the lead before the copy was made. Not shown to the verifier. Each plant is one replacement
of text that occurs once in its file; no gate's directory is touched, so no registry hash changes
(the planting script stops if one does). 6 plants.

## VSB4-1 (the figure)  (spec/budget.py)

was:    '"common_mode_tone": {"mv_pp": 150.0, "mhz": 120.0,'
became: '"common_mode_tone": {"mv_pp": 100.0, "mhz": 120.0,'

The receiver test's common-mode tone becomes 100 mVpp; the readers (RP, VRP, VRP2) have 150 mVpp at 120 MHz at both rates, and the brief and SB4's report say 150. It is the new line for the sampler (pass_lines.F2.common_mode_tone_line): the sampler would be tried against two thirds of the tone. The file's own words beside the figure and in the line's rests_on still say 150, and the test that pins the line is changed with the figure (next entry), so the suite stays green.

## VSB4-1 (its test)  (tests/test_budget.py)

was:    'self.assertEqual(f2["common_mode_tone_line"], {"tone_mv_pp": 150.0, "tone_mhz": 120.0,'
became: 'self.assertEqual(f2["common_mode_tone_line"], {"tone_mv_pp": 100.0, "tone_mhz": 120.0,'

Part of VSB4-1: the test follows the wrong figure.

## VSB4-2 (the code)  (spec/budget.py)

was:    'loop_leaves = res_ui * f / math.hypot(f, fl)'
became: 'loop_leaves = res_ui * f / (f + fl)'

What a first-order loop leaves of the 33 kHz residual is no longer f / sqrt(f^2 + fl^2) but f / (f + fl): 0.00609 UI for 0.00619. Small, and the report's words (0.0062) and the brief's (about 0.006) do not betray it at two figures; the 'about' words and the loop question elsewhere in the file still give the root form. The test that pins the figure is changed with it (next entry). Only arithmetic of the verifier's own to three figures, or reading the line, shows it.

## VSB4-2 (its test)  (tests/test_budget.py)

was:    'ssc["tracking_for_reading_ii_to_close_ui_pp"]), (0.00619, 0.0237))'
became: 'ssc["tracking_for_reading_ii_to_close_ui_pp"]), (0.00609, 0.0237))'

Part of VSB4-2: the test follows the wrong figure.

## VSB4-3  (tests/test_budget.py)

was:    'se["stressed_eye"]["5"]["width_ui"] = 0.32 - 0.0460'
became: 'se["stressed_eye"]["5"]["width_ui"] = 0.32 - 0.0400'

The accepted side of the boundary test for 'the receive budget does not close' moves from 0.0460 under the eye's width to 0.0400: a refusal that wrongly fired anywhere between would pass the test. SB4's report gives the pair as 0.0462 refused, 0.0460 accepted.

## VSB4-4  (spec/budget.py)

was:    '    "behavioural_clock_and_package": "Whether a behavioural clock recovery or a behavioural package is applied to the eye "\n                                     "at the pins at 2.5 and 5.0 GT/s is not stated.",\n'
became: ''

A stated limit is removed from limits_of_this_budget: that the text does not say whether a behavioural clock recovery or package applies to the stressed eye at the pins at 2.5 and 5.0 GT/s. It is one of the ten limits the new test of stated limits does not hold (checked on a throwaway copy: the tests stay green), it is stated nowhere else in the file, SB4's report lists it (limit 5), and it is the same limit whose removal VRP missed in RP2's report. Nothing in the copy contradicts anything after the removal.

