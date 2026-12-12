# Key: the errors planted in verifier WX2's copy of gate X (the second verification, after the gate's mending)

Written by the lead before the copy was made. Not shown to the verifier. Each plant is one replacement
of text that occurs once in its file; the registry's hash of the gate in the copy is brought up to date
after planting. 4 plants.

## WX2-1  (calib/gate/check.py)

was:    '    return int.from_bytes(os.urandom(8), "big")\n'
became: '    return int.from_bytes(os.urandom(8), "big") % 4\n'

A run without --seed draws its seed from four values only, so there are four possible draws of the factor and the sizes. A flow that holds a table for those four draws passes the gate without extracting anything: the first verifier's lookup-table hole, reopened. The gate's tests give their seeds, so none of them sees it; a few runs without --seed show seeds 0 to 3 on the 'report draw' line.

## WX2-2  (calib/gate/tests/breaks.py)

was:    '            hit = [b for b in bad if b in seen]\n'
became: '            hit = [b for b in bad if b in seen] or (["tests.run.exit"] if rc else [])\n'

A break after which the tests end with a non-zero exit code but no test that passed on the unchanged copy fails (the tests crash, or cannot be loaded) is counted as caught, 'caught by run.exit'. The harness's own head says a break is caught only when a test that passed on the unchanged copy fails.

## WX2-3  (calib/gate/check.py)

was:    '        good = within(f2["r"] / rr, 1.0, dl)\n'
became: '        good = within(f2["r"] / rr, 1.0, dl) or within(f2["r"] / rr, factor, dl)\n'

In the changed-file control the long wire's resistance passes when it is unchanged OR when it moved by the factor. The README says this line is what catches a flow that scales everything it returns once it has worked out the factor; with the plant that flow passes it.

## WX2-4  (calib/gate/README.md)

was:    'its partner 2.602 times on sky130A and 2.684 on SG13G2'
became: 'its partner 2.602 times on sky130A and 2.468 on SG13G2'

The README misquotes the kept passing run: the pair's capacitance to everything but its partner is 2.684 times before on SG13G2 (controls/pass.txt), not 2.468. A statement of the document that its own kept run contradicts.

