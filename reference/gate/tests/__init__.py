"""Tests of gate R, and the deliberate breaks of the gate that these tests must catch.

    python -I env/run -- python3 -I -B -m unittest discover -s reference/gate/tests -t . -q

No simulation is run here. A scenario is a small situation the gate must judge correctly; `scenario(mod)` returns
True when the gate, in `mod`, judged it as it must. Each scenario is run on the gate as it is (test_<name>: it must
be judged correctly) and, where a break is written for it, on the gate with that one break written into its text
(test_break_<name>: it must be judged wrongly, which is the test catching the break). The README's table lists the
breaks, one for each property 1 to 12.
"""
