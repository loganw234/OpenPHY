"""The ideal eight-phase source: what parcel F4's rotator is fed until parcel F1's ring exists.

The lead's. The number of phases, their spacing, the frequencies and the edge time all come from
spec/targets.json (stand_ins.ideal_phase_source); nothing about the source is decided here.

    from sim import phases
    lines = phases.netlist(targets, 1.25)        # SPICE lines; nodes ph0 .. ph7, between 0 and {vdd}

Each phase is a trapezoid: it rises through half the supply at k/8 of a period after the start, for phase k,
and has a duty cycle of one half at that level. An error can be asked for on purpose, for a gate's control:
`late_ps` moves chosen phases, and `duty` changes every phase's duty cycle.
"""


def spec(targets):
    src = targets["stand_ins"]["ideal_phase_source"]
    if src["phases"] * src["spacing_deg"] != 360.0:
        raise ValueError("the targets file's phase source does not go once round: %s phases of %s degrees"
                         % (src["phases"], src["spacing_deg"]))
    return src


def netlist(targets, freq_ghz, late_ps=None, duty=0.5, node="ph", supply="vdd", start_periods=0.25):
    """SPICE lines for the source at one of the targets file's frequencies."""
    src = spec(targets)
    if not any(abs(freq_ghz - f) < 1e-12 for f in src["frequencies_ghz"]):
        raise ValueError("%g GHz is not one of the targets file's frequencies for the phase source (%s)"
                         % (freq_ghz, src["frequencies_ghz"]))
    if not 0.0 < duty < 1.0:
        raise ValueError("a duty cycle of %r is not between 0 and 1" % duty)
    late_ps = late_ps or {}
    n = int(src["phases"])
    period = 1000.0 / freq_ghz                       # ps
    edge = src["edge_time_of_period"] * period
    high = duty * period - edge                      # time at the top; the half-supply crossings are duty x period apart
    if high <= 0:
        raise ValueError("the duty cycle leaves no time at the top")
    lines = ["* ideal %d-phase source, %g GHz, period %.4f ps, edges %.4f ps (sim/phases.py from spec/targets.json)"
             % (n, freq_ghz, period, edge)]
    for k in range(n):
        if k not in late_ps and str(k) in late_ps:
            raise ValueError("late_ps is keyed by phase number, not by text")
        cross = (start_periods + k / float(n)) * period + late_ps.get(k, 0.0)
        delay = cross - 0.5 * edge                   # a linear edge crosses half the supply at its middle
        if delay < 0:
            raise ValueError("phase %d would have to start before time zero" % k)
        lines.append("V%s%d %s%d 0 pulse(0 {%s} %.6fp %.6fp %.6fp %.6fp %.6fp)"
                     % (node, k, node, k, supply, delay, edge, edge, high, period))
    return lines


def crossing_ps(targets, freq_ghz, k, cycle=0, start_periods=0.25):
    """When phase k rises through half the supply in the given cycle: the figure a measurement is held to."""
    src = spec(targets)
    period = 1000.0 / freq_ghz
    return (start_periods + cycle + k / float(src["phases"])) * period
