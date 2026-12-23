"""The bench of gate F1: what the gate builds around the parcel's stage, and how it reads what comes back.

This file is the lead's. Nothing here comes from the parcel except the stage netlist, which is screened
(screen()) before it goes near a deck. The gate writes the ring's wiring, the loads, the supplies, the
control, the start-up kick, the analysis and the writing-out of the waveforms itself.

The parts that need no simulator (screen, crossings, the analysis of a waveform table) are tested on their own
by cells/ring/gate/tests/.
"""
import io
import math
import os
import random
import re

# ------------------------------------------------------------------ the parcel's netlist, screened

STAGE_NAME = "ring_stage"
STAGE_PORTS = ["inp", "inn", "outp", "outn", "vdd", "vss", "vctl"]
NUMBER = r"[-+]?(?:\d+\.?\d*|\.\d+)(?:e[-+]?\d+)?(?:meg|[tgkmunpf])?"
NUMBER_RE = re.compile(r"^%s$" % NUMBER, re.I)
NAME_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
NODE_RE = re.compile(r"^[A-Za-z0-9_]+$")

# The cards a stage netlist may hold. Anything else is refused by name.
REFUSED_CARDS = (".control", ".endc", ".include", ".inc", ".lib", ".endl", ".option", ".options", ".param",
                 ".global", ".meas", ".measure", ".print", ".plot", ".save", ".ic", ".nodeset", ".end", ".tran",
                 ".ac", ".dc", ".op", ".noise", ".pss", ".model", ".func", ".temp", ".csparam", ".if", ".else",
                 ".endif", ".probe", ".four", ".width", ".data", ".step", ".alter")


class NetlistRefused(Exception):
    """The parcel's netlist holds something the gate does not take."""


ALLOWED_CHARS = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_.=+-* \t")


def logical_lines(text):
    """Join '+' continuation lines; drop comments and blank lines. Returns (first line number, text) pairs.

    Where ngspice's reading could differ from this one, the line is refused rather than read: a character outside
    letters, digits, blanks and _ . = + - * (so no $ ; / backslash, quotes, braces, parentheses or commas, and
    nothing outside ASCII), a comment that does not start in the first column, and a continuation that follows a
    comment or a blank line. The deck gets the joined lines as read here (screen() writes them back), never the
    parcel's raw text, so what ngspice sees is what was screened."""
    out = []
    prev_kept = False
    for n, raw in enumerate(text.split("\n"), 1):
        if "\r" in raw:
            raise NetlistRefused("line %d: a carriage return (the netlist must have LF line endings)" % n)
        bad = sorted(set(raw) - ALLOWED_CHARS)
        if bad:
            raise NetlistRefused("line %d: the character(s) %s, which the gate does not take (no in-line comments, quotes, "
                                 "braces, parentheses, slashes or backslashes)" % (n, " ".join(repr(c) for c in bad)))
        line = raw.strip()
        if not line:
            prev_kept = False
            continue
        if raw[0] in " \t":
            raise NetlistRefused("line %d: a line that starts with a blank (every line must start in the first column)" % n)
        if line.startswith("*"):
            prev_kept = False
            continue
        if line.startswith("+"):
            if not out or not prev_kept:
                raise NetlistRefused("line %d: a continuation that does not follow a line of the netlist directly" % n)
            out[-1] = (out[-1][0], out[-1][1] + " " + line[1:].strip())
            continue
        out.append((n, line))
        prev_kept = True
    return out


def stage_circuit(lines, name):
    """The circuit of the subcircuit name, as text, for telling whether two stages are one circuit (check 4 and check
    8): its own lines as logical_lines gave them (continuations joined, comments gone), in their order, words parted by
    one blank, letter case aside, and its own name left out of its .subckt and .ends lines. No value is read: a size
    spelt another way (500n for 0.5u) is another text, so another circuit, which is the side on which check 4 asks
    more."""
    own, inside = [], False
    for _, line in lines:
        words = line.lower().split()
        if words[0] == ".subckt":
            inside = words[1] == name
            words = words[:1] + words[2:]
        elif words[0] == ".ends":
            words = words[:1]
        if inside:
            own.append(" ".join(words))
        if words[0] == ".ends":
            inside = False
    return "\n".join(own)


def screen(text, allowed_devices, allowed_params, device_nodes):
    """Check the parcel's netlist and return it as the gate will use it, with mm_ok=1 on every kit device.

    The netlist may hold only: comment lines, .subckt and .ends, and X lines. An X line calls a subcircuit defined
    in the same file or a device named in allowed_devices, with as many nodes as it has (a device's number is
    device_nodes[its name]) and, for a device, parameters named in allowed_params, each a plain number. Nothing at the
    top level: every X line sits inside a .subckt. There must be a subcircuit named
    ring_stage with exactly the ports STAGE_PORTS, in that order. mm_ok is the gate's: a netlist that sets it is
    refused, and the gate writes mm_ok=1 on every device so that in a mismatch section every device varies.
    Returns (netlist text with .stages and .circuits, number of kit devices in a stage, or a list of four).
    """
    allowed_devices = set(d.lower() for d in allowed_devices)
    allowed_params = set(p.lower() for p in allowed_params)
    device_nodes = {d.lower(): n for d, n in device_nodes.items()}
    lines = logical_lines(text)
    defined = {}
    order = []
    inside = None
    for n, line in lines:
        word = line.split()[0].lower()
        if word.startswith("."):
            if word in (".subckt",):
                parts = line.split()
                if inside is not None:
                    raise NetlistRefused("line %d: a .subckt inside the subcircuit '%s'" % (n, inside))
                if len(parts) < 2 or not NAME_RE.match(parts[1]):
                    raise NetlistRefused("line %d: a .subckt with no proper name" % n)
                name = parts[1].lower()
                ports = parts[2:]
                for p in ports:
                    if "=" in p or not NODE_RE.match(p):
                        raise NetlistRefused("line %d: subcircuit '%s' has a port or parameter the gate does not take: '%s'" % (n, name, p))
                if name in defined:
                    raise NetlistRefused("line %d: the subcircuit '%s' is defined twice" % (n, name))
                if name in allowed_devices:
                    raise NetlistRefused("line %d: a subcircuit may not take the name of a kit device ('%s')" % (n, name))
                defined[name] = {"ports": [p.lower() for p in ports], "calls": [], "line": n}
                order.append(name)
                inside = name
                continue
            if word == ".ends":
                if inside is None:
                    raise NetlistRefused("line %d: .ends with no .subckt open" % n)
                rest_ = line.split()[1:]
                if len(rest_) > 1 or (rest_ and rest_[0].lower() != inside):
                    raise NetlistRefused("line %d: .ends followed by '%s'; it may name only the subcircuit it closes" % (n, " ".join(rest_)))
                inside = None
                continue
            if word in REFUSED_CARDS:
                raise NetlistRefused("line %d: the card '%s' is refused: the gate writes models, options, supplies, stimulus and measurements itself" % (n, word))
            raise NetlistRefused("line %d: the card '%s' is not one the gate takes (it takes .subckt and .ends)" % (n, word))
        letter = word[0]
        if letter != "x":
            raise NetlistRefused("line %d: an element of kind '%s' ('%s'); the netlist may hold only X lines calling the kit's devices "
                                 "or its own subcircuits (no sources, no behavioural or ideal elements)" % (n, letter.upper(), line.split()[0]))
        if inside is None:
            raise NetlistRefused("line %d: an element at the top level ('%s'); everything must sit inside a .subckt" % (n, line.split()[0]))
        parts = line.split()
        params = [p for p in parts[1:] if "=" in p]
        rest = [p for p in parts[1:] if "=" not in p]
        if parts[1:] != rest + params:
            raise NetlistRefused("line %d: parameters must come after the nodes and the subcircuit name" % n)
        if len(rest) < 2:
            raise NetlistRefused("line %d: an X line with no subcircuit name" % n)
        call = rest[-1].lower()
        nodes = rest[:-1]
        for node in nodes:
            if not NODE_RE.match(node):
                raise NetlistRefused("line %d: a node name the gate does not take: '%s'" % (n, node))
        seen = set()
        for p in params:
            key, _, val = p.partition("=")
            key = key.lower()
            if key in seen:
                raise NetlistRefused("line %d: the parameter '%s' is given twice" % (n, key))
            seen.add(key)
            if key == "mm_ok":
                raise NetlistRefused("line %d: mm_ok is set by the gate, not by the netlist" % n)
            if key not in allowed_params:
                raise NetlistRefused("line %d: the parameter '%s' is not one the gate takes (it takes %s)" % (n, key, ", ".join(sorted(allowed_params))))
            if not NUMBER_RE.match(val):
                raise NetlistRefused("line %d: the parameter %s='%s' is not a plain number" % (n, key, val))
        defined[inside]["calls"].append((n, call, len(nodes), bool(params)))
    if inside is not None:
        raise NetlistRefused("the subcircuit '%s' is not closed with .ends" % inside)
    one = STAGE_NAME in defined
    four = ["%s_%d" % (STAGE_NAME, i) for i in range(4)]
    some = [s for s in four if s in defined]
    if one and some:
        raise NetlistRefused("the netlist defines both '%s' and %s; it must define one of the two forms" % (STAGE_NAME, ", ".join(some)))
    if not one and len(some) != 4:
        raise NetlistRefused("there is no subcircuit named '%s' (or all four of %s)" % (STAGE_NAME, ", ".join(four)))
    stages = [STAGE_NAME] * 4 if one else four
    for s in sorted(set(stages)):
        if defined[s]["ports"] != STAGE_PORTS:
            raise NetlistRefused("the subcircuit '%s' has ports %s; the gate needs exactly %s, in that order"
                                 % (s, " ".join(defined[s]["ports"]), " ".join(STAGE_PORTS)))
    for name, d in defined.items():
        for n, call, nodes_given, with_params in d["calls"]:
            if call in allowed_devices:
                if nodes_given != device_nodes[call]:
                    raise NetlistRefused("line %d: the kit's device '%s' is given %d nodes and has %d" % (n, call, nodes_given, device_nodes[call]))
                continue
            if call not in defined:
                raise NetlistRefused("line %d: a call to '%s', which is neither a kit device the gate allows (%s) nor a subcircuit of this file"
                                     % (n, call, ", ".join(sorted(allowed_devices))))
            if with_params:
                raise NetlistRefused("line %d: parameters passed to the netlist's own subcircuit '%s'" % (n, call))
            if nodes_given != len(defined[call]["ports"]):
                raise NetlistRefused("line %d: '%s' is called with %d nodes and has %d ports" % (n, call, nodes_given, len(defined[call]["ports"])))
    # no recursion, and count the devices under one stage
    def devices_under(name, path):
        if name in path:
            raise NetlistRefused("the subcircuit '%s' calls itself" % name)
        total = 0
        for _, call, _, _ in defined[name]["calls"]:
            total += 1 if call in allowed_devices else devices_under(call, path + (name,))
        return total
    counts = [devices_under(s, ()) for s in stages]
    if min(counts) == 0:
        raise NetlistRefused("a stage subcircuit holds no device of the kit")
    count = counts[0] if one else counts
    # write it back with mm_ok=1 on every kit device
    out = ["* the parcel netlist as screened by gate F1 bench.py with mm_ok=1 written by the gate"]
    for n, line in lines:
        parts = line.split()
        if parts[0].lower().startswith("x"):
            names = [p for p in parts[1:] if "=" not in p]
            if names[-1].lower() in allowed_devices:
                line = line + " mm_ok=1"
        out.append(line)
    return Screened("\n".join(out) + "\n", stages, [stage_circuit(lines, s) for s in stages]), count


class Screened(str):
    """The screened netlist text, which also knows its four stages in ring order: stages, their names; circuits, the
    text of each one's circuit (stage_circuit), or its name where no text was given (the gate's own stages)."""
    def __new__(cls, text, stages, circuits=None):
        s = str.__new__(cls, text)
        s.stages = list(stages)
        s.circuits = list(stages if circuits is None else circuits)
        return s


# ------------------------------------------------------------------ the deck the gate writes

def phase_nodes():
    """The eight phases in order: phase k for k < 4 is the rising zero crossing of p_k - n_k; phase k+4 its falling one."""
    return ["p%d" % i for i in range(4)], ["n%d" % i for i in range(4)]


def ring_deck(stage_netlist, vring, vctl, load_f, tstep_ps, tstop_ns, out_file, extra_stage_load_f=0.0,
              ammeters=False, kick_v=None, maxstep_ps=None, sim_options=(), extra_lines=()):
    """The deck body: the screened stage, four instances wired into a ring, loads, supplies, kick, analysis, output.

    Stage i takes (p_{i-1}, n_{i-1}) and drives (p_i, n_i); stage 0 takes (n_3, p_3): the one crossing that makes
    the ring oscillate. load_f is put from every p_i and n_i to ground (the interpolator stand-in).
    extra_stage_load_f is put the same way (the doubling control). With ammeters, a zero-volt source sits between
    each node and the input it drives, so the charge into one stage input can be measured.
    """
    p, n = phase_nodes()
    kick = vring * 0.25 if kick_v is None else kick_v
    lines = [stage_netlist.rstrip("\n"),
             "Vring vdd 0 %.6g" % vring,
             "Vgnd vss 0 0",
             "Vctl vctl 0 %.6g" % vctl]
    for i in range(4):
        src_p, src_n = (n[3], p[3]) if i == 0 else (p[i - 1], n[i - 1])
        if ammeters:
            lines.append("Vamp%d %s ip%d 0" % (i, src_p, i))
            lines.append("Vamn%d %s in%d 0" % (i, src_n, i))
            ip, inn = "ip%d" % i, "in%d" % i
        else:
            ip, inn = src_p, src_n
        lines.append("Xstage%d %s %s %s %s vdd vss vctl %s" % (i, ip, inn, p[i], n[i], getattr(stage_netlist, "stages", [STAGE_NAME] * 4)[i]))
    for i in range(4):
        total = load_f + extra_stage_load_f
        if total > 0:
            lines.append("Cload_p%d %s 0 %.6g" % (i, p[i], total))
            lines.append("Cload_n%d %s 0 %.6g" % (i, n[i], total))
    # the kick: stage 0's outputs start apart, the rest balanced; the operating point is found with this held
    lines.append(".ic v(%s)=%.6g v(%s)=%.6g" % (p[0], vring * 0.5 + kick, n[0], vring * 0.5 - kick))
    lines += list(extra_lines)
    vecs = ["v(%s)" % x for x in p + n]
    if ammeters:
        vecs += ["i(Vamp%d)" % i for i in range(4)] + ["i(Vamn%d)" % i for i in range(4)]
    vecs.append("i(Vring)")
    maxstep = maxstep_ps if maxstep_ps is not None else tstep_ps
    lines += [".control",
              "set num_threads=1",
              "set wr_singlescale",
              "set wr_vecnames",
              "option numdgt=10",
              ] + ["option %s" % o for o in sim_options] + [
              "tran %.6gp %.6gn 0 %.6gp" % (tstep_ps, tstop_ns, maxstep),
              "linearize",
              "wrdata %s %s" % (out_file, " ".join(vecs)),
              "rusage totiter traniter tranpoints trantime",
              "quit",
              ".endc"]
    return "\n".join(lines)


# ------------------------------------------------------------------ reading what comes back

class BenchError(Exception):
    """A waveform table the gate cannot read as it must."""


def read_table(path, want, scale="time", min_rows=100):
    """Read wrdata's table. Its header must be the scale (time, or frequency for a noise analysis) and exactly the
    vectors asked for, each once; every row complete and every entry a finite number. The scale is returned under
    the key 'time' whatever it is."""
    with io.open(path, encoding="utf-8") as f:
        head = f.readline().split()
        rows = [l.split() for l in f if l.strip()]
    if not head or head[0].lower() != scale:
        raise BenchError("%s: the first column is not %s" % (path, scale))
    names = [h.lower() for h in head[1:]]
    if len(set(names)) != len(names):
        raise BenchError("%s: a vector appears twice in the header" % path)
    if names != [w.lower() for w in want]:
        raise BenchError("%s: the header is %s, not the %d vectors the gate asked for" % (path, names, len(want)))
    cols = len(head)
    data = []
    for k, r in enumerate(rows):
        if len(r) != cols:
            raise BenchError("%s: row %d has %d entries, not %d" % (path, k + 2, len(r), cols))
        row = [float(x) for x in r]
        if not all(math.isfinite(x) for x in row):
            raise BenchError("%s: row %d holds an entry that is not a finite number" % (path, k + 2))
        data.append(row)
    if len(data) < min_rows:
        raise BenchError("%s: only %d rows" % (path, len(data)))
    t = [row[0] for row in data]
    for a, b in zip(t, t[1:]):
        if not b > a:
            raise BenchError("%s: %s does not rise" % (path, scale))
    out = {"time": t}
    for j, name in enumerate(names):
        out[name] = [row[j + 1] for row in data]
    return out


def crossings(t, y, rising):
    """Times where y crosses zero, rising or falling, by linear interpolation between samples."""
    out = []
    for k in range(1, len(t)):
        a, b = y[k - 1], y[k]
        if rising and a < 0 <= b or not rising and a > 0 >= b:
            out.append(t[k - 1] + (t[k] - t[k - 1]) * (-a) / (b - a))
    return out


def analyse(table, settle_fraction, min_cycles, min_swing_v):
    """The ring's frequency, swing, steadiness and the eight phases' positions, from a waveform table.

    Only the part after settle_fraction of the run is used. Phase k (k < 4) is the rising zero crossing of
    v(p_k) - v(n_k), phase k+4 its falling one. The reference is phase 0's rising crossings. For each of the eight
    phases its position is the mean, over the cycles measured, of (its crossing - the phase-0 crossing before it)
    as a share of that cycle's period, less k/8. Returns a dict, or one with 'oscillates': False and why.
    """
    t = table["time"]
    t0 = t[0] + settle_fraction * (t[-1] - t[0])
    start = next(k for k, x in enumerate(t) if x >= t0)
    tt = t[start:]
    d = []
    for i in range(4):
        vp, vn = table["v(p%d)" % i][start:], table["v(n%d)" % i][start:]
        d.append([a - b for a, b in zip(vp, vn)])
    # swing first: a ring at rest crosses zero on rounding noise, and that is not oscillation
    half = len(tt) // 2
    swings_a = [max(x[:half]) - min(x[:half]) for x in d]
    swings_b = [max(x[half:]) - min(x[half:]) for x in d]
    swing = min(swings_b)
    if swing < min_swing_v:
        return {"oscillates": False, "swing_v": swing,
                "why": "the smallest differential swing after settling is %.4f V, under %.4f V" % (swing, min_swing_v)}
    growth = max(abs(b / a - 1.0) if a > 0 else float("inf") for a, b in zip(swings_a, swings_b))
    rise0 = crossings(tt, d[0], True)
    if len(rise0) < min_cycles + 1:
        return {"oscillates": False, "why": "%d rising crossings of phase 0 after settling; %d needed" % (len(rise0), min_cycles + 1)}
    periods = [b - a for a, b in zip(rise0, rise0[1:])]
    period = sum(periods) / len(periods)
    spread = (max(periods) - min(periods)) / period
    pos = []
    for k in range(8):
        i, rising = k % 4, k < 4
        cr = crossings(tt, d[i], rising)
        vals = []
        for c in cr:
            before = [r for r in rise0 if r <= c]
            if not before:
                continue
            r = before[-1]
            j = rise0.index(r)
            if j + 1 >= len(rise0):
                continue
            per = rise0[j + 1] - r
            vals.append((c - r) / per - k / 8.0)
        if len(vals) < min_cycles:
            return {"oscillates": False, "why": "phase %d crossed only %d times in whole cycles after settling" % (k, len(vals))}
        # a phase near the wrap (phase 0 itself is 0 by construction)
        vals = [v - 1.0 if v > 0.5 else v for v in vals]
        pos.append(sum(vals) / len(vals))
    return {"oscillates": True, "period_s": period, "frequency_ghz": 1e-9 / period, "period_spread": spread,
            "swing_v": swing, "swing_growth": growth, "positions_turn": pos, "cycles": len(periods)}


def spacing_pp(positions):
    """Peak-to-peak of the eight positions (each already the error from k/8), in turns."""
    return max(positions) - min(positions)


def charge_capacitance(table, settle_fraction, nodes_and_currents):
    """The capacitance one stage input presents, from the charge into it: half the integral of |i| over whole
    cycles, per cycle, over the node's peak-to-peak swing. Averaged over the inputs given."""
    t = table["time"]
    t0 = t[0] + settle_fraction * (t[-1] - t[0])
    start = next(k for k, x in enumerate(t) if x >= t0)
    tt = t[start:]
    d0 = [a - b for a, b in zip(table["v(p0)"][start:], table["v(n0)"][start:])]
    r = crossings(tt, d0, True)
    if len(r) < 3:
        raise BenchError("too few cycles to measure an input's charge")
    a, b = r[0], r[-1]
    cycles = len(r) - 1
    caps = []
    for node, cur in nodes_and_currents:
        v = table[node][start:]
        i = table[cur][start:]
        q = 0.0
        for k in range(1, len(tt)):
            if tt[k - 1] >= a and tt[k] <= b:
                q += 0.5 * (abs(i[k]) + abs(i[k - 1])) * (tt[k] - tt[k - 1])
        sel = [v[k] for k in range(len(tt)) if a <= tt[k] <= b]
        dv = max(sel) - min(sel)
        caps.append((q / 2.0 / cycles) / dv)
    return sum(caps) / len(caps), caps


def clock_edges(table, settle_s):
    """The four clock edges of each period, in time order, after settle_s: the rising crossing of v(p0) - v(n0),
    the rising one of v(p2) - v(n2), the falling one of the first, the falling one of the second. These are ring
    phases 0, 2, 4 and 6, a quarter of a period apart: at D=1 the 4-to-1 stage's four clocks, edges one bit apart.
    Returns the list of times, starting at a phase-0 edge; raises BenchError if the order is broken."""
    t = table["time"]
    start = next((k for k, x in enumerate(t) if x >= settle_s), None)
    if start is None:
        raise BenchError("the run is shorter than its settling time")
    tt = t[start:]
    d0 = [a - b for a, b in zip(table["v(p0)"][start:], table["v(n0)"][start:])]
    d2 = [a - b for a, b in zip(table["v(p2)"][start:], table["v(n2)"][start:])]
    ev = sorted([(x, 0) for x in crossings(tt, d0, True)] + [(x, 1) for x in crossings(tt, d2, True)]
                + [(x, 2) for x in crossings(tt, d0, False)] + [(x, 3) for x in crossings(tt, d2, False)])
    while ev and ev[0][1] != 0:
        ev.pop(0)
    for k, (_, kind) in enumerate(ev):
        if kind != k % 4:
            raise BenchError("the clock edges are out of order at edge %d after settling" % k)
    return [x for x, _ in ev]


def adjacent_rms(edges):
    """The rms of the difference between neighbouring edges' displacements: each interval between neighbouring
    edges less the mean of its kind (0 to 2, 2 to 4, 4 to 6, 6 to the next 0: the ring's static spacing is not
    random), pooled. Returns (rms in s, number of intervals, degrees of freedom: intervals less the four means)."""
    by = {0: [], 1: [], 2: [], 3: []}
    for k in range(len(edges) - 1):
        by[k % 4].append(edges[k + 1] - edges[k])
    if min(len(m) for m in by.values()) < 2:
        raise BenchError("too few clock edges after settling for an rms (%d)" % len(edges))
    dev = []
    for m in by.values():
        mu = sum(m) / len(m)
        dev += [x - mu for x in m]
    dof = len(dev) - 4
    return math.sqrt(sum(x * x for x in dev) / dof), len(dev), dof


def node_figures(table, settle_s):
    """For the jitter's hand model, from a noiseless run after settle_s, over the four stages: SR_d, the mean
    magnitude of d(v(p_k) - v(n_k))/dt at its zero crossings (V/s), and V_se, the mean single-ended peak-to-peak
    swing of p_k and n_k (V)."""
    t = table["time"]
    start = next((k for k, x in enumerate(t) if x >= settle_s), None)
    if start is None:
        raise BenchError("the run is shorter than its settling time")
    slopes, swings = [], []
    for i in range(4):
        vp, vn = table["v(p%d)" % i], table["v(n%d)" % i]
        d = [a - b for a, b in zip(vp, vn)]
        for k in range(start + 1, len(t)):
            if (d[k - 1] < 0 <= d[k]) or (d[k - 1] > 0 >= d[k]):
                slopes.append(abs(d[k] - d[k - 1]) / (t[k] - t[k - 1]))
        for v in (vp[start:], vn[start:]):
            swings.append(max(v) - min(v))
    if not slopes:
        raise BenchError("no crossing after settling")
    return sum(slopes) / len(slopes), sum(swings) / len(swings)


def noise_values(tag, node, seed, count):
    """count independent standard normal values for the source tag on node, from Python's generator seeded by the
    text '<seed>:<tag>:<node>': the same seed, tag and node give the same values on any machine; another gives
    others."""
    rng = random.Random("%d:%s:%s" % (int(seed), tag, node))
    return [rng.gauss(0.0, 1.0) for _ in range(count)]


def noise_sources(tag, density_a2_per_hz, step_ps, nodes=None, seed=1, tstop_ns=1.0):
    """A white noise current of one-sided density density_a2_per_hz (A^2/Hz) from each node given (default: all
    eight phase nodes) to ground, each its own source, independent of the others: a piecewise-linear current
    through a new value every step_ps from 0 to tstop_ns, the values independent normal of sd
    sqrt(density / (2 step)). Its density is the one asked times sinc^4(f step): at a 10 ps step 0.996 of it at
    2.5 GHz, 0.164 at 50 GHz, none at 100 GHz; it is not white (the form of ngspice's trnoise,
    whose values ngspice seeds from its own process id, not from .option seed: GF1R2's probes 1 to 3, so the gate
    draws them itself, from noise_values with jitter.seed)."""
    if not density_a2_per_hz > 0:
        return []
    na = math.sqrt(density_a2_per_hz / (2.0 * step_ps * 1e-12))
    if nodes is None:
        p, n = phase_nodes()
        nodes = p + n
    count = int(math.ceil(tstop_ns * 1000.0 / step_ps)) + 2
    out = []
    for x in nodes:
        vals = noise_values(tag, x, seed, count)
        pairs = ["%.6gp %.6g" % (k * step_ps, na * v) for k, v in enumerate(vals)]
        out.append("I%s_%s %s 0 dc 0 pwl(" % (tag, x, x))
        for k in range(0, len(pairs), 8):
            out.append("+ " + " ".join(pairs[k:k + 8]))
        out.append("+ )")
    return out


def noise_lines(sources, step_ps, seed, tstop_ns):
    """The deck lines of every noise source of a jitter run: sources is a list of (tag, one-sided density, nodes)."""
    extra = []
    for tag, dens, nodes in sources:
        extra += noise_sources(tag, dens, step_ps, nodes, seed, tstop_ns)
    return extra


def stage_outputs(k):
    """The two output nodes of ring stage k (its phases k and k+4)."""
    p, n = phase_nodes()
    return [p[k], n[k]]


def band_density(freqs, amplitudes, lo_hz, hi_hz):
    """The mean one-sided density (A^2/Hz) over [lo_hz, hi_hz] of a .noise spectrum written as an amplitude
    (A/sqrt(Hz): wrdata writes onoise_spectrum so), and the number of points averaged."""
    sel = [a * a for f, a in zip(freqs, amplitudes) if lo_hz <= f <= hi_hz]
    if not sel:
        return float("nan"), 0
    return sum(sel) / len(sel), len(sel)


def reference_stage(r_ohm):
    """The gate's own stage for the control of the noise analysis (check 8n): each output tied to the supply by an
    ideal resistor of r_ohm and nothing else, so the difference of the two outputs' short-circuit currents has the
    density 2 x 4kT/r, known by hand. It is the gate's text, never screened as a parcel's: it is no design."""
    return Screened("* the gate's reference stage for check 8n\n.subckt %s inp inn outp outn vdd vss vctl\n"
                    "Rref_p vdd outp %.6g\nRref_n vdd outn %.6g\n.ends\n" % (STAGE_NAME, r_ohm, r_ohm), [STAGE_NAME] * 4)


def stage_noise_deck(stage_netlist, vring, vctl, out_file, f_lo_hz, f_hi_hz, points_per_decade, test_stage=0):
    """Ring stage test_stage at its balanced point, for a .noise analysis of the difference of its two outputs'
    short-circuit currents (sensed by current-controlled voltage sources of 1 V per A, which add no noise). The
    balanced point is the operating point of the four-stage ring, which is in the same deck and is found first; a
    copy of the stage (the same subcircuit as ring stage test_stage) gets its two inputs set to the voltages of
    that stage's inputs there, and each of its two outputs held at the voltage of that stage's own output there,
    each by its own source (a stage need not be balanced at equal voltages)."""
    p, n = phase_nodes()
    stages = getattr(stage_netlist, "stages", [STAGE_NAME] * 4)
    k = int(test_stage)
    lines = [stage_netlist.rstrip("\n"),
             "Vring vdd 0 %.6g" % vring,
             "Vgnd vss 0 0",
             "Vctl vctl 0 %.6g" % vctl]
    for i in range(4):
        src_p, src_n = (n[3], p[3]) if i == 0 else (p[i - 1], n[i - 1])
        lines.append("Xstage%d %s %s %s %s vdd vss vctl %s" % (i, src_p, src_n, p[i], n[i], stages[i]))
    in_p, in_n = (n[3], p[3]) if k == 0 else (p[k - 1], n[k - 1])
    lines += ["Vtip tip 0 dc 0 ac 1",
              "Vtin tin 0 dc 0",
              "Xtest tip tin top ton vdd vss vctl %s" % stages[k],
              "Vsp top tobp 0",
              "Vsn ton tobn 0",
              "Vtobp tobp 0 dc 0",
              "Vtobn tobn 0 dc 0",
              "Hsp tsp 0 Vsp 1",
              "Hsn tsn 0 Vsn 1",
              ".control",
              "set num_threads=1",
              "op",
              "let vinp = v(%s)" % in_p,
              "let vinn = v(%s)" % in_n,
              "let voutp = v(%s)" % p[k],
              "let voutn = v(%s)" % n[k],
              "alter vtip dc = $&vinp",
              "alter vtin dc = $&vinn",
              "alter vtobp dc = $&voutp",
              "alter vtobn dc = $&voutn",
              "noise v(tsp,tsn) vtip dec %d %.6g %.6g" % (points_per_decade, f_lo_hz, f_hi_hz),
              "setplot noise1",
              "set wr_singlescale",
              "set wr_vecnames",
              "option numdgt=10",
              "wrdata %s onoise_spectrum" % out_file,
              "quit",
              ".endc"]
    return "\n".join(lines)
