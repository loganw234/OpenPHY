"""CT1's own bench for the output stage: decks, runs and an eye, written from gate F3's README (its interface and
its pad network), not from the gate's code, which this file does not read.

    from bench import Case, run_cases
    res = run_cases([Case(rate=5.0, level=6.0, cap_pf=1.016), ...], netlist, corner, jobs=3)

Each case: the stage (`.subckt txstage`) on a pattern repeated from time zero, its clocks from sim/phases.py
(phases 0, 2, 4 and 6 at a quarter of the rate; each clock's rising edge and high time can be moved), its data
changing 1 UI before its clock's rising crossing, the pad network of spec/targets.json pad_model (the capacitance
given, the bond wire, 50 ohm to a common node held by 10 pF), a clean supply or a tone. The eye is measured at the
far side, v(fp) - v(fn): every 0 V crossing over one repetition folded at 1 UI, the width the widest free arc;
the height at that arc's centre; the pattern checked under a cyclic shift.
"""
import io
import json
import math
import multiprocessing
import os
import shutil
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import phases, spice   # noqa: E402

KIT = "ihp-sg13g2"
# PCI Express's compliance pattern, 8b/10b: K28.5 (running disparity -), D21.5, K28.5 (+), D10.2
COMPLIANCE = [int(b) for b in "0011111010" "1010101010" "1100000101" "0101010101"]
START = 0.5            # clock periods before clock 0's first rising crossing
LEVEL_PINS = {0.0: (0, 0), 3.5: (1, 0), 6.0: (0, 1)}


def prbs7(n=127):
    """PRBS7 (x^7 + x^6 + 1), one period."""
    s, out = 0x7F, []
    for _ in range(n):
        b = ((s >> 6) ^ (s >> 5)) & 1
        s = ((s << 1) | b) & 0x7F
        out.append(b)
    return out


def targets():
    with io.open(os.path.join(ROOT, "spec", "targets.json"), encoding="utf-8") as f:
        return json.load(f)


class Case(object):
    def __init__(self, rate, level, cap_pf, p=(0, 0, 0, 0), d=(0, 0, 0, 0), tone=None, pattern=None, lead=12,
                 key=None, still=None, step_of_ui=0.02, probes=(), still_data=(1, 1, 1, 1), dem=None, corner=None,
                 clocks_follow_vdd=False, ideal=None, adm=None, currents=False):
        self.rate, self.level, self.cap_pf = rate, level, cap_pf
        self.p, self.d, self.tone = list(p), list(d), tone       # p, d in UI; tone (Hz, phase in degrees at t=0)
        self.pattern = list(pattern or COMPLIANCE)
        self.lead = lead
        self.key = key or "c%g_%g_%g" % (rate, level, cap_pf)
        self.still = still                                       # None, or "noise" / "op" / "adm"
        self.step_of_ui = step_of_ui
        self.probes = list(probes)
        self.still_data = list(still_data)                       # the data inputs' levels when held still
        self.dem = dem                                           # (dem0, dem1) in place of the level's pins
        self.corner = corner                                     # a corner in place of the run's
        self.clocks_follow_vdd = clocks_follow_vdd               # each clock's high level is v(vdd), tone and all
        self.ideal = ideal               # None, or {"edge_ps": ..., "cd_pf": ...}: an ideal source, no stage
        self.adm = adm                   # for "adm": "out" (op given) or a source's name ("vph0", "vd0", ...)
        self.op = None                   # for adm "out": (v(outp), v(outn)) of the held operating point
        self.currents = currents         # for "op": the clocks' and data inputs' currents too, after the rest


def dem_pins(case):
    return tuple(case.dem) if case.dem is not None else LEVEL_PINS[case.level]


def follow_vdd(line):
    """A clock source's line rewritten so that its high level is v(vdd), tone and all: a pulse of 0 to 1 V and a
    behavioural source taking it times v(vdd) (a design run's bench only)."""
    name, node = line.split()[0], line.split()[1]
    base = line.replace("%s %s 0 pulse(0 {vdd} " % (name, node), "%sn %sn 0 pulse(0 1 " % (name, node))
    if base == line:
        raise ValueError("not a clock source of 0 to {vdd}: %s" % line)
    return [base, "B%s %s 0 V=v(%sn)*v(vdd)" % (name[1:], node, node)]


def ideal_lines(case, ui, t0, n_bits, tg):
    """The gate README's ideal source as CT1's bench writes it (from that README, not the gate's code): each side a
    voltage behind 50 ohm, the de-emphasis exactly as asked, linear edges of case.ideal["edge_ps"] (1 ps unless
    given) centred on each bit's boundary t0 + g UI; with case.ideal["cd_pf"] from each output to vss, a stage's
    own drains. Bit g carries the pattern's bit g - lead."""
    edge = case.ideal.get("edge_ps", 1.0)
    post = (1.0 - 10 ** (-case.level / 20.0)) / 2.0
    pat, n = case.pattern, len(case.pattern)

    def lev(g):
        b, a = (1 if pat[(g - case.lead) % n] else -1), (1 if pat[(g - 1 - case.lead) % n] else -1)
        return (1.0 - post) * b - post * a
    amp = 0.45            # V a side behind 50 ohm: 900 mV peak to peak differential at a transition bit, far side
    pts = [(0.0, lev(0))]
    for g in range(1, n_bits):
        tb = t0 + g * ui
        pts += [(tb - edge / 2.0, lev(g - 1)), (tb + edge / 2.0, lev(g))]
    out = []
    for side, sign in (("p", 1.0), ("n", -1.0)):
        out.append("Vsrc%s s%s 0 pwl(%s)" % (side, side, " ".join("%.4fp %.6f" % (t, 0.6 + sign * amp * v)
                                                                    for t, v in pts)))
        out.append("Rsrc%s s%s out%s %.6g" % (side, side, side, tg["pad_model"]["termination_ohm"]["value"]))
        if case.ideal.get("cd_pf"):
            out.append("Cd%s out%s 0 %.6gp" % (side, side, case.ideal["cd_pf"]))
    return out


# bit 0's window, held still: clocks 0 and 3 high, 1 and 2 low (clock k rises k UI after clock 0, high 2 UI)
STILL_CLOCKS = (1, 0, 0, 1)
NOISE_BAND = (1e4, 2e10)
ADM_BAND = (12, 0.25e9, 3e9)       # points, from, to (Hz): the admittances' band, the gate's return loss's
CURRENTS = ["vph0", "vph2", "vph4", "vph6", "vd0", "vd1", "vd2", "vd3"]


def pad_lines(case, tg, noisy=True):
    padm = tg["pad_model"]
    q = "" if noisy else " noisy=0"
    return ["Cpp outp 0 %.6gp" % case.cap_pf, "Cpn outn 0 %.6gp" % case.cap_pf,
            "Lp outp fp %.6gn" % padm["bond_inductance_nh"]["value"],
            "Ln outn fn %.6gn" % padm["bond_inductance_nh"]["value"],
            "Rtp fp cm %.6g%s" % (padm["termination_ohm"]["value"], q),
            "Rtn fn cm %.6g%s" % (padm["termination_ohm"]["value"], q), "Ccm cm 0 10p"]


def still_deck(case, netlist, corner, tg):
    """The stage held still in bit 0's window, the data inputs at case.still_data (every one at 1 unless given): its
    operating point ("op": v(fp) - v(fn), with case.currents the inputs' currents too), or ("noise") the output
    noise v(fp, fn) from 10 kHz to 20 GHz with the terminations noiseless, or ("adm") an admittance over ADM_BAND:
    adm "out" the outputs' own, held at case.op by sources carrying 0.5 V of AC a side in opposite phase (no pad
    network); adm a source's name, that input's, 1 V of AC on it."""
    d0, d1 = dem_pins(case)
    ac = case.adm if case.still == "adm" else None

    def src(name, node, level):
        return "%s %s 0 dc %s%s" % (name, node, level, " ac 1" if ac == name.lower() else "")
    lines = [src("Vdd", "vdd", "{vdd}") + (" ac 1" if case.still == "noise" else "")]
    lines += [src("Vph%d" % (2 * k), "ph%d" % (2 * k), "{vdd}" if STILL_CLOCKS[k] else "0") for k in range(4)]
    lines += ["Vdem0 dem0 0 %s" % ("{vdd}" if d0 else "0"), "Vdem1 dem1 0 %s" % ("{vdd}" if d1 else "0")]
    lines += [src("Vd%d" % k, "d%d" % k, "{vdd}" if case.still_data[k] else "0") for k in range(4)]
    lines += [netlist.strip("\n"), "Xdut d0 d1 d2 d3 ph0 ph2 ph4 ph6 dem0 dem1 outp outn vdd 0 txstage"]
    if ac == "out":
        vp, vn = case.op
        lines += ["Vap outp 0 dc %.6f ac 0.5" % vp, "Van outn 0 dc %.6f ac 0.5 180" % vn]
    else:
        lines += pad_lines(case, tg, noisy=False)
    lines += [".control", "set num_threads=1", "set wr_singlescale", "option numdgt=8"]
    if case.still == "adm":
        # the admittance into the stage: the source's current out of its + node, over its AC voltage
        name, volts = ("vap", 0.5) if ac == "out" else (ac, 1.0)
        lines += ["ac lin %d %g %g" % ADM_BAND, "let yr = real(-i(%s)) / %g" % (name, volts),
                  "let yi = imag(-i(%s)) / %g" % (name, volts), "wrdata wave.txt yr yi", ".endc"]
    elif case.still == "noise":
        lines += ["noise v(fp,fn) Vdd dec 20 %g %g" % NOISE_BAND, "setplot noise1",
                  "wrdata wave.txt onoise_spectrum", ".endc"]
    else:
        lines += ["op", "wrdata wave.txt v(fp) v(fn) v(outp) v(outn)" + "".join(" v(xdut.%s)" % q for q in case.probes)
                  + "".join(" i(%s)" % c for c in (CURRENTS if case.currents else [])), ".endc"]
    return "\n".join(lines), 0.0


def noise_rms(data, band=NOISE_BAND):
    f, s = data[:, 0], data[:, 1]
    sel = (f >= band[0] * (1 - 1e-9)) & (f <= band[1] * (1 + 1e-9))
    integ = getattr(np, "trapezoid", None) or np.trapz
    return float(math.sqrt(integ(s[sel] ** 2, f[sel])))


def deck(case, netlist, corner, tg):
    if case.still:
        return still_deck(case, netlist, corner, tg)
    ui = 1000.0 / case.rate
    freq = case.rate / 4.0
    lines = []
    if case.tone:
        f_hz, ph = case.tone[0], case.tone[1]
        amp = 0.5 * tg["assumed"]["tx_stage_supply_tone"]["value"]["supply_share_pp"] * corner["supply_v"]
        if len(case.tone) > 2:
            amp = case.tone[2]
        lines.append("Vdd vdd 0 dc {vdd} sin({vdd} %.6g %.9g 0 0 %.6f)" % (amp, f_hz, ph))
    else:
        lines.append("Vdd vdd 0 {vdd}")
    pat, n = case.pattern, len(case.pattern)
    n_total = case.lead + n + 8
    n_total += (-n_total) % 4
    t_start = phases.crossing_ps(tg, freq, 0, cycle=0, start_periods=START) + case.lead * ui
    t_stop = t_start + (n + 2) * ui
    if case.ideal is not None:
        # no stage: bit g's boundary where the stage's would be, clock 0's first crossing plus g UI
        lines += ideal_lines(case, ui, phases.crossing_ps(tg, freq, 0, cycle=0, start_periods=START), n_total, tg)
    else:
        for k in range(4):
            src = phases.netlist(tg, freq, late_ps={2 * k: case.p[k] * ui}, duty=0.5 + case.d[k] * ui / (4 * ui),
                                 node="ph", start_periods=START)
            line = [l for l in src if l.startswith("Vph%d " % (2 * k))][0]
            lines += follow_vdd(line) if case.clocks_follow_vdd else [line]
        d0, d1 = dem_pins(case)
        lines += ["Vdem0 dem0 0 %s" % ("{vdd}" if d0 else "0"), "Vdem1 dem1 0 %s" % ("{vdd}" if d1 else "0")]
        edge = phases.spec(tg)["edge_time_of_period"] * 4 * ui
        for k in range(4):
            def bit(g):
                return pat[(g - case.lead) % n]
            pts = [(0.0, bit(k - 4))]
            for m in range(n_total // 4):
                t = phases.crossing_ps(tg, freq, 2 * k, cycle=m, start_periods=START) - ui
                pts.append((t - edge / 2, bit(4 * m + k - 4)))
                pts.append((t + edge / 2, bit(4 * m + k)))
            lines.append("Vd%d d%d 0 pwl(%s)" % (k, k, " ".join("%.4fp %s" % (t, "{vdd}" if v else "0")
                                                              for t, v in pts)))
        lines += [netlist.strip("\n"), "Xdut d0 d1 d2 d3 ph0 ph2 ph4 ph6 dem0 dem1 outp outn vdd 0 txstage"]
    lines += pad_lines(case, tg)
    step = ui * case.step_of_ui
    vec = "v(fp) v(fn) i(Vdd) v(outp) v(outn)" + "".join(" v(xdut.%s)" % p for p in case.probes)
    lines += [".control", "set num_threads=1", "set wr_singlescale", "option numdgt=8",
              "tran %.4fp %.4fp 0 %.4fp" % (step / 2, t_stop, step), "wrdata wave.txt %s" % vec, ".endc"]
    return "\n".join(lines), t_start


def simulate(args):
    case, netlist, corner, tg = args
    corner = case.corner or corner
    body, t_start = deck(case, netlist, corner, tg)
    try:
        r = spice.run(KIT, corner, body, "ct1_" + case.key.replace("/", "_"), cells=False, timeout=3000)
    except spice.SpiceError as exc:
        return case.key, None, str(exc)[-3000:]
    wave = os.path.join(r.workdir, "wave.txt")
    if not os.path.exists(wave):
        log = ""
        for name in sorted(os.listdir(r.workdir)):
            if name.endswith((".log", ".out")):
                with io.open(os.path.join(r.workdir, name), encoding="utf-8", errors="replace") as f:
                    log += f.read()[-1500:]
        return case.key, None, "the simulator wrote no wave.txt: " + log
    data = np.atleast_2d(np.loadtxt(wave))
    shutil.rmtree(r.workdir, ignore_errors=True)
    return case.key, (data, t_start), None


def run_cases(cases, netlist, corner, jobs=3):
    tg = targets()
    work = [(c, netlist, corner, tg) for c in cases]
    if jobs <= 1 or len(work) == 1:
        res = list(map(simulate, work))
    else:
        with multiprocessing.get_context("fork").Pool(min(jobs, len(work))) as pool:
            res = pool.map(simulate, work)
    return {k: (v, e) for k, v, e in res}


def crossings(t, v, lo, hi):
    s = np.signbit(v)
    i = np.where(s[1:] != s[:-1])[0]
    tc = t[i] - v[i] * (t[i + 1] - t[i]) / (v[i + 1] - v[i])
    slope = (v[i + 1] - v[i]) / (t[i + 1] - t[i])
    keep = (tc >= lo) & (tc < hi)
    return tc[keep], slope[keep]


def eye(data, t_start, ui, pat, s0=None):
    """Width (UI), height (mV), swing (mV pp of the transition bits), de-emphasis (dB), the crossings by place."""
    t = data[:, 0] * 1e12
    vd = data[:, 1] - data[:, 2]
    n = len(pat)
    if s0 is None:
        tc, _ = crossings(t, vd, t_start, t_start + n * ui)
        if len(tc) < 2:
            return {"open": False, "why": "fewer than two crossings"}
        ph = np.sort(np.mod(tc - t_start, ui))
        gaps = np.diff(np.concatenate([ph, [ph[0] + ui]]))
        j = int(np.argmax(gaps))
        s0 = t_start + float(np.mod(ph[j] + gaps[j] / 2.0, ui))
    tc, slope = crossings(t, vd, s0, s0 + n * ui)
    out = {"s0": s0}
    if len(tc) < 2:
        out.update(open=False, why="fewer than two crossings")
        return out
    ph = np.sort(np.mod(tc - s0, ui))
    gaps = np.diff(np.concatenate([ph, [ph[0] + ui]]))
    idx = np.floor((tc - s0) / ui).astype(int)
    cross, multi = {}, False
    for i, x in zip(idx, tc):
        multi = multi or int(i) in cross
        cross[int(i)] = float(x)
    samp = np.interp(s0 + np.arange(n) * ui, t, vd)
    got = [1 if x > 0 else 0 for x in samp]
    shifts = [k for k in range(n) if all(got[i] == pat[(i + k) % n] for i in range(n))]
    ok = bool(shifts) and not multi
    sent = np.array([pat[(i + (shifts[0] if shifts else 0)) % n] for i in range(n)])
    trans = sent != np.roll(sent, 1)
    a_tr = float(np.mean(np.abs(samp[trans])))
    a_nt = float(np.mean(np.abs(samp[~trans]))) if (~trans).any() else float("nan")
    height = 1e3 * (float(samp[sent == 1].min()) - float(samp[sent == 0].max()))
    vcm = 0.5 * (data[:, 1] + data[:, 2])
    sel = (t >= s0) & (t <= s0 + n * ui)
    out.update(open=ok, why="" if ok else ("pattern" if not shifts else "more than one crossing in a bit"),
               width_ui=float(gaps.max()) / ui if ok else 0.0, height_mv=height if ok else 0.0,
               swing_mv=2e3 * a_tr, deemph_db=20 * math.log10(a_tr / a_nt) if a_nt > 0 else float("nan"),
               cross=cross, slew_min=float(np.min(np.abs(slope))), slew_med=float(np.median(np.abs(slope))),
               cm_mv=1e3 * float(np.mean(vcm[sel])),
               cm_pp_mv=1e3 * float(vcm[sel].max() - vcm[sel].min()),
               idd_ma=-1e3 * float(np.mean(data[sel, 3])))
    return out


def slot_spread(e, ui):
    """The crossings' places folded at 1 UI, by the bit slot (mod 4) of the bit they start: {slot: (min, max) ps}."""
    out = {}
    for i, x in e["cross"].items():
        ph = math.fmod(x - e["s0"], ui)
        out.setdefault(i % 4, []).append(ph)
    return {k: (min(v), max(v)) for k, v in out.items()}
