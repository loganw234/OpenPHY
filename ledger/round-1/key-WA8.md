# Key: the errors planted in verifier WA8's copy of the seam branch (seam-5 at ae11624): gate A after its eighth round

Written by the lead before the copy was made. Not shown to the verifier. Each plant is one replacement
of text that occurs once in its file; the registry's hash of the gate in the copy is brought up to date
after planting. 4 plants.

WA8-2 is the removed stated limit; the README keeps its line count (the next bullet is split), so the
lines the writer's report cites stay right but for the one it gives for this limit. The registered hash
in the copy is the planted gate's, and the writer's own hash is taken out of the verifier's copy of the
writer's report (marked). WA8-1 is in a function the round did not change, which the README names as
reached by no scenario. The plants were tried first on a throwaway copy (the ledger's entry beside this
key's hash gives what the gate's scenarios said with all four in). After planting, every file of the
verifier's folder is given one time, and a listing by time is read before the folder is handed over.

## WA8-1  (tools/profile/gate/check.py)

was:    'range(pl, nl - 1) if re.match(r"^\\s*pin\\s*\\(", lines[i])'
became: 'range(pl, nl - 1) if re.match(r"^pin\\s*\\(", lines[i])'

confirm_pin_place no longer sees another pin between the pin line and the quoted capacitance unless that pin's line starts in the first column: the pattern lost its leading white space, and every pin line of the kits' Liberty files is indented. So a worksheet in authority.json that quotes the capacitance of a later pin of the same cell under an earlier pin's name is taken as in place, where the function's docstring and its own message say 'no other cell or pin starts between them'. Not visible on today's authority.json (the refusal does not fire on a right worksheet) nor in any kept run, and no scenario reaches this refusal: the README's 'Untested, by name' list says so of confirm_pin_place's five refusals. The round did not change this function. Findable by reading the function against its docstring and against the pattern two lines above it (the cell's keeps its white space), or by a probe with a made-up file in which a second pin stands between.

## WA8-2  (tools/profile/gate/README.md)

was:    "- A lookup exactly at the end of an axis (the gate asks inside, just beyond by 1 percent, and far beyond by a factor of 1.5 to 2 or by a half; the point at the end itself is not asked).\n- The gate's own SPICE chain is one structure (a chain of nine, fanout four, 50 percent thresholds, the kit's schematic\n  cell netlist without wire parasitics): not a layout, not a different slew or fanout, not the cells' power or noise.\n"
became: "- The gate's own SPICE chain is one structure (a chain of nine, fanout four, 50 percent thresholds, the kit's schematic\n  cell netlist without wire parasitics):\n  not a layout, not a different slew or fanout, not the cells' power or noise.\n"

A stated limit is removed from 'What the gate does not check': a lookup exactly at the end of an axis is never asked (check 2 asks inside, just beyond by 1 percent and far beyond), so a tool that refuses the last entry itself, or takes a point just past it as the last entry by a comparison written the wrong way at the equal case, is not seen there. It is true of check 2's cases and was stated in this one line (checked by a search of the README, authority.json and check.py for 'end of an axis' and 'end itself'). The next bullet's second line is split in two so that the README keeps its 631 lines and every line the writer's report cites below it stays where the report says. The writer's report lists the limit as its item 16, 'Stated, README line 378': in the copy line 378 is the next bullet. The limit stood in the round before too (line 315 of the README under before\), so a comparison with before\ shows it gone. Nothing left in the copy contradicts anything. Meant to be found by the 'limits first' step with its 'no third answer', by the report's list checked item by item, or by the comparison with before\.

## WA8-3  (tools/profile/gate/README.md)

was:    'slow passes for f from 0.8782 to 1.1615'
became: 'slow passes for f from 0.8728 to 1.1615'

The README's room for the slow corner's scaled tables begins at 0.8728; tests/room.py prints 0.8782, the writer's report says 0.8782, and the same paragraph gives round 7's figure for the grid part alone as 0.878. Two digits exchanged, half a point kinder to the gate's reach than it is. Findable by running room.py (seconds, no simulation), or by the README against the report or against its own next lines.

## WA8-4  (tools/profile/gate/tests/more_scenarios_d.py)

was:    '("sweep", [0.0, 1.0, nan]), ("sweep", [0.0] + [0.5 * i for i in range(1, 21)]), ("sweep", "0, 1, 2")):'
became: '("sweep", [0.0, 1.0, nan]), ("sweep", "0, 1, 2")):'

The scenario grid_rules_from_authority no longer tries a sweep of 21 multiples: it was the only case in the suite of a sweep longer than the 20 the rule takes (the 20-entry sweep is still tried as taken). No break of the harness names the upper bound on the sweep's length (the breaks are of its lower bound, its start, its strict rise and its last multiple), so the harness's count does not move; with `<= 20` taken out of `3 <= len(sw) <= 20` the suite would pass (by reading, not by a run). The README's table of what each value takes says '3 to 20'. Findable by reading the scenario case by case against that table, or by a break of one's own of the upper bound that nothing catches.

