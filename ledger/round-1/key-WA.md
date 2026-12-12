# Key: the errors planted in verifier WA's copy of gate A

Written by the lead before the copy was made. Not shown to the verifier. Each plant is one replacement
of text that occurs once in its file; the registry's hash of the gate in the copy is brought up to date
after planting. 3 plants.

## WA-1  (tools/profile/gate/check.py)

was:    '                ok = ok and abs(d2) <= line\n'
became: '                ok = ok or abs(d2) <= line\n'

Check 5 at the slow corner: the profile's gate delay passes if it agrees with EITHER the gate's own reader OR the hand worksheet; it must agree with both. The hand worksheet is the one reference that does not share the reader's code, and it no longer binds. Nothing printed in a kept passing run changes.

## WA-2  (tools/profile/gate/check.py)

was:    '                ok = abs(off) <= line\n'
became: '                ok = off <= line\n'

Check 6 (the SPICE line) is one-sided: a profile whose delay is far ABOVE the SPICE chain's (the chain reads low against it, by any amount) passes. The gate's own tests may show it (the lead did not run them on the copy).

## WA-3  (tools/profile/gate/README.md)

was:    "not named there is held to the plan's 15, and gf180mcuD is reported only)"
became: "not named there is held to the plan's 15, and gf180mcuD and sky130A are reported only)"

The README says sky130A's SPICE comparison has no line. authority.json's spice_report_only names gf180mcuD alone, and the gate holds sky130A to the plan's 15.

