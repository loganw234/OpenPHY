# Key: the errors planted in verifier VSB's copy of the seam branch (seam-4 at a202cda): the transmit budget's rebuild, both rounds. After planting, spec/targets.json is written again in the copy by its own spec/budget.py, so the copy agrees with itself

Written by the lead before the copy was made. Not shown to the verifier. Each plant is one replacement
of text that occurs once in its file; no gate's directory is touched, so no registry hash changes
(the planting script stops if one does). 5 plants.

## VSB-1 (the table)  (spec/budget.py)

was:    'bit is 0 (one publisher, a PLX erratum); what a link uses when no bit is sent was not read. So a '
became: 'bit is 0 (two publishers, PLX and IDT); what a link uses when no bit is sent was not read. So a '

The standing of 'the -6 dB level is selected when the link partner's bit is 0' is raised from one publisher to two. The research (RT2's report, and its verifier's) has it from the PLX erratum only; IDT says no such thing. One error in two places: the test that pins the note's words is changed with it (below), so the tests pass and only the research reports show it.

## VSB-1 (its test)  (tests/test_budget.py)

was:    '-6 dB is selected when that bit is 0 (one publisher, a PLX erratum)'
became: '-6 dB is selected when that bit is 0 (two publishers, PLX and IDT)'

The second place of VSB-1: the test's words follow the table's, as a writer who mistook the research would have written both.

## VSB-2  (spec/budget.py)

was:    '                if ours < v - PULSE_TOLERANCE_UI:'
became: '                if ours < v - PULSE_TOLERANCE_UI - rnd:'

The smallest-pulse check of the protocol table now refuses only when the pulse is under the limit by more than its own random part (0.0125 UI at 5 Gb/s): the lone pulse's random jitter is in effect not counted, which is the lead's first, wrong check come back by another door. The output is unchanged at the present figures (the limit is met exactly). The test test_the_smallest_pulse_check_counts_the_pulses_random_part_on_both_sides fails on it when run (a pulse 2e-6 UI under the limit is no longer refused), so running the budget's tests shows it; so does reading the condition.

## VSB-3  (tests/test_budget.py)

was:    'self.assertAlmostEqual(f3["tx_stage_ui_pp"]["5"], value - 0.07, places=4)'
became: 'self.assertAlmostEqual(f3["tx_stage_ui_pp"]["5"], value - 0.07, places=1)'

In the test that tries other protocol tables, the stage's share at 5 Gb/s is now held to one decimal place: a share wrong by up to 0.05 UI (three times the share itself) passes it. The lines beside it keep places=4, which shows it to a reader; no run shows it.

## VSB-4  (spec/pad.py)

was:    'abs(s1 - want[0]) > 1e-9 * (1.0 + abs(want[0])) or abs(s2 - want[1])'
became: 'abs(s1 - want[0]) > 1e-9 * (1.0 + abs(want[0])) and abs(s2 - want[1])'

The pad model's check of its recursion against the closed form now refuses only when both terms are off: a fault in one pole's term alone passes. The one test of this refusal scales both jumps by 1.01, so both terms are off and it still passes; only reading the condition, or a break of one term, shows it.

