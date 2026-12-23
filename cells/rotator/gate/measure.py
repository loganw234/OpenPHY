"""Gate F4's measurements on waveforms: edges with hysteresis, runts, phase against the ideal source, spacing.

Every time here is in ps. The levels (lo, hi, the crossing level) and the shares that define a runt are the
gate's choices, read from authority.json by check.py and passed in; nothing here holds a line.
"""
import numpy as np


def edges(t, v, lo, hi, mid):
    """Complete swings with hysteresis, and excursions that entered the band and went back.

    Returns dict: rise, fall (arrays of times: the last crossing of mid inside each completed swing),
    partial (list of (time, side it left, depth as a share of hi - lo))."""
    mark = np.full(len(v), -1, dtype=np.int64)
    mark[v >= hi] = 1
    mark[v <= lo] = 0
    s_idx = np.nonzero(mark >= 0)[0]
    out = {"rise": np.array([]), "fall": np.array([]), "partial": []}
    if len(s_idx) < 2:
        return out
    s_val = mark[s_idx]
    # crossings of mid, as fractional times
    a, b = v[:-1] - mid, v[1:] - mid
    cx = np.nonzero((a < 0) & (b >= 0) | (a > 0) & (b <= 0))[0]
    cx_t = t[cx] + (mid - v[cx]) * (t[cx + 1] - t[cx]) / (v[cx + 1] - v[cx])
    change = np.nonzero(s_val[1:] != s_val[:-1])[0]          # settled sample k -> k+1 changes level
    rises, falls = [], []
    for k in change:
        j = s_idx[k + 1]                                       # first settled sample on the new side
        n = np.searchsorted(cx, j - 1, side="right") - 1       # last mid crossing before it
        tm = cx_t[n] if n >= 0 and cx[n] >= s_idx[k] else t[j]
        (rises if s_val[k + 1] == 1 else falls).append(tm)
    same = np.nonzero((s_val[1:] == s_val[:-1]) & (s_idx[1:] - s_idx[:-1] > 1))[0]
    partial = []
    for k in same:
        i0, i1 = s_idx[k], s_idx[k + 1]
        seg = v[i0 + 1:i1]
        if s_val[k] == 0:
            depth = (seg.max() - lo) / (hi - lo)
        else:
            depth = (hi - seg.min()) / (hi - lo)
        partial.append((float(t[i0 + 1]), int(s_val[k]), float(depth)))
    out["rise"], out["fall"], out["partial"] = np.array(rises), np.array(falls), partial
    return out


def widths(e):
    """(start, width, level) of every complete high and low time."""
    ev = sorted([(x, 1) for x in e["rise"]] + [(x, 0) for x in e["fall"]])
    return [(ta, tb - ta, la) for (ta, la), (tb, _) in zip(ev[:-1], ev[1:])]


def runts(e, period, share, t_from, t_to):
    """Pulses narrower than share x period, and partial excursions, inside [t_from, t_to)."""
    bad = []
    for ta, w, lv in widths(e):
        if t_from <= ta < t_to and w < share * period:
            bad.append("a %s pulse of %.1f ps at %.1f ps (narrower than %.2f of %.1f ps)" % ("high" if lv else "low", w, ta, share, period))
    for tp, side, depth in e["partial"]:
        if t_from <= tp < t_to:
            bad.append("a swing from %s that turned back inside the band at %.1f ps (reached %.2f of the band)" % ("low" if side == 0 else "high", tp, depth))
    return bad


def interval_faults(rises, period, max_shift, tol, t_from, t_to):
    """Rising edges whose distance from the one before is not period +- (max_shift + tol): a missing or an extra
    edge, or a jump larger than the code can make."""
    r = rises[(rises >= t_from) & (rises < t_to)]
    d = np.diff(r)
    bad = np.nonzero(np.abs(d - period) > max_shift + tol)[0]
    return [(float(r[i + 1]), float(d[i])) for i in bad]


def stops(rises, period, max_shift, tol, t_from, t_to):
    """An output that does not go on to the window's end, or starts late in it: the gap from the window's start to
    its first rising edge, or from its last rising edge to the window's end, longer than period + max_shift + tol
    (interval_faults sees only gaps between two edges inside the window). At the end a quarter period more is allowed:
    an edge still rising when the data ends (past mid, short of the high level) is not yet an edge. Returns messages."""
    lim = period + max_shift + tol
    r = rises[(rises >= t_from) & (rises < t_to)]
    if len(r) == 0:
        return ["no rising edge at all from %.1f to %.1f ps: it stopped, or never ran" % (t_from, t_to)] if t_to - t_from > lim else []
    out = []
    if r[0] - t_from > lim:
        out.append("its first rising edge comes %.1f ps after the window opens at %.1f ps (an edge is missing)" % (r[0] - t_from, t_from))
    if t_to - r[-1] > lim + period / 4.0:
        out.append("it stopped: its last rising edge is at %.1f ps, %.1f ps before the window's end at %.1f ps" % (r[-1], t_to - r[-1], t_to))
    return out


def edge_in(rises, t_from, t_to):
    """The rising edges in [t_from, t_to)."""
    return rises[(rises >= t_from) & (rises < t_to)]
