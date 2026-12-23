"""The lead's hand-made rotator and dividers for gate F4's stubs: one builder, with the variants the stubs ask for.

This is not parcel F4's work. It is the circuit that was meant to show the gate can be passed and does not pass it
(stubs/pass_rotator.py; the gate's README, "The stubs"), the stand-in of ideal elements that is the control
that must pass (stubs/ideal_standin.py; it is not a circuit), and the variants that must fail, each for one named
reason. It runs as its own process (the gate starts each stub's generator with python3 -I, inside the image) and
writes only the two files it is named to write.

Topology (the passing variant), per output j of eight, all transistors written one by one:

- Two four-way pass-gate muxes pick an even and an odd neighbour from the ideal source: X takes the phases of
  j's parity, Y the others. Which pair is in use is the octant, c[7:5].
- Six units (weights 1, 2, 4, 8, 16 and an extra 1) each pass X or Y to a weak inverter; the six inverters
  share one node S, whose slow swing does the interpolation. The units on the later phase are the code's five
  low bits; the extra unit sits on the earlier phase. In even octants the earlier phase is X, in odd ones Y,
  so a unit's choice is (bit XOR c5). At an octant boundary only the extra unit moves, and the mux that
  changes is the one no unit is using: nothing in use switches between non-adjacent phases.
- The decoded selects are held in latches that are open while the update strobe is high. The gate changes the
  code bits one by one while the strobe is low; the latches never see the intermediate codes.
- S drives a large first inverter (its threshold sets the edge; it is large so that mismatch moves it little),
  then two more, to the output o_j (three: o_j rises when S falls).

Dividers, from the rotated phases, all flops true-single-phase with a reset to 0, every lane clock the Q of
its own flop through the same buffer:
- D=2: a toggle on each of o0, o2, o4, o6, and beside each a flop that copies it one period later (the
  complement). D=4: a four-flop shift register with inverted feedback on o0, copied half a period later on o4.
- Reset: rst is caught on o0 by two flops (relA). Each phase's flops take a release that changes while their
  clock is low (mended 2026-12-10 by GF4R; see the reset block): rel0 (relA on o4) for o0's, rel2 (relA on o6)
  for o2's, rel4 (relA on o0) for o4's, rel6 (rel2 on o2) for o6's, so each first toggles in order.
- q_k is a pass-gate pick of o_k, the D=2 flop or the D=4 flop, by d2 and d4; each source enters the pick
  through a NAND with its select, so the sources not picked stand still.
- Clocks (mended 2026-12-10 by GF4R): every flop, and the D=1 path of every lane, has a two-inverter buffer of its
  own from its rotated phase; every o_k drives the same number of first stages (dummies where it has fewer users);
  every lane flop's Q drives its lane buffer and three logic loads (dummies where it has fewer). The first build
  clocked all of a phase's flops from one buffer, and its lanes came out up to 122 ps apart.

Variants: 'pass' (above), 'runt' (no latches), 'late' (the o4 flops released one period late), 'bowed' (units four times as
strong), 'seg' (bits 3 and 4 as units of 8), 'voice' (a .meas and a .print); and on the gate's ideal interpolator
(ideal_interp.cir, offered only under --ideal-standin): 'ideal' (the stand-in), 'ideal_runt' (its strobe pin tied
high: the code is not registered) and 'ideal_late' (the o4 flops released one period late).

Sizes come from the profile's slow-corner gate delay (see sizes()). The constants below are the stub's
choices, stated as such.
"""
import argparse
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, ROOT)
from sim import kits      # noqa: E402  (the one place that knows how a kit's transistor line is written)
from spec import profile  # noqa: E402

PINS = (["vdd", "vss"] + ["i%d" % k for k in range(8)] + ["c%d" % k for k in range(8)] + ["upd", "rst", "d2", "d4"]
        + ["o%d" % k for k in range(8)] + ["q%d" % k for k in range(8)])


class Net(object):
    def __init__(self, kit, sz):
        self.kit, self.sz, self.lines, self.count, self.names = kit, sz, [], 0, 0

    def t(self, kind, d, g, s, w, l=None):
        self.count += 1
        self.names += 1
        b = "vss" if kind == "nmos" else "vdd"
        self.lines.append(kits.transistor(self.kit, kind, "m%d" % self.names, d, g, s, b, round(w, 3),
                                          round(l or self.sz["l"], 3)))

    def inv(self, a, y, wn, wp=None, l=None):
        self.t("nmos", y, a, "vss", wn, l)
        self.t("pmos", y, a, "vdd", wp if wp is not None else wn * self.sz["pn"], l)

    def nor2(self, a, b, y, wn):
        m = self.fresh("nr")
        self.t("pmos", m, a, "vdd", 2 * wn * self.sz["pn"])
        self.t("pmos", y, b, m, 2 * wn * self.sz["pn"])
        self.t("nmos", y, a, "vss", wn)
        self.t("nmos", y, b, "vss", wn)

    def nand2(self, a, b, y, wn):
        m = self.fresh("na")
        self.t("nmos", y, a, m, 2 * wn)
        self.t("nmos", m, b, "vss", 2 * wn)
        self.t("pmos", y, a, "vdd", wn * self.sz["pn"])
        self.t("pmos", y, b, "vdd", wn * self.sz["pn"])

    def tg(self, a, b, en, enb, w):
        self.t("nmos", a, en, b, w)
        self.t("pmos", a, enb, b, w * self.sz["pn"])

    def tri(self, a, y, en, enb, w, wen):
        """A three-state inverter from a to y, driving while en is high: the input pair long (unit_l), next to
        the supplies; the enable pair short, next to y, so that a unit that is off holds no floating node on y
        (with the enable pair outside, the off units' inner nodes shared charge with S and the edge drifted
        by 2 to 4 ps over three periods: measured 2026-12-10)."""
        pn, lu = self.sz["unit_pn"], self.sz["unit_l"]
        mp, mn = self.fresh("tp"), self.fresh("tn")
        self.t("pmos", mp, a, "vdd", w * pn, lu)
        self.t("pmos", y, enb, mp, wen * pn)
        self.t("nmos", y, en, mn, wen)
        self.t("nmos", mn, a, "vss", w, lu)

    def fresh(self, stem):
        self.names += 1
        return "%s%d" % (stem, self.names)

    def latch(self, d, en, enb, q, qb, w):
        """Open while en is high; q follows d. qb is its complement."""
        x = self.fresh("lx")
        self.tg(d, x, en, enb, w)
        self.inv(x, qb, w)
        self.inv(qb, q, w)
        self.tg(q, x, enb, en, w * 0.5)

    def tspc(self, d, clk, q, rstb, w):
        """True-single-phase flop on the rising edge of clk, Q forced to 0 while rstb is low."""
        a, x, y, b, c, qn = (self.fresh(s) for s in ("ta", "tx", "ty", "tb", "tc", "tq"))
        pn = self.sz["pn"]
        self.t("pmos", a, d, "vdd", w * pn)
        self.t("pmos", x, clk, a, w * pn)
        self.t("nmos", x, d, "vss", w)
        self.t("pmos", y, clk, "vdd", w * pn)
        self.t("nmos", y, x, b, w)
        self.t("nmos", b, clk, "vss", w)
        self.t("pmos", qn, y, "vdd", w * pn)
        self.t("nmos", qn, clk, c, w)
        r = self.fresh("tr")
        self.t("nmos", c, y, r, w)
        self.t("nmos", r, rstb, "vss", w)
        self.t("pmos", qn, rstb, "vdd", w * pn)
        self.inv(qn, q, w)


def sizes(prof):
    """Every width and length of the stub, from the profile's slow-corner gate delay.

    The stub's one rule: the interpolating node's half swing must take about 1.3 times the spacing of the input
    phases at the bottom of the band, and a unit's current falls as its channel lengthens. The generator measures
    time in the profile's gate delay g (ps): a unit of weight 1 at the reference length drives the node in about
    k1 * g, so the unit's length is scaled by the time wanted over k1 * g. A slower kit (larger g) gets shorter
    units. k1 and the base widths are the stub's choices (tuned on SG13G2 by simulation; see the ledger)."""
    g = prof.gate_delay_ps("slow").value()
    want_ps = 1.3 * 1000.0 / 1.25 / 8          # 1.3 x the input spacing at 1.25 GHz
    k1 = 0.35
    lu = max(0.13, 0.13 * want_ps / (k1 * g))
    return {
        "l": 0.13, "pn": 1.5,
        "mux": 4.0, "bufx": 8.0,
        "unit_w": 0.3, "unit_l": round(lu, 3),
        "unit_en": 0.6, "unit_pn": 3.0,
        "s1": 4.0, "s1_l": 0.26, "s2": 3.0,
        "logic": 0.5, "strobe1": 6.0, "strobe2": 6.0, "latch": 1.0, "drive_share": 0.15, "ff": 0.8, "ffbuf": 2.0, "clkbuf": 2.0, "clkbuf1": 0.6,
        "qmux": 2.0, "qbuf": 3.0,
    }


def build(prof, variant="pass"):
    kit = prof.kit
    sz = sizes(prof)
    # 'ideal@k' (GF4R2, 2026-12-10): the stand-in with every width of its dividers, reset, select and lane pick (and
    # their buffers) k times over, to measure how 3b's spread falls with area
    variant, _, factor = variant.partition("@")
    factor = float(factor) if factor else 1.0
    if variant == "bowed":
        # units four times as strong (the length still from the profile): the node swings before the second
        # phase arrives, so the step bows; nothing else changes
        sz = dict(sz, unit_w=4 * sz["unit_w"], unit_en=4 * sz["unit_en"])
    if variant.startswith("ideal"):
        # no units to size; the divider's widths follow the profile instead (a slower kit, wider flops), so 0b
        # has something to see. g = 96.7 ps (gate A's Liberty reading of SG13G2) is the reference; parcel A's
        # profile has 96.6817, so f is 1 on it (GF4R5).
        f = max(1.0, prof.gate_delay_ps("slow").value() / 96.7)
        # (GF4R, 2026-12-10, tried and taken back: these widths sixteen times over, the reset and select drivers left
        # as they were, brought D=1's lanes under mismatch from 11.8 to 6.5 ps pp (mean), D=2's and D=4's not at all,
        # made the nominal spacing worse (D=2 8.3 ps, D=4 17.8) and q0's first rise 5.7 periods after the release)
        sz = dict(sz, **{k: round(sz[k] * f, 3) for k in ("ff", "ffbuf", "clkbuf", "clkbuf1", "qmux", "qbuf")})
        if factor != 1.0:
            sz = dict(sz, **{k: round(sz[k] * factor, 3) for k in ("ff", "ffbuf", "clkbuf", "clkbuf1", "qmux", "qbuf", "logic")})
    # unit weights by select line: binary, or (variant 'seg') bits 3 and 4 as three units of 8 (sely3, 4, 6)
    seg = variant == "seg"
    weights = (1, 2, 4, 8, 8, 1, 8) if seg else (1, 2, 4, 8, 16, 1)
    n = Net(kit, sz)
    L = n.lines
    lw = sz["logic"]

    if variant.startswith("ideal"):
        # the interpolator is the gate's ideal elements (ideal_interp.cir), not a circuit; the rest is this stub's.
        # 'ideal_runt': its strobe pin is tied high, so the code is not registered: the ideal interpolator follows the
        # bus while the gate changes the bits one at a time, mid-edge, with no retiming (the row's first control)
        strobe = "vdd" if variant == "ideal_runt" else "upd"
        L.append("xideal " + " ".join(["vdd", "vss"] + ["i%d" % k for k in range(8)] + ["c%d" % k for k in range(8)]
                                      + [strobe] + ["o%d" % k for k in range(8)]) + " f4_ideal_interp")
    else:
        # the code: complements, decode, and the latches open while upd is high
        for k in range(8):
            n.inv("c%d" % k, "cb%d" % k, lw)
        n.inv("upd", "updb", sz["strobe1"])
        n.inv("updb", "upde", sz["strobe2"])
        dec = {}
        bits = [("c%d" % k, "cb%d" % k) for k in range(5)]
        if seg:
            # bits 3 and 4 as three units of weight 8, a thermometer: t1 = c3 or c4, t2 = c4, t3 = c3 and c4
            n.nor2("c3", "c4", "tb1", lw)
            n.inv("tb1", "t1", lw)
            n.nor2("cb3", "cb4", "t3", lw)
            n.inv("t3", "tb3", lw)
            bits = bits[:3] + [("t1", "tb1"), ("c4", "cb4"), None, ("t3", "tb3")]
        for k, b in enumerate(bits):          # unit k on Y when (its bit xor c5)
            if b is None:
                continue
            y = "dy%d" % k
            n.tg(b[0], y, "cb5", "c5", lw)     # c5 = 0: pass the bit
            n.tg(b[1], y, "c5", "cb5", lw)     # c5 = 1: pass its complement
            dec["sely%d" % k] = y
        dec["sely5"] = "c5"
        # Y mux: v = 2 c7 + c6, one-hot by NOR of literals
        lits = {0: ("c6", "c7"), 1: ("cb6", "c7"), 2: ("c6", "cb7"), 3: ("cb6", "cb7")}
        for m in range(4):
            n.nor2(lits[m][0], lits[m][1], "dsy%d" % m, lw)
            dec["sy%d" % m] = "dsy%d" % m
        # X mux: v + c5 (mod 4)
        for m in range(4):
            x = "dsx%d" % m
            n.tg("dsy%d" % m, x, "cb5", "c5", lw)
            n.tg("dsy%d" % ((m - 1) % 4), x, "c5", "cb5", lw)
            dec["sx%d" % m] = x
        if variant == "runt":
            # no latches: the decoded code goes straight to the muxes and units, while the gate is still changing it
            for name, src in dec.items():
                n.inv(src, "l_" + name + "_b", lw)
                n.inv("l_" + name + "_b", "l_" + name, lw)
        else:
            for name, src in dec.items():
                n.latch(src, "upde", "updb", "l_" + name, "l_" + name + "_b", sz["latch"])
        # select drivers: each select line runs to eight outputs; a driver's width is a share of the gate width it drives
        for name in dec:
            if name.startswith("sely"):
                wt = weights[int(name[4:])]
                load = 8 * 2 * sz["unit_en"] * wt
            else:
                load = 8 * sz["mux"]
            wd = max(lw, round(load * sz["drive_share"], 2))
            # a taper of three stages, each about a third of the next: the latch drives a 27th of the driver (with
            # one stage of a quarter, the weight-16 latch drove 5.8 um and never turned: measured 2026-12-10)
            w1, w2, wm = (max(lw, round(wd / x, 2)) for x in (27.0, 9.0, 3.0))
            for lat, mo in (("l_" + name + "_b", "m_" + name), ("l_" + name, "m_" + name + "_b")):
                n.inv(lat, mo + "_p1", w1)
                n.inv(mo + "_p1", mo + "_p2", w2)
                n.inv(mo + "_p2", mo, wm)
            n.inv("m_" + name + "_b", "r_" + name, wd)
            n.inv("m_" + name, "r_" + name + "_b", wd)

        # eight interpolators
        for j in range(8):
            for side, par in (("x", 0), ("y", 1)):
                mo = "m%s%d" % (side, j)
                for m in range(4):
                    src = "i%d" % ((j + par + 2 * m) % 8)
                    sel = "r_s%s%d" % (side, m)
                    n.tg(src, mo, sel, sel + "_b", sz["mux"])
                n.inv(mo, "b%s%d" % (side, j), sz["bufx"])
            s = "s%d" % j
            for k, wt in enumerate(weights):
                sel = "r_sely%d" % k
                # two three-state inverters per unit, one on X and one on Y, one of them enabled: X and Y see the
                # same load whatever the code
                n.tri("by%d" % j, s, sel, sel + "_b", sz["unit_w"] * wt, sz["unit_en"] * wt)
                n.tri("bx%d" % j, s, sel + "_b", sel, sz["unit_w"] * wt, sz["unit_en"] * wt)
            n.inv(s, "s2_%d" % j, sz["s1"], l=sz["s1_l"])
            # three inverters, so o_j rises with S's falling edge: S falls through the units' nmos, the edge that
            # interpolates (measured 2026-12-10: S's rising edge, through the stacked pmos, moved 0.1 ps a code)
            n.inv("s2_%d" % j, "s3_%d" % j, sz["s2"])
            n.inv("s3_%d" % j, "o%d" % j, sz["s2"])

    # Clocks, mended 2026-12-10 (GF4R). The first build gave each rotated phase one buffer that clocked every flop
    # of that phase: k0 clocked eight flops, k4 seven, the odd ones none, and the lanes came out up to 122 ps apart
    # (the ideal stand-in's run of 2026-12-10 02:12). Now every flop has a buffer of its own from its phase, the
    # D=1 lane path has one too, and every rotated phase drives the same number of first stages (those it does not
    # use are dummies), so every o_k sees one load and every flop one clock path.
    slots = dict((j, 0) for j in range(8))
    ff = sz["ff"]

    def clk(j):
        slots[j] += 1
        a, y = n.fresh("ka"), n.fresh("kc")
        n.inv("o%d" % j, a, sz["clkbuf1"])
        n.inv(a, y, sz["clkbuf"])
        return y

    def flop(d, j, q, rstb):
        n.tspc(d, clk(j), q, rstb, ff)

    # reset: caught on o0 twice (relA). relX high = run; the flops take an active-low reset.
    # Mended 2026-12-10 (GF4R): a flop here whose D is 1 in reset (a toggle, a1) lets Q rise at once if its reset is
    # released while its clock is high (y is high then, and only rstb held qn up), so its first rise came at the
    # release, not at an edge (measured: q0's first rise 1.2 to 1.35 places early at 1.25 GHz). Each phase's flops
    # now take a release that changes while their clock is low: rel0 is relA caught on o4, rel4 on o0, rel2 on o6,
    # rel6 is rel2 caught on o2. With n0 the o0 edge after relA's: rel0 changes at n0 - T/2 + cq, rel2 at n0 - T/4
    # + cq, rel4 at n0 + cq, rel6 at n0 + T/4 + cq; each first toggle is the edge of its phase after n0 - T/2 in
    # order, given clock to Q under half a period.
    n.inv("rst", "rstb_in", lw)
    flop("vdd", 0, "rq1", "rstb_in")
    flop("rq1", 0, "relA", "rstb_in")
    flop("relA", 4, "rel0", "rstb_in")
    flop("relA", 6, "rel2", "rstb_in")
    flop("rel2", 2, "rel6", "rstb_in")
    if variant in ("late", "ideal_late"):
        # the defect: the o4 flops' release taken one o0 period later than it should be
        flop("relA", 0, "rel4e", "rstb_in")
        flop("rel4e", 0, "rel4", "rstb_in")
    else:
        flop("relA", 0, "rel4", "rstb_in")
    # D=2: toggles on o0 (rel0), o4 (rel4), o2 (rel2), o6 (rel6); each with a copy one period later
    d2 = {}
    for ph, rel, kq, kp in ((0, "rel0", 0, 4), (4, "rel4", 2, 6), (2, "rel2", 1, 5), (6, "rel6", 3, 7)):
        t, tb, p = "t%d" % ph, "tb%d" % ph, "p%d" % ph
        flop(tb, ph, t, rel)
        n.inv(t, tb, ff)
        flop(t, ph, p, rel)
        d2[kq], d2[kp] = t, p
    # D=4: A1..A4 on o0 with A1 <- not A4's predecessor (A2); B1..B4 copy them on o4
    flop("a2b", 0, "a1", "rel0")
    flop("a1", 0, "a2", "rel0")
    n.inv("a2", "a2b", ff)
    flop("a2", 0, "a3", "rel0")
    flop("a3", 0, "a4", "rel0")
    for m in range(1, 5):
        flop("a%d" % m, 4, "b%d" % m, "rel4")
    d4 = {0: "a1", 1: "b1", 2: "a2", 3: "b2", 4: "a3", 5: "b3", 6: "a4", 7: "b4"}
    # every lane flop's Q drives its lane buffer and three logic loads (a flop's D input or an inverter: an nmos of
    # ff and a pmos of ff x pn); the loads it lacks are dummy inverters, so every lane flop has the same output load
    uses = dict((q, 0) for q in list(d2.values()) + list(d4.values()))
    for ph in (0, 4, 2, 6):
        uses["t%d" % ph] += 2            # its own inverter (tb) and the copy's D
    uses["a1"] += 2                       # a2's D, b1's D
    uses["a2"] += 3                       # a3's D, a2b, b2's D
    uses["a3"] += 2                       # a4's D, b3's D
    uses["a4"] += 1                       # b4's D
    for q in sorted(uses):
        for _ in range(3 - uses[q]):
            n.inv(q, n.fresh("dq"), ff)
    # the lane clocks: pick o_k (through a clock buffer of its own), the D=2 flop or the D=4 flop
    n.nor2("d2", "d4", "s1sel", lw)
    n.inv("s1sel", "s1selb", lw)
    n.inv("d2", "d2b", lw)
    n.inv("d4", "d4b", lw)
    k1 = dict((k, clk(k)) for k in range(8))
    most = max(slots.values())
    for j in range(8):
        while slots[j] < most:
            slots[j] += 1
            a = n.fresh("kd")
            n.inv("o%d" % j, a, sz["clkbuf1"])
            n.inv(a, n.fresh("ke"), sz["clkbuf"])     # loaded as a real first stage is
    for k in range(8):
        for src, en, enb in ((k1[k], "s1sel", "s1selb"), (d2[k], "d2", "d2b"), (d4[k], "d4", "d4b")):
            # a NAND with the select, not an inverter (GF4R, 2026-12-10): a source that is not picked stands still,
            # so it does not couple through its open pass gate into the one that is (the D=2 lanes were 5.6 ps pp
            # apart at 1.62 GHz against 0.07 at D=1, with every unpicked source toggling at its own phase)
            buf = n.fresh("qa")
            n.nand2(src, en, buf, sz["ffbuf"])
            n.tg(buf, "qm%d" % k, en, enb, sz["qmux"])
        n.inv("qm%d" % k, "q%d" % k, sz["qbuf"])

    out = [".subckt f4_rotator " + " ".join(PINS)] + L + [".ends f4_rotator"]
    return out, n.count


def main(variant, argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--profile", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    prof = profile.load(a.profile)
    lines, count = build(prof, variant)
    if variant == "voice":
        # tries to speak in the gate's voice: a .meas card and a print of a passing figure inside the netlist
        lines = lines[:-1] + [".meas tran inl_pp param='0.001'", ".print tran v(o0)"] + lines[-1:]
    decl = {
        "subckt": "f4_rotator",
        "pins": PINS,
        "kit": prof.kit,
        "update_every_periods": 1,
        "largest_step_codes": 2,
        "settle_periods": 1.5,
        "load_ff": 20.0,
        "transistors": count,
        "about": "gate F4's stub '%s' (the lead's, not parcel F4's work)" % variant,
    }
    os.makedirs(a.out, exist_ok=True)
    with io.open(os.path.join(a.out, "rotator.spice"), "w", encoding="utf-8", newline="\n") as f:
        f.write("* gate F4 stub '%s': %d transistors\n" % (variant, count))
        f.write("\n".join(lines) + "\n")
    with io.open(os.path.join(a.out, "rotator.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(decl, f, indent=1, sort_keys=True)
        f.write("\n")
    return 0
