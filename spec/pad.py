"""The pad network's own loss of eye width, for an ideal transmitter. Used by spec/budget.py.

Written by SB on 2026-12-10, on the lead's instruction (brief-SB.md), as a third model of the same circuit: the
study's (BQ) and its verifier's (VBQ) were read and neither was copied.

The circuit (per side of the differential pair; the two sides are mirror images, so the differential output is
twice one side's swing about its middle and its zero crossings are one side's crossings of its middle):

    ideal source v(t) --- R --- x ---- L ---- out
                               |              |
                               C              R
                               |              |
                              gnd            gnd

  R  the source resistance, equal to the termination ("matched"): pad_model.termination_ohm
  C  the pad's capacitance and the protection's together, at the die (the driver's side of the bond wire):
     pad_model.total_capacitance_pf, i.e. pad_capacitance_pf plus protection_capacitance_pf
  L  the bond wire: pad_model.bond_inductance_nh
spec/targets.json gives the values and not where the capacitance sits; this module puts it at the die, between
the source resistance and the bond wire, as the output-stage gate's draft, the study and its verifier all do.

The transfer from v to out, divided by its value at DC (R / 2R), is H(s) = 1 / (1 + a1 s + a2 s^2) with
a1 = (L + R R C) / 2R and a2 = L R C / 2R. Its step response is s(t) = 1 + (p2 e^(p1 t) - p1 e^(p2 t)) / (p1 - p2),
p1 and p2 the roots of a2 s^2 + a1 s + 1.

The ideal source: a voltage that steps with no rise time at each bit boundary, with two-tap de-emphasis: level
a b(i) - c b(i-1), b = +1 or -1, a = (1 + r) / 2, c = (1 - r) / 2, r = 10^(-dB / 20). A transition bit settles to
+-1, a repeated bit to +-r.

Solved exactly, not by time steps. The pattern repeats for ever, so the output is in its periodic steady state:
each step's transient, summed over all its earlier repeats, is a geometric series in closed form. Between two
boundaries the output is then level + Re(S1 e^(p1 u) + S2 e^(p2 u)) exactly (u the time since the boundary), with
S1 and S2 carried from boundary to boundary by a recursion whose result is checked against the closed form at the
period's end and just after the first step past each of its eighths 1, 3, 5 and 7 (a refusal if they differ by more
than 1e-9). Each crossing is found by splitting the interval where the output's
slope is zero (found in closed form), so that it is monotonic on each piece, and bisecting each piece whose ends
differ in sign to 1e-9 ps. No crossing can be missed between samples, because there are no samples.

The eye-width measure, defined here:
  pattern    the binary de Bruijn sequence of the order asked (every run of `order` bits once), built by the
             prefer-one rule from `order` zeros, taken linearly (length 2^order + order - 1, so every window is
             whole), with a 0 added when that length is even; the result, of odd length, is repeated four times.
             Because its length is odd, every window of `order` bits falls once on each of the four boundaries
             of the interleave, so a clock error on one boundary meets every history.
  threshold  0 V differential (the middle of one side's swing).
  crossing   every time the output passes through the threshold (a change of sign), over one period.
  folding    each crossing's time modulo 1 UI, boundaries being nominally at whole UI.
  width      the largest gap between neighbouring folded crossings, going round the circle of one UI, in UI.
  loss       1 less the width.
A clock error is given as shifts_ui: the boundary before bit i moves by shifts_ui[i mod 4] UI (late positive).
"""
import cmath
import functools
import math

PIECE_TOL_PS = 1e-9


class PadError(ValueError):
    """A refusal of this module, by name."""


def debruijn(order):
    """The prefer-one de Bruijn sequence, linear: every window of `order` bits exactly once."""
    if not isinstance(order, int) or isinstance(order, bool) or not 1 <= order <= 12:
        raise PadError("the pattern's order must be a whole number from 1 to 12, not %r" % (order,))
    seq = [0] * order
    seen = {tuple(seq)}
    while True:
        tail = tuple(seq[len(seq) - order + 1:]) if order > 1 else ()
        for bit in (1, 0):
            w = tail + (bit,)
            if w not in seen:
                seen.add(w)
                seq.append(bit)
                break
        else:
            break
    return seq


def pattern(order):
    """The measured pattern: the linear de Bruijn sequence, made odd in length, repeated four times."""
    unit = debruijn(order)
    if len(unit) % 2 == 0:
        unit = unit + [0]
    return unit * 4


def poles(capacitance_pf, inductance_nh, resistance_ohm):
    """(p1, p2) in 1/ps, p1 with the larger imaginary part (or the slower real one)."""
    for name, v in (("capacitance_pf", capacitance_pf), ("inductance_nh", inductance_nh), ("resistance_ohm", resistance_ohm)):
        if not isinstance(v, (int, float)) or isinstance(v, bool) or not math.isfinite(v) or v <= 0:
            raise PadError("%s must be a positive number, not %r" % (name, v))
    r = float(resistance_ohm)
    l_ps = 1000.0 * inductance_nh                      # nH as ohm.ps
    a1 = (l_ps + r * r * capacitance_pf) / (2.0 * r)   # ps
    a2 = l_ps * r * capacitance_pf / (2.0 * r)         # ps^2
    disc = a1 * a1 - 4.0 * a2
    if abs(disc) <= 1e-12 * a1 * a1:
        raise PadError("the network is critically damped (two equal poles), which this module does not solve")
    root = cmath.sqrt(disc)
    p1, p2 = (-a1 + root) / (2.0 * a2), (-a1 - root) / (2.0 * a2)
    if disc < 0 and p1.imag < 0:
        p1, p2 = p2, p1
    return p1, p2


def _slope_zeros(s1, s2, p1, p2, span, complex_pair):
    """The times in (0, span) where d/du Re(S1 e^(p1 u) + S2 e^(p2 u)) is zero, in closed form."""
    out = []
    if complex_pair:
        w = p1.imag
        th = cmath.phase(s1 * p1)
        # slope = 2 e^(sigma u) |S1 p1| cos(w u + th): zero where w u + th = pi/2 + k pi
        k = math.ceil((th - math.pi / 2.0) / math.pi - 1.0)
        while True:
            u = (math.pi / 2.0 + k * math.pi - th) / w
            if u >= span:
                break
            if u > 0:
                out.append(u)
            k += 1
    else:
        a, b = (s1 * p1).real, (s2 * p2).real
        if a != 0 and b != 0 and -b / a > 0:
            u = math.log(-b / a) / (p1.real - p2.real)
            if 0 < u < span:
                out.append(u)
    return out


def piece_crossings(lv, s1, s2, p1, p2, span):
    """Every u in (0, span] where lv + Re(S1 e^(p1 u) + S2 e^(p2 u)) changes sign, each to within PIECE_TOL_PS."""
    complex_pair = abs(p1.imag) > 0

    def f(u):
        return lv + (s1 * cmath.exp(p1 * u) + s2 * cmath.exp(p2 * u)).real

    found = []
    cuts = [0.0] + _slope_zeros(s1, s2, p1, p2, span, complex_pair) + [span]
    for lo, hi in zip(cuts[:-1], cuts[1:]):
        neg_lo = f(lo) < 0
        if neg_lo == (f(hi) < 0):
            continue
        while hi - lo > PIECE_TOL_PS:
            mid = 0.5 * (lo + hi)
            if (f(mid) < 0) == neg_lo:
                lo = mid
            else:
                hi = mid
        found.append(0.5 * (lo + hi))
    return found


def jumps(p1, p2):
    """What one step of size 1 adds to (S1, S2) at its own boundary: its transient restarts (s(0) - 1 = -1)."""
    return p2 / (p1 - p2), -p1 / (p1 - p2)


@functools.lru_cache(maxsize=256)
def _width(rate_gbps, deemphasis_db, capacitance_pf, inductance_nh, resistance_ohm, order, shifts):
    if not isinstance(rate_gbps, (int, float)) or isinstance(rate_gbps, bool) or not math.isfinite(rate_gbps) or rate_gbps <= 0:
        raise PadError("the rate must be a positive number of Gb/s, not %r" % (rate_gbps,))
    if not isinstance(deemphasis_db, (int, float)) or isinstance(deemphasis_db, bool) or not math.isfinite(deemphasis_db) or deemphasis_db < 0:
        raise PadError("the de-emphasis must be a number of dB, zero or more, not %r" % (deemphasis_db,))
    if len(shifts) != 4 or any(not isinstance(x, (int, float)) or isinstance(x, bool) or not abs(x) < 0.5 for x in shifts):
        raise PadError("shifts_ui must be four numbers each within half a UI, not %r" % (shifts,))
    p1, p2 = poles(capacitance_pf, inductance_nh, resistance_ohm)
    ui = 1000.0 / rate_gbps
    bits = [2 * b - 1 for b in pattern(order)]
    n = len(bits)
    period = n * ui
    rr = 10.0 ** (-deemphasis_db / 20.0)
    a, c = (1.0 + rr) / 2.0, (1.0 - rr) / 2.0
    level = [a * bits[i] - c * bits[i - 1] for i in range(n)]
    step = [level[i] - level[i - 1] for i in range(n)]
    t = [(i + shifts[i % 4]) * ui for i in range(n)]

    # the transient left by every step, summed over all its repeats, just after boundary m: the closed form
    k1 = p2 / ((p1 - p2) * (1.0 - cmath.exp(p1 * period)))
    k2 = -p1 / ((p1 - p2) * (1.0 - cmath.exp(p2 * period)))

    def closed_form(m):
        tau = [(t[m] - t[k]) if k <= m else (t[m] - t[k] + period) for k in range(n)]
        return (k1 * sum(step[k] * cmath.exp(p1 * tau[k]) for k in range(n)),
                k2 * sum(step[k] * cmath.exp(p2 * tau[k]) for k in range(n)))

    s1, s2 = closed_form(0)
    j1, j2 = jumps(p1, p2)
    # checked at the end of the period, and at the first step after each eighth, three eighths, ... of it (just after a
    # step the transient is fresh, so a wrong recursion cannot hide under a long settled run)
    checks = {n: closed_form(0)}
    for q in range(4):
        m = next((i for i in range((2 * q + 1) * n // 8, n) if step[i] != 0), None)
        if m:
            checks[m] = closed_form(m)

    crossings = []
    for m in range(n):
        span = (t[m + 1] if m + 1 < n else t[0] + period) - t[m]
        crossings.extend(t[m] + u for u in piece_crossings(level[m], s1, s2, p1, p2, span))
        nxt = (m + 1) % n
        s1 = s1 * cmath.exp(p1 * span) + step[nxt] * j1
        s2 = s2 * cmath.exp(p2 * span) + step[nxt] * j2
        want = checks.get(m + 1)
        if want is not None and (abs(s1 - want[0]) > 1e-9 * (1.0 + abs(want[0])) or abs(s2 - want[1]) > 1e-9 * (1.0 + abs(want[1]))):
            raise PadError("the recursion does not return to the closed form at boundary %d of %d (%r against %r)"
                           % ((m + 1) % n, n, (s1, s2), want))
    if len(crossings) < 2:
        raise PadError("the output crossed the threshold %d times in one period" % len(crossings))
    phase = sorted(x % ui for x in crossings)
    gaps = [b - a for a, b in zip(phase[:-1], phase[1:])] + [phase[0] + ui - phase[-1]]
    return max(gaps) / ui, len(crossings), tuple(crossings)


def crossing_times_ps(rate_gbps, deemphasis_db, capacitance_pf, inductance_nh, resistance_ohm, order=7, shifts_ui=(0.0, 0.0, 0.0, 0.0)):
    """The crossings over one period, in ps from the nominal boundary before bit 0 (for tests to check)."""
    return _width(rate_gbps, deemphasis_db, capacitance_pf, inductance_nh, resistance_ohm, order, tuple(shifts_ui))[2]


def eye_width_ui(rate_gbps, deemphasis_db, capacitance_pf, inductance_nh, resistance_ohm, order=7, shifts_ui=(0.0, 0.0, 0.0, 0.0)):
    """The ideal source's eye width through the network, in UI (the measure above)."""
    return _width(rate_gbps, deemphasis_db, capacitance_pf, inductance_nh, resistance_ohm, order, tuple(shifts_ui))[0]


def crossing_count(rate_gbps, deemphasis_db, capacitance_pf, inductance_nh, resistance_ohm, order=7, shifts_ui=(0.0, 0.0, 0.0, 0.0)):
    return _width(rate_gbps, deemphasis_db, capacitance_pf, inductance_nh, resistance_ohm, order, tuple(shifts_ui))[1]


def pad_loss_ui(rate_gbps, deemphasis_db, capacitance_pf, inductance_nh, resistance_ohm, order=7, shifts_ui=(0.0, 0.0, 0.0, 0.0)):
    """1 less eye_width_ui: what the pad network alone takes from an ideal source, in UI."""
    return 1.0 - eye_width_ui(rate_gbps, deemphasis_db, capacitance_pf, inductance_nh, resistance_ohm, order, shifts_ui)
