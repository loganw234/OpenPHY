"""Parcel X's own structures, which gate X does not draw: each extractor's figure beside a reference of the
parcel's own. Runs in the tool image (gdstk, Magic, KLayout-PEX, FasterCap):

    python3 -I -B calib/compare.py <work directory>

It prints one line per figure and writes <work directory>/compare.json; the work directory must be new or empty (it
is refused otherwise, so that no file of an earlier run stands where Magic or FasterCap would read it). Every
extraction goes through calib/flow.py `extract`, the command the gate calls; the references are computed here from
the kits' own files (ITF, LEF, Magic file), but for what is said below to be assumed (a corner's 0.56 squares,
sky130A's er 3.9), and are this parcel's, not the gate's (calib/gate/ is not read).

The structures (every length in microns; L = 200 for the capacitance structures):
  trio_<s>     a minimum-width Metal1 wire v between two like neighbours l and r at spacing s, each side; s from the
               minimum spacing up, doubling, six spacings; and lone, the wire alone. What Magic's fringe-shielding
               model does to a wire between two neighbours: C(v, substrate) beside the field solve's.
  duo_0        the wire v with one neighbour l at the minimum spacing (the shape of a coupled pair).
  m2_over_m1   a minimum-width Metal2 wire w over a 20 um wide Metal1 plane p, the plane 5 um longer at each end.
  m1_under_m2  a minimum-width Metal1 wire w under a 20 um wide Metal2 plane p.
  m1_under_m3  the same under a Metal3 plane (a layer pair the gate holds nothing on).
  r_straight, r_jog, r_via (SG13G2 only; Magic only: KLayout-PEX's 2.5D engine writes no resistor) a 0.5 um Metal1
               wire 100 um long; the same with a right-angle jog at its middle (two legs of 50 um); a Metal1 wire,
               one Via1, a Metal2 wire.
The references:
  SG13G2: FasterCap 6.4.0 in two dimensions on the kit's ITF (libs.tech/parasitics/itf/sg13g2_typ.itf), read here:
          the stack's bottom is the substrate's surface, taken as the bottom of the dielectric that holds the
          diffusion conductor (fox); each conductor sits at the bottom of the dielectric listed just above it in the
          file, inside it (the reading that gives the plate the gap 0.96 - 0.42 um); two mesh refinements, the finer
          one given, the two set side by side. Ends are left out (a 2D solve), so a 3D extractor that counts the
          wire's two ends is above it by those ends.
          Resistance: RPSQ x squares and Via1's RPV, read from the ITF by itf_resistance() (today Metal1 0.110,
          Metal2 0.088 ohm/sq, Via1 9 ohm), and, beside it, the technology LEF's, read by lef_figures() (Metal1
          0.135, Metal2 0.103; Via1 20 ohm): the kit's two files disagree, and both are given. A right-angle corner
          counted as 0.56 squares (the usual figure for a bend of equal widths; typed here, from no file).
  sky130A: the kit's files give no permittivity (gate X says the same), so the solve is under an assumption made
          here: one dielectric of er 3.9 everywhere, at the heights the kit's Magic file gives. Its figures say only
          what such a stack gives; a ratio to them is not a check.
Magic's fringe shielding (SG13G2): the lone wire, duo_0 and the trios extracted again with copies of the kit's
extraction file, one kind of figure times 2 at a time (SHIELD lines), then two copies with kinds moved together
(JOINT: the copy's figure beside the sum of the one-kind changes); PARTS splits C(v, substrate) into what moves with
the perimeter figure, with the area figure, and the rest; SCALE gives the share of an edge's fringe kept against the
spacing, and sets the fringe part with the area figure times 2 beside the fringe part at twice the spacing.

Output lines: ROW (a figure, the reference, each extractor), CHECK (the solve against a hand figure), SHIELD,
JOINT, PARTS, SCALE, NOTE (an extraction that failed), APART (a ROW whose two extractors are more than 10 % apart)
and SUMMARY (the count of ROWs both extractors give and of those apart; the most the two meshes are apart);
compare.json holds every row, with each solve's coarser mesh beside it.
"""
import io
import json
import math
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FLOW = os.path.join(HERE, "flow.py")
sys.path.insert(0, HERE)
import flow  # noqa: E402  (calib/flow.py: its reading of the kits' Magic files)

EPS0 = 8.8541878128e-12
L = 200.0
MESHES = (0.003, 0.001)
HALFWIDTH = 40.0

KITS = {
    "ihp-sg13g2": {
        # (layer, purpose): (the GDS layer and datatype, the line that must stand in the kit's Magic GDS-input rules)
        "layers": {("m1", "drawing"): (8, 0, "calma MET1 8 0"), ("m1", "text"): (8, 25, "calma MET1TXT 8 25"),
                   ("m1", "pin"): (8, 2, "calma MET1PIN 8 2"), ("m2", "drawing"): (10, 0, "calma MET2 10 0"),
                   ("m2", "text"): (10, 25, "calma MET2TXT 10 25"), ("m2", "pin"): (10, 2, "calma MET2PIN 10 2"),
                   ("m3", "drawing"): (30, 0, "calma MET3 30 0"), ("m3", "text"): (30, 25, "calma MET3TXT 30 25"),
                   ("v1", "drawing"): (19, 0, "calma VIA1 19 0")},
        "w": {"m1": 0.16, "m2": 0.20, "m3": 0.20}, "s": {"m1": 0.18}, "via": 0.19,
        "itf": "ihp-sg13g2/libs.tech/parasitics/itf/sg13g2_typ.itf",
        "lef": "ihp-sg13g2/libs.ref/sg13g2_stdcell/lef/sg13g2_tech.lef",
        "itf_names": {"m1": "Metal1", "m2": "Metal2", "m3": "Metal3"},
    },
    "sky130A": {
        "layers": {("m1", "drawing"): (68, 20, "calma MET1 68 20"), ("m1", "text"): (68, 5, "calma MET1TXT 68 5"),
                   ("m2", "drawing"): (69, 20, "calma MET2 69 20"), ("m2", "text"): (69, 5, "calma MET2TXT 69 5"),
                   ("m3", "drawing"): (70, 20, "calma MET3 70 20"), ("m3", "text"): (70, 5, "calma MET3TXT 70 5")},
        "w": {"m1": 0.14, "m2": 0.14, "m3": 0.30}, "s": {"m1": 0.14},
        "magic_heights": {"m1": "allm1", "m2": "allm2", "m3": "allm3"},
        "assumed_er": 3.9,
    },
}


class CompareFault(Exception):
    pass


def say(text):
    sys.stdout.write(text + "\n")
    sys.stdout.flush()


# ------------------------------------------------------------------ the kits' files, read here

def check_layers(kit):
    text = ""
    for _, path in flow.magic_files(kit):
        with io.open(path, encoding="utf-8", errors="replace") as f:
            text += f.read()
    lines = {" ".join(l.split()) for l in text.split("\n")}
    for key, (_, _, need) in sorted(KITS[kit]["layers"].items()):
        if need not in lines:
            raise CompareFault("%s: the kit's Magic files hold no line '%s'" % (kit, need))
    say("%s: the GDS layers used here, each found in the kit's Magic files: %s" % (kit, "; ".join(
        "%s %s %d/%d" % (k[0], k[1], v[0], v[1]) for k, v in sorted(KITS[kit]["layers"].items()))))


def itf_stack(kit):
    """The SG13G2 stack from the ITF, by the reading in the docstring: (interfaces, {conductor: (y0, y1)}, ground er)."""
    path = os.path.join(flow.pdk_root(), KITS[kit]["itf"])
    rows = []
    with io.open(path, encoding="utf-8") as f:
        for line in f:
            m = re.match(r"\s*(DIELECTRIC|CONDUCTOR)\s+(\S+)\s*\{([^}]*)\}", line)
            if m:
                kv = dict(re.findall(r"(\w+)=(\S+)", m.group(3)))
                rows.append((m.group(1), m.group(2), float(kv["THICKNESS"]), float(kv["ER"]) if "ER" in kv else None, kv))
    rows.reverse()                                       # from the bottom up
    diff = [i for i, r in enumerate(rows) if r[0] == "CONDUCTOR" and r[4].get("LAYER_TYPE") == "DIFFUSION"]
    if len(diff) != 1:
        raise CompareFault("%s: not one diffusion conductor" % path)
    start = diff[0] + 1                                  # the dielectric that holds the diffusion: its bottom is y = 0
    y, layers, conductors, pending = 0.0, [], {}, []
    for kind, name, t, er, kv in rows[start:]:
        if kind == "CONDUCTOR":
            pending.append((name, t))
            continue
        for cname, ct in pending:
            conductors[cname] = (y, y + ct, er)        # its bottom, its top, the permittivity it sits in
        pending = []
        layers.append((y, y + t, er, name))
        y += t
    interfaces = []
    for (a0, a1, era, _), (b0, b1, erb, _) in zip(layers, layers[1:]):
        if era != erb:
            interfaces.append({"y": a1, "below": era, "above": erb})
    say("%s stack from %s (y from the bottom of %s): %s; conductors %s" % (
        kit, os.path.basename(path), layers[0][3], ", ".join("%s %.3f-%.3f er %g" % (n, a, b, e) for a, b, e, n in layers),
        ", ".join("%s %.3f-%.3f in er %g" % (n, a, b, e) for n, (a, b, e) in sorted(conductors.items()))))
    return interfaces, conductors, layers[0][2], rows


def magic_heights(kit):
    """sky130A: the height and thickness of each metal, from the kit's Magic file's extract section ('height')."""
    out = {}
    for _, path in flow.magic_files(kit):
        with io.open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                w = line.split()
                if len(w) == 4 and w[0] == "height" and w[1] not in out:
                    out[w[1]] = (float(w[2]), float(w[2]) + float(w[3]))
    return out


def itf_resistance(kit):
    """SG13G2's ITF: RPSQ of each CONDUCTOR and RPV of each VIA that gives one, {name: ohm/sq or ohm}."""
    path = os.path.join(flow.pdk_root(), KITS[kit]["itf"])
    out = {}
    with io.open(path, encoding="utf-8") as f:
        for line in f:
            m = re.match(r"\s*(CONDUCTOR|VIA)\s+(\S+)\s*\{([^}]*)\}", line)
            if m:
                kv = dict(re.findall(r"(\w+)=(\S+)", m.group(3)))
                key = "RPSQ" if m.group(1) == "CONDUCTOR" else "RPV"
                if key in kv:
                    out[m.group(2)] = float(kv[key])
    return out


def r_reference(info, figs):
    """A resistance structure's hand figure: its Metal1 and Metal2 squares times each metal's figure, and its vias
    times Via1's (figs from itf_resistance() or lef_figures())."""
    return (info.get("squares_m1", 0) * figs["Metal1"] + info.get("squares_m2", 0) * figs["Metal2"]
            + info.get("vias", 0) * figs["Via1"])


def lef_figures(kit):
    """SG13G2's technology LEF: RESISTANCE RPERSQ of each metal and RESISTANCE of each cut layer."""
    path = os.path.join(flow.pdk_root(), KITS[kit]["lef"])
    out, layer = {}, None
    with io.open(path, encoding="utf-8") as f:
        for line in f:
            w = line.replace(";", " ").split()
            if len(w) >= 2 and w[0] == "LAYER":
                layer = w[1]
            elif len(w) >= 3 and w[0] == "RESISTANCE" and w[1] == "RPERSQ":
                out[layer] = float(w[2])
            elif len(w) >= 2 and w[0] == "RESISTANCE" and layer and layer.startswith("Via"):
                out[layer] = float(w[1])
    return out


# ------------------------------------------------------------------ the parcel's own field solve (FasterCap, 2D)

def _box(name, x0, y0, x1, y1):
    p = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    return ["S %s %.7f %.7f %.7f %.7f" % (name, p[k][0], p[k][1], p[(k + 1) % 4][0], p[(k + 1) % 4][1]) for k in range(4)]


def fastercap(boxes, interfaces, ground_er, work, mesh):
    """boxes: [(name, x0, y0, x1, y1, er around it)]. Returns {(a, b): F/m} (a != b positive), ground named '0'."""
    os.makedirs(work, exist_ok=True)
    lines = ["* 2D cross-section, parcel X's own solve (FasterCap reads a file as 2D only when the title says 2D)"]
    body = []
    for i, (name, x0, y0, x1, y1, er) in enumerate(boxes):
        fn = "c%d.txt" % i
        lines.append("C %s %.6g 0 0" % (fn, er))
        body += ["File " + fn] + _box(name, x0, y0, x1, y1) + ["End"]
    lines.append("C ground.txt %.6g 0 0" % ground_er)
    body += ["File ground.txt"] + _box("0", -HALFWIDTH, -1.0, HALFWIDTH, 0.0) + ["End"]
    for j, itf in enumerate(interfaces):
        fn = "d%d.txt" % j
        lines.append("D %s %.6g %.6g 0 0 0 %.6f" % (fn, itf["above"], itf["below"], itf["y"] + 1.0))
        body += ["File " + fn, "S d%d %.7f %.7f %.7f %.7f" % (j, -HALFWIDTH, itf["y"], HALFWIDTH, itf["y"]), "End"]
    lines.append("End")
    with io.open(os.path.join(work, "cross.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines + body) + "\n")
    rep = os.path.join(work, "report.json")
    if os.path.exists(rep):
        os.remove(rep)
    args = [shutil.which("FasterCap"), "cross.txt", "-b", "-m%g" % mesh, "-t1e-6", "--report=report.json"]
    p = subprocess.run(args, cwd=work, env=dict(os.environ, OMP_NUM_THREADS="1"), stdin=subprocess.DEVNULL,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=1800)
    with io.open(os.path.join(work, "fastercap.log"), "w", encoding="utf-8", newline="\n") as f:
        f.write(" ".join(args) + "\n" + p.stdout.decode("utf-8", "replace"))
    if p.returncode != 0 or not os.path.isfile(rep):
        raise CompareFault("FasterCap did not finish in %s" % work)
    with io.open(rep, encoding="utf-8") as f:
        last = json.load(f)["iterations"][-1]["matrix"]
    rows, cols, real = last["row_conductors"], last["column_conductors"], last["real"]
    plain = lambda n: n.split("_", 1)[1] if n.startswith("g") and "_" in n else n
    return {(plain(r), plain(c)): (real[i][j] if plain(r) == plain(c) else -real[i][j])
            for i, r in enumerate(rows) for j, c in enumerate(cols)}


def solve(boxes, interfaces, ground_er, work):
    """Two refinements; returns (the finer one's matrix, the coarser one's)."""
    out = [fastercap(boxes, interfaces, ground_er, os.path.join(work, "m%g" % m), m) for m in MESHES]
    return out[1], out[0]


# ------------------------------------------------------------------ the structures

def structures(kit):
    """{cell: (rects [(layer, purpose, x0, y0, x1, y1)], labels [(layer, purpose, text, x, y)], cross-section or None)}.
    A cross-section is [(name, layer, x0, x1)] across the length, for the solve."""
    k = KITS[kit]
    w1, s1, w2, w3 = k["w"]["m1"], k["s"]["m1"], k["w"]["m2"], k["w"]["m3"]
    out = {}
    for i in range(6):
        s = s1 * 2 ** i
        name = "trio_%d" % i
        xs = {"l": -w1 / 2 - s - w1, "v": -w1 / 2, "r": w1 / 2 + s}
        rects = [("m1", "drawing", 0.0, xs[n], L, xs[n] + w1) for n in "lvr"]
        labels = [("m1", "text", n, L / 2, xs[n] + w1 / 2) for n in "lvr"]
        out[name] = (rects, labels, [(n, "m1", xs[n], xs[n] + w1) for n in "lvr"], {"spacing_um": s})
    out["lone"] = ([("m1", "drawing", 0.0, -w1 / 2, L, w1 / 2)], [("m1", "text", "v", L / 2, 0.0)],
                   [("v", "m1", -w1 / 2, w1 / 2)], {})
    xs = {"l": -w1 / 2 - s1 - w1, "v": -w1 / 2}
    out["duo_0"] = ([("m1", "drawing", 0.0, xs[n], L, xs[n] + w1) for n in "lv"],
                    [("m1", "text", n, L / 2, xs[n] + w1 / 2) for n in "lv"],
                    [(n, "m1", xs[n], xs[n] + w1) for n in "lv"], {"spacing_um": s1})
    for name, lw, lp in (("m2_over_m1", "m2", "m1"), ("m1_under_m2", "m1", "m2"), ("m1_under_m3", "m1", "m3")):
        ww = k["w"][lw]
        out[name] = ([(lw, "drawing", 0.0, -ww / 2, L, ww / 2), (lp, "drawing", -5.0, -10.0, L + 5.0, 10.0)],
                     [(lw, "text", "w", L / 2, 0.0), (lp, "text", "p", -2.5, 5.0)],
                     [("w", lw, -ww / 2, ww / 2), ("p", lp, -10.0, 10.0)], {})
    if kit == "ihp-sg13g2":
        wr, pin = 0.5, 0.5
        out["r_straight"] = ([("m1", "drawing", 0.0, 0.0, 100.0, wr), ("m1", "pin", 0.0, 0.0, pin, wr), ("m1", "pin", 100.0 - pin, 0.0, 100.0, wr)],
                             [("m1", "pin", "a", pin / 2, wr / 2), ("m1", "pin", "b", 100.0 - pin / 2, wr / 2)], None, {"squares_m1": 100.0 / wr})
        out["r_jog"] = ([("m1", "drawing", 0.0, 0.0, 50.0, wr), ("m1", "drawing", 50.0 - wr, 0.0, 50.0, 50.0),
                         ("m1", "pin", 0.0, 0.0, pin, wr), ("m1", "pin", 50.0 - wr, 50.0 - pin, 50.0, 50.0)],
                        [("m1", "pin", "a", pin / 2, wr / 2), ("m1", "pin", "b", 50.0 - wr / 2, 50.0 - pin / 2)], None,
                        {"squares_m1": 2 * (50.0 - wr) / wr + 0.56})
        v = k["via"]
        out["r_via"] = ([("m1", "drawing", 0.0, 0.0, 20.0, wr), ("m2", "drawing", 20.0 - wr, 0.0, 40.0, wr),
                         ("v1", "drawing", 20.0 - wr / 2 - v / 2, wr / 2 - v / 2, 20.0 - wr / 2 + v / 2, wr / 2 + v / 2),
                         ("m1", "pin", 0.0, 0.0, pin, wr), ("m2", "pin", 40.0 - pin, 0.0, 40.0, wr)],
                        [("m1", "pin", "a", pin / 2, wr / 2), ("m2", "pin", "b", 40.0 - pin / 2, wr / 2)], None,
                        {"squares_m1": (20.0 - wr / 2) / wr, "squares_m2": (40.0 - (20.0 - wr / 2)) / wr, "vias": 1})
    return out


def write_gds(kit, structs, path):
    import gdstk
    lib = gdstk.Library(name="px_compare", unit=1e-6, precision=1e-9)
    lay = KITS[kit]["layers"]
    for name, (rects, labels, _, _) in sorted(structs.items()):
        cell = lib.new_cell(name)
        for (l, p, x0, y0, x1, y1) in rects:
            ln, dt, _ = lay[(l, p)]
            cell.add(gdstk.rectangle((x0, y0), (x1, y1), layer=ln, datatype=dt))
        for (l, p, text, x, y) in labels:
            ln, dt, _ = lay[(l, p)]
            cell.add(gdstk.Label(text, (x, y), layer=ln, texttype=dt))
    lib.write_gds(path)


# ------------------------------------------------------------------ the netlists the flow returns

SUFFIX = {"": 1.0, "a": 1e-18, "f": 1e-15, "p": 1e-12, "n": 1e-9, "u": 1e-6, "m": 1e-3, "k": 1e3, "meg": 1e6, "g": 1e9, "t": 1e12}


def value(tok):
    m = re.match(r"^([-+]?[0-9.]+(?:e[-+]?[0-9]+)?)(meg|[afpnumkgt])?$", tok, re.I)
    if not m:
        raise CompareFault("not a number: %s" % tok)
    return float(m.group(1)) * SUFFIX[(m.group(2) or "").lower()]


def read_net(path):
    caps, res = {}, []
    with io.open(path, encoding="utf-8") as f:
        for line in f:
            t = line.split()
            if not t or t[0].startswith("*") or t[0].startswith("."):
                continue
            a, b, v = t[1].lower(), t[2].lower(), value(t[3])
            if t[0][0] in "Cc":
                k = tuple(sorted((a, b)))
                caps[k] = caps.get(k, 0.0) + v
            elif t[0][0] in "Rr":
                res.append((a, b, v))
    return caps, res


def cap(caps, a, b):
    return caps.get(tuple(sorted((a, b))), 0.0)


def total(caps, a):
    return sum(v for k, v in caps.items() if a in k and k[0] != k[1])


def effective_r(res, a, b):
    """Nodal analysis: 1 A into a, b held at 0. Plain Gaussian elimination (small networks)."""
    nodes = sorted({n for x, y, _ in res for n in (x, y)} - {b})
    if a not in nodes:
        return None
    ix = {n: i for i, n in enumerate(nodes)}
    n = len(nodes)
    g = [[0.0] * n for _ in range(n)]
    for x, y, r in res:
        c = 1.0 / r
        for p, q in ((x, y), (y, x)):
            if p in ix:
                g[ix[p]][ix[p]] += c
                if q in ix:
                    g[ix[p]][ix[q]] -= c
    rhs = [0.0] * n
    rhs[ix[a]] = 1.0
    for col in range(n):
        piv = max(range(col, n), key=lambda r_: abs(g[r_][col]))
        if abs(g[piv][col]) < 1e-30:
            return None
        g[col], g[piv] = g[piv], g[col]
        rhs[col], rhs[piv] = rhs[piv], rhs[col]
        for r_ in range(col + 1, n):
            f = g[r_][col] / g[col][col]
            if f:
                for c_ in range(col, n):
                    g[r_][c_] -= f * g[col][c_]
                rhs[r_] -= f * rhs[col]
    v = [0.0] * n
    for r_ in range(n - 1, -1, -1):
        v[r_] = (rhs[r_] - sum(g[r_][c_] * v[c_] for c_ in range(r_ + 1, n))) / g[r_][r_]
    return v[ix[a]]


def extract(ext, kit, gds, cell, work, replace=None):
    d = os.path.join(work, "%s__%s__%s%s" % (ext, kit, cell, "__" + replace[0] if replace else ""))
    os.makedirs(d)                      # new: an extraction never runs where an earlier one left its files
    args = [sys.executable, "-I", "-B", FLOW, "extract", ext, kit, gds, cell, "out.spice"]
    if replace:
        args.append(replace[1])
    p = subprocess.run(args, cwd=d, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=1200)
    with io.open(os.path.join(d, "process.log"), "w", encoding="utf-8", newline="\n") as f:
        f.write(p.stdout.decode("utf-8", "replace"))
    if p.returncode != 0:
        raise CompareFault("flow.py extract %s %s %s exited %d (log %s)" % (ext, kit, cell, p.returncode, d))
    return read_net(os.path.join(d, "out.spice"))


# ------------------------------------------------------------------ Magic's fringe shielding: the file's figures moved one kind at a time

NUMBER_TOKEN = re.compile(r"^[-+]?[0-9.]+(?:e[-+]?[0-9]+)?$", re.I)


def scale_line(line, factors):
    """A line that starts with a word of `factors` ({word: factor}): its first field that is a plain number, as a
    whole field (found by its place in the line, not by its text, so a layer name holding the same digits is never
    touched), times that word's factor. Returns (the line, 1 if changed else 0)."""
    fields = list(re.finditer(r"\S+", line))
    if not fields or fields[0].group() not in factors:
        return line, 0
    for m in fields[1:]:
        if NUMBER_TOKEN.match(m.group()):
            return line[:m.start()] + repr(float(m.group()) * factors[fields[0].group()]) + line[m.end():], 1
    return line, 0


def scaled_copy(kit, factors, work):
    """A copy of each Magic extraction file of the kit with every line that starts with a word of `factors` changed
    by scale_line(); returns (tag, replace.json path)."""
    tag = "+".join("%s_x%g" % (w, f) for w, f in sorted(factors.items()))
    d = os.path.join(work, "copies", kit, tag)
    os.makedirs(d)
    repl, n = {}, 0
    for src in flow.extraction_files("magic", kit):
        out = []
        with io.open(src, encoding="utf-8", errors="surrogateescape") as f:
            for line in f.read().split("\n"):
                line, k = scale_line(line, factors)
                n += k
                out.append(line)
        dst = os.path.join(d, os.path.basename(src))
        with io.open(dst, "w", encoding="utf-8", errors="surrogateescape", newline="\n") as f:
            f.write("\n".join(out))
        repl[src] = dst
    rj = os.path.join(d, "replace.json")
    with io.open(rj, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"replace": repl}, f)
    say("%s: copy %s: %d figures changed" % (kit, tag, n))
    return tag, rj


# ------------------------------------------------------------------ the run

def main(argv):
    if len(argv) != 1:
        raise CompareFault("usage: compare.py WORKDIR")
    work = os.path.abspath(argv[0])
    if os.path.exists(work) and (not os.path.isdir(work) or os.listdir(work)):
        raise CompareFault("%s is not a new or empty directory: an earlier run's files would stand where Magic and "
                           "FasterCap read" % work)
    os.makedirs(work, exist_ok=True)
    results = []

    def row(kit, cell, what, ref, ref_note, magic=None, kpex=None, extra=None):
        r = {"kit": kit, "structure": cell, "figure": what, "reference": ref, "reference_is": ref_note, "magic": magic, "kpex": kpex}
        if extra:
            r.update(extra)
        results.append(r)
        f = lambda v: "%10.2f" % v if isinstance(v, float) else "%10s" % "-"
        q = lambda a, b: "%6.3f" % (a / b) if isinstance(a, float) and isinstance(b, float) and b else "     -"
        say("ROW %-10s %-12s %-14s ref %s magic %s kpex %s | magic/ref %s kpex/ref %s magic/kpex %s | %s"
            % (kit, cell, what, f(ref), f(magic), f(kpex), q(magic, ref), q(kpex, ref), q(magic, kpex), ref_note))

    for kit in ("ihp-sg13g2", "sky130A"):
        check_layers(kit)
        structs = structures(kit)
        gds = os.path.join(work, kit + ".gds")
        write_gds(kit, structs, gds)
        if kit == "ihp-sg13g2":
            interfaces, cond, ground_er, _ = itf_stack(kit)
            ys = {k: cond[v][:2] for k, v in KITS[kit]["itf_names"].items()}
            ers = {k: cond[v][2] for k, v in KITS[kit]["itf_names"].items()}
            note = "FasterCap 2D, the kit's ITF"
        else:
            hs = magic_heights(kit)
            missing = [v for v in KITS[kit]["magic_heights"].values() if v not in hs]
            if missing:
                raise CompareFault("%s: the kit's Magic file gives no height for %s" % (kit, ", ".join(missing)))
            ys = {k: hs[v] for k, v in KITS[kit]["magic_heights"].items()}
            interfaces, ground_er = [], KITS[kit]["assumed_er"]
            ers = {k: KITS[kit]["assumed_er"] for k in ys}
            note = "FasterCap 2D, er 3.9 assumed (not the kit's)"
        say("%s: metal heights used by the solve: %s" % (kit, ", ".join("%s %.4f-%.4f" % (k, a, b) for k, (a, b) in sorted(ys.items()))))
        if kit == "ihp-sg13g2":
            # the solve's own check: a wide Metal2 plate over a wider Metal1 plate, per area, against eps x er / gap
            gap = ys["m2"][0] - ys["m1"][1]
            mats = []
            for wdt in (10.0, 5.0):
                m, _ = solve([("t", -wdt / 2, ys["m2"][0], wdt / 2, ys["m2"][1], ers["m2"]), ("b", -wdt / 2 - 5, ys["m1"][0], wdt / 2 + 5, ys["m1"][1], ers["m1"])],
                             interfaces, ground_er, os.path.join(work, "fc", kit, "selfcheck_%g" % wdt))
                mats.append(m[("t", "b")])
            per_area = (mats[0] - mats[1]) / 5.0 * 1e-6 * 1e18     # F/m per um of width -> aF/um^2
            hand = EPS0 * ers["m2"] / (gap * 1e-6) * 1e-12 * 1e18
            row(kit, "selfcheck", "plate aF/um2", hand, "eps0 x %g / gap %.3f um (the ITF)" % (ers["m2"], gap), extra={"solve": per_area})
            say("CHECK %s: the solve's Metal2-over-Metal1 per area %.2f aF/um^2 (widths 10 and 5 um) against %.2f by hand; off %+.2f %%"
                % (kit, per_area, hand, (per_area / hand - 1) * 100))
        got, solved = {}, {}
        for cell, (rects, labels, cross, info) in sorted(structs.items()):
            for ext in ("magic", "kpex"):
                if cross is None and ext == "kpex":
                    continue
                try:
                    got[(ext, cell)] = extract(ext, kit, gds, cell, work)
                except CompareFault as exc:
                    say("NOTE %s" % exc)
                    got[(ext, cell)] = None
        for cell, (rects, labels, cross, info) in sorted(structs.items()):
            mg, kp = got.get(("magic", cell)), got.get(("kpex", cell))
            if cross is None:
                lef, itr = lef_figures(kit), itf_resistance(kit)
                r_m = effective_r(mg[1], "a", "b") if mg else None
                itf, lf = r_reference(info, itr), r_reference(info, lef)
                row(kit, cell, "R a-b ohm", itf, "ITF: RPSQ x squares (%.2f M1, %.2f M2) + %d via(s) x RPV (M1 %g, M2 %g, Via1 %g)"
                    % (info.get("squares_m1", 0), info.get("squares_m2", 0), info.get("vias", 0), itr["Metal1"], itr["Metal2"], itr["Via1"]),
                    magic=r_m, extra={"lef_reference": lf})
                say("ROW %-10s %-12s %-14s LEF reference %.2f ohm (RPERSQ M1 %.3f, M2 %.3f, Via1 %.1f)" % (kit, cell, "R a-b ohm", lf, lef["Metal1"], lef["Metal2"], lef["Via1"]))
                continue
            boxes = [(n, x0, ys[lay][0], x1, ys[lay][1], ers[lay]) for n, lay, x0, x1 in cross]
            fine, coarse = solve(boxes, interfaces, ground_er, os.path.join(work, "fc", kit, cell))
            names = [n for n, _, _, _ in cross]
            to_af = lambda c: c * L * 1e-6 * 1e18
            for a in names:
                solved[(cell, a, "0")] = fine[(a, "0")]
            for a in names:
                for b in names + ["0"]:
                    if b <= a and b != "0":
                        continue
                    ref, ref2 = to_af(fine[(a, b)]), to_af(coarse[(a, b)])
                    if ref < 1e-3 * to_af(fine[(a, a)]):
                        continue
                    mv = cap(mg[0], a, b) * 1e18 if mg else None
                    kv = cap(kp[0], a, b) * 1e18 if kp else None
                    row(kit, cell, "C %s-%s aF" % (a, b), ref, note, magic=mv, kpex=kv,
                        extra=dict(info, coarse_mesh=ref2, mesh_apart_pct=(ref / ref2 - 1) * 100))
                tv = to_af(fine[(a, a)])
                row(kit, cell, "C %s total aF" % a, tv, note, magic=total(mg[0], a) * 1e18 if mg else None,
                    kpex=total(kp[0], a) * 1e18 if kp else None, extra=dict(info, coarse_mesh=to_af(coarse[(a, a)])))
        if kit == "ihp-sg13g2":
            # Magic's fringe shielding: the lone wire, the pair and the trio again, with one kind at a time times 2 in a
            # copy of the kit's extraction file, then two copies with kinds moved together. JOINT sets what a copy of
            # several kinds gave beside the sum of the one-kind changes, each times (its factor - 1): a ratio of 1.000
            # says each term moves with its own kind alone.
            singles = ("defaultareacap", "defaultperimeter", "defaultsidewall", "defaultsideoverlap")
            joints = ({"defaultperimeter": 2.0, "defaultsidewall": 2.0}, {"defaultareacap": 2.0, "defaultperimeter": 3.0, "defaultsidewall": 5.0})
            shield_cells = sorted(c for c in structs if c.startswith("trio_") or c in ("lone", "duo_0"))
            one = {}
            for factors in [{w: 2.0} for w in singles] + list(joints):
                tag, rj = scaled_copy(kit, factors, work)
                for cell in shield_cells:
                    base = got.get(("magic", cell))
                    try:
                        caps, _ = extract("magic", kit, gds, cell, work, replace=(tag, rj))
                    except CompareFault as exc:
                        say("NOTE %s" % exc)
                        continue
                    for a, b in (("v", "0"), ("v", "l")):
                        before, after = cap(base[0], a, b), cap(caps, a, b)
                        if before <= 0:
                            continue
                        rec = {"kit": kit, "structure": cell, "figure": "C %s-%s" % (a, b), "copy": tag,
                               "before_af": before * 1e18, "after_af": after * 1e18, "ratio": after / before}
                        if len(factors) == 1:
                            one[(list(factors)[0], cell, a, b)] = after - before
                            say("SHIELD %-10s %-8s %-8s %-30s before %9.2f aF after %9.2f aF ratio %.3f"
                                % (kit, cell, "C %s-%s" % (a, b), tag, before * 1e18, after * 1e18, after / before))
                        else:
                            parts = [one.get((w, cell, a, b)) for w in factors]
                            if None in parts:
                                continue
                            expect = before + sum((f - 1.0) * d for (w, f), d in zip(factors.items(), parts))
                            rec["expected_af"] = expect * 1e18
                            say("JOINT  %-10s %-8s %-8s %-62s before %9.2f aF after %9.2f aF; from the one-kind copies %9.2f aF; after/that %.4f"
                                % (kit, cell, "C %s-%s" % (a, b), tag, before * 1e18, after * 1e18, expect * 1e18, after / expect))
                        results.append(rec)
            # the parts of C(v, substrate): what moves with the perimeter figure, what moves with the area figure, and
            # the rest; each cell's perimeter part beside the lone wire's, and the solve's C(v, 0) beside the lone's
            lone_p = one.get(("defaultperimeter", "lone", "v", "0"))
            for cell in shield_cells:
                base = got.get(("magic", cell))
                per, area = one.get(("defaultperimeter", cell, "v", "0")), one.get(("defaultareacap", cell, "v", "0"))
                if base is None or per is None or area is None or not lone_p:
                    continue
                tot = cap(base[0], "v", "0")
                ref, ref_lone = solved.get((cell, "v", "0")), solved.get(("lone", "v", "0"))
                rec = {"kit": kit, "structure": cell, "figure": "C v-0 parts", "total_af": tot * 1e18, "perimeter_part_af": per * 1e18,
                       "area_part_af": area * 1e18, "rest_af": (tot - per - area) * 1e18, "perimeter_part_of_lone": per / lone_p,
                       "solve_of_lone": (ref / ref_lone) if ref and ref_lone else None}
                results.append(rec)
                say("PARTS  %-10s %-8s C v-0 %9.2f aF: moves with defaultperimeter %9.2f aF (%.3f of the lone wire's), with defaultareacap %8.2f aF, rest %8.2f aF; the solve's C(v,0) %.3f of the lone wire's"
                    % (kit, cell, tot * 1e18, per * 1e18, per / lone_p, area * 1e18, (tot - per - area) * 1e18,
                       rec["solve_of_lone"] if rec["solve_of_lone"] is not None else float("nan")))
            # the kept share of the fringe against the spacing, and against the area figure: the lone wire's part that
            # moves with defaultareacap is its area term (no edge of it is shielded); a cell's C(v, 0) with that figure
            # times 2, less twice that term, is its fringe part then, set beside the fringe part of the cell at twice
            # the spacing with the kit's own file. The share kept per shielded edge, s, read as (2/pi) atan(d / h), gives
            # h = d / tan(s pi / 2).
            lone_a = one.get(("defaultareacap", "lone", "v", "0"))
            trios = sorted((structs[c][3]["spacing_um"], c) for c in shield_cells if c.startswith("trio_"))
            for i, (d, cell) in enumerate(trios):
                base, area = got.get(("magic", cell)), one.get(("defaultareacap", cell, "v", "0"))
                per = one.get(("defaultperimeter", cell, "v", "0"))
                if base is None or area is None or per is None or not lone_a or not lone_p:
                    continue
                fringe_a2 = cap(base[0], "v", "0") + area - 2.0 * lone_a
                share = per / lone_p                                     # both edges shielded
                h = d / math.tan(share * math.pi / 2.0)
                nxt = one.get(("defaultperimeter", trios[i + 1][1], "v", "0")) if i + 1 < len(trios) else None
                results.append({"kit": kit, "structure": cell, "figure": "C v-0 fringe", "spacing_um": d, "share_kept": share,
                                "h_um": h, "fringe_with_area_x2_af": fringe_a2 * 1e18,
                                "fringe_at_twice_the_spacing_af": nxt * 1e18 if nxt is not None else None})
                say("SCALE  %-10s %-8s spacing %5.2f um: fringe share kept %.3f per edge, h = d / tan(share pi/2) = %.3f um; with defaultareacap x2 the fringe part is %9.2f aF%s"
                    % (kit, cell, d, share, h, fringe_a2 * 1e18,
                       "; at twice the spacing, with the kit's file, %9.2f aF (%.4f)" % (nxt * 1e18, fringe_a2 / nxt) if nxt else ""))
            duo = one.get(("defaultperimeter", "duo_0", "v", "0"))
            if duo is not None and lone_p and "duo_0" in structs:
                share = 2.0 * duo / lone_p - 1.0                         # one edge shielded, one free
                d = structs["duo_0"][3]["spacing_um"]
                say("SCALE  %-10s %-8s spacing %5.2f um: fringe share kept %.3f on the shielded edge, h = %.3f um"
                    % (kit, "duo_0", d, share, d / math.tan(share * math.pi / 2.0)))
    for line in summary(results):
        say(line)
    with io.open(os.path.join(work, "compare.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(results, f, indent=1)
        f.write("\n")
    say("written %s (%d rows)" % (os.path.join(work, "compare.json"), len(results)))
    return 0


def summary(results):
    """APART and SUMMARY lines over the ROW records: a figure both extractors give (both a number, not both 0) is
    apart when |Magic / KLayout-PEX - 1| > 0.10, the gate's line (or KLayout-PEX gives 0 and Magic not); and the
    most the two meshes of a solve are apart, over the rows that hold both (mesh_apart_pct)."""
    out, both, apart = [], 0, 0
    for r in results:
        m, k = r.get("magic"), r.get("kpex")
        if "figure" not in r or not isinstance(m, float) or not isinstance(k, float) or (m == 0 and k == 0):
            continue
        both += 1
        if k == 0 or abs(m / k - 1) > 0.10:
            apart += 1
            out.append("APART %-10s %-12s %-14s magic %10.2f kpex %10.2f magic/kpex %s"
                       % (r["kit"], r["structure"], r["figure"], m, k, "%.3f" % (m / k) if k else "-"))
    out.append("SUMMARY extractors: %d ROW figures given by both Magic and KLayout-PEX, %d of them more than 10 %% apart"
               % (both, apart))
    mesh = [(abs(r["mesh_apart_pct"]), r) for r in results if isinstance(r.get("mesh_apart_pct"), float)]
    if mesh:
        top, r = max(mesh, key=lambda x: x[0])
        out.append("SUMMARY mesh: the finer and the coarser mesh at most %.2f %% apart over %d ROW figures (%s %s %s)"
                   % (top, len(mesh), r["kit"], r["structure"], r["figure"]))
    return out


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except CompareFault as exc:
        sys.stderr.write("compare.py: %s\n" % exc)
        sys.exit(2)
