"""Parcel F2's tests in the pinned image (CS1): simulations of the generator's sampler on decks of mine
(simbench.py), for what gate F2 cannot see, and the kit figures read again from the kit. From the tree's root,
inside the image:

    python3 -I -B cells/sampler/tests/run.py image

Each test prints one row per case (`row`); the rows of a passing run are kept with README.md's runs. The cases
of each test are written out in it, one a row, and so are its assertions; every row whose figure is only reported
(not asserted) says so. At most three simulators run at once (CS1_JOBS, default 3).
"""
import math
import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import simbench as sb  # noqa: E402

LINE = sb.LINE_PS
CMS = tuple(sb.sampler_text()[1]["input_common_mode_v"])      # the declared range's ends
MID = round(0.5 * (CMS[0] + CMS[1]), 4)
PHASES4 = (12.0, 102.0, 192.0, 282.0)
SMALLS = (0.01871, 0.025)


def row(test, case, text):
    print("ROW  %-22s %-46s %s" % (test, case, text))
    sys.stdout.flush()


def standard_cases(smalls=SMALLS, cms=CMS, phases=PHASES4, repeats=4):
    return [(cm, sb.check1_values(s, repeats), sb.tone(ph)) for cm in cms for s in smalls for ph in phases]


def per_cm(res, cms=CMS, smalls=SMALLS, phases=PHASES4):
    """standard_cases' results, cut by common mode: [(cm, (cycles, bad, slowest))]."""
    n = len(smalls) * len(phases)
    return [(cm, sb.summary({k: res[k] for k in res if k // n == i})) for i, cm in enumerate(cms)]


class Kit(unittest.TestCase):
    # kit_figures.py's reads: 13 figures and 18 lines read for what they say (README.md, "The figures the profile
    # does not hold")
    LAST = "kit figures: 31 read, 0 not as figures.json holds them"

    def test_kit_figures_are_the_kits(self):
        # asserted: exit 0; the last line exactly LAST (every read made, none not as figures.json holds it)
        p = subprocess.run([sys.executable, "-I", "-B", os.path.join(sb.CELL, "kit_figures.py")], stdin=subprocess.DEVNULL,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=300)
        out = p.stdout.decode("utf-8", "replace")
        last = [ln for ln in out.splitlines() if ln.startswith("kit figures:")]
        row("kit_figures", "every figure of figures.json 'kit'", last[-1] if last else "no summary line")
        self.assertEqual(p.returncode, 0, out[-2000:])
        self.assertTrue(last and last[-1] == self.LAST, out[-2000:])


class Corners(unittest.TestCase):
    def test_corners_and_temperatures(self):
        # cases (each: both ends of the declared range, 18.71 and 25 mV, the tone at 4 phases, check 1's pattern
        # four times): slow 125 C (the gate's), slow 27 C, slow -40 C, typical, fast
        # asserted: every cycle valid from the line to the next edge, every resolve within the line; the deck's
        # temperature, as the simulator reads it (a source of `temper`), the case's own, typed here (the corners' own
        # are the profile's: slow 125 C, typical 25 C, fast -40 C)
        text, _, _ = sb.sampler_text()
        cases = (("slow 125 C", sb.corner("slow"), 125.0), ("slow 27 C", sb.corner("slow", 27), 27.0),
                 ("slow -40 C", sb.corner("slow", -40), -40.0), ("typical", sb.corner("typical"), 25.0),
                 ("fast", sb.corner("fast"), -40.0))
        decks = []
        for i, (_, c, _) in enumerate(cases):
            d = sb.own_input_deck("cs1_t_corner_%d" % i, text, standard_cases(), crn=c)
            d.lines.append("Btemper ntemper 0 V = temper")
            d.extra_meas.append(".meas tran deck_temp find v(ntemper) at=%.4fp" % sb.PERIOD_PS)
            decks.append(d)
        results = sb.run_all(decks)
        for (name, c, tc), (m, res) in zip(cases, results):
            for cm, (cyc, bad, worst) in per_cm(res):
                row("corners", "%s (%s, %.4g V, %.4g C), %.2f V" % (name, c["process_section"], c["supply_v"], c["temperature_c"], cm),
                    "slowest %.1f ps; %d of %d cycles not valid; the deck at %s C" % (worst, bad, cyc, m.get("deck_temp")))
        for (name, c, tc), (m, res) in zip(cases, results):
            cyc, bad, worst = sb.summary(res)
            self.assertEqual(bad, 0, name)
            self.assertLess(worst, LINE, name)
            self.assertIsNotNone(m.get("deck_temp"), name)
            self.assertAlmostEqual(m["deck_temp"], tc, delta=0.01, msg=name)


class Supply(unittest.TestCase):
    def test_supply_droop_and_ripple(self):
        # cases (both ends of the range, 18.71 and 25 mV, 4 tone phases; the loads on their own ideal supply at the
        # corner's 1.08 V; the clock swings to the corner's 1.08 V unless a case says it droops with the supply):
        #   slow 125 C, the corner's 1.08 V less 5 percent, held (1.026 V; levels of 1.026 V)
        #   slow 125 C, 1.026 V held, the clock drooped with it (to 1.026 V)
        #   slow 125 C, 1.08 V with 50 mV pp at 150 MHz (levels: 0.9 of its lowest, 0.1 of its highest)
        #   slow 125 C, 1.08 V with 50 mV pp at 750 MHz (the same levels)
        #   reported only: 1.026 V held at 27 C and at -40 C, each with the clock at 1.08 V and drooped with it
        # asserted, at 125 C: every cycle valid, every resolve within the line
        # asserted in every case: the clock's highest level, as simulated, is the case's (the drooped 1.026 V, or the
        # corner's 1.08 V), and the sampler's supply's lowest and highest are the case's, each within 2 mV
        # reported for each case: of the cycles not valid, how many were wrong (the outputs the other way round at the
        # next edge's middle) rather than late; and each resolve time not found, with both outputs at that middle
        text, _, _ = sb.sampler_text()
        v = sb.corner()["supply_v"]
        lo = 0.95 * v
        # (name, temperature, supply source, levels' high, levels' low, clock's high level or None, asserted,
        #  the clock's highest level, the supply's lowest and highest, wanted)
        cases = (("held at -5 percent", None, "%.6g" % lo, lo, lo, None, True, v, lo, lo),
                 ("held at -5 percent, the clock drooped too", None, "%.6g" % lo, lo, lo, lo, True, lo, lo, lo),
                 ("50 mV pp at 150 MHz", None, "sin(%.6g 0.025 150meg)" % v, v - 0.025, v + 0.025, None, True, v, v - 0.025, v + 0.025),
                 ("50 mV pp at 750 MHz", None, "sin(%.6g 0.025 750meg)" % v, v - 0.025, v + 0.025, None, True, v, v - 0.025, v + 0.025),
                 ("held at -5 percent, 27 C", 27, "%.6g" % lo, lo, lo, None, False, v, lo, lo),
                 ("held at -5 percent, 27 C, the clock drooped too", 27, "%.6g" % lo, lo, lo, lo, False, lo, lo, lo),
                 ("held at -5 percent, -40 C", -40, "%.6g" % lo, lo, lo, None, False, v, lo, lo),
                 ("held at -5 percent, -40 C, the clock drooped too", -40, "%.6g" % lo, lo, lo, lo, False, lo, lo, lo))
        decks = []
        for i, c in enumerate(cases):
            _, tc, s, hi, lw, cv = c[:6]
            d = sb.own_input_deck("cs1_t_supply_%d" % i, text, standard_cases(), crn=sb.corner("slow", tc), supply=s,
                                  vdd_hi=hi, vdd_lo=lw, clock_v=cv)
            d.extra_meas += [".meas tran clk_top max v(clk)", ".meas tran vdd_min min v(vdd)", ".meas tran vdd_max max v(vdd)"]
            decks.append(d)
        results = sb.run_all(decks)
        for c, (m, res) in zip(cases, results):
            name, asserted = c[0], c[6]
            for cm, (cyc, bad, worst) in per_cm(res):
                row("supply", "%s, %.2f V%s" % (name, cm, "" if asserted else " (reported only)"),
                    "slowest %.1f ps; %d of %d cycles not valid" % (worst, bad, cyc))
            wrong, no_t = sb.kinds(res)
            row("supply", "%s: levels" % name, "clock to %s V; supply %s to %s V; of %d not valid, %d wrong; resolve times not "
                "found %d%s" % (m.get("clk_top"), m.get("vdd_min"), m.get("vdd_max"), sb.summary(res)[1], wrong, len(no_t),
                                "".join(" (sampler %d cycle %d: outp %.4f, outn %.4f V)" % t for t in no_t[:4] if None not in t)))
        for c, (m, res) in zip(cases, results):
            name, asserted, clk_want, vmin, vmax = c[0], c[6], c[7], c[8], c[9]
            for key, want in (("clk_top", clk_want), ("vdd_min", vmin), ("vdd_max", vmax)):
                self.assertIsNotNone(m.get(key), (name, key))
                self.assertAlmostEqual(m[key], want, delta=0.002, msg=(name, key))
            if asserted:
                cyc, bad, worst = sb.summary(res)
                self.assertEqual(bad, 0, name)
                self.assertLess(worst, LINE, name)


class ClockEdge(unittest.TestCase):
    def test_slower_clock_edges(self):
        # cases (slow 125 C; both ends of the range, 18.71 and 25 mV, 4 tone phases): edges of 66.7 ps (the gate's and the
        # declared), 100 ps, 133.3 ps (twice the declared)
        # asserted: every cycle valid, every resolve (from the edge's middle) within the line
        text, _, _ = sb.sampler_text()
        edges = (sb.EDGE_PS, 1.5 * sb.EDGE_PS, 2.0 * sb.EDGE_PS)
        decks = [sb.own_input_deck("cs1_t_edge_%d" % i, text, standard_cases(), edge=e) for i, e in enumerate(edges)]
        results = sb.run_all(decks)
        for e, (m, res) in zip(edges, results):
            cyc, bad, worst = sb.summary(res)
            row("clock edge", "%.1f ps" % e, "slowest %.1f ps; %d of %d cycles not valid" % (worst, bad, cyc))
        for e, (m, res) in zip(edges, results):
            cyc, bad, worst = sb.summary(res)
            self.assertEqual(bad, 0, e)
            self.assertLess(worst, LINE, e)


class InputsBetween(unittest.TestCase):
    def test_resolve_falls_with_the_input_between_the_gates_inputs(self):
        # cases (slow 125 C; both ends of the range, 4 tone phases): 18.71, 20, 22.5, 25, 30, 37.5, 50 mV
        # asserted: every cycle valid; the slowest resolve at each input within the line and not above the one at
        # the next smaller input by more than 1 ps
        text, _, _ = sb.sampler_text()
        smalls = (0.01871, 0.020, 0.0225, 0.025, 0.030, 0.0375, 0.050)
        decks = [sb.own_input_deck("cs1_t_between_%d" % i, text, standard_cases(smalls=(s,))) for i, s in enumerate(smalls)]
        results = sb.run_all(decks)
        worsts = []
        for s, (m, res) in zip(smalls, results):
            cyc, bad, worst = sb.summary(res)
            worsts.append(worst)
            row("inputs between", "%.2f mV" % (1000 * s), "slowest %.1f ps; %d of %d cycles not valid" % (worst, bad, cyc))
        for s, (m, res), w in zip(smalls, results, worsts):
            cyc, bad, worst = sb.summary(res)
            self.assertEqual(bad, 0, s)
            self.assertLess(worst, LINE, s)
        for a, b in zip(worsts, worsts[1:]):
            self.assertLessEqual(b, a + 1.0, worsts)


def lfsr7(n, seed=0x5A):
    """n bits of PRBS7 (x^7 + x^6 + 1)."""
    s = seed & 0x7F or 1
    out = []
    for _ in range(n):
        b = ((s >> 6) ^ (s >> 5)) & 1
        s = ((s << 1) | b) & 0x7F
        out.append(b)
    return out


def patterns():
    """{name: values}: runs of one full-swing bit then a small one the other way; runs of a small bit; a
    pseudo-random pattern of signs and sizes."""
    s = 0.01871
    runs = []
    for k in range(1, 8):
        runs += [sb.FULL_V] * k + [-s] + [-sb.FULL_V] * k + [s]
    small = []
    for k in range(1, 5):
        small += [s] * k + [-s] * k
    sizes = (0.01871, 0.025, 0.050, sb.FULL_V)
    bits, pick = lfsr7(64, 0x5A), lfsr7(128, 0x33)
    rnd = [(1 if b else -1) * sizes[2 * pick[2 * i] + pick[2 * i + 1]] for i, b in enumerate(bits)]
    return {"runs of 1 to 7 full, then 18.71 mV": runs, "runs of 1 to 4 at 18.71 mV": small,
            "64 pseudo-random signs and sizes": rnd}


class Patterns(unittest.TestCase):
    def test_longer_patterns(self):
        # cases (slow 125 C; both ends of the range; the tone at 12 deg): the three patterns of patterns()
        # asserted: every cycle valid from the line to the next edge, every resolve within the line
        text, _, _ = sb.sampler_text()
        pats = patterns()
        cases = [(cm, vals, sb.tone(12.0)) for cm in CMS for vals in pats.values()]
        names = ["%.2f V, %s" % (cm, n) for cm in CMS for n in pats]
        decks = [sb.own_input_deck("cs1_t_pattern_%d" % i, text, [c]) for i, c in enumerate(cases)]
        results = sb.run_all(decks)
        for n, (m, res) in zip(names, results):
            cyc, bad, worst = sb.summary(res)
            row("patterns", n, "slowest %.1f ps; %d of %d cycles not valid%s" % (worst, bad, cyc, (" (cycles %s)" % res[0]["bad"][:8]) if bad else ""))
        for n, (m, res) in zip(names, results):
            cyc, bad, worst = sb.summary(res)
            self.assertEqual(bad, 0, n)
            self.assertLess(worst, LINE, n)


class TonePhases(unittest.TestCase):
    def test_sixteen_tone_phases(self):
        # cases: both ends of the range, 18.71 mV, the tone at 16 phases 22.5 deg apart (from 0)
        # asserted: every cycle valid, every resolve within the line
        text, _, _ = sb.sampler_text()
        phases = [22.5 * i for i in range(16)]
        decks = [sb.own_input_deck("cs1_t_phase_%d" % i, text, standard_cases(smalls=(0.01871,), cms=(cm,), phases=phases))
                 for i, cm in enumerate(CMS)]
        results = sb.run_all(decks)
        for cm, (m, res) in zip(CMS, results):
            cyc, bad, worst = sb.summary(res)
            ws = [res[k]["worst"] for k in sorted(res)]
            row("tone phases", "%.2f V, 18.71 mV, 16 phases" % cm, "slowest %.1f ps (fastest phase %.1f ps); %d of %d cycles not valid"
                % (worst, min(ws), bad, cyc))
        for cm, (m, res) in zip(CMS, results):
            cyc, bad, worst = sb.summary(res)
            self.assertEqual(bad, 0, cm)
            self.assertLess(worst, LINE, cm)


class CommonMode(unittest.TestCase):
    def test_common_mode_inside_the_range_and_beyond(self):
        # cases: 0.75, 0.80, 0.85 V (inside the declared range: asserted) and 0.65, 0.70, 0.90, 0.95 V
        # (beyond it: reported only); 18.71 and 25 mV, the tone at 4 phases
        # asserted, inside the range: every cycle valid, every resolve within the line
        text, _, _ = sb.sampler_text()
        inside = (0.75, 0.80, 0.85)
        beyond = (0.65, 0.70, 0.90, 0.95)
        self.assertEqual((inside[0], inside[-1]), CMS)
        cms = inside + beyond
        decks = [sb.own_input_deck("cs1_t_cm_%d" % i, text, standard_cases(cms=(cm,))) for i, cm in enumerate(cms)]
        results = sb.run_all(decks)
        for cm, (m, res) in zip(cms, results):
            cyc, bad, worst = sb.summary(res)
            row("common mode", "%.2f V%s" % (cm, "" if cm in inside else " (beyond the range: reported only)"),
                "slowest %.1f ps; %d of %d cycles not valid" % (worst, bad, cyc))
        for cm, (m, res) in zip(cms, results):
            if cm in inside:
                cyc, bad, worst = sb.summary(res)
                self.assertEqual(bad, 0, cm)
                self.assertLess(worst, LINE, cm)


def ramp_deck(name, text, n_inst, cm, values, seed, sine=None, crn=None):
    """n_inst samplers on one clock, each with the same input values (no judged cycles); a read of v(op, on) one
    edge before the next edge on each cycle. sine: per instance (peak V, GHz, degrees at the first edge) or None.
    Returns (deck, names): names[k][n] the names of the reads of outp and outn of instance k at cycle n."""
    d = sb.Deck(name, text, crn=crn, seed=seed)
    clk = d.clock("clk", sb.Clock(sb.PERIOD_PS))
    names = []
    for k in range(n_inst):
        pts = sb.held_values(values, clk)
        lines, ip, inn = sb.drive(k, cm, pts, None)
        if sine and sine[k]:
            amp, f, ph = sine[k]
            # a differential sine, its phase ph at the first edge's middle
            w = 2 * math.pi * f * 1e9
            lines[1] = lines[1] + " + %.9g*sin(%.12g*(time - %.9g) + %.12g)" % (amp / 2, w, clk.at(0) * 1e-12, math.radians(ph))
            lines[2] = lines[2] + " - %.9g*sin(%.12g*(time - %.9g) + %.12g)" % (amp / 2, w, clk.at(0) * 1e-12, math.radians(ph))
        d.lines += lines
        d.add(sb.Sampler(k, clk, [None] * len(values), ip, inn, "clk"))
        nm = []
        for n in range(len(values)):
            q = ("qp%d_%d" % (k, n), "qn%d_%d" % (k, n))
            at = clk.at(n + 1) - sb.EDGE_PS
            d.extra_meas.append(".meas tran %s find v(op%d) at=%.4fp" % (q[0], k, at))
            d.extra_meas.append(".meas tran %s find v(on%d) at=%.4fp" % (q[1], k, at))
            nm.append(q)
        names.append(nm)
    return d, names


def reads(m, names):
    """v(outp) - v(outn) at each read, None where either is missing."""
    out = []
    for qp, qn in names:
        a, b = m.get(qp), m.get(qn)
        out.append(None if a is None or b is None else a - b)
    return out


def flip(values, r, cycles):
    """The balance point from a ramp: over the cycles given (indices), the input between the last cycle whose
    decision differs from the final one and the next judged cycle. None if a read is missing or the decision
    never changes."""
    signs = [(r[n] > 0) if r[n] is not None else None for n in cycles]
    if None in signs:
        return None
    final = signs[-1]
    j = max([i for i, s in enumerate(signs) if s != final] + [-1])
    if j < 0 or j + 1 >= len(cycles):
        return None
    return 0.5 * (values[cycles[j]] + values[cycles[j + 1]])


class MismatchAtTheSmallestInput(unittest.TestCase):
    N = 40
    SEED = 20261223

    def at(self, temperature, tag, label):
        """Steps 1 and 2 at the slow corner's mismatch section and this temperature (None: the corner's 125 C).
        Returns (found, the cases' results [(label, (cycles, bad, slowest))]); prints the rows."""
        text, _, _ = sb.sampler_text(mismatch=True)
        crn = sb.corner("slow", temperature)
        crn["process_section"] += "_mismatch"
        steps = 76
        up = [-0.03 + 0.06 * i / (steps - 1) for i in range(steps)]
        down = list(reversed(up))
        d_up, n_up = ramp_deck("cs1_t_mm%s_up" % tag, text, self.N, MID, up, self.SEED, crn=crn)
        d_dn, n_dn = ramp_deck("cs1_t_mm%s_down" % tag, text, self.N, MID, down, self.SEED, crn=crn)
        (m_up, _), (m_dn, _) = sb.run_all([d_up, d_dn])
        pts, oks, found = [], [], True
        for k in range(self.N):
            b_up = flip(up, reads(m_up, n_up[k]), list(range(steps)))
            b_dn = flip(down, reads(m_dn, n_dn[k]), list(range(steps)))
            oks.append(b_up is not None and b_dn is not None)
            if b_up is None or b_dn is None:
                ru = reads(m_up, n_up[k])
                row("mismatch", "%sinstance %d" % (label, k), "no balance point: %d reads missing; first and last reads %s, %s V"
                    % (sum(1 for x in ru if x is None), ru[0], ru[-1]))
                found = False
                # step 2 drives an instance found on neither ramp about 0 mV, and one found on one ramp only about half
                # that ramp's point (the mean of it and 0 mV below); the figures below leave both out
                b_up = 0.0 if b_up is None else b_up
                b_dn = 0.0 if b_dn is None else b_dn
            pts.append((b_up, b_dn))
        bal = [0.5 * (a + b) for a, b in pts]
        got = [x for x, ok in zip(bal, oks) if ok]
        mean = sum(got) / max(len(got), 1)
        sd = math.sqrt(sum((x - mean) ** 2 for x in got) / (len(got) - 1)) if len(got) > 1 else float("nan")
        hyst = [a - b for (a, b), ok in zip(pts, oks) if ok] or [float("nan")]
        row("mismatch", "%sbalance points of 40 instances, %.2f V" % (label, MID), "%d found: mean %+.2f mV, sigma %.2f mV, |mean| + 3 x 1.232 sigma %.2f mV (reported)"
            % (len(got), 1000 * mean, 1000 * sd, 1000 * (abs(mean) + 3 * 1.232 * sd)))
        row("mismatch", "%sramp up less ramp down" % label, "from %+.2f to %+.2f mV (reported)" % (1000 * min(hyst), 1000 * max(hyst)))
        decks, labels = [], []
        for cm in CMS:
            for s in SMALLS:
                d = sb.Deck("cs1_t_mm%s_%d_%d" % (tag, int(1000 * cm), int(100000 * s)), text, crn=crn, seed=self.SEED)
                clk = d.clock("clk", sb.Clock(sb.PERIOD_PS))
                for k in range(self.N):
                    vals = sb.check1_values(s, 2)
                    pts_k = [(t, v + bal[k]) for t, v in sb.held_values(vals, clk)]
                    lines, ip, inn = sb.drive(k, cm, pts_k, sb.tone(12.0))
                    d.lines += lines
                    d.add(sb.Sampler(k, clk, vals, ip, inn, "clk"))
                decks.append(d)
                labels.append("%s%.2f V, %.2f mV about each balance point" % (label, cm, 1000 * s))
        results = sb.run_all(decks)
        out = []
        for lab, (m, res) in zip(labels, results):
            cyc, bad, worst = sb.summary(res)
            row("mismatch", lab, "slowest %.1f ps; %d of %d cycles not valid%s" % (worst, bad, cyc, "" if not label else " (reported only)"))
            out.append((lab, (cyc, bad, worst)))
        return found, out

    def test_drawn_instances_resolve_the_smallest_inputs_about_their_own_offset(self):
        # 40 instances of the --mismatch netlist (seed 20261223, the slow corner's mismatch section ss_mismatch),
        # the middle of the range (0.80 V), no tone.
        # Step 1: each instance's balance point by a ramp up and a ramp down (-30 to +30 mV in 76 steps of 0.8 mV,
        # one a cycle, nothing between the steps), their mean the balance point, their difference shown.
        # Step 2: each instance at its own balance point plus check 1's pattern at 18.71 mV, and again at 25 mV,
        # the tone at 12 deg, at both ends of the range.
        # cases: at 125 C (the corner's), asserted; again at -40 C, both steps there (the balance points found
        # at -40 C), reported only
        # asserted, at 125 C: every instance's balance point found; every cycle valid and every resolve within the
        # line
        # reported: mean, sigma and |mean| + 3 x 1.232 sigma of the balance points (the gate's check 3 is the line)
        found, out = self.at(None, "", "")
        self.at(-40, "_cold", "-40 C: ")
        self.assertTrue(found, "an instance's balance point not found at 125 C")
        for lab, (cyc, bad, worst) in out:
            self.assertEqual(bad, 0, lab)
            self.assertLess(worst, LINE, lab)


def interleaved_deck(name, text, cm, bits_or_values, rin, tn, step_ps, ui_values=True, change_every=1):
    """Four samplers on one input pair (through rin ohms a pin, None for none), clock k delayed by k quarter
    periods. values[i] is the input held over unit interval i (centred on sampler i mod 4's edge), changing over
    step_ps at the interval's boundary, every change_every intervals. Returns the deck; sampler k's values are
    the inputs at its edges, None where the input changes within 0.5 UI before or 1.5 UI after its edge (not judged
    when change_every > 1)."""
    ui = sb.PERIOD_PS / 4.0
    values = bits_or_values
    d = sb.Deck(name, text)
    t0 = sb.PERIOD_PS
    pts = []
    for i, v in enumerate(values):
        tb = t0 + i * ui - ui / 2.0
        if i == 0:
            pts.append((0.0, v))
        elif i % change_every == 0 and values[i - 1] != v:
            pts += [(tb - step_ps / 2.0, values[i - 1]), (tb + step_ps / 2.0, v)]
    lines, ip, inn = sb.drive(0, cm, pts, tn, rin, ip="ipx", inn="inx")
    d.lines += lines
    n_cyc = len(values) // 4
    changes = [t0 + i * ui - ui / 2.0 for i in range(1, len(values)) if values[i - 1] != values[i]]
    for k in range(4):
        clk = d.clock("clk%d" % k, sb.Clock(t0 + k * ui))
        vals = []
        for n in range(n_cyc):
            te = clk.at(n)
            v = values[4 * n + k]
            near = any(te - 0.5 * ui <= tc <= te + 1.5 * ui for tc in changes)
            vals.append(None if (change_every > 1 and near) else v)
        d.add(sb.Sampler(k, clk, vals, ip, inn, "clk%d" % k))
    return d


class Kickback(unittest.TestCase):
    def test_four_samplers_on_one_input_through_a_resistance(self):
        # four samplers on one input pair, their clocks a quarter period apart (D4); the input holds +18.71 mV or
        # -18.71 mV for eight unit intervals at a time (16 changes), each pin driven through R; the tone at 12 deg.
        # A sampler's cycle is judged unless the input changes within 0.5 UI before to 1.5 UI after its edge.
        # cases: both ends of the range x R = 50, 200 ohm (asserted) and 1000 ohm (reported only)
        # asserted (50 and 200 ohm): every judged cycle valid, every resolve within the line
        text, _, _ = sb.sampler_text()
        s = 0.01871
        values = []
        for j in range(16):
            values += [s if j % 2 == 0 else -s] * 8
        cases = [(cm, r) for cm in CMS for r in (50.0, 200.0, 1000.0)]
        decks = [interleaved_deck("cs1_t_kick_%d" % i, text, cm, values, r, sb.tone(12.0), 20.0, change_every=8)
                 for i, (cm, r) in enumerate(cases)]
        results = sb.run_all(decks)
        for (cm, r), (m, res) in zip(cases, results):
            cyc, bad, worst = sb.summary(res)
            row("kickback", "%.2f V, %g ohm a pin%s" % (cm, r, " (reported only)" if r > 200 else ""),
                "slowest %.1f ps; %d of %d judged cycles not valid" % (worst, bad, cyc))
        for (cm, r), (m, res) in zip(cases, results):
            if r <= 200:
                cyc, bad, worst = sb.summary(res)
                self.assertGreater(cyc, 0)
                self.assertEqual(bad, 0, (cm, r))
                self.assertLess(worst, LINE, (cm, r))


class LineRate(unittest.TestCase):
    def test_four_samplers_on_6_gbps_data(self):
        # four samplers on one ideal input pair, clocks a quarter period apart, PRBS7 data at 6 Gb/s (one unit
        # interval 166.7 ps, each bit centred on its sampler's edge), every transition linear over 50 ps (0.3 UI),
        # the tone at 12 deg; each sampler's decision must be its bit.
        # cases: both ends of the range x bits of +-25 mV (50 mV pp) and +-50 mV (100 mV pp)
        # asserted: every cycle but the first two of each sampler valid, every resolve within the line
        text, _, _ = sb.sampler_text()
        bits = lfsr7(4 * 34, 0x11)
        cases = [(cm, a) for cm in CMS for a in (0.025, 0.050)]
        decks = []
        for i, (cm, a) in enumerate(cases):
            values = [a if b else -a for b in bits]
            d = interleaved_deck("cs1_t_rate_%d" % i, text, cm, values, None, sb.tone(12.0), 50.0)
            for s in d.samplers:
                s.values[0] = s.values[1] = None
            decks.append(d)
        results = sb.run_all(decks)
        for (cm, a), (m, res) in zip(cases, results):
            cyc, bad, worst = sb.summary(res)
            row("line rate", "%.2f V, +-%.0f mV PRBS7 at 6 Gb/s" % (cm, 1000 * a), "slowest %.1f ps; %d of %d cycles not valid" % (worst, bad, cyc))
        for (cm, a), (m, res) in zip(cases, results):
            cyc, bad, worst = sb.summary(res)
            self.assertEqual(bad, 0, (cm, a))
            self.assertLess(worst, LINE, (cm, a))


class Response(unittest.TestCase):
    A = 0.010
    STEPS = 161

    def test_response_from_dc_to_3_ghz(self):
        # a 10 mV differential sine at f = 0.75, 1.5, 2.25 and 3 GHz (k x 0.75 GHz, so it meets every judged edge at
        # one phase), at 4 phases (0, 90, 180, 270 deg at the judged edges), each judged cycle after a full-swing
        # decision the other way; the DC input ramps from -20 to +20 mV over 161 judged cycles (0.25 mV a step);
        # the balance point at each phase gives the sampled sine's peak, sqrt((b0 - b180)^2 + (b90 - b270)^2) / 2;
        # relative to the sine's 10 mV, the response. Nominal netlist, the middle of the range, no tone; at 3 GHz also
        # at both ends.
        # asserted: at every frequency and common mode the response is at least 0.7071; at 3 GHz, the middle of the range, it is
        # within 0.05 of the gate's reading on this sampler in the README (g02, on b0d2953: 0.967 to 0.980)
        text, _, _ = sb.sampler_text()
        ramp = [-0.02 + 0.04 * i / (self.STEPS - 1) for i in range(self.STEPS)]
        values = []
        for v in ramp:
            values += [-sb.FULL_V, v]
        judged = list(range(1, len(values), 2))
        cases = [(f, MID) for f in (0.75, 1.5, 2.25, 3.0)] + [(3.0, CMS[0]), (3.0, CMS[1])]
        decks, names = [], []
        for i, (f, cm) in enumerate(cases):
            # the phase at the first judged edge (cycle 1): ph0 + 2 pi f T = ph; so ph0 = ph - 360 f T
            sine = [(self.A, f, ph - 360.0 * f * sb.PERIOD_PS * 1e-3) for ph in (0.0, 90.0, 180.0, 270.0)]
            d, nm = ramp_deck("cs1_t_resp_%d" % i, text, 4, cm, values, None, sine=sine)
            decks.append(d)
            names.append(nm)
        results = sb.run_all(decks)
        gains = []
        for (f, cm), (m, res), nm in zip(cases, results, names):
            b = [flip(values, reads(m, nm[j]), judged) for j in range(4)]
            g = None if None in b else math.sqrt((b[0] - b[2]) ** 2 + (b[1] - b[3]) ** 2) / 2.0 / self.A
            gains.append(g)
            row("response", "%.2f GHz, %.3f V" % (f, cm), ("response %.3f (balance points %s mV)" % (g, ", ".join("%+.2f" % (1000 * x) for x in b)))
                if g is not None else "a balance point not found: %s" % b)
        for (f, cm), g in zip(cases, gains):
            self.assertIsNotNone(g, (f, cm))
            self.assertGreaterEqual(g, 0.7071, (f, cm))
        self.assertTrue(0.967 - 0.05 <= gains[3] <= 0.980 + 0.05, gains[3])


class ClockLoadAndPower(unittest.TestCase):
    # the figures README.md offers the neighbours ("What the cell needs from its neighbours, and offers them"), held
    # here over every case below; the bounds were set round, above what a trial run of these cases read: at most
    # 80.7 fF rising and 80.9 fF falling, and 237.5, 288.6 and 358.9 uW at the slow, typical and fast corners
    # (README.md, runs/t08trial.txt). The floors are no offer: they hold the sign and the source of each figure (a
    # charge read on the wrong edge, or a power read from a source that feeds nothing, falls below them).
    CLOCK_FF_MAX = {"rise": 82.0, "fall": 82.0}
    POWER_UW_MAX = {"slow": 250.0, "typical": 300.0, "fast": 370.0}
    CLOCK_FF_MIN = 50.0
    POWER_UW_MIN = 150.0
    SUPPLY_FACTORS = (0.95, 1.0, 1.05)

    def test_clock_load_and_power(self):
        # cases: the slow (125 C), typical (25 C) and fast (-40 C) corners x the sampler's supply at 0.95, 1 and 1.05
        # of the corner's, the clock swinging from 0 to that supply too (the loads on their own supply at the
        # corner's) x the common mode at 0.75, 0.80 and 0.85 V x three patterns, each 16 cycles: check 1's at 25 mV
        # (+400, -25, -400, +25 mV, four times), a flip every cycle at +-400 mV, a flip every cycle at +-25 mV; the
        # tone at 12 deg; 81 samplers, each with its own clock source and its own supply source, nine to a deck.
        # figures: the charge the clock's source gives on each rising edge (its current integrated from the edge's
        # start to 100 ps after its end) and takes back on each falling edge (the same window about the fall), as
        # capacitances at the clock's level, the largest of edges 2 to 14 (13 edges); the sampler's mean power from
        # edge 2 to edge 15, 13 cycles (its supply's current times its level; the loads and the clock source apart);
        # reported: the clock source's power estimated as Q V f (the largest rising edge's charge, times the clock's
        # level, times 1.5 GHz)
        # asserted, in every case: every cycle valid; the rising and the falling capacitance each at most
        # CLOCK_FF_MAX (its largest edge) and at least CLOCK_FF_MIN (its least edge); the power at most POWER_UW_MAX
        # at its corner and at least POWER_UW_MIN
        text, _, _ = sb.sampler_text()
        pats = (("check 1's at 25 mV", sb.check1_values(0.025)), ("flips at 400 mV", [sb.FULL_V, -sb.FULL_V] * 8),
                ("flips at 25 mV", [0.025, -0.025] * 8))
        cms = (CMS[0], MID, CMS[1])
        f_hz = 1e12 / sb.PERIOD_PS
        decks = []
        for cname in ("slow", "typical", "fast"):
            crn = sb.corner(cname)
            for fac in self.SUPPLY_FACTORS:
                v = fac * crn["supply_v"]
                d = sb.Deck("cs1_t_load_%s_%d" % (cname, round(100 * fac)), text, crn=crn, vdd_hi=v, vdd_lo=v, clock_v=v)
                cases = []
                for cm in cms:
                    for pname, vals in pats:
                        k = len(cases)
                        clk = d.clock("clk%d" % k, sb.Clock(sb.PERIOD_PS))
                        lines, ip, inn = sb.drive(k, cm, sb.held_values(vals, clk), sb.tone(12.0))
                        d.lines += lines + ["Vdd%d vdd%d 0 %.6g" % (k, k, v)]
                        d.add(sb.Sampler(k, clk, vals, ip, inn, "clk%d" % k, vdd="vdd%d" % k))
                        for n in range(2, 15):
                            for edge, mid in (("r", clk.at(n)), ("f", clk.at(n) + clk.high)):
                                a, b = mid - clk.edge / 2.0, mid + clk.edge / 2.0 + 100.0
                                d.extra_meas.append(".meas tran q%s%d_%d integ i(Vclk%d) from=%.4fp to=%.4fp" % (edge, k, n, k, a, b))
                        d.extra_meas.append(".meas tran isup%d avg i(Vdd%d) from=%.4fp to=%.4fp" % (k, k, clk.at(2), clk.at(15)))
                        cases.append((cm, pname))
                decks.append((cname, fac, v, crn, d, cases))
        results = sb.run_all([x[4] for x in decks])
        figs = []
        for (cname, fac, v, crn, d, cases), (m, res) in zip(decks, results):
            for k, (cm, pname) in enumerate(cases):
                qr = [m.get("qr%d_%d" % (k, n)) for n in range(2, 15)]
                qf = [m.get("qf%d_%d" % (k, n)) for n in range(2, 15)]
                isup = m.get("isup%d" % k)
                if None in qr or None in qf or isup is None:
                    c_r = c_f = p_uw = c_r0 = c_f0 = float("inf")
                else:
                    c_r = max(-q / v * 1e15 for q in qr)
                    c_f = max(q / v * 1e15 for q in qf)
                    c_r0 = min(-q / v * 1e15 for q in qr)
                    c_f0 = min(q / v * 1e15 for q in qf)
                    p_uw = -isup * v * 1e6
                qvf = c_r * 1e-15 * v * v * f_hz * 1e6
                cyc, bad, worst = sb.summary({k: res[k]})
                figs.append(("%s, %.4g V, %.2f V, %s" % (cname, v, cm, pname), cname, c_r, c_f, c_r0, c_f0, p_uw, bad))
                row("clock load, power", "%s (%s, %.4g C), %.4g V (x%.2f), %.2f V, %s" % (cname, crn["process_section"], crn["temperature_c"],
                                                                                        v, fac, cm, pname),
                    "clock rise %.1f fF, fall %.1f fF (largest of 13 edges; least %.1f and %.1f fF); power %.1f uW; clock "
                    "source Q V f %.1f uW (reported); slowest %.1f ps; %d of %d cycles not valid"
                    % (c_r, c_f, c_r0, c_f0, p_uw, qvf, worst, bad, cyc))
        for name, cname, c_r, c_f, c_r0, c_f0, p_uw, bad in figs:
            self.assertEqual(bad, 0, name)
            self.assertLessEqual(c_r, self.CLOCK_FF_MAX["rise"], name)
            self.assertLessEqual(c_f, self.CLOCK_FF_MAX["fall"], name)
            self.assertLessEqual(p_uw, self.POWER_UW_MAX[cname], name)
            self.assertGreaterEqual(c_r0, self.CLOCK_FF_MIN, ("rise", name))
            self.assertGreaterEqual(c_f0, self.CLOCK_FF_MIN, ("fall", name))
            self.assertGreaterEqual(p_uw, self.POWER_UW_MIN, name)


class Wiring(unittest.TestCase):
    def test_wiring_capacitance(self):
        # a guess at wiring, inside the subcircuit: 1 fF to vss on tail, dp, dn, sn, sp, snb, spb, and 3 fF on each
        # output; slow 125 C, both ends of the range, 18.71 and 25 mV, 4 tone phases
        # asserted: every cycle valid, every resolve within the line
        caps = {"tail": 1.0, "dp": 1.0, "dn": 1.0, "sn": 1.0, "sp": 1.0, "snb": 1.0, "spb": 1.0, "outp": 3.0, "outn": 3.0}
        text, _, _ = sb.sampler_text(caps=caps)
        (m, res), = sb.run_all([sb.own_input_deck("cs1_t_wiring", text, standard_cases())])
        cyc, bad, worst = sb.summary(res)
        row("wiring", "1 fF a node inside, 3 fF an output", "slowest %.1f ps; %d of %d cycles not valid" % (worst, bad, cyc))
        self.assertEqual(bad, 0)
        self.assertLess(worst, LINE)


if __name__ == "__main__":
    unittest.main()
