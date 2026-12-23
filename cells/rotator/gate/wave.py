"""Gate F4's reader of the simulator's waveforms, and the arithmetic on them. The lead's.

The deck the gate writes ends in a .control block that writes one binary raw file of the nodes the gate names
(deck.py). Nothing the parcel provides can write that file: the parcel's netlist is refused if it holds any card
that could (deck.py, accept_netlist). This module reads it and refuses by name a file that is not what the
gate's own deck asked for: a missing or repeated vector name, a wrong count of points, a time axis that runs
backwards.
"""
import io

import numpy as np


class WaveError(Exception):
    """A raw file that is not what the gate's deck asked for."""


def read_raw(path, want):
    """Read an ngspice binary raw file of a transient run. Returns (time_s, {name: array}) for the names in want.

    want: the vector names the gate's write command named, lower case, in that order (time is added first)."""
    with io.open(path, "rb") as f:
        data = f.read()
    marker = b"Binary:\n"
    at = data.find(marker)
    if at < 0:
        raise WaveError("%s: no 'Binary:' section; the gate's deck writes a binary raw file" % path)
    header = data[:at].decode("ascii", "replace").splitlines()
    if data.find(marker, at + 1) >= 0:
        raise WaveError("%s: two 'Binary:' sections; one run writes one plot" % path)
    fields, names, in_vars = {}, [], False
    for line in header:
        if in_vars:
            parts = line.split()
            if len(parts) >= 3 and parts[0].isdigit():
                names.append(parts[1].lower())
                continue
            in_vars = False
        if line.startswith("Variables:"):
            in_vars = True
            continue
        if ":" in line:
            key, val = line.split(":", 1)
            key = key.strip().lower()
            if key in fields and key in ("no. variables", "no. points", "flags", "plotname"):
                raise WaveError("%s: the header gives '%s' twice" % (path, key))
            fields[key] = val.strip()
    try:
        nvar = int(fields["no. variables"])
        npts = int(fields["no. points"])
    except (KeyError, ValueError):
        raise WaveError("%s: the header has no count of variables or points" % path)
    if "complex" in fields.get("flags", ""):
        raise WaveError("%s: a complex plot; the gate asked for a transient" % path)
    if len(names) != nvar:
        raise WaveError("%s: the header names %d vectors and says there are %d" % (path, len(names), nvar))
    if len(set(names)) != len(names):
        raise WaveError("%s: a vector name appears twice: %s" % (path, sorted(n for n in names if names.count(n) > 1)))
    expected = ["time"] + [w.lower() for w in want]
    if names != expected:
        raise WaveError("%s: the vectors are %s; the gate's deck asked for %s" % (path, names, expected))
    body = data[at + len(marker):]
    if len(body) != 8 * nvar * npts:
        raise WaveError("%s: %d bytes of data where %d points of %d vectors need %d" % (path, len(body), npts, nvar, 8 * nvar * npts))
    arr = np.frombuffer(body, dtype="<f8").reshape(npts, nvar)
    t = arr[:, 0].copy()
    if npts < 2 or np.any(np.diff(t) < 0):
        raise WaveError("%s: the time axis does not run forward" % path)
    return t, {n: arr[:, i + 1].copy() for i, n in enumerate(expected[1:])}


def crossings(t, v, level, rising=True):
    """Times at which v crosses level, going up (rising) or down, by linear interpolation between points."""
    a, b = v[:-1], v[1:]
    if rising:
        idx = np.nonzero((a < level) & (b >= level))[0]
    else:
        idx = np.nonzero((a > level) & (b <= level))[0]
    ta, tb, va, vb = t[idx], t[idx + 1], a[idx], b[idx]
    return ta + (level - va) * (tb - ta) / (vb - va)


def digitize(t, v, lo, hi):
    """The signal as a sequence of settled levels, with hysteresis.

    Returns (events, partial). events: list of (time, new_level) where the signal completed a swing from below lo
    to above hi (level 1) or from above hi to below lo (level 0); the time is the crossing of the middle
    (lo + hi)/2 inside that swing (the last one before the swing completed). partial: list of (time, level_it_left,
    depth) for each excursion that left one settled band (crossed lo going up from 0, or hi going down from 1)
    and came back to it without completing the swing: a runt that never reached the far band. depth is how far
    into the band it reached, as a share of hi - lo.
    """
    mid = 0.5 * (lo + hi)
    n = len(v)
    if n == 0:
        return [], []
    state = 1 if v[0] >= mid else 0
    events, partial = [], []
    excursion = None          # (start index, extreme value) while inside the band away from the settled side
    last_mid = None           # time of the last crossing of mid in the current excursion
    i = 1
    while i < n:
        x0, x1 = v[i - 1], v[i]
        if (x0 - mid) * (x1 - mid) < 0 or (x1 == mid and x0 != mid):
            last_mid = t[i - 1] + (mid - x0) * (t[i] - t[i - 1]) / (x1 - x0)
        if state == 0:
            if x1 >= hi:
                events.append((last_mid if last_mid is not None else t[i], 1))
                state, excursion, last_mid = 1, None, None
            elif x1 > lo:
                if excursion is None:
                    excursion = [i, x1]
                else:
                    excursion[1] = max(excursion[1], x1)
            elif excursion is not None:
                partial.append((t[excursion[0]], 0, (excursion[1] - lo) / (hi - lo)))
                excursion, last_mid = None, None
        else:
            if x1 <= lo:
                events.append((last_mid if last_mid is not None else t[i], 0))
                state, excursion, last_mid = 0, None, None
            elif x1 < hi:
                if excursion is None:
                    excursion = [i, x1]
                else:
                    excursion[1] = min(excursion[1], x1)
            elif excursion is not None:
                partial.append((t[excursion[0]], 1, (hi - excursion[1]) / (hi - lo)))
                excursion, last_mid = None, None
        i += 1
    return events, partial


def rising_times(events):
    return np.array([tt for tt, lv in events if lv == 1])


def pulse_widths(events):
    """(start time, width, level) of every complete high or low time between two events."""
    out = []
    for (ta, la), (tb, lb) in zip(events[:-1], events[1:]):
        out.append((ta, tb - ta, la))
    return out
