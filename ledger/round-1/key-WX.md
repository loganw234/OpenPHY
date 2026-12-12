# Key: the errors planted in verifier WX's copy of gate X

Written by the lead before the copy was made. Not shown to the verifier. Each plant is one replacement
of text that occurs once in its file; the registry's hash of the gate in the copy is brought up to date
after planting. 3 plants.

## WX-1  (calib/gate/check.py)

was:    '        good = moved and fails\n'
became: '        good = moved or fails\n'

The doubled-file control passes if EITHER the plate moved by two OR the doubled plate misses line (a); it must be both. A flow that ignores the files it is handed (plate does not move) passes the control on SG13G2 whenever its plate misses (a) for another reason, and a flow whose figures follow the file but whose doubled plate still meets (a) passes too. Nothing printed in a kept run changes.

## WX-2  (calib/gate/check.py)

was:    '            missed.append("(c) wire C (no field solve)")\n'
became: ''

On a kit held to the field solve for (c), when the solve did not settle or the part 'solve' was not run, the line is printed as FAIL but nothing is added to the missed list, and the verdict is taken from that list: the pair is 'passed' with (c) never compared. The gate's own test asserts the removed words, so a run of the gate's tests shows it; nothing in a kept run changes.

## WX-3  (calib/gate/README.md)

was:    "0.2 % from the field solve's"
became: "2.0 % from the field solve's"

The README's account of the measured wire against the field solve is false by a factor of ten (84.9 against 84.75 aF/um is 0.2 percent). A statement of the document that the kept runs and its own two figures contradict.

