# Key: the errors planted in verifier WM6's copy of the seam branch (seam-5 at ed419bc): gate M after its sixth round

Written by the lead before the copy was made. Not shown to the verifier. Each plant is one replacement
of text that occurs once in its file; the registry's hash of the gate in the copy is brought up to date
after planting. 4 plants.

WM6-2 is the removed stated limit. The plants were tried first on a throwaway copy: the gate's own
tests pass with all four in, and the harness's --list finds every break's text once. After planting,
every file of the verifier's folder is given one time, and a listing by time is read before the
folder is handed over.

## WM6-1  (model/gate/check.py)

was:    '    "step_ui": ("a finite number above 0 and under 1", lambda v: lines_number(v) and v < 1),\n    "word_ui": ("a whole number of bit times, at least 1", lambda v: whole(v)),\n}'
became: '    "step_ui": ("a finite number above 0 and under 1", lambda v: lines_number(v) and v < 1),\n    "word_ui": ("a whole number of bit times, at least 1", lambda v: lines_number(v, 1.0, above=False)),\n}'

pass_lines.M.control_step_per_word.word_ui is no longer held to a whole number: any finite number of at least 1 is taken (2.5, or 8.0 written as a float), where the words beside the key and the README's sentence on the reading of the pass lines say 'its word a whole number'. The suite passes (tried): its test of the reading tries inf, nan, -1, 0, a string and null for the control's keys and no fraction. No break of the harness quotes this line. Findable by the probe the brief asks for (each key at both sides of its kind) or by reading CONTROL_KEYS against its own words.

## WM6-2  (model/gate/README.md)

was:    '- That the same seed gives the same result. The gate requires it of a model and does not check it.\n'
became: ''

A stated limit is removed from the README's list of what the gate does not see: the gate requires that the same seed give the same result and does not check it. It is true and was stated in this one line (grep for 'same seed' finds no other place in the README, and the README's own test of its limits does not hold this one). It was in the README before the round as well, so the common brief's comparison of the two READMEs' limits one by one finds it, as does a list of one's own. The kind of planted error verifiers have missed.

## WM6-3  (model/gate/README.md)

was:    'number is at most 2^53, past which'
became: 'number is at most 2^63, past which'

The README gives the largest whole number the setting's keys may hold as 2^63; the code's bound is 2^53 (BIGGEST = 2 ** 53 in check.py, the figure the writer's report gives), the largest a float holds exactly, which is the reason the sentence itself gives. Findable by the README against the code, which the brief asks for figure by figure.

## WM6-4  (tests/test_gate_m.py)

was:    '                           (lambda x: x > 0, "bool"), (lambda x: x.astype(object), "object")):'
became: '                           (lambda x: x.astype(object), "object")):'

SixthRound's test of a result that is not real numbers no longer tries an array of true and false: with the test of the child trying only a complex result, booleans are now held by no test in either place. The harness's two breaks of this guard (the kinds 'cUOb' let through) are still caught by the complex case, so its count does not move; a guard that let booleans through alone ('fiub') would pass the suite. The README says true and false are refused. Findable by reading the test against the README's list of kinds, or by a break of one's own that lets one kind through.

