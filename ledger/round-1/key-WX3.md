# Key: the errors planted in verifier WX3's copy of gate X (the second verification, after the gate's mending)

Written by the lead before the copy was made. Not shown to the verifier. Each plant is one replacement
of text that occurs once in its file; the registry's hash of the gate in the copy is brought up to date
after planting. 4 plants.

## WX3-1  (calib/gate/check.py)

was:    '        moved = within(ad / a, fo, dl)'
became: '        moved = within(ad / a, fo, dl) or within(ad / a, factors["area"], dl)'

The plate per area may now move by the area kind's factor instead of the overlap kind's: a flow that multiplies the plate by the wrong kind's factor (which is what the lead's brief first asked for, by mistake) passes the changed-file control's first check. The line printed still says 'the overlap kind's'. Reading the condition shows it; a test that moves the plate by the area kind's factor and expects a failure shows it if there is one.

## WX3-2  (calib/gate/README.md)

was:    "   by the perimeter kind's factor alone would stay within the line."
became: "   by the perimeter kind's factor alone would still miss the line at most draws."

Under 'What the gate cannot see', the third stated limit is turned into a reassurance. With the area part at 4.3 to 6.6 percent of a wire and the factors between 1.50 and 3.00, a wire moved by the perimeter kind's factor alone is off by at most a few percent, inside the line of 10: it stays within the line at every draw, as the writer's report says. Only the arithmetic, or trying such a flow, shows it.

## WX3-3  (calib/gate/tests/test_gate.py)

was:    '                self.assertGreaterEqual(round(b - a, 9), 0.30, (seed, fs))'
became: '                self.assertGreaterEqual(round(b - a, 1), 0.30, (seed, fs))'

The test that any two kinds' factors are at least 0.30 apart now rounds the gap to one decimal place before it compares: a gap of 0.26 passes as 0.3. The draw is unchanged, so the test passes; a draw spaced 0.26 apart would pass it too. Reading the test shows it; so does a break of the spacing to 0.26.

## WX3-4  (calib/gate/tests/breaks.py)

was:    '            if hit:\n                caught += 1'
became: '            if hit or rc != 0:\n                caught += 1'

The break harness now counts a break as caught whenever the tests' exit code is not 0, whether or not a test that passed on the unchanged copy failed: a break that only crashes the suite (which the head of the file says is not a catch) is counted in the last line's total while its own line still says NOT CAUGHT. The writer's report says this case is 'believed from the code, not tested by a break'. Reading the harness shows it; no test of the harness does.

