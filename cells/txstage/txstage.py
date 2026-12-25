"""The output stage's netlist, written from a table of sizes (CT1, parcel F3).

The stage is current-mode throughout: every element whose delay sets an output edge is a differential pair of
the kit's n-channel transistors steering a tail current into resistors to vdd, so that the edge's time is set by
resistance and capacitance and the steered current, not by a gate's delay over the supply (README, "What the
generator does and why"). From the clocks to the pad:

  - four comparators, one a clock: each clock divided towards vdd (a_k = share x ck_k + (1 - share) x vdd), against
    vref, the same of the four clocks' mean. Comparator k's output is high from clock k's rising edge to its
    falling edge; a clock buffer after it drives cp_k and cn_k.
  - two 4:1 multiplexers (the bit, and the bit before for the de-emphasis), one tail each. Branch k is two
    switches in series, the lower opened by cn_(k+1) and the upper by cp_k, then a pair on input k's data: it
    carries the tail's current from clock k's rising edge to clock k+1's rising edge. So each boundary between two
    bits is set by one clock's rising edge alone, through the same devices at every boundary. The second
    multiplexer's branch k carries input k-1's data. Each data pair's gates are neutralised by a capacitor from
    each data line to the other side's output.
  - for each multiplexer a chain of current-mode buffers (the predrivers) to the driver; the bit before's
    multiplexer and chain are the bit's scaled by the driver's shares.
  - the driver: five segments, each its own pair on its own tail (A, Bm, Cm on the bit, Bq, Cq on the bit before,
    crossed), into 50 ohm to vdd on each side; dem0 and dem1 move segments B and C between the bit and the bit
    before, so that the post-cursor's share of the current is 0, C's or B's and C's.
  - the bias: a resistor from vdd into a diode-connected transistor, then a low-pass to nb; every tail mirrors it.
  - the data inputs are buffered by CMOS inverters on their own low-passed supply (the data hold 4 bit times; their
    delay sets no edge).

Some options of the table are for design runs only (design/run2.py's variants): every key that sizing.size() does
not write (TABLE_KEYS below), among them ideal current sinks, ideal tails, drain capacitors, groups moved to a clean
supply, degenerated, cross-coupled or shared-load buffers, a vref capacitor, supply-following tail capacitors, the
driver's neutralising capacitors, a current-mode data buffer and a chain of clock buffers. build() refuses every
such key unless it is called with design=True; sizing.size() never sets one (tests/test_txstage.py).

A netlist for the generator (design=False) is held to the gate README's ranges as it is written: Net refuses a
resistor whose value as written (six figures, the text the screen reads) is outside 1 ohm to 1 Mohm, a capacitor
whose value as written is outside 0.01 fF to 10 pF, a transistor narrower than 0.15 um or of no finite width, and
a length outside 0.13 to 10 um (RangeError), so no element leaves them whatever the table holds. Holding the value
as written lets a split's rounding through (70 pF in seven parts of 1.0000000000000001e-11 F, each written 1e-11)
and nothing the netlist would hold outside the ranges. A design run's netlist (design=True) is not held so: it is
never a generated netlist.
"""
import math

CAP_MAX_F = 10e-12      # the largest ideal capacitor written (the gate's screen holds 0.01 fF to 10 pF)
FINGER_UM = 5.0          # the widest finger written (the kit's model holds 0.15 to 10 um a finger)
DEVICE_UM = 1000.0       # the widest device written; a wider one is written as equal devices in parallel (gate F3's
                         # screen holds a transistor's whole w to 0.15 um to 1 mm: its FAIL line on commit dc47400)
R_RANGE = (1.0, 1e6)                 # ohm: every resistor written for the generator (the gate README's range)
C_RANGE = (0.01e-15, 10e-12)         # farad: every capacitor written
W_MIN_UM = 0.15                      # the narrowest transistor written (the kit's low-voltage devices)
L_RANGE_UM = (0.13, 10.0)            # every length written


class RangeError(ValueError):
    """An element the generator's netlist would hold outside the ranges above."""


def as_written(x):
    """x as the writer writes a resistor or a capacitor (six significant figures): the value the netlist holds."""
    return float("%.6g" % x)


class Net(object):
    """The lines of one subcircuit, with a count of each kind of device."""

    def __init__(self, kit, transistor_line, strict=True):
        self.kit = kit
        self.transistor_line = transistor_line
        self.lines = []
        self.n = {"nmos": 0, "pmos": 0, "r": 0, "c": 0}
        self.rail = "vdd"       # the supply node the next lines take (a design run may move a group off vdd)
        self.strict = strict    # hold every element to the ranges (the generator's netlist); not a design run's

    def fet(self, kind, d, g, s, w_um, l_um):
        """A transistor of w_um in all: as equal devices in parallel where it is wider than DEVICE_UM, each in
        fingers of at most FINGER_UM."""
        b = "vss" if kind == "nmos" else self.rail
        if self.strict:
            if not (math.isfinite(w_um) and w_um >= W_MIN_UM):
                raise RangeError("a %s of %r um between %s and %s is not a width of %g um or more"
                                 % (kind, w_um, d, s, W_MIN_UM))
            if not L_RANGE_UM[0] <= l_um <= L_RANGE_UM[1]:
                raise RangeError("a %s's length of %r um is outside %g to %g um" % ((kind, l_um) + L_RANGE_UM))
        else:
            w_um = max(w_um, 0.15)      # a design run's table only (never the generator's): its narrowest device
        parts = max(1, int(math.ceil(w_um / DEVICE_UM - 1e-9)))
        w_um = w_um / parts
        for _ in range(parts):
            self.n[kind] += 1
            ng = max(1, int(math.ceil(w_um / FINGER_UM - 1e-9)))
            if w_um / ng < 0.15:
                ng = max(1, int(w_um / 0.15))
            self.lines.append(self.transistor_line(self.kit, kind, "%s%d" % (kind[0], self.n[kind]), d, g, s, b,
                                                   float("%.4g" % w_um), l_um, ng=ng))

    def res(self, a, b, ohm):
        if self.strict and not (math.isfinite(ohm) and R_RANGE[0] <= as_written(ohm) <= R_RANGE[1]):
            raise RangeError("a resistor of %r ohm (written %.6g) from %s to %s is outside 1 ohm to 1 Mohm"
                             % (ohm, ohm, a, b))
        self.n["r"] += 1
        self.lines.append("R%d %s %s %.6g" % (self.n["r"], a, b, ohm))

    def cap(self, a, b, farad):
        if self.strict and not (math.isfinite(farad) and C_RANGE[0] <= as_written(farad) <= C_RANGE[1]):
            raise RangeError("a capacitor of %r F (written %.6g) from %s to %s is outside 0.01 fF to 10 pF"
                             % (farad, farad, a, b))
        self.n["c"] += 1
        self.lines.append("C%d %s %s %.6g" % (self.n["c"], a, b, farad))

    def caps(self, a, b, farad):
        """farad from a to b in the fewest equal capacitors of at most CAP_MAX_F each (each held as written: cap)."""
        if self.strict and not math.isfinite(farad):
            raise RangeError("a capacitor of %r F from %s to %s is not a finite figure" % (farad, a, b))
        n = max(1, int(math.ceil(farad / CAP_MAX_F - 1e-9)))
        for _ in range(n):
            self.cap(a, b, farad / n)

    def inv(self, a, y, wn, wp, l_um):
        self.fet("nmos", y, a, "vss", wn, l_um)
        self.fet("pmos", y, a, self.rail, wp, l_um)

    def tg(self, a, y, en, enb, wn, wp, l_um):
        self.fet("nmos", y, en, a, wn, l_um)
        self.fet("pmos", y, enb, a, wp, l_um)


def tail(net, node, ma, s, gate="nb", um_per_ma=None, sources_um=0.0):
    """A tail of ma milliamperes from node to vss: a mirror of the bias, its width in proportion. With
    s["supply_comp_f_per_um"], a capacitor from vdd to the tail's node of that much per micrometre of the widths on
    the node (the tail's drain and the sources above it): the node follows the supply, and the capacitor gives its
    capacitance's current, so that the tail's current does not carry the supply's tone."""
    w = ma * (um_per_ma or s["tail_um_per_ma"])
    net.fet("nmos", node, gate, "vss", w, s["l_tail_um"])
    k = s.get("supply_comp_f_per_um")
    if k:
        net.cap("vdd", node, k * (w + sources_um))


def pair(net, ip, inn, op, on, t, w_um, l_um):
    """A pair: the device on ip pulls on low, the one on inn pulls op low (op high when ip is above inn)."""
    net.fet("nmos", on, ip, t, w_um, l_um)
    net.fet("nmos", op, inn, t, w_um, l_um)


def buffer(net, name, ip, inn, op, on, st, s):
    """One current-mode buffer: a pair on a tail (or two half tails with a degeneration between them), loads to
    vdd (or to a resistor they share, cm_ohm). st: {ma, ohm, pair_um, degen_ohm, degen_f, cm_ohm}."""
    if st.get("degen_ohm"):
        ta, tb = name + "_ta", name + "_tb"
        net.fet("nmos", on, ip, ta, st["pair_um"], s["l_um"])
        net.fet("nmos", op, inn, tb, st["pair_um"], s["l_um"])
        tail(net, ta, st["ma"] / 2.0, s)
        tail(net, tb, st["ma"] / 2.0, s)
        net.res(ta, tb, st["degen_ohm"])
        if st.get("degen_f"):
            net.cap(ta, tb, st["degen_f"])
    else:
        t = name + "_t"
        pair(net, ip, inn, op, on, t, st["pair_um"], s["l_um"])
        tail(net, t, st["ma"], s, sources_um=2 * st["pair_um"])
    if st.get("xc_ma"):
        # a cross-coupled pair on the same loads: positive feedback, so the output snaps once the input has
        # crossed (the loads carry both currents: the swing is (ma + xc_ma) x ohm)
        tx = name + "_x"
        net.fet("nmos", on, op, tx, st["xc_um"], s["l_um"])
        net.fet("nmos", op, on, tx, st["xc_um"], s["l_um"])
        tail(net, tx, st["xc_ma"], s, sources_um=2 * st["xc_um"])
    top = net.rail
    if st.get("cm_ohm"):
        # a resistor every load shares: both outputs sit cm_ohm times the tail's current below the supply
        top = name + "_c"
        net.res(net.rail, top, st["cm_ohm"])
    net.res(top, op, st["ohm"])
    net.res(top, on, st["ohm"])


def mux(net, name, data_of, op, on, m, s):
    """A 4:1 multiplexer: branch k carries the tail's current from clock k's rising edge to clock k+1's (the
    clock buffers' outputs cp_k and cn_k), through a pair on the data data_of(k) (its true and its complement).
    m: {ma, ohm, bottom_um, top_um, data_um}."""
    t = name + "_t"
    tail(net, t, m["ma"], s, um_per_ma=m.get("tail_um_per_ma"), sources_um=4 * m["bottom_um"])
    for k in range(4):
        b, u = "%s_b%d" % (name, k), "%s_u%d" % (name, k)
        net.fet("nmos", b, "cn%d" % ((k + 1) % 4), t, m["bottom_um"], s["l_um"])
        net.fet("nmos", u, "cp%d" % k, b, m["top_um"], s["l_um"])
        dp, dn = data_of(k)
        pair(net, dp, dn, op, on, u, m["data_um"], s["l_um"])
        if m.get("neut_f"):
            # each output also sees the other data line through a capacitor of the pair's gate-drain capacitance,
            # so a change of the data couples equally into both outputs
            net.cap(dp, op, m["neut_f"])
            net.cap(dn, on, m["neut_f"])
    net.res(net.rail, op, m["ohm"])
    net.res(net.rail, on, m["ohm"])


def scaled(st, f):
    """A stage's sizes scaled by f: currents and widths times f, resistances over f (each node's time constant the
    same, its loads being scaled too)."""
    out = {}
    for k, v in st.items():
        if k.endswith("_um") or k == "ma" or k.endswith("_f"):
            out[k] = v * f
        elif k.endswith("ohm"):
            out[k] = v / f
        else:
            out[k] = v
    return out


# every key sizing.size() writes, by the part of the table it stands in; any other key is a design run's option
STAGE_KEYS = {"ma", "ohm", "pair_um", "tau_ps", "load_ff"}
TABLE_KEYS = {
    "": {"l_um", "l_tail_um", "logic_um", "logic_p_over_n", "_method", "tail_um_per_ma", "out", "chain_main", "mux",
         "clkbuf", "comp", "vref", "data_buf", "data_rail", "bias", "_ends"},
    "out": {"pair_um_per_ma", "tail_um_per_ma", "a_ma", "b_ma", "c_ma", "back_ohm"},
    "comp": STAGE_KEYS, "clkbuf": STAGE_KEYS, "chain_main": STAGE_KEYS,
    "mux": {"ma", "ohm", "bottom_um", "top_um", "data_um", "tail_um_per_ma", "neut_f", "tau_ps", "load_ff"},
    "vref": {"series_ohm", "shunt_ohm"},
    "data_buf": {"n_um", "p_um"},
    "data_rail": {"ohm", "hold_f"},
    "bias": {"ohm", "diode_um", "filter_ohm", "hold_f"},
}


def design_only_keys(s):
    """The keys of the table s that sizing.size() does not write: the design runs' options."""
    found = sorted("%s" % k for k in s if k not in TABLE_KEYS[""])
    for part, keys in TABLE_KEYS.items():
        if not part or part not in s:
            continue
        v = s[part]
        if part == "clkbuf" and isinstance(v, list):
            found.append("clkbuf (a chain of buffers)")
            continue
        items = enumerate(v) if part == "chain_main" else [(None, v)]
        for i, d in items:
            for k in sorted(d):
                if k not in keys:
                    found.append(part + ("" if i is None else ".%d" % i) + "." + k)
    return found


def build(s, kit, transistor_line, header=(), design=False):
    """The netlist text of .subckt txstage for the table of sizes s. A design-run option in s is refused unless
    design is true."""
    if not design and design_only_keys(s):
        raise ValueError("design-run options in a table for a netlist: %s" % ", ".join(design_only_keys(s)))
    net = Net(kit, transistor_line, strict=not design)
    l = s["l_um"]
    # the bias
    # the bias: a resistor from vdd into a diode-connected transistor (nr), then a low-pass of a resistor and a
    # capacitor to nb, which every tail's gate takes: the diode's and resistor's noise and the supply's tone are
    # held off the tails above the low-pass's corner
    b = s["bias"]
    rails = s.get("_rails", {})
    net.rail = rails.get("bias", "vdd")
    net.res(net.rail, "nr", b["ohm"])
    net.fet("nmos", "nr", "nr", "vss", b["diode_um"], s["l_tail_um"])
    net.res("nr", "nb", b["filter_ohm"])
    net.caps("nb", "vss", b["hold_f"])      # in equal capacitors of at most 10 pF each (the screen's range)
    # each clock divided towards vdd (a_k = share x ck_k + (1 - share) x vdd), and vref the same of the four clocks'
    # mean: comparator k flips where clock k crosses the clocks' mean, and the supply is the same on both inputs
    v = s["vref"]
    net.rail = rails.get("clk", "vdd")
    for k in range(4):
        net.res("ck%d" % k, "a%d" % k, v["series_ohm"])
        net.res(net.rail, "a%d" % k, v["shunt_ohm"])
        net.res("ck%d" % k, "vref", v["series_ohm"])
    net.res(net.rail, "vref", v["shunt_ohm"] / 4.0)
    if v.get("ref_extra_f"):
        net.cap("vref", "vss", v["ref_extra_f"])
    # comparators, then a buffer: cp_k high while clock k is above the clocks' mean
    for k in range(4):
        buffer(net, "cmp%d" % k, "a%d" % k, "vref", "xp%d" % k, "xn%d" % k, s["comp"], s)
        stages = s["clkbuf"] if isinstance(s["clkbuf"], list) else [s["clkbuf"]]
        ip, inn = "xp%d" % k, "xn%d" % k
        for i, st in enumerate(stages):
            last = i == len(stages) - 1
            op, on = ("cp%d" % k, "cn%d" % k) if last else ("yp%d_%d" % (k, i), "yn%d_%d" % (k, i))
            buffer(net, "ckb%d_%d" % (k, i), ip, inn, op, on, st, s)
            ip, inn = op, on
    # the data: true and complement, each through CMOS inverters
    dbuf = s["data_buf"]
    net.rail = rails.get("data", "vdd")
    if s.get("data_rail"):
        # the data buffers' own supply: a resistor from vdd and capacitors to vss, a low-pass that keeps the
        # supply's fast tones off the levels the multiplexer's data gates sit at
        dr = s["data_rail"]
        net.res(net.rail, "vdd_d", dr["ohm"])
        net.caps("vdd_d", "vss", dr["hold_f"])
        net.rail = "vdd_d"
    if dbuf.get("ma"):
        # current-mode: each data input against half the supply, a pair on a tail, loads to vdd
        net.res("vdd", "dref", dbuf["ref_ohm"])
        net.res("dref", "vss", dbuf["ref_ohm"])
        for k in range(4):
            buffer(net, "db%d" % k, "d%d" % k, "dref", "dp%d" % k, "dn%d" % k, dbuf, s)
    else:
        for k in range(4):
            net.inv("d%d" % k, "dn%d" % k, dbuf["n_um"], dbuf["p_um"], l)
            net.inv("d%d" % k, "dq%d" % k, dbuf["n_um"] / 2.0, dbuf["p_um"] / 2.0, l)
            net.inv("dq%d" % k, "dp%d" % k, dbuf["n_um"], dbuf["p_um"], l)
    # the two multiplexers: the bit (m), and the bit before (q)
    # the bit before's path is the bit's scaled by f, the ratio of the driver's pairs each path drives (currents
    # and widths times f, resistances over f), so that every node of it has the bit's node's time constant and
    # the two paths' delays are the same
    o = s["out"]
    f = (o["b_ma"] + o["c_ma"]) / (o["a_ma"] + o["b_ma"] + o["c_ma"])
    mux_q = scaled(s["mux"], f)
    chain_q = [scaled(st, f) for st in s["chain_main"]]
    net.rail = rails.get("mux", "vdd")
    mux(net, "mm", lambda k: ("dp%d" % k, "dn%d" % k), "mo_p", "mo_n", s["mux"], s)
    mux(net, "mq", lambda k: ("dp%d" % ((k - 1) % 4), "dn%d" % ((k - 1) % 4)), "qo_p", "qo_n", mux_q, s)
    # the chains of buffers to the driver
    net.rail = rails.get("chain", "vdd")
    for tag, src, stages in (("m", ("mo_p", "mo_n"), s["chain_main"]), ("q", ("qo_p", "qo_n"), chain_q)):
        ip, inn = src
        for i, st in enumerate(stages):
            op, on = "%s%d_p" % (tag, i), "%s%d_n" % (tag, i)
            buffer(net, "%sb%d" % (tag, i), ip, inn, op, on, st, s)
            ip, inn = op, on
        s.setdefault("_ends", {})[tag] = (ip, inn)
    mp, mn = s["_ends"]["m"]
    qp, qn = s["_ends"]["q"]
    # the static selects (dem1 dem0: 00 none, 01 3.5 dB, 10 6 dB): segment B on the bit unless dem1 (en_bm), on the
    # bit before if dem1 (en_bq); segment C on the bit if neither (en_cm), on the bit before if either (en_cq).
    # The pins are buffered once before any use; each enable has its complement.
    net.rail = "vdd"
    u = s["logic_um"]
    pu = u * s.get("logic_p_over_n", 3.0)
    net.inv("dem0", "dem0b", u, pu, l)
    net.inv("dem0b", "dem0bb", u, pu, l)
    net.inv("dem1", "en_bm", u, pu, l)          # not dem1
    net.inv("en_bm", "en_bq", u, pu, l)         # dem1
    net.fet("nmos", "en_cm", "dem0bb", "vss", u, l)  # nor(dem0, dem1)
    net.fet("nmos", "en_cm", "en_bq", "vss", u, l)
    net.fet("pmos", "nor_m", "dem0bb", "vdd", pu, l)
    net.fet("pmos", "en_cm", "en_bq", "nor_m", pu, l)
    net.inv("en_cm", "en_cq", u, pu, l)         # dem0 or dem1
    comp = {"en_bm": "en_bq", "en_bq": "en_bm", "en_cm": "en_cq", "en_cq": "en_cm"}
    # the driver: five segments, each its own pair on its own tail at one current density, so that the shares of the
    # current are the ratios of the widths: A, Bm and Cm on the bit, Bq and Cq on the bit before (crossed). A switched
    # segment's tail gate follows nb when enabled and is held at vss when not.
    o = s["out"]
    for seg, en in (("bm", "en_bm"), ("bq", "en_bq"), ("cm", "en_cm"), ("cq", "en_cq")):
        g = "g_" + seg
        net.tg("nb", g, en, comp[en], u, pu, l)
        net.fet("nmos", g, comp[en], "vss", u, l)
    for seg, ma, gate, (ip, inn), (op, on) in (("a", o["a_ma"], "nb", (mp, mn), ("outp", "outn")),
                                                ("bm", o["b_ma"], "g_bm", (mp, mn), ("outp", "outn")),
                                                ("cm", o["c_ma"], "g_cm", (mp, mn), ("outp", "outn")),
                                                ("bq", o["b_ma"], "g_bq", (qp, qn), ("outn", "outp")),
                                                ("cq", o["c_ma"], "g_cq", (qp, qn), ("outn", "outp"))):
        t = "to_" + seg
        if o.get("ideal_v0"):
            # a design run's ideal driver (never in a generated netlist): each segment two current sinks steered
            # by tanh of its predriver's differential, enabled by its tail gate; no output conductance
            en = "1" if gate == "nb" else "u(v(%s)-0.25)" % gate
            x = "tanh((v(%s)-v(%s))/%g)" % (ip, inn, o["ideal_v0"])
            net.lines.append("B%s_n %s vss I=%g*0.5*(1+%s)*%s" % (seg, on, ma * 1e-3, x, en))
            net.lines.append("B%s_p %s vss I=%g*0.5*(1-%s)*%s" % (seg, op, ma * 1e-3, x, en))
            net.res(t, "vss", 1e6)          # the tail's node kept, for the probes
            continue
        pair(net, ip, inn, op, on, t, ma * o["pair_um_per_ma"], l)
        if o.get("neut_f_per_um"):
            # each output also takes the other side's gate through a capacitor of the pair's gate-drain
            # capacitance: the output's edge then couples equally into both gates, not back into its own
            c = o["neut_f_per_um"] * ma * o["pair_um_per_ma"]
            net.cap(ip, op, c)
            net.cap(inn, on, c)
        if o.get("ideal_tail"):
            # a design run's ideal tail (never in a generated netlist): a current with no capacitance
            en = "1" if gate == "nb" else "u(v(%s)-0.25)" % gate
            net.lines.append("B%s_t %s vss I=%g*%s" % (seg, t, ma * 1e-3, en))
            continue
        tail(net, t, ma, s, gate=gate, um_per_ma=o["tail_um_per_ma"], sources_um=2 * ma * o["pair_um_per_ma"])
    net.rail = rails.get("out", "vdd")
    net.res(net.rail, "outp", o["back_ohm"])
    net.res(net.rail, "outn", o["back_ohm"])
    if o.get("ideal_cd_f"):
        net.cap("outp", "vss", o["ideal_cd_f"])
        net.cap("outn", "vss", o["ideal_cd_f"])
    if rails:
        # a design run's clean supply for the groups moved off vdd (never in a generated netlist)
        net.lines.append("Vclean vddc vss dc %g" % s["_rail_v"])
    body = ["* %d kit transistors (%d n, %d p), %d resistors, %d capacitors"
            % (net.n["nmos"] + net.n["pmos"], net.n["nmos"], net.n["pmos"], net.n["r"], net.n["c"]),
            ".subckt txstage d0 d1 d2 d3 ck0 ck1 ck2 ck3 dem0 dem1 outp outn vdd vss"] + net.lines + [".ends txstage"]
    return "\n".join(list(header) + body) + "\n", net.n
