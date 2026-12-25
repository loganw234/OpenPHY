"""Parcel F1's tests of the generator itself: no simulator, no kit file, no PDK_ROOT.

    python3 -I -B cells/ring/tests/test_ring.py        (from the tree's root; add -v for each test's name)

What each holds is in cells/ring/README.md, "The tests".
"""
import io
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
RING = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(RING))
for p in (ROOT, RING):
    if p not in sys.path:
        sys.path.insert(0, p)
import ring       # noqa: E402
import generate   # noqa: E402
from spec import profile as profile_mod   # noqa: E402

SG13 = os.path.join(ROOT, "profiles", "ihp-sg13g2.json")
SKY = os.path.join(ROOT, "profiles", "sky130A.json")
SUPPLIES_SG13 = {"kit": "ihp-sg13g2", "options": {"core_regulated": {"slow_v": 0.9, "fast_v": 1.0},
                                                  "io_regulated": {"slow_v": 1.2, "fast_v": 1.2}}, "about": "test"}
# gate F1's README, "What a stage netlist may hold": letters, digits, the blank and _ . = + - * only (and the line end)
SCREEN_CHARACTERS = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 _.=+-*\n")
SUPPLIES_SKY = {"kit": "sky130A", "options": {"kit_corners": {"slow_v": 1.6, "fast_v": 1.95}}, "about": "test"}
# a device line: name, nodes (four for a transistor, three for a resistor), model, then parameters
DEVICE = re.compile(r"^X\S+ (\S+ ){3,4}?([A-Za-z_][A-Za-z0-9_]*)((?: \w+=\S+)+)$")


def figures():
    with io.open(generate.FIGURES, encoding="utf-8") as f:
        return json.load(f)


def profile_copy(path, tmp, change=None, name="p.json"):
    """A copy of a profile under another name, with change(data) applied."""
    with io.open(path, encoding="utf-8") as f:
        data = json.load(f)
    if change:
        change(data)
    out = os.path.join(tmp, name)
    with io.open(out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f)
    return out


def scale_gate_delays(k):
    def change(data):
        for c in data["gate_delay_ps"].values():
            c["value"] = c["value"] * k
    return change


def write_json(tmp, name, data):
    p = os.path.join(tmp, name)
    with io.open(p, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f)
    return p


def devices(text):
    """(model, {param: text}) of every device line."""
    out = []
    for line in text.split("\n"):
        if line.startswith("X"):
            m = DEVICE.match(line)
            assert m, line
            params = dict(kv.split("=") for kv in m.group(3).split())
            out.append((m.group(2), params, line))
    return out


def metres(text):
    """A SG13G2 size: a number with an SI suffix (u, n) or none, in metres."""
    m = re.match(r"^([0-9.]+(?:e[-+]?[0-9]+)?)([a-z]*)$", text)
    return float(m.group(1)) * {"": 1.0, "u": 1e-6, "n": 1e-9, "m": 1e-3, "p": 1e-12}[m.group(2)]


class Method(unittest.TestCase):
    """The sizes follow the method when a delay of a copy of the profile changes, by the amount the method says."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def sized(self, k, v, path=SG13):
        prof = profile_mod.load(profile_copy(path, self.tmp, scale_gate_delays(k), "p%g.json" % k))
        return ring.size(prof, figures(), v)

    def test_a_slower_gate_scales_the_load_and_the_prediction(self):
        for v in (0.9, 1.2):
            for k in (1.5, 0.8):
                a, b = self.sized(1.0, v), self.sized(k, v)
                with self.subTest(supply=v, scale=k):
                    # rho = 2 V_g / tau_g falls by k; I_t with it; R_top = 2A/(gm/I I_t) and t_s rise by k
                    self.assertAlmostEqual(b["steps"]["i_t_ma"] / a["steps"]["i_t_ma"], 1.0 / k, places=9)
                    self.assertAlmostEqual(b["steps"]["r_top_ohm"] / a["steps"]["r_top_ohm"], k, places=9)
                    self.assertAlmostEqual(b["stage_delay_ps"] / a["stage_delay_ps"], k, places=9)
                    self.assertAlmostEqual(b["steps"]["r_ohm"] / a["steps"]["r_ohm"], k, places=9)
                    # the PMOS carries a fixed share of the top's conductance, and its conductance a um falls with
                    # rho as the tail's current does: its width stays
                    self.assertAlmostEqual(b["w_p"] / a["w_p"], 1.0, places=9)
                    # the resistor's length: (R w_R - r_end) / r_sq at the same width
                    kf = figures()["kits"]["ihp-sg13g2"]["resistor"]
                    r_sq, r_end = kf["r_sq_ohm"]["value"], kf["r_end_ohm_um"]["value"]
                    self.assertEqual(b["w_r"], a["w_r"])
                    self.assertAlmostEqual(b["l_r"], (b["steps"]["r_ohm"] * b["w_r"] - r_end) / r_sq, places=9)
                    self.assertAlmostEqual((b["l_r"] * r_sq + r_end) / (a["l_r"] * r_sq + r_end), k, places=9)
                    # what the method holds fixed
                    for key in ("w_pair", "w_tail", "w_lat", "w_ltail", "l", "parts", "fingers", "r_parts"):
                        self.assertEqual(b[key], a[key], key)

    def test_the_steps_by_hand(self):
        prof = profile_mod.load(SG13)
        f = figures()["kits"]["ihp-sg13g2"]
        for v, key in ((0.9, "0.9"), (1.2, "1.2")):
            s = f["at_supply"][key]
            d = {k: x["value"] for k, x in f["design"].items()}
            tau = prof.gate_delay_ps("slow").value() * 1e-12
            rho = 2 * prof.corner("slow")["supply_v"] / tau
            c_in = s["c_in_ff_per_um"] * 1e-15 * d["w_pair_um"]
            i_t = s["kappa"] * rho * c_in
            r_top = 2 * d["gain_top"] / (s["gm_over_i_per_v"] * i_t)
            t_s = math.pi / 4 * (4 + s["gamma"]) * c_in * r_top
            sz = ring.size(prof, figures(), v)
            with self.subTest(supply=v):
                self.assertAlmostEqual(sz["stage_delay_ps"], t_s * 1e12, places=6)
                self.assertAlmostEqual(sz["steps"]["r_ohm"], r_top / (1 - d["pmos_share_top"]), places=6)
                self.assertAlmostEqual(sz["w_p"], d["pmos_share_top"] / (r_top * s["g_p_over_rho_ff_per_v_um"] * 1e-15 * rho), places=6)

    def test_the_netlist_moves_with_the_gate_delay_and_not_with_the_chain_delay(self):
        files_a, _ = generate.build(SG13, write_json(self.tmp, "s.json", SUPPLIES_SG13))
        files_b, _ = generate.build(profile_copy(SG13, self.tmp, scale_gate_delays(1.5), "b.json"), os.path.join(self.tmp, "s.json"))

        def chain(data):
            for c in data["chain_delay_ps"].values():
                c["value"] = c["value"] * 1.5
        files_c, _ = generate.build(profile_copy(SG13, self.tmp, chain, "c.json"), os.path.join(self.tmp, "s.json"))
        for opt in ("core_regulated", "io_regulated"):
            n = "ring_stage.%s.spice" % opt
            da, db, dc = devices(files_a[n]), devices(files_b[n]), devices(files_c[n])
            changed = [x for x, y in zip(da, db) if x[1] != y[1]]
            with self.subTest(option=opt):
                self.assertEqual(len(da), len(db))
                self.assertTrue(any(x[2].startswith("XR1") for x in changed), "the resistor's length must move")
                self.assertFalse(any(x[2].startswith("XP1") for x in changed), "the PMOS's width stays (its conductance moves with rho)")
                self.assertEqual([x[1] for x in da], [x[1] for x in dc], "the method rests on gate_delay_ps alone")


class Units(unittest.TestCase):
    """sky130A's sizes in plain micrometres, SG13G2's in metres, at a size where a slip of 1e6 shows."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_sg13g2_in_metres(self):
        files, _ = generate.build(SG13, write_json(self.tmp, "s.json", SUPPLIES_SG13))
        sz = ring.size(profile_mod.load(SG13), figures(), 0.9)
        for model, params, line in devices(files["ring_stage.core_regulated.spice"]):
            w, l = metres(params["w"]), metres(params["l"])
            # every width and length between 0.1 um and 100 um: a size written in micrometres reads 1e6 too big
            self.assertTrue(1e-7 <= w <= 1e-4 and 1e-7 <= l <= 1e-4, line)
        pair = [p for m, p, line in devices(files["ring_stage.core_regulated.spice"]) if line.startswith("XM1_0 ")][0]
        self.assertAlmostEqual(metres(pair["w"]), ring.snap(sz["w_pair"] / sz["parts"]) * 1e-6, places=12)
        self.assertAlmostEqual(metres(pair["l"]), 0.13e-6, places=12)

    def test_sky130a_in_micrometres(self):
        files, _ = generate.build(SKY, write_json(self.tmp, "s.json", SUPPLIES_SKY))
        sz = ring.size(profile_mod.load(SKY), figures(), 1.6)
        for model, params, line in devices(files["ring_stage.kit_corners.spice"]):
            self.assertTrue(re.match(r"^[0-9.]+$", params["w"]) and re.match(r"^[0-9.]+$", params["l"]), line)
            w, l = float(params["w"]), float(params["l"])
            # between 0.1 and 100: a size in metres reads 1e6 too small
            self.assertTrue(0.1 <= w <= 100 and 0.1 <= l <= 100, line)
        pair = [p for m, p, line in devices(files["ring_stage.kit_corners.spice"]) if line.startswith("XM1_0 ")][0]
        self.assertAlmostEqual(float(pair["w"]), ring.snap(sz["w_pair"] / sz["parts"]), places=9)
        self.assertAlmostEqual(float(pair["l"]), 0.15, places=9)


class Refusals(unittest.TestCase):
    """What the generator cannot do it refuses by name, writing nothing; never a silent default."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def refused(self, profile, supplies, words):
        out = os.path.join(self.tmp, "out")
        p = subprocess.run([sys.executable, "-I", "-B", os.path.join(RING, "generate.py"), "--profile", profile,
                            "--supplies", supplies, "--out", out], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           env={"PATH": os.path.dirname(sys.executable), "HOME": self.tmp, "LANG": "C.UTF-8"}, timeout=120)
        err = p.stderr.decode("utf-8", "replace")
        self.assertEqual(p.returncode, 2, err)
        for w in words:
            self.assertIn(w, err)
        self.assertFalse(os.path.exists(out), "a refusal writes nothing")

    def run_generator(self, supplies, out, profile=SG13):
        p = subprocess.run([sys.executable, "-I", "-B", os.path.join(RING, "generate.py"), "--profile", profile,
                            "--supplies", supplies, "--out", out], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           env={"PATH": os.path.dirname(sys.executable), "HOME": self.tmp, "LANG": "C.UTF-8"}, timeout=120)
        return p.returncode, p.stderr.decode("utf-8", "replace")

    def test_an_unknown_kit(self):
        def other(data):
            data["kit"] = "gf180mcuD"
        self.refused(profile_copy(SG13, self.tmp, other), write_json(self.tmp, "s.json", dict(SUPPLIES_SG13, kit="gf180mcuD")),
                     ["gf180mcuD", "not one this generator can size"])

    def test_a_missing_gate_delay(self):
        def drop(data):
            del data["gate_delay_ps"]["slow"]
        self.refused(profile_copy(SG13, self.tmp, drop), write_json(self.tmp, "s.json", SUPPLIES_SG13), ["gate_delay_ps", "slow"])

    def test_a_missing_device(self):
        def drop(data):
            del data["devices"]["inverter_pmos"]
        self.refused(profile_copy(SG13, self.tmp, drop), write_json(self.tmp, "s.json", SUPPLIES_SG13), ["inverter_pmos"])

    def test_an_option_it_cannot_size(self):
        s = {"kit": "ihp-sg13g2", "options": {"core_regulated": {"slow_v": 0.9, "fast_v": 1.0},
                                              "odd_supply": {"slow_v": 1.05, "fast_v": 1.1}}, "about": "test"}
        self.refused(SG13, write_json(self.tmp, "s.json", s), ["1.05 V", "cannot be sized"])

    def test_no_options(self):
        self.refused(SG13, write_json(self.tmp, "s.json", {"kit": "ihp-sg13g2", "options": {}}), ["names no options"])

    def test_out_naming_a_file(self):
        out = os.path.join(self.tmp, "a_file")
        with io.open(out, "w", encoding="utf-8", newline="\n") as f:
            f.write("left alone\n")
        p = subprocess.run([sys.executable, "-I", "-B", os.path.join(RING, "generate.py"), "--profile", SG13,
                            "--supplies", write_json(self.tmp, "s.json", SUPPLIES_SG13), "--out", out],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           env={"PATH": os.path.dirname(sys.executable), "HOME": self.tmp, "LANG": "C.UTF-8"}, timeout=120)
        err = p.stderr.decode("utf-8", "replace")
        self.assertEqual(p.returncode, 2, err)
        self.assertIn("names a file", err)
        self.assertNotIn("Traceback", err)
        with io.open(out, encoding="utf-8") as f:
            self.assertEqual(f.read(), "left alone\n")

    def test_out_that_cannot_be_made(self):
        blocker = os.path.join(self.tmp, "a_file")
        with io.open(blocker, "w", encoding="utf-8", newline="\n") as f:
            f.write("left alone\n")
        out = os.path.join(blocker, "out")
        code, err = self.run_generator(write_json(self.tmp, "s.json", SUPPLIES_SG13), out)
        self.assertEqual(code, 2, err)
        self.assertIn("cannot be made", err)
        self.assertNotIn("Traceback", err)
        self.assertFalse(os.path.exists(out))
        with io.open(blocker, encoding="utf-8") as f:
            self.assertEqual(f.read(), "left alone\n")

    def test_out_holding_a_directory_named_like_an_output(self):
        out = os.path.join(self.tmp, "out")
        os.makedirs(os.path.join(out, "ring_stage.io_regulated.spice"))
        code, err = self.run_generator(write_json(self.tmp, "s.json", SUPPLIES_SG13), out)
        self.assertEqual(code, 2, err)
        self.assertIn("ring_stage.io_regulated.spice, which is not a file", err)
        self.assertNotIn("Traceback", err)
        self.assertEqual(os.listdir(out), ["ring_stage.io_regulated.spice"], "nothing written before the refusal")

    def test_the_supplies_file(self):
        def raw(name, text):
            p = os.path.join(self.tmp, name)
            with io.open(p, "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
            return p
        cases = [
            ("a key twice", raw("twice.json", '{"kit": "ihp-sg13g2", "kit": "ihp-sg13g2", "options": {"core_regulated": {"slow_v": 0.9}}}'),
             ["the key 'kit' appears twice"]),
            ("no such file", os.path.join(self.tmp, "none.json"), ["the supplies file", "cannot be read"]),
            ("not JSON", raw("bad.json", "{"), ["the supplies file", "cannot be read"]),
            ("another kit", write_json(self.tmp, "kit.json", {"kit": "sky130A", "options": {"core_regulated": {"slow_v": 0.9}}}),
             ["for kit 'sky130A'", "'ihp-sg13g2'"]),
            ("an option name it does not write", write_json(self.tmp, "name.json", {"kit": "ihp-sg13g2", "options": {"Core-Reg": {"slow_v": 0.9}}}),
             ["'Core-Reg'", "not one this generator writes a file for"]),
            ("two options, neither claimed", write_json(self.tmp, "two.json", {"kit": "ihp-sg13g2", "options": {"a_one": {"slow_v": 0.9}, "b_two": {"slow_v": 1.2}}}),
             ["a_one, b_two", "none is one this generator claims"]),
            ("a slow supply not a number", write_json(self.tmp, "x.json", {"kit": "ihp-sg13g2", "options": {"core_regulated": {"slow_v": "x"}}}),
             ["slow_v", "not a positive number"]),
            ("no slow supply", write_json(self.tmp, "noslow.json", {"kit": "ihp-sg13g2", "options": {"core_regulated": {"fast_v": 1.0}}}),
             ["no 'slow_v'"]),
        ]
        for what, path, words in cases:
            with self.subTest(case=what):
                self.refused(SG13, path, words)

    def test_figures_it_cannot_use(self):
        def drop_kappa(k):
            del k["at_supply"]["0.9"]["kappa"]

        def kappa_text(k):
            k["at_supply"]["0.9"]["kappa"] = "x"

        def phi_one(k):
            k["design"]["pmos_share_top"]["value"] = 1.0

        def no_models(k):
            del k["measured_on"]
        for change, words in ((drop_kappa, ["no 'kappa'"]), (kappa_text, ["kappa", "not a positive number"]),
                              (phi_one, ["pmos_share_top", "not below 1"]), (no_models, ["no 'measured_on'"])):
            fig = figures()
            change(fig["kits"]["ihp-sg13g2"])
            with self.subTest(change=change.__name__):
                with self.assertRaises(ring.RingError) as cm:
                    ring.size(profile_mod.load(SG13), fig, 0.9)
                for w in words:
                    self.assertIn(w, str(cm.exception))

    def test_models_other_than_the_measured_ones(self):
        for path, sup, role, model in ((SG13, SUPPLIES_SG13, "inverter_nmos", "sg13_hv_nmos"),
                                       (SG13, SUPPLIES_SG13, "inverter_pmos", "sg13_hv_pmos"),
                                       (SG13, SUPPLIES_SG13, "inverter_nmos", "SG13_LV_NMOS"),
                                       (SG13, SUPPLIES_SG13, "inverter_nmos", "sg13_lv_nmos_x"),
                                       (SKY, SUPPLIES_SKY, "inverter_nmos", "sky130_fd_pr__nfet_g5v0d10v5")):
            def other(data, role=role, model=model):
                data["devices"][role]["model"] = model
            with self.subTest(model=model):
                self.refused(profile_copy(path, self.tmp, other, "m_%s.json" % model), write_json(self.tmp, "s.json", sup),
                             [role, "'%s'" % model, "measured on"])

    def test_a_count_that_is_not_whole(self):
        for key in ("instances", "fingers", "resistor_instances"):
            for v, words in ((2.5, "not a whole number"), (0.5, "not a whole number"), (0, "not a positive number"),
                             (-1, "not a positive number"), ("6", "not a positive number"), (True, "not a positive number")):
                fig = figures()
                fig["kits"]["ihp-sg13g2"]["design"][key]["value"] = v
                with self.subTest(key=key, value=v):
                    with self.assertRaises(ring.RingError) as cm:
                        ring.size(profile_mod.load(SG13), fig, 0.9)
                    self.assertIn(key, str(cm.exception))
                    self.assertIn(words, str(cm.exception))

    def test_the_bare_run_writes_both_options(self):
        out = os.path.join(self.tmp, "ok")
        p = subprocess.run([sys.executable, "-I", "-B", os.path.join(RING, "generate.py"), "--profile", profile_copy(SG13, self.tmp, name="other.json"),
                            "--supplies", write_json(self.tmp, "s.json", SUPPLIES_SG13), "--out", out],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=ROOT,
                           env={"PATH": os.path.dirname(sys.executable), "HOME": self.tmp, "LANG": "C.UTF-8"}, timeout=120)
        self.assertEqual(p.returncode, 0, p.stderr.decode("utf-8", "replace"))
        self.assertEqual(sorted(os.listdir(out)), ["prediction.json", "ring_stage.core_regulated.spice", "ring_stage.io_regulated.spice"])


class Bounds(unittest.TestCase):
    """The generator's three bounds, each tried on both sides: the ring supply's 1 mV, the resistor's shortest length
    (both kits), the narrowest finger (every device, both kits). Each is a refusal by name, never a size past the
    bound, and each message names the supply and the figure it was held to."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_the_supply_within_1_mv(self):
        prof = profile_mod.load(SG13)
        for v, ok in ((0.9, True), (0.8995, True), (0.9005, True), (0.8985, False), (0.9015, False), (0.898, False), (0.902, False),
                      (1.2, True), (1.1995, True), (1.2005, True), (1.1985, False), (1.2015, False), (1.198, False), (1.202, False)):
            with self.subTest(supply=v):
                if ok:
                    self.assertGreater(ring.size(prof, figures(), v)["l_r"], 0)
                else:
                    with self.assertRaises(ring.RingError) as cm:
                        ring.size(prof, figures(), v)
                    msg = str(cm.exception)
                    self.assertIn("cannot be sized", msg)
                    self.assertIn("%.4g V" % v, msg)            # the supply asked for
                    self.assertIn("0.9, 1.2 V", msg)            # the supplies the figures were measured at

    def test_the_resistor_at_its_shortest(self):
        # R moves with the gate delay (k); l_R = (k R w_R - r_end) / r_sq reaches l_min at k0
        for path, kit, v in ((SG13, "ihp-sg13g2", 0.9), (SKY, "sky130A", 1.6)):
            kf = figures()["kits"][kit]
            r_sq, r_end = kf["resistor"]["r_sq_ohm"]["value"], kf["resistor"]["r_end_ohm_um"]["value"]
            l_min = kf["resistor"]["l_min_um"]["value"]
            base = ring.size(profile_mod.load(path), figures(), v)
            k0 = (l_min * r_sq + r_end) / (base["steps"]["r_ohm"] * base["w_r"])
            for f, ok in ((1.05, True), (1.001, True), (0.999, False), (0.95, False)):
                prof = profile_mod.load(profile_copy(path, self.tmp, scale_gate_delays(k0 * f), "k%s%g.json" % (kit, f)))
                with self.subTest(kit=kit, share_of_k0=f):
                    if ok:
                        self.assertGreaterEqual(ring.size(prof, figures(), v)["l_r"], l_min)
                    else:
                        with self.assertRaises(ring.RingError) as cm:
                            ring.size(prof, figures(), v)
                        msg = str(cm.exception)
                        self.assertIn("resistor comes out", msg)
                        self.assertIn("at %.4g V" % v, msg)
                        self.assertIn("below the %.4g um" % l_min, msg)

    def test_the_narrowest_finger_of_every_device(self):
        # for each device in turn, a copy of the figures that puts that device alone at f times the kit's narrowest
        # finger and every other device at three times it or more
        shares = {"w_tail": "tail_per_pair", "w_lat": "latch_per_pair", "w_ltail": "latch_tail_per_pair"}
        for path, kit, v in ((SG13, "ihp-sg13g2", 0.9), (SKY, "sky130A", 1.6)):
            prof = profile_mod.load(path)
            base = ring.size(prof, figures(), v)
            key = [k for k, e in figures()["kits"][kit]["at_supply"].items() if abs(e["supply_v"] - v) < 1e-9][0]
            w_min = figures()["kits"][kit]["mos"]["w_min_um"]["value"]
            n = base["parts"] * base["fingers"]
            for dev in ("w_pair", "w_tail", "w_lat", "w_ltail", "w_p"):
                for f, ok in ((1.05, True), (1.001, True), (0.999, False), (0.95, False)):
                    fig = figures()
                    d = fig["kits"][kit]["design"]
                    sa = fig["kits"][kit]["at_supply"][key]
                    target = f * w_min * n
                    if dev in shares:
                        d[shares[dev]]["value"] = target / base["w_pair"]
                    elif dev == "w_p":
                        # W_p = phi / (R_top g_p rho): it moves as 1/g_p
                        sa["g_p_over_rho_ff_per_v_um"] *= base["w_p"] / target
                    else:
                        d["w_pair_um"]["value"] = target
                        for k in shares.values():
                            d[k]["value"] = 3.0
                        # W_p moves with W_pair (R_top as 1/C_in): keep it at three times the pair
                        sa["g_p_over_rho_ff_per_v_um"] *= (base["w_p"] / base["w_pair"]) / 3.0
                    with self.subTest(kit=kit, device=dev, share_of_bound=f):
                        if ok:
                            sz = ring.size(prof, fig, v)
                            fingers = {x: sz[x] / n for x in ("w_pair", "w_tail", "w_lat", "w_ltail", "w_p")}
                            self.assertAlmostEqual(fingers[dev] / (f * w_min), 1.0, places=9)
                            for x, w in fingers.items():
                                self.assertGreaterEqual(w, w_min, x)
                                if x != dev:
                                    self.assertGreaterEqual(w, 2.9 * w_min, x)
                        else:
                            with self.assertRaises(ring.RingError) as cm:
                                ring.size(prof, fig, v)
                            msg = str(cm.exception)
                            self.assertIn("%s comes out" % dev, msg)
                            self.assertIn("at %.4g V" % v, msg)
                            self.assertIn("below the kit's %.4g um" % w_min, msg)


class Order(unittest.TestCase):
    """When every device is below the kit's narrowest finger, the refusal names the narrowest device, not the
    first in name order (on both kits the first name, w_lat, is not the narrowest)."""

    def test_the_narrowest_device_named_first(self):
        names = ("w_pair", "w_tail", "w_lat", "w_ltail", "w_p")
        for path, kit, v in ((SG13, "ihp-sg13g2", 0.9), (SKY, "sky130A", 1.6)):
            prof = profile_mod.load(path)
            base = ring.size(prof, figures(), v)
            w_min = figures()["kits"][kit]["mos"]["w_min_um"]["value"]
            n = base["parts"] * base["fingers"]
            narrowest = min(names, key=lambda x: base[x])
            self.assertNotEqual(narrowest, sorted(names)[0])
            # every width moves with W_pair: put the widest at half the bound
            fig = figures()
            fig["kits"][kit]["design"]["w_pair_um"]["value"] = base["w_pair"] * 0.5 * w_min * n / max(base[x] for x in names)
            with self.subTest(kit=kit):
                with self.assertRaises(ring.RingError) as cm:
                    ring.size(prof, fig, v)
                self.assertIn("%s comes out" % narrowest, str(cm.exception))


class Connections(unittest.TestCase):
    """Each device's nodes, model, count, width and length against a fixed table, for both kits: the circuit
    README.md describes. Every figure of the table is a number in this file, none read from ring.py or figures.json;
    the PMOS's width and the resistor's length are the stock profile's, as the method gives them now."""

    # device: (nodes in order, model role, the width's source)
    TABLE = {
        "M1": (("outn", "inp", "tail", "vss"), "nmos", "pair"),
        "M2": (("outp", "inn", "tail", "vss"), "nmos", "pair"),
        "M3": (("tail", "vdd", "vss", "vss"), "nmos", "tail"),
        "R1": (("vdd", "outp", "vss"), "res", "res"),
        "R2": (("vdd", "outn", "vss"), "res", "res"),
        "P1": (("outp", "vctl", "vdd", "vdd"), "pmos", "pmos"),
        "P2": (("outn", "vctl", "vdd", "vdd"), "pmos", "pmos"),
        "L1": (("outn", "outp", "ltail", "vss"), "nmos", "latch"),
        "L2": (("outp", "outn", "ltail", "vss"), "nmos", "latch"),
        "L3": (("ltail", "vctl", "vss", "vss"), "nmos", "ltail"),
    }
    # per kit: models, fingers' parameter, instances of each transistor, fingers each, and the widths of one
    # instance in um: 144 um of pair in 6 instances, the tail 1.5 of it, the latch 0.75, its tail 0.5; the resistor
    # SG13G2 0.125 um a um of pair in 2 instances a side, sky130A 30 of its one 0.35 um width a side; the PMOS's
    # width an instance and the resistor's length (l_res), the method's at the stock profile
    KITS = {
        "ihp-sg13g2": {"path": SG13, "v": 0.9, "nmos": "sg13_lv_nmos", "pmos": "sg13_lv_pmos", "res": "rppd", "fing": "ng",
                       "parts": 6, "fingers": 4, "w": {"pair": 24.0, "tail": 36.0, "latch": 18.0, "ltail": 12.0, "res": 9.0, "pmos": 6.04},
                       "res_parts": 2, "l": 0.13, "l_res": 3.94},
        "sky130A": {"path": SKY, "v": 1.6, "nmos": "sky130_fd_pr__nfet_01v8", "pmos": "sky130_fd_pr__pfet_01v8_hvt",
                    "res": "sky130_fd_pr__res_high_po_0p35", "fing": "nf",
                    "parts": 6, "fingers": 4, "w": {"pair": 24.0, "tail": 36.0, "latch": 18.0, "ltail": 12.0, "res": 0.35, "pmos": 13.625},
                    "res_parts": 30, "l": 0.15, "l_res": 0.59},
    }
    LINE = re.compile(r"^X(M1|M2|M3|R1|R2|P1|P2|L1|L2|L3)_(\d+) (.*)$")

    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_nodes_models_counts_and_widths(self):
        for kit, k in sorted(self.KITS.items()):
            sup = SUPPLIES_SG13 if kit == "ihp-sg13g2" else SUPPLIES_SKY
            files, _ = generate.build(k["path"], write_json(self.tmp, "s.json", sup))
            name = "ring_stage.%s.spice" % ("core_regulated" if kit == "ihp-sg13g2" else "kit_corners")
            seen = {}
            for line in files[name].split("\n"):
                if not line.startswith("X"):
                    continue
                m = self.LINE.match(line)
                self.assertTrue(m, line)
                dev, idx, rest = m.group(1), int(m.group(2)), m.group(3).split()
                nodes_want, role, wsrc = self.TABLE[dev]
                nodes, model = rest[:len(nodes_want)], rest[len(nodes_want)]
                params = dict(x.split("=") for x in rest[len(nodes_want) + 1:])
                to_um = (lambda t: metres(t) * 1e6) if kit == "ihp-sg13g2" else float
                with self.subTest(kit=kit, line=line):
                    self.assertEqual(tuple(nodes), nodes_want)
                    self.assertEqual(model, k[role])
                    self.assertAlmostEqual(to_um(params["w"]), k["w"][wsrc], places=6)
                    if role == "res":
                        self.assertAlmostEqual(to_um(params["l"]), k["l_res"], places=6)
                        self.assertNotIn(k["fing"], params)
                    else:
                        self.assertAlmostEqual(to_um(params["l"]), k["l"], places=6)
                        self.assertEqual(params[k["fing"]], str(k["fingers"]))
                seen.setdefault(dev, []).append(idx)
            with self.subTest(kit=kit, what="counts"):
                self.assertEqual(sorted(seen), sorted(self.TABLE))
                for dev, idxs in seen.items():
                    want = k["res_parts"] if self.TABLE[dev][1] == "res" else k["parts"]
                    self.assertEqual(sorted(idxs), list(range(want)), dev)


class Prediction(unittest.TestCase):
    """prediction.json's arithmetic and form."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_form_and_arithmetic(self):
        files, pred = generate.build(SG13, write_json(self.tmp, "s.json", SUPPLIES_SG13))
        self.assertEqual(json.loads(files["prediction.json"]), pred)
        self.assertEqual(sorted(pred), ["claimed_option", "options"])
        self.assertEqual(pred["claimed_option"], "core_regulated")
        self.assertEqual(sorted(pred["options"]), ["core_regulated", "io_regulated"])
        prof = profile_mod.load(SG13)
        for name, v in (("core_regulated", 0.9), ("io_regulated", 1.2)):
            o = pred["options"][name]
            with self.subTest(option=name):
                self.assertEqual(sorted(o), ["frequency_ghz", "from", "stage_delay_ps"])
                self.assertLess(abs(o["frequency_ghz"] / (1000.0 / (8 * o["stage_delay_ps"])) - 1), 1e-4)
                self.assertAlmostEqual(o["stage_delay_ps"], ring.size(prof, figures(), v)["stage_delay_ps"], places=3)
                self.assertIn("gate_delay_ps", o["from"])

    def test_one_option_is_claimed(self):
        _, pred = generate.build(SKY, write_json(self.tmp, "s.json", SUPPLIES_SKY))
        self.assertEqual(pred["claimed_option"], "kit_corners")


class Screen(unittest.TestCase):
    """The text passes what gate F1's README says a stage netlist may hold (a check of mine, not the gate's screen),
    and every device is one of a fixed list of model names (each kit's two transistors and its resistor)."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_a_character_the_screen_refuses(self):
        prof = profile_mod.load(SG13)
        sz = ring.size(prof, figures(), 0.9)
        kf = figures()["kits"]["ihp-sg13g2"]
        kf["netlist"]["resistor"] = "rp(pd)"
        with self.assertRaises(ring.RingError) as cm:
            ring.netlist(sz, kf)
        self.assertIn("characters the gate's screen refuses", str(cm.exception))

    def test_lines_devices_and_parameters(self):
        allowed = {"ihp-sg13g2": ({"sg13_lv_nmos", "sg13_lv_pmos", "rppd"}, {"w", "l", "ng"}),
                   "sky130A": ({"sky130_fd_pr__nfet_01v8", "sky130_fd_pr__pfet_01v8_hvt", "sky130_fd_pr__res_high_po_0p35"}, {"w", "l", "nf"})}
        for path, sup in ((SG13, SUPPLIES_SG13), (SKY, SUPPLIES_SKY)):
            files, _ = generate.build(path, write_json(self.tmp, "s.json", sup))
            models, params = allowed[sup["kit"]]
            for name, text in files.items():
                if not name.endswith(".spice"):
                    continue
                lines = text.rstrip("\n").split("\n")
                with self.subTest(file=name):
                    # the characters gate F1's README allows, written out here and not taken from ring.py
                    self.assertFalse(set(text) - SCREEN_CHARACTERS, sorted(set(text) - SCREEN_CHARACTERS))
                    self.assertNotIn("mm_ok", text)
                    body = [l for l in lines if not l.startswith("*")]
                    self.assertEqual(body[0], ".subckt ring_stage inp inn outp outn vdd vss vctl")
                    self.assertEqual(body[-1], ".ends")
                    # every other line a device: no .param, .include, .model, .option or second subcircuit
                    for line in body[1:-1]:
                        self.assertTrue(line.startswith("X"), line)
                    for model, p, line in devices(text):
                        self.assertIn(model, models, line)
                        self.assertTrue(set(p) <= params, line)


if __name__ == "__main__":
    unittest.main()
