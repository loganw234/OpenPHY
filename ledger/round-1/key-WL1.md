# Key: the errors planted in verifier WL1's copy of the seam branch (seam-3 at fbd712e): the lead's own writing

Written by the lead before the copy was made. Not shown to the verifier. Each plant is one replacement
of text that occurs once in its file; no gate's directory is touched, so no registry hash changes
(the planting script stops if one does). 4 plants.

## WL1-1  (PLAN.md)

was:    '> Try for 5Gb/s, accepting 2.5 if unable\n'
became: '> Try for 5Gb/s, accepting 2.5 if needed\n'

The owner's answer on the first rate is quoted with one word changed ('if needed' for 'if unable'). His words set the standard on which 2.5 Gb/s may be taken without asking him again; 'needed' is a looser word than he used. Only the owner's own message (in the session's transcript) shows it.

## WL1-2  (PLAN.md)

was:    '(1.25 GHz, 400 ps to resolve)'
became: '(1.25 GHz, 416.7 ps to resolve)'

The time the sampler has to resolve at the clock of 5 Gb/s is misstated: half a period of 1.25 GHz is 400 ps (as 333.3 ps is half a period of 1.5 GHz, in the same sentence). Arithmetic shows it.

## WL1-3  (gates/parcels.json)

was:    '      "work": "rtl/enc8b10b.v",\n      "in_image": true,\n'
became: '      "work": "rtl/enc8b10b.v",\n'

Gate D's registry entry no longer says the gate runs in the pinned image (the entries of gates A and X still do), so the one command does not ask for the pinned environment on gate D's account and a run outside the image could say gate D passes. Reading the registry entry against its neighbours, or against how gates/run uses in_image, shows it. The lead did not run the one command on the planted copy: whether its registry check objects is not known.

## WL1-4  (PLAN.md)

was:    "*The lead's reading, which is the lead's and not the owner's:* F2's row stands as written."
became: "F2's row stands as written."

The mark that the paragraph after the owner's second answer is the lead's reading, not the owner's, is removed: the step down to 1.25 GHz 'without a further word of his' then reads as part of what he said. The first answer's reading still carries its mark, which is how a reader would notice the other is missing; the owner's own message shows he said one line.

