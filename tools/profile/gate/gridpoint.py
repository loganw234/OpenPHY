"""Check 6's grid-point comparison: the kit's SPICE against its Liberty table where the table states values.

For the reference inverter at one corner: the table cell (two slew entries by two load entries) that holds the
fixed point the gate's reader finds (libref.Lib.fixed_point_fo4), in cell_rise at (s_f, L) and in cell_fall at
(s_r, L): eight entries. For each entry, in SPICE (through sim/spice.py, the one runner, at the gate's own corner):

    ramp -> driver -> a -> cell under test -> y -> C_load
            |
            C_drv (tuned)

* the driver is another instance of the reference inverter; its input is a linear ramp whose time between the file's
  slew thresholds is the entry's transition times the file's slew derate (any choice: it sets only the driver's own
  input; it is the gate's, stated in the README);
* C_drv, an ideal capacitor on the driver's output, is tuned until the transition measured at the driven input `a`
  (between the file's own slew thresholds, divided by its slew derate: libref.thresholds) is the table's slew entry
  within TUNE_WITHIN percent; C_drv is never below zero, so an entry faster than the driver makes with nothing added
  is not reached, and is said so by name and not counted;
* C_load, an ideal capacitor of the entry's load, is on the output;
* the delay is from the file's input threshold at `a` to its output threshold at `y`, against the entry itself.

Every pair of a deck is independent of the others (its own ramp, driver, cell, capacitors), so one deck holds all
the candidates of one round. One thread (sim/chain.py's control block). It runs only inside the tool image.
"""
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
if ROOT not in sys.path:
    sys.path.append(ROOT)  # GA11 (WA10's finding 15): last, after Python's own directories, so a module planted at the tree's top is never taken for one of Python's

# The values that decide the tuning (the tolerance on the driven input's transition, the rounds allowed, the sweep of
# C_drv) are not here: they are the gate's own lines in authority.json (grid_points), read by check.grid_rules and
# handed to measure() as rules. measure() refuses to run without them.
ARCS = (("rise", "cell_rise", "rise_transition"), ("fall", "cell_fall", "fall_transition"))


def entries(lib, inv):
    """The eight entries: dicts with arc, table, slew_ps, load_ff, table_ps, and the fixed point they surround."""
    d, sr, sf, load_ff = lib.fixed_point_fo4(inv["cell"], inv["input_pin"], inv["output_pin"])
    out = []
    for arc, table, _tr in ARCS:
        s_in = sf if arc == "rise" else sr          # a rising output follows a falling input, of slew s_f
        for slew_ns, load_pf, value_ns in lib.grid_cell(inv["cell"], inv["output_pin"], inv["input_pin"], table, s_in / 1000.0, load_ff / 1000.0):
            out.append({"arc": arc, "table": table, "slew_ps": slew_ns * 1000.0, "load_ff": load_pf * 1000.0, "table_ps": value_ns * 1000.0,
                        "fixed_slew_ps": s_in, "fixed_load_ff": load_ff})
    return out


def first_guess(lib, inv, e):
    """C_drv to try first, in fF: the load at which the file's own transition table gives the entry's slew for an input of
    that slew, less the driven pin's capacitance; at least a tenth of the pin's capacitance. Only a place to start."""
    pin = lib.pin_capacitance_pf(inv["cell"], inv["input_pin"]) * 1000.0
    # the driven input falls for a rising output: the driver's output falls (fall_transition), and the other way round
    tr = "fall_transition" if e["arc"] == "rise" else "rise_transition"
    lo, hi = 0.0, 1.0e4
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        try:
            got = 1000.0 * lib.lookup_ns(inv["cell"], inv["output_pin"], inv["input_pin"], tr, e["slew_ps"] / 1000.0, mid / 1000.0)
        except ValueError:
            got = None
        if got is None:
            # outside the table: below its first load the slew is the first entry's or less, above its last it is more
            if mid < 1.0:
                lo = mid
            else:
                hi = mid
            continue
        if got < e["slew_ps"]:
            lo = mid
        else:
            hi = mid
    return max(0.5 * (lo + hi) - pin, 0.1 * pin)


def deck(kit, th, pairs):
    """The body of one deck. pairs: list of (entry, c_drv_ff). Returns (body text, list of measurement names needed)."""
    from sim import chain, kits
    lines = ["Vdd vdd 0 {vdd}", "Vss vss 0 0"]
    need = []
    t0 = 0.0
    longest = 0.0
    step = None
    for n, (e, cd) in enumerate(pairs):
        if e["arc"] == "rise":          # the driven input falls, so the driver's input rises
            ein, eout, lo_k, hi_k = "fall", "rise", "slew_lower_threshold_pct_fall", "slew_upper_threshold_pct_fall"
            in_th, out_th = th["input_threshold_pct_fall"], th["output_threshold_pct_rise"]
            a0, a1 = "0", "{vdd}"
        else:
            ein, eout, lo_k, hi_k = "rise", "fall", "slew_lower_threshold_pct_rise", "slew_upper_threshold_pct_rise"
            in_th, out_th = th["input_threshold_pct_rise"], th["output_threshold_pct_fall"]
            a0, a1 = "{vdd}", "0"
        span = (th[hi_k] - th[lo_k]) / 100.0
        full = e["slew_ps"] * th["slew_derate_from_library"] / span
        t0 = max(t0, 2.0 * full)
        longest = max(longest, full + 20.0 * (e["slew_ps"] + abs(e["table_ps"])))
        s = min(e["slew_ps"], abs(e["table_ps"]) or e["slew_ps"]) / 50.0
        step = s if step is None else min(step, s)
        pairs[n] = (e, cd, a0, a1, full, ein, eout, lo_k, hi_k, in_th, out_th)
    for n, (e, cd, a0, a1, full, ein, eout, lo_k, hi_k, in_th, out_th) in enumerate(pairs):
        lines.append("Vg%d g%d 0 pwl(0 %s %.6gp %s %.6gp %s)" % (n, n, a0, t0, a0, t0 + full, a1))
        lines.append(kits.inverter(kit, "p%d" % n, "g%d" % n, "a%d" % n, "vdd", "vss"))
        if cd > 0:
            lines.append("Cd%d a%d 0 %.6gf" % (n, n, cd))
        lines.append(kits.inverter(kit, "u%d" % n, "a%d" % n, "y%d" % n, "vdd", "vss"))
        lines.append("Cl%d y%d 0 %.6gf" % (n, n, e["load_ff"]))
        if ein == "fall":
            lines.append(".meas tran si%d trig v(a%d) val='%.6g*vdd' fall=1 targ v(a%d) val='%.6g*vdd' fall=1" % (n, n, th[hi_k] / 100.0, n, th[lo_k] / 100.0))
        else:
            lines.append(".meas tran si%d trig v(a%d) val='%.6g*vdd' rise=1 targ v(a%d) val='%.6g*vdd' rise=1" % (n, n, th[lo_k] / 100.0, n, th[hi_k] / 100.0))
        lines.append(".meas tran dg%d trig v(a%d) val='%.6g*vdd' %s=1 targ v(y%d) val='%.6g*vdd' %s=1" % (n, n, in_th / 100.0, ein, n, out_th / 100.0, eout))
        need += ["si%d" % n, "dg%d" % n]
    lines.insert(2, ".tran %.4gp %.6gp" % (step, t0 + longest))
    return "\n".join(lines + chain.CONTROL), need


def simulate(kit, corner, th, pairs, name, run):
    """[(measured transition at the driven input in the table's terms, ps; delay ps)] for each (entry, c_drv)."""
    body, need = deck(kit, th, list(pairs))
    r = run(kit, corner, body, name, cells=True, need=need)
    return [(r.measures["si%d" % n] * 1e12 / th["slew_derate_from_library"], r.measures["dg%d" % n] * 1e12) for n in range(len(pairs))]


def measure(kit, corner, lib, inv, name, run=None, rules=None):
    """The eight entries of one corner, each with: reached (bool), c_drv_ff, slew_in_ps (measured, in the table's terms),
    tune_pct (its distance from the entry, percent), spice_ps, off_pct (SPICE against the entry, percent), and decks."""
    if rules is None:
        raise ValueError("gridpoint.measure needs the gate's rules (authority.json grid_points)")
    tune_within, rounds, sweep = rules["tune_within_percent"], rules["rounds"], tuple(rules["sweep"])
    if run is None:
        from sim import spice
        run = spice.run
    th = lib.thresholds()
    es = entries(lib, inv)
    # every figure the tuning and the comparison divide by, or simulate with, is a finite number above 0 (the delay: other
    # than 0); a table that holds another is named here, not met later as a division by zero
    for e in es:
        for key, what, ok in (("slew_ps", "slew entry", lambda v: v > 0), ("load_ff", "load entry", lambda v: v > 0),
                              ("table_ps", "delay", lambda v: v != 0)):
            v = e[key]
            if not (isinstance(v, float) and math.isfinite(v) and ok(v)):
                raise ValueError("%s at slew %r ps, load %r fF: the table's %s is %r, not a finite figure %s" % (
                    e["table"], e["slew_ps"], e["load_ff"], what, v, "other than 0" if key == "table_ps" else "above 0"))
    guess = [first_guess(lib, inv, e) for e in es]
    owner = [i for i in range(len(es)) for _ in sweep]
    pairs = [(es[i], guess[i] * f) for i in range(len(es)) for f in sweep]
    got = simulate(kit, corner, th, pairs, "%s_sweep" % name, run)
    decks = 1
    tried = [[] for _ in es]           # per entry: (c_drv, slew_in, delay)
    for i, (_e, cd), res in zip(owner, pairs, got):
        tried[i].append((cd, res[0], res[1]))
    done = [None] * len(es)

    def settle(i):
        # a deck's figure that is not a number is never the one taken: an entry with none is not reached (its delay nan)
        t = sorted(x for x in tried[i] if math.isfinite(x[1]) and math.isfinite(x[2]))
        target = es[i]["slew_ps"]
        if not t:
            done[i] = {"reached": False, "c_drv_ff": tried[i][-1][0], "slew_in_ps": float("nan"), "spice_ps": float("nan"), "no_figure": True}
            return None
        best = min(t, key=lambda x: abs(x[1] / target - 1.0))
        if abs(best[1] / target - 1.0) * 100.0 <= tune_within:
            done[i] = {"reached": True, "c_drv_ff": best[0], "slew_in_ps": best[1], "spice_ps": best[2]}
            return None
        if t[0][0] == 0.0 and t[0][1] > target:
            done[i] = {"reached": False, "c_drv_ff": 0.0, "slew_in_ps": t[0][1], "spice_ps": t[0][2]}
            return None
        # the bracket: the largest c_drv whose slew is under the target and the next above it, interpolated in C
        below = [x for x in t if x[1] < target]
        above = [x for x in t if x[1] >= target]
        if not below and t[0][0] != 0.0:
            # every finite deck is slower than the entry and none of them is the deck with no load added (it gave no finite
            # figure): what the driver makes unloaded is not known, so the entry is not reached, for that cause
            done[i] = {"reached": False, "c_drv_ff": t[0][0], "slew_in_ps": t[0][1], "spice_ps": t[0][2], "no_load_missing": True}
            return None
        if not above:
            return below[-1][0] * 2.0 + 1.0
        lo, hi = below[-1], above[0]
        u = (target - lo[1]) / (hi[1] - lo[1])
        return lo[0] + u * (hi[0] - lo[0])

    nxt = [settle(i) for i in range(len(es))]
    for rnd in range(rounds):
        todo = [i for i in range(len(es)) if done[i] is None]
        if not todo:
            break
        pairs = [(es[i], nxt[i]) for i in todo]
        got = simulate(kit, corner, th, pairs, "%s_round%d" % (name, rnd + 1), run)
        decks += 1
        for i, res in zip(todo, got):
            tried[i].append((nxt[i], res[0], res[1]))
            nxt[i] = settle(i)
    out = []
    for i, e in enumerate(es):
        r = dict(e)
        if done[i] is None:
            best = min(tried[i], key=lambda x: abs(x[1] / e["slew_ps"] - 1.0))
            r.update(reached=False, c_drv_ff=best[0], slew_in_ps=best[1], spice_ps=best[2], unsettled=True)
        else:
            r.update(done[i])
            r.setdefault("unsettled", False)
        r["tune_pct"] = 100.0 * (r["slew_in_ps"] / e["slew_ps"] - 1.0)
        r["off_pct"] = 100.0 * (r["spice_ps"] - e["table_ps"]) / abs(e["table_ps"])
        r["decks"] = decks
        out.append(r)
    return out


def neighbour_tables(lib_here, lib_there, inv, es):
    """For each entry: 100 * (the neighbouring corner's same table at the entry's slew and load / this corner's entry - 1)."""
    out = []
    for e in es:
        v = 1000.0 * lib_there.lookup_ns(inv["cell"], inv["output_pin"], inv["input_pin"], e["table"], e["slew_ps"] / 1000.0, e["load_ff"] / 1000.0)
        out.append(100.0 * (v / e["table_ps"] - 1.0))
    return out

