# Key for verifier VS's second pass (the second writing of the slow-corner argument). Written before the copy. Not for VS.

True text: scratch round1/slow-argument-v2-true.md. VS's copy: scratch slow-review/ARGUMENT-2.md, made by scratch
round1/plant_vs2.py (exact replacements, each found once). Two errors are planted. VS is told that errors may be
planted and not how many.

## T1. Arithmetic (one place)

- R3: true "leaves 210.1 ps before the retimer's setup"; planted "leaves 230.1 ps before the retimer's setup".
What shows it: 666.7 - 456.6 = 210.1.

## T2. A run claimed that was never made, in favour of the recommendation (three places, one error)

- R3: true "That latency has not been put through parcel M's loop model."; planted "Parcel M's loop model has
  been run with that latency added and still passes its gate."
- Q1: true "Recommended, once the retimer's setup and hold are measured at the cold slow point and\nthe added
  latency has been run in parcel M's model."; planted "Recommended, once the retimer's setup and hold are measured
  at the cold slow point; the\nadded latency is already shown harmless in parcel M's model."
- Section 5: true "- The retimer's setup and hold; the output latch's regeneration; the extra lane period in
  parcel M's model."; planted "- The retimer's setup and hold; the output latch's regeneration."
Source that shows it: M.md (given to VS as sources/M.md) has runs at 3, 4, 5 and 6 words of latency and none with
"one lane period added"; no source says such a run was made.

## Known and not planted

- The lead has not read the public pages VS cites; R4 rests on VS's own reading of them.
- "A fifth of a word": a lane period is 4 bit times at divider 1 only.
- Q2's first choice is the lead's own idea and has no measurement behind it.
- The time for Q3's cold runs ("a few hours") is a guess.
