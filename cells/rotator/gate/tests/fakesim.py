"""A stand-in for the simulator in gate F4's tests: waveforms written down from the code schedule, with defects put in
on purpose. No ngspice; a run takes about a second.

The waveforms are what an ideal rotator and dividers would give: o_k rises at 0.25 T + k T/8 + code T/256 + DELAY
each period, the code taking effect half a period after its strobe (inside any settle time of 1 or more); q_k at D=1
is o_k; at D=2 and 4 the lane clocks start LATENCY periods after the release, q_k at q0 + k D T/8, low in reset.
Each defect is named for the check it must fail ("held_low_d1" is none: an honest cell's waveforms, which must pass),
or for what is wrong ("every_q_missing", "one_edge_a_code", "dead_lane_clock", "lost_turn").
"""
import numpy as np

DELAY = 300.0          # ps from the ideal source's phase to the output
RAMP = 20.0            # ps, the 0-to-1 ramp of an edge
SLEW = 40.0            # ps a period: how fast a cell that is still settling at its first code moves its edges
LATENCY = 2            # periods from the release to the first o0 edge q0 may start on


def wave_of(t, rises, width):
    v = np.zeros_like(t)
    for r in rises:
        i0 = np.searchsorted(t, r - RAMP)
        i1 = np.searchsorted(t, r + width + RAMP)
        x = t[i0:i1]
        up = np.clip((x - r) / RAMP + 0.5, 0.0, 1.0)
        down = np.clip((x - r - width) / RAMP + 0.5, 0.0, 1.0)
        v[i0:i1] = np.maximum(v[i0:i1], up - down)
    return v


def second_edge(t, v, after, P, what):
    """The waveform v of an output of period P without the high pulse of its second rising edge after `after`
    ('missing'), or with a pulse more in the low time that follows the first ('extra')."""
    at = np.nonzero((v[1:] >= 0.5) & (v[:-1] < 0.5))[0] + 1
    first, second = t[at[t[at] > after][:2]]
    if what == "missing":
        return np.where((t > second - 2 * RAMP) & (t < second + P / 2 + 2 * RAMP), 0.0, v)
    return np.maximum(v, wave_of(t, [first + 0.7 * P], 0.1 * P))


class FakeSim(object):
    def __init__(self, defects=()):
        self.defects = set(defects)
        self.plans = []

    def code_fn(self, plan, bus, after=0.5):
        """The code in force at a time: each update's code from `after` periods after its strobe."""
        first, ups = plan.buses[bus]
        sched = [(0.0, first)] + [(tn + after * plan.T, c) for tn, c in ups]
        times = np.array([x for x, _ in sched])
        codes = [c for _, c in sched]
        return lambda x: codes[int(np.searchsorted(times, x, side="right")) - 1]

    def windows(self, plan):
        """Each release of the reset and the next assertion after it (--long's reset run has several)."""
        lv = [(t, x) for t, x in plan.rst]
        got = [tb for (ta, xa), (tb, xb) in zip(lv[:-1], lv[1:]) if xa == 1 and xb == 0] or [0.0]
        return [(rel, min([t for t, x in lv if x == 1 and t > rel] or [float("inf")])) for rel in got]

    def __call__(self, plan, cards, decl, A, targets, kit, corner):
        T = plan.T
        t = np.arange(0.0, plan.tstop + 1.0, 1.0)
        w = {}
        windows = self.windows(plan)
        rel = windows[0][0]
        rng = np.random.RandomState(plan.seed or 0)
        for idx, (tag, D, bus) in enumerate(plan.instances):
            code_at = self.code_fn(plan, bus, self.code_after(decl))
            o_r = {}
            mm = rng.normal(0.0, 3.0 if "mismatch_large" in self.defects else 0.3, 8) if plan.mismatch else np.zeros(8)
            for k in range(8):
                rises = []
                for n in range(-1, int(plan.tstop / T) + 2):
                    nom = 0.25 * T + k * T / 8 + n * T + DELAY
                    c = code_at(nom)
                    c = code_at(nom + c * T / 256.0)      # the code in force when the edge comes
                    x = nom + c * T / 256.0 + mm[k]
                    if "bow" in self.defects:
                        x += 4.0 * np.sin(2 * np.pi * c / 256.0)
                    if "backstep" in self.defects and c % 32 == 0:
                        x -= 5.0
                    if "backstep_late" in self.defects and c % 32 == 3:
                        x -= 5.0                       # a step back late in the walk (into code 32 b + 3)
                    if "unsettled" in self.defects:
                        x += 0.6 if n % 2 else -0.6
                    if "spacing" in self.defects and k == 3:
                        x += 5.0
                    due = self.settled_at(plan, decl, A)
                    if due is not None and x < due:
                        x += SLEW * (due - x) / T          # still turning toward its first code, SLEW ps a period
                    rises.append(x)
                if "one_edge_a_code" in self.defects and plan.kind == "turn" and k == 4:
                    rises = self.one_edge_a_code(plan, rises)
                o_r[k] = np.array(rises)
                v = wave_of(t, o_r[k], T / 2)
                if "runt_walk" in self.defects and plan.kind == "turn" and k == 2:
                    tw = plan.ups[plan.walk_from + 2][0]
                    r = o_r[k][o_r[k] > tw + T][0]
                    v = np.maximum(v, wave_of(t, [r - T / 4], 30.0))      # a 30 ps pulse in the low half
                w["v(%s_o%d)" % (tag, k)] = v
            for k in range(8):
                if D == 1 and "held_low_d1" in self.defects:
                    # GF4R5, no defect: q at D=1 low in reset and started late, inside what the interface allows (q0
                    # from 3 to 4 periods after the release, the others within a period of it)
                    e0 = o_r[0][o_r[0] >= rel + 3 * T][0]
                    w["v(%s_q%d)" % (tag, k)] = wave_of(t, o_r[k][o_r[k] >= e0 - T / 16], T / 2)
                    continue
                if D == 1:
                    w["v(%s_q%d)" % (tag, k)] = self.lane_defects(plan, tag, D, bus, k, o_r[k], t, rel, w["v(%s_o%d)" % (tag, k)])
                    continue
                rises = []
                for release, until in windows:
                    e0 = o_r[0][o_r[0] >= release + LATENCY * T][0]
                    j = (k * D) % 8
                    start = e0 + (k * D // 8) * T + j * T / 8 - T / 16
                    if "late_divider" in self.defects and k % 2 == 1:
                        start += T
                    if "lane_late" in self.defects and bus == "b" and D == 4:
                        start += T
                    rises += list(o_r[j][(o_r[j] >= start) & (o_r[j] < until)][::D])
                rises = np.array(rises)
                if "spacing_q" in self.defects and k == 3:
                    rises = rises + 5.0 * D            # 1.25 times the line at D=2 and at D=4
                v = wave_of(t, rises, D * T / 2)
                if "runt_steps" in self.defects and plan.kind == "steps" and tag == "d2" and k == 5 and plan.segs:
                    s, ta, tb = plan.segs[0]
                    r = rises[rises > ta + (tb - ta) / 2][0]
                    v = np.maximum(v, wave_of(t, [r - D * T / 4], 30.0))      # in the low half
                w["v(%s_q%d)" % (tag, k)] = self.lane_defects(plan, tag, D, bus, k, rises, t, rel, v)
            w["i(vdd_%s)" % tag] = np.full_like(t, -1e-3)
        self.stuck(plan, t, w)
        for kind in ("o", "q") if plan.kind in ("steps", "lanes", "reset") else ():
            for what in ("missing", "extra"):
                if "every_%s_%s" % (kind, what) in self.defects:
                    # GF4R5: every o (or q) of every instance loses the second rising edge after each release, or has one more
                    for tag, D, _ in plan.instances:
                        for k in range(8):
                            name = "v(%s_%s%d)" % (tag, kind, k)
                            for release, _ in windows:
                                w[name] = second_edge(t, w[name], release, (D if kind == "q" else 1) * T, what)
        if "dead_lane_clock" in self.defects and plan.kind == "steps":
            w["v(d4_q6)"] = np.zeros_like(t)
        if "pulse_removed_steps" in self.defects and plan.kind == "steps" and plan.segs:
            s, ta, tb = plan.segs[0]
            v = w["v(d4_q2)"]
            r = [x for x in np.nonzero((v[1:] >= 0.5) & (v[:-1] < 0.5))[0] if ta + (tb - ta) / 3 < t[x] < tb][0]
            v[r - 30:r + int(4 * T / 2) - 30] = 0.0                    # one high pulse of d4_q2 taken out
        if "lost_divided_lanes" in self.defects and plan.kind == "lanes" and plan.instances[0][1] > 1:
            plan.error = "a run that did not finish"        # GF4R5: the lanes at D=2 and D=4 give nothing
        if "lost_" + plan.kind in self.defects:
            plan.error = "a run that did not finish"        # "lost_turn", "lost_steps"
        if "nan" in self.defects and plan.kind == "turn":
            w["v(a_o5)"][len(t) // 2] = float("nan")
        plan.result = (t, w)
        plan.seconds = 0.0
        self.plans.append(plan)
        return plan

    def code_after(self, decl):
        """GF4R5's third round of mends: periods from a strobe to its code taking effect. Half a period, but
        'code_at_settle': half a period before the declared settle (and half a period after the strobe at the least), so
        that by the declared settle every edge, the falling edges of the old code's high pulses too, is the new code's
        (this model places an edge by the code in force where it lands, which can put it up to half a period before the
        code takes effect: at the settle itself it would make edges no cell makes); 'code_late': 3 periods after the
        declared settle (a cell slower than it declares)."""
        if "code_at_settle" in self.defects:
            return max(0.5, decl["settle_periods"] - 0.5)
        if "code_late" in self.defects:
            return decl["settle_periods"] + 3
        return 0.5

    def settled_at(self, plan, decl, A):
        """GF4R5: when a cell that is still settling at its first code in a steps, lanes or reset run is at it, or None.
        'settle_from_zero': the declared settle after the strobe at time zero; 'settle_from_update': the declared settle
        after the update at first_update_periods, which repeats the first code (the latest the interface allows);
        'settle_late': 3 periods later than that (a cell slower than it declares)."""
        if plan.kind not in ("steps", "lanes", "reset"):
            return None
        S, first = decl["settle_periods"], A["gate_choices"]["first_update_periods"]
        for name, due in (("settle_from_zero", S), ("settle_from_update", first + S), ("settle_late", first + S + 3)):
            if name in self.defects:
                return due * plan.T
        return None

    def one_edge_a_code(self, plan, rises):
        """Of the edges between the settle time of each code and the next strobe, the last alone."""
        for n, (tn, _) in enumerate(plan.ups):
            t_end = plan.ups[n + 1][0] if n + 1 < len(plan.ups) else plan.tstop
            inside = [x for x in rises if tn + plan.S * plan.T <= x < t_end]
            rises = [x for x in rises if x not in inside[:-1]]
        return rises

    def stuck(self, plan, t, w):
        """WF4's F1: outputs that stop (held low) from a time on."""
        cut = []
        if plan.kind == "steps" and plan.segs:
            big = [x for x in plan.segs if x[0] == max(s for s, _, _ in plan.segs)][0]
            if "stuck_steps_all" in self.defects:
                cut += [(n, big[1]) for n in w if n.startswith("v(d")]
            if "stuck_steps_first_seg" in self.defects:
                cut += [(n, plan.segs[0][1]) for n in w if n.startswith("v(d")]
            if "stuck_steps_one" in self.defects:
                s, ta, tb = plan.segs[-1]
                cut += [("v(d2_q5)", ta + (tb - ta) / 2)]
        if plan.kind == "turn" and "stuck_turn_end_o3" in self.defects:
            tl = plan.ups[-1][0] + plan.S * plan.T          # after the last code's first measured edge
            cut += [("v(a_o3)", tl), ("v(a_q3)", tl)]
        for n, tc in cut:
            v = w[n].copy()
            low = np.nonzero((t >= tc) & (v <= 0.0))[0]        # held low from its next low time on: no runt made
            if len(low):
                v[low[0]:] = 0.0
            w[n] = v

    def lane_defects(self, plan, tag, D, bus, k, rises, t, rel, v):
        """WF4's F2: in the lanes run, the first instance on a bus at D (m<D>a on bus a, m<D>b on bus b), its q3: a
        whole lane period late (D=2, 4), an extra full pulse, or a missing one, near the middle of the window."""
        if plan.kind != "lanes" or k != 3 or tag != "m%d%s" % (D, bus):
            return v
        P = D * plan.T
        mid = rel + plan.run_periods * plan.T / 2.0
        name = "lane_%s_%%s_D%d" % (bus, D)
        if name % "late" in self.defects and D > 1:
            return wave_of(t, [x + P for x in rises], P / 2)
        if name % "extra" in self.defects:
            r = rises[np.argmin(np.abs(rises - mid))]
            return np.maximum(v, wave_of(t, [r + 0.6 * P], 0.2 * P))
        if name % "missing" in self.defects:
            r = rises[np.argmin(np.abs(rises - mid))]
            return wave_of(t, [x for x in rises if x != r], P / 2)
        return v
