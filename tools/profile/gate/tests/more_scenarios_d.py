"""The fourth set of scenarios and breaks (gate A, round 6): what the round added. See more_scenarios.py.

    chain_delay_is_held               6: the profile's chain_delay_ps against the gate's chain, both sides, at chain_within_percent
    grid_points_are_held              6: the grid-point part, held for a grid_points kit (every counted entry within the line, at least
                                      four counted a corner), reported for the others, an entry not reached not counted
    grid_neighbour_self_check         6: at the grid points, a neighbouring corner's table must differ by more than the line (NO PASS)
    grid_entries_and_tuning           gridpoint.py: the eight entries, the deck, the tuning of the driver's load (a stand-in simulator)
    libref_thresholds_and_grid_cell   libref.py: the file's own thresholds, the table cell around a point either way round
    gate_writes_no_compiled_file      check.py turns off compiled files before it imports anything of its own

The simulator is never run here; where gridpoint.py would call it, a stand-in models the driven input's transition as a function
of the driver's load. The real decks are shown by the kept runs (controls/) and by the test of control (ii) in test_gate.py.
"""
import copy
import importlib
import os
import re
import sys
import types


def build(h, S, B, scenario, brk, patched, runr, has):
    def judged(fn):
        """A scenario's own exception (not a typing error of a break) is a failure to hold."""
        def wrapped(g):
            try:
                return fn(g)
            except h.TYPING:
                raise
            except Exception:
                return False
        wrapped.__doc__ = fn.__doc__
        return wrapped

    def gp():
        return h.OVERRIDE.get("gridpoint") or importlib.import_module("gridpoint")

    def lr():
        return h.OVERRIDE.get("libref") or importlib.import_module("libref")

    class ChainProfile(h.FakeProfile):
        def __init__(self, gate, chain):
            h.FakeProfile.__init__(self, 1.0)
            self._ref = gate
            self._chain = chain

        def chain_delay_ps(self, corner):
            outer = self
            if outer._chain is None:
                raise RuntimeError("the profile holds no chain_delay_ps")

            class Q(object):
                def value(self):
                    return outer._chain[corner]
            return Q()

    def with_chain_stand_in(fn):
        fake = types.ModuleType("sim.chain")
        fake.chain_delay = lambda kit, corner, scale, name, *a: {"rise_ps": 100.0, "fall_ps": 100.0, "mean_ps": 100.0, "settled_pct": 0.0}
        old = sys.modules.get("sim.chain")
        sys.modules["sim.chain"] = fake
        try:
            return fn()
        finally:
            if old is None:
                sys.modules.pop("sim.chain", None)
            else:
                sys.modules["sim.chain"] = old

    # ------------------------------------------------------------------ 6: chain_delay_ps
    @scenario("chain_delay_is_held")
    @judged
    def s_chain_delay(g):
        """The profile's chain_delay_ps is held to the gate's chain at each corner within chain_within_percent, on both sides; a profile
        without it, or with a value that is no number of ps, fails 6 by name; with no chain line given (a test of another part) nothing is said."""
        k = h.kits_of(g)[:1]
        kid = k[0].id
        gate = {"slow": 100.0, "typical": 100.0, "fast": 100.0}

        def lines_for(chain, chain_line=1.0):
            p = ChainProfile(gate, chain)
            return with_chain_stand_in(lambda: h.run(g, g.check_6, k, {kid: p}, {kid: None}, "t", {kid: "why"}, chain_line))

        def chain_marks(lines):
            if any(m == "FELL" for m, _, _ in lines):
                return ["FELL"]
            return [m for m, n, t in lines if n == "6" and "chain_delay_ps" in t]
        ok = chain_marks(lines_for({c: 100.5 for c in gate})) == ["PASS"] * 3
        ok = ok and chain_marks(lines_for({c: 99.5 for c in gate})) == ["PASS"] * 3
        ok = ok and chain_marks(lines_for({c: 101.5 for c in gate})) == ["FAIL"] * 3
        ok = ok and chain_marks(lines_for({c: 98.5 for c in gate})) == ["FAIL"] * 3
        ok = ok and chain_marks(lines_for({"slow": 100.0, "typical": 100.0, "fast": 103.0})) == ["PASS", "PASS", "FAIL"]
        ok = ok and chain_marks(lines_for({c: 101.5 for c in gate}, 2.0)) == ["PASS"] * 3
        missing = lines_for(None)
        ok = ok and chain_marks(missing) == ["FAIL"] * 3 and has(missing, "6", "FAIL", "holds no chain_delay_ps")
        odd = lines_for({c: float("nan") for c in gate})
        ok = ok and chain_marks(odd) == ["FAIL"] * 3 and has(odd, "6", "FAIL", "is not a number of ps")
        ok = ok and chain_marks(lines_for({c: 0.0 for c in gate})) == ["FAIL"] * 3
        return ok and chain_marks(lines_for({c: 150.0 for c in gate}, None)) == []

    for label, old, new in (
            ("the chain_delay comparison is one-sided", 'say("PASS" if abs(off) <= line else "FAIL", "6", "%s %s: the profile\'s chain_delay_ps',
             'say("PASS" if off <= line else "FAIL", "6", "%s %s: the profile\'s chain_delay_ps'),
            ("the chain_delay is compared with itself", 'off = pct(got, chain_ps)', 'off = pct(got, got)'),
            ("the chain_delay line is ignored", 'say("PASS" if abs(off) <= line else "FAIL", "6", "%s %s: the profile\'s chain_delay_ps',
             'say("PASS" if abs(off) <= 1.0 else "FAIL", "6", "%s %s: the profile\'s chain_delay_ps'),
            ("a profile without chain_delay_ps is not named", 'say("FAIL", "6", "%s %s chain_delay_ps: %s"', 'say("report", "6", "%s %s chain_delay_ps: %s"'),
            ("a chain_delay that is no number of ps is let through", 'if not (math.isfinite(got) and 0.0 < got < 1.0e6):', 'if False:'),
            ("the chain_delay is never compared", 'if chain_line is not None:\n                check_6_chain_delay', 'if False:\n                check_6_chain_delay'),
    ):
        brk(label, "chain_delay_is_held", old, new)

    # ------------------------------------------------------------------ 6: the grid-point part
    def fake_measure(spec):
        """A stand-in for gridpoint.measure: the real eight entries of the corner's file, with SPICE at table x (1 + off/100) and
        reached as spec[(corner process section, index)] says (default: reached, +5 percent)."""
        def measure(kit, corner, lib, inv, name, rules=None):
            spec.setdefault("seen", {})[corner["process_section"]] = lib.path
            if spec.get("raise"):
                raise RuntimeError("the simulator failed")
            es = gp().entries(lib, inv)
            for i, e in enumerate(es):
                off, reached = spec.get((corner["process_section"], i), (5.0, True))
                e.update(reached=reached, unsettled=False, c_drv_ff=1.0, slew_in_ps=e["slew_ps"] * 1.001, tune_pct=0.1,
                         spice_ps=e["table_ps"] * (1.0 + off / 100.0), off_pct=off, decks=2)
            return es
        return measure

    def rules_with(g, **change):
        r = g.grid_rules(h.AUTH)
        r.update(change)
        return r

    def grid_lines(g, kit, against, spec, line=15.0, rules=None):
        return h.run(g, g.check_6_grid, [kit], {kit.id: against}, line, "t", fake_measure(spec), g.CORNERS, rules)

    def corner_marks(lines):
        if any(m == "FELL" for m, _, _ in lines):
            return ["FELL"]
        return [m for m, n, t in lines if n == "6" and "at the table's grid points:" in t]

    @scenario("grid_points_are_held", True)
    @judged
    def s_grid(g):
        """For a kit held at the grid points: every counted entry within the line on both sides, each corner its own line; fewer than four
        counted at a corner fails; an entry not reached is not counted however far off it is, and is named; a kit held to the chain, or
        reported only, gets reports however far off; a failed simulation fails a held kit and is reported for the others."""
        kit = [x for x in h.kits_of(g) if x.id == "ihp-sg13g2"][0]
        ss = kit.a["corners"]["slow"]["process_section"]
        ok = corner_marks(grid_lines(g, kit, "grid_points", {})) == ["PASS"] * 3
        ok = ok and corner_marks(grid_lines(g, kit, "grid_points", {(ss, 2): (16.0, True)})) == ["FAIL", "PASS", "PASS"]
        ok = ok and corner_marks(grid_lines(g, kit, "grid_points", {(ss, 5): (-16.0, True)})) == ["FAIL", "PASS", "PASS"]
        ok = ok and corner_marks(grid_lines(g, kit, "grid_points", {(ss, 5): (14.0, True)})) == ["PASS"] * 3
        three = {(ss, i): (5.0, False) for i in range(5)}
        lines = grid_lines(g, kit, "grid_points", three)
        ok = ok and corner_marks(lines) == ["FAIL", "PASS", "PASS"] and has(lines, "6", "FAIL", "FEWER THAN 4")
        four = {(ss, i): (5.0, False) for i in range(4)}
        ok = ok and corner_marks(grid_lines(g, kit, "grid_points", four)) == ["PASS"] * 3
        far = {(ss, 0): (50.0, False)}
        lines = grid_lines(g, kit, "grid_points", far)
        ok = ok and corner_marks(lines) == ["PASS"] * 3 and has(lines, "6", "report", "NOT COUNTED") and has(lines, "6", "PASS", "7 of 8 entries counted")
        for against in ("chain", None):
            lines = grid_lines(g, kit, against, {(ss, 2): (30.0, True)})
            ok = ok and corner_marks(lines) == ["report"] * 3 and not any(m in ("PASS", "FAIL") for m, n, t in lines)
        ok = ok and set(corner_marks(grid_lines(g, kit, "grid_points", {"raise": True}))) == {"FAIL"}
        ok = ok and set(corner_marks(grid_lines(g, kit, "chain", {"raise": True}))) == {"report"}
        ok = ok and len(corner_marks(grid_lines(g, kit, "chain", {"raise": True}))) == 3
        # the first counted entry is held like the others (round 7, WA6's break 1)
        ok = ok and corner_marks(grid_lines(g, kit, "grid_points", {(ss, 0): (-16.0, True)})) == ["FAIL", "PASS", "PASS"]
        # each corner's entries are read from that corner's own file (WA6's break 4, in the gate's code)
        spec = {}
        grid_lines(g, kit, "grid_points", spec)
        ok = ok and all(spec["seen"].get(kit.a["corners"][c]["process_section"]) == kit.path(c) for c in ("slow", "typical", "fast"))
        # at_least_counted is authority.json's: four counted pass at 4 and fail at 5
        ok = ok and corner_marks(grid_lines(g, kit, "grid_points", four, rules=rules_with(g, at_least_counted=5))) == ["FAIL", "PASS", "PASS"]
        ok = ok and has(grid_lines(g, kit, "grid_points", four, rules=rules_with(g, at_least_counted=5)), "6", "FAIL", "FEWER THAN 5")
        return ok

    for label, old, new in (
            ("the grid comparison is one-sided", 'all(abs(e["off_pct"]) <= line for e in counted)', 'all(e["off_pct"] <= line for e in counted)'),
            ("the grid comparison takes a line of the code's", 'all(abs(e["off_pct"]) <= line for e in counted)', 'all(abs(e["off_pct"]) <= 20.0 for e in counted)'),
            ("three counted entries are enough", 'ok = len(counted) >= least and', 'ok = len(counted) >= 3 and'),
            ("the count's floor is the code's, not authority.json's", 'least = rules["at_least_counted"]', 'least = 4'),
            ("the first counted entry is never held", 'all(abs(e["off_pct"]) <= line for e in counted)', 'all(abs(e["off_pct"]) <= line for e in counted[1:])'),
            ("every corner's grid points are read from the typical file", 'libs = {c: libref.Lib(k.path(c)) for c in CORNERS}', 'libs = {c: libref.Lib(k.path("typical")) for c in CORNERS}'),
            ("an entry not reached is counted", 'counted = [e for e in res if e["reached"]]', 'counted = list(res)'),
            ("no kit is held at the grid points", 'held = against[k.id] == "grid_points"', 'held = False'),
            ("a kit held to the chain is held at the grid points too", 'held = against[k.id] == "grid_points"', 'held = against[k.id] is not None'),
            ("a failed simulation is only reported", 'say("FAIL" if held else "report", "6", "%s %s at the table\'s grid points: %s"',
             'say("report", "6", "%s %s at the table\'s grid points: %s"'),
            ("the grid part's verdict is ignored", 'say("PASS" if ok else "FAIL", "6", text + "; line %g, at least %d counted', 'say("PASS", "6", text + "; line %g, at least %d counted'),
    ):
        brk(label, "grid_points_are_held", old, new)

    @scenario("grid_neighbour_self_check", True)
    @judged
    def s_grid_neighbour(g):
        """At the entries of each corner, the neighbouring corner's same table: on SG13G2 at 15 the smallest difference is over the line
        (a report, no FAIL); a line between the smallest and the largest difference is NO PASS; a slow file that is the typical file
        (control ii's case) is NO PASS; a kit that is not held is never failed; a held kit with no corner read is NO PASS."""
        kit = [x for x in h.kits_of(g) if x.id == "ihp-sg13g2"][0]
        L = lr()
        libs = {c: L.Lib(kit.path(c)) for c in ("slow", "typical", "fast")}
        got = {c: gp().entries(libs[c], kit.inv) for c in libs}
        diffs = []
        for here, there in (("slow", "typical"), ("typical", "slow"), ("typical", "fast"), ("fast", "typical")):
            diffs += [abs(x) for x in gp().neighbour_tables(libs[here], libs[there], kit.inv, got[here])]
        lo, hi = min(diffs), max(diffs)
        nopass = lambda lines: [t for m, n, t in lines if m == "FAIL" and "NO PASS" in t]
        fine = h.run(g, g.check_6_grid_resolving, kit, libs, got, 15.0, True)
        ok = lo > 15.0 and nopass(fine) == [] and has(fine, "6", "report", "smallest difference")
        mid = h.run(g, g.check_6_grid_resolving, kit, libs, got, 0.5 * (lo + hi), True)
        ok = ok and len(nopass(mid)) == 1
        swapped = dict(libs, slow=libs["typical"])
        sgot = dict(got, slow=gp().entries(libs["typical"], kit.inv))
        ok = ok and len(nopass(h.run(g, g.check_6_grid_resolving, kit, swapped, sgot, 15.0, True))) == 1
        ok = ok and nopass(h.run(g, g.check_6_grid_resolving, kit, swapped, sgot, 15.0, False)) == []
        ok = ok and len(nopass(h.run(g, g.check_6_grid_resolving, kit, libs, {}, 15.0, True))) == 1
        # each corner in turn holds the neighbour's entries: only the pair that reads that corner sees it (WA6's break 3)
        for c, other in (("slow", "typical"), ("typical", "fast"), ("fast", "typical")):
            bad = dict(got)
            bad[c] = gp().entries(libs[other], kit.inv)
            ok = ok and len(nopass(h.run(g, g.check_6_grid_resolving, kit, libs, bad, 15.0, True))) == 1
        # the margin is authority.json's: just over lo / 15 makes the fine case NO PASS
        ok = ok and len(nopass(h.run(g, g.check_6_grid_resolving, kit, libs, got, 15.0, True, 1.01 * lo / 15.0))) == 1
        return ok and nopass(h.run(g, g.check_6_grid_resolving, kit, libs, got, 15.0, True, 1.0)) == []

    for label, old, new, target in (
            ("the grid self-check never says NO PASS", 'if held and not abs(dv) > margin * line:', 'if False:', "check.py"),
            ("the self-check's margin is the code's", 'if held and not abs(dv) > margin * line:', 'if held and not abs(dv) > line:', "check.py"),
            ("the self-check drops typical's entries", '    for here, there in (("slow", "typical"), ("typical", "slow"), ("typical", "fast"), ("fast", "typical")):\n        if here not in got:',
             '    for here, there in (("slow", "typical"), ("typical", "slow"), ("fast", "typical")):\n        if here not in got:', "check.py"),
            ("the grid self-check takes the largest difference", 'if best is None or abs(dv) < abs(best[0]):', 'if best is None or abs(dv) > abs(best[0]):', "check.py"),
            ("the grid self-check reads a corner against itself", 'for here, there in (("slow", "typical"), ("typical", "slow"), ("typical", "fast"), ("fast", "typical")):\n        if here not in got:',
             'for here, there in (("slow", "slow"), ("typical", "typical"), ("fast", "fast")):\n        if here not in got:', "check.py"),
            ("a held kit with nothing read passes the self-check", '            say("FAIL", "6", "%s: NO PASS: the neighbour self-check has no corner to read" % k.id)', '            pass', "check.py"),
            ("the neighbour's table is this corner's", 'v = 1000.0 * lib_there.lookup_ns(', 'v = 1000.0 * lib_here.lookup_ns(', "gridpoint.py"),
    ):
        brk(label, "grid_neighbour_self_check", old, new, target)

    # ------------------------------------------------------------------ gridpoint.py
    def model_run(state):
        """A stand-in for sim/spice.run on gridpoint's decks: the driven input's 20-80 time is s0 + k C + q C^2 for the driver's load C,
        where the entry's slew s (read back from the ramp) sets s0 = 1.3 s for an entry under 30 ps (no driver is fast enough) and
        0.4 s otherwise, k = s / 20 per fF and q = s / 400; the delay is the table's entry times 1.03 (the entry is found by its arc,
        from the ramp's direction, and its slew and load)."""
        def run(kit, corner, body, name, cells=True, need=()):
            state["decks"] = state.get("decks", 0) + 1
            state["bodies"].append(body)
            m = {}
            n = 0
            while ("Vg%d " % n) in body:
                ramp = re.search(r"^Vg%d g%d 0 pwl\(0 (\S+) ([0-9.e+-]+)p \S+ ([0-9.e+-]+)p" % (n, n), body, re.M)
                arc = "rise" if ramp.group(1) == "0" else "fall"
                full = float(ramp.group(3)) - float(ramp.group(2))
                s = full * state["span"] / state["derate"]
                cd = re.search(r"^Cd%d a%d 0 ([0-9.e+-]+)f" % (n, n), body, re.M)
                c = float(cd.group(1)) if cd else 0.0
                s0 = 1.3 * s if s < 30.0 else 0.4 * s
                slew = s * state["flat"] if "flat" in state else s0 + (s / 20.0) * c + (s / 400.0) * c * c
                load = float(re.search(r"^Cl%d y%d 0 ([0-9.e+-]+)f" % (n, n), body, re.M).group(1))
                e = min((x for x in state["entries"] if x["arc"] == arc), key=lambda x: abs(x["load_ff"] - load) + abs(x["slew_ps"] - s))
                m["si%d" % n] = slew * state["derate"] * 1e-12
                m["dg%d" % n] = e["table_ps"] * 1.03 * 1e-12
                n += 1
            return types.SimpleNamespace(measures=m, workdir="w")
        return run

    @scenario("grid_entries_and_tuning", True)
    @judged
    def s_gridpoint(g):
        """gridpoint.py: the eight entries (four of cell_rise around s_f, four of cell_fall around s_r, at the fixed point's load), each
        the table's own value at a grid point; the deck (the file's thresholds and derate, a driver and a cell per pair, the load, one
        thread); the tuning, against a stand-in simulator: every reached entry within 1 percent, an entry faster than the driver not
        reached, SPICE against the entry exactly, in at most the decks allowed."""
        G = gp()
        L = lr()
        RULES = g.grid_rules(h.AUTH)
        kit = [x for x in h.kits_of(g) if x.id == "ihp-sg13g2"][0]
        lib = L.Lib(kit.path("slow"))
        inv = kit.inv
        d, sr, sf, load = lib.fixed_point_fo4(inv["cell"], inv["input_pin"], inv["output_pin"])
        es = G.entries(lib, inv)
        ok = len(es) == 8 and [e["arc"] for e in es] == ["rise"] * 4 + ["fall"] * 4
        ok = ok and [e["table"] for e in es] == ["cell_rise"] * 4 + ["cell_fall"] * 4
        for e in es:
            s_in = sf if e["arc"] == "rise" else sr
            ok = ok and abs(e["fixed_slew_ps"] - s_in) < 1e-9 and abs(e["fixed_load_ff"] - load) < 1e-9
            want = 1000.0 * lib.lookup_ns(inv["cell"], inv["output_pin"], inv["input_pin"], e["table"], e["slew_ps"] / 1000.0, e["load_ff"] / 1000.0)
            ok = ok and abs(want - e["table_ps"]) < 1e-9
        for arc in ("rise", "fall"):
            sl = sorted(set(e["slew_ps"] for e in es if e["arc"] == arc))
            ld = sorted(set(e["load_ff"] for e in es if e["arc"] == arc))
            s_in = sf if arc == "rise" else sr
            ok = ok and len(sl) == 2 and len(ld) == 2 and sl[0] <= s_in <= sl[1] and ld[0] <= load <= ld[1]
        # the deck, with thresholds that are not the usual ones, so that each is seen where it goes
        th = {"input_threshold_pct_rise": 45.0, "input_threshold_pct_fall": 55.0, "output_threshold_pct_rise": 40.0, "output_threshold_pct_fall": 60.0,
              "slew_lower_threshold_pct_rise": 10.0, "slew_lower_threshold_pct_fall": 30.0, "slew_upper_threshold_pct_rise": 90.0,
              "slew_upper_threshold_pct_fall": 70.0, "slew_derate_from_library": 0.5}
        body, need = G.deck("ihp-sg13g2", th, [(es[0], 2.0), (es[4], 0.0)])
        lines = body.split("\n")
        ok = ok and need == ["si0", "dg0", "si1", "dg1"] and lines[-3:] == [".control", "set num_threads=1", ".endc"]
        # the time step is the finest of the pairs' (WA6's break 2): two pairs whose own steps differ
        fine = min(min(e["slew_ps"], abs(e["table_ps"])) for e in (es[0], es[3])) / 50.0
        coarse = max(min(e["slew_ps"], abs(e["table_ps"])) for e in (es[0], es[3])) / 50.0
        tran = [l for l in G.deck("ihp-sg13g2", th, [(es[0], 0.0), (es[3], 0.0)])[0].split("\n") if l.startswith(".tran ")]
        ok = ok and coarse > 2.0 * fine
        ok = ok and len(tran) == 1 and abs(float(tran[0].split()[1].rstrip("p")) / fine - 1.0) < 1e-3
        ok = ok and ".meas tran si0 trig v(a0) val='0.7*vdd' fall=1 targ v(a0) val='0.3*vdd' fall=1" in lines
        ok = ok and ".meas tran si1 trig v(a1) val='0.1*vdd' rise=1 targ v(a1) val='0.9*vdd' rise=1" in lines
        ok = ok and ".meas tran dg0 trig v(a0) val='0.55*vdd' fall=1 targ v(y0) val='0.4*vdd' rise=1" in lines
        ok = ok and ".meas tran dg1 trig v(a1) val='0.45*vdd' rise=1 targ v(y1) val='0.6*vdd' fall=1" in lines
        ok = ok and "Cd0 a0 0 2f" in lines and not any(l.startswith("Cd1 ") for l in lines)
        ok = ok and ("Cl0 y0 0 %.6gf" % es[0]["load_ff"]) in lines and ("Cl1 y1 0 %.6gf" % es[4]["load_ff"]) in lines
        ok = ok and sum(1 for l in lines if l.startswith("X")) == 4 and any(l.startswith("Xp0 g0 a0 ") or l.startswith("Xp0 a0 g0 ") for l in lines)
        ramp0 = re.search(r"^Vg0 g0 0 pwl\(0 0 ([0-9.e+-]+)p 0 ([0-9.e+-]+)p \{vdd\}\)$", body, re.M)
        ramp1 = re.search(r"^Vg1 g1 0 pwl\(0 \{vdd\} ([0-9.e+-]+)p \{vdd\} ([0-9.e+-]+)p 0\)$", body, re.M)
        ok = ok and ramp0 is not None and ramp1 is not None
        ok = ok and abs((float(ramp0.group(2)) - float(ramp0.group(1))) - es[0]["slew_ps"] * 0.5 / 0.4) < 1e-3 * es[0]["slew_ps"]
        ok = ok and abs((float(ramp1.group(2)) - float(ramp1.group(1))) - es[4]["slew_ps"] * 0.5 / 0.8) < 1e-3 * es[4]["slew_ps"]
        # simulate divides by the derate
        state = {"bodies": [], "span": 0.4, "derate": 0.5, "entries": es}
        got = G.simulate("ihp-sg13g2", {}, th, [(es[0], 2.0)], "x", model_run(state))
        s0 = es[0]["slew_ps"]
        want = 1.3 * s0 + (s0 / 20.0) * 2.0 + (s0 / 400.0) * 4.0 if s0 < 30.0 else 0.4 * s0 + (s0 / 20.0) * 2.0 + (s0 / 400.0) * 4.0
        ok = ok and abs(got[0][0] - want) < 1e-6 * want and abs(got[0][1] - 1.03 * es[0]["table_ps"]) < 1e-6 * es[0]["table_ps"]
        # the tuning, with the file's own thresholds (20/80, derate 1 on SG13G2)
        state = {"bodies": [], "span": 0.6, "derate": 1.0, "entries": es}
        with patched(lib, thresholds=lambda: {"input_threshold_pct_rise": 50.0, "input_threshold_pct_fall": 50.0, "output_threshold_pct_rise": 50.0,
                                               "output_threshold_pct_fall": 50.0, "slew_lower_threshold_pct_rise": 20.0, "slew_lower_threshold_pct_fall": 20.0,
                                               "slew_upper_threshold_pct_rise": 80.0, "slew_upper_threshold_pct_fall": 80.0, "slew_derate_from_library": 1.0}):
            res = G.measure("ihp-sg13g2", {}, lib, inv, "x", model_run(state), rules=RULES)
        fast = [r for r in res if r["slew_ps"] < 30.0]
        slow = [r for r in res if r["slew_ps"] >= 30.0]
        ok = ok and len(fast) == 4 and len(slow) == 4
        ok = ok and all(r["reached"] is False and r["c_drv_ff"] == 0.0 and r["unsettled"] is False for r in fast)
        ok = ok and all(r["reached"] is True and abs(r["tune_pct"]) <= 1.0 and r["c_drv_ff"] > 0.0 for r in slow)
        ok = ok and all(abs(r["off_pct"] - 3.0) < 1e-6 for r in res)
        ok = ok and 1 < state["decks"] <= 1 + RULES["rounds"] and res[0]["decks"] == state["decks"]
        # a driver whose edge is 3 percent slower than every entry whatever its load: nothing is within 1 percent, nothing reached
        flat = {"bodies": [], "span": 0.6, "derate": 1.0, "entries": es, "flat": 1.03}
        with patched(lib, thresholds=lambda: {"input_threshold_pct_rise": 50.0, "input_threshold_pct_fall": 50.0, "output_threshold_pct_rise": 50.0,
                                               "output_threshold_pct_fall": 50.0, "slew_lower_threshold_pct_rise": 20.0, "slew_lower_threshold_pct_fall": 20.0,
                                               "slew_upper_threshold_pct_rise": 80.0, "slew_upper_threshold_pct_fall": 80.0, "slew_derate_from_library": 1.0}):
            res = G.measure("ihp-sg13g2", {}, lib, inv, "x", model_run(flat), rules=RULES)
            ok = ok and all(r["reached"] is False for r in res)
            # authority.json's tolerance decides it: at 5 percent the same driver reaches every entry
            res = G.measure("ihp-sg13g2", {}, lib, inv, "x", model_run(dict(flat, bodies=[])), rules=dict(RULES, tune_within_percent=5.0))
            ok = ok and all(r["reached"] is True for r in res)
            # rounds: with none after the sweep some slow entry is not settled, and an unsettled entry is not counted (WA6's break 5)
            res = G.measure("ihp-sg13g2", {}, lib, inv, "x", model_run({"bodies": [], "span": 0.6, "derate": 1.0, "entries": es}), rules=dict(RULES, rounds=0))
            slow0 = [r for r in res if r["slew_ps"] >= 30.0]
            ok = ok and any(r["unsettled"] for r in slow0) and all(r["reached"] is False for r in slow0 if r["unsettled"])
            # sweep: two tiny loads and no rounds reach nothing slow; the authority's sweep and rounds reached all four (above)
            res = G.measure("ihp-sg13g2", {}, lib, inv, "x", model_run({"bodies": [], "span": 0.6, "derate": 1.0, "entries": es}), rules=dict(RULES, rounds=0, sweep=[0.0, 0.001]))
            ok = ok and all(r["reached"] is False for r in res if r["slew_ps"] >= 30.0)
            try:
                G.measure("ihp-sg13g2", {}, lib, inv, "x", model_run(dict(flat, bodies=[])))
                ok = False
            except ValueError:
                pass
        return ok

    for label, old, new in (
            ("the tuning's tolerance is the code's", 'if abs(best[1] / target - 1.0) * 100.0 <= tune_within:', 'if abs(best[1] / target - 1.0) * 100.0 <= 5.0:'),
            ("the rounds are the code's", 'for rnd in range(rounds):', 'for rnd in range(6):'),
            ("the sweep is the code's", 'pairs = [(es[i], guess[i] * f) for i in range(len(es)) for f in sweep]', 'pairs = [(es[i], guess[i] * f) for i in range(len(es)) for f in (0.0, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0, 5.0)]'),
            ("measure runs without the gate's rules", 'raise ValueError("gridpoint.measure needs the gate', 'return [] or ValueError("gridpoint.measure needs the gate'),
            ("the grid deck's time step is the coarsest of its pairs", 'step = s if step is None else min(step, s)', 'step = s if step is None else max(step, s)'),
            ("unsettled entries are counted", 'r.update(reached=False, c_drv_ff=best[0], slew_in_ps=best[1], spice_ps=best[2], unsettled=True)',
             'r.update(reached=True, c_drv_ff=best[0], slew_in_ps=best[1], spice_ps=best[2], unsettled=True)'),
            ("an entry the driver cannot reach is said to be reached", 'if t[0][0] == 0.0 and t[0][1] > target:', 'if False:'),
            ("the measured transition is not divided by the derate", ' * 1e12 / th["slew_derate_from_library"], ', ' * 1e12, '),
            ("the driver's ramp ignores the derate", 'full = e["slew_ps"] * th["slew_derate_from_library"] / span', 'full = e["slew_ps"] / span'),
            ("the falling input's transition is measured between the rising thresholds", 'ein, eout, lo_k, hi_k = "fall", "rise", "slew_lower_threshold_pct_fall", "slew_upper_threshold_pct_fall"',
             'ein, eout, lo_k, hi_k = "fall", "rise", "slew_lower_threshold_pct_rise", "slew_upper_threshold_pct_rise"'),
            ("the delay is taken at half the supply whatever the file says", 'in_th / 100.0, ein, n, out_th / 100.0, eout', '0.5, ein, n, 0.5, eout'),
            ("the cell drives no load of the entry's", '"Cl%d y%d 0 %.6gf" % (n, n, e["load_ff"])', '"Cl%d y%d 0 %.6gf" % (n, n, 1.0)'),
            ("a rising output is taken at the rising input's slew", 's_in = sf if arc == "rise" else sr', 's_in = sr if arc == "rise" else sf'),
            ("SPICE is compared in percent of itself", '/ abs(e["table_ps"])\n', '/ abs(r["spice_ps"])\n'),
            ("the delay is not the entry's table", 'for arc, table, _tr in ARCS:', 'for arc, table, _tr in reversed(ARCS):'),
    ):
        brk(label, "grid_entries_and_tuning", old, new, "gridpoint.py")

    # ------------------------------------------------------------------ libref.py: thresholds and the grid cell
    def mini(header, exchanged=False):
        v1, v2 = ("total_output_net_capacitance", "input_net_transition") if exchanged else ("input_net_transition", "total_output_net_capacitance")
        i1, i2 = ("10, 20, 30", "1, 2, 3") if exchanged else ("1, 2, 3", "10, 20, 30")
        rows = ["1.0, 4.0, 7.0", "2.0, 5.0, 8.0", "3.0, 6.0, 9.5"] if exchanged else ["1.0, 2.0, 3.0", "4.0, 5.0, 6.0", "7.0, 8.0, 9.5"]
        out = ["library (t) {"] + header + ["  lu_table_template (T2) {", "    variable_1 : %s;" % v1, "    variable_2 : %s;" % v2,
                                            '    index_1 ("%s");' % i1, '    index_2 ("%s");' % i2, "  }", "  cell (inv) {",
                                            "    slew_derate_from_library : 0.25;", "    pin (A) {", "      capacitance : 0.5;", "    }", "    pin (Y) {",
                                            "      timing () {", '        related_pin : "A";', "        cell_rise (T2) {",
                                            '          index_1 ("%s");' % i1, '          index_2 ("%s");' % i2, "          values ( \\"]
        for n, row in enumerate(rows):
            out.append('            "%s"%s' % (row, ", \\" if n < len(rows) - 1 else " \\"))
        return out + ["          );", "        }", "      }", "    }", "  }", "}", ""]

    HEADER = ["  input_threshold_pct_rise : 50;", "  input_threshold_pct_fall : 50.0;", '  output_threshold_pct_rise : "40";',
              "  output_threshold_pct_fall : 60;", "  slew_lower_threshold_pct_rise : 10;", "  slew_lower_threshold_pct_fall : 20;",
              "  slew_upper_threshold_pct_rise : 90;", "  slew_upper_threshold_pct_fall : 80;", "  slew_derate_from_library : 0.6;"]

    @scenario("libref_thresholds_and_grid_cell")
    @judged
    def s_thresholds(g):
        """libref reads each threshold once from the library's header (quoted or not), not from inside a cell, and refuses one absent or
        twice; grid_cell gives the four entries around a point, slew-major, whichever way round the template has the axes, the last interval
        at the last entry, and refuses a point outside."""
        L = lr()

        def lib(lines):
            x = L.Lib.__new__(L.Lib)
            x.lines, x._tables, x.path = lines, {}, "mem"
            return x
        th = lib(mini(HEADER)).thresholds()
        ok = th == {"input_threshold_pct_rise": 50.0, "input_threshold_pct_fall": 50.0, "output_threshold_pct_rise": 40.0, "output_threshold_pct_fall": 60.0,
                    "slew_lower_threshold_pct_rise": 10.0, "slew_lower_threshold_pct_fall": 20.0, "slew_upper_threshold_pct_rise": 90.0,
                    "slew_upper_threshold_pct_fall": 80.0, "slew_derate_from_library": 0.6}

        def refused(header):
            try:
                lib(mini(header)).thresholds()
            except LookupError:
                return True
            return False
        ok = ok and refused(HEADER[:-1]) and refused(HEADER + ["  input_threshold_pct_rise : 50;"]) and refused(HEADER[1:])
        for exchanged in (False, True):
            x = lib(mini(HEADER, exchanged))
            cell = x.grid_cell("inv", "Y", "A", "cell_rise", 2.5, 15.0)
            ok = ok and [(a, b, c) for a, b, c in cell] == [(2.0, 10.0, 4.0), (2.0, 20.0, 5.0), (3.0, 10.0, 7.0), (3.0, 20.0, 8.0)]
            ok = ok and x.grid_cell("inv", "Y", "A", "cell_rise", 1.0, 10.0) == [(1.0, 10.0, 1.0), (1.0, 20.0, 2.0), (2.0, 10.0, 4.0), (2.0, 20.0, 5.0)]
            ok = ok and x.grid_cell("inv", "Y", "A", "cell_rise", 3.0, 30.0) == [(2.0, 20.0, 5.0), (2.0, 30.0, 6.0), (3.0, 20.0, 8.0), (3.0, 30.0, 9.5)]
            for pt in ((0.5, 15.0), (3.5, 15.0), (2.0, 5.0), (2.0, 35.0)):
                try:
                    x.grid_cell("inv", "Y", "A", "cell_rise", *pt)
                    ok = False
                except ValueError:
                    pass
        return ok

    for label, old, new in (
            ("a threshold given twice is taken", 'raise LookupError("the library header holds %s %d times" % (name, len(hits)))', 'hits = hits or [0.0]'),
            ("a threshold inside a cell is read as the library's", 'for l in lines[:first]) if m]', 'for l in lines) if m]'),
            ("a quoted threshold is not read", '\\s*:\\s*\\"?([-+0-9.eE]+)\\"?\\s*;', '\\s*:\\s*([-+0-9.eE]+)\\s*;'),
            ("an exchanged table's values are read in file order", 'sl, ld, at = i2, i1, (lambda a, b: rows[b][a])', 'sl, ld, at = i2, i1, (lambda a, b: rows[a][b])'),
            ("the last entry of an axis falls off the table", 'a = min(len(sl) - 2, bisect.bisect_right(sl, slew_ns) - 1)', 'a = bisect.bisect_right(sl, slew_ns) - 1'),
            ("a point outside is given a cell", 'if not (sl[0] <= slew_ns <= sl[-1] and ld[0] <= load_pf <= ld[-1]):\n            raise ValueError("outside the table")\n        a = min',
             'if False:\n            raise ValueError("outside the table")\n        a = min'),
    ):
        brk(label, "libref_thresholds_and_grid_cell", old, new, "libref.py")

    # ------------------------------------------------------------------ no compiled files
    @scenario("gate_writes_no_compiled_file")
    @judged
    def s_no_pyc(g):
        """The gate's text turns compiled files off before it imports its own reader: run with them on, they are off afterwards."""
        saved = sys.dont_write_bytecode
        try:
            sys.dont_write_bytecode = False
            mod = types.ModuleType("check_no_pyc")
            mod.__file__ = h.CHECK
            exec(compile(g.__source__, h.CHECK, "exec"), mod.__dict__)
            src = g.__source__
            return sys.dont_write_bytecode is True and src.index("sys.dont_write_bytecode = True") < src.index("\nimport libref")
        finally:
            sys.dont_write_bytecode = saved

    brk("the gate writes compiled files", "gate_writes_no_compiled_file", 'sys.dont_write_bytecode = True\n', 'sys.dont_write_bytecode = False\n')

    # ------------------------------------------------------------------ round 7: every Python child with -I -B
    @scenario("every_python_child_is_isolated")
    @judged
    def s_children(g):
        """Every Python process the gate starts (check.py, and toolworker.py which runs the tool's code) is started with -I -B: read
        from the text, each `[sys.executable` is followed by "-I", "-B"; and the environment check is started so (a stand-in run)."""
        import io as _io
        with _io.open(os.path.join(h.GATE, "toolworker.py"), encoding="utf-8") as f:
            texts = [g.__source__, f.read()]
        starts = [t[m.end():m.end() + 12] for t in texts for m in re.finditer(r"\[sys\.executable, ", t)]
        ok = len(starts) >= 3 and all(x == '"-I", "-B", ' for x in starts)
        seen = []

        class Done(object):
            returncode = 0
            stdout = b"ENVIRONMENT: as pinned\n"
        with patched(g.subprocess, run=lambda cmd, *a, **k: (seen.append(list(cmd)), Done())[1]):
            runr(g, g.check_env)
        return ok and len(seen) == 1 and seen[0][1:3] == ["-I", "-B"]

    brk("the environment check runs without -B", "every_python_child_is_isolated",
        '[sys.executable, "-I", "-B", os.path.join(ROOT, "env", "inside.py"), "check"]', '[sys.executable, "-I", os.path.join(ROOT, "env", "inside.py"), "check"]')

    # ------------------------------------------------------------------ round 7: each arc of the chain against Liberty, a report
    @scenario("chain_arcs_are_reported")
    @judged
    def s_arcs(g):
        """Each arc of the chain is printed against its own Liberty figure at the fixed point, as a report with no line, whatever
        the difference: the rising stage against cell_rise(s_f, L), the falling against cell_fall(s_r, L)."""
        L = lr()
        ok = True
        for kit in h.kits_of(g):
            lib = L.Lib(kit.path("typical"))
            inv = kit.inv
            _d, sr, sf, load = lib.fixed_point_fo4(inv["cell"], inv["input_pin"], inv["output_pin"])
            rise = 1000.0 * lib.lookup_ns(inv["cell"], inv["output_pin"], inv["input_pin"], "cell_rise", sf / 1000.0, load / 1000.0)
            fall = 1000.0 * lib.lookup_ns(inv["cell"], inv["output_pin"], inv["input_pin"], "cell_fall", sr / 1000.0, load / 1000.0)
            r = {"rise_ps": rise * 1.5, "fall_ps": fall * 0.7}
            _ret, lines = runr(g, g.check_6_arcs, kit, "typical", r)
            mine = [(m, t) for m, n, t in lines if n == "6"]
            ok = ok and len(mine) == 1 and mine[0][0] == "report" and "(+50.0 percent)" in mine[0][1] and "(-30.0 percent)" in mine[0][1]
        return ok

    for label, old, new in (
            ("the rising arc is read against cell_fall", '"cell_rise", sf / 1000.0, load / 1000.0)\n        fall', '"cell_fall", sf / 1000.0, load / 1000.0)\n        fall'),
            ("the falling arc is taken at the falling slew", '"cell_fall", sr / 1000.0, load / 1000.0)', '"cell_fall", sf / 1000.0, load / 1000.0)'),
            ("the arcs carry a line", 'say("report", "6", "%s %s: each arc against Liberty', 'say("FAIL", "6", "%s %s: each arc against Liberty'),
    ):
        brk(label, "chain_arcs_are_reported", old, new)

    # ------------------------------------------------------------------ round 7: the gate's own values, from authority.json
    @scenario("grid_rules_from_authority")
    @judged
    def s_rules(g):
        """The values that decide the grid-point part are read from authority.json's grid_points, each with its reason and who decided
        it; a file without grid_points, without any one of them, without its reason or decider, or with a value the code cannot use
        is refused; main refuses such a file before anything runs."""
        r = g.grid_rules(h.AUTH)
        ok = r == {k: h.AUTH["grid_points"][k]["value"] for k in g.GRID_RULES} and set(g.GRID_RULES) == {
            "at_least_counted", "tune_within_percent", "self_check_margin", "rounds", "sweep"}

        def refused(mutate):
            a = copy.deepcopy(h.AUTH)
            mutate(a)
            try:
                g.grid_rules(a)
            except ValueError:
                return True
            return False
        ok = ok and refused(lambda a: a.pop("grid_points"))
        for key in g.GRID_RULES:
            ok = ok and refused(lambda a: a["grid_points"].pop(key))
            ok = ok and refused(lambda a: a["grid_points"][key].pop("reason"))
            ok = ok and refused(lambda a: a["grid_points"][key].pop("decided_by"))
            ok = ok and refused(lambda a: a["grid_points"][key].pop("value"))
        for key, bad in (("at_least_counted", 0), ("at_least_counted", 9), ("at_least_counted", 4.5), ("tune_within_percent", 0),
                         ("self_check_margin", -1), ("rounds", -1), ("sweep", [0.5, 1.0]), ("sweep", [0.0, 2.0, 1.0]), ("sweep", [0.0])):
            ok = ok and refused(lambda a: a["grid_points"][key].update(value=bad))
        real_read = g.read_json

        def read(path):
            d = real_read(path)
            if path.endswith("authority.json"):
                d = copy.deepcopy(d)
                d.pop("grid_points")
            return d
        def went_on(*a, **k):
            raise RuntimeError("the gate went on past its rules")
        with patched(g, read_json=read, freeze=went_on):
            code, lines = runr(g, g.main, ["--only", "1b", "--work", os.path.join(h.ROOT, "build", "gateA_rules_test")])
        return ok and code == 1 and has(lines, "run", "FAIL", "grid_points")

    for label, old, new in (
            ("a rule's reason is not required", 'or not e.get("reason") or not e.get("decided_by")', 'or not e.get("decided_by")'),
            ("a rule's decider is not required", ' or not e.get("decided_by"):', ':'),
            ("a file without grid_points is taken", 'raise ValueError("authority.json has no grid_points', 'return {} or ValueError("authority.json has no grid_points'),
            ("a floor of 0 counted entries is taken", 'and 1 <= out["at_least_counted"] <= 8', 'and 0 <= out["at_least_counted"] <= 8'),
            ("a sweep that does not start at 0 is taken", ' and sw[0] == 0 and', ' and'),
            ("main goes on without the rules", '        say("FAIL", "run", str(exc))\n        emit("GATE A: NOT PASSED")\n        return 1\n    pdk',
             '        rules = None\n    pdk'),
    ):
        brk(label, "grid_rules_from_authority", old, new)
