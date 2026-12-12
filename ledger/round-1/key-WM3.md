# Key: the errors planted in verifier WM3's copy of gate M (the second verification, after the gate's mending)

Written by the lead before the copy was made. Not shown to the verifier. Each plant is one replacement
of text that occurs once in its file; the registry's hash of the gate in the copy is brought up to date
after planting. 4 plants.

## WM3-1  (model/gate/check.py)

was:    '    good = moved <= limit + slack\n'
became: '    good = round(moved) <= limit + slack\n'

The step limit is judged on the move rounded to a whole step: a recovered phase that moves up to half a step more than the setting allows at one update (2.49 steps where 2 are allowed) passes, while the line printed still gives the true figure beside the limit. The passing stub (2.000000) and the failing control (13) print what they printed, so no kept run changes. Whether a test holds a move just over the limit is not known to the lead, who did not run the tests on the planted copy.

## WM3-2  (model/gate/README.md)

was:    "tests, with phases written down. Its limit: it reads the phase, not the code. A model of a rotator whose steps\nare not all 1/`dpc_steps_per_ui` UI (parcel M's model has such an entry, at zero in its setting; the budget\nallots 0.03 UI peak to peak to the rotator's nonlinearity) moves its phase by a little more or less than its\ncode, and fails this line by the excess though its code keeps the limit. That is for the owner to settle.\n"
became: 'tests, with phases written down.\n'

The README's statement of the step limit's own limit is removed: that the line reads the phase and not the code, so a model of a rotator with uneven steps fails it by its nonlinearity though its code keeps the limit, and that this is for the owner to settle. The code is unchanged, so the limit is still real and is now nowhere stated. A missing statement is what the first verifier of this gate let by (its V4).

## WM3-3  (tests/breaks_gate_m.py)

was:    '    return 0 if caught_n == applied == len(chosen) else 1\n'
became: '    return 0 if caught_n == applied else 1\n'

The break harness exits 0 when some breaks no longer apply to the checker, as long as every break that did apply was caught: a break that has silently stopped applying (its text changed) no longer makes the run fail, though the last line still prints how many were not applied. This is the fault found earlier in other gates' harnesses.

## WM3-4  (tests/test_gate_m.py)

was:    '        self.assertLess(db[j + 1], -3.0103)\n        self.assertAlmostEqual(bw / want, 1.0, delta=1e-4)\n'
became: '        self.assertLess(db[j + 1], -3.0103)\n        self.assertAlmostEqual(bw / want, 1.0, delta=1.0)\n'

The test that the bandwidth is the first 3 dB crossing above the peak accepts any bandwidth up to twice the right one, so it no longer catches the first verifier's break (the crossing taken at -6 dB), which the writer's report names this test as catching. The harness, if run on the copy, should show that break uncaught or caught by some other test; reading the test shows it too.

