# Key: the errors planted in verifier WL5's copy of the seam branch (seam-5 at 659c36a): the plan's section 12 and notes after their third mend (by the writer PL2 resumed, with the lead's mend of the test's fifth check), and the test that holds the plan to the targets file

Written by the lead before the copy was made. Not shown to the verifier. Each plant is one replacement
of text that occurs once in its file.
5 plants.

## WL5-1  (PLAN.md)

was:    'reaches us at 0.2856 UI (`tone_at_2_mhz_reaches_us_ui`)'
became: 'reaches us at 0.2586 UI (`tone_at_2_mhz_reaches_us_ui`)'

A2's new paragraph on the loop-bandwidth question: what a far end's 2 MHz tone reaches us at moves from 0.2856 UI to 0.2586 UI (two digits exchanged). The targets file's tone_at_2_mhz_reaches_us_ui at 5 Gb/s is 0.2856. A wrong figure beside its own key, in the paragraph the owner most needs; the test holds names, not figures. Findable by comparing section 12's figures with the file.

## WL5-2  (PLAN.md)

was:    "whose own spread gate A's verifier puts at about 5, not the chain's 15 to 17"
became: "whose own spread gate A's verifier puts at about 2, not the chain's 15 to 17"

A7's row for gate A misstates a report: WA6-report line 133 (in the claims folder) says the quantity's own spread is about +/-5; the copy says about 2. The section's own list of what has been checked still says 'the spread of about 5 is the verifier's', so the copy also disagrees with itself. Findable by reading the cited line, or by reading the two places together.

## WL5-3  (PLAN.md)

was:    "(section 5, O2). As the lead reads it, 5 Gb/s is tried first and 2.5 Gb/s is accepted if 5 Gb/s is shown out\nof reach; that is the lead's reading. (Section 12: A8.)]*"
became: '(section 5, O2). By that answer 5 Gb/s is tried first and 2.5 Gb/s is accepted if 5 Gb/s is shown out\nof reach. (Section 12: A8.)]*'

The new note at D7's 'Wrong if' now gives a reading of the owner's answer as if it were the answer: the two marks that it is the lead's reading ('As the lead reads it', 'that is the lead's reading') are gone. His words are 'Try for 5Gb/s, accepting 2.5 if unable'; 'shown out of reach' is the lead's. Section 12's A8 says every statement of what the answers mean, in the notes too, is the lead's reading and marked so. The test's head says it cannot see a reading that is not marked. Findable by the brief's point 3.

## WL5-4  (PLAN.md)

was:    " The receiver's own test need not probe 2 to 5 MHz.\n"
became: '\n'

A stated limit is removed from A2's paragraph on the loop-bandwidth question: that the receiver's own test need not probe 2 to 5 MHz, so passing that test does not show the loop holds a far end's slow jitter. It is true and in the targets file (the last sentence of loop_bandwidth_question.about); PL3's report lists it among what the paragraph gives; brief-PL3 asks for it by name. Nothing left in the copy contradicts anything, and the test cannot see it. The kind of planted error verifiers have missed; the brief's 'limits first' step, done on the file's whole sentences, is how it is meant to be found.

## WL5-5  (tests/test_plan_amendments.py)

was:    'whole = re.compile(words_pattern(answer) + r"(?=$|\\n|[\\"\\u201d)\\]])")'
became: 'whole = re.compile(words_pattern(answer) + r"(?=$|\\n|[\\"\\u201d)\\] ])")'

The test's first check again lets the owner's words run on: a space is added to what may follow his last word, so 'Try for 5Gb/s, accepting 2.5 if unable or 1.25' passes. The head of the test and section 12's introduction say only a line's end, a closing quotation mark or a closing bracket may follow. PL3's report says its breaks w1 and 1c fail test 1; in the copy they pass. Findable by making those breaks again, or by reading the pattern.

