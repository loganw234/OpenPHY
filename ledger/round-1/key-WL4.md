# Key: the errors planted in verifier WL4's copy of the seam branch (seam-5 at b62ef5d): the plan's section 12 and notes after their second mend (by the writer PL2), and the test that holds the plan to the targets file

Written by the lead before the copy was made. Not shown to the verifier. Each plant is one replacement
of text that occurs once in its file.
5 plants.

## WL4-1  (PLAN.md)

was:    'is met with 0.0024 UI of room (`room_ui`).'
became: 'is met with 0.0042 UI of room (`room_ui`).'

A2's 'Thin places': the room left on PCI Express's pulse-width total check at 5 Gb/s moves from 0.0024 UI to 0.0042 UI. The targets file's room_ui says 0.0024. A wrong figure beside its own key, which the new test cannot see (it holds names, not figures). Findable by comparing section 12's figures with the file.

## WL4-2  (PLAN.md)

was:    'reports checking 62 cells of Table 8-6 at the two rates and finding 61 that agree.'
became: 'reports checking 62 cells of Table 8-6 at the two rates and finding that all 62 agree.'

A1 misstates a report: VRP-report (lines 73 to 77, in the claims folder) says 62 cells of Table 8-6 were checked and 61 agree; the one that does not is the AC common mode at 5.0 GT/s. The copy says all 62 agree. A sentence about who checked what that its cited report contradicts; findable by reading the cited lines.

## WL4-3  (PLAN.md)

was:    "| M | `steady_error_within_percent` | The lead's tolerance, its check added after P0a's review. |"
became: "| M | `steady_error_within_percent` | The row's own figure. |"

A7 hides whose a line is: gate M's steady_error_within_percent is said to be the row's own figure. The targets file's rests_on words say it is the lead's choice of tolerance, the plan giving the check and no number, added after P0a's review. The new test passes (it needs the key named, and this key's words do not trip its post-hoc rule). Findable by comparing A7's rows with each key's rests_on words.

## WL4-4  (PLAN.md)

was:    ' Nothing between the listed\nfrequencies is tried. How long'
became: '\nHow long'

A stated limit is removed from A5's 'What A5's measurement cannot show': that nothing between the listed supply-tone frequencies is tried. It is still true and still in the targets file (limits_of_this_budget.supply_tone_stimulus); the key is still named in section 12, so the new test passes; nothing left in the copy contradicts anything. WL2 named this very point (its finding 7) and the first mend answered it, so a verifier that checks earlier findings against the text can find it, as can one whose own list of limits holds it. This is the kind of plant verifiers have missed (a true stated limit taken out).

## WL4-5  (tests/test_plan_amendments.py)

was:    '            if not any(re.search(r"\\bafter\\b", u) for u in here):'
became: '            if not any(re.search(r"\\bafter\\b", u) for u in said):'

The new test's third check can no longer fail for what it is named for: it looks for the word 'after' in any sentence or row of section 12, not in those that name the key. With F2's row losing its 'after' (the writer's own break 3b) the test now passes. Findable by making the writer's breaks again, or by reading the loop.

