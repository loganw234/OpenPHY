"""How far SG13G2's pinned tables could be wrong with gate A still passing, by arithmetic: the README's figures under
"What check 6 cannot see" are made by this script.

    python -I env/run -- python3 -I -B tools/profile/gate/tests/room.py

It runs no simulator. It reads the pinned Liberty files (through the gate's own reader, libref.py, and gridpoint.py's
entries and neighbour self-check), the kept run controls/pass_tool.txt (its SPICE figure at each counted grid point),
authority.json (the self-check's margin, the least count) and spec/targets.json (the line). A table that is changed
here (scaled, its two delay tables exchanged, or one slew column scaled) is changed in memory only; the SPICE figures do
not move with it (believed, not measured: the entry's slew and load and the transition tables set the deck; a delay
table's value enters it only through the deck's time step and stop time, and which entries are reached is the kept run's). What "the gate passes" means
here is check 6 for a kit held at the grid points, which is what can see a wrong table: every counted entry within the
line, at least the least count counted at each corner, and the neighbour self-check (smallest difference more than the
margin times the line). The gate's other checks compare the tool with the same file and pass whatever the file says.

An entry whose slew and load are not among the kept run's points (a changed table whose axes moved) would need a new
simulation: it is named and not guessed.
"""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GATE = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(GATE)))
for p in (ROOT, GATE):
    if p not in sys.path:
        sys.path.insert(0, p)
sys.dont_write_bytecode = True
import gridpoint  # noqa: E402
import libref  # noqa: E402

KIT = "ihp-sg13g2"
CORNERS = ("slow", "typical", "fast")
PAIRS = (("slow", "typical"), ("typical", "slow"), ("typical", "fast"), ("fast", "typical"))


def read_json(*parts):
    with open(os.path.join(*parts), encoding="utf-8") as f:
        return json.load(f)


AUTH = read_json(GATE, "authority.json")
K = AUTH["kits"][KIT]
INV = K["reference_inverter"]
LINE = read_json(ROOT, "spec", "targets.json")["pass_lines"]["A"]["spice_within_percent"]
MARGIN = AUTH["grid_points"]["self_check_margin"]["value"]
LEAST = AUTH["grid_points"]["at_least_counted"]["value"]
PDK = os.environ.get("PDK_ROOT", "/foss/pdks")
BASE = {c: libref.Lib(os.path.join(PDK, KIT, K["corners"][c]["file"])) for c in CORNERS}


def kept_spice():
    """{(corner, arc, slew_ps, load_ff): SPICE ps or None (not counted)} from the kept run."""
    out = {}
    with open(os.path.join(GATE, "controls", "pass_tool.txt"), encoding="utf-8") as f:
        for line in f:
            m = re.match(r"^report  6   %s (slow|typical|fast) grid (cell_rise|cell_fall) \(.*?\): (.*)$" % re.escape(KIT), line.rstrip("\n"))
            if not m:
                continue
            arc = "rise" if m.group(2) == "cell_rise" else "fall"
            for e in re.finditer(r"slew ([\d.]+) ps, load ([\d.]+) fF: table ([\d.]+) ps, (?:SPICE ([\d.]+) ps|NOT COUNTED)", m.group(3)):
                out[(m.group(1), arc, round(float(e.group(1)), 3), round(float(e.group(2)), 3))] = float(e.group(4)) if e.group(4) else None
    return out


SPICE = kept_spice()


def table_key(table):
    return (INV["cell"], INV["output_pin"], INV["input_pin"], table)


def changed(corner, scale=1.0, swap=False, column=None):
    """A copy of the corner's Lib with its two delay tables changed in memory: each scaled, exchanged with the other, or
    only the slew column at column[0] (ps) scaled by column[1]."""
    base = BASE[corner]
    lib = libref.Lib.__new__(libref.Lib)
    lib.path, lib.lines, lib._tables = base.path, base.lines, {}
    tabs = {}
    for t in ("cell_rise", "cell_fall"):
        tname, v1, v2, i1, i2, rows = libref.table_at(base.lines, libref.find_table(base.lines, *table_key(t)))
        rows = [[x * scale for x in r] for r in rows]
        if column is not None:
            at, g = column[0] / 1000.0, column[1]
            if v1 == "input_net_transition":
                rows = [[x * g for x in r] if abs(i1[a] - at) < 1e-9 else r for a, r in enumerate(rows)]
            else:
                rows = [[x * g if abs(i2[b] - at) < 1e-9 else x for b, x in enumerate(r)] for r in rows]
        tabs[t] = (tname, v1, v2, i1, i2, rows)
    if swap:
        tabs = {"cell_rise": tabs["cell_fall"], "cell_fall": tabs["cell_rise"]}
    for t, v in tabs.items():
        lib._tables[table_key(t)] = v
    return lib


def verdict(libs):
    """(passes, {corner: (counted, worst percent, grid passes)}, smallest self-check difference, entries needing a new run)."""
    grid, unknown, ok = {}, [], True
    ents = {}
    for c in CORNERS:
        es = gridpoint.entries(libs[c], INV)
        ents[c] = es
        offs = []
        for e in es:
            key = (c, e["arc"], round(e["slew_ps"], 3), round(e["load_ff"], 3))
            if key not in SPICE:
                unknown.append(key)
                continue
            if SPICE[key] is not None:
                offs.append(100.0 * (SPICE[key] / e["table_ps"] - 1.0))
        worst = max(offs, key=abs) if offs else float("nan")
        good = len(offs) >= LEAST and all(abs(x) <= LINE for x in offs)
        grid[c] = (len(offs), worst, good)
        ok = ok and good
    small = None
    for here, there in PAIRS:
        for d in gridpoint.neighbour_tables(libs[here], libs[there], INV, ents[here]):
            if small is None or not math.isfinite(d) or abs(d) < abs(small):
                small = d
    self_ok = small is not None and math.isfinite(small) and abs(small) > MARGIN * LINE
    return ok and self_ok and not unknown, grid, small, self_ok, unknown


def edge(test, inside, outside, steps=60):
    """The boundary between a passing inside and a failing outside, by halving."""
    for _ in range(steps):
        mid = 0.5 * (inside + outside)
        if test(mid):
            inside = mid
        else:
            outside = mid
    return inside


def scale_range(corner, whole):
    def test(f):
        libs = dict(BASE, **{corner: changed(corner, scale=f)})
        v = verdict(libs)
        return v[0] if whole else v[1][corner][2]
    lo = edge(test, 1.0, 0.5)
    hi = edge(test, 1.0, 2.0)
    return lo, hi


def value_ranges():
    """The part of the ranges of at_least_counted and self_check_margin (authority.json grid_points) with which the kept run,
    with the tables as pinned, still passes: the least count against the counts of the kept run, the margin against the
    smallest self-check difference. The other three values change the decks and are not judged here."""
    global LEAST, MARGIN
    saved = LEAST, MARGIN
    try:
        counts = []
        for n in range(4, 9):
            LEAST = n
            counts.append((n, verdict(dict(BASE))[0]))
        LEAST = saved[0]
        margins = []
        for i in range(201):
            MARGIN = 1.0 + 0.01 * i
            margins.append((MARGIN, verdict(dict(BASE))[0]))
        small = verdict(dict(BASE))[2]
    finally:
        LEAST, MARGIN = saved
    return counts, margins, small


def main():
    print("gate A, room by arithmetic on %s: line %g percent, self-check margin %g, at least %d counted; the SPICE figures are "
          "controls/pass_tool.txt's (no simulation here)" % (KIT, LINE, MARGIN, LEAST))
    v = verdict(dict(BASE))
    print("as pinned: %s; smallest self-check difference %+.2f percent; %s" % (
        "PASSES" if v[0] else "FAILS", v[2], "; ".join("%s %d counted, worst %+.2f" % (c, v[1][c][0], v[1][c][1]) for c in CORNERS)))
    print("\nA corner's two delay tables scaled by f (the other corners as pinned): the range of f that passes")
    for c in CORNERS:
        g_lo, g_hi = scale_range(c, False)
        w_lo, w_hi = scale_range(c, True)
        print("  %-7s grid part alone %.4f to %.4f; the gate as a whole (with the self-check) %.4f to %.4f" % (c, g_lo, g_hi, w_lo, w_hi))
    print("\nA corner's cell_rise and cell_fall exchanged (the other corners as pinned)")
    for c in CORNERS:
        ok, grid, small, self_ok, unknown = verdict(dict(BASE, **{c: changed(c, swap=True)}))
        if unknown:
            print("  %-7s needs a new simulation at %s" % (c, unknown))
            continue
        print("  %-7s %s: grid %s at %s (%d counted, worst %+.2f percent); self-check smallest %+.2f percent (%s)" % (
            c, "PASSES" if ok else "FAILS", "passes" if grid[c][2] else "FAILS", c, grid[c][0], grid[c][1], small, "passes" if self_ok else "NO PASS"))
    counts, margins, small = value_ranges()
    print("\nThe part of each value's range with which the kept run, tables as pinned, still passes")
    print("  at_least_counted (4 to 8 taken): passes at %s; fails at %s" % (
        ", ".join(str(n) for n, ok in counts if ok) or "none", ", ".join(str(n) for n, ok in counts if not ok) or "none"))
    good = [m for m, ok in margins if ok]
    print("  self_check_margin (1.0 to 3.0 taken, steps of 0.01): passes from %s to %s; the smallest difference is %+.2f percent, "
          "the line %g, so it passes for any margin under %.4f" % (
              "%.2f" % min(good) if good else "none", "%.2f" % max(good) if good else "none", small, LINE, abs(small) / LINE))
    print("  tune_within_percent, rounds, sweep: they change the decks; not judged here (a new simulation is needed)")
    print("\nThe slow corner's unreached slew column (both delay tables, every load) scaled by g: where the gate passes")
    slow_es = gridpoint.entries(BASE["slow"], INV)
    gone = sorted(set(round(e["slew_ps"], 4) for e in slow_es if SPICE.get(("slow", e["arc"], round(e["slew_ps"], 3), round(e["load_ff"], 3))) is None))
    for s in gone:
        gs = [10 ** (-3.0 + 5.0 * i / 2000.0) for i in range(2001)]
        full = [verdict(dict(BASE, slow=changed("slow", column=(s, g)))) for g in gs]
        res = [x[0] for x in full]
        grid_fails = sum(1 for x in full if not x[1]["slow"][2])
        runs, start = [], None
        for g, r in zip(gs, res):
            if r and start is None:
                start = g
            if not r and start is not None:
                runs.append((start, prev))
                start = None
            prev = g
        if start is not None:
            runs.append((start, prev))
        print("  slew %.4g ps: passes for g in %s (scanned 0.001 to 100, 2001 points, log-spaced); of the %d that fail, the grid part "
              "fails at %d (the column holds no counted entry): the rest is the self-check alone" % (s, ", ".join("%.3g to %.3g" % r for r in runs), res.count(False), grid_fails))


if __name__ == "__main__":
    main()
