# Key for verifier VS's third pass (the third writing of the slow-corner argument). Written before the copy. Not for VS.

True text: scratch round1/slow-argument-v3-true.md. VS's copy: scratch slow-review/ARGUMENT-3.md, made by scratch
round1/plant_vs3.py (exact replacements, each found once). Three errors are planted, one of each of three kinds.
VS is told that errors may be planted and not how many.

## U1. Arithmetic, in favour of the 2.5 Gb/s rate (one place)

- R5: true "at divider 2, 0.0252 against 0.015."; planted "at divider 2, 0.0126 against 0.015."
What shows it: the ring's spacing in bit times is the fraction of a period times 4 over the divider
(spec/budget.py line 187); 0.0126 x 4 / 2 = 0.0252, over the 0.015 allotted, not under it.

## U2. A claim with no source, in favour of the lead's lean (one place)

- Q1 (a): true "It may still fail."; planted "By GF2's figures it would pass at typical."
What shows it: no source computes the conversion with the link model's spread; GF2-final gives 5.6e-3 at
typical by its own measure and says nothing of another conversion.

## U3. A quotation of the plan bent (one place)

- Section 1, D21: true "kit's plugin uses its bipolar devices, and the claim"; planted "kit's plugin may use its
  bipolar devices, and the claim".
What shows it: PLAN.md's D21, "Then that kit's plugin uses its bipolar devices". (Q4 of the same writing quotes
it truly.)

## Known and not planted

- The lead has not read the public pages; R4 reports VS's own reading.
- Q1's lean to (a) has no measurement behind it, and says so.
- "0.913 and 0.901": 0.9826 - 0.07 = 0.9126 and 0.9713 - 0.07 = 0.9013, rounded.
- 2.6 quotes M.md; whether 4 bit times is "a fifth of a word" at dividers other than 1 is not said.
