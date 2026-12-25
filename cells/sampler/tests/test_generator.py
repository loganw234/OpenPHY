"""Parcel F2's tests of the generator and its method (CS1): no simulator is run, so these run anywhere the tree's
Python runs. From the tree's root:

    python3 -I -B cells/sampler/tests/run.py unit

Each test's cases are written out in it, one a row (README.md lists them too). Every file a test writes is in a
temporary directory of its own, outside the tree.
"""
import contextlib
import copy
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
CELL = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(CELL))
sys.path.insert(0, ROOT)
sys.path.insert(0, CELL)

from spec import profile as profile_mod  # noqa: E402
import circuit  # noqa: E402
import generate  # noqa: E402
import sizing  # noqa: E402

PROFILE = os.path.join(ROOT, "profiles", "ihp-sg13g2.json")
GENERATOR = os.path.join(CELL, "generate.py")
GATE_DIR = os.path.join(CELL, "gate")
DECL_KEYS = ["subckt", "pins", "supply", "input_common_mode_v", "clock", "output_polarity"]
PINS = ["inp", "inn", "clk", "outp", "outn", "vdd", "vss"]
MODELS = ("sg13_lv_nmos", "sg13_lv_pmos")


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def figures():
    return load_json(os.path.join(CELL, "figures.json"))


def targets():
    return load_json(os.path.join(ROOT, "spec", "targets.json"))


class Temp(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="cs1-test-")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_generator(self, profile=PROFILE, mismatch=False, out=None, pre=None):
        """(exit code, output directory, standard output and error). pre: Python text run before the generator in
        the same process (the audit test's hook)."""
        out = out or os.path.join(self.tmp, "out%s" % ("_mm" if mismatch else ""))
        argv = ["--profile", profile, "--out", out] + (["--mismatch"] if mismatch else [])
        if pre is None:
            cmd = [sys.executable, "-I", "-B", GENERATOR] + argv
        else:
            text = pre + "\nimport runpy\nsys.argv = [%r] + %r\nrunpy.run_path(%r, run_name='__main__')\n" % (GENERATOR, argv, GENERATOR)
            cmd = [sys.executable, "-I", "-B", "-c", text]
        p = subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120)
        return p.returncode, out, p.stdout.decode("utf-8", "replace")

    def assert_refused(self, code, out, said, words, case=None):
        """The generator's refusal as README.md ("What the generator writes") gives it: exit 2; exactly one line
        printed (standard output and error together), `generate.py: refused: ...` holding `words`, no traceback;
        the output directory not made."""
        lines = said.splitlines()
        self.assertEqual(code, 2, (case, said))
        self.assertEqual(len(lines), 1, (case, said))
        self.assertTrue(lines[0].startswith("generate.py: refused: "), (case, said))
        self.assertIn(words, lines[0], case)
        self.assertNotIn("Traceback", said, case)
        self.assertFalse(os.path.exists(out), case)

    def profile_with(self, change, name):
        """A copy of the profile of record with change(data) applied, written under the test's directory."""
        data = load_json(PROFILE)
        change(data)
        path = os.path.join(self.tmp, name)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(data, f, indent=1)
        return path


def read_text(path):
    with open(path, "rb") as f:
        return f.read()


def x_lines(text):
    return [ln for ln in text.split("\n") if ln[:1] in ("X", "x")]


def laid_out(text):
    """The transistors as laid out, counted by (model, w, l, ng), as the gate's 0d counts them (one subcircuit, m=1)."""
    out = {}
    for ln in x_lines(text):
        tok = ln.split()
        params = dict(t.split("=", 1) for t in tok[6:])
        key = (tok[5], params["w"], params["l"], params.get("ng", "1"))
        out[key] = out.get(key, 0) + 1
    return out


# The circuit as README.md ("The circuit") gives it, typed here again and not read from circuit.py: (name, model
# kind, drain, gate, source, bulk, size key). Held against the netlist the generator writes.
CIRCUIT = (
    ("mt", "n", "tail", "clk", "vss", "vss", "tail"),
    ("m1", "n", "dp", "inp", "tail", "vss", "input"),
    ("m2", "n", "dn", "inn", "tail", "vss", "input"),
    ("m3", "n", "sn", "sp", "dp", "vss", "latch_n"),
    ("m4", "n", "sp", "sn", "dn", "vss", "latch_n"),
    ("m5", "p", "sn", "sp", "vdd", "vdd", "latch_p"),
    ("m6", "p", "sp", "sn", "vdd", "vdd", "latch_p"),
    ("r1", "p", "sn", "clk", "vdd", "vdd", "reset_out"),
    ("r2", "p", "sp", "clk", "vdd", "vdd", "reset_out"),
    ("r3", "p", "dp", "clk", "vdd", "vdd", "reset_mid"),
    ("r4", "p", "dn", "clk", "vdd", "vdd", "reset_mid"),
    ("ia_n", "n", "snb", "sn", "vss", "vss", "inv_n"),
    ("ia_p", "p", "snb", "sn", "vdd", "vdd", "inv_p"),
    ("ib_n", "n", "spb", "sp", "vss", "vss", "inv_n"),
    ("ib_p", "p", "spb", "sp", "vdd", "vdd", "inv_p"),
    ("pu_p", "p", "outp", "sn", "vdd", "vdd", "drive_p"),
    ("pd_p", "n", "outp", "spb", "vss", "vss", "drive_n"),
    ("pu_n", "p", "outn", "sp", "vdd", "vdd", "drive_p"),
    ("pd_n", "n", "outn", "snb", "vss", "vss", "drive_n"),
    ("k1_n", "n", "outp", "outn", "vss", "vss", "keep_n"),
    ("k1_p", "p", "outp", "outn", "vdd", "vdd", "keep_p"),
    ("k2_n", "n", "outn", "outp", "vss", "vss", "keep_n"),
    ("k2_p", "p", "outn", "outp", "vdd", "vdd", "keep_p"),
)


def doubled(data):
    for table in ("gate_delay_ps", "chain_delay_ps"):
        for q in data[table].values():
            q["value"] = 2.0 * q["value"]


class Files(Temp):
    def test_writes_exactly_two_regular_files_and_exits_0(self):
        code, out, said = self.run_generator()
        self.assertEqual(code, 0, said)
        self.assertEqual(sorted(os.listdir(out)), ["sampler.json", "sampler.spice"])
        for name in os.listdir(out):
            p = os.path.join(out, name)
            self.assertTrue(os.path.isfile(p) and not os.path.islink(p), name)

    def test_text_is_printable_ascii_with_lf_only(self):
        # cases: each of the two files; each byte is printable ASCII (32 to 126) or LF; no CR; the file ends on LF
        code, out, said = self.run_generator()
        self.assertEqual(code, 0, said)
        for name in ("sampler.spice", "sampler.json"):
            b = read_text(os.path.join(out, name))
            bad = [c for c in b if not (32 <= c <= 126 or c == 10)]
            self.assertEqual(bad, [], name)
            self.assertTrue(b.endswith(b"\n"), name)

    def test_an_existing_output_directory_is_written_into(self):
        out = os.path.join(self.tmp, "there")
        os.makedirs(out)
        code, out, said = self.run_generator(out=out)
        self.assertEqual(code, 0, said)
        self.assertEqual(sorted(os.listdir(out)), ["sampler.json", "sampler.spice"])


class Netlist(Temp):
    def setUp(self):
        Temp.setUp(self)
        code, self.out, said = self.run_generator()
        self.assertEqual(code, 0, said)
        self.text = read_text(os.path.join(self.out, "sampler.spice")).decode("ascii")

    def test_one_subcircuit_named_sampler_with_the_pins_in_order(self):
        subckts = [ln.split() for ln in self.text.split("\n") if ln.lower().startswith(".subckt")]
        self.assertEqual(len(subckts), 1)
        self.assertEqual(subckts[0][1], "sampler")
        self.assertEqual(subckts[0][2:], PINS)
        ends = [ln for ln in self.text.split("\n") if ln.lower().startswith(".ends")]
        self.assertEqual(ends, [".ends sampler"])

    def test_every_line_is_inside_my_reading_of_the_allow_list(self):
        # my own reading, not the gate's netlist.py: a comment, the .subckt line, .ends sampler, or an X line to an
        # sg13_lv model with four nodes and name=number parameters; names of letters, digits and _; no g_ name;
        # no node 0 or gnd; none of ; $ // or a backslash; no line that begins with a blank
        name = re.compile(r"\A[A-Za-z0-9_]+\Z")
        number = re.compile(r"\A[0-9]+(\.[0-9]+)?(n|u)?\Z")
        lines = [ln for ln in self.text.split("\n") if ln]
        inside = False
        for ln in lines:
            self.assertNotRegex(ln, r"\A[ \t]", ln)
            for bad in (";", "$", "//", "\\"):
                if ln.startswith("*"):
                    break
                self.assertNotIn(bad, ln, ln)
            if ln.startswith("*"):
                continue
            tok = ln.split()
            if tok[0].lower() == ".subckt":
                self.assertFalse(inside)
                inside = True
                continue
            if tok[0].lower() == ".ends":
                self.assertTrue(inside)
                self.assertEqual(len(tok), 2)
                inside = False
                continue
            self.assertTrue(inside, ln)
            self.assertEqual(tok[0][0], "X", ln)
            self.assertIn(tok[5], MODELS, ln)
            for t in tok[:5]:
                self.assertRegex(t, name, ln)
                self.assertFalse(t.lower().startswith("g_"), ln)
                self.assertNotIn(t.lower(), ("0", "gnd"), ln)
            for t in tok[6:]:
                k, _, v = t.partition("=")
                self.assertRegex(k, name, ln)
                self.assertFalse(k.lower().startswith("g_"), ln)
                self.assertRegex(v, number, ln)
        self.assertFalse(inside)

    def test_the_transistors_are_circuit_pys_whole(self):
        self.assertEqual(len(x_lines(self.text)), len(circuit.DEVICES))
        self.assertEqual(sorted(ln.split()[0][1:] for ln in x_lines(self.text)), sorted(d[0] for d in circuit.DEVICES))

    def test_the_connections_are_the_circuit_readme_gives(self):
        # every X line: its name, its four nodes (drain, gate, source, bulk) and its model are CIRCUIT's row of that
        # name, and every row of CIRCUIT is there once
        models = {"n": MODELS[0], "p": MODELS[1]}
        want = {r[0]: (r[2], r[3], r[4], r[5], models[r[1]]) for r in CIRCUIT}
        got = {}
        for ln in x_lines(self.text):
            tok = ln.split()
            self.assertNotIn(tok[0][1:], got, ln)
            got[tok[0][1:]] = tuple(tok[1:6])
        self.assertEqual(got, want)

    def test_sizes_are_on_the_grid_at_least_the_minimum_and_in_fingers_of_at_most_finger_um(self):
        # per transistor: l = 130 nm (the kit's least length); w / ng a whole number of 5 nm steps, at least 150 nm and
        # at most finger_um; ng a whole number at least 1
        fig = figures()
        fu_nm = 1000.0 * fig["design"]["finger_um"]["value"]
        for ln in x_lines(self.text):
            p = dict(t.split("=", 1) for t in ln.split()[6:])
            self.assertEqual(p["l"], "130n", ln)
            w = int(p["w"][:-1])
            ng = int(p["ng"])
            self.assertTrue(p["w"].endswith("n"), ln)
            self.assertGreaterEqual(ng, 1, ln)
            self.assertEqual(w % ng, 0, ln)
            wf = w // ng
            self.assertEqual(wf % 5, 0, ln)
            self.assertGreaterEqual(wf, 150, ln)
            self.assertLessEqual(wf, fu_nm, ln)


class Mismatch(Temp):
    def test_mismatch_is_the_same_circuit_with_mm_ok_1_on_every_transistor(self):
        # cases: without --mismatch every transistor has mm_ok=0; with it every one has mm_ok=1; with mm_ok taken
        # out the two texts are the same line by line
        c1, o1, s1 = self.run_generator()
        c2, o2, s2 = self.run_generator(mismatch=True)
        self.assertEqual((c1, c2), (0, 0), s1 + s2)
        t1 = read_text(os.path.join(o1, "sampler.spice")).decode("ascii")
        t2 = read_text(os.path.join(o2, "sampler.spice")).decode("ascii")
        for ln in x_lines(t1):
            self.assertTrue(ln.endswith(" mm_ok=0"), ln)
        for ln in x_lines(t2):
            self.assertTrue(ln.endswith(" mm_ok=1"), ln)
        self.assertEqual(t1.replace(" mm_ok=0", ""), t2.replace(" mm_ok=1", ""))
        self.assertEqual(read_text(os.path.join(o1, "sampler.json")), read_text(os.path.join(o2, "sampler.json")))


class Declaration(Temp):
    def test_the_declaration(self):
        code, out, said = self.run_generator()
        self.assertEqual(code, 0, said)
        d = load_json(os.path.join(out, "sampler.json"))
        self.assertEqual(sorted(d), sorted(DECL_KEYS + ["note"]))
        self.assertEqual(d["subckt"], "sampler")
        self.assertEqual(d["pins"], PINS)
        self.assertEqual(d["supply"], "core_v")
        lo, hi = d["input_common_mode_v"]
        vmax = profile_mod.load(PROFILE).corner("slow")["supply_v"]
        self.assertTrue(0.0 < lo <= hi < vmax, (lo, hi, vmax))
        self.assertEqual(d["clock"], {"low_v": 0, "high_v": "supply", "samples_on": "rise", "edge_ps_designed_for": 66.7})
        self.assertEqual(d["output_polarity"], "outp high when inp is above inn")

    def test_a_range_outside_the_supply_is_refused(self):
        # cases: lo 0 (refused), lo 0.001 (taken), hi at the supply 1.08 (refused), hi 1.079 (taken), lo above hi
        # (refused), lo equal to hi (taken)
        prof = profile_mod.load(PROFILE)
        tg = targets()
        base = sizing.sizes(prof, figures(), tg)
        for lo, hi, taken in ((0.0, 0.8, False), (0.001, 0.8, True), (0.7, 1.08, False), (0.7, 1.079, True), (0.8, 0.7, False),
                              (0.8, 0.8, True)):
            sz = dict(base)
            sz["_cm_range"] = (lo, hi)
            if taken:
                try:
                    got = generate.declaration(sz, prof, tg)["input_common_mode_v"]
                except ValueError as exc:
                    self.fail("%r to %r refused: %s" % (lo, hi, exc))
                self.assertEqual(got, [lo, hi])
            else:
                with self.assertRaises(ValueError):
                    generate.declaration(sz, prof, tg)

    def test_a_declared_range_outside_the_supply_is_refused_by_the_generator(self):
        # the same refusal through the generator's main, in this process: sizing.sizes made to give the range 0 to
        # 0.8 V (lo 0, refused above); asserted: exit 2, one line, no traceback, nothing written
        real = sizing.sizes

        def bad(*args, **kw):
            sz = real(*args, **kw)
            sz["_cm_range"] = (0.0, 0.8)
            return sz
        out = os.path.join(self.tmp, "out")
        said = io.StringIO()
        generate.sizing.sizes = bad
        try:
            with contextlib.redirect_stderr(said), contextlib.redirect_stdout(said):
                code = generate.main(["--profile", PROFILE, "--out", out])
        except Exception as exc:
            self.fail("the generator's main raised %r" % exc)
        finally:
            generate.sizing.sizes = real
        self.assert_refused(code, out, said.getvalue(), "the common-mode range 0 to 0.8 V is not inside 0 and")


class Method(Temp):
    def test_step3_bound_and_each_side(self):
        # a 1, b 0.5, margin 0, S_max 8, S_min 2, tau 100 ps: S = 4 b / (T / tau - a), clamped when T / tau - a <=
        # 4 b / S_max (0.25, at T = 125 ps), refused when S < S_min (T / tau - a > 1, above T = 200 ps)
        d = {"t_self_tau": 1.0, "t_load_tau": 0.5, "margin": 0.0, "s_max": 8.0, "s_min": 2.0}
        rows = (
            # T ps, S (None: refused), reached
            (300.0, None, None),         # room 2: S = 2 / 2 = 1, below S_min
            (200.01, None, None),        # just above the lower bound: S 1.9998
            (200.0, 2.0, True),          # at the lower bound: S = S_min, taken
            (199.99, 2.0 / 0.9999, True),  # just below it
            (125.01, 2.0 / 0.2501, True),  # just above the upper bound
            (125.0, 8.0, False),         # at the bound: clamped
            (124.99, 8.0, False),        # just below
            (100.0, 8.0, False),         # no room
            (50.0, 8.0, False),          # room below zero
        )
        for T, S, reached in rows:
            if S is None:
                with self.assertRaises(ValueError, msg=T):
                    sizing.scale(100.0, T, d)
                continue
            try:
                s, expect, r, text = sizing.scale(100.0, T, d)
            except ValueError as exc:
                self.fail("T %r refused: %s" % (T, exc))
            self.assertAlmostEqual(s, S, places=9, msg=T)
            self.assertEqual(r, reached, T)
            self.assertAlmostEqual(expect, 100.0 * (1.0 + 0.5 * 4.0 / S), places=6, msg=T)
            if reached:
                self.assertAlmostEqual(expect, T, places=6, msg=T)

    def test_step3_margin(self):
        # margin 0.2 on T 300, tau 100, a 1, b 0.5 (S_min 1, so that S is taken): t* 240, room 1.4, S = 2 / 1.4
        d = {"t_self_tau": 1.0, "t_load_tau": 0.5, "margin": 0.2, "s_max": 8.0, "s_min": 1.0}
        s, expect, r, text = sizing.scale(100.0, 300.0, d)
        self.assertAlmostEqual(s, 2.0 / 1.4, places=9)
        self.assertAlmostEqual(expect, 240.0, places=6)

    def test_step3_refuses_a_tau_that_is_not_a_positive_number(self):
        # cases (a 1, b 0.5, margin 0, S_max 8, S_min 2, T 150 ps): tau NaN, +inf, 0, -100 ps (each refused); tau 100
        # ps (taken, S 4)
        d = {"t_self_tau": 1.0, "t_load_tau": 0.5, "margin": 0.0, "s_max": 8.0, "s_min": 2.0}
        for tau in (float("nan"), float("inf"), 0.0, -100.0):
            try:
                sizing.scale(tau, 150.0, d)
            except ValueError:
                continue
            except Exception as exc:
                self.fail("tau %r: %r, not a refusal" % (tau, exc))
            self.fail("tau %r taken" % tau)
        self.assertAlmostEqual(sizing.scale(100.0, 150.0, d)[0], 4.0, places=9)

    def test_on_grid_cases(self):
        rows = ((0.15, 0.15), (0.1501, 0.155), (0.149, 0.15), (0.0, 0.15), (0.12, 0.15), (0.3, 0.3), (0.30000000001, 0.3),
                (0.304, 0.305), (0.305, 0.305), (1.999, 2.0))
        for w, want in rows:
            self.assertAlmostEqual(sizing.on_grid(w, 0.005, 0.15), want, places=9, msg=w)

    def test_the_bound_factor_for_40_instances(self):
        # the gate's README: s sqrt(39 / chi2_0.05,39), 1.232 s for 40
        self.assertAlmostEqual(sizing.chi_bound(40), 1.232, delta=0.0005)

    def test_step6_the_width_the_offset_line_asks(self):
        # line 45 mV, factor 1.232, margin 1.2: sigma 45 / (3 x 1.232 x 1.2) = 10.146 mV; the pair's share 0.5:
        # 7.174 mV; A_vt 3.9 mV um, L 0.13 um: W = 2 x 3.9^2 / (7.174^2 x 0.13) = 4.546 um; with r_input 0 that is
        # the pair's width: on the grid 4.55 um, above finger_um 2 so 3 fingers of 1.5167, each up to the grid,
        # 1.52 um: 4.56 um in 3; with r_input 8 the scaled width, larger
        prof = profile_mod.load(PROFILE)
        fig = figures()
        fig["design"]["r_input"]["value"] = 0.0
        sz = sizing.sizes(prof, fig, targets())
        self.assertAlmostEqual(sz["input"]["w_um"], 4.56, places=6)
        self.assertEqual(sz["input"]["ng"], 3)
        fig["design"]["r_input"]["value"] = 8.0
        sz = sizing.sizes(prof, fig, targets())
        self.assertGreater(sz["input"]["w_um"], 4.55)

    def test_another_kit_is_refused(self):
        # cases: the profile of record (sized); the same profile object with its kit's name changed to sky130
        # (refused, though every other figure in it would size a sampler)
        prof = profile_mod.load(PROFILE)
        self.assertIn("tail", sizing.sizes(prof, figures(), targets()))
        prof.kit = "sky130"
        with self.assertRaises(ValueError):
            sizing.sizes(prof, figures(), targets())

    def test_the_size_follows_the_chain_delay_and_not_the_gate_delay(self):
        # cases: the profile of record; its gate delays doubled alone (same layout); its chain delays doubled
        # alone (another layout)
        def gate_only(data):
            for q in data["gate_delay_ps"].values():
                q["value"] = 2.0 * q["value"]

        def chain_only(data):
            for q in data["chain_delay_ps"].values():
                q["value"] = 2.0 * q["value"]
        outs = {}
        for name, change in (("record", lambda d: None), ("gate", gate_only), ("chain", chain_only)):
            code, out, said = self.run_generator(profile=self.profile_with(change, name + ".json"), out=os.path.join(self.tmp, name))
            self.assertEqual(code, 0, said)
            outs[name] = laid_out(read_text(os.path.join(out, "sampler.spice")).decode("ascii"))
        self.assertEqual(outs["record"], outs["gate"])
        self.assertNotEqual(outs["record"], outs["chain"])


    def test_the_size_follows_the_slow_corners_chain_delay_alone(self):
        # cases: the profile of record (the layout L, and S is step 3's from chain_delay_ps.slow); its typical chain
        # delay alone times 1.2 (L again); its fast chain delay alone times 1.2 (L again); its slow chain delay alone
        # times 1.05 (not L). Each change keeps slow >= typical >= fast, as spec/profile.py asks.
        prof = profile_mod.load(PROFILE)
        fig, tg = figures(), targets()
        want = sizing.scale(prof.chain_delay_ps("slow").value(), tg["pass_lines"]["F2"]["resolve_within_ps"], fig["design"])[0]
        try:
            got = sizing.sizes(prof, fig, tg)["_scale"]
        except ValueError as exc:
            self.fail("the profile of record is refused: %s" % exc)
        self.assertAlmostEqual(got, want, places=9)

        def one(corner, factor):
            def change(data):
                data["chain_delay_ps"][corner]["value"] = factor * data["chain_delay_ps"][corner]["value"]
            return change
        outs = {}
        for name, change in (("record", lambda d: None), ("typical", one("typical", 1.2)), ("fast", one("fast", 1.2)),
                             ("slow", one("slow", 1.05))):
            code, out, said = self.run_generator(profile=self.profile_with(change, name + ".json"), out=os.path.join(self.tmp, name))
            self.assertEqual(code, 0, said)
            outs[name] = laid_out(read_text(os.path.join(out, "sampler.spice")).decode("ascii"))
        self.assertEqual(outs["record"], outs["typical"])
        self.assertEqual(outs["record"], outs["fast"])
        self.assertNotEqual(outs["record"], outs["slow"])

    def test_steps_4_and_5_in_the_netlist(self):
        # every transistor's w and ng in the netlist the generator writes, against this test's own reckoning from
        # step 3's S: the drivers S times the reference inverter's width of their kind (step 4), every other device
        # but the input pair its ratio of figures.json times S times that width (step 5), the input pair the same
        # (its ratio's width is above what step 6 asks, so step 6 moves nothing here), then step 7: up to the 5 nm
        # grid and at least 0.15 um, the fewest fingers of at most finger_um, each finger up to the grid
        fig = figures()
        ri, dz = fig["kit"]["reference_inverter"], fig["design"]
        w0 = {"n": ri["n_w_um"]["value"], "p": ri["p_w_um"]["value"]}
        S = sizing.sizes(profile_mod.load(PROFILE), fig, targets())["_scale"]
        fu = dz["finger_um"]["value"]

        def up(x_um):
            # up to a whole number of 5 nm steps (within a millionth of a step is that step), at least 150 nm; in nm
            return max(5 * math.ceil(x_um / 0.005 - 1e-6), 150)

        def laid(x_um):
            w, n = up(x_um), 1
            while w > n * 1000.0 * fu:
                n += 1
            return up(w / 1000.0 / n) * n, n
        code, out, said = self.run_generator()
        self.assertEqual(code, 0, said)
        text = read_text(os.path.join(out, "sampler.spice")).decode("ascii")
        got = {}
        for ln in x_lines(text):
            tok = ln.split()
            p = dict(t.split("=", 1) for t in tok[6:])
            got[tok[0][1:]] = (int(p["w"][:-1]), int(p["ng"]))
        for name, kind, d, g, s, b, key in CIRCUIT:
            if key in ("drive_n", "drive_p"):
                x = S * w0[kind]
            else:
                x = dz["r_" + key]["value"] * S * w0[kind]
            self.assertEqual(got[name], laid(x), (name, key, x))

    # the record's sizes, typed here from the netlist the generator writes for the profile of record (commit
    # 64c0448): size key: (w in nm, ng). Not reckoned from S, figures.json or sizing.py.
    RECORD = {"tail": (29325, 15), "input": (16785, 9), "latch_n": (4200, 3), "latch_p": (1270, 1),
              "reset_out": (3170, 2), "reset_mid": (6340, 4), "inv_n": (630, 1), "inv_p": (1585, 1),
              "drive_n": (2100, 2), "drive_p": (3170, 2), "keep_n": (210, 1), "keep_p": (320, 1)}

    def test_the_records_sizes_are_the_records(self):
        # every transistor of the record's netlist: its w and ng are RECORD's for its size key (CIRCUIT's)
        code, out, said = self.run_generator()
        self.assertEqual(code, 0, said)
        text = read_text(os.path.join(out, "sampler.spice")).decode("ascii")
        got = {}
        for ln in x_lines(text):
            tok = ln.split()
            p = dict(t.split("=", 1) for t in tok[6:])
            got[tok[0][1:]] = (int(p["w"][:-1]), int(p["ng"]))
        self.assertEqual(sorted(got), sorted(r[0] for r in CIRCUIT))
        for name, kind, d, g, s, b, key in CIRCUIT:
            self.assertEqual(got[name], self.RECORD[key], (name, key))

    def test_the_design_figures_are_their_runs(self):
        # runs/fit2.txt, the run step 3's figures come from: its printed fit, a and b to four places, is
        # figures.json's t_self_tau and t_load_tau; least squares of its eight printed points (S, measured ps; tau
        # the profile's chain_delay_ps.slow, which it ran on) gives them again within 0.001; its least and largest
        # S are s_min and s_max. runs/fig1.txt "around": every figure it moved, its printed value at x0.5 and x2
        # is figures.json's times 0.5 and 2.
        fig = figures()
        dz = fig["design"]
        fit2 = open(os.path.join(CELL, "runs", "fit2.txt"), encoding="utf-8").read()
        m = re.findall(r"t / tau = a \+ b \(4 / S\), a ([0-9.]+), b ([0-9.]+)", fit2)
        self.assertEqual(len(m), 1)
        self.assertEqual((float(m[0][0]), float(m[0][1])), (round(dz["t_self_tau"]["value"], 4), round(dz["t_load_tau"]["value"], 4)))
        pts = [(float(s), float(ps)) for s, ps in re.findall(r"^  S ([0-9.]+): measured ([0-9.]+) ps", fit2, re.M)]
        self.assertEqual(len(pts), 8)
        tau = profile_mod.load(PROFILE).chain_delay_ps("slow").value()
        xs, ys = [4.0 / s for s, _ in pts], [ps / tau for _, ps in pts]
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
        a = my - b * mx
        self.assertAlmostEqual(a, dz["t_self_tau"]["value"], delta=0.001)
        self.assertAlmostEqual(b, dz["t_load_tau"]["value"], delta=0.001)
        self.assertEqual(min(s for s, _ in pts), dz["s_min"]["value"])
        self.assertEqual(max(s for s, _ in pts), dz["s_max"]["value"])
        fig1 = open(os.path.join(CELL, "runs", "fig1.txt"), encoding="utf-8").read()
        around = fig1[fig1.index("== around"):fig1.index("== common mode")]
        moved = re.findall(r"^v[0-9]+ ([a-z_]+)=([0-9.e+-]+) \(x([0-9.]+)\)", around, re.M)
        self.assertEqual(len(moved), 22)
        for key, v, f in moved:
            self.assertAlmostEqual(float(v), dz[key]["value"] * float(f), delta=1e-6 * float(v), msg=(key, f))


class Profiles(Temp):
    def test_doubled_delays_change_the_transistors_as_laid_out(self):
        # check 0d's case, counted my way: the profile of record against both delays doubled; on the doubled one
        # the method says the line is out of its reach and takes S_max
        c1, o1, s1 = self.run_generator()
        c2, o2, s2 = self.run_generator(profile=self.profile_with(doubled, "doubled.json"), out=os.path.join(self.tmp, "doubled"))
        self.assertEqual((c1, c2), (0, 0), s1 + s2)
        a = laid_out(read_text(os.path.join(o1, "sampler.spice")).decode("ascii"))
        b = laid_out(read_text(os.path.join(o2, "sampler.spice")).decode("ascii"))
        self.assertNotEqual(a, b)
        self.assertEqual(sum(a.values()), sum(b.values()))
        note = load_json(os.path.join(o2, "sampler.json"))["note"]
        self.assertIn("out of the method's reach", note)
        self.assertNotIn("out of the method's reach", load_json(os.path.join(o1, "sampler.json"))["note"])

    def test_a_profile_of_another_kit_is_refused_and_nothing_written(self):
        def other(data):
            data["kit"] = "sky130"
        code, out, said = self.run_generator(profile=self.profile_with(other, "other.json"))
        self.assert_refused(code, out, said, "figures.json holds the figures of ihp-sg13g2; the profile is of sky130")

    def test_a_profile_below_the_fits_range_is_refused_and_nothing_written(self):
        # cases: every chain delay times 0.67 (S 1.094, below S_min 2); every chain delay 0.001 ps
        def scaled(data):
            for q in data["chain_delay_ps"].values():
                q["value"] = 0.67 * q["value"]

        def tiny(data):
            for q in data["chain_delay_ps"].values():
                q["value"] = 0.001
        for name, change in (("x067", scaled), ("tiny", tiny)):
            code, out, said = self.run_generator(profile=self.profile_with(change, name + ".json"), out=os.path.join(self.tmp, name))
            self.assert_refused(code, out, said, "below S_min", name)

    def test_a_range_for_the_slow_chain_delay_is_refused_and_nothing_written(self):
        # the slow chain delay given as a range, 100 to 120 ps, in place of one number
        def ranged(data):
            q = data["chain_delay_ps"]["slow"]
            del q["value"]
            q["range"] = [100.0, 120.0]
        code, out, said = self.run_generator(profile=self.profile_with(ranged, "ranged.json"))
        self.assert_refused(code, out, said, "is a range")

    def test_another_kits_figures_under_this_kits_name_are_refused(self):
        # cases: sky130A's profile with its kit renamed ihp-sg13g2; the profile of record with its reference
        # inverter's cell another (sg13g2_inv_2; sg13g2_inv_16, which begins with the kit's sg13g2_inv_1, a cell of
        # the kit's cell netlist; sg13g2_inv, which the kit's begins with); with the n model another; with the p
        # model another; with the n and p models swapped
        def cell(name):
            def change(data):
                data["reference_inverter"]["cell"] = name
            return change

        def nmodel(data):
            data["devices"]["inverter_nmos"]["model"] = "sg13_hv_nmos"

        def pmodel(data):
            data["devices"]["inverter_pmos"]["model"] = "sg13_hv_pmos"

        def swapped(data):
            n, p = data["devices"]["inverter_nmos"]["model"], data["devices"]["inverter_pmos"]["model"]
            data["devices"]["inverter_nmos"]["model"], data["devices"]["inverter_pmos"]["model"] = p, n
        sky = load_json(os.path.join(ROOT, "profiles", "sky130A.json"))
        sky["kit"] = "ihp-sg13g2"
        sky_path = os.path.join(self.tmp, "sky.json")
        with open(sky_path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(sky, f, indent=1)
        cases = (("sky130A renamed", sky_path, "reference inverter"),
                 ("cell sg13g2_inv_2", self.profile_with(cell("sg13g2_inv_2"), "cell2.json"), "reference inverter"),
                 ("cell sg13g2_inv_16", self.profile_with(cell("sg13g2_inv_16"), "cell16.json"), "reference inverter"),
                 ("cell sg13g2_inv", self.profile_with(cell("sg13g2_inv"), "cellx.json"), "reference inverter"),
                 ("n model", self.profile_with(nmodel, "nmodel.json"), "n model"),
                 ("p model", self.profile_with(pmodel, "pmodel.json"), "p model"),
                 ("models swapped", self.profile_with(swapped, "swapped.json"), "n model"))
        for name, path, words in cases:
            out = os.path.join(self.tmp, "out_" + name.replace(" ", "_"))
            code, out, said = self.run_generator(profile=path, out=out)
            self.assert_refused(code, out, said, words, name)

    def test_a_profile_without_chain_delays_is_refused_and_nothing_written(self):
        def no_chain(data):
            del data["chain_delay_ps"]
        code, out, said = self.run_generator(profile=self.profile_with(no_chain, "nochain.json"))
        self.assert_refused(code, out, said, "the profile holds no chain_delay_ps")


AUDIT = r'''
import os, sys
_seen = []
def _hook(event, args):
    if event == "open":
        _seen.append(("open", str(args[0]), str(args[1]), args[2]))
    elif event in ("os.listdir", "os.scandir"):
        _seen.append((event, str(args[0]), "", 0))
    elif event.startswith(("subprocess.", "os.exec", "os.fork", "os.spawn", "os.posix_spawn", "os.system")):
        _seen.append((event, "", "", 0))
def _dump():
    with open(%r, "w") as f:
        for e in _seen:
            f.write("%%s\t%%s\t%%s\t%%s\n" %% e)
import atexit
atexit.register(_dump)
sys.addaudithook(_hook)
'''


class Reads(Temp):
    def test_the_generator_reads_nothing_under_the_gate_starts_nothing_and_writes_only_its_two_files(self):
        log = os.path.join(self.tmp, "audit.txt")
        out = os.path.join(self.tmp, "out")
        code, out, said = self.run_generator(out=out, pre=AUDIT % log)
        self.assertEqual(code, 0, said)
        rows = [ln.split("\t") for ln in open(log, encoding="utf-8").read().splitlines()]
        self.assertTrue(any(r[0] == "open" and r[1].endswith("figures.json") for r in rows), "the hook saw no open")
        gate = os.path.realpath(GATE_DIR)
        for r in rows:
            event, path, mode, flags = r[0], r[1], r[2], r[3]
            if event in ("open", "os.listdir", "os.scandir") and path not in ("", "None"):
                real = os.path.realpath(os.path.abspath(path))
                self.assertFalse(real == gate or real.startswith(gate + os.sep), r)
            self.assertFalse(event.startswith(("subprocess.", "os.exec", "os.fork", "os.spawn", "os.posix_spawn", "os.system")), r)
            if event == "open" and path not in ("", "None"):
                writes = any(c in mode for c in "wax+") or (int(flags) & (os.O_WRONLY | os.O_RDWR | os.O_CREAT)) != 0
                if writes and os.path.realpath(path) != os.path.realpath(log):
                    self.assertEqual(os.path.dirname(os.path.realpath(path)), os.path.realpath(out), r)


if __name__ == "__main__":
    unittest.main()
