"""write_profile.py's figures against the kits' own files, read here another way; its chain's deck against gate A's
README's definition, written with sim/kits.py's own instance lines; its JSON against spec/profile.py and against the
committed profiles/<kit>.json.

What these tests do not run: the simulator. The chain's deck is checked as text, and the arithmetic on its
measurements with a stand-in for sim/spice.py; the simulated figures themselves are held by gate A (check 6, within
1.0 percent of the gate's own chain; check 4c, byte for byte). ProfileFigures and Chain run in the image only
(PDK_ROOT); LefForms, FixedPointBounds and CommandRefusals (PA2's, the second round) need no kit: the last two stand
in for the kit's tables and files with small ones written here, whose values PA2 worked by hand.
"""
import decimal
import hashlib
import io
import json
import math
import os
import re
import shutil
import tempfile
import unittest

import pa_common as C


def manifest(kit):
    """{path under the kit's root: sha256} from env/manifests/<kit>.txt (sha256, size, path on each line)."""
    out = {}
    with io.open(os.path.join(C.ROOT, "env", "manifests", kit + ".txt"), encoding="utf-8") as f:
        for line in f:
            parts = line.split()
            if len(parts) == 3:
                out[parts[2]] = parts[0]
    return out


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


LEF_KEYS = (("min_width_um", r"WIDTH", 1, "um"), ("min_space_um", r"SPACING", 1, "um"), ("thickness_um", r"THICKNESS", 1, "um"),
            ("sheet_resistance_ohm_sq", r"RESISTANCE\s+RPERSQ", 1, "ohm/sq"), ("area_cap_af_um2", r"CAPACITANCE\s+CPERSQDIST", 10 ** 6, "aF/um2"),
            ("edge_cap_af_um", r"EDGECAPACITANCE", 10 ** 6, "aF/um"))


def lef_routing(text):
    """[(layer, {key: (value, unit)})] for each routing layer, read line by line: quoted strings and '#' comments taken
    out, a block from a line that is only `LAYER name` to the line `END name`, its TYPE ROUTING, and each figure from a
    line that is only that statement and one number. A statement over two lines is not read here (the tool reads it;
    the two then differ and the test fails)."""
    body = re.sub(r'"[^"]*"', '""', text)
    body = "\n".join(line.split("#", 1)[0] for line in body.split("\n"))
    out = []
    for m in re.finditer(r"(?m)^[ \t]*LAYER[ \t]+(\S+)[ \t]*$", body):
        name = m.group(1)
        end = re.compile(r"(?m)^[ \t]*END[ \t]+%s[ \t]*$" % re.escape(name)).search(body, m.end())
        block = body[m.end():end.start()]
        if not re.search(r"(?m)^[ \t]*TYPE[ \t]+ROUTING[ \t]*;[ \t]*$", block):
            continue
        figs = {}
        for key, pat, factor, unit in LEF_KEYS:
            got = re.findall(r"(?m)^[ \t]*%s[ \t]+([-+0-9.eE]+)[ \t]*;[ \t]*$" % pat, block)
            if got:
                if len(set(decimal.Decimal(g) for g in got)) != 1:
                    raise AssertionError("%s gives %s as %r" % (name, key, got))
                figs[key] = (float(decimal.Decimal(got[0]) * factor), unit)
        out.append((name, figs))
    return out


def lef_units_are_pf_and_ohm(text):
    m = re.search(r"(?ms)^\s*UNITS\b(.*?)^\s*END\s+UNITS\b", text)
    if not m:
        return True
    for kind, unit in (("CAPACITANCE", "PICOFARADS"), ("RESISTANCE", "OHMS")):
        u = re.search(r"(?m)^\s*%s\s+(\S+)\s+(\S+)\s*;" % kind, m.group(1))
        if u and (u.group(1) != unit or decimal.Decimal(u.group(2)) != 1):
            return False
    return True


def subckt_models(netlist, cell):
    """{'n': model, 'p': model} of the cell's .subckt: each line that begins with M or X, its sixth word that has no '=';
    n or p by the model's name (nmos, nfet; pmos, pfet)."""
    m = re.search(r"(?ims)^[ \t]*\.subckt[ \t]+%s[ \t].*?$(.*?)^[ \t]*\.ends" % re.escape(cell), netlist)
    out = {}
    for line in m.group(1).splitlines():
        words = [w for w in line.split() if "=" not in w]
        if not words or words[0][0].upper() not in "MX" or words[0].startswith("+"):
            continue
        model = words[5]
        low = model.lower()
        kind = "n" if ("nmos" in low or "nfet" in low) else "p" if ("pmos" in low or "pfet" in low) else None
        if kind is None or kind in out:
            raise AssertionError("%s: device line %r" % (cell, line))
        out[kind] = model
    return out


def second_fixed_point(path, cell):
    """The contract's delay worked with the second reader: L = 4 x the input's capacitance; s_r = rise_transition(s_f, L),
    s_f = fall_transition(s_r, L), from the smallest slew entry until it stands still; the mean of cell_rise(s_f, L)
    and cell_fall(s_r, L)."""
    two = C.second()
    S = two.SecondLibrary(path)
    pins = S.pins(cell)
    inp = [p for p, (d, _) in pins.items() if d == "input"][0]
    out = [p for p, (d, _) in pins.items() if d == "output"][0]
    load = float(4 * S.pin_capacitance_ff(cell, inp))
    tabs = dict((t, S.table(cell, out, inp, t)) for t in C.TABLES)

    def at(t, s):
        variables, axes, values = tabs[t]
        return float(two.interpolate(variables, axes, values, s, load))

    variables, axes, _ = tabs["fall_transition"]
    sf = float(axes[variables.index(two.SLEW)][0])
    sr = at("rise_transition", sf)
    for _ in range(500):
        sf2 = at("fall_transition", sr)
        sr2 = at("rise_transition", sf2)
        done = abs(sf2 - sf) <= 1e-13 * sf and abs(sr2 - sr) <= 1e-13 * sr
        sf, sr = sf2, sr2
        if done:
            break
    return 0.5 * (at("cell_rise", sf) + at("cell_fall", sr)), float(load / 4)


def expected_chain_instances(kit, kits):
    """The chain's 117 instance lines, from gate A's README's words ("The chain, defined"), each written by sim/kits.py's
    inverter(): drivers d<i> from n<i> to n<i+1> (i 0..8); on each n<i+1> three copies l<i>_<j> to x<i>_<j>; on each
    x<i>_<j> three copies m<i>_<j>_<q> to y<i>_<j>_<q>, which drive nothing."""
    lines = []
    for i in range(9):
        lines.append(kits.inverter(kit, "d%d" % i, "n%d" % i, "n%d" % (i + 1), "vdd", "vss"))
        for j in range(3):
            lines.append(kits.inverter(kit, "l%d_%d" % (i, j), "n%d" % (i + 1), "x%d_%d" % (i, j), "vdd", "vss"))
            for q in range(3):
                lines.append(kits.inverter(kit, "m%d_%d_%d" % (i, j, q), "x%d_%d" % (i, j), "y%d_%d_%d" % (i, j, q), "vdd", "vss"))
    return lines


class FakeSpice(object):
    """sim/spice.py's run(), standing in: records each call, answers each stage in seconds."""

    class Result(object):
        def __init__(self, measures):
            self.measures = measures

    def __init__(self, stages_s):
        self.stages_s = stages_s
        self.calls = []

    def run(self, kit, corner, body, name, cells=True, seed=None, need=(), timeout=600):
        self.calls.append({"kit": kit, "corner": dict(corner), "body": body, "name": name, "cells": cells, "need": tuple(need)})
        return FakeSpice.Result(dict(("stage%d" % k, v) for k, v in self.stages_s.items()))


STAGES = {1: 101e-12, 2: 79e-12, 3: 100.5e-12, 4: 80.2e-12, 5: 100e-12, 6: 80e-12, 7: 99.9e-12, 8: 81e-12}
# The settledness (gate A's README: how far stages 3, 4 and 7 are from the figure's stages 5 and 6), worked by PA2: the
# largest of |d3 - d5| / d5, |d7 - d5| / d5 and |d4 - d6| / d6, in percent. Each set makes another term the largest.
#   STAGES:              0.5/100 = 0.5 %,  0.1/100 = 0.1 %,  0.2/80 = 0.25 %   -> 0.5  (stage 3's)
#   stage 7 at 101.5 ps: 0.5 %,            1.5/100 = 1.5 %,  0.25 %            -> 1.5  (stage 7's)
#   stage 4 at 81.6 ps:  0.5 %,            0.1 %,            1.6/80 = 2.0 %    -> 2.0  (stage 4's)
# Read from stage 8 in place of 7 (WPA-B3), the first set gives |81 - 100| / 100 = 19.0 %.
SETTLED = ((STAGES, 0.5), (dict(list(STAGES.items()) + [(7, 101.5e-12)]), 1.5), (dict(list(STAGES.items()) + [(4, 81.6e-12)]), 2.0))


class ProfileFigures(unittest.TestCase):
    built = None

    fault = None

    @classmethod
    def setUpClass(cls):
        cls.wp = C.tool("write_profile")
        if C.PDK and os.path.isdir(C.PDK):
            try:
                cls.built = dict((kit, cls.wp.build(kit, C.PDK, chain=False)) for kit in C.KITS)
            except Exception as exc:
                # judged in setUp, as a failed assertion of each test, not as an error of the class
                cls.fault = "build() raised %s: %s" % (type(exc).__name__, exc)

    def setUp(self):
        C.need_pdk(self)
        if self.fault:
            self.fail(self.fault)

    def test_corners_are_the_contract_and_each_file_says_so(self):
        two = C.second()
        for kit, p in sorted(self.built.items()):
            self.assertEqual(p["kit"], kit)
            self.assertEqual(p["schema_version"], 1)
            self.assertEqual(sorted(p["corners"]), sorted(C.CORNERS))
            for c in C.CORNERS:
                section, v, t = C.CONTRACT[kit][c]
                got = p["corners"][c]
                self.assertEqual((got["process_section"], got["supply_v"], got["temperature_c"]), (section, v, t), "%s %s" % (kit, c))
                S = two.SecondLibrary(C.timing_path(kit, c))
                self.assertEqual(float(S.header_number("nom_voltage")), v, "%s %s header" % (kit, c))
                self.assertEqual(float(S.header_number("nom_temperature")), t, "%s %s header" % (kit, c))
            self.assertEqual(p["supplies"]["core_v"]["value"], C.CONTRACT[kit]["typical"][1])
            self.assertEqual(p["supplies"]["core_v"]["unit"], "V")

    def test_files_are_the_kits_with_their_manifest_hashes(self):
        for kit, p in sorted(self.built.items()):
            k = C.KITS[kit]
            want = ["%s/%s" % (k["lib_dir"], k["files"][c]) for c in C.CORNERS] + [k["lef"], k["spice"]]
            self.assertEqual([f["path"] for f in p["files"]], want, kit)
            man = manifest(kit)
            for f in p["files"]:
                path = os.path.join(C.PDK, kit, f["path"])
                self.assertEqual(f["sha256"], sha256(path), "%s %s: the file's own hash" % (kit, f["path"]))
                self.assertEqual(f["sha256"], man.get(f["path"]), "%s %s: the manifest's hash" % (kit, f["path"]))
                self.assertTrue(f["role"])

    def test_reference_inverter(self):
        kits = C.load_path("pa_sim_kits", os.path.join(C.ROOT, "sim", "kits.py"))
        two = C.second()
        for kit, p in sorted(self.built.items()):
            k = C.KITS[kit]
            ri = p["reference_inverter"]
            self.assertEqual(ri["library"], k["library"])
            self.assertEqual(ri["cell"], k["inv"])
            self.assertEqual(ri["cell"], kits.KITS[kit]["inverter"]["cell"])
            S = two.SecondLibrary(C.timing_path(kit, "slow"))
            pins = S.pins(k["inv"])
            inp = [n for n, (d, _) in pins.items() if d == "input"]
            self.assertEqual(len(inp), 1)
            self.assertEqual(ri["input_cap_ff"]["value"], float(S.pin_capacitance_ff(k["inv"], inp[0])), kit)
            self.assertEqual((ri["input_cap_ff"]["unit"], ri["input_cap_ff"]["corner"]), ("fF", "slow"))

    def test_gate_delay_is_the_fixed_point_worked_again(self):
        worst = 0.0
        rows = []
        for kit, p in sorted(self.built.items()):
            for c in C.CORNERS:
                want, cin = second_fixed_point(C.timing_path(kit, c), C.KITS[kit]["inv"])
                q = p["gate_delay_ps"][c]
                self.assertEqual((q["unit"], q["corner"], q["standing"]), ("ps", c, "computed"))
                d = abs(q["value"] - want) / want
                worst = max(worst, d)
                rows.append("%s %s %.6f/%.6f" % (kit, c, q["value"], want))
                self.assertLess(d, 1e-9, "%s %s: %r against the second reader's %r" % (kit, c, q["value"], want))
        C.report("gate delay, tool/second reader: %s; worst relative difference %.3g" % ("; ".join(rows), worst))

    def test_metals_are_the_lefs(self):
        for kit, p in sorted(self.built.items()):
            k = C.KITS[kit]
            path = os.path.join(C.PDK, kit, k["lef"])
            with io.open(path, encoding="utf-8", errors="replace") as f:
                text = f.read()
            self.assertTrue(lef_units_are_pf_and_ohm(text), kit)
            u = re.search(r"(?ms)^\s*UNITS\b(.*?)^\s*END\s+UNITS\b", text)
            C.report("LEF UNITS of %s: %s" % (kit, [l.strip() for l in u.group(1).splitlines() if l.strip()] if u else "no UNITS block"))
            lines = text.split("\n")
            want = lef_routing(text)
            self.assertEqual([m["name"] for m in p["metals"]], [n for n, _ in want], kit)
            for m, (name, figs) in zip(p["metals"], want):
                self.assertEqual(sorted(k2 for k2 in m if k2 != "name"), sorted(figs), "%s %s: which figures" % (kit, name))
                for key, (value, unit) in figs.items():
                    q = m[key]
                    self.assertEqual((q["value"], q["unit"], q["standing"]), (value, unit, "read once"), "%s %s %s" % (kit, name, key))
                    cited = re.match(r"^(\S+) line (\d+): (.*) ;$", q["source"])
                    self.assertTrue(cited, q["source"])
                    self.assertEqual(cited.group(1), k["lef"])
                    words = cited.group(3).split()
                    self.assertEqual(lines[int(cited.group(2)) - 1].split("#")[0].split()[:len(words)], words,
                                     "%s %s %s: the line the source cites" % (kit, name, key))
            first = [m for m in p["metals"] if m["name"] == k["first_metal"]]
            self.assertEqual(len(first), 1, kit)
            for key in ("min_width_um", "thickness_um", "sheet_resistance_ohm_sq"):
                self.assertIn(key, first[0], "%s %s: check 7 reads it" % (kit, k["first_metal"]))

    def test_devices_are_the_netlists(self):
        for kit, p in sorted(self.built.items()):
            k = C.KITS[kit]
            with io.open(os.path.join(C.PDK, kit, k["spice"]), encoding="utf-8", errors="replace") as f:
                models = subckt_models(f.read(), k["inv"])
            self.assertEqual(sorted(p["devices"]), ["inverter_nmos", "inverter_pmos"])
            self.assertEqual(p["devices"]["inverter_nmos"]["model"], models["n"], kit)
            self.assertEqual(p["devices"]["inverter_pmos"]["model"], models["p"], kit)

    def test_what_is_written_loads_and_holds_no_path_of_this_machine(self):
        spec_profile = C.load_path("pa_spec_profile", os.path.join(C.ROOT, "spec", "profile.py"))
        d = tempfile.mkdtemp(prefix="pa-prof-")
        try:
            for kit, p in sorted(self.built.items()):
                text = json.dumps(p, indent=2, ensure_ascii=True) + "\n"
                self.assertEqual(text, json.dumps(json.loads(text), indent=2, ensure_ascii=True) + "\n")
                for there in (C.PDK, C.ROOT, os.getcwd(), d):
                    self.assertNotIn(there, text, "%s: the profile names %s" % (kit, there))
                path = os.path.join(d, kit + ".json")
                with io.open(path, "w", encoding="utf-8", newline="\n") as f:
                    f.write(text)
                spec_profile.load(path)
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_the_committed_profile_is_the_commands_but_for_the_simulation(self):
        """Every key but chain_delay_ps is what build() gives now, in the command's order and format; chain_delay_ps
        is there, last, at the three corners. (That its figures are what the simulator gives now is check 4c.)"""
        spec_profile = C.load_path("pa_spec_profile", os.path.join(C.ROOT, "spec", "profile.py"))
        for kit, p in sorted(self.built.items()):
            path = os.path.join(C.ROOT, "profiles", kit + ".json")
            with open(path, "rb") as f:
                raw = f.read()
            self.assertNotIn(b"\r", raw)
            committed = json.loads(raw.decode("utf-8"))
            self.assertEqual(raw.decode("utf-8"), json.dumps(committed, indent=2, ensure_ascii=True) + "\n", kit)
            self.assertEqual(list(committed), list(p) + ["chain_delay_ps"], kit)
            for key in p:
                self.assertEqual(committed[key], p[key], "%s: %s" % (kit, key))
            for c in C.CORNERS:
                q = committed["chain_delay_ps"][c]
                self.assertEqual((q["unit"], q["corner"], q["standing"]), ("ps", c, "simulated"))
            spec_profile.load(path)


class Chain(unittest.TestCase):

    def setUp(self):
        C.need_pdk(self)
        self.wp = C.tool("write_profile")
        self.kits = C.load_path("pa_sim_kits", os.path.join(C.ROOT, "sim", "kits.py"))

    def parts(self, kit):
        """The inverter, its netlist pins and their roles: the Library made through pa_common.must (a raise is a failed
        assertion), its pins' directions then read from it directly, not through must."""
        k = C.KITS[kit]
        lib = C.must(self, "%s: Library" % kit, self.wp.liberty.Library, C.timing_path(kit, "slow"))
        pins = dict((n, g.one("direction")) for g in lib.cell(k["inv"]).sub("pin") for n in g.names())
        inp = [n for n, d in pins.items() if d == "input"][0]
        out = [n for n, d in pins.items() if d == "output"][0]
        with io.open(os.path.join(C.PDK, kit, k["spice"]), encoding="utf-8", errors="replace") as f:
            netlist_pins, _ = C.must(self, "%s: subckt_pins" % kit, self.wp.subckt_pins, f.read(), k["inv"])
        roles = C.must(self, "%s: pin_roles" % kit, self.wp.pin_roles, lib, k["inv"], netlist_pins, inp, out)
        return k["inv"], netlist_pins, roles

    def test_the_deck_is_the_readmes_chain(self):
        for kit in sorted(C.KITS):
            cell, pins, roles = self.parts(kit)
            for T, vdd in ((50.0, 1.2), (61.388491444967705, 1.8), (436.53584459821434, 4.5)):
                body = C.must(self, "%s: chain_body" % kit, self.wp.chain_body, cell, pins, roles, vdd, T)
                lines = body.split("\n")
                inst = [l for l in lines if l.startswith("X")]
                self.assertEqual(len(inst), 117)
                self.assertEqual(sorted(inst), sorted(expected_chain_instances(kit, self.kits)), "%s: instances" % kit)
                self.assertIn("Vdd vdd 0 {vdd}", lines)
                self.assertIn("Vss vss 0 0", lines)
                self.assertIn("Vin n0 0 pwl(0 0 %.4gp 0 %.4gp {vdd})" % (4 * T, 5 * T), lines)
                self.assertIn(".tran %.4gp %.4gp" % (T / 40, 31 * T), lines)
                meas = [l for l in lines if l.startswith(".meas")]
                self.assertEqual(len(meas), 8)
                for k in range(1, 9):
                    a, b = ("fall", "rise") if k % 2 else ("rise", "fall")
                    m = re.match(r"^\.meas tran stage%d trig v\(n%d\) val=(\S+) %s=1 targ v\(n%d\) val=(\S+) %s=1$" % (k, k, a, k + 1, b), meas[k - 1])
                    self.assertTrue(m, meas[k - 1])
                    self.assertEqual(float(m.group(1)), vdd / 2)
                    self.assertEqual(float(m.group(2)), vdd / 2)
                ctl = lines[lines.index(".control"):]
                self.assertEqual(ctl, [".control", "set num_threads=1", ".endc"])
                self.assertFalse([l for l in lines if l.strip().lower() == "run"])
                self.assertEqual(len(lines), 3 + 117 + 1 + 8 + 3)

    def test_the_chain_figure_from_its_measurements(self):
        """With sim/spice.py standing in: the figure is the mean of stages 5 and 6, in ps; every stage is named as needed;
        the run is at the corner's section, supply and temperature, with the kit's cells; the settledness is 0.5 percent
        (PA2's assertion; worked in SETTLED below)."""
        fake = FakeSpice(STAGES)
        saved = self.wp.tree_spice
        self.wp.tree_spice = lambda: fake
        try:
            for kit in sorted(C.KITS):
                cell, pins, roles = self.parts(kit)
                for cname in C.CORNERS:
                    section, v, t = C.CONTRACT[kit][cname]
                    corner = {"process_section": section, "supply_v": v, "temperature_c": t, "name": cname}
                    r = C.must(self, "%s %s: run_chain" % (kit, cname), self.wp.run_chain, kit, corner, cell, pins, roles, 90.0)
                    self.assertAlmostEqual(r["mean_ps"], 90.0, delta=1e-9)
                    self.assertAlmostEqual(r["rise_ps"], 100.0, delta=1e-9)
                    self.assertAlmostEqual(r["fall_ps"], 80.0, delta=1e-9)
                    self.assertAlmostEqual(r["settled_pct"], 0.5, delta=1e-9, msg="%s %s: settled_pct" % (kit, cname))
                    call = fake.calls[-1]
                    self.assertEqual(call["kit"], kit)
                    self.assertEqual((call["corner"]["process_section"], call["corner"]["supply_v"], call["corner"]["temperature_c"]), (section, v, t))
                    self.assertTrue(call["cells"])
                    self.assertEqual(sorted(call["need"]), sorted("stage%d" % k for k in range(1, 9)))
                    self.assertEqual(call["body"], self.wp.chain_body(cell, pins, roles, v, 90.0))
            names = [c["name"] for c in fake.calls]
            self.assertEqual(len(set(names)), len(names), "each run's name its own")
        finally:
            self.wp.tree_spice = saved

    def test_the_settledness_from_each_of_its_stages(self):
        """settled_pct with each of the three terms the largest in turn (SETTLED, worked by PA2), ihp-sg13g2's slow
        corner: a term left out, or read from another stage, changes one of the three."""
        cell, pins, roles = self.parts("ihp-sg13g2")
        section, v, t = C.CONTRACT["ihp-sg13g2"]["slow"]
        corner = {"process_section": section, "supply_v": v, "temperature_c": t, "name": "slow"}
        saved = self.wp.tree_spice
        try:
            for stages, want in SETTLED:
                fake = FakeSpice(stages)
                self.wp.tree_spice = lambda: fake
                r = C.must(self, "run_chain", self.wp.run_chain, "ihp-sg13g2", corner, cell, pins, roles, 90.0)
                self.assertAlmostEqual(r["settled_pct"], want, delta=1e-9, msg="stages %r" % sorted(stages.items()))
                self.assertAlmostEqual(r["mean_ps"], 90.0, delta=1e-9)
        finally:
            self.wp.tree_spice = saved

    def test_the_command_with_the_simulator_standing_in(self):
        """main() writes what build() gives, chain_delay_ps from the measurements, the same bytes twice, a file
        spec/profile.py loads; and refuses, writing nothing, a kit it does not know, a missing PDK_ROOT and wrong
        arguments."""
        spec_profile = C.load_path("pa_spec_profile", os.path.join(C.ROOT, "spec", "profile.py"))
        fake = FakeSpice(STAGES)
        saved = self.wp.tree_spice
        self.wp.tree_spice = lambda: fake
        d = tempfile.mkdtemp(prefix="pa-cmd-")
        try:
            kit = "ihp-sg13g2"
            a, b = os.path.join(d, "a.json"), os.path.join(d, "b.json")
            self.assertEqual(C.must(self, "main, first", self.wp.main, ["write_profile.py", kit, a]), 0)
            self.assertEqual(C.must(self, "main, second", self.wp.main, ["write_profile.py", kit, b]), 0)
            with open(a, "rb") as f:
                ra = f.read()
            with open(b, "rb") as f:
                rb = f.read()
            self.assertEqual(ra, rb)
            prof = json.loads(ra.decode("utf-8"))
            self.assertIn("chain_delay_ps", prof, "the command wrote no chain_delay_ps")
            self.assertEqual(sorted(prof["chain_delay_ps"]), sorted(C.CORNERS))
            for c in C.CORNERS:
                self.assertAlmostEqual(prof["chain_delay_ps"][c]["value"], 90.0, delta=1e-9)
            spec_profile.load(a)
            nothing = os.path.join(d, "nothing.json")
            self.assertEqual(C.must(self, "main, no such kit", self.wp.main, ["write_profile.py", "no-such-kit", nothing]), 1)
            self.assertEqual(C.must(self, "main, no OUT", self.wp.main, ["write_profile.py", kit]), 2)
            saved_pdk = os.environ.pop("PDK_ROOT")
            try:
                self.assertEqual(C.must(self, "main, no PDK_ROOT", self.wp.main, ["write_profile.py", kit, nothing]), 2)
            finally:
                os.environ["PDK_ROOT"] = saved_pdk
            self.assertFalse(os.path.exists(nothing))
        finally:
            self.wp.tree_spice = saved
            shutil.rmtree(d, ignore_errors=True)


LEF = """VERSION 5.8 ;
# a comment: LAYER Fake TYPE ROUTING ; WIDTH 9 ;
UNITS
  DATABASE MICRONS 1000 ;
  CAPACITANCE PICOFARADS 1 ;
END UNITS
PROPERTYDEFINITIONS
  LAYER routingPitch REAL ;
  LAYER LEF58_TYPE STRING ;
END PROPERTYDEFINITIONS
LAYER Poly
  TYPE MASTERSLICE ;
END Poly
LAYER M1
  TYPE ROUTING ;
  DIRECTION HORIZONTAL ;
  WIDTH 0.16 ;
  # SPACING 0.99 ;
  SPACING 0.18 ;
  SPACING 0.22 RANGE 0.3 10 ;
  PROPERTY LEF58_TYPE "TYPE ROUTING ; WIDTH 7 ;
     THICKNESS 8 ;" ;
  THICKNESS
    0.40 ;
  RESISTANCE RPERSQ 0.135 ;
  CAPACITANCE CPERSQDIST 3.49E-05 ;
  EDGECAPACITANCE 3.16E-05 ;
END M1
LAYER V1
  TYPE CUT ;
  WIDTH 0.19 ;
END V1
LAYER M2
  TYPE ROUTING ;
  WIDTH 0.2 ; SPACING 0.21 ;
END M2
VIA V1_a DEFAULT
  LAYER M1 ;
    RECT -0.1 -0.1 0.1 0.1 ;
  LAYER V1 ;
    RECT -0.095 -0.095 0.095 0.095 ;
END V1_a
NONDEFAULTRULE wide
  LAYER M1
    WIDTH 0.5 ;
  END M1
END wide
END LIBRARY
"""


class LefForms(unittest.TestCase):
    """The LEF reader on a small file of the forms the kits' LEFs use and some they do not."""

    def check_routing(self, got, label):
        self.assertEqual([m["name"] for m in got], ["M1", "M2"], label)
        m1, m2 = got
        want = {"min_width_um": 0.16, "min_space_um": 0.18, "thickness_um": 0.40, "sheet_resistance_ohm_sq": 0.135,
                "area_cap_af_um2": 34.9, "edge_cap_af_um": 31.6}
        self.assertEqual(sorted(k for k in m1 if k != "name"), sorted(want), label)
        for key, value in want.items():
            self.assertAlmostEqual(m1[key]["value"], value, delta=1e-12, msg="%s: %s" % (label, key))
        self.assertEqual(m2["min_width_um"]["value"], 0.2, label)
        self.assertEqual(m2["min_space_um"]["value"], 0.21, label)
        self.assertEqual(sorted(k for k in m2 if k != "name"), ["min_space_um", "min_width_um"], label)

    def test_routing_layers_and_their_figures(self):
        wp = C.tool("write_profile")
        got = C.must(self, "metals", wp.metals, "x.lef", LEF)
        self.check_routing(got, "the LEF")
        self.assertIn("line 23", got[0]["thickness_um"]["source"])

    def test_units_that_are_taken(self):
        """PA2's (WPA's finding 9, T6 C90): the UNITS the command takes. RESISTANCE OHMS 1 beside the capacitance; a
        UNITS block with neither a CAPACITANCE nor a RESISTANCE line (IHP's holds only DATABASE MICRONS); no UNITS
        block at all. Each is read as pF and ohm, the same figures."""
        wp = C.tool("write_profile")
        units = LEF[LEF.index("UNITS"):LEF.index("END UNITS") + len("END UNITS\n")]
        for what, text in (("RESISTANCE OHMS 1", LEF.replace("CAPACITANCE PICOFARADS 1 ;", "CAPACITANCE PICOFARADS 1 ;\n  RESISTANCE OHMS 1 ;")),
                           ("no CAPACITANCE or RESISTANCE line", LEF.replace("  CAPACITANCE PICOFARADS 1 ;\n", "")),
                           ("no UNITS block", LEF.replace(units, ""))):
            self.assertNotEqual(text, LEF, what)
            self.check_routing(C.must(self, what, wp.metals, "x.lef", text), what)

    def test_refusals(self):
        wp = C.tool("write_profile")
        cases = (("a quote never closed", LEF.replace('"TYPE ROUTING', 'TYPE ROUTING', 1)),
                 ("a figure given twice, differently", LEF.replace("WIDTH 0.2 ;", "WIDTH 0.2 ; WIDTH 0.3 ;")),
                 ("a layer with no END", LEF.replace("END M2\n", "")),
                 ("capacitance in other units", LEF.replace("CAPACITANCE PICOFARADS 1 ;", "CAPACITANCE PICOFARADS 10 ;")),
                 ("a routing layer twice", LEF.replace("VIA V1_a", "LAYER M2\n  TYPE ROUTING ;\nEND M2\nVIA V1_a")),
                 ("no routing layer", LEF.replace("TYPE ROUTING ;\n", "TYPE MASTERSLICE ;\n")),
                 # PA2's three (T6 C90): resistance at a factor not 1, a capacitance unit not picofarads, resistance not ohms
                 ("resistance in other units", LEF.replace("CAPACITANCE PICOFARADS 1 ;", "CAPACITANCE PICOFARADS 1 ;\n  RESISTANCE OHMS 10 ;")),
                 ("capacitance not in picofarads", LEF.replace("CAPACITANCE PICOFARADS 1 ;", "CAPACITANCE NANOFARADS 1 ;")),
                 ("resistance not in ohms", LEF.replace("CAPACITANCE PICOFARADS 1 ;", "CAPACITANCE PICOFARADS 1 ;\n  RESISTANCE KOHMS 1 ;")))
        for what, text in cases:
            self.assertNotEqual(text, LEF, what)
            C.must_refuse(self, wp.ProfileFault, what, wp.metals, "x.lef", text)
        self.assertEqual(len(cases), 9)


class FakeTable(object):
    """A stand-in for liberty.Table in fixed_point: its axes, and at() from a function of (slew, load)."""

    def __init__(self, wp, fn):
        self.variables = (wp.liberty.AXIS_SLEW, wp.liberty.AXIS_LOAD)
        self.axes = [[0.0], [8.0]]
        self.fn = fn
        self.calls = 0

    def at(self, s, l):
        self.calls += 1
        return self.fn(self, s, l)


class FakeLib(object):
    """A stand-in for liberty.Library in fixed_point: an input of 2 fF and four tables."""
    path = "fake.lib"

    def __init__(self, tables):
        self.tables = tables

    def pin_capacitance_ff(self, cell, pin):
        return 2.0

    def table(self, cell, out, inp, name):
        return self.tables[name]


class FixedPointBounds(unittest.TestCase):
    """PA2's (WPA's finding 11, T6 row 29): the fixed point's stop rule at its bound and its limit of 10000 turns, on
    stand-in tables (no kit). The rule (write_profile.py): stop when the larger move of the two slews is at most 1e-12
    times the larger slew. The slew axis is [0.0], so s_f starts at 0; rise_transition answers 1.0 always, so s_r is 1.0
    and the larger slew is 1.0 from the first turn; fall_transition answers c. The first turn moves s_f by c: at
    c = 1e-12 (the bound) it stops at turn 1; at the next float above 1e-12 it goes on, and stops at turn 2 (no move)."""

    def run_fp(self, ft_fn):
        wp = C.tool("write_profile")
        tables = {"rise_transition": FakeTable(wp, lambda t, s, l: 1.0), "fall_transition": FakeTable(wp, ft_fn),
                  "cell_rise": FakeTable(wp, lambda t, s, l: 5.0), "cell_fall": FakeTable(wp, lambda t, s, l: 7.0)}
        return wp, C.must(self, "fixed_point", wp.fixed_point, FakeLib(tables), "c", "A", "Y")

    def test_the_stop_rule_at_its_bound(self):
        for c, turns in ((1e-12, 1), (math.nextafter(1e-12, math.inf), 2), (math.nextafter(1e-12, 0.0), 1), (2e-12, 2)):
            wp, fp = self.run_fp(lambda t, s, l, c=c: c)
            self.assertEqual(fp["turns"], turns, "fall_transition %r" % c)
            self.assertEqual((fp["slew_fall_ps"], fp["slew_rise_ps"], fp["load_ff"]), (c, 1.0, 8.0))
            self.assertEqual(fp["delay_ps"], 6.0)

    def test_ten_thousand_turns_and_no_more(self):
        """fall_transition's k-th answer is k until the n-th, which repeats the one before: the slews move by 1 a turn
        and stand still at turn n. n = 10000 answers (in 10000 turns); n = 10001 is refused (ProfileFault) before its
        10001st turn."""
        def counted(n):
            return lambda t, s, l: float(t.calls) if t.calls < n else float(n - 1)
        wp, fp = self.run_fp(counted(10000))
        self.assertEqual(fp["turns"], 10000)
        wp = C.tool("write_profile")
        tables = {"rise_transition": FakeTable(wp, lambda t, s, l: 1.0), "fall_transition": FakeTable(wp, counted(10001)),
                  "cell_rise": FakeTable(wp, lambda t, s, l: 5.0), "cell_fall": FakeTable(wp, lambda t, s, l: 7.0)}
        exc = C.must_refuse(self, wp.ProfileFault, "10001 turns", wp.fixed_point, FakeLib(tables), "c", "A", "Y")
        self.assertIn("10000", str(exc))
        self.assertEqual(tables["fall_transition"].calls, 10000)


FAKE_LIB = """library (fake) {
  delay_model : table_lookup;
  time_unit : "1ns";
  capacitive_load_unit (1, pf);
  nom_voltage : %(v)s;
  nom_temperature : %(t)s;
  input_threshold_pct_rise : %(itr)s;
  input_threshold_pct_fall : %(itf)s;
  output_threshold_pct_rise : %(otr)s;
  output_threshold_pct_fall : %(otf)s;
  lu_table_template (D) { variable_1 : input_net_transition; variable_2 : total_output_net_capacitance; index_1 ("1, 2, 3"); index_2 ("1, 2, 3"); }
  cell (inv) {
    pin (A) { direction : input; capacitance : 0.002; }%(extra_pin)s
    pin (%(out)s) { direction : output; function : "!A";
      timing () { related_pin : "A";
        cell_rise (D) { index_1 ("0.01, 0.02, 0.04"); index_2 ("0.001, 0.005, 0.01");
          values ("0.011, 0.015, 0.02", "0.021, 0.025, 0.03", "0.041, 0.045, 0.05"); }
        cell_fall (D) { index_1 ("0.01, 0.02, 0.04"); index_2 ("0.001, 0.005, 0.01");
          values ("0.012, 0.02, 0.03", "0.022, 0.03, 0.04", "0.042, 0.05, 0.06"); }
        rise_transition (D) { index_1 ("0.01, 0.02, 0.04"); index_2 ("0.001, 0.005, 0.01");
          values ("0.03, 0.03, 0.03", "0.03, 0.03, 0.03", "0.03, 0.03, 0.03"); }
        fall_transition (D) { index_1 ("0.01, 0.02, 0.04"); index_2 ("0.001, 0.005, 0.01");
          values ("0.02, 0.02, 0.02", "0.02, 0.02, 0.02", "0.02, 0.02, 0.02"); }
      }
    }
  }
}
"""
FAKE_CORNERS = {"slow": ("slow.lib", "ss", 1.08, 125.0), "typical": ("typ.lib", "tt", 1.2, 25.0), "fast": ("fast.lib", "ff", 1.32, -40.0)}
FAKE_NETLIST = """* a stand-in kit's inverter
.subckt inv A Y VDD VSS
MN Y A VSS VSS nch w=1u l=1u
MP Y A VDD VDD pch w=2u l=1u
.ends
"""


def fake_lib_text(corner, **changes):
    _, _, v, t = FAKE_CORNERS[corner]
    d = {"v": repr(v), "t": repr(t), "itr": "50", "itf": "50", "otr": "50", "otf": "50", "extra_pin": "", "out": "Y"}
    d.update(changes)
    return FAKE_LIB % d


class CommandRefusals(unittest.TestCase):
    """PA2's (WPA's finding 12, T6 rows 26, 31 and 36): the command's refusals, on a stand-in kit of three small timing
    files, the LEF of LefForms and a netlist of one inverter, written here; no kit and no simulator.

    The stand-in's tables, worked by PA2 (slews 10, 20, 40 ps; loads 1, 5, 10 fF; the input 2 fF, so L = 8 fF):
    cell_rise = slew + load, cell_fall = slew + 2 x load, rise_transition 30 ps and fall_transition 20 ps everywhere. The
    fixed point: s_r = 30, s_f = 20; cell_rise(20, 8) = 28, cell_fall(30, 8) = 46 (both straight in each axis, so the
    bilinear reading is exact); the delay (28 + 46) / 2 = 37.0 ps at each corner."""

    def setUp(self):
        self.wp = C.tool("write_profile")
        self.root = tempfile.mkdtemp(prefix="pa-fake-kit-")
        self.saved = (dict(self.wp.KITS), self.wp.tree_spice, os.environ.get("PDK_ROOT"))
        self.wp.KITS["fake"] = {"library": "fakelib", "inverter": "inv", "corners": FAKE_CORNERS, "timing_dir": "lib",
                                "lef": "tech.lef", "spice": "cells.spice", "chain_note": ""}
        self.wp.tree_spice = lambda: FakeSpice(STAGES)
        self.write_kit()

    def tearDown(self):
        kits, spice, pdk = self.saved
        self.wp.KITS.clear()
        self.wp.KITS.update(kits)
        self.wp.tree_spice = spice
        if pdk is None:
            os.environ.pop("PDK_ROOT", None)
        else:
            os.environ["PDK_ROOT"] = pdk
        shutil.rmtree(self.root, ignore_errors=True)

    def write_kit(self, **texts):
        """The stand-in kit under self.root/fake: each timing file as fake_lib_text gives it unless texts names it."""
        base = os.path.join(self.root, "fake")
        os.makedirs(os.path.join(base, "lib"), exist_ok=True)
        for corner, (fname, _, _, _) in FAKE_CORNERS.items():
            with io.open(os.path.join(base, "lib", fname), "w", encoding="utf-8", newline="\n") as f:
                f.write(texts.get(corner, fake_lib_text(corner)))
        for name, text in (("tech.lef", LEF), ("cells.spice", FAKE_NETLIST)):
            with io.open(os.path.join(base, name), "w", encoding="utf-8", newline="\n") as f:
                f.write(text)

    def test_the_stand_in_kit_is_written(self):
        """Unchanged, the stand-in kit is built: each refusal below is its change's."""
        p = C.must(self, "build", self.wp.build, "fake", self.root, False)
        for c, (_, section, v, t) in FAKE_CORNERS.items():
            self.assertEqual((p["corners"][c]["supply_v"], p["corners"][c]["temperature_c"], p["corners"][c]["process_section"]), (v, t, section))
            self.assertAlmostEqual(p["gate_delay_ps"][c]["value"], 37.0, delta=1e-9, msg=c)
        self.assertEqual(p["devices"]["inverter_nmos"]["model"], "nch")
        self.assertEqual(p["devices"]["inverter_pmos"]["model"], "pch")
        self.assertNotIn("chain_delay_ps", p)

    def test_each_refusal_of_the_kits_files(self):
        cases = (
            ("the slow file's supply not the contract's", {"slow": fake_lib_text("slow", v="1.09")}),
            ("the typical file's supply not the contract's", {"typical": fake_lib_text("typical", v="1.1")}),
            ("the fast file's temperature not the contract's", {"fast": fake_lib_text("fast", t="-39.0")}),
            ("the slow file's temperature not the contract's", {"slow": fake_lib_text("slow", t="125.5")}),
            ("input_threshold_pct_rise not 50", {"slow": fake_lib_text("slow", itr="40")}),
            ("input_threshold_pct_fall not 50", {"typical": fake_lib_text("typical", itf="60")}),
            ("output_threshold_pct_rise not 50", {"fast": fake_lib_text("fast", otr="30")}),
            ("output_threshold_pct_fall not 50", {"slow": fake_lib_text("slow", otf="70")}),
            ("the typical file's output pin named otherwise", {"typical": fake_lib_text("typical", out="Z")}),
            ("the fast file with a second input", {"fast": fake_lib_text("fast", extra_pin="\n    pin (B) { direction : input; capacitance : 0.002; }")}),
            ("two inputs in every file", dict((c, fake_lib_text(c, extra_pin="\n    pin (B) { direction : input; capacitance : 0.002; }")) for c in FAKE_CORNERS)),
        )
        for what, texts in cases:
            self.write_kit(**texts)
            exc = C.must_refuse(self, self.wp.ProfileFault, what, self.wp.build, "fake", self.root, False)
            self.assertTrue(str(exc).strip(), what)
        self.assertEqual(len(cases), 11)

    def test_the_command_refuses_and_writes_nothing(self):
        """main(): exit 0 and a file with the chain on the unchanged stand-in (the runner standing in); exit 1 and no
        file for a header not the contract's; and an exception that is neither ProfileFault nor LibertyError is not
        caught: it leaves main (a traceback, and python exits 1) and no file is written."""
        os.environ["PDK_ROOT"] = self.root
        out = os.path.join(self.root, "out.json")
        self.assertEqual(C.must(self, "main", self.wp.main, ["write_profile.py", "fake", out]), 0)
        with open(out, "rb") as f:
            prof = json.loads(f.read().decode("utf-8"))
        self.assertEqual(sorted(prof["chain_delay_ps"]), sorted(C.CORNERS))
        os.remove(out)
        self.write_kit(slow=fake_lib_text("slow", v="1.09"))
        self.assertEqual(C.must(self, "main, a header", self.wp.main, ["write_profile.py", "fake", out]), 1)
        self.assertFalse(os.path.exists(out))
        self.write_kit()
        saved = self.wp.build

        def broken(kit, pdk_root, chain=True):
            raise RuntimeError("a fault of the command's own")
        self.wp.build = broken
        try:
            exc = C.must_refuse(self, RuntimeError, "main, another exception", self.wp.main, ["write_profile.py", "fake", out])
            self.assertIn("own", str(exc))
        finally:
            self.wp.build = saved
        self.assertFalse(os.path.exists(out))

    def test_a_chain_missing_a_corner(self):
        whole = {"slow": 1, "typical": 2, "fast": 3}
        self.assertIs(C.must(self, "whole_chain", self.wp.whole_chain, whole), whole)
        for corners in (("slow", "typical"), ("typical", "fast"), ("slow",), (), ("slow", "typical", "fast", "other")):
            C.must_refuse(self, self.wp.ProfileFault, "the chain at %r" % (corners,), self.wp.whole_chain, dict((c, 1) for c in corners))

    def test_devices_by_their_bulk_not_their_names(self):
        """T6 row 31: a device is n-channel by its bulk on the ground side, whatever its model's name says."""
        roles = {"A": "inp", "Y": "out", "VDD": "vdd", "VSS": "vss"}
        pins = ["A", "Y", "VDD", "VSS"]
        got = C.must(self, "devices", self.wp.devices, "inv", ["MN Y A VSS VSS pfet_by_name w=1u", "MP Y A VDD VDD nfet_by_name w=2u"], roles, pins)
        self.assertEqual(got["inverter_nmos"]["model"], "pfet_by_name")
        self.assertEqual(got["inverter_pmos"]["model"], "nfet_by_name")
        for what, body in (("a bulk on the output", ["MN Y A VSS Y nch", "MP Y A VDD VDD pch"]),
                           ("two on the ground side", ["MN Y A VSS VSS nch", "MP Y A VDD VSS pch"]),
                           ("one device", ["MN Y A VSS VSS nch"])):
            C.must_refuse(self, self.wp.ProfileFault, what, self.wp.devices, "inv", body, roles, pins)


if __name__ == "__main__":
    unittest.main()
