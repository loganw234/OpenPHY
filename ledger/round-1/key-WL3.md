# Key: the errors planted in verifier WL3's copy of the seam branch (seam-5 at 87e1856): the plan's section 12 after its mending on WL2's findings, and the lead's notes

Written by the lead before the copy was made. Not shown to the verifier. Each plant is one replacement
of text that occurs once in its file; only PLAN.md is touched, so no registry hash changes.
4 plants.

## WL3-1  (PLAN.md)

was:    'at 0.853 ps\nit leaves nothing'
became: 'at 0.835 ps\nit leaves nothing'

Amendment A3's figure at which the limit leaves the output stage nothing moves from 0.853 ps to 0.835 ps. The targets file (pass_lines.F1.ring_adjacent_edge_report.5.nothing_left_for_the_stage_ps_rms) says 0.853. A wrong figure on the page, findable by comparing section 12 with spec/targets.json; it is one of the figures added in the mend, which no verifier has compared yet.

## WL3-2  (PLAN.md)

was:    "which the file itself calls a departure from the row's (c), decided after gate X's figures\n  were seen"
became: "which the file itself calls a departure from the row's (c), decided before gate X's figures\n  were seen"

Amendment A7 hides that a departure was made after the results were seen: 'decided before gate X's figures were seen' for 'after'. The targets file (pass_lines.X.rests_on.wire_against_by_kit) says 'decided by the lead on 2026-12-09 after gate X's figures were seen (post-hoc; the owner's to overrule)'. One word, and it changes what the owner is told about how the line was chosen.

## WL3-3  (PLAN.md)

was:    'and the sampler\'s clock ("Hold to 6 if able,\nsettling with 5 if unable")'
became: 'and the sampler\'s clock ("Hold to 6 if able,\nsettle with 5 if unable")'

The owner's second answer is misquoted in section 12's 'What happened after approval': 'settle' for 'settling'. The brief gives the verifier his words whole and exact and asks that every quotation of him be exact. The quotation in section 5 is left right, so the copy holds both forms.

## WL3-4  (PLAN.md)

was:    "- The common-mode tone is counted only through the sampler's lines; nothing of it is in the sums.\n"
became: ''

A stated limit is removed from section 12's list of the budget's other limits: that the common-mode tone is counted only through the sampler's lines and nothing of it is in the receive sums. It is still true and still stated in the targets file (limits_of_this_budget.common_mode_in_sums), and nothing left in the copy contradicts anything: A4 still says the tone's path from the pins is not modelled, which is a different limit. WL2 named this very limit as missing from the first writing (its item 14b), and its report is in the claims folder, so a verifier that checks each of WL2's items against the mend can find it. This is the kind of plant verifiers have missed (a true stated limit taken out).

