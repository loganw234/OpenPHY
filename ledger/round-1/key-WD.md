# Key: the errors planted in verifier WD's copy of gate D

Written by the lead before the copy was made. Not shown to the verifier. Each plant is one replacement
of text that occurs once in its file; the registry's hash of the gate in the copy is brought up to date
after planting. 4 plants.

## WD-1  (rtl/gate/gatelib.py)

was:    'r[2] > sync_words'
became: 'r[2] > sync_words + 1'

The PRBS checker's sync line is off by one: a checker that first sets synced one word after the line (pass_lines.D.prbs_sync_words) is passed. Whether a kept run or the gate's tests show it was not tried by the lead.

## WD-2  (rtl/gate/gatelib.py)

was:    '        if r[1] != len(pos):\n'
became: '        if r[1] < len(pos):\n'

A checker that counts MORE errors than were injected is passed; only an undercount fails. The README's own control for this (a self-synchronising checker that counts one error up to three times) should then no longer fail, so a run of the controls should show it.

## WD-3  (rtl/gate/README.md)

was:    'within 8 words of reset'
became: 'within 16 words of reset'

The contract in the README gives the parcel twice the words the pass line gives (pass_lines.D.prbs_sync_words is 8). A parcel built to the README would fail the gate; a statement of the document the lines contradict.

## WD-4  (rtl/gate/check.py)

was:    '        elif r.returncode:\n'
became: '        elif r.returncode > 1:\n'

L2: a Yosys run that ends with exit code 1 and no latch message (which is how Yosys ends on an error, a failed check -assert among them) adds nothing to the failures, so the module is counted as read and synthesised cleanly. Whether a kept run or the gate's tests show it was not tried by the lead.

