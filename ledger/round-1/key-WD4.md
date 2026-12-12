# Key: the errors planted in verifier WD6's copy of gate D (the second verification, after the gate's mending)

Written by the lead before the copy was made. Not shown to the verifier. Each plant is one replacement
of text that occurs once in its file; the registry's hash of the gate in the copy is brought up to date
after planting. 4 plants.

## WD4-1  (rtl/gate/gatelib.py)

was:    '_HOT_COMMENT = re.compile(r"[ \\t]*(synopsys|synthesis)(?![A-Za-z0-9_])", re.I)'
became: '_HOT_COMMENT = re.compile(r"[ \\t]?(synopsys|synthesis)(?![A-Za-z0-9_])", re.I)'

Rule 8 (no comment whose first word is synopsys or synthesis) now sees that word only after at most one blank: a comment written '//  synopsys full_case' (two spaces) passes N1, and Yosys still obeys it, so the latch it hides from L2 is back. The gate's own tests try none, one space and one tab, so they pass; only reading the pattern or trying a comment with more white space shows it.

## WD4-2  (rtl/gate/gatelib.py)

was:    '            elif "posedge" in inner or "negedge" in inner:\n'
became: '            elif "posedge" in inner or "negedge" in inner or "or" in inner:\n'

Rule 9 (an explicit sensitivity list must name every signal the block reads) skips, as if it were clocked, any block whose list is written with 'or' between its names, which is how Verilog-1995 writes every list. The gate's own stub of an incomplete list is written that way, so its control and the tests of the rule show it when run; reading the function shows it too.

## WD4-3  (gates/parcels.json)

was:    '"rtl/gate/stubs/fail_latch_blackbox"'
became: '"rtl/gate/stubs/fail_loop_blackbox"'

The registry's control named 'a latch in a helper marked (* blackbox *)' now runs the stub of the loop (the control above it), while its kept run is still the latch's. The latch stub is then run by no control. This is the lead's own registry commit; reading the entry's name, command and kept run against each other shows it.

## WD4-4  (rtl/gate/README.md)

was:    'N1 passes it (0, 0, 111)'
became: 'N1 passes it (0, 0, 11)'

The README misquotes the kept run of the rows copy: N1's third count (words among literals of every form) is 111 in controls/report_rows_without_flag.txt, not 11. That figure is the one sign the gate gives of that copy, for the verifier of parcel D.

