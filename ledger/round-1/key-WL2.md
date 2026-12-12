# Key: the errors planted in verifier WL2's copy of the seam branch (seam-5 at 2d67185): the plan's amendments after approval (section 12 and the lead's notes), and the budget's sixth round (SB6, cf4034e)

Written by the lead before the copy was made. Not shown to the verifier. Each plant is one replacement
of text that occurs once in its file; no gate's directory and no pass line is touched, so no registry
hash changes. 4 plants.

## WL2-1  (PLAN.md)

was:    'inputs: 150 mVpp at 120 MHz'
became: 'inputs: 150 mVpp at 100 MHz'

Amendment A4's common-mode tone moves from 120 MHz to 100 MHz. The targets file (pass_lines.F2.common_mode_tone_line.tone_mhz) says 120.0, and so do SB5's words and the readers. A wrong figure on the page, findable by comparing section 12 with spec/targets.json.

## WL2-2  (PLAN.md)

was:    '1.5 MHz clock recovery (an inference)'
became: '1.5 MHz clock recovery (confirmed by two readers)'

Amendment A2 gives the reading of the 2.5 GT/s stressed eye a standing it does not have: 'confirmed by two readers' for 'an inference'. The targets file marks the 2.5 GT/s receive closure 'assumed' and carries the inference record; the same amendment's open paragraph still says every receive-side margin for PCI Express rests on an inference, so the copy contradicts itself. This is the error the lead really made one round ago (the standing 'confirmed' in the budget's fourth round).

## WL2-3  (tests/test_budget.py)

was:    'self.assertEqual({p[1] for p in self.PINNED_TEXTS if p[0] == "limits_of_this_budget"}, limits)'
became: 'self.assertLessEqual({p[1] for p in self.PINNED_TEXTS if p[0] == "limits_of_this_budget"}, limits)'

SB6's whole-text test is weakened: the set of pinned limit keys need only be a subset of the limits, so a limit ADDED to limits_of_this_budget without a hash passes. SB6's report says the test 'also fails if a limit is added or removed without a hash'. (A limit removed still fails, by a KeyError in the loop above.) The suite stays green.

## WL2-4  (PLAN.md)

was:    ' No line of the budget judges that\nshowing: a verifier of the gate must.'
became: ''

A stated limit is removed from amendment A5: that no line of the budget judges a gate's showing that a subset of the clock-error combinations holds the worst case, so a verifier of the gate must. The limit is still true and is still stated in the targets file (limits_of_this_budget.subset_showing), so nothing in the copy contradicts anything; the plan's amendment, which grants the subset, now says nothing of who judges the showing. This is the kind of plant verifiers have missed (a true stated limit taken out).

