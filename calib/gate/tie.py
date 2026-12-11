#!/usr/bin/env python3
"""The ring's tie, a command of its own (not part of the gate's verdict): the gate's own simulation of the
published gf180 ring at its shortest tap, for the lead to run and keep.

    python -I env/run -- python3 -I calib/gate/tie.py reduce             write the reduced netlist and say what it holds
    python -I env/run -- python3 -I calib/gate/tie.py run [--ns T] [--timeout S] [--ring calib/ring.py [--keep]]
                                                                         simulate it and print the period; with --ring,
                                                                         set the parcel's 3-stage figure beside it, and
                                                                         with --keep write controls/tie.json, which the
                                                                         gate's ring report finds by the two hashes
    The gate-writer's run on aibox, one thread: 30 ns in 55 s of wall (about 33 simulated ns per wall minute),
    period 4.405 ns over rising crossings 2 to 5 (the measured fit at 3 stages: 4.91 ns; the chip's own
    3-stage mean: 4.535 ns).

What the published netlist is: the 14 taps are NOT separate rings. tapped_ring (src/ring_osc.v) is one chain of
161 inverters (+ 4 spare), a 16-way multiplexer that picks the loop-back point, an AND with enable, and one head
inverter; the 3-stage ring is head + the first two chain inverters + the multiplexer and AND. So the tie cannot
take one ring alone; it takes the fan-in cone of the ring's head instead:

    1. The flat netlist (Magic's extraction of the whole tile, R and C included) is read; nodes joined by
       resistors form one net.
    2. Transistors are grouped into channel-connected components (joined through drain or source, supplies
       excepted).
    3. Starting from the net at the head inverter's output (the first chain inverter's input), every component
       that drives a net in the set is kept, and its gate nets are added, until the set stops growing or
       reaches a port of the tile (clksel, ena, rst_n and the like, which the deck drives).
    4. Everything kept is written out with every R and C whose two ends are both kept. A capacitor from a kept
       node to a node not kept is kept with its far end at ground (0): coupling to the rest of the tile is
       grounded, as the lead asked. Transistors not kept are left out: the gate capacitance of the ring's
       fan-out (the worker clock buffer, the dividers, the output pads) is NOT in the reduced deck, beyond
       the wiring capacitance their nets carry, so the reduced ring runs faster than the chip's.

The deck: VPWR at the corner's supply, VGND at 0, ena high, rst_n high from the start (the ring enables when the
reset is released), ui_in[3:0] = clksel 2, every other input low; .tran with uic and the gate's own .meas of the
period from rising crossings of half the supply at the ring's head. One thread (set num_threads=1).
"""
import argparse
import hashlib
import io
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def _gate():
    """check.py, loaded from its file by its path (GX8, A: the tie touches no sys.path; check.py loads its own
    modules, strict among them, from the files it names)."""
    import types
    path = os.path.join(HERE, "check.py")
    m = types.ModuleType("check")
    m.__file__ = path
    sys.modules["check"] = m
    with io.open(path, "rb") as f:
        exec(compile(f.read(), path, "exec"), m.__dict__)
    if m.LOAD_FAILS:
        raise SystemExit("tie: " + "; ".join(m.LOAD_FAILS))
    return m


check = _gate()
strict = check.strict

SUPPLIES = ("VPWR", "VGND")
START = "vgaringosc.tapped_ring.c00_inv_array\\[0\\]_pdkinv_notouch_.I"
WORK = os.path.join(ROOT, "build", "gateX", "tie")


def logical_lines(path):
    out = []
    with io.open(path, encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if not s or s.startswith("*"):
                continue
            if s.startswith("+"):
                out[-1] += " " + s[1:]
            else:
                out.append(s)
    return out


class UF(object):
    def __init__(self):
        self.p = {}

    def find(self, x):
        self.p.setdefault(x, x)
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.p[ra] = rb


def base(node):
    """Magic names the pieces of one net <net>.t<k> or <net>.n<k>."""
    return re.sub(r"\.[tn][0-9]+$", "", node)


def reduce(netlist, devices):
    strict.check_ring_netlist(netlist, devices)
    lines = logical_lines(netlist)
    head = next(l for l in lines if l.lower().startswith(".subckt")).split()
    name, ports = head[1], head[2:]
    xs, rs, cs = [], [], []
    for l in lines:
        t = l.split()
        c = t[0][0].upper()
        if c == "X":
            xs.append(t)
        elif c == "R":
            rs.append(t)
        elif c == "C":
            cs.append(t)
    uf = UF()
    for t in rs:
        uf.union(t[1], t[2])
    nodes = set()
    for t in xs:
        nodes.update(t[1:5])
    for t in rs + cs:
        nodes.update(t[1:3])
    for n in nodes:                      # pieces of one named net are one net even where Magic left no resistor
        uf.union(n, "NET:" + base(n))
    net = lambda n: uf.find(n)
    supply = {net(s) for s in SUPPLIES if s in nodes or ("NET:" + s) in uf.p}
    port_net = {net(p): p for p in ports if p in nodes or ("NET:" + p) in uf.p}
    # channel-connected components
    cc = UF()
    for i, t in enumerate(xs):
        for k in (1, 3):
            n = net(t[k])
            if n not in supply:
                cc.union(("dev", i), ("net", n))
    comp_of_dev = {i: cc.find(("dev", i)) for i in range(len(xs))}
    drivers = {}
    members = {}
    for i, t in enumerate(xs):
        members.setdefault(comp_of_dev[i], []).append(i)
        for k in (1, 3):
            n = net(t[k])
            if n not in supply:
                drivers.setdefault(n, set()).add(comp_of_dev[i])
    start = net("NET:" + START)
    keep_nets, keep_comp, todo = {start}, set(), [start]
    while todo:
        n = todo.pop()
        if n in port_net:
            continue
        for comp in drivers.get(n, ()):
            if comp in keep_comp:
                continue
            keep_comp.add(comp)
            for i in members[comp]:
                for k in (1, 2, 3):
                    m = net(xs[i][k])
                    if m not in supply and m not in keep_nets:
                        keep_nets.add(m)
                        todo.append(m)
    keep_dev = sorted(i for c in keep_comp for i in members[c])
    kept_nodes = set()
    for i in keep_dev:
        kept_nodes.update(xs[i][1:5])
    # every node of a kept net, through its resistors
    by_net = {}
    for n in nodes:
        by_net.setdefault(net(n), set()).add(n)
    for n in keep_nets:
        kept_nodes.update(by_net.get(n, ()))
    # the supplies are ideal in the reduced deck: every piece of VPWR and VGND is the port itself, and the
    # resistance of their mesh (most of the tile's resistors) is left out
    rail = {}
    for s in SUPPLIES:
        for n in by_net.get(net("NET:" + s), ()):
            rail[n] = s
    kept_nodes |= set(rail)
    sup = lambda n: rail.get(n, n)
    xs = [[t[0]] + [sup(n) for n in t[1:5]] + t[5:] for t in xs]
    rs = [t for t in rs if not (t[1] in rail and t[2] in rail)]
    cs = [[t[0], sup(t[1]), sup(t[2])] + t[3:] for t in cs]
    cs = [t for t in cs if t[1] != t[2]]
    out_r = [t for t in rs if t[1] in kept_nodes and t[2] in kept_nodes]
    out_c, grounded = [], 0
    for t in cs:
        a, b = t[1] in kept_nodes, t[2] in kept_nodes
        if a and b:
            out_c.append(t)
        elif (a and t[1] not in SUPPLIES) or (b and t[2] not in SUPPLIES):
            out_c.append([t[0], t[1] if a else "0", t[2] if b else "0"] + t[3:])
            grounded += 1          # a signal node's coupling to the rest of the tile, grounded
    used_ports = sorted({port_net[n] for n in keep_nets if n in port_net} | set(SUPPLIES))
    # one node of the head's net is brought out as the port gx_head, for the gate's measurement
    pick = sorted(by_net[start], key=lambda n: (n != START, len(n), n))[0]
    ren = lambda n: "gx_head" if n == pick else n
    xs = [[t[0]] + [ren(n) for n in t[1:5]] + t[5:] for t in xs]
    out_r = [[t[0], ren(t[1]), ren(t[2])] + t[3:] for t in out_r]
    out_c = [[t[0], ren(t[1]), ren(t[2])] + t[3:] for t in out_c]
    used_ports = used_ports + ["gx_head"]
    # name the kept port nets by the port: the port node is in the netlist under its own name
    text = ["* gate X tie: fan-in cone of the tapped ring's head, from %s" % os.path.relpath(netlist, ROOT).replace(os.sep, "/"),
            ".subckt ring_cone %s" % " ".join(used_ports)]
    text += [" ".join(t) for t in (xs[i] for i in keep_dev)]
    text += [" ".join(t) for t in out_r]
    text += [" ".join(t) for t in out_c]
    text.append(".ends")
    stats = {"devices_kept": len(keep_dev), "devices_all": len(xs), "r_kept": len(out_r), "r_all_off_the_rails": len(rs),
             "c_kept": len(out_c), "c_grounded": grounded, "c_all": len(cs), "nets_kept": len(keep_nets),
             "ports": used_ports, "start": START, "tile": name}
    return "\n".join(text) + "\n", stats


def deck(cone_path, ports, clksel, ns, node):
    sel = [(clksel >> i) & 1 for i in range(4)]
    conn, src = [], []
    for p in ports:
        q = re.sub(r"[\[\]]", "_", p).strip("_")
        if p == "gx_head":
            conn.append("gx_head")
            continue
        if p == "VGND":
            conn.append("0")
        elif p == "VPWR":
            conn.append("vcc")
        else:
            conn.append(q)
            if re.match(r"ui_in\[[0-3]\]$", p):
                src.append("v%s %s 0 %s" % (q, q, "{vdd}" if sel[int(p[6])] else "0"))
            elif p in ("ena", "rst_n"):
                src.append("v%s %s 0 {vdd}" % (q, q))
            else:
                src.append("v%s %s 0 0" % (q, q))
    return "\n".join([
        ".include %s" % cone_path,
        "vcc vcc 0 {vdd}",
        "xcone %s ring_cone" % " ".join(conn),
    ] + src + [
        ".tran 10p %gn 0 10p uic" % ns,
        ".meas tran gx_r2 when v(gx_head)={vdd/2} rise=2",
        ".meas tran gx_r5 when v(gx_head)={vdd/2} rise=5",
        ".meas tran gx_vmax max v(gx_head)",
        ".meas tran gx_vmin min v(gx_head)",
        ".meas tran gx_end find v(gx_head) at=%gn" % ns,
        ".control",
        "set num_threads=1",
        ".endc",
    ]) + "\n"


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["reduce", "run"])
    ap.add_argument("--ns", type=float, default=20.0)
    ap.add_argument("--timeout", type=int, default=3600)
    ap.add_argument("--ring", default=None, help="the parcel's ring prediction script (calib/ring.py) to set beside the simulation")
    ap.add_argument("--keep", action="store_true", help="write calib/gate/controls/tie.json (the lead's, for the gate's ring report)")
    a = ap.parse_args(argv)
    auth = json.load(io.open(os.path.join(HERE, "authority.json"), encoding="utf-8"))
    net = os.path.join(ROOT, auth["ring"]["netlist"]["path"])
    os.makedirs(WORK, exist_ok=True)
    t0 = time.time()
    text, stats = reduce(net, auth["ring"]["netlist"]["kit_devices"])
    cone = os.path.join(WORK, "ring_cone.spice")
    with io.open(cone, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("tie: netlist sha256 %s" % hashlib.sha256(open(net, "rb").read()).hexdigest())
    print("tie: reduced in %.0f s: %s" % (time.time() - t0, json.dumps(stats)))
    if a.what == "reduce":
        return 0
    check.load_file("sim", "sim/__init__.py")
    check.load_file("sim.kits", "sim/kits.py")
    spice = check.load_file("sim.spice", "sim/spice.py")
    c = auth["corner"]["ring"]
    node = re.sub(r"\.[tn][0-9]+$", "", START)
    body = deck(cone, stats["ports"], auth["ring"]["tie"]["clksel"], a.ns, START)
    t1 = time.time()
    r = spice.run(c["kit"], {"process_section": c["process_section"], "supply_v": c["supply_v"], "temperature_c": c["temperature_c"]},
                  body, "gateX_tie", cells=False, need=(), timeout=a.timeout)
    print("tie: measures %s" % r.measures)
    if "gx_r5" not in r.measures:
        print("tie: %g ns simulated in %.0f s of wall; fewer than five rising crossings" % (a.ns, time.time() - t1))
        return 1
    wall = time.time() - t1
    per = (r.measures["gx_r5"] - r.measures["gx_r2"]) / 3.0
    print("tie: %g ns simulated in %.0f s of wall (%.2f simulated ns per wall minute); period %.4f ns over rises 2 to 5"
          % (a.ns, wall, a.ns / (wall / 60.0), per * 1e9))
    if a.ring:
        taps = check.measured_fit(auth)[0]
        pred, pred_sha = check.read_prediction(os.path.abspath(a.ring), taps)
        N = auth["ring"]["tie"]["stages"]
        rec = {"netlist_sha256": hashlib.sha256(open(net, "rb").read()).hexdigest(), "prediction_sha256": pred_sha,
               "prediction_from": os.path.relpath(os.path.abspath(a.ring), ROOT).replace(os.sep, "/"),
               "stages": N, "simulated_s": per, "predicted_s": pred[N], "simulated_ns": a.ns, "wall_s": round(wall),
               "what": "the gate's reduced ring (tie.py): the fan-in cone of the head, ideal supplies, coupling to the rest grounded, the ring's fan-out left out"}
        print("tie: the parcel states %.4f ns at %d stages; predicted / simulated %.3f" % (pred[N] * 1e9, N, pred[N] / per))
        if a.keep:
            with io.open(os.path.join(HERE, "controls", "tie.json"), "w", encoding="utf-8", newline="\n") as f:
                json.dump(rec, f, indent=1, sort_keys=True)
                f.write("\n")
            print("tie: kept in calib/gate/controls/tie.json")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
