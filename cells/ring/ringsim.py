"""CR1's own ring runs: decks written here (not by the gate's bench), run through sim/spice.py.

The ring is wired as gate F1's README says it is (stage i takes p_{i-1}, n_{i-1} and drives p_i, n_i; stage 0 takes
n_3, p_3), with a capacitor from every phase node to ground for the interpolator stand-in. Everything else here is
CR1's choice: the start (a kick, or none: the supply ramped from 0 with small seeded noise currents), the run's
length and step, and the analysis (frequency, swings, duty cycles, the order of the eight phases, common mode).

Used inside the image only (python -I env/run -- python3 -I -B ...): sim/spice.py needs PDK_ROOT.
"""
import io
import math
import os
import random
import sys
import threading
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import spice          # noqa: E402
from spec import profile as profile_mod   # noqa: E402

P = ["p%d" % i for i in range(4)]
N = ["n%d" % i for i in range(4)]
_lock = threading.Lock()
_count = [0]


def noise_lines(seed, density, step_ps, tstop_ns, nodes):
    """White-ish current sources (a new normal value every step_ps), one per node, seeded: the form gate F1 uses for
    its own sources, drawn here by CR1's own generator."""
    out = []
    if not density > 0:
        return out
    sd = math.sqrt(density / (2.0 * step_ps * 1e-12))
    count = int(math.ceil(tstop_ns * 1000.0 / step_ps)) + 2
    for x in nodes:
        rng = random.Random("cr1:%d:%s" % (seed, x))
        pairs = ["%.6gp %.6g" % (k * step_ps, sd * rng.gauss(0.0, 1.0)) for k in range(count)]
        out.append("Inz_%s %s 0 dc 0 pwl(" % (x, x))
        for k in range(0, len(pairs), 8):
            out.append("+ " + " ".join(pairs[k:k + 8]))
        out.append("+ )")
    return out


def ring_body(stage_text, stages, vdd, vctl, load_f, tstop_ns, step_ps, maxstep_ps, wave, kick=True,
              ramp_ns=0.0, ctl_follows=False, noise=None, ammeters=False, extra=()):
    """The deck body of a four-stage ring. stages: the four subcircuit names in ring order. With kick, stage 0's
    outputs start apart by a quarter of the supply each way (.ic); without it the deck holds no .ic and no
    .nodeset. ramp_ns > 0 ramps the supply from 0 V to vdd in that time (and the control with it when
    ctl_follows: vctl is then vdd's share vctl/vdd at every instant). noise: (seed, density A^2/Hz, step ps)."""
    lines = [stage_text.rstrip("\n")]
    if ramp_ns > 0:
        lines.append("Vring vdd 0 pwl(0 0 %.6gn %.6g)" % (ramp_ns, vdd))
        if ctl_follows:
            lines.append("Vctl vctl 0 pwl(0 0 %.6gn %.6g)" % (ramp_ns, vctl))
        else:
            lines.append("Vctl vctl 0 %.6g" % vctl)
    else:
        lines.append("Vring vdd 0 %.6g" % vdd)
        lines.append("Vctl vctl 0 %.6g" % vctl)
    lines.append("Vgnd vss 0 0")
    for i in range(4):
        sp, sn = (N[3], P[3]) if i == 0 else (P[i - 1], N[i - 1])
        if ammeters:
            lines.append("Vamp%d %s ip%d 0" % (i, sp, i))
            lines.append("Vamn%d %s in%d 0" % (i, sn, i))
            sp, sn = "ip%d" % i, "in%d" % i
        lines.append("Xs%d %s %s %s %s vdd vss vctl %s" % (i, sp, sn, P[i], N[i], stages[i]))
    if load_f > 0:
        for i in range(4):
            lines.append("Cl_p%d %s 0 %.6g" % (i, P[i], load_f))
            lines.append("Cl_n%d %s 0 %.6g" % (i, N[i], load_f))
    if kick:
        k = 0.25 * vdd
        lines.append(".ic v(%s)=%.6g v(%s)=%.6g" % (P[0], 0.5 * vdd + k, N[0], 0.5 * vdd - k))
    if noise:
        seed, dens, nstep = noise
        lines += noise_lines(seed, dens, nstep, tstop_ns, P + N)
    lines += list(extra)
    vecs = ["v(%s)" % x for x in P + N]
    if ammeters:
        vecs += ["i(vamp%d)" % i for i in range(4)] + ["i(vamn%d)" % i for i in range(4)]
    vecs += ["i(vring)", "v(vdd)", "v(vctl)"]
    lines += [".control", "set num_threads=1", "set wr_singlescale", "set wr_vecnames", "option numdgt=10",
              "tran %.6gp %.6gn 0 %.6gp" % (step_ps, tstop_ns, maxstep_ps), "linearize",
              "wrdata %s %s" % (wave, " ".join(vecs)), "quit", ".endc"]
    return "\n".join(lines), vecs


def read_table(path):
    with io.open(path, encoding="utf-8") as f:
        head = f.readline().split()
        rows = [l.split() for l in f if l.strip()]
    data = [[float(x) for x in r] for r in rows if len(r) == len(head)]
    out = {"time": [r[0] for r in data]}
    for j, h in enumerate(head[1:]):
        h = h.lower()
        if h.endswith("#branch"):
            h = "i(%s)" % h[:-len("#branch")]
        out[h] = [r[j + 1] for r in data]
    return out


def run(kit, corner, body, name, seed=None, timeout=900, keep=False):
    """One deck through sim/spice.py; returns (table or None, why)."""
    with _lock:
        _count[0] += 1
        tag = "%s_%d" % (name, _count[0])
    try:
        r = spice.run(kit, corner, body, tag, cells=False, seed=seed, timeout=timeout)
    except spice.SpiceError as exc:
        return None, "spice: %s" % str(exc).split("\n")[0][:300]
    try:
        return read_table(os.path.join(r.workdir, "wave.txt")), ""
    except (OSError, ValueError, IndexError) as exc:
        return None, "table: %s" % exc
    finally:
        if not keep:
            import shutil
            shutil.rmtree(r.workdir, ignore_errors=True)


def run_measures(kit, corner, body, name, need, seed=None, timeout=300):
    """A deck whose .control block prints `name = value` lines (let ...; print ...): those named in need, as floats."""
    with _lock:
        _count[0] += 1
        tag = "%s_%d" % (name, _count[0])
    r = spice.run(kit, corner, body, tag, cells=False, seed=seed, need=need, timeout=timeout)
    import shutil
    shutil.rmtree(r.workdir, ignore_errors=True)
    return {k: float(v) for k, v in r.measures.items()}


def crossings(t, y, rising):
    out = []
    for k in range(1, len(t)):
        a, b = y[k - 1], y[k]
        if (rising and a < 0 <= b) or (not rising and a > 0 >= b):
            out.append(t[k - 1] + (t[k] - t[k - 1]) * (-a) / (b - a))
    return out


def analyse(tab, t_from, t_to=None):
    """The ring's figures over [t_from, t_to] (seconds): frequency, period spread, each phase's differential swing
    and duty cycle (the share of a period that v(p_k) - v(n_k) is above 0), each node's common mode, the eight
    phases' positions (rising crossing of phase k, k < 4, falling one for k + 4, from the phase-0 rising crossing
    before it, as a share of that period), and whether they come in order 0, 1, ..., 7."""
    t = tab["time"]
    t_to = t[-1] if t_to is None else t_to
    idx = [k for k, x in enumerate(t) if t_from <= x <= t_to]
    if len(idx) < 50:
        return {"oscillates": False, "why": "too few points in the window"}
    tt = [t[k] for k in idx]
    d = [[tab["v(p%d)" % i][k] - tab["v(n%d)" % i][k] for k in idx] for i in range(4)]
    swing = [max(x) - min(x) for x in d]
    cm = [[0.5 * (tab["v(p%d)" % i][k] + tab["v(n%d)" % i][k]) for k in idx] for i in range(4)]
    se = []
    for i in range(4):
        for node in ("p", "n"):
            v = [tab["v(%s%d)" % (node, i)][k] for k in idx]
            se.append((max(v), min(v)))
    out = {"swing_diff_v": swing, "cm_mean_v": [sum(c) / len(c) for c in cm],
           "cm_pp_v": [max(c) - min(c) for c in cm], "se_hi_lo_v": se}
    if "i(vring)" in tab:
        # the ring's mean supply current over the window (the source's own current is negative when it supplies)
        out["i_supply_a"] = -sum(tab["i(vring)"][k] for k in idx) / len(idx)
    r0 = crossings(tt, d[0], True)
    if len(r0) < 4:
        out.update(oscillates=False, why="%d rising crossings of phase 0" % len(r0))
        return out
    per = [b - a for a, b in zip(r0, r0[1:])]
    T = sum(per) / len(per)
    out.update(oscillates=True, period_s=T, f_ghz=1e-9 / T, spread=(max(per) - min(per)) / T, cycles=len(per))
    duty, pos = [], []
    for i in range(4):
        ri, fi = crossings(tt, d[i], True), crossings(tt, d[i], False)
        hs = []
        for a in ri:
            nxt = [b for b in fi if b > a]
            nr = [b for b in ri if b > a]
            if nxt and nr and nxt[0] < nr[0]:
                hs.append((nxt[0] - a) / (nr[0] - a))
        duty.append(sum(hs) / len(hs) if hs else float("nan"))
    for k in range(8):
        i, rising = k % 4, k < 4
        cr = crossings(tt, d[i], rising)
        vals = []
        for c in cr:
            before = [r for r in r0 if r <= c]
            if not before:
                continue
            j = r0.index(before[-1])
            if j + 1 >= len(r0):
                continue
            vals.append((c - before[-1]) / (r0[j + 1] - before[-1]))
        pos.append(sum(vals) / len(vals) if vals else float("nan"))
    out["duty"] = duty
    out["positions_turn"] = pos
    out["in_order"] = all(0 <= p < 1 for p in pos) and all(b > a for a, b in zip(pos, pos[1:]))
    out["spacing_err_turn"] = [p - k / 8.0 for k, p in enumerate(pos)]
    return out


def corner(prof, name, vdd, temp=None, section=None):
    c = prof.corner(name)
    return {"process_section": section or c["process_section"], "supply_v": vdd,
            "temperature_c": c["temperature_c"] if temp is None else temp}


def charge_cin(tab, t_from):
    """One stage input's capacitance from the charge through the zero-volt sources in series with stages 1 to 3's
    p inputs: half the integral of |i| per cycle over the driving node's peak-to-peak swing, averaged."""
    t = tab["time"]
    idx = [k for k, x in enumerate(t) if x >= t_from]
    tt = [t[k] for k in idx]
    d0 = [tab["v(p0)"][k] - tab["v(n0)"][k] for k in idx]
    r = crossings(tt, d0, True)
    if len(r) < 3:
        return float("nan")
    a, b = r[0], r[-1]
    cyc = len(r) - 1
    caps = []
    for i in range(3):
        v = [tab["v(p%d)" % i][k] for k in idx]
        cur = [tab["i(vamp%d)" % (i + 1)][k] for k in idx]
        q = 0.0
        for k in range(1, len(tt)):
            if tt[k - 1] >= a and tt[k] <= b:
                q += 0.5 * (abs(cur[k]) + abs(cur[k - 1])) * (tt[k] - tt[k - 1])
        sel = [v[k] for k in range(len(tt)) if a <= tt[k] <= b]
        caps.append(q / 2.0 / cyc / (max(sel) - min(sel)))
    return sum(caps) / len(caps)


def pmap(fn, items, jobs):
    with ThreadPoolExecutor(jobs) as ex:
        return list(ex.map(fn, items))
