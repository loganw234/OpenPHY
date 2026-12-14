"""write_profile.py's figures against the kits' own files, read here another way; its chain's deck against gate A's
README's definition, written with sim/kits.py's own instance lines; its JSON against spec/profile.py and against the
committed profiles/<kit>.json.

What these tests do not run: the simulator. The chain's deck is checked as text, and the arithmetic on its
measurements with a stand-in for sim/spice.py; the simulated figures themselves are held by gate A (check 6, within
1.0 percent of the gate's own chain; check 4c, byte for byte). Runs in the image only (PDK_ROOT).
"""
import decimal
import hashlib
import io
import json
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


class ProfileFigures(unittest.TestCase):
    built = None

    @classmethod
    def setUpClass(cls):
        cls.wp = C.tool("write_profile")
        if C.PDK and os.path.isdir(C.PDK):
            cls.built = dict((kit, cls.wp.build(kit, C.PDK, chain=False)) for kit in C.KITS)

    def setUp(self):
        C.need_pdk(self)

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
        k = C.KITS[kit]
        lib = self.wp.liberty.Library(C.timing_path(kit, "slow"))
        pins = dict((n, g.one("direction")) for g in lib.cell(k["inv"]).sub("pin") for n in g.names())
        inp = [n for n, d in pins.items() if d == "input"][0]
        out = [n for n, d in pins.items() if d == "output"][0]
        with io.open(os.path.join(C.PDK, kit, k["spice"]), encoding="utf-8", errors="replace") as f:
            netlist_pins, _ = self.wp.subckt_pins(f.read(), k["inv"])
        roles = self.wp.pin_roles(lib, k["inv"], netlist_pins, inp, out)
        return k["inv"], netlist_pins, roles

    def test_the_deck_is_the_readmes_chain(self):
        for kit in sorted(C.KITS):
            cell, pins, roles = self.parts(kit)
            for T, vdd in ((50.0, 1.2), (61.388491444967705, 1.8), (436.53584459821434, 4.5)):
                body = self.wp.chain_body(cell, pins, roles, vdd, T)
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
        the run is at the corner's section, supply and temperature, with the kit's cells."""
        fake = FakeSpice(STAGES)
        saved = self.wp.tree_spice
        self.wp.tree_spice = lambda: fake
        try:
            for kit in sorted(C.KITS):
                cell, pins, roles = self.parts(kit)
                for cname in C.CORNERS:
                    section, v, t = C.CONTRACT[kit][cname]
                    corner = {"process_section": section, "supply_v": v, "temperature_c": t, "name": cname}
                    r = self.wp.run_chain(kit, corner, cell, pins, roles, 90.0)
                    self.assertAlmostEqual(r["mean_ps"], 90.0, delta=1e-9)
                    self.assertAlmostEqual(r["rise_ps"], 100.0, delta=1e-9)
                    self.assertAlmostEqual(r["fall_ps"], 80.0, delta=1e-9)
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
            self.assertEqual(self.wp.main(["write_profile.py", kit, a]), 0)
            self.assertEqual(self.wp.main(["write_profile.py", kit, b]), 0)
            with open(a, "rb") as f:
                ra = f.read()
            with open(b, "rb") as f:
                rb = f.read()
            self.assertEqual(ra, rb)
            prof = json.loads(ra.decode("utf-8"))
            for c in C.CORNERS:
                self.assertAlmostEqual(prof["chain_delay_ps"][c]["value"], 90.0, delta=1e-9)
            spec_profile.load(a)
            nothing = os.path.join(d, "nothing.json")
            self.assertEqual(self.wp.main(["write_profile.py", "no-such-kit", nothing]), 1)
            self.assertEqual(self.wp.main(["write_profile.py", kit]), 2)
            saved_pdk = os.environ.pop("PDK_ROOT")
            try:
                self.assertEqual(self.wp.main(["write_profile.py", kit, nothing]), 2)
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

    def test_routing_layers_and_their_figures(self):
        wp = C.tool("write_profile")
        got = wp.metals("x.lef", LEF)
        self.assertEqual([m["name"] for m in got], ["M1", "M2"])
        m1, m2 = got
        want = {"min_width_um": 0.16, "min_space_um": 0.18, "thickness_um": 0.40, "sheet_resistance_ohm_sq": 0.135,
                "area_cap_af_um2": 34.9, "edge_cap_af_um": 31.6}
        self.assertEqual(sorted(k for k in m1 if k != "name"), sorted(want))
        for key, value in want.items():
            self.assertAlmostEqual(m1[key]["value"], value, delta=1e-12, msg=key)
        self.assertIn("line 23", m1["thickness_um"]["source"])
        self.assertEqual(m2["min_width_um"]["value"], 0.2)
        self.assertEqual(m2["min_space_um"]["value"], 0.21)
        self.assertEqual(sorted(k for k in m2 if k != "name"), ["min_space_um", "min_width_um"])

    def test_refusals(self):
        wp = C.tool("write_profile")
        for what, text in (("a quote never closed", LEF.replace('"TYPE ROUTING', 'TYPE ROUTING', 1)),
                           ("a figure given twice, differently", LEF.replace("WIDTH 0.2 ;", "WIDTH 0.2 ; WIDTH 0.3 ;")),
                           ("a layer with no END", LEF.replace("END M2\n", "")),
                           ("capacitance in other units", LEF.replace("CAPACITANCE PICOFARADS 1 ;", "CAPACITANCE PICOFARADS 10 ;")),
                           ("a routing layer twice", LEF.replace("VIA V1_a", "LAYER M2\n  TYPE ROUTING ;\nEND M2\nVIA V1_a")),
                           ("no routing layer", LEF.replace("TYPE ROUTING ;\n", "TYPE MASTERSLICE ;\n"))):
            with self.assertRaises(wp.ProfileFault, msg=what):
                wp.metals("x.lef", text)


if __name__ == "__main__":
    unittest.main()
