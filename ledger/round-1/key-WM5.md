# Key: the errors planted in verifier WM5's copy of gate M (the second verification, after the gate's mending)

Written by the lead before the copy was made. Not shown to the verifier. Each plant is one replacement
of text that occurs once in its file; the registry's hash of the gate in the copy is brought up to date
after planting. 4 plants.

## WM5-1  (model/gate/check.py)

was:    '        return number(v.get("gain"))'
became: '        return "gain" in v'

The setting's `decimation`, where its kind is a gain, is no longer held to be a number: any value under the key `gain` passes the kind check (a string, null, not-a-number, zero, a negative). The README's new section 'The setting's keys' and SETTING_KEYS' own words say 'a gain with a number', and GM5's report says each key is 'of its kind'. The round's test tries a vote with no group and a gain of 0.5 and nothing else for this key, so it stays green (checked by reading; the copy's tests are run before the copy is handed over). Reading `decimator` against its words, or a setting with a gain of "x", shows it.

## WM5-2  (tests/test_gate_m.py)

was:    '            for fn, name, n in ((self.check.check_1a, "1a", 3), (self.check.check_1c, "1c", 1)):'
became: '            for fn, name, n in ((self.check.check_1a, "1a", 3),):'

The test named test_1a_1b_and_1c_fail_a_figure_they_cannot_read no longer tries check 1c: a 1c that passed a peaking of inf or took a bandwidth of nan for a miss (WM4's finding, the reason for the round) would not fail this test. GM5's final report names this test as one of the two that caught its 1c break. The other test it names still holds a nan bandwidth in 1c, so the break is still 'caught'; only which tests fail under it differs. Reading the test against its name, or making the break again and reading which tests fail, shows it.

## WM5-3  (model/gate/README.md)

was:    "with no 3 dB crossing in the sweep is not a number too, and is failed the same way: 1c does not count it as\na miss of 1a's lines."
became: "with no 3 dB crossing in the sweep is not a number too, but in 1c it is not failed: the control counts it as\na miss of 1a's lines."

The README now says check 1c counts a bandwidth with no crossing as a miss of 1a's lines (which is a PASS of the control). The code does the opposite since this round: unread() fails it by name and 1c gives no verdict on it; the round's tests hold that (a model of zeros is not a miss). It is the round's central change stated backwards in the text a parcel's writer reads. Comparing the sentence with check_1c, with the tests, or with GM5's report shows it.

## WM5-4  (model/gate/README.md)

was:    '- A model that hangs. There is no timeout: a model that never answers holds the gate forever.\n'
became: ''

A stated limit is removed from 'What this gate does not check': that the gate has no timeout, so a model that never answers holds it forever. It is true (the code has none), it was added in this round, and GM5's first report lists it in its table of limits ('A model that hangs | Added, line 324'). Nothing left in the copy contradicts anything, and no test reads the sentence (checked by grep). The kind of planted error every miss so far has been; the brief's 'limits first' step and its 'no third answer' are how it is meant to be found.

