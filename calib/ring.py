"""Parcel X's prediction of the published gf180mcu ring: the period at each of the 14 measured taps.

    python3 -I -B calib/ring.py predict <out.json>     the gate's command: writes {"periods_s": {"3": s, ...}}
    python3 -I -B calib/ring.py simulate [TAP ...]     runs the simulations and writes calib/ring_sim.json
    python3 -I -B calib/ring.py reduce                 prints the netlist's cards and what the reduction keeps
                                                       (no simulation)

How each period is got (calib/README.md, "The ring", says it at more length):

1. The circuit is the published extraction of the whole tile, `tt_um_algofoogle_vgaringosc.from_gds.sim.spice`
   (third_party; Magic's extraction of the design's GDS by its author: 8025 transistors, its R and C cards), read
   as it is. Nothing of the measurement is read by this file.
2. The reduction (reduce()): nodes joined by an R card are one net. The ring's cone is every transistor that drives,
   through its drain or source, a net of the cone, starting from the head inverter's output net (the net the
   netlist names vgaringosc.tapped_ring.c00_inv_array[0]_pdkinv_notouch_.I), with the gate's net of every such
   transistor added to the cone in turn, up to the tile's input pins and the supplies. That is the whole loop at
   every tap: the head, the chain up to the longest tap, 161 inverters (the multiplexer reads every tap), the
   multiplexer and the enable logic back to the pins. A transistor outside the cone whose gate is on a net of the cone is kept as a load, its
   drain and source tied to the supply its body is on. Every R card of a net of the cone is kept; every C card
   with a node on a net of the cone is kept, its other node, if it is on no net of the cone, written as the
   supply it is on or else ground (a neighbour's switching is so not seen). The supply nets (VPWR, VGND and the
   nodes joined to them by R cards) are ideal: their R cards, and C cards between them, are left out.
3. The simulation (sim/spice.py, the project's one SPICE runner): kit gf180mcuD, process section "typical" (the
   kit's sm141064.ngspice typical and design.ngspice), 3.3 V, 25 C: the measurement page gives VDD_CORE 3.300 V
   and an uncontrolled room temperature; nothing on the page names a process corner, so the typical one is taken.
   The inputs are DC sources at the tile's pins: ena high, the tap's clksel on ui_in[3:0] (clksel = tap index + 2,
   vgaringosc.v), the other ui_in and uio_in low (clksel2 = 0, vga_mode 0), rst_n low at the operating point and
   rising at 0.1 ns. The ring starts from the operating point with the loop held off by the reset, as the
   measurement was made after a project reset (the page: 12 of 12 started in the fundamental with a reset).
4. The period: the head's output crosses VDD/2 rising for the 2nd, 3rd and 4th time at t2, t3, t4; the period
   given is t4 - t3; t3 - t2 is kept beside it, to show the ring had settled. The transient's length, 6 x (0.4 x
   tap + 10) ns, is this parcel's own choice, from no source: room for the four crossings (.option autostop ends
   the run once the three measures are taken); a test holds that each kept t4 lies inside it.

The simulations take longer than the gate's 600 s for `predict`, so `simulate` runs them and keeps the result in
calib/ring_sim.json with what each rests on: the netlist's sha256, and for each tap the sha256 of the body of the
deck this file builds (each tap's deck and log stay under build/sim/, named by the record's `deck_kept_in`).
`predict` builds every body again from the netlist as it is and, before it writes anything, checks the record
(check_record()): the netlist's sha256; the kit and the corner (process section, supply, temperature) are this
file's; and at every tap, the body's sha256 and clksel are those built now, the simulator is ngspice, 0 < t2 < t3
< t4, the period is t4 - t3 and the one before t3 - t2 as kept() takes them, and the two are within SETTLED of
each other. If any check fails, or the record is not JSON or lacks a field, it writes nothing and exits 2. It does
not run ngspice, so it cannot know that the record's figures are what ngspice gives for those decks: that rests on
`simulate`. Nor does it judge what the checks do not name: the body's sha256 does not cover what sim/spice.py adds
to the deck (the models, .temp, .param vdd), the kit's model files or ngspice itself; a period of any size above
zero passes (one of 1 us or more is written, and the gate's reader refuses it as no period); taps in the record
beyond the 14 are not read; `made` and `deck_kept_in` must be there (they are printed) but are not judged.
"""
import concurrent.futures
import hashlib
import io
import json
import os
import re
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NETLIST = "third_party/ttgf0p2-vga-ring-osc/sim/spice/tt_um_algofoogle_vgaringosc.from_gds.sim.spice"
VERILOG = "third_party/ttgf0p2-vga-ring-osc/src/ring_osc.v"
RECORD = os.path.join(ROOT, "calib", "ring_sim.json")
HEAD_OUT = "vgaringosc.tapped_ring.c00_inv_array\\[0\\]_pdkinv_notouch_.I"
KIT = "gf180mcuD"
CORNER = {"process_section": "typical", "supply_v": 3.3, "temperature_c": 25.0}
SUPPLIES = {"VPWR": "vpwr", "VGND": "0"}
MODELS = ("pfet_06v0", "nfet_06v0")
PLAIN = re.compile(r"^[A-Za-z0-9_.#]+$")
RISE_AT_S = 0.1e-9
PER_TAP_TIMEOUT_S = 3600
SETTLED = 0.001         # |period / the one before - 1| below this: the ring had settled (this parcel's bound)


class RingFault(Exception):
    pass


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


# ------------------------------------------------------------------ the taps, from the design's own source

def taps():
    """[(tap length, clksel)] from ring_osc.v: the ring at tap k is the head plus the first k+1 chain segments,
    TAP00 to TAPk inverters long; vgaringosc.v gives the tap as clksel - 2. The spares TAP14 and TAP15 are not
    selectable (clksel is 4 bits)."""
    with io.open(os.path.join(ROOT, VERILOG), encoding="utf-8") as f:
        deltas = [(int(m.group(1)), int(m.group(2))) for m in re.finditer(r"parameter\s+TAP([0-9]{2})\s*=\s*([0-9]+)", f.read())]
    if [k for k, _ in deltas] != list(range(16)):
        raise RingFault("%s: the TAP parameters are not TAP00 to TAP15 in order" % VERILOG)
    out, n = [], 1
    for k, d in deltas[:14]:
        n += d
        out.append((n, k + 2))
    return out


# ------------------------------------------------------------------ the netlist

def read_netlist():
    path = os.path.join(ROOT, NETLIST)
    with open(path, "rb") as f:
        raw = f.read()
    cards = []
    for line in raw.decode("utf-8").split("\n"):
        s = line.strip()
        if not s or s.startswith("*"):
            continue
        if s.startswith("+"):
            cards[-1] += " " + s[1:].strip()
        else:
            cards.append(s)
    head = cards[0].split()
    if head[0].lower() != ".subckt" or cards[-1].split()[0].lower() != ".ends":
        raise RingFault("the netlist is not one .subckt")
    ports = head[2:]
    tx, rs, cs = [], [], []
    for s in cards[1:-1]:
        t = s.split()
        k = t[0][0].upper()
        if k == "X":
            if t[5] not in MODELS:
                raise RingFault("an instance of %s, not a transistor: %s" % (t[5], s[:80]))
            tx.append((t[0], t[1], t[2], t[3], t[4], t[5], " ".join(t[6:])))
        elif k == "R" and len(t) == 4:
            rs.append((t[0], t[1], t[2], t[3]))
        elif k == "C" and len(t) == 4:
            cs.append((t[0], t[1], t[2], t[3]))
        else:
            raise RingFault("a card this file does not read: %s" % s[:80])
    return sha256_bytes(raw), ports, tx, rs, cs


class Nets(object):
    """Nodes joined by R cards are one net (union-find)."""

    def __init__(self):
        self.up = {}

    def find(self, x):
        up = self.up
        root = x
        while up.get(root, root) != root:
            root = up[root]
        while up.get(x, x) != root:
            up[x], x = root, up[x]
        return root

    def join(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.up[ra] = rb


def reduce(net):
    """The cone and its loads (module docstring, 2). Returns a dict of what is kept and the counts."""
    sha, ports, tx, rs, cs = net
    nets = Nets()
    for _, a, b, _ in rs:
        nets.join(a, b)
    supply = {}
    for name, to in SUPPLIES.items():
        if name not in ports:
            raise RingFault("the netlist has no port %s" % name)
        supply[nets.find(name)] = to
    if len(supply) != 2:
        raise RingFault("VPWR and VGND are one net through R cards")
    stray = sorted({n for card in tx for n in card[1:5] for p in SUPPLIES if n.startswith(p + ".") and nets.find(n) not in supply})
    if stray:
        raise RingFault("nodes named as a supply's but not joined to it: %s" % ", ".join(stray[:5]))
    drivers = {}
    for i, t in enumerate(tx):
        for n in (t[1], t[3]):
            drivers.setdefault(nets.find(n), set()).add(i)
    root = nets.find(HEAD_OUT)
    if root in supply or root not in drivers:
        raise RingFault("the head's output net %s is not driven" % HEAD_OUT)
    cone, cone_tx, todo = {root}, set(), [root]
    while todo:
        n = todo.pop()
        for i in sorted(drivers.get(n, ())):
            if i in cone_tx:
                continue
            cone_tx.add(i)
            for x in (tx[i][1], tx[i][2], tx[i][3]):
                r = nets.find(x)
                if r not in supply and r not in cone:
                    cone.add(r)
                    todo.append(r)
    loads = sorted(i for i, t in enumerate(tx) if i not in cone_tx and nets.find(t[2]) in cone)
    for i in loads:
        if nets.find(tx[i][4]) not in supply:
            raise RingFault("the load %s has its body on no supply" % tx[i][0])
    inputs = sorted(p for p in ports if p not in SUPPLIES and nets.find(p) in cone)
    return {"nets": nets, "supply": supply, "cone": cone, "cone_tx": sorted(cone_tx), "loads": loads, "inputs": inputs}


def body_for(net, red, tap, clksel):
    """The body of the deck for one tap (sim/spice.py adds the models, .temp, .param vdd and .end)."""
    sha, ports, tx, rs, cs = net
    nets, supply, cone = red["nets"], red["supply"], red["cone"]
    names = {}

    def node(x):
        r = nets.find(x)
        if r in supply:
            return supply[r]
        if r not in cone:
            return None
        if x == HEAD_OUT:
            return "ringhead"
        if PLAIN.match(x) and not x.startswith("px"):
            return x
        if x not in names:
            names[x] = "px%d" % (len(names) + 1)
        return names[x]
    out = ["* calib/ring.py: the published ring's cone, tap %d (clksel %d); netlist sha256 %s" % (tap, clksel, sha)]
    vdd = CORNER["supply_v"]
    level = {}
    bits = {"ui_in[%d]" % b: (clksel >> b) & 1 for b in range(4)}
    for p in red["inputs"]:
        if p == "ena":
            level[p] = "DC %g" % vdd
        elif p == "rst_n":
            level[p] = "PULSE(0 %g %g 50p 50p 1 2)" % (vdd, RISE_AT_S)
        elif p in bits:
            level[p] = "DC %g" % (vdd * bits[p])
        elif p.startswith("ui_in[") or p.startswith("uio_in["):
            level[p] = "DC 0"
        else:
            raise RingFault("the cone reaches the input %s, for which this file sets no level" % p)
    out.append("Vpx_vdd vpwr 0 DC %g" % vdd)
    for k, p in enumerate(red["inputs"]):
        out.append("Vpx_in%d %s 0 %s" % (k, node(p), level[p]))
    for i in red["cone_tx"]:
        name, d, g, s, b, model, params = tx[i]
        out.append("%s %s %s %s %s %s %s" % (name, node(d), node(g), node(s), node(b), model, params))
    for i in red["loads"]:
        name, d, g, s, b, model, params = tx[i]
        sup = node(b)
        out.append("%s %s %s %s %s %s %s" % (name, sup, node(g), sup, sup, model, params))
    kept_r = kept_c = grounded = 0
    for name, a, b, v in rs:
        na, nb = node(a), node(b)
        if na is not None and nb is not None and na not in ("0", "vpwr"):
            out.append("%s %s %s %s" % (name, na, nb, v))
            kept_r += 1
    for name, a, b, v in cs:
        na, nb = node(a), node(b)
        if (na is None or na in ("0", "vpwr")) and (nb is None or nb in ("0", "vpwr")):
            continue                                 # on no net of the cone: nothing of the ring
        if na is None or nb is None:
            grounded += 1
            na, nb = na or "0", nb or "0"
        if na == nb:
            continue
        out.append("%s %s %s %s" % (name, na, nb, v))
        kept_c += 1
    half = vdd / 2.0
    out += [".option autostop",
            ".tran 10p %gn" % (6 * (0.4 * tap + 10)),
            ".meas tran t2 when v(ringhead)=%g rise=2" % half,
            ".meas tran t3 when v(ringhead)=%g rise=3" % half,
            ".meas tran t4 when v(ringhead)=%g rise=4" % half]
    counts = {"transistors_in_cone": len(red["cone_tx"]), "loads": len(red["loads"]), "r_cards": kept_r,
              "c_cards": kept_c, "c_cards_other_node_outside": grounded, "inputs": red["inputs"], "levels": level}
    return "\n".join(out) + "\n", counts


def bodies():
    net = read_netlist()
    red = reduce(net)
    out = {}
    for tap, clksel in taps():
        body, counts = body_for(net, red, tap, clksel)
        out[tap] = {"clksel": clksel, "body": body, "body_sha256": sha256_bytes(body.encode("utf-8")), "counts": counts}
    return net[0], out


# ------------------------------------------------------------------ the commands

def cmd_reduce():
    net = read_netlist()
    print("netlist %s sha256 %s: %d X cards (transistors), %d R cards, %d C cards (continuation lines joined)"
          % (NETLIST, net[0], len(net[2]), len(net[3]), len(net[4])))
    sha, bs = bodies()
    for tap, b in sorted(bs.items()):
        print("tap %3d clksel %2d body sha256 %s %s" % (tap, b["clksel"], b["body_sha256"], json.dumps(b["counts"])))


def kept(b, m, wall, workdir, simulator):
    """What is kept of one tap's simulation: the period is t4 - t3, the one before it t3 - t2 (module docstring, 4)."""
    return {"clksel": b["clksel"], "body_sha256": b["body_sha256"], "period_s": m["t4"] - m["t3"],
            "period_before_s": m["t3"] - m["t2"], "t2_s": m["t2"], "t3_s": m["t3"], "t4_s": m["t4"],
            "wall_s": round(wall, 1), "deck_kept_in": os.path.relpath(workdir, ROOT).replace(os.sep, "/"),
            "simulator": simulator, "counts": b["counts"]}


def cmd_simulate(only):
    sys.path.insert(0, ROOT)
    import shutil
    import subprocess
    from sim import spice
    p = subprocess.run([shutil.which("ngspice"), "--version"], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, timeout=60)
    simulator = ([l.strip() for l in p.stdout.decode("utf-8", "replace").splitlines() if "ngspice-" in l] or ["?"])[0]
    sha, bs = bodies()
    todo = [t for t in sorted(bs, reverse=True) if not only or t in only]
    old = {}
    if os.path.isfile(RECORD):
        with io.open(RECORD, encoding="utf-8") as f:
            old = json.load(f)
        if old.get("netlist_sha256") != sha:
            old = {}
    results = dict(old.get("taps", {}))

    def one(tap):
        t0 = time.time()
        r = spice.run(KIT, CORNER, bs[tap]["body"], name="px_ring_%d" % tap, cells=False, need=("t2", "t3", "t4"),
                      timeout=PER_TAP_TIMEOUT_S)
        return tap, kept(bs[tap], r.measures, time.time() - t0, r.workdir, simulator)
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        for fut in concurrent.futures.as_completed([pool.submit(one, t) for t in todo]):
            try:
                tap, rec = fut.result()
            except Exception as exc:
                print("FAILED: %s: %s" % (type(exc).__name__, exc))
                continue
            results[str(tap)] = rec
            print("tap %3d: period %.4f ns (the one before %.4f ns), %.0f s of wall" % (tap, rec["period_s"] * 1e9, rec["period_before_s"] * 1e9, rec["wall_s"]))
            sys.stdout.flush()
    record = {"netlist": NETLIST, "netlist_sha256": sha, "kit": KIT, "corner": CORNER,
              "method": "calib/ring.py's docstring: the cone of the head's output net in the published extraction, its "
                        "loads, its R and C cards; sim/spice.py, gf180mcuD typical, 3.3 V, 25 C; period t4 - t3 at the head's output",
              "made": time.strftime("%Y-%m-%d %H:%M:%S %z"), "taps": {k: results[k] for k in sorted(results, key=int)}}
    with io.open(RECORD, "w", encoding="utf-8", newline="\n") as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    print("written %s (%d taps)" % (os.path.relpath(RECORD, ROOT), len(results)))


def check_record(rec, sha, bs):
    """What predict checks of the kept record before it writes anything (module docstring). Returns
    {tap as text: period in s}; raises RingFault naming the first check that fails."""
    if rec.get("netlist_sha256") != sha:
        raise RingFault("the kept simulations are of another netlist (sha256 %s, now %s)" % (rec.get("netlist_sha256"), sha))
    if rec.get("kit") != KIT:
        raise RingFault("the kept simulations are of the kit %r, not %s" % (rec.get("kit"), KIT))
    if rec.get("corner") != CORNER:
        raise RingFault("the kept simulations are of the corner %r, not %r" % (rec.get("corner"), CORNER))
    periods = {}
    for tap, b in sorted(bs.items()):
        r = rec.get("taps", {}).get(str(tap))
        if r is None:
            raise RingFault("tap %d was not simulated" % tap)
        if r["body_sha256"] != b["body_sha256"]:
            raise RingFault("tap %d: the kept simulation ran another deck (body sha256 %s, now %s)" % (tap, r["body_sha256"], b["body_sha256"]))
        if r["clksel"] != b["clksel"]:
            raise RingFault("tap %d: the kept simulation names clksel %r, not %d" % (tap, r["clksel"], b["clksel"]))
        if "ngspice-" not in str(r.get("simulator")):
            raise RingFault("tap %d: the kept simulation names the simulator %r, not ngspice" % (tap, r.get("simulator")))
        if not 0 < r["t2_s"] < r["t3_s"] < r["t4_s"]:
            raise RingFault("tap %d: the kept crossings are not 0 < t2 < t3 < t4" % tap)
        if r["period_s"] != r["t4_s"] - r["t3_s"] or r["period_before_s"] != r["t3_s"] - r["t2_s"]:
            raise RingFault("tap %d: the kept periods are not t4 - t3 and t3 - t2" % tap)
        if not abs(r["period_s"] / r["period_before_s"] - 1) < SETTLED:
            raise RingFault("tap %d: the period and the one before differ by %.3g, not less than %g: not settled"
                            % (tap, r["period_s"] / r["period_before_s"] - 1, SETTLED))
        periods[str(tap)] = r["period_s"]
        print("tap %3d (clksel %2d): %.4f ns, simulated %s (deck %s; the period before %.4f ns)"
              % (tap, b["clksel"], r["period_s"] * 1e9, rec["made"], r["deck_kept_in"], r["period_before_s"] * 1e9))
    return periods


def cmd_predict(out):
    sha, bs = bodies()
    if not os.path.isfile(RECORD):
        raise RingFault("no kept simulations (%s): run `calib/ring.py simulate`" % os.path.relpath(RECORD, ROOT))
    try:
        with io.open(RECORD, encoding="utf-8") as f:
            rec = json.load(f)
    except ValueError as exc:            # json.JSONDecodeError, and a file that is not UTF-8
        raise RingFault("the kept record %s is not JSON: %s" % (os.path.relpath(RECORD, ROOT), exc))
    try:
        periods = check_record(rec, sha, bs)
    except (KeyError, TypeError, AttributeError, ZeroDivisionError) as exc:
        raise RingFault("the kept record is not as simulate writes it (%s: %s)" % (type(exc).__name__, exc))
    with io.open(out, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"periods_s": periods}, f, indent=1)
        f.write("\n")


def main(argv):
    try:
        if argv[:1] == ["predict"] and len(argv) == 2:
            cmd_predict(argv[1])
        elif argv[:1] == ["simulate"]:
            cmd_simulate({int(x) for x in argv[1:]})
        elif argv == ["reduce"]:
            cmd_reduce()
        else:
            raise RingFault("usage: ring.py predict OUT | simulate [TAP ...] | reduce")
    except RingFault as exc:
        sys.stderr.write("ring.py: %s\n" % exc)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
