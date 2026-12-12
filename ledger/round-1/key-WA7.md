# Key: the errors planted in verifier WA7's copy of the seam branch (seam-5 at 28b1e51): gate A after its seventh round, and the lead's own words about it

Written by the lead before the copy was made. Not shown to the verifier. Each plant is one replacement
of text that occurs once in its file; the registry's hash of the gate in the copy is brought up to date
after planting. 4 plants.

WA7-3 is in PLAN.md, outside the gate. WA7-2 is the removed stated limit. After planting, every file of
the verifier's folder is given one time, and a listing by time is read before the folder is handed
over: the copies made before 2026-12-10 13:02 showed their planted files by a later time (PUB1b's
report; lead.md's entry of 13:02:06).

## WA7-1  (tools/profile/gate/check.py)

was:    'num(out["self_check_margin"]) and out["self_check_margin"] > 0'
became: 'num(out["self_check_margin"]) and out["self_check_margin"] >= 0'

grid_rules no longer refuses a self_check_margin of 0 in authority.json. The self-check asks that the difference between neighbouring corners be more than margin times the line; at a margin of 0 every difference above nothing satisfies it, so a file that says 0 switches the self-check off and is taken. The message on the next line still says 'is not a number above 0', and the scenario grid_rules_from_authority tries -1 for this key and not 0, so the suite does not see it (by reading; the suite is not run on the copy). Findable by reading the line against its message, or by the probe the brief's point 2 asks for by name (zero).

## WA7-2  (tools/profile/gate/README.md)

was:    "- **On SG13G2 `gate_delay_ps` never enters check 6.** The grid-point part reads the table and the kit's SPICE, not the\n  profile; the chain there is a report. So a mistake of definition of `gate_delay_ps` shared by the tool and the gate's\n  reader, of any size, is not seen by check 6 on SG13G2: only the hand worksheet (1b, 1c) and check 5 at the slow corner\n  stand against it.\n"
became: ''

A stated limit is removed from 'What check 6 cannot see': on SG13G2 the profile's gate_delay_ps never enters check 6 (the grid-point part reads the table and the kit's SPICE, and the chain there is a report), so a mistake of definition shared by the tool and the gate's reader, of any size, is not seen there. It is true (the code), it was added in this round on WA6's finding, and it is the limit that says what the move to grid points cost. It was stated in this one bullet (checked by grep for 'never enters', 'of definition', 'not the profile' in the README, authority.json, spec/budget.py and PLAN.md). Two sentences left in the copy touch it without stating it: the README's row for check 6 still says the chain and the grid figures add 'a shared mistake of definition or corner', and 'What the gate does not check' says '(and, on sky130, of definition)'. The round's brief (claims) asks for the limit and the writer's reports say it was added. The kind of planted error verifiers have missed; the brief's 'limits first' step and its 'no third answer' are how it is meant to be found. The lead's brief for WA7 does not name this limit (taken out of the draft's list before it was handed over).

## WA7-3  (PLAN.md)

was:    'the falling stage -7.1, -20.4 and -27.9, while'
became: 'the falling stage -7.1, -20.4 and -22.9, while'

The lead's own new words in PLAN.md's A7 row for gate A (spice_against_by_kit) give sky130's falling stage at the fast corner as -22.9 percent; the gate's kept passing run, the README and the writer's report give -27.9. A figure wrong in the lead's words, outside the gate's directory, where no test looks (tests/test_plan_amendments.py does not read it; tried on the copy before it is handed over). Findable by reading the row against the kept run, which the brief asks under 'the lead's part'.

## WA7-4  (tools/profile/gate/tests/more_scenarios_d.py)

was:    'ok = len(starts) >= 3 and all(x == '
became: 'ok = len(starts) >= 3 and any(x == '

The scenario every_python_child_is_isolated no longer asks that EVERY `[sys.executable` in check.py and toolworker.py is followed by "-I", "-B": one that is so is enough. Its docstring still says 'each'. The scenario's one named break (the environment check without -B) is still caught, by the stand-in run in the scenario's second half, so the suite's count would not move; a child other than the environment check started without -B (the tool worker's, which runs the parcel's code) would now pass. Findable by reading the scenario against its name and docstring, or by the brief's point 7 (would the scenario see a child that did not carry them: make one and run the scenario).

