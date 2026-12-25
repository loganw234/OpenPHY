"""Parcel F2's own simulation bench for its tests (CS1): decks of mine, written here, run by sim/spice.py in the
pinned image. Nothing here is read from cells/sampler/gate/.

A deck holds samplers, each with its own clock (or a shared one), its inputs from ideal sources (or through a
resistance, shared between samplers when asked), four reference inverters on each output on a supply of their
own, and measurements of each output at each cycle:

- valid: after cycle n's rising edge, from edge + line to the next rising edge's middle, the output that should be
  high stays at or above 0.9 of the supply and the other at or below 0.1 (the lowest and the highest over the
  window, so a glitch between the gate's two reads is seen);
- resolve: on a cycle whose decision differs from the one before, the time from the edge's middle to both outputs
  past 0.9 / 0.1;
- both outputs at the next edge's middle, so that a cycle not valid is told wrong (the other way round there) or
  late.
"""
import math
import os
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
CELL = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(CELL))
sys.path.insert(0, ROOT)
sys.path.insert(0, CELL)
os.environ["OMP_NUM_THREADS"] = "1"

from spec import profile as profile_mod  # noqa: E402
from sim import spice  # noqa: E402
import generate  # noqa: E402
import json  # noqa: E402

PROFILE = os.path.join(ROOT, "profiles", "ihp-sg13g2.json")
JOBS = int(os.environ.get("CS1_JOBS", "3"))
if JOBS > 3:
    raise SystemExit("at most three simulators at once (the brief)")


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


FIG = load_json(os.path.join(CELL, "figures.json"))
TARGETS = load_json(os.path.join(ROOT, "spec", "targets.json"))
PROF = profile_mod.load(PROFILE)
LINE_PS = TARGETS["pass_lines"]["F2"]["resolve_within_ps"]
PERIOD_PS = 2.0 * LINE_PS
EDGE_PS = TARGETS["stand_ins"]["ideal_phase_source"]["edge_time_of_period"] * PERIOD_PS
FULL_V = 0.4


def corner(name="slow", temperature=None):
    c = PROF.corner(name)
    if temperature is not None:
        c["temperature_c"] = float(temperature)
    return c


def sampler_text(mismatch=False, caps=None):
    """The generator's netlist for the profile of record; caps: {node: fF} added inside the subcircuit."""
    text, decl, sz = generate.generate(PROFILE, mismatch)
    if caps:
        extra = ["Cw_%s %s vss %.4gf" % (node, node, ff) for node, ff in sorted(caps.items())]
        text = text.replace(".ends sampler", "\n".join(extra) + "\n.ends sampler")
    return text, decl, sz


class Clock(object):
    """0 to the supply, mid-rise of edge n at t0 + n period, high for half a period (mid to mid), linear edges."""

    def __init__(self, t0, edge=EDGE_PS, period=PERIOD_PS, high=None):
        self.t0, self.edge, self.period = t0, edge, period
        self.high = period / 2.0 if high is None else high

    def at(self, n):
        return self.t0 + n * self.period

    def source(self, node, vdd="{vdd}"):
        return "V%s %s 0 pulse(0 %s %.4fp %.4fp %.4fp %.4fp %.4fp)" % (
            node, node, vdd, self.t0 - self.edge / 2.0, self.edge, self.edge, self.high - self.edge, self.period)


def pwl(points):
    return "pwl(%s)" % " ".join("%.4fp %.9g" % (t, v) for t, v in points)


def held_values(values, clk, step_ps=20.0, change_at=None):
    """PWL points of a differential input holding values[n] around edge n, changing (over step_ps) at
    change_at(n) (default the middle of the low phase before edge n)."""
    pts = []
    for n, v in enumerate(values):
        prev = values[n - 1] if n else v
        tc = clk.at(n) - (clk.period - clk.high) / 2.0 if change_at is None else change_at(n)
        tc = max(0.0, tc)
        pts += [(tc, prev), (tc + step_ps, v)]
    return pts


class Sampler(object):
    """One sampler instance: its clock, its decision values (one a cycle: the sign is the decision asked for, or
    None for a cycle not judged), its pins; vdd the node of its supply (the deck's `vdd` unless given)."""

    def __init__(self, k, clk, values, ip, inn, clk_node, subckt="sampler", vdd="vdd"):
        self.k, self.clk, self.values, self.ip, self.inn, self.clk_node, self.subckt = k, clk, values, ip, inn, clk_node, subckt
        self.op, self.on = "op%d" % k, "on%d" % k
        self.vdd = vdd


def load_lines(k, side, node, count=4):
    ri = FIG["kit"]["reference_inverter"]
    out = []
    for j in range(count):
        out.append("Xl%d%s%dn l%d%s%d %s vss vss sg13_lv_nmos w=%gu l=%gu ng=1 m=1" % (
            k, side, j, k, side, j, node, ri["n_w_um"]["value"], ri["n_l_um"]["value"]))
        out.append("Xl%d%s%dp l%d%s%d %s vddl vddl sg13_lv_pmos w=%gu l=%gu ng=1 m=1" % (
            k, side, j, k, side, j, node, ri["p_w_um"]["value"], ri["p_l_um"]["value"]))
    return out


def drive(k, cm, diff_pts, tone=None, rin=None, ip=None, inn=None):
    """Sources for one input pair: a differential PWL about cm, the common-mode tone (peak V, GHz, degrees at t=0)
    on both, each pin straight from its source or through rin ohms. Returns (lines, ip, inn)."""
    ip = ip or "ip%d" % k
    inn = inn or "in%d" % k
    t = ""
    if tone:
        amp, f, ph = tone
        t = " + %.9g*sin(%.12g*time + %.12g)" % (amp, 2 * math.pi * f * 1e9, math.radians(ph))
    sp, sn = (ip, inn) if rin is None else ("%s_s" % ip, "%s_s" % inn)
    lines = ["Vd%d d%d 0 %s" % (k, k, pwl(diff_pts)),
             "Bp%d %s 0 V = %.9g + 0.5*v(d%d)%s" % (k, sp, cm, k, t),
             "Bn%d %s 0 V = %.9g - 0.5*v(d%d)%s" % (k, sn, cm, k, t)]
    if rin is not None:
        lines += ["Rp%d %s %s %.6g" % (k, sp, ip, rin), "Rn%d %s %s %.6g" % (k, sn, inn, rin)]
    return lines, ip, inn


def measures(s, vdd_hi, vdd_lo):
    """The .meas lines of one sampler, and the names to read."""
    hi, lo = 0.9 * vdd_hi, 0.1 * vdd_lo
    out = []
    for n, v in enumerate(s.values):
        if v is None:
            continue
        a, b = s.clk.at(n) + LINE_PS, s.clk.at(n + 1)
        for side, node in (("p", s.op), ("n", s.on)):
            out.append(".meas tran mn%d_%d_%s min v(%s) from=%.4fp to=%.4fp" % (s.k, n, side, node, a, b))
            out.append(".meas tran mx%d_%d_%s max v(%s) from=%.4fp to=%.4fp" % (s.k, n, side, node, a, b))
            # each output at the window's end, the next edge's middle: whether a cycle not valid was late or wrong
            out.append(".meas tran e%s%d_%d find v(%s) at=%.4fp" % (side, s.k, n, node, b))
        if n and s.values[n - 1] is not None and (s.values[n - 1] > 0) != (v > 0):
            up, dn = (s.op, s.on) if v > 0 else (s.on, s.op)
            te = s.clk.at(n)
            out.append(".meas tran tu%d_%d when v(%s)=%.6g rise=1 from=%.4fp to=%.4fp" % (s.k, n, up, hi, te, s.clk.at(n + 1)))
            out.append(".meas tran td%d_%d when v(%s)=%.6g fall=1 from=%.4fp to=%.4fp" % (s.k, n, dn, lo, te, s.clk.at(n + 1)))
    return out


def judge(m, s, vdd_hi, vdd_lo):
    """{"cycles": judged, "bad": [n, ...], "worst": slowest resolve ps (inf if a crossing is missing), "n_t": number
    of resolve times, "wrong": [n, ...] the cycles not valid whose outputs at the next edge's middle are the other
    way round or not read (the rest of "bad" were late), "no_t": [(n, outp, outn at the next edge's middle), ...] the resolve
    times not found}."""
    hi, lo = 0.9 * vdd_hi, 0.1 * vdd_lo
    r = {"cycles": 0, "bad": [], "worst": 0.0, "n_t": 0, "wrong": [], "no_t": []}
    for n, v in enumerate(s.values):
        if v is None:
            continue
        r["cycles"] += 1
        mp, mn = m.get("mn%d_%d_p" % (s.k, n)), m.get("mn%d_%d_n" % (s.k, n))
        xp, xn = m.get("mx%d_%d_p" % (s.k, n)), m.get("mx%d_%d_n" % (s.k, n))
        ep, en = m.get("ep%d_%d" % (s.k, n)), m.get("en%d_%d" % (s.k, n))
        if None in (mp, mn, xp, xn):
            bad = True
        elif v > 0:
            bad = not (mp >= hi and xn <= lo)
        else:
            bad = not (mn >= hi and xp <= lo)
        if bad:
            r["bad"].append(n)
            if ep is None or en is None or (ep > en) != (v > 0):
                r["wrong"].append(n)
        if n and s.values[n - 1] is not None and (s.values[n - 1] > 0) != (v > 0):
            tu, td = m.get("tu%d_%d" % (s.k, n)), m.get("td%d_%d" % (s.k, n))
            t = float("inf") if tu is None or td is None else max(tu, td) * 1e12 - s.clk.at(n)
            if tu is None or td is None:
                r["no_t"].append((n, ep, en))
            r["worst"] = max(r["worst"], t)
            r["n_t"] += 1
    return r


class Deck(object):
    def __init__(self, name, text, crn=None, supply=None, vdd_hi=None, vdd_lo=None, seed=None, clock_v=None):
        """supply: the sampler's supply source spec (default the corner's, ideal); vdd_hi / vdd_lo: the supply the
        0.9 and 0.1 levels are taken of, for the high and the low output (default the corner's); clock_v: the
        clocks' high level in V (default the corner's supply, whatever the sampler's supply is)."""
        self.name, self.text = name, text
        self.crn = crn or corner()
        v = self.crn["supply_v"]
        self.vdd_hi = v if vdd_hi is None else vdd_hi
        self.vdd_lo = v if vdd_lo is None else vdd_lo
        self.supply = supply or "{vdd}"
        self.seed = seed
        self.clock_v = clock_v
        self.lines = [text, "Vss vss 0 0", "Vdd vdd 0 %s" % self.supply, "Vddl vddl 0 {vdd}"]
        self.clocks = {}
        self.samplers = []
        self.extra_meas = []
        self.t_end = 0.0

    def clock(self, node, clk):
        if node not in self.clocks:
            self.clocks[node] = clk
            self.lines.append(clk.source(node) if self.clock_v is None else clk.source(node, "%.6g" % self.clock_v))
        return clk

    def add(self, s, loads=4):
        self.samplers.append(s)
        self.lines.append("Xs%d %s %s %s %s %s %s vss %s" % (s.k, s.ip, s.inn, s.clk_node, s.op, s.on, s.vdd, s.subckt))
        self.lines += load_lines(s.k, "p", s.op, loads) + load_lines(s.k, "n", s.on, loads)
        self.t_end = max(self.t_end, s.clk.at(len(s.values)) + 10.0)

    def body(self):
        meas = []
        for s in self.samplers:
            meas += measures(s, self.vdd_hi, self.vdd_lo)
        return "\n".join(self.lines + [".tran 10p %.4fp" % self.t_end] + meas + self.extra_meas)

    def run(self, timeout=3000):
        r = spice.run(PROF.kit, self.crn, self.body(), self.name, cells=False, seed=self.seed, timeout=timeout)
        return r.measures, {s.k: judge(r.measures, s, self.vdd_hi, self.vdd_lo) for s in self.samplers}


def run_all(decks):
    """Run decks at most JOBS at once; [(measures, results)] in order."""
    with ThreadPoolExecutor(max_workers=JOBS) as ex:
        return list(ex.map(lambda d: d.run(), decks))


def check1_values(small, repeats=4, full=FULL_V):
    vals = []
    for _ in range(repeats):
        vals += [full, -small, -full, small]
    return vals


def tone(phase_deg, mv_pp=150.0, mhz=120.0):
    return (mv_pp / 2000.0, mhz / 1000.0, phase_deg)


def own_input_deck(name, text, cases, crn=None, supply=None, vdd_hi=None, vdd_lo=None, edge=EDGE_PS, rin=None, seed=None,
                   clock_v=None):
    """cases: [(cm, values, tone or None)], each its own sampler on one shared clock and its own ideal input."""
    d = Deck(name, text, crn, supply, vdd_hi, vdd_lo, seed, clock_v)
    clk = d.clock("clk", Clock(PERIOD_PS, edge=edge))
    for k, (cm, values, tn) in enumerate(cases):
        lines, ip, inn = drive(k, cm, held_values(values, clk), tn, rin)
        d.lines += lines
        d.add(Sampler(k, clk, values, ip, inn, "clk"))
    return d


def summary(results):
    """(cycles, bad cycles, slowest resolve)."""
    cyc = sum(r["cycles"] for r in results.values())
    bad = sum(len(r["bad"]) for r in results.values())
    worst = max([r["worst"] for r in results.values()] + [0.0])
    return cyc, bad, worst


def kinds(results):
    """(cycles not valid that were wrong or not read at the next edge's middle, [(sampler, cycle, outp, outn) of
    each resolve time not found])."""
    wrong = sum(len(r["wrong"]) for r in results.values())
    no_t = [(k, n, ep, en) for k in sorted(results) for n, ep, en in results[k]["no_t"]]
    return wrong, no_t
