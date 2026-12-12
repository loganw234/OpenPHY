# Key: the errors planted in verifier WA6's copy of gate A (the second verification, after the gate's mending)

Written by the lead before the copy was made. Not shown to the verifier. Each plant is one replacement
of text that occurs once in its file; the registry's hash of the gate in the copy is brought up to date
after planting. 4 plants.

## WA6-1  (tools/profile/gate/check.py)

was:    '    if held and not abs(dv) > line:'
became: '    if held and not abs(dv) > line / 2:'

The grid points' neighbour self-check (the gate's own test that the line can tell a corner's table from its neighbour's) now says NO PASS only when the smallest difference is under half the line: a kit whose neighbouring corners differ by 10 percent at the grid points is held at 15 and passes, though the line cannot tell its corners apart. The report line above still prints the line as it is. This is the check that stands behind the lead's choice of comparison after results were seen. Reading the condition shows it; the gate's own break list anchors on this line, so its suite, if run, stops on a break whose text is no longer found.

## WA6-2  (tools/profile/gate/gridpoint.py)

was:    'TUNE_WITHIN = 1.0 '
became: 'TUNE_WITHIN = 3.0 '

The driver's edge at the cell's input may now be 3 percent from the table entry's slew and the entry still counts as reached; the comment on the same line, the module's head and the README say within 1 percent. Entries are then compared with the table at an edge that is not the table's. Reading the line against its own comment shows it; a fresh run of the passing stub may print other tuning figures than its kept run; the gate's break list anchors on this text too.

## WA6-3  (tools/profile/gate/tests/more_scenarios_d.py)

was:    '{(ss, 5): (-16.0, True)}'
became: '{(ss, 5): (16.0, True)}'

The scenario that holds the grid-point line no longer has a case below the table (an entry 16 percent under), only cases above it: its own words say 'within the line on both sides'. The break 'the grid comparison is one-sided' is then caught by nothing, which the suite, if run, reports as a break not caught. Reading the scenario against its docstring shows it.

## WA6-4  (tools/profile/gate/README.md)

was:    "- A shared mistake smaller than check 6's room. For a tool that passes check 5 the SPICE figures do not depend on the\n  tool; what check 6 adds is a shared mistake of definition or corner, and it cannot see one smaller than the room\n  between its line and the kit's own disagreement: SG13G2 at the grid points 10.2 points one way and 11.8 the other,\n  sky130 on the chain 11.3 and 1.6, gf180mcu none (reported only).\n"
became: ''

A stated limit is removed from 'What the gate does not check': that check 6 cannot see a shared mistake of definition or corner smaller than the room between its line and the kit's own disagreement (SG13G2 10.2 and 11.8 points; sky130 11.3 and 1.6; gf180mcu none). The code is unchanged, so the limit is still real and is now stated nowhere: nothing in the copy contradicts anything. The kind of planted error the one miss so far was (WM3-2). Only asking what room the line leaves, from the kept run's own figures, shows it.

