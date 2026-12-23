"""Gate F2's benches: the SPICE text the gate writes around the parcel's subcircuit. The lead's.

Everything in a deck except the parcel's subcircuits is written here: the supplies, the clocks, the inputs, the
loads, the search loops and every measurement. Measurement names all begin with g_ and are parsed by
netlist.measures(), which refuses a name asked for twice, one not asked for, or a missing one.

Times are in ps, voltages in V, unless a name says otherwise.
"""
import math

from sim import kits


class Clock(object):
    """A clock with the ideal source's edge: low `low` ps, high `high` ps (half-supply to half-supply), linear edges
    of `edge` ps. Its rising edges cross half the supply at t0, t0 + period, ..."""

    def __init__(self, low, high, edge, t0):
        if edge >= min(low, high):
            raise ValueError("the clock's edge is longer than its low or high time")
        self.low, self.high, self.edge, self.t0 = low, high, edge, t0
        self.period = low + high

    def edge_at(self, n):
        return self.t0 + n * self.period

    def line(self, name, node):
        return "V%s %s 0 pulse(0 {vdd} %.4fp %.4fp %.4fp %.4fp %.4fp)" % (
            name, node, self.t0 - self.edge / 2.0, self.edge, self.edge, self.high - self.edge, self.period)


def reference_load(kit, tag, node, count, cell):
    """`count` reference inverters on one node, written transistor by transistor from authority.json's reading of the
    kit's reference cell (so that the deck need not load the standard-cell library), on the load supply vddl."""
    out = []
    for j in range(count):
        out.append(kits.transistor(kit, "nmos", "%sn%d" % (tag, j), "%s_y%d" % (tag, j), node, "vss", "vss", cell["n_w_um"], cell["n_l_um"]))
        out.append(kits.transistor(kit, "pmos", "%sp%d" % (tag, j), "%s_y%d" % (tag, j), node, "vddl", "vddl", cell["p_w_um"], cell["p_l_um"]))
    return out


def instance(k, clk_node, load, kit, cell, supply="vdd"):
    """The parcel's subcircuit as instance k: inputs ip<k>/in<k>, outputs op<k>/on<k>, its own supply node."""
    lines = ["Xdut%d ip%d in%d %s op%d on%d %s vss sampler" % (k, k, k, clk_node, k, k, supply)]
    lines += reference_load(kit, "lp%d" % k, "op%d" % k, load, cell)
    lines += reference_load(kit, "ln%d" % k, "on%d" % k, load, cell)
    return lines


def tone_expr(tone):
    """The common-mode tone as a B-source expression of time: tone = (peak V, GHz, phase in degrees at t = 0)."""
    amp, f, ph = tone
    return "%.9g*sin(%.12g*time + %.12g)" % (amp, 2 * math.pi * f * 1e9, math.radians(ph))


def tone_phase_at(tone, t_ps):
    """The tone's phase in degrees, 0 to 360, at t_ps."""
    amp, f, ph = tone
    return (ph + 360.0 * f * 1e-3 * t_ps) % 360.0


def pwl_input(k, cm, values, clock, settle=20.0, rs_ohm=None, tone=None):
    """A differential input that holds values[n] around the n-th rising edge; it changes in the middle of each low
    phase, over `settle` ps. Driven by ideal sources at the pins, or through rs_ohm on each side. With `tone`
    (peak V, GHz, phase in degrees at t = 0), the same sine is added to both pins: a common-mode tone, running
    freely against the clock."""
    pp, pn = [], []
    for n, v in enumerate(values):
        prev = values[n - 1] if n else v
        tc = max(0.0, clock.edge_at(n) - clock.low / 2.0)
        pp += ["%.4fp %.9g" % (tc, cm + prev / 2.0), "%.4fp %.9g" % (tc + settle, cm + v / 2.0)]
        pn += ["%.4fp %.9g" % (tc, cm - prev / 2.0), "%.4fp %.9g" % (tc + settle, cm - v / 2.0)]
    if rs_ohm is None and tone is None:
        return ["Vip%d ip%d 0 pwl(%s)" % (k, k, " ".join(pp)), "Vin%d in%d 0 pwl(%s)" % (k, k, " ".join(pn))]
    if rs_ohm is None:
        e = tone_expr(tone)
        return ["Vip%d xp%d 0 pwl(%s)" % (k, k, " ".join(pp)), "Vin%d xn%d 0 pwl(%s)" % (k, k, " ".join(pn)),
                "Btp%d ip%d xp%d V = %s" % (k, k, k, e), "Btn%d in%d xn%d V = %s" % (k, k, k, e)]
    if tone is not None:
        raise ValueError("the gate drives an input through a resistance with no tone")
    return ["Vsp%d sp%d 0 pwl(%s)" % (k, k, " ".join(pp)), "Vsn%d sn%d 0 pwl(%s)" % (k, k, " ".join(pn)),
            "Rsp%d sp%d ip%d %.6g" % (k, k, k, rs_ohm), "Rsn%d sn%d in%d %.6g" % (k, k, k, rs_ohm)]


def search_steps(reach, ratio, count):
    """Step sizes of the search: reach (1 - ratio) ratio^m, m = 0 .. count-1 (they add up to just under reach)."""
    return [reach * (1.0 - ratio) * ratio ** m for m in range(count)]


def search_input(k, cm, supply, clock, decide_cycles, steps, start=0.0, cond=None, sine=None, locked=None, ramp_ps=None):
    """A search for the balance point inside one transient. After the decision at each clock edge listed in
    decide_cycles, while that decision is held (from mid-high to just before the next edge), the differential
    input moves against it by the next of `steps` (V). Its value is node sk<k>, starting at `start`. The input at
    the pins is cm +/- (sk + cond + sine)/2: cond is a list of (cycle, volts) held around those edges (a
    full-swing decision the other way between tests; it comes and goes as pwl_input's values do, starting in the middle
    of a low phase and over ramp_ps, so that an input arrives here when it arrives in check 1, the ladder and 5a: until
    GF2R6 it left ramp_ps earlier, and a sampler whose reset still remembers the last input had another balance point
    here than there), sine is (amplitude_v, freq_ghz, phase_rad), its phase
    counted from the first rising edge. locked is a common-mode tone held at one phase at every rising edge:
    (peak V, GHz, phase in degrees at the edge). Within each clock period, from the middle of one low phase to
    the middle of the next, the common mode is the tone as it runs through that edge; it starts again at the
    same phase in the middle of each low phase (while the sampler is in reset)."""
    pts = ["0p 0"]
    for n, s in zip(decide_cycles, steps):
        a = clock.edge_at(n) + clock.high / 2.0
        b = clock.edge_at(n + 1) - clock.low / 2.0
        rate = s / ((b - a) * 1e-12)
        pts += ["%.4fp 0" % a, "%.4fp %.9g" % (a + 1.0, rate), "%.4fp %.9g" % (b - 1.0, rate), "%.4fp 0" % b]
    lines = ["Vg%d g%d 0 pwl(%s)" % (k, k, " ".join(pts)),
             "Bsk%d sk%d 0 I = v(g%d) * (v(op%d) - v(on%d)) / %.9g" % (k, k, k, k, k, supply),
             "Csk%d sk%d 0 1" % (k, k), "Rsk%d sk%d 0 1e12" % (k, k)]
    extra = " + %.9g" % start if start else ""
    if cond:
        if ramp_ps is None:
            raise ValueError("a conditioning input needs its ramp time (authority.json resolve.input_step_ps)")
        cp, held = [], dict(cond)
        for n in sorted(set(held) | {n + 1 for n in held}):
            tc = clock.edge_at(n) - clock.low / 2.0
            cp += ["%.4fp %.9g" % (tc, held.get(n - 1, 0.0)), "%.4fp %.9g" % (tc + ramp_ps, held.get(n, 0.0))]
        lines.append("Vcd%d cd%d 0 pwl(%s)" % (k, k, " ".join(["0p 0"] + cp)))
        extra += " + v(cd%d)" % k
    if sine is not None:
        amp, f, ph = sine
        extra += " + %.9g*sin(%.12g*(time - %.6ge-12) + %.9g)" % (amp, 2 * math.pi * f * 1e9, clock.edge_at(0), ph)
    cmx = "%.9g" % cm
    if locked is not None:
        amp, f, ph = locked
        tr = (clock.edge_at(0) - clock.low / 2.0) * 1e-12            # the start of the first window, s
        per = clock.period * 1e-12
        lead = clock.low / 2.0 * 1e-12
        u = "(time - %.9g)" % tr
        cmx += " + %.9g*sin(%.12g + %.12g*(%s - %.9g*floor(%s/%.9g) - %.9g))" % (
            amp, math.radians(ph), 2 * math.pi * f * 1e9, u, per, u, per, lead)
    lines += ["Bip%d ip%d 0 V = %s + (v(sk%d)%s) / 2" % (k, k, cmx, k, extra),
              "Bin%d in%d 0 V = %s - (v(sk%d)%s) / 2" % (k, k, cmx, k, extra)]
    return lines


def find_at(name, expr, t):
    return ".meas tran %s find %s at=%.4fp" % (name, expr, t)


def avg(name, expr, t1, t2):
    return ".meas tran %s avg %s from=%.4fp to=%.4fp" % (name, expr, t1, t2)


def cross_after(name, node, level, direction, t):
    return ".meas tran %s when v(%s)=%.9g %s=1 from=%.4fp" % (name, node, level, direction, t)


def tran(t_end, step=2.0):
    return ".tran %.4gp %.4fp" % (step, t_end)
