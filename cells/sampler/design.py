#!/usr/bin/env python3
"""Parcel F2's design bench (CS1): the runs that chose the sampler's design figures. Not the gate, and not read
by the generator: its decks are its own, written here, and it reads nothing under cells/sampler/gate/.

Inside the pinned image (it needs ngspice and the kit), from the tree's root:

    python3 -I -B cells/sampler/design.py resolve [--profile P] [--set KEY=V ...] [--sweep KEY=V1,V2,...] [--jobs N]
        the decision time of check 1's kind of pattern (+full, -small, -full, +small, four times; each small input
        after a full-swing decision the other way), at both ends of the common-mode range, the common-mode tone on
        at four phases, four reference inverters on each output, at the profile's slow corner. Prints, for each
        variant and case, the slowest time from the clock's mid-rise to both outputs past 0.9 / 0.1 of the supply,
        the number of cycles not valid at the line or not held until one edge time before the next rising edge, and
        the front end's own decision time (its falling node through half the supply).

--set and --sweep name a design figure of figures.json's "design" table (by its key), or `scale`, which takes the
scale S as given in place of the method's step 3; a variant is one choice of every swept figure. --around K1,K2
--factors F1,F2 runs the base and then each named figure alone times each factor. Sizes otherwise come from the
method (sizing.py) on the profile given. When `scale` is swept the run ends on the least-squares fit of step 3's
figures a and b over the variants whose every cycle was valid and held.
"""
import argparse
import itertools
import json
import math
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
os.environ["OMP_NUM_THREADS"] = "1"

from spec import profile as profile_mod  # noqa: E402
from sim import spice  # noqa: E402
import circuit  # noqa: E402
import sizing  # noqa: E402


class Clock(object):
    """A clock from 0 to the supply: period T ps, mid-rise of edge n at t0 + n T, high (mid to mid) T/2, linear
    edges of `edge` ps; or stretched: the same low phase, the high phase `stretch` half-periods long."""

    def __init__(self, period, edge, t0, stretch=1):
        self.period_base = period
        self.low = period / 2.0
        self.high = stretch * period / 2.0
        self.period = self.low + self.high
        self.edge = edge
        self.t0 = t0

    def at(self, n):
        return self.t0 + n * self.period

    def source(self, node):
        return "V%s %s 0 pulse(0 {vdd} %.4fp %.4fp %.4fp %.4fp %.4fp)" % (
            node, node, self.t0 - self.edge / 2.0, self.edge, self.edge, self.high - self.edge, self.period)


def input_lines(k, cm, values, clk, step_ps, tone=None):
    """The input of instance k: differential values[n] held around edge n, changing in the middle of each low phase
    over step_ps; tone (peak V, GHz, degrees at t=0) the same sine on both pins."""
    pts = []
    for n, v in enumerate(values):
        prev = values[n - 1] if n else v
        tc = max(0.0, clk.at(n) - clk.low / 2.0)
        pts += ["%.4fp %.9g" % (tc, prev), "%.4fp %.9g" % (tc + step_ps, v)]
    t = ""
    if tone:
        amp, f, ph = tone
        t = " + %.9g*sin(%.12g*time + %.12g)" % (amp, 2 * math.pi * f * 1e9, math.radians(ph))
    return ["Vd%d d%d 0 pwl(%s)" % (k, k, " ".join(pts)),
            "Bp%d ip%d 0 V = %.9g + 0.5*v(d%d)%s" % (k, k, cm, k, t),
            "Bn%d in%d 0 V = %.9g - 0.5*v(d%d)%s" % (k, k, cm, k, t)]


def load_lines(k, side, node, fig, count):
    """count reference inverters on node, transistor by transistor, as the kit's cell netlist has them (figures.json
    reference_inverter), on a supply of their own."""
    ri = fig["kit"]["reference_inverter"]
    out = []
    for j in range(count):
        out.append("Xl%d%s%dn l%d%s%d %s vss vss sg13_lv_nmos w=%gu l=%gu ng=1 m=1" % (k, side, j, k, side, j, node,
                   ri["n_w_um"]["value"], ri["n_l_um"]["value"]))
        out.append("Xl%d%s%dp l%d%s%d %s vddl vddl sg13_lv_pmos w=%gu l=%gu ng=1 m=1" % (k, side, j, k, side, j, node,
                   ri["p_w_um"]["value"], ri["p_l_um"]["value"]))
    return out


def instance(k, clk_node, fig, loads=4):
    lines = ["Xs%d ip%d in%d %s op%d on%d vdd vss sampler" % (k, k, k, clk_node, k, k)]
    lines += load_lines(k, "p", "op%d" % k, fig, loads)
    lines += load_lines(k, "n", "on%d" % k, fig, loads)
    return lines


def resolve_deck(text, fig, vdd, cms, smalls, offsets, clk, deadline, hold_before, full, repeats=4, step_ps=20.0,
                 tone_mv_pp=150.0, tone_mhz=120.0):
    """One deck: an instance for each (cm, small, offset). Returns (body, cases) where cases lists
    (k, cm, small, offset, values)."""
    body = [text, "Vss vss 0 0", "Vdd vdd 0 {vdd}", "Vddl vddl 0 {vdd}", clk.source("clk")]
    meas, cases = [], []
    k = 0
    hi, lo = 0.9 * vdd, 0.1 * vdd
    for cm in cms:
        for s in smalls:
            for off in offsets:
                vals = []
                for _ in range(repeats):
                    vals += [full, -s, -full, s]
                tone = None if off is None else (tone_mv_pp / 2000.0, tone_mhz / 1000.0, off)
                body += input_lines(k, cm, vals, clk, step_ps, tone)
                body += instance(k, "clk", fig)
                for n, v in enumerate(vals):
                    te = clk.at(n)
                    for side in ("p", "n"):
                        meas.append(".meas tran v%d_%d_%s find v(o%s%d) at=%.4fp" % (k, n, side, side, k, te + deadline))
                        meas.append(".meas tran h%d_%d_%s find v(o%s%d) at=%.4fp" % (k, n, side, side, k, clk.at(n + 1) - hold_before))
                    if n and (vals[n - 1] > 0) != (v > 0):
                        up, dn = ("op%d" % k, "on%d" % k) if v > 0 else ("on%d" % k, "op%d" % k)
                        meas.append(".meas tran tu%d_%d when v(%s)=%.6g rise=1 from=%.4fp to=%.4fp" % (k, n, up, hi, te, clk.at(n + 1)))
                        meas.append(".meas tran td%d_%d when v(%s)=%.6g fall=1 from=%.4fp to=%.4fp" % (k, n, dn, lo, te, clk.at(n + 1)))
                        front = "xs%d.sn" % k if v > 0 else "xs%d.sp" % k
                        meas.append(".meas tran tf%d_%d when v(%s)=%.6g fall=1 from=%.4fp to=%.4fp" % (k, n, front, 0.5 * vdd, te - clk.edge, clk.at(n + 1)))
                cases.append((k, cm, s, off, vals))
                k += 1
    n_end = len(cases[0][4])
    body.append(".tran 10p %.4fp" % (clk.at(n_end) + 10.0))
    return "\n".join(body + meas), cases


WAVE_NODES = ("clk", "xs0.dp", "xs0.dn", "xs0.sn", "xs0.sp", "xs0.snb", "xs0.spb", "op0", "on0")


def wave_meas(clk, cycle, t_from=-60.0, t_to=600.0, step=20.0):
    """A table of instance 0's nodes around one cycle's rising edge: .meas lines and their (name, t, node) keys."""
    lines, keys = [], []
    t = t_from
    i = 0
    while t <= t_to + 1e-9:
        for j, node in enumerate(WAVE_NODES):
            nm = "w%d_%d" % (i, j)
            lines.append(".meas tran %s find v(%s) at=%.4fp" % (nm, node, clk.at(cycle) + t))
            keys.append((nm, i, t, j))
        t += step
        i += 1
    return lines, keys


def print_wave(m, keys):
    rows = {}
    for nm, i, t, j in keys:
        rows.setdefault((i, t), {})[j] = m.get(nm)
    print("     t ps  " + " ".join("%7s" % n.replace("xs0.", "") for n in WAVE_NODES))
    for (i, t), r in sorted(rows.items()):
        print("  %7.1f  " % t + " ".join("%7.3f" % r[j] if r.get(j) is not None else "      -" for j in range(len(WAVE_NODES))))


def judge(m, cases, clk, vdd, deadline):
    """Per (cm, small): slowest resolve (ps, inf when a crossing is missing), cycles not valid at the line, cycles
    not held, slowest front-end decision."""
    hi, lo = 0.9 * vdd, 0.1 * vdd
    out = {}
    for k, cm, s, off, vals in cases:
        r = out.setdefault((cm, s), {"worst": 0.0, "late": 0, "unheld": 0, "front": 0.0, "n": 0})
        for n, v in enumerate(vals):
            r["n"] += 1
            vp, vn = m.get("v%d_%d_p" % (k, n)), m.get("v%d_%d_n" % (k, n))
            hp, hn = m.get("h%d_%d_p" % (k, n)), m.get("h%d_%d_n" % (k, n))
            a, b = (vp, vn) if v > 0 else (vn, vp)
            if a is None or b is None or not (a >= hi and b <= lo):
                r["late"] += 1
            else:
                c, d = (hp, hn) if v > 0 else (hn, hp)
                if c is None or d is None or not (c >= hi and d <= lo):
                    r["unheld"] += 1
            if n and (vals[n - 1] > 0) != (v > 0):
                tu, td, tf = m.get("tu%d_%d" % (k, n)), m.get("td%d_%d" % (k, n)), m.get("tf%d_%d" % (k, n))
                t = float("inf") if tu is None or td is None else max(tu, td) * 1e12 - clk.at(n)
                r["worst"] = max(r["worst"], t)
                if tf is not None:
                    r["front"] = max(r["front"], tf * 1e12 - clk.at(n))
                else:
                    r["front"] = float("inf")
    return out


def variants(args, base):
    """Each variant: the base design figures with one choice of every --set and --sweep."""
    fixed = dict(base)
    for s in args.set or []:
        key, _, v = s.partition("=")
        fixed[key] = float(v)
    if args.around:
        # the base, then each named figure alone times each factor, the others at the base
        out = [(dict(fixed), "base")]
        for key in args.around.split(","):
            for f in (float(x) for x in args.factors.split(",")):
                d = dict(fixed)
                d[key] = sizing.design_value(fixed, key) * f
                out.append((d, "%s=%g (x%g)" % (key, d[key], f)))
        return out
    axes = []
    for s in args.sweep or []:
        key, _, vs = s.partition("=")
        axes.append([(key, float(x)) for x in vs.split(",")])
    out = []
    for combo in itertools.product(*axes) if axes else [()]:
        d = dict(fixed)
        d.update(dict(combo))
        out.append((d, ", ".join("%s=%g" % kv for kv in combo) or "base"))
    return out


def run_resolve(args, prof, fig, targets):
    corner = prof.corner(args.corner)
    if args.temperature is not None:
        corner["temperature_c"] = args.temperature
    vdd = corner["supply_v"]
    L = targets["pass_lines"]["F2"]
    rate = targets["rates"][args.rate]
    f_ghz = rate["line_rate_gbps"] / 4.0
    period = 1000.0 / f_ghz
    deadline = 0.5 * period
    edge = targets["stand_ins"]["ideal_phase_source"]["edge_time_of_period"] * period
    clk = Clock(period, edge, period)
    smalls = [float(x) / 2000.0 for x in args.smalls.split(",")]
    offsets = [None] if args.tone_off else [args.phase_base + o for o in (0.0, 90.0, 180.0, 270.0)]
    jobs = []
    labels = {}
    for i, (d, label) in enumerate(variants(args, fig["design"])):
        labels[i] = label
        sz = sizing.sizes(prof, fig, targets, design=d, force_scale=d.get("scale"))
        cms = [float(x) for x in args.cms.split(",")] if args.cms else list(sz["_cm_range"])
        text = circuit.netlist(sz, sizing.models(fig), False)
        body, cases = resolve_deck(text, fig, vdd, cms, smalls, offsets, clk, deadline, edge, 0.4)
        wk = []
        if args.wave is not None:
            wl, wk = wave_meas(clk, args.wave)
            body += "\n" + "\n".join(wl)
        jobs.append((i, d, sz, body, cases, wk))

    def one(job):
        i, d, sz, body, cases, wk = job
        t0 = time.monotonic()
        try:
            r = spice.run(prof.kit, corner, body, "cs1_resolve_%d" % i, cells=False, timeout=3000)
            if wk:
                print("variant %d: instance 0 (cm %.3f, small %.2f mV), cycle %d" % (i, cases[0][1], 1000 * cases[0][2], args.wave))
                print_wave(r.measures, wk)
            return i, judge(r.measures, cases, clk, vdd, deadline), None, time.monotonic() - t0
        except spice.SpiceError as exc:
            return i, None, str(exc)[-600:], time.monotonic() - t0

    print("resolve: %s, %.4g V, %.4g C; clock %.4g GHz, line %.1f ps, edge %.1f ps; tone %s"
          % (corner["process_section"], vdd, corner["temperature_c"], f_ghz, deadline, edge,
             "off" if args.tone_off else "150 mVpp at 120 MHz, phases %s" % ", ".join("%g" % o for o in offsets)))
    with ThreadPoolExecutor(max_workers=args.jobs) as ex:
        results = list(ex.map(one, jobs))
    tau = prof.chain_delay_ps("slow").value()
    fit = []
    for (i, d, sz, body, cases, wk), (_, res, err, dt) in zip(jobs, results):
        swept = labels[i]
        if not err:
            smallest = min(s for (cm, s) in res)
            worst = max(r["worst"] for (cm, s), r in res.items() if s == smallest)
            bad = sum(r["late"] + r["unheld"] for r in res.values())
            fit.append((sz["_scale"], worst, bad))
        if args.quiet:
            if err:
                print("v%d %s ERROR %s" % (i, swept, err.replace("\n", " | ")[-200:]))
                continue
            print("v%d %-40s S %.3g e %.1f " % (i, swept, sz["_scale"], sz["_expect_ps"])
                  + " | ".join("%.2f/%g: %6.1f f%5.1f L%d H%d" % (cm, 1000 * s, r["worst"], r["front"], r["late"], r["unheld"])
                               for (cm, s), r in sorted(res.items())))
            continue
        print("variant %d (%s) %.0f s; S %.4g, the method expects %.1f ps" % (i, swept or "base", dt, sz["_scale"], sz["_expect_ps"]))
        print("  sizes: " + "; ".join("%s %.3g/%d" % (k, sz[k]["w_um"], sz[k]["ng"]) for k in circuit.SIZE_KEYS))
        if err:
            print("  ERROR " + err.replace("\n", " | "))
            continue
        for (cm, s), r in sorted(res.items()):
            print("  cm %.3f small %5.2f mV: slowest %7.1f ps, front %6.1f ps, late %d, unheld %d of %d"
                  % (cm, 1000 * s, r["worst"], r["front"], r["late"], r["unheld"], r["n"]))
    pts = [(4.0 / S, w / tau) for S, w, bad in fit if bad == 0 and math.isfinite(w)]
    if args.sweep and any(s.startswith("scale=") for s in args.sweep) and len(pts) >= 2:
        # step 3's figures: least squares of t / tau = a + b (4 / S) over the variants with every cycle valid and held
        n = float(len(pts))
        mx = sum(x for x, _ in pts) / n
        my = sum(y for _, y in pts) / n
        sxx = sum((x - mx) ** 2 for x, _ in pts)
        b = sum((x - mx) * (y - my) for x, y in pts) / sxx
        a = my - b * mx
        print("fit over %d variants (slowest case on the smallest input; tau %.4g ps): t / tau = a + b (4 / S), "
              "a %.4f, b %.4f" % (len(pts), tau, a, b))
        for x, y in pts:
            print("  S %.4g: measured %.1f ps, the fit %.1f ps, off %+.1f ps" % (4.0 / x, y * tau, (a + b * x) * tau, (y - a - b * x) * tau))
    return 0


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("resolve",))
    ap.add_argument("--profile", default=os.path.join(ROOT, "profiles", "ihp-sg13g2.json"))
    ap.add_argument("--set", action="append")
    ap.add_argument("--sweep", action="append")
    ap.add_argument("--around", default=None, help="design figures to move one at a time from the base")
    ap.add_argument("--factors", default="0.5,2", help="the factors --around applies")
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--rate", default="6g0")
    ap.add_argument("--corner", default="slow", help="a corner of the profile (the method sizes at the slow one whatever this is)")
    ap.add_argument("--temperature", type=float, default=None, help="the corner at this temperature (C)")
    ap.add_argument("--smalls", default="50,37.42", help="differential inputs in mV pp")
    ap.add_argument("--cms", default=None, help="common modes in V (default: the declared range's ends)")
    ap.add_argument("--tone-off", action="store_true")
    ap.add_argument("--phase-base", type=float, default=12.0)
    ap.add_argument("--wave", type=int, default=None, help="print instance 0's nodes around this cycle's edge")
    ap.add_argument("--quiet", action="store_true", help="one line a variant")
    args = ap.parse_args(argv)
    print("cells/sampler/design.py " + " ".join(argv))
    if args.jobs > 3:
        raise SystemExit("at most three simulators at once (the brief)")
    prof = profile_mod.load(args.profile)
    with open(os.path.join(HERE, "figures.json"), encoding="utf-8") as f:
        fig = json.load(f)
    with open(os.path.join(ROOT, "spec", "targets.json"), encoding="utf-8") as f:
        targets = json.load(f)
    return run_resolve(args, prof, fig, targets)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
